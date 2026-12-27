"""Issue #163: Internet outages are recorded by local checks, without relying on the eero cloud."""
import asyncio
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from app.services import outage_monitor as module
from app.services.db import db_service
from app.services.eero_client import eero_client
from app.services.outage_monitor import OutageMonitor, _connects, parse_targets
from app.services.poller import background_poller

GATEWAY = "192.168.4.1"


class TargetTests(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(len(parse_targets("")), 3)
        self.assertEqual(parse_targets("off"), [])
        self.assertEqual(
            parse_targets("1.1.1.1, 9.9.9.9:53, [2606:4700::1111]:80, 2606:4700::1111, 1.1.1.1:abc"),
            [("1.1.1.1", 443), ("9.9.9.9", 53), ("2606:4700::1111", 80), ("2606:4700::1111", 443)])


class ConnectionTests(unittest.IsolatedAsyncioTestCase):
    async def test_real_sockets(self):
        server = await asyncio.start_server(lambda r, w: w.close(), "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        self.assertTrue(await _connects("127.0.0.1", port))
        server.close()
        await server.wait_closed()
        self.assertFalse(await _connects("127.0.0.1", port))
        self.assertTrue(await _connects("127.0.0.1", port, refused_is_ok=True))


class OutageLogTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.internet, self.gateway = True, True
        self.clock = 0.0
        for target in (
            patch.object(db_service, "db_path", Path(tmp.name) / "test.db"),
            patch.object(type(eero_client), "is_demo_mode", False),
            patch.object(eero_client, "current_gateway_ip", GATEWAY),
            patch.object(type(eero_client), "is_authenticated", True),
            patch.object(eero_client, "current_network_id", "123"),
            patch.object(background_poller, "_last_successful_poll", None),
            patch.object(module, "_any_connects", self._any_connects),
            patch.object(module.time, "monotonic", lambda: self.clock),
        ):
            target.start()
            self.addCleanup(target.stop)
        await db_service.init_db()
        self.monitor = self._new_monitor()

    def _new_monitor(self):
        monitor = OutageMonitor()
        monitor.targets = [("1.1.1.1", 443)]
        return monitor

    async def _any_connects(self, targets, refused_is_ok=False):
        return self.gateway if targets[0][0] == GATEWAY else self.internet

    async def check(self, times=1, internet=None, gateway=None):
        self.internet = self.internet if internet is None else internet
        self.gateway = self.gateway if gateway is None else gateway
        for _ in range(times):
            self.clock += await self.monitor.check_once()

    async def outages(self):
        return await self.monitor.list_outages(30)

    async def test_outage_is_recorded_with_start_and_end(self):
        await self.check(internet=True)
        await self.check(times=3, internet=False)
        ongoing = await self.outages()
        self.assertEqual(len(ongoing), 1)
        self.assertIsNone(ongoing[0]["ended_at"])
        await self.check(internet=True)
        closed = (await self.outages())[0]
        self.assertIsNotNone(closed["ended_at"])
        self.assertEqual((closed["cause"], closed["end_estimated"]), ("internet", False))

    async def test_a_single_failed_check_is_not_an_outage(self):
        await self.check(internet=True)
        await self.check(internet=False)
        await self.check(internet=True)
        await self.check(internet=False)
        self.assertEqual(await self.outages(), [])

    async def test_checks_blocked_by_a_firewall_are_not_an_outage(self):
        await self.check(times=5, internet=False)
        self.assertEqual(await self.outages(), [])
        report = await self.monitor.get_report(30)
        self.assertEqual((report["status"], report["availability_percent"]), ("waiting", None))

    async def test_eero_cloud_answering_means_internet_works(self):
        await self.check(internet=True)
        self.internet = False
        for _ in range(4):
            background_poller._last_successful_poll = datetime.now(timezone.utc) + timedelta(seconds=1)
            await self.monitor.check_once()
        self.assertEqual(await self.outages(), [])

    async def test_poll_without_eero_login_does_not_hide_an_outage(self):
        await self.check(internet=True)
        self.internet = False
        with patch.object(type(eero_client), "is_authenticated", False):
            for _ in range(3):
                background_poller._last_successful_poll = datetime.now(timezone.utc) + timedelta(seconds=1)
                await self.monitor.check_once()
        self.assertEqual(len(await self.outages()), 1)

    async def test_home_network_problem_does_not_count_against_the_provider(self):
        await self.check(internet=True, gateway=True)
        await self.check(times=3, internet=False, gateway=False)
        await self.check(internet=True, gateway=True)
        self.assertEqual((await self.outages())[0]["cause"], "local_network")
        report = await self.monitor.get_report(30)
        self.assertEqual((report["outage_count"], report["downtime_seconds"]), (0, 0))
        self.assertEqual(len(report["outages"]), 1)

    async def test_silent_gateway_is_never_blamed(self):
        await self.check(internet=True, gateway=False)
        await self.check(times=3, internet=False)
        self.assertEqual((await self.outages())[0]["cause"], "internet")

    async def test_restart_during_an_outage_closes_it_at_the_last_failure(self):
        await self.check(internet=True)
        await self.check(times=3, internet=False)
        self.monitor = self._new_monitor()
        await self.monitor._close_interrupted_outages()
        outage = (await self.outages())[0]
        self.assertIsNotNone(outage["ended_at"])
        self.assertTrue(outage["end_estimated"])

    async def test_availability_uses_only_the_monitored_time(self):
        self.internet = True
        for _ in range(121):  # one hour of checks every 30 seconds
            await self.check()
        self.clock += 7200    # the host slept for two hours
        await self.check()
        await self.monitor._flush_monitored()
        start = datetime.now(timezone.utc) - timedelta(minutes=30)
        async with db_service.get_connection() as db:
            await db.execute(
                "INSERT INTO internet_outages (started_at, ended_at, last_down_at) VALUES (?, ?, ?);",
                (start.isoformat(), (start + timedelta(seconds=360)).isoformat(), start.isoformat()))
            await db.commit()
        report = await self.monitor.get_report(7)
        self.assertEqual(report["monitored_hours"], 1.0)
        self.assertAlmostEqual(report["availability_percent"], 90.0, places=1)
        self.assertEqual(report["longest_seconds"], 360)

    async def test_demo_mode_checks_nothing_and_shows_examples(self):
        with patch.object(type(eero_client), "is_demo_mode", True):
            await self.check(times=5, internet=False)
            report = await self.monitor.get_report(30)
        self.assertEqual((report["outage_count"], len(report["outages"])), (2, 3))
        self.assertEqual(await self.outages(), [])


if __name__ == "__main__":
    unittest.main()
