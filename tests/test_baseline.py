"""The audit's Monte Carlo recipe (legacy) and the rows of the M2 baseline report.

The full tables are produced by scripts/baseline_m2.py. Here: three audit rows pinned digit for
digit on the audit's own streams, deterministic checks of the first-order predictions, and short
Monte Carlo rows whose thresholds come from the null distribution (|z| < 5), not from observed
values.
"""

import numpy as np
import pytest

from leoloc import baseline, legacy
from leoloc.baseline import Kind, Row, run
from leoloc.estimation import gauss_newton, measurement_block
from leoloc.fisher import (
    along_track_design,
    blind_covariance,
    fisher_information,
    jacobian,
    linear_response,
    true_state,
    weights,
)
from leoloc.measurements import Clock, ClockModel, add_noise, simulate
from leoloc.montecarlo import judge, run_rng

TEST_SEED = 4242
"""Not the acceptance seed of DEC-14."""


# --- the audit's rows, on the audit's streams ---------------------------------------------------


def test_audit_row_p5_doppler_and_delay_is_reproduced_digit_for_digit():
    a = legacy.audit_monte_carlo(10, 400, seed=10, use_pr=True)
    assert a.converged.all()
    assert f"{a.rmse_m:.3f}" == "0.830"
    assert f"{a.bound_m.mean():.3f}" == "0.793"
    assert f"{a.nees.mean():.2f}" == "5.47"
    assert f"{a.bias_m:.3f}" == "0.035"


def test_audit_row_p6_blind_doppler_is_reproduced_digit_for_digit():
    a = legacy.audit_monte_carlo(10, 300, seed=20, use_pr=False, eph_m=100.0)
    assert a.converged.all()
    assert f"{a.rmse_m:.1f}" == "92.2"


def test_audit_row_p6b_uses_the_doppler_noise_it_is_given():
    kw = {"use_pr": False, "sigma_fd_hz": 100.0}
    without = legacy.audit_monte_carlo(60, 200, seed=31, **kw)
    with_error = legacy.audit_monte_carlo(60, 200, seed=30, eph_m=100.0, **kw)
    assert (f"{without.rmse_m:.2f}", f"{without.bound_m.mean():.2f}") == ("37.59", "38.87")
    assert f"{with_error.rmse_m:.1f}" == "86.4"


def test_audit_row_p6c_uses_the_carrier_it_is_given():
    kw = {"use_pr": False, "carrier_hz": 2e9}
    without = legacy.audit_monte_carlo(60, 200, seed=40, **kw)
    assert (f"{without.rmse_m:.2f}", f"{without.bound_m.mean():.2f}") == ("2.75", "2.74")


@pytest.mark.parametrize(("window_s", "printed"), [(10, ("0.85", "0.86")), (300, ("0.15", "3.28"))])
def test_audit_row_p7_clock_probe_is_reproduced_digit_for_digit(window_s, printed):
    as_is, consistent_truth = legacy.audit_clock_probe(window_s)
    assert (f"{as_is:.2f}", f"{consistent_truth:.2f}") == printed


def test_audit_run_draws_the_same_amount_whatever_is_used():
    # The orbit error is drawn even when it is zero, and the pseudorange noise even when the
    # pseudoranges are not used: the streams of all audit rows stay aligned.
    a, b = np.random.default_rng(3), np.random.default_rng(3)
    legacy.audit_run(10, a, use_pr=False, eph_m=0.0)
    legacy.audit_run(10, b, use_pr=True, eph_m=100.0)
    assert a.normal() == b.normal()


def test_audit_run_started_at_the_truth_draws_no_initial_guess():
    a, b = np.random.default_rng(3), np.random.default_rng(3)
    _, x0 = legacy.audit_run(10, a, use_pr=True, start_at_truth=True)
    legacy.audit_run(10, b, use_pr=True)
    np.testing.assert_array_equal(x0, legacy.true_state(use_pr=True))
    b_next = b.normal()
    assert a.normal(size=4)[3] == b_next  # b drew three more numbers: the initial guess


def test_audit_run_draws_in_the_order_of_the_audit_scripts():
    obs, x0 = legacy.audit_run(10, np.random.default_rng(3), use_pr=True, eph_m=100.0)
    # The same stream by hand: orbit errors, range-rate noise, pseudorange noise, initial guess.
    rng = np.random.default_rng(3)
    shift = rng.normal(0.0, 100.0, legacy.WALKER.n_sats)
    clean = legacy.observations(10, along_track_m=shift)
    np.testing.assert_array_equal(obs.z_rr, clean.z_rr + rng.normal(0.0, clean.sigma_rr, clean.n))
    np.testing.assert_array_equal(obs.z_pr, clean.z_pr + rng.normal(0.0, clean.sigma_pr, clean.n))
    np.testing.assert_array_equal(x0[:3], legacy.user_pos() + rng.normal(0.0, 10e3, 3))
    assert np.all(x0[3:] == 0.0)


# --- first-order predictions, without noise -----------------------------------------------------


def test_linear_response_inverts_a_change_that_the_model_can_explain():
    rng = np.random.default_rng(0)
    h, w = rng.normal(size=(40, 4)), rng.uniform(0.5, 2.0, 40)
    dx = np.array([1.0, -2.0, 0.5, 3.0])
    np.testing.assert_allclose(linear_response(h, w, h @ dx), dx, rtol=1e-12)
    columns = rng.normal(size=(40, 3))
    matrix = linear_response(h, w, columns)
    assert matrix.shape == (4, 3)
    for j in range(3):
        np.testing.assert_allclose(matrix[:, j], linear_response(h, w, columns[:, j]), rtol=1e-12)
    # The weights matter: with other weights the response to an unexplained change differs.
    assert not np.allclose(matrix, linear_response(h, np.ones(40), columns))


def test_blind_covariance_is_the_covariance_of_the_weighted_least_squares_estimate():
    # Another route to the same matrix: the estimator is linear, x = G z with G the weighted
    # pseudo-inverse, and the measurement covariance is the noise plus the nuisance term.
    rng = np.random.default_rng(1)
    h, w = rng.normal(size=(30, 4)), rng.uniform(0.5, 2.0, 30)
    design, cov_eta = rng.normal(size=(30, 2)), np.array([[4.0, 1.0], [1.0, 9.0]])
    g = np.linalg.pinv(np.sqrt(w)[:, None] * h) * np.sqrt(w)
    cov_z = np.diag(1.0 / w) + design @ cov_eta @ design.T
    np.testing.assert_allclose(blind_covariance(h, w, design, cov_eta), g @ cov_z @ g.T, rtol=1e-10)
    assert np.trace(blind_covariance(h, w, design, cov_eta)) > np.trace(
        np.linalg.inv(fisher_information(h, w))
    )


@pytest.mark.parametrize("use_pr", [False, True])
def test_one_displaced_satellite_moves_the_estimate_as_the_gain_column_says(use_pr):
    # Nonlinear truth: the measurements come from the displaced orbit. The estimator ignores the
    # displacement. A sign error in the design matrix would not show in a covariance; it does here.
    user, up = legacy.user_pos(), legacy.basis()[2]
    clock = Clock(bias_m=300.0, drift_m_s=0.5, t0_s=0.0)
    t = legacy.epochs(60)
    kw = {"carrier_hz": legacy.CARRIER_HZ, "mask_deg": legacy.MASK_DEG, "clock": clock}
    clean = simulate(legacy.WALKER, user, up, t, **kw)
    truth = true_state(user, clock, use_pr=use_pr, t0_s=0.0)
    model = {"use_pr": use_pr, "clock_model": ClockModel.CONSISTENT, "t0_s": 0.0}
    h, w = jacobian(clean, truth, **model), weights(clean, use_pr=use_pr)
    design, sats = along_track_design(clean, legacy.WALKER, user, use_pr=use_pr)
    gain = linear_response(h, w, design)
    j = int(np.argmax(np.linalg.norm(gain[:3], axis=0)))
    shift = np.zeros(legacy.WALKER.n_sats)
    shift[sats[j]] = 100.0
    displaced = simulate(legacy.WALKER, user, up, t, along_track_m=shift, **kw)
    sol = gauss_newton(measurement_block(displaced, **model), truth)
    assert sol.converged
    error, predicted = sol.x - truth, 100.0 * gain[:, j]
    assert np.linalg.norm(predicted[:3]) > 1.0
    assert np.linalg.norm(error - predicted) < 1e-3 * np.linalg.norm(predicted)


def test_constant_bias_estimator_is_biased_as_the_closed_form_says():
    r = run(Row("test/mismatch", Kind.MISMATCH, 300, True, 2), base_seed=TEST_SEED)
    # 3.27 m at 300 s and 0.5 m/s: the bias behind the audit's P7 value of 3.28 m.
    assert r.offset_m == pytest.approx(3.268, abs=2e-3)
    assert r.offset_rel_diff < 1e-4
    assert r.offset_m > 20 * r.matched_bound_m


def test_the_bias_of_the_constant_bias_estimator_grows_with_the_drift():
    small = run(Row("test/mismatch", Kind.MISMATCH, 60, True, 2), base_seed=TEST_SEED)
    large = run(
        Row("test/mismatch", Kind.MISMATCH, 60, True, 2, drift_m_s=30.0), base_seed=TEST_SEED
    )
    assert large.offset_m == pytest.approx(60.0 * small.offset_m, rel=1e-2)


def test_matched_consistent_model_does_not_depend_on_the_drift():
    # Same row name, so the same noise and initial guesses; only the true drift differs.
    rows = [Row("test/invariance", Kind.MATCHED, 60, True, 5, drift_m_s=d) for d in (0.5, 300.0)]
    a, b = (run(row, base_seed=TEST_SEED) for row in rows)
    assert a.stats.rmse_m == pytest.approx(b.stats.rmse_m, rel=1e-6)
    assert a.stats.nees_mean == pytest.approx(b.stats.nees_mean, rel=1e-5)
    assert a.stats.ssr_per_dof == pytest.approx(b.stats.ssr_per_dof, rel=1e-9)


# --- short Monte Carlo rows ---------------------------------------------------------------------


def test_a_matched_row_is_the_documented_recipe():
    # One run, repeated here by hand: streams "noise" and "start", consistent clock with the
    # bias epoch at zero, clock states started at zero, no altitude aid.
    row = Row("test/recipe", Kind.MATCHED, 10, True, 1)
    r = run(row, base_seed=TEST_SEED)
    user = legacy.user_pos()
    clean = simulate(
        legacy.WALKER,
        user,
        legacy.basis()[2],
        legacy.epochs(10),
        carrier_hz=legacy.CARRIER_HZ,
        mask_deg=legacy.MASK_DEG,
        clock=Clock(bias_m=300.0, drift_m_s=0.5, t0_s=0.0),
    )
    obs = add_noise(clean, run_rng(TEST_SEED, row.name, "noise", 0))
    x0 = np.zeros(5)
    x0[:3] = user + run_rng(TEST_SEED, row.name, "start", 0).normal(0.0, 10e3, 3)
    block = measurement_block(obs, use_pr=True, clock_model=ClockModel.CONSISTENT, t0_s=0.0)
    sol = gauss_newton(block, x0)
    error = sol.x - np.r_[user, 0.5, 300.0]
    assert r.n_pairs == clean.n == 174
    assert r.stats.rmse_m == pytest.approx(np.linalg.norm(error[:3]), rel=1e-12)
    assert r.stats.ssr_per_dof == pytest.approx(sol.ssr / (2 * clean.n - 5), rel=1e-12)
    assert r.stats.nees_mean == pytest.approx(
        error @ np.linalg.solve(sol.covariance, error), rel=1e-3
    )
    assert r.max_iterations == sol.iterations


def test_a_row_uses_its_own_doppler_noise():
    quiet = run(Row("test/noise", Kind.MATCHED, 10, False, 2), base_seed=TEST_SEED)
    loud = run(Row("test/noise", Kind.MATCHED, 10, False, 2, sigma_fd_hz=10.0), base_seed=TEST_SEED)
    # Doppler only: the bound is proportional to the Doppler noise.
    assert loud.matched_bound_m == pytest.approx(10.0 * quiet.matched_bound_m, rel=1e-9)
    assert loud.stats.rmse_m == pytest.approx(10.0 * quiet.stats.rmse_m, rel=1e-3)


def test_rows_with_the_same_name_and_seed_give_the_same_result():
    row = Row("test/repeat", Kind.MATCHED, 10, False, 20)
    a, b = run(row, base_seed=TEST_SEED), run(row, base_seed=TEST_SEED)
    assert a.stats == b.stats
    other = run(Row("test/other", Kind.MATCHED, 10, False, 20), base_seed=TEST_SEED)
    assert other.stats.rmse_m != a.stats.rmse_m


@pytest.mark.parametrize("use_pr", [False, True])
def test_a_matched_row_is_consistent_with_its_bound(use_pr):
    r = run(Row("test/matched", Kind.MATCHED, 10, use_pr, 400), base_seed=TEST_SEED)
    s = r.stats
    assert s.n_not_converged == 0
    assert s.nees_dim == (5 if use_pr else 4)
    assert abs(s.ratio - 1.0) < 5 * s.ratio_se
    assert abs(s.nees_z) < 5
    assert abs(s.ssr_z) < 5
    assert s.bias_p > 1e-6
    assert r.matched_bound_m == pytest.approx(s.bound_m, rel=1e-12)
    assert r.rmse_total_m == pytest.approx(s.rmse_m, rel=1e-12)


def test_a_blind_row_follows_the_first_order_covariance():
    # 1600 runs: enough for the NEES test to tell a covariance that is 20 % too large.
    r = run(Row("test/blind", Kind.BLIND, 10, False, 1600, eph_m=100.0), base_seed=TEST_SEED)
    s = r.stats
    assert s.n_not_converged == 0
    assert s.ssr_per_dof is None
    assert abs(s.ratio - 1.0) < 5 * s.ratio_se + 0.05  # 0.05: room for the second-order terms
    assert abs(s.nees_z) < 5
    assert s.bias_p > 1e-6
    # The orbit error dominates: the error is far above the bound without it.
    assert s.bound_m > 20 * r.matched_bound_m


def test_the_orbit_errors_of_a_blind_row_depend_on_its_name_and_on_the_seed():
    # Almost no measurement noise: the position error is the response to the orbit errors alone,
    # so two rows with the same orbit draws would have the same error.
    def rmse(name, seed):
        row = Row(name, Kind.BLIND, 10, False, 5, eph_m=100.0, sigma_fd_hz=1e-6)
        return run(row, base_seed=seed).stats.rmse_m

    here = rmse("test/orbit", TEST_SEED)
    assert here == pytest.approx(rmse("test/orbit", TEST_SEED), rel=1e-12)
    assert abs(rmse("test/orbit-2", TEST_SEED) - here) > 1e-3 * here
    assert abs(rmse("test/orbit", TEST_SEED + 1) - here) > 1e-3 * here


@pytest.mark.parametrize("window_s", [60, 300])
def test_a_mismatch_row_scatters_around_its_noise_free_estimate(window_s):
    row = Row("test/scatter", Kind.MISMATCH, window_s, True, 400, drift_m_s=30.0)
    r = run(row, base_seed=TEST_SEED)
    s = r.stats
    assert s.n_not_converged == 0
    assert abs(s.ratio - 1.0) < 5 * s.ratio_se
    assert abs(s.nees_z) < 5
    assert r.mean_error_m == pytest.approx(r.offset_m, abs=5 * s.bound_m / np.sqrt(400))
    assert r.rmse_total_m == pytest.approx(np.hypot(r.offset_m, s.rmse_m), rel=0.02)


def test_a_mismatch_row_reports_the_bound_of_the_consistent_model():
    r = run(Row("test/bounds", Kind.MISMATCH, 300, True, 2), base_seed=TEST_SEED)
    matched = run(Row("test/bounds", Kind.MATCHED, 300, True, 2), base_seed=TEST_SEED)
    assert r.matched_bound_m == pytest.approx(matched.stats.bound_m, rel=1e-12)
    # The constant-bias model has its own, larger bound: 0.144 m against 0.141 m at 300 s.
    assert f"{r.matched_bound_m:.3f}" == "0.141"
    assert f"{r.stats.bound_m:.3f}" == "0.144"


def test_a_run_that_does_not_converge_is_counted_and_fails_the_row(monkeypatch):
    def one_step(fun, x0):
        return gauss_newton(fun, x0, max_iter=1)

    monkeypatch.setattr(baseline, "gauss_newton", one_step)
    r = run(Row("test/stopped", Kind.MATCHED, 10, True, 3), base_seed=TEST_SEED)
    assert (r.stats.n_runs, r.stats.n_not_converged) == (3, 3)
    assert r.max_iterations == 1
    assert np.isfinite(r.stats.rmse_m)
    verdict = judge(r.stats, band=(0.0, np.inf), n_tests=1)
    assert verdict.converged_ok is False and not verdict.passed
