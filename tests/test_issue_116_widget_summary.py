"""
Unit tests for Issue #116 part 2: GET /api/widget/summary for homelab dashboards.

Verifies that:
1. The route is registered and protected by the view_topology permission like the other read APIs.
2. build_widget_summary() flattens the poller cache: internet/cloud status, health, throughput of
   connected clients only, connected / guest / known counts, mesh nodes online / total.
3. The last speed test comes from the DB row when present, falls back to the network's own
   speedtest block, and is null when neither has a result.
4. An empty cache (first start, before the first poll) still returns a well-formed payload.
"""
import os
import tempfile
import unittest

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_widget_test_"))

from app.routers.widget import build_widget_summary, router  # noqa: E402

CACHE = {
    "network": {"name": "Home Mesh", "status": "online", "health_score": 97,
                "speedtest": {"download_mbps": 500, "upload_mbps": 50, "ping_ms": 12}},
    "eeros": [
        {"id": "gw", "status": "online"},
        {"id": "n2", "status": "green"},
        {"id": "n3", "status": "offline"},
    ],
    "devices": [
        {"connected": True, "download_rate_mbps": 10.5, "upload_rate_mbps": 1.25, "is_guest": False},
        {"connected": True, "download_rate_mbps": 2, "upload_rate_mbps": 0.75, "is_guest": True},
        {"connected": False, "download_rate_mbps": 99, "upload_rate_mbps": 99, "is_guest": True},
    ],
    "health_score": 95,
    "cloud_status": "connected",
    "data_stale": False,
    "last_successful_poll": "2026-12-10T22:00:00+00:00",
}


class TestIssue116WidgetSummary(unittest.TestCase):
    def test_route_registered_with_permission(self):
        route = next(r for r in router.routes if r.path == "/api/widget/summary")
        self.assertIn("GET", route.methods)
        self.assertTrue(route.dependencies, "widget summary must keep the RBAC dependency")

    def test_summary_flattens_cache(self):
        s = build_widget_summary(CACHE, [])
        self.assertEqual(s["status"], "success")
        self.assertEqual(s["network_name"], "Home Mesh")
        self.assertEqual(s["internet"], "online")
        self.assertEqual(s["cloud_status"], "connected")
        self.assertFalse(s["data_stale"])
        self.assertEqual(s["health_score"], 95)
        self.assertEqual(s["download_mbps"], 12.5)  # disconnected device ignored
        self.assertEqual(s["upload_mbps"], 2.0)
        self.assertEqual(s["clients"], {"connected": 2, "guests": 1, "known": 3})
        self.assertEqual(s["mesh"], {"nodes_online": 2, "nodes_total": 3})
        self.assertEqual(s["updated_at"], "2026-12-10T22:00:00+00:00")

    def test_internet_offline(self):
        s = build_widget_summary({**CACHE, "network": {"status": "red"}}, [])
        self.assertEqual(s["internet"], "offline")

    def test_speedtest_sources(self):
        db_row = {"download_mbps": 940.123, "upload_mbps": 310.5, "ping_ms": 8.04, "timestamp": "2026-12-10T21:00:00"}
        self.assertEqual(build_widget_summary(CACHE, [db_row])["last_speedtest"],
                         {"download_mbps": 940.12, "upload_mbps": 310.5, "ping_ms": 8.0, "timestamp": "2026-12-10T21:00:00"})
        fallback = build_widget_summary(CACHE, [])["last_speedtest"]
        self.assertEqual(fallback["download_mbps"], 500.0)
        no_test = build_widget_summary({**CACHE, "network": {"status": "online"}}, [])
        self.assertIsNone(no_test["last_speedtest"])

    def test_empty_cache_is_well_formed(self):
        s = build_widget_summary({}, None)
        self.assertEqual(s["internet"], "offline")
        self.assertEqual(s["clients"], {"connected": 0, "guests": 0, "known": 0})
        self.assertEqual(s["mesh"], {"nodes_online": 0, "nodes_total": 0})
        self.assertIsNone(s["last_speedtest"])
        self.assertEqual(s["download_mbps"], 0)


if __name__ == "__main__":
    unittest.main()
