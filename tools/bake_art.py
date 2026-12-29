# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.0.0"]
# ///
"""Packs art/ into web/public/atlas.png and its map, web/generated/atlas.blood.

Run it after a change in art/: uv run tools/bake_art.py
Both results are committed, so a normal build does not need Python.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from draw_effects import EFFECT_FRAMES, effect_frames

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "art"
ATLAS_WIDTH = 1024
GAP = 1

# In the order of engine/data/fighters.json: folder, scale on the screen, frame count of idle.
FIGHTERS = [
    ("martial-hero", 3, 8),
    ("evil-wizard-3", 3, 10),
    ("martial-hero-2", 3, 4),
    ("martial-hero-3", 4, 10),
    ("huntress-2", 4, 10),
    ("evil-wizard", 3, 8),
    ("fantasy-warrior", 3, 10),
    ("hero-knight-2", 4, 11),
    ("huntress", 4, 8),
    ("medieval-king-pack", 2, 6),
    ("hero-knight", 3, 11),
    ("wizard-pack", 2, 6),
]
# The order of the Action enum in web/sprite.blood. The first file that exists is used.
ACTIONS = [
    ["idle"],
    ["attack1", "attack"],
    ["attack2", "attack1", "attack"],
    ["takehit", "gethit", "hit"],
    ["death"],
]
# The order of the Font enum in web/font.blood.
FONTS = [
    ("BarlowSemiCondensed-SemiBold.ttf", 17),
    ("BarlowSemiCondensed-SemiBold.ttf", 21),
    ("Bangers-Regular.ttf", 26),
    ("Bangers-Regular.ttf", 44),
    ("Bangers-Regular.ttf", 72),
    ("Bangers-Regular.ttf", 112),
    ("BarlowSemiCondensed-SemiBold.ttf", 13),
]
FIRST_CHARACTER, LAST_CHARACTER = 32, 126
STAGE_CROP = (96, 0, 576, 272)
STAGE_LIGHT = 0.72


class Packer:
    """Collects pictures, then places them on shelves, tallest first."""

    def __init__(self):
        self.pictures = []

    def add(self, picture):
        self.pictures.append(picture)
        return len(self.pictures) - 1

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


def bake_fighter(packer, folder, idle_count, frames_out, actions_out):
    base = ART / "fighters" / folder
    idle = Image.open(base / "idle.png")
    frame_width = idle.width // idle_count
    anchor_x, anchor_y = feet(cut_frames(base / "idle.png", frame_width))
    for names in ACTIONS:
        path = next(base / f"{name}.png" for name in names if (base / f"{name}.png").exists())
        start = len(frames_out)
        for frame in cut_frames(path, frame_width):
            box = frame.getbbox()
            if box is None:
                continue
            picture = packer.add(frame.crop(box))
            frames_out.append((picture, box[0] - anchor_x, box[1] - anchor_y))
        actions_out.append((start, len(frames_out) - start))
    return idle.crop((0, 0, frame_width, idle.height)).getbbox()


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
    return sum(font.getmetrics())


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


def table(name, kind, rows):
    width = len(rows[0])
    body = "".join(f"    [{', '.join(map(str, row))}],\n" for row in rows)
    return f"pub const {name}: [[{kind}; {width}]; {len(rows)}] = [\n{body}]\n\n"


def main():
    packer = Packer()
    frames, actions, glyphs = [], [], []
    stage = bake_stage(packer)
    for folder, _, idle_count in FIGHTERS:
        bake_fighter(packer, folder, idle_count, frames, actions)
    heights = [bake_font(packer, name, size, glyphs) for name, size in FONTS]
    effects = [packer.add(picture) for picture in effect_frames()]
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
        f"pub const FIGHTER_SCALES: [i64; {len(FIGHTERS)}] = [{', '.join(str(s) for _, s, _ in FIGHTERS)}]\n\n"
        "/// The line height of each font.\n"
        f"pub const FONT_HEIGHTS: [i64; {len(FONTS)}] = [{', '.join(map(str, heights))}]\n\n"
        "/// First frame and frame count, for each action of each fighter.\n"
        + table("ACTIONS", "u64", actions)
        + "/// Atlas x, y, width, height, then the offset from the feet.\n"
        + table("FRAMES", "i64", frame_rows)
        + "/// Frames of each effect picture. Shots come first, then motes, in the order of the fighters.\n"
        + f"pub const EFFECT_FRAMES: u64 = {EFFECT_FRAMES}\n\n"
        + "/// Atlas x, y, width, height. The last one is the energy sign.\n"
        + table("EFFECTS", "i64", [region(picture) for picture in effects])
        + "/// Atlas x, y, width, height, then the offset from the pen and the advance.\n"
        + table("GLYPHS", "i64", glyph_rows).rstrip()
        + "\n"
    )
    (ROOT / "web/generated/atlas.blood").write_text(source)
    atlas.save(ROOT / "web/public/atlas.png", optimize=True)
    print(f"{len(frames)} frames, {len(glyphs)} glyphs, atlas {atlas.width} x {atlas.height}")


if __name__ == "__main__":
    main()
