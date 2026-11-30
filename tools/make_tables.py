"""Write the cartridge's tables from the rule book, sims/still_life_model.py.

    python3 tools/make_tables.py OUTDIR

Each file goes in the slice it is named after. Change a piece, a speed, a rule or a shape in the model and build.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import still_life_model as m  # noqa: E402
import duel_model as d  # noqa: E402


def row(label, values, per=12):
    values = list(values)
    out = []
    for i in range(0, len(values), per):
        out.append("%-11s .byte %s" % (label if i == 0 else "", ",".join(str(v) for v in values[i:i + per])))
    return "\n".join(out)


def text(s, width=10):
    assert len(s) <= width, s
    return '.byte "%s"' % s.ljust(width)


def names():
    """Name numbers: 0 is no name, then the shapes in the model's order."""
    return [""] + [name for name, _ in m.SHAPES]


def pieces():
    """-> (cells, first rotation, rotations, width) for every piece."""
    rots, first, count, width = [], [], [], []
    for p in m.PIECE_ORDER:
        first.append(len(rots) // 5)
        count.append(len(m.PIECES[p]))
        width.append(max(x for x, y in m.PIECES[p][0]) + 1)
        for cells in m.PIECES[p]:
            packed = [y * 16 + x for x, y in cells]
            rots += packed + [packed[-1]] * (5 - len(packed))
    assert len(rots) <= 255
    return rots, first, count, width


HEAD = "; Made by tools/make_tables.py from sims/still_life_model.py. Do not edit."


def play(sp=None):
    sp = sp or m.SPEEDS
    rots, first, count, width = pieces()
    lines = [HEAD,
             "REPEAT_DELAY = %d" % sp["repeat_delay"],
             "REPEAT_EVERY = %d" % sp["repeat_every"],
             "SOFT_FRAMES  = %d" % sp["soft"],
             "SETTLE_CLOCK = %d" % sp["settle"]["clock"],
             "SETTLE_LAND  = %d" % sp["settle"]["land"],
             "LAND_AT      = %d" % m.LAND_AT,
             "LEVELS       = %d" % m.LEVELS,
             "DANGER_COL   = $%02X" % m.DANGER_COLOUR,
             "OVER_COL     = $%02X" % m.OVER_COLOUR,
             "FLASH_COL    = $%02X" % m.FLASH_COLOUR,
             "DANGER_ROWS  = %d" % m.DANGER_ROWS,
             row("LevelCol", ["$%02X" % c for c in m.LEVEL_COLOUR]),
             "; a rotation has room for five cells; PieceLen says how many are real",
             row("PieceCol", [c & 15 for c in rots], 10),
             row("PieceRow", [c >> 4 for c in rots], 10),
             "; rows each rotation covers, by rotation number",
             row("PieceTall", [max(rots[i:i + 5]) // 16 + 1 for i in range(0, len(rots), 5)]),
             row("PieceLen", [len(m.PIECES[p][0]) for p in m.PIECE_ORDER]),
             row("PieceFirst", first),
             row("PieceCount", count),
             row("PieceWidth", width),
             row("PieceTab", [m.PIECE_ORDER.index(p) for p in m.PIECE_TABLE], 16),
             row("FallTab", sp["fall"]),
             row("GenTab", sp["gen"])]
    return "\n".join(lines) + "\n"


def draw():
    rots, first, _, _ = pieces()
    lines = [HEAD,
             row("DPieceCells", rots, 10),
             row("DPieceFirst", first),
             "; ten characters each, in the order of the engine's name numbers",
             "NameStrs"]
    lines += ["        " + text(n) for n in names()]
    lines.append("NameLo     .byte " + ",".join("<(NameStrs+%d)" % (10 * i) for i in range(len(names()))))
    lines.append("NameHi     .byte " + ",".join(">(NameStrs+%d)" % (10 * i) for i in range(len(names()))))
    lines.append("RuleStrs")
    lines += ["        " + text(r, 6) for r in m.RULE_NAMES]
    return "\n".join(lines) + "\n"


def engine():
    lines = ["; Made by tools/make_tables.py from sims/still_life_model.py. Do not edit.",
             "; 18 bytes a rule: indexed by neighbours, plus 9 if the cell is alive",
             "RuleTab"]
    for name in m.RULE_NAMES:
        born, stay = m.RULES[name]
        assert 0 not in born, "the engine passes over empty rows: no rule may be born from nothing"
        lines.append("        .byte " + ",".join(str(int(n in born)) for n in range(9))
                     + ",  " + ",".join(str(int(n in stay)) for n in range(9)) + "  ; " + name)
    forms = []
    for number, (name, cells) in enumerate(m.SHAPES, 1):
        for form in m.orientations(cells):
            w = max(x for x, y in form) + 1
            h = max(y for x, y in form) + 1
            assert w <= 5 and h <= 5, name
            rows = [sum(1 << x for x, y in form if y == r) for r in range(5)]
            forms.append(rows + [number])
    assert len(forms) * 6 <= 1536
    lines.append("SHAPE_COUNT = %d" % len(forms))
    lines.append("; each way round of each named shape: five rows of bits, then the name number")
    for k in range(6):
        lines.append(row("Shape%d" % k, [f[k] for f in forms]))
    return "\n".join(lines) + "\n"


def title():
    lines = ["; Made by tools/make_tables.py from sims/still_life_model.py. Do not edit."]
    lines.append("TITLE_COL = $%02X" % m.TITLE_COLOUR)
    lines.append("TRuleStrs")
    lines += ["        " + text(r, 6) for r in m.RULE_NAMES]
    lines.append("TRuleLo .byte " + ",".join("<(TRuleStrs+%d)" % (6 * i) for i in range(len(m.RULE_NAMES))))
    return "\n".join(lines) + "\n"


def duel():
    """The duel's attacks and colours, for slice 9 (src/rooms/duel.inc)."""
    _, first, _, _ = pieces()
    assert m.PIECE_ORDER.index("R") == d.R_INDEX and d.GLIDER_ROW == 1 and d.W2 == 10
    assert d.GLIDER_POINTS + 160 < 256        # the meter and a landing's points fit a byte
    lines = [HEAD,
             "GLIDER_POINTS = %d" % d.GLIDER_POINTS,
             "R_EVERY       = %d" % d.R_EVERY,
             "WARN_TICKS    = %d" % d.WARN_TICKS,
             "GLIDER_WAIT   = %d" % d.GLIDER_WAIT,
             "GLIDER_SAFE   = %d" % d.GLIDER_SAFE,
             "R_INDEX       = %d" % d.R_INDEX,
             row("XLevelCol", ["$%02X" % c for c in m.LEVEL_COLOUR]),
             "; each piece's first rotation, and each rotation's rightmost column",
             row("XRotFirst", first),
             row("XRotMax", [max(x for x, _ in r) for p in m.PIECE_ORDER for r in m.PIECES[p]]),
             row("XGenTab", d.DUEL_SPEEDS["gen"])]
    return "\n".join(lines) + "\n"


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "play_tables.inc"), "w") as f:
        f.write(play())
    with open(os.path.join(out, "duel_play_tables.inc"), "w") as f:     # the duel's speeds, in ticks
        f.write(play(d.DUEL_SPEEDS))
    with open(os.path.join(out, "duel_tables.inc"), "w") as f:
        f.write(duel())
    with open(os.path.join(out, "draw_tables.inc"), "w") as f:
        f.write(draw())
    with open(os.path.join(out, "engine_tables.inc"), "w") as f:
        f.write(engine())
    with open(os.path.join(out, "title_tables.inc"), "w") as f:
        f.write(title())


if __name__ == "__main__":
    main()
