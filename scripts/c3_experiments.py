"""Experiments of candidate C3 (payload-aware LEO ISAC transmit design).

    uv run python scripts/c3_experiments.py b1          # E1: per-element against total power
    uv run python scripts/c3_experiments.py fronts      # E2, E4: fronts of all designs
    uv run python scripts/c3_experiments.py limits      # E2b: sweep of the emission limit
    uv run python scripts/c3_experiments.py pattern     # E3: where the distortion goes
    uv run python scripts/c3_experiments.py robustness  # E5: checks of the model assumptions
    uv run python scripts/c3_experiments.py all

Every experiment writes one JSON file per case under results/c3/data; existing files are kept
unless --force is given, so an interrupted run can be continued. scripts/c3_report.py turns the
files into tables and figures. Numerical libraries are limited to one thread per process and
the cases run in --workers processes.
"""

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault(
    "XLA_FLAGS", "--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
)

import numpy as np  # noqa: E402

from satisac import link, metrics, pa, scenarios, study, symbols  # noqa: E402
from satisac.designs.backoff import best_backoff, design_with_backoff  # noqa: E402
from satisac.designs.certificate import dual_bound  # noqa: E402
from satisac.designs.constant_envelope import (  # noqa: E402
    drive_for_amplitude,
    pool,
    solve_constant_envelope,
)
from satisac.designs.firstorder import solve_first_order  # noqa: E402
from satisac.evaluate import evaluate, evaluate_monte_carlo  # noqa: E402
from satisac.scenario import Scenario  # noqa: E402

SEED = 20261222
# SINDR targets, in dB below the best max-min SINDR of the amplifier-limited designs
OFFSETS_DB = (22.0, 17.0, 13.0, 10.0, 7.5, 5.5, 4.0, 3.0, 2.0, 1.2, 0.6, 0.2)
DC_CAPS = (0.6, 0.45)
ACLR_SWEEP_DB = (None, 18.0, 21.0, 24.0, 27.0, 30.0, 35.0)
# fronts that also get the waveform-level baseline D2c (clipping and filtering)
CFR_FRONTS = (
    "s8_nadir_p2_k4",
    "s8_fixed_p2_k4",
    "s8_nadir_p2_k4_free",
    "s8_fixed_p2_k4_free",
    "s8_nadir_p3_k4",
    "s8_nadir_soft_k4",
)
QUICK_CFR = {"margins_db": (0.5, 2.0), "clip_grid_db": (0.0, 3.0), "n_symbols": 256}


def _db(x):
    return float(10.0 * np.log10(x))


def _amp(spec: dict):
    return pa.SoftLimiter() if spec.get("amp") == "soft" else pa.Rapp(spec["p"])


def _limits(spec: dict) -> study.DriveLimits:
    """Drive limits of a case: from its leakage limit, or 10 dB overdrive if that is ``None``."""
    return study.drive_limits(_amp(spec), spec.get("aclr", study.ACLR_MIN_DB))


def _scenario(spec: dict) -> Scenario:
    return scenarios.build(
        spec["key"],
        _amp(spec),
        n_users=spec.get("n_users", 4),
        spacing_bw=spec.get("spacing_bw", 1.5),
        target_offset_bw=tuple(spec.get("target_offset_bw", (0.75, -0.9))),
    )


def _meta(scn: Scenario) -> dict:
    payload = scn.meta["payload"]
    return {
        "n": scn.n,
        "k": scn.k,
        "full_beam_snr_db": scn.meta["full_beam_snr_db"],
        "p_sat_w": payload.p_sat_w,
        "payload": payload.name,
        "terminal": scn.meta["terminal"].name,
        "elevation_deg": scn.meta["elevation_deg"],
        "beamwidth_u": scn.meta["beamwidth_u"],
        "user_u": scn.user_u.tolist(),
        "target_u": scn.target_u.tolist(),
        "user_gain": scn.user_gain.tolist(),
    }


# --------------------------------------------------------------------------- workers


def _work_max_min(spec):
    scn = _scenario(spec)
    return study.max_min(
        scn, _limits(spec), backoff_points=spec.get("backoff_points", 14), seed=SEED
    )


def _work_point(spec, gamma_db, dc_caps, designs):
    scn = _scenario(spec)
    return study.point(
        scn,
        gamma_db,
        _limits(spec),
        backoff_points=spec.get("backoff_points", 14),
        dc_caps=dc_caps,
        ce_symbols=spec.get("ce_symbols", 256),
        shaped_symbols=spec.get("shaped_symbols", 2048),
        seed=SEED,
        designs=designs,
    )


def _work_cfr(spec, gamma_db, dc_caps):
    scn = _scenario(spec)
    return study.linear_cfr(
        scn,
        10.0 ** (gamma_db / 10.0),
        spec.get("aclr", 24.0),
        dc_caps=dc_caps,
        seed=SEED,
        **spec.get("cfr", {}),
    )


def _work_b1(case):
    """Loss of the per-element limit for one geometry and one target; with certificates."""
    payload, terminal = scenarios.REFERENCE[case["key"]][:2]
    arr = payload.array
    bw = arr.beamwidth_u()[0]
    centre = scenarios.cell_centre(payload, 85.0)
    users = centre + bw * np.asarray(case["users_bw"], dtype=float)
    target = centre + bw * np.asarray(case["target_bw"], dtype=float)
    g = scenarios.user_gain(payload, terminal, users)
    scn = Scenario(arr, users, g, target[None, :], pa.Linear(), n_sense=2)
    gamma = 10.0 ** (case["gamma_db"] / 10.0)
    out = dict(case)
    for name, hardware in (("D0", "total"), ("D1", "per_element")):
        res = solve_first_order(scn, gamma, hardware)
        out[name] = {"feasible": bool(res.feasible)}
        if res.feasible:
            bound, _ = dual_bound(scn, res.w, gamma, hardware)
            p = np.sum(np.abs(res.w) ** 2, axis=1)
            out[name] |= {
                "gs": res.value / scn.n**2,
                "gs_dual_bound": bound / scn.n**2,
                "element_power_spread_db": _db(p.max() / p.min()),
            }
    if out["D0"]["feasible"] and out["D1"]["feasible"]:
        out["loss_db"] = _db(out["D0"]["gs"] / out["D1"]["gs"])
        # certified interval of the loss from the two primal values and the two dual bounds
        out["loss_db_min"] = _db(out["D0"]["gs"] / out["D1"]["gs_dual_bound"])
        out["loss_db_max"] = _db(out["D0"]["gs_dual_bound"] / out["D1"]["gs"])
    return out


def _work_pattern(spec, gamma_db, grid):
    """Radiation of the linear part and of the distortion for D2 (best back-off) and D3."""
    payload = scenarios.REFERENCE[spec["key"]][0]
    arr = payload.array
    bw = arr.beamwidth_u()[0]
    centre = scenarios.cell_centre(payload, 85.0)
    users = centre + bw * np.asarray(spec["users_bw"], dtype=float)
    target = centre + bw * np.asarray(spec["target_bw"], dtype=float)
    g = scenarios.user_gain(payload, scenarios.REFERENCE[spec["key"]][1], users)
    scn = Scenario(arr, users, g, target[None, :], _amp(spec), n_sense=2)
    gamma = 10.0 ** (gamma_db / 10.0)
    span = spec.get("span_bw", 4.5) * bw
    axis = np.linspace(-span, span, grid)
    uu = np.stack(np.meshgrid(centre[0] + axis, centre[1] + axis, indexing="ij"), axis=-1)
    visible = np.sum(uu**2, axis=-1) <= 1.0
    earth = np.sum(uu**2, axis=-1) <= np.sin(link.max_nadir_angle(payload.altitude_m)) ** 2
    out = {"spec": spec, "gamma_db": gamma_db, "axis_bw": (axis / bw).tolist(), "designs": {}}
    out["users_bw"] = spec["users_bw"]
    out["target_bw"] = spec["target_bw"]
    limits = _limits(spec)
    out["limits"] = limits.label
    best, _, _ = best_backoff(
        scn, gamma, None, study.DEFAULT_MARGIN_GRID_DB, p_drive_max=limits.p_gauss
    )
    naive = design_with_backoff(scn, gamma, 0.0, reference="input")
    d1c = solve_first_order(scn, gamma, "per_element", p_elem=limits.p_out_max)
    candidates = {"D2 naive (design fed to the inputs at saturation)": naive.w}
    candidates["D2"] = None if best is None else best.w
    starts = [("D2", None if best is None else best.w), ("D1c", d1c.w), ("D1c x 0.7", 0.7 * d1c.w)]
    candidates["D3"] = study._amplifier_aware(scn, gamma, starts, limits, 512, SEED)[1]
    for name, w in candidates.items():
        if w is None:
            continue
        ev = evaluate(scn, w)
        lin = (ev.b[:, None] * w) @ (ev.b[:, None] * w).conj().T
        pat_lin = metrics.radiation_pattern(arr, lin, uu.reshape(-1, 2)).reshape(grid, grid)
        pat_dis = metrics.radiation_pattern(arr, ev.c_d, uu.reshape(-1, 2)).reshape(grid, grid)
        pat_lin = np.where(visible, pat_lin, 0.0) / scn.n**2
        pat_dis = np.where(visible, pat_dis, 0.0) / scn.n**2
        at_users = np.real(np.einsum("ki,ij,kj->k", scn.hh, ev.c_d, scn.hh.conj()))
        out["designs"][name] = {
            "gs": ev.sensing_gain / scn.n**2,
            "gs_linear_part": ev.sensing_gain_linear / scn.n**2,
            "gs_distortion_part": float(np.min(ev.illum_distortion)) / scn.n**2,
            "min_sindr_db": _db(ev.sindr.min()),
            "obo_db": _db(1.0 / np.mean(ev.p_out)),
            "mean_drive_db": _db(np.mean(ev.p_in)),
            "distortion_share_of_radiated": float(ev.radiated_distortion / ev.radiated),
            "distortion_to_noise_at_users_db": [_db(v) for v in at_users],
            "distortion_peak_over_linear_peak_db": _db(pat_dis.max() / pat_lin.max()),
            "distortion_share_inside_earth_disc_of_grid": float(
                pat_dis[earth].sum() / pat_dis[visible].sum()
            ),
            "pattern_linear": np.round(pat_lin, 7).tolist(),
            "pattern_distortion": np.round(pat_dis, 7).tolist(),
        }
    return out


def _work_robustness(spec, gamma_db, quick):
    """Checks of the modelling assumptions at one operating point."""
    scn = _scenario(spec)
    gamma = 10.0 ** (gamma_db / 10.0)
    out = {"spec": spec, "gamma_db": gamma_db, "meta": _meta(scn)}
    limits = _limits(spec)
    out["limits"] = limits.label
    d1 = solve_first_order(scn, gamma, "per_element", p_elem=limits.p_out_max)
    best, _, _ = best_backoff(
        scn, gamma, None, study.DEFAULT_MARGIN_GRID_DB, p_drive_max=limits.p_gauss
    )
    starts = [("D2", None if best is None else best.w), ("D1c", d1.w), ("D1c x 0.7", 0.7 * d1.w)]
    rec3, w3 = study._amplifier_aware(scn, gamma, starts, limits, 512, SEED)
    linear = {"D2": None if best is None else best.w, "D3": w3}
    n_mc = 100_000 if quick else 400_000
    n_wave = 2048 if quick else 8192

    # (a) series truncation and quadrature order of the analytical model
    out["truncation"] = []
    for qmax, order in ((4, 64), (8, 64), (16, 96), (32, 160)):
        if w3 is None:
            break
        ev = evaluate(scn, w3, qmax=qmax, order=order)
        row = {"qmax": qmax, "order": order, "gs": ev.sensing_gain / scn.n**2}
        out["truncation"].append(row | {"min_sindr_db": _db(ev.sindr.min())})

    # (b) analytical model against time-domain simulation, Gaussian and finite alphabets
    out["time_domain"] = {}
    for name, w in linear.items():
        if w is None:
            continue
        ev = evaluate(scn, w)
        rows = {"model": {"gs": ev.sensing_gain / scn.n**2, "min_sindr_db": _db(ev.sindr.min())}}
        for kind in symbols.KINDS:
            mc = evaluate_monte_carlo(scn, w, n_mc, np.random.default_rng(SEED + 1), kind=kind)
            rows[kind] = {
                "gs": float(mc.illum_total.min()) / scn.n**2,
                "min_sindr_db": _db(mc.sindr.min()),
            }
        out["time_domain"][name] = rows

    # (c) pulse shaping: linear designs, with a long block
    out["pulse_shaped"] = {}
    for name, w in linear.items():
        if w is None:
            continue
        ev = evaluate(scn, w)
        out["pulse_shaped"][name] = {
            "symbol_rate": {
                "gs": ev.sensing_gain / scn.n**2,
                "min_sindr_db": _db(ev.sindr.min()),
                "dc_load": ev.dc_load,
            },
            "shaped": study.shaped_linear(scn, w, n_wave, SEED + 2),
        }

    # (d) constant envelope: block length, number of pooled blocks, alphabet, drive level
    out["constant_envelope"] = {"block_length": [], "pooled": [], "alphabet": [], "shaped": []}
    lengths = (64, 256) if quick else (64, 128, 256, 512, 1024)
    blocks = {}
    for n_sym in lengths:
        ce = solve_constant_envelope(
            scn, gamma, n_sym, np.random.default_rng(SEED), a_out=limits.a_out, w_init=d1.w
        )
        blocks[n_sym] = ce
        out["constant_envelope"]["block_length"].append(
            {
                "n_symbols": n_sym,
                "feasible": bool(ce.info["feasible"]),
                "gs": ce.sensing_gain / scn.n**2,
                "min_sindr_db": _db(ce.sindr.min()),
                "seconds": float(ce.info["seconds"]),
            }
        )
    first = blocks[256]
    rng_blocks = np.random.default_rng(SEED + 3)
    more = [first]
    for n_blocks in (1, 2, 4) if quick else (1, 2, 4, 8):
        while len(more) < n_blocks:
            more.append(
                solve_constant_envelope(
                    scn, gamma, 256, rng_blocks, a_out=limits.a_out, w_init=d1.w, gain=first.gain
                )
            )
        pooled = pool(scn, more[:n_blocks])
        out["constant_envelope"]["pooled"].append(
            {
                "blocks": n_blocks,
                "feasible": bool(pooled.feasible),
                "gs": pooled.sensing_gain / scn.n**2,
                "min_sindr_db": _db(pooled.sindr.min()),
                "block_sindr_db": [_db(b.sindr.min()) for b in pooled.blocks],
                "shaped": study.shaped_blocks(scn, pooled),
            }
        )
    for kind in ("qpsk", "16apsk"):
        ce = solve_constant_envelope(
            scn,
            gamma,
            256,
            np.random.default_rng(SEED),
            a_out=limits.a_out,
            w_init=d1.w,
            kind=kind,
            orthogonal=False,
        )
        row = {"kind": kind, "feasible": bool(ce.info["feasible"])}
        row |= {"gs": ce.sensing_gain / scn.n**2, "min_sindr_db": _db(ce.sindr.min())}
        out["constant_envelope"]["alphabet"].append(row)
    ce = blocks[max(lengths)]
    r_sat = drive_for_amplitude(scn.amp, ce.a_out)
    for drive_db in (-12.0, -9.0, -6.0, -3.0, -1.0, 0.0, 1.0, 2.0, 3.0, 6.0, 10.0):
        # mean input power of every element = 10**(drive_db/10) (saturation input power = 1)
        x = 10.0 ** (drive_db / 20.0) * ce.y / ce.a_out
        out["constant_envelope"]["shaped"].append(
            {"drive_db": drive_db} | study._shaped(scn, x, ce.symbols)
        )
    out["constant_envelope"]["symbol_rate"] = {
        "gs": ce.sensing_gain / scn.n**2,
        "min_sindr_db": _db(ce.sindr.min()),
        "dc_load": ce.a_out,
        "symbol_rate_drive_db": _db(r_sat**2),
    }

    # (e) the two ways of driving a distortion-unaware design
    out["d2_reference"] = {}
    for reference in ("output", "input"):
        grid = None if reference == "output" else tuple(np.arange(-6.0, 12.01, 1.5))
        res, ev, _ = best_backoff(
            scn,
            gamma,
            grid,
            study.DEFAULT_MARGIN_GRID_DB,
            reference=reference,
            p_drive_max=limits.p_gauss if reference == "output" else 10.0,
        )
        if res is None:
            out["d2_reference"][reference] = {"feasible": False}
            continue
        out["d2_reference"][reference] = {
            "feasible": True,
            "gs": ev.sensing_gain / scn.n**2,
            "min_sindr_db": _db(ev.sindr.min()),
            "mean_drive_db": _db(np.mean(ev.p_in)),
            "max_drive_db": _db(np.max(ev.p_in)),
            "shaped": study.shaped_linear(scn, res.w, 2048, SEED),
        }
    out["D3"] = {k: v for k, v in rec3.items() if k != "starts"}
    return out


# --------------------------------------------------------------------------- drivers


def _run(pool, jobs: dict, label: str) -> dict:
    """Run ``{key: (function, args)}`` in the pool; returns ``{key: result}`` and reports progress."""
    start = time.perf_counter()
    futures = {pool.submit(fn, *args): key for key, (fn, args) in jobs.items()}
    results = {}
    for i, fut in enumerate(as_completed(futures), 1):
        results[futures[fut]] = fut.result()
        print(
            f"  [{label}] {i}/{len(futures)} done, {time.perf_counter() - start:.0f} s", flush=True
        )
    return results


def run_b1(pool, out: Path, quick: bool, force: bool) -> None:
    path = out / "b1_per_element.json"
    if path.exists() and not force:
        return
    seps = (0.2, 0.6, 1.2) if quick else tuple(np.round(np.arange(0.1, 2.01, 0.1), 2))
    gammas = (5.0,) if quick else (0.0, 5.0, 10.0)
    keys = ("s8_nadir",) if quick else ("s8_nadir", "s16_nadir")
    cases = []
    for key in keys:
        for g in gammas:
            for sep in seps:
                if key == "s16_nadir" and round(sep * 10) % 2:
                    continue
                cases.append(
                    {
                        "sweep": "user-user",
                        "key": key,
                        "gamma_db": g,
                        "sep_bw": float(sep),
                        "users_bw": [[-sep / 2, 0.0], [sep / 2, 0.0]],
                        "target_bw": [0.0, 1.5],
                    }
                )
                cases.append(
                    {
                        "sweep": "user-target",
                        "key": key,
                        "gamma_db": g,
                        "sep_bw": float(sep),
                        "users_bw": [[0.0, 0.0]],
                        "target_bw": [float(sep), 0.0],
                    }
                )
    jobs = {i: (_work_b1, (c,)) for i, c in enumerate(cases)}
    res = _run(pool, jobs, "b1")
    _save(path, {"cases": [res[i] for i in range(len(cases))]})


def front_specs(quick: bool) -> list[dict]:
    """Cases of the front experiment. ``aclr: None`` means no emission limit (10 dB overdrive)."""
    if quick:
        return [
            {
                "name": "quick",
                "key": "s8_nadir",
                "p": 2.0,
                "n_users": 2,
                "offsets": (9.0, 2.0),
                "backoff_points": 6,
                "ce_symbols": 96,
                "shaped_symbols": 512,
                "cfr": QUICK_CFR,
            }
        ]
    short = OFFSETS_DB[1::2]
    specs = [
        {"name": "s8_nadir_p2_k4", "key": "s8_nadir", "p": 2.0, "caps": DC_CAPS},
        {"name": "s8_fixed_p2_k4", "key": "s8_fixed", "p": 2.0, "caps": DC_CAPS},
        {"name": "s8_mid_p2_k4", "key": "s8_mid", "p": 2.0},
        {"name": "s8_nadir_p2_k4_free", "key": "s8_nadir", "p": 2.0, "aclr": None},
        {"name": "s8_fixed_p2_k4_free", "key": "s8_fixed", "p": 2.0, "aclr": None},
        {"name": "s8_nadir_p3_k4", "key": "s8_nadir", "p": 3.0, "offsets": short},
        {"name": "s8_nadir_soft_k4", "key": "s8_nadir", "p": 0.0, "amp": "soft", "offsets": short},
    ]
    for k in (2, 7):
        name = f"s8_nadir_p2_k{k}"
        specs.append({"name": name, "key": "s8_nadir", "p": 2.0, "n_users": k, "offsets": short})
    specs.append(
        {
            "name": "s16_nadir_p2_k4",
            "key": "s16_nadir",
            "p": 2.0,
            "offsets": (13.0, 5.5, 2.0),
            "backoff_points": 8,
            "ce_symbols": 192,
            "shaped_symbols": 768,
        }
    )
    return specs


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)


def _cached(path: Path, fn, *args):
    """Run ``fn(*args)`` unless ``path`` holds its result already; the result is stored there."""
    if path.exists():
        return json.loads(path.read_text())
    result = fn(*args)
    _save(path, result)
    return result


def run_fronts(pool, out: Path, quick: bool, force: bool, only=None) -> None:
    """Fronts of every case. Each point is cached on disk, so an interrupted run can continue."""
    specs = [s for s in front_specs(quick) if only is None or s["name"] in only]
    todo = [s for s in specs if force or not (out / f"front_{s['name']}.json").exists()]
    if not todo:
        return
    cache = out / "points"
    if force:
        for s in todo:
            for f in cache.glob(f"{s['name']}__*.json"):
                f.unlink()
    jobs = {
        s["name"]: (_cached, (cache / f"{s['name']}__maxmin.json", _work_max_min, s)) for s in todo
    }
    mm = _run(pool, jobs, "max-min")
    jobs = {}
    designs = ("D0", "D1", "D1c", "D2", "D3", "D4")
    for s in todo:
        top = max(mm[s["name"]][d] for d in ("D2", "D3", "D4"))
        for off in s.get("offsets", OFFSETS_DB):
            args = (s, round(top - off, 3), tuple(s.get("caps", ())), designs)
            path = cache / f"{s['name']}__{off:g}.json"
            jobs[(s["name"], off)] = (_cached, (path, _work_point, *args))
    res = _run(pool, jobs, "fronts")
    for s in todo:
        points = [res[(s["name"], off)] for off in s.get("offsets", OFFSETS_DB)]
        lim = _limits(s)
        data = {"spec": s, "meta": _meta(_scenario(s)), "max_min_db": mm[s["name"]]}
        data["limits"] = {
            "label": lim.label,
            "gauss_drive_db": _db(lim.p_gauss),
            "ce_obo_db": _db(1.0 / lim.a_out**2),
            "p_out_max": lim.p_out_max,
        }
        _save(out / f"front_{s['name']}.json", data | {"points": points})


def run_limits(pool, out: Path, quick: bool, force: bool) -> None:
    """All designs at fixed targets while the emission limit is swept."""
    path = out / "limits.json"
    if path.exists() and not force:
        return
    base = {"key": "s8_nadir", "p": 2.0, "n_users": 2 if quick else 4}
    if quick:
        base |= {"backoff_points": 6, "ce_symbols": 96, "shaped_symbols": 512}
    sweep = (None, 24.0) if quick else ACLR_SWEEP_DB
    gammas = (0.0,) if quick else (-3.0, 3.0)
    designs = ("D1", "D1c", "D2", "D3", "D4")
    jobs = {}
    for aclr in sweep:
        for g in gammas:
            key = f"{'none' if aclr is None else f'{aclr:g}'}_{g:g}"
            jobs[key] = (_work_point, (base | {"aclr": aclr}, g, (), designs))
    res = _run(pool, jobs, "limits")
    _save(path, {"spec": base, "aclr_db": list(sweep), "gamma_db": list(gammas), "points": res})


def run_cfr(pool, out: Path, quick: bool, force: bool) -> None:
    """Add the waveform-level baseline D2c to the stored fronts and to the limit sweep.

    Runs after ``fronts`` and ``limits``: it reads their files, computes D2c for every stored
    operating point (cached per point) and writes the records back under ``designs``.
    """
    cache = out / "points"
    names = ("quick",) if quick else CFR_FRONTS
    files = {n: out / f"front_{n}.json" for n in names if (out / f"front_{n}.json").exists()}
    data = {n: json.loads(f.read_text()) for n, f in files.items()}
    jobs = {}
    for n, d in data.items():
        if not force and all("D2c" in p["designs"] for p in d["points"]):
            continue
        caps = tuple(d["spec"].get("caps", ()))
        for i, p in enumerate(d["points"]):
            path = cache / f"{n}__cfr_{p['gamma_db']:g}.json"
            if force and path.exists():
                path.unlink()
            jobs[("front", n, i)] = (_cached, (path, _work_cfr, d["spec"], p["gamma_db"], caps))
    lim_path = out / "limits.json"
    lim = json.loads(lim_path.read_text()) if lim_path.exists() else None
    if lim and (force or not all("D2c" in p["designs"] for p in lim["points"].values())):
        for key, p in lim["points"].items():
            aclr = None if key.startswith("none") else float(key.split("_")[0])
            spec = lim["spec"] | {"aclr": aclr} | ({"cfr": QUICK_CFR} if quick else {})
            path = cache / f"limits__cfr_{key}.json"
            if force and path.exists():
                path.unlink()
            jobs[("limits", key, 0)] = (_cached, (path, _work_cfr, spec, p["gamma_db"], ()))
    if not jobs:
        return
    res = _run(pool, jobs, "cfr")
    for (kind, name, i), rec in res.items():
        target = data[name]["points"][i] if kind == "front" else lim["points"][name]
        target["designs"].update(rec)
    for n, d in data.items():
        _save(files[n], d)
    if lim:
        _save(lim_path, lim)


def run_redo(pool, out: Path, designs, only=None) -> None:
    """Recompute some designs of the stored fronts and replace their records.

    For a change that touches one design only (a full run with ``--force`` gives the same
    files). Fronts are chosen with ``--only``; by default those with DC caps. Prints the
    largest change of the illumination per record name.
    """
    change = {}
    for path in sorted(out.glob("front_*.json")):
        d = json.loads(path.read_text())
        name, caps = d["spec"]["name"], tuple(d["spec"].get("caps", ()))
        if (only and name not in only) or (not only and not caps):
            continue
        jobs = {
            i: (_work_point, (d["spec"], p["gamma_db"], caps, tuple(designs)))
            for i, p in enumerate(d["points"])
        }
        for i, res in _run(pool, jobs, f"redo {name}").items():
            old = d["points"][i]["designs"]
            for key, rec in res["designs"].items():
                if key.split("@")[0] not in designs:
                    continue
                before = old.get(key, {})
                if rec.get("feasible") and before.get("feasible"):
                    delta = abs(_db(rec["gs"]) - _db(before["gs"]))
                    change[key] = max(change.get(key, 0.0), delta)
                elif rec.get("feasible") != before.get("feasible"):
                    print(
                        f"  {name} {p_label(d, i)} {key}: feasible {before.get('feasible')}"
                        f" -> {rec.get('feasible')}"
                    )
                old[key] = rec
        _save(path, d)
    for key, delta in sorted(change.items()):
        print(f"  largest change of G_s, {key}: {delta:.3f} dB")


def p_label(d: dict, i: int) -> str:
    return f"target {d['points'][i]['gamma_db']:.2f} dB"


def run_pattern(pool, out: Path, quick: bool, force: bool) -> None:
    path = out / "pattern.json"
    if path.exists() and not force:
        return
    grid = 41 if quick else 121
    # two users on the x axis; third-order products of the user beams fall at 2 u1 - u2 = -2.7
    # and 2 u2 - u1 = +2.7 beamwidths. "on": the sensing direction sits on one of them.
    base = {"key": "s8_fixed", "p": 2.0, "users_bw": [[-0.9, 0.0], [0.9, 0.0]]}
    cases = {"on": [2.7, 0.0], "off": [0.0, 2.7]}
    limit_cases = {"aclr": study.ACLR_MIN_DB, "free": None}
    if quick:
        cases = {"on": cases["on"]}
        limit_cases = {"aclr": study.ACLR_MIN_DB}
    gammas = (8.0,) if quick else (4.0, 8.0)
    jobs = {}
    for name, target in cases.items():
        for lim, aclr in limit_cases.items():
            for g in gammas:
                spec = base | {"target_bw": target, "aclr": aclr}
                jobs[f"{name}_{lim}_{g:g}"] = (_work_pattern, (spec, g, grid))
    _save(path, _run(pool, jobs, "pattern"))


def run_robustness(pool, out: Path, quick: bool, force: bool) -> None:
    path = out / "robustness.json"
    if path.exists() and not force:
        return
    spec = {"key": "s8_nadir", "p": 2.0, "n_users": 2 if quick else 4}
    gammas = (0.0,) if quick else (-3.0, 3.0)
    jobs = {f"{g:g}": (_work_robustness, (spec, g, quick)) for g in gammas}
    _save(path, _run(pool, jobs, "robustness"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "what", choices=("b1", "fronts", "limits", "pattern", "robustness", "cfr", "redo", "all")
    )
    parser.add_argument("--designs", nargs="*", default=("D2",), help="designs for 'redo'")
    parser.add_argument("--quick", action="store_true", help="tiny grids, for a smoke test")
    parser.add_argument("--force", action="store_true", help="recompute existing files")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--out", type=Path, default=Path("results/c3/data"))
    parser.add_argument("--only", nargs="*", help="front names to run (default: all)")
    args = parser.parse_args(argv)
    out = args.out / "quick" if args.quick and args.out == Path("results/c3/data") else args.out
    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        if args.what in ("b1", "all"):
            run_b1(pool, out, args.quick, args.force)
        if args.what in ("pattern", "all"):
            run_pattern(pool, out, args.quick, args.force)
        if args.what in ("robustness", "all"):
            run_robustness(pool, out, args.quick, args.force)
        if args.what in ("limits", "all"):
            run_limits(pool, out, args.quick, args.force)
        if args.what in ("fronts", "all"):
            run_fronts(pool, out, args.quick, args.force, args.only)
        if args.what in ("cfr", "all"):
            run_cfr(pool, out, args.quick, args.force)
        if args.what == "redo":
            run_redo(pool, out, args.designs, args.only)
    print(f"done in {time.perf_counter() - start:.0f} s; files in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
