# Still Life

A falling block game for the Atari 2600 where every piece that lands comes alive and obeys Conway's Game of Life, the rule called B3/S23. Shapes that hold still score on every landing. A live cell in the top row ends the game.

Play it in the browser at <https://still-life.retroverse.studio>. The manual is [MANUAL.md](MANUAL.md). Version 1.1, release candidate 1: one player, or two side by side.

![The title](docs/img/title.png) ![A game](docs/img/conway.png)

## Build and play

Needs dasm, Python 3, and Stella to play.

```
make            build/still-life.bin, 32K, cartridge type 3E
make run        play it in Stella
make test       every check
make play       the Python version, in a window
make duel       the two-player duel in Python (ARGS="--cpu" to play the computer)
make shots      the landing page's screenshots, played from the cartridge
make release    copy the ROM to downloads/still-life-vVERSION.bin for the page and web player
```

| Control | What it does |
| --- | --- |
| Left, right | Move the piece. Held, it repeats |
| Fire | Turn it |
| Up | Drop it |
| Down | Fall faster |
| RESET | The same game again |
| SELECT | Back to the title |
| B/W switch | Pause |

In Stella: arrows, Space for fire, F2 RESET, F1 SELECT, F4 to pause and F3 to carry on. On a Mac laptop hold Fn with the F keys.

On the title, up and down choose a line and left and right change it: LIFE (CLOCK or LAND), RULE (CONWAY, MAZE or CITIES), GAME (ANY, or a number from 1 to 999 that gives the same pieces every time) and PLAYERS (1, or 2 for the duel: two wells side by side, the second joystick on the right).

## What is here

| Folder | What |
| --- | --- |
| `src/` | The 6507 assembly |
| `kit/` | A copy of the lab kit the cartridge is built on: see `kit/KIT.md` |
| `sims/` | The Python version. It is the rule book the cartridge is tested against |
| `tests/` | The cartridge against the rule book, frame by frame, in a cycle-exact 6507 |
| `tools/` | Table makers and the screenshot player |
| `play/` | The web player: Stellerator, from 6502.ts |
| `BRIEF.md` | How the game was settled, and what is still open |

## Credits and licences

The Game of Life is John Conway's, from 1970. Falling blocks come from Alexey Pajitnov's Tetris, from 1984. Tetris is a trademark of The Tetris Company, which has no connection with this project.

Code and ROM: MIT (`LICENSE`). Documents and the landing page: CC BY-NC-SA 4.0 (`LICENSE-DOCS`). The emulator in `play/` is Stellerator, under its own MIT licence (`play/LICENSE-stellerator.md`).

The code, the tools that check it and the documents were written with generative AI under Michael Borck's direction.
