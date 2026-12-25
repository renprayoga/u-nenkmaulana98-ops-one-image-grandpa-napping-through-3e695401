#!/usr/bin/env python3
"""Grandpa Napping Through His Own Birthday Surprise.

One-image entry: the picture ships beside this program as entry.png and
the program's whole job is to place it where the judge looks,
/output/entry.png, after checking it still matches the gate exactly
(1024x1024, at most 1 MiB). Failing loudly here beats handing the
judge a file the gate would silently zero.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk with only the stdlib."""
    with path.open("rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path.name} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path.name} has no IHDR chunk first")
    return struct.unpack(">II", header[16:24])


def main():
    if not SOURCE.is_file():
        print(f"missing image: {SOURCE}", file=sys.stderr)
        return 1
    size = SOURCE.stat().st_size
    if size > MAX_BYTES:
        print(f"entry.png is {size} bytes, gate allows {MAX_BYTES}", file=sys.stderr)
        return 1
    dims = png_dimensions(SOURCE)
    if dims != EXPECTED:
        print(f"entry.png is {dims[0]}x{dims[1]}, gate wants 1024x1024", file=sys.stderr)
        return 1

    # The harness names its output dir when it sets one; the rules'
    # /output is the default when it does not.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / "entry.png"
        shutil.copyfile(SOURCE, target)
    except OSError:
        # Local runs may not own /output; the sandbox does. Fall back
        # beside the program so a local check still proves the copy.
        target = HERE / "output" / "entry.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE, target)
    # Prove the copy landed whole: a truncated write would pass the
    # size check above (that ran on the source) and fail the gate.
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    if digest(target) != digest(SOURCE):
        print(f"copy mismatch: {target} differs from {SOURCE}", file=sys.stderr)
        return 1
    print(f"wrote {target} ({size} bytes, {dims[0]}x{dims[1]}, sha256 verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
