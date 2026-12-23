"""Detection signal-to-noise ratio of a ground receiver, from stored sensing records.

Implements Sections 3, 5 and 6 of ``docs/c3/DETECTION_MODEL.md`` on the records of
:func:`satisac.detect.sensing_record`. A receiver at a distance ``R_r`` from the target removes the
direct path by a least-squares fit of a canceller reference, then correlates over the coherent
interval ``T`` with a detector reference.

Names of references: those stored in the record (``"R1u"``, ``"R1s"``, ``"R1x"``, ``"R2"``,
``"R2a_..."``), ``"R3"`` (the in-channel waveform ``q`` itself) and ``"R3n"`` (``q`` with the white
noise of a reference antenna, filtered over the occupied band like every other reference).

Illuminations are in units of the element saturation power, as in the record: they are not divided
by ``N**2``. All ratios are linear unless a name ends in ``_db``.
"""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq
from scipy.stats import ncx2

from .. import link
from ..array import element_gain
from ..scenarios import T0_K, Payload

MU_EARTH = 3.986004418e14  # m^3/s^2, gravitational parameter
_ROUNDING = 1e-24  # share of the power of q below which an unexplained part is rounding error


@dataclass(frozen=True)
class SensingReceiver:
    """Ground receiver: an echo antenna and, optionally, a reference antenna.

    ``gain_dbi`` is the gain ``G_r`` of the echo antenna towards the target, ``direct_gain_dbi``
    its gain ``G_d`` towards the satellite and ``reference_gain_dbi`` the gain ``G_ref`` of the
    reference antenna towards the satellite (None: there is no such antenna). Both channels have
    the same noise figure and antenna temperature. ``losses_db`` lowers the echo, the direct path
    and the recorded reference alike.
    """

    name: str
    gain_dbi: float
    noise_figure_db: float
    antenna_temperature_k: float
    direct_gain_dbi: float = 0.0
    reference_gain_dbi: float | None = None
    losses_db: float = 0.0

    @property
    def t_sys_k(self) -> float:
        return self.antenna_temperature_k + T0_K * (float(link.undb(self.noise_figure_db)) - 1.0)


# Assumptions, Section 10 of the specification. The gains towards the satellite are swept.
S_BAND_RECEIVER = SensingReceiver("12 x 12 half-wavelength array, efficiency 0.6", 24.3, 3.0, 290.0)
KU_BAND_RECEIVER = SensingReceiver("60 cm dish", 34.3, 2.5, 150.0)


@dataclass(frozen=True)
class LinkTerms:
    """Received powers per unit illumination, relative to the noise.

    - ``a_e`` [1/s]: echo power over the noise density;
    - ``a_d``: direct path in the echo antenna, per symbol;
    - ``a_ref``: direct path in the reference antenna, per symbol (0 without such an antenna);
    - ``symbol_rate_hz``: the symbol rate ``R_s`` these per-symbol ratios refer to.

    The three ratios may be arrays that broadcast against each other.
    """

    a_e: float
    a_d: float
    a_ref: float
    symbol_rate_hz: float


def link_terms(
    payload: Payload, receiver: SensingReceiver, u_target, r_r_m: float, rcs_m2: float = 1.0
) -> LinkTerms:
    """Link terms for the sensing direction ``u_target`` (direction cosines).

    The target is on the ground at the slant range ``R_t`` of that direction, the receiver
    ``r_r_m`` metres from it. Up to about 10 km the receiver sees the satellite at the same angle
    and range as the target does; the direct path is computed with ``R_t`` and the element gain of
    the sensing direction. The echo is

        ``a_e = P_sat g_e G_r lambda^2 sigma / ((4 pi)^3 R_t^2 R_r^2 L k T_sys)``,

    the monostatic formula of :func:`satisac.link.echo_element_snr` with the geometric means of
    the two gains and of the two distances. Per-symbol ratios have the noise of one symbol rate.
    """
    g_e = float(element_gain(u_target))
    r_t = float(link.slant_range(payload.altitude_m, link.nadir_angle(u_target)))
    loss = float(link.undb(receiver.losses_db))

    def direct(gain_dbi):
        return float(
            link.element_snr(
                payload.p_sat_w,
                g_e,
                r_t,
                payload.wavelength,
                float(link.undb(gain_dbi)),
                receiver.t_sys_k,
                payload.symbol_rate_hz,
                loss,
            )
        )

    echo = link.echo_element_snr(
        payload.p_sat_w,
        np.sqrt(g_e * link.undb(receiver.gain_dbi)),
        np.sqrt(r_t * r_r_m),
        payload.wavelength,
        rcs_m2,
        receiver.t_sys_k,
        1.0,
        loss,
    )
    g_ref = receiver.reference_gain_dbi
    a_ref = 0.0 if g_ref is None else direct(g_ref)
    return LinkTerms(float(echo), direct(receiver.direct_gain_dbi), a_ref, payload.symbol_rate_hz)


# ---- references


def _bin_width(record) -> float:
    edges = record["bin_edges"]
    return (edges[-1] - edges[0]) / (len(edges) - 1)


def reference_snr(record, direction: int, a_ref):
    """Signal-to-noise ratio ``rho_r`` of the recorded reference R3n, in the occupied band.

    ``a_ref I_ch`` is the ratio with the noise of one symbol rate. The recorded signal is filtered
    over the occupied band, ``1 + rolloff`` symbol rates, so that it carries that much more noise.
    """
    edges = record["bin_edges"]
    return np.asarray(a_ref) * record["directions"][direction]["i_ch"] / (edges[-1] - edges[0])


def _shape(powers) -> np.ndarray:
    """Bin powers scaled to unit sum (all zero if there is no power)."""
    powers = np.asarray(powers, dtype=float)
    total = powers.sum()
    return powers / total if total > 0.0 else powers


def _reference(record, direction, name, a_ref):
    """``eta`` and the binned spectra of the reference and of what it leaves of ``q``.

    The first spectrum is scaled to unit sum, the second is in units of ``I_ch``: it sums to
    ``1 - eta``. It is taken from the stored spectrum and not from the stored ``eta``, of which a
    record with rounded numbers keeps few digits of the difference to one.

    For R3n, ``p = q + w`` with the white noise ``w`` of power ``I_ch / rho``. The fit gives
    ``kappa = eta = rho / (1 + rho)`` and leaves ``e = (1 - eta) q - eta w``: of the power
    ``I_ch / (1 + rho)`` the share ``1 / (1 + rho)`` has the spectrum of ``q``, the rest is white.
    """
    d = record["directions"][direction]
    q = _shape(d["spectrum"])
    if name == "R3":
        return 1.0, q, np.zeros_like(q)
    if name == "R3n":
        rho = np.asarray(reference_snr(record, direction, a_ref))
        r = rho[..., None]
        white = np.full_like(q, 1.0 / q.size)
        return rho / (1.0 + rho), (r * q + white) / (1.0 + r), (q + r * white) / (1.0 + r) ** 2
    ref = d["references"][name]
    left = np.asarray(ref["unexplained"], dtype=float) / d["i_ch"]
    if left.sum() <= _ROUNDING:
        left = np.zeros_like(left)
    return ref["eta"], _shape(ref["explained"]), left


def unexplained_overlap(record, direction: int, detector: str, canceller: str, a_ref=0.0):
    """``(1 - eta(p_c)) xi``: what the canceller leaves, as the correlator sees it.

    ``xi = R_s integral S_p S_e df / (P_p P_e)`` between the detector reference ``p`` and the
    residual ``e`` of the canceller reference, from the binned spectra for every pair. It holds
    for cells more than about five symbols of delay away from the direct path, or one to two
    symbols and a few Doppler cells away; below about one symbol of delay the floor can be two to
    three times larger at any Doppler shift.

    The overlap stored with a reference, :func:`stored_overlap`, is not used: it is the mean over
    all delays of the block, those near the direct path included, and so it is too large where the
    residual is correlated with the reference at short delays.
    """
    p = _reference(record, direction, detector, a_ref)[1]
    e = _reference(record, direction, canceller, a_ref)[2]
    return np.sum(p * e, axis=-1) / _bin_width(record)


def stored_overlap(record, direction: int, reference: str) -> float:
    """Overlap ``xi`` of a stored reference with its own residual, from unsmoothed periodograms.

    A diagnostic: see :func:`satisac.detect.split`. Where it exceeds the overlap of the binned
    spectra by more than its scatter, the residual is correlated with the reference at short
    delays. It is 0 if the reference explains the waveform up to rounding errors.
    """
    return record["directions"][direction]["references"][reference]["xi"]


# ---- detection signal-to-noise ratio


def coherence(record, direction: int, reference: str, a_ref=0.0):
    """Share ``eta`` of the in-channel power that the reference explains."""
    return _reference(record, direction, reference, a_ref)[0]


def floor(record, direction: int, detector: str, canceller: str, terms: LinkTerms, chi=0.0):
    """Residual direct path and clutter behind the correlator, over the thermal noise.

    ``(1 + chi) a_d I_ch (1 - eta(p_c)) xi``; ``chi`` is the power of the stationary clutter
    relative to the direct path.
    """
    i_ch = record["directions"][direction]["i_ch"]
    left = unexplained_overlap(record, direction, detector, canceller, terms.a_ref)
    return (1.0 + chi) * terms.a_d * i_ch * left


def gamma(
    record, direction: int, detector: str, canceller: str, terms: LinkTerms, t_int_s, chi=0.0
):
    """Detection signal-to-noise ratio after the correlation over ``t_int_s`` seconds.

        Gamma = a_e T I_ch eta(p)
                / (1 + (1 + chi) a_d I_ch (1 - eta(p_c)) xi + (a_e / R_s) I_ch (1 - eta(p)) xi')

    ``p`` is the detector reference, ``p_c`` the canceller reference; ``xi'`` is taken between
    ``p`` and its own unexplained part. For the mixed receiver the canceller is ``"R3n"`` and the
    detector ``"R1u"`` or ``"R1s"``.

    The ratio holds for cells more than about five symbols of delay away from the direct path and
    from strong stationary clutter, or one to two symbols and a few Doppler cells away; closer
    in, the residual is not spread evenly.

    The third term of the denominator is a check quantity. At the delay of the echo ``p`` and its
    unexplained part are aligned, and the term is exact only if that part is Gaussian and
    independent of ``p``. For other signals it can be wrong by more than a factor of ten. It is
    negligible at the echo levels of the study, and no result relies on it.
    """
    i_ch = record["directions"][direction]["i_ch"]
    own = unexplained_overlap(record, direction, detector, detector, terms.a_ref)
    noise = 1.0 + floor(record, direction, detector, canceller, terms, chi)
    noise = noise + terms.a_e / terms.symbol_rate_hz * i_ch * own
    return terms.a_e * t_int_s * i_ch * coherence(record, direction, detector, terms.a_ref) / noise


def smallest_gamma(record, detector: str, canceller: str, terms, t_int_s, chi=0.0):
    """Smallest :func:`gamma` over the sensing directions; ``terms`` holds one entry for each."""
    values = [
        gamma(record, t, detector, canceller, term, t_int_s, chi)
        for t, term in _per_direction(record, terms)
    ]
    return np.min(np.broadcast_arrays(*values), axis=0)


def _per_direction(record, terms):
    if len(terms) != len(record["directions"]):
        raise ValueError("one set of link terms per sensing direction is needed")
    return enumerate(terms)


def detection_loss_db(
    record, direction: int, detector: str, canceller: str, terms: LinkTerms, chi=0.0
):
    """Loss against the matched bound ``a_e T I_ch``: ``-10 log10(eta / (1 + floor))``."""
    eta = coherence(record, direction, detector, terms.a_ref)
    with np.errstate(divide="ignore"):  # a reference without signal loses everything
        return -link.db(eta / (1.0 + floor(record, direction, detector, canceller, terms, chi)))


def critical_direct_level(record, direction: int, detector: str, canceller: str, a_ref=0.0):
    """Direct-path level at which the floor equals the thermal noise: ``1 / ((1 - eta) xi)``.

    The level is ``(1 + chi) a_d I_ch``, a signal-to-noise ratio per symbol with the clutter
    included. It is infinite if the canceller reference explains everything.
    """
    left = np.asarray(unexplained_overlap(record, direction, detector, canceller, a_ref))
    with np.errstate(divide="ignore"):
        return 1.0 / left


def second_order_level(record, direction: int, terms: LinkTerms, t_int_s, data: str = "R1u"):
    """Two-channel second-order level: the data and a noisy recorded direct path are both used.

    ``(a_e T / R_s) integral G dnu`` with, per frequency,

        G = [S_L + S_D rho / (1 + rho)] (1 + rho_0) / (1 + rho_0 + rho_1),  rho = rho_0 + rho_1,

    where ``S_L`` and ``S_D`` are the spectra of the parts of ``q`` that the reference ``data``
    explains and leaves, and ``rho_0 = a_ref S_D``, ``rho_1 = a_d S_D`` (densities per symbol rate)
    their ratios to the noise in the reference and in the echo antenna. It is the output
    signal-to-noise ratio for a weak echo at a resolved delay if the unexplained part is a Gaussian
    process of known spectrum, the same towards the receiver and the target. For clipped and
    constant-envelope signals, whose unexplained part is a function of the data, it is a level and
    not a bound. Clutter is not included.
    """
    ref = record["directions"][direction]["references"][data]
    s_l, s_d = np.asarray(ref["explained"]), np.asarray(ref["unexplained"])
    density = s_d / _bin_width(record)
    rho_0 = np.asarray(terms.a_ref)[..., None] * density
    rho_1 = np.asarray(terms.a_d)[..., None] * density
    rho = rho_0 + rho_1
    g = (s_l + s_d * rho / (1.0 + rho)) * (1.0 + rho_0) / (1.0 + rho)
    return terms.a_e * t_int_s * np.sum(g, axis=-1)


# ---- detection probability


def pd_swerling0(gamma, pfa):
    """Detection probability of a steady target: ``Q_1(sqrt(2 Gamma), sqrt(-2 ln P_fa))``.

    One coherent interval, unknown phase, known noise level, ``pfa`` per tested cell.
    """
    return ncx2.sf(-2.0 * np.log(pfa), 2, 2.0 * np.asarray(gamma))


def pd_swerling1(gamma, pfa):
    """Detection probability of a Swerling 1 target of mean ratio ``gamma``."""
    return np.asarray(pfa) ** (1.0 / (1.0 + np.asarray(gamma)))


_MODELS = {"swerling0": pd_swerling0, "swerling1": pd_swerling1}


def required_gamma(pd: float, pfa: float, model: str = "swerling0") -> float:
    """``Gamma`` at which the target model ``"swerling0"`` or ``"swerling1"`` reaches ``pd``."""
    if not 0.0 < pfa < pd < 1.0:
        raise ValueError("0 < pfa < pd < 1 is needed")
    probability = _MODELS[model]
    top = 1.0
    while probability(top, pfa) < pd:
        top *= 2.0
    return float(brentq(lambda g: probability(g, pfa) - pd, 0.0, top, xtol=1e-12, rtol=1e-12))


def smallest_cross_section(
    record, detector: str, canceller: str, terms, t_int_s: float, required: float, chi=0.0
) -> float:
    """Smallest cross section [m^2] whose :func:`gamma` is ``required`` in every direction.

    ``terms`` holds one :class:`LinkTerms` per sensing direction, computed for 1 m^2; ``R_r`` and
    the losses are part of them. Solves the formula of :func:`gamma` for ``a_e``. The result is
    infinite if the unexplained part of the echo itself keeps the ratio below ``required``; this
    rests on the third term of the denominator, which is a check quantity only.
    """
    out = 0.0
    for t, term in _per_direction(record, terms):
        echo = term.a_e * record["directions"][t]["i_ch"]
        own = unexplained_overlap(record, t, detector, detector, term.a_ref)
        gain = echo * t_int_s * coherence(record, t, detector, term.a_ref)
        gain = gain - required * echo / term.symbol_rate_hz * own
        noise = 1.0 + floor(record, t, detector, canceller, term, chi)
        out = max(out, float(required * noise / gain) if gain > 0.0 else np.inf)
    return out


# ---- limits of the coherent interval


def range_walk_limit(path_rate_m_s: float, bandwidth_hz: float) -> float:
    """Time [s] in which the bistatic path changes by one range cell: ``c / (B v)``.

    ``path_rate_m_s`` is the rate of change of the path satellite-target-receiver relative to the
    direct path, constant during the interval and not compensated. The cell ``c / B`` is measured
    along the path; ``B`` is the occupied bandwidth.
    """
    return link.C_LIGHT / (bandwidth_hz * path_rate_m_s)


def doppler_rate_limit(payload: Payload, slant_range_m: float, baseline_m: float) -> float:
    """Time [s] in which the residual Doppler shift drifts by one Doppler cell: ``rate^(-1/2)``.

    A satellite that passes at the distance ``R`` with the speed ``v`` has the Doppler rate
    ``v^2 / (R lambda)``. The direct path removes the common part; between two ground points whose
    distances to the satellite differ by ``b`` about ``v^2 b / (R^2 lambda)`` is left, and the
    baseline is used for ``b``. Off nadir the rate can be higher: over a flat Earth, for an
    along-track baseline seen at the angle ``theta`` from nadir, it is ``3 cos^2(theta)
    sin(theta)`` times this value, at most ``2 / sqrt(3) = 1.155`` (at 35 degrees), which makes
    the time up to 7 % shorter. ``v`` is the speed on a circular orbit; the rotation of the Earth
    and any motion of the target are ignored, and the residual rate is not compensated.
    """
    v2 = MU_EARTH / (link.R_EARTH + payload.altitude_m)
    rate = v2 * baseline_m / (slant_range_m**2 * payload.wavelength)
    return float(rate**-0.5)
