"""Designs D0-D4: agreement between independent solvers, bounds, and limiting cases."""

from dataclasses import replace

import numpy as np
import pytest

from satisac import pa
from satisac.array import UPA
from satisac.designs import constant_envelope, firstorder
from satisac.designs.backoff import (
    best_backoff,
    compensate_drive,
    design_with_backoff,
    linear_part_power,
    pick,
)
from satisac.designs.certificate import dual_bound
from satisac.designs.constant_envelope import (
    check_through_amplifier,
    saturated_amplitude,
    solve_blocks,
    solve_constant_envelope,
)
from satisac.designs.firstorder import solve_first_order
from satisac.designs.sdr import solve_sdr
from satisac.evaluate import evaluate, evaluate_monte_carlo
from satisac.scenario import Scenario

GAMMA = 10 ** (5 / 10)


def _scenario(amp=None, close=False):
    """4x4 array, three users (two 0.6 beamwidths apart if ``close``), one sensing direction."""
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    sep = 0.6 if close else 1.3
    users = np.array([[0.0, 0.0], [sep * bw, 0.0], [-0.9 * bw, 1.2 * bw]])
    target = np.array([[0.5 * bw, -0.8 * bw]])
    return Scenario(
        arr, users, np.full(3, 100.0 / arr.n**2), target, amp or pa.Rapp(2.0), n_sense=2
    )


def _linear_sinr(scn, w):
    """Textbook SINR of a linear precoder with ideal amplifiers, not using the package code."""
    rx = np.abs(scn.hh @ w) ** 2
    signal = np.array([rx[k, k] for k in range(scn.k)])
    return signal / (rx.sum(axis=1) - signal + 1.0)


@pytest.mark.parametrize("hardware", ["total", "per_element"])
def test_first_order_solver_agrees_with_the_semidefinite_program(hardware):
    scn = _scenario(close=True)
    ref = solve_sdr(scn, GAMMA, hardware)
    res = solve_first_order(scn, GAMMA, hardware)
    assert ref.feasible and res.feasible
    assert res.value == pytest.approx(ref.value, rel=2e-4)
    # both precoders meet the constraints they were designed for
    for w in (ref.w, res.w):
        assert np.all(_linear_sinr(scn, w) >= GAMMA * (1 - 1e-3))
        p = np.sum(np.abs(w) ** 2, axis=1)
        limit = p.sum() / scn.n if hardware == "total" else p.max()
        assert limit <= 1.0 + 1e-3
        gain = np.sum(np.abs(scn.a_target.conj() @ w) ** 2, axis=1).min()
        assert gain == pytest.approx(ref.value, rel=2e-3)


@pytest.mark.parametrize("hardware", ["total", "per_element"])
def test_dual_certificate_closes_the_gap(hardware):
    scn = _scenario(close=True)
    res = solve_first_order(scn, GAMMA, hardware)
    bound, info = dual_bound(scn, res.w, GAMMA, hardware)
    assert bound >= res.value * (1 - 1e-9)
    assert bound == pytest.approx(res.value, rel=1e-5)
    assert np.all(info["lambda"] >= 0) and np.all(info["mu"] >= 0)
    assert info["nu"].sum() == pytest.approx(1.0)


def test_dual_bound_is_valid_for_a_poor_precoder():
    """Weak duality: the bound holds whatever precoder the multipliers are fitted to."""
    scn = _scenario()
    best = solve_first_order(scn, GAMMA, "per_element").value
    w = np.random.default_rng(5).normal(size=(scn.n, scn.n_streams)) * 0.2 + 0j
    bound, _ = dual_bound(scn, w, GAMMA, "per_element")
    assert bound >= best * (1 - 1e-6)


def test_per_element_limit_costs_nothing_for_separated_beams_and_little_for_close_ones():
    for close, max_loss_db in ((False, 0.05), (True, 1.0)):
        scn = _scenario(close=close)
        d0 = solve_first_order(scn, GAMMA, "total").value
        d1 = solve_first_order(scn, GAMMA, "per_element").value
        assert d1 <= d0 * (1 + 1e-6)
        assert 10 * np.log10(d0 / d1) <= max_loss_db


def test_one_beam_limit():
    """User and sensing direction coincide, slack target: every design is the full beam."""
    arr = UPA(4, 4)
    u = np.array([[0.1, -0.05]])
    scn = Scenario(arr, u, np.array([1.0]), u, pa.Rapp(2.0), n_sense=1)
    full = arr.n**2
    for hardware in ("total", "per_element"):
        assert solve_first_order(scn, 1.0, hardware).value == pytest.approx(full, rel=1e-5)
    ce = solve_constant_envelope(scn, 1.0, 64, np.random.default_rng(0), a_out=1.0)
    assert ce.sensing_gain == pytest.approx(full, rel=1e-4)


@pytest.mark.parametrize("cap", [0.7, 10.0])
def test_one_beam_limit_through_the_amplifiers(cap):
    """One beam through real amplifiers: every element at the drive cap, fully coherent output.

    The known answer is ``N^2`` times the output power of one amplifier at the cap. The series
    truncation puts the last few 1e-4 of the output power on the diagonal, hence the tolerance.
    """
    arr = UPA(4, 4)
    u = np.array([[0.1, -0.05]])
    scn = Scenario(arr, u, np.array([1.0]), u, pa.Rapp(2.0), n_sense=1)
    known = arr.n**2 * float(pa.output_power(scn.amp, np.asarray(cap)))
    d3 = solve_first_order(scn, 1.0, "amplifier", p_drive_max=cap)
    assert d3.feasible
    assert evaluate(scn, d3.w).sensing_gain == pytest.approx(known, rel=1e-3)
    d2, ev2, _ = best_backoff(scn, 1.0, p_drive_max=cap)
    assert d2.feasible
    assert ev2.sensing_gain == pytest.approx(known, rel=1e-3)
    assert ev2.p_in.max() <= cap * (1 + 1e-6)


def test_amplifier_aware_design_is_feasible_and_below_the_per_element_bound():
    scn = _scenario(close=True)
    d1 = solve_first_order(scn, GAMMA, "per_element")
    d3 = solve_first_order(scn, GAMMA, "amplifier", w0=d1.w)
    assert d3.feasible
    ev = evaluate(scn, d3.w)
    assert np.all(ev.sindr >= GAMMA * (1 - 1e-3))
    assert ev.sensing_gain == pytest.approx(d3.value, rel=2e-3)
    assert ev.sensing_gain <= d1.value * (1 + 1e-6)
    assert np.all(ev.p_in <= 10.0 * (1 + 1e-3))
    # the achieved numbers hold in a time-domain simulation of the amplifiers
    mc = evaluate_monte_carlo(scn, d3.w, 200_000, np.random.default_rng(11))
    np.testing.assert_allclose(mc.sindr, ev.sindr, rtol=0.03)
    np.testing.assert_allclose(mc.illum_total, ev.illum_total, rtol=0.03)


def test_upper_bound_construction_of_proposition_1():
    """[B W, C_d^(1/2)] is per-element feasible with the same SINDR and illumination."""
    scn = _scenario(close=True)
    d3 = solve_first_order(scn, GAMMA, "amplifier")
    ev = evaluate(scn, d3.w)
    vals, vecs = np.linalg.eigh(ev.c_d)
    root = vecs * np.sqrt(np.clip(vals, 0.0, None))
    w_eq = np.concatenate([ev.b[:, None] * d3.w, root], axis=1)
    assert np.sum(np.abs(w_eq) ** 2, axis=1).max() <= 1.0 + 1e-9
    np.testing.assert_allclose(_linear_sinr(scn, w_eq), ev.sindr, rtol=1e-8)
    gain = np.sum(np.abs(scn.a_target.conj() @ w_eq) ** 2, axis=1)
    np.testing.assert_allclose(gain, ev.illum_total, rtol=1e-8)


def test_dc_cap_is_respected_and_costs_illumination():
    scn = _scenario()
    free = solve_first_order(scn, GAMMA, "amplifier")
    capped = solve_first_order(scn, GAMMA, "amplifier", dc_cap=0.6)
    assert capped.feasible
    ev = evaluate(scn, capped.w)
    assert ev.dc_load <= 0.6 * (1 + 1e-3)
    # the cap binds, and it binds on the envelope law (a cap on the mean-power law, which is
    # larger for a Gaussian signal, would stop about 6 % earlier)
    assert ev.dc_load >= 0.6 * (1 - 5e-3)
    assert ev.dc_load_rms > 0.6 * 1.03
    assert evaluate(scn, free.w).dc_load > 0.6
    assert capped.value < free.value


def test_drive_compensation_makes_the_linear_part_equal_the_design():
    scn = _scenario()
    rng = np.random.default_rng(7)
    w = 0.25 * (rng.standard_normal((16, 4)) + 1j * rng.standard_normal((16, 4)))
    w_in, reachable = compensate_drive(scn.amp, w, p_drive_max=10.0)
    assert reachable
    ev = evaluate(scn, w_in)
    np.testing.assert_allclose(ev.b[:, None] * w_in, w, rtol=1e-8, atol=1e-10)
    assert np.all(ev.p_in >= np.sum(np.abs(w) ** 2, axis=1))  # compression needs more drive
    # a row that asks for more than the drive limit gives is flagged and driven at the limit
    top = float(linear_part_power(scn.amp, 1.0))
    w_big = w * np.sqrt(1.5 * top / np.sum(np.abs(w[0]) ** 2))
    w_in, reachable = compensate_drive(scn.amp, w_big, p_drive_max=1.0)
    assert not reachable
    assert np.sum(np.abs(w_in[0]) ** 2) == pytest.approx(1.0)


def test_back_off_search_returns_an_operating_point_that_meets_the_target():
    scn = _scenario()
    grid, margins = (1.5, 4.0), (0.0, 2.0)
    # at 1.5 dB the target of 5 dB needs a margin between the last grid value and the largest
    # designable margin (8.6 dB); this is better than any back-off nearer to 4 dB
    best, ev, table = best_backoff(scn, GAMMA, grid, margin_grid_db=margins)
    assert best.info["backoff_db"] == 1.5
    assert 2.0 < pick(table)["margin_db"] < 8.6
    assert np.all(ev.sindr >= GAMMA * (1 - 1e-4))
    # at 9.5 dB the best back-off lies between the grid values
    gamma = 10**0.95
    coarse, ev_c, table = best_backoff(
        scn, gamma, grid, margin_grid_db=margins, refine=0, backoff_refine=0
    )
    assert coarse is not None
    assert {r["backoff_db"] for r in table} == set(grid)
    _, ev_m, table_m = best_backoff(scn, gamma, grid, margin_grid_db=margins, backoff_refine=0)
    assert len(table_m) > len(table)  # margins between the tried values were added
    assert {r["backoff_db"] for r in table_m} == set(grid)
    best, ev, table = best_backoff(scn, gamma, grid, margin_grid_db=margins)
    # the back-off between the grid values is searched too, and it pays here
    assert len({r["backoff_db"] for r in table}) > 2
    assert best.info["backoff_db"] not in grid
    assert ev.sensing_gain > ev_m.sensing_gain * 1.01 >= ev_c.sensing_gain * 1.01
    assert np.all(ev.sindr >= gamma * (1 - 1e-4))
    # the refined margin is smaller, the target is met more tightly, the illumination is larger
    assert ev.sindr.min() <= ev_c.sindr.min() * (1 + 1e-9)
    assert ev.sindr.min() <= gamma * 10**0.001  # within 0.01 dB of the target
    # the radiated linear part is the ideal-amplifier design of the chosen back-off
    np.testing.assert_allclose(ev.b[:, None] * best.w, best.info["w_design"], rtol=1e-7, atol=1e-9)
    d1 = solve_first_order(scn, gamma, "per_element").value
    d3 = solve_first_order(scn, gamma, "amplifier", w0=best.w)
    assert ev.sensing_gain <= d1 * (1 + 1e-6)
    assert d3.value >= ev.sensing_gain * (1 - 1e-3)  # started from D2, D3 cannot do worse
    # default grid: starts where the drive limit puts the linear part, and finds a point too
    limited, ev_l, table_l = best_backoff(scn, GAMMA, margin_grid_db=(0.0, 2.0), p_drive_max=0.7)
    assert limited is not None and np.all(ev_l.p_in <= 0.7 * (1 + 1e-6))
    assert table_l[0]["backoff_db"] == pytest.approx(
        -10 * np.log10(float(linear_part_power(scn.amp, 0.7))), abs=1e-5
    )


def test_input_referred_variant_feeds_the_design_unchanged():
    scn = _scenario()
    res = design_with_backoff(scn, GAMMA, 3.0, reference="input")
    np.testing.assert_allclose(np.sum(np.abs(res.w) ** 2, axis=1).max(), 10**-0.3, rtol=1e-4)
    assert res.info["w_design"] is res.w
    with pytest.raises(ValueError):
        design_with_backoff(scn, GAMMA, 3.0, reference="other")


def test_constant_envelope_block_metrics_and_bound():
    scn = _scenario()
    d1 = solve_first_order(scn, GAMMA, "per_element")
    a_out = saturated_amplitude(scn.amp)
    ce = solve_constant_envelope(scn, GAMMA, 128, np.random.default_rng(2), w_init=d1.w)
    assert ce.info["feasible"]
    assert ce.a_out == pytest.approx(a_out)
    np.testing.assert_allclose(np.abs(ce.y), a_out, rtol=1e-12)
    assert check_through_amplifier(scn, ce) < 1e-9
    # independent recomputation: best real receiver scaling, SINDR = 1 / MSE - 1
    rx = scn.hh @ ce.y
    for k in range(scn.k):
        s = ce.symbols[k]
        u = ce.gain[k]
        assert u == pytest.approx(np.vdot(s, rx[k]).real / (np.sum(np.abs(rx[k]) ** 2) + s.size))
        mse = (np.mean(np.abs(s - u * rx[k]) ** 2) + u**2) / np.mean(np.abs(s) ** 2)
        assert ce.sindr[k] == pytest.approx(1.0 / mse - 1.0, rel=1e-9)
        # never above the least-squares value with a free complex gain
        c = np.vdot(s, rx[k]) / np.vdot(s, s).real
        ls = abs(c) ** 2 * np.mean(np.abs(s) ** 2) / (np.mean(np.abs(rx[k] - c * s) ** 2) + 1.0)
        assert ce.sindr[k] <= ls * (1 + 1e-9)
    assert np.all(ce.sindr >= GAMMA * (1 - 1e-3))
    # bounded by the per-element design at the same per-element power
    assert ce.sensing_gain <= d1.value * (1 + 1e-6)
    # equivalent linear model: same per-element power, illumination and SINDR
    g, c_e = ce.equivalent_linear()
    r = g @ g.conj().T + c_e
    np.testing.assert_allclose(np.real(np.diagonal(r)), a_out**2, rtol=1e-9)
    illum = np.real(np.einsum("ti,ij,tj->t", scn.a_target.conj(), r, scn.a_target))
    np.testing.assert_allclose(illum, ce.illum_total, rtol=1e-9)
    signal = np.abs(np.einsum("ki,ik->k", scn.hh, g)) ** 2
    total = np.real(np.einsum("ki,ij,kj->k", scn.hh, r, scn.hh.conj()))
    # the equivalent linear model gives the free-gain SINDR, which bounds the reported one
    assert np.all(signal / (total - signal + 1.0) >= ce.sindr * (1 - 1e-9))


def test_blocks_share_the_receiver_scaling_and_pool_to_the_target():
    scn = _scenario()
    d1 = solve_first_order(scn, GAMMA, "per_element")
    pooled = solve_blocks(scn, GAMMA, 3, 96, np.random.default_rng(5), w_init=d1.w)
    assert pooled.feasible and len(pooled.blocks) == 3
    for block in pooled.blocks:
        np.testing.assert_array_equal(block.gain, pooled.blocks[0].gain)
        assert np.all(block.sindr >= GAMMA * (1 - 1e-3))
    # one regression over all blocks does at least as well as the worst block
    assert np.all(pooled.sindr >= min(b.sindr.min() for b in pooled.blocks) * (1 - 1e-9))
    assert pooled.sensing_gain == pytest.approx(
        np.mean([b.illum_total for b in pooled.blocks], axis=0).min()
    )
    assert pooled.sensing_gain <= d1.value * (1 + 1e-6)


def test_infeasible_target_is_reported():
    scn = _scenario(close=True)
    res = solve_first_order(scn, 1e4, "per_element", outer_iters=15)
    assert not res.feasible


def test_back_off_search_reaches_a_binding_dc_cap():
    scn = _scenario()
    grid = (1.0, 2.5, 4.0, 5.5)
    kwargs = {"margin_grid_db": (0.0, 2.0), "p_drive_max": 1.0}
    _, ev_free, _ = best_backoff(scn, GAMMA, grid, **kwargs)
    cap = 0.85 * ev_free.dc_load
    _, ev_grid, _ = best_backoff(
        scn, GAMMA, grid, dc_cap=cap, cap_refine=0, backoff_refine=0, **kwargs
    )
    best, ev, table = best_backoff(scn, GAMMA, grid, dc_cap=cap, **kwargs)
    assert ev_grid.dc_load < cap * 0.97  # the grid alone stops well short of the cap
    assert cap * (1 - 5e-3) <= ev.dc_load <= cap * (1 + 1e-9)
    assert ev.sensing_gain > ev_grid.sensing_gain * 1.02
    assert np.all(ev.sindr >= GAMMA * (1 - 1e-4))
    assert not any(b in grid for b in [best.info["backoff_db"]])
    # a cap given for later selection is refined in the same way
    _, _, t2 = best_backoff(scn, GAMMA, grid, refine_dc_caps=(cap,), **kwargs)
    row = pick(t2, cap)
    assert row["dc_load"] == pytest.approx(ev.dc_load, rel=1e-6)
    # a cap that does not bind changes nothing
    _, ev_loose, _ = best_backoff(scn, GAMMA, grid, dc_cap=2.0, **kwargs)
    assert ev_loose.sensing_gain == pytest.approx(ev_free.sensing_gain, rel=1e-9)


# ---- limit on the error-vector magnitude


def test_amplifier_aware_design_meets_a_limit_on_the_error_vector_magnitude():
    scn = _scenario()
    start = solve_first_order(scn, GAMMA, "per_element", p_elem=0.5)
    kwargs = {"w0": start.w, "p_drive_max": 1.5}
    free = solve_first_order(scn, GAMMA, "amplifier", **kwargs)
    evm_free = evaluate(scn, free.w).evm.max()
    limit = 0.7 * evm_free
    bound = solve_first_order(scn, GAMMA, "amplifier", evm_max=limit, **kwargs)
    assert free.feasible and bound.feasible
    ev = evaluate(scn, bound.w)
    assert limit * (1 - 1e-3) <= ev.evm.max() <= limit * (1 + 1e-4)  # met and active
    assert np.all(ev.sindr >= GAMMA * (1 - 1e-3))
    assert ev.sensing_gain < 0.98 * free.value
    # a limit the free design meets already changes nothing
    loose = solve_first_order(scn, GAMMA, "amplifier", evm_max=1.05 * evm_free, **kwargs)
    assert loose.value == pytest.approx(free.value, rel=2e-3)
    # rate form
    rate_free = solve_first_order(scn, None, "amplifier", sensing_min=0.5 * free.value, **kwargs)
    limit = 0.8 * evaluate(scn, rate_free.w).evm.max()
    rate = solve_first_order(
        scn, None, "amplifier", sensing_min=0.5 * free.value, evm_max=limit, **kwargs
    )
    assert rate.feasible and rate.value < rate_free.value
    assert evaluate(scn, rate.w).evm.max() == pytest.approx(limit, rel=1e-3)
    with pytest.raises(ValueError, match="amplifier"):
        solve_first_order(scn, GAMMA, "per_element", evm_max=0.1)
    with pytest.raises(ValueError, match="positive"):
        solve_first_order(scn, GAMMA, "amplifier", evm_max=0.0)


def _central_differences(fun, x, directions, step=1e-5):
    return np.array([(fun(x + step * d) - fun(x - step * d)) / (2 * step) for d in directions])


def test_gradient_of_the_error_vector_constraint_of_the_amplifier_aware_design():
    """The last rows of the compiled constraints: value from the evaluator, gradient by
    differences."""
    scn, limit, rng = _scenario(), 0.12, np.random.default_rng(4)
    w = 0.3 * (rng.standard_normal((16, 5)) + 1j * rng.standard_normal((16, 5)))
    value_and_grad, constraints = firstorder._compiled(
        scn.amp, "amplifier", "sensing", "total", False, 16, 96, 16, 5, True
    )
    data = (scn.hh, scn.a_target, np.zeros(3), 0.0, 10.0, 256.0, 1.0, 2 * np.log(limit))

    def log_excess(x):
        w = (x[:80] + 1j * x[80:160]).reshape(16, 5)
        return 2 * np.log(evaluate(scn, w).evm / limit)

    x = np.concatenate([w.real.ravel(), w.imag.ravel(), [0.0]])
    rows = np.asarray(constraints(x, *data))
    np.testing.assert_allclose(rows[-3:], log_excess(x), atol=1e-6)
    # with a multiplier on one of these rows alone the Lagrangian is that row's penalty
    lam = np.zeros(rows.size)
    lam[-3:] = 50.0  # keeps the rows active
    shift = 1e3 * np.ones(3)  # low targets and a high tau limit keep all other rows inactive
    data = (*data[:2], -shift, *data[3:])
    x[-1] = -1e3
    directions = rng.standard_normal((6, x.size))
    directions[:, -1] = 0.0
    rho = 2.0

    def penalty(x):
        shifted = np.maximum(0.0, 50.0 + rho * log_excess(x))
        return np.sum(shifted**2) / (2 * rho)

    _, grad = value_and_grad(x, lam, rho, *data)
    np.testing.assert_allclose(
        directions @ np.asarray(grad), _central_differences(penalty, x, directions), rtol=1e-5
    )


def _noise_free_evm(scn, block, scaling=None):
    """Error-vector magnitude of a block from its definition, with a real receiver scaling."""
    r, s = scn.hh @ block.y, block.symbols
    out = []
    for k in range(scn.k):
        v = np.vdot(s[k], r[k]).real / np.sum(np.abs(r[k]) ** 2)
        v = v if scaling is None else scaling[k]
        mse = np.sum(np.abs(v * r[k] - s[k]) ** 2) / np.sum(np.abs(s[k]) ** 2)
        out.append(1 / np.sqrt(1 / mse - 1))
    return np.array(out)


@pytest.mark.parametrize("form", ["sensing", "rate"])
def test_constant_envelope_blocks_meet_a_limit_on_the_residual(form):
    """Both forms; the first block with its own scaling, the second with that of the first."""
    scn = _scenario()
    d1 = solve_first_order(scn, GAMMA, "per_element")
    gamma, sens = (GAMMA, 0.0) if form == "sensing" else (None, 0.5 * d1.value)
    kwargs = {"w_init": d1.w, "a_out": 0.9, "sensing_min": sens}
    free = solve_blocks(scn, gamma, 2, 64, np.random.default_rng(5), **kwargs)
    limit = 0.6 * free.evm.max()
    tight = solve_blocks(scn, gamma, 2, 64, np.random.default_rng(5), evm_max=limit, **kwargs)
    assert free.feasible and tight.feasible
    first, second = tight.blocks
    np.testing.assert_allclose(_noise_free_evm(scn, first), first.evm, rtol=1e-9)
    np.testing.assert_array_equal(second.evm_gain, first.evm_gain)
    np.testing.assert_allclose(_noise_free_evm(scn, second, first.evm_gain), second.evm, rtol=1e-9)
    for block in tight.blocks:
        assert limit * (1 - 2e-3) <= block.evm.max() <= limit * (1 + 1e-3)  # met and active
    assert np.all(tight.evm <= limit * (1 + 1e-3))
    if form == "sensing":
        assert tight.sensing_gain < free.sensing_gain
        assert np.all(tight.sindr >= GAMMA * (1 - 1e-3))
    else:
        assert tight.sensing_gain >= sens * (1 - 1e-3)
    # the pooled value: one complex gain per user over both blocks, residual over signal
    y = np.concatenate([b.y for b in tight.blocks], axis=1)
    s = np.concatenate([b.symbols for b in tight.blocks], axis=1)
    r = scn.hh @ y
    for k in range(scn.k):
        c = np.vdot(s[k], r[k]) / np.vdot(s[k], s[k])
        error = np.linalg.norm(r[k] - c * s[k]) / np.linalg.norm(c * s[k])
        assert tight.evm[k] == pytest.approx(error, rel=1e-9)
    with pytest.raises(ValueError, match="together"):
        solve_constant_envelope(scn, GAMMA, 64, gain=first.gain, evm_max=0.2)


def test_constant_envelope_design_continues_from_an_earlier_one(monkeypatch):
    """Phases and multipliers of a neighbouring design: the same result in fewer evaluations."""
    scn = _scenario()
    d1 = solve_first_order(scn, GAMMA, "per_element")
    steps, minimize = set(), constant_envelope.minimize

    def spy(*args, options, **kwargs):
        steps.add(options["maxiter"])
        return minimize(*args, options=options, **kwargs)

    monkeypatch.setattr(constant_envelope, "minimize", spy)

    def solve(aim, start=None, seed=5, **kwargs):
        steps.clear()
        rng = np.random.default_rng(seed)
        out = solve_blocks(scn, aim, 2, 64, rng, start=start, w_init=d1.w, **kwargs)
        return out, sum(b.info["evaluations"] for b in out.blocks), set(steps)

    free, _, inner = solve(GAMMA)
    assert inner == {200}
    limit = 0.6 * free.evm.max()
    first, _, inner = solve(GAMMA, evm_max=limit)
    assert inner == {1000}  # the multipliers of the limit are not known yet
    # from its own result: with the phases alone this takes over a thousand evaluations
    again, n_again, _ = solve(GAMMA, start=first, evm_max=limit)
    assert n_again < 100 and again.sensing_gain == pytest.approx(first.sensing_gain, rel=1e-5)
    # the same blocks without their multipliers give the phases only
    bare = first.phases()
    for a, b in zip(bare.blocks, first.blocks, strict=True):
        assert a.y is b.y and a.symbols is b.symbols and b.info["multipliers"].size == scn.t + 6
        assert a.info["multipliers"].size == 0 and a.info["violation"] == b.info["violation"]
    from_phases, n_phases, inner = solve(GAMMA, start=bare, evm_max=limit)
    assert inner == {1000} and n_phases > n_again
    assert from_phases.sensing_gain == pytest.approx(first.sensing_gain, rel=1e-3)
    # another aim, limit and amplitude
    knobs = {"evm_max": 0.95 * limit, "a_out": 0.95}
    cold, n_cold, _ = solve(1.03 * GAMMA, **knobs)
    warm, n_warm, inner = solve(1.03 * GAMMA, start=first, **knobs)
    assert inner == {200} and n_warm < 0.5 * n_cold
    assert cold.feasible and warm.feasible and np.all(warm.sindr >= 1.03 * GAMMA * (1 - 1e-3))
    assert np.all(warm.evm <= knobs["evm_max"] * (1 + 1e-3))
    assert 10 * np.log10(warm.sensing_gain / cold.sensing_gain) > -0.01
    for a, b in zip(warm.blocks, cold.blocks, strict=True):
        np.testing.assert_array_equal(a.symbols, b.symbols)
    # a design without a limit knows no multiplier for it
    assert solve(GAMMA, start=free, evm_max=limit)[2] == {1000}
    with pytest.raises(ValueError, match="same symbols"):
        solve(GAMMA, start=first, seed=6)
    with pytest.raises(ValueError, match="2 blocks instead of 3"):
        solve_blocks(scn, GAMMA, 3, 64, np.random.default_rng(5), start=first, w_init=d1.w)
    with pytest.raises(ValueError, match="2 blocks instead of 1"):
        solve_blocks(scn, GAMMA, 1, 64, np.random.default_rng(5), start=first, w_init=d1.w)
    # the multipliers of the other form belong to other constraints: only the phases are used
    bare = replace(first.blocks[0], info=first.blocks[0].info | {"multipliers": np.zeros(0)})
    found = [
        solve_constant_envelope(
            scn, None, 64, np.random.default_rng(5), w_init=d1.w, start=start, outer_iters=1
        ).y
        for start in (first.blocks[0], bare)
    ]
    np.testing.assert_array_equal(*found)


@pytest.mark.parametrize("fixed", [False, True])
@pytest.mark.parametrize("form", ["sensing", "rate"])
def test_gradient_of_the_residual_constraint_of_the_constant_envelope_design(form, fixed):
    scn, limit, rng = _scenario(), 0.2, np.random.default_rng(6)
    n_sym, a_out = 12, 0.9
    q = np.linalg.qr(rng.standard_normal((n_sym, 3)) + 1j * rng.standard_normal((n_sym, 3)))[0]
    s = np.sqrt(n_sym) * q.conj().T
    theta = np.angle(scn.hh.conj().T @ s) + 0.3 * rng.standard_normal((16, n_sym))
    r = scn.hh @ (a_out * np.exp(1j * theta))
    v = 1.1 * np.real(np.sum(r * s.conj(), axis=1)) / np.sum(np.abs(r) ** 2, axis=1)
    value_and_grad, constraints = constant_envelope._compiled(form, fixed, True)
    # targets far below what the block has: only the rows of the residual are active
    data = (scn.hh, scn.a_target, s, a_out, 0.5 * v, -1e3 * np.ones(3), -1e6, 1.0, v)
    data += (float(-np.log1p(limit**-2)),)

    def log_excess(x):
        r = scn.hh @ (a_out * np.exp(1j * x[:-1].reshape(16, n_sym)))
        cross = np.real(np.sum(r * s.conj(), axis=1))
        scaling = v if fixed else cross / np.sum(np.abs(r) ** 2, axis=1)
        mse = np.sum(np.abs(scaling[:, None] * r - s) ** 2, axis=1) / n_sym
        return np.log(mse) - np.log(limit**2 / (1 + limit**2))

    x = np.append(theta.ravel(), -1e3)
    rows = np.asarray(constraints(theta, -1e3, *data))
    assert rows.size == 7
    np.testing.assert_allclose(rows[-3:], log_excess(x), rtol=1e-9)
    lam = np.zeros(7)
    lam[-3:] = 50.0
    rho = 2.0

    def penalty(x):
        return np.sum(np.maximum(0.0, 50.0 + rho * log_excess(x)) ** 2) / (2 * rho)

    directions = rng.standard_normal((6, x.size))
    directions[:, -1] = 0.0
    _, grad = value_and_grad(x, lam, rho, theta.shape, *data)
    np.testing.assert_allclose(
        directions @ np.asarray(grad), _central_differences(penalty, x, directions), rtol=1e-5
    )
