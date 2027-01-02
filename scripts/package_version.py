"""Version of the Python package, read by hatchling when it builds (see pyproject.toml).

PyPI never accepts the same version twice, while one release can receive several builds.
The build number becomes the post-release: version 1.8.3, build 3 is ``1.8.3.post3``.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def package_version(root: Path = ROOT) -> str:
    source = (root / "app" / "__init__.py").read_text(encoding="utf-8")
    match = re.search(r'^__version__\s*=\s*"([^"]+)"', source, re.M)
    if match is None:
        raise ValueError("__version__ not found in app/__init__.py")
    build = int((root / "BUILD_NUMBER").read_text(encoding="utf-8").strip())
    return f"{match.group(1)}.post{build}"


__version__ = package_version()
