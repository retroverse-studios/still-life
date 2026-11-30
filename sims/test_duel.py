"""Checks on the duel's rule book. Run with: python3 test_duel.py"""

from duel_model import Duel, Careful, DOWN_RIGHT, DOWN_LEFT, W2, H2
from duel_screen import render, SW, SH
from still_life_model import DANGER_COLOUR, OVER_COLOUR, step


def play(seed, frames=3000, points=40):
    d = Duel(seed, glider_points=points)
    a, b = Careful(4), Careful(9)
    while not d.over and d.frames < frames:
        d.frame(a.push, b.push)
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
    d.games[0].score += 40
    d.tick(0)
    assert d.pend_glider[1] and d.meter[0] == 0 and d.sent[0] == 1
    rival.py = 6                                             # the rival's piece well down
    d.turn_start(1)                                          # it lands as the rival's turn begins
    glider = {(x, y + 1) for x, y in DOWN_RIGHT}             # top left, heading down and right
    assert glider <= rival.cells, sorted(rival.cells)
    assert d.warning[1] == "GLIDER!" and not d.pend_glider[1]
    assert all(y >= 1 for _, y in glider)                    # never in the top row
    assert d.colour() == DANGER_COLOUR                       # it lands in the red rows
    cells = set(glider)                                      # it travels down and across
    for _ in range(4):
        cells = step(cells, "CONWAY", W2, H2)
    assert cells == {(x + 1, y + 1) for x, y in glider}
    d = Duel(3)                                              # the other way, crowd on the left
    d.games[1].cells = {(0, 15), (1, 15), (0, 14), (1, 14)}
    assert d.glider_cells(1) == {(x + W2 - 3, y + 1) for x, y in DOWN_LEFT}


def test_a_glider_waits():
    d = Duel(3)
    g = d.games[1]
    d.pend_glider[1] = True
    g.py = 1                                                 # the piece still near the top
    d._deliver(1)
    assert d.pend_glider[1] and not g.cells
    g.py = 10
    g._gen = g.gen[g.level] - 3                              # Life about to move
    d._deliver(1)
    assert d.pend_glider[1] and not g.cells
    g._gen = 0
    d._deliver(1)
    assert not d.pend_glider[1] and len(g.cells) == 5


def test_every_third_attack_is_the_r():
    d = Duel(3)
    for _ in range(3):
        d.games[0].score += 40
        d.tick(0)
    assert d.sent[0] == 0 and d.pend_r[1] and d.pend_glider[1]
    d.turn_start(1)
    assert d.games[1].next == "R" and d.warning[1] == "R NEXT!" and not d.pend_r[1]


def test_the_first_to_top_out_loses():
    d = Duel(3)
    d.games[0].score = 500                                   # however many points they have
    d.games[0].over = True
    d.tick(0)
    assert d.winner == 1 and d.colour() == OVER_COLOUR
    d.tick(1)                                                # and nothing moves after
    assert d.games[1].pieces == 0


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
