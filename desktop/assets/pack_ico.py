"""Packs PNG files into a Windows .ico (PNG-compressed entries, supported since Windows Vista).

Usage: python pack_ico.py out.ico 16.png 32.png 256.png ...   (each PNG must be square)
No dependencies, so it runs on any platform that builds the Windows app.
"""
import struct
import sys
from pathlib import Path


def png_size(data: bytes) -> int:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    if width != height:
        raise SystemExit("icon images must be square")
    return width


def main(out: str, sources: list[str]) -> None:
    images = sorted((png_size(data), data) for data in (Path(p).read_bytes() for p in sources))
    header = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries, payload = b"", b""
    for size, data in images:
        edge = 0 if size >= 256 else size  # 0 means 256 in the ICO format
        entries += struct.pack("<BBBBHHII", edge, edge, 0, 0, 1, 32, len(data), offset + len(payload))
        payload += data
    Path(out).write_bytes(header + entries + payload)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2:])
