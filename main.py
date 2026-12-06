#!/usr/bin/env python3
"""NI05 v19 entrypoint (stdlib only).

Copies the entry.png shipped in this repository to MAKEFUN_OUTPUT_DIR
(or ./out), mode 0644, after verifying the PNG magic bytes.
"""
import os
import shutil

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        magic = f.read(8)
    assert magic == PNG_MAGIC, "entry.png is not a PNG"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(here,
                                                                   "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)


if __name__ == "__main__":
    main()
