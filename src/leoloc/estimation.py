"""Nonlinear weighted least squares by Gauss-Newton on whitened residuals.

A problem is a function ``fun(x) -> (r, a)``: the whitened residual r = W^(1/2) (h(x) - z) and its
Jacobian a = dr/dx. Residual blocks (measurements, pseudo-measurements) are stacked with ``stack``.

The step solves min ||a dx + r|| from a QR factorisation of the column-scaled Jacobian; normal
equations are never formed. Convergence is tested on ||Q^T r||, which equals sqrt(dx^T a^T a dx):
the length of the Gauss-Newton step measured in the estimator's own standard deviations.
"""

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

import numpy as np

from .fisher import jacobian, measured, predict, weights
from .measurements import ClockModel, Observations

Block = Callable[[np.ndarray], tuple[np.ndarray, np.ndarray]]

COST_SLACK = 1e-10
"""A step may raise the cost by this fraction of max(cost, 1) and still count as no increase.
Near the minimum the predicted decrease is below the rounding error of the cost itself."""


class Status(StrEnum):
    """How a solve ended. Only ``CONVERGED`` is a result; the others are failures."""

    CONVERGED = "converged"
    MAX_ITER = "max_iter"
    """The iteration limit was reached before the step fell below the tolerance."""
    RANK_DEFICIENT = "rank_deficient"
    """The Jacobian has no full column rank at the current point: the state is not identifiable
    from these residuals. No minimum-norm solution is returned in its place."""
    STALLED = "stalled"
    """Step halving found no point with a lower cost."""
    NOT_FINITE = "not_finite"
    """A residual or Jacobian entry is not finite."""


@dataclass(frozen=True)
class Solution:
    """Result of ``gauss_newton``. Every field after ``iterations`` belongs to the point ``x``."""

    x: np.ndarray
    status: Status
    iterations: int
    ssr: float
    """Sum of squared whitened residuals r^T r."""
    n_residuals: int
    r_factor: np.ndarray
    """R of the QR factorisation of the Jacobian with columns divided by ``scale`` (NaN when the
    factorisation was not possible)."""
    scale: np.ndarray
    """Euclidean norms of the Jacobian columns."""
    condition: float
    """2-norm condition number of the column-scaled Jacobian."""

    @property
    def converged(self) -> bool:
        return self.status is Status.CONVERGED

    @property
    def covariance(self) -> np.ndarray:
        """(a^T a)^-1 at ``x``: the covariance of the estimate when the model is correct."""
        r_inv = np.linalg.solve(self.r_factor, np.eye(self.r_factor.shape[1]))
        return (r_inv @ r_inv.T) / np.outer(self.scale, self.scale)


def stack(*blocks: Block) -> Block:
    """One problem whose residual is the concatenation of the residuals of ``blocks``."""

    def fun(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        parts = [block(x) for block in blocks]
        return np.concatenate([r for r, _ in parts]), np.vstack([a for _, a in parts])

    return fun


def _factorise(r: np.ndarray, a: np.ndarray, rcond: float):
    """QR of the column-scaled Jacobian.

    Returns (failure status or None, R, column norms, condition number, Q^T r).
    """
    n_res, n_state = a.shape
    no_r, no_scale = np.full((n_state, n_state), np.nan), np.full(n_state, np.nan)
    if not (np.all(np.isfinite(r)) and np.all(np.isfinite(a))):
        return Status.NOT_FINITE, no_r, no_scale, np.inf, None
    scale = np.linalg.norm(a, axis=0)
    if n_res < n_state or np.any(scale == 0.0):
        return Status.RANK_DEFICIENT, no_r, no_scale, np.inf, None
    q, r_factor = np.linalg.qr(a / scale)
    sv = np.linalg.svd(r_factor, compute_uv=False)
    condition = float(sv[0] / sv[-1]) if sv[-1] > 0.0 else np.inf
    if sv[-1] <= rcond * sv[0]:
        return Status.RANK_DEFICIENT, r_factor, scale, condition, None
    return None, r_factor, scale, condition, q.T @ r


def gauss_newton(
    fun: Block,
    x0: np.ndarray,
    *,
    tol: float = 1e-6,
    max_iter: int = 30,
    rcond: float = 1e-12,
    max_halvings: int = 12,
) -> Solution:
    """Minimise ||r(x)||^2 from the starting point ``x0``.

    ``tol`` bounds ||Q^T r||, the step length in standard deviations of the estimate. ``rcond`` is
    the smallest ratio of singular values of the column-scaled Jacobian that still counts as full
    rank. A step that raises the cost is halved, at most ``max_halvings`` times.
    """
    x = np.array(x0, dtype=float)
    r, a = fun(x)
    ssr = float(r @ r)
    iterations = 0
    while True:
        failure, r_factor, scale, condition, g = _factorise(r, a, rcond)
        here = (ssr, r.size, r_factor, scale, condition)
        if failure is not None:
            return Solution(x, failure, iterations, *here)
        if np.linalg.norm(g) <= tol:
            return Solution(x, Status.CONVERGED, iterations, *here)
        if iterations == max_iter:
            return Solution(x, Status.MAX_ITER, iterations, *here)
        dx = -np.linalg.solve(r_factor, g) / scale
        slack = COST_SLACK * max(ssr, 1.0)
        fraction = 1.0
        for _ in range(max_halvings + 1):
            x_new = x + fraction * dx
            r_new, a_new = fun(x_new)
            ssr_new = float(r_new @ r_new)
            if np.isfinite(ssr_new) and ssr_new <= ssr + slack:
                break
            fraction *= 0.5
        else:
            return Solution(x, Status.STALLED, iterations, *here)
        if np.array_equal(x_new, x):
            # The step is below the floating-point resolution of x: nothing more can be gained.
            return Solution(x, Status.CONVERGED, iterations, *here)
        iterations += 1
        x, r, a, ssr = x_new, r_new, a_new, ssr_new


def measurement_block(
    obs: Observations, *, use_pr: bool, clock_model: ClockModel, t0_s: float
) -> Block:
    """Whitened residuals of the range-rate (and pseudorange) measurements in ``obs``.

    ``t0_s`` is the epoch of the clock bias state: b(t) = b0 + d (t - t0_s) for the consistent
    clock model. It has no default, so that the estimator and the truth cannot disagree silently.
    """
    z = measured(obs, use_pr=use_pr)
    sqrt_w = np.sqrt(weights(obs, use_pr=use_pr))

    def block(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        h = predict(obs, x, use_pr=use_pr, clock_model=clock_model, t0_s=t0_s)
        jac = jacobian(obs, x, use_pr=use_pr, clock_model=clock_model, t0_s=t0_s)
        return (h - z) * sqrt_w, jac * sqrt_w[:, None]

    return block


def radius_block(radius_m: float, sigma_m: float) -> Block:
    """Pseudo-measurement of the geocentric radius |p_u| (the altitude aid of the earlier
    simulation), linearised at the current point. Used only to reproduce the audit numbers."""

    def block(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        radius = float(np.linalg.norm(x[:3]))
        row = np.zeros((1, x.size))
        row[0, :3] = x[:3] / radius / sigma_m
        return np.array([(radius - radius_m) / sigma_m]), row

    return block
