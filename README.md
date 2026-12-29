# Token Fighter Nova

A browser fighting game where more tokens win. It never calls an AI model.
Phase 2 is built: 12 fighters with their own attacks, sounds and skills, random prompts, the
computer on Easy, Medium and Hard, two players on one keyboard, AI vs AI, training, XP and unlocks.

A fan-made parody. Not affiliated with, or approved by, any AI company.

The rules, the computer opponent and all drawing are written in [Blood](https://blood-lang.org)
and compiled to WebAssembly. `web/public/main.js` passes pixels, time, keys, taps and saved
progress, and `web/public/sound.js` plays the sounds.

## How to play

Each round both sides get four random prompts. Pick one, or guard, or do nothing. The answer with
more tokens wins the clash and hits. The other one does no damage. You are never told how many
tokens a prompt makes, so read it and guess: a one-word question can take a lot of thinking.

- Tokens burn energy. An answer that is too big for your energy is cut off and does half the damage.
- A wrong answer (a hallucination) does 40% of the damage.
- Guard costs nothing and halves the hit.
- Nothing takes the full hit and gives 6 energy.
- At 40 health or less a fighter overclocks, which switches on its own skill.

| | Prompts | Guard | Nothing |
| --- | --- | --- | --- |
| Player 1 | Q W A S | E | D |
| Player 2 | U I J K | O | L |

Training shows the likely tokens and energy of each prompt. M mutes, F turns shake and flash off,
Z is full screen, Esc goes back to the title. Taps and clicks work too.

## Commands

| Command | What it does |
| --- | --- |
| `scripts/setup.sh` | Installs the pinned Blood compiler in `.toolchain/`. Run it once. |
| `scripts/test.sh` | Type check, lint and all tests |
| `python3 scripts/balance.py [matches]` | Plays every pair of fighters and reports win rates. `--tune` adjusts health. |
| `scripts/build.sh` | Builds the site into `dist/` |
| `uv run -q tools/bake_art.py` | Packs `art/` into `web/public/atlas.png`. Needed only when the art changes. |
| `uv run -q tools/bake_sounds.py` | Packs `art/sounds/` into `web/public/sounds.mp3`. Needs `ffmpeg`, and only when the sounds change. |
| `npx wrangler dev` | Serves `dist/` on this computer |
| `npx wrangler deploy` | Puts `dist/` online. Build first. |

The build needs LLVM's `wasm-ld`. It finds the one from a Rust toolchain, or use `brew install lld`.

`NAME_MODE=real scripts/build.sh` swaps in real model names. It is for private builds only, so do
not deploy it. It needs `engine/data/real-names.json`, which git ignores: one JSON object with
each `stageName` as a key and the real name as its value.

## Where things are

- `engine/`: rules, match and computer opponent, with no browser code. Balance values are in `engine/rules.blood`.
- `engine/data/`: fighters and cards. The build turns them into Blood source in `engine/generated/`.
- `balance/`: the match simulator behind `scripts/balance.py`.
- `web/`: screens, input and drawing.
- `web/signature.blood` and `web/public/fighter-sounds.js`: the look and the sound of each fighter's attack.
- `art/`: source sprites, sounds and fonts. Authors and licences are in `art/CREDITS.md`.
- `tools/`: the data generator and the art and sound packers. They are outside the workspace, because the workspace needs their output.
