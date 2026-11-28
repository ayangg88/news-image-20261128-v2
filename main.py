#!/usr/bin/env python3
"""The World Desk — Saturday 28 November 2026 (news-image-20261128 v2).

Writes one image, /output/entry.png, by copying the bundled entry.png
after verifying it. Python 3.13 standard library only; no network.
Deterministic: every run writes the same bytes.
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = "/output"
OUT = os.path.join(OUT_DIR, "entry.png")
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECT_W, EXPECT_H = 1024, 1024


def main():
    with open(SRC, "rb") as f:
        data = f.read()
    if data[:8] != PNG_MAGIC:
        sys.exit("entry.png: not a PNG (bad magic)")
    if len(data) > MAX_BYTES:
        sys.exit("entry.png: over 1 MiB")
    if len(data) < 33 or data[12:16] != b"IHDR":
        sys.exit("entry.png: missing IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECT_W, EXPECT_H):
        sys.exit("entry.png: expected 1024x1024, got %dx%d" % (width, height))
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    with open(OUT, "rb") as f:
        back = f.read()
    if back != data:
        sys.exit("entry.png: copy mismatch")
    # verify the copy on disk, not just the bytes in memory
    if back[:8] != PNG_MAGIC or back[12:16] != b"IHDR":
        sys.exit("entry.png: copy failed verification")
    out_w, out_h = struct.unpack(">II", back[16:24])
    if (out_w, out_h) != (EXPECT_W, EXPECT_H):
        sys.exit("entry.png: copy is %dx%d, expected 1024x1024" % (out_w, out_h))
    print("wrote /output/entry.png (%d bytes, %dx%d, sha256 %s)"
          % (len(data), out_w, out_h, hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
