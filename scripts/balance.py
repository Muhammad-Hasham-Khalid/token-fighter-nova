#!/usr/bin/env python3
"""Runs the balance test on all processor cores and prints the result. With --tune it also moves
the health of each fighter in engine/data/fighters.json until the win rates are even.
The builder should win only some of her matches, so she has a range of her own and is never tuned."""
import json, os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROGRAM = ROOT / ".scratch/balance"
DATA = ROOT / "engine/data/fighters.json"
LOWEST, HIGHEST = 0.40, 0.60
# Each kind of action must be worth it this often.
LEAST_USED = 0.10
# The builder wins sometimes.
BUILDER_LOWEST, BUILDER_HIGHEST = 0.15, 0.35
BUILDER_SKILL = "LiveEdit"
TUNE_STEPS = 6
HEALTH_PER_WIN_SHARE = 45
# Question, what the first player must win: at least, at most.
QUESTIONS = {
    "medium-easy": ("Medium against Easy", 0.60, 1),
    "hard-medium": ("Hard against Medium", 0.55, 1),
    "hard-easy": ("Hard against Easy", 0.60, 1),
    "always-largest": ("Always the largest prompt against Hard", 0, 0.45),
    "always-dearest": ("Always the dearest prompt against Hard", 0, 0.45),
    "always-guard": ("Always Guard against Hard", 0, 0.20),
    "writer-hard": ("Hard with typed trick questions against Hard", 0.50, 0.65),
    "reader-guesser": ("Reads each prompt well against a guess", 0.55, 1),
    "reader-misreader": ("Reads each prompt well against badly", 0.60, 1),
}


def contenders(fighters):
    """The fighters who should be even, as (number, fighter)."""
    return [(number, fighter) for number, fighter in enumerate(fighters) if fighter["skill"] != BUILDER_SKILL]


def build():
    subprocess.run(["blood", "run", "tools/generate_data.blood", "--", "stage"], cwd=ROOT, check=True)
    PROGRAM.parent.mkdir(exist_ok=True)
    command = ["blood", "build", "balance", "--release", "-o", str(PROGRAM)]
    subprocess.run(command, cwd=ROOT, check=True, capture_output=True)


def run(name, matches):
    output = subprocess.run([PROGRAM, str(name), str(matches)], check=True, capture_output=True, text=True).stdout
    return [line.split() for line in output.splitlines()]


def play_pairs(pool, numbers, matches):
    """Win share of each row fighter against each column fighter, and the averages of the other numbers."""
    rows = [row for part in pool.map(lambda fighter: run(fighter, matches), numbers) for row in part]
    place = {number: index for index, number in enumerate(numbers)}
    wins = [[0.0] * len(numbers) for _ in numbers]
    for first, second, share, *_ in rows:
        wins[place[int(first)]][place[int(second)]] = float(share)
    return wins, [sum(float(row[column]) for row in rows) / len(rows) for column in range(3, 8)]


def average_shares(wins):
    """Average of both seats, without the match of a fighter against itself."""
    count = len(wins)
    return [
        sum(wins[me][foe] + 1 - wins[foe][me] for foe in range(count) if foe != me) / (2 * (count - 1))
        for me in range(count)
    ]


def tune(pool, matches):
    for step in range(TUNE_STEPS):
        fighters = json.loads(DATA.read_text())
        build()
        rivals = contenders(fighters)
        shares = average_shares(play_pairs(pool, [number for number, _ in rivals], matches)[0])
        print(f"step {step + 1}: lowest {min(shares):.0%}, highest {max(shares):.0%}")
        for (_, fighter), share in zip(rivals, shares):
            fighter["hp"] = round(fighter["hp"] + HEALTH_PER_WIN_SHARE * (0.5 - share))
        DATA.write_text(json.dumps(fighters, indent=2, ensure_ascii=False) + "\n")


def report(pool, matches):
    rivals = contenders(json.loads(DATA.read_text()))
    fighters = [fighter for _, fighter in rivals]
    build()
    wins, (rounds, *kinds, thoughts) = play_pairs(pool, [number for number, _ in rivals], matches)
    shares = average_shares(wins)
    failures = 0
    print(f"{'Fighter':18}{'Health':>7}{'Wins':>7}   worst and best opponent")
    for index, (fighter, share) in enumerate(zip(fighters, shares)):
        fair = [(wins[index][foe] + 1 - wins[foe][index]) / 2 for foe in range(len(fighters))]
        others = [(value, foe) for foe, value in enumerate(fair) if foe != index]
        (low, worst), (high, best) = min(others), max(others)
        is_fair = LOWEST <= share <= HIGHEST
        failures += not is_fair
        names = f"{fighters[worst]['stageName']} {low:.0%}, {fighters[best]['stageName']} {high:.0%}"
        print(f"{fighter['stageName']:18}{fighter['hp']:7}{share:7.1%}   {names}{'' if is_fair else '   NOT FAIR'}")
    builder = next(number for number, fighter in enumerate(json.loads(DATA.read_text())) if fighter["skill"] == BUILDER_SKILL)
    rows = run(builder, matches)
    share = sum(float(row[2]) for row in rows) / len(rows)
    is_fair = BUILDER_LOWEST <= share <= BUILDER_HIGHEST
    failures += not is_fair
    print(f"{'The builder':25}{share:7.1%}   {'ok, she wins sometimes' if is_fair else 'NOT FAIR'}")
    print(f"\nAverage match: {rounds:.1f} rounds. {thoughts:.0%} of the prompts are sent in thinking mode.")
    for name, share in zip(("Prompt", "Guard", "Nothing"), kinds):
        is_used = share >= LEAST_USED
        failures += not is_used
        print(f"{name:44}{share:6.1%}  {'ok' if is_used else 'FAILED'}")
    print()
    results = pool.map(lambda name: run(name, matches)[0], QUESTIONS)
    for (label, low, high), row in zip(QUESTIONS.values(), results):
        share = float(row[1])
        is_right = low <= share <= high
        failures += not is_right
        print(f"{label:44}{share:6.1%}  {'ok' if is_right else 'FAILED'}")
    return failures


def main():
    os.environ["PATH"] = f"{ROOT}/.toolchain/blood/bin:{os.environ['PATH']}"
    matches = int(next((value for value in sys.argv[1:] if value.isdigit()), 400))
    with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) - 2)) as pool:
        if "--tune" in sys.argv:
            tune(pool, matches)
        sys.exit(1 if report(pool, matches) else 0)


if __name__ == "__main__":
    main()
