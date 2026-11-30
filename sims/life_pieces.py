# What do the five four-cell pieces do under B3/S23, in open space and resting on the floor of a well?
def step(cells, w=None, h=None):
    from collections import Counter
    n = Counter((x+dx, y+dy) for (x, y) in cells for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy)
    out = {c for c, k in n.items() if k == 3 or (k == 2 and c in cells)}
    if w is not None:
        out = {(x, y) for (x, y) in out if 0 <= x < w and 0 <= y < h}
    return out

def run(cells, w=None, h=None, limit=200):
    seen = {}
    g = 0
    cur = frozenset(cells)
    while cur not in seen and g < limit:
        seen[cur] = g
        cur = frozenset(step(set(cur), w, h))
        g += 1
    period = g - seen.get(cur, g)
    return seen.get(cur, g), period, cur

def show(cells):
    if not cells: return "(nothing)"
    xs = [x for x, y in cells]; ys = [y for x, y in cells]
    return "\n".join("".join("#" if (x, y) in cells else "." for x in range(min(xs), max(xs)+1)) for y in range(min(ys), max(ys)+1))

P = {
 "O": [(0,0),(1,0),(0,1),(1,1)],
 "I flat": [(0,0),(1,0),(2,0),(3,0)],
 "L": [(0,0),(0,1),(0,2),(1,2)],
 "S": [(1,0),(2,0),(0,1),(1,1)],
 "T": [(0,0),(1,0),(2,0),(1,1)],
}
print("== open space")
for name, c in P.items():
    g, p, end = run(set(c))
    print(f"{name}: settles after {g} generations, period {p}, {len(end)} cells\n{show(end)}\n")

print("== resting on the floor in the middle of a well 12 wide, 20 tall (y=19 is the floor)")
W, H = 12, 20
for name, c in P.items():
    my = max(y for x, y in c)
    cc = {(x+4, y + (H-1-my)) for x, y in c}
    g, p, end = run(cc, W, H)
    print(f"{name}: settles after {g} generations, period {p}, {len(end)} cells\n{show(end)}\n")

print("== a solid 12 by 3 slab on the floor (tight packing)")
slab = {(x, y) for x in range(W) for y in range(H-3, H)}
g, p, end = run(slab, W, H, 400)
print(f"settles after {g} generations, period {p}, {len(end)} cells\n{show(end)}")
print("== R pentomino in open space")
g, p, end = run({(1,0),(2,0),(0,1),(1,1),(1,2)}, limit=1300)
print(f"after {g} generations: period {p}, {len(end)} cells (gliders fly off for ever, so no repeat is expected)")
