"""Issue #238: time cutoffs must hold for both stored formats ('...T...Z' and '... ...')."""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from app.services import db as db_module
from app.services.db import db_service

MAC = "aa:bb:cc:dd:ee:01"
NOON = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)
AFTER_MIDNIGHT = datetime(2027, 1, 1, 0, 2, tzinfo=timezone.utc)
FORMATS = ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S")


class SignalCutoffTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = patch.object(db_service, "db_path", Path(tmp.name) / "test.db")
        patcher.start()
        self.addCleanup(patcher.stop)
        await db_service.init_db()

    def _freeze(self, now):
        clock = patch.object(db_module, "datetime", wraps=datetime)
        clock.start().now.return_value = now
        self.addCleanup(clock.stop)

    async def _add(self, now, minutes_ago, fmt, rssi=-85):
        ts = (now - timedelta(minutes=minutes_ago)).strftime(fmt)
        async with db_service.get_connection() as db:
            await db.execute(
                "INSERT INTO device_signal_history (timestamp, mac_address, hostname, signal_rssi, is_demo)"
                " VALUES (?, ?, ?, ?, 0)", (ts, MAC, f"{minutes_ago}min", rssi))
            await db.commit()

    async def _left(self):
        async with db_service.get_connection() as db:
            rows = await (await db.execute("SELECT hostname FROM device_signal_history")).fetchall()
        return sorted(r["hostname"] for r in rows)

    async def test_exit_cleanup_removes_only_the_last_minutes(self):
        for now in (NOON, AFTER_MIDNIGHT):
            for fmt in FORMATS:
                with self.subTest(now=now, fmt=fmt):
                    self._freeze(now)
                    async with db_service.get_connection() as db:
                        await db.execute("DELETE FROM device_signal_history")
                        await db.commit()
                    for minutes in (1, 4, 6, 300):
                        await self._add(now, minutes, fmt)
                    await self._add(now, 2, fmt, rssi=-50)
                    deleted = await db_service.prune_device_exit_transient_samples(MAC)
                    self.assertEqual(deleted, 2)
                    self.assertEqual(await self._left(), ["2min", "300min", "6min"])

    async def test_signal_history_respects_the_range(self):
        for fmt in FORMATS:
            with self.subTest(fmt=fmt):
                self._freeze(NOON)
                await self._add(NOON, 30, fmt)
                await self._add(NOON, 90, fmt)
        rows = await db_service.get_device_signal_history(MAC, range_hours=1)
        self.assertEqual([r["hostname"] for r in rows], ["30min", "30min"])


if __name__ == "__main__":
    unittest.main()
