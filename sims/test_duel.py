"""Checks on the duel's rule book. Run with: python3 test_duel.py"""

from duel_model import Duel, Careful, DOWN_RIGHT, DOWN_LEFT, W2, H2
from duel_screen import render, SW, SH
from still_life_model import DANGER_COLOUR, OVER_COLOUR, step


def play(seed, frames=3000, points=40):
    d = Duel(seed, glider_points=points)
    a, b = Careful(4), Careful(9)
    while not d.over and d.frames < frames:
        d.frame(a.push(d.games[0]), b.push(d.games[1]))
    return d.frames, d.winner, [g.score for g in d.games], [frozenset(g.cells) for g in d.games], d.landed


def test_same_game_number_same_duel():
    assert play(5) == play(5)
    assert play(5) != play(6)


def test_both_wells_get_the_same_pieces():
    d = Duel(9)
    assert [g.piece for g in d.games] == ["O", "O"] or d.games[0].piece == d.games[1].piece
    assert d.games[0].next == d.games[1].next and d.games[0].w == W2 and d.games[0].h == H2


def test_points_send_a_glider_away_from_the_crowd():
    d = Duel(3)
    rival = d.games[1]
    rival.cells = {(8, 15), (9, 15), (8, 14), (9, 14)}       # a block on the right
    rival.piece = None                                       # nothing falling in the way
    d.games[0].score += 40
    d.frame()
    glider = {(x, y + 1) for x, y in DOWN_RIGHT}             # top left, heading down and right
    assert glider <= rival.cells, sorted(rival.cells)
    assert d.warning[1] == "GLIDER!" and d.meter[0] == 0 and d.sent[0] == 1
    assert all(y >= 1 for _, y in glider)                    # never in the top row
    assert d.colour() == DANGER_COLOUR                       # it lands in the red rows
    # It travels down and across.
    cells = set(glider)
    for _ in range(4):
        cells = step(cells, "CONWAY", W2, H2)
    assert cells == {(x + 1, y + 1) for x, y in glider}
    # The other way when the crowd is on the left.
    d = Duel(3)
    d.games[1].cells = {(0, 15), (1, 15), (0, 14), (1, 14)}
    assert d.glider_cells(1) == {(x + W2 - 3, y + 1) for x, y in DOWN_LEFT}


def test_a_glider_waits_for_the_falling_piece():
    d = Duel(3)
    g = d.games[1]
    g.piece, g.rot, g.px, g.py = "O", 0, 1, 1                # right where the glider would go
    d.pending[1].append("glider")
    d._deliver(1)
    assert d.pending[1] == ["glider"] and not g.cells
    g.py = 10
    d._deliver(1)
    assert not d.pending[1] and len(g.cells) == 5


def test_every_third_attack_is_the_r():
    d = Duel(3)
    for g in d.games:
        g.piece = None
    for _ in range(3):
        d.games[0].score += 40
        d.frame()
    assert d.sent[0] == 3 and d.games[1].next == "R" and d.warning[1] == "R NEXT!"


def test_the_first_to_top_out_loses():
    d = Duel(3)
    d.games[0].over = True
    d.frame()
    assert d.winner == 1 and d.colour() == OVER_COLOUR
    d = Duel(3)
    d.games[0].score, d.games[1].score = 10, 20
    d.games[0].over = d.games[1].over = True
    d.frame()
    assert d.winner == 1


def test_no_attacks_when_the_meter_is_off():
    *_, landed = play(5, points=None)
    assert landed == [[], []]


def test_the_picture():
    d = Duel(3)
    pic = render(d)
    assert len(pic) == SH and all(len(row) == SW for row in pic)
    d.warning[0] = "GLIDER!"
    assert render(d) != pic


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(len(tests), "checks passed")
