"""Statistics of the calls to the eero cloud: outcome per endpoint, without IDs."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from app.services import api_health as module
from app.services.api_health import ApiHealth, CountingClient, classify, normalize_endpoint
from app.services.db import db_service
from app.services.eero_client import eero_client

API = "https://api-user.e2ro.com/2.2"


class NormalizeTests(unittest.TestCase):
    def test_ids_are_never_kept(self):
        for url, expected in {
            f"{API}/networks/123456/devices/aabbccddeeff?x=1": "/networks/{id}/devices/{id}",
            f"{API}/networks/123456/devices/abcdefabcdef": "/networks/{id}/devices/{id}",
            f"{API}/networks/1/ipv6/firewall_rules/9a-Z": "/networks/{id}/ipv6/firewall_rules/{id}",
            f"{API}/account": "/account",
        }.items():
            self.assertEqual(normalize_endpoint(url), expected)

    def test_outcomes(self):
        self.assertEqual(
            [classify(s) for s in (200, 304, 400, 401, 404, 429, 503, None)],
            ["ok", "ok", "rejected", "auth", "rejected", "rate_limited", "server", "network"])


class ApiHealthTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = patch.object(db_service, "db_path", Path(tmp.name) / "test.db")
        patcher.start()
        self.addCleanup(patcher.stop)
        await db_service.init_db()
        self.health = ApiHealth()

    async def status_of(self, *codes, health=None):
        health = health or self.health
        for code in codes:
            health.record("GET", f"{API}/networks/1/eeros", code)
        return (await health.get_report(7))["endpoints"][0]["status"]

    async def test_working_endpoint_that_gets_refused_is_failing(self):
        self.assertEqual(await self.status_of(200, 404, 404), "errors")
        self.assertEqual(await self.status_of(404), "failing")
        self.assertEqual(await self.status_of(200), "errors")

    async def test_state_survives_a_restart(self):
        await self.status_of(200, 404, 404)
        restarted = ApiHealth()
        self.assertEqual(await self.status_of(404, health=restarted), "failing")
        report = await restarted.get_report(7)
        self.assertEqual((report["calls"], report["errors"], report["failing_count"]), (4, 3, 1))

    async def test_path_that_never_worked_is_not_a_fault(self):
        self.assertEqual(await self.status_of(404, 404, 404, 404), "unsupported")

    async def test_outage_or_expired_session_does_not_blame_the_endpoint(self):
        self.assertEqual(await self.status_of(200, 401, 401, 503, 503, 429, None, None), "errors")

    async def test_failed_write_keeps_the_counts(self):
        self.health.record("GET", f"{API}/account", 200)
        with patch.object(db_service, "get_connection", side_effect=RuntimeError("locked")):
            with self.assertRaises(RuntimeError):
                await self.health.flush()
        self.assertEqual((await self.health.get_report(7))["calls"], 1)

    async def test_client_counts_answers_and_network_errors(self):
        def handler(request):
            if request.url.path.endswith("/down"):
                raise httpx.ConnectError("no route", request=request)
            return httpx.Response(200 if request.url.path.endswith("/account") else 404)

        with patch.object(module, "api_health", self.health):
            async with CountingClient(transport=httpx.MockTransport(handler)) as client:
                await client.get(f"{API}/account")
                await client.put(f"{API}/networks/1")
                with self.assertRaises(httpx.ConnectError):
                    await client.get(f"{API}/down")
        report = await self.health.get_report(7)
        self.assertEqual((report["ok"], report["rejected"], report["network"]), (1, 1, 1))

    async def test_eero_client_uses_the_counting_client(self):
        with patch.object(eero_client, "_http_client", None):
            client = eero_client._get_client()
            self.assertIsInstance(client, CountingClient)
            await client.aclose()


if __name__ == "__main__":
    unittest.main()
