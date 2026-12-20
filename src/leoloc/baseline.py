"""Monte Carlo rows of the M2 baseline report (scripts/baseline_m2.py, results/m2_baseline.md).

Scenario of the earlier simulation (``legacy``), but with the consistent clock model as the truth,
no altitude aid (DEC-15), the elevation mask on the believed orbits (DEC-16) and independent
random streams per row and run (DEC-14). Three kinds of row:

- matched: the estimator's model is the model that generated the data;
- mismatch: the constant-bias estimator of the earlier simulation on consistent-clock data
  (issue #13, DEC-22);
- blind: the estimator ignores along-track orbit errors that are present in the data.

The noise values (1 Hz, 3 m) are the constants of the earlier simulation. The rows test an
estimator against its own bound; they are not performance results (DEC-17).
"""

from dataclasses import dataclass
from enum import StrEnum

import numpy as np

from . import legacy
from .estimation import gauss_newton, measurement_block
from .fisher import (
    along_track_design,
    blind_covariance,
    fisher_information,
    jacobian,
    linear_response,
    measured,
    position_rms_bound,
    predict,
    true_state,
    weights,
)
from .measurements import Clock, ClockModel, Observations, add_noise, simulate
from .montecarlo import Consistency, consistency, run_rng

BASE_SEED = 20261210
"""Base seed of DEC-14. A rerun of a failing row uses 20261211 with four times the runs."""
T0_S = 0.0
"""Epoch of the clock bias state in every row."""
BIAS_M = 300.0
DRIFT_M_S = 0.5
SIGMA_START_M = 10e3
"""Standard deviation per axis of the initial position guess. Clock states start at zero."""


class Kind(StrEnum):
    MATCHED = "matched"
    MISMATCH = "mismatch"
    BLIND = "blind"


@dataclass(frozen=True)
class Row:
    name: str
    """Names the random streams of the row: two rows with different names share no draws."""
    kind: Kind
    window_s: float
    use_pr: bool
    n_runs: int
    eph_m: float = 0.0
    """Standard deviation of the along-track error of each satellite (blind rows)."""
    sigma_fd_hz: float = legacy.SIGMA_FD_HZ
    drift_m_s: float = DRIFT_M_S


@dataclass(frozen=True)
class RowResult:
    row: Row
    stats: Consistency
    """Errors against the row's predicted covariance. For a mismatch row the errors are centred
    on the noise-free estimate."""
    n_pairs: int
    """Number of (epoch, satellite) pairs in the window."""
    max_iterations: int
    matched_bound_m: float
    """Position bound of the matched consistent-clock model for the same geometry and noise."""
    rmse_total_m: float
    """Root mean square position error against the true position, not centred."""
    offset_m: float | None = None
    """Mismatch rows: position error of the estimate from noise-free data."""
    offset_linear_m: float | None = None
    """Mismatch rows: the same from the closed-form first-order expression."""
    offset_rel_diff: float | None = None
    """Mismatch rows: |noise-free - closed form| / |noise-free|, on the position vectors."""
    mean_error_m: float | None = None
    """Mismatch rows: norm of the mean position error of the Monte Carlo runs."""


def _clean(row: Row, clock: Clock, shift: np.ndarray | None = None) -> Observations:
    return simulate(
        legacy.WALKER,
        legacy.user_pos(),
        legacy.basis()[2],
        legacy.epochs(row.window_s),
        carrier_hz=legacy.CARRIER_HZ,
        mask_deg=legacy.MASK_DEG,
        sigma_fd_hz=row.sigma_fd_hz,
        sigma_pr_m=legacy.SIGMA_PR_M,
        clock=clock,
        along_track_m=shift,
        sats=legacy.candidates(row.window_s),
    )


def run(row: Row, base_seed: int = BASE_SEED) -> RowResult:
    """Run the Monte Carlo of one row and compare the errors with the predicted covariance."""
    user = legacy.user_pos()
    clock = Clock(bias_m=BIAS_M, drift_m_s=row.drift_m_s, t0_s=T0_S, model=ClockModel.CONSISTENT)
    model = ClockModel.LEGACY if row.kind is Kind.MISMATCH else ClockModel.CONSISTENT
    use_pr = row.use_pr
    truth = true_state(user, clock, use_pr=use_pr, t0_s=T0_S)
    clean = _clean(row, clock)
    w = weights(clean, use_pr=use_pr)

    def block(obs: Observations):
        return measurement_block(obs, use_pr=use_pr, clock_model=model, t0_s=T0_S)

    h_matched = jacobian(clean, truth, use_pr=use_pr, clock_model=ClockModel.CONSISTENT, t0_s=T0_S)
    matched_cov = np.linalg.inv(fisher_information(h_matched, w))
    extras: dict[str, float] = {}
    centre = truth
    if row.kind is Kind.MATCHED:
        cov = matched_cov
    elif row.kind is Kind.BLIND:
        design, sats = along_track_design(clean, legacy.WALKER, user, use_pr=use_pr)
        cov = blind_covariance(h_matched, w, design, row.eph_m**2 * np.eye(sats.size))
    else:
        noise_free = gauss_newton(block(clean), truth)
        if not noise_free.converged:
            raise RuntimeError(f"{row.name}: the noise-free solve ended as {noise_free.status}")
        centre = noise_free.x
        cov = noise_free.covariance
        h_ref = jacobian(clean, truth, use_pr=use_pr, clock_model=model, t0_s=T0_S)
        gap = measured(clean, use_pr=use_pr) - predict(
            clean, truth, use_pr=use_pr, clock_model=model, t0_s=T0_S
        )
        linear = linear_response(h_ref, w, gap)[:3]
        offset = centre[:3] - user
        extras = {
            "offset_m": float(np.linalg.norm(offset)),
            "offset_linear_m": float(np.linalg.norm(linear)),
            "offset_rel_diff": float(np.linalg.norm(offset - linear) / np.linalg.norm(offset)),
        }

    n, dim = row.n_runs, truth.size
    estimates = np.empty((n, dim))
    ssr = np.empty(n)
    converged = np.empty(n, dtype=bool)
    iterations = np.empty(n, dtype=int)
    for i in range(n):
        if row.kind is Kind.BLIND:
            shift = run_rng(base_seed, row.name, "orbit", i).normal(
                0.0, row.eph_m, legacy.WALKER.n_sats
            )
            obs = _clean(row, clock, shift)
        else:
            obs = clean
        obs = add_noise(obs, run_rng(base_seed, row.name, "noise", i))
        x0 = np.zeros(dim)
        x0[:3] = user + run_rng(base_seed, row.name, "start", i).normal(0.0, SIGMA_START_M, 3)
        sol = gauss_newton(block(obs), x0)
        estimates[i], ssr[i], converged[i], iterations[i] = (
            sol.x,
            sol.ssr,
            sol.converged,
            sol.iterations,
        )

    is_matched = row.kind is Kind.MATCHED
    stats = consistency(
        estimates - centre,
        cov,
        ssr=ssr if is_matched else None,
        dof=w.size - dim if is_matched else None,
        converged=converged,
    )
    position_errors = estimates[:, :3] - user
    if row.kind is Kind.MISMATCH:
        extras["mean_error_m"] = float(np.linalg.norm(position_errors.mean(axis=0)))
    return RowResult(
        row=row,
        stats=stats,
        n_pairs=clean.n,
        max_iterations=int(iterations.max()),
        matched_bound_m=position_rms_bound(matched_cov),
        rmse_total_m=float(np.sqrt(np.mean(np.sum(position_errors**2, axis=1)))),
        **extras,
    )
