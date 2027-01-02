"""Issue #126: the parts of the Windows app that do not need Windows. The app itself is checked in desktop.yml."""
import ast
import itertools
import json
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
from eero_shell import instance as instance_module  # noqa: E402
from eero_shell.instance import Instance, should_take_over  # noqa: E402
from eero_shell.notifier import PROBLEM, RECOVERED, Notice, StatusNotifier  # noqa: E402
from eero_shell.preferences import Preferences, default_size  # noqa: E402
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


class InstanceTests(unittest.TestCase):
    """The cases of the macOS app's InstancePolicyTests."""

    @staticmethod
    def copy(pid, version="1.8.4", build="15", started=0.0, path=None):
        return Instance(pid, path or f"/copies/{pid}/eeroDashboard.exe", version, build, started)

    def test_the_same_version_opened_last_takes_over(self):
        self.assertTrue(should_take_over(self.copy(2, started=20), self.copy(1, started=10)))

    def test_a_newer_version_stays_even_if_opened_first(self):
        self.assertFalse(should_take_over(self.copy(2, "1.8.9", started=20), self.copy(1, "1.8.10", started=10)))
        self.assertFalse(should_take_over(self.copy(2, build="9", started=20), self.copy(1, build="16", started=10)))
        self.assertTrue(should_take_over(self.copy(2, "1.8.10", started=20), self.copy(1, "1.8.9", started=10)))

    def test_the_same_program_or_an_unknown_copy_is_shown_not_replaced(self):
        path = "/copies/eeroDashboard.exe"
        self.assertFalse(should_take_over(self.copy(2, started=20, path=path), self.copy(1, path=path)))
        self.assertFalse(should_take_over(self.copy(2), None))

    def test_exactly_one_of_any_two_copies_stays(self):
        for first, second in itertools.combinations([self.copy(1), self.copy(2), self.copy(3, "1.9.0")], 2):
            self.assertNotEqual(first.outranks(second), second.outranks(first))

    def test_file(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(instance_module.read(Path(folder)))
            mine = instance_module.current()
            instance_module.write(Path(folder), mine)
            self.assertEqual(instance_module.read(Path(folder)), mine)
            self.assertRegex(mine.version, r"^\d+\.\d+")
            (Path(folder) / "instance.json").write_text('{"pid": 1}', encoding="utf-8")
            self.assertIsNone(instance_module.read(Path(folder)))


CONNECTED_STATUS = st.Status(st.CONNECTED, st.msg("Connected"))
ISSUES_STATUS = st.Status(st.ISSUES, st.msg("Connected, with issues"), [st.msg("{a} of {b} eero nodes offline.", a=1, b=3)])
DOWN_STATUS = st.Status(st.DISCONNECTED, st.msg("Not connected"))


class NotifierTests(unittest.TestCase):
    """Same cases as StatusNotifierTests.swift: both apps follow the same notification rules."""

    @staticmethod
    def settle(notifier, statuses):
        return [n for s in statuses for n in (notifier.observe(s), notifier.observe(s)) if n]

    def test_starting_the_app_never_notifies(self):
        self.assertEqual(self.settle(StatusNotifier(), [ISSUES_STATUS]), [])
        self.assertEqual(self.settle(StatusNotifier(), [CONNECTED_STATUS]), [])

    def test_a_level_needs_two_readings_in_a_row(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS])
        self.assertIsNone(notifier.observe(DOWN_STATUS))
        self.assertIsNone(notifier.observe(CONNECTED_STATUS))
        self.assertIsNone(notifier.observe(CONNECTED_STATUS))

    def test_worse_notifies_once_and_recovery_follows(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS])
        self.assertIsNone(notifier.observe(ISSUES_STATUS))
        self.assertEqual(notifier.observe(ISSUES_STATUS), Notice(PROBLEM, ISSUES_STATUS))
        self.assertIsNone(notifier.observe(ISSUES_STATUS))
        self.assertIsNone(notifier.observe(CONNECTED_STATUS))
        self.assertEqual(notifier.observe(CONNECTED_STATUS), Notice(RECOVERED, CONNECTED_STATUS))

    def test_escalation_notifies_again_but_improvement_is_quiet(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS, ISSUES_STATUS])
        self.assertEqual(self.settle(notifier, [DOWN_STATUS]), [Notice(PROBLEM, DOWN_STATUS)])
        self.assertEqual(self.settle(notifier, [ISSUES_STATUS]), [])
        self.assertEqual(self.settle(notifier, [CONNECTED_STATUS]), [Notice(RECOVERED, CONNECTED_STATUS)])

    def test_recovery_without_a_problem_notice_is_quiet(self):
        notifier = StatusNotifier()
        self.settle(notifier, [ISSUES_STATUS])  # the baseline was already a problem
        self.assertEqual(self.settle(notifier, [CONNECTED_STATUS]), [])

    def test_unknown_changes_nothing(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS])
        self.assertEqual(self.settle(notifier, [st.STARTING]), [])
        self.assertEqual(self.settle(notifier, [CONNECTED_STATUS]), [])
        self.assertEqual(self.settle(notifier, [DOWN_STATUS]), [Notice(PROBLEM, DOWN_STATUS)])

    def test_a_problem_while_notifications_are_off_arms_no_recovery(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS])
        self.assertEqual([notifier.observe(ISSUES_STATUS, notify=False) for _ in range(2)], [None, None])
        self.assertEqual(self.settle(notifier, [CONNECTED_STATUS]), [])

    def test_a_problem_right_after_wake_is_held_back_and_announced_if_it_stays(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS])
        self.assertEqual([notifier.observe(DOWN_STATUS, hold_back=True) for _ in range(3)], [None, None, None])
        self.assertEqual(notifier.observe(DOWN_STATUS), Notice(PROBLEM, DOWN_STATUS))
        self.assertIsNone(notifier.observe(DOWN_STATUS))

    def test_a_problem_that_clears_during_the_wake_hold_is_never_announced(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS])
        for _ in range(2):
            notifier.observe(DOWN_STATUS, hold_back=True)
        self.assertEqual([notifier.observe(CONNECTED_STATUS, hold_back=True) for _ in range(2)], [None, None])
        self.assertIsNone(notifier.observe(CONNECTED_STATUS))

    def test_a_held_back_problem_that_gets_worse_is_announced_only_once(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS])
        for _ in range(2):
            notifier.observe(ISSUES_STATUS, hold_back=True)
        self.assertEqual(self.settle(notifier, [DOWN_STATUS]), [Notice(PROBLEM, DOWN_STATUS)])
        self.assertIsNone(notifier.observe(DOWN_STATUS))
        self.assertIsNone(notifier.observe(DOWN_STATUS))

    def test_a_known_problem_can_be_announced_without_a_reading(self):
        notifier = StatusNotifier()
        self.settle(notifier, [CONNECTED_STATUS])
        self.assertEqual(notifier.announce_problem(DOWN_STATUS), Notice(PROBLEM, DOWN_STATUS))
        self.assertEqual(self.settle(notifier, [CONNECTED_STATUS]), [Notice(RECOVERED, CONNECTED_STATUS)])

    def test_the_choice_is_off_by_default_and_remembered(self):
        self.assertFalse(Preferences().notify)
        with tempfile.TemporaryDirectory() as folder:
            preferences = Preferences(notify=True)
            preferences.save(Path(folder))
            self.assertTrue(Preferences.load(Path(folder)).notify)


class PreferencesTests(unittest.TestCase):
    SCREENS = [(0, 0, 1920, 1080), (1920, 0, 1280, 1024)]

    def test_first_window_fits_the_screen(self):
        self.assertEqual(default_size(1920, 1080), (1536, 918))
        self.assertEqual(default_size(800, 500), (800, 500))
        self.assertEqual(Preferences().window_arguments(self.SCREENS), {"width": 1536, "height": 918})

    def test_saved_window_comes_back_unless_its_screen_is_gone(self):
        with tempfile.TemporaryDirectory() as folder:
            Preferences(1000, 700, 2000, 50, zoom=1.25).save(Path(folder))
            saved = Preferences.load(Path(folder))
        self.assertEqual(saved.zoom, 1.25)
        self.assertEqual(saved.window_arguments(self.SCREENS)["x"], 2000)
        self.assertNotIn("x", saved.window_arguments(self.SCREENS[:1]))
        self.assertEqual(saved.window_arguments(self.SCREENS[:1])["width"], 1000)

    def test_damaged_file_means_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            for text in ("", "[]", json.dumps({"unknown": 1}), json.dumps({"zoom": "big"})):
                (Path(folder) / "window.json").write_text(text, encoding="utf-8")
                self.assertEqual(Preferences.load(Path(folder)), Preferences())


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
