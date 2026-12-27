"""The few things the shell asks Windows for: autostart, single instance, theme, WebView2, message box."""

import ctypes
import sys
import threading
import winreg
from typing import Callable

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
THEME_KEY = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
WEBVIEW2_CLIENT = r"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
APP_ID = "EeroDashboardDesktop"

_ERROR_ALREADY_EXISTS = 183
_INFINITE = 0xFFFFFFFF
_SM_SHUTTINGDOWN = 0x2000

_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_kernel32.CreateEventW.restype = ctypes.c_void_p
_kernel32.CreateEventW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_wchar_p]
_kernel32.CreateMutexW.restype = ctypes.c_void_p
_kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
_kernel32.SetEvent.argtypes = [ctypes.c_void_p]
_kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]


def _read_value(root, key: str, name: str):
    try:
        with winreg.OpenKey(root, key) as handle:
            return winreg.QueryValueEx(handle, name)[0]
    except OSError:
        return None


def claim_single_instance(on_second_launch: Callable[[], None]) -> bool:
    """
    False when the app already runs for this user: the running one is told to show its window.

    The event lives as long as the process, so nothing is left behind after a crash.
    """
    event = _kernel32.CreateEventW(None, False, False, f"Local\\{APP_ID}")
    already_running = ctypes.get_last_error() == _ERROR_ALREADY_EXISTS
    if already_running:
        _kernel32.SetEvent(event)
        return False

    # The installer looks for this mutex and asks to close the app before replacing its files
    _kernel32.CreateMutexW(None, False, APP_ID)

    def wait() -> None:
        while _kernel32.WaitForSingleObject(event, _INFINITE) == 0:
            on_second_launch()

    threading.Thread(target=wait, daemon=True).start()
    return True


def autostart_enabled() -> bool:
    return _read_value(winreg.HKEY_CURRENT_USER, RUN_KEY, APP_ID) is not None


def set_autostart(enabled: bool) -> None:
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        if enabled:
            winreg.SetValueEx(key, APP_ID, 0, winreg.REG_SZ, f'"{sys.executable}"')
        elif autostart_enabled():
            winreg.DeleteValue(key, APP_ID)


def taskbar_is_dark() -> bool:
    return not _read_value(winreg.HKEY_CURRENT_USER, THEME_KEY, "SystemUsesLightTheme")


def webview2_installed() -> bool:
    places = (
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\{WEBVIEW2_CLIENT}"),
        (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\{WEBVIEW2_CLIENT}"),
        (winreg.HKEY_CURRENT_USER, rf"Software\{WEBVIEW2_CLIENT}"),
    )
    return any(_read_value(root, key, "pv") not in (None, "", "0.0.0.0") for root, key in places)


def is_shutting_down() -> bool:
    """True while Windows is logging off or shutting down: the window must then really close."""
    return bool(ctypes.windll.user32.GetSystemMetrics(_SM_SHUTTINGDOWN))


def message_box(title: str, text: str) -> None:
    ctypes.windll.user32.MessageBoxW(None, text, title, 0x40)
