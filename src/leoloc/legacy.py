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

import numpy as np

from . import fisher
from .fisher import fisher_information, jacobian, weights, with_altitude_aid
from .frames import enu_basis, geodetic_to_ecef
from .measurements import Clock, ClockModel, Observations, simulate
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
