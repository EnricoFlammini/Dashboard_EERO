# PyInstaller spec for the shared desktop backend (Issue #126 / #127). UNTESTED SKELETON:
# build with `pyinstaller desktop/backend/eero-dashboard.spec` from the repo root and verify
# with `desktop/backend/smoke_test.py` pointed at dist/eero-dashboard/eero-dashboard.
from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

a = Analysis(
    ["launcher.py"],
    pathex=["../.."],
    datas=[
        ("../../app/static", "app/static"),
        ("../../app/templates", "app/templates"),
        ("../../app/i18n_locales", "app/i18n_locales"),
        ("../../BUILD_NUMBER", "."),
        ("../../changelog.md", "."),
    ],
    hiddenimports=collect_submodules("app") + collect_submodules("uvicorn"),
    cipher=block_cipher,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="eero-dashboard", console=True)
coll = COLLECT(exe, a.binaries, a.zipfiles, a.datas, name="eero-dashboard")
