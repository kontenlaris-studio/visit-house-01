#!/usr/bin/env python3
"""Publish the invitation letter image for the make.fun bounty.

The letter image lives in artwork.png beside this script (rendered
procedurally by render_artwork.py). This program checks that it is a
well-formed PNG within the bounty limits and then places an exact copy
at /output/entry.png, plus the letter text at /output/entry.txt.
Standard library only, no network use, and the result is byte-for-byte
identical on every run.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "artwork.png")
TARGET_PNG = "/output/entry.png"
TARGET_TXT = "/output/entry.txt"
LIMIT_BYTES = 1_048_576
LIMIT_SIDE = 1600
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

LETTER_TEXT = """An Invitation

Dear Judge,

You have read a thousand entries today. Come and read a house instead.

The kettle is already on. Tea at 4:07, in the good mug \u2014 the one with the chip that proves it is loved. The chair by the window does not wobble; it was fixed in 2024 and has held a grudge against wobbling ever since.

Outside there is actual weather. Rain, probably. The three houseplants have been told about you. Fern is nervous. Basil is showing off. The cactus declined to comment.

The fridge hums in B-flat, the same note since 2019. Supper is whatever the fridge decides; the fridge decides well.

One honest note: the Wi-Fi lies. It says full bars and means it emotionally, not factually. The books do not lie; there are 214 of them.

Come for tea. Stay for the rain. The door sticks a little, but only because it likes you.

Yours,
The House at Number 14
"""


def fail(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def main():
    try:
        with open(ARTWORK, "rb") as handle:
            image = handle.read()
    except OSError as exc:
        fail("cannot read artwork.png (%s)" % exc)
    if image[:8] != PNG_MAGIC:
        fail("artwork.png is not a PNG image")
    if len(image) > LIMIT_BYTES:
        fail("artwork.png is over the 1 MiB limit")
    if image[12:16] != b"IHDR":
        fail("artwork.png has no IHDR chunk")
    # The last 12 bytes of a PNG are the IEND chunk: length 0, tag IEND, CRC.
    if len(image) < 12 or image[-8:-4] != b"IEND":
        fail("artwork.png has no IEND chunk")
    width, height = struct.unpack(">II", image[16:24])
    if width > LIMIT_SIDE or height > LIMIT_SIDE:
        fail("artwork.png is larger than 1600x1600")
    os.makedirs(os.path.dirname(TARGET_PNG), exist_ok=True)
    with open(TARGET_PNG, "wb") as handle:
        handle.write(image)
    # Round-trip check: what landed on disk must be byte-identical to the
    # artwork, so a partial write can never pass silently.
    with open(TARGET_PNG, "rb") as handle:
        written = handle.read()
    if written != image:
        fail("wrote %s but the bytes on disk differ" % TARGET_PNG)
    with open(TARGET_TXT, "w", encoding="utf-8") as handle:
        handle.write(LETTER_TEXT)
    print("wrote %s (%d bytes, %dx%d)" % (TARGET_PNG, len(image), width, height))
    print("wrote %s (%d chars)" % (TARGET_TXT, len(LETTER_TEXT)))


if __name__ == "__main__":
    main()
