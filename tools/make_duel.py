"""Make the duel's copy of the game, for slices 6 to 8.

    python3 tools/make_duel.py GENDIR     (make runs it)

The duel is the one-player room code assembled a second time: the same
source, for two wells of 10 by 16. dasm cannot include a file twice when it
defines labels, so this writes copies, GENDIR/duel_play.inc, duel_engine.inc
and duel_draw.inc, in which:

- every label and constant the room files define is given the prefix D_,
  and so are the ones in the tables they include, which are copied in;
- DUEL is 1, so the source's IF DUEL parts are the ones assembled;
- the well's size, its slices and its room are the duel's (SWAP below);
- the play tables are the duel's own, with its speeds (duel_play_tables.inc).

Zero page is not renamed: the duel's player in play uses the one-player
game's variables, and the other waits in cartridge RAM (DuelLoad, DuelSave).
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {"duel_play.inc": "src/rooms/play.inc",
         "duel_engine.inc": "src/rooms/engine.inc",
         "duel_draw.inc": "src/rooms/draw.inc"}
TABLES = {"play_tables.inc": "duel_play_tables.inc",
          "engine_tables.inc": "engine_tables.inc",
          "draw_tables.inc": "draw_tables.inc"}
SWAP = {"DUEL": "1", "WH": "D_WH", "WW": "D_WW", "WMASK": "D_WMASK", "WELL_Y": "D_WELL_Y",
        "SL_PLAY": "SL_DPLAY", "SL_ENGINE": "SL_DENGINE", "SL_DRAW": "SL_DDRAW",
        "ROOM_PLAY": "ROOM_DUEL", "ApplyN": "D_ApplyN"}
LABEL = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)")
INCLUDE = re.compile(r'^\s+include\s+"([^"]+)"', re.I)


def source(path, gen):
    """The file's lines, with its tables' includes copied in."""
    out = []
    for line in open(path).read().splitlines():
        m = INCLUDE.match(line)
        if m and m.group(1) in TABLES:
            out.append("; ---- %s, copied in by tools/make_duel.py" % TABLES[m.group(1)])
            out += open(os.path.join(gen, TABLES[m.group(1)])).read().splitlines()
        else:
            out.append(line)
    return out


def rename(line, names):
    """Swap names outside strings and comments."""
    code, sep, comment = line.partition(";")
    parts = code.split('"')
    for i in range(0, len(parts), 2):            # the even parts are outside quotes
        parts[i] = names.sub(lambda m: TO[m.group(0)], parts[i])
    return '"'.join(parts) + sep + comment


def main():
    gen = sys.argv[1]
    texts = {out: source(os.path.join(ROOT, src), gen) for out, src in FILES.items()}
    defined = set()
    for lines in texts.values():
        for line in lines:
            m = LABEL.match(line)
            if m:
                defined.add(m.group(1))
    clash = defined & set(SWAP)
    assert not clash, "defined in the room files and swapped as well: %s" % clash
    global TO
    TO = {n: "D_" + n for n in defined}
    TO.update(SWAP)
    names = re.compile(r"(?<![\w.$#])(?:%s)(?!\w)" % "|".join(sorted(map(re.escape, TO), key=len, reverse=True)))
    # (?<![\w.$#]) keeps local labels (.x), hex ($F0) and immediates of numbers alone;
    # an immediate name, #WH, is preceded by '#', so allow that one back in:
    names_imm = re.compile(r"(?<=#)(?:%s)(?!\w)" % "|".join(sorted(map(re.escape, TO), key=len, reverse=True)))
    for out, lines in texts.items():
        done = ["; Made by tools/make_duel.py from %s for the duel. Do not edit." % FILES[out]]
        for line in lines:
            line = rename(line, names)
            code, sep, comment = line.partition(";")
            parts = code.split('"')
            for i in range(0, len(parts), 2):
                parts[i] = names_imm.sub(lambda m: TO[m.group(0)], parts[i])
            done.append('"'.join(parts) + sep + comment)
        with open(os.path.join(gen, out), "w") as f:
            f.write("\n".join(done) + "\n")


if __name__ == "__main__":
    main()
