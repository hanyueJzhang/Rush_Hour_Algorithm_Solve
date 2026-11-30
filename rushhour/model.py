"""Instances, layouts and moves, following the project formulation.

Rows and columns are 1-indexed. A layout (state) is a tuple with one integer per vehicle:
the column of its leftmost cell if horizontal, the row of its topmost cell if vertical.
The other coordinate never changes and is stored in the instance. Vehicle 0 is the target.

A sliding move is (i, d): vehicle i moves d != 0 cells (right/down if d > 0).
OUT is the exit move; it is legal when every cell right of the target in the exit row is empty.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, List, Sequence, Tuple

State = Tuple[int, ...]
Move = Tuple[int, int]
OUT: Move = (0, 0)  # sentinel for the exit move


@dataclass(frozen=True)
class Vehicle:
    orient: str   # 'H' or 'V'
    length: int   # 2 or 3 (other lengths are allowed for experiments)
    row: int      # top-left cell
    col: int


class Instance:
    def __init__(self, n: int, m: int, exit_row: int, vehicles: Sequence[Vehicle]):
        if not vehicles:
            raise ValueError("need at least the target vehicle")
        t = vehicles[0]
        if t.orient != "H" or t.row != exit_row:
            raise ValueError("target must be horizontal and in the exit row")
        self.n, self.m, self.exit_row = n, m, exit_row
        self.k = len(vehicles)
        self.horiz = [v.orient == "H" for v in vehicles]
        self.length = [v.length for v in vehicles]
        self.fixed = [v.row if v.orient == "H" else v.col for v in vehicles]
        self.start: State = tuple(v.col if v.orient == "H" else v.row for v in vehicles)
        if self.occupancy(self.start) is None:
            raise ValueError("initial layout is not valid")

    # ---- cells --------------------------------------------------------------
    def cells(self, i: int, x: int) -> Iterator[Tuple[int, int]]:
        f = self.fixed[i]
        for t in range(self.length[i]):
            yield (f, x + t) if self.horiz[i] else (x + t, f)

    def occupancy(self, s: State):
        """Grid with a border of -2; cell = vehicle id or -1 if empty. None if s is invalid."""
        g = [[-2] * (self.m + 2) for _ in range(self.n + 2)]
        for r in range(1, self.n + 1):
            for c in range(1, self.m + 1):
                g[r][c] = -1
        for i, x in enumerate(s):
            for r, c in self.cells(i, x):
                if not (1 <= r <= self.n and 1 <= c <= self.m) or g[r][c] != -1:
                    return None
                g[r][c] = i
        return g

    # ---- moves --------------------------------------------------------------
    def can_exit(self, s: State, g=None) -> bool:
        g = g or self.occupancy(s)
        r = self.exit_row
        return all(g[r][c] == -1 for c in range(s[0] + self.length[0], self.m + 1))

    def moves(self, s: State, g=None) -> Iterator[Move]:
        """All legal sliding moves (not OUT) in layout s."""
        g = g or self.occupancy(s)
        for i, x in enumerate(s):
            f, L = self.fixed[i], self.length[i]
            if self.horiz[i]:
                d = -1
                while g[f][x + d] == -1:
                    yield i, d
                    d -= 1
                d = 1
                while g[f][x + L - 1 + d] == -1:
                    yield i, d
                    d += 1
            else:
                d = -1
                while g[x + d][f] == -1:
                    yield i, d
                    d -= 1
                d = 1
                while g[x + L - 1 + d][f] == -1:
                    yield i, d
                    d += 1

    @staticmethod
    def apply(s: State, mv: Move) -> State:
        i, d = mv
        return s[:i] + (s[i] + d,) + s[i + 1:]

    def neighbors(self, s: State) -> Iterator[Tuple[Move, State]]:
        g = self.occupancy(s)
        for mv in self.moves(s, g):
            yield mv, self.apply(s, mv)

    def check_solution(self, seq: Sequence[Move]) -> bool:
        """Verify that seq is a solution (sliding moves followed by OUT)."""
        if not seq or seq[-1] != OUT:
            return False
        s = self.start
        for mv in seq[:-1]:
            if mv not in set(self.moves(s)):
                return False
            s = self.apply(s, mv)
        return self.can_exit(s)


# ---- text format ---------------------------------------------------------------
# One line per row; '.' empty; 'X' is the target; any other letter/digit is a vehicle.
# The exit is on the right of the row containing X.

def parse_board(text: str) -> Instance:
    rows = [ln.strip() for ln in text.strip().splitlines() if ln.strip()]
    n, m = len(rows), len(rows[0])
    if any(len(r) != m for r in rows):
        raise ValueError("ragged board")
    seen = {}
    for r, line in enumerate(rows, 1):
        for c, ch in enumerate(line, 1):
            if ch != ".":
                seen.setdefault(ch, []).append((r, c))
    if "X" not in seen:
        raise ValueError("no target vehicle X")
    vehicles = []
    for ch in ["X"] + sorted(k for k in seen if k != "X"):
        cs = sorted(seen[ch])
        r0, c0 = cs[0]
        if all(r == r0 for r, _ in cs) and [c for _, c in cs] == list(range(c0, c0 + len(cs))):
            orient = "H"
        elif all(c == c0 for _, c in cs) and [r for r, _ in cs] == list(range(r0, r0 + len(cs))):
            orient = "V"
        else:
            raise ValueError(f"vehicle {ch} is not a straight segment")
        if len(cs) < 2:
            raise ValueError(f"vehicle {ch} has length < 2")
        vehicles.append(Vehicle(orient, len(cs), r0, c0))
    names = ["X"] + sorted(k for k in seen if k != "X")
    inst = Instance(n, m, vehicles[0].row, vehicles)
    inst.names = names
    return inst


def format_board(inst: Instance, s: State = None) -> str:
    s = s if s is not None else inst.start
    names = getattr(inst, "names", None) or ["X"] + [chr(ord("A") + i) for i in range(inst.k - 1)]
    g = [["."] * inst.m for _ in range(inst.n)]
    for i, x in enumerate(s):
        for r, c in inst.cells(i, x):
            g[r - 1][c - 1] = names[i][0]
    return "\n".join("".join(row) for row in g)
