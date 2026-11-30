"""Do the attacks decide duels, or just annoy? The computer against itself.

    python3 duel_experiment.py [duels per row]

A quicker player (a press every 4 frames) meets a slower one (every 9), on
the same pieces, with no attacks and then with meters of different sizes.
For each: how long a duel lasts, how many attacks land, how often the
quicker player still wins, and how many duels end within ten seconds of an
attack landing in the loser's well.
"""
import sys

from duel_model import Duel, Careful

FPS = 60


def duel(seed, points, quick=4, slow=9, limit=FPS * 300):
    d = Duel(seed, glider_points=points)
    players = [Careful(quick), Careful(slow)] if seed % 2 else [Careful(slow), Careful(quick)]
    quick_side = 0 if seed % 2 else 1
    while not d.over and d.frames < limit:
        d.frame(players[0].push(d.games[0]), players[1].push(d.games[1]))
    loser = None if d.winner in (None, "draw") else 1 - d.winner
    soon = loser is not None and any(d.frames - f <= 10 * FPS for f, _ in d.landed[loser])
    return d.frames, sum(len(x) for x in d.landed), d.winner == quick_side, soon, d.winner


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    print(f"{n} duels a row, quick player (press every 4 frames) against slow (every 9)\n")
    print(f"{'meter':>12}{'median length':>16}{'attacks a duel':>16}{'quick one wins':>16}"
          f"{'ended within 10 s of an attack':>32}")
    for points in (None, 60, 40, 25):
        rows = [duel(seed, points) for seed in range(1, n + 1)]
        lengths = sorted(r[0] for r in rows)
        decided = [r for r in rows if r[4] not in (None, "draw")]
        wins = sum(r[2] for r in decided)
        soon = sum(r[3] for r in decided)
        label = "no attacks" if points is None else f"{points} points"
        print(f"{label:>12}{lengths[n // 2] / FPS:>14.0f} s{sum(r[1] for r in rows) / n:>16.1f}"
              f"{wins:>10} of {len(decided):<3}{soon:>24} of {len(decided):<3}", flush=True)


if __name__ == "__main__":
    main()
