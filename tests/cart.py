"""Drive the cartridge in the kit's cycle-exact 6507, and read it back."""
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab                                    # noqa: E402
import still_life_model as m                               # noqa: E402
from still_life_screen import render, save_png             # noqa: E402

ROM = os.path.join(ROOT, "build", "still-life.bin")
SYM = os.path.join(ROOT, "build", "still-life.sym")
PL_N, PL_U, PL_S, PL_K = 0, 36, 72, 108
SL_PLAY = 3
PICE = m.PIECE_ORDER


class Cart(Lab):
    def __init__(self):
        super().__init__(ROM, SYM)
        self.ticked = False             # did the last frame move the game on?
        step = self.m.step
        tick = self.sym["PlayTick"]
        m_ = self.m

        def watched():
            if m_.pc == tick and m_.e3slice == SL_PLAY and m_.e3bank is None:
                self.ticked = True
            step()
        self.m.step = watched
        self.frames(30)             # past the title being drawn

    def frame(self, *a, **k):
        self.ticked = False
        super().frame(*a, **k)

    # ---- reading
    def plane(self, base):
        ram = self.m.e3ram[1]
        out = set()
        for y in range(m.H):
            v = ram[base + 2 * y] | ram[base + 2 * y + 1] << 8
            out |= {(x, y) for x in range(m.W) if v >> x & 1}
        return out

    def cells(self):
        out = set()
        for y in range(m.H):
            v = self.z("LL", y) | self.z("LH", y) << 8
            out |= {(x, y) for x in range(m.W) if v >> x & 1}
        return out

    def bcd(self, name, n=2):
        return int("".join("%02X" % self.z(name, i) for i in range(n - 1, -1, -1)))

    def idle(self):
        """The engine done and the screen up to date."""
        return (self.z("JOB") == 0 and not any(self.z("DIRTY", i) for i in range(3))
                and not self.z("TDIRTY") and not self.z("TDIRTY", 1))

    def screen(self):
        return [[1 if (x, y) in lit else 0 for x in range(96)] for lit in [self.picture()] for y in range(80)]

    def poke_cells(self, cells):
        """Put cells straight into the well, and have every row drawn again."""
        for y in range(m.H):
            v = sum(1 << x for x in range(m.W) if (x, y) in cells)
            self.m.ram[(self.sym["LL"] + y) & 0x7F] = v & 255
            self.m.ram[(self.sym["LH"] + y) & 0x7F] = v >> 8
        for i, v in enumerate((0xFF, 0xFF, 0x03)):
            self.m.ram[(self.sym["DIRTY"] + i) & 0x7F] = v

    # ---- driving
    def start(self, game=1, mode="clock", rule="CONWAY", poke=True):
        """From the title: set the settings, press fire, wait for the room."""
        if poke:
            self.m.ram[self.sym["GMODE"] & 0x7F] = m.MODES.index(mode)
            self.m.ram[self.sym["GRULE"] & 0x7F] = m.RULE_NAMES.index(rule)
            digits = int(str(game), 16)
            self.m.ram[self.sym["GNUM"] & 0x7F] = digits & 255
            self.m.ram[(self.sym["GNUM"] + 1) & 0x7F] = digits >> 8
        self.press(fire=True)
        return self.wait_for_room()

    def wait_for_room(self):
        for _ in range(40):
            if self.z("room") == 1 and not self.z("clearing"):
                break
            self.frame()
        assert self.z("room") == 1 and not self.z("clearing")

    def differences(self, g):
        """What differs between the cartridge and the model now: [] if nothing."""
        bad = []

        def check(what, cart, model):
            if cart != model:
                bad.append((what, cart, model))
        check("cells", self.cells(), g.cells)
        piece = None if self.z("PIECE") == 0xFF else PICE[self.z("PIECE")]
        check("piece", piece, g.piece)
        if g.piece:
            check("place", (self.z("ROT"), self.z("PX"), self.z("PY")), (g.rot, g.px, g.py))
        check("next", PICE[self.z("NEXT")], g.next)
        check("score", self.bcd("SCORE", 3), g.score)
        check("pieces", self.bcd("PIECES"), g.pieces)
        check("gens", self.bcd("GENS"), g.gens)
        check("over", bool(self.z("FLAGS") & 1), g.over)
        if not g.over:
            check("settle", self.z("SETTLE"), g.settle)
        if not g.settle:
            name = ([""] + [n for n, _ in m.SHAPES])[self.z("PNAME")]
            check("name", name, g.name)
            check("gain", self.z("GAIN"), g.gain)
        return bad

    def shown(self, g):
        """With the cartridge idle: the holding cells and the picture."""
        bad = []
        if self.plane(PL_S) & self.cells() != g.holding:
            bad.append(("holding", sorted(self.plane(PL_S) & self.cells()), sorted(g.holding)))
        want, got = render(g), self.screen()
        if want != got:
            dots = [(x, y) for y in range(80) for x in range(96) if want[y][x] != got[y][x]]
            bad.append(("picture", len(dots), dots[:12]))
        return bad
