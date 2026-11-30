"""Screenshots of the cartridge for the landing page.

    python3 tools/shots.py            (after make; writes docs/img/*.png)

Plays the cartridge in the kit's cycle-exact 6507 (tests/cart.py), with a
player that looks one piece ahead and likes shapes that hold. When the
moment is right it reads the picture from the cartridge's own RAM and draws
it the way the atari-2600 checker draws a frame: 640 by 424, four pixels a
dot, two lines a row, in the colour the cartridge last set. Every picture is the
cartridge's; nothing is drawn by the Python version.
"""
import copy
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tests"))
from cart import Cart, m                                   # noqa: E402
from still_life_screen import COLOUR_RGB                   # noqa: E402

OUT = os.path.join(ROOT, "docs", "img")
X0, Y0, DOT = 128, 32, 4           # where dot (0, 0) lands in the checker's frame


def tv(c):
    """The cartridge's picture as a 640 by 424 frame."""
    im = Image.new("RGB", (640, 424))
    px = im.load()
    colour = COLOUR_RGB[c.m.tia[6]]               # COLUP0, as the cartridge last set it
    for x, y in c.picture():
        for i in range(DOT):
            for j in range(DOT):
                px[X0 + DOT * x + i, Y0 + DOT * y + j] = colour
    return im


def height(cells):
    return m.H - min(y for _, y in cells) if cells else 0


def choose(g):
    """Where to put this piece: (rot, px). Tries every landing in a copy of
    the game, lets it settle, and keeps the one with most cells holding for
    the least height."""
    best, where = None, (g.rot, g.px)
    for rot in range(len(m.PIECES[g.piece])):
        for px in range(-2, m.W):
            t = copy.deepcopy(g)
            t.rot, t.px = rot, px
            if not t._fits(rot, px, t.py):
                continue
            while t._fits(rot, px, t.py + 1):
                t.py += 1
            t._lock()
            while t.settle and not t.over:
                t.frame()
            if t.over:
                continue
            key = (len(t.holding) - 2 * height(t.cells) - (len(t.cells) - len(t.holding))
                   + (6 if t.name and t.name != g.name else 0))
            if best is None or key > best:
                best, where = key, (rot, px)
    return where


class Player:
    def __init__(self):
        self.target, self.last, self.count = None, {}, -1

    def push(self, g):
        if g.over or g.settle or g.piece is None:
            self.target = None
            return dict(stick="", fire=False)
        if self.target is None or self.count != g.pieces:
            self.target, self.count = choose(g), g.pieces
        rot, px = self.target
        p = dict(stick="", fire=False)
        if self.last.get("fire") or self.last.get("stick") in ("L", "R", "U"):
            pass                                  # let go between presses
        elif g.rot != rot:
            p["fire"] = True
        elif g.px != px:
            p["stick"] = "L" if g.px > px else "R"
        elif g.py < 6:
            p["stick"] = "D"                      # down the well a way, so a picture can catch it
        else:
            p["stick"] = "U"
        self.last = p
        return p


def model_input(push):
    s = push["stick"]
    return dict(left="L" in s, right="R" in s, rotate=push["fire"], soft="D" in s,
                hard="U" in s and "L" not in s and "R" not in s)


def play(c, game, mode, rule, worth, limit=5000, player=None):
    """Play one game, and keep the picture of the moment worth(g) rates
    highest, taken only when the screen is up to date and a piece is falling.
    worth returns None for a moment not wanted."""
    c.start(game=game, mode=mode, rule=rule)
    g = m.Game(game, mode, rule)
    player = player or Player()
    best = None
    for _ in range(limit):
        push = player.push(g)
        c.frame(**push)
        if c.ticked:
            g.frame(**model_input(push))
        bad = c.differences(g)
        assert not bad, bad
        if c.idle() and not g.settle:
            w = worth(g)
            if w is not None and (best is None or w > best[0]):
                best = (w, tv(c), f"pieces {g.pieces}, score {g.score}, name {g.name or '-'}")
        if g.over:
            break
    if best is None:
        raise SystemExit(f"{mode} {rule} game {game}: no moment worth a picture")
    return best


class Careless(Player):
    """Drops every piece where it appears, after a moment's thought."""
    def __init__(self, wait=0):
        super().__init__()
        self.wait, self.waited = wait, 0

    def push(self, g):
        if not g.piece or g.settle:
            self.waited = 0
        else:
            self.waited += 1
        drop = g.piece and not g.settle and self.waited > self.wait and not self.last.get("stick")
        p = dict(stick="U" if drop else "", fire=False)
        self.last = p
        return p


def falling(g):
    """A piece part way down, and the picture in its level's own colour."""
    return g.piece is not None and 3 <= g.py <= 8 and g.colour() == m.LEVEL_COLOUR[g.level]


def main():
    os.makedirs(OUT, exist_ok=True)
    c = Cart()
    made = []

    def save(name, im, note=""):
        im.save(os.path.join(OUT, name + ".png"), optimize=True)
        made.append(name)
        print(f"{name}: {note}", flush=True)

    c.frames(40)
    save("title", tv(c))

    shots = [
        ("conway", 31, "land", "CONWAY", lambda g: len(g.holding) + 8 * bool(g.name) if falling(g) else None),
        ("clock", 8, "clock", "CONWAY", lambda g: len(g.holding) + 8 * bool(g.name) if falling(g) else None),
        ("boiling", 31, "land", "CONWAY", lambda g: len(g.cells) - len(g.holding) if falling(g) else None),
        ("maze", 12, "clock", "MAZE", lambda g: len(g.cells) if falling(g) else None),
        ("cities", 600, "clock", "CITIES", lambda g: len(g.cells) + len(g.holding) if falling(g) else None),
    ]
    def danger(g):
        return len(g.cells) if g.colour() == m.DANGER_COLOUR else None
    shots.append(("danger", 77, "land", "CONWAY", danger, lambda: Careless(wait=40)))
    for name, game, mode, rule, worth, *who in shots:
        w, im, note = play(c, game, mode, rule, worth, player=who[0]() if who else None)
        save(name, im, note)
        c.press(select=True)
        c.frames(30)

    c.start(game=5, mode="clock", rule="CONWAY")
    g, p = m.Game(5, "clock", "CONWAY"), Careless()
    while not g.over:
        push = p.push(g)
        c.frame(**push)
        if c.ticked:
            g.frame(**model_input(push))
    c.frames(60)
    save("over", tv(c), f"pieces {g.pieces}, score {g.score}")

    duel_shot(save)
    print(f"{len(made)} pictures in docs/img/: {', '.join(made)}")


def duel_shot(save):
    """The duel: two computer players, a glider sent to the right well, and the
    picture taken while its warning shows, with both wells drawn."""
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    from test_duel_cart import DuelCart, dm, stick_input
    c = DuelCart()
    c.start_duel(77, "CONWAY")
    d = dm.Duel(77, "CONWAY")
    who = [dm.Careful(4), dm.Careful(6)]
    was = c.active()
    for f in range(4000):
        if f == 500:
            c.set_dstate(c.dstate() | 0x08)          # a glider for the right well
            d.pend_glider[1] = True
        pushes = [dm.Careful.push(who[i], d.games[i]) if c.active() == i else {} for i in (0, 1)]
        p = [dict(stick="L" * pu.get("left", 0) + "R" * pu.get("right", 0) + "U" * pu.get("hard", 0)
                  + "D" * pu.get("soft", 0), fire=pu.get("rotate", False)) for pu in pushes]
        c.frame(stick=p[0]["stick"], fire=p[0]["fire"], stick1=p[1]["stick"], fire1=p[1]["fire"])
        if c.mover is not None:
            d.tick(c.mover, stick_input(p[c.mover]))
        if c.active() != was:
            was = c.active()
            d.turn_start(was)
        if (d.warning[1] == "GLIDER!" and all(c.idle_of(i) for i in (0, 1))
                and min(len(g.cells) for g in d.games) >= 4):
            save("duel", tv(c), f"frame {f}, scores {[g.score for g in d.games]}")
            return
        if d.over:
            break
    raise SystemExit(f"the duel never got the picture wanted: frame {f}, landed {d.landed}, over {d.over}, "
                     f"cells {[len(g.cells) for g in d.games]}")


if __name__ == "__main__":
    main()
