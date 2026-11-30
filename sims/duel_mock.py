"""A mock-up of the two-player screen: two wells side by side in 96 by 80.

    python3 sims/duel_mock.py        writes docs/img/duel-mock.png

Nothing here plays. It draws one made-up moment, with the same cells,
letters and patterns the cartridge uses, to see whether two wells fit and
still read. The plan is docs/two-player-plan.md.
"""
import os

from PIL import Image

from still_life_screen import SOLID, RING, CHECK, _blank, _dot, _text, COLOUR_RGB
from still_life_model import PIECES, _cells

W, H = 10, 16                       # each well, in cells
CELL = 4
WELLS = (4, 52)                     # the first cell's dot column in each well: bytes 0-5 and 6-11
WELL_Y = 2


def cell(pic, ox, oy, cx, cy, pattern, size=CELL):
    for r, row in enumerate(pattern):
        for c, bit in enumerate(row):
            if bit == "#":
                _dot(pic, ox + size * cx + c, oy + size * cy + r)


def well(pic, ox, cells, holding, piece):
    left, right, floor = ox - 2, ox + CELL * W, WELL_Y + CELL * H
    for y in range(WELL_Y, floor + 1):
        _dot(pic, left, y)
        _dot(pic, right, y)
    for x in range(left, right + 1):
        _dot(pic, x, floor)
    for x in range(ox, right, 2):
        _dot(pic, x, WELL_Y + CELL - 1)
    for (x, y) in cells:
        cell(pic, ox, WELL_Y, x, y, SOLID if (x, y) in holding else RING)
    for (x, y) in piece:
        cell(pic, ox, WELL_Y, x, y, CHECK)


def small_piece(pic, x, y, name):
    for (cx, cy) in PIECES[name][0]:
        for i in range(2):
            for j in range(2):
                _dot(pic, x + 2 * cx + i, y + 2 * cy + j)


def at(shape, dx, dy):
    return {(x + dx, y + dy) for x, y in shape}


def mock():
    pic = _blank()
    # Player one: a small garden, a beehive just named, an L on its way down.
    block = at(_cells("##", "##"), 0, 14)
    hive = at(_cells(".##.", "#..#", ".##."), 5, 13)
    loose = {(3, 12), (3, 13), (2, 13)}
    p1 = block | hive | loose
    well(pic, WELLS[0], p1, block | hive, at(PIECES["L"][1], 4, 4))
    # Player two: a bigger garden, and the glider player one's beehive sent,
    # coming down from the top left.
    glider = at(_cells(".#.", "..#", "###"), 1, 2)
    pond = at(_cells(".##.", "#..#", "#..#", ".##."), 5, 12)
    boat = at(_cells("##.", "#.#", ".#."), 0, 13)
    p2 = pond | boat | glider | at(_cells("##", "##"), 8, 14)
    well(pic, WELLS[1], p2, pond | boat | at(_cells("##", "##"), 8, 14), at(PIECES["T"][0], 4, 6))
    # The words: a score each, the last name or what is on its way, the next piece small.
    _text(pic, 2, 69, "000124")
    _text(pic, 2, 75, "BEEHIVE")
    small_piece(pic, 37, 69, "S")
    _text(pic, 50, 69, "000210")
    _text(pic, 50, 75, "GLIDER!")
    small_piece(pic, 85, 69, "I")
    return pic


def main():
    pic = mock()
    green = COLOUR_RGB[0xCA]
    im = Image.new("RGB", (640, 424))
    px = im.load()
    for y, row in enumerate(pic):           # the checker's frame: 4 pixels a dot, 2 lines a row
        for x, bit in enumerate(row):
            if bit:
                for i in range(4):
                    for j in range(4):
                        px[128 + 4 * x + i, 32 + 4 * y + j] = green
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "img", "duel-mock.png")
    im.save(out, optimize=True)
    print("wrote", os.path.normpath(out))


if __name__ == "__main__":
    main()
