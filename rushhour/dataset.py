"""Loader for Michael Fogleman's 6x6 Rush Hour database (rush.txt).

Download it yourself (https://www.michaelfogleman.com/rush/ links to rush.txt.zip) and
put rush.txt under data/ (ignored by git). Each line is:

    <moves> <board> <cluster_size>

where board is 36 characters, row by row: 'o' empty, 'x' wall, 'A' the target,
other letters vehicles. The exit is on the right of row 3.

Our formulation has no walls, so boards containing 'x' are skipped.
Move convention: Fogleman counts sliding any distance as one move and the puzzle is solved
when the target reaches the right edge. Our OUT replaces that last slide, so the counts
should match; tests/experiments should confirm this on a sample (see check_convention).
"""
from __future__ import annotations

from typing import Iterator, Optional, Tuple

from .model import Instance, parse_board


def board_to_instance(board: str) -> Instance:
    if len(board) != 36:
        raise ValueError("expected a 36-character 6x6 board")
    text = board.replace("o", ".").replace("A", "@")
    rows = [text[i:i + 6] for i in range(0, 36, 6)]
    # parse_board expects the target to be 'X'; swap names so 'A' -> 'X' and 'X' (if any) -> '@'
    rows = ["".join({"@": "X", "X": "@"}.get(ch, ch) for ch in r) for r in rows]
    return parse_board("\n".join(rows))


def load(path: str, limit: Optional[int] = None, min_moves: int = 0
         ) -> Iterator[Tuple[Instance, int, int]]:
    """Yield (instance, fogleman_moves, cluster_size); skips boards with walls."""
    count = 0
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) < 3:
                continue
            moves, board, cluster = int(parts[0]), parts[1], int(parts[2])
            if "x" in board or moves < min_moves:
                continue
            yield board_to_instance(board), moves, cluster
            count += 1
            if limit and count >= limit:
                return


def check_convention(path: str, sample: int = 200) -> Tuple[int, int]:
    """Return (#agree, #checked) between our BFS OPT and Fogleman's move count."""
    from .bfs import bfs_solve
    agree = checked = 0
    for inst, moves, _ in load(path, limit=sample):
        opt, _ = bfs_solve(inst)
        checked += 1
        agree += opt == moves
    return agree, checked
