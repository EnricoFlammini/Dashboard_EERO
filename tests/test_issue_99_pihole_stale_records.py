"""Issue #99: Pi-hole records the dashboard created are removed once obsolete; everything else is never touched."""
import asyncio
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import httpx

from app.services import dns_manager as dns_module
from app.services.db import db_service
from app.services.dns_manager import dns_manager
from app.services.eero_client import eero_client

URL = "http://192.168.1.5"


class FakePihole:
    """In-memory Pi-hole answering the v6 REST API or the v5 one."""

    def __init__(self, version=6, hosts=(), allow_patch=True):
        self.version, self.hosts, self.allow_patch = version, list(hosts), allow_patch

    def __call__(self, request):
        path = request.url.path
        if self.version == 5:
            query = dict(request.url.params)
            if path != "/admin/api.php":
                return httpx.Response(404)
            if query["action"] == "get":
                return httpx.Response(200, json={"data": [h.split(" ")[::-1] for h in self.hosts]})
            record = f"{query['ip']} {query['domain']}"
            if query["action"] == "delete":
                self.hosts.remove(record)
            elif record not in self.hosts:
                self.hosts.append(record)
            return httpx.Response(200, json={"success": True})
        if path == "/api/config" and request.method == "PATCH":
            if not self.allow_patch:
                return httpx.Response(400, json={})
            self.hosts = json.loads(request.content)["config"]["dns"]["hosts"]
            return httpx.Response(200, json={})
        if path.startswith("/api/config/dns/hosts/"):
            record = path.rsplit("/", 1)[1]
            if request.method == "DELETE":
                self.hosts.remove(record)
                return httpx.Response(204)
            if record in self.hosts:
                return httpx.Response(400, text="Item already present")
            self.hosts.append(record)
            return httpx.Response(201, json={})
        return httpx.Response(200, json={"config": {"dns": {"hosts": self.hosts}}})


def device(name, ip, connected=True):
    return {"nickname": name, "ip": ip, "mac": f"02:00:00:00:00:{int(ip.split('.')[-1]):02x}", "connected": connected}


class PiholeStaleRecordsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for target in (
            patch.object(db_service, "db_path", Path(tmp.name) / "test.db"),
            patch.object(type(eero_client), "is_demo_mode", False),
        ):
            target.start()
            self.addCleanup(target.stop)
        asyncio.run(db_service.init_db())
        self.configure()

    def configure(self, url=URL, **options):
        asyncio.run(dns_manager.save_settings(True, [
            {"id": "ph", "name": "Pi-hole", "engine": "pihole", "url": url, "token": "t", "zone": "", **options}
        ]))

    def sync(self, pihole, *devices, days_later=0):
        real_client = httpx.AsyncClient

        def client(**kwargs):
            return real_client(transport=httpx.MockTransport(pihole))

        class Clock(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime.now(timezone.utc) + timedelta(days=days_later)

        with patch.object(dns_module.httpx, "AsyncClient", client), patch.object(dns_module, "datetime", Clock):
            result = asyncio.run(dns_manager.sync_devices(list(devices)))
        self.assertTrue(result["success"], result)

    def variants(self):
        yield "v6 patch", FakePihole()
        yield "v6 single records", FakePihole(allow_patch=False)
        yield "v5", FakePihole(version=5)

    def reset_registry(self):
        asyncio.run(db_service.set_setting("dns_pihole_managed_records", "{}"))

    def test_address_taken_over_by_another_device(self):
        for name, pihole in self.variants():
            with self.subTest(name):
                self.reset_registry()
                self.sync(pihole, device("poppys-air", "192.168.4.55"))
                self.sync(pihole, device("poppys-iphone", "192.168.4.55"))
                self.assertEqual(pihole.hosts, ["192.168.4.55 poppys-iphone"])

    def test_vanished_device_is_removed_only_after_a_day(self):
        for name, pihole in self.variants():
            with self.subTest(name):
                self.reset_registry()
                nas = device("nas", "192.168.4.2")
                self.sync(pihole, nas, device("old-tv", "192.168.4.9"))
                self.sync(pihole, nas)
                self.sync(pihole, nas, days_later=0.9)
                self.assertIn("192.168.4.9 old-tv", pihole.hosts)
                self.sync(pihole, nas, days_later=1.1)
                self.assertEqual(pihole.hosts, ["192.168.4.2 nas"])

    def test_device_that_comes_back_starts_over(self):
        pihole, nas, tv = FakePihole(), device("nas", "192.168.4.2"), device("tv", "192.168.4.9")
        self.sync(pihole, nas, tv)
        self.sync(pihole, nas)
        self.sync(pihole, nas, tv, days_later=0.5)
        self.sync(pihole, nas, days_later=1.2)
        self.assertIn("192.168.4.9 tv", pihole.hosts)

    def test_records_not_created_by_the_dashboard_stay(self):
        mine = ["192.168.4.2 plex", "192.168.4.9 nas", "10.0.0.1 router"]
        for version in (5, 6):
            with self.subTest(version=version):
                self.reset_registry()
                pihole = FakePihole(version=version, hosts=mine)
                # "nas" already existed with the very record the dashboard would write: still the user's
                self.sync(pihole, device("nas", "192.168.4.9"), device("pc", "192.168.4.2"))
                self.sync(pihole, device("pc", "192.168.4.2"))
                self.sync(pihole, device("pc", "192.168.4.2"), days_later=5)
                self.assertEqual(pihole.hosts, mine + ["192.168.4.2 pc"])

    def test_record_recreated_by_hand_is_no_longer_ours(self):
        pihole, nas = FakePihole(), device("nas", "192.168.4.2")
        self.sync(pihole, nas, device("tv", "192.168.4.9"))
        pihole.hosts.remove("192.168.4.9 tv")
        self.sync(pihole, nas)
        pihole.hosts.append("192.168.4.9 tv")
        self.sync(pihole, nas, days_later=5)
        self.sync(pihole, nas, days_later=10)
        self.assertIn("192.168.4.9 tv", pihole.hosts)

    def test_empty_device_list_removes_nothing(self):
        pihole = FakePihole()
        self.sync(pihole, device("nas", "192.168.4.2"))
        self.sync(pihole, days_later=5)
        self.sync(pihole, days_later=10)
        self.assertEqual(pihole.hosts, ["192.168.4.2 nas"])

    def test_pruning_switched_off_is_saved_and_respected(self):
        self.configure(prune_stale_ips=False, drop_ipv6=True)
        saved = asyncio.run(dns_manager.get_settings())["instances"][0]
        self.assertIs(saved["prune_stale_ips"], False)
        self.assertIs(saved["drop_ipv6"], True)
        pihole = FakePihole()
        self.sync(pihole, device("a", "192.168.4.5"))
        self.sync(pihole, device("b", "192.168.4.5"))
        self.assertEqual(pihole.hosts, ["192.168.4.5 a", "192.168.4.5 b"])

    def test_registry_does_not_follow_the_instance_to_another_server(self):
        self.sync(FakePihole(), device("a", "192.168.4.5"))
        self.configure(url="http://192.168.1.6")
        other = FakePihole(hosts=["192.168.4.5 a"])
        self.sync(other, device("b", "192.168.4.5"))
        self.assertIn("192.168.4.5 a", other.hosts)


if __name__ == "__main__":
    unittest.main()
