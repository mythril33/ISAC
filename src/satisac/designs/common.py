"""Shared result type and helpers for the designs."""

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class DesignResult:
    """A block-level linear precoder and how it was obtained.

    ``w`` has shape (N, K + M): the first K columns are the user beamformers and the remaining
    M >= 0 columns span the dedicated sensing covariance. ``feasible`` says whether the solver
    met its own constraints (within ``info['tolerance']``); ``value`` is the solver's objective
    in its own model, which for distortion-unaware designs is not the achieved performance.
    """

    name: str
    w: np.ndarray | None
    feasible: bool
    value: float
    info: dict = field(default_factory=dict)


def conjugate_beams(scn, power_per_element: float = 1.0) -> np.ndarray:
    """Starting point: one conjugate beam per user and per sensing direction, equal amplitudes.

    Scaled so that the largest per-element input power equals ``power_per_element``.
    """
    cols = [scn.array.steering(u) for u in scn.user_u]
    cols += [scn.array.steering(scn.target_u[i % scn.t]) for i in range(scn.n_sense)]
    w = np.stack(cols, axis=1)
    p = np.sum(np.abs(w) ** 2, axis=1)
    return w * np.sqrt(power_per_element / p.max())


def sensing_factor(
    r_s: np.ndarray, rel_tol: float = 1e-7, max_rank: int | None = None
) -> np.ndarray:
    """Factor ``f`` with ``f f^H ~ r_s`` for a Hermitian positive semidefinite matrix.

    Eigenvalues below ``rel_tol`` times the largest are dropped; shape (N, rank).
    """
    r_s = (r_s + r_s.conj().T) / 2
    vals, vecs = np.linalg.eigh(r_s)
    keep = vals > rel_tol * max(vals[-1], 0.0)
    vals, vecs = vals[keep][::-1], vecs[:, keep][:, ::-1]
    if max_rank is not None:
        vals, vecs = vals[:max_rank], vecs[:, :max_rank]
    return vecs * np.sqrt(vals)
