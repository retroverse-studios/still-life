# Still Life, a brief

A falling block game for the Atari 2600 where the blocks come alive. A piece falls and the player steers it. Once it lands, its cells obey Conway's Game of Life, the rule called B3/S23. Some shapes hold. Some die. Some spread up the well. The folder name and the title are working titles.

**Status, 2026-11-30:** version 1.1, release candidate 1, in `downloads/`, with `MANUAL.md`, published at https://still-life.retroverse.studio from https://github.com/retroverse-studios/still-life. One player, or two in a duel on the cartridge (`docs/two-player-plan.md`). Nobody has played either by hand yet. Version 1.0, one player only, stays downloadable.

**Earlier status, 2026-11-29:** a working cartridge, `build/still-life.bin`, and the Python version it is checked against. Michael played the Python version and said there is a game in it. The win condition is still open. Nobody has played the cartridge by hand yet.

A plain falling block game at a finer picture was weighed and turned down. Fightris already does that well on the 2600, with two wells and garbage rows, and a remake of an existing game is not the aim.

The idea came from `../atari-game-ideas.md`. Michael picked it from that list on 2026-11-29.

## What is settled

| Choice | Reason |
| --- | --- |
| Landed cells follow B3/S23 | Michael's choice. It is the rule that makes this its own game |
| The lab kit's 96 by 80 picture, one colour, no ARM chip | The same rules as the other new games |
| Its own 32K cartridge in this folder, with a copy of the lab kit in `kit/` | Michael asked to build it, 2026-11-29 |
| Two more rules as a setting: MAZE (B3/S12345) and CITIES (B45678/S2345). CONWAY stays the default | Michael asked whether to offer other rules. Of 18 rules tried in `sims/rules_experiment.py`, these two play most unlike Conway and still make a game. Close cousins such as HighLife played almost the same, and most others either never fill the well or never hold anything |
| Clock and land are both kept, as a setting | Both play. Nobody has chosen yet |
| Colour, one at a time for the whole picture: one colour for each of the 12 levels, a white flash as a landing raises the level, red when a live cell is in the top four rows, grey when the game is over. The rule is shown by its name in the panel. Under the next piece, a bar of ten cells fills one cell a piece towards the next level, and a rising tune plays on sound channel 1 as the level goes up | Michael chose the "almost free" colour on 2026-11-30, then chose the level over the rule for it. Rainbow bands down the screen were parked: they need a kernel of Still Life's own, about 10 of some 13 spare cycles a row, and would fight with red meaning danger. It is one write to COLUP0 and COLUP1 a frame, outside the picture. Fightris-style coloured blocks would cost the detail. `Game.colour()` in the model is the rule, and `make test` checks the cartridge's colour against it every frame |
| Two players will be two wells side by side, and points scored send gliders and worse to the rival | Michael chose it on 2026-11-30. The plan, with a mock-up, is `docs/two-player-plan.md`. Not built |

## The cartridge

![The title](docs/cartridge-title.png) ![A game](docs/cartridge-game.png)

```
make            build/still-life.bin, 32K, cartridge type 3E
make run        play it in Stella
make test       every check
make play       the Python version
```

| Control | What it does |
| --- | --- |
| Left, right | Move the piece. Held, it repeats |
| Fire | Turn it |
| Up | Drop it |
| Down | Fall faster |
| RESET | The same game again |
| SELECT | Back to the title |
| B/W switch | Pause. Colour carries on |

In Stella: arrows, Space for fire, F2 RESET, F1 SELECT, F4 to pause and F3 to carry on. On a Mac laptop hold Fn with the F keys. Stella must be told the cartridge type, 3E, which `make run` does.

On the title, up and down choose a line and left and right change it: LIFE (clock or land), RULE (CONWAY, MAZE, CITIES) and GAME. GAME ANY picks a game at random. A number from 1 to 999 gives the same pieces in the same order every time, so two people can play the same game and compare scores. The number shows during play.

How it is built:

| Slice | What |
| --- | --- |
| 0 | The title and its settings |
| 3 | The game: the stick, the pieces, landing, the score |
| 4 | The engine: Life, the shapes that hold, and their names |
| 5 | Drawing the well, the next piece and the words |
| 15 | The kit's fixed slice, with this cartridge's routines that reach RAM |

The well is 36 bytes of zero page. The engine's work, the next generation and which cells hold, is six planes in the cartridge's second 1K bank of RAM. Every routine is cut into units that check the clock first, so a frame never runs long.

What is checked by `make test`:

- The Python rules: nine checks in `sims/test_model.py`.
- The cartridge against the Python rules, in the kit's cycle-exact 6507: ten games of 1,200 frames, both modes and all three rules, a wandering player and one who drops in a hurry. After every frame the well, the piece, the score, the counts and the name must match. Each time the cartridge has caught up with its drawing, about 4,500 times in all, the picture must match the Python one dot for dot.
- Every named shape, every way round, 41 in all, set into the well: the cartridge names each one.
- Every frame 262 lines, no stray reads or writes, the stack clear of the variables.

`tests/spells.py` finds any piece of work that runs past the end of its time, and says what ran.

What it does not have yet:

- A win condition, or anything more than a score.
- Sound beyond six effects: a turn, a landing, a generation, a name, the end, and a rising tune on the second channel when the level goes up. The Python version has no sound.
- A box. The manual, `MANUAL.md`, was written on 2026-11-30 for version 1.0, release candidate 1, the build frozen before the two-player work. The landing page (`index.html`) and its browser player (`play/`) were added on 2026-11-30, for still-life.retroverse.studio. Not yet pushed to GitHub.
- A trial on a real console or in Stella by hand.

## Rules the Python version settled

Everything below was proposed before the build. Where the build changed it, it says so.

## The rule, for anyone new to it

Each cell looks at the eight cells round it. An empty cell with exactly three live neighbours is born. A live cell with two or three stays. Any other live cell dies.

## Why it is not another Tetris

The 2600 has at least six falling block games. This one has no lines to clear. Life does the clearing, and it punishes what those games reward. Pack the pieces tight and most of them die of crowding. The player has to learn which shapes hold and leave room round them.

## What the pieces do

I ran the rule on the five four-cell pieces to see. The script is short and its findings are below. Each piece was tried one way up, and a piece turned another way may behave differently on the floor.

| Piece | In open space | Resting on the floor of a well |
| --- | --- | --- |
| Square | Stays as it is for ever | The same |
| Line of four, flat | Becomes a beehive, six cells, in 2 generations | Becomes a square in 1 |
| L | Becomes a beehive in 3 | Dies out in 6 |
| S | Becomes a beehive in 2 | Dies out in 5 |
| T | Becomes four blinkers, which flash for ever, in 9 | Boils for 65 generations, spreads ten cells wide and ten high, and leaves two beehives and a square |

Two more results. A solid slab three rows deep and twelve wide shrinks to two squares in 9 generations. The famous five-cell piece called the R-pentomino boils for more than a thousand.

So the floor matters, the T is the piece to fear, and tight packing mostly clears itself. A game can be built from that.

## How a game is lost and scored

Michael asked whether the goal is the reverse of Tetris. I played the rule in Python to find out. The scripts are in `sims/`. The well was 12 wide and 18 high.

| Player | Result |
| --- | --- |
| Careless, dropping pieces anywhere | The well fills in about 16 to 21 pieces, however fast Life runs |
| Careful, looking one piece ahead for the lowest result | Never lost in 300 pieces. With Life running 3 or more generations a piece, it emptied the whole well over 100 times a game |
| The same careful player with Life switched off | Lost after about 42 pieces |

Three things follow.

- **Topping out is a real danger**, so it cannot be the way to win. A beginner does it in under a minute. The well fills with thin scraps, not solid rows. Careless play leaves only 15 to 25 live cells in a full well.
- **An empty well is easy too**, for anyone careful. So emptying it cannot be the goal either.
- **Staying alive is easy and dull.** The safest play is to kill every piece as it lands. A game scored on survival would reward that.

So the loss is the same as in Tetris and the score is the reverse.

- **Lose** when the well fills to the top.
- **Score** for what is alive. Each time a piece lands, add the number of live cells that are part of a stable shape. A player who kills everything scores nothing. A player who keeps a garden of beehives and squares scores on every landing, and every shape left standing is nearer the top.

The game is then a matter of greed. Every point comes from a shape that could end the game.

Speed is the pressure, as in any falling block game. The careful player above looked at every possible landing before each move. A person at speed cannot.

Michael's ideas of points for a block or a tower fit this. A bonus for height would pay more for building upward, which is where the risk is.

## The rest of the game, as proposed

- **The walls and floor are dead.** Nothing is born outside the well.
- **A falling piece is not alive** until it lands. It lands when it rests on the floor or on a live cell.
- **Pieces come in a seeded order.** Show the seed as a short code, and two people can play the same game and compare scores.
- **Rare pieces of three and five cells.** Three in a row is a blinker. The R-pentomino is the one nobody wants.
- **Name what the player makes.** When a known shape settles, print its name: BEEHIVE, LOAF, BOAT. It teaches the shapes and is a small reward.

### When does Life move?

This is the main open choice.

| Way | Feel |
| --- | --- |
| One generation each time a piece lands | A puzzle. The player can work out what the next landing will do. A T's mess takes 65 landings to settle |
| One generation a second or so, on a clock | Faster and more tense. The well is boiling while the next piece is on its way down |

I lean to the clock, with the speed rising as the game goes on. Try both before choosing.

## The Python version

![The Python version](docs/python-version.png)

```
cd sims
python3 play.py                 Life moves on a clock
python3 play.py --mode land     Life moves one generation each time a piece lands
python3 play.py --seed 42       game 42: the same pieces in the same order every time
python3 play.py --rule maze     CONWAY, MAZE or CITIES
python3 test_model.py           eight checks on the rules
```

| Key | What it does |
| --- | --- |
| Left, right | Move the piece |
| Space | Turn it, as fire does on the cartridge |
| Up | Drop it |
| Down | Fall faster |
| P | Pause |
| R | The same game again |
| N | A new game with new pieces |
| M | Switch between clock and land, and start again |
| L | Change the rule, and start again |
| Q or Esc | Quit |

It needs only Python and the Tk that comes with it. The window is the cartridge's picture, 96 dots by 80 in one colour, made eight times larger. So it also shows how the screen could be laid out.

How to read the well:

- A filled square is a cell in a shape that holds. These are the cells that score.
- A hollow square is a live cell that is still changing.
- A dotted square is the falling piece.
- The dotted line marks the top row. A live cell there ends the game.

The files:

| File | What it is |
| --- | --- |
| `still_life_model.py` | The rules. No window, no floats. It moves a frame at a time, 60 a second, so the cartridge can be checked against it later |
| `still_life_screen.py` | Draws a game as 96 by 80 dots |
| `play.py` | The window and the keys |
| `test_model.py` | The checks |
| `life_pieces.py`, `still_life_play.py`, `still_life_careful.py` | The first experiments, behind the tables in this brief |

Rules the Python version had to settle, all open to change:

- A piece lands when it cannot fall further. It then joins the live cells.
- If a cell is born where the falling piece is, the piece lands there at once. This only happens on the clock.
- The score for a landing is the number of live cells in shapes that hold, counted when the piece lands.
- The next piece comes from a 16-bit shift register, which the 6507 can copy exactly. Of 32 chances, each four-cell piece has 4, three in a row has 3 and the R-pentomino has 1.
- A level is ten pieces. Each level the pieces fall faster and, on the clock, Life runs faster.
- Thirteen shapes are known by name, from BLOCK to MANGO.

Things to watch for while playing:

1. Clock or land. Which one do you want to play again?
2. Is the score fair? Does keeping shapes alive feel worth the risk?
3. Can you tell at a glance which cells are holding?
4. Is the well the right size?
5. Do the two rare pieces add anything?

## Why the Python version came first

Web searches on 2026-11-29 found a few hobby games for PCs and browsers that mix falling blocks with Life, and none for the 2600. A comment on one said that with no score or goal it felt like a toy. That is the risk here. A good rule can still make a poor game.

So the Python version was built before any spec. Use it to settle when Life moves, the well's size, the piece set and how a game is lost. Its model then becomes the thing the cartridge is tested against, so none of it is wasted. `../ai-on-the-2600/sims/life_model.py` has the lab's own model of the rule, for comparison.

## The screen

Two layouts to mock before any assembly:

- **Cells of 4 dots.** A well 12 wide and 18 high is 48 by 72 dots, with half the screen left for the next piece, the score and the name of the last shape.
- **Cells of 2 dots.** The same space holds a well 24 by 36. Life has more room to work, and the pieces are small.

Three things to test early:

- **A falling piece on a flickering picture.** Each frame draws half the columns. A piece that moves may smear.
- **How long a generation takes.** The lab's Life room runs 6,144 cells. A well is a few hundred, so I expect a generation to fit in a frame or two. Measure it.
- **The kit's two text lines** take the bottom 16 rows. A well taller than 64 rows needs them back.

## Machine

- A 3E cartridge. ROM in 2K slices, RAM in 1K banks, no processor in the cartridge. No ARM chip.
- The lab kit, copied in unchanged. Read `../atari-lab-kit/KIT.md`.
- The Life engine from Hands-on AI Lab. Read `../ai-on-the-2600/docs/rooms/life.md`. That room's grid wraps at the edges and this well must not.
- `../game-of-life` is B3/S23, the earlier cartridge, which has red against blue and four players. A two-player Still Life could borrow from it later. Do not design for that now.

## How to prove it works

The usual pattern. The Python model is the rule book. Drive the cartridge with the joystick and compare the well with the model's after every frame, cell for cell.

The game has no end to prove reachable. The model has a different job here. Play it thousands of times with a careless player and a careful one, and use the lengths of those games to set the speed.

## Open questions

1. When does Life move? See above.
2. How big is the well, and how big is a cell?
3. Which pieces, and how often do the rare ones come?
4. Is there any way to clear cells besides Life itself?
5. Does the falling piece count as a neighbour before it lands? I would say no.
6. Two players: planned in `docs/two-player-plan.md`, with its own questions.

## Next step

Play the Python version and answer the five questions under "Things to watch for". Change the rules in `still_life_model.py` until it is a game worth playing again. Then write `docs/01-spec.md` and start `docs/decisions.md`, in the shape `../atari-playtester` uses.

Writing here follows the plain-writing rules: no em dashes, plain words, sentence-case headings.
