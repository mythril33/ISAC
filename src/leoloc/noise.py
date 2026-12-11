"""Measurement noise from signal parameters: the formula layer (issue #14, part 14a; DEC-17).

Single-observation Cramer-Rao bounds on delay and Doppler for a known signal in white Gaussian
noise, and their conversion to one-way (downlink) pseudorange and range-rate standard
deviations. No scenario value lives here: every parameter is a required argument, because the
sourced values are part 14b (after K2).

    sigma_tau = 1 / (2 pi beta sqrt(2 E / N0))        beta: RMS bandwidth [Hz]
    sigma_f   = 1 / (2 pi T_rms sqrt(2 E / N0))       T_rms: RMS duration [s]

Definitions:

- E / N0 is a ratio, not decibels: received power of the reference signal times its duration,
  over the one-sided noise density N0 = k T_sys. In C/N0 terms, E / N0 = C/N0 [Hz] x T [s] x the
  reference signal's share of the energy. An in-band signal-to-noise ratio has to be multiplied
  by bandwidth x duration first.
- beta and T_rms are standard deviations of the reference signal's own energy over frequency and
  over time, about their centroids. ``rms_bandwidth_flat`` and ``rms_duration_flat`` hold only
  for one contiguous, uniformly filled band or interval; a comb or a burst pattern has its own
  values.
- The bounds already include an unknown carrier phase and an unknown amplitude.

Assumptions, all of which must hold for the numbers to mean anything:

- E is the energy of the known (reference) part of the signal only; data symbols do not count
  unless they have been decoded.
- The delay-Doppler cross term of the Fisher information is zero. That is the case when time and
  instantaneous frequency are uncorrelated under the signal's energy, for example a real
  envelope without frequency modulation. A symmetric spectrum and a symmetric envelope are not
  enough: a linear chirp has both and a large cross term. A cross term also correlates the delay
  and Doppler errors of one measurement pair, which the diagonal weights of this package ignore.
- The reference signal is processed coherently over the whole duration behind T_rms, with one
  unknown phase. With a separate phase per burst, only the information of each burst adds.
- The Doppler shift is constant over the observation, or its change has been compensated. In Ku
  band a LEO Doppler rate reaches kilohertz per second, so this limits the usable duration.
- Narrowband model, no range walk: bandwidth x duration x |range rate| / c is far below one. At
  6.3 km/s that product is 0.1 for 5 MHz x 1 ms and 2 for 100 MHz x 1 ms.
- The bounds are reached only above a threshold E/N0; below it the estimator leaves the main lobe
  of the ambiguity function and the bound is far too small. ``above_threshold`` marks the
  measurements to drop; the threshold value itself is an input.
- Carrier phase is not used: the delay bound is the envelope (group delay) bound.
- These are lower bounds. Drawing measurement noise at them assumes an efficient delay and
  Doppler estimator and no outliers.
"""

import math

import numpy as np

from .constants import C


def from_db(x_db):
    """Power ratio from decibels."""
    return 10.0 ** (np.asarray(x_db, dtype=float) / 10.0)


def rms_bandwidth_flat(bandwidth_hz):
    """RMS bandwidth [Hz] of a flat spectrum of total width ``bandwidth_hz``: B / sqrt(12)."""
    return np.asarray(bandwidth_hz, dtype=float) / math.sqrt(12.0)


def rms_duration_flat(duration_s):
    """RMS duration [s] of a constant envelope of length ``duration_s``: T / sqrt(12)."""
    return np.asarray(duration_s, dtype=float) / math.sqrt(12.0)


def energy_to_noise(c_over_n0_hz, duration_s, reference_fraction):
    """E / N0 (a ratio) of the reference signal: C/N0 [Hz] times the duration [s] times the
    fraction of the transmitted energy that the known reference signal carries."""
    fraction = np.asarray(reference_fraction, dtype=float)
    if not np.all((fraction > 0.0) & (fraction <= 1.0)):  # written so that NaN is refused
        raise ValueError("reference_fraction must be in (0, 1]")
    return np.asarray(c_over_n0_hz, dtype=float) * np.asarray(duration_s, dtype=float) * fraction


def c_over_n0_at_range(c_over_n0_ref_hz, range_ref_m, range_m):
    """C/N0 [Hz] at slant range ``range_m`` when it is ``c_over_n0_ref_hz`` at ``range_ref_m``.

    Free-space spreading only (inverse square). Antenna patterns, atmospheric loss and the
    satellite's power control are not modelled.
    """
    ratio = np.asarray(range_ref_m, dtype=float) / np.asarray(range_m, dtype=float)
    return np.asarray(c_over_n0_ref_hz, dtype=float) * ratio**2


def delay_sigma_s(rms_bandwidth_hz, e_over_n0):
    """Bound on the standard deviation of a delay estimate [s]."""
    snr = np.sqrt(2.0 * np.asarray(e_over_n0, dtype=float))
    return 1.0 / (2.0 * math.pi * np.asarray(rms_bandwidth_hz, dtype=float) * snr)


def doppler_sigma_hz(rms_duration_s, e_over_n0):
    """Bound on the standard deviation of a Doppler (frequency) estimate [Hz]."""
    snr = np.sqrt(2.0 * np.asarray(e_over_n0, dtype=float))
    return 1.0 / (2.0 * math.pi * np.asarray(rms_duration_s, dtype=float) * snr)


def pseudorange_sigma_m(delay_sigma):
    """One-way range standard deviation [m] of a delay standard deviation [s]."""
    return C * np.asarray(delay_sigma, dtype=float)


def range_rate_sigma_m_s(doppler_sigma, carrier_hz):
    """One-way range-rate standard deviation [m/s] of a Doppler standard deviation [Hz]."""
    return C / np.asarray(carrier_hz, dtype=float) * np.asarray(doppler_sigma, dtype=float)


def above_threshold(e_over_n0, threshold):
    """True where E/N0 is at or above ``threshold`` (both as ratios): where the bounds apply."""
    return np.asarray(e_over_n0, dtype=float) >= float(threshold)
