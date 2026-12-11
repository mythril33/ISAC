"""Monte Carlo bookkeeping: independent run streams and consistency statistics.

The acceptance rule that uses these statistics is DEC-14 in docs/thesis-audit/DECISION_LOG.md.
Chi-square values are computed here without scipy: an exact finite sum for small degrees of
freedom and the Wilson-Hilferty cube-root transform for large ones.
"""

import math
from dataclasses import dataclass
from statistics import NormalDist

import numpy as np

from .rng import stream

_NORMAL = NormalDist()
EXACT_DOF_MAX = 100
"""Largest degrees of freedom for which ``chi2_sf`` uses the exact finite sum."""


def run_rng(base_seed: int, row: str, kind: str, run: int) -> np.random.Generator:
    """Generator for one purpose (``kind``, e.g. "noise") in run ``run`` of table row ``row``.

    It depends on these four values only. Run i therefore gives the same numbers whatever the
    number of runs, and two estimators that ask for the same (row, kind, run) see the same data.
    """
    return stream(base_seed, f"{row}/{kind}/{run}")


def chi2_z(x: float, dof: float) -> float:
    """Normal score of a chi-square value (Wilson-Hilferty). Meant for large ``dof``: the quantile
    error is below 1e-4 relative from dof = 100 upwards."""
    v = 2.0 / (9.0 * dof)
    return ((x / dof) ** (1.0 / 3.0) - (1.0 - v)) / math.sqrt(v)


def chi2_sf(x: float, dof: int) -> float:
    """P(X > x) for a chi-square variable with integer ``dof``.

    Exact up to ``EXACT_DOF_MAX`` (finite sum; with erfc for odd dof), Wilson-Hilferty above.
    """
    if x <= 0.0:
        return 1.0
    if dof > EXACT_DOF_MAX:
        return _NORMAL.cdf(-chi2_z(x, dof))
    half = 0.5 * x
    if dof % 2 == 0:
        term = total = 1.0
        for j in range(1, dof // 2):
            term *= half / j
            total += term
        return math.exp(-half) * total
    total = 0.0
    term = math.sqrt(half) / math.gamma(1.5)
    for j in range((dof - 1) // 2):
        total += term
        term *= half / (j + 1.5)
    return math.erfc(math.sqrt(half)) + math.exp(-half) * total


def sidak_level(n_tests: int, alpha: float = 0.05) -> float:
    """Level of each of ``n_tests`` independent tests such that the chance of at least one false
    alarm among them is ``alpha``."""
    return 1.0 - (1.0 - alpha) ** (1.0 / n_tests)


def two_sided_z(level: float) -> float:
    """|z| that a standard normal variable exceeds with probability ``level``."""
    return _NORMAL.inv_cdf(1.0 - 0.5 * level)


@dataclass(frozen=True)
class Consistency:
    """Monte Carlo errors of an estimator compared with a predicted covariance."""

    n_runs: int
    n_not_converged: int
    rmse_m: float
    """Root mean square 3-D position error."""
    bound_m: float
    """sqrt(trace) of the position block of the predicted covariance."""
    ratio: float
    """rmse_m / bound_m."""
    ratio_se: float
    """Standard error of ``ratio`` predicted from the covariance: ratio / sqrt(2 nu N) with
    nu = tr(P)^2 / tr(P^2) of the position block."""
    ratio_se_empirical: float
    """The same standard error from the sample variance of the squared position error (NaN for a
    single run)."""
    nees_mean: float
    nees_dim: int
    nees_z: float
    """Normal score of N * nees_mean against chi-square with N * nees_dim degrees of freedom."""
    ssr_per_dof: float | None
    """Pooled residual sum of squares divided by the residual degrees of freedom (expected 1)."""
    ssr_z: float | None
    bias_m: float
    """Norm of the mean position error."""
    bias_p: float
    """p value of N e^T P^-1 e (e = mean error, full state) against chi-square with nees_dim
    degrees of freedom."""

    def ratio_interval(self, level: float = 0.05) -> tuple[float, float]:
        half = two_sided_z(level) * self.ratio_se
        return self.ratio - half, self.ratio + half


def consistency(
    errors: np.ndarray,
    cov: np.ndarray,
    *,
    position: slice = slice(0, 3),
    ssr: np.ndarray | None = None,
    dof: np.ndarray | int | None = None,
    converged: np.ndarray | None = None,
) -> Consistency:
    """Compare the errors (estimate minus truth, one row per run) with the covariance ``cov``.

    ``ssr`` are the residual sums of squares of the runs and ``dof`` their residual degrees of
    freedom (number of residuals minus number of states). Runs flagged as not converged stay in
    every statistic.
    """
    errors = np.atleast_2d(np.asarray(errors, dtype=float))
    n_runs, dim = errors.shape
    cov_pos = cov[position, position]
    sq = np.sum(errors[:, position] ** 2, axis=1)
    mean_sq = float(sq.mean())
    trace = float(np.trace(cov_pos))
    ratio = math.sqrt(mean_sq / trace)
    nu = trace**2 / float(np.trace(cov_pos @ cov_pos))
    nees = np.einsum("ij,ij->i", errors, np.linalg.solve(cov, errors.T).T)
    mean_error = errors.mean(axis=0)
    spread = float(sq.std(ddof=1)) if n_runs > 1 else math.nan  # undefined for one run
    bias_stat = n_runs * float(mean_error @ np.linalg.solve(cov, mean_error))
    if ssr is None:
        ssr_per_dof = ssr_z = None
    else:
        total_dof = float(np.sum(np.broadcast_to(dof, (n_runs,))))
        ssr_per_dof = float(np.sum(ssr)) / total_dof
        ssr_z = chi2_z(float(np.sum(ssr)), total_dof)
    return Consistency(
        n_runs=n_runs,
        n_not_converged=0 if converged is None else int(np.sum(~np.asarray(converged, bool))),
        rmse_m=math.sqrt(mean_sq),
        bound_m=math.sqrt(trace),
        ratio=ratio,
        ratio_se=ratio / math.sqrt(2.0 * nu * n_runs),
        ratio_se_empirical=ratio * 0.5 * spread / (math.sqrt(n_runs) * mean_sq),
        nees_mean=float(nees.mean()),
        nees_dim=dim,
        nees_z=chi2_z(float(nees.sum()), n_runs * dim),
        ssr_per_dof=ssr_per_dof,
        ssr_z=ssr_z,
        bias_m=float(np.linalg.norm(mean_error[position])),
        bias_p=chi2_sf(bias_stat, dim),
    )


@dataclass(frozen=True)
class Verdict:
    """Pass or fail of one row under DEC-14. ``None`` means the test does not apply to the row."""

    ratio_ok: bool
    converged_ok: bool | None
    nees_ok: bool | None
    ssr_ok: bool | None
    bias_ok: bool | None
    nominal_exceedances: int
    """How many of the consistency tests exceed their own 95 % level (printed, not judged)."""

    @property
    def passed(self) -> bool:
        flags = (self.ratio_ok, self.converged_ok, self.nees_ok, self.ssr_ok, self.bias_ok)
        return all(flag for flag in flags if flag is not None)


def judge(
    c: Consistency,
    *,
    band: tuple[float, float],
    n_tests: int,
    matched: bool = True,
    alpha: float = 0.05,
) -> Verdict:
    """Apply DEC-14 to one row.

    The confidence interval of the ratio must lie inside ``band``. For a matched-model row the
    NEES, residual and mean-error tests are judged at the Sidak level for ``n_tests`` tests (all
    consistency tests of the table), and no run may have failed to converge. For other rows
    (``matched=False``) only the ratio is judged.
    """
    low, high = c.ratio_interval(alpha)
    ratio_ok = band[0] <= low and high <= band[1]
    scores = [c.nees_z] if c.ssr_z is None else [c.nees_z, c.ssr_z]
    nominal = sum(abs(z) > two_sided_z(alpha) for z in scores) + (c.bias_p < alpha)
    if not matched:
        return Verdict(ratio_ok, None, None, None, None, nominal)
    level = sidak_level(n_tests, alpha)
    z_crit = two_sided_z(level)
    return Verdict(
        ratio_ok=ratio_ok,
        converged_ok=c.n_not_converged == 0,
        nees_ok=abs(c.nees_z) <= z_crit,
        ssr_ok=None if c.ssr_z is None else abs(c.ssr_z) <= z_crit,
        bias_ok=c.bias_p >= level,
        nominal_exceedances=int(nominal),
    )
