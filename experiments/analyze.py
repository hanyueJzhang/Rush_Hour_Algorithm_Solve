"""Summarize an experiment CSV: solver savings and Spearman correlations (no scipy needed).

Usage: python -m experiments.analyze results/exp_6x6_hard.csv
"""
from __future__ import annotations

import csv
import statistics
import sys


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(xs, ys):
    rx, ry = ranks(xs), ranks(ys)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


def main(path):
    rows = [r for r in csv.DictReader(open(path)) if r["opt"] not in ("", "None")]
    f = lambda k: [float(r[k]) for r in rows]
    print(f"{len(rows)} solvable instances from {path}")
    print("\nMedian expansions / time:")
    for s in ("bfs", "astar_h1", "astar_h2"):
        print(f"  {s:9s} expanded={statistics.median(f(s + '_expanded')):9.0f}  "
              f"time={statistics.median(f(s + '_time')) * 1000:8.1f} ms")
    print("\nSpearman correlation with solver effort:")
    targets = ["opt", "bfs_expanded", "astar_h2_expanded"]
    for extra in ("component", "cluster"):
        if rows[0].get(extra):
            targets.append(extra)
    feats = ["blockers", "density", "k", "opt", "n_optimal_capped"]
    print("  " + " " * 18 + "".join(f"{t:>18s}" for t in targets))
    for a in feats:
        print(f"  {a:18s}" + "".join(f"{spearman(f(a), f(t)):18.2f}" for t in targets))


if __name__ == "__main__":
    main(sys.argv[1])
