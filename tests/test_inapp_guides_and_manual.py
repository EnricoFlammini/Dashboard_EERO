"""Tests for Block 4 (v1.8.1): contextual step-by-step guides and 17-chapter 9-language manual."""
import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_guides_test_"))

from app.routers.manual import load_manual_sections  # noqa: E402

SUPPORTED_LANGS = ("en", "it", "fr", "es", "de", "nl", "pt", "pl", "el")
REQUIRED_GUIDE_KEYS = (
    "show",
    "hide",
    "net_settings_title",
    "net_settings_intro",
    "net_settings_s1",
    "net_settings_s2",
    "net_settings_s3",
    "dns_title",
    "dns_intro",
    "dns_s1",
    "dns_s2",
    "dns_s3",
    "notifications_title",
    "notifications_intro",
    "notifications_s1",
    "notifications_s2",
    "notifications_s3",
    "mqtt_title",
    "mqtt_intro",
    "mqtt_s1",
    "mqtt_s2",
    "mqtt_s3",
    "schedules_title",
    "schedules_intro",
    "schedules_s1",
    "schedules_s2",
    "schedules_s3",
    "ipv6_title",
    "ipv6_intro",
    "ipv6_s1",
    "ipv6_s2",
    "ipv6_s3",
)


class TestInAppGuidesAndManual(unittest.TestCase):
    def test_all_9_locales_have_guides_section(self):
        locales_dir = Path("app/static/locales")
        for lang in SUPPORTED_LANGS:
            data = json.loads((locales_dir / f"{lang}.json").read_text(encoding="utf-8"))
            guides = data.get("guides", {})
            for key in REQUIRED_GUIDE_KEYS:
                self.assertTrue(guides.get(key), f"Missing guides.{key} in {lang}.json")

    def test_all_9_manuals_have_chapter_17(self):
        for lang in SUPPORTED_LANGS:
            sections = load_manual_sections(lang)
            self.assertGreaterEqual(len(sections), 17, f"Expected >= 17 manual chapters for {lang}")
            ids = [s.get("id") for s in sections]
            self.assertIn("kiosk-profiles-settings", ids, f"Missing chapter 17 in {lang} manual")
            ch17 = next(s for s in sections if s["id"] == "kiosk-profiles-settings")
            self.assertTrue(ch17["title"].strip())
            self.assertTrue(ch17["summary"].strip())
            self.assertTrue(ch17["content"].strip())


if __name__ == "__main__":
    unittest.main()
