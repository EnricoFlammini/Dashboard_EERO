"""
Escape closes dialogs, and early clicks don't bounce a signed-in user to /guests.

Verifies that:
1. The app root listens for Escape (window-wide) and calls closeTopDialog().
2. Every dialog in app/templates/modals/ is either closed by closeTopDialog() or deliberately
   exempt (first-run admin setup, the eero sign-in gate), so a new dialog can't silently miss it.
3. setTab() waits for the startup local-session check before treating the user as logged out.
"""
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..", "app")
MODALS_DIR = os.path.join(ROOT, "templates", "modals")

# Dialogs Escape must not dismiss: both are required steps with no X button.
EXEMPT = {"showAdminSetupModal"}


def _read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def _close_top_dialog_body():
    app_js = _read("static", "js", "app.js")
    match = re.search(r"closeTopDialog\(\)\s*\{(.*?)\n    \},", app_js, re.S)
    if not match:
        raise AssertionError("closeTopDialog() not found in app.js")
    return match.group(1)


class TestDialogEscapeClose(unittest.TestCase):
    def test_root_binds_escape_to_close_top_dialog(self):
        index = _read("templates", "index.html")
        self.assertRegex(index, r'<body[^>]*x-data="eeroApp"[^>]*@keydown\.escape\.window="closeTopDialog\(\)"')

    def test_every_modal_is_handled_or_exempt(self):
        handled = set(re.findall(r"\['(show\w+)'", _close_top_dialog_body()))
        missing = []
        for name in sorted(os.listdir(MODALS_DIR)):
            if not name.endswith(".html"):
                continue
            with open(os.path.join(MODALS_DIR, name), encoding="utf-8") as fh:
                html = fh.read()
            # The dialog's own flag sits on its root overlay, before the "fixed inset-0" backdrop class.
            root = html[: html.find("fixed inset-0")] if "fixed inset-0" in html else ""
            flag = re.search(r'x-show="(show\w+)"', root)
            if not flag:
                continue  # e.g. the eero sign-in gate, rendered with x-if and no X button
            if flag.group(1) not in handled | EXEMPT:
                missing.append(f"{name}: {flag.group(1)}")
        self.assertEqual(missing, [], "Dialogs Escape does not close: " + ", ".join(missing))

    def test_busy_dialogs_stay_open(self):
        body = _close_top_dialog_body()
        self.assertIn("if (!this.isTriggeringUpdate)", body)
        self.assertIn("if (!this.isClearingLogs)", body)

    def test_nested_dialogs_close_before_their_parent(self):
        order = re.findall(r"\['(show\w+)'", _close_top_dialog_body())
        self.assertLess(order.index("showUsageInfoModal"), order.index("showDeviceModal"))
        self.assertLess(order.index("showChangelogModal"), order.index("showAboutModal"))
        self.assertEqual(order[-1], "showMobileMenu")

    def test_set_tab_waits_for_startup_session_check(self):
        app_js = _read("static", "js", "app.js")
        self.assertIn("initialSessionCheck = this.checkLocalAuthSession();", app_js)
        set_tab = app_js[app_js.index("async setTab(tab, updateUrl = true) {"):]
        wait = set_tab.find("await initialSessionCheck")
        guard = set_tab.find("if (!this.currentUser && tab !== 'guests' && tab !== 'news')")
        self.assertNotEqual(wait, -1, "setTab() must await the startup session check")
        self.assertLess(wait, guard, "setTab() must wait before the logged-out guard")


if __name__ == "__main__":
    unittest.main()
