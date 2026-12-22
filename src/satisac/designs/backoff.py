"""Distortion-unaware designs driven through the real amplifiers (design D2).

The precoder is designed for ideal amplifiers and a per-element power limit below saturation;
the back-off is the only protection against distortion and :func:`best_backoff` searches it.
Two ways of applying the design to the amplifiers are provided:

* ``reference="output"`` (the baseline of the study): the design gives the wanted *output*
  of each element. The drive of each element is set so that the linear part of its output
  equals the design, i.e. the gain compression of the amplifier is compensated, as a
  level-controlled payload does. The designer ignores the distortion, not the compression.
* ``reference="input"`` (naive variant): the design is fed to the amplifier inputs unchanged.
"""

import numpy as np

from .. import pa
from ..evaluate import Evaluation, evaluate
from ..scenario import Scenario
from .common import DesignResult
from .firstorder import solve_first_order


def linear_part_power(amp, p, order: int = 96):
    """Power of the linear (Bussgang) part of the output for a Gaussian drive of power ``p``."""
    p = np.asarray(p, dtype=float)
    return p * np.abs(pa.bussgang_gain(amp, p, order=order)) ** 2


def compensate_drive(amp, w: np.ndarray, p_drive_max: float, order: int = 96):
    """Input precoder whose linear part after the amplifiers equals ``w``.

    Returns ``(w_in, reachable)``. Element ``n`` is driven with the power ``p_n <= p_drive_max``
    at which the linear part of its output has the power of row ``n`` of ``w`` (bisection; the
    linear-part power grows with the drive). ``reachable`` is False if some row asks for more
    than the drive limit gives; those rows are driven at the limit.
    """
    target = np.sum(np.abs(w) ** 2, axis=1)
    top = linear_part_power(amp, np.full_like(target, p_drive_max), order)
    lo, hi = np.zeros_like(target), np.full_like(target, p_drive_max)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        below = linear_part_power(amp, np.maximum(mid, 1e-30), order) < target
        lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
    p_in = np.where(target >= top, p_drive_max, 0.5 * (lo + hi))
    b = pa.bussgang_gain(amp, np.maximum(p_in, 1e-30), order=order)
    scale = np.sqrt(p_in / np.maximum(target, 1e-300)) * np.exp(-1j * np.angle(b))
    return w * scale[:, None], bool(np.all(target <= top * (1 + 1e-9)))


def design_with_backoff(
    scn: Scenario,
    gamma_design,
    backoff_db: float,
    hardware: str = "per_element",
    reference: str = "output",
    p_drive_max: float = 10.0,
    **kwargs,
) -> DesignResult:
    """Ideal-amplifier design at a per-element limit ``backoff_db`` below saturation.

    With ``reference="output"`` the returned precoder is the *input* precoder after drive
    compensation and ``feasible`` also requires every element to be reachable.
    """
    if reference not in ("output", "input"):
        raise ValueError("reference must be 'output' or 'input'")
    p_elem = 10.0 ** (-backoff_db / 10.0)
    res = solve_first_order(
        scn, gamma_design, hardware, p_elem=p_elem, name=f"D2-{reference}", **kwargs
    )
    info = res.info | {"backoff_db": float(backoff_db), "reference": reference, "w_design": res.w}
    if reference == "input" or not res.feasible:
        return DesignResult(res.name, res.w, res.feasible, res.value, info)
    w_in, reachable = compensate_drive(scn.amp, res.w, p_drive_max)
    return DesignResult(res.name, w_in, reachable, res.value, info | {"reachable": reachable})


def backoff_grid(amp, p_drive_max: float, n_points: int = 16, step_db: float = 0.75) -> np.ndarray:
    """Output back-off grid starting at the largest linear-part power the drive limit allows."""
    start = -10.0 * np.log10(float(linear_part_power(amp, p_drive_max)))
    return start + 1e-6 + step_db * np.arange(n_points)


def best_backoff(
    scn: Scenario,
    gamma_target,
    backoff_grid_db=None,
    margin_grid_db=(0.0, 0.5, 1.0, 2.0, 3.0, 5.0),
    hardware: str = "per_element",
    rel_tol: float = 1e-4,
    dc_cap: float | None = None,
    reference: str = "output",
    p_drive_max: float = 10.0,
    **kwargs,
) -> tuple[DesignResult | None, Evaluation | None, list[dict]]:
    """Best distortion-unaware operating point that really meets ``gamma_target``.

    For every back-off and every design margin (the linear design aims ``margin`` dB above the
    target to leave room for the distortion) the design is evaluated with the amplifier; among
    the points whose achieved SINDR reaches the target (and whose DC load is at most ``dc_cap``,
    if given), the one with the largest achieved illumination is returned, together with the
    whole table. The table rows keep the design and its evaluation so that :func:`pick` can
    re-select under another cap. ``backoff_grid_db`` defaults to :func:`backoff_grid` for the
    output reference; for the input reference it must be given (negative values overdrive).
    """
    if backoff_grid_db is None:
        if reference != "output":
            raise ValueError("backoff_grid_db is required for the input reference")
        backoff_grid_db = backoff_grid(scn.amp, p_drive_max)
    gamma_target = np.broadcast_to(np.asarray(gamma_target, dtype=float), (scn.k,))
    table = []
    warm = {}  # margin -> (back-off, design) of the last feasible design, as a starting point
    for backoff_db in backoff_grid_db:
        for margin_db in margin_grid_db:
            start = {}
            if margin_db in warm and "w0" not in kwargs:
                prev_db, prev_w = warm[margin_db]
                start["w0"] = prev_w * 10.0 ** ((prev_db - backoff_db) / 20.0)
            res = design_with_backoff(
                scn,
                gamma_target * 10 ** (margin_db / 10),
                backoff_db,
                hardware,
                reference,
                p_drive_max,
                **start,
                **kwargs,
            )
            row = {
                "backoff_db": float(backoff_db),
                "margin_db": float(margin_db),
                "designed": res.feasible,
            }
            if res.info.get("w_design") is not None and res.w is not None:
                warm[margin_db] = (backoff_db, res.info["w_design"])
            if res.feasible:
                ev = evaluate(scn, res.w)
                row |= {
                    "meets_target": bool(np.all(ev.sindr >= gamma_target * (1 - rel_tol))),
                    "sensing_gain": ev.sensing_gain,
                    "min_sindr": float(ev.sindr.min()),
                    "dc_load": ev.dc_load,
                    "result": res,
                    "evaluation": ev,
                }
            table.append(row)
    best = pick(table, dc_cap)
    if best is None:
        return None, None, table
    return best["result"], best["evaluation"], table


def pick(table: list[dict], dc_cap: float | None = None) -> dict | None:
    """Row of a :func:`best_backoff` table with the largest illumination that meets the target."""
    rows = [
        r
        for r in table
        if r.get("meets_target") and (dc_cap is None or r["dc_load"] <= dc_cap * (1 + 1e-9))
    ]
    return max(rows, key=lambda r: r["sensing_gain"]) if rows else None
