"""Starts, watches and stops the dashboard backend through ``desktop/backend/launcher.py``."""

import os
import queue
import secrets
import subprocess
import sys
import threading
import time
from collections import deque
from pathlib import Path

from .status import StatusClient

STARTUP_TIMEOUT = 90
STOP_TIMEOUT = 15


class BackendError(Exception):
    pass


def backend_command() -> list[str]:
    """The bundled backend next to the app, or the launcher of this checkout."""
    override = os.environ.get("EERO_BACKEND_EXECUTABLE", "").strip()
    if override:
        command = [override]
    elif getattr(sys, "frozen", False):
        name = "eero-dashboard-backend" + (".exe" if sys.platform == "win32" else "")
        command = [str(Path(sys.executable).with_name(name))]
    else:
        command = [sys.executable, str(Path(__file__).resolve().parents[2] / "backend" / "launcher.py")]
    return [*command, "--exit-on-stdin-close"]


class CrashRestartPolicy:
    """Up to three automatic restarts; a backend that ran for a while earns a fresh allowance."""

    DELAYS = (1, 5, 15)
    STABLE_AFTER = 60

    def __init__(self):
        self._attempts = 0
        self._started_at: float | None = None

    def started(self) -> None:
        self._started_at = time.monotonic()

    def user_restarted(self) -> None:
        self._attempts = 0

    def next_delay(self) -> int | None:
        """Seconds to wait before the next restart, or None to give up."""
        if self._started_at is not None and time.monotonic() - self._started_at >= self.STABLE_AFTER:
            self._attempts = 0
        self._started_at = None
        if self._attempts >= len(self.DELAYS):
            return None
        self._attempts += 1
        return self.DELAYS[self._attempts - 1]


class Backend:
    def __init__(self, language: str):
        # One token for the life of the app, so the window's cookie survives a backend restart
        self.token = secrets.token_urlsafe(32)
        self.language = language
        self.port: int | None = None
        self.port_changed = False
        self.output: deque[str] = deque(maxlen=50)
        self._process: subprocess.Popen | None = None

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    @property
    def client(self) -> StatusClient:
        return StatusClient(self.base_url, self.token)

    def login_url(self, path: str = "/") -> str:
        """Page address that also hands over the token; the backend moves it into a cookie at once."""
        return f"{self.base_url}{path}?desktop_token={self.token}"

    def is_running(self) -> bool:
        return self._process is not None and self._process.poll() is None

    def start(self) -> None:
        """Starts the backend and returns once it answers. Raises BackendError when it does not come up."""
        env = {**os.environ, "EERO_DESKTOP_TOKEN": self.token, "PYTHONIOENCODING": "utf-8"}
        env.setdefault("DASHBOARD_LANG", self.language)
        self.output.clear()
        self.port_changed = False
        self._process = subprocess.Popen(
            backend_command(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        ports: queue.Queue = queue.Queue()
        threading.Thread(target=self._read_output, args=(self._process, ports), daemon=True).start()

        deadline = time.monotonic() + STARTUP_TIMEOUT
        try:
            port = ports.get(timeout=STARTUP_TIMEOUT)
        except queue.Empty:
            port = None
        if port is None:
            self._fail("The dashboard backend did not announce a port.")
        self.port = port
        while time.monotonic() < deadline:
            if self.client.health() is not None:
                return
            if not self.is_running():
                break
            time.sleep(0.3)
        self._fail("The dashboard backend did not become ready.")

    def _fail(self, reason: str) -> None:
        self.stop()
        raise BackendError("\n".join([reason, *list(self.output)[-10:]]))

    def _read_output(self, process: subprocess.Popen, ports: queue.Queue) -> None:
        # Keeps reading for the whole life of the process: a full pipe would block the backend
        for raw in process.stdout:
            line = raw.decode("utf-8", errors="replace").rstrip()
            if line == "EERO_DESKTOP_PORT_CHANGED=1":
                self.port_changed = True
            elif line.startswith("EERO_DESKTOP_PORT="):
                ports.put(int(line.split("=", 1)[1]))
            else:
                self.output.append(line)
        ports.put(None)

    def stop(self) -> None:
        """Closing stdin lets the backend finish cleanly; it is killed only if it does not."""
        process, self._process = self._process, None
        if process is None:
            return
        try:
            process.stdin.close()
        except OSError:
            pass
        try:
            process.wait(STOP_TIMEOUT)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
