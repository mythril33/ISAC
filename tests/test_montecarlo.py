import math

import numpy as np
import pytest

from leoloc.montecarlo import (
    EXACT_DOF_MAX,
    chi2_sf,
    chi2_z,
    consistency,
    judge,
    run_rng,
    sidak_level,
    two_sided_z,
)

# Upper-tail points from standard chi-square tables: (dof, x, P(X > x)).
CHI2_TABLE = [
    (1, 3.841, 0.05),
    (2, 5.991, 0.05),
    (3, 7.815, 0.05),
    (4, 9.488, 0.05),
    (5, 0.831, 0.975),
    (5, 12.833, 0.025),
    (10, 3.247, 0.975),
    (10, 20.483, 0.025),
    (100, 74.222, 0.975),
    (100, 129.561, 0.025),
]


@pytest.mark.parametrize(("dof", "x", "tail"), CHI2_TABLE)
def test_chi2_tail_matches_the_tables(dof, x, tail):
    assert chi2_sf(x, dof) == pytest.approx(tail, abs=2e-4)


def test_chi2_tail_of_two_degrees_is_the_exponential():
    for x in (0.1, 2.0, 30.0):
        assert chi2_sf(x, 2) == pytest.approx(math.exp(-0.5 * x), rel=1e-13)
    assert chi2_sf(0.0, 7) == 1.0
    assert chi2_sf(-1.0, 7) == 1.0


def test_chi2_tail_is_continuous_where_the_method_changes():
    # The exact sum and the Wilson-Hilferty transform must agree near the switch-over.
    for x in (80.0, 100.0, 125.0, 140.0):
        exact = chi2_sf(x, EXACT_DOF_MAX)
        approximate = 0.5 * math.erfc(chi2_z(x, EXACT_DOF_MAX) / math.sqrt(2.0))
        assert approximate == pytest.approx(exact, abs=5e-4)


def test_normal_score_matches_the_tables_at_large_dof():
    assert chi2_z(1089.531, 1000) == pytest.approx(1.959964, abs=2e-3)
    assert chi2_z(914.257, 1000) == pytest.approx(-1.959964, abs=2e-3)
    assert chi2_sf(1089.531, 1000) == pytest.approx(0.025, abs=2e-4)


def test_sidak_level_and_normal_quantile():
    assert two_sided_z(0.05) == pytest.approx(1.959964, abs=1e-6)
    for n in (1, 12, 36):
        assert (1.0 - sidak_level(n)) ** n == pytest.approx(0.95, rel=1e-12)
    assert sidak_level(1) == pytest.approx(0.05)
    assert two_sided_z(sidak_level(36)) > two_sided_z(sidak_level(12)) > two_sided_z(0.05)


def test_run_streams_depend_only_on_seed_row_kind_and_run():
    def first(seed, row, kind, run):
        return run_rng(seed, row, kind, run).normal(size=4)

    np.testing.assert_array_equal(first(7, "A", "noise", 3), first(7, "A", "noise", 3))
    others = [
        (8, "A", "noise", 3),
        (7, "B", "noise", 3),
        (7, "A", "start", 3),
        (7, "A", "noise", 4),
    ]
    for other in others:
        assert not np.array_equal(first(7, "A", "noise", 3), first(*other))


# ------------------------------------------------------------------------------------------------
# consistency and judge on synthetic data with a known answer
# ------------------------------------------------------------------------------------------------

N_RUNS, DIM, RESIDUAL_DOF, N_TESTS = 4000, 5, 100, 36
BAND = (0.95, 1.05)


@pytest.fixture(scope="module")
def synthetic():
    rng = np.random.default_rng(2026)
    root = rng.normal(size=(DIM, DIM)) * np.array([1.0, 0.3, 2.0, 50.0, 0.01])[:, None]
    cov = root @ root.T
    errors = rng.normal(size=(N_RUNS, DIM)) @ root.T
    ssr = rng.chisquare(RESIDUAL_DOF, size=N_RUNS)
    return cov, errors, ssr


def test_consistent_errors_pass(synthetic):
    cov, errors, ssr = synthetic
    c = consistency(errors, cov, ssr=ssr, dof=RESIDUAL_DOF, converged=np.ones(N_RUNS, bool))
    assert (c.n_runs, c.n_not_converged, c.nees_dim) == (N_RUNS, 0, DIM)
    assert c.bound_m == pytest.approx(math.sqrt(np.trace(cov[:3, :3])))
    assert c.rmse_m == pytest.approx(c.ratio * c.bound_m)
    assert abs(c.ratio - 1.0) < 3.0 * c.ratio_se
    assert c.ratio_se_empirical == pytest.approx(c.ratio_se, rel=0.1)
    assert abs(c.nees_mean - DIM) < 3.0 * math.sqrt(2.0 * DIM / N_RUNS)
    assert abs(c.nees_z) < 3.0 and abs(c.ssr_z) < 3.0
    assert c.ssr_per_dof == pytest.approx(1.0, abs=0.01)
    assert c.bias_p > 1e-3
    low, high = c.ratio_interval()
    assert high - low == pytest.approx(2.0 * 1.959964 * c.ratio_se, rel=1e-6)
    verdict = judge(c, band=BAND, n_tests=N_TESTS)
    assert verdict.passed
    assert (verdict.ratio_ok, verdict.converged_ok, verdict.nees_ok) == (True, True, True)
    assert (verdict.ssr_ok, verdict.bias_ok) == (True, True)


def test_predicted_standard_error_of_the_ratio_is_right(synthetic):
    cov, _, _ = synthetic
    rng = np.random.default_rng(5)
    root = np.linalg.cholesky(cov)
    batches = rng.normal(size=(600, 400, DIM)) @ root.T
    ratios = [consistency(batch, cov).ratio for batch in batches]
    predicted = consistency(batches[0], cov).ratio_se / consistency(batches[0], cov).ratio
    assert np.std(ratios, ddof=1) == pytest.approx(predicted, rel=0.1)


def test_ten_percent_larger_errors_fail_on_the_ratio(synthetic):
    cov, errors, _ = synthetic
    verdict = judge(consistency(1.1 * errors, cov), band=BAND, n_tests=N_TESTS)
    assert not verdict.ratio_ok and not verdict.nees_ok and not verdict.passed
    assert verdict.ssr_ok is None


def test_three_percent_larger_errors_pass_the_ratio_but_fail_nees(synthetic):
    cov, errors, _ = synthetic
    c = consistency(1.03 * errors, cov)
    verdict = judge(c, band=BAND, n_tests=N_TESTS)
    assert verdict.ratio_ok and not verdict.nees_ok and not verdict.passed
    assert verdict.nominal_exceedances >= 1
    # Only the ratio is judged for a row that is not a matched-model row.
    loose = judge(c, band=BAND, n_tests=N_TESTS, matched=False)
    assert loose.passed and loose.nees_ok is None and loose.converged_ok is None


def test_three_percent_smaller_errors_fail_nees_too(synthetic):
    # The NEES test is two-sided: an estimator that looks better than its covariance fails.
    cov, errors, _ = synthetic
    c = consistency(0.97 * errors, cov)
    verdict = judge(c, band=BAND, n_tests=N_TESTS)
    assert c.nees_z < -4
    assert verdict.ratio_ok and not verdict.nees_ok and not verdict.passed


def test_the_mean_error_test_has_one_degree_of_freedom_per_state(synthetic):
    # A mean error whose statistic N m^T P^-1 m is 11.0705, the 95 % point of chi-square with
    # five degrees of freedom (with three degrees the tail would be 0.012).
    cov, errors, _ = synthetic
    offset = np.sqrt(np.diag(cov))
    offset *= math.sqrt(11.0705 / (N_RUNS * offset @ np.linalg.solve(cov, offset)))
    c = consistency(errors - errors.mean(axis=0) + offset, cov)
    assert c.bias_p == pytest.approx(0.05, rel=1e-3)
    assert c.bias_m == pytest.approx(np.linalg.norm(offset[:3]), rel=1e-9)


def test_a_small_common_offset_fails_the_mean_error_test(synthetic):
    cov, errors, _ = synthetic
    offset = 0.1 * np.sqrt(np.diag(cov))
    c = consistency(errors + offset, cov)
    verdict = judge(c, band=BAND, n_tests=N_TESTS)
    assert verdict.ratio_ok and not verdict.bias_ok and not verdict.passed
    assert c.bias_m == pytest.approx(np.linalg.norm(offset[:3]), rel=0.2)


def test_wrong_weights_fail_the_residual_test(synthetic):
    cov, errors, ssr = synthetic
    c = consistency(errors, cov, ssr=1.05 * ssr, dof=np.full(N_RUNS, RESIDUAL_DOF))
    verdict = judge(c, band=BAND, n_tests=N_TESTS)
    assert c.ssr_per_dof == pytest.approx(1.05, abs=0.01)
    assert verdict.ratio_ok and verdict.nees_ok and not verdict.ssr_ok and not verdict.passed


def test_a_run_that_did_not_converge_fails_a_matched_row_and_is_not_dropped(synthetic):
    cov, errors, _ = synthetic
    flags = np.ones(N_RUNS, bool)
    flags[17] = False
    with_flag, without = consistency(errors, cov, converged=flags), consistency(errors, cov)
    assert with_flag.n_not_converged == 1
    assert with_flag.rmse_m == without.rmse_m and with_flag.nees_mean == without.nees_mean
    verdict = judge(with_flag, band=BAND, n_tests=N_TESTS)
    assert verdict.ratio_ok and not verdict.converged_ok and not verdict.passed


def test_an_interval_that_crosses_the_band_fails_even_if_the_ratio_is_inside(synthetic):
    cov, errors, _ = synthetic
    few = errors[:200]
    few = few / consistency(few, cov).ratio  # the ratio of these 200 runs is now exactly 1
    c = consistency(few, cov)
    low, high = c.ratio_interval()
    assert c.ratio == pytest.approx(1.0, rel=1e-12)
    assert low < BAND[0] and high > BAND[1]
    assert not judge(c, band=BAND, n_tests=N_TESTS, matched=False).passed


def test_a_single_run_has_no_empirical_standard_error():
    c = consistency(np.array([[1.0, 2.0, 2.0]]), np.eye(3))
    assert c.n_runs == 1
    assert c.rmse_m == pytest.approx(3.0)
    assert np.isnan(c.ratio_se_empirical)
    assert np.isfinite(c.ratio_se)
