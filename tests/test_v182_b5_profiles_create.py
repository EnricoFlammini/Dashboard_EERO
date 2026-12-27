"""v1.8.2 Build 5: the new-profile device chips call a method that exists.

The /profiles inline "New profile" form called toggleDeviceInNewProfile(), which no JS
module defines, so devices could not be picked while creating a profile.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "app" / "templates" / "components" / "profiles_section.html"
JS_DIR = ROOT / "app" / "static" / "js"


def _js_source() -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in JS_DIR.rglob("*.js") if "vendor" not in p.parts)


class ProfilesCreateTests(unittest.TestCase):
    def test_new_profile_chips_use_existing_toggle(self):
        html = TEMPLATE.read_text(encoding="utf-8")
        self.assertIn('@click="toggleNewProfileDeviceSelection(d)"', html)
        self.assertNotIn("toggleDeviceInNewProfile", html)
        self.assertRegex(_js_source(), r"\btoggleNewProfileDeviceSelection\s*\(device\)\s*\{")

    def test_every_click_handler_in_profiles_view_is_defined(self):
        html = TEMPLATE.read_text(encoding="utf-8")
        js = _js_source()
        handlers = set(re.findall(r'@click(?:\.\w+)*="\s*([A-Za-z_]\w*)\(', html))
        missing = sorted(h for h in handlers if not re.search(rf"\b{h}\s*\([^)]*\)\s*\{{", js))
        self.assertEqual(missing, [], f"@click handlers with no JS method: {missing}")


if __name__ == "__main__":
    unittest.main()
