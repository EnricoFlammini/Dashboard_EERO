"""eero UI parity #6: Thread status is read-only and never exposes secrets."""
import asyncio
import os
import tempfile
import unittest

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_thread_test_"))

from app.services.eero_client import EeroClient  # noqa: E402

RAW = {
    "url": "/2.2/networks/1/thread", "enabled": False, "enable_credential_syncing": True,
    "name": "eero-thread-x", "xpan_id": "ab", "pan_id": "beef", "channel": 25,
    "master_key": "SECRET-KEY", "commissioning_credential": "SECRET-CRED",
    "border_agent": {"ip": "192.0.2.20", "port": 49191, "extra": "x"},
}


class TestThread(unittest.TestCase):
    def test_sanitize_strips_secrets(self):
        out = EeroClient._sanitize_thread(RAW)
        flat = repr(out)
        self.assertNotIn("SECRET", flat)
        self.assertNotIn("master_key", out)
        self.assertEqual(out["channel"], 25)
        self.assertEqual(out["border_agent"], {"ip": "192.0.2.20", "port": 49191})

    def test_sanitize_bad_input(self):
        self.assertIsNone(EeroClient._sanitize_thread(None))
        self.assertIsNone(EeroClient._sanitize_thread([]))
        self.assertIsNone(EeroClient._sanitize_thread({"border_agent": 1})["border_agent"])

    def test_demo_has_no_secrets(self):
        c = EeroClient()
        res = asyncio.run(c.get_thread_status())
        self.assertTrue(res["supported"])
        self.assertNotIn("SECRET", repr(res))


if __name__ == "__main__":
    unittest.main()
