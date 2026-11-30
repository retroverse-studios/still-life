# Two players side by side: the plan

Written 2026-11-30. Nothing here is built yet. Michael chose side by side, with gliders as the attack: "I feel the immediacy of a glider showing up is better." Points scored send the attacks.

![A mock-up of the two-player screen](img/duel-mock.png)

The mock-up is `sims/duel_mock.py`. It plays nothing. It draws one made-up moment with the cartridge's own cells and letters.

## Do we lose detail?

No. We lose room.

The picture is 96 dots across. Today's well is 12 cells of 4 dots, 51 dots with its walls, and the words sit beside it. Two of those need 102 dots, which does not fit. So:

| | One player now | Two players |
| --- | --- | --- |
| Well | 12 by 18 cells | 10 by 16 cells each |
| Cell | 4 dots, 3 by 3 patterns | The same |
| Holding, changing, falling | Solid, hollow, dotted | The same |
| Words | A panel beside the well | Two lines under the wells: score, then the last name or a warning |
| Next piece | Full size | Half size, beside the score |
| Game number, piece count, generations, rule | Shown | Not shown during play |

A well of 10 by 16 has 160 cells against 216, so a duel runs shorter than a game alone. That suits a duel.

Smaller cells were the other way to fit two wells. A cell of 3 dots leaves a 2 by 2 pattern, too small to tell holding from changing. That is the detail we would lose, so the plan keeps 4-dot cells.

## The attack: points send things

Michael chose on 2026-11-30 that points scored send the attacks, not naming a shape. Every point you score fills a meter under your well. Each time it fills, something lands in your rival's well. A steady garden keeps paying, so it keeps attacking, which gives the rival a reason to wreck it.

What each thing does, tried in Python in an empty well of 10 by 16:

| Sent | What it does | Worth sending? |
| --- | --- | --- |
| A single cell | Dies in the next generation unless it lands right beside a shape | No. Too small to matter |
| A block, low down | Holds still for ever, so it scores for the rival every landing | No. It is a gift |
| A block, high up | Holds still for ever, in the way. Pieces land on it, so the pile starts higher | Yes, a cruel one. Only a piece landing against it can break it |
| A glider | Travels down and across. The well is 10 wide and 16 deep, so it hits a side wall before the floor and turns into a block on the wall, about halfway down. If it meets the rival's garden first, it wrecks it | Yes. It is the one Michael wanted: it shows up at once and you watch it come |
| An R-pentomino | Boils for 35 to 40 generations, then mostly dies, because the walls starve it. Set into a garden, it wrecks the garden | Yes, the big one |

So, as a starting point for the Python version:

| Meter | Sends |
| --- | --- |
| Every 40 points | A glider, from the top corner on the side where the rival has more live cells |
| Every 120 points | An R-pentomino as the rival's next piece instead of a glider |

The block high up is kept in reserve, in case gliders are too weak. A garden scores 15 to 20 points a landing, so a good player sends a glider every two or three pieces. The Python version will show whether that is too many.

A glider that turns into a block on the wall is a ledge for the rest of the game. That may be the glider's real damage, more than the hit.

## What else changes

- **Clock only.** In LAND, Life moves when a piece lands, so each well would run at its own pace and a glider sent to a slow player would hardly move. The duel runs on the clock, both wells together.
- **Same pieces.** Both wells take pieces from the same game number, so neither player gets luckier pieces.
- **Winning.** The first well with a live cell in the top row loses. If both go in the same frame, the higher score wins.
- **The colour.** The whole picture is one colour at a time, so red cannot mean one player's danger. It turns red when either well is in danger, which warns both players. The words under the threatened well can blink as well.
- **The second joystick.** The kit reads only the left joystick today. The right one is the low four bits of SWCHA and fire is INPT5. It is a small change to the kit's input routine.

## The cost on the 2600

These need measuring before any code is written.

- **Zero page is full.** Still Life's variables end at $F4, just under the stack. Each well is 36 bytes plus about 20 bytes of piece and score. The plan is to keep both players' state in cartridge RAM and copy the active one into zero page, then copy it back. A copy of 56 bytes is about 400 cycles. Swapping both players in and out each frame is some 1,600 cycles, about a fifth of the time a frame has for work. Fewer swaps, or a smaller block to copy, would help.
- **The engine does twice the work.** It works out each generation and which shapes hold. Two wells means twice that, so a generation may take twice as many frames. Measure how many frames one generation takes now, with `make profile`, before choosing the speeds.
- **RAM.** The engine's six planes take 216 bytes for one well. Two wells take 432, which still fits in the 1K bank they use now.
- **ROM.** Only 6 of the 16 slices are used. Space is not the problem. Time is.

## The Python duel, built 2026-11-30

![A duel in the Python version](img/duel-python.png)

```
cd sims
python3 duel_play.py                 two players on one keyboard
python3 duel_play.py --cpu           you against the computer, on the right
python3 duel_play.py --glider 25     a smaller meter, more attacks
python3 test_duel.py                 eight checks on the rules
python3 duel_experiment.py           the computer against itself
```

| | Left player | Right player |
| --- | --- | --- |
| Move | A, D | Left, right |
| Turn | F or G | Return or / |
| Drop | W | Up |
| Fall faster | S | Down |

P pauses, R plays the same duel again, N starts a new one, Q quits.

| File | What it is |
| --- | --- |
| `duel_model.py` | The rule book: two games on one clock, the meter, the attacks, the winner, the colour, and the computer player |
| `duel_screen.py` | The picture, as in the mock-up |
| `duel_play.py` | The window |
| `test_duel.py` | The checks, run by `make test` |
| `duel_experiment.py` | The computer against itself |

The rules as built: 40 points fill the meter. A glider lands in the top corner away from the rival's crowd, heading down towards it, in rows 1 to 3, so the screen turns red. It waits while the rival's falling piece is within a cell of where it would go, because a birth on the piece would land it at the top. Every third attack is an R-pentomino as the rival's next piece. Under each well, the meter shows as ten cells, and a warning replaces it for a second and a half when something lands.

What the computer against itself showed:

| Meter | Median duel | Attacks a duel | Duels ending within 10 s of an attack |
| --- | --- | --- | --- |
| No attacks | 23 s | 0 | 0 of 30 |
| 60 points | 20 s | 0.8 | 10 of 30 |
| 40 points | 19 s | 1.2 | 15 of 30 |
| 25 points | 17 s | 1.8 | 22 of 30 |

This says less than hoped. The computer player is poor at the clock: it tops out in about 30 pieces whatever it does, and a player that drops at once lasts no longer than one that waits. Two things are worth keeping:

- **The duel's well is much harder.** The same player lasts about half as many pieces in 10 by 16 as in 12 by 18. The duel may need slower speeds than the game alone.
- **Attacks end duels.** At 40 points, half the duels ended within ten seconds of an attack landing. With players this weak that may be coincidence. With people it needs watching.

So the next step is people playing it, not more experiments.

## Building it on the cartridge

Decided 2026-11-30, when Michael asked to build it.

- **Two joysticks.** The duel room reads the second stick itself (the low four bits of SWCHA, fire on INPT5), so the shared kit does not change. Paddles are left out: they are read by timing them line by line, there is no time spare in the picture or around it, a paddle has one button where the game needs two, and the 6507 model the tests use does not simulate them.
- **Each well is exactly six picture bytes.** With its walls, the left well is bytes 0 to 5 and the right well bytes 6 to 11, laid out alike inside. One drawing routine serves both, given a starting byte. The Python duel was moved to match: first cells at dots 4 and 52.
- **One player's state in zero page at a time.** Zero page has no room for two. Each player's state (the well's 32 bytes of rows, the piece, the score, the meter, the engine's place in its work, about 75 bytes) lives in its own bank of cartridge RAM between turns, bank 1 for the left and bank 2 for the right, beside that well's engine planes. The first spell of each frame serves the left player and the second the right: copy in, move the piece, run the engine, draw, copy out. The fixed slice's RAM routines take the bank from a variable instead of the constant RAM_WELL. The one-player game sets it to 1 and is otherwise untouched.
- **The same code, assembled twice.** A tool copies the room code with the duel's sizes (10 by 16) and every global label given a prefix, into empty slices. One source for both games, and nothing slower in the one-player game. dasm cannot include the same file twice without it.
- **A slower clock.** Measured 2026-11-30: one generation and its shapes take the engine 16 frames (median) and up to 37 in the one-player game. In the duel each player gets half the time and has a well three quarters the size, so about 1.5 times as long. The duel's clock will run a generation no faster than every 40 frames, where the one-player game goes down to 20. The Python duel takes the same speeds.
- **Held to the rule book as before.** The Python duel becomes frame exact to this design (which spell each player moves in, how long the engine takes), and the cartridge is compared with it after every frame.

The risk is time. Copying a player in and out is about 1,400 cycles a spell, some 22 of the 55 timer ticks a spell has. If that is too much, the well's rows stay in RAM and are read through the fixed slice, as the engine's planes are.

Stages:

1. The title gets PLAYERS 1 or 2. The duel room draws both wells, and both sticks move, turn and drop their pieces, with Life off. The picture is checked against the Python duel.
2. Both players' state swapped through zero page, and both engines running. Frame by frame against the Python duel.
3. The meter, gliders, the R-pentomino, the winner, the colour and the sounds.
4. The web player's keys for the second stick, and the landing page.

## Built so far, 2026-11-30

Stages 1 and 2 are done: PLAYERS 1 or 2 on the title, and a duel room in which both wells play and both run Life. `make test` plays three duels (CONWAY, MAZE, CITIES) in the 6507 model against the Python duel, both wells after every frame and the two wells' pictures dot for dot, until the first game ends.

What changed from the design above, as the measurements came in:

- **Turns, not alternate frames.** Copying a player in and out takes about 30 of the 55 timer ticks at the start of a frame, which left too little for moving and turning a piece (up to 24). So the duel runs in rounds of six frames: one frame brings the left player's game into zero page with no play, then two frames of play, then the same for the right. Each game moves twenty times a second. `DUEL_TURN` in `src/main.asm`, `TURN` in `sims/duel_model.py`.
- **Speeds in ticks of three frames** (`DUEL_SPEEDS`): the pieces fall as fast as in the game alone; Life moves every 1.2 seconds at first and every 0.8 at the fastest; a piece settles for a second, which gives the engine time for two wells.
- **The right well starts on the first frame of play.** Starting both games in the room's start-up took too long for one frame.
- **The words under the wells are on rows 68 and 74.** The kit's text leaves a blank row under each line, so a line cannot start below row 74.
- **The duel's tables cover both wells,** twelve bytes across, so drawing a row of the right well costs no more than the left: at most 36 timer ticks.
- **Four spare bytes of zero page** were found in the kit's multiply pointers, which Still Life never uses: the RAM bank in play, the PLAYERS setting, and two for the duel.

Every lab-kit cartridge, Many Worlds too, shows one frame of 260 lines at frame 51 in the 6502.ts checker. It is not the duel's, and is left for the kit.

Stages 3 and 4 followed the same day: the meter, gliders, the R-pentomino, the end and its winner, one colour for both wells, a burst of noise when an attack lands, the web player's keys for the second stick (Stellerator's own: I, J, K, L and B), the manual and the page. Released as version 1.1, release candidate 1. The duel's own work is in slice 9, `src/rooms/duel.inc`.

Rules the cartridge settled, now in the Python duel too:

- **An attack lands as its target's turn begins**, on the frame that brings their game in, when nothing else moves. The other player's game is in RAM until then.
- **A glider waits** until the falling piece is down to row 5 or a column clear of the glider's corner, and until Life's next move is at least 10 ticks off, so the cartridge can work it out again with the glider in. (Waiting for row 5 alone let a player who drops at once dodge every glider.)
- **One of each kind can wait.** A glider or an R sent while one of the same kind waits for that well is lost.
- **The first to top out loses**, whatever the scores. No draws.
- **The colour**: grey at the end, white while either well flashes for a level, red while either has a live cell in its top four rows, else the higher level's. Each game keeps its wish in its own bytes, as it was when its turn ended.
- **No level-up tune in the duel.** Two games taking turns would chop it to pieces.

Each game has four bytes the one-player game does not: rows 16 and 17 of LL and LH, which a 16-row well leaves free: the meter, attacks sent, the warning, and the colour wish.

## Order of work

1. **Python first, as before.** Built: see above. A duel in `sims/`: two games side by side on one clock, the gliders, two players on one keyboard (WASD and the arrows). Play it. Then run the careful player against itself with different meter sizes, to see whether attacks decide games or just annoy.
2. **Measure the cartridge.** Frames per generation now, and the cost of copying a player in and out of zero page.
3. **Draw it.** The two-well picture, drawn by the cartridge, checked dot for dot against the Python picture.
4. **Play it.** The second joystick, both wells on the clock, the gliders, the winner.
5. **Test it** the way the one-player game is tested: the cartridge against the Python duel after every frame.

## Later

- **The console as the second player**, as B3/S23's duel has. The careful player used for the screenshots tries every landing and runs Life on each, which is too slow for the 6507. It would need a cheaper rule of thumb.

## Questions for Michael

1. Is clock only right for the duel?
2. Is the half-size next piece enough, or should it go?
