"""
Unit test for Issue #153: shipped compose files must not force public DNS resolvers.

Hard-coded `dns: [1.1.1.1, 8.8.8.8, 9.9.9.9]` broke installs on networks that block or redirect
outbound DNS (Pi-hole / AdGuard enforcement, firewalls): the container could not reach the eero
cloud and the dashboard showed no nodes or devices. The block stays in the files as an opt-in
comment, so the container uses the host / LAN resolver by default.
"""
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
COMPOSE_FILES = (
    "docker-compose.yml",
    "docker-compose.dev.yml",
    "docker-compose.test.yml",
    os.path.join("deploy", "synology", "docker-compose.yml"),
)


class TestIssue153ComposeDns(unittest.TestCase):
    def test_no_active_dns_override(self):
        for name in COMPOSE_FILES:
            with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
                text = fh.read()
            self.assertIsNone(re.search(r"^\s*dns:", text, re.M), f"{name} still forces DNS servers")
            self.assertRegex(text, r"(?m)^\s*#\s*dns:", f"{name} should keep the opt-in dns: example")


if __name__ == "__main__":
    unittest.main()
