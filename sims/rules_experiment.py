"""Which Life-like rules make a playable well?

Two computer players try each rule in the 12 by 18 well, with one generation
each time a piece lands. "Careless" drops anything anywhere. "Gardener" looks
at every landing of the piece in hand and keeps the well low while keeping as
many cells holding as it can. Rows are bit masks, so it runs fast.

    python3 rules_experiment.py
"""

import random

from still_life_model import W, H, PIECES, PIECE_TABLE

FULL = (1 << W) - 1

RULES = [
    ("Conway", "B3/S23"), ("HighLife", "B36/S23"), ("DryLife", "B37/S23"),
    ("Pedestrian", "B38/S23"), ("2x2", "B36/S125"), ("34 Life", "B34/S34"),
    ("Day and Night", "B3678/S34678"), ("Maze", "B3/S12345"), ("Mazectric", "B3/S1234"),
    ("Coral", "B3/S45678"), ("No Death", "B3/S012345678"), ("Seeds", "B2/S"),
    ("Replicator", "B1357/S1357"), ("Move", "B368/S245"), ("Diamoeba", "B35678/S5678"),
    ("Anneal", "B4678/S35678"), ("Walled Cities", "B45678/S2345"), ("EightLife", "B3/S238"),
]


def masks(rule):
    b, s = rule.split("/")
    return {int(c) for c in b[1:]}, {int(c) for c in s[1:]}


def step(rows, born, stay):
    out = [0] * H
    for y in range(H):
        a = rows[y - 1] if y else 0
        m = rows[y]
        c = rows[y + 1] if y + 1 < H else 0
        if not (a | m | c):
            continue
        # count the eight neighbours of every column at once, in four bits
        s0 = s1 = s2 = s3 = 0
        for n in (a, a << 1, a >> 1, m << 1, m >> 1, c, c << 1, c >> 1):
            k = s0 & n; s0 ^= n
            k2 = s1 & k; s1 ^= k
            k3 = s2 & k2; s2 ^= k2
            s3 ^= k3
        res = 0
        for count in range(9):
            if count not in born and count not in stay:
                continue
            eq = FULL
            for bit, plane in enumerate((s0, s1, s2, s3)):
                eq &= plane if count >> bit & 1 else ~plane
            if count in born:
                res |= eq & ~m
            if count in stay:
                res |= eq & m
        out[y] = res & FULL
    return out


def spread(r, k):
    """Every column within k of a set bit."""
    for _ in range(k):
        r |= (r << 1) | (r >> 1)
    return r & FULL


def holding(rows, nxt):
    """Live cells in groups that the next generation leaves exactly as they are."""
    changed = [spread(rows[y] ^ nxt[y], 1) for y in range(H)]
    bad = [rows[y] & (changed[y] | (changed[y - 1] if y else 0) | (changed[y + 1] if y + 1 < H else 0))
           for y in range(H)]
    again = True
    while again:
        again = False
        for y in range(H):
            near = 0
            for j in range(max(0, y - 2), min(H, y + 3)):
                near |= bad[j]
            grown = rows[y] & spread(near, 2)
            if grown != bad[y]:
                bad[y], again = grown, True
    return sum(bin(rows[y] & ~bad[y]).count("1") for y in range(H))


def landings(rows, piece, every=True):
    for shape in PIECES[piece]:
        width = max(x for x, y in shape) + 1
        for col in range(W - width + 1):
            def fits(dy):
                return all(y + dy < H and not rows[y + dy] >> (x + col) & 1 for x, y in shape)
            if not fits(0):
                continue
            dy = 0
            while fits(dy + 1):
                dy += 1
            new = rows[:]
            for x, y in shape:
                new[y + dy] |= 1 << (x + col)
            yield new


def height(rows):
    return next((H - y for y in range(H) if rows[y]), 0)


def game(born, stay, player, rng, limit=150):
    rows = [0] * H
    score = best = moved = 0
    for n in range(limit):
        piece = rng.choice(PIECE_TABLE)
        options = list(landings(rows, piece))
        if not options:
            break
        if player == "careless":
            raw = rng.choice(options)
            after = step(raw, born, stay)
            held = holding(after, step(after, born, stay))
        else:
            pick = None
            for raw in options:
                after = step(raw, born, stay)
                held = holding(after, step(after, born, stay))
                h = height(after)
                key = (h >= H - 1, h * 4 - held + rng.random())
                if pick is None or key < pick[0]:
                    pick = (key, raw, after, held)
            raw, after = pick[1], pick[2]
            held = pick[3]
        moved += sum(bin(raw[y] ^ after[y]).count("1") for y in range(H))
        rows = after
        score += held
        best = max(best, held)
        if rows[0]:
            break
    else:
        return limit, False, score, best, moved / limit
    return n + 1, True, score, best, moved / (n + 1)


def main():
    print("%-14s %-14s | %-22s | %s" % ("name", "rule", "careless: pieces", "gardener: lost, pieces, score/piece, most held, cells changed/piece"))
    for name, rule in RULES:
        born, stay = masks(rule)
        rng = random.Random(2600)
        careless = sorted(game(born, stay, "careless", rng)[0] for _ in range(60))
        runs = [game(born, stay, "gardener", rng) for _ in range(8)]
        lost = sum(r[1] for r in runs)
        pieces = sorted(r[0] for r in runs)[len(runs) // 2]
        per = sum(r[2] for r in runs) / sum(r[0] for r in runs)
        best = max(r[3] for r in runs)
        moved = sum(r[4] for r in runs) / len(runs)
        print("%-14s %-14s | %-22d | %d/8  %4d  %6.1f  %4d  %6.1f" % (name, rule, careless[len(careless) // 2], lost, pieces, per, best, moved), flush=True)


if __name__ == "__main__":
    main()
