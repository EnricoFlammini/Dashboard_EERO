"""The per-launch desktop token gate (Issue #127): inert by default, strict when EERO_DESKTOP_TOKEN is set."""
import os
import unittest
from unittest import mock

import httpx

from app.main import app


class TestDesktopToken(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")

    async def asyncTearDown(self):
        await self.client.aclose()

    async def test_gate_is_off_without_the_variable(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("EERO_DESKTOP_TOKEN", None)
            self.assertEqual((await self.client.get("/api/health")).status_code, 200)

    async def test_health_public_everything_else_needs_token(self):
        with mock.patch.dict(os.environ, {"EERO_DESKTOP_TOKEN": "secret"}):
            self.assertEqual((await self.client.get("/api/health")).status_code, 200)
            self.assertEqual((await self.client.get("/api/devices")).status_code, 403)
            self.assertEqual((await self.client.get("/api/devices", headers={"X-Desktop-Token": "nope"})).status_code, 403)
            self.assertNotEqual((await self.client.get("/api/devices", headers={"X-Desktop-Token": "secret"})).status_code, 403)

    async def test_query_token_becomes_cookie_and_is_stripped(self):
        with mock.patch.dict(os.environ, {"EERO_DESKTOP_TOKEN": "secret"}):
            response = await self.client.get("/?desktop_token=secret&lang=it", follow_redirects=False)
            self.assertEqual(response.status_code, 303)
            self.assertEqual(response.headers["location"], "/?lang=it")
            self.assertIn("HttpOnly", response.headers["set-cookie"])

    async def test_query_token_not_accepted_on_post(self):
        with mock.patch.dict(os.environ, {"EERO_DESKTOP_TOKEN": "secret"}):
            response = await self.client.post("/api/devices?desktop_token=secret")
            self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
