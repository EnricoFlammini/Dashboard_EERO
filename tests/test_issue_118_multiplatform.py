"""Regression tests for Issue #118: multi-platform path resolution & runtime detection."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("DATA_DIR", tempfile.mkdtemp(prefix="eero_issue118_test_"))

from app import paths
from app.services.runtime_info import (
    VALID_ENVIRONMENTS,
    _detect_environment,
    get_runtime_info,
    get_update_cli_command,
)

SUPPORTED_LANGS = ("en", "it", "fr", "es", "de", "nl", "pt", "pl", "el")
REQUIRED_UPDATE_KEYS = (
    "env_synology",
    "env_unraid",
    "env_ha_addon",
    "env_systemd",
    "env_desktop",
    "env_pypi",
    "runtime_data_dir",
    "runtime_source_bundle",
    "update_hint_docker",
    "update_hint_kubernetes",
    "update_hint_synology",
    "update_hint_unraid",
    "update_hint_ha_addon",
    "update_hint_systemd",
    "update_hint_desktop",
    "update_hint_pypi",
    "update_hint_local",
)


class TestPaths(unittest.TestCase):
    def test_source_mode_paths_exist(self):
        self.assertFalse(paths.is_frozen_bundle())
        self.assertTrue(paths.get_static_dir().is_dir())
        self.assertTrue(paths.get_templates_dir().is_dir())
        self.assertTrue(paths.get_locales_dir().is_dir())
        self.assertIsNotNone(paths.get_resource_file("BUILD_NUMBER"))
        self.assertIsNotNone(paths.get_resource_file("changelog.md"))

    def test_frozen_meipass_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "bundle"
            (bundle / "app" / "static").mkdir(parents=True)
            (bundle / "app" / "templates").mkdir(parents=True)
            (bundle / "app" / "i18n_locales").mkdir(parents=True)
            (bundle / "BUILD_NUMBER").write_text("9", encoding="utf-8")
            with mock.patch.object(sys, "frozen", True, create=True), mock.patch.object(
                sys, "_MEIPASS", str(bundle), create=True
            ):
                self.assertTrue(paths.is_frozen_bundle())
                self.assertEqual(paths.get_bundle_root(), bundle.resolve())
                self.assertEqual(paths.get_app_dir(), (bundle / "app").resolve())
                self.assertEqual(paths.get_static_dir(), (bundle / "app" / "static").resolve())
                self.assertEqual(paths.get_templates_dir(), (bundle / "app" / "templates").resolve())
                self.assertEqual(paths.get_locales_dir(), (bundle / "app" / "i18n_locales").resolve())
                self.assertEqual(paths.get_resource_file("BUILD_NUMBER"), (bundle / "BUILD_NUMBER").resolve())

    def test_data_dir_explicit_override(self):
        res = paths.get_default_data_dir(env={"DATA_DIR": "/custom/eero-data"}, is_container=True)
        self.assertEqual(res, Path("/custom/eero-data"))

    def test_data_dir_container_defaults(self):
        self.assertEqual(paths.get_default_data_dir(env={}, is_container=True), Path("/app/data"))
        self.assertEqual(
            paths.get_default_data_dir(env={"SUPERVISOR_TOKEN": "tok"}, is_container=True),
            Path("/data"),
        )

    def test_data_dir_local_existing_dir_backwards_compat(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            (cwd / "data").mkdir()
            res = paths.get_default_data_dir(env={}, platform_name="linux", cwd=cwd, is_container=False, frozen=False)
            self.assertEqual(res, cwd / "data")
            # Frozen bundles ignore ./data in cwd and use the OS-standard directory
            res_frozen = paths.get_default_data_dir(
                env={}, platform_name="linux", cwd=cwd, is_container=False, frozen=True, home=Path("/home/alice")
            )
            self.assertEqual(res_frozen, Path("/home/alice/.local/share/eero-dashboard"))

    def test_data_dir_os_standards(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty_cwd = Path(tmp)
            self.assertEqual(
                paths.get_default_data_dir(
                    env={"APPDATA": r"C:\Users\Test\AppData\Roaming"},
                    platform_name="win32",
                    cwd=empty_cwd,
                    is_container=False,
                    frozen=False,
                ),
                Path(r"C:\Users\Test\AppData\Roaming") / "eero-dashboard",
            )
            self.assertEqual(
                paths.get_default_data_dir(
                    env={},
                    platform_name="win32",
                    cwd=empty_cwd,
                    is_container=False,
                    frozen=False,
                    home=Path(r"C:\Users\Test"),
                ),
                Path(r"C:\Users\Test") / "AppData" / "Roaming" / "eero-dashboard",
            )
            self.assertEqual(
                paths.get_default_data_dir(
                    env={},
                    platform_name="darwin",
                    cwd=empty_cwd,
                    is_container=False,
                    frozen=False,
                    home=Path("/Users/alice"),
                ),
                Path("/Users/alice/Library/Application Support/eero-dashboard"),
            )
            self.assertEqual(
                paths.get_default_data_dir(
                    env={"XDG_DATA_HOME": "/xdg"},
                    platform_name="linux",
                    cwd=empty_cwd,
                    is_container=False,
                    frozen=False,
                    home=Path("/home/alice"),
                ),
                Path("/xdg/eero-dashboard"),
            )
            self.assertEqual(
                paths.get_default_data_dir(
                    env={"INVOCATION_ID": "abc123"},
                    platform_name="linux",
                    cwd=empty_cwd,
                    is_container=False,
                    frozen=False,
                    home=Path("/home/eero"),
                    var_lib_writable=True,
                ),
                Path("/var/lib/eero-dashboard"),
            )
            self.assertEqual(
                paths.get_default_data_dir(
                    env={"INVOCATION_ID": "abc123"},
                    platform_name="linux",
                    cwd=empty_cwd,
                    is_container=False,
                    frozen=False,
                    home=Path("/home/eero"),
                    var_lib_writable=False,
                ),
                Path("/home/eero/.local/share/eero-dashboard"),
            )


class TestRuntimeDetection(unittest.TestCase):
    def test_detect_all_environments(self):
        self.assertEqual(_detect_environment(env={"EERO_RUNTIME": "synology"}), "synology")
        self.assertEqual(_detect_environment(env={"SUPERVISOR_TOKEN": "x"}), "ha_addon")
        self.assertEqual(_detect_environment(env={"KUBERNETES_SERVICE_HOST": "10.0.0.1"}), "kubernetes")
        self.assertEqual(
            _detect_environment(env={"DATA_DIR": "/volume1/docker/eero/data"}, in_container=True),
            "synology",
        )
        self.assertEqual(
            _detect_environment(env={"DATA_DIR": "/mnt/user/appdata/eero"}, in_container=True),
            "unraid",
        )
        self.assertEqual(_detect_environment(env={}, in_container=True), "docker")
        self.assertEqual(_detect_environment(env={}, in_container=False, frozen=True), "desktop")
        self.assertEqual(_detect_environment(env={"INVOCATION_ID": "1"}, in_container=False, frozen=False), "systemd")
        self.assertEqual(
            _detect_environment(
                env={},
                in_container=False,
                frozen=False,
                module_file=Path("/tmp/pipx/venvs/eero-dashboard/lib/python3.12/site-packages/app/services/runtime_info.py"),
            ),
            "pypi",
        )
        self.assertEqual(
            _detect_environment(env={}, in_container=False, frozen=False, module_file=Path("/src/app/services/runtime_info.py")),
            "local",
        )

    def test_update_commands_cover_all_environments(self):
        for env_name in VALID_ENVIRONMENTS:
            cmd = get_update_cli_command(env_name)
            self.assertTrue(bool(cmd and cmd.strip()), f"Missing CLI command for {env_name}")
        self.assertIn("pipx", get_update_cli_command("pypi"))
        self.assertIn("systemctl", get_update_cli_command("systemd"))

    def test_get_runtime_info_payload_shape(self):
        info = get_runtime_info()
        for key in (
            "environment",
            "hostname",
            "git_branch",
            "git_commit",
            "git_source",
            "app_version",
            "build_number",
            "python_version",
            "os",
            "data_dir",
            "is_bundled",
            "is_container",
            "update_cli_command",
        ):
            self.assertIn(key, info)

    def test_all_9_locales_have_new_runtime_keys(self):
        locales_dir = paths.get_static_dir() / "locales"
        for lang in SUPPORTED_LANGS:
            data = json.loads((locales_dir / f"{lang}.json").read_text(encoding="utf-8"))
            section = data.get("settings_updates", {})
            for key in REQUIRED_UPDATE_KEYS:
                self.assertTrue(section.get(key), f"Missing settings_updates.{key} in {lang}.json")


if __name__ == "__main__":
    unittest.main()
