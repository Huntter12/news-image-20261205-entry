#!/usr/bin/env python3
"""Deliver the entry image to the output directory.

Standard library only: read entry.png from this script's own directory,
verify its PNG magic bytes, and copy it to MAKEFUN_OUTPUT_DIR (or ./out
when unset), mode 0644.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as fh:
        magic = fh.read(8)
    assert magic == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(here,
                                                                   "out")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print(f"wrote {dst} ({os.path.getsize(dst)} bytes)")


if __name__ == "__main__":
    main()
