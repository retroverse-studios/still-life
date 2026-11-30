"""Hold the cartridge's duel to the Python duel, frame for frame.

Plays the cartridge in the kit's cycle-exact 6507 with random pushes on both
sticks, and sims/duel_model.py with the same pushes. Each frame one player's
game moves (the left on even frames, the right on odd): the cartridge's
D_PlayTick says which, by the RAM bank in play, and the model's game for that
player moves with it. After every frame both games must match: the well, the
piece, the score, the counts. The player in play is read from zero page, the
other from its RAM bank. Whenever both have caught up with their drawing, the
two wells must match the Python picture dot for dot.

    python3 tests/test_duel_cart.py [frames per run]

Attacks are made to happen: a run gives the left player's meter 39 points at
frame 150, and at frame 400 sends a glider to the right well and the R to
the left. Every frame of play the colour must match too, and when the duel
ends, the words under both wells.
"""
import random
import sys

from cart import Cart, m, PICE, ROOT
import os
sys.path.insert(0, os.path.join(ROOT, "sims"))
import duel_model as dm                                    # noqa: E402
from duel_screen import render as duel_render              # noqa: E402
from spells import pushes                                  # noqa: E402

SL_DPLAY = 6
CTX_AT = 0x300
ROWS = 80
DSTATE1 = None                                             # set from the symbols
COLUP0 = 6


class DuelCart(Cart):
    def __init__(self):
        super().__init__()
        self.mover = None               # who moved in the last frame: 0, 1 or None
        tick = self.sym["D_PlayTick"]
        step = self.m.step
        mach = self.m
        wbank = (self.sym["pSL"] + 1) & 0x7F

        def watched():
            if mach.pc == tick and mach.e3slice == SL_DPLAY and mach.e3bank is None:
                self.mover = mach.ram[wbank] - 1
            step()
        self.m.step = watched

    def frame(self, stick="", fire=False, reset=False, select=False, stick1="", fire1=False):
        self.mover = None
        lines = self.run.frame(stick=stick, fire=fire, reset=reset, select=select, stick1=stick1, fire1=fire1)
        if lines != 262:
            self.bad_frames.append((self.n, lines))
        self.n += 1

    def start_duel(self, game, rule="CONWAY"):
        self.m.ram[self.sym["GMODE"] & 0x7F] = 0
        self.m.ram[self.sym["GRULE"] & 0x7F] = m.RULE_NAMES.index(rule)
        digits = int(str(game), 16)
        self.m.ram[self.sym["GNUM"] & 0x7F] = digits & 255
        self.m.ram[(self.sym["GNUM"] + 1) & 0x7F] = digits >> 8
        self.m.ram[(self.sym["pSH"] + 1) & 0x7F] = 1               # GPLAY: two players
        self.press(fire=True)
        for _ in range(60):
            if self.z("room") == 2 and not self.z("clearing") and self.z("pDH", 1) == 0:
                break
            self.frame()
        assert self.z("room") == 2

    # ---- reading a player's game, wherever it is
    def active(self):
        return self.z("pSL", 1) - 1

    def zz(self, player, name, i=0):
        if player == self.active():
            return self.z(name, i)
        off = (self.sym[name] + i) - self.sym["LFSR"]
        return self.m.e3ram[player + 1][CTX_AT + off]

    def set_zz(self, player, name, value, i=0):
        if player == self.active():
            self.m.ram[(self.sym[name] + i) & 0x7F] = value
        else:
            self.m.e3ram[player + 1][CTX_AT + (self.sym[name] + i) - self.sym["LFSR"]] = value

    def dstate(self):
        return self.z("pDH", 1)

    def set_dstate(self, v):
        self.m.ram[(self.sym["pDH"] + 1) & 0x7F] = v

    def cells_of(self, player):
        out = set()
        for y in range(dm.H2):
            v = self.zz(player, "LL", y) | self.zz(player, "LH", y) << 8
            out |= {(x, y) for x in range(dm.W2) if v >> x & 1}
        return out

    def bcd_of(self, player, name, n=2):
        return int("".join("%02X" % self.zz(player, name, i) for i in range(n - 1, -1, -1)))

    def idle_of(self, player):
        return (self.zz(player, "JOB") == 0 and not any(self.zz(player, "DIRTY", i) for i in range(3))
                and not self.zz(player, "TDIRTY") and not self.zz(player, "TDIRTY", 1))

    def differences_of(self, player, g, d):
        bad = []

        def check(what, cart, model):
            if cart != model:
                bad.append((player, what, cart, model))
        check("cells", self.cells_of(player), g.cells)
        piece = None if self.zz(player, "PIECE") == 0xFF else PICE[self.zz(player, "PIECE")]
        check("piece", piece, g.piece)
        if g.piece:
            check("place", tuple(self.zz(player, n) for n in ("ROT", "PX", "PY")), (g.rot, g.px, g.py))
        check("next", PICE[self.zz(player, "NEXT")], g.next)
        check("score", self.bcd_of(player, "SCORE", 3), g.score)
        check("pieces", self.bcd_of(player, "PIECES"), g.pieces)
        check("gens", self.bcd_of(player, "GENS"), g.gens)
        check("over", bool(self.zz(player, "FLAGS") & 1), g.over)
        if not g.over and d.winner is None:
            check("settle", self.zz(player, "SETTLE"), g.settle)
        check("meter", self.zz(player, "LL", 16), d.meter[player])
        check("sent", self.zz(player, "LL", 17) & 0x7F, d.sent[player])
        warn = self.zz(player, "LH", 16)
        check("warn", (warn & 0x7F, "R NEXT!" if warn & 0x80 else "GLIDER!" if warn else ""),
              (d.warn[player], d.warning[player]))
        ds = self.dstate()
        check("glider waiting", bool(ds & (4 << player)), d.pend_glider[player])
        check("R waiting", bool(ds & (16 << player)), d.pend_r[player])
        check("topped out", bool(ds & (1 << player)), d.winner == 1 - player)
        return bad

    def screen(self):
        lit = self.picture()
        return [[1 if (x, y) in lit else 0 for x in range(96)] for y in range(ROWS)]


def stick_input(push):
    s = push["stick"]
    return dict(left="L" in s, right="R" in s, rotate=push["fire"], soft="D" in s,
                hard="U" in s and "L" not in s and "R" not in s)


def run(c, game, rule, frames, results):
    c.start_duel(game, rule)
    d = dm.Duel(game, rule)
    src = [pushes(random.Random(game * 7 + k)) for k in (0, 1)]
    looks = colours = 0
    end = None
    was = c.active()
    for f in range(frames):
        if f == 150:                                   # the left player's meter, one point short
            c.set_zz(0, "LL", 39, 16)
            c.set_zz(0, "TDIRTY", c.zz(0, "TDIRTY", 1) | 0x08, 1)   # and its line drawn again
            d.meter[0] = 39
        if f == 400:                                   # a glider for the right, the R for the left
            c.set_dstate(c.dstate() | 0x08 | 0x10)
            d.pend_glider[1] = d.pend_r[0] = True
        p = [next(src[0]), next(src[1])]
        before = d.colour()
        c.frame(stick=p[0]["stick"], fire=p[0]["fire"], stick1=p[1]["stick"], fire1=p[1]["fire"])
        bad = []
        if c.mover is not None:
            if c.m.tia[COLUP0] != before:
                bad.append(("colour", "$%02X" % c.m.tia[COLUP0], "$%02X" % before))
            colours += 1
            d.tick(c.mover, stick_input(p[c.mover]))
        if c.active() != was:                          # a turn began: attacks land
            was = c.active()
            d.turn_start(was)
        bad += c.differences_of(0, d.games[0], d) + c.differences_of(1, d.games[1], d)
        if not bad and all(c.idle_of(i) for i in (0, 1)) and (d.over or not any(g.settle for g in d.games)):
            want, got = duel_render(d), c.screen()
            if d.over and end is None:
                end = f
            if want != got:
                if not d.over or f - end > 200:        # the end's words take a turn each to appear
                    dots = [(x, y) for y in range(ROWS) for x in range(96) if want[y][x] != got[y][x]]
                    bad = [("picture", len(dots), dots[:10])]
            else:
                looks += 1
                if d.over:
                    break
        if bad:
            results.append((False, f"duel {rule} game {game}: frame {f} differs: {bad[:3]}"))
            return
    landed = [len(x) for x in d.landed]
    results.append((d.over, f"duel {rule} game {game}: {f + 1} frames match, {looks} pictures and {colours} colours "
                    f"compared, attacks landed {landed}, winner {'none' if d.winner is None else 'left right'.split()[d.winner]}, "
                    f"scores {[g.score for g in d.games]}"))


def main():
    frames = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    results = []
    c = DuelCart()
    for game, rule in ((1, "CONWAY"), (42, "MAZE"), (7, "CITIES")):
        run(c, game, rule, frames, results)
        print(results[-1][1], flush=True)
        c.press(select=True)
        c.frames(30)
    c.finish(results)
    from labtest import report
    report(results)


if __name__ == "__main__":
    main()
