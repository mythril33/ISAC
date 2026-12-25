"""How a front of stored designs is read (satisac.post.fronts)."""

import itertools

import pytest

from satisac.post.fronts import sources


def test_each_target_takes_the_best_admissible_design_at_or_above_it():
    targets = [-10.0, -5.0, 0.0, 5.0, 8.0]
    values = [-3.1, -2.8, -2.2, -2.5, -4.0]
    assert sources(targets, values, [True] * 5) == [2, 2, 2, 3, 4]


def test_nothing_is_taken_from_a_lower_target():
    # the best design of all is at the lowest target: no higher target may use it
    assert sources([0.0, 3.0, 6.0], [-1.0, -2.0, -3.0], [True] * 3) == [0, 1, 2]


def test_a_design_that_is_not_admissible_is_never_taken():
    targets, values = [0.0, 3.0, 6.0], [-3.0, -1.0, -2.0]
    # the middle design is not admissible: nobody takes it, and it keeps its own value, which is
    # larger than that of the admissible design above it
    assert sources(targets, values, [True, False, True]) == [2, 1, 2]
    # nothing is read lower than computed: a design that is not admissible keeps its own ...
    assert sources(targets, [-1.0, -2.0, -3.0], [False, True, True]) == [0, 1, 2]
    # ... unless an admissible design above it is strictly better
    assert sources(targets, [-3.0, -2.0, -2.5], [False, True, True]) == [1, 1, 2]
    assert sources(targets, [-2.0, -2.0, -2.5], [False, True, True]) == [0, 1, 2]
    assert sources(targets, values, [True, True, False]) == [1, 1, 2]
    assert sources(targets, values, [False] * 3) == [0, 1, 2]


def test_no_value_is_read_lower_than_it_was_computed():
    targets = [float(i) for i in range(10)]
    for seed in range(60):
        values = [((seed * 7919 + i * 104729) % 1000) / 100.0 for i in range(10)]
        ok = [((seed * 31 + i * 17) % 4) != 0 for i in range(10)]
        taken = sources(targets, values, ok)
        for i, j in enumerate(taken):
            assert values[j] >= values[i] and targets[j] >= targets[i]
            assert j == i or ok[j]
        read = [values[j] for i, j in enumerate(taken) if ok[i]]
        assert all(a >= b for a, b in itertools.pairwise(read))


def test_an_entry_keeps_its_own_design_against_an_equal_one_above():
    assert sources([0.0, 3.0, 6.0], [-2.0, -2.0, -2.0], [True] * 3) == [0, 1, 2]
    assert sources([0.0, 3.0, 6.0], [-2.5, -2.0, -2.0], [True] * 3) == [1, 1, 2]


def test_the_order_of_the_entries_does_not_matter():
    targets = [-10.0, -5.0, 0.0, 5.0, 8.0]
    values = [-3.1, -2.8, -2.2, -2.5, -4.0]
    ok = [True, True, True, False, True]
    want = {targets[i]: targets[j] for i, j in enumerate(sources(targets, values, ok))}
    for perm in itertools.permutations(range(5)):
        t, v, a = ([x[i] for i in perm] for x in (targets, values, ok))
        assert {t[i]: t[j] for i, j in enumerate(sources(t, v, a))} == want


def test_the_values_read_do_not_rise_with_the_target():
    targets = [float(i) for i in range(12)]
    for seed in range(50):
        values = [((seed * 7919 + i * 104729) % 1000) / 100.0 for i in range(12)]
        taken = sources(targets, values, [True] * 12)
        read = [values[j] for j in taken]
        assert all(a >= b for a, b in itertools.pairwise(read))
        assert all(targets[j] >= targets[i] and values[j] >= values[i] for i, j in enumerate(taken))


def test_lengths_must_agree():
    with pytest.raises(ValueError):
        sources([0.0, 1.0], [1.0], [True, True])
