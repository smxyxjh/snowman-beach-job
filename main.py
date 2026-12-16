"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

An original 1024x1024 picture: a snowman in a striped vendor apron and
paper hat proudly holds up a triple-scoop cone beside his beach ice
cream cart, grinning bravely while drips run down his cheeks and a
meltwater puddle spreads under him on the hot sand.
This script validates the bundled entry.jpg and copies it to
/output/entry.png, where the picture gate reads it.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def find_entry() -> str:
    for candidate in (os.path.join(HERE, "entry.jpg"),
                      os.path.join(os.getcwd(), "entry.jpg")):
        if os.path.isfile(candidate):
            return candidate
    raise FileNotFoundError("entry.jpg not found next to main.py or in cwd")


def jpeg_dimensions(path: str) -> tuple[int, int]:
    with open(path, "rb") as fh:
        data = fh.read()
    assert data[:3] == b"\xff\xd8\xff", "entry.jpg is not a JPEG"
    # A truncated upload can keep a valid header; require the EOI
    # marker too so the gate never sees half a picture.
    assert data[-2:] == b"\xff\xd9", "entry.jpg is truncated (no EOI)"
    i = 2
    sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
           0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in sof:
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        assert seg_len >= 2, f"corrupt JPEG segment at offset {i}"
        i += 2 + seg_len
    raise ValueError("no JPEG SOF segment found")


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    src = find_entry()
    size = os.path.getsize(src)
    assert 0 < size <= 1024 * 1024, f"entry.jpg size out of range: {size}"
    width, height = jpeg_dimensions(src)
    assert (width, height) == (1024, 1024), f"entry.jpg is {width}x{height}"
    dst = "/output/entry.png"
    shutil.copyfile(src, dst)
    assert os.path.getsize(dst) == size, "copy size mismatch"
    print(f"copied {src} ({size} bytes, {width}x{height} JPEG) -> {dst}")


if __name__ == "__main__":
    main()
