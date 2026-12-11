"""Downlink pseudorange and range-rate (Doppler) measurements of a static terminal.

Units: pseudorange in metres, range rate in metres per second. A Doppler shift converts as
f_D = -(f_c / c) * range_rate. Clock terms are in metres (bias) and metres per second (drift).
"""

from dataclasses import dataclass, replace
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


class MaskOn(StrEnum):
    """Which geometry the elevation mask is applied to."""

    BELIEVED = "believed"
    """The broadcast orbits, as a receiver does. The measurement set does not depend on the orbit
    error. Default (DEC-16)."""

    TRUE = "true"
    """The true orbits. The measurement set changes with the orbit error."""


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


def _elevation(sat_pos: np.ndarray, user_pos: np.ndarray, up: np.ndarray) -> np.ndarray:
    diff = sat_pos - user_pos
    return elevation_deg(diff / np.linalg.norm(diff, axis=-1)[..., None], up)


def _above_mask(elevation: np.ndarray, mask_deg: float) -> tuple[np.ndarray, ...]:
    """Indices of the pairs above the elevation mask: strictly greater. The one place where the
    mask rule is written."""
    return np.nonzero(elevation > mask_deg)


def visible(
    sat_pos: np.ndarray, user_pos: np.ndarray, up: np.ndarray, mask_deg: float
) -> tuple[np.ndarray, np.ndarray]:
    """Epoch and satellite indices of the pairs above the elevation mask (strictly greater)."""
    return _above_mask(_elevation(sat_pos, user_pos, up), mask_deg)


@dataclass(frozen=True)
class Observations:
    """Measurements of one window, one entry per visible (epoch, satellite) pair.

    ``sat_pos`` and ``sat_vel`` are the believed satellite states (broadcast ephemeris). The
    measurements ``z_rr`` and ``z_pr`` were generated from the true states.

    ``sigma_rr`` [m/s] and ``sigma_pr`` [m] are the noise standard deviations: one number for all
    pairs, or one value per pair (stored as a read-only copy). ``add_noise`` draws the noise with
    them and ``fisher.weights`` weights the measurements with them. The two agree only if the
    values are set before the noise is drawn: simulate without ``rng``, set the per-pair values
    with ``dataclasses.replace``, ``select``, then ``add_noise``. Nothing stops a later change
    of the values on noisy data, or a second ``add_noise``.

    ``elevation`` [deg] is the elevation of each pair in the geometry the mask was applied to,
    as ``simulate`` computed it; it is not recomputed if other fields are replaced.
    """

    t: np.ndarray
    sat: np.ndarray
    sat_pos: np.ndarray
    sat_vel: np.ndarray
    z_rr: np.ndarray
    z_pr: np.ndarray
    sigma_rr: float | np.ndarray
    sigma_pr: float | np.ndarray
    elevation: np.ndarray | None = None

    def __post_init__(self) -> None:
        for name in ("sigma_rr", "sigma_pr"):
            value = getattr(self, name)
            shape = np.shape(value)
            if shape not in ((), (self.n,)):
                raise ValueError(f"{name} has shape {shape}; expected a number or ({self.n},)")
            if shape != ():
                # A private read-only copy: a later change of the caller's array must not change
                # the weights of this object.
                value = np.array(value, dtype=float)
                value.setflags(write=False)
                object.__setattr__(self, name, value)
            if not np.all(np.isfinite(value) & (np.asarray(value) > 0.0)):
                raise ValueError(f"{name} must be finite and positive")
        if self.elevation is not None and np.shape(self.elevation) != (self.n,):
            raise ValueError(
                f"elevation has shape {np.shape(self.elevation)}; expected ({self.n},)"
            )

    @property
    def n(self) -> int:
        return int(self.t.size)

    def select(self, keep: np.ndarray) -> "Observations":
        """The pairs where ``keep`` is true, in the same order (for example the pairs whose
        signal-to-noise ratio is above the threshold of the noise model)."""
        keep = np.asarray(keep)
        if keep.dtype != bool or keep.shape != (self.n,):
            raise ValueError(f"keep must be a boolean array of shape ({self.n},)")

        def cut(x):
            return x if x is None or np.ndim(x) == 0 else np.asarray(x)[keep]

        return replace(
            self,
            t=self.t[keep],
            sat=self.sat[keep],
            sat_pos=self.sat_pos[keep],
            sat_vel=self.sat_vel[keep],
            z_rr=self.z_rr[keep],
            z_pr=self.z_pr[keep],
            sigma_rr=cut(self.sigma_rr),
            sigma_pr=cut(self.sigma_pr),
            elevation=cut(self.elevation),
        )

    def satellites(self) -> np.ndarray:
        """Indices of the satellites that appear in the window, in increasing order."""
        return np.unique(self.sat)


def candidate_sats(
    walker: WalkerDelta,
    user_pos: np.ndarray,
    up: np.ndarray,
    t: np.ndarray,
    *,
    mask_deg: float,
    margin_deg: float = 5.0,
    step_s: float = 10.0,
) -> np.ndarray:
    """Indices of the satellites that can be above the mask at some epoch of ``t``.

    The believed orbits are sampled every ``step_s`` seconds, and at both ends of the window; a
    satellite is kept if it is above ``mask_deg - margin_deg`` at a sample. Passing the result as
    ``sats`` to ``simulate`` gives the same measurements as the full constellation as long as no
    elevation changes by more than the margin between samples and under the orbit error. At 550
    km and a 20 degree mask the elevation near the mask changes by less than 0.4 degrees per
    second.
    """
    t = np.atleast_1d(np.asarray(t, dtype=float))
    coarse = np.unique(np.append(np.arange(t[0], t[-1], step_s), t[-1]))
    pos, _ = propagate_ecef(walker, coarse)
    _, ki = visible(pos, user_pos, up, mask_deg - margin_deg)
    return np.unique(ki)


def add_noise(obs: Observations, rng: np.random.Generator) -> Observations:
    """A copy of ``obs`` with white Gaussian noise added to its measurements.

    All range-rate noise is drawn first, then all pseudorange noise: the order ``simulate`` uses.
    The standard deviations are those of ``obs``, per pair if it carries them per pair.
    """
    return replace(
        obs,
        z_rr=obs.z_rr + rng.normal(0.0, obs.sigma_rr, obs.n),
        z_pr=obs.z_pr + rng.normal(0.0, obs.sigma_pr, obs.n),
    )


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
    mask_on: MaskOn = MaskOn.BELIEVED,
    sats: np.ndarray | None = None,
    rng: np.random.Generator | None = None,
) -> Observations:
    """Simulate range-rate and pseudorange measurements over the epochs ``t``.

    ``along_track_m`` is the true along-track displacement of every satellite from its believed
    orbit (length ``walker.n_sats``). The elevation mask is applied to the believed orbits unless
    ``mask_on`` says otherwise. ``sats`` restricts the simulation to these satellite indices (see
    ``candidate_sats``); ``Observations.sat`` always holds indices into the full constellation.
    With ``rng=None`` the measurements are noise free; with ``rng`` the noise is drawn with the
    two scalar standard deviations given here. The Earth rotation angle is zero at t = 0
    and the rate is ``OMEGA_EARTH``: the defaults of ``propagate_ecef``, which
    ``along_track_design`` also uses.
    """
    clock = Clock() if clock is None else clock
    t = np.atleast_1d(np.asarray(t, dtype=float))
    index = np.arange(walker.n_sats) if sats is None else np.asarray(sats, dtype=int)
    believed_pos, believed_vel = propagate_ecef(walker, t, sats=index)
    if along_track_m is None:
        true_pos, true_vel = believed_pos, believed_vel
    else:
        shift = np.asarray(along_track_m, dtype=float)[index]
        true_pos, true_vel = propagate_ecef(walker, t, sats=index, along_track_m=shift)
    mask_pos = believed_pos if MaskOn(mask_on) is MaskOn.BELIEVED else true_pos
    elevation = _elevation(mask_pos, user_pos, up)
    ti, ki = _above_mask(elevation, mask_deg)
    rng_true, _, rr_true = geometry(true_pos[ti, ki], true_vel[ti, ki], user_pos)
    obs = Observations(
        t=t[ti],
        sat=index[ki],
        sat_pos=believed_pos[ti, ki],
        sat_vel=believed_vel[ti, ki],
        z_rr=rr_true + clock.drift_m_s,
        z_pr=rng_true + clock.bias_at(t[ti]),
        sigma_rr=float(C / carrier_hz * sigma_fd_hz),
        sigma_pr=float(sigma_pr_m),
        elevation=elevation[ti, ki],
    )
    return obs if rng is None else add_noise(obs, rng)
