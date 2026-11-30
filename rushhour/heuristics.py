"""Admissible (and consistent) lower bounds on the number of moves left, including OUT.

h_zero:          0. A* with h_zero is uniform-cost search (same expansions as BFS).
h_blockers:      1 + |B|, B = vehicles covering a cell between the target and the exit.
                 Each blocker must move at least once before OUT, and OUT is one move.
                 A move removes at most one vehicle from B, so h drops by <= 1 per move
                 (consistent). Moving the target left may add blockers; moving it right
                 never changes B because it only enters empty cells.
h_blockers_plus: h_blockers + 1 if some vertical blocker is "stuck": neither direction
                 has a clear path to a position that leaves the exit row. Then some
                 non-blocker must move first (a vehicle obstructing a blocker's column
                 outside the exit row is never itself a blocker), so the bound stays
                 admissible. Blocker moves only change cells of their own column, so
                 they cannot un-stick another blocker; hence h still drops by <= 1.
                 Returns inf for a horizontal blocker: it can never get out of the way.

The consistency arguments are sketches; the report should write them out carefully.
"""
from __future__ import annotations

import math

from .model import Instance, State


def h_zero(inst: Instance, s: State, g=None) -> float:
    return 0


def _blockers(inst: Instance, s: State, g):
    r = inst.exit_row
    seen = []
    for c in range(s[0] + inst.length[0], inst.m + 1):
        v = g[r][c]
        if v >= 0 and v not in seen:
            seen.append(v)
    return seen


def h_blockers(inst: Instance, s: State, g=None) -> float:
    g = g or inst.occupancy(s)
    return 1 + len(_blockers(inst, s, g))


def _stuck(inst: Instance, s: State, g, b: int) -> bool:
    r, col, top, L = inst.exit_row, inst.fixed[b], s[b], inst.length[b]
    bottom = top + L - 1
    # Up: needs to end with bottom < r, i.e. move by d = r - bottom - 1 - ... => cells top-1 .. r-L
    up_ok = r - L >= 1 and all(g[rr][col] == -1 for rr in range(r - L, top))
    # Down: needs top > r, i.e. cells bottom+1 .. r+L
    down_ok = r + L <= inst.n and all(g[rr][col] == -1 for rr in range(bottom + 1, r + L + 1))
    return not (up_ok or down_ok)


def h_blockers_plus(inst: Instance, s: State, g=None) -> float:
    g = g or inst.occupancy(s)
    B = _blockers(inst, s, g)
    if any(inst.horiz[b] for b in B):
        return math.inf
    extra = 1 if any(_stuck(inst, s, g, b) for b in B) else 0
    return 1 + len(B) + extra
