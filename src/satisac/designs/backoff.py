"""Distortion-unaware designs driven through the real amplifiers (design D2).

The precoder is designed for ideal amplifiers with a per-element (or total) power limit placed
``ibo_db`` below the saturation input power, and is then evaluated with the scenario's amplifier.
The back-off is the only protection against distortion; :func:`best_backoff` searches it.
"""

import numpy as np

from ..evaluate import Evaluation, evaluate
from ..scenario import Scenario
from .common import DesignResult
from .firstorder import solve_first_order


def design_with_backoff(
    scn: Scenario, gamma_design, ibo_db: float, hardware: str = "per_element", **kwargs
) -> DesignResult:
    """Linear-amplifier design with the power limit ``ibo_db`` below saturation."""
    p_elem = 10.0 ** (-ibo_db / 10.0)
    res = solve_first_order(
        scn, gamma_design, hardware, p_elem=p_elem, name=f"D2-{hardware}", **kwargs
    )
    res.info["ibo_db"] = ibo_db
    return res


def best_backoff(
    scn: Scenario,
    gamma_target,
    ibo_grid_db,
    margin_grid_db=(0.0, 0.5, 1.0, 2.0, 3.0, 5.0),
    hardware: str = "per_element",
    rel_tol: float = 1e-4,
    dc_cap: float | None = None,
    **kwargs,
) -> tuple[DesignResult | None, Evaluation | None, list[dict]]:
    """Best distortion-unaware operating point that really meets ``gamma_target``.

    For every back-off and every design margin (the linear design aims ``margin`` dB above the
    target to leave room for the distortion) the design is evaluated with the amplifier; among
    the points whose achieved SINDR reaches the target (and whose DC load is at most ``dc_cap``,
    if given), the one with the largest achieved illumination is returned, together with the
    whole table. Negative back-off values drive the amplifiers beyond saturation. The table
    rows keep the precoder (key ``w``) so that :func:`pick` can re-select under another cap.
    """
    gamma_target = np.broadcast_to(np.asarray(gamma_target, dtype=float), (scn.k,))
    table = []
    warm = {}  # margin -> (back-off, precoder) of the last feasible design, as a starting point
    for ibo_db in ibo_grid_db:
        for margin_db in margin_grid_db:
            start = {}
            if margin_db in warm and "w0" not in kwargs:
                prev_ibo, prev_w = warm[margin_db]
                start["w0"] = prev_w * 10.0 ** ((prev_ibo - ibo_db) / 20.0)
            res = design_with_backoff(
                scn, gamma_target * 10 ** (margin_db / 10), ibo_db, hardware, **start, **kwargs
            )
            if res.feasible:
                warm[margin_db] = (ibo_db, res.w)
            row = {"ibo_db": float(ibo_db), "margin_db": float(margin_db), "designed": res.feasible}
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
