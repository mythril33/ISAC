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

from . import pa, symbols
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


def aclr_db(wave: np.ndarray, sps: int, rolloff: float) -> float:
    """Adjacent-channel leakage ratio of the summed power of the rows of ``wave`` (dB).

    The channel is the occupied band of the shaped signal, ``(1 + rolloff)`` symbol rates wide;
    the adjacent channels have the same width and touch it on either side. Powers are measured
    with rectangular filters and summed over the rows (total radiated power of an array); the
    worse side is returned. Needs ``sps >= 3 (1 + rolloff)`` so that both channels are sampled.
    """
    width = 1.0 + rolloff
    if sps < 3.0 * width:
        raise ValueError("sps too small to hold the adjacent channels")
    spectrum = np.sum(np.abs(np.fft.fft(wave, axis=-1)) ** 2, axis=tuple(range(wave.ndim - 1)))
    f = np.fft.fftfreq(wave.shape[-1], d=1.0 / sps)  # in symbol rates
    inside = spectrum[np.abs(f) <= width / 2].sum()
    upper = spectrum[(f > width / 2) & (f <= 1.5 * width)].sum()
    lower = spectrum[(f < -width / 2) & (f >= -1.5 * width)].sum()
    return float(10.0 * np.log10(inside / max(upper, lower, 1e-300)))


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
    input_papr_db: float  # peak-to-average power ratio of the amplifier inputs (largest element)

    @property
    def sensing_gain(self) -> float:
        return float(np.min(self.illum_total))

    @property
    def sensing_gain_matched(self) -> float:
        return float(np.min(self.illum_matched))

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
) -> WaveformEvaluation:
    """Shape the amplifier-input block (N, L), amplify, and measure at users and targets.

    ``symbols`` (K, L) are the user symbols the block carries. Setting ``sps = 1`` is not
    supported; use the symbol-rate evaluators for that.
    """
    if sps < 2:
        raise ValueError("sps must be at least 2")
    taps = rrc_taps(sps, span, rolloff)
    x_t = shape(np.asarray(x_block, dtype=complex), sps, taps)
    return evaluate_waveform(scn, x_t, symbols, sps, span, rolloff)


def evaluate_waveform(
    scn: Scenario,
    x_t: np.ndarray,
    symbols: np.ndarray,
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
) -> WaveformEvaluation:
    """Amplify the oversampled amplifier-input waveform (N, L sps) and measure as in
    :func:`evaluate_block`. Use this when the waveform was processed after pulse shaping."""
    taps = rrc_taps(sps, span, rolloff)
    y_t = pa.amplify(scn.amp, x_t)
    r = matched_samples(scn.hh @ y_t, sps, taps)
    energy = np.sum(np.abs(symbols) ** 2, axis=1)
    gain = np.sum(r * symbols.conj(), axis=1) / energy
    resid = r - gain[:, None] * symbols
    signal = np.abs(gain) ** 2 * np.mean(np.abs(symbols) ** 2, axis=1)
    sindr = signal / (np.mean(np.abs(resid) ** 2, axis=1) + 1.0)
    f_t = scn.a_target.conj() @ y_t
    p_inst = np.abs(x_t) ** 2
    p_in = p_inst.mean(axis=1)
    return WaveformEvaluation(
        sindr=sindr,
        illum_total=np.mean(np.abs(f_t) ** 2, axis=1),
        illum_matched=np.mean(np.abs(matched_samples(f_t, sps, taps)) ** 2, axis=1),
        p_in=p_in,
        p_out=np.mean(np.abs(y_t) ** 2, axis=1),
        envelope=np.mean(np.abs(y_t), axis=1),
        aclr_db=aclr_db(y_t, sps, rolloff),
        input_papr_db=float(10 * np.log10(np.max(p_inst.max(axis=1) / p_in))),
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


def _test_stream(
    kind: str, sps: int, span: int, rolloff: float, n_symbols: int, seed: int
) -> np.ndarray:
    """Pulse-shaped single-element stream (1, n_symbols sps): Gaussian or unit-modulus symbols."""
    rng = np.random.default_rng(seed)
    if kind == "ce":
        s = np.exp(2j * np.pi * rng.random(n_symbols))
    else:
        s = symbols.draw(kind, n_symbols, rng)
    return shape(s[None, :], sps, rrc_taps(sps, span, rolloff))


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
    aclr_min_db: float,
    kind: str = "gaussian",
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    n_symbols: int = 16384,
    seed: int = 0,
    hi_db: float = 10.0,
) -> float:
    """Largest mean drive power (linear, at most ``hi_db``) with leakage ratio >= ``aclr_min_db``.

    One element is driven by a pulse-shaped stream of Gaussian symbols (``kind="gaussian"``)
    or of unit-modulus symbols with independent uniform phases (``kind="ce"``). The leakage
    ratio falls as the drive grows, so the limit is found by bisection in dB. If every element
    of an array meets the ratio, so does the total radiated power. The drive holds for these
    two signals; a clipped and filtered one may be driven harder within the same limit.
    """
    x = _test_stream(kind, sps, span, rolloff, n_symbols, seed)

    def ratio(drive_db: float) -> float:
        return aclr_db(pa.amplify(amp, 10.0 ** (drive_db / 20.0) * x), sps, rolloff)

    lo, hi = -30.0, hi_db
    if ratio(hi) >= aclr_min_db:
        return float(10.0 ** (hi / 10.0))
    if ratio(lo) < aclr_min_db:
        raise ValueError("the leakage limit is not met even 30 dB below saturation")
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ratio(mid) >= aclr_min_db else (lo, mid)
    return float(10.0 ** (lo / 10.0))
