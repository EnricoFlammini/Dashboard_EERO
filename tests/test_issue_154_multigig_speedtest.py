"""Regression tests for Issue #154: legitimate multi-gigabit speed tests (> 2 Gbps)."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import aiosqlite

from app.config import settings
from app.services.db import DBService, db_service
from app.services.eero_client import eero_client
from app.services.poller import BackgroundPoller
from app.services.speedtest_service import speedtest_service


class TestIssue154MultigigSpeedtest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self._tmp_dir = tempfile.TemporaryDirectory()
        self._orig_db_path = db_service.db_path
        db_service.db_path = str(Path(self._tmp_dir.name) / "test_154.db")
        await db_service.init_db()

        self._orig_demo_mode = settings.demo_mode
        self._orig_token = eero_client.user_token
        self._orig_saved_token = eero_client.saved_live_token
        self._orig_demo_flag = eero_client._is_demo_active
        self._orig_net_id = eero_client.current_network_id
        self._orig_last_result = speedtest_service.last_result

    async def asyncTearDown(self):
        settings.demo_mode = self._orig_demo_mode
        eero_client.user_token = self._orig_token
        eero_client.saved_live_token = self._orig_saved_token
        eero_client._is_demo_active = self._orig_demo_flag
        eero_client.current_network_id = self._orig_net_id
        speedtest_service.last_result = self._orig_last_result
        db_service.db_path = self._orig_db_path
        self._tmp_dir.cleanup()

    async def test_speedtest_service_persists_all_speeds_only_for_live_sessions(self):
        speeds = [1000.0, 1999.0, 2000.0, 2001.0, 2460.8, 5000.0, 10000.0]

        for idx, down_mbps in enumerate(speeds):
            with self.subTest(mode="live", down_mbps=down_mbps):
                settings.demo_mode = False
                eero_client._is_demo_active = False
                eero_client.user_token = "live_token_melita_2500"
                eero_client.current_network_id = "net_melita_01"

                ts_after = f"2026-12-08T04:23:{10 + idx:02d}Z"
                with patch.object(
                    eero_client,
                    "get_network_details",
                    new=AsyncMock(
                        side_effect=[
                            {"isp": "Melita, Malta", "speedtest": {"timestamp": f"2026-12-08T04:20:{idx:02d}Z"}},
                            {
                                "isp": "Melita, Malta",
                                "speedtest": {
                                    "download_mbps": down_mbps,
                                    "upload_mbps": 108.3,
                                    "ping_ms": 9.4,
                                    "jitter": 1.2,
                                    "timestamp": ts_after,
                                },
                            },
                        ]
                    ),
                ), patch.object(
                    eero_client,
                    "trigger_eero_speedtest",
                    new=AsyncMock(return_value={"status": "started"}),
                ), patch("app.services.speedtest_service.asyncio.sleep", new=AsyncMock()):
                    res = await speedtest_service.run_speedtest()

                self.assertGreater(res["id"], 0)
                self.assertEqual(res["download_mbps"], down_mbps)

        rows = await db_service.get_speedtests(limit=50)
        persisted_downs = sorted(float(r["download_mbps"]) for r in rows)
        self.assertEqual(persisted_downs, sorted(speeds))

        # Demo mode must never persist into SQLite regardless of speed
        for down_mbps in speeds:
            with self.subTest(mode="demo", down_mbps=down_mbps):
                settings.demo_mode = True
                eero_client._is_demo_active = True
                eero_client.user_token = "demo_token_session"
                eero_client.current_network_id = "network_demo_mesh_01"

                with patch.object(
                    speedtest_service,
                    "_run_synthetic_speedtest",
                    new=AsyncMock(return_value=(down_mbps, 108.3, 9.0, 1.0, "Demo ISP")),
                ), patch("app.services.speedtest_service.asyncio.sleep", new=AsyncMock()):
                    res_demo = await speedtest_service.run_speedtest()

                self.assertEqual(res_demo["id"], 0)

        rows_after_demo = await db_service.get_speedtests(limit=50)
        self.assertEqual(len(rows_after_demo), len(speeds))

    async def test_multigig_and_real_isp_records_survive_purge_restart_and_queries(self):
        # Legitimate user records (including > 2 Gbps, real TIM/Fastweb ISPs, and NULL server_name)
        id_melita = await db_service.save_speedtest(2460.8, 108.3, 9.2, 1.1, "Melita, Malta (eero Cloud SpeedTest)", "eero_cloud")
        id_10g = await db_service.save_speedtest(10000.0, 8500.0, 3.5, 0.4, "Sonic Fiber (WAN SpeedTest)", "eero_gateway")
        id_tim_real = await db_service.save_speedtest(2350.0, 950.0, 7.1, 0.8, "TIM FTTH (WAN SpeedTest)", "eero_gateway")
        id_fastweb_real = await db_service.save_speedtest(2410.0, 990.0, 8.0, 0.9, "Fastweb (WAN SpeedTest)", "eero_gateway")
        id_null_server = await db_service.save_speedtest(2150.0, 450.0, 11.0, 1.5, None, "eero_gateway")

        # Explicitly marked demo/mock records (even at <= 2 Gbps or exact legacy fixture names)
        await db_service.save_speedtest(850.0, 200.0, 10.0, 1.0, "Normal ISP", "eero_cloud", is_demo=1)
        await db_service.save_speedtest(750.0, 150.0, 12.0, 1.0, "Synth", "synthetics", is_demo=0)
        await db_service.save_speedtest(912.45, 298.10, 9.0, 1.0, "TIM FTTH 1Gbps / 300Mbps (WAN SpeedTest)", "eero_gateway")
        await db_service.save_speedtest(2240.50, 980.20, 6.0, 1.0, "Fastweb FTTH 2.5Gbps / 1Gbps (WAN SpeedTest)", "eero_gateway")

        # Re-initialize DB (simulates container restart) and call standalone purge
        await db_service.init_db()
        await db_service.purge_all_mock_data()

        history = await db_service.get_speedtests(limit=50)
        kept_ids = {r["id"] for r in history}
        self.assertEqual(kept_ids, {id_melita, id_10g, id_tim_real, id_fastweb_real, id_null_server})

        stats = await db_service.get_speedtest_stats()
        self.assertEqual(stats["total_tests"], 5)
        self.assertEqual(stats["max_download"], 10000.0)
        self.assertGreater(stats["avg_download"], 2000.0)

        sla = await db_service.get_isp_sla_analytics(days=30, is_demo=0)
        self.assertEqual(sla["total_tests"], 5)
        self.assertEqual(sla["max_download_mbps"], 10000.0)

        exported = await db_service.get_speedtests_for_export(limit=100, is_demo=0)
        self.assertEqual(len(exported), 5)
        self.assertIn(2460.8, [float(r["download_mbps"]) for r in exported])

    async def test_legacy_speedtests_table_migration_preserves_multigig_rows(self):
        legacy_path = str(Path(self._tmp_dir.name) / "legacy_pre154.db")
        async with aiosqlite.connect(legacy_path) as conn:
            await conn.execute(
                """
                CREATE TABLE speedtests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    download_mbps REAL DEFAULT 0,
                    upload_mbps REAL DEFAULT 0,
                    ping_ms REAL DEFAULT 0,
                    jitter REAL DEFAULT 0,
                    server_name TEXT,
                    source TEXT DEFAULT 'eero_api',
                    ping_under_load REAL DEFAULT 0,
                    bufferbloat_grade TEXT DEFAULT '',
                    bufferbloat_delta_ms REAL DEFAULT 0
                );
                """
            )
            await conn.execute(
                """
                INSERT INTO speedtests (timestamp, download_mbps, upload_mbps, ping_ms, jitter, server_name, source)
                VALUES ('2026-12-08T04:23:24Z', 2460.8, 108.3, 8.5, 1.0, 'Melita, Malta (WAN SpeedTest)', 'eero_gateway');
                """
            )
            await conn.commit()

        migrated_db = DBService(db_path=legacy_path)
        await migrated_db.init_db()
        rows = await migrated_db.get_speedtests(limit=10)
        self.assertEqual(len(rows), 1)
        self.assertEqual(float(rows[0]["download_mbps"]), 2460.8)

    async def test_poller_persists_multigig_gateway_speedtests_in_live_mode_only(self):
        poller = BackgroundPoller()
        settings.demo_mode = False
        eero_client._is_demo_active = False
        eero_client.user_token = "live_token_user"
        eero_client.current_network_id = "net_live_2500"

        for isp, down, up in [("Melita, Malta", 2460.8, 108.3), ("Fastweb", 2500.0, 1000.0)]:
            with patch.object(
                eero_client,
                "get_network_details",
                new=AsyncMock(
                    return_value={
                        "id": "net_live_2500",
                        "name": "Home",
                        "isp": isp,
                        "status": "online",
                        "speedtest": {"download_mbps": down, "upload_mbps": up, "ping_ms": 9.0},
                    }
                ),
            ), patch.object(eero_client, "get_eeros", new=AsyncMock(return_value=[])), patch.object(
                eero_client, "get_devices", new=AsyncMock(return_value=[])
            ), patch.object(
                eero_client, "get_profiles", new=AsyncMock(return_value=[])
            ), patch.object(
                eero_client, "get_forwards_and_reservations", new=AsyncMock(return_value={"forwards": [], "reservations": []})
            ):
                await poller._poll_and_cache_locked()

        saved = await db_service.get_speedtests(limit=10)
        self.assertEqual(sorted(float(r["download_mbps"]) for r in saved), [2460.8, 2500.0])

        # Demo poll must not persist even at > 2 Gbps
        settings.demo_mode = True
        eero_client._is_demo_active = True
        with patch.object(
            eero_client,
            "get_network_details",
            new=AsyncMock(
                return_value={
                    "id": "network_demo_mesh_02",
                    "name": "Demo",
                    "isp": "Demo ISP",
                    "status": "online",
                    "speedtest": {"download_mbps": 5555.0, "upload_mbps": 2222.0, "ping_ms": 5.0},
                }
            ),
        ), patch.object(eero_client, "get_eeros", new=AsyncMock(return_value=[])), patch.object(
            eero_client, "get_devices", new=AsyncMock(return_value=[])
        ), patch.object(
            eero_client, "get_profiles", new=AsyncMock(return_value=[])
        ), patch.object(
            eero_client, "get_forwards_and_reservations", new=AsyncMock(return_value={"forwards": [], "reservations": []})
        ):
            await poller._poll_and_cache_locked()

        self.assertEqual(len(await db_service.get_speedtests(limit=10)), 2)


if __name__ == "__main__":
    unittest.main()
