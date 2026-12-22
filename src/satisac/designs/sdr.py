"""Convex designs for an ideal (linear) amplifier by semidefinite relaxation.

Problem (sensing form), for SINR targets ``gamma_k`` and unit noise power:

    maximise    min_t a_t^H R a_t
    subject to  (1 + 1/gamma_k) h_k^H W_k h_k - h_k^H R h_k >= 1      for every user k,
                R = sum_k W_k + W_s,   W_k >= 0,   W_s >= 0,
                tr(R) <= p_total            (``power="total"``, design D0)   or
                [R]_nn <= p_elem for all n  (``power="per_element"``, design D1).

The rank constraints ``rank(W_k) = 1`` are dropped. They can always be restored without changing
any constraint or the objective: ``w_k = W_k h_k / sqrt(h_k^H W_k h_k)`` and
``W_s' = R - sum_k w_k w_k^H`` (positive semidefinite by the Cauchy-Schwarz inequality), so the
relaxation is tight and the value is the global optimum of the beamforming problem.
"""

import time

import cvxpy as cp
import numpy as np

from ..scenario import Scenario
from .common import DesignResult, sensing_factor


def _reduction_basis(scn: Scenario) -> np.ndarray:
    """Orthonormal basis of span{h_k, a_t}; under total power an optimal R lies in it."""
    vecs = np.concatenate([scn.hh.conj(), scn.a_target], axis=0).T  # (N, K + T)
    u, s, _ = np.linalg.svd(vecs, full_matrices=False)
    return u[:, s > 1e-10 * s[0]]


def solve_sdr(
    scn: Scenario,
    gamma,
    power: str = "per_element",
    p_elem: float = 1.0,
    p_total: float | None = None,
    solver: str = "SCS",
    eps: float = 1e-7,
    max_iters: int = 50_000,
    rank_tol: float = 1e-6,
) -> DesignResult:
    """Globally optimal linear-amplifier design; see the module docstring."""
    gamma = np.broadcast_to(np.asarray(gamma, dtype=float), (scn.k,))
    if power == "total":
        basis = _reduction_basis(scn)
        budget = scn.n * p_elem if p_total is None else p_total
    elif power == "per_element":
        basis = np.eye(scn.n, dtype=complex)
        budget = scn.n * p_elem
    else:
        raise ValueError("power must be 'total' or 'per_element'")
    r_dim = basis.shape[1]
    hh = scn.hh @ basis  # rows h_k^H U
    at = scn.a_target.conj() @ basis  # rows a_t^H U
    scale = budget * scn.n  # largest possible illumination: keeps the objective O(1)

    w_users = [cp.Variable((r_dim, r_dim), hermitian=True) for _ in range(scn.k)]
    w_sense = cp.Variable((r_dim, r_dim), hermitian=True)
    r = sum(w_users) + w_sense
    tau = cp.Variable()
    cons = [w >> 0 for w in w_users] + [w_sense >> 0]
    for k in range(scn.k):
        q = np.outer(hh[k].conj(), hh[k])  # h h^H in the reduced basis
        own = cp.real(cp.trace(q @ w_users[k]))
        total = cp.real(cp.trace(q @ r))
        cons.append((1.0 + 1.0 / gamma[k]) * own - total >= 1.0)
    for t in range(scn.t):
        q = np.outer(at[t].conj(), at[t])
        cons.append(cp.real(cp.trace(q @ r)) / scale >= tau)
    if power == "total":
        cons.append(cp.real(cp.trace(r)) <= budget)
    else:
        cons.append(cp.real(cp.diag(r)) <= p_elem)
    problem = cp.Problem(cp.Maximize(tau), cons)
    start = time.perf_counter()
    kwargs = {"eps": eps, "max_iters": max_iters} if solver == "SCS" else {}
    try:
        problem.solve(solver=solver, **kwargs)
    except cp.error.SolverError as err:  # pragma: no cover - solver breakdown
        return DesignResult(f"sdr-{power}", None, False, float("nan"), {"status": str(err)})
    info = {
        "status": problem.status,
        "solver": solver,
        "seconds": time.perf_counter() - start,
        "dimension": r_dim,
        "power": power,
        "budget": budget,
    }
    if problem.status not in ("optimal", "optimal_inaccurate") or w_sense.value is None:
        return DesignResult(f"sdr-{power}", None, False, float("nan"), info)

    # Rank-one user beamformers and the remaining sensing covariance, back in the full space.
    cols = []
    r_val = sum(w.value for w in w_users) + w_sense.value
    rest = r_val.copy()
    for k in range(scn.k):
        hk = hh[k].conj()  # h_k in the reduced basis
        wk = w_users[k].value @ hk
        wk = wk / np.sqrt(np.real(hk.conj() @ wk))
        rest = rest - np.outer(wk, wk.conj())
        cols.append(basis @ wk)
    f = sensing_factor(rest, rel_tol=rank_tol)
    w = np.concatenate([np.stack(cols, axis=1), basis @ f], axis=1)
    info["sensing_rank"] = f.shape[1]
    info["user_rank_ratio"] = [
        float(np.linalg.eigvalsh(wk.value)[-2] / np.linalg.eigvalsh(wk.value)[-1])
        if r_dim > 1
        else 0.0
        for wk in w_users
    ]
    return DesignResult(f"sdr-{power}", w, True, float(tau.value) * scale, info)


def max_min_sinr_sdr(
    scn: Scenario,
    power: str = "per_element",
    p_elem: float = 1.0,
    lo: float = 1e-3,
    hi: float | None = None,
    rel_tol: float = 1e-3,
    **kwargs,
) -> float:
    """Largest common SINR target that is feasible (bisection on the feasibility of the SDP)."""
    if hi is None:
        hi = float(np.max(scn.user_gain) * scn.n**2 * p_elem)  # single-user bound
    if not solve_sdr(scn, lo, power, p_elem, **kwargs).feasible:
        return 0.0
    while hi / lo > 1.0 + rel_tol:
        mid = np.sqrt(lo * hi)
        if solve_sdr(scn, mid, power, p_elem, **kwargs).feasible:
            lo = mid
        else:
            hi = mid
    return lo
