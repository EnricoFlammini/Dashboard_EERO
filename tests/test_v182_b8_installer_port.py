"""v1.8.2 Build 8: choose the dashboard port when installing on Linux or Proxmox.

Before, a first install always used 8085 and failed silently when another container already
listened there. The installers now propose the first free port (asking on a terminal),
validate --port / PORT=, and `install.sh --update --port <n>` moves an existing installation.
"""
import re
import shutil
import socket
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINUX = ROOT / "deploy/linux/install.sh"
PROXMOX = ROOT / "deploy/proxmox/install/eero-dashboard-install.sh"


def _functions(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    names = ("valid_port", "port_in_use", "have_tty", "choose_port")
    out = []
    for name in names:
        m = re.search(rf"^{name}\(\) \{{\n.*?^\}}\n", text, re.S | re.M)
        if m:
            out.append(m.group(0))
    return "\n".join(out)


def _bash(script: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", script], capture_output=True, text=True, env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "EERO_NONINTERACTIVE": "1"}, stdin=subprocess.DEVNULL)


@unittest.skipUnless(shutil.which("bash"), "needs bash")
class InstallerPortTests(unittest.TestCase):
    def setUp(self):
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(1)
        self.busy = self.sock.getsockname()[1]

    def tearDown(self):
        self.sock.close()

    def test_valid_port(self):
        fns = _functions(LINUX)
        for value, ok in (("8085", True), ("1", True), ("65535", True), ("0", False), ("65536", False), ("abc", False), ("", False)):
            res = _bash(fns + f'\nvalid_port "{value}" && echo yes || echo no')
            self.assertEqual(res.stdout.strip(), "yes" if ok else "no", value)

    def test_port_in_use_detects_a_listener(self):
        fns = _functions(LINUX)
        res = _bash(fns + f"\nport_in_use {self.busy} && echo busy || echo free")
        self.assertEqual(res.stdout.strip(), "busy")

    def test_choose_port_skips_a_busy_port_without_a_terminal(self):
        fns = _functions(LINUX)
        res = _bash(fns + f"\nPORT={self.busy}\nchoose_port\necho PORT=$PORT")
        self.assertIn(f"port {self.busy} is already in use", res.stdout)
        chosen = int(res.stdout.strip().splitlines()[-1].split("=")[1])
        self.assertGreater(chosen, self.busy)

    def test_linux_update_can_change_the_port(self):
        text = LINUX.read_text(encoding="utf-8")
        self.assertIn('PORT_GIVEN=1', text)
        self.assertIn('Changing the dashboard port', text)
        self.assertIn('systemctl restart eero-dashboard.service', text)

    def test_proxmox_installer_checks_the_port(self):
        text = PROXMOX.read_text(encoding="utf-8")
        self.assertIn('port_in_use "$candidate"', text)
        self.assertIn("read -r -p \"Port for the dashboard web interface", text)

    def test_proxmox_summary_uses_the_real_port(self):
        text = (ROOT / "deploy/proxmox/ct/eero-dashboard.sh").read_text(encoding="utf-8")
        self.assertNotIn("${IP}:8085", text)

    def test_synology_compose_port_is_configurable(self):
        text = (ROOT / "deploy/synology/docker-compose.yml").read_text(encoding="utf-8")
        self.assertIn('"${HOST_PORT:-8085}:8000"', text)


if __name__ == "__main__":
    unittest.main()
