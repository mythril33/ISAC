"""Reference scenarios: a 3GPP-anchored LEO payload mapped onto a direct-radiating array.

Sourced values, S band (3GPP TR 38.821 V16.2.0, Tables 6.1.1.1-1/-2 and 6.1.3.3-1; TR 38.811
for the path-loss and slant-range formulas): altitude 600 km, 2 GHz, EIRP density 34 dBW/MHz
(Set-1) and 28 dBW/MHz (Set-2), handheld terminal with 0 dBi and a 7 dB noise figure at 290 K,
shadowing margin 3 dB, scintillation 2.2 dB, reference back-off 5 dB. The carrier is 20 MHz
wide, the widest channel of the S-band operating bands in TS 38.108 V19.3.0 (the link budget of
TR 38.821 uses 30 MHz; with a fixed EIRP density the bandwidth changes powers in watts only).

Sourced values, Ku band (3GPP TR 38.863 V20.0.0, Tables 6c.2.2.1-2 and 6c.2.2.2-1): LEO at
600 km, 11 GHz downlink, EIRP density 7 dBW/MHz, terminal with a 60 cm dish, 34.3 dBi and a
2.5 dB noise figure. The carrier is 100 MHz wide (TS 38.108 V19.3.0, bands n248/n247).

Leakage-ratio limits (TS 38.108 V19.3.0, LEO class): 24 dB below 10 GHz (Table 6.6.3.2-2),
16 dB in the Ku bands (Table 9.7.3.2a-2); emission mask of Table 6.6.4.2-1 with 3 dB for LEO.

Assumptions of this project (3GPP defines neither a satellite array nor a satellite amplifier):

* the per-beam EIRP is produced by an ``n x n`` half-wavelength array with element gain
  ``pi cos(theta)``: Set-2 on 8 x 8 (23.0 dBi against 24 dBi in the report) and Set-1 on
  16 x 16 (29.1 dBi against 30 dBi);
* the 3GPP EIRP is reached with every element ``reference_obo_db`` below its saturation power,
  which fixes the per-element saturation power;
* the "fixed" terminal (10 dBi) is not a 3GPP terminal; it only provides a high-SNR case;
* the Ku-band payload keeps the 8 x 8 half-wavelength array and is scaled to the 3GPP EIRP
  density. It stands in for the 3GPP satellite (38.5 dBi from a 0.91 m aperture), it is not
  that satellite: the array has 23.0 dBi and needs about 35 times its transmit power;
* the antenna temperature of the Ku-band terminal, 150 K, is the value TR 38.821 gives for a
  Ka-band dish terminal; TR 38.863 states none.

Bandwidths. The radiated power is the 3GPP EIRP density times the channel bandwidth, as in the
3GPP link budgets. The single-carrier signal of the study fills the transmission bandwidth
configuration of that channel (TS 38.108 V19.3.0 Table 5.3.2-1: 106 resource blocks of 180 kHz,
19.08 MHz, in 20 MHz; 273 of 360 kHz, 98.28 MHz, in 100 MHz), so its symbol rate is that width
divided by ``1 + rolloff``. The noise of a user is taken over the symbol rate: ``g_k`` is a
signal-to-noise ratio per symbol, 1.17 dB (S band) and 1.04 dB (Ku band) above the ratio over
the channel bandwidth that the 3GPP tables list.
"""

from dataclasses import dataclass, replace

import numpy as np

from . import link
from .array import UPA, element_gain
from .scenario import Scenario
from .waveform import MASK_DELTA_LEO_DB, EmissionLimit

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
    bandwidth_hz: float = 20.0e6  # channel bandwidth
    altitude_m: float = 600.0e3
    reference_obo_db: float = 5.0
    occupied_hz: float = 19.08e6  # transmission bandwidth configuration of the channel
    rolloff: float = 0.25

    def __post_init__(self):
        if not 0.0 < self.occupied_hz <= self.bandwidth_hz:
            raise ValueError("the occupied band must fit into the channel")

    @property
    def occupancy(self) -> float:
        """Occupied band over channel bandwidth."""
        return self.occupied_hz / self.bandwidth_hz

    @property
    def symbol_rate_hz(self) -> float:
        """Symbol rate of a root-raised-cosine signal that fills the occupied band."""
        return self.occupied_hz / (1.0 + self.rolloff)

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
K8 = Payload(
    "Ku-band 8x8 (EIRP density of TR 38.863, LEO-600)",
    8,
    7.0,
    carrier_hz=11.0e9,
    bandwidth_hz=100.0e6,
    occupied_hz=98.28e6,
)
# 3 dB shadowing + 2.2 dB scintillation + 0.07 dB atmosphere, TR 38.821 Table 6.1.3.3-1
HANDHELD_MARGINS = Terminal("handheld, 3GPP margins", 0.0, 7.0, margins_db=5.27)
HANDHELD = Terminal("handheld, no margins", 0.0, 7.0)
FIXED = Terminal("fixed terminal, 10 dBi (assumption)", 10.0, 7.0)
VSAT = Terminal("60 cm dish (TR 38.863)", 34.3, 2.5, antenna_temperature_k=150.0)

REFERENCE = {
    # key: (payload, terminal, elevation of the cell centre in degrees)
    "s8_mid": (S8, HANDHELD_MARGINS, 50.0),
    "s8_nadir": (S8, HANDHELD, 85.0),
    "s8_fixed": (S8, FIXED, 85.0),
    "s16_mid": (S16, HANDHELD_MARGINS, 50.0),
    "s16_nadir": (S16, HANDHELD, 85.0),
    "k8_vsat": (K8, VSAT, 85.0),
}


ACLR_MIN_BELOW_10GHZ_DB = 24.0  # TS 38.108 V19.3.0 Table 6.6.3.2-2 (LEO class)
ACLR_MIN_KU_DB = 16.0  # TS 38.108 V19.3.0 Table 9.7.3.2a-2 (LEO class, bands n248/n247)


def emission_limit(key: str, mask: bool = True, evm_max: float | None = None) -> EmissionLimit:
    """Transmitter rules of TS 38.108 for the reference case ``key`` (LEO class).

    The leakage ratio follows from the band; ``mask`` adds the out-of-band emission mask and
    ``evm_max`` the modulation-quality limit of the modulation the link is taken to carry. The
    spectral measurements use the occupancy of the payload's channel.
    """
    payload = REFERENCE[key][0]
    aclr = ACLR_MIN_BELOW_10GHZ_DB if payload.carrier_hz < 10.0e9 else ACLR_MIN_KU_DB
    delta = MASK_DELTA_LEO_DB if mask else None
    return EmissionLimit(aclr, delta, evm_max, occupancy=payload.occupancy)


def cell_centre(payload: Payload, elevation_deg: float, azimuth_deg: float = 0.0) -> np.ndarray:
    """Direction cosines of the ground point seen under ``elevation_deg``."""
    sin_theta = (
        link.R_EARTH / (link.R_EARTH + payload.altitude_m) * np.cos(np.deg2rad(elevation_deg))
    )
    az = np.deg2rad(azimuth_deg)
    return sin_theta * np.array([np.cos(az), np.sin(az)])


def user_gain(payload: Payload, terminal: Terminal, u) -> np.ndarray:
    """Per-element saturation signal-to-noise ratio ``g_k`` per symbol, for users at ``u``."""
    u = np.atleast_2d(u)
    theta = link.nadir_angle(u)
    return link.element_snr(
        payload.p_sat_w,
        element_gain(u),
        link.slant_range(payload.altitude_m, theta),
        payload.wavelength,
        float(link.undb(terminal.rx_gain_dbi)),
        terminal.t_sys_k,
        payload.symbol_rate_hz,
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
    reference_obo_db: float | None = None,
) -> Scenario:
    """Reference scenario ``key`` with ``n_users`` on a hexagonal grid and one sensing direction.

    ``spacing_bw`` and ``target_offset_bw`` are in half-power beamwidths of the array (in
    direction-cosine units); the sensing direction is given relative to the cell centre. The
    cell centre lies on the array x axis; with the default rotation the single outer user of a
    small layout is on the nadir side. Every direction must be seen from the ground at or above
    ``min_elevation_deg``. ``reference_obo_db`` replaces the reference back-off of the payload,
    i.e. the saturation power of the elements behind the same 3GPP EIRP.
    """
    payload, terminal, elevation_deg = REFERENCE[key]
    if reference_obo_db is not None:
        payload = replace(payload, reference_obo_db=float(reference_obo_db))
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
