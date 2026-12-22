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

from . import pa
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


@dataclass(frozen=True)
class WaveformEvaluation:
    """Metrics of a pulse-shaped block; powers in units of the saturation power."""

    sindr: np.ndarray  # (K,) after the matched filter, by regression on the user symbols
    illum_total: np.ndarray  # (T,) radiated towards the sensing directions, all frequencies
    illum_matched: np.ndarray  # (T,) part of it that passes the matched filter
    p_in: np.ndarray  # (N,) mean amplifier input power
    p_out: np.ndarray  # (N,) mean amplifier output power
    input_papr_db: float  # peak-to-average power ratio of the amplifier inputs (largest element)

    @property
    def sensing_gain(self) -> float:
        return float(np.min(self.illum_total))

    @property
    def sensing_gain_matched(self) -> float:
        return float(np.min(self.illum_matched))

    @property
    def dc_load(self) -> float:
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
        input_papr_db=float(10 * np.log10(np.max(p_inst.max(axis=1) / p_in))),
    )
