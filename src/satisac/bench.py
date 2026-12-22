"""Bench measurement of one amplifier chain with a radio: everything that needs no hardware.

The central numbers of the study are output powers that an emission limit permits for a signal
family. They can be measured on one amplifier: a periodic test waveform is played through the
amplifier, the output is attenuated and captured, and the capture is analysed with the same
definitions as the simulation. This module holds everything that does not touch a radio:

- probe waveforms (:func:`probe_wave`) and frames with a pilot (:func:`frame`),
- a simulated chain with the usual imperfections (:class:`Chain`), for dry runs with known truth,
- alignment of a capture to its reference (:func:`align`),
- power and leakage ratio of a capture (:func:`metrics`) and its in-band quality (:func:`in_band`),
- the amplitude and phase characteristic of the amplifier from one capture (:func:`gain_curve`,
  :func:`fit_characteristic`),
- the output power permitted by a leakage limit from a drive sweep (:func:`permitted`),
- an array emulated by playing its element signals one after another through the one chain
  (:func:`sequential_array`, :func:`evaluate_output`).

Units. A waveform handed to the radio is in *DAC units* (full scale 1). The amplifier model works
in *model units* (small-signal gain 1, saturation amplitude 1): model input = DAC amplitude /
``x_sat``, where ``x_sat`` is the DAC amplitude at which the small-signal line reaches the
saturation output. A capture is in *capture units* (whatever the receiver delivers); dividing it
by the complex small-signal gain of the chain and by ``x_sat`` brings it to model units.

Every record is periodic: the transmitter repeats one buffer, and the analysis works on whole
periods with circular operations, as the simulation does. Transmitter and receiver are assumed
to share one reference clock (one device, or two devices locked to each other); a frequency
offset is only tolerated while it turns the phase by less than half a cycle per period.
"""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares, minimize_scalar
from scipy.signal import lfilter

from . import pa, symbols, waveform
from .scenario import Scenario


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


# ----------------------------------------------------------------------------- probe waveforms
@dataclass(frozen=True)
class ProbeWave:
    """One period of a pulse-shaped probe signal with unit mean power, and what it carries."""

    x: np.ndarray  # (L * sps,)
    symbols: np.ndarray  # (L,)
    kind: str
    sps: int
    span: int
    rolloff: float
    clip_db: float | None = None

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
) -> ProbeWave:
    """A periodic single-carrier probe: ``kind`` symbols, root-raised-cosine pulse, unit mean power.

    ``kind`` is ``"ce"`` (unit modulus, independent uniform phases: the constant-envelope family
    of the study) or a kind of :func:`satisac.symbols.draw` (``"gaussian"`` is the Gaussian-like
    family). With ``clip_db`` the shaped waveform is clipped and filtered at that level relative
    to its root-mean-square amplitude (the D2c family).
    """
    if kind == "ce":
        s = np.exp(2j * np.pi * rng.random(n_symbols))
    else:
        s = symbols.draw(kind, n_symbols, rng)
    x = waveform.shape(s[None, :], sps, waveform.rrc_taps(sps, span, rolloff))
    if clip_db is not None:
        x = waveform.clip_and_filter(x, sps, rolloff, clip_db)
    x = x[0] / np.sqrt(np.mean(np.abs(x[0]) ** 2))
    return ProbeWave(x, s, kind, sps, span, rolloff, clip_db)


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
    ``tx_noise_db`` (relative to the transmitted power, over the sampled band). The receiver
    adds the complex
    ``path`` gain, a frequency offset ``cfo`` (cycles per sample), a ``delay`` (samples, on top
    of a random whole-sample start), phase noise (stationary, ``phase_noise_deg`` root mean
    square, low-pass with corner ``phase_noise_bw`` cycles per sample), an image ``image_db``
    below the signal (I/Q imbalance), a ``dc_offset``, white noise of standard deviation
    ``rx_noise`` and an analogue-to-digital converter of ``adc_bits`` bits with full scale 1.
    ``phase_jitter_deg`` and ``gain_jitter_db`` are drawn once per run (drift between captures).
    ``leak`` is a direct coupling from the transmitter into the receiver that bypasses the
    amplifier, as a complex fraction of the small-signal gain of the path through the amplifier.
    """

    amp: object = pa.Rapp(2.0)
    am_pm_deg: float = 0.0
    x_sat: float = 0.25
    path: complex = 0.3 * np.exp(1.0j)
    delay: float = 0.0
    cfo: float = 0.0
    rx_noise: float = 0.0
    tx_noise_db: float | None = None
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
            if self.tx_noise_db is not None:
                level = np.mean(np.abs(tx) ** 2) * 10.0 ** (self.tx_noise_db / 10.0)
                tx = tx + np.sqrt(level) * _noise(rng, total)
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


def align(capture: np.ndarray, x: np.ndarray, cfo: bool = True) -> Aligned:
    """Remove frequency offset and delay from a capture of the repeated reference ``x``.

    The frequency offset is read from the phase turn between successive periods (needs two
    periods; it must stay below half a cycle per period), the periods are averaged, the
    whole-sample delay is the peak of the circular cross-correlation with the reference and
    the fraction of a sample is refined on the phase slope of the cross-spectrum. A memoryless
    non-linearity does not move the peak. The gain is not removed.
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
    spec = np.fft.fft(c.reshape(k, n).mean(axis=0))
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
    return Aligned(y, gain, delay, f0, k)


# ----------------------------------------------------------------------------- power and leakage
def channel_powers(psd: np.ndarray, sps: int, rolloff: float) -> tuple[float, float, float]:
    """Power in the channel and in the lower and upper adjacent channel of a two-sided spectrum.

    Same definition as :func:`satisac.waveform.aclr_db`: the channel is ``(1 + rolloff)`` symbol
    rates wide, the adjacent channels have the same width and touch it; rectangular filters.
    ``psd`` is in FFT order for ``sps`` samples per symbol.
    """
    width = 1.0 + rolloff
    if sps < 3.0 * width:
        raise ValueError("sps too small to hold the adjacent channels")
    f = np.fft.fftfreq(psd.size, d=1.0 / sps)
    inside = psd[np.abs(f) <= width / 2].sum()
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
    the leakage ratio of each side and the worse one, in dB.
    """
    n = wave.x.size
    inside, lower, upper = channel_powers(_periodogram(capture, n), wave.sps, wave.rolloff)
    total = float(np.mean(np.abs(capture) ** 2))
    if noise_capture is not None:
        floor = _periodogram(noise_capture, n)
        n_in, n_lo, n_up = channel_powers(floor, wave.sps, wave.rolloff)
        tiny = 1e-6 * inside
        inside, lower, upper = inside - n_in, max(lower - n_lo, tiny), max(upper - n_up, tiny)
        total = total - float(np.mean(np.abs(noise_capture) ** 2))
    return {
        "p_out": total,
        "p_channel": inside,
        "aclr_lower_db": _db(inside / lower),
        "aclr_upper_db": _db(inside / upper),
        "aclr_db": _db(inside / max(lower, upper)),
    }


def in_band(y: np.ndarray, wave: ProbeWave) -> dict:
    """Gain and signal-to-distortion ratio after the matched filter, by regression on the symbols.

    ``y`` is one aligned period. The ratio counts everything that is not a scaled copy of the
    symbols (distortion, clipping noise of a clipped probe, receiver noise) as distortion.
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
    phase. The fit is only meaningful if the data reach compression: check ``max_drive_db``.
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
    return Characteristic(
        gain=complex(g0 * np.exp(1j * (np.angle(ref) + coef[0]))),
        x_sat=x_sat,
        p=p,
        am_pm_deg=float(np.rad2deg(coef[1])),
        max_drive_db=float(20.0 * np.log10(r.max() / x_sat)),
        rms_db=float(np.sqrt(np.sum(weight * err_db**2))),
        rms_deg=float(np.sqrt(np.sum(weight * err_deg**2))),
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


def unframe(capture: np.ndarray, fr: Frame, trim: int = 32) -> tuple[np.ndarray, complex]:
    """Payload of a captured frame, freed from the delay and the gain that the pilot shows.

    The pilot is weak enough to see the small-signal gain, so the result is the amplifier output
    in DAC units as a chain of unit small-signal gain would deliver it: compression and phase
    shift of the payload are kept, path gain, delay and phase drift are removed. The delay found
    on the whole buffer is refined on the pilot alone, because the delay estimate of a distorted
    waveform is biased when the amplifier turns the phase (by 0.006 samples for 20 degrees);
    ``trim`` samples at each end of the pilot are left out of that fit.
    """
    aligned = align(capture, fr.buffer)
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


# ----------------------------------------------------------------------------- prediction
def predict(
    chain: Chain, wave: ProbeWave, limit_db: float, lo_db: float = -40.0, hi_db: float = 12.0
) -> dict | None:
    """Permitted drive and output power of a probe for the memoryless part of ``chain``.

    Bisection on the mean drive (dB relative to saturation) of the noise-free non-linearity
    alone: no filters, no radio. Returns the drive, the mean output power (dB relative to the
    saturation output power), the in-band quality at that drive and ``censored`` (the limit is
    still met at ``hi_db``); ``None`` if the limit is not met even at ``lo_db``. With the chain
    of a fitted :class:`Characteristic` this is the prediction that a measured sweep is
    compared with.
    """

    def output(drive_db: float) -> np.ndarray:
        return chain.nonlinearity(10.0 ** (drive_db / 20.0) * wave.x)

    def ratio(drive_db: float) -> float:
        return waveform.aclr_db(output(drive_db)[None, :], wave.sps, wave.rolloff)

    if ratio(lo_db) < limit_db:
        return None
    lo, hi = lo_db, hi_db
    censored = ratio(hi) >= limit_db
    if censored:
        lo = hi
    else:
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if ratio(mid) >= limit_db else (lo, mid)
    y = output(lo)
    return {
        "drive_db": float(lo),
        "p_out_db": _db(np.mean(np.abs(y) ** 2)),
        "sdr_db": in_band(y, wave)["sdr_db"],
        "censored": bool(censored),
    }


# ----------------------------------------------------------------------------- drive sweeps
def permitted(level_db, aclr_db, p_out_db, limit_db: float) -> dict | None:
    """Largest level of a sweep whose leakage ratio still meets ``limit_db``, by interpolation.

    ``level_db`` must increase. The crossing is the last one from compliant to non-compliant;
    level and output power are interpolated linearly in dB. Returns ``None`` if no point of the
    sweep complies, and ``censored=True`` if the highest level still complies (the sweep did not
    reach the limit, so the value is a lower bound).
    """
    level = np.asarray(level_db, dtype=float)
    aclr = np.asarray(aclr_db, dtype=float)
    p_out = np.asarray(p_out_db, dtype=float)
    if np.any(np.diff(level) <= 0):
        raise ValueError("the levels of a sweep must increase")
    ok = aclr >= limit_db
    if not ok.any():
        return None
    i = int(np.nonzero(ok)[0][-1])
    if i == level.size - 1:
        return {"level_db": float(level[i]), "p_out_db": float(p_out[i]), "censored": True}
    t = (aclr[i] - limit_db) / (aclr[i] - aclr[i + 1])
    return {
        "level_db": float(level[i] + t * (level[i + 1] - level[i])),
        "p_out_db": float(p_out[i] + t * (p_out[i + 1] - p_out[i])),
        "censored": False,
    }


def sweep_frame(
    wave: ProbeWave,
    level_dbfs: float,
    pilot_dbfs: float,
    guard: int = 256,
    pilot_symbols: int = 256,
) -> Frame:
    """Transmit buffer of one sweep level: a pilot at ``pilot_dbfs``, then the probe at its level.

    The pilot is a fixed constant-envelope sequence with the pulse of the probe; it must sit in
    the linear range of the amplifier. Levels are mean powers in dB relative to full scale.
    """
    pilot = probe_wave(
        "ce", pilot_symbols, np.random.default_rng(1), wave.sps, wave.span, wave.rolloff
    )
    return frame(10.0 ** (level_dbfs / 20.0) * wave.x, 10.0 ** (pilot_dbfs / 20.0) * pilot.x, guard)


def measure_frame(
    capture: np.ndarray, fr: Frame, wave: ProbeWave, noise_capture: np.ndarray | None = None
) -> dict:
    """Output power, leakage ratio and in-band quality of the probe in a captured sweep frame.

    The payload is referred to the input with the gain seen on the pilot of the same capture
    (:func:`unframe`), so ``p_out_db`` is in dB relative to converter full scale, as if the
    chain had unit small-signal gain: drift of the gain between captures drops out, and the
    drift itself is reported as ``pilot_gain_db``. ``noise_capture`` (transmitter off, same
    length) is processed in the same way and subtracted channel by channel.
    """
    y, gain = unframe(capture, fr)
    psd = np.abs(np.fft.fft(y)) ** 2 / y.size**2
    inside, lower, upper = channel_powers(psd, wave.sps, wave.rolloff)
    total = float(np.mean(np.abs(y) ** 2))
    if noise_capture is not None:
        n = fr.buffer.size
        k = min(capture.size, noise_capture.size) // n
        c = np.asarray(noise_capture, dtype=complex)[: k * n].reshape(k, n).mean(axis=0)
        c = c[fr.payload] / gain
        n_in, n_lo, n_up = channel_powers(
            np.abs(np.fft.fft(c)) ** 2 / c.size**2, wave.sps, wave.rolloff
        )
        tiny = 1e-6 * inside
        inside, lower, upper = inside - n_in, max(lower - n_lo, tiny), max(upper - n_up, tiny)
        total = total - float(np.mean(np.abs(c) ** 2))
    return {
        "p_out_db": _db(total),
        "aclr_db": _db(inside / max(lower, upper)),
        "aclr_lower_db": _db(inside / lower),
        "aclr_upper_db": _db(inside / upper),
        "sdr_db": in_band(y, wave)["sdr_db"],
        "gain": gain,
        "pilot_gain_db": _db(abs(gain) ** 2),
    }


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
    Levels at which the probe would exceed full scale raise an error.
    """
    rows = []
    for level in levels_dbfs:
        if pilot_dbfs is None:
            x = 10.0 ** (level / 20.0) * wave.x
            capture = chain.run(x, rng, periods)
            floor = chain.run(x, rng, periods, transmit=False) if subtract_noise else None
            m = metrics(capture, wave, floor)
            aligned = align(capture, x)
            row = {
                "p_out_db": _db(m["p_out"]),
                "aclr_db": m["aclr_db"],
                "aclr_lower_db": m["aclr_lower_db"],
                "aclr_upper_db": m["aclr_upper_db"],
                "sdr_db": in_band(aligned.y, wave)["sdr_db"],
                "gain": aligned.gain,
            }
        else:
            fr = sweep_frame(wave, level, pilot_dbfs)
            capture = chain.run(fr.buffer, rng, periods)
            floor = chain.run(fr.buffer, rng, periods, transmit=False) if subtract_noise else None
            row = measure_frame(capture, fr, wave, floor)
        rows.append({"level_dbfs": float(level)} | row)
    return rows


def permitted_from_sweep(rows: list[dict], limit_db: float) -> dict | None:
    """:func:`permitted` on the records of :func:`sweep`."""
    return permitted(
        [r["level_dbfs"] for r in rows],
        [r["aclr_db"] for r in rows],
        [r["p_out_db"] for r in rows],
        limit_db,
    )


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
    amplifiers and no coupling between elements.
    """
    x_t = np.asarray(x_t, dtype=complex)
    pilot = probe_wave("ce", pilot_symbols, rng, sps, span, rolloff).x
    pilot = x_sat * 10.0 ** (pilot_db / 20.0) * pilot
    out = np.empty_like(x_t)
    for i, row in enumerate(x_t):
        fr = frame(x_sat * row, pilot, guard)
        payload, _ = unframe(chain.run(fr.buffer, rng, periods), fr)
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
) -> waveform.WaveformEvaluation:
    """The measurements of :func:`satisac.waveform.evaluate_waveform` for given amplifier outputs.

    ``x_t`` and ``y_t`` (N, T) are amplifier inputs and outputs in model units; the outputs may
    come from a simulation or from :func:`sequential_array`.
    """
    taps = waveform.rrc_taps(sps, span, rolloff)
    r = waveform.matched_samples(scn.hh @ y_t, sps, taps)
    energy = np.sum(np.abs(symbols) ** 2, axis=1)
    gain = np.sum(r * symbols.conj(), axis=1) / energy
    resid = r - gain[:, None] * symbols
    signal = np.abs(gain) ** 2 * np.mean(np.abs(symbols) ** 2, axis=1)
    sindr = signal / (np.mean(np.abs(resid) ** 2, axis=1) + 1.0)
    f_t = scn.a_target.conj() @ y_t
    p_inst = np.abs(x_t) ** 2
    p_in = p_inst.mean(axis=1)
    return waveform.WaveformEvaluation(
        sindr=sindr,
        illum_total=np.mean(np.abs(f_t) ** 2, axis=1),
        illum_matched=np.mean(np.abs(waveform.matched_samples(f_t, sps, taps)) ** 2, axis=1),
        p_in=p_in,
        p_out=np.mean(np.abs(y_t) ** 2, axis=1),
        envelope=np.mean(np.abs(y_t), axis=1),
        aclr_db=waveform.aclr_db(y_t, sps, rolloff),
        input_papr_db=float(10 * np.log10(np.max(p_inst.max(axis=1) / p_in))),
    )
