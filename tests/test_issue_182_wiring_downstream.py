"""Issue #182: Wiring & ports shows "No neighbour reported" on a gateway port that feeds wired nodes.

eero names the link only from the leaf side: each wired node reports "uplink to gateway port 1",
while gateway port 1 (behind which sits an unmanaged switch) reports no neighbour. The dashboard
now reverses those links so the gateway port lists every node it feeds.
"""
import re
import unittest
from pathlib import Path

from app.services.eero.ports import link_downstream_neighbors, normalize_node_ports

ROOT = Path(__file__).resolve().parents[1]


def _status(name, *, wan=False, leaf=False, neighbor=None):
    return {"port_name": name, "hasCarrier": True, "speed": "P1000", "isWanPort": wan,
            "isLeafWiredToUpstream": leaf, "neighbor": neighbor, "lldpInfo": []}


def _eero_nb(location, port, eid):
    return {"type": "EERO", "metadata": {"location": location, "port_name": port, "url": f"/2.2/eeros/{eid}"}}


def _node(eid, location, statuses):
    n = {"id": eid, "url": f"/2.2/eeros/{eid}", "location": location, "ethernet_status": {"statuses": statuses}}
    n["ports"] = normalize_node_ports(n)
    return n


class WiringDownstreamTests(unittest.TestCase):
    def _issue_network(self):
        gw = _node("100", "Family Room", [_status("0", wan=True), _status("1")])
        living = _node("200", "Living Room", [_status("0", wan=True, neighbor=_eero_nb("Family Room", "1", "100")), _status("1")])
        office = _node("300", "Office", [_status("0", leaf=True, neighbor=_eero_nb("Family Room", "1", "100")), _status("1")])
        return link_downstream_neighbors([gw, living, office])

    def test_gateway_port_lists_both_wired_nodes(self):
        gw, living, office = self._issue_network()
        port1 = next(p for p in gw["ports"] if p["port"] == "1")
        self.assertIsNone(port1["neighbor"])
        self.assertEqual([d["name"] for d in port1["downstream"]], ["Living Room", "Office"])
        self.assertEqual([d["node_id"] for d in port1["downstream"]], ["200", "300"])
        self.assertEqual([d["port"] for d in port1["downstream"]], ["0", "0"])

    def test_other_ports_stay_empty(self):
        gw, living, office = self._issue_network()
        self.assertEqual(next(p for p in gw["ports"] if p["port"] == "0")["downstream"], [])
        for n in (living, office):
            for p in n["ports"]:
                self.assertEqual(p["downstream"], [])

    def test_unknown_parent_or_port_adds_nothing(self):
        gw = _node("100", "Family Room", [_status("1")])
        orphan = _node("200", "Attic", [_status("0", leaf=True, neighbor=_eero_nb("Gone", "1", "999"))])
        wrong_port = _node("300", "Office", [_status("0", leaf=True, neighbor=_eero_nb("Family Room", "7", "100"))])
        link_downstream_neighbors([gw, orphan, wrong_port])
        self.assertEqual(gw["ports"][0]["downstream"], [])

    def test_ui_uses_downstream_before_no_neighbour(self):
        js = (ROOT / "app/static/js/modules/mesh.js").read_text(encoding="utf-8")
        body = re.search(r"portNeighborLabel\(port\) \{(.*?)\n    \},", js, re.S).group(1)
        self.assertIn("port.downstream", body)
        self.assertLess(body.index("port.downstream"), body.index("wiring_no_neighbor"))


if __name__ == "__main__":
    unittest.main()
