# Rush Hour: exact solving, difficulty, and generalization (CSE 202)

Hanyue Zhang, Qinchuan Zhang, Xin Chen

Solvers for generalized Rush Hour on an n × m board with any number of vehicles,
following our project formulation:

- **Problem 1 (solvability)** and **Problem 2 (minimum moves):** `bfs_solve`, `astar`, `idastar`
- **Problem 3 (uniqueness of the optimum):** `bfs_count` counts optimal move sequences exactly
  (or with `cap=2` for UNIQUE vs MULTIPLE)

One move = sliding one vehicle any nonzero distance; the exit move OUT also counts as one move.

## Layout

```
rushhour/
  model.py       instances, layouts (one int per vehicle), legal moves, board text format
  bfs.py         BFS solve, optimal-solution counting, component exploration, distances to goal
  heuristics.py  h_zero, h_blockers (1 + #blockers), h_blockers_plus (+1 if a blocker is stuck)
  astar.py       A* graph search (consistent heuristics, no reopening)
  idastar.py     IDA* (linear memory)
  generator.py   random instances, hardest layout in a component
tests/           pytest: formulation example (OPT = 3, N = 5), A*/IDA* vs BFS on random boards
experiments/     run_experiments.py: CSV of OPT, features, expansions and time per solver
```

## Usage

```sh
pip install -r requirements.txt
python -m pytest -q
python -m experiments.run_experiments --sizes 5 6 7 --k 6 8 10 --trials 20 --hard --out results.csv
```

```python
from rushhour import parse_board, bfs_count, astar, h_blockers_plus
inst = parse_board("""
...CC.
...A..
XX.A..
..BBB.
......
......
""")
print(bfs_count(inst))               # (3, 5)
print(astar(inst, h_blockers_plus))  # (3, [(2, -2), (1, 2), (0, 0)])  vehicle ids: X=0, A=1, B=2, C=3; (0, 0) = OUT
```

Board format: one line per row, `.` empty, `XX` the target (its row is the exit row,
exit on the right), any other character a vehicle.

## Plan

| Who | Work |
|---|---|
| Hanyue | engine, BFS, counting, tests; correctness and complexity proofs |
| Qinchuan | A*, IDA*, heuristics; admissibility and consistency proofs |
| Xin | generator, 6×6 dataset loader, experiment harness, plots |

Experiments: (1) all solvers agree on OPT; (2) difficulty: at-a-glance features
(blockers, density, k) vs solver effort (OPT, expansions, component size, N);
(3) generalization: board size 6–10, density, vehicle lengths {2,3} vs {2,3,4}.
