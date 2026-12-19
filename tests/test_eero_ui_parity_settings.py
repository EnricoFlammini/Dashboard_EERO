"""
eero UI parity #3: native settings toggles (UPnP, band steering, WPA3, SQM, Thread, IPv6, DNS caching).

Verifies extraction from the live network object, the legacy demo key aliases, the demo write path,
the PUT routing (settings vs dns) against a stubbed cloud, and rejection of unknown keys.
"""
import asyncio
import os
import tempfile
import unittest
from unittest import mock

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_parity_test_"))

from app.routers.network import AdvancedSettingsRequest  # noqa: E402
from app.services.eero_client import EeroClient  # noqa: E402

LIVE = {
    "upnp": True, "band_steering": True, "sqm": True, "thread": False, "wpa3": True,
    "ipv6_upstream": False, "mlo_mode": "off", "is_bridge_mode": False, "premium_status": "active",
    "dns": {"mode": "automatic", "caching": True},
}


class TestExtract(unittest.TestCase):
    def test_live_object(self):
        s = EeroClient._extract_network_settings(LIVE)
        self.assertIs(s["upnp"], True)
        self.assertIs(s["thread"], False)
        self.assertIs(s["dns_caching"], True)
        self.assertEqual(s["read_only"]["premium_status"], "active")

    def test_ddns_flags_backup(self):
        s = EeroClient._extract_network_settings({
            "ddns": {"enabled": True, "subdomain": "home.eero.online"},
            "temporary_flags": {"hide_5ghz": True, "other": False},
            "backup_internet_enabled": True,
        })
        ro = s["read_only"]
        self.assertEqual(ro["ddns"], "home.eero.online - on")
        self.assertEqual(ro["temporary_flags"], "hide_5ghz")
        self.assertIs(ro["backup_internet"], True)
        empty = EeroClient._extract_network_settings({})["read_only"]
        self.assertIsNone(empty["ddns"])
        self.assertIsNone(empty["temporary_flags"])

    def test_legacy_demo_keys_and_missing(self):
        s = EeroClient._extract_network_settings({"upnp_enabled": False, "ipv6_enabled": True})
        self.assertIs(s["upnp"], False)
        self.assertIs(s["ipv6_upstream"], True)
        self.assertIsNone(s["wpa3"])
        self.assertIsNone(s["dns_caching"])


class TestRequestAliases(unittest.TestCase):
    def test_legacy_names_map_to_new(self):
        c = AdvancedSettingsRequest(ipv6_enabled=True, upnp_enabled=False).changes()
        self.assertEqual(c, {"ipv6_upstream": True, "upnp": False})

    def test_unset_fields_dropped(self):
        self.assertEqual(AdvancedSettingsRequest(wpa3=False).changes(), {"wpa3": False})


class TestUpdate(unittest.TestCase):
    def test_demo_write_round_trip(self):
        c = EeroClient()
        c._is_demo_active = True
        with mock.patch("app.services.eero.network.settings") as st:
            st.demo_mode = True
            out = asyncio.run(c.update_network_settings({"wpa3": True, "dns_caching": False, "upnp": False}))
        self.assertIs(out["wpa3"], True)
        self.assertIs(out["dns_caching"], False)
        self.assertIs(out["upnp"], False)

    def test_unknown_key_rejected(self):
        c = EeroClient()
        with self.assertRaises(ValueError):
            asyncio.run(c.update_network_settings({"bogus": True}))

    def test_live_routes_to_settings_only(self):
        c = EeroClient()
        c.user_token = "tok"
        c.current_network_id = "/2.2/networks/123"
        calls = []

        class Resp:
            status_code = 200
            text = ""
            def json(self): return {"data": LIVE}

        class Client:
            async def put(self, url, json=None, headers=None):
                calls.append((url, json)); return Resp()
            async def get(self, url, headers=None): return Resp()
            async def __aenter__(self): return self
            async def __aexit__(self, *a): return False

        with mock.patch("app.services.eero.network.settings") as st, \
             mock.patch.object(EeroClient, "_client_session", lambda self: Client()), \
             mock.patch.object(EeroClient, "_get_headers", lambda self: {}):
            st.demo_mode = False
            c._is_demo_active = False
            asyncio.run(c.update_network_settings({"sqm": False}))
        urls = {u.rsplit("/networks/", 1)[1]: b for u, b in calls}
        self.assertEqual(urls["123/settings"], {"sqm": False})
        self.assertNotIn("123/dns", urls)
        with mock.patch("app.services.eero.network.settings") as st:
            st.demo_mode = False
            with self.assertRaises(ValueError):
                asyncio.run(c.update_network_settings({"dns_caching": False}))


if __name__ == "__main__":
    unittest.main()
