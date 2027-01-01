# Token Fighter Nova

A browser fighting game where more tokens win. It never calls an AI model.
Phase 2 is built: 14 fighters with their own attacks, sounds and skills, random prompts, the
computer on Easy, Medium and Hard, two players on one keyboard, AI vs AI, training and XP. All fighters are open from the start.

A fan-made parody. Not affiliated with, or approved by, any AI company.

The rules, the computer opponent and all drawing are written in [Blood](https://blood-lang.org)
and compiled to WebAssembly. `web/public/main.js` passes pixels, time, keys, taps and saved
progress and writes the small texts at full screen resolution. `web/public/sound.js` plays the sounds.

## How to play

Prompts drop into a queue at your edge of the screen. Each round both sides pick at the same time: send
one prompt, guard, or rest. The answer with more tokens wins the clash and hits. The other one does no
damage. You are never told how many tokens a prompt makes, so read it and guess: the length it asks for
counts, and so does how much a model has to think. A one-word question can take a lot of thinking.

- A prompt shows the energy it needs, and you need all of it. The energy is for the answer only, so
  hidden thinking is free damage for whoever spots it.
- Against the computer you can write a prompt of your own, up to 80 characters, once every four rounds. It
  goes on top of your queue, or takes the place of the newest prompt when the queue is full. The clock waits
  while you type. The same idea works only once in a match, and here the energy also pays for the thinking.
- One prompt drops each round. A queue holds six, and a full one gets no more until you use one.
- Thinking mode opens at 8 energy and costs 3 more. It makes four times the thinking and half of the mistakes.
- A wrong answer (a hallucination) does 40% of the damage. Each fighter has its own rate, and a hard prompt goes
  wrong 2.5 times as often as an easy one. The screen shows what the fighter made up, and then a fact check.
- Guard costs nothing and halves the hit. Rest takes the full hit and gives 5 energy on top of the 1 of each round.
- Health is the context window of the model. At 40% or less a fighter overclocks, which switches on its own
  skill. An empty window is a knockout.

| | Prompts, from the lowest up | Guard | Rest | Thinking mode |
| --- | --- | --- | --- | --- |
| Player 1 | 1 2 3 4 5 6 | Q | W | E |
| Player 2 | 7 8 9 0 - = | U | I | O |

R opens the text box for your own prompt. Training shows the likely tokens of each prompt. M mutes, F turns shake and flash off, Z is full screen,
Esc goes back to the title. Taps and clicks work too, except with two players.

## Where the hallucination rates come from

`hallucination` in `engine/data/fighters.json` is in percent. The rates are inspired by the public
[hallucination leaderboard of Vectara](https://github.com/vectara/hallucination-leaderboard), as it was on November
30, 2026. It measures how often a model adds something to a summary that is not in the text. It says nothing
about other kinds of mistakes, and other benchmarks put the models in another order. Where the
leaderboard has no row for the current version, the fighter has the rate of an older version, and where it has
none at all, the average of its house. The rates of Shelly (45%) and Spex (0%) are made up, because they are no
models.

`wrongLine` is what a fighter says when it makes something up, and `factCheck` is what is true. How each one
moves meanwhile is in `web/daydream.blood`.

## The fighter who never wins

Shelly is a friendly parody of eager AI agents that build online stores. She says yes to everything, starts at once,
and her plans go a little wrong. She has the least health, the lowest index and by far the highest
hallucination rate, and she cannot win, also when a person plays her:

- A hit of hers that should knock the other fighter out leaves it at the smallest health. The win is saved as a
  draft, the draft fails to publish, and she knocks herself out.
- At the round limit the other fighter wins, whatever the health is.
- Shelly against Shelly has no winner.
- Her skill, Live Edit, swings the tote back into her own face for half of each hit that lands.

Only she gets the prompts in `engine/data/builder-cards.json`, and she gets no others. Most of them are stunts,
which happen before the attacks and take the place of her hit: a payment app that is sent back and ends her match at any
health, a button that runs away, damage on Net 30 terms. The others are ordinary prompts with a small surprise at the end:
abandoned carts, quote requests, a stock count that almost agrees.
Her rules are in `engine/builder.blood`, and `engine/builder_tests.blood` proves over many seeds that she never
wins.

## The agent who gets it done

Spex works for Extend Commerce, which allowed its name and hers in this game. She is good at her job, so none
of Shelly's rules hold for her. Only she gets the prompts in `engine/data/spex-cards.json`, which are B2B problems
with a real answer: contract prices, quotes, stock, freight. They are ordinary prompts with no stunts. She is the
only one who never hallucinates, and the screen says what each answer solved.

She has nine attacks and the others have two. She opens with a power punch, a low jab or a cable strike. A large answer
ends with an uppercut, a backflip kick, a front flip kick, a double cable strike, a hold with the cable that flips the
other fighter over, or a fax machine from outside the screen. The round decides which, so a replay shows the same ones.
They only change the show and never the damage.

## Where the tokens come from

Each prompt in `engine/data/cards.json` has the tokens an average model needs for the answer and for the
thinking, and how far the model sets the length itself. A talkative fighter thinks more, and writes more
where the prompt leaves the length open. The real number is then 6% to 30% above or below that estimate.
So "a 12,000-word story" is always about 12,000 words, and "explain" depends on who explains.

A typed prompt has no such numbers, so `engine/judge.blood` guesses them in the browser. It is a weighted sum
over the words, with no AI model and no network. `tools/train_judge.py` learned the weights from the 800
prompts in `engine/data/typed-prompts.json` and the prompts of the game. On the 150 other prompts in
`typed-prompts-check.json` it is in the right length group half of the time and at most one group off 95% of
the time (under 12, 60, 300 or 1,500 tokens, or more). The numbers it learned from are estimates, not counts
of real answers.

## Commands

| Command | What it does |
| --- | --- |
| `scripts/setup.sh` | Installs the pinned Blood compiler in `.toolchain/`. Run it once. |
| `scripts/test.sh` | Type check, lint and all tests |
| `python3 scripts/balance.py [matches]` | Plays every pair of fighters and reports win rates. `--tune` adjusts health. Shelly is left out of both, because she never wins. |
| `scripts/build.sh` | Builds the site into `dist/`. Commit the result. |
| `uv run -q tools/bake_art.py` | Packs `art/` into `web/public/atlas.png`. Needed only when the art changes. |
| `uv run -q tools/agents/draw_agents.py` | Draws the sprites of Shelly and Spex in `art/`. Run `tools/bake_art.py` after it. |
| `uv run -q tools/draw_props.py` | Draws the props of Shelly's stunts in `art/`. Run `tools/bake_art.py` after it. |
| `uv run -q tools/bake_sounds.py` | Packs `art/sounds/` and `art/ambience/` into the two mp3 files in `web/public/`. Needs `ffmpeg`, and only when the sounds change. |
| `uv run -q tools/train_judge.py` | Learns to read typed prompts again, after a change in `engine/data/`. Never add the check prompts to the ones it learns from. |
| `npx wrangler dev` | Serves `dist/` on this computer |
| `npx wrangler deploy` | Puts `dist/` online from this computer |

The build needs LLVM's `wasm-ld`. It finds the one from a Rust toolchain, or use `brew install lld`.

`NAME_MODE=real scripts/build.sh` puts a site with real model names in `dist-real/`. It is for private
use only, so git ignores that folder. See it with `npx wrangler dev --assets dist-real`. It needs `engine/data/real-names.json`, which git ignores: one JSON object with
each `stageName` as a key and the real name as its value. Shelly and Spex are not models, so they keep their names there and are not in that file.

## Putting it online

`dist/` is in git because the build machine of Cloudflare has no Clang and no `wasm-ld`. Connect the
repository to a Worker named `token-fighter-nova`, leave the build command empty and keep the deploy command
`npx wrangler deploy`. From then on each push to `main` goes live.

## Where things are

- `engine/`: rules, match and computer opponent, with no browser code. Balance values are in `engine/rules.blood`.
- `engine/data/`: fighters and cards. The build turns them into Blood source in `engine/generated/`.
- `balance/`: the match simulator behind `scripts/balance.py`.
- `web/`: screens, input and drawing. `web/writing.blood` and `web/public/writer.js` are the text box.
- `web/stance.blood`: where a fighter is and which of its own moves it does at each moment of a round.
- `web/acts.blood`, `web/stunts.blood` and `web/draft.blood`: when the stunts of Shelly happen, what they look like, and her win that never gets published.
- `web/daydream.blood`: how each fighter hallucinates.
- `web/signature.blood` and `web/public/fighter-sounds.js`: the colors, words and sounds of each fighter's moves, and which attack Spex uses.
- `art/`: source sprites, sounds and fonts. Authors and licences are in `art/CREDITS.md`.
- `tools/`: the data generator, the art and sound packers, and the drawings of the two agents in `tools/agents/`. They are outside the workspace, because the workspace needs their output.
