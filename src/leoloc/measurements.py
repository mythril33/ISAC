"""Downlink pseudorange and range-rate (Doppler) measurements of a static terminal.

Units: pseudorange in metres, range rate in metres per second. A Doppler shift converts as
f_D = -(f_c / c) * range_rate. Clock terms are in metres (bias) and metres per second (drift).
"""

from dataclasses import dataclass
from enum import StrEnum

import numpy as np

from .constants import C
from .frames import elevation_deg
from .orbits import WalkerDelta, propagate_ecef


class ClockModel(StrEnum):
    """How the terminal clock enters the measurements."""

    CONSISTENT = "consistent"
    """Bias grows with the drift: b(t) = b0 + d (t - t0). Default."""

    LEGACY = "legacy"
    """Constant bias b and an independent drift d. Physically inconsistent when d != 0; kept only
    to reproduce the earlier simulation."""


@dataclass(frozen=True)
class Clock:
    """Terminal clock: bias ``b0`` [m] at time ``t0`` [s] and drift ``d`` [m/s]."""

    bias_m: float = 300.0
    drift_m_s: float = 0.5
    t0_s: float = 0.0
    model: ClockModel = ClockModel.CONSISTENT

    def bias_at(self, t: np.ndarray) -> np.ndarray:
        t = np.asarray(t, dtype=float)
        if self.model is ClockModel.CONSISTENT:
            return self.bias_m + self.drift_m_s * (t - self.t0_s)
        return np.full_like(t, self.bias_m)


def geometry(
    sat_pos: np.ndarray, sat_vel: np.ndarray, user_pos: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Range [m], unit line of sight from user to satellite, and range rate [m/s].

    The user is static in ECEF, so the range rate is the satellite velocity along the line of sight.
    """
    diff = sat_pos - user_pos
    rng = np.linalg.norm(diff, axis=-1)
    los = diff / rng[..., None]
    rng_rate = np.sum(sat_vel * los, axis=-1)
    return rng, los, rng_rate


def visible(
    sat_pos: np.ndarray, user_pos: np.ndarray, up: np.ndarray, mask_deg: float
) -> tuple[np.ndarray, np.ndarray]:
    """Epoch and satellite indices of the pairs above the elevation mask (strictly greater)."""
    diff = sat_pos - user_pos
    los = diff / np.linalg.norm(diff, axis=-1)[..., None]
    return np.nonzero(elevation_deg(los, up) > mask_deg)


@dataclass(frozen=True)
class Observations:
    """Measurements of one window, one entry per visible (epoch, satellite) pair.

    ``sat_pos`` and ``sat_vel`` are the believed satellite states (broadcast ephemeris). The
    measurements ``z_rr`` and ``z_pr`` were generated from the true states.
    """

    t: np.ndarray
    sat: np.ndarray
    sat_pos: np.ndarray
    sat_vel: np.ndarray
    z_rr: np.ndarray
    z_pr: np.ndarray
    sigma_rr: float
    sigma_pr: float

    @property
    def n(self) -> int:
        return int(self.t.size)

    def satellites(self) -> np.ndarray:
        """Indices of the satellites that appear in the window, in increasing order."""
        return np.unique(self.sat)


def simulate(
    walker: WalkerDelta,
    user_pos: np.ndarray,
    up: np.ndarray,
    t: np.ndarray,
    *,
    carrier_hz: float,
    mask_deg: float = 20.0,
    sigma_fd_hz: float = 1.0,
    sigma_pr_m: float = 3.0,
    clock: Clock | None = None,
    along_track_m: np.ndarray | None = None,
    rng: np.random.Generator | None = None,
) -> Observations:
    """Simulate range-rate and pseudorange measurements over the epochs ``t``.

    ``along_track_m`` is the true along-track displacement of every satellite from its believed
    orbit (length ``walker.n_sats``); visibility follows the true geometry. With ``rng=None`` the
    measurements are noise free. The Earth rotation angle is zero at t = 0 and the rate is
    ``OMEGA_EARTH``: the defaults of ``propagate_ecef``, which ``along_track_design`` also uses.
    """
    clock = Clock() if clock is None else clock
    t = np.atleast_1d(np.asarray(t, dtype=float))
    believed_pos, believed_vel = propagate_ecef(walker, t)
    if along_track_m is None:
        true_pos, true_vel = believed_pos, believed_vel
    else:
        true_pos, true_vel = propagate_ecef(walker, t, along_track_m=along_track_m)
    ti, ki = visible(true_pos, user_pos, up, mask_deg)
    rng_true, _, rr_true = geometry(true_pos[ti, ki], true_vel[ti, ki], user_pos)
    sigma_rr = C / carrier_hz * sigma_fd_hz
    z_rr = rr_true + clock.drift_m_s
    z_pr = rng_true + clock.bias_at(t[ti])
    if rng is not None:
        z_rr = z_rr + rng.normal(0.0, sigma_rr, ti.size)
        z_pr = z_pr + rng.normal(0.0, sigma_pr_m, ti.size)
    return Observations(
        t=t[ti],
        sat=ki,
        sat_pos=believed_pos[ti, ki],
        sat_vel=believed_vel[ti, ki],
        z_rr=z_rr,
        z_pr=z_pr,
        sigma_rr=float(sigma_rr),
        sigma_pr=float(sigma_pr_m),
    )
