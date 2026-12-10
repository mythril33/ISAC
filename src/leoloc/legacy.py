"""The scenario of the earlier simulation (Sep-Oct 2026), with conventions recovered from the audit.

Used only to reproduce the audit numbers (see scripts/repro_audit_n0.py and
results/n0_reproduction.md). New experiments define their own scenarios and use the consistent
clock model.

Recovered conventions: Walker phasing F = 1 with plane-major satellite indices; user position on
the WGS84 ellipsoid; local up = ellipsoid normal; Earth rotation angle zero at t = 0 with the WGS84
rotation rate; elevation mask 20 deg; one epoch per second starting at t = 0. The code keeps a
satellite when its elevation is strictly above the mask; the audit numbers cannot tell > from >=,
because no (epoch, satellite) pair of the scenario lies on the mask.
"""

from dataclasses import dataclass, replace
from functools import cache

import numpy as np

from . import fisher
from .estimation import Block, gauss_newton, measurement_block, radius_block, stack
from .fisher import fisher_information, jacobian, weights, with_altitude_aid
from .frames import enu_basis, geodetic_to_ecef
from .measurements import Clock, ClockModel, Observations, candidate_sats, simulate
from .orbits import WalkerDelta

WALKER = WalkerDelta(
    n_planes=72, sats_per_plane=22, phasing=1, altitude_m=550e3, inclination_deg=53.0
)
LAT_DEG, LON_DEG, H_M = 39.93, 32.85, 900.0
CARRIER_HZ = 11.325e9
MASK_DEG = 20.0
SIGMA_FD_HZ = 1.0
SIGMA_PR_M = 3.0
SIGMA_ALT_M = 10.0
CLOCK = Clock(bias_m=300.0, drift_m_s=0.5, model=ClockModel.LEGACY)
T0_S = 0.0
"""Epoch of the clock bias state. The legacy clock model does not depend on it."""
SIGMA_START_M = 10e3
"""Standard deviation per axis of the initial position guess in the audit's Monte Carlo runs."""
AUDIT_TOL = 1e-6
AUDIT_MAX_ITER = 40


def user_pos() -> np.ndarray:
    return geodetic_to_ecef(LAT_DEG, LON_DEG, H_M)


def basis() -> np.ndarray:
    """Rows east, north, up."""
    return enu_basis(LAT_DEG, LON_DEG)


def epochs(window_s: float) -> np.ndarray:
    return np.arange(0.0, window_s, 1.0)


def observations(
    window_s: float,
    *,
    rng: np.random.Generator | None = None,
    along_track_m: np.ndarray | None = None,
    sigma_fd_hz: float = SIGMA_FD_HZ,
    carrier_hz: float = CARRIER_HZ,
    sats: np.ndarray | None = None,
) -> Observations:
    return simulate(
        WALKER,
        user_pos(),
        basis()[2],
        epochs(window_s),
        carrier_hz=carrier_hz,
        mask_deg=MASK_DEG,
        sigma_fd_hz=sigma_fd_hz,
        sigma_pr_m=SIGMA_PR_M,
        clock=CLOCK,
        along_track_m=along_track_m,
        sats=sats,
        rng=rng,
    )


def true_state(use_pr: bool) -> np.ndarray:
    return fisher.true_state(user_pos(), CLOCK, use_pr=use_pr, t0_s=T0_S)


def design(obs: Observations, *, use_pr: bool, altitude_aid: bool) -> tuple[np.ndarray, np.ndarray]:
    """Jacobian and weights at the true state, optionally with the altitude pseudo-measurement."""
    h = jacobian(obs, true_state(use_pr), use_pr=use_pr, clock_model=CLOCK.model, t0_s=T0_S)
    w = weights(obs, use_pr=use_pr)
    if altitude_aid:
        h, w = with_altitude_aid(h, w, user_pos(), SIGMA_ALT_M)
    return h, w


def fim(window_s: float, *, use_pr: bool, altitude_aid: bool) -> np.ndarray:
    h, w = design(observations(window_s), use_pr=use_pr, altitude_aid=altitude_aid)
    return fisher_information(h, w)


# --- Monte Carlo of the audit scripts (audit_leo2.py, audit_leo3.py), on their random streams ---
#
# The audit's Monte Carlo tables (P5, P6, P6b, P6c, P7) are reproduced digit for digit only with
# the conventions below. They were recovered from the printed numbers; the audit scripts are in
# docs/thesis-audit/audit_evidence/.
#
# - One generator ``np.random.default_rng(seed)`` per table cell, used for all runs in sequence.
# - Draw order within a run: the along-track error of all 1584 satellites (drawn even when its
#   standard deviation is zero), the range-rate noise, the pseudorange noise (drawn even when the
#   pseudoranges are not used), then the initial position guess.
# - The elevation mask is applied to the believed orbits.
# - The altitude pseudo-measurement is used, with the true geocentric radius as its reference; the
#   estimator linearises it at the iterate and the covariance at the truth.
# - The legacy clock model, and clock states that start at zero.


@cache
def candidates(window_s: float) -> np.ndarray:
    """Satellites that can be above the mask during the window (see ``candidate_sats``)."""
    sats = candidate_sats(WALKER, user_pos(), basis()[2], epochs(window_s), mask_deg=MASK_DEG)
    sats.setflags(write=False)
    return sats


def audit_problem(obs: Observations, *, use_pr: bool) -> Block:
    """Residuals of the audit's estimator: the measurements and the altitude pseudo-measurement."""
    return stack(
        measurement_block(obs, use_pr=use_pr, clock_model=CLOCK.model, t0_s=T0_S),
        radius_block(float(np.linalg.norm(user_pos())), SIGMA_ALT_M),
    )


def audit_run(
    window_s: float,
    rng: np.random.Generator,
    *,
    use_pr: bool,
    eph_m: float = 0.0,
    sigma_fd_hz: float = SIGMA_FD_HZ,
    carrier_hz: float = CARRIER_HZ,
    start_at_truth: bool = False,
) -> tuple[Observations, np.ndarray]:
    """Measurements and initial guess of one run, in the draw order of the audit scripts."""
    shift = rng.normal(0.0, eph_m, WALKER.n_sats)
    obs = observations(
        window_s,
        rng=rng,
        along_track_m=shift,
        sigma_fd_hz=sigma_fd_hz,
        carrier_hz=carrier_hz,
        sats=candidates(window_s),
    )
    x0 = true_state(use_pr)
    if not start_at_truth:
        x0[:3] += rng.normal(0.0, SIGMA_START_M, 3)
        x0[3:] = 0.0
    return obs, x0


@dataclass(frozen=True)
class AuditTable:
    """Per-run results of one cell of an audit Monte Carlo table."""

    errors: np.ndarray
    """Estimate minus truth, one row per run (position, drift and, with pseudoranges, bias)."""
    nees: np.ndarray
    """e^T P^-1 e with the aided covariance P at the truth."""
    bound_m: np.ndarray
    """sqrt(trace) of the position block of P."""
    converged: np.ndarray

    @property
    def rmse_m(self) -> float:
        return float(np.sqrt(np.mean(np.sum(self.errors[:, :3] ** 2, axis=1))))

    @property
    def bias_m(self) -> float:
        return float(np.linalg.norm(self.errors[:, :3].mean(axis=0)))


def audit_monte_carlo(
    window_s: float,
    n_runs: int,
    *,
    seed: int,
    use_pr: bool,
    eph_m: float = 0.0,
    sigma_fd_hz: float = SIGMA_FD_HZ,
    carrier_hz: float = CARRIER_HZ,
) -> AuditTable:
    """One cell of the audit tables P5, P6, P6b or P6c."""
    rng = np.random.default_rng(seed)
    truth = true_state(use_pr)
    errors, nees, bound, converged = [], [], [], []
    for _ in range(n_runs):
        obs, x0 = audit_run(
            window_s,
            rng,
            use_pr=use_pr,
            eph_m=eph_m,
            sigma_fd_hz=sigma_fd_hz,
            carrier_hz=carrier_hz,
        )
        problem = audit_problem(obs, use_pr=use_pr)
        sol = gauss_newton(problem, x0, tol=AUDIT_TOL, max_iter=AUDIT_MAX_ITER)
        _, a = problem(truth)
        cov = np.linalg.inv(a.T @ a)
        e = sol.x - truth
        errors.append(e)
        nees.append(e @ np.linalg.solve(cov, e))
        bound.append(fisher.position_rms_bound(cov))
        converged.append(sol.converged)
    return AuditTable(np.array(errors), np.array(nees), np.array(bound), np.array(converged))


def audit_clock_probe(window_s: float, n_runs: int = 100, *, seed: int = 5) -> tuple[float, float]:
    """Audit table P7: position RMSE of the constant-bias estimator (Doppler and delay, started at
    the truth) on the simulation as it was, and on the same draws with the bias growing as
    b0 + d t in the pseudoranges."""
    rng = np.random.default_rng(seed)
    truth = true_state(use_pr=True)
    sq = np.zeros((n_runs, 2))
    for i in range(n_runs):
        obs, x0 = audit_run(window_s, rng, use_pr=True, start_at_truth=True)
        grown = replace(obs, z_pr=obs.z_pr + CLOCK.drift_m_s * obs.t)
        for j, data in enumerate((obs, grown)):
            sol = gauss_newton(
                audit_problem(data, use_pr=True), x0, tol=AUDIT_TOL, max_iter=AUDIT_MAX_ITER
            )
            sq[i, j] = np.sum((sol.x[:3] - truth[:3]) ** 2)
    as_is, consistent_truth = np.sqrt(sq.mean(axis=0))
    return float(as_is), float(consistent_truth)
