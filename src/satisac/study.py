"""All designs at one operating point, as plain numbers that can be stored as JSON.

Sensing gains are reported as a fraction of ``N**2`` (the illumination of one coherent beam
with every element at saturation); powers are in units of the per-element saturation power.
"""

import time

import numpy as np

from .designs.backoff import best_backoff, pick
from .designs.certificate import dual_bound
from .designs.constant_envelope import saturated_amplitude, solve_constant_envelope
from .designs.firstorder import solve_first_order
from .evaluate import Evaluation, evaluate
from .scenario import Scenario

DEFAULT_IBO_GRID_DB = tuple(np.arange(-9.0, 12.01, 1.5))
DEFAULT_MARGIN_GRID_DB = (0.0, 1.0, 2.0, 4.0)
SINDR_SLACK = 2e-3  # relative shortfall of an achieved SINDR that still counts as meeting a target


def _db(x) -> float:
    return float(10.0 * np.log10(x))


def _evaluated(scn: Scenario, ev: Evaluation, gamma, seconds: float, **extra) -> dict:
    return {
        "feasible": bool(np.all(ev.sindr >= np.asarray(gamma) * (1 - SINDR_SLACK))),
        "gs": ev.sensing_gain / scn.n**2,
        "gs_linear_part": ev.sensing_gain_linear / scn.n**2,
        "min_sindr_db": _db(ev.sindr.min()),
        "min_rate": ev.min_rate,
        "sum_rate": ev.sum_rate,
        "obo_db": _db(1.0 / np.mean(ev.p_out)),
        "ibo_db": _db(1.0 / np.mean(ev.p_in)),
        "ibo_spread_db": _db(ev.p_in.max() / ev.p_in.min()),
        "dc_load": ev.dc_load,
        "radiated": float(ev.radiated) / scn.n,
        "distortion_share": float(ev.radiated_distortion / ev.radiated),
        "seconds": seconds,
        **extra,
    }


def _ideal(scn: Scenario, gamma: float, hardware: str) -> tuple[dict, np.ndarray | None]:
    """D0 / D1: ideal amplifiers, with the dual certificate."""
    start = time.perf_counter()
    res = solve_first_order(scn, gamma, hardware)
    rec = {"feasible": bool(res.feasible), "seconds": time.perf_counter() - start}
    if not res.feasible:
        return rec, None
    bound, info = dual_bound(scn, res.w, gamma, hardware)
    p = np.sum(np.abs(res.w) ** 2, axis=1)
    k = scn.k
    rec |= {
        "gs": res.value / scn.n**2,
        "gs_dual_bound": bound / scn.n**2,
        "certificate_gap_db": _db(bound / res.value),
        "min_sindr_db": _db(gamma),
        "min_rate": float(np.log2(1.0 + gamma)),
        "element_power_spread_db": _db(p.max() / p.min()),
        "sensing_power_share": float(np.sum(np.abs(res.w[:, k:]) ** 2) / p.sum()),
        "seconds": time.perf_counter() - start,
    }
    return rec, res.w


def _amplifier_aware(scn, gamma, starts, dc_cap=None) -> dict:
    """D3 from several starting points; the best feasible result by the evaluator is kept."""
    start_time = time.perf_counter()
    best, tried = None, []
    for label, w0 in starts:
        if w0 is None:
            continue
        res = solve_first_order(scn, gamma, "amplifier", w0=w0, dc_cap=dc_cap)
        ev = evaluate(scn, res.w)
        ok = bool(np.all(ev.sindr >= gamma * (1 - SINDR_SLACK)))
        ok = ok and (dc_cap is None or ev.dc_load <= dc_cap * (1 + SINDR_SLACK))
        tried.append({"start": label, "feasible": ok, "gs": ev.sensing_gain / scn.n**2})
        if ok and (best is None or ev.sensing_gain > best[1].sensing_gain):
            best = (res, ev, label)
    if best is None:
        return {
            "feasible": False,
            "starts": tried,
            "seconds": time.perf_counter() - start_time,
        }, None
    rec = _evaluated(
        scn, best[1], gamma, time.perf_counter() - start_time, starts=tried, start=best[2]
    )
    return rec, best[0].w


def point(
    scn: Scenario,
    gamma_db: float,
    ibo_grid_db=DEFAULT_IBO_GRID_DB,
    margin_grid_db=DEFAULT_MARGIN_GRID_DB,
    dc_caps=(),
    ce_symbols: int = 512,
    seed: int = 0,
    designs=("D0", "D1", "D2", "D3", "D4"),
) -> dict:
    """Every design at the SINDR target ``gamma_db`` (same target for all users).

    ``dc_caps`` adds, for D2, D3 and D4, operating points whose DC load (mean over the elements
    of ``sqrt(output power / saturation power)``, class-B law) is limited; for D4 the cap sets
    the envelope amplitude. Returns ``{"gamma_db", "designs": {name: record}}``; records of
    capped points are named like ``"D3@dc0.70"``.
    """
    gamma = float(10.0 ** (gamma_db / 10.0))
    out = {"gamma_db": float(gamma_db), "designs": {}}
    rec = out["designs"]
    if "D0" in designs:
        rec["D0"], _ = _ideal(scn, gamma, "total")
    rec["D1"], w1 = _ideal(scn, gamma, "per_element")
    if w1 is None:  # by the upper bound nothing below D1 can meet the target
        for name in designs:
            if name not in ("D0", "D1"):
                rec[name] = {"feasible": False, "reason": "D1 infeasible"}
        return out
    caps = [None, *dc_caps]
    table = None
    if "D2" in designs or "D3" in designs:
        start = time.perf_counter()
        _, _, table = best_backoff(scn, gamma, ibo_grid_db, margin_grid_db)
        seconds = time.perf_counter() - start
    w3_free = None
    for cap in caps:
        tag = "" if cap is None else f"@dc{cap:.2f}"
        row = pick(table, cap) if table is not None else None
        if "D2" in designs:
            if row is None:
                rec["D2" + tag] = {"feasible": False, "seconds": seconds}
            else:
                rec["D2" + tag] = _evaluated(
                    scn,
                    row["evaluation"],
                    gamma,
                    seconds,
                    design_ibo_db=row["ibo_db"],
                    design_margin_db=row["margin_db"],
                )
        if "D3" in designs:
            starts = [("D2", None if row is None else row["result"].w), ("D1", w1)]
            if cap is None:
                starts.append(("D1 x 1.5", 1.5 * w1))
            else:
                starts.append(("D3 scaled", None if w3_free is None else cap * w3_free))
                starts.append(("D1 scaled", cap * w1))
            rec["D3" + tag], w3 = _amplifier_aware(scn, gamma, starts, cap)
            if cap is None:
                w3_free = w3
        if "D4" in designs:
            a_out = saturated_amplitude(scn.amp) if cap is None else min(cap, 1.0)
            ce = solve_constant_envelope(
                scn, gamma, ce_symbols, np.random.default_rng(seed), a_out=a_out, w_init=w1
            )
            ok = bool(ce.info["feasible"] and np.all(ce.sindr >= gamma * (1 - SINDR_SLACK)))
            rec["D4" + tag] = {
                "feasible": ok,
                "gs": ce.sensing_gain / scn.n**2,
                "min_sindr_db": _db(ce.sindr.min()),
                "min_rate": ce.min_rate,
                "obo_db": _db(1.0 / a_out**2),
                "dc_load": a_out,
                "n_symbols": ce_symbols,
                "violation": float(ce.info["violation"]),
                "seconds": float(ce.info["seconds"]),
            }
    return out


def max_min(
    scn: Scenario, ibo_grid_db=DEFAULT_IBO_GRID_DB, ce_symbols: int = 512, seed: int = 0
) -> dict:
    """Largest common SINDR each design can give when sensing is ignored (dB)."""
    out = {}
    w_lin = {}
    for name, hardware in (("D0", "total"), ("D1", "per_element")):
        res = solve_first_order(scn, None, hardware)
        out[name] = _db(res.value)
        w_lin[name] = res.w
    best = -np.inf
    for ibo_db in ibo_grid_db:
        res = solve_first_order(scn, None, "per_element", p_elem=10.0 ** (-ibo_db / 10.0))
        best = max(best, float(evaluate(scn, res.w).sindr.min()))
    out["D2"] = _db(best)
    res = solve_first_order(scn, None, "amplifier", w0=w_lin["D1"])
    out["D3"] = _db(evaluate(scn, res.w).sindr.min())
    ce = solve_constant_envelope(
        scn, None, ce_symbols, np.random.default_rng(seed), w_init=w_lin["D1"]
    )
    out["D4"] = _db(ce.sindr.min())
    return out
