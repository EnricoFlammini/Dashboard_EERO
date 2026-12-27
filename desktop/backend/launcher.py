"""Shared backend launcher for the native desktop shells (Issue #126 / #127).

Every desktop shell (macOS Swift, Windows pywebview) starts the dashboard through this
one entry point, so the contract between shell and backend lives in a single place:

- binds to 127.0.0.1 only;
- reuses the port chosen on first launch (the UI keeps its preferences in
  ``localStorage``, which is scoped to the origin, port included);
- requires the per-launch token the shell passes in ``EERO_DESKTOP_TOKEN``
  (enforced by ``app/services/desktop_token.py``);
- prints ``EERO_DESKTOP_PORT=<port>`` on stdout, then serves until SIGTERM/SIGINT or,
  with ``--exit-on-stdin-close``, until the shell's pipe closes (shell crashed or quit).

Run from a source checkout: ``python desktop/backend/launcher.py``.
PyInstaller bundles this same file (see ``desktop/backend/eero-dashboard.spec``).
"""

import argparse
import asyncio
import json
import os
import secrets
import socket
import sys
import threading
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

HOST = "127.0.0.1"
PORT_FILE_NAME = "desktop.json"


def resolve_data_dir() -> Path:
    """Returns the data directory, never the checkout's ./data unless DATA_DIR says so.

    A shell started from a source checkout would otherwise pick up (and write to) the
    developer's real ``./data``.
    """
    from app.paths import get_default_data_dir

    explicit = os.environ.get("DATA_DIR", "").strip()
    if explicit:
        return Path(os.path.expandvars(os.path.expanduser(explicit)))
    return get_default_data_dir(cwd=Path("/nonexistent-cwd"))


def port_is_free(port: int) -> bool:
    """True when nothing is listening on the loopback port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if sys.platform == "win32":
            # On Windows SO_REUSEADDR would let the probe share a port that is in use
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind((HOST, port))
        except OSError:
            return False
    return True


def pick_free_port() -> int:
    """Asks the OS for an unused loopback port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind((HOST, 0))
        return probe.getsockname()[1]


def choose_port(data_dir: Path, requested: int | None = None) -> tuple[int, bool]:
    """Returns ``(port, changed)``: the saved port when free, otherwise a new one that is saved.

    ``changed`` is True when a previously saved port was taken by another process, which
    resets the UI's browser-side preferences; the shell can tell the user.
    """
    port_file = data_dir / PORT_FILE_NAME
    saved: int | None = None
    try:
        saved = int(json.loads(port_file.read_text(encoding="utf-8")).get("port"))
    except (OSError, ValueError, TypeError, AttributeError):
        saved = None  # first launch, or an unreadable file: choose again

    wanted = requested or saved
    if wanted and port_is_free(wanted):
        port = wanted
    else:
        port = pick_free_port()
    changed = bool(saved) and port != saved

    if port != saved:
        data_dir.mkdir(parents=True, exist_ok=True)
        port_file.write_text(json.dumps({"port": port}), encoding="utf-8")
    return port, changed


def watch_stdin(server) -> None:
    """Stops the server when the shell's stdin pipe closes, so a crashed shell leaves no orphan."""

    def _watch() -> None:
        try:
            while sys.stdin.buffer.read(4096):
                pass
        except (OSError, ValueError):
            pass
        server.should_exit = True

    threading.Thread(target=_watch, name="stdin-watchdog", daemon=True).start()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Start the eero dashboard backend for a desktop shell.")
    parser.add_argument("--port", type=int, help="Force a port (default: saved port, else a free one).")
    parser.add_argument("--exit-on-stdin-close", action="store_true", help="Exit when stdin closes.")
    args = parser.parse_args(argv)

    data_dir = resolve_data_dir()
    os.environ["DATA_DIR"] = str(data_dir)
    os.environ.setdefault("EERO_RUNTIME", "desktop")
    if not os.environ.get("EERO_DESKTOP_TOKEN", "").strip():
        # Started by hand rather than by a shell: still never expose an open port.
        os.environ["EERO_DESKTOP_TOKEN"] = secrets.token_urlsafe(32)
        print(f"EERO_DESKTOP_TOKEN={os.environ['EERO_DESKTOP_TOKEN']}", flush=True)

    port, changed = choose_port(data_dir, args.port)
    # PORT_CHANGED first: the shell stops reading at the PORT line.
    if changed:
        print("EERO_DESKTOP_PORT_CHANGED=1", flush=True)
    print(f"EERO_DESKTOP_PORT={port}", flush=True)

    import uvicorn

    from app.main import app

    server = uvicorn.Server(uvicorn.Config(app, host=HOST, port=port, workers=1, log_level="info"))
    if args.exit_on_stdin_close:
        watch_stdin(server)
    if sys.platform == "win32":
        # The MQTT client needs a loop with add_reader(), which uvicorn's default (Proactor) lacks on Windows
        with asyncio.Runner(loop_factory=asyncio.SelectorEventLoop) as runner:
            runner.run(server.serve())
    else:
        server.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
