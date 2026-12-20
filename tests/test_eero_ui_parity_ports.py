"""eero UI parity #1: per-node Ethernet ports / LLDP wiring normalizer (shape captured from a live eero Pro 6 mesh)."""
import os
import tempfile
import unittest

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_ports_test_"))

from app.services.eero.ports import normalize_node_ports  # noqa: E402

GATEWAY = {"ethernet_status": {"statuses": [
    {"interfaceNumber": 0, "hasCarrier": True, "speed": "P1000", "isWanPort": False, "neighbor": None,
     "lldpInfo": [{"systemDescription": "eero Pro 6", "managementIpv4Address": "192.0.2.10",
                   "chassisId": "9c:0b:05:8a:fe:e0", "portId": "2", "portDescription": "eth1",
                   "macAddress": "9c:0b:05:8a:fe:e1", "systemName": "eero"}],
     "port_name": "1", "poe": None, "bandwidth_usage": {"tx_bytes": 99717857, "rx_bytes": 0}},
    {"interfaceNumber": 1, "hasCarrier": False, "speed": "P10", "isWanPort": True, "neighbor": None,
     "lldpInfo": [], "port_name": "2", "bandwidth_usage": None},
]}}
DOWNSTREAM = {"ethernet_status": {"statuses": [
    {"interfaceNumber": 1, "hasCarrier": True, "speed": "P1000", "isWanPort": True,
     "neighbor": {"type": "EERO", "metadata": {"port": 0, "port_name": "1", "location": "Main Gateway", "url": "/2.2/eeros/100001"}},
     "lldpInfo": [], "port_name": "2", "derated_reason": "cable", "original_speed": "P2500"},
]}}


class TestNormalizePorts(unittest.TestCase):
    def test_gateway_lan_port_with_lldp(self):
        p = normalize_node_ports(GATEWAY)[0]
        self.assertTrue(p["link"])
        self.assertEqual((p["port"], p["role"], p["speed_mbps"], p["speed_label"]), ("1", "lan", 1000, "1 Gbps"))
        self.assertEqual(p["tx_bytes"], 99717857)
        self.assertEqual(p["lldp"][0]["ip"], "192.0.2.10")
        self.assertEqual(p["lldp"][0]["name"], "eero")

    def test_down_port_has_no_speed_and_zero_traffic(self):
        p = normalize_node_ports(GATEWAY)[1]
        self.assertFalse(p["link"])
        self.assertEqual(p["speed_mbps"], 0)
        self.assertEqual(p["role"], "wan")
        self.assertEqual(p["tx_bytes"], 0)

    def test_eero_neighbor_and_derating(self):
        p = normalize_node_ports(DOWNSTREAM)[0]
        # eero flags the port as WAN, but it is cabled to another eero: that is the node's wired uplink
        self.assertEqual(p["role"], "uplink")
        self.assertEqual(p["neighbor"], {"type": "EERO", "name": "Main Gateway", "port": "1", "node_id": "100001"})
        self.assertEqual(p["derated_reason"], "cable")
        self.assertEqual(p["original_speed_label"], "2.5 Gbps")

    def test_wireless_or_malformed_nodes_yield_no_ports(self):
        self.assertEqual(normalize_node_ports({}), [])
        self.assertEqual(normalize_node_ports({"ethernet_status": {"statuses": []}}), [])
        self.assertEqual(normalize_node_ports({"ethernet_status": None}), [])
        self.assertEqual(normalize_node_ports({"ethernet_status": {"statuses": ["x", None]}}), [])


if __name__ == "__main__":
    unittest.main()
