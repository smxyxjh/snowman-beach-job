"""Deliver the snowman beach-job picture to the scoring gate.

The artwork lives beside this file as entry.jpg. Before copying it to
/output/entry.png we sanity-check the JPEG: start and end markers,
file size, and the frame dimensions parsed from the SOF segment.
"""

import os
import shutil
import struct

ROOT = os.path.dirname(os.path.abspath(__file__))
DEST = "/output/entry.png"
MAX_BYTES = 1024 * 1024
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def locate_image():
    """Return the first entry.jpg found near the script or the cwd."""
    for folder in (ROOT, os.getcwd()):
        path = os.path.join(folder, "entry.jpg")
        if os.path.isfile(path):
            return path
    raise FileNotFoundError("entry.jpg missing beside main.py and in cwd")


def frame_size(blob):
    """Walk JPEG segments until the start-of-frame gives the size."""
    if blob[:2] != b"\xff\xd8":
        raise ValueError("missing JPEG SOI marker")
    if blob[-2:] != b"\xff\xd9":
        raise ValueError("missing JPEG EOI marker, file truncated")
    pos = 2
    while pos + 4 <= len(blob):
        if blob[pos] != 0xFF:
            pos += 1
            continue
        marker = blob[pos + 1]
        if marker in SOF_MARKERS:
            height, width = struct.unpack(">HH", blob[pos + 5:pos + 9])
            return width, height
        if marker == 0xD8 or 0xD0 <= marker <= 0xD9:
            pos += 2
            continue
        length = struct.unpack(">H", blob[pos + 2:pos + 4])[0]
        if length < 2:
            raise ValueError("corrupt segment length at %d" % pos)
        pos += 2 + length
    raise ValueError("no start-of-frame segment in JPEG")


def main():
    source = locate_image()
    with open(source, "rb") as handle:
        blob = handle.read()
    if not 0 < len(blob) <= MAX_BYTES:
        raise ValueError("entry.jpg size %d out of range" % len(blob))
    width, height = frame_size(blob)
    if (width, height) != (1024, 1024):
        raise ValueError("expected 1024x1024, got %dx%d" % (width, height))
    os.makedirs(os.path.dirname(DEST), exist_ok=True)
    shutil.copyfile(source, DEST)
    if os.path.getsize(DEST) != len(blob):
        raise ValueError("copied file size differs from source")
    print("delivered entry.jpg: %d bytes, %dx%d, at %s"
          % (len(blob), width, height, DEST))


if __name__ == "__main__":
    main()
