import numpy as np
import pytest

from leoloc.fisher import (
    along_track_design,
    blind_covariance,
    equivalent_fim,
    fisher_information,
    jacobian,
    predict,
    weights,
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
def test_jacobian_matches_finite_difference(obs, user_pos, use_pr, model):
    x = _state(user_pos, use_pr)
    h = jacobian(obs, x, use_pr=use_pr, clock_model=model)
    h_fd = np.zeros_like(h)
    for j in range(x.size):
        step = np.zeros(x.size)
        step[j] = 1.0 if j < 3 else 1e-3
        plus = predict(obs, x + step, use_pr=use_pr, clock_model=model)
        minus = predict(obs, x - step, use_pr=use_pr, clock_model=model)
        h_fd[:, j] = (plus - minus) / (2 * step[j])
    np.testing.assert_allclose(h, h_fd, atol=1e-7 * max(1.0, np.abs(h).max()))


@pytest.mark.parametrize("use_pr", [False, True])
def test_fisher_information_is_symmetric_positive_definite(obs, user_pos, use_pr):
    h = jacobian(obs, _state(user_pos, use_pr), use_pr=use_pr)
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
    h = jacobian(obs, _state(user_pos, use_pr), use_pr=use_pr)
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
