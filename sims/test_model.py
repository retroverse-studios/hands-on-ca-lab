"""Checks on the rule book.   python3 test_model.py"""
import random

from rule_model import W, ROWS, WALL, step, dot_seed, weave, flip, Loom, Reading, Run


def bits(s):
    return [1 if c == "#" else 0 for c in s]


def test_rule_30_from_a_dot():
    # The first rows of Rule 30, as printed everywhere since Wolfram, 1983.
    cloth = weave(bits("....#...."), 30, 4, edge=WALL)
    assert cloth[1] == bits("...###..."), cloth[1]
    assert cloth[2] == bits("..##..#.."), cloth[2]
    assert cloth[3] == bits(".##.####."), cloth[3]


def test_rule_90_is_xor_of_neighbours():
    rng = random.Random(1)
    row = [rng.randrange(2) for _ in range(W)]
    out = step(row, 90)
    assert all(out[i] == row[i - 1] ^ row[(i + 1) % W] for i in range(W))


def test_rule_0_and_255_and_204():
    row = dot_seed()
    assert sum(step(row, 0)) == 0
    assert sum(step(row, 255)) == W
    assert step(row, 204) == row          # 204 copies the row above


def test_wrap_and_wall_differ_only_at_the_ends():
    row = [0] * W
    row[0] = 1
    assert step(row, 2)[W - 1] == 1       # 001 -> 1: the dot's left neighbour, round the edge
    assert step(row, 2, edge=WALL)[W - 1] == 0


def test_flip_twice_is_no_change():
    for case in range(8):
        assert flip(flip(30, case), case) == 30
        assert flip(30, case) != 30


def test_loom_keeps_its_rows():
    loom = Loom(rule=110)
    for _ in range(200):
        loom.weave()
    assert len(loom.cloth) == ROWS and loom.woven == 201
    assert loom.cloth[-1] == step(loom.cloth[-2], 110)


def test_reading_is_solved_by_the_hidden_rule():
    for seed in range(40):
        r = Reading(random.Random(seed), hard=seed % 2 == 1)
        r.guess = r.hidden
        assert r.solved()
        # one answer at a time gets there too
        r.guess = 0
        for case in range(8):
            if (r.hidden >> case) & 1:
                r.flip(case)
        assert r.solved() and r.flips == bin(r.hidden).count("1")


def test_run_ends_on_a_live_cell_and_not_before():
    run = Run(random.Random(3), [255], stretch=1000)   # rule 255 fills every row
    n = 0
    while not run.over:
        run.row(0)
        n += 1
    assert n == ROWS - Run.SHUTTLE_ROW - 1 or n == ROWS - Run.SHUTTLE_ROW, n
    run = Run(random.Random(3), [0], stretch=1000, dots=0)
    for _ in range(500):
        run.row(1)
    assert not run.over and run.score == 500


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
    print(f"{len(tests)} checks passed")
