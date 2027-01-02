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

from . import instance, system
from . import status as st
from .backend import Backend, BackendError, CrashRestartPolicy
from .notifier import PROBLEM, Notice, StatusNotifier
from .preferences import MIN_SIZE, Preferences
from .strings import DASHBOARD_LANGUAGES, Translator, windows_language

APP_NAME = "eero Dashboard"
PROJECT_URL = "https://github.com/EnricoFlammini/Dashboard_EERO"
CALM_POLL = 15
QUICK_POLL = 5
# After sleep, poll quickly for this long, so the icon catches up with the network
WAKE_SECONDS = 45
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
        self.preferences = Preferences.load(data_dir())
        self._minimized = False
        self.notifier = StatusNotifier()
        self._quick_until = 0.0
        self._browser_ready = False
        self.watches_sleep = False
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
            yield pystray.MenuItem(
                self.t("Notify on Status Changes"), lambda: self.toggle_notifications(),
                checked=lambda item: self.preferences.notify)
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

    def toggle_notifications(self) -> None:
        self.preferences.notify = not self.preferences.notify
        self.preferences.save(data_dir())
        self.tray.update_menu()

    def announce(self, notice: Notice | None) -> None:
        """Shows a notice from the notifier as a Windows notification next to the tray icon."""
        if notice is None or not self.preferences.notify:
            return
        def say(message: st.Message) -> str:
            text, values = message
            return self.t(text, **values)

        headline = say(notice.status.headline)
        if notice.kind == PROBLEM:
            message = "\n".join([headline, *[say(line) for line in notice.status.details[:1]]])
        else:
            message = f"{self.t('Back to normal')}: {headline}"
        self.tray.notify(message[:255], APP_NAME)

    def about(self) -> None:
        notice = self.t(
            "Independent open-source software. It is not affiliated with, endorsed by or sponsored by Amazon or eero. "
            "eero is a trademark of Amazon.com, Inc. or its affiliates.")
        copyright_line = self.t("Copyright © 2026 Enrico Flammini. Released under the MIT License.")
        # In a thread: the box would otherwise freeze the tray menu until it is closed
        threading.Thread(
            target=system.message_box, args=(APP_NAME, f"{version_text()}\n{copyright_line}\n\n{notice}\n\n{PROJECT_URL}"),
            daemon=True).start()

    # ------------------------------------------------------------------ window

    def on_closing(self) -> bool:
        """The close button only hides the window: Quit in the tray menu stops the app."""
        self._remember_window()
        if self.quitting.is_set() or system.is_shutting_down():
            return True
        self.window.hide()
        return False

    def _remember_window(self) -> None:
        """Runs on the window's own thread (``closing`` event), so it may read the native window."""
        try:
            form = self.window.native
            maximized = str(form.WindowState) == "Maximized"
            # RestoreBounds: the size to go back to from maximized or minimized
            bounds = form.Bounds if str(form.WindowState) == "Normal" else form.RestoreBounds
            scale = form._scale
            wanted = self.preferences
            wanted.width, wanted.height = int(bounds.Width / scale), int(bounds.Height / scale)
            wanted.x, wanted.y = int(bounds.X / scale), int(bounds.Y / scale)
            wanted.maximized = maximized
            if self._browser_ready:
                wanted.zoom = float(form.webview.ZoomFactor)
            wanted.save(data_dir())
        except Exception:
            traceback.print_exc()  # never keep the window from closing

    def _prepare_browser(self) -> None:
        """First page loaded: turn on the browser keys (zoom, reload, find) and bring back the zoom level."""
        if self._browser_ready:
            return
        self._browser_ready = True
        from System import Action  # .NET, available once pywebview runs

        view = self.window.native.webview

        def prepare() -> None:
            view.CoreWebView2.Settings.AreBrowserAcceleratorKeysEnabled = True
            view.ZoomFactor = self.preferences.zoom

        self.window.native.BeginInvoke(Action(prepare))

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

    def resumed(self) -> None:
        """The PC woke from sleep: look now, then keep looking quickly for a while."""
        self._quick_until = time.monotonic() + WAKE_SECONDS
        if self.backend.is_running():  # otherwise the loop is waiting on purpose, before a restart or for the user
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
                    gave_up = st.Status(st.DISCONNECTED, st.msg("Not connected"), [st.msg(text)])
                    self.set_status(gave_up)
                    # The one problem that will not fix itself: tell the user even though no reading reports it
                    self.announce(self.notifier.announce_problem(gave_up, notify=self.preferences.notify))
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
                reading = st.evaluate(*self.backend.client.read())
                self.set_status(reading)
                # Right after wake-up the network is often not back yet: hold a problem back for a moment
                self.announce(self.notifier.observe(
                    reading, notify=self.preferences.notify, hold_back=time.monotonic() < self._quick_until))
            quick = self.status.level == st.DISCONNECTED or time.monotonic() < self._quick_until
            self._sleep(QUICK_POLL if quick else CALM_POLL)

    def _sleep(self, seconds: float | None) -> None:
        """Waits, but returns at once on Quit or Restart Backend."""
        self._wake.wait(seconds)
        self._wake.clear()

    # ------------------------------------------------------------------ start

    def run(self, worker=None) -> None:
        worker = worker or self.run_backend
        self.watches_sleep = system.on_resume(self.resumed)
        if not system.webview2_installed():
            threading.Thread(target=worker, daemon=True).start()
            self.tray.run(setup=lambda icon: self._announce_browser(icon))
            return
        webview.settings["ALLOW_DOWNLOADS"] = True
        self.window = webview.create_window(
            APP_NAME, html=page(self.t("Starting…")), min_size=MIN_SIZE, hidden=True,
            **self.preferences.window_arguments(screens()))
        self.window.events.loaded += self._prepare_browser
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


def version_text() -> str:
    version, build = instance.app_version()
    return f"{APP_NAME} {version} (build {build})"


def screens() -> list[tuple[int, int, int, int]]:
    """Every screen in logical pixels, the main one first."""
    all_screens = webview.screens  # first: it makes the process DPI aware, which the scale depends on
    scale = system.main_screen_scale()
    found = [tuple(int(value / scale) for value in (s.x, s.y, s.width, s.height)) for s in all_screens]
    return sorted(found, key=lambda screen: screen[:2] != (0, 0))


def page(text: str, details: str = "") -> str:
    """Small local page for the moments when the web UI is not there."""
    block = f"<pre>{html.escape(details)}</pre>" if details else ""
    return (
        "<!doctype html><meta charset='utf-8'><style>:root{color-scheme:light dark}"
        "body{font:16px 'Segoe UI',sans-serif;margin:0;min-height:100vh;display:flex;flex-direction:column;"
        "align-items:center;justify-content:center}pre{max-width:90vw;overflow:auto;font-size:12px}</style>"
        f"<p>{html.escape(text)}</p>{block}")


def system_action(function):
    """A .NET delegate, to run ``function`` on the window's own thread."""
    from System import Action

    def run() -> None:
        function()

    return Action(run)


def check_shell(app: DesktopApp) -> dict:
    """Self-test of what the shell adds to the page: keys, zoom, wake-up polling, version."""
    result = {"watches_sleep": app.watches_sleep, "version": bool(version_text())}
    view = app.window.native.webview

    def read_and_zoom() -> None:
        result["browser_keys"] = bool(view.CoreWebView2.Settings.AreBrowserAcceleratorKeysEnabled)
        view.ZoomFactor = 1.25

    app.window.native.Invoke(system_action(read_and_zoom))
    app.resumed()
    result["polls_quickly_after_sleep"] = app._quick_until > time.monotonic()
    return result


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
        result["shell"] = check_shell(app)
        result.update(level=app.status.level, tray=bool(app.tray.visible), renderer=webview.renderer)
        app.window.native.Invoke(system_action(app.on_closing))
        result["hidden_on_close"] = not app.quitting.is_set()
        result["window_saved"] = json.loads((data_dir() / "window.json").read_text(encoding="utf-8"))
        result["ok"] = bool(
            result["health"] and result.get("page", {}).get("alpine") == "object" and not result["page"]["query"]
            and result["tray"] and result["renderer"] == "edgechromium" and all(result["shell"].values())
            and result["window_saved"]["width"] and result["window_saved"]["zoom"] == 1.25)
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
    if system.claim_single_instance(data_dir(), lambda: app.show_window(), app.quit):
        app.run()
    return 0
