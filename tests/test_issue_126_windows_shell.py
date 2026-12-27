"""Issue #126: the parts of the Windows app that do not need Windows. The app itself is checked in desktop.yml."""
import ast
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SHELL = Path(__file__).resolve().parent.parent / "desktop/windows"
sys.path.insert(0, str(SHELL))

from eero_shell import backend as backend_module  # noqa: E402
from eero_shell import status as st  # noqa: E402
from eero_shell.backend import Backend, BackendError, CrashRestartPolicy  # noqa: E402
from eero_shell.strings import ITALIAN, Translator  # noqa: E402

HEALTHY = {"status": "healthy", "is_authenticated": True}


def network(**changes):
    return {"network_name": "Home", "internet": "online", "cloud_status": "connected", "data_stale": False,
            "health_score": 95, "mesh": {"nodes_online": 3, "nodes_total": 3}, **changes}


class StatusTests(unittest.TestCase):
    def test_levels(self):
        empty = network(network_name="", internet="offline", mesh={"nodes_online": 0, "nodes_total": 0})
        for health, summary, level in (
            (None, st.UNAVAILABLE, st.DISCONNECTED),
            ({"status": "error"}, st.UNAVAILABLE, st.DISCONNECTED),
            ({"status": "maintenance"}, st.UNAVAILABLE, st.ISSUES),
            ({"status": "healthy", "is_authenticated": False}, st.UNAVAILABLE, st.ISSUES),
            (HEALTHY, st.NEEDS_LOGIN, st.UNKNOWN),
            (HEALTHY, network(), st.CONNECTED),
            (HEALTHY, network(internet="offline"), st.DISCONNECTED),
            (HEALTHY, network(health_score=60), st.ISSUES),
            (HEALTHY, network(health_score=None), st.CONNECTED),
            (HEALTHY, network(mesh={"nodes_online": 2, "nodes_total": 3}), st.ISSUES),
            (HEALTHY, network(data_stale=True), st.ISSUES),
            (HEALTHY, empty, st.UNKNOWN),
            (HEALTHY, {**empty, "cloud_status": "unreachable"}, st.ISSUES),
        ):
            self.assertEqual(st.evaluate(health, summary).level, level, (health, summary))

    def test_window_opens_only_when_needed(self):
        self.assertFalse(st.window_needed(HEALTHY, network()))
        self.assertTrue(st.window_needed(HEALTHY, st.NEEDS_LOGIN))
        self.assertTrue(st.window_needed(HEALTHY, network(cloud_status="unauthorized")))
        self.assertTrue(st.window_needed({"status": "healthy", "is_authenticated": False}, st.UNAVAILABLE))
        self.assertTrue(st.window_needed(None, st.UNAVAILABLE))

    def test_every_sentence_is_translated(self):
        used = set()
        for name in ("status.py", "main.py"):
            for node in ast.walk(ast.parse((SHELL / "eero_shell" / name).read_text(encoding="utf-8"))):
                if isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
                    function = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
                    if function in ("msg", "t"):
                        used.add(node.args[0].value)
        self.assertGreater(len(used), 20)
        self.assertEqual(used - set(ITALIAN), set())
        for english, italian in ITALIAN.items():
            self.assertEqual(sorted(re.findall(r"{\w+}", english)), sorted(re.findall(r"{\w+}", italian)), english)

    def test_language(self):
        self.assertEqual(Translator("it")("Quit"), "Esci")
        self.assertEqual(Translator("de")("Quit"), "Quit")


class RestartPolicyTests(unittest.TestCase):
    def test_gives_up_after_three_quick_deaths_and_recovers_after_a_stable_run(self):
        policy = CrashRestartPolicy()
        with patch.object(backend_module.time, "monotonic") as clock:
            clock.return_value = 0
            self.assertEqual([policy.next_delay() for _ in range(4)], [1, 5, 15, None])
            policy.started()
            clock.return_value = 61
            self.assertEqual(policy.next_delay(), 1)


class BackendTests(unittest.TestCase):
    def test_real_backend_starts_answers_and_stops(self):
        with tempfile.TemporaryDirectory() as data, patch.dict(os.environ, {"DATA_DIR": data, "DEMO_MODE": "true"}):
            backend = Backend("it")
            self.addCleanup(backend.stop)
            backend.start()
            health, summary = backend.client.read()
            self.assertEqual(health["status"], "healthy")
            self.assertIsInstance(summary, dict)
            process = backend._process
            backend.stop()
            self.assertEqual(process.returncode, 0)

    def test_backend_that_dies_at_once_is_reported(self):
        backend = Backend("en")
        command = [sys.executable, "-c", "print('no such module')"]
        with patch.object(backend_module, "backend_command", return_value=command):
            with self.assertRaisesRegex(BackendError, "no such module"):
                backend.start()
        self.assertFalse(backend.is_running())


if __name__ == "__main__":
    unittest.main()
