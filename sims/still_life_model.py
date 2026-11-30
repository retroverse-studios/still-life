"""Still Life: the rule book.

A falling block game where landed cells obey a rule of Conway's family.
This file has the rules and nothing else: no window, no clock, no floats.
It moves one frame at a time, 60 to a second, and the cartridge must match
it frame for frame (tests/test_game.py).

Everything a player might want to tune is a constant near the top. The
cartridge's tables are made from these constants by tools/make_tables.py.
"""

W, H = 12, 18            # the well, in cells
FPS = 60

# Speed. A level is ten pieces, and the speed stops rising at the last level.
LEVELS = 12
FALL = [max(8, 40 - 3 * n) for n in range(LEVELS)]      # frames between falls
GEN = [max(20, 60 - 4 * n) for n in range(LEVELS)]      # frames between generations, clock mode
SOFT_FRAMES = 3                                         # frames between falls with the stick down
REPEAT_DELAY, REPEAT_EVERY = 12, 4                      # left and right, held

# When a piece lands, the game waits this many frames before the next one.
# The cartridge works the well out in that time.
SETTLE = {"clock": 30, "land": 45}
LAND_AT = 30             # land mode: Life moves when this many frames are left
SPEEDS = dict(fall=FALL, gen=GEN, soft=SOFT_FRAMES, settle=SETTLE, repeat_delay=REPEAT_DELAY,
              repeat_every=REPEAT_EVERY)    # the one-player game's, in frames

MODES = ("clock", "land")

# Born with these counts of neighbours, stays alive with these.
RULES = {
    "CONWAY": ((3,), (2, 3)),                           # B3/S23
    "MAZE": ((3,), (1, 2, 3, 4, 5)),                    # B3/S12345
    "CITIES": ((4, 5, 6, 7, 8), (2, 3, 4, 5)),          # B45678/S2345, "walled cities"
}
RULE_NAMES = list(RULES)
SCORE_MAX = 999999

# The picture's colour, as the 2600's NTSC colour byte. The whole picture is
# one colour at a time: each level has its own, as the palette changes in
# other falling block games. It flashes white as a landing raises the level,
# turns red when a live cell is in the top DANGER_ROWS rows, and grey when
# the game is over. Red and grey are kept out of the levels' colours.
LEVEL_COLOUR = [0xCA, 0x9A, 0x2A, 0xBA, 0x6A, 0x1C, 0x8C, 0xDA, 0x5A, 0xAC, 0xEA, 0x7C]
TITLE_COLOUR = LEVEL_COLOUR[0]
FLASH_COLOUR = 0x0E                                              # white
DANGER_COLOUR = 0x48                                             # red
OVER_COLOUR = 0x08                                               # grey
DANGER_ROWS = 4
assert not {FLASH_COLOUR, DANGER_COLOUR, OVER_COLOUR} & set(LEVEL_COLOUR)


def step(cells, rule="CONWAY", w=W, h=H):
    """One generation inside a well w by h. The walls and floor are dead."""
    born, stay = RULES[rule]
    n = {}
    for (x, y) in cells:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx or dy:
                    c = (x + dx, y + dy)
                    n[c] = n.get(c, 0) + 1
    out = {c for c, k in n.items()
           if k in (stay if c in cells else born) and 0 <= c[0] < w and 0 <= c[1] < h}
    if 0 in stay:
        out |= {c for c in cells if c not in n}
    return out


# ---------------------------------------------------------------- pieces

def _norm(cells):
    mx = min(x for x, y in cells)
    my = min(y for x, y in cells)
    return tuple(sorted((x - mx, y - my) for x, y in cells))


def _rotations(cells):
    """The piece turned a quarter at a time, until it comes round again."""
    out = []
    cur = _norm(cells)
    while cur not in out:
        out.append(cur)
        cur = _norm([(-y, x) for x, y in cur])
    return out


_BASE = {
    "O": [(0, 0), (1, 0), (0, 1), (1, 1)],
    "I": [(0, 0), (1, 0), (2, 0), (3, 0)],
    "L": [(0, 0), (0, 1), (0, 2), (1, 2)],
    "J": [(1, 0), (1, 1), (1, 2), (0, 2)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
    "T": [(0, 0), (1, 0), (2, 0), (1, 1)],
    "3": [(0, 0), (1, 0), (2, 0)],                      # three in a row: a blinker
    "R": [(1, 0), (2, 0), (0, 1), (1, 1), (1, 2)],      # the R-pentomino
}
PIECES = {name: _rotations(cells) for name, cells in _BASE.items()}
PIECE_ORDER = list(_BASE)

# Which piece comes next is five bits of a shift register looked up here.
# Each four-cell piece has 4 places in 32, the blinker 3, the R-pentomino 1.
PIECE_TABLE = [p for p in "OILJSZT" for _ in range(4)] + ["3"] * 3 + ["R"]
assert len(PIECE_TABLE) == 32


def lfsr_next(s):
    """A 16-bit shift register (Galois, taps $B400)."""
    low = s & 1
    s >>= 1
    if low:
        s ^= 0xB400
    return s


def seed_state(number):
    """Game number to register: the cartridge keeps the number in decimal
    digits, four bits each, and starts the register from those bits."""
    return int(str(number), 16) & 0xFFFF or 1


# ------------------------------------------------------- shapes that hold

def components(cells):
    """Groups of cells near enough to affect each other (within two cells)."""
    todo = set(cells)
    out = []
    for start in sorted(cells, key=lambda c: (c[1], c[0])):      # top first, then left
        if start not in todo:
            continue
        todo.remove(start)
        comp = {start}
        stack = [start]
        while stack:
            x, y = stack.pop()
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    n = (x + dx, y + dy)
                    if n in todo:
                        todo.remove(n)
                        comp.add(n)
                        stack.append(n)
        out.append(frozenset(comp))
    return out


def still_lifes(cells, rule="CONWAY", w=W, h=H):
    """The groups that the next generation leaves exactly as they are."""
    nxt = step(cells, rule, w, h)
    out = []
    for comp in components(cells):
        hood = {(x + dx, y + dy) for (x, y) in comp for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        if {c for c in hood if c in nxt} == set(comp):
            out.append(comp)
    return out


def orientations(cells):
    """Every way round a shape can be, turned or flipped."""
    forms = set()
    cur = list(cells)
    for _ in range(4):
        cur = [(-y, x) for x, y in cur]
        forms.add(_norm(cur))
        forms.add(_norm([(-x, y) for x, y in cur]))
    return sorted(forms)


def canonical(cells):
    """One form for a shape however it is turned or flipped."""
    return orientations(cells)[0]


def _cells(*rows):
    return [(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "#"]


SHAPES = [                                   # the shapes the game knows by name
    ("BLOCK", _cells("##", "##")),
    ("BEEHIVE", _cells(".##.", "#..#", ".##.")),
    ("LOAF", _cells(".##.", "#..#", ".#.#", "..#.")),
    ("BOAT", _cells("##.", "#.#", ".#.")),
    ("TUB", _cells(".#.", "#.#", ".#.")),
    ("SHIP", _cells("##.", "#.#", ".##")),
    ("POND", _cells(".##.", "#..#", "#..#", ".##.")),
    ("BARGE", _cells(".#..", "#.#.", ".#.#", "..#.")),
    ("LONG BOAT", _cells("##..", "#.#.", ".#.#", "..#.")),
    ("SNAKE", _cells("##.#", "#.##")),
    ("CARRIER", _cells("##..", "#..#", "..##")),
    ("EATER", _cells("##..", "#.#.", "..#.", "..##")),
    ("MANGO", _cells(".##..", "#..#.", ".#..#", "..##.")),
]
NAMES = {canonical(cells): name for name, cells in SHAPES}


# ------------------------------------------------------------------ game

class Game:
    """One game. Call frame() sixty times a second with what the stick is doing."""

    def __init__(self, seed=1, mode="clock", rule="CONWAY", held=(), w=W, h=H, speeds=None):
        assert mode in MODES and rule in RULES
        self.w, self.h = w, h       # the well; the cartridge's one-player well is W by H
        sp = dict(SPEEDS, **(speeds or {}))   # frames, or the duel's ticks: see SPEEDS
        self.fall, self.gen, self.soft = sp["fall"], sp["gen"], sp["soft"]
        self.settle_for, self.rep_delay, self.rep_every = sp["settle"], sp["repeat_delay"], sp["repeat_every"]
        self.seed = seed
        self.mode = mode
        self.rule = rule
        self.lfsr = seed_state(seed)
        self.cells = set()          # live cells that have landed
        self.holding = set()        # those that sit in a shape that holds
        self._known = set()         # those that held when the last piece settled
        self.score = 0
        self.gain = 0               # what the last landing scored
        self.pieces = 0             # pieces landed
        self.gens = 0
        self.over = False
        self.name = ""              # the last known shape the player made
        self.settle = 0             # frames until the next piece
        self.landed = 0             # a count of events, for the sounds
        self._fall = 0
        self._gen = 0
        self._held = {"left": 0, "right": 0}
        # A button already down when the game starts does nothing until let go.
        self._was = {"rotate": "rotate" in held, "hard": "hard" in held}
        self.next = self._pick()
        self._spawn()

    # --- what the screen needs

    @property
    def level(self):
        return min(self.pieces // 10, LEVELS - 1)

    def piece_cells(self):
        if self.piece is None:
            return set()
        return {(x + self.px, y + self.py) for x, y in PIECES[self.piece][self.rot]}

    def colour(self):
        """The colour byte the picture is drawn in."""
        if self.over:
            return OVER_COLOUR
        raised = self.pieces % 10 == 0 and 1 <= self.pieces // 10 < LEVELS
        if self.settle and raised and self.settle >> 2 & 1:
            return FLASH_COLOUR
        if any(y < DANGER_ROWS for _, y in self.cells):
            return DANGER_COLOUR
        return LEVEL_COLOUR[self.level]

    # --- pieces

    def _pick(self):
        for _ in range(8):
            self.lfsr = lfsr_next(self.lfsr)
        return PIECE_TABLE[self.lfsr & 31]

    def _fits(self, rot, px, py):
        for x, y in PIECES[self.piece][rot]:
            cx, cy = x + px, y + py
            if not (0 <= cx < self.w and cy < self.h) or (cx, cy) in self.cells:
                return False
        return True

    def _spawn(self):
        self.piece = self.next
        self.next = self._pick()
        self.rot = 0
        width = max(x for x, y in PIECES[self.piece][0]) + 1
        self.px = (self.w - width) // 2
        self.py = 0
        self._fall = 0
        if not self._fits(self.rot, self.px, self.py):
            self.piece = None
            self.over = True

    def _rotate(self):
        rot = (self.rot + 1) % len(PIECES[self.piece])
        for nudge in (0, -1, 1, -2):          # try a step sideways if a wall is in the way
            if self._fits(rot, self.px + nudge, self.py):
                self.rot, self.px = rot, self.px + nudge
                return

    def _move(self, dx):
        if self._fits(self.rot, self.px + dx, self.py):
            self.px += dx

    # --- landing, Life and the score

    def _holds(self):
        return still_lifes(self.cells, self.rule, self.w, self.h)

    def _lock(self):
        self.cells |= self.piece_cells()
        self.piece = None
        self.pieces = (self.pieces + 1) % 1000
        self.settle = self.settle_for[self.mode]
        self.landed += 1

    def _life(self):
        self.cells = step(self.cells, self.rule, self.w, self.h)
        self.gens = (self.gens + 1) % 10000

    def _settled(self):
        holds = self._holds()
        self.holding = set().union(*holds) if holds else set()
        self.gain = len(self.holding)
        self.score = min(self.score + self.gain, SCORE_MAX)
        for group in holds:                            # top first, then left
            if not group & self._known and canonical(group) in NAMES:
                self.name = NAMES[canonical(group)]
                break
        self._known = set(self.holding)
        if any(y == 0 for x, y in self.cells):
            self.over = True
        else:
            self._spawn()

    def _generation(self):
        self._life()
        holds = self._holds()
        self.holding = set().union(*holds) if holds else set()
        if any(y == 0 for x, y in self.cells):
            self.over = True
            return
        # Something was born where the falling piece is. The piece lands there.
        if self.piece_cells() & self.cells:
            self._lock()

    # --- one frame

    def frame(self, left=False, right=False, rotate=False, soft=False, hard=False):
        if self.over:
            return
        if self.settle:
            self._held = {"left": 0, "right": 0}
            self._was = {"rotate": rotate, "hard": hard}
            self.settle -= 1
            if self.mode == "land" and self.settle == LAND_AT:
                self._life()
            if self.settle == 0:
                self._settled()
            return
        for name, down, dx in (("left", left, -1), ("right", right, 1)):
            if down:
                t = self._held[name]
                if t == 0 or t == self.rep_delay:
                    self._move(dx)
                self._held[name] = t + 1 if t + 1 < self.rep_delay + self.rep_every else self.rep_delay
            else:
                self._held[name] = 0
        if rotate and not self._was["rotate"]:
            self._rotate()
        self._was["rotate"] = rotate
        if hard and not self._was["hard"]:
            while self._fits(self.rot, self.px, self.py + 1):
                self.py += 1
            self._was["hard"] = True
            self._lock()
            return
        self._was["hard"] = hard

        if self.mode == "clock":
            self._gen += 1
            if self._gen >= self.gen[self.level]:
                self._gen = 0
                self._generation()
                if self.over or self.piece is None:
                    return

        self._fall += 1
        wait = self.soft if soft else self.fall[self.level]
        if self._fall >= wait:
            self._fall = 0
            if self._fits(self.rot, self.px, self.py + 1):
                self.py += 1
            else:
                self._lock()
