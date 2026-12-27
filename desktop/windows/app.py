"""Starts the Windows app: ``python desktop/windows/app.py``. PyInstaller bundles this same file."""

import sys

from eero_shell.main import main

if __name__ == "__main__":
    sys.exit(main())
