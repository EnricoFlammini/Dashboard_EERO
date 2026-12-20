"""Regression tests for Prometheus /metrics reading real cached network, speedtest, node and cloud state."""
import unittest
from unittest.mock import patch

from app.routers.metrics import generate_prometheus_metrics
from app.services.poller import background_poller


class TestPrometheusMetrics(unittest.IsolatedAsyncioTestCase):
    async def test_reads_network_name_speedtest_ping_bufferbloat_nodes_and_cloud_status(self):
        fake_state = {
            "network": {
                "name": 'Casa "Test"\\Home',
                "speedtest": {
                    "download_mbps": 2460.8,
                    "upload_mbps": 108.3,
                    "ping_ms": 6.4,
                    "bufferbloat_grade": "A+",
                    "ping_under_load": 8.9,
                },
            },
            "eeros": [
                {"id": "1", "status": "green"},
                {"id": "2", "status": "online"},
                {"id": "3", "status": "offline"},
            ],
            "devices": [],
            "health_score": 97,
            "cloud_status": "unreachable",
        }

        with patch.object(background_poller, "get_cached_state", return_value=fake_state):
            text = await generate_prometheus_metrics()

        self.assertIn('network_name="Casa \\"Test\\"\\\\Home"', text)
        self.assertIn("eero_wan_ping_ms 6.4", text)
        self.assertIn("eero_bufferbloat_grade_numeric 5", text)
        self.assertIn("eero_bufferbloat_latency_unloaded_ms 6.4", text)
        self.assertIn("eero_bufferbloat_latency_download_ms 8.9", text)
        self.assertIn("eero_bufferbloat_latency_upload_ms 8.9", text)
        self.assertIn("eero_mesh_nodes_total 3", text)
        self.assertIn("eero_mesh_nodes_online 2", text)
        self.assertIn("eero_cloud_connected 0", text)

    async def test_connected_cloud_and_missing_speedtest_no_synthetic_ping(self):
        fake_state = {
            "network": {"name": "Lab Mesh"},
            "eeros": [{"id": "1", "status": "active"}],
            "devices": [],
            "health_score": 100,
            "cloud_status": "connected",
        }

        with patch.object(background_poller, "get_cached_state", return_value=fake_state):
            text = await generate_prometheus_metrics()

        self.assertIn('network_name="Lab Mesh"', text)
        self.assertIn("eero_wan_ping_ms 0.0", text)
        self.assertIn("eero_mesh_nodes_online 1", text)
        self.assertIn("eero_cloud_connected 1", text)


if __name__ == "__main__":
    unittest.main()
