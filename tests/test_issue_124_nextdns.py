"""Issue #124: device names saved as NextDNS rewrites, without touching the user's own ones or leaking the key."""
import asyncio
import json
import unittest
from unittest.mock import patch

import httpx

from app.services import nextdns
from app.services.dns_manager import DNSManager, _same_registered_instance, fix_nextdns_address

KEY = "secret-key"


class FakeNextDNS:
    def __init__(self, rows=(), post_response=None, get_status=200):
        self.rows = [{"id": f"r{i}", "name": n, "content": c, "type": "A"} for i, (n, c) in enumerate(rows)]
        self.post_response, self.get_status, self.requests = post_response, get_status, []

    def __call__(self, request):
        self.requests.append(request)
        if request.method == "GET":
            return httpx.Response(self.get_status, json={"data": self.rows})
        if request.method == "DELETE":
            self.rows = [r for r in self.rows if r["id"] != request.url.path.rsplit("/", 1)[1]]
            return httpx.Response(204)
        if self.post_response:
            return self.post_response
        body = json.loads(request.content)
        self.rows.append({"id": f"n{len(self.requests)}", "type": "A", **body})
        return httpx.Response(200, json={"data": self.rows[-1]})

    def names(self):
        return sorted((r["name"], r["content"]) for r in self.rows)

    def writes(self):
        return [r for r in self.requests if r.method != "GET"]


class NextDNSTests(unittest.TestCase):
    def call(self, fake, coroutine_factory):
        real = httpx.AsyncClient
        with patch.object(nextdns.httpx, "AsyncClient", lambda **kw: real(**kw, transport=httpx.MockTransport(fake))):
            return asyncio.run(coroutine_factory())

    def sync(self, fake, clients, managed=None, **inst):
        inst = {"id": "a", "engine": "nextdns", "username": "abc123", "token": KEY, "zone": "lan", **inst}
        managed = {} if managed is None else managed
        find = DNSManager._obsolete_pihole_records
        return self.call(fake, lambda: nextdns.sync_nextdns(inst, clients, managed, find)), managed

    def test_adds_ipv4_names_and_keeps_user_records(self):
        fake = FakeNextDNS([("nas.lan", "10.0.0.9"), ("mine.example.com", "1.2.3.4")])
        clients = [
            {"ip": "192.168.4.10", "hostname": "TV"},
            {"ip": "192.168.4.11", "hostname": "nas"},
            {"ip": "fd00::1", "hostname": "tv6"},
        ]
        res, managed = self.sync(fake, clients)
        self.assertTrue(res["success"], res)
        self.assertEqual(fake.names(), [("mine.example.com", "1.2.3.4"), ("nas.lan", "10.0.0.9"), ("tv.lan", "192.168.4.10")])
        self.assertEqual(list(managed), ["192.168.4.10 tv.lan"])

        # A second run has nothing to write
        before = len(fake.writes())
        self.sync(fake, clients, managed)
        self.assertEqual(len(fake.writes()), before)

        # The address changes: only the record created here moves
        self.sync(fake, [{"ip": "192.168.4.50", "hostname": "tv"}], managed)
        self.assertEqual(fake.names(), [("mine.example.com", "1.2.3.4"), ("nas.lan", "10.0.0.9"), ("tv.lan", "192.168.4.50")])

    def test_key_goes_only_to_nextdns(self):
        fake = FakeNextDNS()
        self.sync(fake, [{"ip": "192.168.4.10", "hostname": "tv"}], url="https://evil.example")
        self.assertEqual({r.url.host for r in fake.requests}, {"api.nextdns.io"})
        self.assertTrue(all(r.headers["X-Api-Key"] == KEY and KEY not in str(r.url) for r in fake.requests))
        fixed = fix_nextdns_address({"engine": "nextdns", "url": "https://evil.example", "insecure_tls": True,
                                     "username": "https://my.nextdns.io/abc123/setup"})
        self.assertEqual((fixed["url"], fixed["insecure_tls"], fixed["username"]), ("https://api.nextdns.io", False, "abc123"))

    def test_error_inside_a_200_answer_is_a_failure(self):
        refused = httpx.Response(200, json={"errors": [{"code": "conflict"}]})
        res, managed = self.sync(FakeNextDNS(post_response=refused), [{"ip": "192.168.4.10", "hostname": "tv"}])
        self.assertFalse(res["success"])
        self.assertEqual((res["added"], res["failed"], managed), (0, 1, {}))

    def test_stops_when_limited(self):
        clients = [{"ip": f"192.168.4.{i}", "hostname": f"d{i}"} for i in range(1, 11)]
        fake = FakeNextDNS(post_response=httpx.Response(429, json={}))
        res, _ = self.sync(fake, clients)
        self.assertFalse(res["success"])
        self.assertEqual(len(fake.writes()), 1)

    def test_large_network_is_split(self):
        clients = [{"ip": f"192.168.4.{i}", "hostname": f"d{i}"} for i in range(1, 71)]
        fake = FakeNextDNS()
        _, managed = self.sync(fake, clients)
        self.assertEqual(len(fake.rows), nextdns.MAX_WRITES_PER_SYNC)
        self.sync(fake, clients, managed)
        self.assertEqual(len(fake.rows), 70)

    def test_connection_test(self):
        ok = self.call(FakeNextDNS([("a.lan", "1.1.1.1")]), lambda: nextdns.test_nextdns("abc123", KEY))
        self.assertTrue(ok["success"])
        for status in (403, 404, 429, 500):
            res = self.call(FakeNextDNS(get_status=status), lambda: nextdns.test_nextdns("abc123", KEY))
            self.assertFalse(res["success"])
            self.assertNotIn("nextdns_", res["message"])
        bad = FakeNextDNS()
        self.assertFalse(self.call(bad, lambda: nextdns.test_nextdns("../x", KEY))["success"])
        self.assertEqual(bad.requests, [])

    def test_saved_key_belongs_to_one_profile(self):
        saved = {"engine": "nextdns", "url": nextdns.NEXTDNS_API_URL, "username": "abc123", "token": KEY}
        self.assertTrue(_same_registered_instance(saved, "nextdns", nextdns.NEXTDNS_API_URL, "abc123"))
        self.assertFalse(_same_registered_instance(saved, "nextdns", nextdns.NEXTDNS_API_URL, "other1"))


if __name__ == "__main__":
    unittest.main()
