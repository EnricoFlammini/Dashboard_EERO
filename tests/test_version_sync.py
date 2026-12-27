"""Keeps the frontend version fallbacks and the PWA cache name in step with the release.

`app/static/js/app.js` falls back to hard-coded version strings when `window.APP_CONFIG`
is missing, and `app/static/sw.js` names its cache after the version and build. Both are
easy to forget on a version or build bump, so this test fails when they drift.
"""
import re
import unittest
from pathlib import Path

import app as app_pkg

ROOT = Path(__file__).resolve().parent.parent


class VersionSyncTests(unittest.TestCase):
    def setUp(self):
        self.version = app_pkg.__version__
        self.build = (ROOT / "BUILD_NUMBER").read_text(encoding="utf-8").strip()
        self.app_js = (ROOT / "app" / "static" / "js" / "app.js").read_text(encoding="utf-8")
        self.sw_js = (ROOT / "app" / "static" / "sw.js").read_text(encoding="utf-8")

    def _fallback(self, key):
        match = re.search(rf"^\s*{key}:\s*\(window\.APP_CONFIG.*\?\s*window\.APP_CONFIG\.\w+\s*:\s*'([^']*)'", self.app_js, re.M)
        self.assertIsNotNone(match, f"fallback for {key} not found in app.js")
        return match.group(1)

    def test_app_js_fallbacks_match_release(self):
        self.assertEqual(self._fallback("appVersion"), self.version)
        self.assertEqual(self._fallback("buildNumber"), self.build)
        self.assertEqual(self._fallback("fullVersion"), f"{self.version} build {self.build}")

    def test_service_worker_cache_name_matches_release(self):
        match = re.search(r"const CACHE_NAME = '([^']+)'", self.sw_js)
        self.assertIsNotNone(match, "CACHE_NAME not found in sw.js")
        self.assertEqual(match.group(1), f"eero-dashboard-v{self.version}-b{self.build}")


if __name__ == "__main__":
    unittest.main()
