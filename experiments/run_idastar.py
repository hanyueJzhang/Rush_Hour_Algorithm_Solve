"""A* vs IDA* (both with h2) on database puzzles with small OPT: time and memory trade-off.

Usage: python -m experiments.run_idastar data/rush.txt --max-opt 14 --per-level 10
Memory proxy: A* = layouts stored (generated); IDA* = maximum path length (<= OPT).
"""
from __future__ import annotations

import argparse
import csv
import random
import time
from collections import defaultdict

from rushhour import astar, h_blockers_plus, idastar
from rushhour.dataset import board_to_instance


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--max-opt", type=int, default=14)
    ap.add_argument("--per-level", type=int, default=10)
    ap.add_argument("--out", default="results/idastar.csv")
    args = ap.parse_args()
    pools = defaultdict(list)
    for line in open(args.path):
        p = line.split()
        if len(p) >= 3 and "x" not in p[1] and int(p[0]) <= args.max_opt:
            pools[int(p[0])].append(p[1])
    rng = random.Random(202)
    rows = []
    for lvl in sorted(pools):
        for b in rng.sample(pools[lvl], min(args.per_level, len(pools[lvl]))):
            inst = board_to_instance(b)
            sa, si = {}, {}
            t0 = time.perf_counter(); oa, _ = astar(inst, h_blockers_plus, stats=sa); ta = time.perf_counter() - t0
            t0 = time.perf_counter(); oi, _ = idastar(inst, h_blockers_plus, max_depth=lvl, stats=si, max_expanded=200_000); ti = time.perf_counter() - t0
            assert oa == lvl and (oi == lvl or si.get("capped"))
            rows.append(dict(opt=lvl, astar_time=ta, astar_expanded=sa["expanded"], astar_stored=sa["generated"],
                             ida_time=ti, ida_expanded=si["expanded"], ida_capped=si.get("capped", False)))
        print("level", lvl, flush=True)
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
