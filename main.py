#!/usr/bin/env python3
"""news-image-20261205 v15 entrypoint (stdlib only).

Copies entry.png from this repository directory to MAKEFUN_OUTPUT_DIR
(or ./out), mode 0644, after verifying PNG magic bytes.
"""
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    data = SRC.read_bytes()
    if not data.startswith(PNG_MAGIC):
        print("entry.png is not a PNG (bad magic bytes)", file=sys.stderr)
        return 1
    outdir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", HERE / "out"))
    outdir.mkdir(parents=True, exist_ok=True)
    dst = outdir / "entry.png"
    shutil.copyfile(SRC, dst)
    os.chmod(dst, 0o644)
    print("delivered %s (%d bytes)" % (dst, len(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
