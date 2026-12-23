"""Issue #121: Watchtower one-click update sends its token, hits /v1/update and is admin-only."""

import asyncio
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero-test-"))

from app.services import updater as updater_mod  # noqa: E402
from app.services.updater import UpdaterService  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


class _Resp:
    status_code = 200
    text = ""


class _FakeClient:
    calls = []

    def __init__(self, *a, **k):
        pass

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def post(self, url, headers=None):
        _FakeClient.calls.append((url, headers))
        return _Resp()


class TestWatchtowerUpdater(unittest.TestCase):
    def _svc(self, url, token):
        svc = UpdaterService()
        patcher = patch.multiple(updater_mod.settings, watchtower_url=url, watchtower_token=token)
        patcher.start()
        self.addCleanup(patcher.stop)
        return svc

    def test_bare_host_gets_update_path(self):
        self.assertEqual(self._svc("http://watchtower:8080", "").watchtower_endpoint, "http://watchtower:8080/v1/update")
        self.assertEqual(self._svc("http://watchtower:8080/", "").watchtower_endpoint, "http://watchtower:8080/v1/update")

    def test_explicit_path_is_kept(self):
        self.assertEqual(self._svc("http://wt:8080/v1/update?image=x", "").watchtower_endpoint, "http://wt:8080/v1/update?image=x")

    def test_token_sent_as_bearer(self):
        self.assertEqual(self._svc("http://wt:8080", " s3cret ").watchtower_headers, {"Authorization": "Bearer s3cret"})
        self.assertEqual(self._svc("http://wt:8080", "").watchtower_headers, {})

    def test_trigger_posts_with_token(self):
        svc = self._svc("http://watchtower:8080", "tok")
        _FakeClient.calls = []
        with patch.object(updater_mod.httpx, "AsyncClient", _FakeClient):
            res = asyncio.run(svc.trigger_update())
        self.assertEqual(res["method"], "watchtower")
        self.assertEqual(_FakeClient.calls, [("http://watchtower:8080/v1/update", {"Authorization": "Bearer tok"})])

    def test_trigger_route_is_admin_only(self):
        src = (ROOT / "app" / "routers" / "system.py").read_text(encoding="utf-8")
        line = next(l for l in src.splitlines() if "/update/trigger" in l)
        self.assertIn('"__admin__"', line)

    def test_compose_files_pass_token(self):
        for rel in ("docker-compose.yml", "docker-compose.dev.yml", "deploy/synology/docker-compose.yml"):
            self.assertIn("WATCHTOWER_TOKEN", (ROOT / rel).read_text(encoding="utf-8"), rel)


class _CutClient(_FakeClient):
    exc = None

    async def post(self, url, headers=None):
        raise _CutClient.exc


class TestConnectionCutDuringUpdate(unittest.TestCase):
    def _run(self, exc):
        _CutClient.exc = exc
        with tempfile.TemporaryDirectory() as tmp, \
                patch.multiple(updater_mod.settings, watchtower_url="http://wt:8080", watchtower_token="t", data_dir=tmp), \
                patch.object(updater_mod.httpx, "AsyncClient", _CutClient):
            svc = UpdaterService()
            try:
                res = asyncio.run(svc.trigger_update())
            except RuntimeError as e:
                res = e
            return res, svc.read_update_status()

    def test_timeout_after_send_counts_as_started(self):
        res, status = self._run(updater_mod.httpx.ReadTimeout(""))
        self.assertTrue(res["success"])
        self.assertEqual(status["state"], "pending")

    def test_connection_dropped_counts_as_started(self):
        res, status = self._run(updater_mod.httpx.RemoteProtocolError("closed"))
        self.assertTrue(res["success"])
        self.assertEqual(status["state"], "pending")

    def test_unreachable_watchtower_is_a_failure(self):
        res, status = self._run(updater_mod.httpx.ConnectError("refused"))
        self.assertIsInstance(res, RuntimeError)
        self.assertEqual(status["state"], "failed")


class TestImageIdentityAndConfirmation(unittest.TestCase):
    def test_parse_image_ref(self):
        from app.services.updater import parse_image_ref
        self.assertEqual(parse_image_ref("enricoflammini/eero-dashboard:test"), ("enricoflammini/eero-dashboard", "test"))
        self.assertEqual(parse_image_ref("enricoflammini/eero-dashboard"), ("enricoflammini/eero-dashboard", "latest"))
        self.assertEqual(parse_image_ref("reg:5000/a/b@sha256:abc"), ("reg:5000/a/b", "latest"))
        self.assertEqual(parse_image_ref("reg:5000/a/b:1.8.2"), ("reg:5000/a/b", "1.8.2"))

    def test_digests_match(self):
        from app.services.updater import digests_match
        self.assertTrue(digests_match("sha256:a", ["sha256:z", "sha256:a"]))
        self.assertFalse(digests_match("sha256:a", ["sha256:b", None]))
        self.assertFalse(digests_match(None, ["sha256:b"]))

    def _svc(self, tmp):
        svc = UpdaterService()
        p = patch.object(updater_mod.settings, "data_dir", tmp)
        p.start(); self.addCleanup(p.stop)
        return svc

    def test_pending_update_confirmed_after_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            svc = self._svc(tmp)
            svc._self_image = {"tag": "test", "digest": "sha256:old"}
            svc.record_update_requested("watchtower", "test")
            self.assertEqual(svc.read_update_status()["state"], "pending")
            svc._self_image = {"tag": "test", "digest": "sha256:new"}
            res = asyncio.run(svc.finalize_pending_update())
            self.assertEqual(res["state"], "updated")

    def test_pending_update_unchanged_when_same_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            svc = self._svc(tmp)
            svc._self_image = {"tag": "latest", "digest": "sha256:same"}
            svc.record_update_requested("docker_socket", "latest")
            res = asyncio.run(svc.finalize_pending_update())
            self.assertEqual(res["state"], "unchanged")


    def test_failed_trigger_is_not_reported_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            svc = self._svc(tmp)
            svc._self_image = {"tag": "latest", "digest": None}
            svc.record_update_requested("watchtower", "latest")
            svc.record_update_failed("401")
            self.assertEqual(svc.read_update_status()["state"], "failed")
            res = asyncio.run(svc.finalize_pending_update())
            self.assertEqual(res["state"], "failed")


if __name__ == "__main__":
    unittest.main()
