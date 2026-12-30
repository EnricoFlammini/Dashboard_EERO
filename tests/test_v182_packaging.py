"""Unit tests for v1.8.2 Build 1 packaging & community ecosystem deliverables (#119-#122)."""

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from app.services.runtime_info import _detect_environment

ROOT = Path(__file__).resolve().parent.parent


class TestV182Packaging(unittest.TestCase):
    def test_unraid_template_valid_xml_and_required_fields(self):
        xml_path = ROOT / "unraid" / "eero-dashboard.xml"
        self.assertTrue(xml_path.is_file(), "Missing unraid/eero-dashboard.xml")
        tree = ET.parse(xml_path)
        root = tree.getroot()
        self.assertEqual(root.tag, "Container")
        self.assertEqual(root.attrib.get("version"), "2")
        self.assertEqual(root.findtext("Repository"), "enricoflammini/eero-dashboard:latest")
        self.assertEqual(root.findtext("WebUI"), "http://[IP]:[PORT:8085]/")
        self.assertIn("icon-512.png", root.findtext("Icon") or "")

        configs = {c.attrib.get("Target"): c for c in root.findall("Config")}
        self.assertIn("8000", configs)
        self.assertEqual(configs["8000"].attrib.get("Default"), "8085")
        self.assertIn("/app/data", configs)
        self.assertEqual(configs["/app/data"].attrib.get("Default"), "/mnt/user/appdata/eero-dashboard")
        self.assertIn("EERO_RUNTIME", configs)
        self.assertEqual(configs["EERO_RUNTIME"].attrib.get("Default"), "unraid")

    def test_shell_scripts_use_lf_and_bash_shebang(self):
        scripts = [
            ROOT / "deploy" / "proxmox" / "ct" / "eero-dashboard.sh",
            ROOT / "deploy" / "proxmox" / "install" / "eero-dashboard-install.sh",
            ROOT / "deploy" / "linux" / "install.sh",
            ROOT / "deploy" / "linux" / "uninstall.sh",
            ROOT / "deploy" / "linux" / "build-deb.sh",
            ROOT / "deploy" / "linux" / "build-rpm.sh",
        ]
        for script in scripts:
            self.assertTrue(script.is_file(), f"Missing script: {script}")
            raw = script.read_bytes()
            self.assertNotIn(b"\r\n", raw, f"Script contains CRLF line endings: {script}")
            text = raw.decode("utf-8")
            self.assertTrue(text.startswith("#!/usr/bin/env bash\n"), f"Bad shebang in {script}")

        ct_text = (ROOT / "deploy" / "proxmox" / "ct" / "eero-dashboard.sh").read_text(encoding="utf-8")
        self.assertIn("function update_script()", ct_text)
        self.assertIn('var_os="${var_os:-debian}"', ct_text)

        install_text = (ROOT / "deploy" / "linux" / "install.sh").read_text(encoding="utf-8")
        for flag in ("--branch", "--port", "--data-dir", "--update", "--no-apprise"):
            self.assertIn(flag, install_text)
        self.assertIn("libjpeg-turbo8", install_text)

    def test_linux_systemd_unit_and_rpm_spec(self):
        unit = (ROOT / "deploy" / "linux" / "eero-dashboard.service").read_text(encoding="utf-8")
        for directive in (
            "User=eero",
            "NoNewPrivileges=true",
            "ProtectSystem=strict",
            "ReadWritePaths=/var/lib/eero-dashboard",
            "EnvironmentFile=-/etc/eero-dashboard/eero-dashboard.env",
        ):
            self.assertIn(directive, unit)

        spec = (ROOT / "deploy" / "linux" / "eero-dashboard.spec").read_text(encoding="utf-8")
        self.assertIn("eero-dashboard", spec)
        self.assertIn("eero-dashboard.service", spec)
        self.assertIn("/var/lib/eero-dashboard", spec)

    def test_synology_compose_and_runtime_detection(self):
        compose = (ROOT / "deploy" / "synology" / "docker-compose.yml").read_text(encoding="utf-8")
        self.assertIn("EERO_RUNTIME=synology", compose)
        self.assertIn("WATCHTOWER_SCOPE=eero-dashboard", compose)

        self.assertEqual(_detect_environment(env={"EERO_RUNTIME": "synology"}, in_container=True), "synology")
        self.assertEqual(_detect_environment(env={"EERO_RUNTIME": "unraid"}, in_container=True), "unraid")
        self.assertEqual(_detect_environment(env={"EERO_RUNTIME": "systemd"}, in_container=False), "systemd")
        self.assertEqual(
            _detect_environment(env={"DATA_DIR": "/mnt/user/appdata/eero-dashboard"}, in_container=True),
            "unraid",
        )

    def test_pwa_and_unraid_icons_exist_and_have_exact_dimensions(self):
        from PIL import Image

        for name, expected_size in (("icon-192.png", (192, 192)), ("icon-512.png", (512, 512))):
            p = ROOT / "app" / "static" / "icons" / name
            self.assertTrue(p.is_file(), f"Missing icon: {p}")
            with Image.open(p) as im:
                self.assertEqual(im.format, "PNG")
                self.assertEqual(im.size, expected_size)


if __name__ == "__main__":
    unittest.main()
