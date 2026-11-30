"""Exp A/B on Fogleman's 6x6 database: stratified sample by optimal move count.

Usage: python -m experiments.run_database data/rush.txt --per-level 30 --out results/db_6x6.csv
Skips boards with walls ('x'), which our formulation does not include.
"""
from __future__ import annotations

import argparse
import csv
import random
import time
from collections import defaultdict

from rushhour import astar, bfs_count, bfs_solve, h_blockers, h_blockers_plus
from rushhour.dataset import board_to_instance


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--per-level", type=int, default=30)
    ap.add_argument("--seed", type=int, default=202)
    ap.add_argument("--out", default="results/db_6x6.csv")
    args = ap.parse_args()

    by_level = defaultdict(list)
    with open(args.path) as f:
        for line in f:
            p = line.split()
            if len(p) >= 3 and "x" not in p[1]:
                by_level[int(p[0])].append((p[1], int(p[2])))
    rng = random.Random(args.seed)
    rows = []
    for level in sorted(by_level):
        pool = by_level[level]
        for board, cluster in rng.sample(pool, min(args.per_level, len(pool))):
            inst = board_to_instance(board)
            row = {"db_moves": level, "cluster": cluster, "k": inst.k,
                   "density": sum(inst.length) / 36, "blockers": h_blockers(inst, inst.start) - 1,
                   "h2_start": h_blockers_plus(inst, inst.start)}
            opt, cnt = bfs_count(inst, cap=10**6)
            row.update(opt=opt, n_optimal_capped=cnt)
            for name, fn in (("bfs", lambda i, s: bfs_solve(i, stats=s)),
                             ("astar_h1", lambda i, s: astar(i, h_blockers, stats=s)),
                             ("astar_h2", lambda i, s: astar(i, h_blockers_plus, stats=s))):
                st = {}
                t0 = time.perf_counter()
                o, _ = fn(inst, st)
                row[name + "_time"] = time.perf_counter() - t0
                row[name + "_expanded"] = st["expanded"]
                assert o == opt == level, (board, name, o, opt, level)
            rows.append(row)
        print(f"level {level:2d}: {min(args.per_level, len(pool))} puzzles (pool {len(pool)})")
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
