"""Experiment harness: compare BFS, A* (h1, h2) and IDA* on random generated instances.

Usage:
    python -m experiments.run_experiments --sizes 5 6 7 --k 6 8 10 --trials 20 --out results.csv

Each row records the instance parameters, OPT, the number of optimal solutions (capped),
easy-to-see features (blockers, density) and each solver's expansions and wall time.
"""
from __future__ import annotations

import argparse
import csv
import random
import time

from rushhour import astar, bfs_count, bfs_solve, h_blockers, h_blockers_plus, idastar
from rushhour.generator import hardest_in_component, random_instance

SOLVERS = {
    "bfs": lambda inst, st: bfs_solve(inst, stats=st),
    "astar_h1": lambda inst, st: astar(inst, h_blockers, stats=st),
    "astar_h2": lambda inst, st: astar(inst, h_blockers_plus, stats=st),
}


def features(inst):
    occ = sum(inst.length)
    return {
        "density": occ / (inst.n * inst.m),
        "blockers": h_blockers(inst, inst.start) - 1,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", type=int, nargs="+", default=[5, 6])
    ap.add_argument("--k", type=int, nargs="+", default=[6, 8])
    ap.add_argument("--trials", type=int, default=10)
    ap.add_argument("--hard", action="store_true", help="use the hardest layout of each component")
    ap.add_argument("--seed", type=int, default=202)
    ap.add_argument("--out", default="results.csv")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    rows = []
    for n in args.sizes:
        for k in args.k:
            for trial in range(args.trials):
                inst = random_instance(n, n, k, rng=rng)
                comp = None
                if args.hard:
                    res = hardest_in_component(inst)
                    if res is None:
                        continue
                    inst, _, comp = res
                row = {"n": n, "m": n, "k": inst.k, "trial": trial, "component": comp}
                row.update(features(inst))
                opt, cnt = bfs_count(inst, cap=1000)
                row.update(opt=opt, n_optimal_capped=cnt)
                for name, fn in SOLVERS.items():
                    st = {}
                    t0 = time.perf_counter()
                    o, _ = fn(inst, st)
                    row[f"{name}_time"] = time.perf_counter() - t0
                    row[f"{name}_expanded"] = st.get("expanded")
                    assert o == opt, (name, o, opt)
                rows.append(row)
                print(n, k, trial, opt, {k2: row[k2] for k2 in row if k2.endswith("expanded")})
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
