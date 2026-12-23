"""Bench measurement of one amplifier chain with a radio: everything that needs no hardware.

The central numbers of the study are output powers that an emission limit permits for a signal
family. They can be measured on one amplifier: a periodic test waveform is played through the
amplifier, the output is attenuated and captured, and the capture is analysed with the same
definitions as the simulation. This module holds everything that does not touch a radio:

- probe waveforms (:func:`probe_wave`) and frames with a pilot (:func:`frame`),
- a simulated chain with the usual imperfections (:class:`Chain`), for dry runs with known truth,
- alignment of a capture to its reference (:func:`align`),
- power and leakage ratio of a capture (:func:`metrics`) and its in-band quality (:func:`in_band`),
- quality checks of a capture: lost samples, sample-clock drift, a carrier offset that the
  estimator cannot resolve (:func:`align`) and receiver overload (:func:`check_overload`),
- the amplitude and phase characteristic of the amplifier from one capture (:func:`frame_curve`,
  :func:`gain_curve`, :func:`fit_characteristic`),
- the output power permitted by a leakage limit from a drive sweep (:func:`permitted`),
- the statistics of the acceptance criteria E1 to E3 of the measurement plan
  (:func:`ratio_verdict`, :func:`clipping_verdict`, :func:`model_verdict`) and the chain check
  that belongs to E2 (:func:`clipping_chain_check`),
- an array emulated by playing its element signals one after another through the one chain
  (:func:`sequential_array`, :func:`evaluate_output`).

Units. A waveform handed to the radio is in *DAC units* (full scale 1). The amplifier model works
in *model units* (small-signal gain 1, saturation amplitude 1): model input = DAC amplitude /
``x_sat``, where ``x_sat`` is the DAC amplitude at which the small-signal line reaches the
saturation output. A capture is in *capture units* (whatever the receiver delivers); dividing it
by the complex small-signal gain of the chain and by ``x_sat`` brings it to model units.

Every record is periodic: the transmitter repeats one buffer, and the analysis works on whole
periods with circular operations, as the simulation does. Transmitter and receiver must share one
reference clock (one device, or two devices locked to each other). A carrier offset is removed
only while it turns the phase by less than half a cycle per period, and a sample-clock offset is
not corrected at all: :func:`align` detects both cases and raises :class:`CaptureError`.
"""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares, minimize_scalar
from scipy.signal import lfilter

from . import pa, symbols, waveform
from .scenario import Scenario

# limits of the capture checks
MIN_CONTINUITY = 0.995  # correlation of successive periods, corrected for noise
MAX_DRIFT = 0.5  # samples, first to last period
MIN_REFERENCE_CORRELATION = 0.5  # aligned capture against its reference
NEAR_FULL_SCALE = 0.99  # a component beyond this fraction of full scale counts as clipped
MAX_PEAK_DBFS = -1.0  # highest peak of a transmit frame

# limits of the fitted law: largest residual of any bin above the pilot level
FIT_MAX_DB = 0.2
FIT_MAX_DEG = 1.0


class CaptureError(ValueError):
    """The capture is damaged or outside what the analysis can process."""


def _db(x) -> float:
    return float(10.0 * np.log10(x))


def _noise(rng: np.random.Generator, n: int) -> np.ndarray:
    return (rng.standard_normal(n) + 1j * rng.standard_normal(n)) / np.sqrt(2.0)


def _quantise(x: np.ndarray, bits: int) -> np.ndarray:
    """Mid-tread quantiser with full scale 1 on each of the two components."""
    q = 2.0 ** (bits - 1)
    re = np.clip(np.round(x.real * q), -q, q - 1)
    im = np.clip(np.round(x.imag * q), -q, q - 1)
    return (re + 1j * im) / q


def _resample(y: np.ndarray, rate: float) -> np.ndarray:
    """Samples of ``y`` at the positions ``rate * n`` (cubic interpolation on an 8-fold grid)."""
    n, up = y.size, 8
    spec = np.zeros(up * n, dtype=complex)
    half = n // 2
    full = np.fft.fft(y)
    spec[:half], spec[-half:] = full[:half], full[-half:]
    dense = np.fft.ifft(spec) * up
    pos = np.arange(n) * rate * up
    i = np.floor(pos).astype(int)
    a = pos - i
    ym, y0, y1, y2 = (dense[(i + k) % dense.size] for k in (-1, 0, 1, 2))
    return (
        y0
        + a * (y1 - ym) / 2
        + a**2 * (ym - 2.5 * y0 + 2 * y1 - y2 / 2)
        + a**3 * ((y2 - ym) / 2 + 1.5 * (y0 - y1))
    )


# ----------------------------------------------------------------------------- probe waveforms
@dataclass(frozen=True)
class ProbeWave:
    """One period of a pulse-shaped probe signal with unit mean power, and what it carries.

    ``occupancy`` is the share of the channel bandwidth that the signal occupies; it sets where
    every leakage ratio of this probe is measured (:func:`channel_powers`).
    """

    x: np.ndarray  # (L * sps,)
    symbols: np.ndarray  # (L,)
    kind: str
    sps: int
    span: int
    rolloff: float
    clip_db: float | None = None
    occupancy: float = 1.0

    @property
    def papr_db(self) -> float:
        return _db(np.max(np.abs(self.x) ** 2))


def probe_wave(
    kind: str,
    n_symbols: int,
    rng: np.random.Generator,
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    clip_db: float | None = None,
    occupancy: float = 1.0,
) -> ProbeWave:
    """A periodic single-carrier probe: ``kind`` symbols, root-raised-cosine pulse, unit mean power.

    ``kind`` is ``"ce"`` (unit modulus, independent uniform phases: the constant-envelope family
    of the study) or a kind of :func:`satisac.symbols.draw` (``"gaussian"`` is the Gaussian-like
    family). With ``clip_db`` the shaped waveform is clipped and filtered at that level relative
    to its root-mean-square amplitude (the D2c family). ``occupancy`` does not change the
    waveform, only where the leakage ratio is measured.
    """
    if not 0.0 < occupancy <= 1.0:
        raise ValueError("occupancy must lie in (0, 1]")
    if kind == "ce":
        s = np.exp(2j * np.pi * rng.random(n_symbols))
    else:
        s = symbols.draw(kind, n_symbols, rng)
    x = waveform.shape(s[None, :], sps, waveform.rrc_taps(sps, span, rolloff))
    if clip_db is not None:
        x = waveform.clip_and_filter(x, sps, rolloff, clip_db)
    x = x[0] / np.sqrt(np.mean(np.abs(x[0]) ** 2))
    return ProbeWave(x, s, kind, sps, span, rolloff, clip_db, occupancy)


# ----------------------------------------------------------------------------- simulated chain
@dataclass(frozen=True)
class Chain:
    """Radio transmitter, amplifier, attenuator and radio receiver, simulated.

    The amplifier is ``amp`` (amplitude characteristic, model units) with a phase shift of
    ``am_pm_deg * v / (1 + v)`` degrees, ``v`` being the instantaneous input power relative to
    saturation (so ``am_pm_deg`` is the shift approached deep in saturation). ``pre_taps`` and
    ``post_taps`` are filters before and after the non-linearity (memory).

    The transmitter of the radio adds a digital-to-analogue converter of ``dac_bits`` bits (full
    scale 1), a compression ``x / sqrt(1 + 2 tx_c3 |x|^2)`` (to first order the cubic
    ``x (1 - tx_c3 |x|^2)``, but it saturates instead of folding back) and white noise
    ``tx_noise_dbfs`` (relative to a full-scale tone, over the sampled band): the floor stays where
    it is when the level is changed digitally. The receiver adds the complex ``path`` gain, a
    frequency offset ``cfo`` (cycles per sample), a ``delay`` (samples, on top of a random
    whole-sample start), phase noise (stationary, ``phase_noise_deg`` root mean square, low-pass
    with corner ``phase_noise_bw`` cycles per sample), an image ``image_db`` below the signal (I/Q
    imbalance), a ``dc_offset``, white noise of standard deviation ``rx_noise`` and an
    analogue-to-digital converter of ``adc_bits`` bits with full scale 1.
    ``phase_jitter_deg`` and ``gain_jitter_db`` are drawn once per run (drift between captures).
    ``leak`` is a direct coupling from the transmitter into the receiver that bypasses the
    amplifier, as a complex fraction of the small-signal gain of the path through the amplifier
    (same delay as that path). ``sro_ppm`` is the offset of the receiver's sample clock in parts
    per million; it is there to test that the analysis refuses such a capture.
    """

    amp: object = pa.Rapp(2.0)
    am_pm_deg: float = 0.0
    x_sat: float = 0.25
    path: complex = 0.3 * np.exp(1.0j)
    delay: float = 0.0
    cfo: float = 0.0
    rx_noise: float = 0.0
    tx_noise_dbfs: float | None = None
    tx_c3: float = 0.0
    adc_bits: int | None = None
    dac_bits: int | None = None
    pre_taps: tuple = ()
    post_taps: tuple = ()
    phase_jitter_deg: float = 0.0
    gain_jitter_db: float = 0.0
    phase_noise_deg: float = 0.0
    phase_noise_bw: float = 1e-3
    image_db: float | None = None
    dc_offset: complex = 0.0
    leak: complex = 0.0
    sro_ppm: float = 0.0

    def nonlinearity(self, u: np.ndarray) -> np.ndarray:
        """Amplifier in model units: amplitude characteristic of ``amp`` and the phase shift."""
        r2 = np.abs(u) ** 2
        phase = np.deg2rad(self.am_pm_deg) * r2 / (1.0 + r2)
        return self.amp.complex_gain(r2) * u * np.exp(1j * phase)

    def run(
        self,
        x: np.ndarray,
        rng: np.random.Generator,
        periods: int = 2,
        random_start: bool = True,
        transmit: bool = True,
    ) -> np.ndarray:
        """Capture ``periods`` periods of the repeated buffer ``x`` (DAC units), in capture units.

        ``transmit=False`` returns a capture of the same length with the transmitter off (the
        noise floor of the receiver).
        """
        x = np.asarray(x, dtype=complex)
        n = x.size
        if np.max(np.abs(x)) > 1.0:
            raise ValueError("the waveform exceeds the full scale of the converter")
        total = (periods + 2) * n
        if self.dac_bits is not None:
            x = _quantise(x, self.dac_bits)
        if transmit:
            tx = np.tile(x / np.sqrt(1.0 + 2.0 * self.tx_c3 * np.abs(x) ** 2), periods + 2)
            if self.tx_noise_dbfs is not None:
                tx = tx + 10.0 ** (self.tx_noise_dbfs / 20.0) * _noise(rng, total)
            u = tx / self.x_sat
            if len(self.pre_taps):
                u = lfilter(np.asarray(self.pre_taps), [1.0], u)
            y = self.nonlinearity(u)
            if len(self.post_taps):
                y = lfilter(np.asarray(self.post_taps), [1.0], y)
            if self.leak:
                y = y + self.leak * tx / self.x_sat
            if self.delay:
                ramp = np.exp(-2j * np.pi * np.fft.fftfreq(total) * self.delay)
                y = np.fft.ifft(np.fft.fft(y) * ramp)
            if self.sro_ppm:
                y = _resample(y, 1.0 + 1e-6 * self.sro_ppm)
        else:
            y = np.zeros(total, dtype=complex)
        start = n + (int(rng.integers(0, n)) if random_start else 0)
        y = y[start : start + periods * n]
        gain = self.path * 10.0 ** (self.gain_jitter_db * rng.standard_normal() / 20.0)
        gain = gain * np.exp(1j * np.deg2rad(self.phase_jitter_deg) * rng.standard_normal())
        y = gain * y * np.exp(2j * np.pi * self.cfo * np.arange(y.size))
        if self.phase_noise_deg:
            rho = np.exp(-2.0 * np.pi * self.phase_noise_bw)
            white = np.sqrt(1.0 - rho**2) * rng.standard_normal(y.size)
            state = [rho * rng.standard_normal()]  # start in the stationary distribution
            phi, _ = lfilter([1.0], [1.0, -rho], white, zi=state)
            y = y * np.exp(1j * np.deg2rad(self.phase_noise_deg) * phi)
        if self.image_db is not None:
            y = y + 10.0 ** (-self.image_db / 20.0) * np.conj(y)
        y = y + self.dc_offset + self.rx_noise * _noise(rng, y.size)
        if self.adc_bits is not None:
            y = _quantise(y, self.adc_bits)
        return y


# ----------------------------------------------------------------------------- alignment
@dataclass(frozen=True)
class Aligned:
    """One period of a capture, brought onto the time base of its reference."""

    y: np.ndarray  # capture units; delay and frequency offset removed, gain kept
    gain: complex  # least-squares gain of ``y`` on the reference
    delay: float  # samples
    cfo: float  # cycles per sample
    periods: int  # periods averaged
    continuity: float  # smallest correlation of successive periods, corrected for noise
    drift: float  # samples by which the time base moved from the first to the last period
    correlation: float  # of ``y`` with the reference


def _period_checks(spec: np.ndarray) -> tuple[float, float, np.ndarray, float]:
    """Continuity and time shifts between successive periods, each with its noise tolerance.

    ``spec`` (k, n) are the spectra of the periods after removal of the frequency offset. The
    difference of two periods holds no signal, so its median over the frequencies measures the
    white noise as long as whatever does change between the periods fills less than half of the
    sampled band. The correlation is divided by the value that this noise alone would leave.
    """
    n = spec.shape[1]
    first, second = spec[:-1], spec[1:]
    noise = np.median(np.abs(second - first) ** 2, axis=1) / (2.0 * np.log(2.0)) * n
    power = np.sqrt(np.sum(np.abs(first) ** 2, axis=1) * np.sum(np.abs(second) ** 2, axis=1))
    cross = second * np.conj(first)
    signal = np.maximum(power - noise, 1e-300)
    rho = np.abs(np.sum(cross, axis=1)) / signal
    nsr = noise / signal
    tolerance = 4.0 * np.sqrt((nsr + nsr**2) / n)
    f = np.fft.fftfreq(n)
    cross = cross * np.exp(-1j * np.angle(np.sum(cross, axis=1)))[:, None]
    spread = np.sum(f**2 * cross.real, axis=1)
    shifts = -np.sum(f * cross.imag, axis=1) / spread / (2.0 * np.pi)
    # variance of the sum in the numerator: noise per frequency against signal and against noise
    density = noise / n
    variance = density * np.abs(spread) + density**2 * np.sum(f**2) / 2.0
    drift_tolerance = 4.0 * np.sqrt(np.sum(variance / spread**2)) / (2.0 * np.pi)
    worst = int(np.argmin(rho + tolerance))
    return float(rho[worst]), float(tolerance[worst]), shifts, float(drift_tolerance)


def _raise_if_damaged(k, n, continuity, tolerance, shifts, drift_tolerance, correlation) -> None:
    drift = float(np.sum(shifts))
    moved = abs(drift) > MAX_DRIFT + drift_tolerance
    steady = k >= 3 and np.ptp(shifts) < 0.25 * abs(np.mean(shifts))
    if moved and steady:
        ppm = 1e6 * drift / ((k - 1) * n)
        raise CaptureError(
            f"the time base drifts by {drift:+.2f} samples over the capture (about {abs(ppm):.1f} "
            "ppm): transmitter and receiver do not share a sample clock, which is not corrected"
        )
    if continuity < MIN_CONTINUITY - tolerance or moved:
        raise CaptureError(
            f"successive periods differ (correlation {continuity:.4f}, time shift {drift:+.2f} "
            "samples): samples were lost, or the sample clocks of the two radios differ"
        )
    if correlation < MIN_REFERENCE_CORRELATION:
        raise CaptureError(
            f"the aligned capture does not resemble its reference (correlation {correlation:.2f}): "
            "carrier offset beyond half a cycle per period, which the estimate cannot resolve, "
            "a wrong reference, or no signal"
        )


def check_overload(capture: np.ndarray, full_scale: float = 1.0) -> dict:
    """Peak level of a capture and share of its samples near the receiver's full scale.

    A sample counts when one of its two components exceeds ``NEAR_FULL_SCALE`` times
    ``full_scale``. Returns ``peak_dbfs`` (largest component) and ``clipped_fraction``.
    """
    c = np.asarray(capture)
    part = np.maximum(np.abs(c.real), np.abs(c.imag)) / full_scale
    return {
        "peak_dbfs": float(20.0 * np.log10(max(part.max(), 1e-300))),
        "clipped_fraction": float(np.mean(part >= NEAR_FULL_SCALE)),
    }


def _raise_if_overloaded(capture: np.ndarray, full_scale: float) -> dict:
    got = check_overload(capture, full_scale)
    if got["clipped_fraction"] > 0.0:
        raise CaptureError(
            f"receiver overload: {got['clipped_fraction']:.2%} of the samples are at full scale"
        )
    return got


def align(capture: np.ndarray, x: np.ndarray, cfo: bool = True, check: bool = True) -> Aligned:
    """Remove frequency offset and delay from a capture of the repeated reference ``x``.

    The frequency offset is read from the phase turn between successive periods (needs two
    periods; it must stay below half a cycle per period), the periods are averaged, the
    whole-sample delay is the peak of the circular cross-correlation with the reference and
    the fraction of a sample is refined on the phase slope of the cross-spectrum. A memoryless
    non-linearity does not move the peak. The gain is not removed.

    With ``check`` a :class:`CaptureError` is raised when the capture cannot be averaged or was
    not understood: successive periods differ (lost samples), the time base drifts (separate
    sample clocks), or the aligned capture does not resemble the reference (a carrier offset
    beyond the unambiguous range is read as a wrong, smaller one). The first two need at least
    two periods; with one period ``continuity`` is not a number, ``drift`` is zero, no frequency
    offset is estimated and an offset below about half a cycle per period is not seen. The
    functions that analyse frames therefore refuse a single period (:func:`unframe`).
    """
    x = np.asarray(x, dtype=complex)
    n = x.size
    c = np.asarray(capture, dtype=complex)
    k = c.size // n
    if k < 1:
        raise ValueError("the capture is shorter than one period of the reference")
    c = c[: k * n]
    f0 = 0.0
    if cfo and k >= 2:
        f0 = float(np.angle(np.vdot(c[:-n], c[n:])) / (2.0 * np.pi * n))
        c = c * np.exp(-2j * np.pi * f0 * np.arange(c.size))
    per_period = np.fft.fft(c.reshape(k, n), axis=1)
    continuity, tolerance, shifts, drift_tolerance = float("nan"), 0.0, np.zeros(0), 0.0
    if k >= 2:
        continuity, tolerance, shifts, drift_tolerance = _period_checks(per_period)
    spec = per_period.mean(axis=0)
    cross = spec * np.conj(np.fft.fft(x))
    d0 = int(np.argmax(np.abs(np.fft.ifft(cross))))
    f = np.fft.fftfreq(n)
    z = cross * np.exp(2j * np.pi * f * d0)
    fine = minimize_scalar(
        lambda d: -np.abs(np.sum(z * np.exp(2j * np.pi * f * d))),
        bounds=(-1.0, 1.0),
        method="bounded",
        options={"xatol": 1e-7},
    )
    delay = d0 + float(fine.x)
    y = np.fft.ifft(spec * np.exp(2j * np.pi * f * delay))
    gain = complex(np.vdot(x, y) / np.vdot(x, x))
    correlation = float(abs(gain) * np.linalg.norm(x) / max(np.linalg.norm(y), 1e-300))
    if check:
        _raise_if_damaged(k, n, continuity, tolerance, shifts, drift_tolerance, correlation)
    return Aligned(y, gain, delay, f0, k, continuity, float(np.sum(shifts)), correlation)


# ----------------------------------------------------------------------------- power and leakage
def channel_powers(
    psd: np.ndarray, sps: int, rolloff: float, occupancy: float = 1.0
) -> tuple[float, float, float]:
    """Power in the channel and in the lower and upper adjacent channel of a two-sided spectrum.

    Same definition as :func:`satisac.waveform.aclr_db`: the channel is measured over the occupied
    band, ``(1 + rolloff)`` symbol rates, and the adjacent channels with filters of that width,
    centred one channel bandwidth (the occupied band divided by ``occupancy``) away. With
    ``occupancy = 1`` they touch the occupied band. Rectangular filters. ``psd`` is in FFT order
    for ``sps`` samples per symbol.
    """
    if not 0.0 < occupancy <= 1.0:
        raise ValueError("occupancy must lie in (0, 1]")
    width = 1.0 + rolloff
    gap = width / occupancy - width  # between the occupied band and the adjacent filters
    if sps < 3.0 * width + 2.0 * gap:
        raise ValueError("sps too small to hold the adjacent channels")
    f = np.fft.fftfreq(psd.size, d=1.0 / sps)
    inside = psd[np.abs(f) <= width / 2].sum()
    f = np.sign(f) * np.maximum(np.abs(f) - gap, 0.0)  # the gap taken out on both sides
    lower = psd[(f < -width / 2) & (f >= -1.5 * width)].sum()
    upper = psd[(f > width / 2) & (f <= 1.5 * width)].sum()
    return float(inside), float(lower), float(upper)


def _periodogram(capture: np.ndarray, n: int) -> np.ndarray:
    c = np.asarray(capture, dtype=complex)
    k = c.size // n
    if k < 1:
        raise ValueError("the capture is shorter than one period")
    return np.mean(np.abs(np.fft.fft(c[: k * n].reshape(k, n), axis=1)) ** 2, axis=0) / n**2


def metrics(capture: np.ndarray, wave: ProbeWave, noise_capture: np.ndarray | None = None) -> dict:
    """Mean power and leakage ratio of a capture of the repeated probe; no alignment needed.

    The spectrum is averaged over the whole periods of the capture. ``noise_capture`` (receiver
    with the transmitter off, same settings) is subtracted channel by channel. A frequency offset
    is ignored, so it must be small against the channel width. Returns ``p_out`` (capture units),
    the leakage ratio of each side and the worse one, in dB, and ``floor_clamped``: the floor
    exceeded the power of an adjacent channel, so the leakage ratio is meaningless.
    """
    n = wave.x.size
    inside, lower, upper = channel_powers(
        _periodogram(capture, n), wave.sps, wave.rolloff, wave.occupancy
    )
    total = float(np.mean(np.abs(capture) ** 2))
    clamped = False
    if noise_capture is not None:
        floor = _periodogram(noise_capture, n)
        n_in, n_lo, n_up = channel_powers(floor, wave.sps, wave.rolloff, wave.occupancy)
        tiny = 1e-6 * inside
        clamped = min(lower - n_lo, upper - n_up) <= tiny
        inside, lower, upper = inside - n_in, max(lower - n_lo, tiny), max(upper - n_up, tiny)
        total = total - float(np.mean(np.abs(noise_capture) ** 2))
    return {
        "p_out": total,
        "p_channel": inside,
        "aclr_lower_db": _db(inside / lower),
        "aclr_upper_db": _db(inside / upper),
        "aclr_db": _db(inside / max(lower, upper)),
        "floor_clamped": bool(clamped),
    }


def in_band(y: np.ndarray, wave: ProbeWave) -> dict:
    """Gain and signal-to-distortion ratio after the matched filter, by regression on the symbols.

    ``y`` is one aligned period. The ratio counts everything that is not a scaled copy of the
    symbols as distortion: distortion of the amplifier, clipping noise of a clipped probe,
    receiver noise, and also linear inter-symbol interference from ripple or echoes in cables,
    attenuators and the radio, which the amplifier did not cause. No equaliser is applied, so
    the value of the radio alone (Step 1 of the plan) bounds what can be read from it.
    """
    taps = waveform.rrc_taps(wave.sps, wave.span, wave.rolloff)
    r = waveform.matched_samples(np.asarray(y, dtype=complex)[None, :], wave.sps, taps)[0]
    s = wave.symbols
    gain = np.vdot(s, r) / np.vdot(s, s)
    resid = r - gain * s
    sdr = np.abs(gain) ** 2 * np.mean(np.abs(s) ** 2) / np.mean(np.abs(resid) ** 2)
    return {"gain": complex(gain), "sdr_db": _db(sdr)}


# ----------------------------------------------------------------------------- characteristic
def gain_curve(x: np.ndarray, y: np.ndarray, n_bins: int = 48, min_count: int = 64):
    """Complex gain of the chain against the input amplitude, from one aligned period.

    The samples are sorted into ``n_bins`` amplitude bins; the gain of a bin is the least-squares
    gain of its output samples on its input samples. Returns the mean input amplitude, the
    complex gain and the number of samples of every bin with at least ``min_count`` samples.
    """
    x = np.asarray(x, dtype=complex)
    y = np.asarray(y, dtype=complex)
    r = np.abs(x)
    edges = np.linspace(0.0, r.max() * (1.0 + 1e-12), n_bins + 1)
    idx = np.digitize(r, edges) - 1
    count = np.bincount(idx, minlength=n_bins)
    energy = np.bincount(idx, weights=r**2, minlength=n_bins)
    prod = y * np.conj(x)
    num = np.bincount(idx, weights=prod.real, minlength=n_bins) + 1j * np.bincount(
        idx, weights=prod.imag, minlength=n_bins
    )
    mean_r = np.bincount(idx, weights=r, minlength=n_bins)
    keep = count >= min_count
    return mean_r[keep] / count[keep], num[keep] / energy[keep], count[keep]


def small_signal_gain(
    r: np.ndarray, gain: np.ndarray, count: np.ndarray | None = None, low: float = 0.1
) -> complex:
    """Complex gain at small amplitudes: the bins up to ``low * max(r)`` pooled.

    The bins are averaged as complex numbers with their energy as weight (``count r^2``; ``r^2``
    without counts), which is the least-squares gain over their samples. Averaging magnitudes
    instead would be biased upwards wherever the bins are noisy.
    """
    r = np.asarray(r, dtype=float)
    small = r <= low * r.max()
    if not small.any():
        raise ValueError("no bin lies in the small-signal range of the curve")
    weight = r[small] ** 2 * (1.0 if count is None else np.asarray(count, dtype=float)[small])
    return complex(np.sum(weight * np.asarray(gain)[small]) / np.sum(weight))


def compression_point(
    r: np.ndarray, gain: np.ndarray, drop_db: float = 1.0, low: float = 0.1
) -> dict | None:
    """Input and output amplitude at which the gain has dropped by ``drop_db``, from a gain curve.

    No model is fitted. The small-signal gain is the pooled gain of the bins whose amplitude is
    at most ``low`` times the largest one (20 dB below the peak of the probe). The crossing is
    looked for above that range only, where single bins are less noisy, and interpolated between
    neighbouring bins. Returns ``None`` if the curve does not reach the drop. Amplitudes are in
    the units of the curve (input: DAC units, output: capture units).
    """
    r = np.asarray(r, dtype=float)
    mag = np.abs(gain)
    g0 = abs(small_signal_gain(r, gain, low=low))
    drop = 20.0 * np.log10(g0 / mag)
    above = np.nonzero((drop >= drop_db) & (r > low * r.max()))[0]
    if above.size == 0 or above[0] == 0:
        return None
    i = int(above[0])
    t = (drop_db - drop[i - 1]) / (drop[i] - drop[i - 1])
    r_in = float(np.exp(np.log(r[i - 1]) + t * (np.log(r[i]) - np.log(r[i - 1]))))
    return {"r_in": r_in, "r_out": r_in * g0 * 10.0 ** (-drop_db / 20.0), "gain": g0}


@dataclass(frozen=True)
class Characteristic:
    """Memoryless characteristic fitted to a gain curve: Rapp amplitude law and a phase law."""

    gain: complex  # small-signal gain of the chain, capture units per DAC unit
    x_sat: float  # DAC amplitude at which the small-signal line reaches the saturation output
    p: float  # Rapp smoothness
    am_pm_deg: float  # phase shift approached deep in saturation; phase = am_pm v / (1 + v)
    max_drive_db: float  # largest input amplitude in the data, in dB relative to ``x_sat``
    rms_db: float  # root-mean-square error of the amplitude fit
    rms_deg: float  # root-mean-square error of the phase fit
    max_db: float  # largest amplitude error of any bin above the pilot level, unweighted
    max_deg: float  # largest phase error of any bin above the pilot level, unweighted

    @property
    def adequate(self) -> bool:
        """The fitted law describes the curve: no bin is off by more than the limits.

        The root-mean-square errors are weighted with the energy of the bins and hide a wrong
        law at small and medium amplitudes; they are not used here. If this is false, use the
        measured curve itself (:func:`table_chain`) and treat the fit as a description only.
        """
        return self.max_db <= FIT_MAX_DB and self.max_deg <= FIT_MAX_DEG

    @property
    def amp(self) -> pa.Rapp:
        """The amplitude law as an amplifier model in model units."""
        return pa.Rapp(self.p)

    @property
    def a_sat(self) -> float:
        """Saturation output amplitude in capture units."""
        return abs(self.gain) * self.x_sat

    def chain(self, **kwargs) -> Chain:
        """A simulated chain with this characteristic (for predictions)."""
        return Chain(
            amp=self.amp, am_pm_deg=self.am_pm_deg, x_sat=self.x_sat, path=self.gain, **kwargs
        )


def fit_characteristic(r: np.ndarray, gain: np.ndarray, count: np.ndarray) -> Characteristic:
    """Fit ``|G(r)| = g0 / (1 + (r / x_sat)^(2p))^(1 / (2p))`` and the phase law to a gain curve.

    Weighted least squares on the logarithm of the amplitude gain (weight: input energy of the
    bin, which is what the variance of a bin's gain scales with), then a linear fit of the
    phase. The fit is only meaningful if the data reach compression: check ``max_drive_db``. It
    is a law, not the data: check ``adequate``. The largest errors ``max_db`` and ``max_deg`` are
    taken over the bins from 20 dB below the fitted saturation drive (the pilot level) upwards.
    """
    r = np.asarray(r, dtype=float)
    mag = np.abs(gain)
    w = r * np.sqrt(count)
    w = w / w.max()
    low = r <= np.quantile(r, 0.3)
    g0 = float(np.sum(w[low] * mag[low]) / np.sum(w[low]))
    below = np.nonzero(mag < g0 * 10.0 ** (-3.0 / 20.0))[0]
    xs0 = float(r[below[0]]) if below.size else float(r.max())

    def model(theta):
        lg, lx, lp = theta
        p = np.exp(lp)
        return lg - np.logaddexp(0.0, 2.0 * p * (np.log(r) - lx)) / (2.0 * p)

    fit = least_squares(
        lambda t: w * (model(t) - np.log(mag)),
        x0=[np.log(g0), np.log(xs0), np.log(2.0)],
        bounds=([-np.inf, -np.inf, np.log(0.2)], [np.inf, np.inf, np.log(50.0)]),
    )
    g0, x_sat, p = (float(np.exp(v)) for v in fit.x)
    v = (r / x_sat) ** 2
    basis = np.column_stack([np.ones_like(v), v / (1.0 + v)])
    ref = np.sum(w[low] * gain[low]) / np.sum(w[low])
    angle = np.unwrap(np.angle(gain * np.conj(ref)))
    coef, *_ = np.linalg.lstsq(basis * w[:, None], angle * w, rcond=None)
    err_db = 20.0 / np.log(10.0) * (model(fit.x) - np.log(mag))
    err_deg = np.rad2deg(basis @ coef - angle)
    weight = w**2 / np.sum(w**2)
    seen = r >= 0.1 * x_sat
    return Characteristic(
        gain=complex(g0 * np.exp(1j * (np.angle(ref) + coef[0]))),
        x_sat=x_sat,
        p=p,
        am_pm_deg=float(np.rad2deg(coef[1])),
        max_drive_db=float(20.0 * np.log10(r.max() / x_sat)),
        rms_db=float(np.sqrt(np.sum(weight * err_db**2))),
        rms_deg=float(np.sqrt(np.sum(weight * err_deg**2))),
        max_db=float(np.max(np.abs(err_db[seen]), initial=0.0)),
        max_deg=float(np.max(np.abs(err_deg[seen]), initial=0.0)),
    )


@dataclass(frozen=True, eq=False)
class Tabulated:
    """A measured gain curve used as an amplifier model, without a fitted law.

    ``r`` are increasing input amplitudes and ``gain`` the complex gains measured there
    (:func:`gain_curve`). Magnitude and phase are interpolated linearly in ``r``. Below the
    first point the gain is held constant (small-signal gain); above the last point the output
    amplitude and the phase are held constant (saturation). The second is an assumption, so a
    prediction should keep the peaks of its waveform at or below ``r_max``.
    """

    r: np.ndarray
    gain: np.ndarray

    def complex_gain(self, r2, xp=np):
        amp = np.sqrt(np.asarray(r2, dtype=float))
        mag = np.interp(amp, self.r, np.abs(self.gain))
        mag = mag * np.minimum(1.0, self.r[-1] / np.maximum(amp, self.r[0]))
        phase = np.interp(amp, self.r, np.unwrap(np.angle(self.gain)))
        return mag * np.exp(1j * phase)

    @property
    def r_max(self) -> float:
        return float(self.r[-1])


def table_chain(
    r: np.ndarray, gain: np.ndarray, count: np.ndarray | None = None, low: float = 0.1
) -> Chain:
    """A simulated chain that is the measured gain curve itself.

    Its input is in DAC units and its output in capture units (``x_sat = 1``, unit path), so
    :func:`predict` returns the drive in dB relative to full scale and the output power in
    capture units. The bins up to ``low * max(r)`` are replaced by their pooled gain
    (:func:`small_signal_gain`): the amplifier is taken to be linear there, as it is for the
    pilot, and single bins at small amplitudes are the noisiest of the curve. Keep the mean
    drive of a prediction a few dB below ``r_max``: beyond it the output is held.
    """
    order = np.argsort(r)
    r = np.asarray(r, dtype=float)[order]
    gain = np.asarray(gain, dtype=complex)[order]
    g0 = small_signal_gain(r, gain, None if count is None else np.asarray(count)[order], low)
    keep = r > low * r[-1]
    table = Tabulated(np.concatenate([[low * r[-1]], r[keep]]), np.concatenate([[g0], gain[keep]]))
    return Chain(amp=table, x_sat=1.0, path=1.0 + 0.0j)


# ----------------------------------------------------------------------------- frames
@dataclass(frozen=True)
class Frame:
    """A transmit buffer: a low-level pilot, then the payload with a cyclic guard on both sides."""

    buffer: np.ndarray
    pilot: slice
    payload: slice


def frame(payload: np.ndarray, pilot: np.ndarray, guard: int) -> Frame:
    """Put ``pilot`` and ``payload`` (both DAC units) into one buffer.

    The payload is preceded by its last ``guard`` samples and followed by its first ``guard``
    samples, so that a chain with a memory shorter than the guard delivers the payload as if it
    had been repeated on its own.
    """
    payload = np.asarray(payload, dtype=complex)
    pilot = np.asarray(pilot, dtype=complex)
    if not 0 < guard <= payload.size:
        raise ValueError("the guard must be positive and not longer than the payload")
    buffer = np.concatenate([pilot, payload[-guard:], payload, payload[:guard]])
    start = pilot.size + guard
    return Frame(buffer, slice(0, pilot.size), slice(start, start + payload.size))


def unframe(
    capture: np.ndarray, fr: Frame, trim: int = 32, check: bool = True
) -> tuple[np.ndarray, complex]:
    """Payload of a captured frame, freed from the delay and the gain that the pilot shows.

    The pilot is weak enough to see the small-signal gain, so the result is the amplifier output
    in DAC units as a chain of unit small-signal gain would deliver it: compression and phase
    shift of the payload are kept, path gain, delay and phase drift are removed. The delay found
    on the whole buffer is refined on the pilot alone, because the delay estimate of a distorted
    waveform is biased when the amplifier turns the phase (by 0.006 samples for 20 degrees);
    ``trim`` samples at each end of the pilot are left out of that fit. ``check`` as in
    :func:`align`; in addition a capture of fewer than two periods is refused, because neither a
    frequency offset nor lost samples can be seen in it.
    """
    if check and np.size(capture) < 2 * fr.buffer.size:
        raise CaptureError(
            "the capture holds fewer than two periods of the frame: frequency offset and lost "
            "samples cannot be checked"
        )
    aligned = align(capture, fr.buffer, check=check)
    n = fr.buffer.size
    f = np.fft.fftfreq(n)
    ref_spec = np.fft.fft(fr.buffer)
    inner = slice(fr.pilot.start + trim, fr.pilot.stop - trim)
    seen = aligned.y[inner]

    def mismatch(d: float) -> float:
        ref = np.fft.ifft(ref_spec * np.exp(-2j * np.pi * f * d))[inner]
        return -(np.abs(np.vdot(ref, seen)) ** 2) / np.vdot(ref, ref).real

    fine = minimize_scalar(mismatch, bounds=(-0.5, 0.5), method="bounded", options={"xatol": 1e-7})
    y = np.fft.ifft(np.fft.fft(aligned.y) * np.exp(2j * np.pi * f * fine.x))
    ref = fr.buffer[inner]
    gain = complex(np.vdot(ref, y[inner]) / np.vdot(ref, ref))
    return y[fr.payload] / gain, gain


def frame_curve(
    capture: np.ndarray,
    fr: Frame,
    n_bins: int = 96,
    min_count: int = 64,
    full_scale: float | None = None,
    check: bool = True,
):
    """:func:`gain_curve` of the payload of a captured frame, in units of the pilot gain.

    The gain 1 is the gain that the pilot sees. A drive sweep with the same pilot
    (:func:`measure_frame`) refers its output powers to the same gain, so predictions from this
    curve and measured powers are compared without a second small-signal reference.

    A damaged capture raises :class:`CaptureError` (see :func:`unframe`; ``check=False`` skips
    this). Give ``full_scale``, the largest component the receiver can deliver in capture units,
    with every real capture: an overloaded receiver looks like a compressing amplifier, and the
    fit of a law does not reveal it. A capture with samples at full scale is then refused.
    Without ``full_scale`` overload is not checked.
    """
    if full_scale is not None:
        _raise_if_overloaded(capture, full_scale)
    y, _ = unframe(capture, fr, check=check)
    return gain_curve(fr.buffer[fr.payload], y, n_bins, min_count)


# ----------------------------------------------------------------------------- prediction
def _lowest_crossing(ok: np.ndarray) -> tuple[int | None, int]:
    """Index of the last compliant level before the lowest loss of compliance, and the number of
    changes between compliant and non-compliant over all levels. The index is ``None`` if
    compliance is never lost."""
    ok = np.asarray(ok, dtype=bool)
    lost = np.nonzero(ok[:-1] & ~ok[1:])[0]
    return (int(lost[0]) if lost.size else None), int(np.count_nonzero(ok[:-1] != ok[1:]))


def predict(
    chain: Chain,
    wave: ProbeWave,
    limit_db: float,
    lo_db: float = -40.0,
    hi_db: float = 12.0,
    step_db: float = 1.0,
) -> dict | None:
    """Permitted drive and output power of a probe for the memoryless part of ``chain``.

    The leakage ratio of the noise-free non-linearity alone (no filters, no radio) is computed
    on a grid of mean drives (dB relative to saturation, ``step_db`` apart); the lowest crossing
    of the limit is bracketed on the grid and refined by bisection. This is the definition of
    :func:`permitted`. Returns the drive, the mean output power (dB relative to the saturation
    output power), the in-band quality at that drive, ``censored`` (the limit is still met at
    ``hi_db``) and ``n_crossings`` (more than one: the leakage curve is not monotone and the
    value depends on the definition; crossings closer together than the grid are not seen).
    ``None`` if the limit is met nowhere on the grid. With the chain of a fitted
    :class:`Characteristic` or of a measured curve (:func:`table_chain`) this is the prediction
    that a measured sweep is compared with.
    """

    def output(drive_db: float) -> np.ndarray:
        return chain.nonlinearity(10.0 ** (drive_db / 20.0) * wave.x)

    def meets(drive_db: float) -> bool:
        y = output(drive_db)[None, :]
        return waveform.aclr_db(y, wave.sps, wave.rolloff, wave.occupancy) >= limit_db

    grid = np.linspace(lo_db, hi_db, int(np.ceil((hi_db - lo_db) / step_db)) + 1)
    ok = np.array([meets(d) for d in grid])
    if not ok.any():
        return None
    i, n_crossings = _lowest_crossing(ok)
    if i is None:
        lo = hi_db
    else:
        lo, hi = grid[i], grid[i + 1]
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if meets(mid) else (lo, mid)
    y = output(lo)
    return {
        "drive_db": float(lo),
        "p_out_db": _db(np.mean(np.abs(y) ** 2)),
        "sdr_db": in_band(y, wave)["sdr_db"],
        "censored": i is None,
        "n_crossings": n_crossings,
    }


# ----------------------------------------------------------------------------- drive sweeps
def permitted(level_db, aclr_db, p_out_db, limit_db: float) -> dict | None:
    """Level of a sweep up to which the leakage ratio meets ``limit_db``, by interpolation.

    ``level_db`` must increase. The value is the lowest crossing from compliant to
    non-compliant; level and output power are interpolated linearly in dB. ``n_crossings``
    counts every change between compliant and non-compliant over the sweep: more than one means
    that the leakage curve is not monotone (or that noise dominates at low levels) and must be
    looked at. Returns ``None`` if no point of the sweep complies, and ``censored=True`` if
    compliance is never lost (the sweep did not reach the limit: the value is a lower bound).
    """
    level = np.asarray(level_db, dtype=float)
    aclr = np.asarray(aclr_db, dtype=float)
    p_out = np.asarray(p_out_db, dtype=float)
    if np.any(np.diff(level) <= 0):
        raise ValueError("the levels of a sweep must increase")
    ok = aclr >= limit_db
    if not ok.any():
        return None
    i, n_crossings = _lowest_crossing(ok)
    if i is None:
        return {
            "level_db": float(level[-1]),
            "p_out_db": float(p_out[-1]),
            "censored": True,
            "n_crossings": n_crossings,
        }
    t = (aclr[i] - limit_db) / (aclr[i] - aclr[i + 1])
    return {
        "level_db": float(level[i] + t * (level[i + 1] - level[i])),
        "p_out_db": float(p_out[i] + t * (p_out[i + 1] - p_out[i])),
        "censored": False,
        "n_crossings": n_crossings,
    }


def sweep_levels(
    low_db: float, high_db: float, step_db: float = 0.5, margin_db: float = 2.0
) -> np.ndarray:
    """Levels of one sweep that covers two limits.

    ``low_db`` is the predicted permitted level at the stricter limit, ``high_db`` the one at
    the looser limit; the sweep runs from ``margin_db`` below the first to at least
    ``margin_db`` above the second in steps of ``step_db``.
    """
    if high_db < low_db:
        raise ValueError("the stricter limit must come first")
    start, stop = low_db - margin_db, high_db + margin_db
    return start + step_db * np.arange(int(np.ceil((stop - start) / step_db - 1e-9)) + 1)


def sweep_frame(
    wave: ProbeWave,
    level_dbfs: float,
    pilot_dbfs: float,
    guard: int = 256,
    pilot_symbols: int = 256,
) -> Frame:
    """Transmit buffer of one sweep level: a pilot at ``pilot_dbfs``, then the probe at its level.

    The pilot is a fixed constant-envelope sequence with the pulse of the probe; it must sit in
    the linear range of the amplifier. Levels are mean powers in dB relative to full scale. A
    frame whose peak exceeds ``MAX_PEAK_DBFS`` is refused.
    """
    pilot = probe_wave(
        "ce", pilot_symbols, np.random.default_rng(1), wave.sps, wave.span, wave.rolloff
    )
    fr = frame(10.0 ** (level_dbfs / 20.0) * wave.x, 10.0 ** (pilot_dbfs / 20.0) * pilot.x, guard)
    peak = 20.0 * np.log10(np.max(np.abs(fr.buffer)))
    if peak > MAX_PEAK_DBFS:
        raise ValueError(f"the frame peaks at {peak:+.1f} dB full scale: lower its level")
    return fr


def _frame_floor(
    noise_capture: np.ndarray, fr: Frame, gain: complex, periods: int
) -> tuple[np.ndarray, float]:
    """Spectrum and power of the noise that is left in a payload averaged over ``periods``.

    What repeats from period to period (a receiver offset) is not reduced by the averaging, the
    rest falls with the number of periods of the *signal* capture. The two parts are separated
    over the periods of the noise capture, whose number may differ.
    """
    n = fr.buffer.size
    k = np.size(noise_capture) // n
    if k < 1 or (k < 2 and periods > 1):
        raise ValueError("the noise capture needs at least two periods of the frame")
    c = np.asarray(noise_capture, dtype=complex)[: k * n].reshape(k, n).T
    c = c[fr.payload] / gain
    spec = np.fft.fft(c, axis=0) / c.shape[0]
    psd = np.abs(spec.mean(axis=1)) ** 2
    if k > 1:
        single = np.sum(np.abs(spec - spec.mean(axis=1, keepdims=True)) ** 2, axis=1) / (k - 1)
        psd = psd + single * (1.0 / periods - 1.0 / k)
    return psd, float(np.sum(psd))


def measure_frame(
    capture: np.ndarray,
    fr: Frame,
    wave: ProbeWave,
    noise_capture: np.ndarray | None = None,
    full_scale: float | None = None,
    check: bool = True,
) -> dict:
    """Output power, leakage ratio and in-band quality of the probe in a captured sweep frame.

    The payload is referred to the input with the gain seen on the pilot of the same capture
    (:func:`unframe`), so ``p_out_db`` is in dB relative to converter full scale, as if the
    chain had unit small-signal gain: drift of the gain between captures drops out, and the
    drift itself is reported as ``pilot_gain_db``. ``noise_capture`` (transmitter off, at least
    two periods) gives the noise that the averaging leaves, which is subtracted channel by
    channel; ``floor_clamped`` says that it exceeded the power of an adjacent channel.

    A damaged capture, or one of fewer than two periods, raises :class:`CaptureError` (see
    :func:`unframe`; ``check=False`` skips this). Give ``full_scale``, the largest component the
    receiver can deliver in capture units, with every real capture: a capture with samples at
    full scale is then refused as well. ``overload_checked`` says whether that was done; without
    it an overloaded capture passes with a wrong leakage ratio.
    """
    level = {} if full_scale is None else _raise_if_overloaded(capture, full_scale)
    y, gain = unframe(capture, fr, check=check)
    psd = np.abs(np.fft.fft(y)) ** 2 / y.size**2
    inside, lower, upper = channel_powers(psd, wave.sps, wave.rolloff, wave.occupancy)
    total = float(np.mean(np.abs(y) ** 2))
    clamped = False
    if noise_capture is not None:
        floor, floor_total = _frame_floor(
            noise_capture, fr, gain, np.size(capture) // fr.buffer.size
        )
        n_in, n_lo, n_up = channel_powers(floor, wave.sps, wave.rolloff, wave.occupancy)
        tiny = 1e-6 * inside
        clamped = min(lower - n_lo, upper - n_up) <= tiny
        inside, lower, upper = inside - n_in, max(lower - n_lo, tiny), max(upper - n_up, tiny)
        total = total - floor_total
    return {
        "p_out_db": _db(total),
        "aclr_db": _db(inside / max(lower, upper)),
        "aclr_lower_db": _db(inside / lower),
        "aclr_upper_db": _db(inside / upper),
        "sdr_db": in_band(y, wave)["sdr_db"],
        "gain": gain,
        "pilot_gain_db": _db(abs(gain) ** 2),
        "floor_clamped": bool(clamped),
        "overload_checked": full_scale is not None,
    } | level


def sweep(
    chain: Chain,
    wave: ProbeWave,
    levels_dbfs,
    rng: np.random.Generator,
    periods: int = 2,
    subtract_noise: bool = False,
    pilot_dbfs: float | None = None,
) -> list[dict]:
    """Play the probe at each mean level (dB relative to converter full scale) and measure.

    One record per level: ``level_dbfs``, ``p_out_db``, ``aclr_db`` (and both sides), ``sdr_db``
    and the complex ``gain``. Without ``pilot_dbfs`` the probe is repeated on its own and the
    output power is that of the raw capture (capture units). With ``pilot_dbfs`` every level is
    sent as a frame with a pilot (:func:`sweep_frame`) and measured with :func:`measure_frame`:
    the output power is then referred to the input and free of gain drift between captures.
    Levels at which the probe would exceed full scale raise an error, and so does a capture that
    fails the checks of :func:`align` or, with a receive converter, of :func:`check_overload`.
    ``periods=1`` is meant for ideal chains: frames are then analysed without the capture checks.
    """
    full_scale = None if chain.adc_bits is None else 1.0
    rows = []
    for level in levels_dbfs:
        if pilot_dbfs is None:
            x = 10.0 ** (level / 20.0) * wave.x
            capture = chain.run(x, rng, periods)
            floor = chain.run(x, rng, periods, transmit=False) if subtract_noise else None
            if full_scale is not None:
                _raise_if_overloaded(capture, full_scale)
            m = metrics(capture, wave, floor)
            aligned = align(capture, x)
            row = {
                "p_out_db": _db(m["p_out"]),
                "aclr_db": m["aclr_db"],
                "aclr_lower_db": m["aclr_lower_db"],
                "aclr_upper_db": m["aclr_upper_db"],
                "sdr_db": in_band(aligned.y, wave)["sdr_db"],
                "gain": aligned.gain,
                "floor_clamped": m["floor_clamped"],
            }
        else:
            fr = sweep_frame(wave, level, pilot_dbfs)
            capture = chain.run(fr.buffer, rng, periods)
            floor = chain.run(fr.buffer, rng, periods, transmit=False) if subtract_noise else None
            row = measure_frame(capture, fr, wave, floor, full_scale, check=periods > 1)
        rows.append({"level_dbfs": float(level)} | row)
    return rows


def permitted_from_sweep(rows: list[dict], limit_db: float) -> dict | None:
    """:func:`permitted` on the records of :func:`sweep`, with the in-band ratio ``sdr_db`` at the
    permitted level (interpolated linearly in dB, as the output power)."""
    level = [r["level_dbfs"] for r in rows]
    got = permitted(level, [r["aclr_db"] for r in rows], [r["p_out_db"] for r in rows], limit_db)
    if got is None:
        return None
    return got | {"sdr_db": float(np.interp(got["level_db"], level, [r["sdr_db"] for r in rows]))}


# ----------------------------------------------------------------------------- acceptance criteria
# Thresholds of docs/c3/EXPERIMENT_PLAN.md, Section 2, version 0.3 [dB]
E1_SUPPORTED_DB = 1.5
E1_REFUTED_DB = 1.0
E1_MODEL_DB = 0.3
E2_MODEL_DB = 0.2
E2_SDR_DB = 10.0
E3_MODEL_DB = 0.2


def mean_and_error(values) -> tuple[float, float]:
    """Mean of independent records and its standard error."""
    v = np.asarray(values, dtype=float)
    if v.ndim != 1 or v.size < 2 or not np.all(np.isfinite(v)):
        raise ValueError("at least two finite records are needed")
    return float(v.mean()), float(v.std(ddof=1) / np.sqrt(v.size))


def ratio_verdict(ratio_db, predicted_db: float, pooled: bool = False) -> dict:
    """Criteria E1a and E1b on the paired differences constant envelope minus Gaussian (dB).

    ``ratio_db`` are the records at the 24 dB limit, ``predicted_db`` the ratio predicted from
    the measured curve of the same amplifier. ``advantage`` is ``"supported"``, ``"refuted"``,
    ``"partial"`` (the interval mean +/- 2 standard errors lies between the thresholds) or, when
    the interval straddles a threshold, ``"repeat"``; after the one repetition the records of
    both runs are passed together with ``pooled=True`` and the same case is ``"undecided"``,
    which is final. ``question_1`` is true only if the advantage is supported and the measured
    ratio agrees with the prediction.
    """
    mean, se = mean_and_error(ratio_db)
    low, high = mean - 2.0 * se, mean + 2.0 * se
    if low >= E1_SUPPORTED_DB:
        advantage = "supported"
    elif high < E1_REFUTED_DB:
        advantage = "refuted"
    elif low >= E1_REFUTED_DB and high < E1_SUPPORTED_DB:
        advantage = "partial"
    else:
        advantage = "undecided" if pooled else "repeat"
    agrees = abs(mean - predicted_db) <= E1_MODEL_DB
    return {
        "mean_db": mean,
        "se_db": se,
        "advantage": advantage,
        "minus_predicted_db": mean - predicted_db,
        "agrees": bool(agrees),
        "question_1": bool(advantage == "supported" and agrees),
    }


def clipping_verdict(difference_db, predicted_db: float) -> dict:
    """Criterion E2a on the paired differences clipped (-6 dB) minus constant envelope (dB).

    ``agrees``: the mean lies within the tolerance of the prediction from the measured curve.
    ``at_least_ce``: the statement that clipping gives at least the power of the constant
    envelope is allowed (mean minus two standard errors not below zero).
    """
    mean, se = mean_and_error(difference_db)
    return {
        "mean_db": mean,
        "se_db": se,
        "minus_predicted_db": mean - predicted_db,
        "agrees": bool(abs(mean - predicted_db) <= E2_MODEL_DB),
        "at_least_ce": bool(mean - 2.0 * se >= 0.0),
    }


def clipping_chain_check(sdr_ce_db, sdr_clipped_db) -> dict:
    """Criterion E2b on paired in-band ratios: the clipped probe lies well below the other (dB).

    For a memoryless amplifier the clipping in software sets this difference, not the amplifier.
    ``passed`` is false if the mean difference constant envelope minus clipped is below
    ``E2_SDR_DB``. Then something else limits the in-band quality, an echo or an error in the
    measurement chain or strong memory, and nothing is concluded from this difference.
    """
    ce, clipped = np.asarray(sdr_ce_db, dtype=float), np.asarray(sdr_clipped_db, dtype=float)
    if ce.shape != clipped.shape:
        raise ValueError("the records must be paired")
    mean, se = mean_and_error(ce - clipped)
    return {"mean_db": mean, "se_db": se, "passed": bool(mean >= E2_SDR_DB)}


def model_verdict(differences_db: Mapping) -> dict:
    """Criterion E3: the largest |prediction - measurement| over all families and limits (dB).

    ``differences_db`` maps a label (family and limit) to its difference, averaged over the
    records before it is passed, or to ``None`` if the sweep or the prediction gave no value.
    ``adequate`` is true only if every entry has a value and the largest magnitude is within the
    tolerance; ``missing`` lists the labels without one.
    """
    if not differences_db:
        raise ValueError("no entries to judge")
    missing = [k for k, v in differences_db.items() if v is None]
    size = {k: abs(v) for k, v in differences_db.items() if v is not None}
    where = max(size, key=size.get) if size else None
    largest = None if where is None else float(size[where])
    return {
        "largest_db": largest,
        "where": where,
        "missing": missing,
        "adequate": bool(not missing and largest <= E3_MODEL_DB),
    }


# ----------------------------------------------------------------------------- emulated array
def sequential_array(
    chain: Chain,
    x_t: np.ndarray,
    x_sat: float,
    rng: np.random.Generator,
    pilot_db: float = -20.0,
    pilot_symbols: int = 256,
    guard: int = 256,
    periods: int = 2,
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
) -> np.ndarray:
    """Amplifier outputs of an array, measured one element at a time on a single chain.

    ``x_t`` (N, T) are the amplifier inputs in model units. Each row is scaled by ``x_sat`` (the
    measured input-referred saturation amplitude, DAC units), framed with a pilot ``pilot_db``
    below saturation, played and captured; the payload is cut out, freed from the path with the
    pilot and scaled back. Returns the outputs (N, T) in model units. This assumes identical
    amplifiers and no coupling between elements. A capture that overloads the receive converter
    of the chain, if it has one, raises :class:`CaptureError`.
    """
    x_t = np.asarray(x_t, dtype=complex)
    pilot = probe_wave("ce", pilot_symbols, rng, sps, span, rolloff).x
    pilot = x_sat * 10.0 ** (pilot_db / 20.0) * pilot
    out = np.empty_like(x_t)
    for i, row in enumerate(x_t):
        fr = frame(x_sat * row, pilot, guard)
        capture = chain.run(fr.buffer, rng, periods)
        if chain.adc_bits is not None:
            _raise_if_overloaded(capture, 1.0)
        payload, _ = unframe(capture, fr)
        out[i] = payload / x_sat
    return out


def evaluate_output(
    scn: Scenario,
    x_t: np.ndarray,
    y_t: np.ndarray,
    symbols: np.ndarray,
    sps: int = 8,
    span: int = 12,
    rolloff: float = 0.25,
    emission: waveform.EmissionLimit | None = None,
    streams: np.ndarray | None = None,
    sensing: bool = False,
) -> waveform.WaveformEvaluation:
    """The measurements of :func:`satisac.waveform.evaluate_waveform` for given amplifier outputs.

    ``x_t`` and ``y_t`` (N, T) are amplifier inputs and outputs in model units; the outputs may
    come from a simulation or from :func:`sequential_array`. With ``sensing`` the reference that
    uses an amplifier model ("R2") uses that of the scenario, not the measured outputs.
    """
    return waveform.evaluate_outputs(
        scn, x_t, y_t, symbols, sps, span, rolloff, emission, streams, sensing
    )
