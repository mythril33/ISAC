"""All designs at one operating point, as plain numbers that can be stored as JSON.

Sensing gains are reported as a fraction of ``N**2`` (the illumination of one coherent beam
with every element at saturation); powers are in units of the per-element saturation power.
Every amplifier-limited record carries two evaluations: the symbol-rate one the designs are
made with, and ``"shaped"``, the same transmit signal after root-raised-cosine shaping at
eight samples per symbol (matched-filter SINDR, in-band illumination, leakage ratio).
"""

import time
from dataclasses import dataclass

import numpy as np

from . import pa, symbols, waveform
from .designs.backoff import backoff_grid, best_backoff, compensate_drive, pick
from .designs.certificate import dual_bound
from .designs.constant_envelope import drive_for_amplitude, saturated_amplitude, solve_blocks
from .designs.firstorder import solve_first_order
from .evaluate import Evaluation, evaluate
from .scenario import Scenario

DEFAULT_MARGIN_GRID_DB = (0.0, 1.0, 2.0, 4.0, 6.0, 9.0)
SINDR_SLACK = 2e-3  # relative shortfall of an achieved SINDR that still counts as meeting a target
ACLR_MIN_DB = 24.0  # reference leakage limit (see docs/c3/PARAMETERS.md)


def _db(x) -> float:
    return float(10.0 * np.log10(x))


@dataclass(frozen=True)
class DriveLimits:
    """How hard the amplifiers may be driven.

    ``p_gauss`` caps the mean drive power of an element carrying a Gaussian signal (designs D2
    and D3); ``a_out`` is the output amplitude of the constant-envelope design D4. ``p_out_max``
    is the largest mean output power any of the three can radiate per element, which is the
    per-element limit of the tightened upper bound.
    """

    label: str
    p_gauss: float
    a_out: float
    p_out_max: float


def drive_limits(amp, aclr_min_db: float | None = ACLR_MIN_DB, overdrive: float = 10.0):
    """Drive limits from a leakage limit, or (``aclr_min_db=None``) a plain overdrive cap."""
    if aclr_min_db is None:
        p_gauss, p_ce, label = overdrive, overdrive, f"drive <= {_db(overdrive):.0f} dB"
    else:
        p_gauss = waveform.compliant_drive(amp, aclr_min_db, "gaussian", hi_db=_db(overdrive))
        p_ce = waveform.compliant_drive(amp, aclr_min_db, "ce", hi_db=_db(overdrive))
        label = f"ACLR >= {aclr_min_db:.0f} dB"
    a_out = saturated_amplitude(amp, p_ce)
    p_out = float(pa.output_power(amp, np.asarray(p_gauss)))
    return DriveLimits(label, float(p_gauss), float(a_out), max(p_out, a_out**2))


def _shaped(scn: Scenario, x_block: np.ndarray, sym: np.ndarray) -> dict:
    return _shaped_record(scn, waveform.evaluate_block(scn, x_block, sym))


def _shaped_record(scn: Scenario, wf) -> dict:
    return {
        "min_sindr_db": _db(wf.sindr.min()),
        "min_rate": float(np.log2(1.0 + wf.sindr.min())),
        "gs": wf.sensing_gain / scn.n**2,
        "gs_matched": wf.sensing_gain_matched / scn.n**2,
        "aclr_db": wf.aclr_db,
        "obo_db": _db(1.0 / np.mean(wf.p_out)),
        "dc_load": wf.dc_load,
        "dc_load_rms": wf.dc_load_rms,
        "input_papr_db": wf.input_papr_db,
    }


def linear_cfr(
    scn: Scenario,
    gamma,
    aclr_min_db: float | None,
    dc_caps=(),
    margins_db=(0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0),
    clip_grid_db=(-6.0, -3.0, -1.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 6.0),
    drive_grid_db=None,
    p_design: float = 0.5,
    n_symbols: int = 1024,
    seed: int = 0,
    refine_top: int = 3,
) -> dict:
    """Waveform-level baseline "D2c": linear precoding, clipping and filtering, then the amplifiers.

    The precoder shapes are ideal per-element designs that aim ``margins_db`` above the target
    (their level is replaced by the drive sweep). For every shape, clipping level (none, or
    ``clip_grid_db`` above the root-mean-square amplitude of each element) and mean drive, the
    pulse-shaped waveform is clipped and filtered, amplified and measured. A point is admissible
    if its matched-filter SINDR reaches ``gamma``, its measured leakage ratio is at least
    ``aclr_min_db`` (if given) and its DC load is within the cap. The drive of the ``refine_top``
    best combinations is refined in steps of 0.125 dB. Returns one record per cap, keyed
    ``"D2c"`` and ``"D2c@dc0.60"``; the largest in-band illumination wins. A record holds the
    measured values under ``"shaped"`` (as the other designs do for their pulse-shaped
    evaluation) and no symbol-rate values: this design exists at waveform level only.

    The search runs on one block of ``n_symbols`` Gaussian symbols. The chosen point is then
    measured on a second, independent block, and ``"shaped"`` holds those values (the values of
    the search block are kept under ``"selection"``). Because the mean drive is set per block,
    the reported point can miss the target or the leakage limit by the sampling noise of a
    block; the report marks such points.
    """
    t0 = time.perf_counter()
    gamma = np.broadcast_to(np.asarray(gamma, dtype=float), (scn.k,))
    if drive_grid_db is None:
        top = 10.0 if aclr_min_db is None else 8.0
        drive_grid_db = np.arange(-5.0, top + 1e-9, 1.0)
    taps = waveform.rrc_taps(8, 12, 0.25)
    shapes, prev = [], None
    for margin in margins_db:
        res = solve_first_order(
            scn,
            gamma * 10.0 ** (margin / 10.0),
            "per_element",
            p_elem=p_design,
            **({} if prev is None else {"w0": prev}),
        )
        if res.feasible:
            shapes.append((float(margin), res.w))
            prev = res.w
    caps = (None, *dc_caps)
    out = {
        "D2c" if c is None else f"D2c@dc{c:.2f}": {
            "feasible": False,
            "reason": "no admissible point",
        }
        for c in caps
    }
    if not shapes:
        return out
    n_streams = shapes[0][1].shape[1]
    s = symbols.draw("gaussian", (n_streams, n_symbols), np.random.default_rng(seed))
    # a second, independent block: the chosen point is reported from it, so that choosing the
    # best of several hundred combinations on one block does not flatter the result
    s_fresh = symbols.draw(
        "gaussian", (n_streams, n_symbols), np.random.default_rng([seed, 20261222])
    )

    def unit_wave(w, clip_db, block=None):
        """Element signals of one block, scaled to unit mean power over the array."""
        x_t = waveform.shape(w @ (s if block is None else block), 8, taps)
        if clip_db is not None:
            x_t = waveform.clip_and_filter(x_t, 8, 0.25, clip_db)
        return x_t / np.sqrt(np.mean(np.abs(x_t) ** 2))

    def measure(unit, drive_db, block=None):
        sym = (s if block is None else block)[: scn.k]
        wf = waveform.evaluate_waveform(scn, unit * 10.0 ** (drive_db / 20.0), sym)
        ok = bool(np.all(wf.sindr >= gamma * (1 - SINDR_SLACK)))
        ok = ok and (aclr_min_db is None or wf.aclr_db >= aclr_min_db)
        return ok, wf

    def admissible(ok, wf, cap):
        return ok and (cap is None or wf.dc_load <= cap * (1 + 1e-9))

    coarse = {}  # (shape index, clip) -> list of (drive, ok, gs, dc)
    tried = 0
    for i, (_, w) in enumerate(shapes):
        for clip_db in (None, *clip_grid_db):
            unit = unit_wave(w, clip_db)
            rows = []
            for drive_db in drive_grid_db:
                ok, wf = measure(unit, drive_db)
                rows.append((float(drive_db), ok, wf.sensing_gain_matched, wf.dc_load))
                tried += 1
            coarse[(i, clip_db)] = rows
    step = 0.125
    for cap in caps:
        key = "D2c" if cap is None else f"D2c@dc{cap:.2f}"
        ranked = []
        for combo, rows in coarse.items():
            good = [r for r in rows if r[1] and (cap is None or r[3] <= cap * (1 + 1e-9))]
            # with a cap the best drive can lie below the first admissible coarse point
            near = [r for r in rows if r[1]] if not good and cap is not None else good
            if near:
                pick_row = max(good, key=lambda r: r[2]) if good else min(near, key=lambda r: r[3])
                ranked.append((pick_row[2] if good else 0.0, combo, pick_row[0]))
        ranked.sort(key=lambda r: -r[0])
        best = None
        for _, (i, clip_db), centre in ranked[:refine_top]:
            unit = unit_wave(shapes[i][1], clip_db)
            for drive_db in centre + step * np.arange(-8, 8):
                ok, wf = measure(unit, drive_db)
                tried += 1
                if admissible(ok, wf, cap) and (
                    best is None or wf.sensing_gain_matched > best[0].sensing_gain_matched
                ):
                    best = (wf, shapes[i][0], clip_db, float(drive_db))
        if best is not None:
            wf, margin, clip_db, drive_db = best
            w_best = next(w for m, w in shapes if m == margin)
            _, wf_fresh = measure(unit_wave(w_best, clip_db, s_fresh), drive_db, s_fresh)
            shaped = _shaped_record(scn, wf_fresh)
            out[key] = {
                "feasible": True,
                "waveform_only": True,
                "shaped": shaped,
                "selection": _shaped_record(scn, wf),
                "dc_load": shaped["dc_load"],
                "design_margin_db": margin,
                "clip_db": clip_db,
                "mean_drive_db": drive_db,
            }
    for rec in out.values():
        rec["tried"] = tried
        rec["seconds"] = time.perf_counter() - t0
        rec["n_symbols"] = n_symbols
    return out


def shaped_linear(scn: Scenario, w: np.ndarray, n_symbols: int, seed: int) -> dict:
    """Pulse-shaped evaluation of a linear precoder driven by Gaussian symbol streams."""
    s = symbols.draw("gaussian", (w.shape[1], n_symbols), np.random.default_rng(seed))
    return _shaped(scn, w @ s, s[: scn.k])


def shaped_blocks(scn: Scenario, pooled) -> dict:
    """Pulse-shaped evaluation of the blocks of a constant-envelope design."""
    y = np.concatenate([b.y for b in pooled.blocks], axis=1)
    sym = np.concatenate([b.symbols for b in pooled.blocks], axis=1)
    r_in = drive_for_amplitude(scn.amp, pooled.a_out)
    return _shaped(scn, r_in * y / pooled.a_out, sym)


def _evaluated(scn, ev: Evaluation, w, gamma, limits, seconds, shaped_symbols, seed, **extra):
    return {
        "feasible": bool(np.all(ev.sindr >= np.asarray(gamma) * (1 - SINDR_SLACK))),
        "gs": ev.sensing_gain / scn.n**2,
        "gs_linear_part": ev.sensing_gain_linear / scn.n**2,
        "min_sindr_db": _db(ev.sindr.min()),
        "min_rate": ev.min_rate,
        "sum_rate": ev.sum_rate,
        "obo_db": _db(1.0 / np.mean(ev.p_out)),
        "mean_drive_db": _db(np.mean(ev.p_in)),
        "drive_spread_db": _db(ev.p_in.max() / ev.p_in.min()),
        "at_drive_limit": float(np.mean(ev.p_in >= 0.98 * limits.p_gauss)),
        "dc_load": ev.dc_load,
        "dc_load_rms": ev.dc_load_rms,
        "radiated": float(ev.radiated) / scn.n,
        "distortion_share": float(ev.radiated_distortion / ev.radiated),
        "shaped": shaped_linear(scn, w, shaped_symbols, seed),
        "seconds": seconds,
        **extra,
    }


def _ideal(scn: Scenario, gamma: float, hardware: str, p_elem: float = 1.0):
    """D0 / D1: ideal amplifiers, with the dual certificate."""
    start = time.perf_counter()
    res = solve_first_order(scn, gamma, hardware, p_elem=p_elem)
    rec = {"feasible": bool(res.feasible), "seconds": time.perf_counter() - start}
    if not res.feasible:
        return rec, None
    bound, _ = dual_bound(scn, res.w, gamma, hardware, p_elem=p_elem)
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


def _amplifier_aware(scn, gamma, starts, limits, shaped_symbols, seed, dc_cap=None):
    """D3 from several starting points; the best result the evaluator accepts is kept.

    ``solver_feasible`` in the record of a failed point tells a point no start could reach
    (possibly infeasible) from one the solver reached but the evaluator rejected.
    """
    start_time = time.perf_counter()
    best, tried = None, []
    for label, w0 in starts:
        if w0 is None:
            continue
        res = solve_first_order(
            scn, gamma, "amplifier", w0=w0, dc_cap=dc_cap, p_drive_max=limits.p_gauss
        )
        ev = evaluate(scn, res.w)
        ok = bool(np.all(ev.sindr >= gamma * (1 - SINDR_SLACK)))
        ok = ok and (dc_cap is None or ev.dc_load <= dc_cap * (1 + SINDR_SLACK))
        tried.append(
            {
                "start": label,
                "feasible": ok,
                "solver_feasible": bool(res.feasible),
                "gs": ev.sensing_gain / scn.n**2,
            }
        )
        if ok and (best is None or ev.sensing_gain > best[1].sensing_gain):
            best = (res, ev, label)
    seconds = time.perf_counter() - start_time
    if best is None:
        return {"feasible": False, "starts": tried, "seconds": seconds}, None
    rec = _evaluated(
        scn,
        best[1],
        best[0].w,
        gamma,
        limits,
        seconds,
        shaped_symbols,
        seed,
        starts=tried,
        start=best[2],
    )
    return rec, best[0].w


def _constant_envelope(scn, gamma, a_out, w_init, ce_blocks, ce_symbols, seed):
    start = time.perf_counter()
    pooled = solve_blocks(
        scn, gamma, ce_blocks, ce_symbols, np.random.default_rng(seed), a_out=a_out, w_init=w_init
    )
    ok = pooled.feasible
    if gamma is not None:
        ok = ok and bool(np.all(pooled.sindr >= gamma * (1 - SINDR_SLACK)))
    return {
        "feasible": bool(ok),
        "gs": pooled.sensing_gain / scn.n**2,
        "min_sindr_db": _db(pooled.sindr.min()),
        "min_rate": pooled.min_rate,
        "obo_db": _db(1.0 / a_out**2),
        "dc_load": float(a_out),
        "dc_load_rms": float(a_out),
        "blocks": ce_blocks,
        "n_symbols": ce_symbols,
        "block_sindr_db": [_db(b.sindr.min()) for b in pooled.blocks],
        "violation": float(max(b.info["violation"] for b in pooled.blocks)),
        "shaped": shaped_blocks(scn, pooled),
        "seconds": time.perf_counter() - start,
    }


def point(
    scn: Scenario,
    gamma_db: float,
    limits: DriveLimits | None = None,
    backoff_points: int = 14,
    margin_grid_db=DEFAULT_MARGIN_GRID_DB,
    dc_caps=(),
    ce_blocks: int = 3,
    ce_symbols: int = 256,
    shaped_symbols: int = 2048,
    seed: int = 0,
    designs=("D0", "D1", "D1c", "D2", "D3", "D4"),
) -> dict:
    """Every design at the SINDR target ``gamma_db`` (same target for all users).

    ``limits`` are the drive limits (default: from the reference leakage limit). ``D1c`` is the
    ideal-amplifier design at the largest per-element output power the drive limits allow: an
    upper bound for D2, D3 and D4 that respects the limits. ``D1g`` is the same at the largest
    output power of a Gaussian signal at its drive cap: the upper bound for D2 and D3 alone.
    ``dc_caps`` adds, for D2, D3 and D4, operating points whose DC load (mean output envelope
    over the elements, class-B law) is limited; for D4 the cap sets the envelope amplitude. Returns
    ``{"gamma_db", "limits", "designs": {name: record}}``; records of capped points are named
    like ``"D3@dc0.70"``.
    """
    limits = drive_limits(scn.amp) if limits is None else limits
    gamma = float(10.0 ** (gamma_db / 10.0))
    out = {
        "gamma_db": float(gamma_db),
        "limits": {
            "label": limits.label,
            "gauss_drive_db": _db(limits.p_gauss),
            "ce_obo_db": _db(1.0 / limits.a_out**2),
            "p_out_max": limits.p_out_max,
        },
        "designs": {},
    }
    rec = out["designs"]
    if "D0" in designs:
        rec["D0"], _ = _ideal(scn, gamma, "total")
    rec["D1"], w1 = _ideal(scn, gamma, "per_element")
    w1c = None
    if w1 is not None:
        rec["D1c"], w1c = _ideal(scn, gamma, "per_element", limits.p_out_max)
        # the bound for the Gaussian designs alone: no element of D2 or D3 can radiate more
        # than a Gaussian signal at the drive cap does
        p_gauss_out = float(pa.output_power(scn.amp, np.asarray(limits.p_gauss)))
        if p_gauss_out < limits.p_out_max * (1 - 1e-9):
            rec["D1g"], _ = _ideal(scn, gamma, "per_element", p_gauss_out)
        elif "D1c" in rec:
            rec["D1g"] = dict(rec["D1c"])
    if w1c is None:  # by the upper bound nothing below D1c can meet the target
        for name in designs:
            if name not in ("D0", "D1", "D1c"):
                rec[name] = {"feasible": False, "reason": "upper bound infeasible"}
        return out
    table, seconds = None, 0.0
    if "D2" in designs or "D3" in designs:
        start = time.perf_counter()
        grid = backoff_grid(scn.amp, limits.p_gauss, backoff_points)
        _, _, table = best_backoff(
            scn,
            gamma,
            grid,
            margin_grid_db,
            rel_tol=SINDR_SLACK,
            p_drive_max=limits.p_gauss,
            refine_dc_caps=dc_caps,
        )
        seconds = time.perf_counter() - start
    w3_free = None
    for cap in [None, *dc_caps]:
        tag = "" if cap is None else f"@dc{cap:.2f}"
        row = pick(table, cap) if table is not None else None
        if "D2" in designs:
            if row is None:
                rec["D2" + tag] = {"feasible": False, "seconds": seconds}
            else:
                rec["D2" + tag] = _evaluated(
                    scn,
                    row["evaluation"],
                    row["result"].w,
                    gamma,
                    limits,
                    seconds,
                    shaped_symbols,
                    seed,
                    design_backoff_db=row["backoff_db"],
                    design_margin_db=row["margin_db"],
                )
        if "D3" in designs:
            starts = [("D2", None if row is None else row["result"].w), ("D1c", w1c)]
            if cap is None:
                starts.append(("D1c x 0.7", 0.7 * w1c))
            else:
                starts.append(("D3 scaled", None if w3_free is None else cap * w3_free))
                starts.append(("D1c scaled", cap * w1c))
            rec["D3" + tag], w3 = _amplifier_aware(
                scn, gamma, starts, limits, shaped_symbols, seed, cap
            )
            if cap is None:
                w3_free = w3
        if "D4" in designs:
            a_out = limits.a_out if cap is None else min(cap, limits.a_out)
            rec["D4" + tag] = _constant_envelope(
                scn, gamma, a_out, w1c, ce_blocks, ce_symbols, seed
            )
    return out


def max_min(
    scn: Scenario,
    limits: DriveLimits | None = None,
    backoff_points: int = 14,
    ce_blocks: int = 3,
    ce_symbols: int = 256,
    seed: int = 0,
) -> dict:
    """Largest common SINDR each design can give when sensing is ignored (dB)."""
    limits = drive_limits(scn.amp) if limits is None else limits
    out = {}
    w_lin = {}
    for name, hardware, p_elem in (
        ("D0", "total", 1.0),
        ("D1", "per_element", 1.0),
        ("D1c", "per_element", limits.p_out_max),
    ):
        res = solve_first_order(scn, None, hardware, p_elem=p_elem)
        out[name] = _db(res.value)
        w_lin[name] = res.w
    best = -np.inf
    for backoff_db in backoff_grid(scn.amp, limits.p_gauss, backoff_points):
        res = solve_first_order(scn, None, "per_element", p_elem=10.0 ** (-backoff_db / 10.0))
        w_in, _ = compensate_drive(scn.amp, res.w, limits.p_gauss)
        best = max(best, float(evaluate(scn, w_in).sindr.min()))
    out["D2"] = _db(best)
    res = solve_first_order(scn, None, "amplifier", w0=w_lin["D1c"], p_drive_max=limits.p_gauss)
    out["D3"] = _db(evaluate(scn, res.w).sindr.min())
    pooled = solve_blocks(
        scn,
        None,
        ce_blocks,
        ce_symbols,
        np.random.default_rng(seed),
        a_out=limits.a_out,
        w_init=w_lin["D1c"],
    )
    out["D4"] = _db(pooled.sindr.min())
    return out
