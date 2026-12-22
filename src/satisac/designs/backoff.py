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
    **kwargs,
) -> tuple[DesignResult | None, Evaluation | None, list[dict]]:
    """Best distortion-unaware operating point that really meets ``gamma_target``.

    For every back-off and every design margin (the linear design aims ``margin`` dB above the
    target to leave room for the distortion) the design is evaluated with the amplifier; among
    the points whose achieved SINDR reaches the target, the one with the largest achieved
    illumination is returned, together with the whole table.
    """
    gamma_target = np.broadcast_to(np.asarray(gamma_target, dtype=float), (scn.k,))
    best, best_ev, table = None, None, []
    for ibo_db in ibo_grid_db:
        for margin_db in margin_grid_db:
            res = design_with_backoff(
                scn, gamma_target * 10 ** (margin_db / 10), ibo_db, hardware, **kwargs
            )
            row = {"ibo_db": float(ibo_db), "margin_db": float(margin_db), "designed": res.feasible}
            if res.feasible:
                ev = evaluate(scn, res.w)
                ok = bool(np.all(ev.sindr >= gamma_target * (1 - rel_tol)))
                row |= {
                    "meets_target": ok,
                    "sensing_gain": ev.sensing_gain,
                    "min_sindr": float(ev.sindr.min()),
                }
                if ok and (best_ev is None or ev.sensing_gain > best_ev.sensing_gain):
                    best, best_ev = res, ev
            table.append(row)
    return best, best_ev, table
