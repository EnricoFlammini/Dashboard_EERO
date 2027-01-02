"""Issue #125: Python package for pipx, with the same dependencies as Docker and a predictable data folder."""
import contextlib
import io
import os
import sys
import tempfile
import tomllib
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from app import __version__, cli
from scripts.package_version import package_version

ROOT = Path(__file__).resolve().parent.parent


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    def test_dependencies_match_requirements(self):
        lines = (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        required = [line.strip() for line in lines if line.strip() and not line.startswith("#")]
        self.assertEqual(self.project["project"]["dependencies"], required)

    def test_version_follows_the_build_number(self):
        build = (ROOT / "BUILD_NUMBER").read_text(encoding="utf-8").strip()
        self.assertEqual(package_version(), f"{__version__}.post{build}")

    def test_files_read_by_the_app_are_in_the_wheel(self):
        included = self.project["tool"]["hatch"]["build"]["targets"]["wheel"]["force-include"]
        self.assertEqual(included, {"BUILD_NUMBER": "app/BUILD_NUMBER", "changelog.md": "app/changelog.md"})


class CommandTests(unittest.TestCase):
    def run_cli(self, argv, env=None):
        calls = []
        server = types.SimpleNamespace(run=lambda target, **kwargs: calls.append((target, kwargs, dict(os.environ))))
        with tempfile.TemporaryDirectory() as home, patch.dict(
            os.environ, {"HOME": home, "XDG_DATA_HOME": home, **(env or {})}, clear=True
        ), patch.dict(sys.modules, {"uvicorn": server}), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(argv), 0)
            return calls[0], Path(home).resolve()

    def test_only_this_computer_by_default(self):
        (target, kwargs, env), home = self.run_cli([])
        self.assertEqual((target, kwargs["host"], kwargs["port"]), ("app.main:app", "127.0.0.1", 8085))
        self.assertEqual(Path(env["DATA_DIR"]), home / "eero-dashboard")

    def test_options_and_environment(self):
        with tempfile.TemporaryDirectory() as data:
            (_, kwargs, env), _ = self.run_cli(["--host", "0.0.0.0", "--data-dir", data], {"PORT": "9000", "DATA_DIR": "/nope"})
            self.assertEqual((kwargs["host"], kwargs["port"]), ("0.0.0.0", 9000))
            self.assertEqual(Path(env["DATA_DIR"]), Path(data).resolve())

    def test_data_folder_does_not_depend_on_where_it_starts(self):
        before = os.getcwd()
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "data").mkdir()
            os.chdir(folder)
            try:
                (_, _, env), home = self.run_cli([], {"INVOCATION_ID": "1"})
            finally:
                os.chdir(before)
        self.assertEqual(Path(env["DATA_DIR"]), home / "eero-dashboard")

    def test_wrong_port_is_refused(self):
        for argv, env in ((["--port", "99999"], {}), ([], {"PORT": "abc"})):
            with patch.dict(os.environ, env), contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit):
                cli.main(argv)
            self.assertIn("invalid port", err.getvalue())


if __name__ == "__main__":
    unittest.main()
