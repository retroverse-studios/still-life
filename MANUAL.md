# Still Life

Falling blocks that obey Conway's Game of Life, for the Atari 2600.

Version 1.1, release candidate 1. For NTSC consoles. One player, or two side by side.

## 1. What this is

Pieces fall into a well, and you steer them, as in any falling block game. But nothing here clears a line. The moment a piece lands, its cells come alive and obey the rule of Conway's Game of Life. Some shapes hold still. Some die away. Some spread up the well.

Shapes that hold still score points, on every landing, for as long as they hold. The game ends when a live cell reaches the top row. So every point comes from a shape that could end the game, and the game is a matter of how greedy you dare to be.

## 2. The rule

Every cell has eight neighbours: the cells that touch it, corners included. Count the live ones.

- A dead cell with exactly **3** live neighbours is **born**.
- A live cell with **2 or 3** live neighbours **survives**.
- Every other cell is dead in the next generation.

People who study Life write that as **B3/S23**. The walls and floor of the well count as dead, and nothing is born outside it. A falling piece is not alive until it lands.

What the rule does to the pieces is the game. A square sits on the floor for ever. A flat line of four becomes a square. An L or an S on the floor dies out in five or six generations. A T boils for sixty-five and leaves a mess ten cells wide. Packed tight, most pieces die of crowding. Given room, they hold.

## 3. What you need

- **An Atari 2600** and a cartridge that can load a ROM file, such as a Harmony. The cartridge type is **3E**, if it asks.
- **Or the Stella emulator**, on any computer. If the screen is wrong, set the type to 3E in Stella's game properties.
- **Or a web browser.** The project's page, <https://still-life.retroverse.studio>, plays it with nothing to install.

One joystick, or two for the duel (section 17).

The cartridge is 32K with 2K of memory of its own. It has no processor inside it. Every generation is worked out by the console's own 6507.

## 4. The title

The title shows the rules in a few words, then three settings.

| Line | Choices |
|---|---|
| LIFE | CLOCK or LAND: when Life moves (section 7) |
| RULE | CONWAY, MAZE or CITIES: which rule the cells obey (section 11) |
| GAME | ANY, or a number from 1 to 999 (section 12) |
| PLAYERS | 1, or 2 for the duel (section 17). With 2, LIFE stays at CLOCK |

Push up or down to choose a line, and left or right to change it. Held, the game number runs on by itself. Press fire, or RESET, to play.

## 5. Playing

| To do this | Do this |
|---|---|
| Move the piece | Push left or right. Held, it repeats |
| Turn it | Press fire. Next to a wall it steps aside to make room |
| Drop it straight down | Push up |
| Make it fall faster | Hold down |
| Pause | Set the console's colour switch to B/W. Back to colour to carry on |
| The same game again | Press RESET |
| Back to the title | Press SELECT |

After the game ends, press fire to play again: the same game number if you chose one, a new one if you chose ANY.

## 6. Reading the screen

The well is on the left.

| You see | It means |
|---|---|
| A solid square | A live cell in a shape that holds still. It scores |
| A hollow square | A live cell that is still changing |
| A square of dots, like an X | The falling piece |
| The dotted line near the top | The top row. A live cell here ends the game |

The panel is on the right, from the top:

- **SCORE.**
- **NEXT**, and the piece that comes next.
- **The bar**: ten small cells, one filled for each piece landed in this level. When the tenth fills, the level goes up and the bar empties.
- **GAME**: the game number.
- **PIECE**: pieces landed so far.
- **GEN**: generations so far.
- **The rule and the mode**: CONWAY, MAZE or CITIES, then CLOCK or LAND.
- **The newest shape you have made**, by name (section 10), and under it what the last landing scored, as **+012**.

At the end, GAME OVER and FIRE:AGAIN take the place of the last two lines.

## 7. When Life moves: CLOCK and LAND

**CLOCK** is the default. Life moves on a timer, whether or not a piece has landed: once a second at the start, and three times a second by the top level. The well keeps changing while the next piece is on its way down. If a cell is born where the falling piece is, the piece lands there and then.

**LAND** is a puzzle. Life moves one generation each time a piece lands, a quarter of a second after it touches down, and the next piece comes half a second later. Nothing changes while a piece is falling, so you can work out what the next landing will do.

## 8. Scoring and losing

Each time a piece lands and the well has settled, every live cell that is part of a shape holding still scores one point. A garden of squares and beehives pays on every landing. A player who lets everything die scores nothing.

The game ends when a live cell is in the top row, after a generation or after a landing. Nothing else ends it.

## 9. Levels and colours

Every ten pieces the level goes up, up to level 12. Each level, pieces fall faster and, on the clock, Life runs faster.

| Level | A piece falls a row every | Life moves every (CLOCK) |
|---|---|---|
| 1 | 0.67 seconds | 1 second |
| 2 | 0.62 | 0.93 |
| 3 | 0.57 | 0.87 |
| 4 | 0.52 | 0.80 |
| 5 | 0.47 | 0.73 |
| 6 | 0.42 | 0.67 |
| 7 | 0.37 | 0.60 |
| 8 | 0.32 | 0.53 |
| 9 | 0.27 | 0.47 |
| 10 | 0.22 | 0.40 |
| 11 | 0.17 | 0.33 |
| 12 | 0.13 | 0.33 |

The whole screen is drawn in one colour at a time, and the colour tells you how things stand:

| Colour | Means |
|---|---|
| A colour for each level: green, then blue, amber, teal, purple, yellow, periwinkle, lime, pink, sky blue, olive and lavender | The level you are on |
| White flashes, with a rising tune | A landing has just raised the level |
| Red | A live cell is in the top four rows. You are close to the end |
| Grey | The game is over |

## 10. The pieces and the shapes

The pieces come from a shift register, so a game number always gives the same pieces in the same order. Of every 32 pieces, on average:

- the square, the line of four, the L, the J, the S, the Z and the T: 4 each,
- three in a row: 3. On its own it blinks for ever,
- the R-pentomino, five cells: 1. On its own it boils for more than a thousand generations. In the well, the walls starve it sooner.

When a shape holds still for the first time, the cartridge names it, with the name Life's fans have used for fifty years. There are thirteen:

```
BLOCK      BEEHIVE    LOAF       BOAT       TUB        SHIP       POND
##         .##.       .##.       ##.        .#.        ##.        .##.
##         #..#       #..#       #.#        #.#        #.#        #..#
           .##.       .#.#       .#.        .#.        .##        #..#
                      ..#.                                        .##.

BARGE      LONG BOAT  SNAKE      CARRIER    EATER      MANGO
.#..       ##..       ##.#       ##..       ##..       .##..
#.#.       #.#.       #.##       #..#       #.#.       #..#.
.#.#       .#.#                  ..##       ..#.       .#..#
..#.       ..#.                             ..##       ..##.
```

The cartridge knows each of them whichever way round it is.

## 11. The rules

| Rule | Born on | Survives on | What happens |
|---|---|---|---|
| CONWAY | 3 | 2, 3 | Conway's Game of Life, and the default. Shapes hold, blink, or walk away |
| MAZE | 3 | 1 to 5 | Almost nothing dies, and the well grows corridors. You are not keeping things alive here. You are keeping them down |
| CITIES | 4 to 8 | 2 to 5 | Crowds are born and stragglers die. Pieces clump into blocks of streets |

The cartridge names a shape under any rule, as long as it holds still under that rule. Under MAZE and CITIES, much of what holds still has no name.

## 12. Game numbers

GAME ANY picks a game at random. A number from 1 to 999 gives the same pieces in the same order every time. Two people can play the same number and compare scores. The number shows on the panel while you play.

## 13. The console's switches

| Switch | What it does |
|---|---|
| RESET | On the title, plays. In a game, the same game again |
| SELECT | Back to the title |
| Colour, B/W | B/W pauses, colour carries on |
| Difficulty switches | Nothing |

## 14. Keys

In **Stella**:

| Key | Does |
|---|---|
| Arrow keys | The joystick |
| Space | Fire: turn the piece |
| F2 | RESET |
| F1 | SELECT |
| F4, then F3 | Pause (B/W), then carry on (colour) |

On a Mac laptop, hold Fn with the F keys. The second joystick, for the duel, is Y, G, H and J, with F for fire.

In **the browser**: click the picture first. The arrows (or W, A, S, D) are the joystick and Space (or V) is fire. The second joystick is I, J, K and L, with B for fire. Two gamepads work too. Shift+Enter is RESET and Shift+Space is SELECT. The PAUSE button under the picture flips the colour switch.

## 15. Sounds

A click as a piece turns, a thud as it lands, a tick each generation, a chime when you make a shape with a name, a long low note at the end, and the rising tune as the level goes up.

## 16. Things to try

- Build squares. A square on the floor is safe for ever and scores four on every landing.
- Lay a line of four flat on the floor: it becomes a square.
- Keep the T away from your garden, or drop it somewhere you want cleared.
- Leave a gap between shapes. Two cells apart, they leave each other alone. One cell apart, they can wreck each other.
- Try LAND first. It is slower, and you can see what each landing does before the next.
- On the clock, do not always drop at once. A piece that takes its time down gives Life time to clear the well.

## 17. Two players: the duel

Set PLAYERS to 2 on the title. Plug the second joystick into the right-hand port.

Two wells stand side by side, the left player's and the right player's, ten cells wide and sixteen deep. Both get the same pieces in the same order, from the same game number. Each well follows the rules of the game alone, on the clock, with one difference: what you score is aimed at your rival.

- **The meter.** Under your well, below your score and your next piece, are ten small cells. Every four points you score fills one. When all ten fill, forty points, an attack is on its way.
- **A glider.** The first two attacks of every three are gliders. A glider lands in a top corner of your rival's well, the corner away from where most of their cells are, and heads diagonally down towards them. When it hits their shapes it usually wrecks them. If it meets nothing, it hits the far wall and becomes a square stuck halfway up: a ledge for the rest of the game. GLIDER! shows under the well it lands in, and the screen turns red, because the glider lands in the top rows.
- **The R-pentomino.** Every third attack is the five-cell R, the piece nobody wants, as your rival's next piece. R NEXT! shows under their well.
- **When attacks land.** An attack lands as its target's turn begins. A glider waits while the falling piece is high up near the corner it would land in, because a cell born on the piece would land the piece at the top. A glider also waits while Life is just about to move. An attack sent while one of the same kind is still waiting is lost.
- **The end.** The first well with a live cell in its top row loses, whatever the scores. WINNER and TOPPED show under the wells, and the screen goes grey. After a moment, either player's fire starts a new duel.

The screen is one colour for both wells: white when either reaches a new level, red when either has a live cell in its top four rows, and otherwise the colour of the higher level.

The two games take turns on the console: one frame to bring a player's game in, two frames of play, then the other player's. Each well moves twenty times a second, which the eye does not see. Life moves a little slower than in the game alone (every 1.2 seconds at first, every 0.8 at the fastest), and a piece settles for a second, because the console works out both wells.

Try the duel in Python first if you like: `python3 sims/duel_play.py`, or `--cpu` to play the computer.

## 18. Known limits

- High scores are not kept when the console is switched off.
- The picture flickers, because each frame draws half the columns: every dot is lit thirty times a second. Stella's phosphor setting smooths it.
- The whole screen is one colour at a time. Red means danger anywhere in the well, or in the duel, in either well.
- It has been tested in a cycle-exact model of the console and in emulators, not yet on a real 2600.

## 19. How it was checked

A Python version of the game is the rule book. The cartridge is played in a cycle-exact model of the console's 6507 and compared with it after every frame: the well, the piece, the score, the counts, the name and the colour. Whenever the cartridge has caught up with its drawing, the picture must match the Python one dot for dot. All 41 ways round of the 13 named shapes are set into the well, and the cartridge names every one. Every frame is exactly 262 lines. The duel is held the same way to a Python duel (`sims/duel_model.py`): both wells, the meters, the attacks, the colour and the winner, after every frame.

The source, the rule book and the checks are at <https://github.com/retroverse-studios/still-life>.

## 20. Credits

The Game of Life is John Horton Conway's, from 1970, brought to the world by Martin Gardner in Scientific American that October. Falling blocks come from Alexey Pajitnov's Tetris, from 1984. Tetris is a trademark of The Tetris Company, which has no connection with this project. The names of the shapes are the Life community's.

A Retroverse Studios project by Michael Borck. The code, the tools that check it and the documents were written with generative AI under his direction.

## 21. Licence

The code and the ROM are under the MIT licence. This manual and the other documents are under CC BY-NC-SA 4.0. Atari is a trademark of its owner, which has no connection with this project.
