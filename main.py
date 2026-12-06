#!/usr/bin/env python3
"""news-image-20261205 v17 — entrypoint (stdlib only).

Copies the pre-rendered entry.png from this directory to
MAKEFUN_OUTPUT_DIR (default ./out), mode 0644, after verifying the
PNG magic bytes. Deterministic: same bytes every run.
"""
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    src = HERE / "entry.png"
    data = src.read_bytes()
    if not data.startswith(PNG_MAGIC):
        print("entry.png: bad PNG magic", file=sys.stderr)
        return 1
    outdir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"))
    outdir.mkdir(parents=True, exist_ok=True)
    dst = outdir / "entry.png"
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print("delivered %s (%d bytes)" % (dst, len(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
