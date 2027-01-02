"""v1.8.2: disabling a user or changing their password closes the sessions they have open."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from app.config import settings
from app.main import app
from app.services.auth_service import auth_service
from app.services.db import db_service


class UserSessionTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for patcher in (
            patch.object(db_service, "db_path", Path(tmp.name) / "test.db"),
            patch.object(settings, "require_local_auth", True),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        await db_service.init_db()
        self.anna, self.anna_token = await self._admin("anna")
        self.bob, self.bob_token = await self._admin("bob")

    async def _admin(self, name):
        digest, salt = auth_service.hash_password("TestPassword123!")
        user_id = await db_service.create_local_user(
            username=name, password_hash=digest, salt=salt, role="admin", is_admin=True, permissions=[],
        )
        return user_id, await db_service.create_user_session(user_id, 7)

    async def _call(self, method, path, token, **kwargs):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            res = await client.request(method, path, headers={"Authorization": f"Bearer {token}"}, **kwargs)
        return res.status_code

    async def _update(self, user_id, token, **fields):
        return await self._call("PUT", f"/api/users/{user_id}", token, json=fields)

    async def test_disabling_a_user_closes_their_sessions(self):
        self.assertEqual(await self._call("GET", "/api/users", self.bob_token), 200)
        self.assertEqual(await self._update(self.bob, self.anna_token, is_active=False), 200)
        self.assertEqual(await self._call("GET", "/api/users", self.bob_token), 401)
        self.assertEqual(await self._update(self.bob, self.bob_token, is_active=True), 401)
        # Enabling the account again does not bring the old session back
        self.assertEqual(await self._update(self.bob, self.anna_token, is_active=True), 200)
        self.assertEqual(await self._call("GET", "/api/users", self.bob_token), 401)

    async def test_session_of_a_disabled_user_is_refused_even_if_stored(self):
        self.assertEqual(await self._update(self.bob, self.anna_token, is_active=False), 200)
        token = await db_service.create_user_session(self.bob, 7)
        self.assertIsNone(await db_service.get_user_by_session_token(token))

    async def test_new_password_closes_the_sessions_of_that_user_only(self):
        self.assertEqual(await self._update(self.bob, self.anna_token, password="Another-Pass-1"), 200)
        self.assertEqual(await self._call("GET", "/api/users", self.bob_token), 401)
        self.assertEqual(await self._call("GET", "/api/users", self.anna_token), 200)

    async def test_changing_your_own_password_keeps_only_the_session_in_use(self):
        other = await db_service.create_user_session(self.anna, 7)
        self.assertEqual(await self._update(self.anna, self.anna_token, password="Another-Pass-1"), 200)
        self.assertEqual(await self._call("GET", "/api/users", self.anna_token), 200)
        self.assertEqual(await self._call("GET", "/api/users", other), 401)

    async def test_other_changes_keep_the_sessions(self):
        self.assertEqual(await self._update(self.bob, self.anna_token, display_name="Bob", is_active=True), 200)
        self.assertEqual(await self._call("GET", "/api/users", self.bob_token), 200)

    async def test_last_active_admin_cannot_be_disabled(self):
        self.assertEqual(await self._update(self.bob, self.anna_token, is_active=False), 200)
        self.assertEqual(await self._update(self.anna, self.anna_token, is_active=False), 400)
        self.assertEqual(await self._call("DELETE", f"/api/users/{self.anna}", self.anna_token), 400)
        # The disabled one does not count as an administrator, so it can go
        self.assertEqual(await self._call("DELETE", f"/api/users/{self.bob}", self.anna_token), 200)


if __name__ == "__main__":
    unittest.main()
