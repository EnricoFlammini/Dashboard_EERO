"""Entry point of the Windows app: a tray icon that owns the backend, and a WebView2 window on the web UI."""

import argparse
import html
import json
import os
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path

import pystray
import webview
from PIL import Image

from . import status as st
from . import system
from .backend import Backend, BackendError, CrashRestartPolicy
from .strings import DASHBOARD_LANGUAGES, Translator, windows_language

APP_NAME = "eero Dashboard"
PROJECT_URL = "https://github.com/EnricoFlammini/Dashboard_EERO"
CALM_POLL = 15
QUICK_POLL = 5
# How long to wait for the first network data before deciding whether the window is needed
SETTLE_SECONDS = 20


def asset(name: str) -> Path:
    root = Path(getattr(sys, "_MEIPASS", "")) / "icons" if getattr(sys, "frozen", False) else (
        Path(__file__).resolve().parents[2] / "assets" / "icons")
    return root / name


def data_dir() -> Path:
    """Same folder as the backend's (app/paths.py)."""
    explicit = os.environ.get("DATA_DIR", "").strip()
    return Path(os.path.expandvars(explicit)) if explicit else Path(os.environ["APPDATA"]) / "eero-dashboard"


class DesktopApp:
    def __init__(self, language: str):
        self.t = Translator(language)
        self.backend = Backend(language if language in DASHBOARD_LANGUAGES else "en")
        self.policy = CrashRestartPolicy()
        self.status = st.STARTING
        self.window = None
        self.quitting = threading.Event()
        self._minimized = False
        self._last_error = ""
        self._wake = threading.Event()
        self._restart = threading.Event()
        self.tray = pystray.Icon(system.APP_ID, self._icon(), APP_NAME, self._menu())

    # ------------------------------------------------------------------ tray

    def _icon(self) -> Image.Image:
        theme = "dark" if system.taskbar_is_dark() else "light"
        return Image.open(asset(f"tray-{self.status.level}-{theme}-32.png"))

    def _menu(self) -> pystray.Menu:
        def lines():
            for index, (text, values) in enumerate([self.status.headline, *self.status.details]):
                yield pystray.MenuItem(("" if index == 0 else "   ") + self.t(text, **values), None, enabled=False)
            yield pystray.Menu.SEPARATOR
            yield pystray.MenuItem(self.t("Open Dashboard"), lambda: self.show_window(), default=True)
            yield pystray.MenuItem(self.t("Restart Backend"), lambda: self.restart_backend())
            yield pystray.MenuItem(self.t("Check for Updates"), lambda: self.show_window("/settings/updates"))
            yield pystray.MenuItem(
                self.t("Launch at Login"), lambda: system.set_autostart(not system.autostart_enabled()),
                checked=lambda item: system.autostart_enabled())
            yield pystray.Menu.SEPARATOR
            yield pystray.MenuItem(self.t("About"), lambda: self.about())
            yield pystray.MenuItem(self.t("Quit"), lambda: self.quit())

        return pystray.Menu(lines)

    def set_status(self, status: st.Status) -> None:
        self.status = status
        text, values = status.headline
        self.tray.icon = self._icon()
        # Windows cuts the tooltip at 128 characters
        self.tray.title = f"{APP_NAME}: {self.t(text, **values)}"[:127]
        self.tray.update_menu()

    def about(self) -> None:
        unofficial = self.t("Unofficial: not affiliated with or endorsed by Amazon eero.")
        # In a thread: the box would otherwise freeze the tray menu until it is closed
        threading.Thread(
            target=system.message_box, args=(APP_NAME, f"{unofficial}\n\n{PROJECT_URL}"), daemon=True).start()

    # ------------------------------------------------------------------ window

    def on_closing(self) -> bool:
        """The close button only hides the window: Quit in the tray menu stops the app."""
        if self.quitting.is_set() or system.is_shutting_down():
            return True
        self.window.hide()
        return False

    def show_window(self, path: str | None = None) -> None:
        if self.window is None:  # no WebView2: the default browser is the window
            if self.backend.is_running():
                webbrowser.open(self.backend.login_url(path or "/"))
            return
        if path and self.backend.is_running():
            self.window.load_url(self.backend.login_url(path))
        self.window.show()
        if self._minimized:  # not always: restoring would also shrink a maximized window
            self.window.restore()

    def show_problem(self, text: str, details: str = "") -> None:
        if self.window is None:
            system.message_box(APP_NAME, f"{text}\n\n{details}".strip())
            return
        self.window.load_html(page(text, details))
        self.show_window()

    # ------------------------------------------------------------------ backend

    def restart_backend(self) -> None:
        self.policy.user_restarted()
        self._restart.set()
        self._wake.set()

    def quit(self) -> None:
        self.quitting.set()
        self._wake.set()

    def _start_backend(self) -> bool:
        self.set_status(st.STARTING)
        try:
            self.backend.start()
        except (BackendError, OSError) as error:
            self.set_status(st.Status(
                st.DISCONNECTED, st.msg("Not connected"), [st.msg("The dashboard backend failed to start.")]))
            self._last_error = str(error)
            return False
        self.policy.started()
        self._last_error = ""
        if self.window is not None:
            self.window.load_url(self.backend.login_url())
        return True

    def _wait_for_first_status(self) -> tuple[dict | None, dict | str]:
        deadline = time.monotonic() + SETTLE_SECONDS
        while True:
            health, summary = self.backend.client.read()
            if st.is_settled(health, summary) or time.monotonic() > deadline or self.quitting.is_set():
                return health, summary
            time.sleep(1)

    def run_backend(self) -> None:
        """Worker thread: starts the backend, keeps the tray current, restarts the backend when it dies."""
        try:
            running = self._start_backend()
            if running:
                if self.backend.port_changed:
                    self.tray.notify(self.t(
                        "The port used last time is now taken by another app, so a new one was chosen. Display "
                        "preferences saved in the window (filters, view options) start fresh. Your eero data is "
                        "not affected.")[:255], APP_NAME)
                health, summary = self._wait_for_first_status()
                self.set_status(st.evaluate(health, summary))
                if st.window_needed(health, summary):
                    self.show_window()
            self._watch()
        except Exception:
            self.show_problem(self.t("The dashboard backend failed to start."), traceback.format_exc())
        finally:
            self.backend.stop()
            self.tray.stop()
            if self.window is not None:
                self.window.destroy()

    def _watch(self) -> None:
        while not self.quitting.is_set():
            if self._restart.is_set():
                self._restart.clear()
                self.backend.stop()
                self._start_backend()
            elif not self.backend.is_running():
                delay = self.policy.next_delay()
                if delay is None:
                    text = "The dashboard backend keeps stopping. Choose Restart Backend to try again."
                    self.set_status(st.Status(st.DISCONNECTED, st.msg("Not connected"), [st.msg(text)]))
                    self.show_problem(self.t(text), self._last_error or "\n".join(self.backend.output))
                    self._sleep(None)
                else:
                    self.set_status(st.Status(
                        st.DISCONNECTED, st.msg("Not connected"),
                        [st.msg("The dashboard backend stopped. Restarting it…")]))
                    self._sleep(delay)
                    if not self.quitting.is_set() and not self._restart.is_set():
                        self._start_backend()
                continue
            else:
                self.set_status(st.evaluate(*self.backend.client.read()))
            self._sleep(QUICK_POLL if self.status.level == st.DISCONNECTED else CALM_POLL)

    def _sleep(self, seconds: float | None) -> None:
        """Waits, but returns at once on Quit or Restart Backend."""
        self._wake.wait(seconds)
        self._wake.clear()

    # ------------------------------------------------------------------ start

    def run(self, worker=None) -> None:
        worker = worker or self.run_backend
        if not system.webview2_installed():
            threading.Thread(target=worker, daemon=True).start()
            self.tray.run(setup=lambda icon: self._announce_browser(icon))
            return
        webview.settings["ALLOW_DOWNLOADS"] = True
        self.window = webview.create_window(
            APP_NAME, html=page(self.t("Starting…")), width=1280, height=850, min_size=(480, 600), hidden=True)
        self.window.events.closing += self.on_closing
        self.window.events.minimized += lambda: setattr(self, "_minimized", True)
        self.window.events.restored += lambda: setattr(self, "_minimized", False)
        self.window.events.maximized += lambda: setattr(self, "_minimized", False)
        self.tray.run_detached()
        # Not private: the UI keeps its preferences in localStorage
        webview.start(worker, gui="edgechromium", private_mode=False, storage_path=str(data_dir() / "webview"),
                      icon=str(asset("app-icon.ico")))
        self.quit()

    def _announce_browser(self, icon) -> None:
        icon.visible = True
        icon.notify(self.t("Microsoft Edge WebView2 is not installed, so the dashboard opens in your browser."), APP_NAME)


def page(text: str, details: str = "") -> str:
    """Small local page for the moments when the web UI is not there."""
    block = f"<pre>{html.escape(details)}</pre>" if details else ""
    return (
        "<!doctype html><meta charset='utf-8'><style>:root{color-scheme:light dark}"
        "body{font:16px 'Segoe UI',sans-serif;margin:0;min-height:100vh;display:flex;flex-direction:column;"
        "align-items:center;justify-content:center}pre{max-width:90vw;overflow:auto;font-size:12px}</style>"
        f"<p>{html.escape(text)}</p>{block}")


def self_test(app: DesktopApp, report: Path) -> None:
    """
    CI check of the built app: backend up, page rendered in WebView2 with the token, tray icon alive.

    Writes a JSON report because a windowed program has no console.
    """
    result: dict = {"ok": False}
    try:
        app._start_backend()
        result["health"] = app.backend.client.health()
        app.show_window()
        script = "JSON.stringify({title: document.title, path: location.pathname, query: location.search, " \
                 "alpine: typeof Alpine, text: document.body.innerText.length})"
        for _ in range(60):
            time.sleep(1)
            try:
                result["page"] = json.loads(app.window.evaluate_js(script) or "{}")
            except Exception as error:
                result["page_error"] = str(error)
                continue
            if result["page"].get("alpine") == "object" and result["page"].get("text", 0) > 200:
                break
        app.set_status(st.evaluate(*app.backend.client.read()))
        result.update(level=app.status.level, tray=bool(app.tray.visible), renderer=webview.renderer)
        app.on_closing()
        result["hidden_on_close"] = not app.quitting.is_set()
        result["ok"] = bool(
            result["health"] and result.get("page", {}).get("alpine") == "object" and not result["page"]["query"]
            and result["tray"] and result["renderer"] == "edgechromium")
    except Exception:
        result["error"] = traceback.format_exc()
    finally:
        result["backend_output"] = list(app.backend.output)[-15:]
        app.quitting.set()
        app.backend.stop()
        report.write_text(json.dumps(result, indent=2), encoding="utf-8")
        app.tray.stop()
        app.window.destroy()


def main() -> int:
    parser = argparse.ArgumentParser(description=APP_NAME)
    parser.add_argument("--self-test", metavar="REPORT", help="Check the app, write a JSON report and exit.")
    args = parser.parse_args()

    app = DesktopApp(windows_language())
    if args.self_test:
        app.run(lambda: self_test(app, Path(args.self_test)))
        return 0
    if system.claim_single_instance(lambda: app.show_window()):
        app.run()
    return 0
