from dataclasses import replace

import numpy as np
import pytest

from leoloc.estimation import (
    Status,
    gauss_newton,
    measurement_block,
    radius_block,
    stack,
)
from leoloc.fisher import fisher_information, jacobian, measured, predict, true_state, weights
from leoloc.measurements import Clock, ClockModel, simulate

from .conftest import CARRIER_HZ


def _linear(a, b):
    return lambda x: (a @ x - b, a)


@pytest.fixture(scope="module")
def linear_case():
    rng = np.random.default_rng(3)
    return rng.normal(size=(40, 4)), rng.normal(size=40)


def test_linear_problem_is_solved_in_one_step(linear_case):
    a, b = linear_case
    sol = gauss_newton(_linear(a, b), np.zeros(4))
    expected = np.linalg.lstsq(a, b, rcond=None)[0]
    assert (sol.status, sol.iterations) == (Status.CONVERGED, 1)
    np.testing.assert_allclose(sol.x, expected, rtol=1e-12, atol=1e-13)
    np.testing.assert_allclose(sol.covariance, np.linalg.inv(a.T @ a), rtol=1e-10)
    assert sol.ssr == pytest.approx(float(np.sum((a @ expected - b) ** 2)), rel=1e-12)
    assert sol.n_residuals == 40


def test_column_scaling_does_not_change_the_solution(linear_case):
    a, b = linear_case
    units = np.array([1.0, 1e8, 1e-6, 3e4])
    plain = gauss_newton(_linear(a, b), np.zeros(4))
    scaled = gauss_newton(_linear(a * units, b), np.zeros(4))
    assert scaled.converged
    np.testing.assert_allclose(scaled.x * units, plain.x, rtol=1e-10, atol=1e-12)
    np.testing.assert_allclose(
        scaled.covariance * np.outer(units, units), plain.covariance, rtol=1e-9
    )
    assert scaled.condition == pytest.approx(plain.condition, rel=1e-9)


def test_rank_deficiency_is_reported_not_solved(linear_case):
    a, b = linear_case
    duplicated = np.hstack([a, a[:, :1]])
    assert gauss_newton(_linear(duplicated, b), np.zeros(5)).status is Status.RANK_DEFICIENT
    with_zero_column = np.hstack([a, np.zeros((40, 1))])
    assert gauss_newton(_linear(with_zero_column, b), np.zeros(5)).status is Status.RANK_DEFICIENT
    too_few_rows = gauss_newton(_linear(a[:3], b[:3]), np.zeros(4))
    assert too_few_rows.status is Status.RANK_DEFICIENT
    assert not too_few_rows.converged


def test_non_finite_residual_is_reported():
    sol = gauss_newton(lambda x: (np.array([np.nan, 1.0]), np.eye(2)), np.zeros(2))
    assert sol.status is Status.NOT_FINITE


def _arctan(x):
    return np.arctan(x), np.array([[1.0 / (1.0 + x[0] ** 2)]])


def test_step_halving_rescues_a_diverging_gauss_newton_step():
    # The full step from x = 3 is -arctan(3) * 10 = -12.5 and raises the cost.
    without = gauss_newton(_arctan, np.array([3.0]), max_halvings=0)
    assert without.status is Status.STALLED
    assert without.x[0] == 3.0
    sol = gauss_newton(_arctan, np.array([3.0]))
    assert sol.converged
    assert abs(sol.x[0]) < 1e-6


def test_iteration_limit_is_reported():
    sol = gauss_newton(_arctan, np.array([1.0]), max_iter=1)
    assert (sol.status, sol.iterations) == (Status.MAX_ITER, 1)


def test_stack_concatenates_residual_blocks(linear_case):
    a, b = linear_case
    both = gauss_newton(stack(_linear(a[:25], b[:25]), _linear(a[25:], b[25:])), np.zeros(4))
    np.testing.assert_allclose(both.x, gauss_newton(_linear(a, b), np.zeros(4)).x, rtol=1e-12)


def test_radius_block_jacobian_matches_finite_difference(user_pos):
    block = radius_block(float(np.linalg.norm(user_pos)) + 25.0, 10.0)
    x = np.r_[user_pos + [300.0, -200.0, 100.0], 0.5]
    r, a = block(x)
    assert r[0] == pytest.approx((np.linalg.norm(x[:3]) - np.linalg.norm(user_pos) - 25.0) / 10.0)
    for j in range(x.size):
        step = np.zeros(x.size)
        step[j] = 1.0
        fd = (block(x + step)[0] - block(x - step)[0]) / 2.0
        assert a[0, j] == pytest.approx(fd[0], abs=1e-9)


# ------------------------------------------------------------------------------------------------
# The positioning problem
# ------------------------------------------------------------------------------------------------

T0_S = 0.0


def _truth(user_pos, clock, use_pr, t0_s=T0_S):
    return true_state(user_pos, clock, use_pr=use_pr, t0_s=t0_s)


def _problem(obs, use_pr, model, t0_s=T0_S):
    return measurement_block(obs, use_pr=use_pr, clock_model=model, t0_s=t0_s)


@pytest.mark.parametrize("use_pr", [False, True])
@pytest.mark.parametrize("model", list(ClockModel))
@pytest.mark.parametrize("offset_m", [(6e3, -5e3, 6e3), (60e3, -50e3, 60e3)])
def test_noise_free_measurements_give_back_the_truth(
    walker, user_pos, basis, use_pr, model, offset_m
):
    clock = Clock(bias_m=300.0, drift_m_s=0.5, model=model)
    obs = simulate(
        walker, user_pos, basis[2], np.arange(0.0, 10.0), carrier_hz=CARRIER_HZ, clock=clock
    )
    truth = _truth(user_pos, clock, use_pr)
    x0 = truth.copy()
    x0[:3] += offset_m
    x0[3:] = 0.0
    sol = gauss_newton(_problem(obs, use_pr, model), x0)
    assert sol.converged
    assert np.linalg.norm(sol.x[:3] - user_pos) < 1e-5
    np.testing.assert_allclose(sol.x[3:], truth[3:], atol=1e-6)
    assert sol.ssr < 1e-12


@pytest.fixture(scope="module")
def noisy(walker, user_pos, basis):
    clock = Clock(bias_m=300.0, drift_m_s=30.0)
    obs = simulate(
        walker,
        user_pos,
        basis[2],
        np.arange(0.0, 20.0),
        carrier_hz=CARRIER_HZ,
        clock=clock,
        rng=np.random.default_rng(11),
    )
    return obs, clock


def test_position_estimate_does_not_depend_on_the_clock_epoch(noisy, user_pos):
    obs, clock = noisy
    x0 = np.r_[user_pos + [3e3, 2e3, -4e3], 0.0, 0.0]
    at_0 = gauss_newton(_problem(obs, True, ClockModel.CONSISTENT, t0_s=0.0), x0)
    at_17 = gauss_newton(_problem(obs, True, ClockModel.CONSISTENT, t0_s=17.0), x0)
    assert at_0.converged and at_17.converged
    np.testing.assert_allclose(at_17.x[:3], at_0.x[:3], atol=1e-6)
    assert at_17.x[3] == pytest.approx(at_0.x[3], abs=1e-9)
    # The bias state is the bias at the chosen epoch: b(17) = b(0) + 17 d.
    assert at_17.x[4] == pytest.approx(at_0.x[4] + 17.0 * at_0.x[3], abs=1e-6)
    assert at_17.ssr == pytest.approx(at_0.ssr, rel=1e-9)


def test_solution_covariance_is_the_inverse_fisher_information(noisy, user_pos):
    obs, clock = noisy
    truth = _truth(user_pos, clock, True)
    sol = gauss_newton(_problem(obs, True, ClockModel.CONSISTENT), truth)
    h = jacobian(obs, sol.x, use_pr=True, clock_model=ClockModel.CONSISTENT, t0_s=T0_S)
    crb = np.linalg.inv(fisher_information(h, weights(obs, use_pr=True)))
    np.testing.assert_allclose(sol.covariance, crb, rtol=1e-7)


def test_estimate_responds_linearly_to_one_measurement(noisy, user_pos):
    obs, clock = noisy
    truth = _truth(user_pos, clock, True)
    base = gauss_newton(_problem(obs, True, ClockModel.CONSISTENT), truth)
    h = jacobian(obs, base.x, use_pr=True, clock_model=ClockModel.CONSISTENT, t0_s=T0_S)
    w = weights(obs, use_pr=True)
    gain = np.linalg.solve(fisher_information(h, w), h.T * w)
    for index, delta in ((5, 0.05), (obs.n + 40, 2.0)):  # one range rate, one pseudorange
        z_rr, z_pr = obs.z_rr.copy(), obs.z_pr.copy()
        if index < obs.n:
            z_rr[index] += delta
        else:
            z_pr[index - obs.n] += delta
        moved = type(obs)(
            **{**obs.__dict__, "z_rr": z_rr, "z_pr": z_pr},
        )
        sol = gauss_newton(_problem(moved, True, ClockModel.CONSISTENT), truth)
        shift, predicted = sol.x - base.x, gain[:, index] * delta
        assert np.linalg.norm(shift[:3]) > 1e-4
        np.testing.assert_allclose(shift, predicted, rtol=1e-4, atol=1e-9)


def test_measurement_block_whitens_every_pair_with_its_own_standard_deviation(
    walker, user_pos, basis
):
    clock = Clock(bias_m=300.0, drift_m_s=0.5, t0_s=0.0)
    clean = simulate(
        walker, user_pos, basis[2], np.arange(0.0, 5.0), carrier_hz=CARRIER_HZ, clock=clock
    )
    # Alternating pairs, a factor of ten apart, so that nothing is tied to the geometry.
    s_rr = np.where(np.arange(clean.n) % 2 == 0, 0.02, 0.2)
    s_pr = np.where(np.arange(clean.n) % 2 == 0, 30.0, 3.0)
    obs = replace(clean, sigma_rr=s_rr, sigma_pr=s_pr)
    model = {"use_pr": True, "clock_model": ClockModel.CONSISTENT, "t0_s": 0.0}
    x = true_state(user_pos, clock, use_pr=True, t0_s=0.0) + np.array([50.0, -20.0, 10.0, 0.1, 5.0])
    r, a = measurement_block(obs, **model)(x)
    gap = predict(obs, x, **model) - measured(obs, use_pr=True)
    sigma = np.r_[s_rr, s_pr]
    assert np.abs(gap).min() > 0.0
    np.testing.assert_allclose(r, gap / sigma, rtol=1e-12)
    np.testing.assert_allclose(a, jacobian(obs, x, **model) / sigma[:, None], rtol=1e-12)
