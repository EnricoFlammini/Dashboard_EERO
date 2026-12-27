"""Issue #198: a session is renewed while in use instead of always ending 7 days after the login."""
import asyncio
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.config import settings
from app.main import app
from app.services.db import SESSION_MAX_DAYS, DBService, db_service


class SessionRenewalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = patch.object(db_service, "db_path", Path(tmp.name) / "test.db")
        patcher.start()
        self.addCleanup(patcher.stop)
        asyncio.run(db_service.init_db())
        self.user_id = asyncio.run(self._add_user())

    async def _add_user(self):
        async with db_service.get_connection() as db:
            cursor = await db.execute(
                "INSERT INTO local_users (username, password_hash, salt, is_admin, is_active) VALUES ('anna', 'x', 'y', 1, 1);"
            )
            await db.commit()
            return cursor.lastrowid

    def _session(self, days, created_ago, expires_in, legacy=False):
        async def run():
            token = await db_service.create_user_session(self.user_id, days)
            now = datetime.now(timezone.utc)
            async with db_service.get_connection() as db:
                await db.execute(
                    "UPDATE user_sessions SET created_at = ?, expires_at = ?, duration_days = ? WHERE token = ?;",
                    ((now - created_ago).isoformat(), (now + expires_in).isoformat(), None if legacy else days, token),
                )
                await db.commit()
            return token
        return asyncio.run(run())

    def _left(self, token):
        async def run():
            async with db_service.get_connection() as db:
                row = await (await db.execute("SELECT expires_at FROM user_sessions WHERE token = ?;", (token,))).fetchone()
            return datetime.fromisoformat(row["expires_at"]) - datetime.now(timezone.utc)
        return asyncio.run(run())

    def _renew(self, token):
        return asyncio.run(db_service.renew_user_session(token))

    def test_fresh_session_is_not_written_again(self):
        self.assertIsNone(self._renew(asyncio.run(db_service.create_user_session(self.user_id, 7))))

    def test_used_session_gets_its_full_length_back(self):
        for days in (7, 1):
            for legacy in (False, True):
                with self.subTest(days=days, legacy=legacy):
                    age = timedelta(days=days) / 2
                    token = self._session(days, age, timedelta(days=days) - age, legacy)
                    self.assertTrue(self._renew(token))
                    self.assertAlmostEqual(self._left(token) / timedelta(days=1), days, places=2)

    def test_admin_choice_sets_the_stay_signed_in_length(self):
        asyncio.run(db_service.set_setting("session_length_days", "365"))
        self.assertEqual(asyncio.run(db_service.get_session_length_days()), 365)
        # Longer than the 90-day cap: renewing must not cut it short, nor push it past its own length
        token = self._session(365, timedelta(days=100), timedelta(days=265))
        self.assertIsNone(self._renew(token))
        self.assertAlmostEqual(self._left(token) / timedelta(days=1), 265, places=2)

    def test_unknown_length_falls_back_to_seven_days(self):
        for value in ("abc", "0", "99999"):
            asyncio.run(db_service.set_setting("session_length_days", value))
            self.assertEqual(asyncio.run(db_service.get_session_length_days()), 7)

    def test_only_an_admin_can_change_the_length(self):
        with patch.object(settings, "require_local_auth", True):
            res = TestClient(app).post("/api/auth/local/session-length", json={"days": 365})
        self.assertIn(res.status_code, (401, 403))
        self.assertEqual(asyncio.run(db_service.get_session_length_days()), 7)

    def test_expired_session_is_not_revived(self):
        token = self._session(7, timedelta(days=8), timedelta(days=-1))
        self.assertIsNone(self._renew(token))
        self.assertIsNone(asyncio.run(db_service.get_user_by_session_token(token)))

    def test_renewal_stops_at_the_maximum_age(self):
        token = self._session(7, timedelta(days=SESSION_MAX_DAYS - 3), timedelta(days=2))
        self.assertTrue(self._renew(token))
        self.assertAlmostEqual(self._left(token) / timedelta(days=1), 3, places=2)
        self.assertIsNone(self._renew(token))

    def _me(self, token, **kwargs):
        client = TestClient(app)  # no "with": startup would launch the poller
        return client.get("/api/auth/local/me", **kwargs)

    def test_request_renews_session_and_remember_me_cookie(self):
        token = self._session(7, timedelta(days=4), timedelta(days=3))
        res = self._me(token, headers={"Cookie": f"session_token={token}"})
        self.assertEqual(res.status_code, 200)
        self.assertGreater(self._left(token), timedelta(days=6))
        cookie = res.headers["set-cookie"].lower()
        self.assertIn("httponly", cookie)
        self.assertRegex(cookie, r"max-age=60\d{4}")

    def test_short_session_cookie_still_ends_with_the_browser(self):
        token = self._session(1, timedelta(hours=12), timedelta(hours=12))
        res = self._me(token, headers={"Cookie": f"session_token={token}"})
        self.assertEqual(res.status_code, 200)
        self.assertGreater(self._left(token), timedelta(hours=23))
        self.assertNotIn("set-cookie", res.headers)

    def test_logout_is_not_undone_by_the_renewal(self):
        token = self._session(7, timedelta(days=4), timedelta(days=3))
        res = TestClient(app).post("/api/auth/local/logout", headers={"Cookie": f"session_token={token}"})
        self.assertEqual(res.status_code, 200)
        self.assertNotIn(token, res.headers.get("set-cookie", ""))
        self.assertIsNone(asyncio.run(db_service.get_user_by_session_token(token)))

    def test_failed_renewal_does_not_break_the_request(self):
        token = self._session(7, timedelta(days=4), timedelta(days=3))
        with patch.object(DBService, "renew_user_session", side_effect=RuntimeError("locked")):
            self.assertEqual(self._me(token, headers={"Cookie": f"session_token={token}"}).status_code, 200)


if __name__ == "__main__":
    unittest.main()
