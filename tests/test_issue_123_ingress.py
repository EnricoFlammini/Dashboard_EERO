"""Issue #123: the dashboard also works under a sub-path, as served by Home Assistant Ingress."""
import re
import unittest
from pathlib import Path

import httpx

from app.main import app

INGRESS = "/api/hassio_ingress/AbC_12-x"
ROOT = Path(__file__).resolve().parent.parent


class IngressTests(unittest.IsolatedAsyncioTestCase):
    async def page(self, path, ingress=None, header="X-Ingress-Path"):
        headers = {header: ingress} if ingress else {}
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            return (await client.get(path, headers=headers)).text

    async def test_every_page_url_gets_the_prefix(self):
        for path, header in (("/", "X-Ingress-Path"), ("/", "X-Forwarded-Prefix"), ("/kiosk", "X-Forwarded-Prefix")):
            html = await self.page(path, INGRESS, header)
            urls = re.findall(r'(?:src|href)="(/[^"]*)"', html)
            self.assertTrue(urls)
            self.assertEqual([u for u in urls if not u.startswith(INGRESS + "/")], [])

    async def test_root_urls_do_not_change(self):
        html = await self.page("/")
        self.assertIn('src="/static/js/app.js', html)
        self.assertIn('window.EERO_BASE_PATH = "";', html)

    async def test_unsafe_prefixes_are_ignored(self):
        for value in ("//evil.example", "https://evil.example", '/a"><script>', "/a/../b", "/a//b", "no-slash"):
            self.assertIn('window.EERO_BASE_PATH = "";', await self.page("/", value), value)

    def test_stylesheets_use_relative_urls(self):
        for css in (ROOT / "app/static/css").glob("*.css"):
            self.assertNotRegex(css.read_text(encoding="utf-8"), r"url\(['\"]?/", css.name)


if __name__ == "__main__":
    unittest.main()
