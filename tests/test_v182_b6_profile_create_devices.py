"""v1.8.2 Build 6: creating a profile with devices on a live eero session.

eero answers 400 (`devices[0].url` required) when `POST /networks/{id}/profiles` carries
`devices` as plain strings. The profile is now created with its name only, then each
selected device is assigned through `assign_device_to_profile`, the bulk-assign path.
"""
import json
import unittest
from unittest.mock import AsyncMock, patch

import httpx

from app.config import settings
from app.services.eero_client import eero_client


class ProfileCreateWithDevicesTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self._orig = (settings.demo_mode, eero_client.user_token, eero_client.current_network_id, eero_client._http_client)
        settings.demo_mode = False
        eero_client.user_token = "live_token_test"
        eero_client.current_network_id = "9483337"
        self.posts = []

        def handler(request: httpx.Request):
            self.posts.append(json.loads(request.content or b"{}"))
            if "devices" in self.posts[-1]:
                return httpx.Response(400, json={"meta": {"code": 400, "error": "error.form.errors"}, "data": {"devices[0].url": "error.form.field.required"}})
            return httpx.Response(200, json={"data": {"url": "/2.2/networks/9483337/profiles/777", "name": self.posts[-1]["name"]}})
        eero_client._http_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))

    async def asyncTearDown(self):
        await eero_client._http_client.aclose()
        settings.demo_mode, eero_client.user_token, eero_client.current_network_id, eero_client._http_client = self._orig

    async def test_creates_profile_by_name_then_assigns_each_device(self):
        assign = AsyncMock(return_value={"status": "success"})
        with patch.object(eero_client, "assign_device_to_profile", assign):
            res = await eero_client.create_profile(name="test", device_ids=["aa:bb:cc:dd:ee:01", "aa:bb:cc:dd:ee:02"])
        self.assertEqual(self.posts, [{"name": "test"}])
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["profile"]["id"], "777")
        self.assertEqual(
            [c.kwargs for c in assign.await_args_list],
            [{"device_id_or_mac": "aa:bb:cc:dd:ee:01", "profile_id": "777"},
             {"device_id_or_mac": "aa:bb:cc:dd:ee:02", "profile_id": "777"}],
        )

    async def test_failed_assignment_keeps_profile_and_reports_device(self):
        assign = AsyncMock(side_effect=[{"status": "success"}, RuntimeError("eero 400")])
        with patch.object(eero_client, "assign_device_to_profile", assign):
            res = await eero_client.create_profile(name="test", device_ids=["d1", "d2"])
        self.assertEqual(res["status"], "warning")
        self.assertEqual(res["failed_device_ids"], ["d2"])
        self.assertEqual(res["profile"]["id"], "777")

    async def test_no_devices_creates_profile_only(self):
        assign = AsyncMock()
        with patch.object(eero_client, "assign_device_to_profile", assign):
            res = await eero_client.create_profile(name="solo", device_ids=[])
        self.assertEqual(res["status"], "success")
        assign.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
