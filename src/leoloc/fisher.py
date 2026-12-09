"""Jacobians, Fisher information and Cramer-Rao bounds for the terminal state.

State layout: ``x = [p_u (3), d]`` from range rate alone and ``x = [p_u (3), d, b0]`` with
pseudorange (b0 is not observable from range rate alone). The measurement vector stacks all
range rates first, then all pseudoranges, in the order of ``Observations``.
"""

import numpy as np

from .measurements import ClockModel, Observations, geometry
from .orbits import WalkerDelta, along_track_partials


def state_size(use_pr: bool) -> int:
    return 5 if use_pr else 4


def predict(
    obs: Observations,
    x: np.ndarray,
    *,
    use_pr: bool,
    clock_model: ClockModel = ClockModel.CONSISTENT,
    t0_s: float = 0.0,
) -> np.ndarray:
    """Predicted measurements for state ``x`` from the believed satellite states."""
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
    t0_s: float = 0.0,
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


def weights(obs: Observations, *, use_pr: bool) -> np.ndarray:
    """Inverse measurement variances in the order of ``predict``."""
    w_rr = np.full(obs.n, 1.0 / obs.sigma_rr**2)
    if not use_pr:
        return w_rr
    return np.concatenate([w_rr, np.full(obs.n, 1.0 / obs.sigma_pr**2)])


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
    """Numerical rank (singular values above rtol * largest) and 2-norm condition number."""
    sv = np.linalg.svd(j, compute_uv=False)
    return int(np.sum(sv > sv[0] * rtol)), float(sv[0] / sv[-1])


def along_track_design(
    obs: Observations,
    walker: WalkerDelta,
    user_pos: np.ndarray,
    *,
    use_pr: bool,
    theta0_rad: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Derivatives of the measurements with respect to a constant along-track displacement of each
    satellite in the window. Returns the matrix (n_meas, K) and the K satellite indices."""
    sats = obs.satellites()
    times, t_idx = np.unique(obs.t, return_inverse=True)
    k_idx = np.searchsorted(sats, obs.sat)
    dpos, dvel = along_track_partials(walker, times, sats=sats, theta0_rad=theta0_rad)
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


def blind_covariance(
    h: np.ndarray, w: np.ndarray, design: np.ndarray, cov_eta: np.ndarray
) -> np.ndarray:
    """First-order error covariance of the estimator that ignores the nuisance parameters.

    P = (H^T W H)^-1 + A Sigma A^T with A = (H^T W H)^-1 H^T W D.
    """
    p0 = np.linalg.inv(fisher_information(h, w))
    gain = p0 @ h.T @ (w[:, None] * design)
    return p0 + gain @ cov_eta @ gain.T
