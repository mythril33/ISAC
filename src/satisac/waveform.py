"""Oversampled, pulse-shaped check of the symbol-rate model.

The designs work with one sample per symbol. A real transmitter shapes the symbols with a
root-raised-cosine pulse before the amplifier, so that the amplifier input is the shaped
waveform: a constant-envelope symbol sequence is no longer constant envelope, and part of the
distortion of any waveform falls outside the signal band and is removed by the receive filter.
This module simulates that chain for a block of amplifier-input symbols, with circular
filtering (the block is treated as periodic, so there are no edge effects).

Scaling: the pulse has unit energy; the transmit filter is scaled so that the mean power of the
waveform equals the mean power of the symbols, and the receive filter so that an ideal chain
returns the symbols and white noise of unit power per symbol stays unit power.
"""

from dataclasses import dataclass

import numpy as np

from . import detect, pa, symbols
from .scenario import Scenario


def rrc_taps(sps: int, span: int, rolloff: float) -> np.ndarray:
    """Root-raised-cosine pulse, ``span`` symbols long on each side, unit energy."""
    if not 0.0 < rolloff <= 1.0:
        raise ValueError("rolloff must be in (0, 1]")
    t = np.arange(-span * sps, span * sps + 1) / sps
    taps = np.empty_like(t)
    for i, ti in enumerate(t):
        if abs(ti) < 1e-12:
            taps[i] = 1.0 - rolloff + 4.0 * rolloff / np.pi
        elif abs(abs(ti) - 1.0 / (4.0 * rolloff)) < 1e-9:
            taps[i] = (rolloff / np.sqrt(2.0)) * (
                (1.0 + 2.0 / np.pi) * np.sin(np.pi / (4.0 * rolloff))
                + (1.0 - 2.0 / np.pi) * np.cos(np.pi / (4.0 * rolloff))
            )
        else:
            num = np.sin(np.pi * ti * (1.0 - rolloff)) + 4.0 * rolloff * ti * np.cos(
                np.pi * ti * (1.0 + rolloff)
            )
            taps[i] = num / (np.pi * ti * (1.0 - (4.0 * rolloff * ti) ** 2))
    return taps / np.sqrt(np.sum(taps**2))


def _circular_filter(x: np.ndarray, taps: np.ndarray) -> np.ndarray:
    """Circular convolution of the rows of ``x`` with ``taps`` (centred, zero phase)."""
    n = x.shape[-1]
    if len(taps) > n:
        raise ValueError("block shorter than the pulse")
    kernel = np.zeros(n)
    half = len(taps) // 2
    kernel[: half + 1] = taps[half:]
    kernel[-half:] = taps[:half]
    return np.fft.ifft(np.fft.fft(x, axis=-1) * np.fft.fft(kernel), axis=-1)


def shape(block: np.ndarray, sps: int, taps: np.ndarray) -> np.ndarray:
    """Symbols (..., L) to waveform (..., L * sps) with the same mean power."""
    up = np.zeros((*block.shape[:-1], block.shape[-1] * sps), dtype=complex)
    up[..., ::sps] = block
    return np.sqrt(sps) * _circular_filter(up, taps)


def matched_samples(wave: np.ndarray, sps: int, taps: np.ndarray) -> np.ndarray:
    """Matched filter and symbol-rate sampling; inverse of :func:`shape` for an ideal chain."""
    return _circular_filter(wave, taps[::-1])[..., ::sps] / np.sqrt(sps)


def _power_spectrum(wave: np.ndarray, sps: int):
    """Frequencies (in symbol rates) and periodogram of ``wave``, summed over its rows."""
    spectrum = np.sum(np.abs(np.fft.fft(wave, axis=-1)) ** 2, axis=tuple(range(wave.ndim - 1)))
    return np.fft.fftfreq(wave.shape[-1], d=1.0 / sps), spectrum


def aclr_db(wave: np.ndarray, sps: int, rolloff: float, occupancy: float = 1.0) -> float:
    """Adjacent-channel leakage ratio of the summed power of the rows of ``wave`` (dB).

    The assigned channel is measured over the occupied band of the shaped signal,
    ``(1 + rolloff)`` symbol rates wide. The adjacent channels are measured with filters of the
    same width, centred one channel bandwidth away; the channel bandwidth is the occupied band
    divided by ``occupancy``. With ``occupancy = 1`` (the default) the adjacent channels touch
    the occupied band, which reads slightly lower than the filters of TS 38.108, whose width is
    the transmission bandwidth configuration and which leave a gap. Powers are measured with
    rectangular filters and summed over the rows (total radiated power of an array); the worse
    side is returned. Needs ``sps >= (1 + rolloff) (1 + 2 / occupancy)``.
    """
    if not 0.0 < occupancy <= 1.0:
        raise ValueError("occupancy must lie in (0, 1]")
    width = 1.0 + rolloff
    spacing = width / occupancy
    if sps < 2.0 * spacing + width:
        raise ValueError("sps too small to hold the adjacent channels")
    f, spectrum = _power_spectrum(wave, sps)
    inside = spectrum[np.abs(f) <= width / 2].sum()
    upper = spectrum[(f > spacing - width / 2) & (f <= spacing + width / 2)].sum()
    lower = spectrum[(f < -spacing + width / 2) & (f >= -spacing - width / 2)].sum()
    return float(10.0 * np.log10(inside / max(upper, lower, 1e-300)))


def mask_margin_db(
    wave: np.ndarray,
    sps: int,
    rolloff: float,
    delta_db: float,
    occupancy: float = 1.0,
    resolution: float = 0.02,
) -> tuple[float, float]:
    """Smallest margin (dB) to the out-of-band emission mask, and the offset where it occurs.

    Mask of TS 38.108 Table 6.6.4.2-1 (from ITU-R SM.1541, Annex 5), without its spurious-emission
    floor: at an offset ``F`` from the channel edge, ``0 <= F < 2 B``, the power density must lie
    ``delta_db + 40 log10(2 F / B + 1)`` dB or more below the mean density of the rated power
    over the channel bandwidth ``B``; ``delta_db`` is 3 for the LEO class and 0 for GEO. Here
    ``B`` is the occupied band ``(1 + rolloff)`` divided by ``occupancy``, and the rated power is
    taken as the total mean power of ``wave``, summed over its rows (an assumption: a transmitter
    used below its rating has more room).

    The standard measures in 4 kHz. Here the density is the periodogram averaged over windows
    ``resolution`` channel bandwidths wide, and the limit is taken at the centre of a window. A
    finite block scatters these averages, and the smallest of many margins then reads low (by a
    few tenths of a decibel for one stream of 65 536 symbols at the default resolution, by more
    for short blocks). A negative margin is a violation. The offset is returned in channel
    bandwidths from the channel edge, negative on the lower side. Needs ``sps >= 5 B``.
    """
    if not 0.0 < occupancy <= 1.0:
        raise ValueError("occupancy must lie in (0, 1]")
    bw = (1.0 + rolloff) / occupancy
    if sps < 5.0 * bw:
        raise ValueError("sps too small to hold the out-of-band domain of the mask")
    f, spectrum = _power_spectrum(wave, sps)
    order = np.argsort(f)
    f, spectrum = f[order], spectrum[order]
    total = np.concatenate([[0.0], np.cumsum(spectrum)])
    df = sps / spectrum.size
    reference = total[-1] / (bw / df)  # rated power spread evenly over the channel, per bin
    n_windows = int(round(2.0 / resolution))
    edges = bw * (0.5 + resolution * np.arange(n_windows + 1))
    centres = resolution * (np.arange(n_windows) + 0.5)
    limit_db = -(delta_db + 40.0 * np.log10(2.0 * centres + 1.0))
    best = (np.inf, 0.0)
    for sign in (1.0, -1.0):
        # a bin exactly on the channel edge belongs to the channel, on either side
        if sign > 0:
            at = np.searchsorted(f, edges, side="right")
            lo, hi = at[:-1], at[1:]
        else:
            at = np.searchsorted(f, -edges, side="left")
            lo, hi = at[1:], at[:-1]
        if np.any(hi <= lo):
            raise ValueError("block too short for this resolution")
        mean = (total[hi] - total[lo]) / (hi - lo)
        margin = limit_db - 10.0 * np.log10(np.maximum(mean, 1e-300) / reference)
        i = int(np.argmin(margin))
        if margin[i] < best[0]:
            best = (float(margin[i]), float(sign * centres[i]))
    return best


MASK_DELTA_LEO_DB = 3.0  # TS 38.108 Table 6.6.4.2-1, NOTE 4
MASK_DELTA_GEO_DB = 0.0
EVM_QPSK, EVM_16QAM, EVM_64QAM = 0.175, 0.125, 0.08  # TS 38.108 Table 6.5.2.2-1


@dataclass(frozen=True)
class EmissionLimit:
    """Transmitter requirements a waveform is checked against; a rule set to None is not applied.

    ``aclr_min_db``: smallest adjacent-channel leakage ratio (:func:`aclr_db`).
    ``mask_delta_db``: class parameter of the out-of-band emission mask (:func:`mask_margin_db`).
    ``evm_max``: largest error-vector magnitude, as a ratio (0.175 for 17.5 %).
    ``occupancy`` and ``resolution`` are passed to the two spectral measurements.
    """

    aclr_min_db: float | None = None
    mask_delta_db: float | None = None
    evm_max: float | None = None
    occupancy: float = 1.0
    resolution: float = 0.02

    def __post_init__(self):
        if not 0.0 < self.occupancy <= 1.0:
            raise ValueError("occupancy must lie in (0, 1]")
        if self.resolution <= 0.0:
            raise ValueError("resolution must be positive")
        if self.evm_max is not None and self.evm_max <= 0.0:
            raise ValueError("evm_max must be positive")

    @property
    def rules(self) -> tuple[str, ...]:
        """Names of the rules that are applied."""
        named = (("aclr", self.aclr_min_db), ("mask", self.mask_delta_db), ("evm", self.evm_max))
        return tuple(name for name, value in named if value is not None)

    @property
    def label(self) -> str:
        parts = []
        if self.aclr_min_db is not None:
            parts.append(f"ACLR >= {self.aclr_min_db:.0f} dB")
        if self.mask_delta_db is not None:
            parts.append(f"mask ({self.mask_delta_db:.0f} dB)")
        if self.evm_max is not None:
            parts.append(f"EVM <= {100 * self.evm_max:.1f} %")
        return ", ".join(parts) if parts else "no emission rule"


def as_limit(limit) -> EmissionLimit | None:
    """None, a leakage ratio in dB or an :class:`EmissionLimit`, as an EmissionLimit or None."""
    if limit is None:
        return None
    if isinstance(limit, EmissionLimit):
        return limit if limit.rules else None
    return EmissionLimit(aclr_min_db=float(limit))


def spectral_margins(wave: np.ndarray, sps: int, rolloff: float, limit: EmissionLimit) -> dict:
    """Margins (dB) of ``wave`` to the leakage-ratio and mask rules of ``limit`` that apply."""
    out = {}
    if limit.aclr_min_db is not None:
        out["aclr"] = aclr_db(wave, sps, rolloff, limit.occupancy) - limit.aclr_min_db
    if limit.mask_delta_db is not None:
        out["mask"] = mask_margin_db(
            wave, sps, rolloff, limit.mask_delta_db, limit.occupancy, limit.resolution
        )[0]
    return out


def evm_margin_db(evm, limit: EmissionLimit) -> float:
    """Margin of the largest of ``evm`` to the limit, in dB of error power (20 log10)."""
    return float(20.0 * np.log10(limit.evm_max / max(float(np.max(evm)), 1e-300)))


@dataclass(frozen=True)
class WaveformEvaluation:
    """Metrics of a pulse-shaped block; powers in units of the saturation power."""

    sindr: np.ndarray  # (K,) after the matched filter, by regression on the user symbols
    illum_total: np.ndarray  # (T,) radiated towards the sensing directions, all frequencies
    illum_matched: np.ndarray  # (T,) matched-filter output power at the symbol instants
    p_in: np.ndarray  # (N,) mean amplifier input power
    p_out: np.ndarray  # (N,) mean amplifier output power
    envelope: np.ndarray  # (N,) mean amplifier output amplitude
    aclr_db: float  # adjacent-channel leakage ratio of the total radiated power
    evm: np.ndarray  # (K,) error-vector magnitude at the users (ratio); see evaluate_waveform
    input_papr_db: float  # peak-to-average power ratio of the amplifier inputs (largest element)
    mask_margin_db: float | None = None  # to the emission mask, if one was asked for
    sensing: dict | None = None  # satisac.detect.sensing_record, if it was asked for

    @property
    def sensing_gain(self) -> float:
        return float(np.min(self.illum_total))

    @property
    def sensing_gain_matched(self) -> float:
        return float(np.min(self.illum_matched))

    def margins(self, limit: EmissionLimit) -> dict:
        """Margins (dB) to the rules of ``limit``; the mask needs an evaluation made with it."""
        out = {}
        if limit.aclr_min_db is not None:
            out["aclr"] = self.aclr_db - limit.aclr_min_db
        if limit.mask_delta_db is not None:
            if self.mask_margin_db is None:
                raise ValueError("this evaluation was made without the emission mask")
            out["mask"] = self.mask_margin_db
        if limit.evm_max is not None:
            out["evm"] = evm_margin_db(self.evm, limit)
        return out

    def complies(self, limit: EmissionLimit | None) -> bool:
        return limit is None or all(m >= 0.0 for m in self.margins(limit).values())

    @property
    def dc_load(self) -> float:
        """DC power relative to all elements at saturation, class-B envelope law."""
        return float(np.mean(self.envelope))

    @property
    def dc_load_rms(self) -> float:
        """The same under the mean-power law ``sqrt(P_sat P_out)`` (part of the literature)."""
        return float(np.mean(np.sqrt(self.p_out)))


def evaluate_block(
    scn: Scenario,
    x_block: np.ndarray,
    symbols: np.ndarray,
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    emission: EmissionLimit | None = None,
    streams: np.ndarray | None = None,
    sensing: bool = False,
) -> WaveformEvaluation:
    """Shape the amplifier-input block (N, L), amplify, and measure at users and targets.

    ``symbols`` (K, L) are the user symbols the block carries. Setting ``sps = 1`` is not
    supported; use the symbol-rate evaluators for that. ``emission``, ``streams`` and ``sensing``
    as in :func:`evaluate_waveform`.
    """
    if sps < 2:
        raise ValueError("sps must be at least 2")
    taps = rrc_taps(sps, span, rolloff)
    x_t = shape(np.asarray(x_block, dtype=complex), sps, taps)
    return evaluate_waveform(scn, x_t, symbols, sps, span, rolloff, emission, streams, sensing)


def evaluate_waveform(
    scn: Scenario,
    x_t: np.ndarray,
    symbols: np.ndarray,
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    emission: EmissionLimit | None = None,
    streams: np.ndarray | None = None,
    sensing: bool = False,
) -> WaveformEvaluation:
    """Amplify the oversampled amplifier-input waveform (N, L sps) and measure as in
    :func:`evaluate_block`. Use this when the waveform was processed after pulse shaping.

    *Error-vector magnitude.* ``streams`` (S, L) are all symbol streams the waveform was built
    from (users and sensing); without it the user symbols are taken. The matched-filter samples
    of a user are fitted by a linear combination of the streams; what the fit leaves is what the
    transmitter adds that is no linear function of its symbols (amplifier distortion, clipping
    noise). The error-vector magnitude is the root of that power over the power of the user's
    own symbols, without receiver noise. Interference a linear precoder leaves between its
    streams is therefore not counted when ``streams`` is given, and it is counted otherwise
    (as for a constant-envelope waveform, which has no streams). For one stream this is
    :func:`stream_evm`.

    With ``emission`` the leakage ratio is measured with its occupancy and the margin to its
    mask is measured too.

    With ``sensing`` the result also holds the record of :func:`satisac.detect.sensing_record`:
    how much of the waveform towards each sensing direction a receiver explains that knows the
    user symbols, all ``streams``, the amplifier inputs or an amplifier model. Without
    ``streams`` the user symbols are taken as the only ones.
    """
    y_t = pa.amplify(scn.amp, x_t)
    return evaluate_outputs(scn, x_t, y_t, symbols, sps, span, rolloff, emission, streams, sensing)


def evaluate_outputs(
    scn: Scenario,
    x_t: np.ndarray,
    y_t: np.ndarray,
    symbols: np.ndarray,
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    emission: EmissionLimit | None = None,
    streams: np.ndarray | None = None,
    sensing: bool = False,
) -> WaveformEvaluation:
    """The measurements of :func:`evaluate_waveform` for given amplifier outputs ``y_t`` (N, T).

    The outputs may come from the amplifier model or from a measurement; ``x_t`` are the
    amplifier inputs they belong to, both in model units.
    """
    occupancy = 1.0 if emission is None else emission.occupancy
    taps = rrc_taps(sps, span, rolloff)
    r = matched_samples(scn.hh @ y_t, sps, taps)
    energy = np.sum(np.abs(symbols) ** 2, axis=1)
    gain = np.sum(r * symbols.conj(), axis=1) / energy
    resid = r - gain[:, None] * symbols
    signal = np.abs(gain) ** 2 * np.mean(np.abs(symbols) ** 2, axis=1)
    sindr = signal / (np.mean(np.abs(resid) ** 2, axis=1) + 1.0)
    if streams is None:
        unexplained = resid
    else:
        fit = np.linalg.lstsq(streams.T, r.T, rcond=None)[0]  # (S, K): r_k ~ sum_s fit[s, k] s_s
        unexplained = r - fit.T @ streams
    evm = np.sqrt(np.mean(np.abs(unexplained) ** 2, axis=1) / signal)
    mask = None
    if emission is not None and emission.mask_delta_db is not None:
        mask = mask_margin_db(
            y_t, sps, rolloff, emission.mask_delta_db, occupancy, emission.resolution
        )[0]
    f_t = scn.a_target.conj() @ y_t
    record = None
    if sensing:
        waves = None if streams is None else shape(streams, sps, taps)
        users = shape(symbols, sps, taps)
        record = detect.sensing_record(scn, x_t, f_t, users, waves, sps, rolloff)
    p_inst = np.abs(x_t) ** 2
    p_in = p_inst.mean(axis=1)
    return WaveformEvaluation(
        sindr=sindr,
        illum_total=np.mean(np.abs(f_t) ** 2, axis=1),
        illum_matched=np.mean(np.abs(matched_samples(f_t, sps, taps)) ** 2, axis=1),
        p_in=p_in,
        p_out=np.mean(np.abs(y_t) ** 2, axis=1),
        envelope=np.mean(np.abs(y_t), axis=1),
        aclr_db=aclr_db(y_t, sps, rolloff, occupancy),
        evm=evm,
        input_papr_db=float(10 * np.log10(np.max(p_inst.max(axis=1) / p_in))),
        mask_margin_db=mask,
        sensing=record,
    )


def clip_and_filter(
    x_t: np.ndarray, sps: int, rolloff: float, clip_db: float, iterations: int = 8
) -> np.ndarray:
    """Iterative clipping and filtering of each row of an oversampled waveform.

    Crest-factor reduction as used ahead of a power amplifier: the envelope of each row is
    limited to ``clip_db`` above that row's original root-mean-square amplitude, then the
    clipping products outside the occupied band (``(1 + rolloff)`` symbol rates) are removed
    with an ideal filter, which lets some peaks grow back; the two steps are repeated. The
    result stays inside the channel, carries in-band clipping noise and has a lower peak.
    """
    x = np.asarray(x_t, dtype=complex)
    rms = np.sqrt(np.mean(np.abs(x) ** 2, axis=-1, keepdims=True))
    level = rms * 10.0 ** (clip_db / 20.0)
    f = np.fft.fftfreq(x.shape[-1], d=1.0 / sps)
    keep = np.abs(f) <= (1.0 + rolloff) / 2
    for _ in range(iterations):
        mag = np.abs(x)
        x = np.where(mag > level, x * level / np.maximum(mag, 1e-300), x)
        x = np.fft.ifft(np.fft.fft(x, axis=-1) * keep, axis=-1)
    return x


MASK_TEST_SYMBOLS = 65536  # test-stream length when a mask is among the rules


def _test_symbols(kind: str, n_symbols: int, seed: int) -> np.ndarray:
    """Symbols of the single-element test stream: Gaussian, or unit modulus with uniform phases."""
    rng = np.random.default_rng(seed)
    if kind == "ce":
        return np.exp(2j * np.pi * rng.random(n_symbols))
    return symbols.draw(kind, n_symbols, rng)


def _test_stream(
    kind: str, sps: int, span: int, rolloff: float, n_symbols: int, seed: int
) -> np.ndarray:
    """Pulse-shaped single-element stream (1, n_symbols sps): Gaussian or unit-modulus symbols."""
    s = _test_symbols(kind, n_symbols, seed)
    return shape(s[None, :], sps, rrc_taps(sps, span, rolloff))


def stream_evm(wave: np.ndarray, sym: np.ndarray, sps: int, taps: np.ndarray) -> float:
    """Error-vector magnitude (ratio) of the single stream ``wave`` (1, L sps) carrying ``sym``.

    Matched filter, symbol-rate sampling, one complex gain fitted by least squares; the error is
    what remains. An ideal chain leaves the intersymbol interference of the truncated pulse
    (0.06 % for a span of 12 symbols at a roll-off of 0.25).
    """
    r = matched_samples(wave, sps, taps)[0]
    gain = np.vdot(sym, r) / np.vdot(sym, sym).real
    error = np.mean(np.abs(r - gain * sym) ** 2)
    return float(np.sqrt(error / (np.abs(gain) ** 2 * np.mean(np.abs(sym) ** 2))))


def _stream_length(limit: EmissionLimit, n_symbols: int | None) -> int:
    if n_symbols is not None:
        return n_symbols
    return MASK_TEST_SYMBOLS if limit.mask_delta_db is not None else 16384


def stream_margins(
    amp,
    p_drive: float,
    limit,
    kind: str = "gaussian",
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    n_symbols: int | None = None,
    seed: int = 0,
) -> dict:
    """Margins (dB) of the test stream at the mean drive ``p_drive`` to every rule of ``limit``.

    Also holds ``"evm"`` itself under the key ``"evm_value"`` (a ratio), whether or not it is a
    rule. The stream is that of :func:`compliant_drive`.
    """
    limit = as_limit(limit) or EmissionLimit()
    n = _stream_length(limit, n_symbols)
    sym = _test_symbols(kind, n, seed)
    taps = rrc_taps(sps, span, rolloff)
    y = pa.amplify(amp, np.sqrt(p_drive) * shape(sym[None, :], sps, taps))
    out = spectral_margins(y, sps, rolloff, limit)
    evm = stream_evm(y, sym, sps, taps)
    if limit.evm_max is not None:
        out["evm"] = evm_margin_db(evm, limit)
    out["evm_value"] = evm
    return out


def shaped_output_power(
    amp,
    p_drive: float,
    kind: str = "gaussian",
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    n_symbols: int = 16384,
    seed: int = 0,
) -> float:
    """Mean output power of the test signal of :func:`compliant_drive` at the drive ``p_drive``.

    With the drive that function returns, this is the output power a measurement of the signal
    at the leakage limit shows. For ``kind="ce"`` it is below the output power of an envelope
    that stays constant at that drive, because the shaped envelope fluctuates.
    """
    x = _test_stream(kind, sps, span, rolloff, n_symbols, seed)
    return float(np.mean(np.abs(pa.amplify(amp, np.sqrt(p_drive) * x)) ** 2))


def compliant_drive(
    amp,
    limit,
    kind: str = "gaussian",
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    n_symbols: int | None = None,
    seed: int = 0,
    hi_db: float = 10.0,
) -> float:
    """Largest mean drive power (linear, at most ``hi_db``) that meets every rule of ``limit``.

    ``limit`` is a leakage ratio in dB or an :class:`EmissionLimit`. One element is driven by a
    pulse-shaped stream of Gaussian symbols (``kind="gaussian"``) or of unit-modulus symbols with
    independent uniform phases (``kind="ce"``). The margins fall as the drive grows, so the limit
    is found by bisection in dB. If every element of an array meets a spectral rule, so does the
    total radiated power; the error-vector magnitude of one element stands in for that at a user
    (an assumption: precoding for several users spreads part of the distortion elsewhere). The
    drive holds for these two signals; a clipped and filtered one may be driven harder within
    the same limit. The stream has 16 384 symbols, or 65 536 if a mask is among the rules.
    """
    limit = as_limit(limit)
    if limit is None:
        return float(10.0 ** (hi_db / 10.0))
    n = _stream_length(limit, n_symbols)
    sym = _test_symbols(kind, n, seed)
    taps = rrc_taps(sps, span, rolloff)
    x = shape(sym[None, :], sps, taps)

    def margin(drive_db: float) -> float:
        y = pa.amplify(amp, 10.0 ** (drive_db / 20.0) * x)
        worst = min(spectral_margins(y, sps, rolloff, limit).values(), default=np.inf)
        if limit.evm_max is not None:
            worst = min(worst, evm_margin_db(stream_evm(y, sym, sps, taps), limit))
        return worst

    lo, hi = -30.0, hi_db
    if margin(hi) >= 0.0:
        return float(10.0 ** (hi / 10.0))
    if margin(lo) < 0.0:
        raise ValueError("the emission limit is not met even 30 dB below saturation")
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if margin(mid) >= 0.0 else (lo, mid)
    return float(10.0 ** (lo / 10.0))


def binding_rule(margins: dict, at_cap: bool, tol_db: float = 0.05) -> str:
    """Name of the rule that stops the drive: the one with (nearly) no margin, else the cap."""
    rules = {k: v for k, v in margins.items() if k != "evm_value"}
    if rules:
        name = min(rules, key=rules.get)
        if rules[name] <= tol_db:
            return name
    return "drive cap" if at_cap else "none"
