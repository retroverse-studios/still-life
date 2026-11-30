"""Hold the cartridge to the rule book, frame for frame.

Plays the cartridge in the kit's cycle-exact 6507 with a stream of random
pushes, and the Python model (sims/still_life_model.py) with the same
pushes. After every frame the well, the piece, the score and the counts must
match. Whenever the cartridge has caught up with its drawing, the picture
must match the model's dot for dot.

    python3 tests/test_game.py [frames per run]
"""
import random
import sys

from cart import Cart, m
from spells import pushes

RUNS = [(1, "clock", "CONWAY", "wander"), (7, "land", "CONWAY", "wander"), (3, "clock", "MAZE", "wander"),
        (5, "land", "CITIES", "wander"), (9, "land", "MAZE", "wander"), (11, "clock", "CITIES", "wander"),
        (42, "clock", "CONWAY", "drop"), (77, "land", "CONWAY", "drop"), (123, "clock", "MAZE", "drop"),
        (500, "land", "CITIES", "drop")]


def drops(rng):
    """A player in a hurry: a few moves and turns, then drop."""
    while True:
        if rng.random() < 0.5:
            yield dict(stick="", fire=True)
            yield dict(stick="", fire=False)
        way = rng.choice("LR")
        for _ in range(rng.randrange(7)):
            yield dict(stick=way, fire=False)
            yield dict(stick="", fire=False)
        yield dict(stick="U", fire=False)
        for _ in range(rng.choice([1, 3, 10, 40])):
            yield dict(stick="", fire=False)


def model_input(push):
    s = push["stick"]
    return dict(left="L" in s, right="R" in s, rotate=push["fire"], soft="D" in s,
                hard="U" in s and "L" not in s and "R" not in s)


COLUP0, COLUP1 = 6, 7
AUDF1, AUDV1 = 0x18, 0x1A


def run(c, game, mode, rule, style, frames, results, names, colours):
    c.start(game=game, mode=mode, rule=rule)
    g = m.Game(game, mode, rule)
    src = (pushes if style == "wander" else drops)(random.Random(game * 31 + len(mode)))
    looks = games = 0
    best = 0
    for f in range(frames):
        if g.over:
            best = max(best, g.score)
            games += 1
            c.frames(70)
            if c.m.tia[COLUP0] == m.OVER_COLOUR:
                colours.add(m.OVER_COLOUR)
            c.press(fire=True)
            c.wait_for_room()
            g = m.Game(game, mode, rule)
            continue
        push = next(src)
        colour = g.colour()                      # set before this frame's tick
        c.frame(**push)
        if c.ticked:
            g.frame(**model_input(push))
            if g.name:
                names.add(g.name)
        bad = c.differences(g)
        if c.m.tia[COLUP0] != colour or c.m.tia[COLUP1] != colour:
            bad.append(("colour", "$%02X" % c.m.tia[COLUP0], "$%02X" % colour))
        else:
            colours.add(colour)
        if not bad and c.idle() and not g.settle and not g.over:
            bad = c.shown(g)
            looks += 1
        if bad:
            results.append((False, f"{mode} {rule} game {game}: frame {f} differs: {bad[:3]}"))
            return
    best = max(best, g.score)
    results.append((True, f"{mode} {rule} game {game}, {style}: {frames} frames match, {looks} pictures "
                    f"compared, {games} games ended, best score {best}"))


def names_test(c, results):
    """Every named shape, every way round, set into the well, then a piece
    dropped well away from it: the cartridge must name the shape."""
    names = [""] + [n for n, _ in m.SHAPES]
    ok = tried = 0
    wrong = []
    c.start(game=1, mode="clock", rule="CONWAY")
    for name, cells in m.SHAPES:
        for form in m.orientations(cells):
            c.press(reset=True)
            c.wait_for_room()
            g = m.Game(1, "clock", "CONWAY")
            for _ in range(15):                  # the new game's planes are emptied
                c.frame()
                if c.ticked:
                    g.frame()
            placed = {(x + 7, y + 6) for x, y in form}
            c.poke_cells(placed)
            g.cells = set(placed)
            script = [dict(stick="L", fire=False), dict(stick="", fire=False)] * 4 + [dict(stick="U", fire=False)]
            script += [dict(stick="", fire=False)] * 80
            for push in script:
                c.frame(**push)
                if c.ticked:
                    g.frame(**model_input(push))
                bad = c.differences(g)
                if bad:
                    results.append((False, f"naming {name}: differs {bad[:3]}"))
                    return
            tried += 1
            if names[c.z("PNAME")] == name == g.name:
                ok += 1
            else:
                wrong.append((name, names[c.z("PNAME")], g.name))
    results.append((ok == tried, f"named shapes set into the well: {ok} of {tried} named right" +
                    (f"; NOT: {wrong[:4]}" if wrong else "")))


def levels_test(c, results):
    """Set the piece count just short of a new level, or past 200, drop a
    piece, and hold the colour to the rule book every frame: the flash, the
    level's colour, and the top level beyond 200 pieces."""
    seen = set()
    tunes = []
    for game, mode, before in ((3, "clock", 9), (4, "land", 39), (6, "clock", 109), (8, "clock", 205)):
        c.press(select=True)
        c.frames(30)
        c.start(game=game, mode=mode, rule="CONWAY")
        g = m.Game(game, mode, "CONWAY")
        bcd = int(str(before), 16)
        c.m.ram[c.sym["PIECES"] & 0x7F] = bcd & 255
        c.m.ram[(c.sym["PIECES"] + 1) & 0x7F] = bcd >> 8
        g.pieces = before
        tune = []
        script = [dict(stick="", fire=False)] * 3 + [dict(stick="U", fire=False)] + [dict(stick="", fire=False)] * 70
        for f, push in enumerate(script):
            colour = g.colour()
            c.frame(**push)
            if c.ticked:
                g.frame(**model_input(push))
            bad = c.differences(g)
            if c.m.tia[COLUP0] != colour:
                bad.append(("colour", "$%02X" % c.m.tia[COLUP0], "$%02X" % colour))
            if bad and f > 0:                    # the first frame still shows the count before the poke
                results.append((False, f"levels from {before} pieces, frame {f}: {bad[:3]}"))
                return
            seen.add(colour)
            if c.m.tia[AUDV1]:
                tune.append(c.m.tia[AUDF1])
        tunes.append((before, tune, c.m.tia[AUDV1]))
    want = {m.FLASH_COLOUR, m.LEVEL_COLOUR[0], m.LEVEL_COLOUR[1], m.LEVEL_COLOUR[4], m.LEVEL_COLOUR[10],
            m.LEVEL_COLOUR[11]}
    results.append((want <= seen, "level colours and the level-up flash match the rule book: "
                    + ", ".join("$%02X" % v for v in sorted(seen))))
    # The tune: a rising run of notes (falling AUDF1) after the landings that
    # raise the level, and silence once it is over. 205 pieces raises nothing.
    good = all(bool(t) == (b != 205) and t == sorted(t, reverse=True) and len(set(t)) >= (3 if b != 205 else 0)
               and not quiet for b, t, quiet in tunes)
    results.append((good, "the level's tune: " + "; ".join(
        f"from {b} pieces " + (" ".join(str(f) for f in sorted(set(t), reverse=True)) or "silent") for b, t, _ in tunes)))


def main():
    frames = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    results = []
    names = set()
    colours = set()
    c = Cart()
    for game, mode, rule, style in RUNS:
        run(c, game, mode, rule, style, frames, results, names, colours)
        print(results[-1][1], flush=True)
        c.press(select=True)                     # back to the title, as a player would
        c.frames(30)
    results.append((bool(names), "shapes named in play: " + ", ".join(sorted(names))))
    want = {m.LEVEL_COLOUR[0], m.DANGER_COLOUR, m.OVER_COLOUR}
    results.append((want <= colours, "colours seen, each matching the rule book: "
                    + ", ".join("$%02X" % v for v in sorted(colours))))
    names_test(c, results)
    print(results[-1][1], flush=True)
    levels_test(c, results)
    print(results[-2][1], flush=True)
    print(results[-1][1], flush=True)
    c.finish(results)
    from labtest import report
    report(results)


if __name__ == "__main__":
    main()
