"""Issue #220: on a phone the notifications panel must be laid out on the header, not on the bell button."""
import re
import unittest
from pathlib import Path

HEADER = Path(__file__).resolve().parent.parent / "app/templates/components/header.html"


class MobileAlertsPanelTests(unittest.TestCase):
    def test_panel_spans_the_screen_below_sm(self):
        html = HEADER.read_text(encoding="utf-8")
        wrapper = re.search(r'<div class="([^"]*)" x-data="{ openAlertsBell: false }"', html).group(1).split()
        self.assertIn("sm:relative", wrapper)
        self.assertNotIn("relative", wrapper)
        panel = re.search(r'x-show="openAlertsBell".*?class="([^"]*)"', html, re.S).group(1).split()
        self.assertIn("inset-x-3", panel)
        self.assertFalse([c for c in panel if re.fullmatch(r"w-\d+", c)])


if __name__ == "__main__":
    unittest.main()
