"""IDA*: iterative deepening on f = g + h. Memory is O(depth), at the cost of re-expansion.

Only the current path is checked for repeats, so IDA* re-expands transpositions; this is
the time-for-memory trade-off to measure against A*. Not complete for unsolvable instances
with an unbounded threshold, so a max_depth is required.
"""
from __future__ import annotations

import math
from typing import Optional

from .heuristics import h_blockers
from .model import OUT, Instance


class _Budget(Exception):
    pass


def idastar(inst: Instance, h=h_blockers, max_depth: int = 60, stats: Optional[dict] = None,
            max_expanded: Optional[int] = None):
    """Return (OPT, solution), or (None, None) if no solution of length <= max_depth."""
    path_states = [inst.start]
    on_path = {inst.start}
    moves = []
    expanded = 0

    def search(g: int, bound: float):
        nonlocal expanded
        s = path_states[-1]
        grid = inst.occupancy(s)
        f = g + h(inst, s, grid)
        if f > bound:
            return f
        if inst.can_exit(s, grid):
            moves.append(OUT)
            return True
        expanded += 1
        if max_expanded and expanded > max_expanded:
            raise _Budget
        nxt_bound = math.inf
        for mv in inst.moves(s, grid):
            t = inst.apply(s, mv)
            if t in on_path:
                continue
            path_states.append(t); on_path.add(t); moves.append(mv)
            r = search(g + 1, bound)
            if r is True:
                return True
            path_states.pop(); on_path.discard(t); moves.pop()
            nxt_bound = min(nxt_bound, r)
        return nxt_bound

    bound = h(inst, inst.start)
    while bound <= max_depth:
        try:
            r = search(0, bound)
        except _Budget:
            if stats is not None:
                stats.update(expanded=expanded, capped=True)
            return None, None
        if r is True:
            if stats is not None:
                stats.update(expanded=expanded)
            return len(moves), list(moves)
        if r == math.inf:
            break
        bound = r
    if stats is not None:
        stats.update(expanded=expanded)
    return None, None
