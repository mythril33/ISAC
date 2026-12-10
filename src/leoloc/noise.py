"""Measurement noise from signal parameters: the formula layer (issue #14, part 14a; DEC-17).

Single-pulse Cramer-Rao bounds on delay and Doppler for a known signal in white Gaussian noise,
and their conversion to pseudorange and range-rate standard deviations. No scenario value lives
here: every parameter is a required argument, because the sourced values are part 14b (after K2).

    sigma_tau = 1 / (2 pi beta sqrt(2 E / N0))        beta: RMS bandwidth [Hz]
    sigma_f   = 1 / (2 pi T_rms sqrt(2 E / N0))       T_rms: RMS duration [s]

Assumptions, all of which must hold for the numbers to mean anything:

- E is the energy of the known (reference) part of the signal only; data symbols do not count.
- The delay-Doppler cross term of the Fisher information is zero (true when the signal's
  time-frequency moment vanishes, for example a symmetric spectrum and a symmetric envelope).
- The Doppler shift is constant over the observation, or its change has been compensated. In Ku
  band a LEO Doppler rate reaches kilohertz per second, so this limits the usable duration.
- The bounds are reached only above a threshold E/N0; below it the estimator leaves the main lobe
  of the ambiguity function and the bound is far too small. ``above_threshold`` marks the
  measurements to drop; the threshold value itself is an input.
- Carrier phase is not used: the delay bound is the envelope (group delay) bound.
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
    if np.any((fraction <= 0.0) | (fraction > 1.0)):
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
    """Range-rate standard deviation [m/s] of a Doppler standard deviation [Hz]."""
    return C / np.asarray(carrier_hz, dtype=float) * np.asarray(doppler_sigma, dtype=float)


def above_threshold(e_over_n0, threshold):
    """True where E/N0 is at or above ``threshold`` (both as ratios): where the bounds apply."""
    return np.asarray(e_over_n0, dtype=float) >= float(threshold)
