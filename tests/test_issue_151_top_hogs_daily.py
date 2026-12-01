import os
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

import aiosqlite

from app.routers.network import get_top_bandwidth_hogs as router_get_top_hogs
from app.services.db import DBService
from app.services.poller import background_poller


MB = 1024 * 1024


async def _seed_rows(db_path: str, net_id: str, rows: list[tuple]):
    """Insert raw device_usage_history rows: (ts_str, mac, hostname, rx_bytes, tx_bytes)."""
    async with aiosqlite.connect(db_path) as db:
        for ts_str, mac, hostname, rx, tx in rows:
            await db.execute(
                """
                INSERT INTO device_usage_history
                (timestamp, mac_address, network_id, hostname, rx_bytes, tx_bytes,
                 download_mbps, upload_mbps, is_demo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (ts_str, mac, net_id, hostname, float(rx), float(tx), 0.0, 0.0, 0),
            )
        await db.commit()


class TestIssue151TopHogsDaily(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_151.db")
        self.test_db = DBService(db_path=self.db_path)
        await self.test_db.init_db()
        self.net_id = "net_issue_151"

    async def asyncTearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    async def test_daily_uses_counter_delta_for_single_and_multi_resets(self):
        """Reproduces #151 point 1:
        - SmartSwitch-Patio: 1 reset from 2,390 MB -> 10 MB -> 333.8 MB must NOT inflate to ~2,388 MB (MAX-MIN).
        - anthonys-iphone: 5 resets (each session 60 MB) must sum all 5 sessions (300 MB), not MAX-MIN (~60 MB).
        """
        base = datetime.now(timezone.utc) - timedelta(hours=18)

        # SmartSwitch-Patio: starts at 2390 MB, grows +94.8 MB -> 2484.8 MB, resets to 10 MB, grows +229 MB -> 239 MB
        # True rx delta = 94.8 + 10.0 + 229.0 = 333.8 MB (whereas MAX-MIN would be 2484.8 - 10 = 2474.8 MB!)
        switch_mac = "aa:11:22:33:44:01"
        switch_series = [
            (2390.0 * MB, 4.0 * MB),
            (2484.8 * MB, 4.2 * MB),
            (10.0 * MB, 0.1 * MB),     # genuine reset (< 10% of HWM)
            (239.0 * MB, 0.4 * MB),
        ]

        # anthonys-iphone: 5 resets across Wi-Fi roams; each session reaches ~60 MB rx / ~12 MB tx
        # Starting at 50 MB -> 100 MB (+50), then 4 resets to 1 MB -> 61 MB (+61 each = 244), final reset to 1 MB -> 5.4 MB (+5.4)
        # True rx delta = 50 + 61*4 + 5.4 = 299.4 MB (whereas MAX-MIN would be 100 - 1 = 99 MB!)
        iphone_mac = "aa:11:22:33:44:02"
        iphone_series = [
            (50.0 * MB, 10.0 * MB),
            (100.0 * MB, 20.0 * MB),
            (1.0 * MB, 0.2 * MB),
            (61.0 * MB, 12.2 * MB),
            (1.0 * MB, 0.2 * MB),
            (61.0 * MB, 12.2 * MB),
            (1.0 * MB, 0.2 * MB),
            (61.0 * MB, 12.2 * MB),
            (1.0 * MB, 0.2 * MB),
            (61.0 * MB, 12.2 * MB),
            (1.0 * MB, 0.2 * MB),
            (5.4 * MB, 2.2 * MB),
        ]

        rows = []
        for idx, (rx, tx) in enumerate(switch_series):
            ts = (base + timedelta(minutes=20 * idx)).strftime("%Y-%m-%d %H:%M:%S")
            rows.append((ts, switch_mac, "SmartSwitch-Patio", rx, tx))
        for idx, (rx, tx) in enumerate(iphone_series):
            ts = (base + timedelta(minutes=15 * idx)).strftime("%Y-%m-%d %H:%M:%S")
            rows.append((ts, iphone_mac, "anthonys-iphone", rx, tx))

        await _seed_rows(self.db_path, self.net_id, rows)

        hogs = await self.test_db.get_top_bandwidth_hogs(
            network_id=self.net_id, limit=5, period="daily"
        )
        by_mac = {h["mac"]: h for h in hogs}

        self.assertAlmostEqual(by_mac[switch_mac]["download_bytes"] / MB, 333.8, places=2)
        self.assertAlmostEqual(by_mac[switch_mac]["upload_bytes"] / MB, 0.6, places=2)
        self.assertAlmostEqual(by_mac[iphone_mac]["download_bytes"] / MB, 299.4, places=2)
        self.assertAlmostEqual(by_mac[iphone_mac]["upload_bytes"] / MB, 61.0, places=2)

    async def test_daily_ranks_and_limits_by_period_delta_not_lifetime_counter(self):
        """Reproduces #151 point 2:
        A dormant device with 4 GB lifetime counter (0 B period delta) must NOT outrank or evict
        an active device whose lifetime counter reset to 26 MB after transferring 300 MB.
        """
        now = datetime.now(timezone.utc)
        t0 = (now - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")
        t1 = (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
        t2 = (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")

        dormant_mac = "bb:00:00:00:00:01"
        active_mac = "bb:00:00:00:00:02"

        rows = [
            # Dormant device: huge 4 GB lifetime counter, flat over the window (0 B delta)
            (t0, dormant_mac, "DormantNAS", 4000 * MB, 800 * MB),
            (t2, dormant_mac, "DormantNAS", 4000 * MB, 800 * MB),
            # Active device: small counter, reset mid-window (<10% of HWM), 247 MB total period delta
            (t0, active_mac, "ActivePhone", 100 * MB, 10 * MB),
            (t1, active_mac, "ActivePhone", 300 * MB, 30 * MB),   # +200 DL, +20 UL (HWM: 300 DL, 30 UL)
            (t2, active_mac, "ActivePhone", 25 * MB, 2 * MB),     # reset (<10%): +25 DL, +2 UL -> total 247 MB
        ]
        await _seed_rows(self.db_path, self.net_id, rows)

        top1 = await self.test_db.get_top_bandwidth_hogs(
            network_id=self.net_id, limit=1, period="daily"
        )
        self.assertEqual(len(top1), 1)
        self.assertEqual(top1[0]["mac"], active_mac)
        self.assertAlmostEqual(top1[0]["total_bytes"] / MB, 247.0, places=2)

    async def test_mixed_timestamp_formats_normalized_for_cutoff_and_sort(self):
        """Reproduces #151 timestamp normalization requirement:
        - An older ISO '...T00:05:00Z' row outside the 24h cutoff must NOT match 'cutoff' via ASCII ('T' > ' ').
        - Interleaved 'YYYY-MM-DD HH:MM:SS' and 'YYYY-MM-DDTHH:MM:SSZ' rows inside the window must be walked
          in true chronological order, not ASCII order (' ' < 'T').
        """
        mac = "cc:00:00:00:00:01"
        now = datetime.now(timezone.utc)

        # 30 hours ago in ISO '...T...Z' format (must be excluded by 24h cutoff)
        old_iso = (now - timedelta(hours=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
        # Interleaved formats on the SAME calendar day (2 hours ago -> now):
        # Use timestamps within the last 30 minutes so they share the same date prefix where ' ' vs 'T' matters!
        base = now - timedelta(minutes=30)
        t_iso_1 = base.strftime("%Y-%m-%dT%H:%M:%SZ")                            # t+0m (ISO 'T'): 100 MB
        t_sql_2 = (base + timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S")   # t+10m (space):  150 MB (+50 MB)
        t_iso_3 = (base + timedelta(minutes=20)).strftime("%Y-%m-%dT%H:%M:%SZ")  # t+20m (ISO 'T'): 220 MB (+70 MB)

        # Note: in raw ASCII order on the same date, t_sql_2 (' ') sorts BEFORE t_iso_1 ('T') -> [150, 100, 220]!
        # Normalized chronological order is [100, 150, 220] -> exact delta = 120 MB.
        rows = [
            (old_iso, mac, "MixedTsDevice", 900 * MB, 0),
            (t_iso_1, mac, "MixedTsDevice", 100 * MB, 10 * MB),
            (t_sql_2, mac, "MixedTsDevice", 150 * MB, 20 * MB),
            (t_iso_3, mac, "MixedTsDevice", 220 * MB, 35 * MB),
        ]
        await _seed_rows(self.db_path, self.net_id, rows)

        hogs = await self.test_db.get_top_bandwidth_hogs(
            network_id=self.net_id, limit=5, period="daily"
        )
        self.assertEqual(len(hogs), 1)
        self.assertAlmostEqual(hogs[0]["download_bytes"] / MB, 120.0, places=2)
        self.assertAlmostEqual(hogs[0]["upload_bytes"] / MB, 25.0, places=2)

        hist = await self.test_db.get_device_usage_history(mac, period="daily")
        self.assertAlmostEqual(hist["summary"]["download_bytes"] / MB, 120.0, places=2)
        self.assertAlmostEqual(hist["summary"]["upload_bytes"] / MB, 25.0, places=2)

    @patch("app.routers.network.eero_client")
    @patch("app.routers.network.db_service")
    async def test_network_router_top_hogs_filters_sub_1kb_without_lifetime_fallback(
        self, mock_db_service, mock_eero_client
    ):
        """Reproduces #151 minor issue:
        /api/network/top-hogs drops <1 KB (0 B) devices and does NOT fall back to cached lifetime counters
        when DB history exists but all devices transferred 0 B.
        """
        mock_eero_client.current_network_id = self.net_id
        mock_eero_client.is_demo_mode = False
        mock_db_service.get_all_device_metadata = AsyncMock(return_value={})

        # Case 1: Mix of active (>= 1 KB) and 0 B devices -> only active device returned
        mock_db_service.get_top_bandwidth_hogs = AsyncMock(return_value=[
            {
                "mac": "dd:00:00:00:00:01",
                "hostname": "ActiveiPad",
                "rx_bytes": 50 * MB,
                "tx_bytes": 5 * MB,
                "download_bytes": 50 * MB,
                "upload_bytes": 5 * MB,
                "total_bytes": 55 * MB,
                "avg_down_mbps": 4.0,
                "avg_up_mbps": 0.5,
            },
            {
                "mac": "dd:00:00:00:00:02",
                "hostname": "IdlePlug",
                "rx_bytes": 0.0,
                "tx_bytes": 0.0,
                "download_bytes": 0.0,
                "upload_bytes": 0.0,
                "total_bytes": 0.0,
                "avg_down_mbps": 0.0,
                "avg_up_mbps": 0.0,
            },
        ])

        cached = [
            {"mac": "dd:00:00:00:00:02", "hostname": "IdlePlug", "rx_bytes": 999 * MB, "tx_bytes": 111 * MB}
        ]
        with patch.object(background_poller, "cached_devices", cached):
            res = await router_get_top_hogs(limit=30, period="daily")
            self.assertEqual(res["status"], "success")
            self.assertEqual(len(res["top_hogs"]), 1)
            self.assertEqual(res["top_hogs"][0]["mac"], "dd:00:00:00:00:01")
            self.assertEqual(res["top_hogs"][0]["download_bytes"], 50 * MB)
            self.assertEqual(res["top_hogs"][0]["upload_bytes"], 5 * MB)

            # Case 2: All DB devices transferred 0 B -> returns empty list, NOT cached 999 MB lifetime counter
            mock_db_service.get_top_bandwidth_hogs = AsyncMock(return_value=[
                {
                    "mac": "dd:00:00:00:00:02",
                    "hostname": "IdlePlug",
                    "rx_bytes": 0.0,
                    "tx_bytes": 0.0,
                    "download_bytes": 0.0,
                    "upload_bytes": 0.0,
                    "total_bytes": 0.0,
                    "avg_down_mbps": 0.0,
                    "avg_up_mbps": 0.0,
                }
            ])
            res_quiet = await router_get_top_hogs(limit=30, period="daily")
            self.assertEqual(res_quiet["status"], "success")
            self.assertEqual(res_quiet["top_hogs"], [])


if __name__ == "__main__":
    unittest.main()
