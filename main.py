#!/usr/bin/env python3
"""Entrypoint for the news-image-20261205 entry (v12).

Copies the bundled entry.png to the grader's output directory.
Standard library only: the grader runs python:3.13 with nothing
installed, so this file imports nothing beyond shutil, os and sys.

The image itself is produced locally by build.py (Pillow) and shipped
in the repository; this program only delivers it, byte for byte.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    with open(SOURCE, "rb") as fh:
        head = fh.read(len(PNG_MAGIC))
    if head != PNG_MAGIC:
        print("entry.png is not a PNG file", file=sys.stderr)
        return 1
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    os.chmod(dest, 0o644)
    print("delivered %s (%d bytes)" % (dest, os.path.getsize(dest)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
