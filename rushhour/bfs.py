"""Breadth-first search: Problems 1-3 of the formulation.

Every sliding move costs 1 and OUT costs 1, so BFS over layouts finds OPT.
A layout at BFS depth t from which OUT is legal gives a solution of length t + 1.

Counting (Problem 3): two different moves from the same layout lead to different
layouts, so move sequences correspond one-to-one with paths in the state graph.
Summing path counts layer by layer over the BFS DAG gives N(I) exactly.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from .model import OUT, Instance, Move, State


def _reconstruct(parent: Dict[State, Tuple[State, Move]], s: State) -> List[Move]:
    seq = []
    while parent[s] is not None:
        p, mv = parent[s]
        seq.append(mv)
        s = p
    seq.reverse()
    return seq


def bfs_solve(inst: Instance, stats: Optional[dict] = None, max_states: Optional[int] = None):
    """Return (OPT, solution) or (None, None) if unsolvable.

    With max_states, gives up once more layouts were generated (stats["capped"] = True).
    """
    start = inst.start
    parent: Dict[State, Optional[Tuple[State, Move]]] = {start: None}
    layer = [start]
    depth = 0
    expanded = 0
    while layer:
        nxt = []
        for s in layer:
            g = inst.occupancy(s)
            if inst.can_exit(s, g):
                if stats is not None:
                    stats.update(expanded=expanded, generated=len(parent))
                return depth + 1, _reconstruct(parent, s) + [OUT]
            expanded += 1
            for mv in inst.moves(s, g):
                t = inst.apply(s, mv)
                if t not in parent:
                    parent[t] = (s, mv)
                    nxt.append(t)
        layer = nxt
        depth += 1
        if max_states and len(parent) > max_states:
            if stats is not None:
                stats.update(expanded=expanded, generated=len(parent), capped=True)
            return None, None
    if stats is not None:
        stats.update(expanded=expanded, generated=len(parent))
    return None, None


def bfs_count(inst: Instance, cap: Optional[int] = None, stats: Optional[dict] = None):
    """Return (OPT, N) where N is the number of optimal solutions, or (None, 0).

    With cap=2, counts saturate at 2, which is enough to answer UNIQUE vs MULTIPLE.
    """
    start = inst.start
    dist = {start: 0}
    cnt = {start: 1}
    layer = [start]
    depth = 0
    while layer:
        goal = 0
        grids = {}
        for s in layer:
            g = inst.occupancy(s)
            grids[s] = g
            if inst.can_exit(s, g):
                goal += cnt[s]
        if goal:
            if stats is not None:
                stats.update(generated=len(dist))
            return depth + 1, (min(goal, cap) if cap else goal)
        nxt = []
        for s in layer:
            c = cnt[s]
            for mv in inst.moves(s, grids[s]):
                t = inst.apply(s, mv)
                d = dist.get(t)
                if d is None:
                    dist[t] = depth + 1
                    cnt[t] = c
                    nxt.append(t)
                elif d == depth + 1:
                    cnt[t] = cnt[t] + c if not cap else min(cap, cnt[t] + c)
        layer = nxt
        depth += 1
    if stats is not None:
        stats.update(generated=len(dist))
    return None, 0


def reachable(inst: Instance, start: Optional[State] = None) -> List[State]:
    """All layouts reachable from start (the connected component; moves are reversible)."""
    start = start or inst.start
    seen = {start}
    stack = [start]
    while stack:
        s = stack.pop()
        for _, t in inst.neighbors(s):
            if t not in seen:
                seen.add(t)
                stack.append(t)
    return list(seen)


def distances_to_goal(inst: Instance, component: List[State]) -> Dict[State, int]:
    """Multi-source BFS from all layouts where OUT is legal, within one component.

    Returns OPT for every layout of the component (moves are reversible, so the
    component graph is undirected). Used to find the hardest layout in a component.
    """
    dist = {}
    layer = [s for s in component if inst.can_exit(s)]
    for s in layer:
        dist[s] = 1
    while layer:
        nxt = []
        for s in layer:
            for _, t in inst.neighbors(s):
                if t not in dist:
                    dist[t] = dist[s] + 1
                    nxt.append(t)
        layer = nxt
    return dist
