# PyInstaller spec of the shared desktop backend, bundled inside the macOS app (Issue #127).
# From the repo root: pyinstaller --noconfirm desktop/backend/eero-dashboard.spec
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).parents[1]
sys.path.insert(0, str(ROOT))  # collect_submodules("app") imports the package

a = Analysis(
    [str(ROOT / "desktop/backend/launcher.py")],
    pathex=[str(ROOT)],
    datas=[
        (str(ROOT / "app/static"), "app/static"),
        (str(ROOT / "app/templates"), "app/templates"),
        (str(ROOT / "app/i18n_locales"), "app/i18n_locales"),
        (str(ROOT / "BUILD_NUMBER"), "."),
        (str(ROOT / "changelog.md"), "."),
        *collect_data_files("apprise"),
    ],
    hiddenimports=[*collect_submodules("app"), *collect_submodules("uvicorn"), *collect_submodules("apprise")],
)
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name="eero-dashboard", console=True)
COLLECT(exe, a.binaries, a.datas, name="eero-dashboard")
