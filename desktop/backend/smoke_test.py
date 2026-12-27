"""CI smoke test for the desktop backend contract: startup, health, token, shutdown.

Starts ``launcher.py`` the way a shell does and checks, over real HTTP on loopback:
health answers without a token; everything else is refused without it and served with it;
the port is reused on the next launch; closing stdin stops the process.

Usage: ``python desktop/backend/smoke_test.py`` (needs the app requirements installed).
Uses a throwaway DATA_DIR, never ``./data``.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

LAUNCHER = Path(__file__).resolve().parent / "launcher.py"
TOKEN = "smoke-test-token"
STARTUP_TIMEOUT = 90
STOP_TIMEOUT = 20


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Lets the test see the 303 itself instead of following it."""

    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def get(url: str, headers: dict | None = None) -> tuple[int, dict, bytes]:
    """GET returning ``(status, headers, body)`` without raising on HTTP errors."""
    request = urllib.request.Request(url, headers=headers or {})
    try:
        with OPENER.open(request, timeout=10) as response:
            return response.status, {k.lower(): v for k, v in response.headers.items()}, response.read()
    except urllib.error.HTTPError as error:
        return error.code, {k.lower(): v for k, v in error.headers.items()}, error.read()


def backend_command() -> list[str]:
    """The launcher script, or the packaged binary named by ``EERO_BACKEND_EXECUTABLE`` (as the shells read it)."""
    packaged = os.environ.get("EERO_BACKEND_EXECUTABLE", "").strip()
    return [packaged] if packaged else [sys.executable, str(LAUNCHER)]


def launch(data_dir: str) -> tuple[subprocess.Popen, int]:
    """Starts the launcher and returns it with the port it announced."""
    env = {**os.environ, "DATA_DIR": data_dir, "EERO_DESKTOP_TOKEN": TOKEN}
    process = subprocess.Popen(
        [*backend_command(), "--exit-on-stdin-close"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, text=True,
    )
    deadline = time.time() + STARTUP_TIMEOUT
    port = None
    while time.time() < deadline and port is None:
        line = process.stdout.readline()
        if not line and process.poll() is not None:
            raise SystemExit("launcher exited before announcing a port")
        if line.startswith("EERO_DESKTOP_PORT="):
            port = int(line.strip().split("=", 1)[1])
    if port is None:
        process.kill()
        raise SystemExit("launcher did not announce a port in time")

    while time.time() < deadline:
        try:
            if get(f"http://127.0.0.1:{port}/api/health")[0] == 200:
                return process, port
        except OSError:
            pass
        time.sleep(0.5)
    process.kill()
    raise SystemExit("backend never became healthy")


def stop(process: subprocess.Popen) -> None:
    """Closes stdin (the shell-crashed path) and requires a prompt exit."""
    process.stdin.close()
    try:
        process.wait(timeout=STOP_TIMEOUT)
    except subprocess.TimeoutExpired:
        process.kill()
        raise SystemExit("backend did not stop after stdin closed")


def check(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")
    print(f"ok: {message}")


def main() -> int:
    with tempfile.TemporaryDirectory() as data_dir:
        process, port = launch(data_dir)
        base = f"http://127.0.0.1:{port}"
        try:
            status, _, body = get(f"{base}/api/health")
            check(status == 200 and json.loads(body).get("status") in ("healthy", "maintenance"), "health is public")
            check(get(f"{base}/api/devices")[0] == 403, "API refused without token")
            check(get(f"{base}/")[0] == 403, "UI refused without token")
            check(get(f"{base}/api/devices", {"X-Desktop-Token": "wrong"})[0] == 403, "wrong token refused")
            check(get(f"{base}/api/devices", {"X-Desktop-Token": TOKEN})[0] != 403, "header token accepted")

            status, headers, _ = get(f"{base}/?desktop_token={TOKEN}")
            cookie = headers.get("set-cookie", "")
            check(status == 303 and headers.get("location") == "/", "query token redirects to a clean URL")
            check("eero_desktop_token=" in cookie and "HttpOnly" in cookie, "token moved into an HttpOnly cookie")
            cookie_pair = cookie.split(";", 1)[0]
            check(get(f"{base}/", {"Cookie": cookie_pair})[0] == 200, "UI served with the cookie")
        finally:
            stop(process)

        process, second_port = launch(data_dir)
        try:
            check(second_port == port, "port reused on the next launch")
        finally:
            stop(process)
    print("desktop backend contract: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
