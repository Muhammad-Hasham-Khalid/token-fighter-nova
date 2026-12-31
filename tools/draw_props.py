# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.0.0"]
# ///
"""Draws the props of the builder's stunts. tools/agents draws the builder herself.

Every pixel comes from this file, so the pictures are made for this game.
Run it after a change here, and tools/bake_art.py after it: uv run tools/draw_props.py
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "art/effects/builder"
WIDTH, HEIGHT = 176, 124


LETTERS = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110", "E": "111100110100111",
    "F": "111100110100100", "G": "011100101101011", "H": "101101111101101", "I": "111010010010111", "K": "101101110101101",
    "L": "100100100100111", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100", "R": "110101110101101",
    "S": "011100010001110", "T": "111010010010010", "U": "101101101101111", "Y": "101101010010010", "%": "101001010100101",
    "0": "111101101101111", "1": "010110010010111", " ": "0" * 15, "+": "000010111010000",
}


def blank(width=WIDTH, height=HEIGHT):
    return Image.new("RGBA", (width, height))


def dot(picture, x, y, color):
    x, y = round(x), round(y)
    if 0 <= x < picture.width and 0 <= y < picture.height:
        picture.putpixel((x, y), Image.new("RGBA", (1, 1), color).getpixel((0, 0)))


def write(picture, x, y, text, color):
    for index, letter in enumerate(text):
        for place, mark in enumerate(LETTERS[letter]):
            if mark == "1":
                dot(picture, x + index * 4 + place % 3, y + place // 3, color)


def turned(picture, angle):
    """Turns a picture around its middle and keeps hard pixels. A larger copy is turned, so lines stay whole."""
    if angle == 0:
        return picture
    large = picture.resize((picture.width * 4, picture.height * 4), Image.NEAREST)
    large = large.rotate(angle, Image.NEAREST, expand=True)
    return large.resize((large.width // 4, large.height // 4), Image.NEAREST)


def save_sheet(folder, name, frames):
    sheet = blank(frames[0].width * len(frames), frames[0].height)
    for index, picture in enumerate(frames):
        sheet.paste(picture, (index * picture.width, 0))
    folder.mkdir(parents=True, exist_ok=True)
    sheet.save(folder / f"{name}.png", optimize=True)


def stamp():
    """The giant rubber stamp that falls from the sky."""
    picture = blank(104, 96)
    draw = ImageDraw.Draw(picture)
    wood, wood_light, wood_dark = "#a85a36", "#d98d58", "#6e3426"
    draw.ellipse((34, 0, 70, 32), wood_dark)
    draw.ellipse((34, 0, 67, 30), wood)
    draw.ellipse((40, 4, 52, 13), wood_light)
    draw.polygon([(45, 28), (59, 28), (63, 58), (41, 58)], wood)
    draw.polygon([(54, 28), (59, 28), (63, 58), (56, 58)], wood_dark)
    draw.line((46, 30, 44, 56), wood_light, 2)
    draw.rectangle((38, 54, 66, 60), "#ffd24a")
    draw.rectangle((38, 58, 66, 60), "#c98f1c")
    draw.polygon([(10, 60), (94, 60), (102, 82), (2, 82)], wood)
    draw.polygon([(80, 60), (94, 60), (102, 82), (86, 82)], wood_dark)
    draw.line((12, 62, 78, 62), wood_light, 2)
    draw.rectangle((2, 82, 101, 88), "#3a2a3c")
    draw.rectangle((4, 89, 99, 95), "#d8343c")
    draw.rectangle((4, 93, 99, 95), "#8c1f2c")
    for x in range(8, 98, 7):
        draw.rectangle((x, 90, x + 2, 95), "#8c1f2c")
    return picture


def imprint():
    """What the stamp leaves: red ink with holes in it."""
    font = ImageFont.truetype(ROOT / "art/fonts/Bangers-Regular.ttf", 118)
    text = "REJECTED"
    left, top, right, bottom = font.getbbox(text)
    mask = Image.new("L", (right - left + 60, bottom - top + 52))
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((3, 3, mask.width - 4, mask.height - 4), 14, outline=255, width=9)
    draw.text((30 - left, 26 - top), text, font=font, fill=255)
    seed = 7
    for _ in range(900):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x, y = (seed >> 8) % mask.width, (seed >> 4) % mask.height
        size = 1 + seed % 3
        draw.rectangle((x, y, x + size, y + size // 2), fill=0)
    small = mask.resize((mask.width // 2, mask.height // 2), Image.LANCZOS).rotate(7, Image.BICUBIC, expand=True)
    picture = blank(*small.size)
    ink, dark = (226, 45, 56, 255), (120, 16, 34, 255)
    solid = small.point(lambda value: 255 if value > 110 else 0)
    picture.paste(dark, (2, 2), solid)
    picture.paste(ink, (0, 0), solid)
    return [picture]


def lettered(picture, facing, x, y, text, color):
    """Turns a prop to the other side, but never its words. `x` is the place of the words when it faces right."""
    if facing < 0:
        picture = picture.transpose(Image.FLIP_LEFT_RIGHT)
        x = picture.width - x - len(text) * 4 + 1
    write(picture, x, y, text, color)
    return picture


def runaway_button(facing):
    """The add to cart button: first it only looks at her, then it runs."""
    frames = []
    for i in range(5):
        picture = blank(64, 40)
        draw = ImageDraw.Draw(picture)
        lift = (0, 0, 2, 0, 2)[i]
        if i:
            for x, phase in ((24, i), (40, i + 2)):
                swing = math.sin(phase * math.pi / 2) * 8
                draw.line((x, 24 - lift, x + swing / 2 + 2, 31 - lift), "#1c1424", 2)
                draw.line((x + swing / 2 + 2, 31 - lift, x + swing, 37), "#1c1424", 2)
                draw.rectangle((x + swing, 36, x + swing + 5, 38), "#ffffff")
        y = 14 if not i else 8 - lift
        draw.rounded_rectangle((2, y, 61, y + 18), 6, "#1c1424")
        draw.rounded_rectangle((3, y + 1, 60, y + 15), 5, "#f7a531")
        draw.rounded_rectangle((3, y + 1, 60, y + 6), 5, "#ffd27a")
        if i:
            for x in (46, 54):
                draw.ellipse((x, y - 7, x + 7, y + 1), "#1c1424")
                draw.ellipse((x + 1, y - 6, x + 6, y), "#ffffff")
                draw.rectangle((x + 4, y - 4, x + 5, y - 2), "#1c1424")
        frames.append(lettered(picture, facing, 9, y + 6, "ADD TO CART", "#1c1424"))
    return frames


def checkout_door(facing):
    """The locked checkout, and how it comes down."""
    door = blank(50, 84)
    draw = ImageDraw.Draw(door)
    draw.rectangle((0, 0, 49, 83), "#241a3a")
    draw.rectangle((2, 2, 47, 83), "#4f7f8f")
    draw.rectangle((2, 2, 5, 83), "#7fb6c2")
    draw.rectangle((43, 2, 47, 83), "#345966")
    draw.rectangle((9, 26, 40, 48), "#3b6472")
    draw.rectangle((9, 54, 40, 78), "#3b6472")
    draw.rectangle((5, 8, 44, 18), "#ffffff")
    draw.arc((29, 40, 41, 54), 180, 360, "#c9ccd8", 3)
    draw.rectangle((27, 47, 43, 60), "#c98f1c")
    draw.rectangle((27, 47, 41, 58), "#ffd24a")
    draw.rectangle((34, 51, 36, 55), "#1c1424")
    door = lettered(door, facing, 9, 11, "CHECKOUT", "#d8343c")
    frames = []
    for angle in (0, 22, 50, 76, 90):
        picture = blank(116, 100)
        part = turned(door, angle * facing)
        # The lower corner on her side stays on the floor.
        left = min(max(98 - part.width, 0), 116 - part.width)
        picture.alpha_composite(part, (left if facing > 0 else 116 - left - part.width, 100 - part.height))
        frames.append(picture)
    return frames


def carton():
    picture = blank(22, 19)
    draw = ImageDraw.Draw(picture)
    draw.rectangle((0, 0, 21, 18), "#5f3a24")
    draw.rectangle((1, 1, 20, 17), "#c58a55")
    draw.rectangle((1, 1, 20, 4), "#e6b47c")
    draw.rectangle((15, 5, 20, 17), "#a06a3e")
    draw.rectangle((9, 1, 12, 17), "#f3dca8")
    draw.rectangle((3, 10, 7, 14), "#fdfaf0")
    draw.line((4, 11, 4, 13), "#1c1424")
    draw.line((6, 11, 6, 13), "#1c1424")
    return [picture]


def envelope():
    frames = []
    for wing in (0, 4):
        picture = blank(26, 20)
        draw = ImageDraw.Draw(picture)
        for x, side in ((3, -1), (22, 1)):
            draw.polygon([(x, 11), (x + 5 * side if x == 22 else x - 3, 4 + wing), (x - side * 4, 7 + wing)], "#c39bf5")
        draw.rectangle((4, 6, 21, 18), "#241433")
        draw.rectangle((5, 7, 20, 17), "#fdfaf0")
        draw.line((5, 7, 12, 13), "#8f8a90")
        draw.line((20, 7, 13, 13), "#8f8a90")
        draw.rectangle((11, 11, 14, 14), "#ee6a55")
        frames.append(picture)
    return frames


def main():
    for name, frames in {
        "stamp": [stamp()], "rejected": imprint(), "button": runaway_button(1) + runaway_button(-1), "door": checkout_door(1) + checkout_door(-1),
        "carton": carton(), "envelope": envelope(),
    }.items():
        save_sheet(PROPS, name, frames)


if __name__ == "__main__":
    main()
