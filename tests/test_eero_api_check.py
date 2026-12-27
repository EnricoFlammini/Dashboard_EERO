"""Nightly read-only check of the eero API (scripts/eero_api_check.py), against a simulated eero cloud."""
import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import eero_api_check as checker  # noqa: E402

DEVICE = {"url": "/2.2/networks/77/devices/aabbccddeeff", "mac": "aa:bb:cc:dd:ee:ff", "ip": None, "connected": True}


class NightlyCheckTests(unittest.TestCase):
    def setUp(self):
        self.answers = {"/2.2/networks/77/devices": (200, {"data": [DEVICE]})}
        self.requests = []
        self.state = {}

    def handler(self, request):
        self.requests.append(request)
        status, body = self.answers.get(request.url.path, (200, {"data": {"name": "Home", "url": "/2.2/networks/77"}}))
        if status is None:
            raise httpx.ConnectError("down")
        return httpx.Response(status, json=body)

    def check(self):
        with httpx.Client(transport=httpx.MockTransport(self.handler)) as client, \
                contextlib.redirect_stdout(io.StringIO()):
            return checker.check(client, "77", self.state, sleep=lambda _: None)

    def test_it_only_reads_and_reads_each_endpoint_once(self):
        self.assertEqual(self.check(), [])
        self.assertEqual({r.method for r in self.requests}, {"GET"})
        self.assertEqual(len(self.requests), len(checker.ENDPOINTS))

    def test_missing_and_changed_fields_are_reported_until_they_come_back(self):
        self.check()
        self.answers["/2.2/networks/77/devices"] = (200, {"data": [{"url": "x", "ip": "192.168.4.2", "connected": "yes"}]})
        expected = ["/networks/{id}/devices: field 'mac' is gone",
                    "/networks/{id}/devices: field 'connected' changed from bool to text"]
        self.assertEqual(self.check(), expected)
        self.assertEqual(self.check(), expected)
        self.answers["/2.2/networks/77/devices"] = (200, {"data": [DEVICE]})
        self.assertEqual(self.check(), [])

    def test_an_empty_list_is_not_a_problem(self):
        self.check()
        self.answers["/2.2/networks/77/devices"] = (200, {"data": []})
        self.assertEqual(self.check(), [])

    def test_refusal_counts_only_if_the_endpoint_used_to_work(self):
        self.answers["/2.2/networks/77/thread"] = (404, {})
        self.assertEqual(self.check(), [])
        self.answers["/2.2/networks/77/forwards"] = (403, {})
        self.assertEqual(self.check(), ["/networks/{id}/forwards: it used to work, now eero answers HTTP 403"])

    def test_no_answer_is_reported_from_the_second_night(self):
        self.answers["/2.2/account"] = (None, None)
        self.assertEqual(self.check(), [])
        self.assertEqual(self.check(), ["/account: no answer for 2 checks or more"])

    def test_a_silent_cloud_is_one_problem_not_nine(self):
        self.handler = lambda request: httpx.Response(503)
        self.check()
        self.assertEqual(self.check(), ["the whole eero cloud: no answer for 2 checks or more"])

    def test_it_stops_when_limited_or_logged_out(self):
        for status in (429, 401):
            self.requests.clear()
            self.answers["/2.2/account"] = (status, {})
            self.assertEqual(len(self.check()), 1)
            self.assertEqual(len(self.requests), 1)

    def test_the_same_problem_is_sent_once_and_the_recovery_too(self):
        real_client = httpx.Client
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"EERO_CHECK_DIR": tmp}), \
                patch.object(checker, "notify", return_value=True) as notify, \
                patch.object(checker, "check", side_effect=[[], ["x"], ["x"], []]), \
                patch.object(checker.httpx, "Client", lambda **kw: real_client(**kw)), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(checker.run(), 2)
            checker.save("session.json", {"user_token": "t", "network_id": "77", "notify_url": "json://x"})
            if os.name != "nt":
                self.assertEqual(stat.S_IMODE((Path(tmp) / "session.json").stat().st_mode), 0o600)
            self.assertEqual([checker.run() for _ in range(4)], [0, 1, 1, 0])
            self.assertEqual(notify.call_count, 2)
            self.assertEqual(json.loads((Path(tmp) / "state.json").read_text())["notified"], [])

    def test_login_saves_the_token_and_the_network(self):
        posts = []

        def eero(request):
            posts.append((request.method, request.url.path))
            if request.url.path == "/2.2/login":
                return httpx.Response(200, json={"data": {"user_token": "tok"}})
            self.assertEqual(request.headers["cookie"], "s=tok")
            return httpx.Response(200, json={"data": {
                "networks": {"count": 1, "data": [{"url": "/2.2/networks/77", "name": "Home"}]}}})

        real_client = httpx.Client
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"EERO_CHECK_DIR": tmp}), \
                patch("builtins.input", side_effect=["me@example.com", "123456", ""]), \
                patch.object(checker.httpx, "Client",
                             lambda **kw: real_client(transport=httpx.MockTransport(eero), **kw)), \
                contextlib.redirect_stdout(io.StringIO()):
            checker.login()
            saved = checker.load("session.json")
        self.assertEqual(saved, {"user_token": "tok", "network_id": "77", "notify_url": ""})
        self.assertEqual([p for m, p in posts if m == "POST"], ["/2.2/login", "/2.2/login/verify"])


if __name__ == "__main__":
    unittest.main()
