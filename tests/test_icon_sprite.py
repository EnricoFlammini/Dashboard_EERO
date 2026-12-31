"""Every icon used by the pages must exist once in the sprite; a missing one would render as an empty box."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "app" / "templates"
SPRITE = TEMPLATES / "components" / "icon_sprite.html"


class TestIconSprite(unittest.TestCase):
    def setUp(self):
        self.ids = re.findall(r'<symbol id="hm-([a-z-]+)"', SPRITE.read_text(encoding="utf-8"))

    def test_ids_are_unique(self):
        self.assertTrue(self.ids)
        self.assertEqual(len(self.ids), len(set(self.ids)))

    def test_template_references_exist(self):
        for path in TEMPLATES.rglob("*.html"):
            if path == SPRITE:
                continue
            names = re.findall(r"#hm-([a-z-]*[a-z])\b", path.read_text(encoding="utf-8"))
            self.assertEqual(set(names) - set(self.ids), set(), path.name)

    def test_dynamic_references_exist(self):
        js = (ROOT / "app/static/js/modules/devices.js").read_text(encoding="utf-8")
        body = js[js.index("getDeviceIconName(cat) {"):js.index("devices: [],")]
        names = re.findall(r"'((?:device|nav)-[a-z]+)'", body)
        self.assertGreater(len(names), 8)
        # Echo, wired and wireless nodes in the placement test (automations_section.html)
        self.assertEqual(set(names + ["device-speaker", "wired", "channel"]) - set(self.ids), set())

    def test_pages_include_the_sprite(self):
        for page in ("index.html", "kiosk.html"):
            self.assertIn("components/icon_sprite.html", (TEMPLATES / page).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
