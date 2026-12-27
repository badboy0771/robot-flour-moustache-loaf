#!/usr/bin/env python3
"""Write the entry image: a tiny flour-dusted kitchen robot proudly
holding a hilariously lopsided sourdough loaf overhead like a trophy.

The picture ships beside this program as entry.jpg (1024x1024 JPEG).
The gate accepts a whole PNG or JPEG at /output/entry.png, at most
1 MiB and at most 1024x1024, so the program copies those bytes out
unchanged after checking they really are a complete JPEG that fits.
"""

import os
import sys

MAX_BYTES = 1024 * 1024
SOURCE_NAME = "entry.jpg"


def source_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def output_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.png")


def jpeg_size(data):
    """Return (width, height) from a JPEG's start-of-frame segment."""
    if len(data) < 4 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("entry image is not a complete JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG segment marker")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        seg_len = int.from_bytes(data[pos + 2:pos + 4], "big")
        if seg_len < 2:
            raise ValueError("corrupt JPEG segment length")
        pos += 2 + seg_len
    raise ValueError("no JPEG start-of-frame segment found")


def check(data):
    if not data:
        raise ValueError("entry image is empty")
    if len(data) > MAX_BYTES:
        raise ValueError("entry image exceeds the 1 MiB gate")
    width, height = jpeg_size(data)
    if width > 1024 or height > 1024:
        raise ValueError("entry image exceeds 1024x1024")
    if width != height:
        raise ValueError("entry image must be square")
    return width, height


def main():
    with open(source_path(), "rb") as fh:
        data = fh.read()
    width, height = check(data)
    dest = output_path()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as fh:
        fh.write(data)
    os.chmod(dest, 0o644)
    print(f"wrote {dest}: {width}x{height} JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
