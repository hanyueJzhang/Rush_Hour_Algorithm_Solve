# Schedule — deadline Mon 2026-11-30, 11:59 PM (Arizona time)

Status: ✅ done · 🔄 in progress · ⬜ not started

## Code and experiments
- ✅ Engine: state, moves, BFS (P1, P2), optimal-solution counting (P3); 8 tests pass
- ✅ A* with h1, h2; IDA*
- ✅ Exp A — correctness: 1,644 instances, all solvers agree; DB convention check 320/320
- ✅ Exp B — difficulty on 1,260 database puzzles (`results/db_6x6.csv`)
- ✅ Exp C — boards 6–10, lengths {2,3} vs {2,3,4} (`results/scaling_random.csv`, `results/scaling_hard.csv`)
- ✅ A* vs IDA* on database puzzles OPT 1–14 (`results/idastar.csv`): IDA* blows up from OPT ≥ 8
- ✅ Figures (`experiments/make_figures.py` → `report/figures/`)

## Report (`report/report.tex` → `report/report.pdf`, 8 pages)
- ✅ Draft: formulation summary, BFS + counting proofs, h1/h2 admissibility + consistency proofs, experiments, discussion
- ⬜ Team review: check proofs (Thm 6, 7), wording, numbers
- ⬜ Fill in the "Contributions" paragraph (who did what)
- ✅ IDA* results added (Table 5)
- ⬜ Check course requirements (page limit, template) and submit before 11:59 PM

## Optional / future work
- ⬜ Walls (81% of the database uses them)
- ⬜ Count optimal solutions up to equivalent moves
- ⬜ Stronger heuristic (blocker dependency graph / pattern database)
- ⬜ Klotski
