import random

import pytest

from rushhour import (Instance, Vehicle, astar, bfs_count, bfs_solve, h_blockers,
                      h_blockers_plus, h_zero, idastar, parse_board)
from rushhour.generator import hardest_in_component, random_instance

# Example from the formulation: OPT = 3 and N = 5.
EXAMPLE = """
...CC.
...A..
XX.A..
..BBB.
......
......
"""


def example():
    return Instance(6, 6, 3, [Vehicle("H", 2, 3, 1), Vehicle("V", 2, 2, 4),
                              Vehicle("H", 3, 4, 3), Vehicle("H", 2, 1, 4)])


def test_parse_matches_manual():
    assert parse_board(EXAMPLE).start == example().start


def test_example_opt_and_count():
    inst = example()
    opt, sol = bfs_solve(inst)
    assert opt == 3 and inst.check_solution(sol)
    assert bfs_count(inst) == (3, 5)
    assert bfs_count(inst, cap=2) == (3, 2)


def test_trivial_and_unsolvable():
    assert bfs_count(parse_board("XX\n..")) == (1, 1)
    # horizontal blocker in the exit row: unsolvable
    inst = parse_board(".....\nXX.AA\n.....")
    assert bfs_count(inst) == (None, 0)
    assert astar(inst, h_blockers_plus) == (None, None)


@pytest.mark.parametrize("h", [h_zero, h_blockers, h_blockers_plus])
def test_astar_agrees_with_bfs_on_random(h):
    rng = random.Random(202)
    for _ in range(60):
        inst = random_instance(5, 5, rng.randint(3, 7), rng=rng)
        opt_bfs, _ = bfs_solve(inst)
        opt_a, sol = astar(inst, h)
        assert opt_a == opt_bfs
        if sol:
            assert inst.check_solution(sol)


def test_heuristics_admissible_on_hard_layouts():
    rng = random.Random(7)
    found = 0
    for _ in range(40):
        res = hardest_in_component(random_instance(5, 5, 7, rng=rng))
        if res is None:
            continue
        inst, opt, _ = res
        found += 1
        assert bfs_solve(inst)[0] == opt
        assert h_blockers(inst, inst.start) <= opt
        assert h_blockers_plus(inst, inst.start) <= opt
        assert idastar(inst, h_blockers_plus, max_depth=opt)[0] == opt
    assert found > 0


def test_dataset_board_parsing():
    from rushhour.dataset import board_to_instance
    # Formulation example in Fogleman's format: 'A' is the target, 'o' empty.
    board = "oooDDo" "oooBoo" "AAoBoo" "ooCCCo" "oooooo" "oooooo"
    inst = board_to_instance(board)
    assert bfs_count(inst) == (3, 5)
