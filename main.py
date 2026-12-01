#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — round 2 entry.

Writes the entry image to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).

The picture is a fresh AI-generated 3D-render kitten (huge amber eyes, blep,
daisy crown, hugging a smiling plush fish, waving a paw with pink toe beans,
wedged into a cardboard box, plain bright background), prepared as a
gate-safe PNG (1024x1024, under 1 MiB) and shipped beside this script as
kitten.png. This program is pure stdlib: it validates the shipped asset and
copies it to the output path, so it runs identically in the grader sandbox
(no Pillow, no network, no third-party packages).
"""

import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_DIM = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from a PNG's IHDR chunk (bytes 16..24)."""
    if len(data) < 24 or data[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def main() -> int:
    here = Path(__file__).resolve().parent
    asset = here / "kitten.png"
    if not asset.is_file():
        print(f"missing asset: {asset}", file=sys.stderr)
        return 1

    data = asset.read_bytes()
    width, height = png_dimensions(data)
    if width > MAX_DIM or height > MAX_DIM:
        print(f"image too large: {width}x{height}", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"image over 1 MiB: {len(data)} bytes", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    out_path.write_bytes(data)
    # Re-read what we wrote and confirm it is still the same valid PNG.
    written = out_path.read_bytes()
    if written != data or png_dimensions(written) != (width, height):
        print("output verification failed", file=sys.stderr)
        return 1
    print(f"wrote {out_path} ({width}x{height}, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
