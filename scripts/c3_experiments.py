"""Experiments of candidate C3 (payload-aware LEO ISAC transmit design).

    uv run python scripts/c3_experiments.py b1          # E1: per-element against total power
    uv run python scripts/c3_experiments.py fronts      # E2, E4: fronts of all designs
    uv run python scripts/c3_experiments.py limits      # E2b: sweep of the emission limit
    uv run python scripts/c3_experiments.py pattern     # E3: where the distortion goes
    uv run python scripts/c3_experiments.py robustness  # E5: checks of the model assumptions
    uv run python scripts/c3_experiments.py all
    uv run python scripts/c3_experiments.py all --evm-rule 16qam --out DIR   # sensitivity run

Every experiment writes one JSON file per case under results/c3/data, and the points of a front
are cached one by one, so an interrupted run can be continued. Every file carries a ``cache_key``
made of the case, the targets, the caps, the designs, the seed, the block sizes, a hash of the
sources ``src/satisac/**/*.py`` and a hash of the worker function and its helpers. A file is kept
only if its key is the current one; otherwise it is computed again. --force computes it again in
any case.
scripts/c3_report.py turns the files into tables and figures. Numerical libraries are limited to
one thread per process and the cases run in --workers processes.
"""

import argparse
import dataclasses
import functools
import hashlib
import inspect
import json
import math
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

from satisac import link, metrics, pa, scenarios, study, symbols, waveform  # noqa: E402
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
SHAPED_SYMBOLS = 2048  # Gaussian symbols of the pulse-shaped evaluation of D2 and D3
CE_SYMBOLS, CE_BLOCKS = 256, 3  # block length and number of blocks of D4
FRONT_DESIGNS = ("D0", "D1", "D1c", "D2", "D3", "D4")
LIMIT_DESIGNS = ("D1", "D1c", "D2", "D3", "D4")
# SINDR targets, in dB below the best max-min SINDR of the amplifier-limited designs
OFFSETS_DB = (22.0, 17.0, 13.0, 10.0, 7.5, 5.5, 4.0, 3.0, 2.0, 1.2, 0.6, 0.2)
# Ku band: targets in dB below the largest common SINDR of the bound D1c (``targets_below``). That
# value (14.4 dB for Rapp s = 2) needs no design and moves with the link budget, 4 dB above that of
# the S-band case. The range follows from a run of the max-min stage. Low end: 24 dB below, the
# bound has lost less than 0.01 dB of its illumination, so the front is flat from there down. High
# end: D2, D3 and D4 reach their own max-min values 4.2, 4.0 and 2.9 dB below that of D1c, so the
# last targets lie just inside the ends of the fronts of D2 (4.2) and D4 (3.0).
KU_OFFSETS_DB = (24.0, 19.0, 15.0, 12.0, 10.0, 8.5, 7.0, 6.0, 5.0, 4.2, 3.5, 3.0)
DC_CAPS = (0.6, 0.45)
ACLR_SWEEP_DB = (None, 16.0, 18.0, 21.0, 24.0, 27.0, 30.0, 35.0)
# Largest error-vector magnitude of a user as a rule of every case (DEC-36), or None: measured and
# reported only. ``--evm-rule`` replaces it for one run, for example by that of 16QAM, with a result
# directory of its own (:func:`use_evm_rule`). The value is part of every cache key.
EVM_RULE = waveform.EVM_QPSK
EVM_RULE_NAMES = {
    "qpsk": waveform.EVM_QPSK,
    "16qam": waveform.EVM_16QAM,
    "64qam": waveform.EVM_64QAM,
    "none": None,
}
DEFAULT_OUT = Path("results/c3/data")
SENSING_DIGITS = 6  # significant digits kept of the sensing records
# fronts that also get the waveform-level baseline D2c (clipping and filtering)
CFR_FRONTS = (
    "s8_nadir_p2_k4",
    "s8_fixed_p2_k4",
    "s8_nadir_p2_k4_free",
    "s8_fixed_p2_k4_free",
    "s8_nadir_p3_k4",
    "s8_nadir_soft_k4",
    "s8_nadir_p2_k4_obo3",
    "s8_nadir_p2_k4_obo7",
    "k8_vsat_p2_k4",
    "k8_vsat_p3_k4",
)
QUICK_SIZES = {"backoff_points": 6, "ce_symbols": 96, "shaped_symbols": 512}
QUICK_CFR = {"margins_db": (0.5, 2.0), "clip_grid_db": (0.0, 3.0), "n_symbols": 256}


def _db(x):
    return float(10.0 * np.log10(x))


def _amp(spec: dict):
    return pa.SoftLimiter() if spec.get("amp") == "soft" else pa.Rapp(spec["p"])


def evm_rule(text: str) -> float | None:
    """Value of ``--evm-rule``: a modulation by name, a ratio such as 0.125, or ``none``."""
    if text.lower() in EVM_RULE_NAMES:
        return EVM_RULE_NAMES[text.lower()]
    try:
        value = float(text)
    except ValueError:
        value = 0.0
    if not 0.0 < value < 1.0:
        names = ", ".join(EVM_RULE_NAMES)
        raise argparse.ArgumentTypeError(f"{text!r} is neither one of {names} nor a ratio below 1")
    return value


def use_evm_rule(value: float | None) -> None:
    """Set the error-vector magnitude rule of this process, for the main one and every worker."""
    global EVM_RULE
    EVM_RULE = value


def _emission(spec: dict) -> waveform.EmissionLimit | None:
    """Transmitter rules of a case: those of its band, with ``EVM_RULE``.

    ``spec["aclr"]`` replaces the leakage ratio of the band and leaves the mask in place;
    ``aclr: None`` means no emission rule at all.
    """
    if "aclr" in spec and spec["aclr"] is None:
        return None
    limit = scenarios.emission_limit(spec["key"], mask=True, evm_max=EVM_RULE)
    if "aclr" in spec:
        limit = dataclasses.replace(limit, aclr_min_db=float(spec["aclr"]))
    return limit


def _limits(spec: dict) -> study.DriveLimits:
    """Drive limits of a case: from its emission rules, or 10 dB overdrive without any."""
    return study.drive_limits(_amp(spec), _emission(spec))


@functools.cache
def _test_signals(amp, limit, yardstick: waveform.EmissionLimit) -> dict:
    """The Gaussian and the constant-envelope test signal at the drives permitted by ``limit``.

    For each: drive (dB), error-vector magnitude (ratio), leakage ratio (dB) and margin to the
    emission mask (dB). ``yardstick`` holds the mask and the occupancy both are measured with,
    so that they are known as well where they are no rule. The drives are those of the drive caps:
    they follow from :func:`satisac.study.drive_rules`, which leaves out the error-vector magnitude.
    That is a rule for the signal of a user, which these single-element signals are not; the value
    they show is a diagnostic.
    """
    limit = study.drive_rules(limit)
    measure = dataclasses.replace(yardstick, aclr_min_db=0.0, evm_max=None)
    out = {}
    for kind in ("gaussian", "ce"):
        drive = waveform.compliant_drive(amp, limit, kind)
        seen = waveform.stream_margins(amp, drive, measure, kind)
        out[kind] = {
            "drive_db": _db(drive),
            "evm": seen["evm_value"],
            "aclr_db": seen["aclr"],
            "mask_margin_db": seen["mask"],
        }
    return out


def _limits_record(spec: dict, lim: study.DriveLimits | None = None) -> dict:
    """The drive limits as stored with every point and every front (powers in saturation units).

    ``p_out_gauss`` and ``p_out_max`` are the symbol-rate design values; ``p_out_gauss_shaped``
    and ``p_out_ce_shaped`` are the mean output powers of the pulse-shaped signals at their
    compliant drives. ``emission`` holds the rules (None without any) and ``signals`` the two
    test signals at these drives (:func:`_test_signals`) with the rule that stops each
    (``binding``).
    """
    lim = _limits(spec) if lim is None else lim
    entry = {
        "label": lim.label,
        "gauss_drive_db": _db(lim.p_gauss),
        "ce_obo_db": _db(1.0 / lim.a_out**2),
        "p_out_max": float(lim.p_out_max),
        "p_out_gauss": float(pa.output_power(_amp(spec), np.asarray(lim.p_gauss))),
    }
    for name in ("p_out_gauss_shaped", "p_out_ce_shaped"):
        value = getattr(lim, name, None)
        if value is not None:
            entry[name] = float(value)
    entry["emission"] = None if lim.emission is None else dataclasses.asdict(lim.emission)
    signals = _test_signals(_amp(spec), lim.emission, scenarios.emission_limit(spec["key"]))
    binding = {"gaussian": lim.binding_gauss, "ce": lim.binding_ce}
    entry["signals"] = {k: {"binding": binding[k]} | v for k, v in signals.items()}
    return entry


def _run_settings(spec: dict) -> dict:
    """Seed and block sizes behind the records of a front or of the limit sweep."""
    return {
        "seed": SEED,
        "linear_shaped_symbols": spec.get("shaped_symbols", SHAPED_SYMBOLS),
        "ce_blocks": CE_BLOCKS,
        "ce_symbols": spec.get("ce_symbols", CE_SYMBOLS),
        "calibration_symbols": study.EVM_BLOCK * spec.get("shaped_symbols", SHAPED_SYMBOLS),
        "sindr_slack": study.SINDR_SLACK,
    }


def _scenario(spec: dict) -> Scenario:
    return scenarios.build(
        spec["key"],
        _amp(spec),
        n_users=spec.get("n_users", 4),
        spacing_bw=spec.get("spacing_bw", 1.5),
        target_offset_bw=tuple(spec.get("target_offset_bw", (0.75, -0.9))),
        reference_obo_db=spec.get("obo"),
    )


def _reference_point(spec: dict, payload: scenarios.Payload, lim: study.DriveLimits) -> dict:
    """Whether the reference EIRP can be reached within the emission rules of the case.

    The saturation power assumes that the 3GPP EIRP is radiated ``reference_obo_db`` below
    saturation. The rules ask a Gaussian signal for ``permitted_obo_gauss_db`` (design value).
    If that is more, the reference EIRP is out of reach of such a signal by ``shortfall_db``,
    and the case contradicts its own assumption by that amount.
    """
    permitted = -_db(float(pa.output_power(_amp(spec), np.asarray(lim.p_gauss))))
    short = max(0.0, permitted - payload.reference_obo_db)
    out = {
        "reference_obo_db": payload.reference_obo_db,
        "permitted_obo_gauss_db": permitted,
        "shortfall_db": short,
        "consistent": short == 0.0,
    }
    if short > 0.0:
        out["note"] = (
            f"Internally inconsistent by {short:.2f} dB: the 3GPP EIRP is assumed at "
            f"{payload.reference_obo_db:.2f} dB output back-off, while the emission rules "
            f"({lim.label}) ask a Gaussian signal for {permitted:.2f} dB."
        )
    return out


def _meta(scn: Scenario, spec: dict) -> dict:
    """Scenario, carrier, power and emission rules of a case, as stored with its results."""
    payload, terminal = scn.meta["payload"], scn.meta["terminal"]
    lim = _limits(spec)
    return {
        "n": scn.n,
        "k": scn.k,
        "full_beam_snr_db": scn.meta["full_beam_snr_db"],
        "p_sat_w": payload.p_sat_w,
        "payload": payload.name,
        "terminal": terminal.name,
        "elevation_deg": scn.meta["elevation_deg"],
        "beamwidth_u": scn.meta["beamwidth_u"],
        "user_u": scn.user_u.tolist(),
        "target_u": scn.target_u.tolist(),
        "user_gain": scn.user_gain.tolist(),
        "carrier_hz": payload.carrier_hz,
        "bandwidth_hz": payload.bandwidth_hz,
        "occupied_hz": payload.occupied_hz,
        "symbol_rate_hz": payload.symbol_rate_hz,
        "eirp_w": payload.eirp_w,
        "reference_obo_db": payload.reference_obo_db,
        "noise_temperature_k": terminal.t_sys_k,
        "emission": None if lim.emission is None else dataclasses.asdict(lim.emission),
        "binding": {"gaussian": lim.binding_gauss, "ce": lim.binding_ce},
        "reference_point": _reference_point(spec, payload, lim),
    }


# --------------------------------------------------------------------------- workers


def _work_max_min(spec):
    scn = _scenario(spec)
    return study.max_min(
        scn, _limits(spec), backoff_points=spec.get("backoff_points", 14), seed=SEED
    )


def _point(scn, spec, gamma_db, limits, dc_caps, designs):
    """:func:`satisac.study.point` with the settings of a case."""
    return study.point(
        scn,
        gamma_db,
        limits,
        backoff_points=spec.get("backoff_points", 14),
        dc_caps=dc_caps,
        ce_blocks=CE_BLOCKS,
        ce_symbols=spec.get("ce_symbols", CE_SYMBOLS),
        shaped_symbols=spec.get("shaped_symbols", SHAPED_SYMBOLS),
        seed=SEED,
        designs=designs,
    )


def _point_with_precoders(scn, spec, gamma_db, limits, designs):
    """``(records, precoders)`` of :func:`_point`: the calibrated designs and what they transmit.

    The driver returns plain numbers only. The function that makes the records of D2 and D3 is
    therefore replaced for the time of the call by one that also keeps the precoder it is given, so
    that the designs come from the same search and calibration as those of the fronts.
    """
    kept, make_record = {}, study._evaluated

    def keep(scn_, ev, w, *args, **extra):
        kept["D2" if "design_backoff_db" in extra else "D3"] = w
        return make_record(scn_, ev, w, *args, **extra)

    study._evaluated = keep
    try:
        records = _point(scn, spec, gamma_db, limits, (), designs)["designs"]
    finally:
        study._evaluated = make_record
    return records, {name: kept.get(name) for name in ("D2", "D3") if name in designs}


def _requirements(gamma_db, limits, sindr, evm) -> dict:
    """Pulse-shaped SINDR (dB) and error-vector magnitude of the calibration block (ratios given)
    against what the case asks for; ``rule`` is None where the second one is no rule."""
    rule = None if limits.emission is None else limits.emission.evm_max
    return {
        "sindr_measured_db": _db(sindr),
        "evm_measured": float(evm),
        "rule": rule,
        "meets_target": bool(sindr >= 10.0 ** (gamma_db / 10.0) * (1 - study.SINDR_SLACK)),
        "meets_rule": None if rule is None else bool(evm <= rule),
    }


def _work_point(spec, gamma_db, dc_caps, designs):
    scn = _scenario(spec)
    limits = _limits(spec)
    out = _point(scn, spec, gamma_db, limits, dc_caps, designs)
    out["limits"] = out.get("limits", {}) | _limits_record(spec, limits)
    return out


def _work_cfr(spec, gamma_db, dc_caps):
    scn = _scenario(spec)
    return study.linear_cfr(
        scn,
        10.0 ** (gamma_db / 10.0),
        _emission(spec),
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
    if out["D0"]["feasible"] and not out["D1"]["feasible"]:
        # is the target out of reach of the per-element design, or did the solver miss a point?
        best = solve_first_order(scn, None, "per_element")
        out["D1"]["max_min_db"] = _db(best.value)
    if out["D0"]["feasible"] and out["D1"]["feasible"]:
        out["loss_db"] = _db(out["D0"]["gs"] / out["D1"]["gs"])
        # certified interval of the loss from the two primal values and the two dual bounds
        out["loss_db_min"] = _db(out["D0"]["gs"] / out["D1"]["gs_dual_bound"])
        out["loss_db_max"] = _db(out["D0"]["gs_dual_bound"] / out["D1"]["gs"])
    return out


def _work_pattern(spec, gamma_db, grid):
    """Radiation of the linear part and of the distortion for D2 and D3.

    Both are the calibrated designs of the fronts (:func:`_point_with_precoders`): they meet the
    target, and the error-vector magnitude where it is a rule, after pulse shaping. One that does
    not exist is named under ``missing`` with the stored reason. "D2 naive" is held to neither; its
    values on the same block are stored with it.
    """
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
    records, precoders = _point_with_precoders(scn, spec, gamma_db, limits, ("D2", "D3"))
    out["missing"] = {
        name: records[name].get("reason", "no design found")
        for name, w in precoders.items()
        if w is None
    }
    naive = design_with_backoff(scn, gamma, 0.0, reference="input")
    candidates = {"D2 naive (design fed to the inputs at saturation)": naive.w} | precoders
    n_shaped = spec.get("shaped_symbols", SHAPED_SYMBOLS)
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
            "requirements": _requirements(
                gamma_db, limits, *study.calibration_values(scn, w, n_shaped, SEED)
            ),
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
    """Checks of the modelling assumptions at one operating point.

    D2 and D3 are the calibrated designs of the fronts (:func:`_point_with_precoders`). The blocks
    of D4 examined here have other lengths, numbers and alphabets than those of the calibrated D4.
    They are made with the SINDR aim, the limit on the error-vector magnitude and the amplitude at
    which its calibration ended (``constant_envelope["settings"]``) and are not calibrated again.
    Without a calibrated D4 the settings are the target, no limit and the largest amplitude.
    """
    scn = _scenario(spec)
    gamma = 10.0 ** (gamma_db / 10.0)
    out = {"spec": spec, "gamma_db": gamma_db, "meta": _meta(scn, spec)}
    limits = _limits(spec)
    out["limits"] = limits.label
    out["evm_rule"] = None if limits.emission is None else limits.emission.evm_max
    d1 = solve_first_order(scn, gamma, "per_element", p_elem=limits.p_out_max)
    records, linear = _point_with_precoders(scn, spec, gamma_db, limits, ("D2", "D3", "D4"))
    w3 = linear["D3"]
    aim, evm_limit = {}, {}
    for name in ("D2", "D4"):
        rec, aim[name], evm_limit[name] = records[name], gamma, None
        if rec["feasible"]:
            aim[name] = 10.0 ** (rec["calibration"]["sindr_aim_db"] / 10.0)
            evm_limit[name] = rec.get("evm", {}).get("design_limit")
    factor = records["D4"].get("amplitude_factor") or 1.0
    a_out = factor * limits.a_out
    told = ("feasible", "reason", "calibration", "evm", "taken", "converged")
    told += ("amplitude_factor", "amplitude_resolution")
    out["calibrated"] = {
        name: {k: rec[k] for k in told if k in rec}
        for name, rec in records.items()
        if name in ("D2", "D3", "D4")
    }
    n_shaped = spec.get("shaped_symbols", SHAPED_SYMBOLS)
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
            "shaped": study.shaped_linear(scn, w, n_wave, SEED + 2, limits.emission),
        }

    # (d) constant envelope: block length, number of pooled blocks, alphabet, drive level
    out["constant_envelope"] = {"block_length": [], "pooled": [], "alphabet": [], "shaped": []}
    out["constant_envelope"]["settings"] = {
        "calibrated": records["D4"]["feasible"],
        "sindr_aim_db": _db(aim["D4"]),
        "evm_limit": evm_limit["D4"],
        "amplitude_factor": factor,
    }
    ce_design = {"a_out": a_out, "w_init": d1.w, "evm_max": evm_limit["D4"]}
    lengths = (64, 256) if quick else (64, 128, 256, 512, 1024)
    blocks = {}
    for n_sym in lengths:
        ce = solve_constant_envelope(
            scn, aim["D4"], n_sym, np.random.default_rng(SEED), **ce_design
        )
        blocks[n_sym] = ce
        out["constant_envelope"]["block_length"].append(
            {
                "n_symbols": n_sym,
                "feasible": bool(ce.info["feasible"]),
                "gs": ce.sensing_gain / scn.n**2,
                "min_sindr_db": _db(ce.sindr.min()),
                "evm": float(ce.evm.max()),
                "seconds": float(ce.info["seconds"]),
            }
        )
    first = blocks[256]
    rng_blocks = np.random.default_rng(SEED + 3)
    more = [first]
    shared = {"gain": first.gain}
    if evm_limit["D4"] is not None:
        shared["evm_gain"] = first.evm_gain
    for n_blocks in (1, 2, 4) if quick else (1, 2, 4, 8):
        while len(more) < n_blocks:
            more.append(
                solve_constant_envelope(scn, aim["D4"], 256, rng_blocks, **ce_design, **shared)
            )
        pooled = pool(scn, more[:n_blocks])
        out["constant_envelope"]["pooled"].append(
            {
                "blocks": n_blocks,
                "feasible": bool(pooled.feasible),
                "gs": pooled.sensing_gain / scn.n**2,
                "min_sindr_db": _db(pooled.sindr.min()),
                "block_sindr_db": [_db(b.sindr.min()) for b in pooled.blocks],
                "shaped": study.shaped_blocks(scn, pooled, limits.emission),
            }
        )
    for kind in ("qpsk", "16apsk"):
        ce = solve_constant_envelope(
            scn,
            aim["D4"],
            256,
            np.random.default_rng(SEED),
            kind=kind,
            orthogonal=False,
            **ce_design,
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
            {"drive_db": drive_db} | study._shaped(scn, x, ce.symbols, limits.emission)
        )
    out["constant_envelope"]["symbol_rate"] = {
        "gs": ce.sensing_gain / scn.n**2,
        "min_sindr_db": _db(ce.sindr.min()),
        "dc_load": ce.a_out,
        "symbol_rate_drive_db": _db(r_sat**2),
    }

    # (e) the two ways of driving a distortion-unaware design: the calibrated D2 and, with its
    # SINDR aim and its limit on the error-vector magnitude, the best design fed to the inputs
    out["d2_reference"] = {}
    fed = best_backoff(
        scn,
        aim["D2"],
        tuple(np.arange(-6.0, 12.01, 1.5)),
        study.DEFAULT_MARGIN_GRID_DB,
        rel_tol=study.SINDR_SLACK,
        reference="input",
        evm_max=evm_limit["D2"],
    )[0]
    for reference, w in (("output", linear["D2"]), ("input", None if fed is None else fed.w)):
        if w is None:
            out["d2_reference"][reference] = {"feasible": False}
            continue
        ev = evaluate(scn, w)
        out["d2_reference"][reference] = {
            "feasible": True,
            "gs": ev.sensing_gain / scn.n**2,
            "min_sindr_db": _db(ev.sindr.min()),
            "mean_drive_db": _db(np.mean(ev.p_in)),
            "max_drive_db": _db(np.max(ev.p_in)),
            "requirements": _requirements(
                gamma_db, limits, *study.calibration_values(scn, w, n_shaped, SEED)
            ),
            "shaped": study.shaped_linear(scn, w, n_shaped, SEED, limits.emission),
        }
    out["D3"] = {k: v for k, v in records["D3"].items() if k != "starts"}
    return out


# --------------------------------------------------------------------------- drivers


@functools.lru_cache(maxsize=1)
def _code_hash(root: Path | None = None) -> str:
    """Hash of the source files of the package in ``root`` (default: the imported ``satisac``).

    The subpackage ``post`` is left out: it only reads stored records, so a change there does not
    make them stale.
    """
    root = Path(study.__file__).resolve().parent if root is None else root
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*.py")):
        if path.relative_to(root).parts[0] == "post":
            continue
        digest.update(str(path.relative_to(root)).encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()[:16]


def _key(workers, **what) -> dict:
    """Key of a stored file: what was computed (``what``), the seed and the code that did it.

    ``workers`` are the functions of this script that compute the content; the helpers they share
    are hashed with them. The key is returned as it reads back from a JSON file (tuples as
    lists), so keys can be compared with ``==``. ``EVM_RULE`` is part of the key because a constant
    does not show in the source of the functions that read it.
    """
    helpers = (_db, _amp, _emission, _limits, _test_signals, _limits_record, _scenario)
    helpers += (_reference_point, _meta, _point, _point_with_precoders, _requirements)
    source = "".join(inspect.getsource(fn) for fn in (*workers, *helpers))
    key = what | {
        "seed": SEED,
        "evm_rule": EVM_RULE,
        "code": _code_hash(),
        "worker": hashlib.sha256(source.encode()).hexdigest()[:16],
    }
    return json.loads(json.dumps(key))


def _fresh(path: Path, key: dict) -> bool:
    """True if ``path`` exists and was written under the same key."""
    if not path.exists():
        return False
    try:
        return json.loads(path.read_text()).get("cache_key") == key
    except (json.JSONDecodeError, AttributeError):
        return False


def _skip(path: Path, key: dict, force: bool) -> bool:
    """Whether an experiment can keep its file; says so if a stale file is replaced."""
    if force or not path.exists():
        return False
    if _fresh(path, key):
        return True
    print(f"  {path.name}: written by other code or for another case, computed again", flush=True)
    return False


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
    key = _key((_work_b1,), cases=cases)
    if _skip(path, key, force):
        return
    jobs = {i: (_work_b1, (c,)) for i, c in enumerate(cases)}
    res = _run(pool, jobs, "b1")
    _save(path, {"cache_key": key, "cases": [res[i] for i in range(len(cases))]})


def front_specs(quick: bool) -> list[dict]:
    """Cases of the front experiment.

    The emission rules follow from the band (:func:`_emission`); ``aclr: None`` means no emission
    rule (10 dB overdrive). ``obo`` replaces the reference back-off behind the saturation power.
    """
    if quick:
        return [
            {
                "name": "quick",
                "key": "s8_nadir",
                "p": 2.0,
                "n_users": 2,
                "offsets": (9.0, 2.0),
                **QUICK_SIZES,
                "cfr": QUICK_CFR,
            },
            {
                "name": "quick_ku",
                "key": "k8_vsat",
                "p": 2.0,
                "n_users": 2,
                "targets_below": "D1c",
                "offsets": (12.0, 6.0),
                **QUICK_SIZES,
                "cfr": QUICK_CFR,
            },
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
    # sensitivity of the main case to the assumed saturation power (DEC-32, K6)
    for obo in (3.0, 7.0):
        name = f"s8_nadir_p2_k4_obo{obo:g}"
        specs.append({"name": name, "key": "s8_nadir", "p": 2.0, "obo": obo})
    # second case: Ku band
    ku = {"key": "k8_vsat", "targets_below": "D1c"}
    specs += [
        ku | {"name": "k8_vsat_p2_k4", "p": 2.0, "offsets": KU_OFFSETS_DB, "caps": DC_CAPS},
        ku | {"name": "k8_vsat_p3_k4", "p": 3.0, "offsets": KU_OFFSETS_DB[1::2]},
    ]
    return specs


def _rounded(value, name: str = ""):
    """Floats of a sensing record with ``SENSING_DIGITS`` significant digits.

    Of a coherence ``eta`` near 1 the distance from 1 keeps that many digits, because it is what
    limits the detection.
    """
    if isinstance(value, dict):
        return {k: _rounded(v, k) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_rounded(v, name) for v in value]
    if not isinstance(value, float) or not math.isfinite(value):
        return value
    if name == "eta" and 0.9 < value < 1.0:
        return round(value, SENSING_DIGITS - 1 - math.floor(math.log10(1.0 - value)))
    return float(f"{value:.{SENSING_DIGITS}g}")


def _slim(value):
    """``value`` with every sensing record in it rounded (:func:`_rounded`)."""
    if isinstance(value, dict):
        return {k: _rounded(v) if k == "sensing" else _slim(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_slim(v) for v in value]
    return value


def _save(path: Path, data: dict) -> None:
    """Write one result file: JSON without indentation, sensing records rounded."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(_slim(data), separators=(",", ":")))
    tmp.replace(path)


def _cached(path: Path, key: dict, fn, *args):
    """``fn(*args)``, read from ``path`` if that file was written under the same key.

    The result is stored together with the key; the key is not part of the returned value.
    """
    if _fresh(path, key):
        result = json.loads(path.read_text())
    else:
        result = fn(*args)
        _save(path, {"cache_key": key} | result)
    return {k: v for k, v in result.items() if k not in ("cache_key", "redone")}


def _max_min_key(spec) -> dict:
    return _key((_work_max_min,), spec=spec)


def _point_key(spec, gamma_db, caps, designs) -> dict:
    what = {"spec": spec, "gamma_db": gamma_db, "caps": caps, "designs": designs}
    return _key((_work_point,), run=_run_settings(spec), **what)


def _cfr_key(spec, gamma_db, caps) -> dict:
    return _key((_work_cfr,), spec=spec, gamma_db=gamma_db, caps=caps, designs=("D2c",))


def _targets(spec, max_min: dict) -> list[float]:
    """SINDR targets of a front (dB): ``offsets`` below the largest max-min value of D2, D3 and D4,
    or below that of the design or bound named under ``targets_below``."""
    names = (spec["targets_below"],) if "targets_below" in spec else ("D2", "D3", "D4")
    top = max(max_min[d] for d in names)
    return [round(top - off, 3) for off in spec.get("offsets", OFFSETS_DB)]


def _front_key(spec, targets) -> dict:
    return _key(
        (_work_max_min, _work_point),
        spec=spec,
        targets=targets,
        designs=FRONT_DESIGNS,
        run=_run_settings(spec),
    )


def _front_state(data: dict) -> str:
    """Whether a stored front is what a run of the present code would write.

    "current"; "other targets": the records are current, but the stored max-min values call for
    other targets (``redo`` can move them); "stale": the records were made by other code, with
    other settings or for another case.
    """
    spec, stored = data["spec"], data.get("cache_key")
    if stored != _front_key(spec, [p["gamma_db"] for p in data["points"]]):
        return "stale"
    same = stored["targets"] == _targets(spec, data["max_min_db"])
    return "current" if same else "other targets"


def _front_cfr_key(spec) -> dict:
    return _key((_work_cfr,), spec=spec, designs=("D2c",))


def _limits_key(base, sweep, gammas) -> dict:
    return _key(
        (_work_point,),
        spec=base,
        aclr_db=sweep,
        gamma_db=gammas,
        caps=(),
        designs=LIMIT_DESIGNS,
        run=_run_settings(base),
    )


def _skip_front(path: Path, spec: dict, force: bool) -> bool:
    """:func:`_skip` for a front file, whose key holds the targets."""
    if force or not path.exists():
        return False
    try:
        data = json.loads(path.read_text())
    except json.JSONDecodeError:
        data = {}
    state = _front_state(data) if data.get("spec") == json.loads(json.dumps(spec)) else "stale"
    if state == "current":
        return True
    why = {
        "other targets": "its max-min values call for other targets",
        "stale": "written by other code or for another case",
    }
    print(f"  {path.name}: {why[state]}, computed again", flush=True)
    return False


def run_fronts(pool, out: Path, quick: bool, force: bool, only=None) -> None:
    """Fronts of every case. Each point is cached on disk, so an interrupted run can continue."""
    specs = [s for s in front_specs(quick) if only is None or s["name"] in only]
    todo = [s for s in specs if not _skip_front(out / f"front_{s['name']}.json", s, force)]
    if not todo:
        return
    cache = out / "points"
    if force:
        for s in todo:
            for f in cache.glob(f"{s['name']}__*.json"):
                f.unlink()
    jobs = {
        s["name"]: (
            _cached,
            (cache / f"{s['name']}__maxmin.json", _max_min_key(s), _work_max_min, s),
        )
        for s in todo
    }
    mm = _run(pool, jobs, "max-min")
    jobs = {}
    for s in todo:
        targets = _targets(s, mm[s["name"]])
        for off, gamma_db in zip(s.get("offsets", OFFSETS_DB), targets, strict=True):
            args = (s, gamma_db, tuple(s.get("caps", ())), FRONT_DESIGNS)
            path = cache / f"{s['name']}__{off:g}.json"
            jobs[(s["name"], off)] = (_cached, (path, _point_key(*args), _work_point, *args))
    res = _run(pool, jobs, "fronts")
    for s in todo:
        data = {
            "cache_key": _front_key(s, _targets(s, mm[s["name"]])),
            "spec": s,
            "run": _run_settings(s),
            "meta": _meta(_scenario(s), s),
            "max_min_db": mm[s["name"]],
            "limits": _limits_record(s),
            "points": [res[(s["name"], off)] for off in s.get("offsets", OFFSETS_DB)],
        }
        _save(out / f"front_{s['name']}.json", data)


def _limit_name(aclr, gamma_db) -> str:
    return f"{'none' if aclr is None else f'{aclr:g}'}_{gamma_db:g}"


def run_limits(pool, out: Path, quick: bool, force: bool) -> None:
    """All designs at fixed targets while the leakage-ratio limit is swept (the mask stays)."""
    path = out / "limits.json"
    base = {"key": "s8_nadir", "p": 2.0, "n_users": 2 if quick else 4}
    if quick:
        base |= QUICK_SIZES
    sweep = (None, _emission(base).aclr_min_db) if quick else ACLR_SWEEP_DB
    gammas = (0.0,) if quick else (-3.0, 3.0)
    key = _limits_key(base, sweep, gammas)
    if _skip(path, key, force):
        return
    if force:  # the D2c points of the sweep are cached by `cfr`; they go with the file they extend
        for f in (out / "points").glob("limits__cfr_*.json"):
            f.unlink()
    jobs = {}
    for aclr in sweep:
        for g in gammas:
            jobs[_limit_name(aclr, g)] = (
                _work_point,
                (base | {"aclr": aclr}, g, (), LIMIT_DESIGNS),
            )
    res = _run(pool, jobs, "limits")
    data = {"cache_key": key, "spec": base, "run": _run_settings(base)}
    data |= {"aclr_db": list(sweep), "gamma_db": list(gammas), "points": res}
    _save(path, data)


def _sweep_spec(base: dict, name: str) -> dict:
    """Spec of one point of the limit sweep from its name (``"24_3"``, ``"none_-3"``)."""
    return base | {"aclr": None if name.startswith("none") else float(name.split("_")[0])}


def run_cfr(pool, out: Path, quick: bool, force: bool) -> None:
    """Add the waveform-level baseline D2c to the stored fronts and to the limit sweep.

    Runs after ``fronts`` and ``limits``: it reads their files, computes D2c for every stored
    operating point (cached per point) and writes the records back under ``designs``. The key
    of the attached records is kept in the file as ``cfr_key``.
    """
    cache = out / "points"
    names = tuple(s["name"] for s in front_specs(True)) if quick else CFR_FRONTS
    files = {n: out / f"front_{n}.json" for n in names if (out / f"front_{n}.json").exists()}
    data = {n: json.loads(f.read_text()) for n, f in files.items()}

    def add(jobs, job, path, spec, gamma_db, caps):
        if force and path.exists():
            path.unlink()
        key = _cfr_key(spec, gamma_db, caps)
        jobs[job] = (_cached, (path, key, _work_cfr, spec, gamma_db, caps))

    jobs = {}
    for n, d in data.items():
        if _front_state(d) != "current":
            print(f"  {files[n].name}: a 'fronts' run would compute it again first", flush=True)
        key = _front_cfr_key(d["spec"])
        done = all("D2c" in p["designs"] for p in d["points"])
        if not force and done and d.get("cfr_key") == key:
            continue
        d["cfr_key"] = key
        caps = tuple(d["spec"].get("caps", ()))
        for i, p in enumerate(d["points"]):
            path = cache / f"{n}__cfr_{p['gamma_db']:g}.json"
            add(jobs, ("front", n, i), path, d["spec"], p["gamma_db"], caps)
    lim_path = out / "limits.json"
    lim = json.loads(lim_path.read_text()) if lim_path.exists() else None
    if lim:
        base = lim["spec"] | ({"cfr": QUICK_CFR} if quick else {})
        key = _front_cfr_key(base)
        done = all("D2c" in p["designs"] for p in lim["points"].values())
        if force or not done or lim.get("cfr_key") != key:
            lim["cfr_key"] = key
            for name, p in lim["points"].items():
                path = cache / f"limits__cfr_{name}.json"
                add(jobs, ("limits", name, 0), path, _sweep_spec(base, name), p["gamma_db"], ())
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


def _replace(label: str, old: dict, new: dict, designs, change: dict) -> None:
    """Put the records of ``designs`` from ``new`` into ``old``; notes what changed."""
    for key, rec in new.items():
        if key.split("@")[0] not in designs:
            continue
        before = old.get(key, {})
        if rec.get("feasible") and before.get("feasible"):
            delta = abs(_db(rec["gs"]) - _db(before["gs"]))
            change[key] = max(change.get(key, 0.0), delta)
        elif rec.get("feasible") != before.get("feasible"):
            print(f"  {label} {key}: feasible {before.get('feasible')} -> {rec.get('feasible')}")
        old[key] = rec


def run_redo(pool, out: Path, designs, only=None, trust_others: bool = False) -> None:
    """Recompute some designs of the stored fronts and replace their records.

    For a change that touches one design only. Fronts are chosen with ``--only`` (``limits`` names
    the limit sweep); by default those with DC caps. The max-min values of the redone designs are
    recomputed with their points. Every file notes under ``redone`` which designs were replaced
    and by which code the others were made. Prints the largest change of the illumination per
    record name.

    *Cache.* The records of the other designs are not checked. If the file was written by the
    present code and settings, the front and the point cache get the present key. Otherwise the
    file keeps its old key (or none) and the point cache is left alone, so a later ``fronts`` or
    ``limits`` run computes everything again. With ``trust_others`` (``--trust-others``) the
    caller states that the other records are still what the present code would give, and the file
    counts as current.

    *Targets* stay as they are. If the largest max-min value of a case moved, its targets no longer
    lie at the offsets below it; a later ``fronts`` run sees that and computes the points
    again.
    """
    designs = tuple(designs)
    unknown = [d for d in designs if d not in FRONT_DESIGNS]
    if unknown:
        raise ValueError(f"redo handles {', '.join(FRONT_DESIGNS)}; use 'cfr --force' for D2c")
    cache = out / "points"
    change: dict = {}

    def note(stored: dict) -> list:
        old_code = (stored.get("cache_key") or {}).get("code")
        entry = {"designs": list(designs), "code": _code_hash(), "code_of_the_others": old_code}
        return [*stored.get("redone", []), entry]

    def may_stamp(label: str, current: bool) -> bool:
        if current:
            return True
        what = "the other designs come from other code, other settings or a file without a key"
        then = (
            "taken as current because of --trust-others"
            if trust_others
            else "the file keeps its old key and will be computed again by a full run "
            "(--trust-others would mark it as current)"
        )
        print(f"  WARNING {label}: {what}; {then}", flush=True)
        return trust_others

    for path in sorted(out.glob("front_*.json")):
        d = json.loads(path.read_text())
        spec = d["spec"]
        name, caps = spec["name"], tuple(spec.get("caps", ()))
        if (only and name not in only) or (not only and not caps):
            continue
        stamp = may_stamp(name, _front_state(d) != "stale")
        jobs = {
            ("point", i): (_work_point, (spec, p["gamma_db"], caps, designs))
            for i, p in enumerate(d["points"])
        }
        jobs["max-min"] = (_work_max_min, (spec,))
        res = _run(pool, jobs, f"redo {name}")
        redone = note(d)
        for key, value in res["max-min"].items():
            if key in designs or key not in d["max_min_db"]:
                d["max_min_db"][key] = value
        targets = [p["gamma_db"] for p in d["points"]]
        if _targets(spec, d["max_min_db"]) != targets:
            print(f"  {name}: the largest max-min value moved; 'fronts' would use other targets")
        d["limits"] = d.get("limits", {}) | _limits_record(spec)
        offsets = spec.get("offsets", OFFSETS_DB)
        for i, p in enumerate(d["points"]):
            new = res[("point", i)]
            _replace(f"{name} {p_label(d, i)}", p["designs"], new["designs"], designs, change)
            p["limits"] = p.get("limits", {}) | new["limits"]
            if stamp and i < len(offsets):
                cached = {k: v for k, v in p["designs"].items() if "D2c" not in k}
                key = _point_key(spec, p["gamma_db"], caps, FRONT_DESIGNS)
                _save(
                    cache / f"{name}__{offsets[i]:g}.json",
                    {"cache_key": key, "redone": redone} | p | {"designs": cached},
                )
        d["redone"] = redone
        if stamp:
            _save(
                cache / f"{name}__maxmin.json",
                {"cache_key": _max_min_key(spec), "redone": redone} | d["max_min_db"],
            )
            d["cache_key"] = _front_key(spec, targets)
            d["run"] = _run_settings(spec)
        _save(path, d)
    lim_path = out / "limits.json"
    if only and "limits" in only and lim_path.exists():
        d = json.loads(lim_path.read_text())
        key = _limits_key(d["spec"], d["aclr_db"], d["gamma_db"])
        stamp = may_stamp("limits", d.get("cache_key") == key)
        jobs = {
            n: (_work_point, (_sweep_spec(d["spec"], n), p["gamma_db"], (), designs))
            for n, p in d["points"].items()
        }
        for n, new in _run(pool, jobs, "redo limits").items():
            p = d["points"][n]
            _replace(f"limits {n}", p["designs"], new["designs"], designs, change)
            p["limits"] = p.get("limits", {}) | new["limits"]
        d["redone"] = note(d)
        if stamp:
            d |= {"cache_key": key, "run": _run_settings(d["spec"])}
        _save(lim_path, d)
    for key, delta in sorted(change.items()):
        print(f"  largest change of G_s, {key}: {delta:.3f} dB")


def p_label(d: dict, i: int) -> str:
    return f"target {d['points'][i]['gamma_db']:.2f} dB"


def run_pattern(pool, out: Path, quick: bool, force: bool) -> None:
    path = out / "pattern.json"
    grid = 41 if quick else 121
    # two users on the x axis; third-order products of the user beams fall at 2 u1 - u2 = -2.7
    # and 2 u2 - u1 = +2.7 beamwidths. "on": the sensing direction sits on one of them.
    base = {"key": "s8_fixed", "p": 2.0, "users_bw": [[-0.9, 0.0], [0.9, 0.0]]}
    cases = {"on": [2.7, 0.0], "off": [0.0, 2.7]}
    limit_cases = {"aclr": {}, "free": {"aclr": None}}  # rules of the band; no emission rule
    if quick:
        base |= QUICK_SIZES
        cases = {"on": cases["on"]}
        limit_cases = {"aclr": {}}
    gammas = (8.0,) if quick else (4.0, 8.0)
    jobs = {}
    for name, target in cases.items():
        for lim, rule in limit_cases.items():
            for g in gammas:
                spec = base | {"target_bw": target} | rule
                jobs[f"{name}_{lim}_{g:g}"] = (_work_pattern, (spec, g, grid))
    key = _key(
        (_work_pattern,),
        cases={n: args for n, (_, args) in jobs.items()},
        run=_run_settings(base),
    )
    if not _skip(path, key, force):
        _save(path, {"cache_key": key} | _run(pool, jobs, "pattern"))


def run_robustness(pool, out: Path, quick: bool, force: bool) -> None:
    path = out / "robustness.json"
    spec = {"key": "s8_nadir", "p": 2.0, "n_users": 2 if quick else 4}
    if quick:
        spec |= QUICK_SIZES
    gammas = (0.0,) if quick else (-3.0, 3.0)
    jobs = {f"{g:g}": (_work_robustness, (spec, g, quick)) for g in gammas}
    key = _key(
        (_work_robustness,),
        cases={n: args for n, (_, args) in jobs.items()},
        run=_run_settings(spec),
    )
    if not _skip(path, key, force):
        _save(path, {"cache_key": key} | _run(pool, jobs, "robustness"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "what", choices=("b1", "fronts", "limits", "pattern", "robustness", "cfr", "redo", "all")
    )
    parser.add_argument("--designs", nargs="*", default=("D2",), help="designs for 'redo'")
    parser.add_argument(
        "--trust-others",
        action="store_true",
        help="'redo': the records of the other designs are still valid; mark the files as current",
    )
    parser.add_argument("--quick", action="store_true", help="tiny grids, for a smoke test")
    parser.add_argument("--force", action="store_true", help="recompute existing files")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument(
        "--only", nargs="*", help="front names (default: all); for 'redo' also 'limits'"
    )
    parser.add_argument(
        "--evm-rule",
        type=evm_rule,
        default=EVM_RULE,
        help="largest error-vector magnitude: qpsk (default), 16qam, 64qam, none or a ratio; "
        "another value than the default needs its own --out",
    )
    args = parser.parse_args(argv)
    if args.evm_rule != EVM_RULE and args.out == DEFAULT_OUT:
        parser.error("--evm-rule with another value than the default needs its own --out")
    use_evm_rule(args.evm_rule)
    out = args.out / "quick" if args.quick and args.out == DEFAULT_OUT else args.out
    start = time.perf_counter()
    with ProcessPoolExecutor(args.workers, initializer=use_evm_rule, initargs=(EVM_RULE,)) as pool:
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
            run_redo(pool, out, args.designs, args.only, args.trust_others)
    print(f"done in {time.perf_counter() - start:.0f} s; files in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
