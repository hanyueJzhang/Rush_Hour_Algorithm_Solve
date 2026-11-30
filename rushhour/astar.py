"""A* graph search with a consistent heuristic (closed nodes are never reopened).

The goal is modeled as a virtual node reached by OUT (cost 1) from any layout where
OUT is legal. With a consistent h, the first time the goal is popped its g-value is OPT.
"""
from __future__ import annotations

import heapq
import itertools
import math
from typing import Optional

from .heuristics import h_blockers, h_blockers_plus, h_zero  # re-exported
from .model import OUT, Instance

__all__ = ["astar", "h_zero", "h_blockers", "h_blockers_plus"]

_GOAL = ("GOAL",)


def astar(inst: Instance, h=h_blockers, stats: Optional[dict] = None,
          max_states: Optional[int] = None):
    """Return (OPT, solution) or (None, None)."""
    start = inst.start
    tie = itertools.count()
    gcost = {start: 0}
    parent = {start: None}
    closed = set()
    h0 = h(inst, start)
    frontier = [(h0, 0, next(tie), start)] if h0 < math.inf else []
    expanded = peak = 0
    while frontier:
        peak = max(peak, len(frontier))
        f, negg, _, s = heapq.heappop(frontier)
        if s in closed:
            continue
        if s == _GOAL:
            seq = []
            while parent[s] is not None:
                p, mv = parent[s]
                seq.append(mv)
                s = p
            seq.reverse()
            if stats is not None:
                stats.update(expanded=expanded, generated=len(gcost), peak_frontier=peak)
            return len(seq), seq
        closed.add(s)
        expanded += 1
        if max_states and len(gcost) > max_states:
            if stats is not None:
                stats.update(expanded=expanded, generated=len(gcost), peak_frontier=peak,
                             capped=True)
            return None, None
        gs = gcost[s]
        grid = inst.occupancy(s)
        succ = []
        if inst.can_exit(s, grid):
            succ.append((OUT, _GOAL, 0))
        for mv in inst.moves(s, grid):
            t = inst.apply(s, mv)
            succ.append((mv, t, None))
        for mv, t, ht in succ:
            if t in closed:
                continue
            ng = gs + 1
            if ng < gcost.get(t, math.inf):
                ht = ht if ht is not None else h(inst, t)
                if ht == math.inf:
                    continue
                gcost[t] = ng
                parent[t] = (s, mv)
                heapq.heappush(frontier, (ng + ht, -ng, next(tie), t))
    if stats is not None:
        stats.update(expanded=expanded, generated=len(gcost), peak_frontier=peak)
    return None, None
