"""
Unit test for Issue #135: Eero Node Network - Amazon Echos
Verifies that:
1. Only Echo devices explicitly enabled as eero Built-in (via proxied_nodes, is_proxied_node, or active client connection)
   are promoted to virtual mesh extender nodes.
2. Regular Echo smart speakers on the LAN (not enabled as Built-in nodes) remain normal client devices and are NOT added to the mesh.
3. Enabled Echo Built-in nodes are matched against LAN client devices using multi-criteria lookup (MAC, ID, exact/clean/token name),
   accurately inheriting their real LAN IP and maintaining Online status (green indicator), even when eero cloud reports
   connected: False on the Echo station record or when 0 clients are currently connected.
4. Extenders reporting enabled: False (or standby) in proxied_nodes are not dropped.
5. Normalizer and poller alignment mark Echo extender stations as connected=True in enriched_devices.
"""
import unittest
from app.services.poller import BackgroundPoller
from app.services.eero_client import EeroClient


class TestIssue135EchoNodes(unittest.TestCase):
    def test_issue_135_selective_echo_mesh_nodes_and_online_status(self):
        # 1. 3 nodi fisici eero Pro 7 (come nello screenshot di markharrison)
        base_eeros = [
            {"id": "gw_studio", "name": "Studio", "is_gateway": True, "ip": "192.168.4.1", "status": "online", "model": "eero Pro 7"},
            {"id": "node_ironworks", "name": "Ironworks", "is_gateway": False, "ip": "192.168.4.15", "status": "online", "model": "eero Pro 7"},
            {"id": "node_office", "name": "Office", "is_gateway": False, "ip": "192.168.4.21", "status": "online", "model": "eero Pro 7"},
        ]

        # 2. Solo 3 Echo abilitati come eero Built-in nel cloud eero:
        # - Oasis Echo Spot: 1 client connesso
        # - Miami Echo: 0 client connessi, connected: False
        # - Harmony Echo Dot: enabled: False (standby / low-power), connected: False
        network_details = {
            "proxied_nodes": [
                {
                    "name": "Oasis Echo Spot",
                    "id": "echo_oasis_id",
                    "mac": "11:22:33:44:55:01",
                    "status": "active",
                    "connected": False,
                },
                {
                    "name": "Miami Echo",
                    "id": "echo_miami_id",
                    "mac": "11:22:33:44:55:02",
                    "status": "ready",
                    "connected": False,
                },
                {
                    "name": "Harmony Echo Dot",
                    "id": "echo_harmony_id",
                    "mac": "11:22:33:44:55:03",
                    "status": "online",
                    "enabled": False,  # Standby / low-power in cloud API
                    "connected": False,
                },
            ]
        }

        # 3. Dispositivi sulla LAN:
        # - 3 Echo Built-in (con telemetria Wi-Fi verso i nodi fisici, anche se connected: False dal cloud)
        # - 3 normali smart speaker Alexa NON abilitati come nodi eero (Office Echo, Spectre Echo, Echo 4th Gen)
        # - 1 client connesso a Oasis Echo Spot
        devices = [
            # Client connesso a Oasis
            {
                "id": "client_phone",
                "mac": "99:88:77:66:55:44",
                "hostname": "Mark iPhone",
                "ip": "192.168.4.99",
                "connected": True,
                "connected_eero_name": "Oasis Echo Spot",
                "connected_eero_id": "echo_oasis_id",
            },
            # Echo 1 (abilitato): Oasis - notare il nome parziale nel DHCP/nickname ("Oasis")
            {
                "id": "dev_oasis",
                "mac": "11:22:33:44:55:01",
                "hostname": "Oasis",
                "ip": "192.168.4.50",
                "connected": True,
                "model": "Echo Spot",
                "manufacturer": "Amazon Technologies Inc.",
                "signal_rssi": -55,
                "connected_eero_name": "Studio",
            },
            # Echo 2 (abilitato): Miami - 0 client connessi, connected: False da API eero
            {
                "id": "dev_miami",
                "mac": "11:22:33:44:55:02",
                "hostname": "Miami Echo",
                "ip": "192.168.4.51",
                "connected": False,  # Simula payload eero con connected: False
                "model": "Echo",
                "manufacturer": "Amazon",
                "signal_rssi": -65,
                "connected_eero_name": "Ironworks",
                "channel": 36,
            },
            # Echo 3 (abilitato): Harmony - enabled: False in proxied_nodes, connected: False in devices, IP assente
            {
                "id": "dev_harmony",
                "mac": "11:22:33:44:55:03",
                "hostname": "Harmony Echo Dot",
                "ip": None,
                "connected": False,
                "model": "Echo Dot (5th Gen)",
                "manufacturer": "Amazon Technologies Inc.",
                "signal_rssi": -73,
                "connected_eero_name": "Ironworks",
                "channel": 40,
                "wireless": True,
            },
            # Echo 4 (NON abilitato): Spectre Echo
            {
                "id": "dev_spectre",
                "mac": "aa:bb:cc:dd:ee:04",
                "hostname": "Spectre Echo",
                "ip": "192.168.4.63",
                "connected": True,
                "model": "Echo",
                "manufacturer": "Amazon",
            },
            # Echo 5 (NON abilitato): Office Echo
            {
                "id": "dev_office_echo",
                "mac": "aa:bb:cc:dd:ee:05",
                "hostname": "Office Echo",
                "ip": "192.168.4.40",
                "connected": True,
                "model": "Echo",
                "manufacturer": "Amazon",
            },
            # Echo 6 (NON abilitato): Echo (4th Gen) 2
            {
                "id": "dev_echo4",
                "mac": "aa:bb:cc:dd:ee:06",
                "hostname": "Echo (4th Gen) 2",
                "ip": "192.168.4.67",
                "connected": True,
                "model": "Echo (4th Gen)",
                "manufacturer": "Amazon",
            },
        ]

        known_specs = {}
        result = BackgroundPoller.reconcile_echo_extender_nodes(
            base_eeros, devices, network_details=network_details, known_specs=known_specs
        )

        result_names = [n["name"] for n in result]

        # Verifica 1: DEVONO esserci ESATTAMENTE 6 nodi (3 fisici + 3 Built-in)
        self.assertEqual(len(result), 6, f"Expected 6 nodes, got {len(result)}: {result_names}")

        # Verifica 2: I 3 Echo abilitati DEVONO essere presenti
        self.assertIn("Oasis Echo Spot", result_names)
        self.assertIn("Miami Echo", result_names)
        self.assertIn("Harmony Echo Dot", result_names)

        # Verifica 3: Gli Echo NON abilitati NON devono comparire tra i nodi mesh
        self.assertNotIn("Spectre Echo", result_names)
        self.assertNotIn("Office Echo", result_names)
        self.assertNotIn("Echo (4th Gen) 2", result_names)

        # Verifica 4: Tutti e 3 i nodi Built-in DEVONO essere ONLINE (green indicator)
        oasis_node = next(n for n in result if n["name"] == "Oasis Echo Spot")
        self.assertEqual(oasis_node["status"], "online")
        self.assertEqual(oasis_node["ip"], "192.168.4.50")
        self.assertEqual(oasis_node["mac_address"], "11:22:33:44:55:01")
        self.assertEqual(oasis_node["connected_clients_count"], 1)

        miami_node = next(n for n in result if n["name"] == "Miami Echo")
        self.assertEqual(miami_node["status"], "online")
        self.assertEqual(miami_node["ip"], "192.168.4.51")
        self.assertEqual(miami_node["connected_clients_count"], 0)

        harmony_node = next(n for n in result if n["name"] == "Harmony Echo Dot")
        self.assertEqual(harmony_node["status"], "online")
        self.assertEqual(harmony_node["mac_address"], "11:22:33:44:55:03")

    def test_device_normalizer_echo_wifi_connected_fallback(self):
        """Verifica che _normalize_device imposti connected=True per Echo con telemetria Wi-Fi attiva."""
        raw_dev = {
            "id": "dev_echo_test",
            "nickname": "Harmony Echo Dot",
            "mac": "40:d7:2e:01:02:03",
            "model": "Echo Dot (5th Gen)",
            "connected": False,  # eero cloud invia False
            "status": "disconnected",
            "connectivity": {
                "signal": "-73 dBm",
                "rx_bitrate": "6 Mbps",
                "tx_bitrate": "6 Mbps",
                "frequency": "5 GHz",
                "channel": 40,
            },
            "source": {
                "location": "Ironworks",
            },
        }
        client = EeroClient()
        norm = client._normalize_device(raw_dev)
        self.assertTrue(norm["connected"], "Echo device with live Wi-Fi signal and source node should be marked connected")
        self.assertEqual(norm["connected_eero_name"], "Ironworks")
        self.assertEqual(norm["signal_rssi"], -73)

    def test_echo_builtin_user_configured_metadata_with_zero_clients(self):
        """Verifica che un Echo marcato is_echo_builtin compaia come nodo mesh anche senza proxied_nodes e con 0 client."""
        base_eeros = [
            {"id": "eero_01", "name": "Studio", "is_gateway": True, "status": "online"},
            {"id": "eero_02", "name": "Ironworks", "is_gateway": False, "status": "online"},
        ]
        devices = [
            {
                "id": "dev_echo_harmony",
                "hostname": "Harmony Echo Dot",
                "mac": "fc:e9:d8:e6:71:ac",
                "ip": "192.168.4.52",
                "model": "Echo Dot (5th Gen)",
                "connected": True,
                "connected_eero_name": "Studio",
                "is_echo_builtin": True,  # Abilitato manualmente o persistito
            },
            {
                "id": "dev_echo_speaker",
                "hostname": "Normal Living Room Echo",
                "mac": "11:22:33:44:55:99",
                "ip": "192.168.4.99",
                "model": "Echo (4th Gen)",
                "connected": True,
                "connected_eero_name": "Studio",
                "is_echo_builtin": False,  # Non abilitato
            }
        ]
        # Nessun proxied_nodes nei dettagli di rete, 0 client connessi ad Harmony Echo Dot
        result = BackgroundPoller.reconcile_echo_extender_nodes(
            base_eeros, devices, network_details={}, known_specs={}
        )
        result_names = [n["name"] for n in result]

        self.assertIn("Harmony Echo Dot", result_names, "Harmony Echo Dot con is_echo_builtin deve comparire tra i nodi")
        self.assertNotIn("Normal Living Room Echo", result_names, "Echo non abilitato non deve comparire tra i nodi")

        harmony_node = next(n for n in result if n["name"] == "Harmony Echo Dot")
        self.assertEqual(harmony_node["status"], "online")
        self.assertEqual(harmony_node["connected_clients_count"], 0)
        self.assertEqual(harmony_node["ip"], "192.168.4.52")
        self.assertEqual(harmony_node["mac_address"], "fc:e9:d8:e6:71:ac")
        self.assertTrue(harmony_node["is_echo_node"])

    def test_echo_builtin_rename_deduplicates_by_id_and_uses_custom_name(self):
        """Regression: renaming an Echo Built-in device must not emit duplicate nodes with the same ID."""
        base_eeros = [
            {"id": "11853450", "name": "Soggiorno", "is_gateway": True, "status": "online", "mac_address": "d0:16:7c:9d:78:a0"},
        ]
        stale_known_specs = {
            "none": {
                "name": "none",
                "id": "689fd43a6020",
                "ip": "192.168.4.38",
                "mac": "68:9f:d4:3a:60:20",
                "model": "Amazon Echo (eero Built-in)",
                "status": "online",
            }
        }
        devices = [
            {
                "id": "689fd43a6020",
                "hostname": "none",
                "nickname": "none",
                "custom_name": "Eco Dot",
                "mac": "68:9f:d4:3a:60:20",
                "ip": "192.168.4.38",
                "model": "Amazon Echo (eero Built-in)",
                "connected": True,
                "connected_eero_name": "Soggiorno",
                "is_echo_builtin": True,
            }
        ]
        result = BackgroundPoller.reconcile_echo_extender_nodes(
            base_eeros, devices, network_details={}, known_specs=stale_known_specs
        )
        echo_nodes = [n for n in result if n.get("is_echo_node")]
        self.assertEqual(len(echo_nodes), 1, f"Expected exactly 1 Echo node, got {echo_nodes}")
        self.assertEqual(echo_nodes[0]["name"], "Eco Dot")
        self.assertEqual(echo_nodes[0]["id"], "689fd43a6020")
        ids = [n["id"] for n in result]
        self.assertEqual(len(ids), len(set(ids)), f"Duplicate node IDs found: {ids}")
        self.assertNotIn("none", stale_known_specs)
        self.assertIn("eco dot", stale_known_specs)

    def test_update_cached_device_metadata_rename_and_disable_echo_builtin(self):
        poller = BackgroundPoller()
        poller.cached_network = {}
        poller.cached_devices = [
            {
                "id": "689fd43a6020",
                "hostname": "none",
                "nickname": "none",
                "custom_name": "none",
                "mac": "68:9f:d4:3a:60:20",
                "ip": "192.168.4.38",
                "model": "Amazon Echo (eero Built-in)",
                "connected": True,
                "is_echo_builtin": True,
            }
        ]
        poller._known_echo_specs = {
            "none": {
                "name": "none",
                "id": "689fd43a6020",
                "ip": "192.168.4.38",
                "mac": "68:9f:d4:3a:60:20",
                "model": "Amazon Echo (eero Built-in)",
                "status": "online",
            }
        }
        poller.cached_eeros = [
            {"id": "11853450", "name": "Soggiorno", "is_gateway": True, "status": "online"},
            {"id": "689fd43a6020", "name": "none", "is_echo_node": True, "status": "online"},
        ]

        # Rename: stale "none" disappears and only "Eco Dot" remains
        poller.update_cached_device_metadata("68:9f:d4:3a:60:20", {"custom_name": "Eco Dot", "is_echo_builtin": True})
        echo_after_rename = [n for n in poller.cached_eeros if n.get("is_echo_node")]
        self.assertEqual([n["name"] for n in echo_after_rename], ["Eco Dot"])
        self.assertEqual(list(poller._known_echo_specs.keys()), ["eco dot"])

        # Disable: Echo node is cleanly removed from cached_eeros and _known_echo_specs
        poller.update_cached_device_metadata("68:9f:d4:3a:60:20", {"is_echo_builtin": False})
        self.assertEqual([n for n in poller.cached_eeros if n.get("is_echo_node")], [])
        self.assertEqual(poller._known_echo_specs, {})

    def test_is_echo_builtin_eligible_matrix(self):
        from app.services.eero.devices import is_echo_builtin_eligible

        # Eligible devices
        eligible = [
            {"model": "Echo Dot (5th Gen)", "manufacturer": "Amazon", "hostname": "Bedroom Echo"},
            {"model": "Echo Dot (4th Gen)", "manufacturer": "Amazon Technologies Inc.", "hostname": "Echo Dot"},
            {"model": "Echo (4th Gen)", "manufacturer": "Amazon", "hostname": "Living Room Echo"},
            {"model": "Echo Pop", "manufacturer": "Amazon", "hostname": "Office Pop"},
            {"model": "Echo Spot", "manufacturer": "Amazon", "hostname": "Oasis"},
            {"model": "", "manufacturer": "Amazon", "hostname": "Echo Dot", "device_type": "smart_speaker"},
            {"model": "Unknown", "manufacturer": "", "hostname": "Custom Speaker", "is_proxied_node": True},
        ]
        for dev in eligible:
            self.assertTrue(is_echo_builtin_eligible(dev), f"Expected eligible: {dev}")

        # Incompatible devices
        incompatible = [
            {"model": "Galaxy A54", "manufacturer": "Samsung", "hostname": "A54-Enrico"},
            {"model": "Deumidificatore", "manufacturer": "Tuya", "hostname": "Deumidificatore"},
            {"model": "Gaming PC", "manufacturer": "Dell", "hostname": "PC-Enrico"},
            {"model": "Fire TV Stick 4K", "manufacturer": "Amazon", "hostname": "Fire TV Stick Sala"},
            {"model": "Kindle Paperwhite", "manufacturer": "Amazon", "hostname": "Kindle"},
            {"model": "Ring Doorbell", "manufacturer": "Ring", "hostname": "Front Door"},
            {"model": "Echo Show 8", "manufacturer": "Amazon", "hostname": "Kitchen Show"},
            {"model": "Echo Studio", "manufacturer": "Amazon", "hostname": "Studio Speaker"},
            {"model": "Echo Dot (3rd Gen)", "manufacturer": "Amazon", "hostname": "Old Dot"},
            {"model": "Echo (2nd Gen)", "manufacturer": "Amazon", "hostname": "Old Echo"},
        ]
        for dev in incompatible:
            self.assertFalse(is_echo_builtin_eligible(dev), f"Expected incompatible: {dev}")

    def test_save_device_metadata_rejects_incompatible_echo_builtin_and_allows_disable(self):
        import asyncio
        import json
        import os
        import tempfile
        from pathlib import Path
        from fastapi.testclient import TestClient
        from app.config import settings
        from app.main import app
        from app.services.db import db_service
        from app.services.poller import background_poller

        os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_echo_compat_"))
        orig_demo = settings.demo_mode
        orig_auth = settings.require_local_auth
        orig_devices = background_poller.cached_devices
        orig_eeros = background_poller.cached_eeros
        try:
            settings.demo_mode = True
            settings.require_local_auth = False
            asyncio.run(db_service.init_db())
            background_poller.cached_devices = [
                {
                    "id": "dev_fire",
                    "mac": "84:28:59:e8:86:d7",
                    "hostname": "Fire TV Stick 4K Sala",
                    "manufacturer": "Amazon",
                    "model": "Fire TV Stick 4K",
                    "connected": True,
                },
                {
                    "id": "dev_echo5",
                    "mac": "68:9f:d4:3a:60:20",
                    "hostname": "Echo Dot",
                    "manufacturer": "Amazon",
                    "model": "Echo Dot (5th Gen)",
                    "connected": True,
                },
            ]
            background_poller.cached_eeros = [{"id": "gw1", "name": "Soggiorno", "is_gateway": True, "status": "online"}]
            client = TestClient(app)

            # Incompatible enable -> 400
            r_bad = client.post("/api/devices/84:28:59:e8:86:d7/metadata", json={"is_echo_builtin": True})
            self.assertEqual(r_bad.status_code, 400)

            # Incompatible disable -> 200 (users can always turn off previously enabled flag)
            r_off = client.post("/api/devices/84:28:59:e8:86:d7/metadata", json={"is_echo_builtin": False})
            self.assertEqual(r_off.status_code, 200)

            # Compatible enable -> 200
            r_ok = client.post("/api/devices/68:9f:d4:3a:60:20/metadata", json={"is_echo_builtin": True})
            self.assertEqual(r_ok.status_code, 200)

            # 9-language i18n check
            for lang in ("en", "it", "fr", "es", "de", "nl", "pt", "pl", "el"):
                fe = json.loads(Path(f"app/static/locales/{lang}.json").read_text(encoding="utf-8"))
                be = json.loads(Path(f"app/i18n_locales/{lang}/devices.json").read_text(encoding="utf-8"))
                self.assertTrue(fe["device_modal"].get("echo_builtin_incompatible"), f"Missing FE key in {lang}")
                self.assertTrue(be.get("echo_builtin_incompatible"), f"Missing BE key in {lang}")
        finally:
            settings.demo_mode = orig_demo
            settings.require_local_auth = orig_auth
            background_poller.cached_devices = orig_devices
            background_poller.cached_eeros = orig_eeros

    def test_echo_builtin_propagates_real_model_name(self):
        base_eeros = [{"id": "gw1", "name": "Soggiorno", "is_gateway": True, "status": "online"}]
        devices = [
            {
                "id": "689fd43a6020",
                "mac": "68:9f:d4:3a:60:20",
                "hostname": "689fd43a6020",
                "custom_name": "Eco Dot",
                "manufacturer": "Amazon Technologies Inc.",
                "model_name": "Echo Dot (5th Gen)",
                "ip": "192.168.4.38",
                "connected": True,
                "is_echo_builtin": True,
            }
        ]
        res = BackgroundPoller.reconcile_echo_extender_nodes(base_eeros, devices, {}, {})
        echo_node = next(n for n in res if n.get("is_echo_node"))
        self.assertEqual(echo_node["model"], "Echo Dot (5th Gen)")
        self.assertEqual(echo_node["model_name"], "Echo Dot (5th Gen)")
        self.assertEqual(echo_node["manufacturer"], "Amazon Technologies Inc.")

    def test_amazon_product_images_assets_and_js_resolver(self):
        import re
        import shutil
        import subprocess
        from pathlib import Path
        from PIL import Image

        expected_slugs = [
            "echo-dot",
            "echo-dot-gen3",
            "echo-4th-gen",
            "echo-pop",
            "echo-spot",
            "echo-show",
            "echo-studio",
            "fire-tv-stick",
            "fire-tv-cube",
            "kindle",
            "fire-tablet",
            "ring-camera",
        ]
        img_dir = Path("app/static/img/products")
        for slug in expected_slugs:
            p = img_dir / f"{slug}.png"
            self.assertTrue(p.exists(), f"Missing Amazon product PNG: {p}")
            im = Image.open(p)
            self.assertEqual(im.mode, "RGBA", f"{p} must be RGBA")
            alpha_min, _ = im.getchannel("A").getextrema()
            self.assertEqual(alpha_min, 0, f"{p} must have transparent background pixels")

        if shutil.which("node") is None:
            self.fail("node is required to test getAmazonProductImage / getEeroProductImage")

        mesh_src = Path("app/static/js/modules/mesh.js").read_text(encoding="utf-8")
        m_amz = re.search(r"(getAmazonProductImage\(item\)\s*\{.*?\n    \}),\s*\n\s*getEeroProductImage", mesh_src, re.DOTALL)
        m_eero = re.search(r"(getEeroProductImage\(node\)\s*\{.*?\n    \}),", mesh_src, re.DOTALL)
        self.assertIsNotNone(m_amz, "getAmazonProductImage not found in mesh.js")
        self.assertIsNotNone(m_eero, "getEeroProductImage not found in mesh.js")

        js = f"""
const assert = require('assert');
const obj = {{
  {m_amz.group(1)},
  {m_eero.group(1)}
}};
const cases = [
  [{{ manufacturer: 'Amazon Technologies Inc.', model_name: 'Echo Dot (5th Gen)', hostname: '689fd43a6020' }}, '/static/img/products/echo-dot.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Echo Dot (3rd Gen)' }}, '/static/img/products/echo-dot-gen3.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Echo (4th Gen)' }}, '/static/img/products/echo-4th-gen.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Echo Pop' }}, '/static/img/products/echo-pop.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Echo Spot' }}, '/static/img/products/echo-spot.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Echo Show 8' }}, '/static/img/products/echo-show.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Echo Studio' }}, '/static/img/products/echo-studio.png'],
  [{{ manufacturer: 'Amazon', hostname: 'Fire TV Stick 4K Sala' }}, '/static/img/products/fire-tv-stick.png'],
  [{{ manufacturer: 'Amazon', hostname: 'FireTV Bedroom' }}, '/static/img/products/fire-tv-stick.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Fire TV Cube' }}, '/static/img/products/fire-tv-cube.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Kindle Paperwhite' }}, '/static/img/products/kindle.png'],
  [{{ manufacturer: 'Amazon', model_name: 'Fire HD 10' }}, '/static/img/products/fire-tablet.png'],
  [{{ manufacturer: 'Ring', model_name: 'Video Doorbell' }}, '/static/img/products/ring-camera.png'],
  [{{ manufacturer: '', hostname: 'Blink Mini Kitchen' }}, '/static/img/products/ring-camera.png'],
  [{{ manufacturer: '', hostname: 'Ring Floodlight Cam' }}, '/static/img/products/ring-camera.png'],
  [{{ manufacturer: 'Samsung', model_name: 'Galaxy A54', hostname: 'A54-Enrico' }}, null],
  [{{ manufacturer: 'Synology', model_name: 'DS920+', hostname: 'Home NAS' }}, null],
  [{{ manufacturer: 'Tuya', hostname: 'Deumidificatore' }}, null],
];
for (const [dev, expected] of cases) {{
  assert.strictEqual(obj.getAmazonProductImage(dev), expected, JSON.stringify(dev));
}}
assert.strictEqual(
  obj.getEeroProductImage({{ is_echo_node: true, model: 'Echo Dot (5th Gen)', manufacturer: 'Amazon Technologies Inc.' }}),
  '/static/img/products/echo-dot.png'
);
assert.strictEqual(
  obj.getEeroProductImage({{ is_echo_node: true, model: 'Amazon Echo (eero Built-in)' }}),
  '/static/img/products/echo-4th-gen.png'
);
console.log('AMAZON_IMAGES_OK');
"""
        proc = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, f"node failed:\n{proc.stdout}\n{proc.stderr}")
        self.assertIn("AMAZON_IMAGES_OK", proc.stdout)



class TestIssue135FrontendMethodCalls(unittest.TestCase):
    """Saving device details with the eero Built-in toggle showed
    "Save Error: this.fetchMeshNodes is not a function": the save handler
    called a method that was never defined. Guard the whole component,
    which on 1.8.0 is app.js plus the modules merged into it."""

    def test_every_this_method_call_is_defined(self):
        import re
        from pathlib import Path

        files = [Path("app/static/js/app.js")] + sorted(Path("app/static/js/modules").glob("*.js"))
        js = "".join(f.read_text(encoding="utf-8") for f in files)
        defined = set(re.findall(r"^\s*(?:async\s+)?(?:get\s+)?([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{", js, re.M))
        defined |= set(re.findall(r"^\s*([A-Za-z_$][\w$]*)\s*:", js, re.M))
        called = set(re.findall(r"this\.([A-Za-z_$][\w$]*)\s*\(", js))
        alpine_magics = {"$nextTick", "$watch", "$dispatch"}
        self.assertEqual(sorted(called - defined - alpine_magics), [])


if __name__ == "__main__":
    unittest.main()
