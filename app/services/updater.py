import asyncio
import json
import logging
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx
from urllib.parse import urlsplit, urlunsplit
from app.config import settings
from app.paths import get_resource_file
from app.services.runtime_info import get_runtime_info, get_update_cli_command
from app.i18n import current_language, log_event, normalize_language, tr

# changelog.md is written in Italian; readers of that language get it before the GitHub release body.
CHANGELOG_LANGUAGE = "it"

logger = logging.getLogger(__name__)

_PROCESS_STARTED_AT = datetime.now(timezone.utc).isoformat()

GITHUB_REPO = "EnricoFlammini/Dashboard_EERO"
DOCKER_IMAGE = "enricoflammini/eero-dashboard"


def parse_semver(v: str) -> Tuple[int, int, int]:
    """Estrae la tupla (major, minor, patch) da stringhe di versione come 'v1.4.0', '1.3.1', '1.4.0-dev'."""
    clean = re.sub(r'^[vV]', '', str(v).strip())
    parts = re.split(r'[-+.]', clean)
    numbers = []
    for p in parts:
        if p.isdigit():
            numbers.append(int(p))
        if len(numbers) == 3:
            break
    while len(numbers) < 3:
        numbers.append(0)
    return (numbers[0], numbers[1], numbers[2])


def parse_version_and_build(v: str) -> Tuple[int, int, int, int]:
    """
    Estrae la tupla (major, minor, patch, build) da stringhe di versione come:
    '1.5.0', '1.5.0 build 1', 'v1.5.0-build.1', '1.5.0-build1', '1.5.0-build.2'.
    """
    clean = str(v).strip().lstrip("vV")
    build_num = 0
    build_match = re.search(r'[-_\s.]*(?:build|b)[-_\s.]*(\d+)', clean, re.IGNORECASE)
    if build_match:
        try:
            build_num = int(build_match.group(1))
        except ValueError:
            build_num = 0
        clean = clean[:build_match.start()]

    parts = re.findall(r'\b\d+\b', clean)
    major = int(parts[0]) if len(parts) > 0 else 0
    minor = int(parts[1]) if len(parts) > 1 else 0
    patch = int(parts[2]) if len(parts) > 2 else 0

    return (major, minor, patch, build_num)


def is_newer_version(current: str, remote: str) -> bool:
    """Verifica se la versione remota (comprensiva di build) è strettamente maggiore della versione corrente."""
    cur_p = parse_version_and_build(current)
    rem_p = parse_version_and_build(remote)

    if rem_p[:3] > cur_p[:3]:
        return True
    if rem_p[:3] == cur_p[:3]:
        return rem_p[3] > cur_p[3]
    return False


def extract_release_notes_from_changelog(version: str) -> str:
    """Estrae le note di rilascio dal changelog se disponibili."""
    bundled = get_resource_file("changelog.md")
    candidates = [p for p in (
        bundled,
        Path(__file__).resolve().parent.parent.parent / "changelog.md",
        Path("/app/changelog.md"),
        Path("changelog.md"),
    ) if p is not None]
    clean = version.lstrip("vV")
    pattern = rf"##\s*\[?v?{re.escape(clean)}\]?[^\r\n]*\r?\n(.*?)(?=\r?\n##(?!\#)|\Z)"
    for p in candidates:
        if p.exists():
            try:
                content = p.read_text(encoding="utf-8")
                match = re.search(pattern, content, re.DOTALL)
                if match:
                    return match.group(1).strip()
            except Exception:
                pass
    return ""


def select_release_notes(version: str, github_notes: str = "", lang: Optional[str] = None) -> str:
    """
    Picks the release-notes text for ``version`` in the caller's language.

    ``changelog.md`` is maintained in Italian only, while GitHub release bodies are written in
    English. English (and any non-Italian) readers therefore get the GitHub body first and the
    local changelog only as a fallback; Italian readers keep the local changelog first.
    """
    active = normalize_language(lang) or current_language()
    local_notes = extract_release_notes_from_changelog(version)
    github_notes = (github_notes or "").strip()
    if active == CHANGELOG_LANGUAGE:
        return local_notes or github_notes
    return github_notes or local_notes


_EMOJI_STRIP_RE = re.compile(
    r'[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]+',
    flags=re.UNICODE,
)


def _clean_highlight_text(raw: str) -> str:
    clean = raw.strip()
    clean = _EMOJI_STRIP_RE.sub('', clean)
    clean = re.sub(r'\s*\((?:PR|Issues?|GHSA|Advisory)[^)]*\)', '', clean, flags=re.IGNORECASE)
    clean = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', clean)
    clean = clean.replace('`', '')
    clean = re.sub(r'\s{2,}', ' ', clean).strip()
    return clean


def extract_condensed_changelog(version: str, raw_notes: str = "", lang: Optional[str] = None) -> List[str]:
    """
    Estrae un changelog ridotto (punti salienti sintetici) per la versione specificata.
    La sorgente (changelog.md in italiano o note GitHub in inglese) è scelta in base alla lingua
    tramite ``select_release_notes``. Restituisce una lista di 3-8 punti salienti concisi.
    """
    notes_text = select_release_notes(version, github_notes=raw_notes, lang=lang)

    if not notes_text:
        return []

    highlights: List[str] = []

    # 1. Cerca sezioni '### Titolo'
    section_headers = re.findall(r'^[ \t]*###[ \t]+([^\r\n]+)', notes_text, flags=re.MULTILINE)
    if len(section_headers) >= 1:
        for header in section_headers:
            clean = _clean_highlight_text(header)
            if clean and clean not in highlights:
                highlights.append(clean)
                if len(highlights) >= 8:
                    break

    # 2. Se non ci sono sezioni '###' o sono meno di 2, cerca punti elenco primari '* **Titolo:**' o '- Titolo'
    if len(highlights) < 2:
        bullet_matches = re.findall(r'^[ \t]*[*+-][ \t]+(?:\*\*)?([^*\r\n]+)(?:\*\*)?', notes_text, flags=re.MULTILINE)
        for b in bullet_matches:
            clean = _clean_highlight_text(b.strip().rstrip(":"))
            if clean and clean not in highlights and not clean.startswith("http"):
                highlights.append(clean)
                if len(highlights) >= 8:
                    break

    # 3. Se ancora vuoto, prendi i primi paragrafi significativi
    if not highlights:
        lines = [_clean_highlight_text(line) for line in notes_text.splitlines() if line.strip() and not line.strip().startswith("#")]
        highlights = [l for l in lines if l][:4]

    return highlights


UPDATE_STATUS_FILE = "update_status.json"


def parse_image_ref(ref: str) -> Tuple[str, str]:
    """Splits 'repo[:tag][@sha256:...]' into (repo, tag); the tag defaults to 'latest'."""
    ref = (ref or "").split("@", 1)[0].strip()
    last = ref.rsplit("/", 1)[-1]
    if ":" in last:
        repo, tag = ref.rsplit(":", 1)
        return repo, tag or "latest"
    return ref, "latest"


def digests_match(local: Optional[str], remote_digests: List[str]) -> bool:
    """True when the local image digest equals any digest Docker Hub lists for the tag."""
    return bool(local) and local in {d for d in remote_digests if d}


class UpdaterService:
    """Gestisce il rilevamento e l'installazione automatica delle nuove release dell'applicazione."""

    def __init__(self):
        self._cached_update_info: Optional[Dict[str, Any]] = None
        self._last_check_time: Optional[datetime] = None
        self._is_updating: bool = False
        self._self_image: Optional[Dict[str, Any]] = None

    # --- Running image identity (tag + digest) -------------------------------------------------
    async def _inspect_self_image(self) -> Dict[str, Any]:
        """Reads the running container's image tag and digest from the Docker socket (best effort)."""
        if self._self_image is not None:
            return self._self_image
        info: Dict[str, Any] = {"tag": None, "digest": None}
        env_tag = (os.getenv("EERO_IMAGE_TAG") or "").strip()
        if env_tag:
            info["tag"] = env_tag
        hostname = os.getenv("HOSTNAME", "")
        if hostname and self.is_docker_socket_available:
            try:
                transport = httpx.AsyncHTTPTransport(uds=settings.docker_socket_path)
                async with httpx.AsyncClient(transport=transport, timeout=10.0, base_url="http://docker") as client:
                    cont = await client.get(f"/containers/{hostname}/json")
                    if cont.status_code == 200:
                        cdata = cont.json()
                        repo, tag = parse_image_ref((cdata.get("Config") or {}).get("Image", ""))
                        if repo.endswith(DOCKER_IMAGE) and not info["tag"]:
                            info["tag"] = tag
                        img = await client.get(f"/images/{cdata.get('Image', '')}/json")
                        if img.status_code == 200:
                            for rd in img.json().get("RepoDigests") or []:
                                if rd.split("@", 1)[0].endswith(DOCKER_IMAGE):
                                    info["digest"] = rd.split("@", 1)[1]
                                    break
            except Exception as e:
                log_event(logger, logging.WARNING, "log_system.update_check_dockerhub_failed", error=e)
        self._self_image = info
        return info

    async def running_image_tag(self) -> str:
        """Docker tag this container runs (:latest, :test, a version...); 'latest' when unknown."""
        return (await self._inspect_self_image()).get("tag") or "latest"

    # --- Update confirmation across the restart ----------------------------------------------
    @property
    def _status_path(self):
        return settings.data_path / UPDATE_STATUS_FILE

    def _write_status(self, data: Dict[str, Any]) -> None:
        try:
            self._status_path.write_text(json.dumps(data), encoding="utf-8")
        except OSError as e:
            log_event(logger, logging.WARNING, "log_system.update_check_dockerhub_failed", error=e)

    def read_update_status(self) -> Optional[Dict[str, Any]]:
        """Last requested update and, once the app restarted, whether it took effect."""
        try:
            return json.loads(self._status_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def record_update_requested(self, method: str, tag: str) -> None:
        self._write_status({
            "state": "pending",
            "method": method,
            "tag": tag,
            "from_version": settings.full_version,
            "from_digest": (self._self_image or {}).get("digest"),
            "from_started_at": _PROCESS_STARTED_AT,
            "requested_at": datetime.now(timezone.utc).isoformat(),
        })

    def record_update_failed(self, error: Any) -> None:
        """Marks the pending update as failed so a later restart is not reported as 'unchanged'."""
        status = self.read_update_status()
        if status and status.get("state") == "pending":
            status.update({"state": "failed", "error": str(error)[:300],
                           "completed_at": datetime.now(timezone.utc).isoformat()})
            self._write_status(status)

    async def finalize_pending_update(self) -> Optional[Dict[str, Any]]:
        """Called at startup: closes a pending update as 'updated' (new build/image) or 'unchanged'."""
        status = self.read_update_status()
        if not status or status.get("state") != "pending":
            return status
        digest = (await self._inspect_self_image()).get("digest")
        new_version = settings.full_version
        changed = new_version != status.get("from_version") or (
            digest and status.get("from_digest") and digest != status.get("from_digest"))
        status.update({
            "state": "updated" if changed else "unchanged",
            "to_version": new_version,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })
        self._write_status(status)
        log_event(logger, logging.INFO, "log_system.update_check_completed",
                  current=new_version, latest=status.get("tag"), update_available=not changed)
        return status

    @staticmethod
    def extract_condensed_changelog(version: str, raw_notes: str = "", lang: Optional[str] = None) -> List[str]:
        """Estrae i punti salienti del changelog per la versione indicata, nella lingua richiesta."""
        return extract_condensed_changelog(version, raw_notes=raw_notes, lang=lang)

    @staticmethod
    def localize_update_info(info: Dict[str, Any], lang: Optional[str] = None) -> Dict[str, Any]:
        """
        Returns a copy of a cached update-check result with ``release_notes`` and
        ``condensed_changelog`` rendered for ``lang`` (default: the current request language).
        The cache itself stays language-neutral so one check serves both EN and IT readers.
        """
        active = normalize_language(lang) or current_language()
        latest_ver = info.get("latest_version") or settings.app_version
        current_ver = info.get("current_version") or settings.app_version
        github_notes = info.get("release_notes_github") or ""

        notes = select_release_notes(latest_ver, github_notes=github_notes, lang=active)
        if not notes:
            notes = info.get("release_notes_fallback") or ""

        condensed = extract_condensed_changelog(latest_ver, raw_notes=github_notes, lang=active)
        if not condensed and latest_ver != current_ver:
            condensed = extract_condensed_changelog(current_ver, raw_notes=github_notes, lang=active)
        if not condensed and info.get("update_available"):
            condensed = [tr("updater.generic_release_available", lang=active, version=info.get("latest_full_version", latest_ver))]

        localized = dict(info)
        localized["release_notes"] = notes
        localized["condensed_changelog"] = condensed
        localized["language"] = active
        localized["last_update"] = updater_service.read_update_status()
        return localized

    @staticmethod
    def extract_release_notes(version: str) -> str:
        """Estrae le note di rilascio integrali per la versione indicata."""
        return extract_release_notes_from_changelog(version)

    @property
    def is_docker_socket_available(self) -> bool:
        """Verifica se il socket del daemon Docker è montato e accessibile nel container."""
        sock_path = Path(settings.docker_socket_path)
        return sock_path.exists() and os.access(sock_path, os.R_OK | os.W_OK)

    @property
    def is_watchtower_configured(self) -> bool:
        """Verifica se è configurato un webhook URL per Watchtower."""
        return bool(settings.watchtower_url and settings.watchtower_url.startswith("http"))

    @property
    def watchtower_endpoint(self) -> str:
        """Watchtower HTTP API URL; a bare host (e.g. http://watchtower:8080) gets the /v1/update path."""
        url = (settings.watchtower_url or "").strip()
        parts = urlsplit(url)
        if parts.path in ("", "/"):
            parts = parts._replace(path="/v1/update")
        return urlunsplit(parts)

    @property
    def watchtower_headers(self) -> Dict[str, str]:
        """Bearer header Watchtower requires when WATCHTOWER_HTTP_API_TOKEN is set."""
        token = (settings.watchtower_token or "").strip()
        return {"Authorization": f"Bearer {token}"} if token else {}

    async def check_for_updates(self, force: bool = False) -> Dict[str, Any]:
        """Interroga GitHub Releases e Docker Hub per verificare la disponibilità di una nuova versione."""
        now = datetime.now(timezone.utc)
        
        # Usa la cache in memoria se non è forzato e non sono passate le ore di intervallo
        if not force and self._cached_update_info and self._last_check_time:
            elapsed = (now - self._last_check_time).total_seconds()
            if elapsed < (settings.update_check_interval_hours * 3600):
                return self.localize_update_info(self._cached_update_info)

        current_ver = settings.app_version
        current_build = settings.build_number
        current_full = settings.full_version

        latest_ver = current_ver
        latest_build = current_build
        latest_full_ver = current_full
        release_title = f"v{current_full}"
        release_notes = ""  # GitHub release body (English)
        release_notes_fallback = ""  # generic notice when neither GitHub nor changelog.md has notes
        published_at = ""
        html_url = f"https://github.com/{GITHUB_REPO}/releases"

        # 1. Interroga GitHub Releases API
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                headers = {"Accept": "application/vnd.github.v3+json", "User-Agent": f"eero-dashboard/{current_ver}"}
                resp = await client.get(f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest", headers=headers)
                if resp.status_code == 200:
                    data = resp.json()
                    tag_name = data.get("tag_name", "")
                    clean_tag = tag_name.lstrip("vV")
                    if clean_tag:
                        p_gh = parse_version_and_build(clean_tag)
                        if p_gh[:3] > parse_version_and_build(latest_full_ver)[:3]:
                            latest_ver = f"{p_gh[0]}.{p_gh[1]}.{p_gh[2]}"
                            latest_build = str(p_gh[3]) if p_gh[3] > 0 else "1"
                            latest_full_ver = f"{latest_ver} build {latest_build}"
                        release_title = data.get("name") or tag_name
                        release_notes = data.get("body") or ""
                        published_at = data.get("published_at") or ""
                        html_url = data.get("html_url") or html_url
        except Exception as e:
            log_event(logger, logging.WARNING, "log_system.update_check_github_failed", error=e)

        # 2. Interroga sempre anche Docker Hub Tags API per identificare l'effettiva immagine Docker più recente
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"https://hub.docker.com/v2/repositories/{DOCKER_IMAGE}/tags?page_size=50")
                if resp.status_code == 200:
                    data = resp.json()
                    best_candidate = None
                    best_tag_obj = None

                    for tag_obj in data.get("results", []):
                        t_name = tag_obj.get("name", "")
                        # Salta 'latest', tag di test e main branch
                        if not t_name or t_name == "latest" or "test" in t_name.lower() or t_name == "main":
                            continue
                        parsed = parse_version_and_build(t_name)
                        if parsed[0] == 0 and parsed[1] == 0 and parsed[2] == 0:
                            continue
                        # Salta numeri di run legacy non isolati (>= 90)
                        if parsed[3] >= 90:
                            continue

                        if best_candidate is None or parsed > best_candidate:
                            best_candidate = parsed
                            best_tag_obj = tag_obj

                    if best_candidate:
                        b_maj, b_min, b_pat, b_bld = best_candidate
                        cand_ver = f"{b_maj}.{b_min}.{b_pat}"
                        cand_bld = str(b_bld) if b_bld > 0 else "1"
                        cand_full = f"{cand_ver} build {cand_bld}"

                        # Se è maggiore o uguale alla release attuale, adotta questo tag Docker
                        if best_candidate >= parse_version_and_build(latest_full_ver):
                            latest_ver = cand_ver
                            latest_build = cand_bld
                            latest_full_ver = cand_full
                            if best_tag_obj:
                                published_at = best_tag_obj.get("last_updated", "")
                            release_title = f"v{latest_full_ver}"
                            if not release_notes:
                                # No GitHub body: localize_update_info() uses changelog.md when it has this
                                # version, otherwise this generic Docker Hub notice.
                                release_notes_fallback = f"Release v{latest_full_ver} available on Docker Hub ({DOCKER_IMAGE}:{best_tag_obj.get('name') if best_tag_obj else 'latest'})."
        except Exception as e:
            log_event(logger, logging.WARNING, "log_system.update_check_dockerhub_failed", error=e)

        # 3. Compare image digests for the tag we actually run (a rebuilt :test or :latest keeps its version string)
        running_tag = await self.running_image_tag()
        local_digest = (await self._inspect_self_image()).get("digest")
        remote_digest = None
        digest_update = False
        if local_digest:
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.get(f"https://hub.docker.com/v2/repositories/{DOCKER_IMAGE}/tags/{running_tag}")
                    if resp.status_code == 200:
                        tdata = resp.json()
                        remote_digest = tdata.get("digest")
                        listed = [remote_digest] + [i.get("digest") for i in tdata.get("images") or []]
                        digest_update = bool(remote_digest) and not digests_match(local_digest, listed)
            except Exception as e:
                log_event(logger, logging.WARNING, "log_system.update_check_dockerhub_failed", error=e)

        update_avail = is_newer_version(current_full, latest_full_ver) or digest_update
        docker_sock = self.is_docker_socket_available
        watchtower = self.is_watchtower_configured
        runtime = get_runtime_info()
        env_name = runtime["environment"]
        is_container = runtime["is_container"]
        can_auto = bool(is_container and (docker_sock or watchtower))
        cli_cmd = runtime.get("update_cli_command") or get_update_cli_command(env_name)

        result = {
            "status": "success",
            "current_version": current_ver,
            "build_number": current_build,
            "full_version": current_full,
            "latest_version": latest_ver,
            "latest_build_number": latest_build,
            "latest_full_version": latest_full_ver,
            "update_available": update_avail,
            "release_title": release_title,
            "release_notes_github": release_notes,
            "release_notes_fallback": release_notes_fallback,
            "published_at": published_at,
            "release_url": html_url,
            "docker_image": f"{DOCKER_IMAGE}:{running_tag}",
            "running_tag": running_tag,
            "local_digest": local_digest,
            "remote_digest": remote_digest,
            "digest_update_available": digest_update,
            "docker_socket_available": docker_sock,
            "watchtower_configured": watchtower,
            "can_auto_install": can_auto,
            "environment": env_name,
            "is_container": is_container,
            "cli_command": cli_cmd,
            "checked_at": now.isoformat()
        }

        self._cached_update_info = result
        self._last_check_time = now
        log_event(logger, logging.INFO, "log_system.update_check_completed", current=current_ver, latest=latest_ver, update_available=update_avail)
        return self.localize_update_info(result)

    async def trigger_update(self) -> Dict[str, Any]:
        """Esegue l'aggiornamento automatico del container Docker tramite Docker Socket o Watchtower."""
        if self._is_updating:
            return {
                "success": True,
                "status": "in_progress",
                "message": tr("updater.already_in_progress")
            }

        # 1. Se configurato Watchtower Webhook
        if self.is_watchtower_configured:
            try:
                self._is_updating = True
                self.record_update_requested("watchtower", await self.running_image_tag())
                async with httpx.AsyncClient(timeout=30.0) as client:
                    resp = await client.post(self.watchtower_endpoint, headers=self.watchtower_headers)
                    if resp.status_code in (200, 204):
                        return {
                            "success": True,
                            "method": "watchtower",
                            "message": tr("updater.watchtower_sent")
                        }
                    else:
                        raise RuntimeError(tr("updater.watchtower_bad_status", code=resp.status_code, body=resp.text))
            except (httpx.ReadTimeout, httpx.ReadError, httpx.RemoteProtocolError, httpx.WriteError):
                # Watchtower answers only after it has recreated the container, and that container is us:
                # the request is cut off mid-update. It was delivered, so the update is under way.
                log_event(logger, logging.INFO, "log_system.watchtower_trigger_failed", error="connection closed while Watchtower recreated this container")
                return {
                    "success": True,
                    "method": "watchtower",
                    "message": tr("updater.watchtower_sent")
                }
            except Exception as ex:
                self._is_updating = False
                self.record_update_failed(ex)
                log_event(logger, logging.ERROR, "log_system.watchtower_trigger_failed", error=ex)
                raise RuntimeError(tr("updater.watchtower_error", error=repr(ex) if not str(ex) else ex))

        # 2. Se è montato il Docker Socket (/var/run/docker.sock)
        if self.is_docker_socket_available:
            self._is_updating = True
            self.record_update_requested("docker_socket", await self.running_image_tag())
            sock_path = settings.docker_socket_path
            log_event(logger, logging.INFO, "log_system.docker_socket_update_started", socket=sock_path)
            
            # Esegui in background il pull e il recreate
            asyncio.create_task(self._perform_docker_socket_update(sock_path))
            
            return {
                "success": True,
                "method": "docker_socket",
                "message": tr("updater.docker_started")
            }

        # 3. Modalità assistita se nessun metodo automatico è disponibile
        cli_cmd = get_runtime_info()["update_cli_command"]
        return {
            "success": False,
            "method": "manual",
            "message": tr("updater.manual_required", command=cli_cmd),
            "cli_command": cli_cmd
        }

    async def _perform_docker_socket_update(self, sock_path: str):
        """Esegue il pull della nuova immagine Docker e invia il comando di restart al Docker Daemon."""
        try:
            transport = httpx.AsyncHTTPTransport(uds=sock_path)
            async with httpx.AsyncClient(transport=transport, timeout=180.0, base_url="http://docker") as client:
                # 1. Pull immagine latest da Docker Hub
                pull_url = f"/images/create?fromImage={DOCKER_IMAGE}&tag={await self.running_image_tag()}"
                log_event(logger, logging.INFO, "log_system.docker_api_pull", url=pull_url)
                pull_resp = await client.post(pull_url)
                if pull_resp.status_code != 200:
                    log_event(logger, logging.ERROR, "log_system.docker_pull_failed", status=pull_resp.status_code, response=pull_resp.text)
                    self.record_update_failed(f"pull failed: HTTP {pull_resp.status_code}")
                    return

                log_event(logger, logging.INFO, "log_system.docker_pull_completed")
                await asyncio.sleep(2.0)
                
                # 2. Invia segnale di restart al container corrente
                hostname = os.getenv("HOSTNAME", "")
                if hostname:
                    try:
                        await client.post(f"/containers/{hostname}/restart?t=5")
                        log_event(logger, logging.INFO, "log_system.container_restarted", container=hostname)
                    except Exception as e:
                        log_event(logger, logging.WARNING, "log_system.container_restart_failed", error=e)
        except Exception as ex:
            self.record_update_failed(ex)
            log_event(logger, logging.ERROR, "log_system.docker_socket_update_failed", error=ex)
        finally:
            self._is_updating = False


updater_service = UpdaterService()
