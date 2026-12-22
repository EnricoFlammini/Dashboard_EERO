"""v1.8.2 Build 9: assigning a device to a profile reaches eero and is verified.

On a live session the dashboard used to save the profile only in its local database and call
eero endpoints that do not exist, so the dashboard showed devices in a profile (e.g. two in
"Filippo") while the eero app showed none. The assignment is now `PUT .../devices/{id}` with
`{"profile": <profile url>}` (2.3 first, then 2.2), counted only when eero reports the new
profile, and the profile list on a live session comes from eero alone.
"""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx

from app.config import settings
from app.services.db import db_service
from app.services.eero_client import eero_client

NET = "9483337"
DEV_ID = "689fd43a6020"
DEV_MAC = "68:9f:d4:3a:60:20"
PROF = "555"


def _device(profile=None):
    return {"id": DEV_ID, "mac": DEV_MAC, "url": f"/2.2/networks/{NET}/devices/{DEV_ID}", "nickname": "Tablet", "profile": profile}


class ProfileAssignLiveTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self._orig = (settings.demo_mode, eero_client.user_token, eero_client.current_network_id, eero_client._http_client, db_service.db_path)
        self._tmp = tempfile.TemporaryDirectory()
        db_service.db_path = Path(self._tmp.name) / "b9.db"
        await db_service.init_db()
        settings.demo_mode = False
        eero_client.user_token = "live_token_test"
        eero_client.current_network_id = NET
        self.calls = []
        self.applies_on = "2.3"

        def handler(request: httpx.Request):
            body = json.loads(request.content or b"null")
            self.calls.append((request.method, request.url.path, body))
            if request.method == "PUT":
                applied = f"/{self.applies_on}/" in request.url.path
                prof = body.get("profile") if applied else None
                return httpx.Response(200, json={"data": {**_device(), "profile": {"url": prof} if prof else None}})
            return httpx.Response(200, json={"data": _device()})

        eero_client._http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))

    async def asyncTearDown(self):
        await eero_client._http_client.aclose()
        settings.demo_mode, eero_client.user_token, eero_client.current_network_id, eero_client._http_client, db_service.db_path = self._orig
        self._tmp.cleanup()

    async def test_assignment_uses_device_put_on_23_and_is_confirmed(self):
        with patch.object(eero_client, "get_devices", AsyncMock(return_value=[_device()])):
            res = await eero_client.assign_device_to_profile(DEV_MAC, PROF)
        self.assertEqual(res["assigned_profile_id"], PROF)
        method, path, body = self.calls[0]
        self.assertEqual((method, path), ("PUT", f"/2.3/networks/{NET}/devices/{DEV_ID}"))
        self.assertEqual(body, {"profile": f"/2.2/networks/{NET}/profiles/{PROF}"})
        meta = await db_service.get_all_device_metadata()
        self.assertFalse(any((m or {}).get("profile_id") for m in meta.values()))

    async def test_unconfirmed_assignment_raises_and_saves_nothing(self):
        self.applies_on = "never"
        with patch.object(eero_client, "get_devices", AsyncMock(return_value=[_device()])):
            with self.assertRaises(ValueError):
                await eero_client.assign_device_to_profile(DEV_MAC, PROF)
        self.assertTrue(any("/2.2/" in p for _, p, _ in self.calls))
        meta = await db_service.get_all_device_metadata()
        self.assertFalse(any((m or {}).get("profile_id") for m in meta.values()))

    async def test_remove_sends_null_profile(self):
        self.applies_on = "2.3"
        with patch.object(eero_client, "get_devices", AsyncMock(return_value=[_device(profile={"url": f"/2.2/networks/{NET}/profiles/{PROF}"})])):
            await eero_client.assign_device_to_profile(DEV_MAC, None)
        self.assertEqual(self.calls[0][2], {"profile": None})

    async def test_live_profiles_ignore_stale_local_assignments(self):
        await db_service.upsert_device_metadata(mac_address=DEV_MAC, profile_id=PROF)
        eero_profiles = [{"url": f"/2.2/networks/{NET}/profiles/{PROF}", "name": "Filippo", "devices": []}]

        def handler(request: httpx.Request):
            if request.url.path.endswith("/profiles"):
                return httpx.Response(200, json={"data": eero_profiles})
            return httpx.Response(200, json={"data": []})

        await eero_client._http_client.aclose()
        eero_client._http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        with patch.object(eero_client, "get_devices", AsyncMock(return_value=[_device()])):
            profiles = await eero_client.get_profiles()
        filippo = next(p for p in profiles if p["id"] == PROF)
        self.assertEqual(filippo["devices"], [])
        self.assertEqual(filippo["device_count"], 0)

    async def test_live_profiles_use_device_profile_field(self):
        eero_profiles = [{"url": f"/2.2/networks/{NET}/profiles/{PROF}", "name": "Filippo"}]

        def handler(request: httpx.Request):
            if request.url.path.endswith("/profiles"):
                return httpx.Response(200, json={"data": eero_profiles})
            return httpx.Response(200, json={"data": []})

        await eero_client._http_client.aclose()
        eero_client._http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        dev = _device(profile={"url": f"/2.2/networks/{NET}/profiles/{PROF}", "name": "Filippo"})
        with patch.object(eero_client, "get_devices", AsyncMock(return_value=[dev])):
            profiles = await eero_client.get_profiles()
        filippo = next(p for p in profiles if p["id"] == PROF)
        self.assertEqual(filippo["device_count"], 1)


if __name__ == "__main__":
    unittest.main()
