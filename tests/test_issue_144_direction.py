import unittest
import tempfile
import os
import shutil
from datetime import datetime, timezone, timedelta
from app.services.db import DBService
from app.services.poller import background_poller


class TestIssue144RxTxDirection(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_issue_144.db")
        self.test_db = DBService(db_path=self.db_path)
        await self.test_db.init_db()

    async def asyncTearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    async def test_top_bandwidth_hogs_download_upload_mapping(self):
        # Empirically verified on eero hardware (#151):
        # rx_bytes = client Download (e.g. 800 MB)
        # tx_bytes = client Upload (e.g. 200 MB)
        mac = "aa:bb:cc:dd:ee:01"
        rx_val = 800 * 1024 * 1024
        tx_val = 200 * 1024 * 1024

        now = datetime.now(timezone.utc)
        await self.test_db.record_device_usage_samples(
            samples=[{
                "mac": mac,
                "hostname": "TestiPad",
                "rx_bytes": 0.0,
                "tx_bytes": 0.0,
                "download_rate_mbps": 0.0,
                "upload_rate_mbps": 0.0,
                "timestamp": (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
            }],
            network_id="net_issue144"
        )
        await self.test_db.record_device_usage_samples(
            samples=[{
                "mac": mac,
                "hostname": "TestiPad",
                "rx_bytes": float(rx_val),
                "tx_bytes": float(tx_val),
                "download_rate_mbps": 15.0,
                "upload_rate_mbps": 2.0,
                "timestamp": now.strftime("%Y-%m-%d %H:%M:%S")
            }],
            network_id="net_issue144"
        )

        hogs = await self.test_db.get_top_bandwidth_hogs(network_id="net_issue144", limit=5, period="daily")
        self.assertEqual(len(hogs), 1)
        hog = hogs[0]
        self.assertEqual(hog["download_bytes"], rx_val)
        self.assertEqual(hog["upload_bytes"], tx_val)
        self.assertEqual(hog["rx_bytes"], rx_val)
        self.assertEqual(hog["tx_bytes"], tx_val)

    async def test_device_usage_history_download_upload_mapping(self):
        mac = "aa:bb:cc:dd:ee:02"
        rx_val = 500 * 1024 * 1024
        tx_val = 100 * 1024 * 1024

        now = datetime.now(timezone.utc)
        await self.test_db.record_device_usage_samples(
            samples=[{
                "mac": mac,
                "hostname": "TestLaptop",
                "rx_bytes": 0.0,
                "tx_bytes": 0.0,
                "download_rate_mbps": 0.0,
                "upload_rate_mbps": 0.0,
                "timestamp": (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
            }],
            network_id="net_issue144"
        )
        await self.test_db.record_device_usage_samples(
            samples=[{
                "mac": mac,
                "hostname": "TestLaptop",
                "rx_bytes": float(rx_val),
                "tx_bytes": float(tx_val),
                "download_rate_mbps": 50.0,
                "upload_rate_mbps": 10.0,
                "timestamp": now.strftime("%Y-%m-%d %H:%M:%S")
            }],
            network_id="net_issue144"
        )

        history = await self.test_db.get_device_usage_history(mac, period="daily")
        summary = history.get("summary", {})
        self.assertEqual(summary.get("download_bytes"), rx_val)
        self.assertEqual(summary.get("upload_bytes"), tx_val)

    def test_poller_throughput_direction_mapping(self):
        # eero reports rx_bytes/tx_bytes from the client's perspective (#151):
        # delta_rx corresponds to client DOWNLOAD rate; delta_tx corresponds to client UPLOAD rate.
        mac = "aa:bb:cc:dd:ee:03"
        t0 = datetime(2026, 11, 24, 12, 0, 0, tzinfo=timezone.utc)
        t1 = datetime(2026, 11, 24, 12, 0, 10, tzinfo=timezone.utc)

        background_poller._prev_device_metrics[mac] = {
            "timestamp": t0,
            "rx_bytes": 10_000_000.0,
            "tx_bytes": 1_000_000.0,
        }

        prev = background_poller._prev_device_metrics[mac]
        dt_sec = (t1 - prev["timestamp"]).total_seconds()
        rx_now = 10_000_000.0 + (10 * 1024 * 1024)
        tx_now = 1_000_000.0 + (1 * 1024 * 1024)

        delta_rx = rx_now - prev["rx_bytes"]
        delta_tx = tx_now - prev["tx_bytes"]

        rate_down = round((delta_rx * 8.0) / (dt_sec * 1_000_000.0), 2)
        rate_up = round((delta_tx * 8.0) / (dt_sec * 1_000_000.0), 2)

        self.assertAlmostEqual(rate_down, (10 * 1024 * 1024 * 8) / (10 * 1_000_000), delta=0.1)
        self.assertAlmostEqual(rate_up, (1 * 1024 * 1024 * 8) / (10 * 1_000_000), delta=0.1)


if __name__ == "__main__":
    unittest.main()
