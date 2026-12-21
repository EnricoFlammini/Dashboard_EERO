"""Unit & integration tests for v1.8.2 Build 2: timers, quiet hours, update hold, and 30d alerts."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services.db import db_service
from app.services.eero_client import eero_client
from app.services.notifications import notification_service
from app.services.poller import background_poller
from app.services.timers import compute_timer_expiry, timed_action_service

ROOT = Path(__file__).resolve().parent.parent


class TestV182TimersAndAlerts(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._orig_db = db_service.db_path
        self._orig_demo = settings.demo_mode
        self._orig_auth = settings.require_local_auth
        self._orig_devices = list(background_poller.cached_devices)
        self._orig_profiles = list(background_poller.cached_profiles)
        self._orig_eeros = list(background_poller.cached_eeros)
        self._orig_network = dict(background_poller.cached_network or {})
        self._orig_demo_notif = dict(notification_service._demo_settings)

        db_service.db_path = Path(self._tmpdir.name) / "test_v182_b2.db"
        await db_service.init_db()
        settings.demo_mode = True
        settings.require_local_auth = False
        background_poller.cached_devices = [
            {
                "id": "dev_kid_tablet",
                "mac": "aa:bb:cc:dd:ee:10",
                "hostname": "Kid Tablet",
                "connected": True,
                "paused": False,
                "is_paused": False,
            }
        ]
        background_poller.cached_profiles = [
            {"id": "prof_kids", "name": "Kids", "paused": False, "devices": []}
        ]

    async def asyncTearDown(self):
        db_service.db_path = self._orig_db
        settings.demo_mode = self._orig_demo
        settings.require_local_auth = self._orig_auth
        background_poller.cached_devices = self._orig_devices
        background_poller.cached_profiles = self._orig_profiles
        background_poller.cached_eeros = self._orig_eeros
        background_poller.cached_network = self._orig_network
        notification_service._demo_settings = self._orig_demo_notif
        self._tmpdir.cleanup()

    def test_compute_timer_expiry_presets(self):
        base = datetime(2026, 12, 21, 8, 30, tzinfo=timezone.utc)
        self.assertEqual(
            compute_timer_expiry("30m", local_now=base),
            base + timedelta(minutes=30),
        )
        self.assertEqual(
            compute_timer_expiry("2h", local_now=base),
            base + timedelta(hours=2),
        )
        self.assertEqual(
            compute_timer_expiry(duration_minutes=300, local_now=base),
            base + timedelta(minutes=300),
        )
        self.assertEqual(
            compute_timer_expiry(duration_minutes=2880, local_now=base),
            base + timedelta(minutes=2880),
        )
        with self.assertRaises(ValueError):
            compute_timer_expiry(duration_minutes=10081, local_now=base)
        # 08:30 -> until_10am is same day 10:00
        self.assertEqual(
            compute_timer_expiry("until_10am", local_now=base),
            datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc),
        )
        # 08:30 -> until_7am rolls to next day 07:00
        self.assertEqual(
            compute_timer_expiry("until_7am", local_now=base),
            datetime(2026, 12, 22, 7, 0, tzinfo=timezone.utc),
        )
        with self.assertRaises(ValueError):
            compute_timer_expiry("invalid_preset", local_now=base)

    def test_quiet_hours_and_update_in_progress_helpers(self):
        self.assertTrue(
            notification_service.is_within_quiet_hours(
                "23:00", "07:00", datetime(2026, 12, 21, 23, 30)
            )
        )
        self.assertTrue(
            notification_service.is_within_quiet_hours(
                "23:00", "07:00", datetime(2026, 12, 21, 3, 15)
            )
        )
        self.assertFalse(
            notification_service.is_within_quiet_hours(
                "23:00", "07:00", datetime(2026, 12, 21, 12, 0)
            )
        )
        self.assertTrue(
            notification_service.is_within_quiet_hours(
                "13:00", "15:00", datetime(2026, 12, 21, 14, 0)
            )
        )
        self.assertFalse(
            notification_service.is_within_quiet_hours(
                "13:00", "15:00", datetime(2026, 12, 21, 16, 0)
            )
        )

        self.assertTrue(
            notification_service.is_eero_update_in_progress(
                network_state={"updates": {"has_update_in_progress": True}},
                eeros=[],
            )
        )
        self.assertTrue(
            notification_service.is_eero_update_in_progress(
                network_state={},
                eeros=[{"name": "Living Room", "status": "updating"}],
            )
        )
        self.assertFalse(
            notification_service.is_eero_update_in_progress(
                network_state={"updates": {"status": "idle"}},
                eeros=[{"name": "Living Room", "status": "online"}],
            )
        )

    async def test_process_due_timers_fires_guest_device_and_profile(self):
        past = datetime.now(timezone.utc) - timedelta(hours=2)
        await timed_action_service.set_guest_timer(preset="1h", guest_name="GuestTest", local_now=past)
        await timed_action_service.set_device_pause_timer(
            device_id="dev_kid_tablet",
            mac="aa:bb:cc:dd:ee:10",
            label="Kid Tablet",
            preset="30m",
            local_now=past,
        )
        await timed_action_service.set_profile_pause_timer(
            profile_id="prof_kids",
            label="Kids",
            preset="30m",
            local_now=past,
        )

        with (
            patch.object(eero_client, "set_guest_network", new=AsyncMock(return_value={"enabled": False})) as mock_guest,
            patch.object(eero_client, "update_device", new=AsyncMock(return_value={"paused": False})) as mock_dev,
            patch.object(eero_client, "set_profile_paused", new=AsyncMock(return_value={"profile": {"id": "prof_kids", "paused": False}})) as mock_prof,
            patch.object(eero_client, "get_profiles", new=AsyncMock(return_value=[{"id": "prof_kids", "name": "Kids", "paused": False}])),
        ):
            executed = await timed_action_service.process_due_timers()

        self.assertEqual(len(executed), 3)
        self.assertTrue(all(x["status"] == "ok" for x in executed))
        mock_guest.assert_awaited_once()
        mock_dev.assert_awaited_once_with(device_id="dev_kid_tablet", paused=False)
        mock_prof.assert_awaited_once_with(profile_id="prof_kids", paused=False)

        active = await timed_action_service.list_active_timers()
        self.assertIsNone(active["guest_wifi"])
        self.assertEqual(active["devices"], {})
        self.assertEqual(active["profiles"], {})

        alerts = await db_service.get_alerts(limit=10)
        alert_types = {a["type"] for a in alerts}
        self.assertIn("guest_timer_expired", alert_types)
        self.assertIn("device_pause_expired", alert_types)
        self.assertIn("profile_pause_expired", alert_types)

    async def test_quiet_hours_and_update_suppression_in_dispatch(self):
        # 1. Suppressed during eeroOS update
        notification_service._demo_settings["suppress_alerts_during_eero_update"] = True
        notification_service._demo_settings["quiet_hours_enabled"] = False
        with (
            patch.object(notification_service, "is_eero_update_in_progress", return_value=True),
            patch.object(notification_service, "send_telegram_message", new=AsyncMock()) as mock_tg,
        ):
            await notification_service._dispatch_all_channels("node_offline", "Node offline", "t", "m", {})
            mock_tg.assert_not_awaited()

        # 2. Held during quiet hours (non-WAN event)
        notification_service._demo_settings["quiet_hours_enabled"] = True
        notification_service._demo_settings["quiet_hours_allow_wan_down"] = True
        with (
            patch.object(notification_service, "is_eero_update_in_progress", return_value=False),
            patch.object(notification_service, "is_within_quiet_hours", return_value=True),
            patch.object(notification_service, "send_telegram_message", new=AsyncMock()) as mock_tg,
        ):
            await notification_service._dispatch_all_channels("new_device", "New device", "t", "m", {})
            mock_tg.assert_not_awaited()

        # 3. WAN down bypasses quiet hours when enabled
        with (
            patch.object(notification_service, "is_eero_update_in_progress", return_value=False),
            patch.object(notification_service, "is_within_quiet_hours", return_value=True),
            patch.object(notification_service, "send_telegram_message", new=AsyncMock(return_value=True)) as mock_tg,
        ):
            await notification_service._dispatch_all_channels("wan_down", "WAN down", "t", "m", {})
            mock_tg.assert_awaited_once()

        alerts = await db_service.get_alerts(limit=10)
        statuses = {a["type"]: a["delivery_status"] for a in alerts}
        self.assertEqual(statuses["node_offline"], "suppressed_update")
        self.assertEqual(statuses["new_device"], "held_quiet_hours")
        self.assertEqual(statuses["wan_down"], "sent")

    def test_rest_api_endpoints_and_9_language_parity(self):
        client = TestClient(app)

        # Guest timer
        r = client.post("/api/network/guest/timer", json={"preset": "2h"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIsNotNone(r.json().get("timer"))
        r_custom_guest = client.post("/api/network/guest/timer", json={"duration_minutes": 1440})
        self.assertEqual(r_custom_guest.status_code, 200, r_custom_guest.text)
        self.assertIsNotNone(r_custom_guest.json().get("timer"))
        self.assertGreater(r_custom_guest.json()["timer"]["remaining_seconds"], 80000)
        g = client.get("/api/network/guest")
        self.assertEqual(g.status_code, 200)
        self.assertIsNotNone(g.json().get("timer"))
        r_cancel = client.post("/api/network/guest/timer", json={"preset": "none"})
        self.assertEqual(r_cancel.status_code, 200)
        self.assertIsNone(r_cancel.json().get("timer"))

        # Device pause timer
        dp = client.post(
            "/api/devices/aa:bb:cc:dd:ee:10/pause",
            json={"paused": True, "preset": "1h"},
        )
        self.assertEqual(dp.status_code, 200, dp.text)
        self.assertTrue(dp.json()["paused"])
        self.assertIsNotNone(dp.json()["timer"])
        dp_custom = client.post(
            "/api/devices/aa:bb:cc:dd:ee:10/pause",
            json={"paused": True, "duration_minutes": 360},
        )
        self.assertEqual(dp_custom.status_code, 200, dp_custom.text)
        self.assertIsNotNone(dp_custom.json()["timer"])
        self.assertGreater(dp_custom.json()["timer"]["remaining_seconds"], 20000)

        timers_res = client.get("/api/automations/timers")
        self.assertEqual(timers_res.status_code, 200)
        self.assertIn("aa:bb:cc:dd:ee:10", timers_res.json()["devices"])

        du = client.post(
            "/api/devices/aa:bb:cc:dd:ee:10/pause",
            json={"paused": False},
        )
        self.assertEqual(du.status_code, 200)
        self.assertIsNone(du.json()["timer"])

        # Profile pause timer must NOT wipe cached devices
        pp = client.post(
            "/api/profiles/prof_kids/pause",
            json={"paused": True, "preset": "30m"},
        )
        self.assertEqual(pp.status_code, 200, pp.text)
        self.assertIsNotNone(pp.json().get("timer"))
        pp_custom = client.post(
            "/api/profiles/prof_kids/pause",
            json={"paused": True, "duration_minutes": 300},
        )
        self.assertEqual(pp_custom.status_code, 200, pp_custom.text)
        self.assertIsNotNone(pp_custom.json().get("timer"))
        self.assertGreater(pp_custom.json()["timer"]["remaining_seconds"], 17000)
        devs_after = client.get("/api/devices")
        self.assertEqual(devs_after.status_code, 200)
        self.assertGreaterEqual(devs_after.json()["total"], 1, "Profile pause must not clear cached devices")
        pu = client.post(
            "/api/profiles/prof_kids/pause",
            json={"paused": False},
        )
        self.assertEqual(pu.status_code, 200)
        self.assertIsNone(pu.json().get("timer"))

        # Alerts clear endpoint
        al = client.get("/api/automations/alerts")
        self.assertEqual(al.status_code, 200)
        self.assertIn("unread_count", al.json())
        dc = client.delete("/api/automations/alerts")
        self.assertEqual(dc.status_code, 200)

        # 9-language i18n parity
        for lang in ("en", "it", "fr", "es", "de", "nl", "pt", "pl", "el"):
            d = json.loads((ROOT / f"app/static/locales/{lang}.json").read_text(encoding="utf-8"))
            self.assertTrue(d.get("timers", {}).get("guest_title"), f"Missing timers.guest_title in {lang}")
            self.assertTrue(d.get("timers", {}).get("until_7am"), f"Missing timers.until_7am in {lang}")
            self.assertTrue(d.get("timers", {}).get("custom_option"), f"Missing timers.custom_option in {lang}")
            self.assertTrue(d.get("timers", {}).get("custom_apply"), f"Missing timers.custom_apply in {lang}")
            self.assertTrue(d.get("controls", {}).get("quiet_hours_title"), f"Missing quiet_hours_title in {lang}")
            self.assertTrue(d.get("controls", {}).get("suppress_update_alerts"), f"Missing suppress_update_alerts in {lang}")
            self.assertTrue(d.get("header", {}).get("alerts_title"), f"Missing header.alerts_title in {lang}")


if __name__ == "__main__":
    unittest.main()
