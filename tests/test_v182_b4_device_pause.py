"""v1.8.2 Build 4: device pause goes through the eero 2.3 API and is verified.

On a live session eero answers 200 OK to `PUT /2.2/.../devices/{id}` with `{"paused": true}`
but does not pause the device. The dashboard now tries `/2.3/` first, reads back `paused`,
and reports an error (no timer, no fake paused state) when eero does not confirm it.
"""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

import httpx
from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services.db import db_service
from app.services.eero_client import eero_client
from app.services.poller import background_poller
from app.services.timers import timed_action_service

NET = "9483337"
DEV_ID = "689fd43a6020"
DEV_MAC = "68:9f:d4:3a:60:20"


def _device():
    return {
        "id": DEV_ID,
        "mac": DEV_MAC,
        "url": f"/2.2/networks/{NET}/devices/{DEV_ID}",
        "nickname": "Echo Dot",
        "paused": False,
        "is_paused": False,
    }


class TestDevicePauseApi23(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self._orig = {
            "demo": settings.demo_mode,
            "auth": settings.require_local_auth,
            "token": eero_client.user_token,
            "net": eero_client.current_network_id,
            "http": eero_client._http_client,
            "devices": list(background_poller.cached_devices),
            "db": db_service.db_path,
        }
        self._tmpdir = tempfile.TemporaryDirectory()
        db_service.db_path = Path(self._tmpdir.name) / "b4.db"
        await db_service.init_db()
        settings.demo_mode = False
        settings.require_local_auth = False
        eero_client.user_token = "live_token_test"
        eero_client.current_network_id = NET
        self.device = _device()
        background_poller.cached_devices = [self.device]
        self.calls = []

    async def asyncTearDown(self):
        if eero_client._http_client is not None and eero_client._http_client is not self._orig["http"]:
            await eero_client._http_client.aclose()
        eero_client._http_client = self._orig["http"]
        settings.demo_mode = self._orig["demo"]
        settings.require_local_auth = self._orig["auth"]
        eero_client.user_token = self._orig["token"]
        eero_client.current_network_id = self._orig["net"]
        background_poller.cached_devices = self._orig["devices"]
        db_service.db_path = self._orig["db"]
        self._tmpdir.cleanup()

    def _install(self, handler):
        def wrapped(request: httpx.Request):
            self.calls.append((request.method, str(request.url), request.content.decode() or ""))
            return handler(request)
        eero_client._http_client = httpx.AsyncClient(transport=httpx.MockTransport(wrapped))

    async def test_pause_uses_api_23_and_sends_only_paused(self):
        def handler(request):
            if "/2.3/" in str(request.url) and request.method == "PUT":
                body = json.loads(request.content)
                return httpx.Response(200, json={"meta": {"code": 200}, "data": {"paused": body["paused"]}})
            return httpx.Response(404, json={"meta": {"code": 404}})
        self._install(handler)

        res = await eero_client.update_device(device_id=DEV_ID, paused=True)

        self.assertTrue(res["pause_confirmed"])
        self.assertIn(f"/2.3/networks/{NET}/devices/{DEV_ID}", res["url_used"])
        method, url, body = self.calls[0]
        self.assertEqual(method, "PUT")
        self.assertIn("/2.3/", url)
        self.assertEqual(json.loads(body), {"paused": True})
        self.assertTrue(self.device["paused"])

    async def test_200_without_applied_pause_is_reported_as_failure(self):
        # eero 2.2 behaviour seen on a real network: 200 OK, device stays unpaused.
        def handler(request):
            return httpx.Response(200, json={"meta": {"code": 200}, "data": {"paused": False}})
        self._install(handler)

        res = await eero_client.update_device(device_id=DEV_ID, paused=True)

        self.assertFalse(res["pause_confirmed"])
        self.assertFalse(res["cloud_synced"])
        self.assertFalse(self.device["paused"], "cache must not show a pause eero did not apply")
        self.assertTrue(all(json.loads(b) == {"paused": True} for m, _, b in self.calls if m == "PUT"))

    async def test_empty_response_is_confirmed_by_reading_back(self):
        state = {"paused": False}

        def handler(request):
            if "/2.3/" not in str(request.url):
                return httpx.Response(404)
            if request.method == "PUT":
                state["paused"] = json.loads(request.content)["paused"]
                return httpx.Response(204)
            return httpx.Response(200, json={"data": {"paused": state["paused"]}})
        self._install(handler)

        res = await eero_client.update_device(device_id=DEV_MAC, paused=True)

        self.assertTrue(res["pause_confirmed"])
        self.assertEqual([m for m, _, _ in self.calls][:2], ["PUT", "GET"])

    def test_endpoint_returns_502_and_sets_no_timer_when_not_confirmed(self):
        failed = {"status": "warning", "cloud_synced": False, "pause_confirmed": False, "last_error": "not applied"}
        with patch.object(eero_client, "update_device", AsyncMock(return_value=failed)):
            client = TestClient(app)
            r = client.post(f"/api/devices/{DEV_MAC}/pause", json={"paused": True, "preset": "1h"})
        self.assertEqual(r.status_code, 502, r.text)
        self.assertIn("not applied", r.json()["detail"])
        self.assertFalse(self.device["paused"])

        async def _timers():
            return await timed_action_service.list_active_timers()
        import asyncio
        timers = asyncio.run(_timers())
        self.assertFalse(timers.get("devices"))

    async def test_expired_pause_timer_is_kept_when_resume_not_confirmed(self):
        await timed_action_service.set_device_pause_timer(
            device_id=DEV_ID, mac=DEV_MAC, label="Echo Dot", duration_minutes=1,
        )
        failed = {"status": "warning", "cloud_synced": False, "pause_confirmed": False, "last_error": "not applied"}
        later = datetime.now(timezone.utc) + timedelta(minutes=5)
        with patch.object(eero_client, "update_device", AsyncMock(return_value=failed)):
            executed = await timed_action_service.process_due_timers(now_utc=later)
        self.assertEqual(executed[0]["status"], "error")
        timers = await timed_action_service.list_active_timers(now_utc=datetime.now(timezone.utc))
        self.assertTrue(timers.get("devices"), "timer must stay queued so the resume is retried")


if __name__ == "__main__":
    unittest.main()
