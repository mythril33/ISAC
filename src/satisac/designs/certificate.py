"""Optimality certificate for the ideal-amplifier designs D0 and D1, without a semidefinite solver.

Primal (gain units, noise power one):

    maximise    tau
    subject to  a_t^H R a_t >= tau                                             (nu_t >= 0)
                h_k^H R_k h_k / gamma_k - sum_{j != k} h_k^H R_j h_k - h_k^H R_s h_k >= 1
                                                                           (lambda_k >= 0)
                [R]_nn <= p   (per element; mu_n >= 0)    or    tr(R) <= n p   (total; mu >= 0)
                R = sum_k R_k + R_s,   R_k >= 0,   R_s >= 0.

Dual:

    minimise    p sum_n mu_n - sum_k lambda_k
    subject to  sum_t nu_t = 1,
                M_k = D(mu) - A(nu) - (lambda_k / gamma_k) h_k h_k^H
                      + sum_{j != k} lambda_j h_j h_j^H >= 0,
                M_s = D(mu) - A(nu) + sum_j lambda_j h_j h_j^H >= 0,

with ``A(nu) = sum_t nu_t a_t a_t^H`` and ``D(mu) = diag(mu)`` (``mu I`` for total power). At an
optimum ``M_k w_k = 0`` and ``M_s W_s = 0``. Multipliers are fitted to these equations for a given
primal solution by non-negative least squares, then shifted by the most negative eigenvalue so
that they are dual feasible. Weak duality makes the resulting dual value an upper bound on the
optimum whatever the quality of the fit; a good fit makes it tight.
"""

import numpy as np
from scipy.optimize import nnls

from ..scenario import Scenario


def dual_bound(
    scn: Scenario, w: np.ndarray, gamma, hardware: str = "per_element", p_elem: float = 1.0
):
    """Upper bound on the optimal illumination of D0/D1 from a (near-)optimal precoder ``w``.

    Returns ``(bound, info)``; ``info`` holds the multipliers and the shift that was needed.
    """
    if hardware not in ("per_element", "total"):
        raise ValueError("hardware must be 'per_element' or 'total'")
    n, k_users, n_t = scn.n, scn.k, scn.t
    gamma = np.broadcast_to(np.asarray(gamma, dtype=float), (k_users,))
    h = scn.hh.conj()  # rows h_k
    a = scn.a_target  # rows a_t
    n_mu = n if hardware == "per_element" else 1
    n_unknown = n_mu + k_users + n_t
    rows, rhs = [], []
    for c in range(w.shape[1]):
        col = w[:, c]
        block = np.zeros((n, n_unknown), dtype=complex)
        if hardware == "per_element":
            block[np.arange(n), np.arange(n)] = col
        else:
            block[:, 0] = col
        for j in range(k_users):
            coef = -1.0 / gamma[j] if c == j else 1.0
            block[:, n_mu + j] = coef * h[j] * (h[j].conj() @ col)
        for t in range(n_t):
            block[:, n_mu + k_users + t] = -a[t] * (a[t].conj() @ col)
        rows += [block.real, block.imag]
        rhs += [np.zeros(n), np.zeros(n)]
    # normalisation sum(nu) = 1, weighted so that it is met closely
    weight = 1e3 * max(1.0, float(np.abs(w).max()) * n)
    norm = np.zeros((1, n_unknown))
    norm[0, n_mu + k_users :] = weight
    rows.append(norm)
    rhs.append(np.array([weight]))
    theta, _ = nnls(np.concatenate(rows), np.concatenate(rhs), maxiter=50 * n_unknown)
    mu, lam, nu = theta[:n_mu], theta[n_mu : n_mu + k_users], theta[n_mu + k_users :]
    nu = nu / nu.sum()

    d_mu = np.diag(mu) if hardware == "per_element" else mu[0] * np.eye(n)
    base = d_mu - (a.T * nu) @ a.conj() + (h.T * lam) @ h.conj()  # M_s
    shift = max(0.0, -float(np.linalg.eigvalsh(base)[0]))
    for j in range(k_users):
        m_j = base - lam[j] * (1.0 + 1.0 / gamma[j]) * np.outer(h[j], h[j].conj())
        shift = max(shift, -float(np.linalg.eigvalsh(m_j)[0]))
    bound = p_elem * (mu.sum() * (n / n_mu) + n * shift) - lam.sum()
    return float(bound), {"mu": mu, "lambda": lam, "nu": nu, "shift": shift}
