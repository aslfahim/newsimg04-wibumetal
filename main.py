#!/usr/bin/env python3
"""Entry point for news-image-20261204 (wibumetal).

Copies the pre-rendered entry.png shipped in this repository into
$MAKEFUN_OUTPUT_DIR/entry.png. Standard library only: no network,
no image libraries, no timestamps -- the copy is byte-identical on
every run, so the grader's two runs write the same bytes.

The image itself (a post-office stamp sheet of 40 stories from
Friday 4 December 2026) is rendered separately by gen_image.py
and committed here as entry.png; this file only moves those bytes.
"""

import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def check_png(path):
    """Validate the PNG header: magic bytes, IHDR size, and file size."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png: bad PNG magic")
    if head[12:16] != b"IHDR":
        raise SystemExit("entry.png: first chunk is not IHDR")
    width, height = struct.unpack(">II", head[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        raise SystemExit("entry.png: %dx%d exceeds %d" % (width, height, MAX_DIM))
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit("entry.png: %d bytes exceeds 1 MiB" % size)
    return width, height, size


def main():
    width, height, size = check_png(SOURCE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, dest)
    with open(SOURCE, "rb") as fh:
        src_digest = hashlib.sha256(fh.read()).hexdigest()
    with open(dest, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    if digest != src_digest:
        raise SystemExit("copy mismatch: output differs from entry.png")
    print("entry.png: %dx%d, %d bytes, sha256 %s" % (width, height, size, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
