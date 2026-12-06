#!/usr/bin/env python3
"""Hand the finished 5 December 2026 front page to the grader.

The artwork itself is drawn ahead of time by build.py and kept beside
this file as entry.png. This program's only job is to deliver that
finished picture, byte for byte, into the directory the grader names
with MAKEFUN_OUTPUT_DIR (falling back to ./output/ when unset).

Nothing is redrawn or recompressed here, and nothing is written back
into this repository: the picture is read once, checked to be a PNG,
and copied out with mode 0644.
"""

import hashlib
import os
import sys
from pathlib import Path

MAGIC = b"\x89PNG\r\n\x1a\n"


def main() -> int:
    root = Path(__file__).resolve().parent
    src = root / "entry.png"

    try:
        blob = src.read_bytes()
    except OSError as exc:
        print("error: cannot read %s: %s" % (src, exc), file=sys.stderr)
        return 1

    if blob[:8] != MAGIC:
        print("error: %s is not a PNG (first bytes %r)"
              % (src, blob[:8]), file=sys.stderr)
        return 1

    dest_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR")
                    or (Path.cwd() / "output"))
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print("error: cannot create %s: %s" % (dest_dir, exc),
              file=sys.stderr)
        return 1

    dest = dest_dir / "entry.png"
    try:
        with open(dest, "wb") as fh:
            fh.write(blob)
        os.chmod(dest, 0o644)
    except OSError as exc:
        print("error: cannot write %s: %s" % (dest, exc), file=sys.stderr)
        return 1

    print("delivered %d bytes to %s" % (len(blob), dest))
    print("md5: %s" % hashlib.md5(blob).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
