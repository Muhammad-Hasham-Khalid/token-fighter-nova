# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy==2.3.5"]
# ///
"""Learns how many tokens a typed prompt makes, and writes that down in engine/judge_weights.blood.

Run it after a change in engine/data: uv run tools/train_judge.py
The result is committed, so a normal build does not need Python. It is a plain weighted sum over the
words of a prompt. engine/judge.blood reads a prompt in the same way, and judge_sample_tests.blood
checks that both give the same numbers.

engine/data/typed-prompts.json teaches. typed-prompts-check.json only measures, so never learn from it.
"""

import json
import math
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "engine/data"
BUCKETS = 8192
RIDGE = 1.0
# The prompts of the game teach too, but there are many nearly equal ones.
CARD_SHARE = 0.3
FACT_SCALE = 2.0
PATTERN_SCALE = 1.5
GRAM = 4
MOST_STATED = 40000.0
LEVELS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
MIDDLE_LEVEL = 32
SAMPLE_COUNT = 40
ANSWER_LIMITS = (2, 16000)
THINKING_LIMITS = (10, 24000)
# The tokens of one thing of a kind, when the prompt says how many.
UNITS = {
    "act": 1500, "bullet": 25, "chapter": 2500, "country": 6, "day": 170, "digit": 0.8, "episode": 900,
    "example": 50, "fact": 28, "haiku": 22, "idea": 30, "item": 10, "joke": 35, "limerick": 50, "line": 11,
    "movie": 12, "name": 5, "page": 620, "paragraph": 140, "poem": 150, "question": 30, "reason": 45,
    "recipe": 350, "scene": 700, "sentence": 25, "slide": 85, "stanza": 45, "step": 35, "thing": 20,
    "time": 3, "tip": 40, "verse": 50, "way": 60, "week": 600, "word": 1.33,
}
NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "twelve": 12, "twenty": 20, "fifty": 50, "hundred": 100, "thousand": 1000, "million": 1000000,
}
TIMES = {"k": 1000, "m": 1000000, "hundred": 100, "thousand": 1000, "million": 1000000}
# How many words after a number can still say what it counts, as in "5 very short jokes".
REACH = 3
# Orders to keep the answer short, whatever the rest asks for.
CURT_ORDERS = (
    "one word", "single word", "yes or no", "y or n", "true or false", "one letter", "one number", "one digit", "one emoji",
    "only the", "just the", "only a", "only say", "just say", "say only", "only reply", "reply only", "answer only", "only answer",
    "number only", "word only", "move only", "no explanation",
)


def plain(text):
    """Lower case ASCII, where every other character is a ~."""
    for curly, straight in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"')):
        text = text.replace(curly, straight)
    return "".join(c.lower() if ord(c) < 128 else "~" for c in text)


def pieces(text):
    """Words, numbers and signs."""
    return re.findall(r"[a-z']+|\d[\d,]*|[^a-z'\d\s]", plain(text))


def number(piece):
    return float(piece.replace(",", "")) if piece[0].isdigit() else NUMBER_WORDS.get(piece)


def singular(word):
    if word == "countries":
        return "country"
    return word[:-1] if word.endswith("s") else word


def stated_tokens(words):
    """The length that the prompt itself states, or 0."""
    most = 0.0
    for index, word in enumerate(words):
        count = number(word)
        if count is None:
            continue
        if index + 1 < len(words):
            count *= TIMES.get(words[index + 1], 1)
        for place, near in enumerate(words[index + 1 : index + 1 + REACH]):
            # From the next number on the words belong to that one. "2 thousand" is still one number.
            if number(near) is not None and not (place == 0 and near in TIMES):
                break
            if singular(near) in UNITS:
                most = max(most, count * UNITS[singular(near)])
                break
    return most


def is_curt(words):
    line = f" {' '.join(words)} "
    return any(f" {order} " in line for order in CURT_ORDERS)


def facts(text):
    parts = pieces(text)
    words = [part for part in parts if part[0].isalnum() or part[0] == "'"]
    curt = is_curt(words)
    stated = 0.0 if curt else stated_tokens(words)
    largest = max((number(word) for word in words if word[0].isdigit()), default=0.0)
    return [
        1.0 if stated > 0 else 0.0,
        math.log(min(max(stated, 1.0), MOST_STATED)) / 5,
        math.log1p(largest) / 10,
        len(plain(text)) / 80,
        len(words) / 16,
        1.0 if parts and parts[-1] == "?" else 0.0,
        1.0 if curt else 0.0,
    ]


def patterns(text):
    """What to look up: words, pairs and edges in one group, runs of four letters in the other."""
    shapes = ["#" * min(sum(c.isdigit() for c in part), 9) if part[0].isdigit() else part for part in pieces(text)]
    if not shapes:
        return set(), set()
    words = {f"w{shape}" for shape in shapes} | {f"b{a} {b}" for a, b in zip(shapes, shapes[1:])}
    words |= {f"f{shapes[0]}", f"g{' '.join(shapes[:2])}", f"l{shapes[-1]}"}
    line = f" {' '.join(shapes)} "
    return words, {f"c{line[at : at + GRAM]}" for at in range(len(line) - GRAM + 1)}


def fnv(text):
    code = 2166136261
    for byte in text.encode():
        code = ((code ^ byte) * 16777619) & 0xFFFFFFFF
    return code


def vector(text):
    row = np.zeros(len(facts("")) + BUCKETS)
    row[: -BUCKETS] = np.array(facts(text)) * FACT_SCALE
    for group in patterns(text):
        for pattern in group:
            code = fnv(pattern)
            row[-BUCKETS + code % BUCKETS] += PATTERN_SCALE / math.sqrt(len(group)) * (1 if code >> 31 else -1)
    return row


def fit(rows, targets, shares):
    """Ridge regression. Returns the weights and the starting value for both numbers."""
    row_middle = np.average(rows, axis=0, weights=shares)
    target_middle = np.average(targets, axis=0, weights=shares)
    roots = np.sqrt(shares)[:, None]
    a, b = (rows - row_middle) * roots, (targets - target_middle) * roots
    weights = a.T @ np.linalg.solve(a @ a.T + RIDGE * np.eye(len(a)), b)
    return weights, target_middle - row_middle @ weights


def game_prompts():
    for card in json.loads((DATA / "cards.json").read_text()):
        for variant in card["variants"]:
            for thing in card["things"] or [{"text": "", "size": 1}]:
                text = card["prompt"].replace("{count}", variant["count"]).replace("{thing}", thing["text"])
                yield text, variant["answer"] * thing["size"], variant["thinking"] * thing["size"]


def rounded(weights):
    """Each weight as one of 64 levels, so it is one character."""
    step = np.abs(weights).max() / (MIDDLE_LEVEL - 1)
    levels = np.rint(weights / step).astype(int)
    return levels, step


def steps(logs, limits):
    """The nearest quarter of a doubling, which is what the game keeps."""
    low, high = (round(4 * math.log2(limit)) for limit in limits)
    return np.clip(np.floor(4 * logs / math.log(2) + 0.5), low, high).astype(int)


def group(tokens, edges):
    return np.searchsorted(edges, tokens, side="left")


def report(name, truth, guess):
    answer, right = group(guess[:, 0], (12, 60, 300, 1500)), group(truth[:, 0], (12, 60, 300, 1500))
    misses = np.exp(np.sqrt(np.mean((np.log(guess) - np.log(truth)) ** 2, axis=0)))
    print(f"{name}: length group right {np.mean(answer == right):.0%}, at most one group off {np.mean(abs(answer - right) <= 1):.0%}. "
          f"A usual miss is {misses[0]:.1f} times for the answer and {misses[1]:.1f} times for the thinking.")


def cross_check(rows, targets, shares, count):
    """How well it does on the typed prompts that it did not learn from, in ten parts."""
    parts = np.random.default_rng(1).permutation(count) % 10
    guess = np.zeros((count, 2))
    for part in range(10):
        learns = np.r_[parts != part, np.ones(len(rows) - count, dtype=bool)]
        weights, start = fit(rows[learns], targets[learns], shares[learns])
        guess[parts == part] = rows[:count][parts == part] @ weights + start
    report(f"{count} prompts by cross-check", np.exp(targets[:count]), np.exp(guess))


def blood_floats(values):
    return "[" + ", ".join(f"{value:.6f}" for value in values) + "]"


def write_weights(fact_weights, start, levels, step):
    names = ("ANSWER", "THINKING")
    lines = ["/// Generated by tools/train_judge.py. Do not edit it by hand.", "namespace engine", ""]
    for index, name in enumerate(names):
        letters = "".join(LEVELS[level + MIDDLE_LEVEL] for level in levels[:, index])
        lines += [
            f"pub const {name}_START: f64 = {start[index]:.6f}",
            f"pub const {name}_STEP: f64 = {step[index]:.8f}",
            f"pub const {name}_FACTS: [f64; 7] = {blood_floats(fact_weights[:, index])}",
            f'pub fn {name.lower()}_patterns() -> view str {{ "{letters}" }}', "",
        ]
    (ROOT / "engine/judge_weights.blood").write_text("\n".join(lines[:-1]) + "\n")


def write_samples(texts, answer_steps, thinking_steps):
    lines = [
        "/// Generated by tools/train_judge.py. Do not edit it by hand.", "namespace engine", "",
        'test "the game reads a typed prompt the same way as the trainer" {',
    ]
    for text, answer, thinking in list(zip(texts, answer_steps, thinking_steps))[:SAMPLE_COUNT]:
        quoted = text.replace("\\", "\\\\").replace('"', '\\"').replace("$", "$$")
        lines.append(f'    assert judge("{quoted}") == Judged {{ answer_step: {answer}, thinking_step: {thinking} }}')
    (ROOT / "engine/judge_sample_tests.blood").write_text("\n".join(lines + ["}"]) + "\n")


def main():
    typed = [tuple(row.values()) for row in json.loads((DATA / "typed-prompts.json").read_text())]
    check = [tuple(row.values()) for row in json.loads((DATA / "typed-prompts-check.json").read_text())]
    cards = list(game_prompts())
    rows = np.array([vector(text) for text, *_ in typed + cards])
    targets = np.log([[answer, thinking] for _, answer, thinking in typed + cards])
    shares = np.r_[np.ones(len(typed)), np.full(len(cards), CARD_SHARE)]
    cross_check(rows, targets, shares, len(typed))
    weights, start = fit(rows, targets, shares)
    fact_weights, pattern_weights = weights[:-BUCKETS], weights[-BUCKETS:]
    levels, step = zip(*(rounded(pattern_weights[:, index]) for index in range(2)))
    levels = np.stack(levels, axis=1)

    small = np.vstack([fact_weights, levels * np.array(step)])
    check_rows = np.array([vector(text) for text, *_ in check])
    logs = check_rows @ small + start
    found = np.stack([steps(logs[:, 0], ANSWER_LIMITS), steps(logs[:, 1], THINKING_LIMITS)], axis=1)
    truth = np.array([row[1:] for row in check], dtype=float)
    report(f"{len(check)} new prompts", truth, 2.0 ** (found / 4))
    write_weights(fact_weights, start, levels, step)
    # Not in doubt by a rounding error between two languages.
    write_samples([row[0] for row in check], found[:, 0], found[:, 1])


if __name__ == "__main__":
    main()
