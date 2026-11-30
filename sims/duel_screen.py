"""Still Life for two: the picture. Two wells of 10 by 16 side by side in
96 by 80 dots, with the cartridge's cells and letters. Under each well: the
score and the next piece at half size, then the meter towards the next
attack, or a warning when one lands.
"""
from duel_model import W2, H2
from still_life_model import PIECES
from still_life_screen import SOLID, RING, CHECK, TO_COME, SW, SH, _blank, _dot, _text

CELL = 4
WELLS = (4, 52)              # each well's first cell: bytes 0-5 and 6-11 of the picture, walls included
WELL_Y = 2
LINE1, LINE2 = 68, 74             # the kit draws a blank row under text, so 74 is the last line


def _cell(pic, ox, oy, cx, cy, pattern):
    for r, row in enumerate(pattern):
        for c, bit in enumerate(row):
            if bit == "#":
                _dot(pic, ox + CELL * cx + c, oy + CELL * cy + r)


def _well(pic, ox, g):
    left, right, floor = ox - 2, ox + CELL * W2, WELL_Y + CELL * H2
    for y in range(WELL_Y, floor + 1):
        _dot(pic, left, y)
        _dot(pic, right, y)
    for x in range(left, right + 1):
        _dot(pic, x, floor)
    for x in range(ox, right, 2):
        _dot(pic, x, WELL_Y + CELL - 1)
    for (x, y) in g.cells:
        _cell(pic, ox, WELL_Y, x, y, SOLID if (x, y) in g.holding else RING)
    for (x, y) in g.piece_cells():
        _cell(pic, ox, WELL_Y, x, y, CHECK)


def _small(pic, x, y, name):
    """A piece at half size: two dots a cell."""
    for (cx, cy) in PIECES[name][0]:
        for i in range(2):
            for j in range(2):
                _dot(pic, x + 2 * cx + i, y + 2 * cy + j)


def render(duel, paused=False):
    pic = _blank()
    for i, (ox, g) in enumerate(zip(WELLS, duel.games)):
        _well(pic, ox, g)
        _text(pic, ox - 4, LINE1, "%06d" % g.score)
        _small(pic, ox + 36, LINE1, g.next)
        if duel.over:
            words = "DRAW" if duel.winner == "draw" else "WINNER" if duel.winner == i else "TOPPED"
            _text(pic, ox - 4, LINE2, words)
        elif paused:
            _text(pic, ox - 4, LINE2, "PAUSED")
        elif duel.warning[i]:
            _text(pic, ox - 4, LINE2, duel.warning[i])
        elif duel.glider_points:
            full = duel.meter[i] * 10 // duel.glider_points
            for k in range(10):
                _cell(pic, ox - 4, LINE2, k, 0, SOLID if k < full else TO_COME)
    return pic
