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

## Order of work

1. **Python first, as before.** A duel in `sims/`: two games side by side on one clock, the gliders, two players on one keyboard (WASD and the arrows). Play it. Then run the careful player against itself with different meter sizes, to see whether attacks decide games or just annoy.
2. **Measure the cartridge.** Frames per generation now, and the cost of copying a player in and out of zero page.
3. **Draw it.** The two-well picture, drawn by the cartridge, checked dot for dot against the Python picture.
4. **Play it.** The second joystick, both wells on the clock, the gliders, the winner.
5. **Test it** the way the one-player game is tested: the cartridge against the Python duel after every frame.

## Later

- **The console as the second player**, as B3/S23's duel has. The careful player used for the screenshots tries every landing and runs Life on each, which is too slow for the 6507. It would need a cheaper rule of thumb.

## Questions for Michael

1. Is clock only right for the duel?
2. Is the half-size next piece enough, or should it go?
