"""Regression tests for Issue #158: Settings accordion not opening in mobile drawer."""

from pathlib import Path
import re
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parent.parent
APP_JS = ROOT / "app" / "static" / "js" / "app.js"
MOBILE_DRAWER = ROOT / "app" / "templates" / "modals" / "mobile_drawer.html"


def _extract_toggle_settings_menu(source: str) -> str:
    match = re.search(
        r"(toggleSettingsMenu\(ev\)\s*\{.*?\n    \}),",
        source,
        re.DOTALL,
    )
    if not match:
        raise AssertionError("Could not find toggleSettingsMenu(ev) in app/static/js/app.js")
    return match.group(1)


class TestIssue158MobileSettings(unittest.TestCase):
    def test_mobile_drawer_settings_button_and_submenu(self) -> None:
        html = MOBILE_DRAWER.read_text(encoding="utf-8")
        self.assertIn('@click="toggleSettingsMenu()"', html)
        self.assertIn(':aria-expanded="settingsExpanded"', html)
        self.assertIn('type="button"', html)
        self.assertIn('x-show="settingsExpanded"', html)

    def test_toggle_settings_menu_behavior(self) -> None:
        if shutil.which("node") is None:
            self.fail("node is required to execute toggleSettingsMenu behavioral tests")

        method_src = _extract_toggle_settings_menu(APP_JS.read_text(encoding="utf-8"))
        js_harness = f"""
const assert = require('assert');

function makeComponent(overrides, isMobileViewport) {{
  global.window = {{
    innerHeight: isMobileViewport ? 844 : 1024,
    matchMedia: (q) => ({{ matches: isMobileViewport && q.includes('max-width: 767px') }})
  }};
  const calls = [];
  const comp = {{
    sidebarCollapsed: false,
    showMobileMenu: false,
    settingsExpanded: false,
    settingsFlyout: false,
    settingsFlyoutTop: 0,
    isSettingsTab() {{ return false; }},
    setTab(tab) {{ calls.push(tab); }},
    {method_src},
    ...overrides
  }};
  return {{ comp, calls }};
}}

// 1 & 2: Mobile drawer open (sidebarCollapsed true): expands/collapses accordion without flyout or setTab
{{
  const {{ comp, calls }} = makeComponent({{ showMobileMenu: true, sidebarCollapsed: true }}, true);
  comp.toggleSettingsMenu({{}});
  assert.strictEqual(comp.settingsExpanded, true, 'Mobile 1st click should expand accordion');
  assert.strictEqual(comp.settingsFlyout, false, 'Mobile 1st click must not open desktop flyout');
  assert.deepStrictEqual(calls, [], 'Mobile click must not call setTab (would close drawer)');

  comp.toggleSettingsMenu({{}});
  assert.strictEqual(comp.settingsExpanded, false, 'Mobile 2nd click should collapse accordion');
  assert.strictEqual(comp.settingsFlyout, false, 'Mobile 2nd click must keep flyout closed');
  assert.deepStrictEqual(calls, [], 'Mobile 2nd click must not call setTab');
}}

// 3: Tablet / iPad collapsed desktop sidebar (>= 768px, drawer closed): opens flyout without toggling accordion
{{
  const {{ comp, calls }} = makeComponent({{ showMobileMenu: false, sidebarCollapsed: true }}, false);
  comp.toggleSettingsMenu({{ currentTarget: {{ getBoundingClientRect: () => ({{ top: 240 }}) }} }});
  assert.strictEqual(comp.settingsFlyout, true, 'Collapsed tablet/desktop sidebar should open flyout');
  assert.strictEqual(comp.settingsExpanded, false, 'Collapsed tablet/desktop sidebar should not toggle accordion');
  assert.deepStrictEqual(calls, [], 'Flyout toggle must not call setTab');
}}

// 4: Expanded desktop sidebar (>= 768px, drawer closed): expands accordion and navigates to settings-controls
{{
  const {{ comp, calls }} = makeComponent({{ showMobileMenu: false, sidebarCollapsed: false }}, false);
  comp.toggleSettingsMenu({{}});
  assert.strictEqual(comp.settingsExpanded, true, 'Expanded desktop sidebar should expand accordion');
  assert.strictEqual(comp.settingsFlyout, false, 'Expanded desktop sidebar should not open flyout');
  assert.deepStrictEqual(calls, ['settings-controls'], 'Expanded desktop sidebar should open settings-controls');
}}

console.log('ISSUE_158_TESTS_OK');
"""
        proc = subprocess.run(
            ["node", "-e", js_harness],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"node harness failed:\nSTDOUT:{proc.stdout}\nSTDERR:{proc.stderr}")
        self.assertIn("ISSUE_158_TESTS_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
