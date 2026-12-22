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
    refine: int = 5,
    refine_top: int = 3,
    refine_dc_caps=(),
    cap_refine: int = 6,
    backoff_refine: int = 3,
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

    The back-off grid is coarse too: under a DC cap that binds, the back-off is bisected
    (``cap_refine`` steps) to the value at which the DC load meets the cap, and the interval
    around the best back-off is halved ``backoff_refine`` times (to about 0.1 dB for the
    default grid).

    The margin grid is coarse, and a margin larger than needed costs illumination. Therefore the
    margin of the ``refine_top`` best back-off values (without a cap, under ``dc_cap`` and under
    each of ``refine_dc_caps``) is refined by ``refine`` bisection steps between the largest
    margin that misses the target and the smallest that meets it, so that the baseline is not
    penalised by the grid.
    """
    if backoff_grid_db is None:
        if reference != "output":
            raise ValueError("backoff_grid_db is required for the input reference")
        backoff_grid_db = backoff_grid(scn.amp, p_drive_max)
    gamma_target = np.broadcast_to(np.asarray(gamma_target, dtype=float), (scn.k,))
    table = []
    warm = {}  # margin -> (back-off, design) of the last feasible design, as a starting point

    def run(backoff_db, margin_db, w0=None):
        start = {} if w0 is None or "w0" in kwargs else {"w0": w0}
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
            "meets_target": False,
            "w_design": res.info.get("w_design") if res.w is not None else None,
        }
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
        return row

    for backoff_db in backoff_grid_db:
        for margin_db in margin_grid_db:
            w0 = None
            if margin_db in warm:
                prev_db, prev_w = warm[margin_db]
                w0 = prev_w * 10.0 ** ((prev_db - backoff_db) / 20.0)
            row = run(backoff_db, margin_db, w0)
            if row["w_design"] is not None:
                warm[margin_db] = (backoff_db, row["w_design"])

    # Under a DC cap the best back-off is the one at which the DC load meets the cap; the grid
    # (0.75 dB steps) would leave the baseline up to half a decibel short of it. For every cap
    # that binds, the back-off is bisected between the two grid values around the cap and the
    # result joins the grid with all margins.
    for cap in [c for c in dict.fromkeys((dc_cap, *refine_dc_caps)) if c is not None]:
        under = [r for r in table if r["meets_target"] and r["dc_load"] <= cap * (1 + 1e-9)]
        over = [r for r in table if r["designed"] and r.get("dc_load", 0.0) > cap * (1 + 1e-9)]
        if not under or not over:
            continue  # the cap does not bind inside the grid, or nothing meets it
        best_under = max(under, key=lambda r: r["sensing_gain"])
        hi = best_under["backoff_db"]
        smaller = [r["backoff_db"] for r in over if r["backoff_db"] < hi]
        if not smaller:
            continue
        lo, margin_db, w_hi, b_hi = (
            max(smaller),
            best_under["margin_db"],
            best_under["w_design"],
            hi,
        )
        for _ in range(cap_refine):
            mid = 0.5 * (lo + hi)
            row = run(mid, margin_db, w_hi * 10.0 ** ((b_hi - mid) / 20.0))
            if row["designed"] and row["dc_load"] <= cap * (1 + 1e-9):
                hi = mid
            else:
                lo = mid
        if hi < b_hi:
            for m in margin_grid_db:
                if m != margin_db or not any(
                    r["backoff_db"] == hi and r["margin_db"] == m for r in table
                ):
                    run(hi, m, w_hi * 10.0 ** ((b_hi - hi) / 20.0))

    def refine_margin(backoff_db):
        """Bisect the margin at one back-off between the largest miss and the smallest hit."""
        rows = [r for r in table if r["backoff_db"] == backoff_db]
        hits = [r for r in rows if r["meets_target"]]
        if not hits:
            return
        hi_row = min(hits, key=lambda r: r["margin_db"])
        below = [r["margin_db"] for r in rows if r["margin_db"] < hi_row["margin_db"]]
        if not below:
            return  # the smallest margin of the grid already meets the target
        lo, hi = max(below), hi_row["margin_db"]
        for _ in range(refine):
            mid = 0.5 * (lo + hi)
            row = run(backoff_db, mid, hi_row["w_design"])
            if row["meets_target"]:
                hi, hi_row = mid, row
            else:
                lo = mid

    def best_per_backoff(cap):
        best_of = {}
        for r in table:
            if r["meets_target"] and (cap is None or r["dc_load"] <= cap * (1 + 1e-9)):
                b = r["backoff_db"]
                if b not in best_of or r["sensing_gain"] > best_of[b]["sensing_gain"]:
                    best_of[b] = r
        return best_of

    refined = set()
    if refine > 0:
        for cap in dict.fromkeys((None, dc_cap, *refine_dc_caps)):
            ranked = sorted(best_per_backoff(cap).values(), key=lambda r: -r["sensing_gain"])
            for r in ranked[:refine_top]:
                if r["backoff_db"] not in refined:
                    refined.add(r["backoff_db"])
                    refine_margin(r["backoff_db"])

    # The back-off grid itself: halve the interval on both sides of the best back-off a few
    # times, each new value with the whole margin grid and the margin bisection. Without this
    # the baseline loses up to several tenths of a decibel wherever its optimum lies between
    # grid values (no emission limit, or close to the largest reachable target).
    for _ in range(backoff_refine):
        best_of = best_per_backoff(None)
        if not best_of:
            break
        centre = max(best_of.values(), key=lambda r: r["sensing_gain"])
        tried = sorted({r["backoff_db"] for r in table if r["designed"]})
        k = tried.index(centre["backoff_db"])
        neighbours = [tried[i] for i in (k - 1, k + 1) if 0 <= i < len(tried)]
        for other in neighbours:
            mid = 0.5 * (centre["backoff_db"] + other)
            if abs(mid - centre["backoff_db"]) < 0.02:
                continue
            w0 = centre["w_design"] * 10.0 ** ((centre["backoff_db"] - mid) / 20.0)
            for m in sorted({*margin_grid_db, centre["margin_db"]}):
                run(mid, m, w0)
            if refine > 0:
                refine_margin(mid)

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
