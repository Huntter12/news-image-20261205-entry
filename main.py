#!/usr/bin/env python3
"""NI05 v16 entrypoint (stdlib only).

Copies entry.png from this directory to MAKEFUN_OUTPUT_DIR
(or ./out), mode 0644, after verifying PNG magic bytes.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    with open(src, "rb") as f:
        magic = f.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        sys.exit("entry.png is not a PNG")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR",
                            os.path.join(HERE, "out"))
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print("delivered %s %d bytes" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
