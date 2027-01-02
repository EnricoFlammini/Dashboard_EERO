import os
import platform
import socket
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Tuple

from app.config import settings
from app.paths import get_bundle_root, is_frozen_bundle, is_running_in_container

PROJECT_ROOT = get_bundle_root()

VALID_ENVIRONMENTS = (
    "ha_addon",
    "kubernetes",
    "synology",
    "unraid",
    "docker",
    "desktop",
    "systemd",
    "pypi",
    "local",
)
CONTAINER_ENVIRONMENTS = ("ha_addon", "kubernetes", "synology", "unraid", "docker")

_UPDATE_CLI_COMMANDS: Dict[str, str] = {
    "docker": "docker compose pull && docker compose up -d",
    "kubernetes": "kubectl rollout restart deployment/eero-dashboard",
    "synology": "docker compose pull && docker compose up -d",
    "unraid": "Unraid WebUI -> Docker -> Check for Updates -> eero-dashboard -> Update",
    "ha_addon": "Home Assistant -> Settings -> Add-ons -> eero Dashboard -> Update",
    "systemd": "cd /opt/eero-dashboard && git pull && .venv/bin/pip install -r requirements.txt && sudo systemctl restart eero-dashboard",
    "pypi": "pipx upgrade eero-dashboard",
    "desktop": "https://github.com/EnricoFlammini/Dashboard_EERO/releases/latest",
    "local": "git pull && pip install -r requirements.txt",
}


def get_update_cli_command(environment: str) -> str:
    """Returns the environment-appropriate update command or instruction."""
    return _UPDATE_CLI_COMMANDS.get(environment, _UPDATE_CLI_COMMANDS["local"])


def _detect_environment(
    env: Optional[Mapping[str, str]] = None,
    frozen: Optional[bool] = None,
    module_file: Optional[Path] = None,
    in_container: Optional[bool] = None,
) -> str:
    """Classifies the host runtime across container, service, desktop, PyPI, and local modes."""
    cur_env = os.environ if env is None else env
    override = str(cur_env.get("EERO_RUNTIME") or cur_env.get("DASHBOARD_RUNTIME") or "").strip().lower()
    if override in VALID_ENVIRONMENTS:
        return override

    if cur_env.get("SUPERVISOR_TOKEN") or cur_env.get("HASSIO_TOKEN"):
        return "ha_addon"

    if cur_env.get("KUBERNETES_SERVICE_HOST"):
        return "kubernetes"

    container = is_running_in_container(cur_env) if in_container is None else in_container
    if container:
        data_dir = str(cur_env.get("DATA_DIR") or "")
        if cur_env.get("SYNOLOGY_DSM") or data_dir.startswith("/volume"):
            return "synology"
        if cur_env.get("UNRAID_VERSION") or data_dir.startswith("/mnt/user/appdata"):
            return "unraid"
        try:
            if in_container is None and Path("/etc/synoinfo.conf").exists():
                return "synology"
            if in_container is None and Path("/etc/unraid-version").exists():
                return "unraid"
        except OSError:
            pass
        return "docker"

    is_frozen = is_frozen_bundle() if frozen is None else frozen
    if is_frozen:
        return "desktop"

    if cur_env.get("INVOCATION_ID") or cur_env.get("JOURNAL_STREAM"):
        return "systemd"

    mod_path = Path(module_file if module_file is not None else __file__).resolve()
    parts = {p.lower() for p in mod_path.parts}
    pkg_root = mod_path.parents[2] if len(mod_path.parents) > 2 else mod_path.parent
    if ("site-packages" in parts or "dist-packages" in parts or "pipx" in parts) and not (pkg_root / ".git").exists():
        return "pypi"

    return "local"


def is_desktop_runtime() -> bool:
    """True inside the macOS or Windows desktop app (its launcher sets EERO_RUNTIME=desktop)."""
    return _detect_environment() == "desktop"


def _read_git_checkout(root: Path) -> Tuple[Optional[str], Optional[str]]:
    """Reads (branch, commit) straight from .git without shelling out to git."""
    git_dir = root / ".git"
    if git_dir.is_file():
        # Worktree or submodule: .git is a pointer file ("gitdir: <path>").
        pointer = git_dir.read_text(encoding="utf-8").strip()
        if not pointer.startswith("gitdir:"):
            return None, None
        git_dir = (root / pointer.split(":", 1)[1].strip()).resolve()
    head_file = git_dir / "HEAD"
    if not head_file.is_file():
        return None, None

    head = head_file.read_text(encoding="utf-8").strip()
    if not head.startswith("ref:"):
        return None, head[:12] or None

    ref = head.split(":", 1)[1].strip()
    branch = ref.removeprefix("refs/heads/")
    # Linked worktrees keep refs in the shared common dir.
    common_dir = git_dir
    commondir_file = git_dir / "commondir"
    if commondir_file.is_file():
        common_dir = (git_dir / commondir_file.read_text(encoding="utf-8").strip()).resolve()

    commit = None
    ref_file = common_dir / ref
    if ref_file.is_file():
        commit = ref_file.read_text(encoding="utf-8").strip()
    else:
        packed = common_dir / "packed-refs"
        if packed.is_file():
            for line in packed.read_text(encoding="utf-8").splitlines():
                parts = line.split(" ", 1)
                if len(parts) == 2 and parts[1] == ref:
                    commit = parts[0]
                    break
    return branch, (commit[:12] if commit else None)


def get_runtime_info() -> Dict[str, Any]:
    """Describes where this instance runs and which source branch it was built from."""
    env_name = _detect_environment()
    branch = os.getenv("GIT_BRANCH", "").strip() or None
    commit = os.getenv("GIT_COMMIT", "").strip()[:12] or None
    source = "build" if (branch or commit) else None

    if not source:
        try:
            branch, commit = _read_git_checkout(get_bundle_root())
        except OSError:
            branch, commit = None, None
        if branch or commit:
            source = "checkout"

    if not source and env_name in ("desktop", "pypi"):
        source = "bundle"

    return {
        "environment": env_name,
        "hostname": socket.gethostname(),
        "git_branch": branch,
        "git_commit": commit,
        "git_source": source,
        "app_version": settings.app_version,
        "build_number": settings.build_number,
        "python_version": platform.python_version(),
        "os": f"{platform.system()} {platform.machine()}".strip(),
        "data_dir": str(settings.data_path),
        "is_bundled": is_frozen_bundle(),
        "is_container": env_name in CONTAINER_ENVIRONMENTS,
        "update_cli_command": get_update_cli_command(env_name),
    }
