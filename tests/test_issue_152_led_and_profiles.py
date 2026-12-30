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

    def test_live_led_brightness_uses_led_action_and_not_bare_eero_put(self):
        from contextlib import asynccontextmanager
        from unittest.mock import patch

        class _FakeResp:
            def __init__(self, status_code, payload=None):
                self.status_code = status_code
                self._payload = payload or {}
                self.text = json.dumps(self._payload)

            def json(self):
                return self._payload

        calls = []

        class _FakeClient:
            async def put(self, url, json=None, headers=None):
                calls.append(("PUT", url, json))
                if len(calls) == 1 and json == {"led_brightness": 15}:
                    return _FakeResp(200, {"data": {"led_on": False, "led_brightness": 15}})
                return _FakeResp(200, {"data": {"led_on": True, "led_brightness": 15}})

            async def post(self, url, json=None, headers=None):
                calls.append(("POST", url, json))
                return _FakeResp(200, {"data": {}})

        @asynccontextmanager
        async def _fake_session():
            yield _FakeClient()

        orig_demo = settings.demo_mode
        orig_demo_active = eero_client._is_demo_active
        orig_tok = eero_client.user_token
        try:
            settings.demo_mode = False
            eero_client._is_demo_active = False
            eero_client.user_token = "live_test_token"
            with patch.object(eero_client, "_client_session", _fake_session):
                res_15 = asyncio.run(
                    eero_client.set_eero_led_brightness(
                        "11853450",
                        15,
                        node={"resources": {"led_action": "/2.2/eeros/11853450/led_action"}},
                    )
                )
            self.assertEqual(res_15["led_brightness"], 15)
            self.assertTrue(res_15["led_on"])
            self.assertEqual(calls[0], ("PUT", "https://api-user.e2ro.com/2.2/eeros/11853450/led_action", {"led_brightness": 15}))
            # Follow-up wake when cloud response explicitly says led_on: False
            self.assertEqual(calls[1], ("PUT", "https://api-user.e2ro.com/2.2/eeros/11853450/led_action", {"led_on": True}))

            calls.clear()
            with patch.object(eero_client, "_client_session", _fake_session):
                res_0 = asyncio.run(eero_client.set_eero_led_brightness("11853450", 0))
            self.assertEqual(res_0["led_brightness"], 0)
            self.assertFalse(res_0["led_on"])
            self.assertEqual(calls[0], ("PUT", "https://api-user.e2ro.com/2.2/eeros/11853450/led_action", {"led_on": False}))
        finally:
            settings.demo_mode = orig_demo
            eero_client._is_demo_active = orig_demo_active
            eero_client.user_token = orig_tok

    def test_set_all_leds_brightness_raises_when_all_nodes_fail(self):
        from unittest.mock import AsyncMock, patch

        sample_nodes = [{"id": "n1", "is_echo_node": False}, {"id": "n2", "is_echo_node": False}]
        with patch.object(eero_client, "get_eeros", AsyncMock(return_value=sample_nodes)), \
             patch.object(eero_client, "set_eero_led_brightness", AsyncMock(side_effect=RuntimeError("boom"))):
            with self.assertRaises(RuntimeError):
                asyncio.run(eero_client.set_all_leds_brightness(25))

    def test_led_brightness_endpoint_patches_poller_cache_in_place(self):
        from app.services.poller import background_poller

        eeros = eero_client._demo_state["eeros"]
        eid = str(eeros[0]["id"])
        orig_cached = background_poller.cached_eeros
        try:
            background_poller.cached_eeros = [
                {"id": eid, "name": "Gateway", "led_on": True, "led_brightness": 100, "is_echo_node": False},
                {"id": "echo_1", "name": "Echo", "led_on": False, "led_brightness": 0, "is_echo_node": True},
            ]
            res_one = self.client.put(f"/api/network/eeros/{eid}/led-brightness", json={"brightness": 35})
            self.assertEqual(res_one.status_code, 200)
            self.assertEqual(len(background_poller.cached_eeros), 2)
            self.assertEqual(background_poller.cached_eeros[0]["led_brightness"], 35)
            self.assertTrue(background_poller.cached_eeros[0]["led_on"])

            res_all = self.client.put("/api/network/leds/brightness", json={"brightness": 15})
            self.assertEqual(res_all.status_code, 200)
            self.assertEqual(len(background_poller.cached_eeros), 2)
            self.assertEqual(background_poller.cached_eeros[0]["led_brightness"], 15)
            self.assertEqual(background_poller.cached_eeros[1]["led_brightness"], 0)
        finally:
            background_poller.cached_eeros = orig_cached


    def test_single_node_led_resolves_resources_led_action_from_get_eeros_and_cache(self):
        from contextlib import asynccontextmanager
        from unittest.mock import AsyncMock, patch
        from app.services.poller import background_poller

        class _FakeResp:
            status_code = 200
            text = '{"data":{"led_on":true,"led_brightness":40}}'

            def json(self):
                return {"data": {"led_on": True, "led_brightness": 40}}

        calls = []

        class _FakeClient:
            async def put(self, url, json=None, headers=None):
                calls.append(("PUT", url, json))
                return _FakeResp()

            async def post(self, url, json=None, headers=None):
                calls.append(("POST", url, json))
                return _FakeResp()

        @asynccontextmanager
        async def _fake_session():
            yield _FakeClient()

        node_with_custom_url = {
            "id": "11853450",
            "serial": "SER123",
            "resources": {"led_action": "/2.2/eeros/11853450/led"},
        }
        orig_demo = settings.demo_mode
        orig_demo_active = eero_client._is_demo_active
        orig_tok = eero_client.user_token
        orig_cached = background_poller.cached_eeros
        try:
            settings.demo_mode = False
            eero_client._is_demo_active = False
            eero_client.user_token = "live_test_token"
            with patch.object(eero_client, "get_eeros", AsyncMock(return_value=[node_with_custom_url])), \
                 patch.object(eero_client, "_client_session", _fake_session):
                res = asyncio.run(eero_client.set_eero_led_brightness("11853450", 40))
            self.assertEqual(res["led_brightness"], 40)
            self.assertEqual(calls[0], ("PUT", "https://api-user.e2ro.com/2.2/eeros/11853450/led", {"led_brightness": 40}))

            # FastAPI route forwards cached node from background_poller.cached_eeros without extra get_eeros()
            calls.clear()
            background_poller.cached_eeros = [dict(node_with_custom_url)]
            with patch.object(eero_client, "set_eero_led_brightness", AsyncMock(return_value={"status": "success", "led_brightness": 55, "led_on": True})) as mock_set:
                api_res = self.client.put("/api/network/eeros/11853450/led-brightness", json={"brightness": 55})
            self.assertEqual(api_res.status_code, 200)
            mock_set.assert_awaited_once_with("11853450", 55, node=background_poller.cached_eeros[0])
        finally:
            settings.demo_mode = orig_demo
            eero_client._is_demo_active = orig_demo_active
            eero_client.user_token = orig_tok
            background_poller.cached_eeros = orig_cached


if __name__ == "__main__":
    unittest.main()
