"""
Demo mode: every demo client maps to the mesh node its fixture names.

The normalizer (eero/devices.py) reads a client's node only from eero's "source" object; the demo
fixtures used to set connected_eero_id/_name only, so most demo clients showed no node and wired
ones fell back to the gateway. _init_demo_state() now derives "source" from those fields.
"""
import os
import tempfile
import unittest

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_demo_nodes_test_"))

from app.services.eero_client import EeroClient  # noqa: E402


class TestDemoDeviceNodes(unittest.TestCase):
    def test_every_demo_device_maps_to_its_node(self):
        client = EeroClient()
        client._init_demo_state()
        checked = 0
        for net_id, net in client._demo_networks_store.items():
            node_ids = {e["id"] for e in net["eeros"]}
            for raw in net["devices"]:
                expected = raw.get("connected_eero_id")
                if not expected:
                    continue
                self.assertIn(expected, node_ids, f"{net_id}/{raw.get('id')} names an unknown node")
                norm = client._normalize_device(dict(raw))
                self.assertEqual(norm["connected_eero_id"], expected, f"{net_id}/{raw.get('id')}")
                self.assertEqual(norm["connected_eero_name"], raw.get("connected_eero_name"))
                checked += 1
        self.assertGreaterEqual(checked, 15)


if __name__ == "__main__":
    unittest.main()
