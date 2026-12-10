"""Formula layer for the measurement noise (issue #14, part 14a).

Two cross-checks against published numbers and the scaling laws of the bounds. No scenario value
is tested here: sourced parameters are part 14b.
"""

import math
from dataclasses import replace

import numpy as np
import pytest

from leoloc import noise
from leoloc.constants import C
from leoloc.estimation import gauss_newton, measurement_block
from leoloc.fisher import fisher_information, jacobian, true_state, weights
from leoloc.measurements import Clock, ClockModel, add_noise, simulate
from leoloc.montecarlo import consistency, run_rng

from .conftest import CARRIER_HZ


def test_textbook_value_100_mhz_flat_spectrum_at_10_db():
    # MATHEMATICAL_MODEL_REVIEW.md Section 2.5 quotes 18.5 cm for the two-way (radar) range.
    sigma_tau = noise.delay_sigma_s(noise.rms_bandwidth_flat(100e6), noise.from_db(10.0))
    one_way = noise.pseudorange_sigma_m(sigma_tau)
    assert one_way == pytest.approx(0.3696, abs=5e-5)
    assert one_way / 2.0 == pytest.approx(0.185, abs=5e-4)


def test_single_ssb_values_of_bachl_et_al():
    # arXiv:2608.10270: RMS duration 39 us, RMS bandwidth 1.96 MHz, 830 resource elements at 0 dB
    # each; the paper states 101 Hz and 0.60 m. The inputs are rounded, so agreement is to 1 %.
    # The 830 elements are all occupied elements of the SS/PBCH block: the paper assumes the
    # PBCH has been decoded, so its payload counts as known. This checks the formula, not the
    # paper's choice; with the pilots alone the energy and the RMS widths are different.
    e_over_n0 = 830 * noise.from_db(0.0)
    sigma_f = noise.doppler_sigma_hz(39e-6, e_over_n0)
    sigma_rho = noise.pseudorange_sigma_m(noise.delay_sigma_s(1.96e6, e_over_n0))
    assert sigma_f == pytest.approx(100.16, abs=0.01)
    assert sigma_rho == pytest.approx(0.5975, abs=1e-4)
    assert sigma_f == pytest.approx(101.0, rel=0.01)
    assert sigma_rho == pytest.approx(0.60, rel=0.01)


def test_rms_widths_of_flat_shapes_match_numerical_integration():
    x = np.linspace(-0.5, 0.5, 20_001)
    second_moment = float(np.trapezoid(x**2, x))  # of a unit-width flat shape centred on zero
    assert noise.rms_bandwidth_flat(7.0) == pytest.approx(7.0 * math.sqrt(second_moment), rel=1e-6)
    assert noise.rms_duration_flat(3.0) == pytest.approx(3.0 * math.sqrt(second_moment), rel=1e-6)


def test_bounds_scale_with_width_and_energy():
    base_tau = noise.delay_sigma_s(1e6, 100.0)
    assert noise.delay_sigma_s(2e6, 100.0) == pytest.approx(base_tau / 2.0)
    assert noise.delay_sigma_s(1e6, 400.0) == pytest.approx(base_tau / 2.0)
    base_f = noise.doppler_sigma_hz(1e-3, 100.0)
    assert noise.doppler_sigma_hz(2e-3, 100.0) == pytest.approx(base_f / 2.0)
    assert noise.doppler_sigma_hz(1e-3, 400.0) == pytest.approx(base_f / 2.0)
    # The two bounds are the same expression with bandwidth and duration exchanged.
    assert noise.delay_sigma_s(5.0, 3.0) == pytest.approx(noise.doppler_sigma_hz(5.0, 3.0))
    assert base_tau == pytest.approx(1.0 / (2.0 * math.pi * 1e6 * math.sqrt(200.0)))


def test_energy_to_noise_is_power_times_time_times_reference_share():
    assert noise.energy_to_noise(noise.from_db(50.0), 10e-3, 0.1) == pytest.approx(100.0)
    with pytest.raises(ValueError, match="reference_fraction"):
        noise.energy_to_noise(1e5, 1e-3, 0.0)
    with pytest.raises(ValueError, match="reference_fraction"):
        noise.energy_to_noise(1e5, 1e-3, 1.5)
    # The whole signal may be the reference; one bad entry of an array is enough to refuse it.
    assert noise.energy_to_noise(1e5, 1e-3, 1.0) == pytest.approx(100.0)
    with pytest.raises(ValueError, match="reference_fraction"):
        noise.energy_to_noise(1e5, 1e-3, np.array([0.5, 1.5]))
    with pytest.raises(ValueError, match="reference_fraction"):
        noise.energy_to_noise(1e5, 1e-3, float("nan"))


def test_c_over_n0_follows_the_inverse_square_law():
    assert noise.c_over_n0_at_range(1e6, 550e3, 550e3) == pytest.approx(1e6)
    far = noise.c_over_n0_at_range(1e6, 550e3, 1100e3)
    assert 10.0 * math.log10(far / 1e6) == pytest.approx(-6.0206, abs=1e-4)
    ranges = np.array([550e3, 800e3, 1300e3])
    values = noise.c_over_n0_at_range(1e6, 550e3, ranges)
    np.testing.assert_allclose(values * ranges**2, 1e6 * 550e3**2)


def test_conversions_to_range_and_range_rate():
    assert noise.pseudorange_sigma_m(1e-9) == pytest.approx(C * 1e-9)
    # 1 Hz at the carrier of the earlier simulation: the range-rate sigma the baseline uses.
    assert noise.range_rate_sigma_m_s(1.0, CARRIER_HZ) == pytest.approx(C / CARRIER_HZ)
    assert noise.range_rate_sigma_m_s(1.0, 2e9) > noise.range_rate_sigma_m_s(1.0, CARRIER_HZ)


def test_threshold_keeps_the_boundary():
    # 100 as a ratio is 20 dB: a threshold read as decibels would give other flags.
    flags = noise.above_threshold(np.array([99.9, 100.0, 100.1]), 100.0)
    assert flags.tolist() == [False, True, True]
    assert noise.above_threshold(np.array([15.0, 25.0]), 20.0).tolist() == [False, True]


def test_functions_accept_arrays_per_measurement():
    e_over_n0 = noise.energy_to_noise(np.array([1e5, 2e5, 4e5]), 1e-3, 0.5)
    sigma = noise.range_rate_sigma_m_s(noise.doppler_sigma_hz(1e-3, e_over_n0), CARRIER_HZ)
    assert sigma.shape == (3,)
    assert np.all(np.diff(sigma) < 0.0)


def test_per_pair_noise_from_the_formulas_gives_a_consistent_estimator(walker, user_pos, basis):
    # The chain only: slant range -> C/N0 -> E/N0 -> standard deviation per pair -> threshold ->
    # noise draw and weights -> estimator against its bound. The signal parameters are made up
    # for the test; they are not a scenario (DEC-17).
    clock = Clock(bias_m=300.0, drift_m_s=0.5, t0_s=0.0)
    clean = simulate(
        walker, user_pos, basis[2], np.arange(0.0, 10.0), carrier_hz=CARRIER_HZ, clock=clock
    )
    slant = np.linalg.norm(clean.sat_pos - user_pos, axis=1)
    c_over_n0 = noise.c_over_n0_at_range(noise.from_db(70.0), 550e3, slant)
    e_over_n0 = noise.energy_to_noise(c_over_n0, 1e-3, 0.1)
    sigma_pr = noise.pseudorange_sigma_m(
        noise.delay_sigma_s(noise.rms_bandwidth_flat(5e6), e_over_n0)
    )
    sigma_rr = noise.range_rate_sigma_m_s(
        noise.doppler_sigma_hz(noise.rms_duration_flat(1e-3), e_over_n0), CARRIER_HZ
    )
    # Farther satellites are noisier, and they are the lower ones.
    far = np.argsort(slant)
    assert np.all(np.diff(sigma_pr[far]) >= 0) and np.all(np.diff(sigma_rr[far]) >= 0)
    assert np.corrcoef(slant, clean.elevation)[0, 1] < -0.9
    assert sigma_pr.max() > 1.5 * sigma_pr.min()

    threshold = float(np.median(e_over_n0))
    keep = noise.above_threshold(e_over_n0, threshold)
    obs = replace(clean, sigma_rr=sigma_rr, sigma_pr=sigma_pr).select(keep)
    assert 0 < obs.n == int(keep.sum()) < clean.n
    assert obs.sigma_pr.max() == sigma_pr[keep].max() < sigma_pr[~keep].min()

    model = {"use_pr": True, "clock_model": ClockModel.CONSISTENT, "t0_s": 0.0}
    truth = true_state(user_pos, clock, use_pr=True, t0_s=0.0)
    cov = np.linalg.inv(
        fisher_information(jacobian(obs, truth, **model), weights(obs, use_pr=True))
    )
    n_runs = 300
    errors, ssr, converged = np.empty((n_runs, 5)), np.empty(n_runs), np.empty(n_runs, bool)
    for i in range(n_runs):
        noisy = add_noise(obs, run_rng(4242, "test/per-pair", "noise", i))
        sol = gauss_newton(measurement_block(noisy, **model), truth)
        errors[i], ssr[i], converged[i] = sol.x - truth, sol.ssr, sol.converged
    c = consistency(errors, cov, ssr=ssr, dof=2 * obs.n - 5, converged=converged)
    assert c.n_not_converged == 0
    assert abs(c.ratio - 1.0) < 5 * c.ratio_se
    assert abs(c.nees_z) < 5 and abs(c.ssr_z) < 5
    assert c.bias_p > 1e-6
