"""Geometry and link budget for a nadir-pointing LEO array (spherical Earth).

The array frame has its boresight (+z) towards the sub-satellite point. A direction is given
by its nadir angle ``theta`` (angle from boresight) and azimuth ``phi``; its direction cosines
are ``u = (sin(theta) cos(phi), sin(theta) sin(phi))``.
"""

import numpy as np

C_LIGHT = 299_792_458.0  # m/s
K_BOLTZMANN = 1.380649e-23  # J/K
R_EARTH = 6_371_000.0  # m, mean radius


def db(x):
    """Power ratio to decibels."""
    return 10.0 * np.log10(x)


def undb(x_db):
    """Decibels to power ratio."""
    return 10.0 ** (np.asarray(x_db) / 10.0)


def max_nadir_angle(h: float, min_elevation_rad: float = 0.0) -> float:
    """Largest nadir angle that reaches the ground at or above ``min_elevation_rad``."""
    return float(np.arcsin(R_EARTH / (R_EARTH + h) * np.cos(min_elevation_rad)))


def slant_range(h: float, theta):
    """Distance from the satellite to the ground point seen at nadir angle ``theta``."""
    theta = np.asarray(theta, dtype=float)
    r = R_EARTH + h
    disc = R_EARTH**2 - (r * np.sin(theta)) ** 2
    if np.any(disc < 0):
        raise ValueError("direction does not intersect the Earth")
    return r * np.cos(theta) - np.sqrt(disc)


def elevation(h: float, theta):
    """Elevation angle of the satellite seen from the ground point at nadir angle ``theta``."""
    theta = np.asarray(theta, dtype=float)
    return np.arccos(np.clip((R_EARTH + h) / R_EARTH * np.sin(theta), -1.0, 1.0))


def ground_distance(h: float, theta):
    """Ground arc length from the sub-satellite point to the point at nadir angle ``theta``."""
    theta = np.asarray(theta, dtype=float)
    return R_EARTH * (np.pi / 2 - theta - elevation(h, theta))


def nadir_angle_from_ground_distance(h: float, s):
    """Inverse of :func:`ground_distance`."""
    psi = np.asarray(s, dtype=float) / R_EARTH
    r = R_EARTH + h
    d = np.sqrt(R_EARTH**2 + r**2 - 2 * R_EARTH * r * np.cos(psi))
    return np.arcsin(np.clip(R_EARTH * np.sin(psi) / d, -1.0, 1.0))


def direction_from_ground_offset(h: float, east_m, north_m) -> np.ndarray:
    """Direction cosines of the ground point at the given offsets from the sub-satellite point.

    The array x axis points east and the y axis north; offsets are arc lengths on the ground.
    """
    east = np.asarray(east_m, dtype=float)
    north = np.asarray(north_m, dtype=float)
    s = np.hypot(east, north)
    sin_theta = np.sin(nadir_angle_from_ground_distance(h, s))
    safe = np.where(s > 0, s, 1.0)
    return np.stack([sin_theta * east / safe, sin_theta * north / safe], axis=-1)


def nadir_angle(u):
    """Nadir angle of a direction given by its direction cosines."""
    u = np.asarray(u, dtype=float)
    return np.arcsin(np.clip(np.hypot(u[..., 0], u[..., 1]), 0.0, 1.0))


def path_gain(d, wavelength: float):
    """Free-space path gain ``(lambda / (4 pi d))**2`` between isotropic antennas."""
    return (wavelength / (4.0 * np.pi * np.asarray(d, dtype=float))) ** 2


def noise_power(t_sys_k: float, bandwidth_hz: float) -> float:
    """Thermal noise power ``k T B`` in watts."""
    return K_BOLTZMANN * t_sys_k * bandwidth_hz


def element_snr(
    p_sat_w: float,
    element_gain: float,
    d,
    wavelength: float,
    rx_gain: float,
    t_sys_k: float,
    bandwidth_hz: float,
    extra_loss: float = 1.0,
):
    """Received signal-to-noise ratio when one element radiates its saturation power.

    This is the per-user constant ``g_k`` of the normalised model: with powers measured in units
    of the per-element saturation power and noise power one, the user channel is
    ``h_k = sqrt(g_k) a(u_k)``. A coherent beam from ``n`` elements at saturation gives
    ``n**2 g_k``.
    """
    return (
        p_sat_w
        * element_gain
        * path_gain(d, wavelength)
        * rx_gain
        / (extra_loss * noise_power(t_sys_k, bandwidth_hz))
    )


def echo_element_snr(
    p_sat_w: float,
    element_gain: float,
    d,
    wavelength: float,
    rcs_m2: float,
    t_sys_k: float,
    integration_time_s: float,
    extra_loss: float = 1.0,
):
    """Monostatic echo signal-to-noise ratio per unit illumination and per receive element.

    With illumination ``a^H R a`` (in units of the element saturation power) and coherent
    reception on ``n`` elements over ``integration_time_s``, the echo signal-to-noise ratio is
    ``n * (a^H R a) *`` this value. Radar equation with the element gain on both ways:
    ``P_sat G_e**2 lambda**2 sigma T_int / ((4 pi)**3 d**4 k T_sys L)``.
    """
    d = np.asarray(d, dtype=float)
    return (
        p_sat_w
        * element_gain**2
        * wavelength**2
        * rcs_m2
        * integration_time_s
        / ((4.0 * np.pi) ** 3 * d**4 * K_BOLTZMANN * t_sys_k * extra_loss)
    )
