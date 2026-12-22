"""v1.8.2 Build 9: assigning a device to a profile reaches eero and is verified.

On a live session the dashboard used to save the profile only in its local database and call
eero endpoints that do not exist, so the dashboard showed devices in a profile (e.g. two in
"Filippo") while the eero app showed none. eero also ignores `{"profile": ...}` on the device
(seen in testing), so membership is changed on the profile: `PUT .../profiles/{id}` with the
whole `devices` list as `{"url": ...}` objects (2.3 first, then 2.2), counted only when eero
reports it back. The profile list on a live session comes from eero alone.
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
        other = f"/2.2/networks/{NET}/devices/otherdev"
        self.members = {PROF: [other], "777": []}

        def handler(request: httpx.Request):
            body = json.loads(request.content or b"null")
            path = request.url.path
            self.calls.append((request.method, path, body))
            if "/profiles/" in path:
                pid = path.rstrip("/").split("/")[-1]
                if request.method == "PUT" and f"/{self.applies_on}/" in path:
                    self.members[pid] = [d["url"] for d in body["devices"]]
                return httpx.Response(200, json={"data": {"url": f"/2.2/networks/{NET}/profiles/{pid}", "devices": [{"url": u} for u in self.members.get(pid, [])]}})
            # eero answers 200 to a device PUT but ignores `profile`
            return httpx.Response(200, json={"data": {**_device(), "profile": None}})

        eero_client._http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))

    async def asyncTearDown(self):
        await eero_client._http_client.aclose()
        settings.demo_mode, eero_client.user_token, eero_client.current_network_id, eero_client._http_client, db_service.db_path = self._orig
        self._tmp.cleanup()

    async def test_assignment_rewrites_the_profile_device_list_on_23(self):
        with patch.object(eero_client, "get_devices", AsyncMock(return_value=[_device()])):
            res = await eero_client.assign_device_to_profile(DEV_MAC, PROF)
        self.assertEqual(res["assigned_profile_id"], PROF)
        puts = [(p, b) for m, p, b in self.calls if m == "PUT"]
        self.assertEqual(puts[0][0], f"/2.3/networks/{NET}/profiles/{PROF}")
        self.assertEqual(puts[0][1], {"devices": [{"url": f"/2.2/networks/{NET}/devices/otherdev"}, {"url": f"/2.2/networks/{NET}/devices/{DEV_ID}"}]})
        self.assertIn(f"/2.2/networks/{NET}/devices/{DEV_ID}", self.members[PROF])
        meta = await db_service.get_all_device_metadata()
        self.assertFalse(any((m or {}).get("profile_id") for m in meta.values()))

    async def test_unconfirmed_assignment_raises_and_saves_nothing(self):
        self.applies_on = "never"
        with patch.object(eero_client, "get_devices", AsyncMock(return_value=[_device()])):
            with self.assertRaises(ValueError):
                await eero_client.assign_device_to_profile(DEV_MAC, PROF)
        paths = [p for m, p, _ in self.calls if m == "PUT"]
        self.assertIn(f"/2.2/networks/{NET}/profiles/{PROF}", paths)
        meta = await db_service.get_all_device_metadata()
        self.assertFalse(any((m or {}).get("profile_id") for m in meta.values()))

    async def test_remove_rewrites_the_current_profile_without_the_device(self):
        self.members[PROF].append(f"/2.2/networks/{NET}/devices/{DEV_ID}")
        dev = _device(profile={"url": f"/2.2/networks/{NET}/profiles/{PROF}"})
        with patch.object(eero_client, "get_devices", AsyncMock(return_value=[dev])):
            await eero_client.assign_device_to_profile(DEV_MAC, None)
        self.assertEqual(self.members[PROF], [f"/2.2/networks/{NET}/devices/otherdev"])

    async def test_never_rewrites_a_list_it_could_not_read(self):
        """The PUT replaces the whole list: an unreadable list must not be overwritten."""
        for data in ({"name": "Filippo"}, {"devices": None}, {"devices": [{"nickname": "no url"}]}):
            calls = []

            def handler(request: httpx.Request):
                calls.append((request.method, request.url.path))
                if "/profiles/" in request.url.path:
                    return httpx.Response(200, json={"data": data})
                return httpx.Response(200, json={"data": _device()})

            await eero_client._http_client.aclose()
            eero_client._http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
            with patch.object(eero_client, "get_devices", AsyncMock(return_value=[_device()])):
                with self.assertRaises(ValueError):
                    await eero_client.assign_device_to_profile(DEV_MAC, PROF)
            self.assertFalse([c for c in calls if c[0] == "PUT" and "/profiles/" in c[1]], data)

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
