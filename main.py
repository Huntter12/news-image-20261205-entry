#!/usr/bin/env python3
"""Deliver the finished front-page artwork for 5 December 2026.

The picture itself was drawn ahead of time by the companion build script
and stored next to this file as ``entry.png``. This script does only one
job: hand that finished picture over to the grader, byte for byte.

It reads the stored picture, makes sure it really is a PNG, and drops an
exact copy into the folder the grader points at with MAKEFUN_OUTPUT_DIR
(or ./output/ when that variable is not set). Nothing is redrawn, nothing
is recompressed, and nothing is written back into this repository.
"""

import hashlib
import os
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def deliver() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"

    try:
        picture = source.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {source}: {exc}", file=sys.stderr)
        return 1

    if not picture.startswith(PNG_MAGIC):
        print(
            f"error: {source} does not start with the PNG magic bytes "
            f"(got {picture[:8]!r})",
            file=sys.stderr,
        )
        return 1

    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or (Path.cwd() / "output"))
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create {target_dir}: {exc}", file=sys.stderr)
        return 1

    target = target_dir / "entry.png"
    try:
        with open(target, "wb") as handle:
            handle.write(picture)
        os.chmod(target, 0o644)
    except OSError as exc:
        print(f"error: cannot write {target}: {exc}", file=sys.stderr)
        return 1

    digest = hashlib.md5(picture).hexdigest()
    print(f"delivered {len(picture)} bytes to {target}")
    print(f"md5: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(deliver())
