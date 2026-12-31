# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.0.0"]
# ///
"""Packs art/ into web/public/atlas.png and its map, web/generated/atlas.blood.

Run it after a change in art/: uv run tools/bake_art.py
Both results are committed, so a normal build does not need Python.
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "art"
ATLAS_WIDTH = 1024
GAP = 1
# The energy sign, one character for each pixel.
BOLT = """
.....##
....##.
...##..
..####.
.#####.
...##..
..##...
.##....
##.....
"""

# In the order of engine/data/fighters.json: folder, scale on the screen, frame count of idle, then
# the first move and the finisher, each with the frame in which it hits.
FIGHTERS = [
    ("martial-hero", 3, 8, ("attack1", 4), ("attack2", 4)),
    ("evil-wizard-3", 3, 10, ("attack", 8), ("attack", 8)),
    ("martial-hero-2", 3, 4, ("attack1", 2), ("attack2", 2)),
    ("martial-hero-3", 4, 10, ("attack1", 4), ("attack2", 3)),
    ("huntress-2", 4, 10, ("attack", 4), ("attack", 4)),
    ("evil-wizard", 3, 8, ("attack", 4), ("attack", 4)),
    ("fantasy-warrior", 3, 10, ("attack1", 4), ("attack3", 4)),
    ("hero-knight-2", 4, 11, ("attack", 4), ("attack", 4)),
    ("huntress", 4, 8, ("attack1", 3), ("attack2", 3)),
    ("medieval-king-pack", 2, 6, ("attack1", 3), ("attack2", 3)),
    ("hero-knight", 3, 11, ("attack1", 3), ("attack2", 3)),
    ("wizard-pack", 2, 6, ("attack1", 4), ("attack2", 5)),
    ("shelly-cartwrong", 2, 8, ("attack1", 3), ("attack2", 6)),
    ("spex", 2, 8, ("attack1", 3), ("attack2", 3)),
]
# The fighters that tools/agents draws. A tote or a cable can touch the floor too, so the point between
# their feet cannot be measured. It comes from tools/agents/rig.py.
KNOWN_FEET = {"shelly-cartwrong": (96, 156), "spex": (96, 156)}
# How far from its target the art of an agent stands, in sprite pixels.
STANDS = {
    ("shelly-cartwrong", "attack1"): 62, ("shelly-cartwrong", "attack2"): 72,
    ("spex", "attack1"): 57, ("spex", "attack2"): 47, ("spex", "low-jab"): 60, ("spex", "cable-strike"): 77,
    ("spex", "backflip-kick"): 61, ("spex", "front-flip-kick"): 70, ("spex", "double-strike"): 74, ("spex", "cable-flip"): 78,
}
# Frames that stay for longer than one step: how many steps each frame of a sheet gets.
STEPS = {
    ("shelly-cartwrong", "death"): (1, 2, 2, 2, 1, 1, 1, 2, 1, 2, 1, 1), ("spex", "death"): (1, 1, 2, 2, 2, 1, 1, 2, 2, 2),
    ("spex", "rest"): (3, 2, 3, 3, 3, 3, 3, 3),
}
# The names of the other actions in the packs. The first file that exists is used.
HURT = ["takehit", "gethit", "hit"]
RUN = ["run", "move"]
# Actions that only some packs have. The others stand still instead.
EXTRAS = ["guard", "rest", "flat"]
# More attacks, each with the frame in which it hits. Nobody has all of them.
MORE_ATTACKS = [
    ("own-goal", 4), ("low-jab", 2), ("cable-strike", 4), ("backflip-kick", 3), ("front-flip-kick", 5),
    ("double-strike", 6), ("cable-flip", 8), ("fax-throw", 7),
]
# The props of the builder and of Spex, and how many frames each one has. The names become constants. The second half
# of the button and the door is for a builder who looks to the left.
PROPS = [
    ("builder/stamp", 1), ("builder/rejected", 1), ("builder/button", 10), ("builder/door", 10), ("builder/carton", 1),
    ("builder/envelope", 2), ("spex/fax", 1), ("spex/page", 1),
]
# The order of the Font enum in web/font.blood.
FONTS = [
    ("BarlowSemiCondensed-SemiBold.ttf", 17),
    ("BarlowSemiCondensed-SemiBold.ttf", 21),
    ("Bangers-Regular.ttf", 26),
    ("Bangers-Regular.ttf", 44),
    ("Bangers-Regular.ttf", 72),
    ("Bangers-Regular.ttf", 112),
    ("BarlowSemiCondensed-SemiBold.ttf", 15),
]
FIRST_CHARACTER, LAST_CHARACTER = 32, 126
STAGE_CROP = (96, 0, 576, 272)
STAGE_LIGHT = 0.72


class Packer:
    """Collects pictures, then places them on shelves, tallest first."""

    def __init__(self):
        self.pictures = []
        self.places = {}

    def add(self, picture):
        """Two pictures that look the same share one place."""
        key = (picture.size, picture.tobytes())
        if key not in self.places:
            self.places[key] = len(self.pictures)
            self.pictures.append(picture)
        return self.places[key]

    def pack(self):
        places = {}
        x = y = shelf = 0
        order = sorted(range(len(self.pictures)), key=lambda i: -self.pictures[i].height)
        for index in order:
            picture = self.pictures[index]
            if x + picture.width > ATLAS_WIDTH:
                x, y, shelf = 0, y + shelf + GAP, 0
            places[index] = (x, y)
            x += picture.width + GAP
            shelf = max(shelf, picture.height)
        atlas = Image.new("RGBA", (ATLAS_WIDTH, y + shelf))
        for index, place in places.items():
            atlas.paste(self.pictures[index], place)
        return atlas, places


def cut_frames(path, frame_width):
    sheet = Image.open(path).convert("RGBA")
    return [
        sheet.crop((x, 0, x + frame_width, sheet.height))
        for x in range(0, sheet.width - frame_width + 1, frame_width)
    ]


def feet(frames):
    """The point between the feet in the first idle frame, which stays still in all actions."""
    left, _, right, bottom = frames[0].getbbox()
    lowest = frames[0].crop((left, bottom - 6, right, bottom)).getbbox()
    return left + (lowest[0] + lowest[2]) // 2, bottom


def first_file(base, names):
    return next(base / f"{name}.png" for name in names if (base / f"{name}.png").exists())


def bake_fighter(packer, fighter, frames_out, actions_out, strikes_out):
    """Adds the frames of each action. An attack also gets its strike: the frame that hits, how far it
    reaches on the screen, and how far from the target it has to stand, or 0 when the reach decides."""
    folder, scale, idle_count, first, finisher = fighter
    base = ART / "fighters" / folder
    idle = Image.open(base / "idle.png")
    frame_width = idle.width // idle_count
    anchor_x, anchor_y = KNOWN_FEET.get(folder) or feet(cut_frames(base / "idle.png", frame_width))
    # The order of the Action enum in web/sprite.blood.
    actions = [["idle"], [first[0]], [finisher[0]], HURT, ["death"], RUN, *([name] for name in EXTRAS), *([name] for name, _ in MORE_ATTACKS)]
    hits = {1: first[1], 2: finisher[1], **{9 + place: hit for place, (_, hit) in enumerate(MORE_ATTACKS)}}
    optional = {*EXTRAS, *(name for name, _ in MORE_ATTACKS)}
    standing = len(actions_out)
    for index, names in enumerate(actions):
        if names[0] in optional and not (base / f"{names[0]}.png").exists():
            actions_out.append(actions_out[standing])
            strikes_out.append((0, 0, 0))
            continue
        start = len(frames_out)
        reach = 0
        steps = STEPS.get((folder, names[0]))
        for number, frame in enumerate(cut_frames(first_file(base, names), frame_width)):
            box = frame.getbbox()
            if box is None:
                continue
            if number == hits.get(index):
                reach = (box[2] - anchor_x) * scale
            row = (packer.add(frame.crop(box)), box[0] - anchor_x, box[1] - anchor_y)
            frames_out.extend([row] * (steps[number] if steps else 1))
        actions_out.append((start, len(frames_out) - start))
        strikes_out.append((hits.get(index, 0), reach, STANDS.get((folder, names[0]), 0) * scale))


def bake_bolt(packer):
    rows = BOLT.split()
    picture = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, mark in enumerate(row):
            if mark == "#":
                picture.putpixel((x, y), (255, 255, 255, 255))
    return packer.add(picture)


def bake_font(packer, name, size, glyphs_out):
    font = ImageFont.truetype(ART / "fonts" / name, size)
    for code in range(FIRST_CHARACTER, LAST_CHARACTER + 1):
        character = chr(code)
        left, top, right, bottom = font.getbbox(character)
        advance = round(font.getlength(character))
        if right <= left or bottom <= top:
            glyphs_out.append((None, 0, 0, advance))
            continue
        mask = Image.new("L", (right - left, bottom - top))
        ImageDraw.Draw(mask).text((-left, -top), character, font=font, fill=255)
        glyph = Image.new("RGBA", mask.size, (255, 255, 255, 0))
        glyph.putalpha(mask)
        glyphs_out.append((packer.add(glyph), left, top, advance))
    return sum(font.getmetrics()), font.getmetrics()[0]


def bake_stage(packer):
    front = Image.open(ART / "stage/foreground-empty.png").convert("RGBA")
    scene = Image.new("RGBA", front.size)
    for name in ("back.png", "middle.png"):
        layer = Image.open(ART / "stage" / name).convert("RGBA")
        for x in range(0, front.width, layer.width):
            scene.alpha_composite(layer, (x, 0))
    scene.alpha_composite(front)
    scene = scene.crop(STAGE_CROP).convert("RGB").point(lambda value: int(value * STAGE_LIGHT))
    return packer.add(scene.convert("RGBA"))


def bake_props(packer):
    """The frames of a prop keep their full size, so they all have the same place on the screen."""
    baked = []
    for name, count in PROPS:
        path = ART / "effects" / f"{name}.png"
        width = Image.open(path).width // count
        baked.append((Path(name).name, [packer.add(frame) for frame in cut_frames(path, width)]))
    return baked


def table(name, kind, rows):
    width = len(rows[0])
    body = "".join(f"    [{', '.join(map(str, row))}],\n" for row in rows)
    return f"pub const {name}: [[{kind}; {width}]; {len(rows)}] = [\n{body}]\n\n"


def main():
    packer = Packer()
    frames, actions, strikes, glyphs = [], [], [], []
    stage = bake_stage(packer)
    for fighter in FIGHTERS:
        bake_fighter(packer, fighter, frames, actions, strikes)
    held = json.loads((ART / "fighters/spex/held.json").read_text())
    measures = [bake_font(packer, name, size, glyphs) for name, size in FONTS]
    bolt = bake_bolt(packer)
    arrow = Image.open(ART / "effects/arrow.png").convert("RGBA")
    arrow = packer.add(arrow.crop(arrow.getbbox()))
    props = bake_props(packer)
    atlas, places = packer.pack()

    def region(index):
        picture = packer.pictures[index]
        return (*places[index], picture.width, picture.height)

    frame_rows = [(*region(picture), x, y) for picture, x, y in frames]
    glyph_rows = [
        (*(region(picture) if picture is not None else (0, 0, 0, 0)), x, y, advance)
        for picture, x, y, advance in glyphs
    ]
    source = (
        "// Generated by tools/bake_art.py. Change art/ or the tool instead.\n"
        "namespace web\n\n"
        f"pub const ATLAS_WIDTH: i64 = {atlas.width}\n"
        f"pub const ATLAS_HEIGHT: i64 = {atlas.height}\n\n"
        "/// Where the stage is: x, y, width, height.\n"
        f"pub const STAGE_REGION: [i64; 4] = [{', '.join(map(str, region(stage)))}]\n\n"
        "/// The size of a sprite pixel for each fighter.\n"
        f"pub const FIGHTER_SCALES: [i64; {len(FIGHTERS)}] = [{', '.join(str(fighter[1]) for fighter in FIGHTERS)}]\n\n"
        "/// The size, the line height and the place of the base line of each font.\n"
        f"pub const FONT_SIZES: [i64; {len(FONTS)}] = [{', '.join(str(size) for _, size in FONTS)}]\n"
        f"pub const FONT_HEIGHTS: [i64; {len(FONTS)}] = [{', '.join(str(height) for height, _ in measures)}]\n"
        f"pub const FONT_BASES: [i64; {len(FONTS)}] = [{', '.join(str(base) for _, base in measures)}]\n\n"
        "/// First frame and frame count, for each action of each fighter.\n"
        + table("ACTIONS", "u64", actions)
        + "/// Atlas x, y, width, height, then the offset from the feet.\n"
        + table("FRAMES", "i64", frame_rows)
        + "/// For each action of each fighter the frame that hits, how far it reaches from the feet on the\n"
        + "/// screen, and how far from the target the fighter stands for it, or 0 when the reach decides.\n"
        + table("STRIKES", "i64", strikes)
        + "/// Where the cable of Spex holds the other fighter in each frame: ahead of her, turned by so many\n"
        + "/// degrees, and below its place on the floor.\n"
        + table("HELD", "i64", held)
        + "/// The energy sign and the arrow of the archer: x, y, width, height.\n"
        + f"pub const BOLT: [i64; 4] = [{', '.join(map(str, region(bolt)))}]\n"
        + f"pub const ARROW: [i64; 4] = [{', '.join(map(str, region(arrow)))}]\n\n"
        + "/// The props of the builder and of Spex: x, y, width, height of each frame.\n"
        + "".join(table(name.upper(), "i64", [region(index) for index in frames]) for name, frames in props)
        + "/// Atlas x, y, width, height, then the offset from the pen and the advance.\n"
        + table("GLYPHS", "i64", glyph_rows).rstrip()
        + "\n"
    )
    (ROOT / "web/generated/atlas.blood").write_text(source)
    atlas.save(ROOT / "web/public/atlas.png", optimize=True)
    print(f"{len(frames)} frames, {len(glyphs)} glyphs, atlas {atlas.width} x {atlas.height}")


if __name__ == "__main__":
    main()
