"""eero UI parity #2: network / per-node transfer summary."""
import os
import tempfile
import unittest

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_transfer_test_"))

from app.services.eero.transfer import local_transfer_by_node, summarize_transfer  # noqa: E402


class TestLocal(unittest.TestCase):
    def test_groups_by_node_and_totals(self):
        eeros = [{"id": "a", "name": "Gateway"}, {"id": "b", "name": "Study"}, {"id": "c", "name": "Idle"}]
        devices = [
            {"rx_bytes": 100, "tx_bytes": 10, "connected_eero_id": "a"},
            {"rx_bytes": 50, "tx_bytes": 5, "connected_eero_id": "b"},
            {"rx_bytes": 25, "tx_bytes": 2, "connected_eero_id": "b"},
            {"rx_bytes": None, "tx_bytes": None, "connected_eero_id": "a"},
        ]
        out = local_transfer_by_node(devices, eeros)
        self.assertEqual((out["download_bytes"], out["upload_bytes"], out["clients"]), (175, 17, 4))
        by = {n["id"]: n for n in out["nodes"]}
        self.assertEqual((by["b"]["download_bytes"], by["b"]["clients"]), (75, 2))
        self.assertEqual(by["c"]["clients"], 0)
        self.assertEqual(out["nodes"][0]["id"], "a")  # sorted by volume

    def test_unknown_node_is_added_and_empty_inputs(self):
        out = local_transfer_by_node([{"rx_bytes": 1, "tx_bytes": 1, "connected_eero_id": "z", "connected_eero_name": "Ghost"}], [])
        self.assertEqual(out["nodes"][0]["name"], "Ghost")
        self.assertEqual(local_transfer_by_node([], [])["nodes"], [])


class TestSummarize(unittest.TestCase):
    def test_flat_wrapped_and_nested(self):
        self.assertEqual(summarize_transfer({"download_bytes": 5, "upload_bytes": 2}), {"download_bytes": 5.0, "upload_bytes": 2.0})
        self.assertEqual(summarize_transfer({"rx_bytes": {"value": 9}, "tx_bytes": {"value": 3}}), {"download_bytes": 9.0, "upload_bytes": 3.0})
        self.assertEqual(summarize_transfer({"data": {"down": 7, "up": 1}}), {"download_bytes": 7.0, "upload_bytes": 1.0})

    def test_list_sums_and_unknown_is_none(self):
        self.assertEqual(summarize_transfer([{"rx_bytes": 1, "tx_bytes": 2}, {"rx_bytes": 3, "tx_bytes": 4}]), {"download_bytes": 4.0, "upload_bytes": 6.0})
        self.assertIsNone(summarize_transfer({"foo": "bar"}))
        self.assertIsNone(summarize_transfer(None))
        self.assertIsNone(summarize_transfer({"download": True}))


if __name__ == "__main__":
    unittest.main()
