"""Draws the attack of each fighter as small pixel pictures. tools/bake_art.py packs them.

Each fighter has a shot, the thing that it throws, and a mote, the small thing that
flies around it. They look to the right. A shape is drawn large, turned, then made small
without smoothing, so it keeps hard pixels like the fighters.
"""

import math

from PIL import Image, ImageDraw

INK = (27, 23, 38, 255)
DETAIL = 8


class Sketch:
    """A square drawing with the origin in the middle and one unit for each final pixel."""

    def __init__(self, size):
        self.size = size
        self.image = Image.new("RGBA", (size * DETAIL, size * DETAIL))
        self.draw = ImageDraw.Draw(self.image)

    def place(self, x, y):
        return ((x + self.size / 2) * DETAIL, (y + self.size / 2) * DETAIL)

    def disc(self, x, y, radius, color, radius_y=None):
        tall = radius if radius_y is None else radius_y
        self.draw.ellipse([self.place(x - radius, y - tall), self.place(x + radius, y + tall)], fill=color)

    def shape(self, points, color):
        self.draw.polygon([self.place(x, y) for x, y in points], fill=color)

    def box(self, left, top, right, bottom, color):
        self.draw.rectangle([self.place(left, top), self.place(right, bottom)], fill=color)

    def finish(self, turn=0.0):
        turned = self.image.rotate(-turn, Image.NEAREST)
        small = turned.resize((self.size, self.size), Image.NEAREST)
        return outlined(small)


def outlined(picture):
    """Adds an ink line of one pixel around everything that is drawn."""
    result = Image.new("RGBA", (picture.width + 2, picture.height + 2))
    shadow = Image.new("RGBA", picture.size, INK)
    for x, y in ((0, 1), (2, 1), (1, 0), (1, 2)):
        result.paste(shadow, (x, y), picture.getchannel("A"))
    result.alpha_composite(picture, (1, 1))
    return result


def ring(count, radius, turn=0.0):
    return [
        (radius * math.cos(math.tau * i / count + turn), radius * math.sin(math.tau * i / count + turn))
        for i in range(count)
    ]


def spikes(count, outer, inner, turn=0.0):
    tips = ring(count, outer, turn)
    valleys = ring(count, inner, turn + math.pi / count)
    return [point for pair in zip(tips, valleys) for point in pair]


def crescent(sketch, radius, bite, color):
    sketch.disc(0, 0, radius, color)
    sketch.disc(-bite, 0, radius, (0, 0, 0, 0))


def wind_shot(frame):
    sketch = Sketch(26)
    crescent(sketch, 12, 5, "#f7fff4")
    sketch.disc(-3, 0, 12, "#9fe0c4", 11)
    sketch.disc(-6, 0, 12, (0, 0, 0, 0), 12)
    sketch.box(-9 + frame, -4, -3 + frame, -3.2, "#f7fff4")
    sketch.box(-8 - frame, 3, -2 - frame, 3.8, "#9fe0c4")
    return sketch.finish()


def leaf_mote(frame):
    sketch = Sketch(9)
    sketch.shape(spikes(5, 4.4, 2.1, -math.pi / 2), "#d8343c")
    sketch.box(-0.4, 0, 0.5, 4.4, "#ff8f5a")
    return sketch.finish(frame * 45)


def moon_shot(frame):
    sketch = Sketch(28)
    sketch.disc(0, 0, 13, "#8d86c9")
    sketch.disc(1.5, -1, 11.5, "#e9e6ff")
    for x, y, radius in ((4, -5, 2.5), (-3, 3, 3), (6, 4, 1.8), (-4, -6, 1.6)):
        sketch.disc(x, y, radius, "#b7b0e6")
        sketch.disc(x + 0.7, y + 0.7, radius * 0.6, "#a49cd9")
    return sketch.finish(frame * 12)


def crescent_mote(frame):
    sketch = Sketch(9)
    crescent(sketch, 4, 2, "#e9e6ff" if frame % 2 == 0 else "#b7b0e6")
    return sketch.finish(frame * 30)


def shuriken_shot(frame):
    sketch = Sketch(22)
    sketch.shape(spikes(4, 11, 3.4), "#c9d3e6")
    sketch.shape(spikes(4, 11, 1.2, 0.12), "#6d7ea3")
    sketch.disc(0, 0, 2, INK)
    return sketch.finish(frame * 22.5)


def ink_mote(frame):
    sketch = Sketch(9)
    sketch.disc(0, 0, 3.4 - frame * 0.4, "#3d5fc4")
    sketch.disc(-1, -1, 1.2, "#8fb0ff")
    return sketch.finish()


def boulder_shot(frame):
    sketch = Sketch(28)
    sketch.shape([(-12, -3), (-8, -11), (2, -13), (10, -8), (13, 2), (8, 11), (-3, 13), (-11, 8)], "#8a5a3c")
    sketch.shape([(-10, -3), (-7, -9), (2, -11), (8, -7), (3, -2), (-5, 1)], "#c98d5e")
    sketch.shape([(3, -2), (8, -7), (11, 1), (5, 6)], "#a87048")
    sketch.box(-6, 5, 0, 6, "#5c3826")
    return sketch.finish(frame * 90)


def pebble_mote(frame):
    sketch = Sketch(9)
    sketch.shape([(-4, 0), (-1, -3.5), (3.5, -2), (3, 3), (-2, 3.5)], "#a87048")
    sketch.shape([(-3, 0), (-1, -2.5), (2, -1.5)], "#d9a274")
    return sketch.finish(frame * 90)


def arrow(turn):
    sketch = Sketch(32)
    sketch.box(-13, -0.6, 10, 0.6, "#a87048")
    sketch.shape([(15.5, 0), (9, -3.5), (9, 3.5)], "#e8f0e4")
    sketch.shape([(-15, -4), (-11, -4), (-7, 0), (-11, 4), (-15, 4), (-11, 0)], "#4fc27a")
    return sketch.finish(turn)


def arrow_shot(frame):
    return arrow(52 + frame % 2 * 2)


def feather_mote(frame):
    sketch = Sketch(9)
    sketch.shape([(-4, 0), (0, -2.4), (4, -1), (4, 1), (0, 2.4)], "#4fc27a")
    sketch.box(-4, -0.4, 3, 0.4, "#d6ffe2")
    return sketch.finish(frame * 40)


def sun_shot(frame):
    sketch = Sketch(32)
    sketch.shape(spikes(12, 15.5, 11, frame * 0.13), "#e8501f")
    sketch.shape(spikes(12, 13, 9.5, frame * 0.13 + 0.2), "#ff9a2e")
    sketch.disc(0, 0, 9, "#ffd84a")
    sketch.disc(-1.5, -2, 5, "#fff6c2")
    return sketch.finish()


def ember_mote(frame):
    sketch = Sketch(9)
    sketch.shape([(0, -4.4), (3, 1), (1.5, 4), (-1.5, 4), (-3, 1)], "#ff7a2a")
    sketch.disc(0, 1.6, 1.7, "#ffe27a")
    return sketch.finish((-12, 0, 12, 0)[frame])


def rose_shot(frame):
    sketch = Sketch(24)
    sketch.box(-11, -0.6, 1, 0.6, "#3f8f4e")
    sketch.shape([(-8, 0), (-6, -4), (-3, 0)], "#5fbf6c")
    sketch.disc(5, 0, 6.2, "#b3162f")
    sketch.disc(5.5, -1, 4.4, "#e8405a")
    sketch.disc(6, -1.4, 2.4, "#ff8f9e")
    sketch.disc(6.4, -1.4, 1, "#b3162f")
    return sketch.finish(frame * 90)


def petal_mote(frame):
    sketch = Sketch(9)
    sketch.disc(0, 0, 4, "#e8405a", 2.4)
    sketch.disc(1, -0.6, 2, "#ffb0ba", 1)
    return sketch.finish(frame * 45)


def prism_shot(frame):
    sketch = Sketch(20)
    sketch.shape([(-9, 0), (0, -9), (0, 9)], "#38e0ff" if frame % 2 == 0 else "#a8f4ff")
    sketch.shape([(9, 0), (0, -9), (0, 9)], "#ff4fd0" if frame % 2 == 0 else "#ffb0ec")
    sketch.shape(spikes(4, 5, 1.6), "#ffffff")
    return sketch.finish()


def spark_mote(frame):
    sketch = Sketch(9)
    sketch.box(-3, -1, 3, 1, "#38e0ff" if frame < 2 else "#ff4fd0")
    return sketch.finish(frame * 90)


def spear_shot(frame):
    sketch = Sketch(40)
    sketch.box(-18, -0.8, 11, 0.8, "#8a5a3c")
    sketch.shape([(19.5, 0), (13, -4), (9, 0), (13, 4)], "#f2ead2")
    sketch.shape([(18, 0), (13, 0), (10, 0), (13, 3)], "#c4b48c")
    sketch.box(6, -2, 9, 2, "#d8343c")
    tail = 2 + frame % 2 * 2
    sketch.shape([(8, 1), (3, 3 + tail), (1, 1 + tail), (6, 0)], "#d8343c")
    return sketch.finish()


def page_mote(frame):
    sketch = Sketch(11)
    sketch.shape([(-4, -4), (3, -4.6), (4, 4), (-3, 4.6)], "#fbf1da")
    for y in (-2, 0, 2):
        sketch.box(-2.4, y, 2, y + 0.7, "#8b7f8c")
    return sketch.finish(frame * 35)


def royal_sword_shot(frame):
    sketch = Sketch(44)
    sketch.shape([(-3.5, -8), (3.5, -8), (3.5, 14), (0, 21), (-3.5, 14)], "#fff3b8")
    sketch.shape([(0, -8), (3.5, -8), (3.5, 14), (0, 21)], "#e0a51f")
    sketch.box(-9, -11, 9, -8, "#f7c531")
    sketch.box(-1.6, -18, 1.6, -11, "#7a3fa8")
    sketch.disc(0, -19, 2.6, "#f7c531")
    sketch.disc(0, -9.5, 1.4, "#d8343c" if frame % 2 == 0 else "#ff9aa0")
    return sketch.finish()


def gold_mote(frame):
    sketch = Sketch(9)
    sketch.shape(spikes(4, 4.4 - frame * 0.6, 1.2), "#ffe27a")
    return sketch.finish()


def rocket_shot(frame):
    sketch = Sketch(38)
    flame = 14 + (0, 3, 1, 4)[frame]
    sketch.shape([(-8, -4), (-flame, 0), (-8, 4)], "#ff7a2a")
    sketch.shape([(-8, -2.4), (-flame + 4, 0), (-8, 2.4)], "#ffe27a")
    sketch.shape([(-8, -5), (6, -5), (13, -2.4), (17, 0), (13, 2.4), (6, 5), (-8, 5)], "#eef1f6")
    sketch.shape([(-8, 1), (15, 1), (12, 3), (6, 5), (-8, 5)], "#aab4c8")
    sketch.shape([(8, -4.6), (13, -2.4), (17, 0), (13, 2.4), (8, 4.6)], "#d8343c")
    sketch.shape([(-9, -9), (-5, -9), (1, -4), (-8, -4)], "#d8343c")
    sketch.shape([(-9, 9), (-5, 9), (1, 4), (-8, 4)], "#a01f2c")
    sketch.disc(3, -0.6, 2.4, "#4f86e8")
    return sketch.finish()


def smoke_mote(frame):
    sketch = Sketch(11)
    sketch.disc(0, 0, 2.4 + frame * 0.7, "#cfd5e2")
    sketch.disc(-0.8, -0.8, 1.4 + frame * 0.4, "#ffffff")
    return sketch.finish()


def spell_shot(frame):
    sketch = Sketch(26)
    sketch.disc(0, 0, 11.5, "#5a2a9c")
    sketch.disc(-0.5, -1, 9.5, "#8c4fe0")
    sketch.shape(spikes(5, 8, 3.2, frame * 0.31 - math.pi / 2), "#ffe27a")
    sketch.disc(-5, -6, 1.6, "#e2ccff")
    return sketch.finish()


def star_mote(frame):
    sketch = Sketch(9)
    sketch.shape(spikes(5, 4.4, 1.9, frame * 0.4 - math.pi / 2), "#ffe27a" if frame % 2 == 0 else "#d9b0ff")
    return sketch.finish()


def bolt(_frame):
    sketch = Sketch(12)
    sketch.shape([(1.5, -6), (-4, 1), (-0.5, 1), (-2, 6), (4, -1.4), (0.6, -1.4)], "#ffffff")
    return sketch.finish()


# In the order of engine/data/fighters.json.
SHOTS = [
    wind_shot, moon_shot, shuriken_shot, boulder_shot, arrow_shot, sun_shot,
    rose_shot, prism_shot, spear_shot, royal_sword_shot, rocket_shot, spell_shot,
]
MOTES = [
    leaf_mote, crescent_mote, ink_mote, pebble_mote, feather_mote, ember_mote,
    petal_mote, spark_mote, page_mote, gold_mote, smoke_mote, star_mote,
]
EFFECT_FRAMES = 4


def effect_frames():
    """Four frames of each shot, then of each mote, then the energy sign."""
    drawings = [*SHOTS, *MOTES]
    return [draw(frame) for draw in drawings for frame in range(EFFECT_FRAMES)] + [bolt(0)]
