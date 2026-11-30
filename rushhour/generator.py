"""Random instance generation for experiments.

random_instance: place the target in the exit row, then add vehicles at random free
positions until a target number of vehicles (or attempts) is reached.

hardest_in_component: explore the whole component of a layout, compute OPT for every
layout by multi-source BFS from the goal layouts, and return the farthest layout.
This is how hard puzzles are typically mined from random layouts.
"""
from __future__ import annotations

import random
from typing import Optional, Sequence

from .bfs import distances_to_goal, reachable
from .model import Instance, Vehicle


def random_instance(n: int, m: int, k: int, lengths: Sequence[int] = (2, 2, 3),
                    exit_row: Optional[int] = None, rng: Optional[random.Random] = None,
                    max_tries: int = 2000) -> Instance:
    rng = rng or random.Random()
    r = exit_row or (n + 1) // 2
    occupied = set()

    def free(cells):
        return all(1 <= a <= n and 1 <= b <= m and (a, b) not in occupied for a, b in cells)

    tc = rng.randint(1, m - 3) if m >= 4 else 1
    vehicles = [Vehicle("H", 2, r, tc)]
    occupied |= {(r, tc), (r, tc + 1)}
    tries = 0
    while len(vehicles) < k and tries < max_tries:
        tries += 1
        L = rng.choice(lengths)
        o = rng.choice("HV")
        a, b = rng.randint(1, n), rng.randint(1, m)
        cells = [(a, b + t) for t in range(L)] if o == "H" else [(a + t, b) for t in range(L)]
        if o == "H" and a == r:
            continue  # a horizontal vehicle in the exit row makes most layouts unsolvable
        if free(cells):
            vehicles.append(Vehicle(o, L, a, b))
            occupied |= set(cells)
    return Instance(n, m, r, vehicles)


def hardest_in_component(inst: Instance):
    """Return (instance started at the hardest layout, OPT, component size), or None."""
    comp = reachable(inst)
    dist = distances_to_goal(inst, comp)
    if not dist:
        return None
    s = max(dist, key=dist.get)
    vehicles = []
    for i, x in enumerate(s):
        if inst.horiz[i]:
            vehicles.append(Vehicle("H", inst.length[i], inst.fixed[i], x))
        else:
            vehicles.append(Vehicle("V", inst.length[i], x, inst.fixed[i]))
    return Instance(inst.n, inst.m, inst.exit_row, vehicles), dist[s], len(comp)
