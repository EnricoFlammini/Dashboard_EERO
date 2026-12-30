"""Tests for Issue #116: /kiosk & /widget view and optional read-only WIDGET_TOKEN."""
import asyncio
import json
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_kiosk_test_"))

from fastapi.testclient import TestClient  # noqa: E402

from app.config import settings  # noqa: E402
from app.main import app  # noqa: E402
from app.services.db import db_service  # noqa: E402

SUPPORTED_LANGS = ("en", "it", "fr", "es", "de", "nl", "pt", "pl", "el")


class TestKioskAndWidgetToken(unittest.TestCase):
    def setUp(self):
        self._orig_require = settings.require_local_auth
        self._orig_token = settings.widget_token
        asyncio.run(db_service.init_db())
        self.client = TestClient(app)

    def tearDown(self):
        settings.require_local_auth = self._orig_require
        settings.widget_token = self._orig_token

    def test_kiosk_and_widget_html_routes(self):
        for route in ("/kiosk", "/widget"):
            res = self.client.get(route)
            self.assertEqual(res.status_code, 200, route)
            self.assertIn("text/html", res.headers.get("content-type", ""))
            self.assertIn("/api/widget/summary", res.text)
            self.assertNotIn("sidebar.html", res.text)

    def test_widget_token_grants_readonly_allowlist_only(self):
        settings.require_local_auth = True
        settings.widget_token = "super-secret-widget-tok"

        # Without token -> 401
        self.assertEqual(self.client.get("/api/widget/summary").status_code, 401)
        self.assertEqual(self.client.get("/metrics").status_code, 401)
        self.assertEqual(self.client.get("/api/metrics/prometheus").status_code, 401)

        # Wrong token -> 401
        self.assertEqual(self.client.get("/api/widget/summary?token=wrong").status_code, 401)
        self.assertEqual(self.client.get("/metrics", headers={"Authorization": "Bearer wrong"}).status_code, 401)

        # Valid token via query, Bearer header, and X-Widget-Token header
        self.assertEqual(self.client.get("/api/widget/summary?token=super-secret-widget-tok").status_code, 200)
        self.assertEqual(
            self.client.get("/metrics", headers={"Authorization": "Bearer super-secret-widget-tok"}).status_code, 200
        )
        self.assertEqual(
            self.client.get("/api/metrics/prometheus", headers={"X-Widget-Token": "super-secret-widget-tok"}).status_code,
            200,
        )

        # Valid WIDGET_TOKEN must NOT unlock any other API endpoint
        self.assertEqual(
            self.client.get("/api/devices", headers={"Authorization": "Bearer super-secret-widget-tok"}).status_code, 401
        )
        self.assertEqual(
            self.client.get("/api/network/settings", headers={"X-Widget-Token": "super-secret-widget-tok"}).status_code, 401
        )
        self.assertEqual(
            self.client.get("/api/metrics/realtime", headers={"Authorization": "Bearer super-secret-widget-tok"}).status_code,
            401,
        )

    def test_empty_widget_token_disabled(self):
        settings.require_local_auth = True
        settings.widget_token = ""
        self.assertEqual(self.client.get("/api/widget/summary?token=").status_code, 401)
        self.assertEqual(self.client.get("/metrics").status_code, 401)

    def test_all_9_locales_have_kiosk_section(self):
        locales_dir = Path("app/static/locales")
        for lang in SUPPORTED_LANGS:
            data = json.loads((locales_dir / f"{lang}.json").read_text(encoding="utf-8"))
            self.assertIn("kiosk", data, f"Missing kiosk section in {lang}.json")
            for k in ("online", "offline", "health", "download", "upload", "clients", "guests", "mesh_nodes", "auth_title"):
                self.assertTrue(data["kiosk"].get(k), f"Missing kiosk.{k} in {lang}.json")


if __name__ == "__main__":
    unittest.main()
