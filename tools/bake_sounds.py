# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.3.5"]
# ///
"""Packs art/sounds/ into web/public/sounds.mp3, art/ambience/ into web/public/ambience.mp3, and the
places of both into web/public/sound-map.js.

Run it after a change in one of them: uv run tools/bake_sounds.py
It needs ffmpeg. The results are committed, so a normal build does not.
"""

import json
import subprocess
from pathlib import Path

import numpy

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "art/sounds"
AMBIENCE = ROOT / "art/ambience"
RATE = 44100
LONGEST_SECONDS = 1.8
FADE_SECONDS = 0.12
GAP_SECONDS = 0.1
SILENCE = 0.01
LOUDEST_PART_SECONDS = 0.1
# Every clip gets the same loudness, so the volumes in fighter-sounds.js mean the same for all.
TARGET_LEVEL = 0.22
PEAK = 0.95
# The arcade finish. Real recordings do not fit pixel art, so every clip is played through the coarse
# steps of an old game console, and a part of the clean clip stays so it is still easy to recognise.
CONSOLE_STEP = 3
CONSOLE_LEVELS = 24
CONSOLE_CURVE = 60
CONSOLE_CUT_HZ = 6500
CONSOLE_SHARE = 0.65
# The street and the crowd are far away, so they lose their high tones.
STREET_CUT_HZ = 5000
CROWD_CUT_HZ = 3000
RAIN_CUT_HZ = 7000
AMBIENCE_LEVEL = 0.12
# The end of a loop fades into its start for this long.
SEAM_SECONDS = 1.0
# Each loop goes on for a moment at both ends, because an mp3 can shift sounds a little.
MARGIN_SECONDS = 0.2
TRAFFIC_START_SECONDS = 20
# Someone walks past: when, how loud, and how fast.
WALKS = [(2.0, 0.5, 0.56), (11.5, 0.35, 0.5), (18.0, 0.45, 0.62)]
STEPS_PER_WALK = 7


def decode(path, *filters):
    command = ["ffmpeg", "-v", "error", "-i", path, *filters, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"]
    return numpy.frombuffer(subprocess.run(command, check=True, capture_output=True).stdout, numpy.float32).copy()


def arcade_finish(clean, soft):
    """Holds each third sample and rounds it. The curve gives quiet parts finer steps than loud ones."""
    peak = numpy.abs(soft).max()
    held = numpy.repeat(soft[::CONSOLE_STEP], CONSOLE_STEP)[: len(clean)] / peak
    curved = numpy.sign(held) * numpy.log1p(CONSOLE_CURVE * numpy.abs(held)) / numpy.log1p(CONSOLE_CURVE)
    stepped = numpy.round(curved * CONSOLE_LEVELS) / CONSOLE_LEVELS
    console = numpy.sign(stepped) * numpy.expm1(numpy.abs(stepped) * numpy.log1p(CONSOLE_CURVE)) / CONSOLE_CURVE
    return CONSOLE_SHARE * console * peak + (1 - CONSOLE_SHARE) * clean


def read_clip(path):
    clip = arcade_finish(decode(path), decode(path, "-af", f"lowpass=f={CONSOLE_CUT_HZ}"))
    start = int(numpy.argmax(numpy.abs(clip) > SILENCE * numpy.abs(clip).max()))
    clip = clip[start : start + int(LONGEST_SECONDS * RATE)]
    fade = min(int(FADE_SECONDS * RATE), len(clip))
    clip[-fade:] *= numpy.linspace(1, 0, fade)
    return level(clip)


def level(clip):
    size = min(int(LOUDEST_PART_SECONDS * RATE), len(clip))
    power = numpy.convolve(clip**2, numpy.ones(size) / size, "valid").max()
    louder = clip * (TARGET_LEVEL / numpy.sqrt(power))
    # A soft limit keeps sharp peaks below full level.
    return PEAK * numpy.tanh(louder / PEAK)


def looped(clip, length):
    """The first `length` samples, with what comes after them faded into the start."""
    seam = min(int(SEAM_SECONDS * RATE), len(clip) - length)
    loop = clip[:length].copy()
    fade = numpy.linspace(0, 1, seam)
    loop[:seam] = loop[:seam] * numpy.sqrt(fade) + clip[length : length + seam] * numpy.sqrt(1 - fade)
    return loop


def ambient(name, cut):
    return decode(AMBIENCE / f"{name}.ogg", "-af", f"highpass=f=60,lowpass=f={cut}")


def same_level(clip):
    return clip * (AMBIENCE_LEVEL / numpy.sqrt((clip**2).mean()))


def street():
    """Traffic, wind and a few people who walk past. The wind is a loop already, so it sets the length."""
    wind = ambient("wind", STREET_CUT_HZ)
    length = len(wind) * 4
    traffic = ambient("traffic", STREET_CUT_HZ)[TRAFFIC_START_SECONDS * RATE :]
    sound = same_level(looped(traffic, length)) + 0.4 * same_level(numpy.tile(wind, 4))
    steps = [read_clip(SOURCES / f"sfx100v2_footstep_0{number}.ogg") for number in (1, 2)]
    for start, loudness, pace in WALKS:
        for index in range(STEPS_PER_WALK):
            step = steps[index % 2]
            near = numpy.sin(numpy.pi * (index + 1) / (STEPS_PER_WALK + 1))
            place = int((start + index * pace) * RATE)
            sound[place : place + len(step)] += step * loudness * near
    return sound


def ambience_loops():
    seam = int(SEAM_SECONDS * RATE)
    crowd = ambient("crowd", CROWD_CUT_HZ)
    rain = ambient("rain", RAIN_CUT_HZ)
    return {
        "street": street(),
        "crowd": same_level(looped(crowd, len(crowd) - seam)),
        "rain": same_level(looped(rain, len(rain) - seam)),
    }


def write_mp3(sound, target, rate):
    command = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-"]
    data = numpy.concatenate(sound).astype(numpy.float32).tobytes()
    subprocess.run([*command, "-map_metadata", "-1", "-b:a", rate, target], input=data, check=True)
    print(f"{target.name}: {target.stat().st_size} bytes")


def bake_ambience():
    margin = int(MARGIN_SECONDS * RATE)
    parts, places, position = [], {}, 0
    for name, loop in ambience_loops().items():
        parts += [loop[-margin:], loop, loop[:margin]]
        places[name] = [round((position + margin) / RATE, 4), round(len(loop) / RATE, 4)]
        position += len(loop) + 2 * margin
    write_mp3([PEAK * numpy.tanh(part / PEAK) for part in parts], ROOT / "web/public/ambience.mp3", "56k")
    return places


def bake_clips():
    gap = numpy.zeros(int(GAP_SECONDS * RATE), numpy.float32)
    parts, places, position = [gap], {}, len(gap)
    for path in sorted(SOURCES.glob("*.ogg")):
        clip = read_clip(path)
        places[path.stem] = [round(position / RATE, 4), round(len(clip) / RATE, 4)]
        parts += [clip, gap]
        position += len(clip) + len(gap)
    write_mp3(parts, ROOT / "web/public/sounds.mp3", "80k")
    return places


def table(name, note, places):
    rows = "".join(f"  {json.dumps(clip)}: {json.dumps(place)},\n" for clip, place in places.items())
    return f"/** {note}, in seconds. */\nexport const {name} = Object.freeze({{\n{rows}}});\n"


def main():
    (ROOT / "web/public/sound-map.js").write_text(
        "// Generated by tools/bake_sounds.py. Change art/sounds/, art/ambience/ or the tool instead.\n"
        + table("CLIPS", "Start and length of each clip in sounds.mp3", bake_clips())
        + table("LOOPS", "Start and length of each loop in ambience.mp3", bake_ambience())
    )


if __name__ == "__main__":
    main()
