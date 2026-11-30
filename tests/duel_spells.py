"""The duel's overrun finder: spells.py for the duel's slices.

    python3 tests/duel_spells.py [frames] [game] [rule]
"""
import random
import sys

import spells
from spells import Spells, pushes
from test_duel_cart import DuelCart

NAMES = ["PlayFrame", "PlayTick", "PlayTock", "PlayDrop", "PlayLock", "PlayGeneration", "PlaySettled",
         "PlayMove", "PlayRotate", "PlayApply", "PlayColour", "DuelInput"]
ENGINE = ["EngRun", "EClear", "EStep", "ESeed", "EFlood", "EHold", "ENew", "EFind", "EGrow", "ECheck",
          "EMatch", "EKeep"]
DRAW = ["PlayRow", "PlayItem", "PlayNext"]


def main():
    frames = int(sys.argv[1]) if len(sys.argv) > 1 else 1200
    game = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    rule = sys.argv[3] if len(sys.argv) > 3 else "CONWAY"
    spells.WATCH = {**{"D_" + n: 6 for n in NAMES}, **{"D_" + n: 7 for n in ENGINE},
                    **{"D_" + n: 8 for n in DRAW}, "DuelLoad": None, "DuelSave": None}
    c = DuelCart()
    s = Spells(c)
    c.start_duel(game, rule)
    room = c.z

    def z(name, i=0):                      # Spells counts overruns in room 1: count the duel's too
        v = room(name, i)
        return 1 if name == "room" and v == 2 else v
    c.z = z
    src = [pushes(random.Random(game)), pushes(random.Random(game + 99))]
    duels = 1
    for f in range(frames):
        ds = c.dstate()
        if f % 120 == 60 and not ds & 0x83:         # attacks for both, all the time
            c.set_dstate(ds | 0x3C)
        if ds & 3 and room("room") == 2:           # over: both press fire until a new duel starts
            c.frame(fire=True, fire1=True)
            if c.dstate() & 0x80:
                duels += 1
            continue
        p = [next(src[0]), next(src[1])]
        c.frame(stick=p[0]["stick"], fire=p[0]["fire"], stick1=p[1]["stick"], fire1=p[1]["fire"])
        if len(s.overruns) >= 6:
            break
    print("overrun spells:", len(s.overruns))
    for n, log in s.overruns[:6]:
        print(" frame", n, " ".join("%s=%d@%d" % x for x in log))
    print("longest, ticks of 64 cycles:", ", ".join("%s %.0f" % (k, v / 64) for k, v in
                                                 sorted(s.longest.items(), key=lambda x: -x[1])))
    print("frames", c.n, "not 262:", c.bad_frames[:8], "duels started:", duels,
          "bad writes:", len(c.m.bad_writes))


if __name__ == "__main__":
    main()
