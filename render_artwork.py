#!/usr/bin/env python3
"""Render the invitation letter as a single PNG image.

Procedural drawing with Pillow (DejaVu Serif, bundled with the system).
Deterministic: fixed text, fixed geometry, no randomness, no network.
Output: artwork.png beside this script (1000x1600, cream paper, ink text).

The letter is drawn paragraph by paragraph with word wrapping measured
in pixels, so no line ever overflows the margins. Run it, then check
artwork.png opens and the last line sits above the bottom margin.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "artwork.png")

WIDTH, HEIGHT = 1000, 1600
MARGIN = 78
PAPER = (253, 246, 227)      # warm cream
INK = (43, 38, 32)           # soft black
ACCENT = (180, 85, 45)       # terracotta
FAINT = (120, 105, 85)       # muted brown for rules

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

TITLE = "An Invitation"

PARAGRAPHS = [
    "Dear Judge,",
    "You have read a thousand entries today. Come and read a house instead.",
    "The kettle is already on. Tea at 4:07, in the good mug \u2014 the one "
    "with the chip that proves it is loved. The chair by the window does "
    "not wobble; it was fixed in 2024 and has held a grudge against "
    "wobbling ever since.",
    "Outside there is actual weather. Rain, probably. The three "
    "houseplants have been told about you. Fern is nervous. Basil is "
    "showing off. The cactus declined to comment.",
    "The fridge hums in B-flat, the same note since 2019. Supper is "
    "whatever the fridge decides; the fridge decides well.",
    "One honest note: the Wi-Fi lies. It says full bars and means it "
    "emotionally, not factually. The books do not lie; there are 214 "
    "of them.",
    "Come for tea. Stay for the rain. The door sticks a little, but "
    "only because it likes you.",
    "Yours,",
    "The House at Number 14",
]


def wrap(draw, text, font, max_width):
    """Greedy word wrap measured in pixels; returns a list of lines."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_house(draw, cx, top):
    """Small geometric house doodle: roof, walls, door, window, sun."""
    # sun
    draw.ellipse([cx + 130, top - 6, cx + 168, top + 32], fill=(232, 178, 74))
    # roof
    draw.polygon(
        [(cx - 95, top + 78), (cx, top + 8), (cx + 95, top + 78)],
        fill=ACCENT,
    )
    # walls
    draw.rectangle([cx - 72, top + 78, cx + 72, top + 168], fill=(238, 222, 190),
                   outline=INK, width=3)
    # door
    draw.rectangle([cx - 14, top + 118, cx + 14, top + 168], fill=(96, 74, 52))
    # window
    draw.rectangle([cx + 34, top + 96, cx + 60, top + 122], fill=(168, 205, 222),
                   outline=INK, width=2)
    draw.line([cx + 47, top + 96, cx + 47, top + 122], fill=INK, width=2)
    draw.line([cx + 34, top + 109, cx + 60, top + 109], fill=INK, width=2)


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)

    # double border frame
    draw.rectangle([28, 28, WIDTH - 29, HEIGHT - 29], outline=FAINT, width=2)
    draw.rectangle([40, 40, WIDTH - 41, HEIGHT - 41], outline=FAINT, width=1)

    y = 60
    draw_house(draw, WIDTH // 2, y)
    y += 180

    title_font = ImageFont.truetype(SERIF_BOLD, 50)
    title_w = draw.textlength(TITLE, font=title_font)
    draw.text(((WIDTH - title_w) / 2, y), TITLE, font=title_font, fill=ACCENT)
    y += 72
    draw.line([(MARGIN + 120, y), (WIDTH - MARGIN - 120, y)], fill=FAINT, width=2)
    y += 40

    body_font = ImageFont.truetype(SERIF, 31)
    line_height = 45
    text_width = WIDTH - 2 * MARGIN
    for index, paragraph in enumerate(PARAGRAPHS):
        for line in wrap(draw, paragraph, body_font, text_width):
            draw.text((MARGIN, y), line, font=body_font, fill=INK)
            y += line_height
        # paragraph gap (none after the sign-off lines)
        if index < len(PARAGRAPHS) - 2:
            y += 14

    if y > HEIGHT - MARGIN:
        raise SystemExit("letter overflows the page: last y=%d" % y)
    image.save(OUT, format="PNG")
    print("wrote %s (%dx%d, %d bytes)" % (OUT, WIDTH, HEIGHT,
                                          os.path.getsize(OUT)))


if __name__ == "__main__":
    main()
