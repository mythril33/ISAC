"""The search of the baseline D2: reachable targets, dense brute force, DC caps, neighbours."""

import numpy as np
import pytest

from satisac import pa, scenarios, study
from satisac.array import UPA
from satisac.designs.backoff import (
    _Search,
    backoff_grid,
    best_backoff,
    compensate_drive,
    design_with_backoff,
    linear_part_power,
    pick,
)
from satisac.evaluate import evaluate
from satisac.scenario import Scenario

AMP = pa.Rapp(2.0)
TOL = study.SINDR_SLACK
MARGINS = study.DEFAULT_MARGIN_GRID_DB


def _db(x):
    return float(10 * np.log10(x))


def _scenario():
    """4x4 array, three users, one sensing direction (as in test_satisac_designs)."""
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = bw * np.array([[0.0, 0.0], [1.3, 0.0], [-0.9, 1.2]])
    target = bw * np.array([[0.5, -0.8]])
    return Scenario(arr, users, np.full(3, 100.0 / arr.n**2), target, AMP, n_sense=2)


def _start(p_max):
    return float(backoff_grid(AMP, p_max, 1)[0])


def _search(scn, target_db, p_max, offsets=None, margins=MARGINS, **kwargs):
    offsets = 0.75 * np.arange(14) if offsets is None else np.asarray(offsets)
    return best_backoff(
        scn,
        10 ** (target_db / 10),
        _start(p_max) + offsets,
        margins,
        rel_tol=TOL,
        p_drive_max=p_max,
        **kwargs,
    )


def _brute(scn, target_db, p_max, offsets, cap=None, steps=10):
    """Largest illumination over ``offsets``; the margin is bisected from the whole range."""
    gamma = 10 ** (target_db / 10)
    best = -np.inf
    for backoff_db in _start(p_max) + np.asarray(offsets):

        def achieved(res):
            if not res.feasible:
                return None
            ev = evaluate(scn, res.w)
            return ev if np.all(ev.sindr >= gamma * (1 - TOL)) else None

        res = design_with_backoff(scn, None, backoff_db, p_drive_max=p_max)
        lo, hi = 0.0, _db(res.value / gamma)
        found, w = achieved(res), res.info["w_design"]
        if found is None:
            continue
        for _ in range(steps):
            mid = 0.5 * (lo + hi)
            ev = achieved(
                design_with_backoff(
                    scn, gamma * 10 ** (mid / 10), backoff_db, p_drive_max=p_max, w0=w
                )
            )
            if ev is None:
                lo = mid
            else:
                hi, found = mid, ev
        if cap is None or found.dc_load <= cap:
            best = max(best, found.sensing_gain)
    return best


@pytest.fixture(scope="module")
def largest():
    """Four-user scene, drive limits and the D2 max-min SINDR of the study driver (dB).

    Here every margin of the grid either misses the three targets below or cannot be designed.
    """
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = scenarios.layout(np.zeros(2), 1.5 * bw, 4, 180.0)
    target = bw * np.array([[0.75, -0.9]])
    scn = Scenario(arr, users, np.full(4, 10**1.53 / arr.n**2), target, AMP, n_sense=2)
    limits = study.drive_limits(AMP, 24.0)
    mm = study.max_min(scn, limits, backoff_points=4, ce_blocks=1, ce_symbols=16)
    return scn, limits, mm["D2"]


@pytest.mark.parametrize("below_db", [0.05, 0.2, 0.45])
def test_targets_below_the_max_min_sindr_are_reached(largest, below_db):
    scn, limits, top_db = largest
    res, ev, _ = _search(scn, top_db - below_db, limits.p_gauss)
    assert res is not None
    assert _db(ev.sindr.min()) >= top_db - below_db - 0.01
    assert ev.p_in.max() <= limits.p_gauss * (1 + 1e-9)


# drive cap 1 dB; the largest D2 max-min SINDR is about 10.54 dB; the second range of offsets
# starts at the back-off where the load meets the cap of 0.6
@pytest.mark.parametrize(
    ("target_db", "free", "capped"),
    [
        (5.0, (0.0, 0.1, 0.2), (1.39, 1.49)),
        (9.5, (0.0, 0.1, 0.2), (1.39, 1.49)),
        (10.3, (0.35, 0.45), (1.39,)),
    ],
)
def test_search_reaches_a_dense_brute_force(target_db, free, capped):
    scn, p_max = _scenario(), 10**0.1
    _, _, table = _search(scn, target_db, p_max, refine_dc_caps=(0.6,))
    for cap, offsets in ((None, free), (0.6, capped)):
        row = pick(table, cap)
        reference = _brute(scn, target_db, p_max, offsets, cap)
        assert np.isfinite(reference)
        assert _db(row["sensing_gain"]) >= _db(reference) - 0.03


def test_result_for_a_cap_does_not_depend_on_other_caps():
    scn = _scenario()
    offsets = (0.0, 0.75, 1.5)
    _, _, alone = _search(scn, 5.0, 10.0, offsets, backoff_refine=1, refine_dc_caps=(0.9,))
    _, _, many = _search(scn, 5.0, 10.0, offsets, backoff_refine=1, refine_dc_caps=(0.8, 0.9, 0.7))
    a, b = pick(alone, 0.9), pick(many, 0.9)
    assert b["backoff_db"] == pytest.approx(a["backoff_db"], abs=1e-9)
    assert b["sensing_gain"] == pytest.approx(a["sensing_gain"], rel=1e-4)
    assert 0.9 * (1 - 2e-4) <= a["dc_load"] <= 0.9 * (1 + 1e-9)
    # nor does the result without a cap
    assert pick(many)["sensing_gain"] == pytest.approx(pick(alone)["sensing_gain"], rel=1e-4)


def test_cap_next_to_a_grid_value_does_not_block_the_interval_halving():
    """The load 0.7454 is met just beside the second grid value; the optimum lies beyond it."""
    scn = _scenario()
    offsets, margins = (0.5, 1.25, 2.0, 2.75), (0.0, 1.0, 2.0, 4.0)
    _, ev, _ = _search(scn, 9.5, 10.0, offsets, margins, backoff_refine=2)
    _, _, table = _search(
        scn, 9.5, 10.0, offsets, margins, backoff_refine=2, refine_dc_caps=(0.7454,)
    )
    assert pick(table)["sensing_gain"] == pytest.approx(ev.sensing_gain, rel=1e-4)
    # the optimum lies inside this cap, so the capped search must find it as well
    assert _db(pick(table, 0.7454)["sensing_gain"]) >= _db(ev.sensing_gain) - 0.01


@pytest.mark.parametrize(("offsets", "side"), [((0.4, 1.0, 2.5), 1), ((0.4, 1.9, 3.4), -1)])
def test_interval_halving_looks_at_both_neighbours(offsets, side):
    """The optimum (offset 1.4 dB) lies right or left of the best grid value."""
    scn = _scenario()
    centre, _, table = _search(scn, 9.5, 10.0, offsets, backoff_refine=0)
    assert centre.info["backoff_db"] - _start(10.0) == pytest.approx(offsets[1])
    assert {r["backoff_db"] for r in table} == set(_start(10.0) + np.array(offsets))
    best, ev, _ = _search(scn, 9.5, 10.0, offsets)
    assert side * (best.info["backoff_db"] - centre.info["backoff_db"]) > 0.2
    assert _db(ev.sensing_gain) >= _db(_brute(scn, 9.5, 10.0, (1.35, 1.45))) - 0.03


def test_interval_halving_around_the_nearest_miss():
    """Both grid values miss the target by less than 1 dB; the back-off between them meets it."""
    scn, offsets = _scenario(), (1.0, 3.0)
    res, ev, table = _search(scn, 10.5, 10.0, offsets, backoff_refine=0)
    assert res is None and ev is None
    assert max(r["excess_db"] for r in table) > -1.0
    res, ev, _ = _search(scn, 10.5, 10.0, offsets, backoff_refine=1)
    assert res is not None
    assert res.info["backoff_db"] == pytest.approx(_start(10.0) + 2.0)
    assert _db(ev.sindr.min()) >= 10.5 - 0.01


def test_margin_search_stops_by_the_achieved_sindr():
    scn, p_max = _scenario(), 10**0.1
    _, ev, table = _search(scn, 9.5, p_max, (0.0,), backoff_refine=0)
    excess = _db(ev.sindr.min() / (10**0.95 * (1 - TOL)))
    assert 0.0 <= excess <= _db(1 / (1 - TOL)) / 4 + 1e-9
    assert len(table) <= 9  # both ends, one or two grid values, a few divisions
    rows = sorted(table, key=lambda r: r["margin_db"])
    assert np.ptp([r["dc_load"] for r in rows]) < 1e-4  # every element at its limit
    # what the bound of the search rests on: the illumination falls with the margin
    assert np.all(np.diff([r["sensing_gain"] for r in rows]) < 0)
    # without divisions only grid values and the largest margin are designed
    _, ev0, table0 = _search(scn, 9.5, p_max, (0.0,), backoff_refine=0, refine=0)
    assert {r["margin_db"] for r in table0 if not r["max_min"]} <= set(MARGINS)
    assert ev0.sensing_gain < ev.sensing_gain


def test_hit_below_the_largest_margin_is_found_where_the_max_min_design_misses():
    """The achieved SINDR can have its maximum below the largest designable margin."""
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = bw * np.array([[-0.365, 1.134], [-0.169, -0.001], [1.094, 0.968], [-0.252, -0.462]])
    target = bw * np.array([[0.737, -0.942]])
    scn = Scenario(arr, users, np.full(4, 10**1.784 / arr.n), target, AMP, n_sense=2)
    offsets = (0.75,)
    max_min = design_with_backoff(scn, None, _start(10.0) + offsets[0])
    top_db = _db(evaluate(scn, max_min.w).sindr.min())
    res, ev, table = _search(scn, top_db + 0.12, 10.0, offsets, backoff_refine=0)
    assert not table[0]["meets_target"]  # the design with the largest margin
    assert res is not None
    assert _db(ev.sindr.min()) >= top_db + 0.12 - 0.01
    # a target far above the maximum is given up without a margin search
    _, _, table = _search(scn, top_db + 1.5, 10.0, offsets)
    assert len(table) == 1


def test_unequal_targets():
    scn, p_max = _scenario(), 0.704
    gamma = 10 ** (np.array([9.0, 10.5, 8.0]) / 10)
    res, ev, _ = best_backoff(
        scn,
        gamma,
        (_start(p_max),),
        (0.0, 1.0, 2.0),
        rel_tol=TOL,
        p_drive_max=p_max,
        backoff_refine=0,
    )
    assert res is not None
    ratio = ev.sindr / gamma
    assert 1 - TOL <= ratio.min() <= 1 + TOL


def test_cap_is_met_by_designs_with_unequal_element_powers():
    """With a total power limit the load is not that of equal drives and has to be corrected."""
    scn = _scenario()
    res, ev, _ = best_backoff(
        scn,
        10**0.5,
        _start(10.0) + np.array([2.0, 4.0, 6.0]),
        (0.0, 1.0, 2.0),
        hardware="total",
        rel_tol=TOL,
        dc_cap=0.5,
        backoff_refine=0,
    )
    assert ev.p_in.max() > 1.05 * ev.p_in.min()
    assert 0.5 * (1 - 2e-4) <= ev.dc_load <= 0.5 * (1 + 1e-9)


def _close_users():
    """Two users 0.4 beamwidths apart: the element powers of a total-power design differ."""
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users, target = bw * np.array([[0.0, 0.0], [0.4, 0.0]]), bw * np.array([[0.5, -0.8]])
    return Scenario(arr, users, np.full(2, 100.0 / arr.n**2), target, AMP, n_sense=2)


@pytest.mark.parametrize("caps", [(0.3,), (0.303, 0.3)])
def test_cap_whose_full_drive_backoff_is_power_limited(caps):
    """At full drive the load 0.3 needs a back-off at which the target cannot be designed.

    The designs drive the elements unequally and meet the cap at a smaller back-off. The search
    for the cap 0.303 finds the power limit; that must not change the result for 0.3.
    """
    _, _, table = best_backoff(
        _close_users(),
        10**0.41,
        _start(10.0) + np.array([6.0, 8.0]),
        (0.0, 1.0, 2.0),
        hardware="total",
        rel_tol=TOL,
        backoff_refine=0,
        refine_dc_caps=caps,
    )
    row = pick(table, 0.3)
    assert row is not None
    assert row["backoff_db"] - _start(10.0) == pytest.approx(7.911, abs=0.01)
    assert 0.3 * (1 - 2e-4) <= row["dc_load"] <= 0.3 * (1 + 1e-9)


def test_cap_backoff_steps_back_where_unequal_targets_have_no_design():
    gamma = 10 ** np.array([0.41, 0.40])
    search = _Search(_close_users(), gamma, (0.0,), "total", TOL, "output", 10.0, 0, {})
    lowest = _start(10.0) + 7.0
    start = search.full_drive_backoff(0.3, lowest)
    backoff_db = search.cap_backoff(0.3, lowest, 3)
    assert not any(r["designed"] for r in search.rows[start])
    assert lowest < backoff_db < start
    loads = [r["dc_load"] for r in search.rows[backoff_db] if r["designed"]]
    assert loads and min(loads) <= 0.3


def test_drive_compensation_accepts_the_power_violation_of_the_solver():
    scn = _scenario()
    top = float(linear_part_power(AMP, 0.7))
    w = np.zeros((scn.n, 1), dtype=complex)
    for excess, expected in ((5e-5, True), (3e-4, False)):
        w[:, 0] = np.sqrt(top * (1 + excess))
        w_in, reachable = compensate_drive(AMP, w, 0.7)
        assert reachable is expected
        assert np.abs(w_in).max() ** 2 <= 0.7 * (1 + 1e-12)


def test_pick_uses_the_rows_of_the_search_for_that_cap():
    def row(gain, load, caps, meets=True):
        return {"meets_target": meets, "sensing_gain": gain, "dc_load": load, "caps": caps}

    table = [
        row(1.0, 0.5, (None, 0.6)),
        row(2.0, 0.55, (0.55,)),  # designed for another cap
        row(3.0, 0.7, (None, 0.6)),  # over the cap 0.6
        row(9.0, 0.5, (None, 0.6), meets=False),
    ]
    assert pick(table, 0.6)["sensing_gain"] == 1.0
    assert pick(table)["sensing_gain"] == 3.0
    assert pick(table, 0.55)["sensing_gain"] == 2.0
    assert pick(table, 0.58)["sensing_gain"] == 2.0  # not searched for: all rows count
    assert pick(table, 0.1) is None


# ---- limit on the error-vector magnitude


@pytest.mark.parametrize(("target_db", "evm_max"), [(2.0, 0.15), (5.0, 0.10)])
def test_limit_on_the_error_vector_magnitude_against_a_dense_grid(target_db, evm_max):
    """Every row that counts meets the limit, and the search finds the best of a dense grid."""
    scn, p_max = _scenario(), 10**0.1
    memo = {}
    _, free, _ = _search(scn, target_db, p_max, memo=memo)
    made = len(memo)
    res, ev, table = _search(scn, target_db, p_max, memo=memo, evm_max=evm_max)
    assert len(memo) > made  # further designs next to those of the first search
    gamma = 10 ** (target_db / 10)
    for row in table:
        if row["designed"]:
            seen = row["evaluation"]
            meets = seen.evm.max() <= evm_max and seen.sindr.min() >= gamma * (1 - TOL)
            assert row["meets_target"] == meets
            assert (row["excess_db"] >= 0.0) == meets
    assert free.evm.max() > evm_max  # the limit binds
    assert 0.98 * evm_max <= ev.evm.max() <= evm_max
    assert ev.sensing_gain < free.sensing_gain
    np.testing.assert_allclose(evaluate(scn, res.w).evm, ev.evm, rtol=1e-12)
    # dense grid around the point found: back-offs 0.2 dB apart, margins 0.25 dB
    found = pick(table)
    backoffs = found["backoff_db"] + 0.2 * np.arange(-3, 4)
    best = -np.inf
    for backoff_db in backoffs[backoffs >= _start(p_max)]:
        top = design_with_backoff(scn, None, backoff_db, p_drive_max=p_max)
        largest_db = _db(top.value / gamma)
        for margin_db in np.arange(0.0, min(largest_db, found["margin_db"] + 2.0), 0.25):
            trial = design_with_backoff(
                scn,
                gamma * 10 ** (margin_db / 10),
                backoff_db,
                p_drive_max=p_max,
                w0=top.info["w_design"],
            )
            seen = evaluate(scn, trial.w)
            if trial.feasible and seen.evm.max() <= evm_max:
                if seen.sindr.min() >= gamma * (1 - TOL):
                    best = max(best, seen.sensing_gain)
    assert _db(ev.sensing_gain) >= _db(best) - 0.02


def test_limit_met_below_the_largest_margin_only():
    """For close users the error-vector magnitude rises again towards the largest margin.

    There the design with the largest margin misses the limit by about 2 dB, more than
    ``NEAR_DB``, while designs 1 to 3 dB below it meet the limit.
    """
    scn, offsets = _close_users(), (3.0,)
    top = design_with_backoff(scn, None, _start(10.0) + offsets[0])
    top_db, w = _db(top.value), top.info["w_design"]
    evm = {
        below: evaluate(
            scn,
            design_with_backoff(
                scn, 10 ** ((top_db - below) / 10), _start(10.0) + offsets[0], w0=w
            ).w,
        ).evm.max()
        for below in (6.0, 4.0, 2.0, 1.0, 0.2)
    }
    evm[0.0] = evaluate(scn, top.w).evm.max()
    values = list(evm.values())
    assert values[0] > values[1] > values[2] < values[3] < values[4] < values[5]
    limit = 1.01 * evm[2.0]
    assert 2 * _db(evm[0.0] / limit) > 2.0
    for below in (6.0, 3.0):  # the target; the second one leaves little room for a margin
        res, ev, table = _search(
            scn, top_db - below, 10.0, offsets, backoff_refine=0, evm_max=limit
        )
        assert res is not None and ev.evm.max() <= limit
        assert not table[0]["meets_target"]
        assert 1.0 < below - pick(table)["margin_db"] < 3.0
    # a limit below the minimum is given up after a few designs
    res, _, table = _search(
        scn, top_db - 6.0, 10.0, offsets, backoff_refine=0, evm_max=0.9 * evm[2.0]
    )
    assert res is None and len(table) <= 5


def test_limit_met_in_a_narrow_range_of_margins():
    """The limit is 0.05 dB above the smallest value: none of the few first margins meets it."""
    scn, offset = _close_users(), 7.0
    top = design_with_backoff(scn, None, _start(10.0) + offset)
    top_db, w = _db(top.value), top.info["w_design"]

    def evm(below):
        aim = 10 ** ((top_db - below) / 10)
        res = design_with_backoff(scn, aim, _start(10.0) + offset, w0=w)
        return evaluate(scn, res.w).evm.max()

    below = np.arange(0.0, 4.01, 0.1)
    values = np.array([evm(b) for b in below])
    limit = values.min() * 10 ** (0.052 / 20)
    probes = (0.0, 0.5, 1.5, 3.0)
    assert all(evm(b) > limit for b in probes)
    res, ev, table = _search(scn, top_db - 6.0, 10.0, (offset,), backoff_refine=0, evm_max=limit)
    assert res is not None and ev.evm.max() <= limit
    margin = pick(table)["margin_db"]
    assert min(abs(6.0 - margin - b) for b in probes) > 0.05
    inside = below[values <= limit]
    assert inside.min() - 0.1 <= 6.0 - margin <= inside.max() + 0.1


def test_limit_that_no_design_misses_changes_no_search():
    """At the smallest back-off the largest margin misses the SINDR target, not the limit."""
    scn, offsets = _close_users(), (0.0, 1.0, 2.0)
    best = max(
        design_with_backoff(scn, None, _start(10.0) + x, p_drive_max=10.0).value for x in offsets
    )
    free, limited = (
        _search(scn, _db(best) - 4.0, 10.0, offsets, evm_max=evm_max) for evm_max in (None, 1e3)
    )
    assert [(r["backoff_db"], r["margin_db"], r["meets_target"]) for r in free[2]] == [
        (r["backoff_db"], r["margin_db"], r["meets_target"]) for r in limited[2]
    ]
    np.testing.assert_array_equal(free[0].w, limited[0].w)


def test_earlier_designs_do_not_change_a_search_under_the_limit():
    scn, p_max, evm_max = _scenario(), 10**0.1, 0.12
    offsets = (0.0, 0.75, 1.5, 2.25, 3.0)
    memo = {}
    _search(scn, 3.0, p_max, offsets, memo=memo, refine_dc_caps=(0.6,))
    kwargs = {"evm_max": evm_max, "dc_cap": 0.6}
    _, again, _ = _search(scn, 3.0, p_max, offsets, memo=memo, only_dc_cap=True, **kwargs)
    _, fresh, table = _search(scn, 3.0, p_max, offsets, **kwargs)
    assert again.sensing_gain == pytest.approx(fresh.sensing_gain, rel=1e-3)
    assert again.dc_load <= 0.6 * (1 + 1e-9) and again.evm.max() <= evm_max
    assert {c for r in table for c in r["caps"]} == {None, 0.6}
    _, _, alone = _search(scn, 3.0, p_max, offsets, memo=memo, only_dc_cap=True, **kwargs)
    assert {c for r in alone for c in r["caps"]} <= {0.6}
