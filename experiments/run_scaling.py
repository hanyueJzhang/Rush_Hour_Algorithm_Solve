"""Exp C: generalization to larger boards and longer vehicles.

For each board size n (n x n), target density and vehicle-length set, generate random
layouts and record: solvable?, OPT, size of the reachable component (capped), and the
expansions/time of BFS vs A*-h2.

Usage: python -m experiments.run_scaling --sizes 6 7 8 9 --densities 0.4 0.5 0.6 --trials 15
"""
from __future__ import annotations

import argparse
import csv
import random
import time

from rushhour import astar, bfs_solve, h_blockers_plus
from rushhour.generator import hardest_in_component, random_instance

LENGTH_SETS = {"23": (2, 2, 3), "234": (2, 2, 3, 4)}


def component_size(inst, cap):
    seen = {inst.start}
    stack = [inst.start]
    while stack and len(seen) < cap:
        s = stack.pop()
        for _, t in inst.neighbors(s):
            if t not in seen:
                seen.add(t)
                stack.append(t)
    return len(seen), len(seen) >= cap


def make(n, density, lengths, rng):
    """Add vehicles until the occupied fraction reaches the target density."""
    cells = int(density * n * n)
    k = 1
    inst = random_instance(n, n, 1, lengths=lengths, rng=rng)
    while sum(inst.length) < cells and k < 4 * n:
        k += 1
        nxt = random_instance(n, n, k, lengths=lengths, rng=random.Random(rng.random()))
        if sum(nxt.length) <= cells + 3:
            inst = nxt
    return inst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", type=int, nargs="+", default=[6, 7, 8, 9])
    ap.add_argument("--densities", type=float, nargs="+", default=[0.4, 0.5, 0.6])
    ap.add_argument("--lengths", nargs="+", default=["23", "234"])
    ap.add_argument("--trials", type=int, default=15)
    ap.add_argument("--cap", type=int, default=100000)
    ap.add_argument("--hard", action="store_true",
                    help="replace each layout by the hardest layout of its component (if under cap)")
    ap.add_argument("--seed", type=int, default=202)
    ap.add_argument("--out", default="results/scaling.csv")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    rows = []
    out = open(args.out, "w", newline="")
    writer = None
    for n in args.sizes:
        for dens in args.densities:
            for lk in args.lengths:
                for trial in range(args.trials):
                    inst = make(n, dens, LENGTH_SETS[lk], rng)
                    row = {"n": n, "target_density": dens, "lengths": lk, "trial": trial,
                           "k": inst.k, "density": sum(inst.length) / (n * n)}
                    t0 = time.perf_counter()
                    row["component"], row["component_capped"] = component_size(inst, args.cap)
                    row["component_time"] = time.perf_counter() - t0
                    if args.hard:
                        if row["component_capped"]:
                            continue
                        res = hardest_in_component(inst)
                        if res is None:
                            continue
                        inst = res[0]
                    for name, fn in (("bfs", lambda i, s: bfs_solve(i, stats=s, max_states=args.cap)),
                                     ("astar_h2", lambda i, s: astar(i, h_blockers_plus, stats=s, max_states=args.cap))):
                        st = {}
                        t0 = time.perf_counter()
                        o, _ = fn(inst, st)
                        row[name + "_time"] = time.perf_counter() - t0
                        row[name + "_expanded"] = st["expanded"]
                        row[name + "_capped"] = st.get("capped", False)
                        row[name + "_opt"] = o
                    rows.append(row)
                    if writer is None:
                        writer = csv.DictWriter(out, fieldnames=list(row))
                        writer.writeheader()
                    writer.writerow(row)
                    out.flush()
                print(f"n={n} density={dens} lengths={lk} done", flush=True)
    out.close()
    print(f"wrote {len(rows)} rows")


if __name__ == "__main__":
    main()
