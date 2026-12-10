"""Circular two-body orbits of a Walker-delta constellation, expressed in ECEF.

Simplifications, to be stated wherever results are reported: circular Kepler motion, no J2,
Earth rotation about the z axis at a constant rate with rotation angle ``theta0`` at t = 0,
no light-time correction and no Sagnac term.
"""

from dataclasses import dataclass

import numpy as np

from .constants import MU_EARTH, OMEGA_EARTH, R_EARTH


@dataclass(frozen=True)
class WalkerDelta:
    """Walker-delta constellation i: T/P/F with T = n_planes * sats_per_plane.

    Satellite index ``k = p * sats_per_plane + s`` for plane ``p`` and slot ``s`` (plane-major).
    Plane ``p`` has right ascension of the ascending node ``2 pi p / P``. Slot ``s`` starts at
    argument of latitude ``2 pi s / S + 2 pi F p / T``.
    """

    n_planes: int
    sats_per_plane: int
    phasing: int
    altitude_m: float
    inclination_deg: float

    def __post_init__(self) -> None:
        if self.n_planes < 1 or self.sats_per_plane < 1:
            raise ValueError("n_planes and sats_per_plane must be positive")
        if not 0 <= self.phasing < self.n_planes:
            raise ValueError("phasing F must satisfy 0 <= F < n_planes")
        if self.altitude_m <= 0.0:
            raise ValueError("altitude must be positive")

    @property
    def n_sats(self) -> int:
        return self.n_planes * self.sats_per_plane

    @property
    def semi_major_axis_m(self) -> float:
        return R_EARTH + self.altitude_m

    @property
    def mean_motion_rad_s(self) -> float:
        return float(np.sqrt(MU_EARTH / self.semi_major_axis_m**3))

    @property
    def speed_m_s(self) -> float:
        """Inertial orbital speed sqrt(mu / a) [m/s]."""
        return float(np.sqrt(MU_EARTH / self.semi_major_axis_m))

    def elements(self) -> tuple[np.ndarray, np.ndarray]:
        """Right ascension of the ascending node and initial argument of latitude [rad]."""
        p = np.repeat(np.arange(self.n_planes), self.sats_per_plane)
        s = np.tile(np.arange(self.sats_per_plane), self.n_planes)
        raan = 2.0 * np.pi * p / self.n_planes
        u0 = 2.0 * np.pi * s / self.sats_per_plane + 2.0 * np.pi * self.phasing * p / self.n_sats
        return raan, u0


def _plane_axes(raan: np.ndarray, inclination_rad: float) -> tuple[np.ndarray, np.ndarray]:
    """Inertial unit vectors towards the ascending node (P) and 90 deg ahead in the plane (Q)."""
    ci, si = np.cos(inclination_rad), np.sin(inclination_rad)
    axis_p = np.stack([np.cos(raan), np.sin(raan), np.zeros_like(raan)], axis=-1)
    axis_q = np.stack([-ci * np.sin(raan), ci * np.cos(raan), np.full_like(raan, si)], axis=-1)
    return axis_p, axis_q


def _to_ecef(vec_eci: np.ndarray, angle: np.ndarray) -> np.ndarray:
    """Rotate inertial vectors (T, N, 3) by the Earth rotation angle (T,) into ECEF axes."""
    c, s = np.cos(angle)[:, None], np.sin(angle)[:, None]
    x, y, z = vec_eci[..., 0], vec_eci[..., 1], vec_eci[..., 2]
    return np.stack([c * x + s * y, -s * x + c * y, z], axis=-1)


def _transport(vec_ecef: np.ndarray, omega: float) -> np.ndarray:
    """The term -omega x r that converts a rotated inertial velocity into an ECEF velocity."""
    return np.stack(
        [
            omega * vec_ecef[..., 1],
            -omega * vec_ecef[..., 0],
            np.zeros(vec_ecef.shape[:-1]),
        ],
        axis=-1,
    )


def _select(walker: WalkerDelta, sats: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    raan, u0 = walker.elements()
    if sats is None:
        return raan, u0
    sats = np.asarray(sats, dtype=int)
    return raan[sats], u0[sats]


def propagate_ecef(
    walker: WalkerDelta,
    t: np.ndarray,
    *,
    sats: np.ndarray | None = None,
    along_track_m: np.ndarray | None = None,
    theta0_rad: float = 0.0,
    omega_rad_s: float = OMEGA_EARTH,
) -> tuple[np.ndarray, np.ndarray]:
    """ECEF position [m] and velocity [m/s] of the satellites, each of shape (len(t), N, 3).

    ``sats`` selects satellites by index; by default all satellites are returned. ``along_track_m``
    displaces each selected satellite along its orbit by a constant distance (the shift of the
    argument of latitude is distance / a). ``omega_rad_s`` is the Earth rotation rate.
    """
    t = np.atleast_1d(np.asarray(t, dtype=float))
    raan, u0 = _select(walker, sats)
    if along_track_m is not None:
        u0 = u0 + np.asarray(along_track_m, dtype=float) / walker.semi_major_axis_m
    a, n = walker.semi_major_axis_m, walker.mean_motion_rad_s
    axis_p, axis_q = _plane_axes(raan, np.radians(walker.inclination_deg))
    u = u0[None, :] + n * t[:, None]
    cu, su = np.cos(u)[..., None], np.sin(u)[..., None]
    r_eci = a * (cu * axis_p + su * axis_q)
    v_eci = a * n * (-su * axis_p + cu * axis_q)
    angle = theta0_rad + omega_rad_s * t
    pos = _to_ecef(r_eci, angle)
    vel = _to_ecef(v_eci, angle) + _transport(pos, omega_rad_s)
    return pos, vel


def along_track_partials(
    walker: WalkerDelta,
    t: np.ndarray,
    *,
    sats: np.ndarray | None = None,
    theta0_rad: float = 0.0,
    omega_rad_s: float = OMEGA_EARTH,
) -> tuple[np.ndarray, np.ndarray]:
    """Derivatives of ECEF position [m/m] and velocity [(m/s)/m] with respect to an along-track
    displacement of the satellite, each of shape (len(t), N, 3).

    ``theta0_rad`` and ``omega_rad_s`` must be the values given to ``propagate_ecef``.
    """
    t = np.atleast_1d(np.asarray(t, dtype=float))
    raan, u0 = _select(walker, sats)
    n = walker.mean_motion_rad_s
    axis_p, axis_q = _plane_axes(raan, np.radians(walker.inclination_deg))
    u = u0[None, :] + n * t[:, None]
    cu, su = np.cos(u)[..., None], np.sin(u)[..., None]
    along = -su * axis_p + cu * axis_q  # unit along-track vector = d(r_eci)/d(delta)
    radial = cu * axis_p + su * axis_q  # d(v_eci)/d(delta) = -n * radial
    angle = theta0_rad + omega_rad_s * t
    dpos = _to_ecef(along, angle)
    dvel = _to_ecef(-n * radial, angle) + _transport(dpos, omega_rad_s)
    return dpos, dvel


def inertial_velocity(
    pos_ecef: np.ndarray, vel_ecef: np.ndarray, omega_rad_s: float = OMEGA_EARTH
) -> np.ndarray:
    """Inertial velocity expressed in ECEF axes: v_ecef + omega x r."""
    return vel_ecef - _transport(pos_ecef, omega_rad_s)
