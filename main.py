"""Ship the front-page image to the place the grader looks.

This program does one small job: it takes the entry.png that sits next to
it, makes sure the file is a complete PNG inside the competition's limits,
and writes those exact bytes to /output/entry.png (or to the directory named
by MAKEFUN_OUTPUT_DIR when that variable is set). It reads nothing from the
network and nothing outside this folder, so every run produces the same
bytes.
"""
import binascii
import hashlib
import os
import struct
import sys

LIMIT_BYTES = 1048576
LIMIT_SIDE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def complain(message):
    raise ValueError(message)


def check_png(blob):
    """Walk the PNG chunk by chunk; return (width, height) if it is whole."""
    if len(blob) > LIMIT_BYTES:
        complain("entry.png is larger than 1048576 bytes")
    if len(blob) < 8 or blob[:8] != PNG_SIGNATURE:
        complain("entry.png does not start with the PNG signature")
    if not blob.endswith(b"IEND" + binascii.unhexlify(b"ae426082")):
        complain("entry.png does not end with a proper IEND chunk")
    width = height = None
    offset = 8
    saw_end = False
    while offset + 8 <= len(blob):
        (size,) = struct.unpack(">I", blob[offset:offset + 4])
        kind = blob[offset + 4:offset + 8]
        body = blob[offset + 8:offset + 8 + size]
        if len(body) != size:
            complain("entry.png has a truncated chunk: " + kind.decode("latin-1"))
        (stored_crc,) = struct.unpack(
            ">I", blob[offset + 8 + size:offset + 12 + size])
        if binascii.crc32(kind + body) & 0xFFFFFFFF != stored_crc:
            complain("entry.png has a bad CRC in chunk: " + kind.decode("latin-1"))
        if kind == b"IHDR":
            (width, height) = struct.unpack(">II", body[:8])
            if width == 0 or height == 0:
                complain("entry.png has a zero dimension")
            if width > LIMIT_SIDE or height > LIMIT_SIDE:
                complain("entry.png is larger than 1024x1024")
        if kind == b"IEND":
            saw_end = True
            if offset + 12 + size != len(blob):
                complain("entry.png has bytes after IEND")
            break
        offset += 12 + size
    if width is None:
        complain("entry.png has no IHDR chunk")
    if not saw_end:
        complain("entry.png has no IEND chunk")
    return width, height


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(folder, "entry.png"), "rb") as handle:
        blob = handle.read()
    width, height = check_png(blob)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    with open(target, "wb") as handle:
        handle.write(blob)
    with open(target, "rb") as handle:
        written = handle.read()
    if written != blob:
        complain("the file written to " + target + " differs from entry.png")
    digest = hashlib.sha256(blob).hexdigest()
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (target, width, height, len(blob), digest[:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
