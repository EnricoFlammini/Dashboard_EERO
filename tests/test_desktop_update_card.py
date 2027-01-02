"""On the desktop apps the update card shows a download link, not Docker details (owner's decision, PR #218)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ("en", "it", "de", "fr", "es", "nl", "pt", "pl", "el")


class DesktopUpdateCardTests(unittest.TestCase):
    def test_every_language_has_the_download_text(self):
        for lang in LOCALES:
            data = json.loads((ROOT / "app/static/locales" / f"{lang}.json").read_text(encoding="utf-8"))
            self.assertTrue(data["update_modal"].get("desktop_download"), lang)
            self.assertTrue(data["settings_updates"].get("title_desktop"), lang)
            self.assertTrue(data["settings_updates"].get("subtitle_desktop"), lang)

    def test_english_wording_is_the_owners(self):
        data = json.loads((ROOT / "app/static/locales/en.json").read_text(encoding="utf-8"))
        self.assertEqual(data["update_modal"]["desktop_download"], "Download the new version from GitHub")

    def test_card_and_modal_hide_docker_parts_on_desktop(self):
        card = (ROOT / "app/templates/components/updates_section.html").read_text(encoding="utf-8")
        modal = (ROOT / "app/templates/modals/update_modal.html").read_text(encoding="utf-8")
        # the Docker socket box and the terminal command are hidden, the download link is shown
        self.assertIn('x-show="!isDesktopRuntime()"', card)
        self.assertIn('x-show="isDesktopRuntime()"', card)
        self.assertIn('x-show="!isDesktopRuntime()"', modal)
        self.assertIn('x-show="isDesktopRuntime()"', modal)
        self.assertEqual(card.count("update_modal.desktop_download"), 1)
        self.assertEqual(modal.count("update_modal.desktop_download"), 1)

    def test_the_helper_only_matches_the_desktop_environment(self):
        js = (ROOT / "app/static/js/modules/diagnostics.js").read_text(encoding="utf-8")
        self.assertIn("isDesktopRuntime()", js)
        self.assertIn("env === 'desktop'", js)


if __name__ == "__main__":
    unittest.main()
