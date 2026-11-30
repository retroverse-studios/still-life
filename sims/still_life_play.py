# Does a Still Life well ever fill up? Three careless players, three speeds of Life.
import random
from collections import Counter
W, H = 12, 18

def step(cells):
    n = Counter((x+dx, y+dy) for (x, y) in cells for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy)
    return {c for c, k in n.items() if (k == 3 or (k == 2 and c in cells)) and 0 <= c[0] < W and 0 <= c[1] < H}

BASE = [[(0,0),(1,0),(0,1),(1,1)], [(0,0),(1,0),(2,0),(3,0)], [(0,0),(0,1),(0,2),(1,2)],
        [(1,0),(1,1),(1,2),(0,2)], [(1,0),(2,0),(0,1),(1,1)], [(0,0),(1,0),(1,1),(2,1)], [(0,0),(1,0),(2,0),(1,1)]]
def rots(p):
    out = set(); cur = p
    for _ in range(4):
        cur = [(-y, x) for x, y in cur]
        mx = min(x for x, y in cur); my = min(y for x, y in cur)
        out.add(tuple(sorted((x-mx, y-my) for x, y in cur)))
    return [list(o) for o in out]
SHAPES = [r for b in BASE for r in rots(b)]

def drop(cells, shape, col):
    w = max(x for x, y in shape) + 1
    col = max(0, min(W - w, col))
    pos = [(x+col, y) for x, y in shape]
    if any(c in cells for c in pos): return None            # no room to enter: the well is full
    while all(y+1 < H and (x, y+1) not in cells for x, y in pos):
        pos = [(x, y+1) for x, y in pos]
    return set(pos)

def game(player, gens, rng, pieces=300):
    cells = set(); peak = 0; pop = []
    for i in range(pieces):
        shape = rng.choice(SHAPES)
        col = rng.randrange(W) if player == "random" else (5 if player == "one column" else rng.choice([2, 8]))
        landed = drop(cells, shape, col)
        if landed is None: return i, peak, pop
        cells |= landed
        for _ in range(gens): cells = step(cells)
        if cells: peak = max(peak, H - min(y for x, y in cells))
        if any(y == 0 for x, y in cells): return i, peak, pop
        pop.append(len(cells))
    return None, peak, pop

rng = random.Random(2600)
print(f"well {W} wide, {H} high; 200 games each, up to 300 pieces a game")
print(f"{'player':<12}{'gens per piece':>15}{'games that filled':>19}{'median pieces to fill':>23}{'median peak height':>20}{'mean live cells':>17}")
for player in ("random", "two columns", "one column"):
    for gens in (0, 1, 3, 8):
        ends = []; peaks = []; pops = []
        for _ in range(200):
            e, pk, pop = game(player, gens, rng)
            if e is not None: ends.append(e)
            peaks.append(pk); pops += pop
        ends.sort(); peaks.sort()
        med = ends[len(ends)//2] if ends else "-"
        print(f"{player:<12}{gens:>15}{len(ends):>16}/200{str(med):>23}{peaks[len(peaks)//2]:>20}{(sum(pops)/max(1,len(pops))):>17.1f}")
