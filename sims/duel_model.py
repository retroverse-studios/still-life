"""Still Life for two: the rule book for the duel. No window, no floats.

Two games side by side, each in a well of 10 by 16, on one clock, with the
same pieces in the same order. Points fill a meter under each well. Each
time a player's meter fills, an attack goes to the rival: a glider that
appears near the top of their well, and every third time an R-pentomino as
their next piece instead. The first well with a live cell in the top row
loses. The plan is docs/two-player-plan.md.

The numbers here are a first guess, for playing and for duel_experiment.py
to test. Nothing on the cartridge follows this yet.
"""
from still_life_model import (Game, PIECES, LEVELS, LEVEL_COLOUR, FLASH_COLOUR, DANGER_COLOUR,
                              OVER_COLOUR, DANGER_ROWS, FALL, step, still_lifes, _cells)

W2, H2 = 10, 16              # each well
# The cartridge takes turns: a frame to bring one player's game in, two frames
# of play, then the other's (TURN). So each game moves twenty times a second,
# and a duel game counts in ticks of three frames. These keep the pieces'
# speed as in the game alone, and give Life the time the cartridge needs.
TURN = ("in", 0, 0, "in", 1, 1)          # the six frames of a round: who plays, if anyone
DUEL_SPEEDS = dict(fall=[max(3, f // 3) for f in FALL],
                   gen=[max(16, 24 - n) for n in range(LEVELS)],
                   soft=1, settle={"clock": 20, "land": 20}, repeat_delay=4, repeat_every=1)
GLIDER_POINTS = 40           # points that fill the meter once
R_EVERY = 3                  # every third attack is an R-pentomino as the rival's next piece
GLIDER_ROW = 1               # the top of the glider's three rows. Row 0 would end the game
WARN_TICKS = 30              # how long the warning shows under the well: a second and a half
GLIDER_WAIT = 5              # a glider waits until the rival's falling piece is down to this row
                             # or a column clear of the glider's corner,
GLIDER_SAFE = 10             # and Life's next move is at least this many ticks away (the cartridge
                             # works the next generation out again with the glider in it)
R_INDEX = 8                  # the R-pentomino's number among the pieces
DOWN_RIGHT = _cells(".#.", "..#", "###")
DOWN_LEFT = _cells(".#.", "#..", "###")


class Duel:
    """Call frame() sixty times a second with what each stick is doing. As on
    the cartridge, the players take turns (TURN). tick() moves one player's
    game, for the tests, which follow the cartridge's own frames."""

    def __init__(self, seed=1, rule="CONWAY", glider_points=GLIDER_POINTS, r_every=R_EVERY,
                 glider_row=GLIDER_ROW, ends=True):
        self.seed, self.rule, self.ends = seed, rule, ends
        self.glider_points, self.r_every, self.glider_row = glider_points, r_every, glider_row
        self.games = [Game(seed, "clock", rule, w=W2, h=H2, speeds=DUEL_SPEEDS) for _ in range(2)]
        self.meter = [0, 0]              # points towards the next attack
        self.sent = [0, 0]               # attacks each player has sent, counted round R_EVERY
        self.pend_glider = [False, False]   # a glider waiting to land in each well
        self.pend_r = [False, False]        # an R-pentomino waiting to be someone's next piece
        self.landed = [[], []]           # (frame, kind) of every attack that landed, for the record
        self.warning = ["", ""]          # what shows under each well instead of the meter
        self.warn = [0, 0]               # frames the warning has left
        self.winner = None               # 0, 1 or "draw" once it is over
        self.frames = 0
        self._score = [0, 0]

    @property
    def over(self):
        return self.winner is not None

    def frame(self, p1=None, p2=None):
        """One frame. p1 and p2 are what each stick is doing, or a function of
        the player's game that says, called only for the player who moves."""
        i = TURN[self.frames % len(TURN)]
        self.frames += 1
        if i == "in":
            self.turn_start(TURN[self.frames % len(TURN)])
            return
        push = (p1, p2)[i]
        if callable(push):
            push = push(self.games[i])
        self.tick(i, push)

    def turn_start(self, i):
        """Player i's turn begins: an attack waiting for their well lands, if it can."""
        if not self.over:
            self._deliver(i)

    def tick(self, i, push=None):
        """Player i's turn moves on by one tick: the warning under the well
        runs down, the game moves, and the points scored fill the meter. In
        that order, as on the cartridge. The first to top out loses."""
        if self.over:
            return
        g = self.games[i]
        if self.warn[i]:
            self.warn[i] -= 1
            if not self.warn[i]:
                self.warning[i] = ""
        g.frame(**(push or {}))
        self.meter[i] += g.score - self._score[i]
        self._score[i] = g.score
        while self.glider_points and self.meter[i] >= self.glider_points:
            self.meter[i] -= self.glider_points
            self.sent[i] = (self.sent[i] + 1) % self.r_every
            if self.sent[i] == 0:
                self.pend_r[1 - i] = True
            else:
                self.pend_glider[1 - i] = True
        if g.over and self.ends:
            self.winner = 1 - i

    # --- attacks

    def glider_cells(self, i):
        """Where a glider would go in well i: in the top corner away from the
        side with more live cells, heading down towards them."""
        g = self.games[i]
        left = sum(1 for x, _ in g.cells if x < W2 // 2)
        right = len(g.cells) - left
        if right >= left:
            shape, x0 = DOWN_RIGHT, 0
        else:
            shape, x0 = DOWN_LEFT, W2 - 3
        return {(x + x0, y + self.glider_row) for x, y in shape}

    def _deliver(self, i):
        g = self.games[i]
        if g.over:
            return
        if self.pend_r[i]:
            self.pend_r[i] = False
            g.next = "R"
            self._landed(i, "R", "R NEXT!")
        # A glider waits while the piece is near it at the top, where a birth on the
        # piece would land it there, and while Life's next move is close.
        if self.pend_glider[i] and g.piece and g.gen[g.level] - g._gen >= GLIDER_SAFE:
            cells = self.glider_cells(i)
            xs = [x for x, _ in g.piece_cells()]
            clear = min(xs) >= 4 if min(x for x, _ in cells) == 0 else max(xs) <= W2 - 5
            if not (g.py >= GLIDER_WAIT or clear):
                return
            self.pend_glider[i] = False
            g.cells |= cells
            holds = still_lifes(g.cells, g.rule, g.w, g.h)
            g.holding = set().union(*holds) if holds else set()
            self._landed(i, "glider", "GLIDER!")

    def _landed(self, i, kind, words):
        self.landed[i].append((self.frames, kind))
        self.warning[i], self.warn[i] = words, WARN_TICKS

    # --- the picture's colour: one for the whole screen

    def colour(self):
        if self.over:
            return OVER_COLOUR
        flash = [g.colour() == FLASH_COLOUR for g in self.games]
        if any(flash):
            return FLASH_COLOUR
        if any(y < DANGER_ROWS for g in self.games for _, y in g.cells):
            return DANGER_COLOUR
        return LEVEL_COLOUR[max(g.level for g in self.games)]


# ---------------------------------------------------------------- a player

def height(g, cells):
    return g.h - min(y for _, y in cells) if cells else 0


def choose(g):
    """Where to put the falling piece: (rot, px). Tries every landing, runs one
    generation on it, and keeps the most cells holding for the least height."""
    best, where = None, (g.rot, g.px)
    for rot in range(len(PIECES[g.piece])):
        for px in range(-2, g.w):
            if not g._fits(rot, px, g.py):
                continue
            py = g.py
            while g._fits(rot, px, py + 1):
                py += 1
            cells = g.cells | {(x + px, y + py) for x, y in PIECES[g.piece][rot]}
            nxt = step(cells, g.rule, g.w, g.h)
            holds = still_lifes(nxt, g.rule, g.w, g.h)
            hold = set().union(*holds) if holds else set()
            key = len(hold) - 3 * height(g, nxt) - (len(nxt) - len(hold))
            if best is None or key > best:
                best, where = key, (rot, px)
    return where


class Careful:
    """The computer as a player. It looks one piece ahead, as the screenshot
    player does, and presses a button every `pace` frames, so a larger pace is
    a slower, weaker player."""

    def __init__(self, pace=6, drop=True):
        self.pace, self.wait, self.target, self.count, self.down = pace, 0, None, -1, False
        self.drop = drop                  # False: let the piece fall by itself once it is in place

    def push(self, g):
        none = dict(left=False, right=False, rotate=False, soft=False, hard=False)
        if g.over or g.settle or g.piece is None:
            self.target = None
            return none
        if self.target is None or self.count != g.pieces:
            self.target, self.count = choose(g), g.pieces
        if self.down:                         # let go between presses
            self.down = False
            return none
        if self.wait:
            self.wait -= 1
            return none
        self.wait, self.down = self.pace, True
        rot, px = self.target
        if g.rot != rot:
            return dict(none, rotate=True)
        if g.px != px:
            return dict(none, left=g.px > px, right=g.px < px)
        return dict(none, hard=self.drop)
