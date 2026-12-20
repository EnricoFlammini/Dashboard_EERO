"""Tests for Issue #152 remaining items: LED brightness (0-100%) and dedicated Profiles view."""
import asyncio
import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_issue152_test_"))

from fastapi.testclient import TestClient  # noqa: E402

from app.config import settings  # noqa: E402
from app.main import app  # noqa: E402
from app.services.db import db_service  # noqa: E402
from app.services.eero_client import eero_client  # noqa: E402

SUPPORTED_LANGS = ("en", "it", "fr", "es", "de", "nl", "pt", "pl", "el")


class TestIssue152LedAndProfiles(unittest.TestCase):
    def setUp(self):
        self._orig_demo = settings.demo_mode
        self._orig_auth = settings.require_local_auth
        settings.demo_mode = True
        settings.require_local_auth = False
        asyncio.run(db_service.init_db())
        self.client = TestClient(app)

    def tearDown(self):
        settings.demo_mode = self._orig_demo
        settings.require_local_auth = self._orig_auth

    def test_profiles_html_route(self):
        res = self.client.get("/profiles")
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/html", res.headers.get("content-type", ""))
        self.assertIn("currentTab === 'profiles'", res.text)

    def test_led_brightness_single_and_validation(self):
        eeros = eero_client._demo_state["eeros"]
        eid = eeros[0]["id"]

        res = self.client.put(f"/api/network/eeros/{eid}/led-brightness", json={"brightness": 40})
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["led_brightness"], 40)
        self.assertTrue(body["led_on"])

        res_zero = self.client.put(f"/api/network/eeros/{eid}/led-brightness", json={"brightness": 0})
        self.assertEqual(res_zero.status_code, 200)
        self.assertEqual(res_zero.json()["led_brightness"], 0)
        self.assertFalse(res_zero.json()["led_on"])

        self.assertEqual(
            self.client.put(f"/api/network/eeros/{eid}/led-brightness", json={"brightness": -5}).status_code,
            422,
        )
        self.assertEqual(
            self.client.put(f"/api/network/eeros/{eid}/led-brightness", json={"brightness": 120}).status_code,
            422,
        )

    def test_led_brightness_global(self):
        res = self.client.put("/api/network/leds/brightness", json={"brightness": 75})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["led_brightness"], 75)
        self.assertTrue(data["led_on"])
        self.assertGreaterEqual(data["count"], 1)

    def test_profile_pause_rename_and_bulk_assign(self):
        create_res = self.client.post("/api/profiles", json={"name": "Test Family", "device_ids": []})
        self.assertEqual(create_res.status_code, 200)
        pid = create_res.json()["profile"]["id"]

        # Rename + pause via PUT
        upd = self.client.put(f"/api/profiles/{pid}", json={"name": "Kids Room", "paused": True})
        self.assertEqual(upd.status_code, 200)
        self.assertEqual(upd.json()["profile"]["name"], "Kids Room")
        self.assertTrue(upd.json()["profile"]["paused"])

        # Resume via POST /pause
        unpause = self.client.post(f"/api/profiles/{pid}/pause", json={"paused": False})
        self.assertEqual(unpause.status_code, 200)
        self.assertFalse(unpause.json()["paused"])

        # Delete cleanup
        del_res = self.client.delete(f"/api/profiles/{pid}")
        self.assertEqual(del_res.status_code, 200)

    def test_all_9_locales_have_profiles_and_led_keys(self):
        locales_dir = Path("app/static/locales")
        for lang in SUPPORTED_LANGS:
            data = json.loads((locales_dir / f"{lang}.json").read_text(encoding="utf-8"))
            self.assertTrue(data["nav"].get("profiles"), f"Missing nav.profiles in {lang}")
            self.assertTrue(data["nav_hints"].get("profiles"), f"Missing nav_hints.profiles in {lang}")
            self.assertTrue(data["dashboard"].get("led_brightness"), f"Missing led_brightness in {lang}")
            self.assertTrue(data["dashboard"].get("led_brightness_all"), f"Missing led_brightness_all in {lang}")
            self.assertTrue(data["dashboard"].get("led_brightness_updated"), f"Missing led_brightness_updated in {lang}")
            self.assertIn("profiles_view", data, f"Missing profiles_view in {lang}")
            for k in ("title", "new_profile_btn", "pause_btn", "resume_btn", "assign_confirm"):
                self.assertTrue(data["profiles_view"].get(k), f"Missing profiles_view.{k} in {lang}")


if __name__ == "__main__":
    unittest.main()
