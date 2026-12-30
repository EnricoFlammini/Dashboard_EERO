"""Which copy of the app stays when more than one is open. Same rule as the macOS app (``InstancePolicy.swift``)."""

import json
import os
import re
import socket
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

FILE_NAME = "instance.json"


@dataclass(frozen=True)
class Instance:
    pid: int
    path: str
    version: str
    build: str
    started: float

    def _rank(self) -> tuple:
        numbers = [int(part) for part in re.findall(r"\d+", self.version)]
        return numbers, int(self.build) if self.build.isdigit() else 0, self.started, self.pid

    def outranks(self, other: "Instance") -> bool:
        """The higher version stays, then the higher build, then the copy opened last."""
        return self._rank() > other._rank()

    def is_same_program(self, other: "Instance") -> bool:
        return same_path(self.path, other.path)


def same_path(first: str, second: str) -> bool:
    return os.path.normcase(os.path.realpath(first)) == os.path.normcase(os.path.realpath(second))


def app_version() -> tuple[str, str]:
    """Version and build of this copy: bundled files in the built app, the repo's own files from a checkout."""
    if getattr(sys, "frozen", False):
        root = Path(sys._MEIPASS)
        version = (root / "app-version.txt").read_text(encoding="utf-8").strip()
    else:
        root = Path(__file__).resolve().parents[3]
        found = re.search(r'__version__ = "([^"]+)"', (root / "app/__init__.py").read_text(encoding="utf-8"))
        version = found.group(1) if found else "0"
    return version, (root / "BUILD_NUMBER").read_text(encoding="utf-8").strip()


def current() -> Instance:
    version, build = app_version()
    return Instance(os.getpid(), sys.executable, version, build, time.time())


def read(folder: Path) -> Instance | None:
    """The copy that last claimed this data folder, or None when that is not known."""
    try:
        return Instance(**json.loads((folder / FILE_NAME).read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        return None


def write(folder: Path, instance: Instance) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / FILE_NAME).write_text(json.dumps(asdict(instance)), encoding="utf-8")


def wait_for_free_port(folder: Path, timeout: float) -> None:
    """Waits until the backend of a copy that was ended by force has let go of the port, which the next one reuses."""
    try:
        port = int(json.loads((folder / "desktop.json").read_text(encoding="utf-8"))["port"])
    except (OSError, ValueError, TypeError, KeyError):
        return
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
        except OSError:
            return
        time.sleep(0.2)


def should_take_over(mine: Instance, running: Instance | None) -> bool:
    """False: show the running copy instead. That is also the answer when the same program is opened twice."""
    return running is not None and not mine.is_same_program(running) and mine.outranks(running)
