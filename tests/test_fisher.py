from dataclasses import replace

import numpy as np
import pytest

from leoloc.fisher import (
    along_track_design,
    blind_covariance,
    equivalent_fim,
    fisher_information,
    jacobian,
    predict,
    rank_and_condition,
    true_state,
    weights,
    with_altitude_aid,
)
from leoloc.measurements import Clock, ClockModel, simulate

from .conftest import CARRIER_HZ


@pytest.fixture(scope="module")
def obs(walker, user_pos, basis):
    return simulate(walker, user_pos, basis[2], np.arange(0.0, 30.0), carrier_hz=CARRIER_HZ)


def _state(user_pos, use_pr):
    return np.r_[user_pos, 0.5, 300.0] if use_pr else np.r_[user_pos, 0.5]


@pytest.mark.parametrize("use_pr", [False, True])
@pytest.mark.parametrize("model", list(ClockModel))
@pytest.mark.parametrize("t0_s", [0.0, 100.0])
def test_jacobian_matches_finite_difference(obs, user_pos, use_pr, model, t0_s):
    x = _state(user_pos, use_pr)
    kwargs = dict(use_pr=use_pr, clock_model=model, t0_s=t0_s)
    h = jacobian(obs, x, **kwargs)
    h_fd = np.zeros_like(h)
    for j in range(x.size):
        step = np.zeros(x.size)
        step[j] = 1.0 if j < 3 else 1e-3
        h_fd[:, j] = (predict(obs, x + step, **kwargs) - predict(obs, x - step, **kwargs)) / (
            2 * step[j]
        )
    np.testing.assert_allclose(h, h_fd, atol=1e-7 * max(1.0, np.abs(h).max()))


def test_clock_epoch_enters_the_prediction_as_t_minus_t0(obs, user_pos):
    x = _state(user_pos, True)
    at_0 = predict(obs, x, use_pr=True, t0_s=0.0)
    at_100 = predict(obs, x, use_pr=True, t0_s=100.0)
    np.testing.assert_allclose(at_100[: obs.n], at_0[: obs.n], rtol=0, atol=0)
    np.testing.assert_allclose(at_0[obs.n :] - at_100[obs.n :], x[3] * 100.0, atol=1e-7)
    legacy = [predict(obs, x, use_pr=True, clock_model=ClockModel.LEGACY, t0_s=t) for t in (0, 9)]
    np.testing.assert_array_equal(legacy[0], legacy[1])


def test_true_state_takes_the_bias_at_the_requested_epoch(walker, user_pos, basis):
    # The clock is defined at t0 = 17 s, the state at t0 = 0 s: the two must still agree.
    clock = Clock(bias_m=300.0, drift_m_s=0.5, t0_s=17.0)
    window = simulate(
        walker, user_pos, basis[2], np.arange(0.0, 20.0), carrier_hz=CARRIER_HZ, clock=clock
    )
    x = true_state(user_pos, clock, use_pr=True, t0_s=0.0)
    assert x[4] == pytest.approx(300.0 - 0.5 * 17.0)
    z = np.concatenate([window.z_rr, window.z_pr])
    np.testing.assert_allclose(predict(window, x, use_pr=True, t0_s=0.0), z, atol=1e-7)
    assert true_state(user_pos, clock, use_pr=False, t0_s=0.0).size == 4
    # With the bias of another epoch the pseudoranges are off by the drift over 17 s.
    wrong = np.r_[x[:4], clock.bias_m]
    assert np.abs(predict(window, wrong, use_pr=True, t0_s=0.0) - z).max() == pytest.approx(8.5)


def test_altitude_aid_row_is_the_gradient_of_the_geocentric_radius(obs, user_pos):
    h0 = jacobian(obs, _state(user_pos, False), use_pr=False, t0_s=0.0)
    w0 = weights(obs, use_pr=False)
    h, w = with_altitude_aid(h0, w0, user_pos, 10.0)
    np.testing.assert_array_equal(h[:-1], h0)
    np.testing.assert_array_equal(w[:-1], w0)
    assert w[-1] == pytest.approx(1.0 / 10.0**2)
    step = 100.0
    gradient = [
        (np.linalg.norm(user_pos + step * e) - np.linalg.norm(user_pos - step * e)) / (2 * step)
        for e in np.eye(3)
    ]
    np.testing.assert_allclose(h[-1], np.r_[gradient, 0.0], atol=1e-10)


def test_weights_take_one_standard_deviation_per_pair(obs):
    s_rr, s_pr = np.linspace(0.01, 0.05, obs.n), np.linspace(1.0, 5.0, obs.n)
    per_pair = replace(obs, sigma_rr=s_rr, sigma_pr=s_pr)
    np.testing.assert_allclose(
        weights(per_pair, use_pr=True), np.r_[1.0 / s_rr**2, 1.0 / s_pr**2], rtol=1e-15
    )
    np.testing.assert_allclose(weights(per_pair, use_pr=False), 1.0 / s_rr**2, rtol=1e-15)
    # One value per pair, all equal, is the scalar case.
    same = replace(
        obs, sigma_rr=np.full(obs.n, obs.sigma_rr), sigma_pr=np.full(obs.n, obs.sigma_pr)
    )
    for use_pr in (False, True):
        np.testing.assert_allclose(
            weights(same, use_pr=use_pr), weights(obs, use_pr=use_pr), rtol=1e-15
        )
    # One of the two per pair, the other a single number.
    mixed = replace(obs, sigma_pr=s_pr)
    np.testing.assert_allclose(
        weights(mixed, use_pr=True),
        np.r_[np.full(obs.n, 1.0 / obs.sigma_rr**2), 1.0 / s_pr**2],
        rtol=1e-15,
    )
    mixed = replace(obs, sigma_rr=s_rr)
    np.testing.assert_allclose(
        weights(mixed, use_pr=True),
        np.r_[1.0 / s_rr**2, np.full(obs.n, 1.0 / obs.sigma_pr**2)],
        rtol=1e-15,
    )


@pytest.mark.parametrize("use_pr", [False, True])
def test_fisher_information_is_symmetric_positive_definite(obs, user_pos, use_pr):
    h = jacobian(obs, _state(user_pos, use_pr), use_pr=use_pr, t0_s=0.0)
    j = fisher_information(h, weights(obs, use_pr=use_pr))
    np.testing.assert_allclose(j, j.T, rtol=1e-12)
    assert np.linalg.eigvalsh(j).min() > 0.0


def test_along_track_design_matches_finite_difference(walker, user_pos, basis, obs):
    design, sats = along_track_design(obs, walker, user_pos, use_pr=True)
    t, eps = np.arange(0.0, 30.0), 1.0
    for col in (0, sats.size // 2, sats.size - 1):
        shift = np.zeros(walker.n_sats)
        shift[sats[col]] = eps
        kwargs = dict(carrier_hz=CARRIER_HZ, clock=Clock())
        plus = simulate(walker, user_pos, basis[2], t, along_track_m=shift, **kwargs)
        minus = simulate(walker, user_pos, basis[2], t, along_track_m=-shift, **kwargs)
        assert plus.n == minus.n == obs.n
        fd = np.concatenate([plus.z_rr - minus.z_rr, plus.z_pr - minus.z_pr]) / (2 * eps)
        np.testing.assert_allclose(design[:, col], fd, atol=1e-8)


@pytest.fixture(scope="module")
def augmented(walker, user_pos, obs):
    use_pr = True
    h = jacobian(obs, _state(user_pos, use_pr), use_pr=use_pr, t0_s=0.0)
    design, _ = along_track_design(obs, walker, user_pos, use_pr=use_pr)
    w = weights(obs, use_pr=use_pr)
    return h, design, w, fisher_information(np.hstack([h, design]), w)


def test_schur_complement_limits(augmented):
    h, design, w, j = augmented
    n, k = h.shape[1], design.shape[1]
    j_tt = j[:n, :n]
    rel = np.linalg.norm
    # Sigma -> 0 (very strong prior): the nuisance is known, J_e -> J_tt.
    j_known = equivalent_fim(j, n, prior_information=1e14 * np.eye(k))
    assert rel(j_known - j_tt) / rel(j_tt) < 1e-6
    # Sigma -> infinity (vanishing prior): J_e -> deterministic-nuisance Schur complement.
    j_det = equivalent_fim(j, n)
    j_weak = equivalent_fim(j, n, prior_information=1e-14 * np.eye(k))
    assert rel(j_weak - j_det) / rel(j_det) < 1e-6
    # Prior information only adds: J_det <= J_e(prior) <= J_tt in the Loewner order.
    j_prior = equivalent_fim(j, n, prior_information=np.eye(k) / 100.0**2)
    for low, high in ((j_det, j_prior), (j_prior, j_tt)):
        assert np.linalg.eigvalsh(high - low).min() > -1e-8 * rel(high)


def test_equivalent_fim_equals_inflated_noise_form(augmented):
    # J_e = H_t^T (R + H_e Sigma H_e^T)^-1 H_t  (Woodbury identity).
    h, design, w, j = augmented
    n, k, sigma = h.shape[1], design.shape[1], 30.0
    cov = np.diag(1.0 / w) + sigma**2 * design @ design.T
    direct = h.T @ np.linalg.solve(cov, h)
    schur = equivalent_fim(j, n, prior_information=np.eye(k) / sigma**2)
    np.testing.assert_allclose(schur, direct, rtol=1e-7, atol=1e-9 * np.abs(direct).max())


def test_blind_covariance_without_nuisance_is_the_crb(augmented):
    h, design, w, _ = augmented
    p = blind_covariance(h, w, design, np.zeros((design.shape[1],) * 2))
    np.testing.assert_allclose(p, np.linalg.inv(fisher_information(h, w)), rtol=1e-10)


def test_equivalent_fim_is_the_inverse_of_the_covariance_block():
    # For any positive-definite J, the Schur complement equals the inverse of the top-left block
    # of the inverse of J. The nuisance block here is not diagonal.
    rng = np.random.default_rng(1)
    root = rng.normal(size=(12, 12))
    j = root @ root.T + 0.1 * np.eye(12)
    for n in (1, 4, 11):
        direct = np.linalg.inv(np.linalg.inv(j)[:n, :n])
        np.testing.assert_allclose(equivalent_fim(j, n), direct, rtol=1e-9)
    prior = rng.normal(size=(8, 8))
    prior = prior @ prior.T
    with_prior = j.copy()
    with_prior[4:, 4:] += prior
    np.testing.assert_allclose(
        equivalent_fim(j, 4, prior_information=prior),
        np.linalg.inv(np.linalg.inv(with_prior)[:4, :4]),
        rtol=1e-9,
    )


def test_blind_covariance_with_nuisance_is_the_propagated_error(augmented):
    # The estimator is linear to first order: error = L (noise + D eta), L = (H^T W H)^-1 H^T W.
    h, design, w, _ = augmented
    rng = np.random.default_rng(2)
    root = 30.0 * rng.normal(size=(design.shape[1],) * 2)
    cov_eta = root @ root.T  # correlated nuisance errors
    gain = np.linalg.solve(fisher_information(h, w), h.T * w)
    direct = gain @ (np.diag(1.0 / w) + design @ cov_eta @ design.T) @ gain.T
    blind = blind_covariance(h, w, design, cov_eta)
    np.testing.assert_allclose(blind, direct, rtol=1e-8, atol=1e-12 * np.abs(direct).max())
    crb = np.linalg.inv(fisher_information(h, w))
    assert np.trace(blind[:3, :3]) > 100.0 * np.trace(crb[:3, :3])  # the term is not negligible


def test_rank_and_condition_on_matrices_with_known_singular_values(obs, user_pos):
    rng = np.random.default_rng(3)
    q, _ = np.linalg.qr(rng.normal(size=(4, 4)))
    rank, cond = rank_and_condition(q @ np.diag([8.0, 4.0, 2.0, 0.5]) @ q.T)
    assert rank == 4
    assert cond == pytest.approx(16.0, rel=1e-12)
    rank, cond = rank_and_condition(q @ np.diag([8.0, 4.0, 2.0, 1e-13]) @ q.T)
    assert rank == 3
    assert cond > 1e13
    # Range rate does not observe the clock bias: with a bias column the information matrix of
    # the range-rate rows alone has rank 4 of 5.
    h = jacobian(obs, _state(user_pos, True), use_pr=True, t0_s=0.0)[: obs.n]
    w = weights(obs, use_pr=False)
    assert rank_and_condition(fisher_information(h, w)) == (4, float("inf"))
    rank, cond = rank_and_condition(fisher_information(h[:, :4], w))
    assert rank == 4
    assert np.isfinite(cond)
