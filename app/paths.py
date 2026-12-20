"""Centralized multi-platform path resolution (Issue #118).

Handles:
- Source checkout / Docker execution
- Frozen bundles (PyInstaller ``sys.frozen`` / ``sys._MEIPASS``)
- OS-standard user/service data directories when ``DATA_DIR`` is not set
"""

import os
import sys
from pathlib import Path
from typing import Mapping, Optional

APP_DIR_NAME = "eero-dashboard"


def is_frozen_bundle() -> bool:
    """Returns True when running inside a PyInstaller (or compatible) frozen bundle."""
    return bool(getattr(sys, "frozen", False) and getattr(sys, "_MEIPASS", None))


def get_bundle_root() -> Path:
    """Returns the root directory containing bundled read-only resources."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass).resolve()
    return Path(__file__).resolve().parent.parent


def get_app_dir() -> Path:
    """Returns the ``app/`` package directory (inside ``sys._MEIPASS`` when bundled)."""
    if is_frozen_bundle():
        bundle_root = get_bundle_root()
        candidate = bundle_root / "app"
        return candidate if candidate.is_dir() else bundle_root
    return Path(__file__).resolve().parent


def get_static_dir() -> Path:
    return get_app_dir() / "static"


def get_templates_dir() -> Path:
    return get_app_dir() / "templates"


def get_locales_dir() -> Path:
    return get_app_dir() / "i18n_locales"


def get_resource_file(name: str) -> Optional[Path]:
    """Finds a bundled or repository-level file (e.g. ``BUILD_NUMBER``, ``changelog.md``)."""
    candidates = [
        get_bundle_root() / name,
        get_app_dir() / name,
        Path("/app") / name,
        Path(name),
    ]
    for path in candidates:
        try:
            if path.is_file():
                return path
        except OSError:
            continue
    return None


def is_running_in_container(env: Optional[Mapping[str, str]] = None) -> bool:
    """Best-effort detection of Docker, Podman, Kubernetes, or Home Assistant Add-on containers."""
    cur_env = os.environ if env is None else env
    if cur_env.get("KUBERNETES_SERVICE_HOST") or cur_env.get("SUPERVISOR_TOKEN") or cur_env.get("HASSIO_TOKEN"):
        return True
    try:
        if Path("/.dockerenv").exists() or Path("/run/.containerenv").exists():
            return True
    except OSError:
        pass
    try:
        cgroup = Path("/proc/1/cgroup").read_text(encoding="utf-8", errors="ignore")
        if any(marker in cgroup for marker in ("docker", "containerd", "kubepods", "libpod")):
            return True
    except OSError:
        pass
    return False


def get_default_data_dir(
    env: Optional[Mapping[str, str]] = None,
    platform_name: Optional[str] = None,
    cwd: Optional[Path] = None,
    is_container: Optional[bool] = None,
    frozen: Optional[bool] = None,
    home: Optional[Path] = None,
    var_lib_writable: Optional[bool] = None,
) -> Path:
    """Resolves the writable data directory for SQLite DB, session, and logs.

    Priority:
      1. Explicit ``DATA_DIR`` environment variable.
      2. Container defaults (``/data`` for Home Assistant Add-on, ``/app/data`` otherwise).
      3. Existing ``./data`` directory in source/local mode (backwards compatibility).
      4. OS-standard location:
         - Windows: ``%APPDATA%\\eero-dashboard``
         - macOS: ``~/Library/Application Support/eero-dashboard``
         - Linux/POSIX: ``/var/lib/eero-dashboard`` (under systemd when writable),
           ``$XDG_DATA_HOME/eero-dashboard``, or ``~/.local/share/eero-dashboard``
    """
    cur_env = os.environ if env is None else env
    plat = (platform_name if platform_name is not None else sys.platform).lower()
    cur_cwd = Path.cwd() if cwd is None else cwd
    cur_home = Path.home() if home is None else home
    is_frozen = is_frozen_bundle() if frozen is None else frozen
    in_container = is_running_in_container(cur_env) if is_container is None else is_container

    # 1. Explicit override
    explicit = str(cur_env.get("DATA_DIR") or "").strip()
    if explicit:
        expanded = os.path.expandvars(os.path.expanduser(explicit))
        return Path(expanded)

    # 2. Container runtimes
    if in_container:
        if cur_env.get("SUPERVISOR_TOKEN") or cur_env.get("HASSIO_TOKEN"):
            return Path("/data")
        return Path("/app/data")

    # 3. Backwards compatibility for existing local ./data directory (non-frozen only)
    if not is_frozen:
        local_data = cur_cwd / "data"
        try:
            if local_data.is_dir():
                return local_data
        except OSError:
            pass

    # 4. OS-standard directories
    if plat.startswith("win"):
        appdata = str(cur_env.get("APPDATA") or "").strip()
        if appdata:
            return Path(appdata) / APP_DIR_NAME
        return cur_home / "AppData" / "Roaming" / APP_DIR_NAME

    if plat == "darwin":
        return cur_home / "Library" / "Application Support" / APP_DIR_NAME

    # Linux / POSIX
    runtime_override = str(cur_env.get("EERO_RUNTIME") or cur_env.get("DASHBOARD_RUNTIME") or "").strip().lower()
    if cur_env.get("INVOCATION_ID") or cur_env.get("JOURNAL_STREAM") or runtime_override == "systemd":
        var_lib = Path("/var/lib") / APP_DIR_NAME
        if var_lib_writable is None:
            try:
                can_write = (var_lib.exists() and os.access(var_lib, os.W_OK)) or (
                    not var_lib.exists() and var_lib.parent.exists() and os.access(var_lib.parent, os.W_OK)
                )
            except OSError:
                can_write = False
        else:
            can_write = var_lib_writable
        if can_write:
            return var_lib

    xdg_data_home = str(cur_env.get("XDG_DATA_HOME") or "").strip()
    if xdg_data_home:
        return Path(os.path.expanduser(xdg_data_home)) / APP_DIR_NAME

    return cur_home / ".local" / "share" / APP_DIR_NAME
