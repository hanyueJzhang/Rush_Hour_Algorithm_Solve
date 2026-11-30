# Schedule (step by step)

Assumed final deadline: about Fri 2026-12-11 (to confirm). Status: ✅ done · 🔄 in progress · ⬜ not started

## Phase 0 — Already done
- ✅ Proposal (10/10) — feedback: generalize to n × m; vehicle lengths may vary
- ✅ Formulation: n × m board, Problems 1–3 (solvability, OPT, uniqueness)

## Phase 1 — Core engine (Mon 11/30 – Tue 12/1) · Hanyue
- ✅ 1.1 State (one int per vehicle), legal moves, board text format
- ✅ 1.2 BFS → Problems 1 & 2 (OPT + a solution, verified by `check_solution`)
- ✅ 1.3 Optimal-solution counting → Problem 3 (formulation example: OPT = 3, N = 5)
- ✅ 1.4 Unit tests (8 passing)
- ⬜ 1.5 Write up: BFS optimality proof, counting proof (move ↔ path bijection), O(|R|·k·max(n,m)) bound

## Phase 2 — Heuristic search (Tue 12/1 – Thu 12/3) · Qinchuan
- ✅ 2.1 A* with h1 = 1 + #blockers, h2 = h1 + 1 if a blocker is stuck
- ✅ 2.2 IDA* (linear memory)
- ⬜ 2.3 Write up: admissibility + consistency proofs for h1, h2
- ⬜ 2.4 (optional) stronger h3, e.g. blocker-dependency lower bound; must be proved admissible

## Phase 3 — Data & experiments (Tue 12/1 – Sat 12/5) · Xin
- ✅ 3.1 Random generator + "hardest layout in component"
- ✅ 3.2 Experiment harness → CSV (OPT, N, features, expansions, time)
- ✅ 3.3 Database loader; convention check: our BFS OPT = database move count on 320/320 sampled puzzles (incl. the 20 hardest). 476,118 of 2,577,412 boards have no walls and fit our formulation
- ✅ 3.4 Exp A — correctness: BFS / A*-h1 / A*-h2 agree on 75 generated + 1,260 database puzzles (`results/db_6x6.csv`, `experiments/run_database.py`)
- 🔄 3.5 Exp B — difficulty on 1,260 database puzzles (30 per OPT level 1–51): k ρ=0.62, density ρ=0.59, blockers ρ=0.27 with OPT. A* saves 87% expansions on easy puzzles but only 19% on OPT 41–51, and is slower in wall-clock overall. Remaining: plots, write-up
- ⬜ 3.6 Exp C — generalization: n = 6..10, density sweep, lengths {2,3} vs {2,3,4}; state-space growth, % solvable, A* savings vs BFS, A* vs IDA* time/memory
- ⬜ 3.7 Plots

## Phase 4 — Report (Sun 12/6 – Thu 12/10) · all
- ⬜ 4.1 Algorithms + proofs sections (Hanyue, Qinchuan)
- ⬜ 4.2 Experiments + discussion (Xin)
- ⬜ 4.3 Intro / related work (PSPACE-completeness) / conclusion
- ⬜ 4.4 Proofread, freeze numbers, submit (Fri 12/11)

## Optional
- ⬜ Walls (fixed blocked cells): 81% of the database uses them; easy to add as an extension
- ⬜ Count optimal solutions up to 'same vehicle, different distance' — almost no puzzle is UNIQUE under the strict definition
- ⬜ Klotski extension (only if everything above is finished)
