"""Checks on the rule book. Run with: python3 test_model.py"""

from still_life_model import (W, H, Game, NAMES, PIECES, PIECE_TABLE, canonical, LEVEL_COLOUR, FLASH_COLOUR, DANGER_COLOUR, OVER_COLOUR,
                              lfsr_next, step, still_lifes, SHAPES, SETTLE, RULES)
from still_life_screen import render, SW, SH


def settle(cells, limit=300):
    seen = []
    cur = frozenset(cells)
    while cur not in seen and len(seen) < limit:
        seen.append(cur)
        cur = frozenset(step(set(cur)))
    return cur, len(seen) - seen.index(cur) if cur in seen else 0


def on_floor(cells, x=4):
    my = max(y for _, y in cells)
    return {(cx + x, cy + H - 1 - my) for cx, cy in cells}


def test_named_shapes_hold():
    assert len(NAMES) == len(SHAPES)
    for shape, name in NAMES.items():
        cells = {(x + 3, y + 3) for x, y in shape}
        assert step(cells) == cells, name + " does not hold"
        assert [set(h) for h in still_lifes(cells)] == [cells], name


def test_pieces_on_the_floor():
    # The table in the brief.
    end, period = settle(on_floor(PIECES["O"][0]))
    assert len(end) == 4 and period == 1
    end, period = settle(on_floor(PIECES["I"][0]))
    assert NAMES[canonical(end)] == "BLOCK"
    assert settle(on_floor(PIECES["L"][0]))[0] == frozenset()
    assert settle(on_floor(PIECES["S"][0]))[0] == frozenset()
    end, period = settle(on_floor(PIECES["T"][0]))
    assert len(end) == 16 and period == 1


def test_nothing_is_born_outside_the_well():
    cells = {(x, y) for x in range(W) for y in range(H)}
    for _ in range(40):
        cells = step(cells)
        assert all(0 <= x < W and 0 <= y < H for x, y in cells)


def test_shift_register_comes_round():
    s, n = 1, 0
    while True:
        s = lfsr_next(s)
        n += 1
        if s == 1:
            break
    assert n == 65535, n


def test_every_piece_turns_up():
    g = Game(seed=7)
    seen = set()
    for _ in range(2000):
        seen.add(g._pick())
    assert seen == set(PIECE_TABLE)


def play(seed, mode, moves, frames=4000):
    """Play with a fixed list of stick movements. Returns what a test can compare."""
    g = Game(seed, mode)
    for f in range(frames):
        m = moves[(f // 7) % len(moves)]
        g.frame(left=m == "L", right=m == "R", rotate=m == "U", soft=m == "D", hard=m == "H")
        if g.over:
            break
    return g.score, g.pieces, g.gens, frozenset(g.cells), g.over


def test_same_seed_same_game():
    moves = "LLU.RRRD.H.U.LD.RH..U"
    for mode in ("clock", "land"):
        assert play(42, mode, moves) == play(42, mode, moves)
        assert play(42, mode, moves) != play(43, mode, moves)


def test_a_game_can_be_lost_and_scored():
    # Dropping every piece down the middle fills the well.
    for mode in ("clock", "land"):
        score, pieces, gens, cells, over = play(5, mode, "H.")
        assert over and pieces > 3, (mode, pieces)
    # A square on the floor holds, and scores its four cells on every landing after.
    g = Game(1, "land")
    g.piece, g.rot, g.px, g.py = "O", 0, 0, H - 2
    g._lock()
    for _ in range(SETTLE["land"]):
        g.frame()
    assert g.gain == 4 and g.name == "BLOCK" and g.holding == g.cells and g.piece


def test_each_rule_is_itself():
    row = {(x, 9) for x in range(4, 7)}
    assert step(row, "CONWAY") == {(5, 8), (5, 9), (5, 10)}
    assert step(row, "MAZE") == {(4, 9), (5, 8), (5, 9), (5, 10), (6, 9)}
    assert step(row, "CITIES") == {(5, 9)}
    assert set(RULES) == {"CONWAY", "MAZE", "CITIES"}


def test_the_colour_says_how_things_stand():
    g = Game(1, "clock", "MAZE")
    assert g.colour() == LEVEL_COLOUR[0]
    g.cells = {(5, H - 1)}
    assert g.colour() == LEVEL_COLOUR[0]
    g.pieces = 37
    assert g.colour() == LEVEL_COLOUR[3]
    g.pieces = 205
    assert g.colour() == LEVEL_COLOUR[-1]
    g.pieces, g.settle = 40, 29                  # the landing that made level 4 flashes
    seen = []
    while g.settle:
        seen.append(g.colour())
        g.settle -= 1
    assert FLASH_COLOUR in seen and LEVEL_COLOUR[4] in seen
    g.pieces, g.settle = 41, 29                  # an ordinary landing does not
    assert g.colour() == LEVEL_COLOUR[4]
    g.cells = {(5, 3)}
    assert g.colour() == DANGER_COLOUR
    g.over = True
    assert g.colour() == OVER_COLOUR


def test_the_picture_is_the_right_size():
    pic = render(Game(3))
    assert len(pic) == SH and all(len(row) == SW for row in pic)
    assert any(any(row) for row in pic)


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(len(tests), "checks passed")
