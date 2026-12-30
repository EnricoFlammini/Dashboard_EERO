"""v1.8.2: every permission the API asks for can be granted, and operators can use profiles."""
import re
import unittest
from pathlib import Path

import httpx

from app.main import app
from app.services.auth_service import ALL_PERMISSION_KEYS, UI_PERMISSION_KEYS, auth_service
from app.services.db import db_service

ROOT = Path(__file__).resolve().parent.parent
# Granted through another key of the permission grid (alias map in require_permission).
COVERED_BY_ALIAS = {"view_devices", "view_speedtest"}


class OperatorPermissionTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        await db_service.init_db()

    async def _headers(self, name, perms):
        digest, salt = auth_service.hash_password("TestPassword123!")
        user = await db_service.get_local_user_by_username(name)
        if user:
            await db_service.update_local_user(user["id"], permissions=perms)
        else:
            await db_service.create_local_user(
                username=name, password_hash=digest, salt=salt, display_name=name,
                role="operator", is_admin=False, permissions=perms,
            )
        async with self._client() as client:
            res = await client.post("/api/auth/local/login", json={"username": name, "password": "TestPassword123!"})
        self.assertEqual(res.status_code, 200, res.text)
        return {"Authorization": f"Bearer {res.json()['token']}"}

    def _client(self):
        return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver")

    def test_every_scope_is_in_the_permission_grid(self):
        self.assertEqual(set(ALL_PERMISSION_KEYS) - set(UI_PERMISSION_KEYS), COVERED_BY_ALIAS)

    def test_frontend_and_backend_imply_the_same_permissions(self):
        backend = (ROOT / "app/routers/dependencies.py").read_text(encoding="utf-8")
        block = backend.split("alias_map = {", 1)[1].split("\n            }", 1)[0]
        server = {k: set(re.findall(r'"(\w+)"', v)) - {k} for k, v in re.findall(r'"(\w+)": \{([^}]*)\}', block)}
        frontend = (ROOT / "app/static/js/modules/auth.js").read_text(encoding="utf-8")
        block = frontend.split("const implied = {", 1)[1].split("};", 1)[0]
        page = {k: set(re.findall(r"'(\w+)'", v)) for k, v in re.findall(r"(\w+): \[([^\]]*)\]", block)}
        self.assertTrue(server)
        self.assertEqual(server, page)

    async def _status(self, headers, method, path, **kw):
        async with self._client() as client:
            return (await client.request(method, path, headers=headers, **kw)).status_code

    async def test_view_profiles_reads_but_does_not_manage(self):
        headers = await self._headers("op_profiles_view", ["view_profiles"])
        self.assertEqual(await self._status(headers, "GET", "/api/profiles"), 200)
        self.assertEqual(await self._status(headers, "POST", "/api/profiles", json={"name": "x"}), 403)
        self.assertEqual(await self._status(headers, "POST", "/api/profiles/1/assign", json={}), 403)

    async def test_manage_profiles_also_reads_and_assigns(self):
        headers = await self._headers("op_profiles_manage", ["action_manage_profiles"])
        self.assertEqual(await self._status(headers, "GET", "/api/profiles"), 200)
        self.assertNotEqual(await self._status(headers, "POST", "/api/profiles/1/assign", json={}), 403)

    async def test_other_permissions_do_not_open_profiles(self):
        headers = await self._headers("op_profiles_off", ["view_rules", "action_manage_rules", "action_edit_devices"])
        self.assertEqual(await self._status(headers, "GET", "/api/profiles"), 403)
        self.assertEqual(await self._status(headers, "POST", "/api/profiles", json={"name": "x"}), 403)
        self.assertEqual(await self._status(headers, "DELETE", "/api/profiles/1"), 403)


if __name__ == "__main__":
    unittest.main()
