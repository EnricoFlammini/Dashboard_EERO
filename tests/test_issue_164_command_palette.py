"""Issue #164: the Ctrl+K palette finds things and offers only what the user may do."""
import json
import re
import subprocess
import unittest
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"
SCRIPT = """
const { createPaletteModule } = require(process.argv[1]);
const allowed = JSON.parse(process.argv[2]);
const ran = [];
const app = Object.assign({
  currentUser: {}, currentTheme: 'dark', showMobileMenu: false,
  devices: [
    { mac: 'AA', nickname: 'Télé salon', ip: '192.168.4.20', manufacturer: 'LG' },
    { mac: 'BB', nickname: 'Phone', ip: '192.168.4.21', paused: true }
  ],
  eeros: [{ id: '1', name: 'Living eero' }, { id: '2', name: 'Living Echo', is_echo_node: true }],
  profiles: [{ id: 'p', name: 'Kids' }],
  t: (key, args) => key + (args ? ':' + Object.values(args).join() : ''),
  can: perm => allowed.includes(perm),
  settingsNavItems: () => [{ tab: 'users', label: 'nav.users', show: false }],
  setDevicePause: (d, on) => ran.push([d.mac, on]), $nextTick() {}
}, createPaletteModule());
global.document = { activeElement: null, getElementById: () => null };
app.openPalette();
const search = q => { app.paletteQuery = q; return app.paletteItems().map(i => i.id); };
const out = { empty: search(''), accent: search('tele'), maker: search('lg 4.20'), living: search('living'), kids: search('kids'), none: search('zzz') };
app.paletteQuery = 'phone';
const pause = app.paletteItems().find(i => i.id === 'pause-dev-BB');
out.label = pause && pause.label;
app.movePalette(-1); out.wrapped = app.paletteIndex === app.paletteItems().length - 1;
Promise.resolve(pause && app.runPaletteItem(pause)).then(() => { out.ran = ran; out.open = app.showCommandPalette; console.log(JSON.stringify(out)); });
"""


class CommandPaletteTests(unittest.TestCase):
    def run_palette(self, *permissions):
        res = subprocess.run(
            ["node", "-e", SCRIPT, str(STATIC / "js" / "modules" / "palette.js"), json.dumps(permissions)],
            capture_output=True, text=True, check=True,
        )
        return json.loads(res.stdout)

    def test_full_permissions(self):
        out = self.run_palette("view_profiles", "action_pause_devices", "action_edit_devices", "action_run_speedtest")
        self.assertIn("act-speedtest", out["empty"])
        self.assertNotIn("page-users", out["empty"])
        self.assertEqual(out["accent"][0], "dev-AA")
        self.assertIn("dev-AA", out["maker"])
        self.assertEqual(out["living"], ["node-1", "node-2", "find-node-1"])
        self.assertEqual(out["kids"], ["prof-p", "pause-prof-p"])
        self.assertEqual(out["none"], [])
        self.assertEqual(out["label"], "palette.resume:Phone")
        self.assertEqual(out["ran"], [["BB", False]])
        self.assertTrue(out["wrapped"])
        self.assertFalse(out["open"])

    def test_viewer_sees_no_actions_it_cannot_do(self):
        out = self.run_palette()
        self.assertNotIn("act-speedtest", out["empty"])
        self.assertNotIn("page-profiles", out["empty"])
        self.assertEqual(out["living"], ["node-1", "node-2"])
        self.assertEqual(out["kids"], [])
        self.assertNotIn("label", out)

    def test_settings_titles_exist_in_the_page(self):
        source = (STATIC / "js" / "modules" / "palette.js").read_text(encoding="utf-8")
        keys = re.findall(r"^    \['([a-z0-9_.]+)'", source, re.M)
        self.assertGreater(len(keys), 8)
        html = (STATIC.parent / "templates" / "components" / "automations_section.html").read_text(encoding="utf-8")
        for key in keys:
            self.assertIn(f"""x-text="t('{key}')\"""", html)


if __name__ == "__main__":
    unittest.main()
