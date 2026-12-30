"""Desktop apps: "Stay signed in" starts ticked (the owner's decision on PR #218), the box stays visible."""
import asyncio
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.services.db import db_service

ROOT = Path(__file__).resolve().parent.parent


class RememberMeDefaultTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = patch.object(db_service, "db_path", Path(tmp.name) / "test.db")
        patcher.start()
        self.addCleanup(patcher.stop)
        asyncio.run(db_service.init_db())

    def _status(self, runtime):
        env = {k: v for k, v in os.environ.items() if k not in ("EERO_RUNTIME", "DASHBOARD_RUNTIME")}
        if runtime:
            env["EERO_RUNTIME"] = runtime
        with patch.dict(os.environ, env, clear=True):
            res = TestClient(app).get("/api/auth/local/status")  # no "with": startup would launch the poller
        self.assertEqual(res.status_code, 200)
        return res.json()

    def test_only_the_desktop_apps_start_ticked(self):
        self.assertTrue(self._status("desktop")["remember_me_default"])
        for runtime in (None, "docker", "synology", "systemd", "local"):
            self.assertFalse(self._status(runtime)["remember_me_default"], runtime)


class RememberMeFrontendTests(unittest.TestCase):
    """The page itself needs a browser: these only check that the pieces stay wired."""

    def test_page_uses_the_default_wherever_it_resets_the_dialogs(self):
        js = (ROOT / "app/static/js/modules/auth.js").read_text(encoding="utf-8")
        self.assertIn("this.rememberMeDefault = !!statusData.remember_me_default", js)
        self.assertEqual(len(re.findall(r"remember_me: this\.rememberMeDefault", js)), 3)
        # Only the very first values (before the status is known) are a plain false
        self.assertEqual(len(re.findall(r"remember_me: false", js)), 2)

    def test_the_box_stays_visible_so_it_can_be_turned_off(self):
        for page, model in (("local_login_modal", "localLoginData"), ("admin_setup_modal", "localSetupData")):
            html = (ROOT / f"app/templates/modals/{page}.html").read_text(encoding="utf-8")
            self.assertIn(f'x-model="{model}.remember_me"', html)


if __name__ == "__main__":
    unittest.main()
