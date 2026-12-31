# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.0.0"]
# ///
"""Draws the sprites of the builder and the props of her stunts, as sheets like those of the other fighters.

Every pixel comes from this file, so the pictures are made for this game.
Run it after a change here, and tools/bake_art.py after it: uv run tools/draw_builder.py
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHEETS = ROOT / "art/fighters/shelly-cartwrong"
PROPS = ROOT / "art/effects/builder"
WIDTH, HEIGHT = 176, 124
# The point between her feet, in every frame.
MIDDLE, FLOOR = 88, 116

COLORS = {
    "V": "#3d2170", "v": "#6b3bb4", "l": "#9b66e0", "L": "#c39bf5",
    "S": "#f4c4a0", "s": "#cc8a6c", "c": "#ef8f7d", "e": "#241433", "w": "#ffffff", "m": "#8c2a3c",
    "k": "#1c1424", "y": "#ffd24a", "Y": "#c98f1c", "x": "#d8343c",
}
CORAL, CORAL_LIGHT, CORAL_DARK, CORAL_DEEP = "#ee6a55", "#ff987c", "#bd4244", "#86293a"
PLUM, PLUM_LIGHT, PLUM_DARK = "#43305f", "#604a82", "#2a1c40"
SKIN, SKIN_DARK = COLORS["S"], COLORS["s"]
SHOE, SHOE_DARK = "#ffd24a", "#c98f1c"
PAPER, PAPER_DARK, PRINT = "#fdfaf0", "#cfc8ba", "#8f8a90"
CREAM, CREAM_LIGHT, CREAM_DARK, CREAM_DEEP = "#f1e0bb", "#fff6de", "#cfb486", "#937347"
VIOLET, VIOLET_DARK = "#7a49c4", "#55308f"

HEAD = """
......vvvvvvv.......
....vvlLLLllvvv.....
...vlLLllllvvvvv....
..vvlLllvvvvvvvvv...
..vllvvvvvvvvvvvVV..
.vvlvkwwwwwwwkvvvV..
.vvvvkwkwkkwwkvvvvV.
.vvvvkwkwkkwwkvvvVV.
.VvvvkkkkkkkkkvvVVV.
VVvvvvvvvVSSSSSVVV..
VVvvvvvvVsSSSSSSSV..
VVvvvvvVsSSewSSewS..
VVvvvvvVsSSeeSSeeS..
VVvvvvvVsSSeeSSeeSS.
VVvvvvVVsScSSSSScSS.
.VVvvvVyssSwwwwwS...
.VVvvVVySsSSmmmS....
..VVVVyyyssSSSSS....
...VV.yYy..sSS......
......yyy...........
"""
EYES = {
    "happy": {},
    "blink": {(11, 11): "S", (12, 11): "S", (11, 12): "S", (12, 12): "S", (15, 11): "S", (16, 11): "S", (15, 12): "S", (16, 12): "S"},
    "hurt": {
        (10, 11): "e", (11, 11): "S", (12, 11): "e", (10, 12): "S", (11, 12): "e", (12, 12): "S", (10, 13): "e", (11, 13): "S", (12, 13): "e",
        (14, 11): "e", (15, 11): "S", (16, 11): "e", (14, 12): "S", (15, 12): "e", (16, 12): "S", (14, 13): "e", (15, 13): "S", (16, 13): "e",
        (11, 15): "S", (12, 15): "m", (13, 15): "m", (14, 15): "m", (15, 15): "S", (12, 16): "m", (13, 16): "x", (14, 16): "m",
    },
    "effort": {
        (11, 11): "e", (12, 11): "S", (11, 12): "S", (12, 12): "e", (11, 13): "e", (12, 13): "S",
        (15, 11): "S", (16, 11): "e", (15, 12): "e", (16, 12): "S", (15, 13): "S", (16, 13): "e",
    },
}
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


def paste_middle(picture, part, x, y):
    picture.alpha_composite(part, (max(round(x - part.width / 2), 0), max(round(y - part.height / 2), 0)))


def head_picture(mood):
    rows = [list(row) for row in HEAD.split()]
    for (x, y), color in EYES[mood].items():
        rows[y][x] = color
    picture = blank(len(rows[0]), len(rows))
    for y, row in enumerate(rows):
        for x, mark in enumerate(row):
            if mark != ".":
                dot(picture, x, y, COLORS[mark])
    return picture


TOTE_WIDTH, TOTE_HEIGHT, TOTE_TOP = 46, 58, 17


def tote_picture(goods=True, zipped=None, bulge=0, handles=True):
    """The tote, with its lower edge at the bottom of the picture. `zipped` goes from 0 to 1."""
    picture = blank(TOTE_WIDTH + 8, TOTE_HEIGHT)
    draw = ImageDraw.Draw(picture)
    left, right, top, bottom = 5, TOTE_WIDTH + 2, TOTE_TOP, TOTE_HEIGHT - 1
    if handles:
        for shift, color in ((3, CREAM_DEEP), (0, VIOLET)):
            draw.arc((15 + shift, 3 - shift // 3, 36 + shift, 33), 180, 360, color, 3)
    if goods:
        draw.rectangle((9, 9, 18, 20), "#57b7c9")
        draw.rectangle((9, 9, 18, 10), "#a5e6ee")
        draw.rectangle((12, 9, 14, 20), "#f7f3e6")
        draw.ellipse((36, 6, 45, 16), "#ffd24a")
        draw.point((43, 9), "#1c1424")
        draw.rectangle((45, 11, 47, 12), "#ff8a3c")
        draw.line((25, 6, 28, 20), "#c98247", 4)
        draw.line((24, 6, 27, 20), "#eab06c", 2)
    draw.polygon([(left - 2 - bulge, top), (right + 2 + bulge, top), (right + bulge, bottom - 2), (right - 3, bottom), (left + 3, bottom), (left - bulge, bottom - 2)], CREAM)
    draw.polygon([(right - 9, top), (right + 2 + bulge, top), (right + bulge, bottom - 2), (right - 3, bottom), (right - 13, bottom)], CREAM_DARK)
    draw.line((left + 1, top + 4, left + 3, bottom - 6), CREAM_LIGHT, 2)
    draw.rectangle((left + 1 - bulge, 35, right - 1 + bulge, 40), VIOLET)
    draw.rectangle((right - 10, 35, right - 1 + bulge, 40), VIOLET_DARK)
    for x in range(left + 3, right - 1, 4):
        draw.point((x, 34), CREAM_DEEP)
        draw.point((x, 41), CREAM_DEEP)
    # A patch and a strip of tape: it was never tested.
    draw.rectangle((11, 44, 20, 52), CORAL)
    draw.rectangle((11, 51, 20, 52), CORAL_DARK)
    for x, y in ((13, 46), (18, 46), (13, 49), (14, 50), (15, 50), (16, 50), (17, 50), (18, 49)):
        draw.point((x, y), CREAM_LIGHT)
    draw.line((28, 52, 41, 46), "#b9bcc8", 4)
    draw.line((28, 51, 41, 45), "#e4e6ee", 1)
    draw.line((left + 4, bottom, right - 4, bottom), CREAM_DEEP)
    draw.line((left - 2 - bulge, top, right + 2 + bulge, top), CREAM_LIGHT, 2)
    draw.line((left - 1 - bulge, top + 2, right + 1 + bulge, top + 2), CREAM_DEEP)
    if zipped is not None:
        end = left + round((right - left) * zipped)
        draw.rectangle((left - 2 - bulge, top - 2, right + 2 + bulge, top + 1), "#584a6b")
        for x in range(left, end, 2):
            draw.line((x, top - 2, x, top), "#f0f0f6")
        draw.rectangle((end - 2, top - 4, end + 2, top + 2), "#ffd24a")
        draw.rectangle((end - 1, top + 2, end + 1, top + 6), "#c98f1c")
    return picture


def sold_out_tag():
    """The game draws this over the tote, so the words are never a mirror image."""
    picture = blank(23, 25)
    draw = ImageDraw.Draw(picture)
    draw.polygon([(4, 7), (11, 1), (18, 7), (21, 9), (21, 23), (1, 23), (1, 9)], "#8c1f2c")
    draw.polygon([(5, 8), (11, 3), (17, 8), (20, 10), (20, 22), (2, 22), (2, 10)], "#e23d43")
    draw.rectangle((10, 5, 12, 7), "#1c1424")
    write(picture, 4, 10, "SOLD", "#ffffff")
    write(picture, 6, 16, "OUT", "#ffffff")
    return picture


def limb(draw, start, end, lengths, bend, width, colors):
    """Two bones between two points. `bend` is the side of the joint. `colors` is base, light and dark."""
    (x1, y1), (x2, y2) = start, end
    distance = min(max(math.hypot(x2 - x1, y2 - y1), 0.1), sum(lengths) - 0.1)
    angle = math.atan2(y2 - y1, x2 - x1)
    cosine = (lengths[0] ** 2 + distance**2 - lengths[1] ** 2) / (2 * lengths[0] * distance)
    turn = math.acos(max(-1, min(1, cosine))) * bend
    joint = (x1 + lengths[0] * math.cos(angle + turn), y1 + lengths[0] * math.sin(angle + turn))
    hand = (x1 + distance * math.cos(angle), y1 + distance * math.sin(angle))
    base, light, dark = colors
    for color, shift, thickness in ((dark, 1, width), (base, 0, width), (light, -1, max(width - 4, 1))):
        for a, b in ((start, joint), (joint, hand)):
            draw.line((a[0] + shift, a[1], b[0] + shift, b[1]), color, thickness)
        draw.ellipse((joint[0] - thickness / 2 + shift, joint[1] - thickness / 2, joint[0] + thickness / 2 + shift - 1, joint[1] + thickness / 2 - 1), color)
    return hand


def shoe(draw, x, y, facing=1, angle=0):
    if angle:
        draw.polygon([(x - 3, y - 4), (x + 3, y - 4), (x + 4, y + 5), (x - 2, y + 6)], SHOE)
        draw.line((x + 4, y - 3, x + 5, y + 5), "#ffffff", 1)
        return
    toe = x + 7 * facing
    draw.polygon([(x - 3 * facing, y - 5), (x + 2 * facing, y - 5), (toe, y - 2), (toe, y), (x - 3 * facing, y)], SHOE)
    draw.line((x - 3 * facing, y, toe, y), "#ffffff")
    draw.line((x - 3 * facing, y - 1, x, y - 1), SHOE_DARK)


def receipt(draw, points):
    """The scarf: a till receipt with printed lines and a torn end."""
    for shift, color in ((1, PAPER_DARK), (0, PAPER)):
        draw.line([(x, y + shift) for x, y in points], color, 6, joint="curve")
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(int(math.hypot(x2 - x1, y2 - y1) // 3), 1)
        for step in range(steps):
            share = step / steps
            x, y = x1 + (x2 - x1) * share, y1 + (y2 - y1) * share
            slope = math.atan2(y2 - y1, x2 - x1) + math.pi / 2
            reach = 2 if step % 3 else 1
            draw.line((x - reach * math.cos(slope), y - reach * math.sin(slope), x + reach * math.cos(slope) * 0.5, y + reach * math.sin(slope) * 0.5), PRINT)


def waving(x, y, length, lift, phase):
    """Points of a scarf that blows back from her neck."""
    return [(x - length * i / 5, y + lift * (i / 5) + math.sin(phase + i * 1.25) * i * 0.65) for i in range(6)]


ARM = (12, 12)
LEG = (17, 17)
SLEEVE = (CORAL, CORAL_LIGHT, CORAL_DARK)
SLEEVE_BACK = (CORAL_DARK, CORAL_DARK, CORAL_DEEP)
TROUSERS = (PLUM, PLUM_LIGHT, PLUM_DARK)
TROUSERS_BACK = (PLUM_DARK, PLUM_DARK, "#1d122e")


def figure(picture, pose):
    """Her body without the tote. Places are from the point between her feet, up is negative."""
    draw = ImageDraw.Draw(picture)

    def at(point):
        return MIDDLE + point[0], FLOOR + point[1]

    hip, neck = at(pose["hip"]), at(pose["neck"])
    facing = pose.get("facing", 1)
    lean = neck[0] - hip[0]
    if pose.get("back_hand"):
        hand = limb(draw, (neck[0] - 4 * facing, neck[1] + 5), at(pose["back_hand"]), ARM, pose.get("back_bend", 1), 6, SLEEVE_BACK)
        draw.ellipse((hand[0] - 3, hand[1] - 3, hand[0] + 2, hand[1] + 2), SKIN_DARK)
    for foot, side, colors in ((pose["back_foot"], -3, TROUSERS_BACK), (pose["front_foot"], 2, TROUSERS)):
        foot = at(foot)
        end = limb(draw, (hip[0] + side * facing, hip[1]), (foot[0], foot[1] - 4), LEG, -facing, 8, colors)
        shoe(draw, end[0], end[1] + 4, facing)
    receipt(draw, [at(point) for point in pose["scarf"]])
    f = facing
    body = [(neck[0] - 7 * f, neck[1] + 3), (neck[0] + 6 * f, neck[1] + 3), (neck[0] + 8 * f, neck[1] + 9), (hip[0] + 7 * f, hip[1] - 9), (hip[0] + 9 * f, hip[1] + 4), (hip[0] - 9 * f, hip[1] + 5), (hip[0] - 7 * f, hip[1] - 9), (neck[0] - 8 * f, neck[1] + 9)]
    draw.polygon(body, CORAL)
    draw.polygon([body[0], (neck[0] - 3 * f, neck[1] + 3), (hip[0] - 3 * f, hip[1] - 8), (hip[0] - 4 * f, hip[1] + 5), body[5], body[6], body[7]], CORAL_DARK)
    draw.polygon([(neck[0] + 1 * f, neck[1] + 3), (neck[0] + 5 * f, neck[1] + 3), (hip[0] + 5 * f, hip[1] - 9), (hip[0] + 3 * f, hip[1] - 9)], "#fff4e6")
    draw.line((neck[0] + 1 * f, neck[1] + 4, hip[0] + 3 * f, hip[1] - 9), CORAL_LIGHT, 2)
    draw.line((neck[0] + 6 * f, neck[1] + 5, hip[0] + 5 * f, hip[1] - 9), CORAL_LIGHT, 1)
    draw.line((hip[0] + 4 * f, hip[1] - 8, hip[0] + 5 * f, hip[1] + 3), CORAL_DEEP, 1)
    draw.point((hip[0] + 2 * f, hip[1] - 4), "#ffd24a")
    draw.line((hip[0] - 1 * f, hip[1] - 1, hip[0] + 2 * f, hip[1] - 1), CORAL_DEEP)
    draw.rectangle((neck[0] - 2, neck[1] - 1, neck[0] + 2, neck[1] + 4), SKIN_DARK)
    head = head_picture(pose.get("mood", "happy"))
    if facing < 0:
        head = head.transpose(Image.FLIP_LEFT_RIGHT)
    head = turned(head, pose.get("tilt", 0))
    paste_middle(picture, head, neck[0] + lean * 0.15 + 1 * f, neck[1] - 8)
    draw.line((neck[0] - 6 * f, neck[1] + 2, neck[0] + 6 * f, neck[1] + 4), PAPER_DARK, 5)
    draw.line((neck[0] - 6 * f, neck[1] + 1, neck[0] + 6 * f, neck[1] + 3), PAPER, 4)
    for step in (-4, -1, 2, 5):
        draw.line((neck[0] + step * f, neck[1] + 1, neck[0] + step * f, neck[1] + 3), PRINT)


def front_arm(picture, pose):
    if not pose.get("front_hand"):
        return
    draw = ImageDraw.Draw(picture)
    neck = MIDDLE + pose["neck"][0], FLOOR + pose["neck"][1]
    facing = pose.get("facing", 1)
    target = MIDDLE + pose["front_hand"][0], FLOOR + pose["front_hand"][1]
    hand = limb(draw, (neck[0] + 3 * facing, neck[1] + 6), target, ARM, pose.get("front_bend", 1), 6, SLEEVE)
    draw.ellipse((hand[0] - 3, hand[1] - 3, hand[0] + 2, hand[1] + 2), SKIN)
    if pose.get("thumb"):
        draw.rectangle((hand[0] - 1, hand[1] - 6, hand[0], hand[1] - 2), SKIN)
    draw.point((hand[0], hand[1] + 2), SKIN_DARK)


def add_tote(picture, tote):
    x, y, angle = tote[:3]
    part = turned(tote_picture(**(tote[3] if len(tote) > 3 else {})), angle)
    paste_middle(picture, part, MIDDLE + x, FLOOR + y)


def frame(pose, tote=None, tote_is_front=False, extra=None):
    picture = blank()
    if tote and not tote_is_front:
        add_tote(picture, tote)
    figure(picture, pose)
    if tote and tote_is_front:
        add_tote(picture, tote)
    front_arm(picture, pose)
    if extra:
        extra(picture, ImageDraw.Draw(picture))
    return picture


GROUND = -TOTE_HEIGHT / 2


def idle():
    frames = []
    for i in range(8):
        breath = round(math.sin(i / 8 * math.tau) * 1.2)
        frames.append(frame({
            "hip": (2, -33), "neck": (4, -56 - breath), "back_foot": (-6, 0), "front_foot": (10, 0),
            "back_hand": (-19, -50 + (1 if i in (5, 6) else 0)), "back_bend": 1,
            "front_hand": (20, -47 - breath - (2 if i in (2, 3) else 0)), "front_bend": -1, "thumb": True,
            "scarf": waving(-1, -54 - breath, 17, 24, i / 8 * math.tau), "mood": "blink" if i == 5 else "happy",
        }, (-29, GROUND, 0)))
    return frames


def run():
    frames = []
    for i in range(8):
        turn = i / 8 * math.tau
        bounce = round(abs(math.sin(turn)) * 2)

        def foot(phase):
            return 2 + math.cos(turn + phase) * 15, -max(0, math.sin(turn + phase)) * 9

        def dust(picture, draw, i=i):
            for puff in range(4):
                age = (i + puff * 2) % 8
                size = 3 - age // 3
                x = MIDDLE - 52 - age * 2 - puff
                draw.rectangle((x, FLOOR - 1 - age, x + size, FLOOR - 1 - age + size), "#d9c7a3")
            draw.rectangle((MIDDLE + 22, FLOOR - 72 + i % 4 * 2, MIDDLE + 23, FLOOR - 70 + i % 4 * 2), "#9fd8ff")

        frames.append(frame({
            "hip": (2, -31 - bounce), "neck": (13, -51 - bounce), "back_foot": foot(math.pi), "front_foot": foot(0),
            "back_hand": (-14, -42), "back_bend": 1, "front_hand": (-9, -40), "front_bend": 1,
            "scarf": waving(8, -50 - bounce, 34, -7, -turn * 2), "mood": "effort", "tilt": -8,
        }, (-29, GROUND + 1 - bounce // 2, 14 + (i % 2) * 3), extra=dust))
    return frames


def smear(start, end, radius, center=(4, -42), flat=1.0):
    """The trail of a swing."""
    def paint(_, draw):
        for step in range(26):
            share = step / 25
            angle = math.radians(start + (end - start) * share)
            size = 1 + share * 3
            for band, color in ((0, "#fff6de"), (-6, "#c39bf5"), (-12, "#ff987c")):
                x = MIDDLE + center[0] + (radius + band) * math.cos(angle)
                y = FLOOR + center[1] + (radius + band) * math.sin(angle) * flat
                if step % 3 or band == 0:
                    draw.rectangle((x - size / 2, y - size / 2, x + size / 2, y + size / 2), color)
    return paint


def stars(phase):
    def paint(_, draw):
        for i in range(4):
            angle = phase + i * math.tau / 4
            x, y = MIDDLE + 4 + 15 * math.cos(angle), FLOOR - 78 + 4 * math.sin(angle)
            draw.line((x - 2, y, x + 2, y), "#ffd24a")
            draw.line((x, y - 2, x, y + 2), "#ffd24a")
    return paint


def attack_first():
    """Over her head and down, and then the tote goes on without her."""
    behind = {"back_foot": (-9, 0), "front_foot": (9, 0), "mood": "effort"}
    return [
        frame({**behind, "hip": (-1, -31), "neck": (-5, -52), "back_hand": (-26, -39), "front_hand": (-22, -40), "scarf": waving(-9, -50, 14, 22, 0)}, (-38, GROUND, 8)),
        frame({**behind, "hip": (-2, -29), "neck": (-9, -49), "back_hand": (-29, -50), "front_hand": (-26, -51), "scarf": waving(-12, -47, 14, 20, 1)}, (-44, -52, 48)),
        frame({**behind, "hip": (0, -31), "neck": (-4, -54), "back_hand": (-12, -76), "front_hand": (-9, -76), "scarf": waving(-8, -52, 16, 20, 2)}, (-17, -91, 100), extra=smear(190, 245, 56)),
        frame({**behind, "hip": (3, -32), "neck": (7, -55), "back_hand": (24, -71), "front_hand": (26, -70), "scarf": waving(2, -53, 24, 6, 3)}, (47, -84, 215), extra=smear(215, 320, 56)),
        frame({**behind, "hip": (6, -30), "neck": (15, -48), "back_foot": (-12, -3), "front_foot": (17, 0), "back_hand": (37, -45), "front_hand": (38, -43), "mood": "happy", "scarf": waving(9, -48, 32, -8, 4)}, (62, -41, 262), True, smear(255, 352, 56)),
        frame({"hip": (12, -31), "neck": (22, -46), "back_foot": (-6, -12), "front_foot": (18, 0), "back_hand": (40, -32), "front_hand": (41, -30), "mood": "hurt", "tilt": -14, "scarf": waving(16, -47, 32, -12, 5)}, (58, -27, 300), True),
        frame({"hip": (13, -36), "neck": (28, -44), "back_foot": (-10, -20), "front_foot": (17, 0), "back_hand": (43, -33), "front_hand": (45, -30), "mood": "hurt", "tilt": -24, "scarf": waving(20, -44, 26, 12, 6)}, (55, GROUND, 350), True),
        frame({"hip": (7, -32), "neck": (14, -52), "back_foot": (-4, 0), "front_foot": (16, 0), "back_hand": (33, -44), "front_hand": (34, -42), "mood": "effort", "scarf": waving(9, -50, 18, 20, 7)}, (47, GROUND, -4), True),
    ]


def attack_finisher():
    """A full turn that hits on the way, and one more that nobody ordered."""
    def spin(angle, mood, facing, tilt=0, arc=None):
        reach = 46
        x, depth = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        hand = (3 + x * 22, -46 + depth * 3)
        return frame({
            "hip": (2, -31), "neck": (4 - x * 4, -54), "back_foot": (-8 * facing + 2, 0), "front_foot": (9 * facing + 2, 0), "facing": facing,
            "back_hand": hand, "front_hand": (hand[0], hand[1] + 2), "mood": mood, "tilt": tilt,
            "scarf": [(3 - x * 28 * i / 5, -52 - i + math.sin(angle + i) * 2) for i in range(6)],
        }, (4 + x * (reach + 12), -42 + depth * 8, (-82 if x >= 0 else 82) * min(abs(x) + 0.2, 1)), depth >= -0.1, arc)

    return [
        frame({"hip": (-1, -30), "neck": (-6, -51), "back_foot": (-10, 0), "front_foot": (9, 0), "back_hand": (-28, -39), "front_hand": (-25, -40), "mood": "effort", "scarf": waving(-10, -50, 14, 22, 0)}, (-41, GROUND, 10)),
        spin(180, "effort", 1, arc=smear(120, 180, 56, flat=0.25)),
        spin(120, "effort", 1, arc=smear(180, 100, 56, flat=0.25)),
        spin(60, "happy", 1, arc=smear(180, 45, 56, flat=0.25)),
        spin(0, "happy", 1, arc=smear(170, 0, 58, flat=0.3)),
        spin(-90, "effort", -1, arc=smear(20, -90, 54, flat=0.25)),
        spin(180, "hurt", -1, arc=smear(280, 180, 56, flat=0.25)),
        spin(70, "hurt", 1, 10, smear(180, 60, 56, flat=0.25)),
        frame({"hip": (2, -30), "neck": (8, -51), "back_foot": (-9, 0), "front_foot": (13, 0), "back_hand": (-13, -45), "front_hand": (24, -56), "mood": "hurt", "tilt": -12, "scarf": waving(3, -49, 15, 24, 1)}, (-31, GROUND, 6), extra=stars(0.3)),
        frame({"hip": (2, -30), "neck": (-3, -51), "back_foot": (-9, 0), "front_foot": (13, 0), "back_hand": (-19, -47), "front_hand": (16, -60), "mood": "hurt", "tilt": 14, "scarf": waving(-6, -49, 15, 24, 2)}, (-31, GROUND, -3), extra=stars(1.1)),
    ]


def goods(spread, height):
    """Loose products on their way out of the tote."""
    def paint(_, draw):
        def box(x, y, color, light):
            x, y = MIDDLE + x, FLOOR + y
            draw.rectangle((x, y, x + 7, y + 6), color)
            draw.rectangle((x, y, x + 7, y + 1), light)
        box(-26 - spread, -58 - height, "#57b7c9", "#a5e6ee")
        box(-10 - spread // 2, -78 - height, CORAL, CORAL_LIGHT)
        x, y = MIDDLE - 40 - spread, FLOOR - 70 - height // 2
        draw.ellipse((x, y, x + 9, y + 8), "#ffd24a")
        draw.rectangle((x - 2, y + 4, x, y + 5), "#ff8a3c")
        x, y = MIDDLE + 14 + spread, FLOOR - 74 - height
        draw.line((x, y, x + 10, y + 7), "#eab06c", 4)
        x, y = MIDDLE + 24 + spread // 2, FLOOR - 50 - height // 2
        draw.rectangle((x, y, x + 6, y + 7), "#f7f3e6")
        draw.arc((x + 4, y + 1, x + 10, y + 6), 270, 90, "#f7f3e6")
    return paint


def take_hit():
    return [
        frame({"hip": (-2, -31), "neck": (-9, -53), "back_foot": (-10, 0), "front_foot": (10, -2), "back_hand": (-24, -52), "front_hand": (13, -58), "mood": "hurt", "tilt": 14, "scarf": waving(-10, -52, -22, -10, 0)}, (-32, GROUND - 8, 10), extra=goods(2, 0)),
        frame({"hip": (-5, -30), "neck": (-16, -50), "back_foot": (-13, 0), "front_foot": (9, -7), "back_hand": (-27, -54), "front_hand": (8, -62), "mood": "hurt", "tilt": 24, "scarf": waving(-16, -49, -26, -14, 1)}, (-35, GROUND - 13, 20, {"goods": False}), extra=goods(10, 9)),
        frame({"hip": (-4, -30), "neck": (-11, -51), "back_foot": (-12, 0), "front_foot": (9, -3), "back_hand": (-25, -52), "front_hand": (11, -55), "mood": "hurt", "tilt": 14, "scarf": waving(-12, -50, -18, 6, 2)}, (-33, GROUND - 5, 10, {"goods": False}), extra=goods(17, 2)),
        frame({"hip": (0, -32), "neck": (-2, -55), "back_foot": (-8, 0), "front_foot": (10, 0), "back_hand": (-20, -50), "front_hand": (16, -47), "mood": "effort", "scarf": waving(-6, -53, 15, 20, 3)}, (-30, GROUND, 2, {"goods": False})),
    ]


def guard():
    """Behind the tote. Two eyes come up to see whether the return is over."""
    frames = []
    for i in range(6):
        shake = (0, 1, 0, -1, 0, 0)[i]
        peek = (0, 0, 3, 6, 6, 3)[i]
        frames.append(frame({
            "hip": (-10, -20), "neck": (-1, -44 - peek), "back_foot": (-19, 0), "front_foot": (-3, 0), "back_hand": (3, -38), "front_hand": None,
            "mood": "blink" if i in (0, 1) else "effort", "scarf": waving(-7, -42 - peek, 18, 22, i),
        }, (18 + shake, GROUND, shake * 2), True, lambda _, draw: draw.rectangle((MIDDLE - 6, FLOOR - 32, MIDDLE - 1, FLOOR - 27), SKIN)))
    return frames


def rest():
    """In the tote, legs over the edge, with a cup of coffee."""
    frames = []
    for i in range(8):
        picture = blank()
        draw = ImageDraw.Draw(picture)
        breath = round(math.sin(i / 8 * math.tau))
        receipt(draw, [(MIDDLE - 10, FLOOR - 50 - breath), (MIDDLE - 24, FLOOR - 46), (MIDDLE - 30, FLOOR - 34), (MIDDLE - 31, FLOOR - 14 + breath)])
        limb(draw, (MIDDLE - 9, FLOOR - 46), (MIDDLE - 21, FLOOR - 58 - breath), ARM, 1, 6, SLEEVE_BACK)
        draw.polygon([(MIDDLE - 12, FLOOR - 53 - breath), (MIDDLE + 4, FLOOR - 53 - breath), (MIDDLE + 8, FLOOR - 34), (MIDDLE - 14, FLOOR - 34)], CORAL)
        draw.polygon([(MIDDLE - 12, FLOOR - 53 - breath), (MIDDLE - 7, FLOOR - 53 - breath), (MIDDLE - 6, FLOOR - 34), (MIDDLE - 14, FLOOR - 34)], CORAL_DARK)
        paste_middle(picture, turned(head_picture("blink"), 12), MIDDLE - 5, FLOOR - 63 - breath)
        draw.line((MIDDLE - 11, FLOOR - 53 - breath, MIDDLE + 3, FLOOR - 51 - breath), PAPER, 4)
        add_tote(picture, (0, GROUND, 0, {"goods": False, "handles": False}))
        for x, swing in ((9, i), (17, i + 3)):
            foot_x = MIDDLE + x + 9 + math.sin(swing / 8 * math.tau) * 2
            draw.line((MIDDLE + x - 4, FLOOR - 42, MIDDLE + x + 6, FLOOR - 42), PLUM_LIGHT if x > 10 else PLUM, 7)
            draw.line((MIDDLE + x + 5, FLOOR - 42, foot_x, FLOOR - 25), PLUM if x > 10 else PLUM_DARK, 6)
            shoe(draw, foot_x, FLOOR - 20)
        hand = limb(draw, (MIDDLE + 2, FLOOR - 48 - breath), (MIDDLE + 20, FLOOR - 55 - breath), ARM, 1, 6, SLEEVE)
        draw.rectangle((hand[0], hand[1] - 5, hand[0] + 6, hand[1] + 3), "#ffffff")
        draw.rectangle((hand[0], hand[1] - 2, hand[0] + 6, hand[1]), VIOLET)
        for puff in range(2):
            rise = (i + puff * 4) % 8
            draw.rectangle((hand[0] + 2 + puff * 2, hand[1] - 8 - rise, hand[0] + 3 + puff * 2, hand[1] - 7 - rise), "#e8e2f2")
        frames.append(picture)
    return frames


def upside_down(sink, kick):
    """Only her legs stick out. `sink` is how far they are inside."""
    def paint(picture):
        draw = ImageDraw.Draw(picture)
        top = FLOOR - 41 + sink
        # The tote covers the rest of her, so nothing may show below it.
        low = min(top + 14, FLOOR - 8)
        draw.polygon([(MIDDLE + 7, top - 12), (MIDDLE + 24, top - 12), (MIDDLE + 26, low), (MIDDLE + 5, low)], CORAL)
        draw.polygon([(MIDDLE + 7, top - 12), (MIDDLE + 13, top - 12), (MIDDLE + 13, low), (MIDDLE + 5, low)], CORAL_DARK)
        for x, side, colors in ((11, -1, TROUSERS_BACK), (19, 1, TROUSERS)):
            foot = (MIDDLE + x + side * 7 + kick * 7 * side, top - 41 + abs(kick) * 8)
            end = limb(draw, (MIDDLE + x, top - 10), foot, LEG, side, 8, colors)
            shoe(draw, end[0], end[1] - 3, angle=1)
    return paint


def knocked_out():
    """Head first into her own tote. It closes, and shakes once when the tag lands on it."""
    def packed(paint=None, **tote):
        picture = blank()
        if paint:
            paint(picture)
        add_tote(picture, (14, GROUND, tote.pop("angle", 0), {"goods": False, **tote}))
        return picture

    frames = [
        frame({"hip": (-6, -31), "neck": (-13, -52), "back_foot": (-13, 0), "front_foot": (4, -4), "back_hand": (-2, -60), "front_hand": (8, -60), "mood": "hurt", "tilt": 18, "scarf": waving(-14, -50, -20, -12, 0)}, (17, GROUND, 0, {"goods": False}), extra=stars(0.2)),
        frame({"hip": (-7, -33), "neck": (4, -56), "back_foot": (-12, 0), "front_foot": (-1, 0), "back_hand": (14, -66), "front_hand": (20, -62), "mood": "hurt", "tilt": -18, "scarf": waving(-1, -54, 22, -4, 1)}, (17, GROUND, 0, {"goods": False}), extra=stars(0.9)),
        frame({"hip": (-3, -47), "neck": (16, -48), "back_foot": (-22, -28), "front_foot": (-14, -20), "back_hand": (24, -34), "front_hand": (28, -36), "mood": "hurt", "tilt": -80, "scarf": waving(11, -50, 24, -14, 2)}, (17, GROUND, 0, {"goods": False}), True),
        packed(upside_down(0, 0.4)), packed(upside_down(4, -0.5), angle=3), packed(upside_down(8, 0.6), angle=-3),
        packed(upside_down(14, -0.5), angle=3), packed(upside_down(24, 0.3), angle=-2), packed(upside_down(38, 0)),
        packed(bulge=2), packed(zipped=0.15, bulge=2, angle=2), packed(zipped=0.5, bulge=1, angle=-2), packed(zipped=0.85), packed(zipped=1.0, bulge=1),
        packed(zipped=1.0), packed(zipped=1.0), packed(zipped=1.0, bulge=2, angle=2), packed(zipped=1.0),
    ]
    return frames


def flattened():
    picture = blank()
    draw = ImageDraw.Draw(picture)
    x, y = MIDDLE, FLOOR
    draw.ellipse((x + 6, y - 9, x + 54, y), CREAM_DARK)
    draw.ellipse((x + 6, y - 10, x + 53, y - 2), CREAM)
    draw.rectangle((x + 14, y - 7, x + 48, y - 5), VIOLET)
    draw.arc((x + 40, y - 13, x + 62, y - 3), 200, 90, VIOLET, 2)
    draw.ellipse((x - 26, y - 8, x + 16, y), CORAL_DARK)
    draw.ellipse((x - 26, y - 9, x + 15, y - 2), CORAL)
    draw.rectangle((x - 2, y - 6, x + 12, y - 4), "#fff4e6")
    draw.line((x + 14, y - 3, x + 30, y - 1), PLUM, 4)
    shoe(draw, x + 33, y)
    draw.ellipse((x - 54, y - 12, x - 18, y), COLORS["V"])
    draw.ellipse((x - 53, y - 13, x - 20, y - 3), COLORS["v"])
    draw.ellipse((x - 44, y - 12, x - 30, y - 9), COLORS["l"])
    draw.ellipse((x - 42, y - 8, x - 17, y), SKIN)
    for eye in (-35, -25):
        draw.line((x + eye, y - 6, x + eye + 3, y - 3), COLORS["e"])
        draw.line((x + eye + 3, y - 6, x + eye, y - 3), COLORS["e"])
    draw.line((x - 31, y - 1, x - 26, y - 1), COLORS["m"])
    draw.line((x - 18, y - 2, x - 8, y, x + 2, y - 1), PAPER, 3)
    return [picture]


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
    for name, paint in {
        "idle": idle, "attack1": attack_first, "attack2": attack_finisher, "takehit": take_hit, "death": knocked_out,
        "run": run, "guard": guard, "rest": rest, "flat": flattened,
    }.items():
        save_sheet(SHEETS, name, paint())
    for name, frames in {
        "stamp": [stamp()], "rejected": imprint(), "button": runaway_button(1) + runaway_button(-1), "door": checkout_door(1) + checkout_door(-1),
        "carton": carton(), "envelope": envelope(), "tag": [sold_out_tag()],
    }.items():
        save_sheet(PROPS, name, frames)


if __name__ == "__main__":
    main()
