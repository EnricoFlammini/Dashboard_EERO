"""
Unit tests for Issue #131: Home / Guest networks not separated.

Verifies that:
1. Home Assistant discovery declares an "eero Guest Clients" sensor.
2. The guest client count only includes connected devices flagged is_guest by eero.
3. Full and live telemetry publish the guest count (sensor state and JSON payloads).
4. Every device tracker's attributes carry is_guest and network_type ("guest" / "main").
5. The new UI strings (filter, overview pill, Guest Wi-Fi card) exist in all 9 locale catalogs.
"""
import json
import os
import unittest

from app.services.mqtt_client import MQTTService

LOCALES_DIR = os.path.join(os.path.dirname(__file__), "..", "app", "static", "locales")
LOCALES = ("en", "it", "de", "el", "es", "fr", "nl", "pl", "pt")

DEVICES = [
    {"mac": "aa:bb:cc:00:00:01", "hostname": "Family Laptop", "connected": True, "is_guest": False},
    {"mac": "aa:bb:cc:00:00:02", "hostname": "Visitor Phone", "connected": True, "is_guest": True},
    {"mac": "aa:bb:cc:00:00:03", "hostname": "Visitor Tablet", "connected": False, "is_guest": True},
    {"mac": "aa:bb:cc:00:00:04", "hostname": "Printer", "connected": True},  # no flag from eero
]


def _make_service():
    service = MQTTService()
    service._discovery_enabled = True
    published = []

    async def mock_publish(client, topic, payload, retain=False):
        published.append((topic, payload, retain))

    service._publish_message = mock_publish
    return service, published


class TestIssue131GuestDevices(unittest.IsolatedAsyncioTestCase):
    def test_discovery_declares_guest_clients_sensor(self):
        service = MQTTService()
        payloads = service._get_discovery_payloads()
        guest = next((p for p in payloads if p["payload"].get("unique_id") == "eero_guest_clients_count"), None)
        self.assertIsNotNone(guest, "Expected an 'eero Guest Clients' discovery entity")
        self.assertEqual(guest["payload"]["name"], "eero Guest Clients")
        self.assertTrue(guest["payload"]["state_topic"].endswith("/sensor/guest_clients/state"))
        self.assertTrue(guest["topic"].startswith(f"{service._ha_prefix}/sensor/"))

    def test_guest_count_only_counts_connected_guests(self):
        live = MQTTService._compute_live_metrics({"devices": DEVICES})
        self.assertEqual(live["connected_count"], 3)
        self.assertEqual(live["guest_count"], 1)
        self.assertEqual(MQTTService._compute_live_metrics({"devices": []})["guest_count"], 0)

    async def test_full_telemetry_publishes_guest_count_and_tracker_attributes(self):
        service, published = _make_service()
        await service.publish_telemetry(None, {"devices": DEVICES, "eeros": [], "health_score": 90})
        base = service._base_topic
        by_topic = {topic: payload for topic, payload, _ in published}

        self.assertEqual(by_topic[f"{base}/sensor/guest_clients/state"], 1)
        self.assertEqual(by_topic[f"{base}/state"]["guest_clients"], 1)

        expected = {
            "aabbcc000001": (False, "main"),
            "aabbcc000002": (True, "guest"),
            "aabbcc000003": (True, "guest"),
            "aabbcc000004": (False, "main"),
        }
        for mac, (is_guest, network_type) in expected.items():
            attrs = by_topic[f"{base}/device/{mac}/attributes"]
            self.assertIs(attrs["is_guest"], is_guest, mac)
            self.assertEqual(attrs["network_type"], network_type, mac)

    async def test_live_telemetry_publishes_guest_count(self):
        service, published = _make_service()
        await service.publish_live_telemetry(None, {"devices": DEVICES})
        base = service._base_topic
        by_topic = {topic: payload for topic, payload, _ in published}
        self.assertEqual(by_topic[f"{base}/sensor/guest_clients/state"], 1)
        self.assertEqual(by_topic[f"{base}/live"]["guest_clients"], 1)

    def test_new_ui_strings_exist_in_all_locales(self):
        for lang in LOCALES:
            with open(os.path.join(LOCALES_DIR, f"{lang}.json"), encoding="utf-8") as fh:
                catalog = json.load(fh)
            self.assertTrue(catalog["devices"].get("filter_guest_network"), lang)
            for key in ("clients_guests", "clients_guests_open", "guest_wifi_title", "guest_wifi_connected",
                        "guest_wifi_none", "guest_wifi_view_devices", "guest_wifi_share", "guest_wifi_more"):
                self.assertTrue(catalog["dashboard"].get(key), f"{lang}: dashboard.{key}")
            self.assertIn("{count}", catalog["dashboard"]["clients_guests"], lang)
            self.assertIn("{count}", catalog["dashboard"]["guest_wifi_more"], lang)


if __name__ == "__main__":
    unittest.main()
