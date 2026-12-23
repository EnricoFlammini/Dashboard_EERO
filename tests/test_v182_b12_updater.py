"""v1.8.2 Build 12: the update button unlocks by itself and the Docker socket never fakes an update."""
import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.services import updater as updater_mod
from app.services.updater import UPDATE_LOCK_SECONDS, UpdaterService

ROOT = Path(__file__).resolve().parents[1]


class _Response:
    text = ""

    def __init__(self, status_code):
        self.status_code = status_code


def _client(result):
    class Client:
        calls = 0

        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None):
            Client.calls += 1
            if isinstance(result, Exception):
                raise result
            return _Response(result)

    return Client


class UpdaterBuild12Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.svc = UpdaterService()
        self.svc._self_image = {"tag": "test", "digest": None}
        status_path = patch.object(UpdaterService, "_status_path", Path(tmp.name) / "update_status.json")
        status_path.start()
        self.addCleanup(status_path.stop)

    def _settings(self, url):
        return patch.multiple(updater_mod.settings, watchtower_url=url, watchtower_token="t")

    def test_lock_expires_when_no_restart_happens(self):
        for result in (200, updater_mod.httpx.ReadTimeout("")):
            with self.subTest(result=result):
                client = _client(result)
                self.svc._updating_until = 0.0
                with self._settings("http://wt:8080"), patch.object(updater_mod.httpx, "AsyncClient", client):
                    asyncio.run(self.svc.trigger_update())
                    self.assertEqual(asyncio.run(self.svc.trigger_update())["status"], "in_progress")
                    self.assertEqual(client.calls, 1)
                    later = updater_mod.time.monotonic() + UPDATE_LOCK_SECONDS + 1
                    with patch.object(updater_mod.time, "monotonic", return_value=later):
                        self.assertFalse(self.svc.is_updating)
                        self.assertEqual(asyncio.run(self.svc.trigger_update())["method"], "watchtower")
                    self.assertEqual(client.calls, 2)

    def test_refused_request_unlocks_at_once(self):
        with self._settings("http://wt:8080"), patch.object(updater_mod.httpx, "AsyncClient", _client(401)):
            with self.assertRaises(RuntimeError):
                asyncio.run(self.svc.trigger_update())
        self.assertFalse(self.svc.is_updating)

    def test_socket_alone_returns_the_manual_command(self):
        with self._settings(""), patch.object(UpdaterService, "is_docker_socket_available", True), \
                patch.object(updater_mod.httpx, "AsyncClient", side_effect=AssertionError("no Docker call expected")):
            res = asyncio.run(self.svc.trigger_update())
        self.assertFalse(res["success"])
        self.assertEqual(res["method"], "manual")
        self.assertTrue(res["cli_command"])
        self.assertIsNone(self.svc.read_update_status())

    def test_ui_reports_a_refused_update(self):
        js = (ROOT / "app/static/js/modules/diagnostics.js").read_text(encoding="utf-8")
        body = js[js.index("async triggerAutoUpdate()"):]
        self.assertLess(body.index("if (!res.ok)"), body.index("this.pollForHealthAndReload()"))


if __name__ == "__main__":
    unittest.main()
