"""v1.8.2 Build 11: the profile pickers list only devices that have no profile."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from app.services.poller import background_poller

ROOT = Path(__file__).resolve().parents[1]
JS = (ROOT / "app/static/js/modules/devices.js").read_text(encoding="utf-8")
HTML = (ROOT / "app/templates/components/profiles_section.html").read_text(encoding="utf-8")


class UnassignedPickerTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_candidates_exclude_every_assigned_device(self):
        getters = [
            re.search(rf"    get {name}\(\) \{{.*?\n    \}},", JS, re.S).group(0)
            for name in ("unassignedDevices", "assignPickerCandidates")
        ]
        script = "const o = {" + "\n".join(getters) + """
          assignPickerProfileId: 'filippo', assignPickerSearch: '',
          devices: [
            {mac: '1', nickname: 'QNAP', profile_id: 'casa'},
            {mac: '2', nickname: 'PC Filippo', profile_id: 'filippo'},
            {mac: '3', nickname: 'A16-Filippo', profile_id: null},
            {mac: '4', nickname: 'PC Enrico', profile_id: ''}]};
          const all = o.assignPickerCandidates.map(d => d.mac);
          o.assignPickerSearch = 'a16';
          console.log(JSON.stringify([all, o.assignPickerCandidates.map(d => d.mac)]));"""
        out = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), [["3", "4"], ["3"]])

    def test_new_profile_form_uses_the_same_list(self):
        self.assertIn('x-for="d in unassignedDevices"', HTML)
        self.assertNotIn('x-for="d in devices"', HTML)


class DeviceProfileSourceTests(unittest.TestCase):
    PROFILES = [{"id": "casa", "name": "Casa"}, {"id": "filippo", "name": "Filippo"}]

    def test_live_session_ignores_local_profile(self):
        resolve = background_poller._resolve_device_profile
        casa = {"profile_id": "casa", "profile_name": "Casa"}
        self.assertEqual(resolve("filippo", {}, self.PROFILES, False), (None, None))
        self.assertEqual(resolve("filippo", casa, self.PROFILES, False), ("casa", "Casa"))
        self.assertEqual(resolve("NONE", casa, self.PROFILES, False), ("casa", "Casa"))

    def test_demo_keeps_local_profile(self):
        resolve = background_poller._resolve_device_profile
        self.assertEqual(resolve("filippo", {}, self.PROFILES, True), ("filippo", "Filippo"))
        self.assertEqual(resolve("NONE", {"profile_id": "casa"}, self.PROFILES, True), (None, None))


if __name__ == "__main__":
    unittest.main()
