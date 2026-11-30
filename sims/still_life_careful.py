# Does skill matter? A player that looks one piece ahead and picks the landing that leaves the well lowest.
import random
from still_life_play import W, H, step, BASE, rots, drop

def height(cells): return H - min(y for x, y in cells) if cells else 0

def game(gens, rng, pieces=300):
    cells = set(); cleared = 0
    for i in range(pieces):
        base = rng.choice(BASE)
        best = None
        for shape in rots(base):
            w = max(x for x, y in shape) + 1
            for col in range(W - w + 1):
                landed = drop(cells, shape, col)
                if landed is None: continue
                after = cells | landed
                for _ in range(gens): after = step(after)
                key = (height(after), len(after))
                if best is None or key < best[0]: best = (key, after)
        if best is None or best[0][0] >= H: return i, cleared
        cells = best[1]
        if not cells: cleared += 1
    return None, cleared

rng = random.Random(2600)
print(f"{'gens per piece':>15}{'games lost':>13}{'median pieces when lost':>26}{'times the well was emptied, per game':>40}")
for gens in (0, 1, 3, 8):
    ends = []; empt = []
    for _ in range(40):
        e, c = game(gens, rng)
        if e is not None: ends.append(e)
        empt.append(c)
    ends.sort()
    print(f"{gens:>15}{len(ends):>10}/40{str(ends[len(ends)//2] if ends else '-'):>26}{sum(empt)/len(empt):>40.1f}")
