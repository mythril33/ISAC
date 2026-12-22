"""Reference scenarios: a 3GPP-anchored LEO payload mapped onto a direct-radiating array.

Sourced values (3GPP TR 38.821 V16.2.0, Tables 6.1.1.1-1/-2 and 6.1.3.3-1; TR 38.811 for the
path-loss and slant-range formulas): altitude 600 km, S-band at 2 GHz with 30 MHz, EIRP
density 34 dBW/MHz (Set-1) and 28 dBW/MHz (Set-2), handheld terminal with 0 dBi and a 7 dB
noise figure at 290 K, shadowing margin 3 dB, scintillation 2.2 dB, reference back-off 5 dB.

Assumptions of this project (3GPP defines neither a satellite array nor a satellite amplifier):

* the per-beam EIRP is produced by an ``n x n`` half-wavelength array with element gain
  ``pi cos(theta)``: Set-2 on 8 x 8 (23.0 dBi against 24 dBi in the report) and Set-1 on
  16 x 16 (29.1 dBi against 30 dBi);
* the 3GPP EIRP is reached with every element ``reference_obo_db`` below its saturation power,
  which fixes the per-element saturation power;
* the "fixed" terminal (10 dBi) is not a 3GPP terminal; it only provides a high-SNR case.
"""

from dataclasses import dataclass

import numpy as np

from . import link
from .array import UPA, element_gain
from .scenario import Scenario

T0_K = 290.0
# hexagonal offsets (in units of the user spacing): centre, first ring, then part of the second
_HEX = np.array(
    [
        [0.0, 0.0],
        [1.0, 0.0],
        [-0.5, 0.8660254037844386],
        [-0.5, -0.8660254037844386],
        [0.5, 0.8660254037844386],
        [-1.0, 0.0],
        [0.5, -0.8660254037844386],
        [1.5, 0.8660254037844386],
        [0.0, 1.7320508075688772],
        [-1.5, 0.8660254037844386],
        [-1.5, -0.8660254037844386],
        [0.0, -1.7320508075688772],
        [1.5, -0.8660254037844386],
    ]
)


@dataclass(frozen=True)
class Payload:
    """Array and power class of the satellite."""

    name: str
    n_side: int
    eirp_density_dbw_per_mhz: float
    carrier_hz: float = 2.0e9
    bandwidth_hz: float = 30.0e6
    altitude_m: float = 600.0e3
    reference_obo_db: float = 5.0

    @property
    def array(self) -> UPA:
        return UPA(self.n_side, self.n_side)

    @property
    def wavelength(self) -> float:
        return link.C_LIGHT / self.carrier_hz

    @property
    def eirp_w(self) -> float:
        """Beam EIRP of the 3GPP parameter set over the whole bandwidth."""
        return float(link.undb(self.eirp_density_dbw_per_mhz) * self.bandwidth_hz / 1e6)

    @property
    def reference_element_power_w(self) -> float:
        """Per-element power that gives the 3GPP EIRP with one boresight beam."""
        n = self.n_side**2
        return self.eirp_w / (n**2 * float(element_gain(np.zeros(2))))

    @property
    def p_sat_w(self) -> float:
        """Per-element saturation power (assumption: 3GPP EIRP at the reference back-off)."""
        return self.reference_element_power_w * float(link.undb(self.reference_obo_db))


@dataclass(frozen=True)
class Terminal:
    """User terminal and the link margins applied to it."""

    name: str
    rx_gain_dbi: float
    noise_figure_db: float
    antenna_temperature_k: float = 290.0
    margins_db: float = 0.0

    @property
    def t_sys_k(self) -> float:
        return self.antenna_temperature_k + T0_K * (float(link.undb(self.noise_figure_db)) - 1.0)


S8 = Payload("S-band 8x8 (TR 38.821 Set-2)", 8, 28.0)
S16 = Payload("S-band 16x16 (TR 38.821 Set-1)", 16, 34.0)
# 3 dB shadowing + 2.2 dB scintillation + 0.07 dB atmosphere, TR 38.821 Table 6.1.3.3-1
HANDHELD_MARGINS = Terminal("handheld, 3GPP margins", 0.0, 7.0, margins_db=5.27)
HANDHELD = Terminal("handheld, no margins", 0.0, 7.0)
FIXED = Terminal("fixed terminal, 10 dBi (assumption)", 10.0, 7.0)

REFERENCE = {
    # key: (payload, terminal, elevation of the cell centre in degrees)
    "s8_mid": (S8, HANDHELD_MARGINS, 50.0),
    "s8_nadir": (S8, HANDHELD, 85.0),
    "s8_fixed": (S8, FIXED, 85.0),
    "s16_mid": (S16, HANDHELD_MARGINS, 50.0),
    "s16_nadir": (S16, HANDHELD, 85.0),
}


def cell_centre(payload: Payload, elevation_deg: float, azimuth_deg: float = 0.0) -> np.ndarray:
    """Direction cosines of the ground point seen under ``elevation_deg``."""
    sin_theta = (
        link.R_EARTH / (link.R_EARTH + payload.altitude_m) * np.cos(np.deg2rad(elevation_deg))
    )
    az = np.deg2rad(azimuth_deg)
    return sin_theta * np.array([np.cos(az), np.sin(az)])


def user_gain(payload: Payload, terminal: Terminal, u) -> np.ndarray:
    """Per-element saturation signal-to-noise ratio ``g_k`` for users in directions ``u``."""
    u = np.atleast_2d(u)
    theta = link.nadir_angle(u)
    return link.element_snr(
        payload.p_sat_w,
        element_gain(u),
        link.slant_range(payload.altitude_m, theta),
        payload.wavelength,
        float(link.undb(terminal.rx_gain_dbi)),
        terminal.t_sys_k,
        payload.bandwidth_hz,
        float(link.undb(terminal.margins_db)),
    )


def layout(centre, spacing_u: float, n_points: int, rotation_deg: float = 0.0) -> np.ndarray:
    """``n_points`` directions on a hexagonal grid of spacing ``spacing_u`` around ``centre``."""
    if n_points > len(_HEX):
        raise ValueError(f"at most {len(_HEX)} points")
    rot = np.deg2rad(rotation_deg)
    r = np.array([[np.cos(rot), -np.sin(rot)], [np.sin(rot), np.cos(rot)]])
    return np.asarray(centre) + spacing_u * _HEX[:n_points] @ r.T


def build(
    key: str,
    amp,
    n_users: int = 4,
    spacing_bw: float = 1.5,
    target_offset_bw=(0.75, -0.9),
    n_sense: int = 2,
    rotation_deg: float = 180.0,
    min_elevation_deg: float = 10.0,
) -> Scenario:
    """Reference scenario ``key`` with ``n_users`` on a hexagonal grid and one sensing direction.

    ``spacing_bw`` and ``target_offset_bw`` are in half-power beamwidths of the array (in
    direction-cosine units); the sensing direction is given relative to the cell centre. The
    cell centre lies on the array x axis; with the default rotation the single outer user of a
    small layout is on the nadir side. Every direction must be seen from the ground at or above
    ``min_elevation_deg``.
    """
    payload, terminal, elevation_deg = REFERENCE[key]
    arr = payload.array
    bw = arr.beamwidth_u()[0]
    centre = cell_centre(payload, elevation_deg)
    users = layout(centre, spacing_bw * bw, n_users, rotation_deg)
    target = centre + bw * np.asarray(target_offset_bw, dtype=float)
    limit = np.sin(link.max_nadir_angle(payload.altitude_m, np.deg2rad(min_elevation_deg)))
    if np.any(np.linalg.norm(np.vstack([users, target]), axis=1) > limit):
        raise ValueError(f"a direction of '{key}' is below {min_elevation_deg} degrees elevation")
    g = user_gain(payload, terminal, users)
    meta = {
        "key": key,
        "payload": payload,
        "terminal": terminal,
        "elevation_deg": elevation_deg,
        "beamwidth_u": bw,
        "spacing_bw": spacing_bw,
        "full_beam_snr_db": float(link.db(arr.n**2 * g.mean())),
    }
    return Scenario(arr, users, g, target[None, :], amp, n_sense=n_sense, name=key, meta=meta)
