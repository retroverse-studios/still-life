"""Find the work that overruns. Plays the cartridge with random pushes and, for
every spell of work that ends after the timer, says what ran in it.

    python3 tests/spells.py [frames] [seed] [mode] [rule]
"""
import random
import sys

from cart import Cart, SL_PLAY, m

SLICE = {"Play": SL_PLAY, "E": 4, "Draw": 5, "Title": 0}
WATCH = {  # name: slice (None: the fixed slice)
    "PlayFrame": 3, "PlayTick": 3, "PlayTock": 3, "PlayDrop": 3, "PlayLock": 3, "PlayGeneration": 3,
    "PlaySettled": 3, "PlayInit": 3, "PlayMove": 3, "PlayRotate": 3, "PlayApply": 3,
    "EngRun": 4, "EClear": 4, "EStep": 4, "ESeed": 4, "EFlood": 4, "EHold": 4, "ENew": 4,
    "EFind": 4, "EGrow": 4, "ECheck": 4, "EMatch": 4, "EKeep": 4,
    "PlayRow": 5, "PlayItem": 5, "PlayNext": 5,
}


class Spells:
    def __init__(self, cart):
        self.c = cart
        self.longest = {}
        self.overruns = []
        self.spare = {}
        mach = cart.m
        sym = cart.sym
        at = {(sym[n], s): n for n, s in WATCH.items()}
        inner = mach.step
        open_ = []
        spell = {"sp": None, "log": []}

        def step():
            pc = mach.pc
            if pc == sym["Work"] and spell["sp"] is None:
                spell["sp"], spell["log"] = mach.sp, []
            key = (pc, mach.e3slice if mach.e3bank is None else None)
            if key in at:
                value, over = mach._timer(mach.clk)
                open_.append((at[key], mach.clk, mach.sp, -1 if over else value))
            inner()
            while open_ and mach.sp > open_[-1][2]:
                name, start, _, left = open_.pop()
                took = mach.clk - start
                self.longest[name] = max(self.longest.get(name, 0), took)
                spell["log"].append((name, took, left))
            if spell["sp"] is not None and mach.sp > spell["sp"]:
                spell["sp"] = None
                if mach._timer(mach.clk)[1] and cart.z("room") == 1:
                    self.overruns.append((cart.n, spell["log"]))
        mach.step = step


def pushes(rng):
    """An endless run of stick positions, as someone playing might hold them."""
    while True:
        what = rng.choice(["", "", "", "L", "R", "U", "D", "F", "F", "LF", "RF", "D"])
        for _ in range(rng.choice([1, 2, 4, 9, 20, 30])):
            yield dict(stick=what.replace("F", ""), fire="F" in what)


def main():
    frames = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    mode = sys.argv[3] if len(sys.argv) > 3 else "clock"
    rule = sys.argv[4] if len(sys.argv) > 4 else "CONWAY"
    c = Cart()
    s = Spells(c)
    c.start(game=seed, mode=mode, rule=rule)
    src = pushes(random.Random(seed))
    for _ in range(frames):
        try:
            c.frame(**next(src))
        except Exception as e:
            print("stopped:", e)
            break
        if c.z("FLAGS") & 1:                 # over: again
            for _ in range(70):
                c.frame()
            c.press(fire=True)
            c.wait_for_room()
        if len(s.overruns) >= 5:
            break
    print("overrun spells:", len(s.overruns))
    for n, log in s.overruns[:5]:
        print(" frame", n, " ".join("%s=%d@%d" % x for x in log))
    print("longest, ticks of 64 cycles:", ", ".join("%s %.0f" % (k, v / 64) for k, v in sorted(s.longest.items(), key=lambda x: -x[1])))
    print("frames", c.n, "not 262:", c.bad_frames[:6], "pieces", c.bcd("PIECES"))


if __name__ == "__main__":
    main()
