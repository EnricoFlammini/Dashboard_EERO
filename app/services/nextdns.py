"""
Sincronizzazione dei nomi dei dispositivi verso NextDNS, come "Rewrites" del profilo (Issue #124).

API: https://docs.nextdns.io/api-reference/profiles/rewrites.md
L'indirizzo è fisso: la API Key non viene mai inviata altrove. Nel profilo la dashboard modifica solo i
record che ha creato lei (registro `managed`, come per Pi-hole): quelli dell'utente restano come sono.
"""
import ipaddress
import re
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import httpx

from app.i18n import tr

NEXTDNS_API_URL = "https://api.nextdns.io"
# NextDNS accetta 60 scritture al minuto per profilo: il resto passa alla sincronizzazione successiva
MAX_WRITES_PER_SYNC = 50
PROFILE_ID_RE = re.compile(r"^[A-Za-z0-9]{4,32}$")


def normalize_profile_id(value: Any) -> str:
    """Accetta l'ID o l'indirizzo della pagina del profilo (https://my.nextdns.io/abc123/setup)."""
    text = str(value or "").strip()
    match = re.search(r"my\.nextdns\.io/([A-Za-z0-9]+)", text)
    return match.group(1) if match else text


def _error_codes(resp: httpx.Response) -> List[str]:
    """NextDNS può rispondere 200 con un elenco `errors` quando rifiuta una modifica."""
    try:
        body = resp.json()
    except ValueError:
        return []
    errors = body.get("errors") if isinstance(body, dict) else None
    return [str(e.get("code") or "") for e in errors if isinstance(e, dict)] if isinstance(errors, list) else []


def _http_error(resp: httpx.Response) -> Optional[str]:
    """Messaggio per l'utente se la lettura del profilo è fallita, altrimenti None."""
    if resp.status_code in (401, 403):
        return tr("dns.nextdns_auth_failed")
    if resp.status_code == 404:
        return tr("dns.nextdns_profile_not_found")
    if resp.status_code == 429:
        return tr("dns.nextdns_rate_limited")
    if resp.status_code != 200 or _error_codes(resp):
        return tr("dns.nextdns_http_error", code=resp.status_code)
    return None


def _client(api_key: str) -> httpx.AsyncClient:
    # Nessun redirect: la chiave resta su api.nextdns.io
    return httpx.AsyncClient(timeout=10.0, headers={"X-Api-Key": api_key}, follow_redirects=False)


def _check_credentials(profile_id: str, api_key: str) -> Optional[str]:
    if not PROFILE_ID_RE.match(profile_id):
        return tr("dns.nextdns_profile_invalid")
    if not api_key:
        return tr("dns.nextdns_key_missing")
    return None


async def test_nextdns(profile_id: str, api_key: str) -> Dict[str, Any]:
    profile_id, api_key = normalize_profile_id(profile_id), str(api_key or "").strip()
    error = _check_credentials(profile_id, api_key)
    if error:
        return {"success": False, "message": error}
    try:
        async with _client(api_key) as client:
            resp = await client.get(f"{NEXTDNS_API_URL}/profiles/{profile_id}/rewrites")
        error = _http_error(resp)
        if error:
            return {"success": False, "message": error}
        count = len(resp.json().get("data") or [])
        return {"success": True, "normalized_url": NEXTDNS_API_URL, "message": tr("dns.nextdns_success", count=count)}
    except (httpx.HTTPError, ValueError) as e:
        return {"success": False, "message": tr("dns.nextdns_connection_error", error=str(e) or type(e).__name__)}


def build_targets(prepared_clients: List[Dict[str, Any]], zone: str) -> Dict[str, str]:
    """Nome completo -> IPv4 di ogni dispositivo. Con due dispositivi omonimi vale il primo."""
    targets: Dict[str, str] = {}
    for item in prepared_clients:
        ip, host = str(item.get("ip") or "").strip(), str(item.get("hostname") or "").strip().lower()
        try:
            ipaddress.IPv4Address(ip)
        except ValueError:
            continue
        if host:
            targets.setdefault(f"{host}.{zone}", ip)
    return targets


async def sync_nextdns(
    inst: Dict[str, Any],
    prepared_clients: List[Dict[str, Any]],
    managed: Dict[str, Any],
    find_obsolete: Callable[[Set[Tuple[str, str]], Dict[str, str], Dict[str, Any], datetime], Set[Tuple[str, str]]],
) -> Dict[str, Any]:
    """Allinea i Rewrites ai dispositivi. `managed` è il registro dei record creati dalla dashboard, aggiornato sul posto."""
    profile_id = normalize_profile_id(inst.get("username"))
    api_key = str(inst.get("token") or inst.get("password") or "").strip()
    error = _check_credentials(profile_id, api_key)
    if error:
        return {"success": False, "message": error}
    # Un nome senza dominio varrebbe su Internet intero: il dominio locale è obbligatorio
    zone = str(inst.get("zone") or "").strip().lower().strip(".") or "lan"
    targets = build_targets(prepared_clients, zone)
    url = f"{NEXTDNS_API_URL}/profiles/{profile_id}/rewrites"

    added = removed = failed = skipped = writes = 0
    stop_message: Optional[str] = None
    try:
        async with _client(api_key) as client:
            resp = await client.get(url)
            error = _http_error(resp)
            if error:
                return {"success": False, "message": error}
            ids: Dict[Tuple[str, str], str] = {}
            names: Dict[str, Set[str]] = {}
            for row in resp.json().get("data") or []:
                name, content = str(row.get("name") or "").lower(), str(row.get("content") or "").lower()
                ids[(content, name)] = str(row.get("id") or "")
                names.setdefault(name, set()).add(content)

            obsolete = find_obsolete(set(ids), targets, managed, datetime.now(timezone.utc))
            if inst.get("prune_stale_ips") is False:
                # Senza pulizia si tolgono solo i vecchi indirizzi dei dispositivi presenti
                obsolete = {(ip, name) for ip, name in obsolete if name in targets}

            for ip, name in sorted(obsolete):
                if writes >= MAX_WRITES_PER_SYNC:
                    break
                writes += 1
                resp = await client.delete(f"{url}/{ids[(ip, name)]}")
                if resp.status_code == 429:
                    stop_message = tr("dns.nextdns_rate_limited")
                    break
                if resp.status_code not in (200, 204, 404) or _error_codes(resp):
                    failed += 1
                    continue
                managed.pop(f"{ip} {name}", None)
                names[name].discard(ip)
                removed += 1

            missing = [(name, ip) for name, ip in sorted(targets.items()) if ip not in names.get(name, set())]
            in_place = len(targets) - len(missing)
            pending = 0
            for name, ip in missing:
                if names.get(name):
                    # Il nome ha già un'altra risposta: se è dell'utente non si tocca, se è nostra si riprova dopo averla tolta
                    skipped += 1
                    continue
                if stop_message or writes >= MAX_WRITES_PER_SYNC:
                    pending += 1
                    continue
                writes += 1
                resp = await client.post(url, json={"name": name, "content": ip})
                codes = _error_codes(resp)
                if resp.status_code == 429:
                    stop_message = tr("dns.nextdns_rate_limited")
                    pending += 1
                elif "listLimitExceeded" in codes:
                    stop_message = tr("dns.nextdns_list_full")
                    pending += 1
                elif resp.status_code not in (200, 201, 204) or codes:
                    failed += 1
                else:
                    managed[f"{ip} {name}"] = None
                    added += 1

            message = tr("dns.nextdns_sync_result", count=in_place + added, zone=zone, removed=removed, failed=failed)
            if skipped:
                message += " " + tr("dns.nextdns_sync_skipped", count=skipped)
            if stop_message:
                message += " " + stop_message
            if pending:
                message += " " + tr("dns.nextdns_sync_pending", count=pending)
            return {"success": failed == 0 and not stop_message, "added": added, "updated": in_place, "failed": failed, "message": message}
    except (httpx.HTTPError, ValueError) as e:
        return {"success": False, "message": tr("dns.nextdns_connection_error", error=str(e) or type(e).__name__)}
