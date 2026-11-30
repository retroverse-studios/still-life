"""Still Life: the picture.

Draws a game as the cartridge does: 96 dots by 80 rows in one colour, with
the lab kit's letters. A dot is on or off. tests/test_game.py compares this
picture with the cartridge's, dot for dot.
"""

import os
import struct
import sys
import zlib

from still_life_model import W, H, PIECES

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit", "tools"))
from make_font import G as FONT  # noqa: E402  the kit's letters

SW, SH = 96, 80
CELL = 4                    # dots from one cell to the next
WELL_X, WELL_Y = 4, 4       # top left dot of the well
PANEL_X = 56                # the words go here: ten characters of 4 dots

# The 2600's NTSC colours as an emulator shows them, a row of 8 brightnesses
# for each of the 16 hues. COLOUR_RGB[byte] for the cartridge's colour bytes
# (still_life_model.Game.colour); bit 0 does nothing.
_NTSC = (
    "000000 4a4a4a 6f6f6f 8e8e8e aaaaaa c0c0c0 d6d6d6 ececec",
    "484800 69690f 86861d a2a22a bbbb35 d2d240 e8e84a fcfc54",
    "7c2c00 904811 a26221 b47a30 c3903d d2a44a dfb755 ecc860",
    "901c00 a33915 b55328 c66c3a d5824a e39759 f0aa67 fcbc74",
    "940000 a71a1a b83232 c84848 d65c5c e46f6f f08080 fc9090",
    "840064 97197a a8308f b846a2 c659b3 d46cc3 e07cd2 ec8ce0",
    "500084 68199a 7d30ad 9246c0 a459d0 b56ce0 c57cee d48cfc",
    "140090 331aa3 4e32b5 6848c6 7f5cd5 956fe3 a980f0 bc90fc",
    "000094 181aa7 2d32b8 4248c8 545cd6 656fe4 7580f0 8490fc",
    "001c88 183b9d 2d57b0 4272c2 548ad2 65a0e1 75b5ef 84c8fc",
    "003064 185080 2d6d98 4288b0 54a0c5 65b7d9 75cceb 84e0fc",
    "004030 18624e 2d8169 429e82 54b899 65d1ae 75e7c2 84fcd4",
    "004400 1a661a 328432 48a048 5cba5c 6fd26f 80e880 90fc90",
    "143c00 355f18 527e2d 6e9c42 87b754 9ed065 b4e775 c8fc84",
    "303800 505916 6d762b 88923e a0ab4f b7c25f ccd86e e0ec7c",
    "482c00 694d14 866a26 a28638 bb9f47 d2b656 e8cc63 fce070",
)
COLOUR_RGB = {}
for _hue, _row in enumerate(_NTSC):
    for _lum, _hex in enumerate(_row.split()):
        _rgb = tuple(int(_hex[i:i + 2], 16) for i in (0, 2, 4))
        COLOUR_RGB[_hue * 16 + _lum * 2] = COLOUR_RGB[_hue * 16 + _lum * 2 + 1] = _rgb

SOLID = ("###", "###", "###")       # a cell in a shape that holds
RING = ("###", "#.#", "###")        # a live cell that is still changing
CHECK = ("#.#", ".#.", "#.#")       # the falling piece
TO_COME = ("...", ".#.", "...")     # a piece still to land in this level, on the bar
BAR_Y = 28                          # the bar: ten cells, one for each piece of a level


def _blank():
    return [[0] * SW for _ in range(SH)]


def _dot(pic, x, y):
    if 0 <= x < SW and 0 <= y < SH:
        pic[y][x] = 1


def _text(pic, x, y, s):
    for i, ch in enumerate(s):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "#":
                    _dot(pic, x + 4 * i + c, y + r)


def _cell(pic, ox, oy, cx, cy, pattern):
    for r, row in enumerate(pattern):
        for c, bit in enumerate(row):
            if bit == "#":
                _dot(pic, ox + CELL * cx + c, oy + CELL * cy + r)


def render(game, paused=False):
    """The whole screen as 80 rows of 96 dots, each 0 or 1."""
    pic = _blank()

    # The well: two walls, a floor, and a dotted line under the top row.
    left, right = WELL_X - 2, WELL_X + CELL * W
    floor = WELL_Y + CELL * H
    for y in range(WELL_Y, floor + 1):
        _dot(pic, left, y)
        _dot(pic, right, y)
    for x in range(left, right + 1):
        _dot(pic, x, floor)
    for x in range(WELL_X, right, 2):
        _dot(pic, x, WELL_Y + CELL - 1)

    for (cx, cy) in game.cells:
        _cell(pic, WELL_X, WELL_Y, cx, cy, SOLID if (cx, cy) in game.holding else RING)
    for (cx, cy) in game.piece_cells():
        _cell(pic, WELL_X, WELL_Y, cx, cy, CHECK)

    # The words.
    _text(pic, PANEL_X, 2, "SCORE")
    _text(pic, PANEL_X, 8, "%06d" % game.score)
    _text(pic, PANEL_X, 16, "NEXT")
    for (x, y) in PIECES[game.next][0]:
        _cell(pic, PANEL_X + 20, 16, x, y, SOLID)
    for i in range(10):
        _cell(pic, PANEL_X, BAR_Y, i, 0, SOLID if i < game.pieces % 10 else TO_COME)
    _text(pic, PANEL_X, 34, "GAME  %04d" % game.seed)
    _text(pic, PANEL_X, 40, "PIECE %04d" % game.pieces)
    _text(pic, PANEL_X, 46, "GEN   %04d" % game.gens)
    _text(pic, PANEL_X, 54, game.rule)
    _text(pic, PANEL_X, 60, game.mode.upper())
    if game.over:
        _text(pic, PANEL_X, 68, "GAME OVER")
        _text(pic, PANEL_X, 74, "FIRE:AGAIN")
    else:
        _text(pic, PANEL_X, 68, "PAUSED" if paused else game.name)
        if game.gain:
            _text(pic, PANEL_X, 74, "+%03d" % game.gain)
    return pic


def save_png(pic, path, scale=6, on=(159, 232, 112), off=(0, 0, 0)):
    """Write a picture as a PNG, with no library but the standard one."""
    rows = []
    for row in pic:
        line = b"".join(bytes(on if bit else off) * scale for bit in row)
        rows.extend([b"\x00" + line] * scale)

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    head = struct.pack(">IIBBBBB", SW * scale, SH * scale, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head)
                + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))
