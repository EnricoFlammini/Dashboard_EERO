"""The few things the shell asks Windows for: autostart, single instance, sleep, theme, WebView2, message box."""

import ctypes
import sys
import threading
import winreg
from pathlib import Path
from typing import Callable

from . import instance

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
THEME_KEY = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
WEBVIEW2_CLIENT = r"Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
APP_ID = "eeroDashboardDesktop"
SHOW_EVENT = f"Local\\{APP_ID}"
QUIT_EVENT = f"Local\\{APP_ID}.Quit"
# Longer than the 15 seconds a copy gives its own backend
TAKE_OVER_TIMEOUT = 20

_ERROR_ALREADY_EXISTS = 183
_INFINITE = 0xFFFFFFFF
_SM_SHUTTINGDOWN = 0x2000
_EVENT_MODIFY_STATE = 0x0002
_PROCESS_ACCESS = 0x00100000 | 0x1000 | 0x0001  # SYNCHRONIZE, QUERY_LIMITED_INFORMATION, TERMINATE
_DEVICE_NOTIFY_CALLBACK = 2
_PBT_APMRESUMEAUTOMATIC = 0x12

_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
_kernel32.CreateEventW.restype = ctypes.c_void_p
_kernel32.CreateEventW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_wchar_p]
_kernel32.CreateMutexW.restype = ctypes.c_void_p
_kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
_kernel32.SetEvent.argtypes = [ctypes.c_void_p]
_kernel32.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
_kernel32.OpenEventW.restype = ctypes.c_void_p
_kernel32.OpenEventW.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_wchar_p]
_kernel32.OpenProcess.restype = ctypes.c_void_p
_kernel32.OpenProcess.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
_kernel32.QueryFullProcessImageNameW.argtypes = [
    ctypes.c_void_p, ctypes.c_uint32, ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_uint32)]
_kernel32.TerminateProcess.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
_kernel32.CloseHandle.argtypes = [ctypes.c_void_p]

_PowerCallback = ctypes.WINFUNCTYPE(ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p)


class _PowerSubscription(ctypes.Structure):
    _fields_ = [("callback", _PowerCallback), ("context", ctypes.c_void_p)]


_power_subscription = None  # Windows keeps a pointer to it: it must live as long as the app


def _read_value(root, key: str, name: str):
    try:
        with winreg.OpenKey(root, key) as handle:
            return winreg.QueryValueEx(handle, name)[0]
    except OSError:
        return None


def claim_single_instance(folder: Path, on_second_launch: Callable[[], None], on_replaced: Callable[[], None]) -> bool:
    """
    False when another copy runs for this user and stays: it is told to show its window.

    A newer copy opened from another folder takes over instead: the running one quits (``on_replaced``) and this
    one goes on (see ``instance.py``). The events live as long as the process, so a crash leaves nothing behind.
    """
    mine = instance.current()
    show = _kernel32.CreateEventW(None, False, False, SHOW_EVENT)
    if ctypes.get_last_error() == _ERROR_ALREADY_EXISTS:
        running = instance.read(folder)
        if not (instance.should_take_over(mine, running) and _close_copy(running, folder)):
            _kernel32.SetEvent(show)
            return False

    # The installer looks for this mutex and asks to close the app before replacing its files
    _kernel32.CreateMutexW(None, False, APP_ID)
    replaced = _kernel32.CreateEventW(None, False, False, QUIT_EVENT)
    try:
        instance.write(folder, mine)
    except OSError:
        pass  # a later copy then cannot compare itself with this one, and shows this one

    for event, action in ((show, on_second_launch), (replaced, on_replaced)):
        threading.Thread(target=_on_event, args=(event, action), daemon=True).start()
    return True


def _on_event(event: int, action: Callable[[], None]) -> None:
    while _kernel32.WaitForSingleObject(event, _INFINITE) == 0:
        action()


def _close_copy(running: instance.Instance, folder: Path) -> bool:
    """
    Asks the running copy to quit and waits until it has gone.

    False when the process is not the recorded copy, or is a version too old to be asked.
    """
    process = _kernel32.OpenProcess(_PROCESS_ACCESS, False, running.pid)
    if not process:
        return False
    try:
        # Windows reuses process ids: never close a different program
        size = ctypes.c_uint32(32768)
        path = ctypes.create_unicode_buffer(size.value)
        if not _kernel32.QueryFullProcessImageNameW(process, 0, path, ctypes.byref(size)):
            return False
        if not instance.same_path(path.value, running.path):
            return False
        event = _kernel32.OpenEventW(_EVENT_MODIFY_STATE, False, QUIT_EVENT)
        if not event:
            return False
        _kernel32.SetEvent(event)
        _kernel32.CloseHandle(event)
        if _kernel32.WaitForSingleObject(process, TAKE_OVER_TIMEOUT * 1000) != 0:
            _kernel32.TerminateProcess(process, 1)  # its backend stops by itself once the app is gone
            if _kernel32.WaitForSingleObject(process, 5000) != 0:
                return False
            instance.wait_for_free_port(folder, 15)
        return True
    finally:
        _kernel32.CloseHandle(process)


def on_resume(action: Callable[[], None]) -> bool:
    """Calls ``action`` each time the PC wakes from sleep. False when Windows refuses the subscription."""
    global _power_subscription

    def changed(_context, kind, _setting) -> int:
        if kind == _PBT_APMRESUMEAUTOMATIC:
            action()
        return 0

    _power_subscription = _PowerSubscription(_PowerCallback(changed), None)
    handle = ctypes.c_void_p()
    register = ctypes.WinDLL("powrprof").PowerRegisterSuspendResumeNotification
    register.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
    return register(_DEVICE_NOTIFY_CALLBACK, ctypes.byref(_power_subscription), ctypes.byref(handle)) == 0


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


def main_screen_scale() -> float:
    """Physical pixels per logical pixel on the main screen: 1.5 at 150%."""
    return ctypes.windll.user32.GetDpiForSystem() / 96


def is_shutting_down() -> bool:
    """True while Windows is logging off or shutting down: the window must then really close."""
    return bool(ctypes.windll.user32.GetSystemMetrics(_SM_SHUTTINGDOWN))


def message_box(title: str, text: str) -> None:
    ctypes.windll.user32.MessageBoxW(None, text, title, 0x40)
