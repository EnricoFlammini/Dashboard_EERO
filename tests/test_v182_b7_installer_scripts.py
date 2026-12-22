"""v1.8.2 Build 7: the Linux / Proxmox helper scripts must run as documented.

The READMEs tell users to run `sudo /opt/eero-dashboard/deploy/linux/install.sh --update`, but the
scripts were committed as 100644, so that failed with "Permission denied". Updates also run git as
root on a checkout owned by the service user, which git refuses as "dubious ownership" unless the
directory is marked safe.
"""
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = [
    "deploy/linux/install.sh",
    "deploy/linux/uninstall.sh",
    "deploy/linux/build-deb.sh",
    "deploy/linux/build-rpm.sh",
    "deploy/proxmox/ct/eero-dashboard.sh",
    "deploy/proxmox/install/eero-dashboard-install.sh",
]


class InstallerScriptsTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("git") and (ROOT / ".git").exists(), "needs a git checkout")
    def test_scripts_are_committed_executable(self):
        out = subprocess.run(["git", "ls-files", "-s", *SCRIPTS], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        modes = {line.split("\t")[1]: line.split()[0] for line in out.splitlines()}
        self.assertEqual(set(modes), set(SCRIPTS))
        for path, mode in modes.items():
            self.assertEqual(mode, "100755", path)

    def test_updates_mark_the_install_dir_safe_for_git(self):
        for path in ("deploy/linux/install.sh", "deploy/proxmox/install/eero-dashboard-install.sh"):
            text = (ROOT / path).read_text(encoding="utf-8")
            for line in text.splitlines():
                if 'git ' in line and '-C "$INSTALL_DIR"' in line:
                    self.assertIn('safe.directory="$INSTALL_DIR"', line, f"{path}: {line.strip()}")

    def test_install_restores_exec_bit_after_checkout(self):
        text = (ROOT / "deploy/linux/install.sh").read_text(encoding="utf-8")
        self.assertIn('chmod +x "${INSTALL_DIR}"/deploy/linux/*.sh', text)


if __name__ == "__main__":
    unittest.main()
