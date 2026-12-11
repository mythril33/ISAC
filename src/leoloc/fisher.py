"""Jacobians, Fisher information and Cramer-Rao bounds for the terminal state.

State layout: ``x = [p_u (3), d]`` from range rate alone and ``x = [p_u (3), d, b0]`` with
pseudorange (b0 is not observable from range rate alone). The measurement vector stacks all
range rates first, then all pseudoranges, in the order of ``Observations``.
"""

import numpy as np

from .measurements import Clock, ClockModel, Observations, geometry
from .orbits import WalkerDelta, along_track_partials


def state_size(use_pr: bool) -> int:
    return 5 if use_pr else 4


def true_state(user_pos: np.ndarray, clock: Clock, *, use_pr: bool, t0_s: float) -> np.ndarray:
    """State vector of a terminal at ``user_pos`` with ``clock``. The bias entry is the clock bias
    at ``t0_s``, the epoch that ``predict`` and ``jacobian`` are given, whatever epoch the clock
    itself was defined at."""
    head = np.r_[user_pos, clock.drift_m_s]
    return np.r_[head, clock.bias_at(np.asarray(t0_s))] if use_pr else head


def measured(obs: Observations, *, use_pr: bool) -> np.ndarray:
    """The measurements of ``obs`` stacked in the order of ``predict``."""
    return np.concatenate([obs.z_rr, obs.z_pr]) if use_pr else obs.z_rr


def predict(
    obs: Observations,
    x: np.ndarray,
    *,
    use_pr: bool,
    clock_model: ClockModel = ClockModel.CONSISTENT,
    t0_s: float,
) -> np.ndarray:
    """Predicted measurements for state ``x`` from the believed satellite states.

    ``t0_s`` is the epoch of the bias state: b(t) = x[4] + x[3] (t - t0_s) in the consistent model.
    It has no default, so that it cannot differ silently from the epoch of the true state.
    """
    rng, _, rng_rate = geometry(obs.sat_pos, obs.sat_vel, x[:3])
    h_rr = rng_rate + x[3]
    if not use_pr:
        return h_rr
    bias = x[4] + (x[3] * (obs.t - t0_s) if clock_model is ClockModel.CONSISTENT else 0.0)
    return np.concatenate([h_rr, rng + bias])


def jacobian(
    obs: Observations,
    x: np.ndarray,
    *,
    use_pr: bool,
    clock_model: ClockModel = ClockModel.CONSISTENT,
    t0_s: float,
) -> np.ndarray:
    """Jacobian of ``predict`` with respect to ``x``, shape (n_meas, state_size)."""
    rng, los, rng_rate = geometry(obs.sat_pos, obs.sat_vel, x[:3])
    d_rr_d_p = -(obs.sat_vel - rng_rate[:, None] * los) / rng[:, None]
    ones = np.ones((obs.n, 1))
    if not use_pr:
        return np.hstack([d_rr_d_p, ones])
    zeros = np.zeros((obs.n, 1))
    if clock_model is ClockModel.CONSISTENT:
        d_pr_d_d = (obs.t - t0_s)[:, None]
    else:
        d_pr_d_d = zeros
    rows_rr = np.hstack([d_rr_d_p, ones, zeros])
    rows_pr = np.hstack([-los, d_pr_d_d, ones])
    return np.vstack([rows_rr, rows_pr])


def _inverse_variance(sigma: float | np.ndarray, n: int) -> np.ndarray:
    if np.ndim(sigma) == 0:
        return np.full(n, 1.0 / float(sigma) ** 2)
    return 1.0 / np.asarray(sigma, dtype=float) ** 2


def weights(obs: Observations, *, use_pr: bool) -> np.ndarray:
    """Inverse measurement variances in the order of ``predict``. The standard deviations of
    ``obs`` may be one number or one value per pair."""
    w_rr = _inverse_variance(obs.sigma_rr, obs.n)
    if not use_pr:
        return w_rr
    return np.concatenate([w_rr, _inverse_variance(obs.sigma_pr, obs.n)])


def with_altitude_aid(
    h: np.ndarray, w: np.ndarray, user_pos: np.ndarray, sigma_m: float
) -> tuple[np.ndarray, np.ndarray]:
    """Append a pseudo-measurement of the geocentric radius |p_u| with sigma ``sigma_m`` [m]."""
    row = np.zeros((1, h.shape[1]))
    row[0, :3] = user_pos / np.linalg.norm(user_pos)
    return np.vstack([h, row]), np.append(w, 1.0 / sigma_m**2)


def fisher_information(h: np.ndarray, w: np.ndarray) -> np.ndarray:
    """J = H^T W H for independent Gaussian measurements with inverse variances ``w``."""
    return h.T @ (w[:, None] * h)


def position_rms_bound(cov: np.ndarray) -> float:
    """sqrt(trace) of the position block: the bound on 3-D RMS position error [m]."""
    return float(np.sqrt(np.trace(cov[:3, :3])))


def rank_and_condition(j: np.ndarray, rtol: float = 1e-12) -> tuple[int, float]:
    """Numerical rank (singular values above rtol * largest) and 2-norm condition number.

    Both are taken from ``j`` as given. For an information matrix whose states have different
    units (m, m/s) the condition number therefore depends on the units; it is the definition of
    the earlier simulation, kept to reproduce its numbers. ``estimation.Solution.condition`` is
    the unit-free alternative (whitened, column-scaled Jacobian). An exactly singular matrix has
    condition number ``inf``.
    """
    sv = np.linalg.svd(j, compute_uv=False)
    cond = float(sv[0] / sv[-1]) if sv[-1] > 0.0 else float("inf")
    return int(np.sum(sv > sv[0] * rtol)), cond


def along_track_design(
    obs: Observations,
    walker: WalkerDelta,
    user_pos: np.ndarray,
    *,
    use_pr: bool,
) -> tuple[np.ndarray, np.ndarray]:
    """Derivatives of the measurements with respect to a constant along-track displacement of each
    satellite in the window. Returns the matrix (n_meas, K) and the K satellite indices."""
    sats = obs.satellites()
    times, t_idx = np.unique(obs.t, return_inverse=True)
    k_idx = np.searchsorted(sats, obs.sat)
    dpos, dvel = along_track_partials(walker, times, sats=sats)
    dpos, dvel = dpos[t_idx, k_idx], dvel[t_idx, k_idx]
    rng, los, rng_rate = geometry(obs.sat_pos, obs.sat_vel, user_pos)
    d_rr = np.sum((obs.sat_vel - rng_rate[:, None] * los) / rng[:, None] * dpos, axis=1)
    d_rr += np.sum(los * dvel, axis=1)
    rows = np.arange(obs.n)
    design = np.zeros((obs.n * (2 if use_pr else 1), sats.size))
    design[rows, k_idx] = d_rr
    if use_pr:
        design[obs.n + rows, k_idx] = np.sum(los * dpos, axis=1)
    return design, sats


def equivalent_fim(
    j: np.ndarray, n_theta: int, prior_information: np.ndarray | None = None
) -> np.ndarray:
    """Equivalent Fisher information of the first ``n_theta`` parameters (Schur complement).

    J_e = J_tt - J_te (J_ee + Lambda)^-1 J_et, where Lambda is the prior information of the
    nuisance parameters (the inverse prior covariance). ``None`` means no prior: the nuisance
    parameters are deterministic unknowns.
    """
    j_tt, j_te, j_ee = j[:n_theta, :n_theta], j[:n_theta, n_theta:], j[n_theta:, n_theta:]
    if prior_information is not None:
        j_ee = j_ee + prior_information
    return j_tt - j_te @ np.linalg.solve(j_ee, j_te.T)


def linear_response(h: np.ndarray, w: np.ndarray, perturbation: np.ndarray) -> np.ndarray:
    """First-order change of the weighted least-squares estimate when the measurements are moved
    by ``perturbation``: (H^T W H)^-1 H^T W perturbation.

    ``perturbation`` is a vector (one change of the measurements) or a matrix whose columns are
    such changes; with the design matrix of nuisance parameters it gives the gain A of
    ``blind_covariance``.
    """
    return np.linalg.solve(fisher_information(h, w), h.T @ (w * perturbation.T).T)


def blind_covariance(
    h: np.ndarray, w: np.ndarray, design: np.ndarray, cov_eta: np.ndarray
) -> np.ndarray:
    """First-order error covariance of the estimator that ignores the nuisance parameters.

    P = (H^T W H)^-1 + A Sigma A^T with A = (H^T W H)^-1 H^T W D.
    """
    gain = linear_response(h, w, design)
    return np.linalg.inv(fisher_information(h, w)) + gain @ cov_eta @ gain.T
