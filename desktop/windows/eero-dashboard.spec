# PyInstaller spec of the Windows app (Issue #126): the shell and the shared backend in one folder.
# From the repo root: pyinstaller --noconfirm desktop/windows/eero-dashboard.spec
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).parents[1]
sys.path.insert(0, str(ROOT))  # collect_submodules("app") imports the package

# The shell shows its version and compares it with other copies, without importing the backend
import app  # noqa: E402

VERSION_FILE = Path(workpath) / "app-version.txt"
VERSION_FILE.parent.mkdir(parents=True, exist_ok=True)
VERSION_FILE.write_text(app.__version__, encoding="utf-8")

ICON = str(ROOT / "desktop/assets/icons/app-icon.ico")

backend = Analysis(
    [str(ROOT / "desktop/backend/launcher.py")],
    pathex=[str(ROOT)],
    datas=[
        (str(ROOT / "app/static"), "app/static"),
        (str(ROOT / "app/templates"), "app/templates"),
        (str(ROOT / "app/i18n_locales"), "app/i18n_locales"),
        (str(ROOT / "BUILD_NUMBER"), "."),
        (str(ROOT / "changelog.md"), "."),
        *collect_data_files("tzdata"),
        *collect_data_files("apprise"),
    ],
    hiddenimports=[
        *collect_submodules("app"), *collect_submodules("uvicorn"), *collect_submodules("apprise"),
        *collect_submodules("tzdata"),
    ],
)
shell = Analysis(
    [str(ROOT / "desktop/windows/app.py")],
    pathex=[str(ROOT / "desktop/windows")],
    datas=[
        (str(ROOT / "desktop/assets/icons/*-32.png"), "icons"), (ICON, "icons"), (str(VERSION_FILE), "."),
        (str(ROOT / "BUILD_NUMBER"), "."),
    ],
    hiddenimports=["pystray._win32"],
)

backend_exe = EXE(
    PYZ(backend.pure), backend.scripts, [], exclude_binaries=True, name="eero-dashboard-backend", console=True, icon=ICON)
shell_exe = EXE(
    PYZ(shell.pure), shell.scripts, [], exclude_binaries=True, name="eeroDashboard", console=False, icon=ICON)
COLLECT(
    shell_exe, shell.binaries, shell.datas, backend_exe, backend.binaries, backend.datas, name="eeroDashboard")
