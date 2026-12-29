# Token Fighter Nova

A browser fighting game where longer answers hit harder. It never calls an AI model.
Phase 2 is built: 12 fighters with their own skills, falling prompt cards, the computer on
Easy, Medium and Hard, two players on one keyboard, training, sound, XP and unlocks.

A fan-made parody. Not affiliated with, or approved by, any AI company.

The rules, the computer opponent and all drawing are written in [Blood](https://blood-lang.org)
and compiled to WebAssembly. `web/public/main.js` passes pixels, time, keys, taps and saved
progress, and `web/public/sound.js` makes the sounds.

## How to play

Each round you pick a prompt or guard. Quick beats Deep, Deep beats Guard, Guard beats Quick.
The size of the answer decides both the energy it costs and the damage it does. The bottom row
is about to fall away, so it is your last chance at those prompts. A prompt that uses up your
energy exactly is a Perfect Fit and hits 1.4 times as hard.

| | Fresh Quick | Fresh Deep | Last chance Quick | Last chance Deep | Guard |
| --- | --- | --- | --- | --- | --- |
| Player 1 | Q | W | A | S | D |
| Player 2 | U | I | J | K | L |

M mutes, F turns shake and flash off, Esc goes back to the title. Taps and clicks work too.

## Commands

| Command | What it does |
| --- | --- |
| `scripts/setup.sh` | Installs the pinned Blood compiler in `.toolchain/`. Run it once. |
| `scripts/test.sh` | Type check, lint and all tests |
| `python3 scripts/balance.py [matches]` | Plays every pair of fighters and reports win rates. `--tune` adjusts health. |
| `scripts/build.sh` | Builds the site into `dist/` |
| `uv run -q tools/bake_art.py` | Packs `art/` into `web/public/atlas.png`. Needed only when the art changes. |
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
- `art/`: source sprites and fonts. Authors and licences are in `art/CREDITS.md`.
- `tools/`: the data generator and the art packer. They are outside the workspace, because the workspace needs their output.
