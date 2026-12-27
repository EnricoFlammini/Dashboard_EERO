"""Issue #123: package of the Home Assistant app and the rule that only Ingress may reach it."""
import os
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from app.main import app

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "deploy/home-assistant/eero_dashboard"


class IngressOnlyTests(unittest.IsolatedAsyncioTestCase):
    async def status(self, address, ingress_only="true"):
        transport = httpx.ASGITransport(app=app, client=(address, 5000))
        with patch.dict(os.environ, {"EERO_INGRESS_ONLY": ingress_only}):
            async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                return (await client.get("/api/health", headers={"X-Forwarded-For": "172.30.32.2"})).status_code

    async def test_only_ingress_and_the_healthcheck_are_served(self):
        self.assertEqual(await self.status("172.30.32.2"), 200)
        self.assertEqual(await self.status("127.0.0.1"), 200)
        self.assertEqual(await self.status("172.30.33.5"), 403)

    async def test_other_installations_are_not_restricted(self):
        self.assertEqual(await self.status("192.168.1.20", ingress_only=""), 200)


class PackageTests(unittest.TestCase):
    def test_port_matches_the_start_script(self):
        config = (PACKAGE / "config.yaml").read_text(encoding="utf-8")
        self.assertIn("ingress_port: 8000", config)
        self.assertIn("--port 8000", (PACKAGE / "run.sh").read_text(encoding="utf-8"))

    def test_entrypoint_prepares_the_configured_data_folder(self):
        self.assertIn('DATA="${DATA_DIR:-/app/data}"', (ROOT / "entrypoint.sh").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
