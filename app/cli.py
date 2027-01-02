"""Command line entry point of the Python package (``pipx install eero-dashboard``)."""
import argparse
import os
import sys
from pathlib import Path
from typing import List, Optional

from app import __version__
from app.paths import get_default_data_dir, get_resource_file

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8085


def _port(value: str) -> int:
    try:
        port = int(value)
    except ValueError:
        port = 0
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError(f"invalid port: {value!r} (use a number from 1 to 65535)")
    return port


def _build_number() -> str:
    path = get_resource_file("BUILD_NUMBER")
    return path.read_text(encoding="utf-8").strip() if path else "?"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="eero-dashboard", description="Starts the eero Dashboard web server.")
    parser.add_argument(
        "--host",
        default=os.environ.get("HOST") or DEFAULT_HOST,
        help="address to listen on (default: %(default)s; use 0.0.0.0 to open it from other devices)",
    )
    # A string default goes through type=, so a wrong PORT variable gives a clear error too.
    parser.add_argument(
        "--port", type=_port, default=os.environ.get("PORT") or str(DEFAULT_PORT), help="port (default: %(default)s)"
    )
    parser.add_argument("--data-dir", help="folder for the database and the eero session")
    parser.add_argument("--version", action="version", version=f"eero-dashboard {__version__} build {_build_number()}")
    return parser


def _resolve_data_dir(explicit: Optional[str]) -> Path:
    """Always the same folder, whatever folder or service the command starts from."""
    env = {key: os.environ[key] for key in ("DATA_DIR", "APPDATA", "XDG_DATA_HOME") if key in os.environ}
    if explicit:
        env["DATA_DIR"] = explicit
    # frozen=True skips the ./data folder, meant for a source checkout.
    return get_default_data_dir(env=env, is_container=False, frozen=True).resolve()


def main(argv: Optional[List[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    data_dir = _resolve_data_dir(args.data_dir)
    try:
        data_dir.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        print(f"Cannot create the data folder {data_dir}: {err}", file=sys.stderr)
        return 1

    # Settings are read when app.main is imported, so the environment comes first.
    os.environ["DATA_DIR"] = str(data_dir)
    if {"site-packages", "dist-packages"} & set(Path(__file__).resolve().parts):
        os.environ.setdefault("EERO_RUNTIME", "pypi")

    import uvicorn

    shown_host = "localhost" if args.host in ("0.0.0.0", "127.0.0.1", "::") else args.host
    print(f"eero Dashboard: http://{shown_host}:{args.port}")
    print(f"Data folder: {data_dir}")
    print("Press Ctrl+C to stop.", flush=True)
    uvicorn.run("app.main:app", host=args.host, port=args.port, workers=1, log_level="info")
    return 0


if __name__ == "__main__":
    sys.exit(main())
