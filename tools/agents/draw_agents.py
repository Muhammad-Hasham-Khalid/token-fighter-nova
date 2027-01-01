# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==12.0.0"]
# ///
"""Draws the sprite sheets of Shelly and Spex into art/, all of it original work.

Run it after a change in this folder, and tools/bake_art.py after it: uv run tools/agents/draw_agents.py
"""

import json
from pathlib import Path

from PIL import Image

import shelly
import spex
from rig import FY, H, MX, W, Art

ART = Path(__file__).resolve().parent.parent.parent / "art"


def save_sheet(folder, name, frames):
    folder.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGBA", (W * len(frames), H))
    for index, frame in enumerate(frames):
        sheet.paste(frame, (index * W, 0))
    sheet.save(folder / f"{name}.png", optimize=True)


def flattened(frame):
    """What a stamp as large as a house leaves of someone who lies on the floor."""
    left, top, right, bottom = frame.getbbox()
    body = frame.crop((left, top, right, bottom)).resize((right - left + 14, max((bottom - top) * 2 // 5, 8)), Image.NEAREST)
    flat = Image.new("RGBA", frame.size)
    flat.paste(body, (MX - body.width // 2, bottom - body.height))
    return [flat]


def cable_flip():
    """Her frames with the turns of cable on top, because she stands in front of whoever she holds."""
    rows = spex.flip_rows()
    return [Image.alpha_composite(spex.draw(pose), spex.wraps(*place, **more)) for pose, (place, more) in rows]


def prop(paint):
    art = Art(spex.SIZE)
    paint(art)
    return [art.im.crop(art.im.getbbox())]


def save_prop(name, paint):
    folder = ART / "effects/spex"
    folder.mkdir(parents=True, exist_ok=True)
    prop(paint)[0].save(folder / f"{name}.png", optimize=True)


def main():
    folder = ART / "fighters/shelly"
    for name, frames in {
        "idle": shelly.idle(), "attack1": shelly.attack(), "attack2": shelly.backflip(), "takehit": shelly.hit(),
        "death": shelly.knockout(), "run": shelly.walk(), "guard": shelly.guard(), "rest": shelly.rest(),
        "flat": flattened(shelly.knockout()[5]), "own-goal": shelly.own_goal(),
    }.items():
        save_sheet(folder, name, frames)
    folder = ART / "fighters/spex"
    for name, frames in {
        "idle": spex.idle(), "attack1": spex.attack(), "attack2": spex.uppercut(), "takehit": spex.hit(),
        "death": spex.knockout(), "run": spex.walk(), "guard": spex.guard(), "rest": spex.look(),
        "low-jab": spex.low_jab(), "cable-strike": spex.cable_strike(), "backflip-kick": spex.backflip_kick(),
        "front-flip-kick": spex.frontflip_kick(), "double-strike": spex.double_strike(), "cable-flip": cable_flip(),
        "fax-throw": [spex.draw(pose) for pose, _ in spex.fax_rows(flies=False)],
    }.items():
        save_sheet(folder, name, frames)
    save_prop("fax", spex.fax(0, -40))
    save_prop("page", spex.sheet(0, -40))
    # Where whoever she holds is in each frame of the cable flip: ahead of her, turned, and below the floor line.
    held = [[round(x * spex.SIZE), turn, round(down * spex.SIZE)] for _, ((x, turn, down), _) in spex.flip_rows()]
    (folder / "held.json").write_text(json.dumps(held) + "\n")
    print(f"Sheets of {W} x {H}, with the feet at {MX}, {FY}")


if __name__ == "__main__":
    main()
