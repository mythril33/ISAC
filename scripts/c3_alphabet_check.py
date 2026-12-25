"""Check of candidate C3 with QPSK in place of Gaussian user symbols.

    uv run python scripts/c3_alphabet_check.py [--out results/c3/alphabet] [--work DIR] [--quick]

The stored fronts draw Gaussian symbols, while their limit on the error-vector magnitude (17.5 %) is
the one the standard gives for QPSK. This script makes D4 again with QPSK symbols through the same
search, amplitude ladder and calibration (:func:`satisac.study.point`), with Gaussian symbols as a
control against the stored record, and evaluates the precoders of D2 and D3 with both alphabets.
Writes alphabet.json and ALPHABET.md; every number of the text is read from the json, which is what
``--render`` uses to write the text again without computing.

*What is replaced.* ``study.point`` has no argument for the alphabet. For the time of a call its
block solver :func:`satisac.designs.constant_envelope.solve_blocks` is replaced by the same function
with the arguments ``kind`` and ``orthogonal``. Finite alphabets need ``orthogonal=False``: making
the streams of a block exactly orthogonal would change the alphabet. The control "gaussian, not
orthogonal" separates that change from the alphabet. Nothing under ``src/satisac`` is changed.

*Linear designs.* Fronts do not hold precoders, so D2 and D3 are made again as for the stored fronts
(Gaussian model) and then driven by streams of either alphabet, and once more with the calibration
of ``study.point`` reading a QPSK block instead of the Gaussian one (:func:`linear_calibration`), so
that both sides of the comparison meet the target and the rule as measured with QPSK. For each
precoder the largest common change of drive is searched at which it still meets every rule and the
SINDR target as measured (:func:`largest_drive`). Where the calibration for QPSK leaves room, D3 is
searched once more (:func:`on_target_job`).

*Ranking.* The counts are over all combinations. Those that the detection report would rank, whose
designs measure close enough to the target, are counted apart (:func:`_rankable`).

``--work DIR`` keeps the result of every job, so that an interrupted run can be continued. The full
run takes about four hours of processor time.
"""

import argparse
import contextlib
import functools
import hashlib
import inspect
import json
import os
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from importlib.metadata import version
from multiprocessing import get_context
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # before the first import of numpy
import c3_detection as det  # noqa: E402
import c3_experiments as exp  # noqa: E402
import numpy as np  # noqa: E402

from satisac import study, symbols, waveform  # noqa: E402
from satisac.evaluate import evaluate_monte_carlo  # noqa: E402

CASES = ("s8_nadir_p2_k4", "k8_vsat_p2_k4")
QUICK_POINT = ("s8_nadir_p2_k4", 1.713)  # case and target of the reported observation
SEEDS = (exp.SEED, 20261301, 20261302)  # the first is that of the stored fronts
ALPHABETS = ("gaussian", "qpsk")
LINEAR = ("D2", "D3")
MC_SYMBOLS = 1 << 17  # of the illumination at symbol rate of a linear precoder
# Largest deviation of the control from the stored record that is accepted, in every illumination and
# detection ratio. The short blocks of --quick are other designs: there the illumination alone is
# held to a wider tolerance, because the detection ratio follows the scatter of the residual.
CONTROL_TOL_DB = 0.05
QUICK_TOL_DB = 0.5
# An earlier single run (one seed, one block, no calibration, the linear design with Gaussian streams),
# which this check follows up: D3 minus D4 in the main S case at 1.71 dB for user data only at 0 dBi,
# and the user layouts in which D3 kept its lead.
EARLIER = {"case": "s8_nadir_p2_k4", "target_db": 1.713, "gaussian_db": 3.8, "qpsk_db": -1.6}
EARLIER |= {"layouts": 6, "still_behind": 2}
QUICK = {"backoff_points": 4, "ce_blocks": 1, "ce_symbols": 64, "shaped_symbols": 512}
DETECTION = ROOT / "results/c3/detection/detection.json"
OFFSET_RANGE_DB = (-3.0, 6.0)  # searched changes of the common drive
OFFSET_STEPS = 9  # halvings of that range
# D3 once more for QPSK (:func:`on_target_job`): number of limits tried, the first step as a share of
# the searched range of limits, and designs per limit
ON_TARGET_LIMITS = 8
ON_TARGET_STEP = 0.25
ON_TARGET_DESIGNS = 4
# name, key of the receiver in the detection report, gain towards the satellite (dBi), label
RECEIVERS = (
    ("perfect", "perfect", 0.0, "perfect reference"),
    ("data_0", "data/none", 0.0, "user data only, 0 dBi towards the satellite"),
    ("data_10", "data/none", 10.0, "user data only, 10 dBi towards the satellite"),
    ("data_ref0", "data/0", 0.0, "user data and a reference antenna of 0 dBi, 0 dBi"),
    ("data_ref10", "data/10", 0.0, "user data and a reference antenna of 10 dBi, 0 dBi"),
    ("input", "input", 0.0, "amplifier inputs known, 0 dBi"),
)


def _db(x) -> float:
    return float(10.0 * np.log10(x))


# --------------------------------------------------------------------------- computation


@contextlib.contextmanager
def block_solver(kind: str, orthogonal: bool):
    """``study.point`` designs D4 for streams of this alphabet while the context is open."""
    original = study.solve_blocks
    study.solve_blocks = functools.partial(original, kind=kind, orthogonal=orthogonal)
    try:
        yield
    finally:
        study.solve_blocks = original


def constant_envelope_job(spec: dict, gamma_db: float, kind: str, orthogonal: bool, seed: int):
    """The record of D4, calibrated as for the stored fronts, with this alphabet and seed."""
    scn, limits = exp._scenario(spec), exp._limits(spec)
    with block_solver(kind, orthogonal):
        rec = study.point(
            scn,
            gamma_db,
            limits,
            ce_blocks=spec.get("ce_blocks", exp.CE_BLOCKS),
            ce_symbols=spec.get("ce_symbols", exp.CE_SYMBOLS),
            seed=seed,
            designs=("D4",),
        )["designs"]["D4"]
    return {"record": rec}


def _streams(w, n: int, kind: str, seed):
    return symbols.draw(kind, (w.shape[1], n), np.random.default_rng(seed))


def long_block(scn, w, kind: str, n_symbols: int, seed: int, emission):
    """Pulse-shaped values on a block of the length and seed of the calibration block."""
    s = _streams(w, study.EVM_BLOCK * n_symbols, kind, [seed, study.EVM_STREAM])
    return waveform.evaluate_block(scn, w @ s, s[: scn.k], emission=emission, streams=s)


def largest_drive(scn, w, kind: str, n_symbols: int, seed: int, emission, gamma: float) -> dict:
    """Largest common change of the drive (dB) of ``w`` that is admissible with this alphabet.

    Measured on the long block: leakage ratio and mask of the summed radiation, error-vector
    magnitude of every user, at most 10 dB mean drive of any element, and the SINDR target. The
    cap that the study puts on every element of a linear design (from a Gaussian test signal) is
    not applied. The margins of the rules fall with the drive; the largest change that meets them
    is found by halving. If the SINDR is too low there but not without the change, the search is
    repeated below it.
    """

    @functools.cache
    def seen(offset_db):
        wf = long_block(scn, 10.0 ** (offset_db / 20.0) * w, kind, n_symbols, seed, emission)
        return wf.margins(emission) | {
            "drive": 10.0 - _db(wf.p_in.max()),
            "sindr": _db(wf.sindr.min() / (gamma * (1.0 - study.SINDR_SLACK))),
        }

    def search(lo, hi, names):
        for _ in range(OFFSET_STEPS):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if min(seen(mid)[n] for n in names) >= 0.0 else (lo, mid)
        return lo, hi

    rules = [n for n in seen(0.0) if n != "sindr"]
    at, above = search(*OFFSET_RANGE_DB, rules)
    names = rules
    if seen(at)["sindr"] < 0.0 <= seen(0.0)["sindr"] and at > 0.0:
        names = [*rules, "sindr"]
        at, above = search(0.0, at, names)
    margins = seen(at) if at in OFFSET_RANGE_DB else seen(above)
    return {
        "offset_db": float(at),
        "stopped_by": min(names, key=margins.get),
        "meets_target": bool(seen(at)["sindr"] >= 0.0),
        "margins_unchanged": seen(0.0),
    }


def linear_job(spec: dict, gamma_db: float, designs, seeds) -> dict:
    """D2 and D3 made as for the stored fronts, and what they measure with either alphabet.

    The design is made with the stored seed; ``seeds`` are those of the blocks it is measured on.
    """
    scn, limits = exp._scenario(spec), exp._limits(spec)
    n, gamma = spec.get("shaped_symbols", exp.SHAPED_SYMBOLS), 10.0 ** (gamma_db / 10.0)
    records, precoders = exp._point_with_precoders(scn, spec, gamma_db, limits, designs)
    out = {"made": {d: records[d] for d in designs}, "evaluated": {}}
    rule = limits.emission.evm_max
    for design, w in precoders.items():
        if w is None:
            continue
        for kind in ALPHABETS:
            drive = largest_drive(scn, w, kind, n, seeds[0], limits.emission, gamma)
            scaled = 10.0 ** (drive["offset_db"] / 20.0) * w
            rows = []
            for seed in seeds:
                rows.append({"seed": seed})
                for name, v in (("unchanged", w), ("largest_drive", scaled)):
                    long = long_block(scn, v, kind, n, seed, limits.emission)
                    s = _streams(v, n, kind, seed)
                    wf = waveform.evaluate_block(
                        scn, v @ s, s[: scn.k], emission=limits.emission, streams=s, sensing=True
                    )
                    mc = evaluate_monte_carlo(
                        scn, v, MC_SYMBOLS, np.random.default_rng([seed, 1]), kind=kind
                    )
                    sindr, evm = float(long.sindr.min()), float(long.evm.max())
                    rows[-1][name] = {
                        "feasible": sindr >= gamma * (1.0 - study.SINDR_SLACK) and evm <= rule,
                        "gs": float(mc.illum_total.min()) / scn.n**2,
                        "shaped": study._shaped_record(scn, wf),
                        "calibration": {"sindr_measured_db": _db(sindr)},
                        "evm": {"calibration_measured": evm},
                        "long_block": {
                            "aclr_db": long.aclr_db,
                            "mask_margin_db": long.mask_margin_db,
                            "gs_matched": long.sensing_gain_matched / scn.n**2,
                        },
                    }
            out["evaluated"][f"{design}/{kind}"] = {"drive": drive, "seeds": rows}
    return out


@contextlib.contextmanager
def linear_calibration(kind: str):
    """``study.point`` calibrates D2 and D3 on streams of this alphabet while the context is open.

    Replaced is what the calibration measures, not the model of the designs, which stays that for
    Gaussian signals, and not the drive cap per element.
    """
    original = study.calibration_values

    def measured(scn, w, n_symbols, seed):
        wf = long_block(scn, w, kind, n_symbols, seed, None)
        return float(wf.sindr.min()), float(wf.evm.max())

    study.calibration_values = measured
    try:
        yield
    finally:
        study.calibration_values = original


def recalibrated_job(spec: dict, gamma_db: float, designs, seeds) -> dict:
    """:func:`linear_job` for D2 and D3 calibrated on QPSK streams."""
    with linear_calibration("qpsk"):
        return linear_job(spec, gamma_db, designs, seeds)


def limit_kept_job(spec: dict, gamma_db: float, designs, seeds) -> dict:
    """:func:`recalibrated_job` with a calibration that does not use up the error-vector rule.

    The calibration of the study raises the limit of a design that measures more than ``EVM_CLOSE``
    below the rule. Where it then alternates between a design above the rule and one below the SINDR
    target, this one finds an admissible design: it leaves such a limit alone and moves the aim.
    """
    original, study.EVM_CLOSE = study.EVM_CLOSE, 1.0
    try:
        return recalibrated_job(spec, gamma_db, designs, seeds)
    finally:
        study.EVM_CLOSE = original


def on_target_job(spec: dict, gamma_db: float, designs, seeds, limits_evm, aim_db: float) -> dict:
    """:func:`linear_job` for one more D3 per target, searched for QPSK.

    The calibration of the study ends with the first designs inside its windows. This search raises
    the limit of the design's own error-vector magnitude from the lower end of ``limits_evm``, which
    gave an admissible design, towards the upper end, which broke the rule: in steps, and by halving
    once a limit fails. At each limit it moves the aim, from ``aim_db`` on, until the design measures
    at most ``SINDR_WINDOW_DB`` above the target with QPSK streams. Of the admissible ones the one
    that illuminates most with them after pulse shaping is kept. Measured on the calibration block,
    that of the first seed.
    """
    trials = []

    def search(scn, spec_, gamma_db_, limits, designs_):
        n, target = spec_.get("shaped_symbols", exp.SHAPED_SYMBOLS), 10.0 ** (gamma_db_ / 10.0)
        _, bound = study._ideal(scn, target, "per_element", limits.p_out_max)
        starts, kept, best = [("D1c", bound), ("D1c x 0.7", 0.7 * bound)], [], (-np.inf, None)
        (good, bad), aim_kept = limits_evm, aim_db
        limit, step = good, ON_TARGET_STEP * (bad - good)
        for _ in range(ON_TARGET_LIMITS):
            last, aim, met = kept, aim_kept, False
            for _ in range(ON_TARGET_DESIGNS):
                gamma = 10.0 ** (aim / 10.0)
                got, _ = study._best_amplifier_aware(scn, gamma, starts + last, limits, None, limit)
                trials.append({"aim_db": aim, "limit": limit, "admissible": False, "gs_db": None})
                if got is None:
                    break
                w, last = got[0].w, [("D3", got[0].w)]
                s = _streams(w, study.EVM_BLOCK * n, "qpsk", [seeds[0], study.EVM_STREAM])
                wf = waveform.evaluate_block(
                    scn, w @ s, s[: scn.k], emission=limits.emission, streams=s, sensing=True
                )
                excess, evm = _db(wf.sindr.min() / target), float(wf.evm.max())
                gs = _db(wf.sensing_gain_matched / scn.n**2)
                ok = excess >= _db(1.0 - study.SINDR_SLACK) and evm <= limits.emission.evm_max
                trials[-1] |= {"excess_db": excess, "evm": evm, "gs_db": gs, "admissible": ok}
                if ok:
                    met, kept, aim_kept = True, last, aim
                    best = max(best, (gs, w), key=lambda x: x[0])
                if evm > limits.emission.evm_max or (ok and excess <= study.SINDR_WINDOW_DB):
                    break
                aim += study.SINDR_AIM_DB - excess
            good, bad = (limit, bad) if met else (good, limit)
            limit = good + step if good + step < bad else 0.5 * (good + bad)
        return {d: None for d in designs_}, {"D3": best[1]}

    original, exp._point_with_precoders = exp._point_with_precoders, search
    try:
        out = linear_job(spec, gamma_db, designs, seeds)
    finally:
        exp._point_with_precoders = original
    return out | {"trials": trials}


WORKERS = {
    "d4": constant_envelope_job,
    "linear": linear_job,
    "recalibrated": recalibrated_job,
    "limit kept": limit_kept_job,
    "on target": on_target_job,
}


def run_job(job: dict) -> dict:
    start = time.process_time()
    out = WORKERS[job["what"]](*job["args"])
    return json.loads(json.dumps(out)) | {"cpu_seconds": time.process_time() - start}


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def code_state() -> dict:
    """What the numbers depend on: package sources, functions of the scripts, library versions.

    ``commit`` is the commit the run started from; the functions of this script are identified by
    ``computation``, which does not change with the texts below.
    """
    here = (block_solver, constant_envelope_job, _streams, long_block, largest_drive, linear_job)
    again = (linear_calibration, recalibrated_job)
    git = functools.partial(subprocess.run, cwd=ROOT, capture_output=True, text=True, check=False)
    changed = git(["git", "status", "--porcelain", "--", "src/satisac"]).stdout.strip()
    return {
        "commit": git(["git", "rev-parse", "HEAD"]).stdout.strip() or None,
        "package_changed_since_commit": bool(changed),
        "package": exp._code_hash(),
        "computation": _digest("".join(inspect.getsource(f) for f in here)),
        "recalibration": _digest("".join(inspect.getsource(f) for f in again)),
        "limit_kept": _digest(inspect.getsource(limit_kept_job)),
        "on_target": _digest(
            inspect.getsource(on_target_job)
            + str((ON_TARGET_LIMITS, ON_TARGET_STEP, ON_TARGET_DESIGNS))
        ),
        "experiments_script": _digest((ROOT / "scripts/c3_experiments.py").read_text()),
        "python": platform.python_version(),
        **{name: version(name) for name in ("numpy", "scipy", "jax")},
    }


def _run_all(jobs: dict, workers: int, work: Path | None, state: dict) -> dict:
    """Results of the jobs by name; those kept in ``work`` under the same key are read."""
    key = {k: state[k] for k in ("package", "computation", "numpy", "scipy", "jax")}
    extra = {"recalibrated": ("recalibration",), "limit kept": ("recalibration", "limit_kept")}
    extra["on target"] = ("on_target",)
    keys = {
        name: key | {k: state[k] for k in extra.get(job["what"], ())} for name, job in jobs.items()
    }
    done, open_jobs = {}, {}
    for name, job in jobs.items():
        path = None if work is None else work / (name.replace("/", "_") + ".json")
        if path is not None and path.exists():
            old = json.loads(path.read_text())
            if old["key"] == keys[name] and old["job"] == json.loads(json.dumps(job)):
                done[name] = old["result"]
                continue
        open_jobs[name] = (job, path)
    if not open_jobs:
        return done

    def keep(name, result):
        job, path = open_jobs[name]
        done[name] = result
        print(f"  {name}: {result['cpu_seconds']:.0f} s", flush=True)
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"key": keys[name], "job": job, "result": result}))

    if workers == 1:
        for name, (job, _) in open_jobs.items():
            keep(name, run_job(job))
        return done
    with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
        futures = {pool.submit(run_job, job): name for name, (job, _) in open_jobs.items()}
        for f in as_completed(futures):
            keep(futures[f], f.result())
    return done


def _near(front: dict, target_db: float) -> float:
    """The stored SINDR target closest to ``target_db``."""
    return min((p["gamma_db"] for p in front["points"]), key=lambda g: abs(g - target_db))


def full_plan(fronts: dict) -> dict:
    """The low, middle and high target of the detection report for every case, all seeds."""
    levels = {c: det.Case(c, f, det.Budget()).levels for c, f in fronts.items()}
    return {
        "quick": False,
        "targets_db": levels,
        "seeds": list(SEEDS),
        "linear": list(LINEAR),
        "recalibrated": True,
        "not_orthogonal_db": {c: levels[c][len(levels[c]) // 2] for c in fronts},
        "sizes": {},
        "tolerance_db": CONTROL_TOL_DB,
        "ratio_checked": True,
    }


def all_targets_plan(fronts: dict) -> dict:
    """:func:`full_plan` at every stored target of every case (DEC-51)."""
    targets = {c: [p["gamma_db"] for p in f["points"]] for c, f in fronts.items()}
    return full_plan(fronts) | {"targets_db": targets}


def quick_plan(fronts: dict) -> dict:
    """One case, one target and one seed with short blocks, and D2 as the only linear design."""
    case, target = QUICK_POINT
    return {
        "quick": True,
        "targets_db": {case: [_near(fronts[case], target)]},
        "seeds": [SEEDS[0]],
        "linear": ["D2"],
        "recalibrated": False,
        "not_orthogonal_db": {},
        "sizes": QUICK,
        "tolerance_db": QUICK_TOL_DB,
        "ratio_checked": False,
    }


def plan_jobs(plan: dict, fronts: dict) -> dict:
    """Jobs by name ``case/target/what``, those of the stored seed first."""
    jobs, seeds = {}, plan["seeds"]
    points = [(c, g) for c, targets in plan["targets_db"].items() for g in targets]
    for c, g in points:
        args = [fronts[c]["spec"] | plan["sizes"], g, plan["linear"], seeds]
        jobs[f"{c}/{g:.3f}/linear"] = {"what": "linear", "args": args}
        if plan["recalibrated"]:
            jobs[f"{c}/{g:.3f}/recalibrated"] = {"what": "recalibrated", "args": args}
    for seed in seeds:
        for c, g in points:
            spec = fronts[c]["spec"] | plan["sizes"]
            for kind in ALPHABETS:
                args = [spec, g, kind, kind == "gaussian", seed]
                jobs[f"{c}/{g:.3f}/{kind}/{seed}"] = {"what": "d4", "args": args}
    for c, g in plan["not_orthogonal_db"].items():
        args = [fronts[c]["spec"] | plan["sizes"], g, "gaussian", False, seeds[0]]
        jobs[f"{c}/{g:.3f}/gaussian, not orthogonal/{seeds[0]}"] = {"what": "d4", "args": args}
    return jobs


def second_jobs(jobs: dict, results: dict) -> dict:
    """The calibration for QPSK once more (:func:`limit_kept_job`) where D3 found no design.

    The record of D3 is then the D2 design of the same target, which D3 may take.
    """
    return {
        name.replace("recalibrated", "limit kept"): {"what": "limit kept", "args": job["args"]}
        for name, job in jobs.items()
        if job["what"] == "recalibrated"
        and "D3" in results[name]["made"]
        and not any(t["admissible"] for t in results[name]["made"]["D3"]["calibration"]["trials"])
    }


def third_jobs(jobs: dict, results: dict) -> dict:
    """D3 once more (:func:`on_target_job`) where its calibration for QPSK left room.

    That is where the calibration had to be repeated (:func:`second_jobs`), so that the limit is far
    below the rule, and where the design measures further above the target than the detection report
    accepts for a ranking.
    """
    out = {}
    for name, job in jobs.items():
        if job["what"] != "recalibrated" or "D3" not in results[name]["made"]:
            continue
        spec, target, _, seeds = job["args"]
        kept = results.get(name.replace("recalibrated", "limit kept"))
        runs = [results[name], *([kept] if kept else [])]
        trials = [t for r in runs for t in r["made"]["D3"]["calibration"]["trials"]]
        cal = runs[-1]["made"]["D3"]["calibration"]
        if kept is None and cal["sindr_measured_db"] - target <= det.SINDR_TOL_DB:
            continue
        admissible = [t["evm_limit"] for t in trials if t["admissible"] and t["evm_limit"]]
        rule = exp._limits(spec).emission.evm_max
        over = [t["evm_limit"] for t in trials if t["evm_limit"] and t["evm_measured"] > rule]
        if not admissible and any(t["admissible"] for t in trials):
            # only the design without a limit of its own is admissible: start from the largest limit
            # whose design keeps the rule
            admissible = [t["evm_limit"] for t in trials if t["evm_limit"]]
            admissible = [x for x in admissible if x not in over]
        above = [x for x in over if admissible and x > max(admissible)]
        if not above:  # nothing to search between
            continue
        limits = [max(admissible), min(above)]
        args = [spec, target, ["D3"], seeds, limits, cal["sindr_aim_db"]]
        out[name.replace("recalibrated", "on target")] = {"what": "on target", "args": args}
    return out


# --------------------------------------------------------------------------- numbers of the report


def _numbers(front: dict, target_db: float, design: str, rec: dict) -> dict:
    """What a record measures, with the detection ratios of the detection report.

    ``admissible``: SINDR target and error-vector rule as measured on the calibration block (D4: on
    its own blocks). ``short``: shortfalls (dB) of the leakage ratio and the mask on the reported
    block. Illuminations in dB relative to one coherent beam of saturated elements.
    """
    point = _near_point(front, target_db)
    designs = {design: rec | {"feasible": True}}
    alone = front | {"points": [point | {"designs": designs}]}
    case = det.Case(front["spec"]["name"], alone, det.Budget(), on_front=False)
    (seen,) = case.series[design]
    shaped = rec["shaped"]
    directions = shaped["sensing"]["directions"]
    by_key = {rx.key: rx for rx in det.receivers()}
    return {
        "admissible": bool(rec["feasible"]),
        "sindr_db": seen["sindr_db"],
        "evm": det.rep.judged(rec)["evm"],
        "aclr_db": shaped["aclr_db"],
        "mask_margin_db": shaped["mask_margin_db"],
        "short": seen["shortfall_db"],
        "short_cost_db": seen["shortfall_cost_db"],
        "ranked": seen["comparable"],
        "gs_db": _db(rec["gs"]),
        "gs_shaped_db": _db(shaped["gs"]),
        "gs_matched_db": _db(shaped["gs_matched"]),
        "i_ch_db": det._in_channel_db(seen, case.n2),
        "share_data": min(d["references"]["R1u"]["eta"] for d in directions),
        "share_input": min(d["references"]["R1x"]["eta"] for d in directions),
        "ratio_db": {
            name: float(case.ratio_db(seen, by_key[key], g)) for name, key, g, _ in RECEIVERS
        },
    }


def _detection_scatter() -> dict:
    """Two numbers of the detection report that the leads are read against (dB).

    ``d4_symbol_scatter_db``: largest movement of one D4 design between sets of symbols, for the
    receiver with user data only and 0 dBi towards the satellite. ``slope_margin_db``: largest
    difference of two measured SINDRs times the slope of the detection ratio.
    """
    stored = json.loads(DETECTION.read_text())
    moves = [
        np.ptp(b["ratio_db"]["data/none"]).item()
        for b in stored["scatter"]["blocks"]
        if b["design"] == "D4"
    ]
    return {
        "d4_symbol_scatter_db": max(moves),
        "slope_margin_db": stored["margins"]["largest_slope_margin_db"],
    }


def _beam_correlation(front: dict) -> float:
    """Largest power correlation of a user direction with a sensing direction (1: the same)."""
    scn = exp._scenario(front["spec"])
    users = scn.array.steering(scn.user_u)
    return float(np.max(np.abs(users.conj() @ scn.a_target.T) ** 2)) / scn.n**2


def _near_point(front: dict, target_db: float) -> dict:
    return min(front["points"], key=lambda p: abs(p["gamma_db"] - target_db))


COMPARED = ("sindr_db", "gs_db", "gs_shaped_db", "gs_matched_db", "i_ch_db", "share_data")
COMPARED += ("aclr_db", "mask_margin_db", "evm")


def _deviation(numbers: dict, stored: dict) -> dict:
    """Differences between a design made here and the stored one, and the largest one in dB."""
    out = {k: numbers[k] - stored[k] for k in COMPARED}
    out["ratio_db"] = {k: v - stored["ratio_db"][k] for k, v in numbers["ratio_db"].items()}
    out["illumination_db"] = max(abs(out[k]) for k in ILLUMINATIONS)
    out["largest_ratio_db"] = max(abs(v) for v in out["ratio_db"].values())
    return out


def collect(plan: dict, fronts: dict, results: dict, state: dict) -> dict:
    """alphabet.json: every number of the report."""
    out = {
        "code": state | {"stored_package": {c: f["cache_key"]["code"] for c, f in fronts.items()}},
        "plan": plan,
        "receivers": {name: label for name, _, _, label in RECEIVERS},
        "tie_db": det.TIE_DB,
        "target_tolerance_db": det.SINDR_TOL_DB,
        **_detection_scatter(),
        "cpu_seconds": sum(r["cpu_seconds"] for r in results.values()),
        "points": [],
        "left_out": [],
    }
    seeds = plan["seeds"]
    for case, targets in plan["targets_db"].items():
        front = fronts[case]
        for g in targets:
            name, stored = f"{case}/{g:.3f}", _near_point(front, g)["designs"]
            if not all(stored[d]["feasible"] for d in ("D2", "D3", "D4")):
                out["left_out"].append(_left_out(case, g, stored, results, plan))
                continue
            entry = {
                "case": case,
                "target_db": g,
                "rules": front["meta"]["emission"],
                "beam_correlation": _beam_correlation(front),
                "stored": {},
                "d4": [],
                "linear": {},
                "control": {},
            }
            for d in ("D2", "D3", "D4"):
                entry["stored"][d] = _numbers(front, g, d, stored[d])
            for kind in (*ALPHABETS, "gaussian, not orthogonal"):
                for seed in seeds:
                    got = results.get(f"{name}/{kind}/{seed}")
                    if got is not None:
                        entry["d4"].append(_d4_entry(front, g, kind, seed, got["record"]))
            control = next(e for e in entry["d4"] if e["symbols"] == "gaussian")
            if control["seed"] == exp.SEED and control["numbers"]:
                entry["control"]["D4"] = _deviation(control["numbers"], entry["stored"]["D4"])
            linear = results[f"{name}/linear"]
            for d in plan["linear"]:
                entry["linear"][d] = {
                    kind: _linear_entry(front, g, d, linear["evaluated"][f"{d}/{kind}"])
                    for kind in ALPHABETS
                }
                again, kept = (results.get(f"{name}/{k}") for k in ("recalibrated", "limit kept"))
                again = kept if kept is not None and d == "D3" else again
                if again is not None and f"{d}/qpsk" in again["evaluated"]:
                    got = _linear_entry(front, g, d, again["evaluated"][f"{d}/qpsk"])
                    cal = again["made"][d]["calibration"]
                    entry["linear"][d][AGAIN] = got | {
                        "designs_made": cal["designs"],
                        "aim_db": cal["sindr_aim_db"],
                        "taken": again["made"][d].get("taken"),
                        "limit_kept": again is kept,
                    }
                more = results.get(f"{name}/on target")
                if more is not None and f"{d}/qpsk" in more["evaluated"]:
                    got = _linear_entry(front, g, d, more["evaluated"][f"{d}/qpsk"])
                    entry["linear"][d][MORE] = got | {"trials": more["trials"]}
                made = _numbers(front, g, d, linear["made"][d])
                entry["control"][d] = _deviation(made, entry["stored"][d])
            entry["pairs"] = _pairs(entry, plan["linear"][-1], seeds)
            out["points"].append(entry)
    out["earlier"] = EARLIER
    out["against"] = plan["linear"][-1]
    out["summary"] = _summary(out["points"], plan)
    return out


def _left_out(case: str, target_db: float, stored: dict, results: dict, plan: dict) -> dict:
    """A target at which the stored front lacks D2, D3 or D4: which designs exist, nothing compared.

    ``d4``: admissible designs by alphabet, of ``seeds`` searches. ``again``: whether the linear
    designs calibrated with a QPSK block are admissible (the last calibration that was run).
    """
    name = f"{case}/{target_db:.3f}"
    d4 = {}
    for kind in ALPHABETS:
        found = [results[f"{name}/{kind}/{seed}"]["record"]["feasible"] for seed in plan["seeds"]]
        d4[kind] = int(sum(map(bool, found)))
    again = {}
    for run in ("recalibrated", "limit kept", "on target"):
        for d, rec in results.get(f"{name}/{run}", {}).get("made", {}).items():
            again[d] = bool(rec["feasible"])
    return {
        "case": case,
        "target_db": target_db,
        "stored": {d: bool(stored[d]["feasible"]) for d in ("D2", "D3", "D4")},
        "seeds": len(plan["seeds"]),
        "d4": d4,
        "again": again,
    }


def _linear_entry(front, target_db, design, got) -> dict:
    """Numbers of one precoder with one alphabet: unchanged, and at its largest common drive."""
    rows = [
        {"seed": row["seed"]}
        | {
            k: _numbers(front, target_db, design, row[k]) | {"long_block": row[k]["long_block"]}
            for k in ("unchanged", "largest_drive")
        }
        for row in got["seeds"]
    ]
    # The search halves its range from the upper end: if no design on the way broke a rule, it ends
    # one step below that end, and the rule nearest to being broken has not stopped it.
    low, high = OFFSET_RANGE_DB
    ended = got["drive"]["offset_db"] >= high - (high - low) / 2**OFFSET_STEPS
    drive = got["drive"] | ({"stopped_by": "range"} if ended else {})
    return {"drive": drive, "seeds": rows}


def _d4_entry(front, target_db, kind, seed, rec) -> dict:
    cal = rec["calibration"]
    out = {
        "symbols": kind,
        "seed": seed,
        "admissible": bool(rec["feasible"]),
        "reason": rec.get("reason"),
        "amplitude_factor": rec["amplitude_factor"],
        "designs_made": cal["designs"],
        "aim_db": cal["sindr_aim_db"],
        "evm_limit": rec["evm"]["design_limit"],
        "converged": rec.get("converged"),
        "numbers": None,
    }
    if rec["feasible"]:
        out["numbers"] = _numbers(front, target_db, "D4", rec)
    return out


AGAIN = "qpsk, calibrated again"  # a linear design whose calibration measured QPSK streams
MORE = "qpsk, searched again"  # the design of :func:`on_target_job`
# pairs compared: name, symbols of D4, symbols and drive of the linear design
BEST = "qpsk, best"
BEST_RANKED = "qpsk, best ranked"  # among the variants that the detection report would rank
PAIRS = (
    ("gaussian", "gaussian", "gaussian", "unchanged"),
    ("qpsk", "qpsk", "qpsk", "unchanged"),
    ("qpsk, largest drive", "qpsk", "qpsk", "largest_drive"),
    ("qpsk, calibrated again", "qpsk", AGAIN, "unchanged"),
    ("qpsk D4 only", "qpsk", "gaussian", "unchanged"),
)
ILLUMINATIONS = ("gs_db", "gs_shaped_db", "gs_matched_db", "i_ch_db")


def _rankable(entry: dict, linear: str, kind: str, drive: str) -> bool:
    """Whether the detection report would rank this linear design at this target.

    It has to meet the target and the rules, or cost less than the smallest margin, and to measure
    within ``det.SINDR_TOL_DB`` of the target, both on its calibration block (the first seed). For
    Gaussian streams that is the stored record.
    """
    if (kind, drive) == ("gaussian", "unchanged"):
        x = entry["stored"][linear]
    else:
        x = entry["linear"][linear][kind]["seeds"][0][drive]
    return bool(x["admissible"] and x["ranked"])


def _pairs(entry: dict, linear: str, seeds) -> list[dict]:
    """D4 against the linear design, by pair of alphabets and seed.

    ``lead_db``: detection ratio of the linear design minus that of D4, by receiver. ``more_db``:
    illumination of D4 minus that of the linear design. None where one of them has no design.
    ``ranked``, by the keys of both: whether the detection report would rank the two designs.
    """
    rows = []
    for name, d4_kind, kind, drive in PAIRS:
        for seed in seeds:
            d4 = next(e for e in entry["d4"] if (e["symbols"], e["seed"]) == (d4_kind, seed))
            others = entry["linear"][linear].get(kind, {"seeds": []})["seeds"]
            a = d4["numbers"]
            b = next((x[drive] for x in others if x["seed"] == seed), None)
            row = {"pair": name, "seed": seed, "lead_db": None, "more_db": None, "ranked": None}
            if a is not None and b is not None:
                row["lead_db"] = {k: b["ratio_db"][k] - v for k, v in a["ratio_db"].items()}
                row["more_db"] = {k: a[k] - b[k] for k in ILLUMINATIONS}
                both = a["ranked"] and _rankable(entry, linear, kind, drive)
                row["ranked"] = dict.fromkeys((*row["lead_db"], *ILLUMINATIONS), both)
            rows.append(row)
    rows += _best_pairs(entry, linear, seeds, BEST)
    return rows + _best_pairs(entry, linear, seeds, BEST_RANKED)


def _best_pairs(entry: dict, linear: str, seeds, pair: str) -> list[dict]:
    """As :func:`_pairs`, both with QPSK, for the variant of the linear design that does best.

    Variants: the stored precoder, the one calibrated again and the one searched again, each
    unchanged and at its largest common drive. One counts if it is admissible on the block of the
    first seed, on which it was calibrated, and for ``BEST_RANKED`` if it also measures close enough
    to the target there to be ranked. For every receiver, and for every illumination, the one with
    the largest mean over the seeds is taken: a choice in favour of the linear design.
    """
    found = [
        (
            [row[drive] for row in entry["linear"][linear][kind]["seeds"]],
            _rankable(entry, linear, kind, drive),
            [kind, drive],
        )
        for kind in ("qpsk", AGAIN, MORE)
        if kind in entry["linear"][linear]
        for drive in ("unchanged", "largest_drive")
    ]
    found = [x for x in found if (x[1] if pair == BEST_RANKED else x[0][0]["admissible"])]

    def best(value):
        rows = (([value(x) for x in xs], ranked, name) for xs, ranked, name in found)
        return max(rows, key=lambda row: np.mean(row[0]))

    ratio = {k: best(lambda x, k=k: x["ratio_db"][k]) for k, *_ in RECEIVERS} if found else {}
    gain = {k: best(lambda x, k=k: x[k]) for k in ILLUMINATIONS} if found else {}
    rows = []
    for i, seed in enumerate(seeds):
        d4 = next(e for e in entry["d4"] if (e["symbols"], e["seed"]) == ("qpsk", seed))["numbers"]
        row = {"pair": pair, "seed": seed, "lead_db": None, "more_db": None, "ranked": None}
        if d4 is not None and found:
            row["lead_db"] = {k: v[0][i] - d4["ratio_db"][k] for k, v in ratio.items()}
            row["more_db"] = {k: d4[k] - v[0][i] for k, v in gain.items()}
            row["ranked"] = {k: d4["ranked"] and v[1] for k, v in (ratio | gain).items()}
            row["variant"] = {k: v[2] for k, v in (ratio | gain).items()}
        rows.append(row)
    return rows


def _spread(values) -> dict:
    v = np.asarray(values, dtype=float)
    return {
        "n": int(v.size),
        "min": float(v.min()),
        "median": float(np.median(v)),
        "max": float(v.max()),
        "positive": int(np.sum(v > 0.0)),
        "told_apart": int(np.sum(v >= det.TIE_DB)),
        "behind": int(np.sum(v <= -det.TIE_DB)),
    }


def _summary(points: list, plan: dict) -> dict:
    """Leads and illumination differences over targets and seeds, by case and pair."""
    out = {}
    for case in plan["targets_db"]:
        mine = [p for p in points if p["case"] == case]
        out[case] = {}
        for name in (*(name for name, *_ in PAIRS), BEST, BEST_RANKED):
            rows = [r for p in mine for r in p["pairs"] if r["pair"] == name]
            have = [r for r in rows if r["lead_db"] is not None]
            out[case][name] = {
                "combinations": len(rows),
                "compared": len(have),
                "ranked": {
                    k: _spread([r["lead_db"][k] for r in have if r["ranked"][k]])
                    for k, *_ in RECEIVERS
                    if any(r["ranked"][k] for r in have)
                },
                "lead_db": {
                    k: _spread([r["lead_db"][k] for r in have]) for k, *_ in RECEIVERS if have
                },
                "more_db": {k: _spread([r["more_db"][k] for r in have]) for k in ILLUMINATIONS}
                if have
                else {},
            }
    return out


# --------------------------------------------------------------------------- text


def _table(head, rows) -> list[str]:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return [*lines, *("| " + " | ".join(str(c) for c in row) + " |" for row in rows), ""]


def _signed(x: float, nd: int = 2) -> str:
    text = f"{x:+.{nd}f}"
    return text if float(text) else f"{0:.{nd}f}"


def _range(values, nd=2, signed=False) -> str:
    """``mean (lowest to highest)``, or the value alone if there is one."""
    show = (lambda x: _signed(x, nd)) if signed else (lambda x: f"{x:.{nd}f}")
    values = list(values)
    if not values:
        return "–"
    if len(values) == 1:
        return show(values[0])
    return f"{show(float(np.mean(values)))} ({show(min(values))} to {show(max(values))})"


def _ends(values, nd=2) -> str:
    lo, hi = _signed(min(values), nd), _signed(max(values), nd)
    return lo if lo == hi else f"{lo} to {hi}"


def _span(s: dict, nd=1) -> str:
    """Lowest to highest of a :func:`_spread`."""
    return _ends((s["min"], s["max"]), nd) + " dB"


CASE_TEXT = {"s8_nadir_p2_k4": "S band", "k8_vsat_p2_k4": "Ku band"}
SYMBOL_TEXT = {"gaussian": "Gaussian", "qpsk": "QPSK", AGAIN: "QPSK, calibrated again"}
SYMBOL_TEXT[MORE] = "QPSK, searched again"


def _numbered(entry, kind) -> list[dict]:
    """Numbers of the admissible D4 designs of one alphabet."""
    return [e["numbers"] for e in entry["d4"] if e["symbols"] == kind and e["numbers"]]


def render(data: dict) -> str:
    """ALPHABET.md from the numbers of alphabet.json."""
    plan, points, other = data["plan"], data["points"], data["against"]
    lines = ["# QPSK in place of Gaussian user symbols", ""]
    if plan["quick"]:
        lines += ["**Quick run with short blocks: a test of the script, not a result.**", ""]
    lines += _text_question(data) + _text_answer(data) + _text_left_out(data)
    lines += _text_method(data)
    lines += _text_control(data) + _text_d4(points) + _text_linear(points, data)
    lines += _text_ratio(data, other) + _text_limits(data) + _text_code(data)
    return "\n".join(lines).rstrip() + "\n"


def _text_question(data) -> list[str]:
    rule = 100 * data["points"][0]["rules"]["evm_max"]
    return [
        f"The stored fronts draw Gaussian user symbols, while their limit on the error-vector "
        f"magnitude ({rule:g} %) is the value TS 38.108 gives for QPSK. Here D4 is made again with "
        f"QPSK symbols, and D2 and D3 are driven by QPSK streams. The question is whether a ground "
        f"receiver that knows only the user data still does worse with D4 than with "
        f"{data['against']}, and whether D4 keeps its advantage in illumination.",
        "",
        "Targets are user SINDRs after pulse shaping. The detection ratio is the one of "
        "`results/c3/detection/DETECTION.md`, with the same receivers and link budget. "
        f"A lead below {data['tie_db']:g} dB is not told apart there, and it is not here. Two "
        "further rules of that report are not applied to the counts over all combinations below. A "
        f"design that measures more than {data['target_tolerance_db']:g} dB from the target is not "
        "ranked there; here it is counted, marked with ‡, and the number of combinations that would "
        "be ranked is given next to each count. The margin of that report grows where the "
        "difference of the two measured SINDRs times the local slope of the detection ratio exceeds "
        f"{data['tie_db']:g} dB; here it is {data['tie_db']:g} dB throughout. At the levels and gains "
        f"of the tables there that product is at most {data['slope_margin_db']:.2f} dB between two "
        "ranked designs; it was not computed for the designs made here.",
        "",
    ]


def _text_left_out(data) -> list[str]:
    """The targets without a comparison, and which designs exist there."""
    if not data["left_out"]:
        return []
    yes = {True: "yes", False: "no", None: "–"}
    rows = [
        [CASE_TEXT[x["case"]], f"{x['target_db']:.2f}"]
        + [yes[x["stored"][d]] for d in ("D2", "D3", "D4")]
        + [f"{x['d4'][k]} of {x['seeds']}" for k in ALPHABETS]
        + [yes[x["again"].get(d)] for d in ("D2", "D3")]
        for x in data["left_out"]
    ]
    head = ["Case", "Target [dB]", *(f"{d}, stored front" for d in ("D2", "D3", "D4"))]
    head += [f"D4, {SYMBOL_TEXT[k]} symbols, seeds with a design" for k in ALPHABETS]
    head += [f"{d}, calibrated for QPSK" for d in ("D2", "D3")]
    return [
        "Targets that are left out of every count and of the other tables, because the stored "
        "front lacks D2, D3 or D4 there. The table says which designs meet the target and the "
        "rules.",
        "",
        *_table(head, rows),
    ]


def _order_text(s: dict, other: str) -> str:
    """Who leads in how many combinations, from a :func:`_spread` of the lead of ``other``."""
    rest = s["n"] - s["told_apart"] - s["behind"]
    parts = [f"{other} ahead in {s['told_apart']}", f"D4 ahead in {s['behind']}"]
    parts += [f"not told apart in {rest}"] if rest else []
    return f"{', '.join(parts)} of {s['n']} ({_span(s)})"


def _ranked_text(pair: dict, name: str, other: str) -> str:
    """The count of :func:`_order_text` and how it reads for the combinations that are ranked."""
    s, ranked = pair["lead_db"][name], pair["ranked"].get(name)
    if ranked is None:
        return f"{_order_text(s, other)}; none of them would be ranked"
    if ranked["n"] == s["n"]:
        return f"{_order_text(s, other)}; all of them would be ranked"
    return f"{_order_text(s, other)}; {ranked['n']} would be ranked: {_order_text(ranked, other)}"


def _targets(entries) -> str:
    """Targets in words: ``-9.56 dB``, ``5.94 and 10.24 dB``."""
    at = [f"{p['target_db']:.2f}" for p in entries]
    return " and ".join([", ".join(at[:-1]), at[-1]] if len(at) > 1 else at) + " dB"


def _verdict(points: list, name: str, other: str) -> str:
    """What becomes of the lead of the linear design with QPSK, target by target.

    The lead with Gaussian symbols against that of the best variant with QPSK, over the seeds.
    """
    groups = {k: [] for k in ("kept", "mixed", "tie", "lost", "none")}
    for p in points:
        a, b = (_at_target(p, pair, "lead_db", name) for pair in ("gaussian", BEST))
        if not (a and b):
            continue
        a, b = _spread(a), _spread(b)
        if not a["told_apart"]:
            groups["none"].append(p)
        elif b["told_apart"] == b["n"]:
            groups["kept"].append(p)
        elif b["told_apart"]:
            groups["mixed"].append(p)
        else:
            groups["lost" if b["behind"] else "tie"].append(p)

    def leads(entries, pair):
        return _ends([v for p in entries for v in _at_target(p, pair, "lead_db", name)]) + " dB"

    texts = {
        "kept": f"{other} stays ahead with QPSK",
        "mixed": f"{other} stays ahead with QPSK for some seeds only",
        "tie": f"the lead of {other} falls below the margin with QPSK",
        "lost": f"{other} loses its lead with QPSK, and D4 leads by the margin or more",
    }
    parts = [
        f"at {_targets(x)} {texts[k]} ({leads(x, 'gaussian')} with Gaussian symbols, "
        f"{leads(x, BEST)} with QPSK and the best variant)"
        for k, x in groups.items()
        if x and k != "none"
    ]
    if groups["none"]:
        x = groups["none"]
        parts.append(
            f"at {_targets(x)} {other} has no lead with Gaussian symbols that could be lost "
            f"({leads(x, 'gaussian')}; {leads(x, BEST)} with QPSK and the best variant)"
        )
    return "; ".join(parts)


def _text_close(points: list, data: dict) -> list[str]:
    """Targets at which D4 leads the best variant by little more than the margin (0 dBi)."""
    other, tie, move = data["against"], data["tie_db"], data["d4_symbol_scatter_db"]
    close = []
    for p in points:
        x = _at_target(p, BEST, "lead_db", "data_0")
        if x and max(x) < 0.0 and tie <= -min(x) < tie + move:
            close.append(p)
    if not close:
        return []
    leads = [-v for p in close for v in _at_target(p, BEST, "lead_db", "data_0")]
    return [
        f"- At {_targets(close)} the lead of D4 over the best variant at 0 dBi, {min(leads):.2f} to "
        f"{max(leads):.2f} dB, is close to the margin of {tie:g} dB. For this receiver one D4 design "
        f"moves by up to {move:.2f} dB between sets of symbols (S band, Gaussian symbols, detection "
        f"report). The firm statement there is that {other} does not lead, not that D4 does."
    ]


def _text_excess(points: list, other: str, tolerance: float) -> list[str]:
    """The SINDR that the stored linear design has over its target with QPSK streams."""
    rows = [(p, p["linear"][other]["qpsk"]["seeds"][0]["unchanged"]) for p in points]
    over = [(p, x["sindr_db"] - p["target_db"]) for p, x in rows]
    over = [(p, v) for p, v in over if v > tolerance]
    if not over:
        return []
    text = ", ".join(f"{v:.2f} dB at {p['target_db']:.2f} dB" for p, v in over)
    return [
        f"- With QPSK streams the stored {other} measures more than its target: {text}. This excess "
        "is illumination given away, so it is part of the deficit of the stored design there."
    ]


def _at_target(entry: dict, pair: str, group: str, key: str) -> list[float]:
    return [r[group][key] for r in entry["pairs"] if r["pair"] == pair and r[group]]


def _text_answer(data) -> list[str]:
    other, tie = data["against"], data["tie_db"]
    lines = [
        "## Answer",
        "",
        f"Counts are over the combinations of target and seed. A design is ahead if it leads by "
        f"{tie:g} dB or more. In brackets: {other} minus D4, lowest to highest. The best variant of "
        f"{other} is, for each receiver and target, the one with the largest detection ratio among "
        "the admissible ones that were tried for QPSK (see below). That favours "
        f"{other} among them, but none of them is shown to be the best {other} for QPSK. A "
        "combination would be ranked if the detection report ranks both designs, that is if they "
        f"measure at most {data['target_tolerance_db']:g} dB from the target and miss neither the "
        "target nor a rule by more than it allows.",
        "",
    ]
    for case, pairs in data["summary"].items():
        gauss, qpsk, best = (pairs[k] for k in ("gaussian", "qpsk", BEST))
        points = [p for p in data["points"] if p["case"] == case]
        lines += [f"**{CASE_TEXT[case]}** (`{case}`)", ""]
        missing = [
            f"{x['combinations'] - x['compared']} of {x['combinations']} with {SYMBOL_TEXT[k]} symbols"
            for k, x in (("gaussian", gauss), ("qpsk", qpsk))
            if x["compared"] < x["combinations"]
        ]
        if missing:
            lines += [
                f"- D4 has no admissible design in {' and in '.join(missing)}; these combinations "
                "are not counted."
            ]
        near = pairs[BEST_RANKED]
        if not (gauss["compared"] and best["compared"]):
            lines += ["- No comparison is possible.", ""]
            continue
        for name, label in (("data_0", "0 dBi"), ("data_10", "10 dBi")):
            lines += [
                f"- Receiver with user data only, {label} towards the satellite: "
                f"{_verdict(points, name, other)}.",
                f"  - Gaussian symbols: {_ranked_text(gauss, name, other)}.",
                f"  - QPSK symbols, stored {other}: {_ranked_text(qpsk, name, other)}.",
                f"  - QPSK symbols, best variant of {other}: {_ranked_text(best, name, other)}.",
            ]
            ranked = best["ranked"].get(name, {"n": 0})["n"]
            if near["compared"] and ranked < best["compared"]:
                lines += [
                    f"  - QPSK symbols, best variant of {other} among those that would be ranked: "
                    f"{_order_text(near['lead_db'][name], other)}."
                ]
        lines += _text_close(points, data)
        lines += _text_excess(points, other, data["target_tolerance_db"])
        a, b, c = (x["more_db"]["gs_matched_db"] for x in (gauss, qpsk, best))
        shares = [
            [x["share_data"] for p in points for x in _numbered(p, kind)] for kind in ALPHABETS
        ]
        lines += [
            f"- Illumination of D4 minus that of {other} after pulse shaping (matched filter): "
            f"{_span(a, 2)} with Gaussian symbols, {_span(b, 2)} with QPSK symbols and the stored "
            f"{other}, {_span(c, 2)} with QPSK symbols and the variant of {other} that illuminates "
            f"most. The median goes from {a['median']:+.2f} to {b['median']:+.2f} and "
            f"{c['median']:+.2f} dB.",
            "- Share of the D4 waveform in the sensing direction that the user data explain: "
            f"{_plain(shares[0])} with Gaussian and {_plain(shares[1])} with QPSK symbols.",
            "",
        ]
        out = [
            f"{p['target_db']:.2f} dB"
            for p in points
            if not p["linear"][other]["qpsk"]["seeds"][0]["unchanged"]["admissible"]
        ]
        if out:
            lines += [
                f"At {', '.join(out)} the stored {other} misses the target or the rule with QPSK "
                "streams (marked §), by the shortfall listed below; unchanged it is not one of the "
                "variants there, although it is in the counts of the stored design.",
                "",
            ]
    lines += _text_earlier(data)
    lines += [
        f"{other} minus D4 by target, mean and range over the seeds [dB]. ‡: this {other} measures "
        f"more than {data['target_tolerance_db']:g} dB from the target; §: it misses the target or "
        "a rule. The detection report ranks neither.",
        "",
    ]
    kinds = ["gaussian", "qpsk", AGAIN, BEST] if data["plan"]["recalibrated"] else ALPHABETS
    kinds = [*kinds, BEST_RANKED] if data["plan"]["recalibrated"] else kinds
    rows = []
    for p in data["points"]:
        at = [CASE_TEXT[p["case"]], f"{p['target_db']:.2f}"]
        for name, label in (("data_0", "0 dBi"), ("data_10", "10 dBi")):
            cells = [
                _range(_at_target(p, k, "lead_db", name), 1, signed=True) + _mark(p, other, k, name)
                for k in kinds
            ]
            rows.append([*at, f"detection ratio, user data only, {label}", *cells])
        cells = [
            _range([-v for v in _at_target(p, k, "more_db", "gs_matched_db")], 1, signed=True)
            + _mark(p, other, k, "gs_matched_db")
            for k in kinds
        ]
        rows.append([*at, "illumination, matched", *cells])
    head = ["Case", "Target [dB]", "Quantity"]
    names = {
        "gaussian": "Gaussian symbols",
        "qpsk": f"QPSK, stored {other}",
        AGAIN: f"QPSK, {other} calibrated again",
        BEST: f"QPSK, best variant of {other}",
        BEST_RANKED: "QPSK, best variant that would be ranked",
    }
    return lines + _table([*head, *(names[k] for k in kinds)], rows)


def _mark(entry: dict, linear: str, kind: str, key: str | None = None) -> str:
    """Mark of a linear design that the detection report would not rank at this target.

    ``kind``: symbols of the unchanged design, or ``BEST``, whose variant depends on ``key``.
    """
    drive = "unchanged"
    if kind in (BEST, BEST_RANKED):
        kind, drive = next(
            (r["variant"][key] for r in entry["pairs"] if r["pair"] == kind and r["lead_db"]),
            (None, None),
        )
    if kind is None or _rankable(entry, linear, kind, drive):
        return ""
    if kind == "gaussian":
        x = entry["stored"][linear]
    else:
        x = entry["linear"][linear][kind]["seeds"][0][drive]
    return " §" if not x["admissible"] else " ‡"


def _plain(values, nd=3) -> str:
    lo, hi = f"{min(values):.{nd}f}", f"{max(values):.{nd}f}"
    return lo if lo == hi else f"{lo} to {hi}"


def _text_earlier(data) -> list[str]:
    """The reported single run next to the same comparison of this check."""
    old = data["earlier"]
    if data["against"] != "D3":  # quick run
        return []
    for p in data["points"]:
        if p["case"] == old["case"] and abs(p["target_db"] - old["target_db"]) < 0.05:
            a, b = (_at_target(p, k, "lead_db", "data_0") for k in ("gaussian", "qpsk D4 only"))
            if a and b:
                return [
                    f"The observation that led to this check was {data['against']} minus D4 = "
                    f"{_signed(old['gaussian_db'], 1)} dB with Gaussian symbols and "
                    f"{_signed(old['qpsk_db'], 1)} dB with QPSK symbols in D4 only ({CASE_TEXT[p['case']]}, "
                    f"{p['target_db']:.2f} dB, user data only, 0 dBi). The same comparison gives here "
                    f"{_range(a, 1, signed=True)} dB and {_range(b, 1, signed=True)} dB. With QPSK "
                    f"streams in {data['against']} as well it is "
                    f"{_range(_at_target(p, 'qpsk', 'lead_db', 'data_0'), 1, signed=True)} dB, and with "
                    f"the best variant of {data['against']} "
                    f"{_range(_at_target(p, BEST, 'lead_db', 'data_0'), 1, signed=True)} dB.",
                    "",
                ]
    return []


def _limit_kept_text(data) -> str:
    """Where the calibration for QPSK had to be repeated, in words; empty if nowhere."""
    at = [
        f"{CASE_TEXT[p['case']]} {p['target_db']:.2f} dB"
        for p in data["points"]
        if p["linear"].get("D3", {}).get(AGAIN, {}).get("limit_kept")
    ]
    if not at:
        return ""
    return (
        f"At {', '.join(at)} this calibration alternated between designs above the error-vector rule "
        "and designs below the SINDR target and left D3 without one of its own; there it was "
        "repeated without the step that raises the limit of a design far below the rule. "
    )


def _searched_text(data) -> str:
    """Where D3 was searched once more for QPSK, and what that gave; empty if nowhere."""
    parts = []
    for p in data["points"]:
        kinds = p["linear"].get("D3", {})
        if MORE not in kinds:
            continue
        a, b = (kinds[k]["seeds"][0]["unchanged"] for k in (AGAIN, MORE))
        gain = b["gs_matched_db"] - a["gs_matched_db"]
        parts.append(
            f"{CASE_TEXT[p['case']]} {p['target_db']:.2f} dB (error-vector magnitude "
            f"{100 * b['evm']:.1f} instead of {100 * a['evm']:.1f} %, SINDR "
            f"{b['sindr_db'] - p['target_db']:+.2f} instead of "
            f"{a['sindr_db'] - p['target_db']:+.2f} dB from the target, illumination after pulse "
            f"shaping {_signed(gain)} dB)"
        )
    if not parts:
        return ""
    return (
        "Where this calibration was repeated, or ended further above the target than the detection "
        "report ranks, D3 was searched once more for QPSK (marked searched again) over "
        f"{ON_TARGET_LIMITS} limits of the error-vector magnitude of the design, and of the "
        "admissible designs the one that illuminates most was kept. First seed, against the "
        f"design calibrated again: {'; '.join(parts)}. "
    )


def _text_method(data) -> list[str]:
    plan = data["plan"]
    sizes = plan["sizes"]
    blocks = sizes.get("ce_blocks", exp.CE_BLOCKS)
    n = sizes.get("shaped_symbols", exp.SHAPED_SYMBOLS)
    seeds = ", ".join(str(s) for s in plan["seeds"])
    return [
        "## What was computed",
        "",
        "- **D4.** `satisac.study.point`, the function behind the stored fronts, with the same aim, "
        "rules, amplitude ladder, calibration and starting precoder, and "
        f"{blocks} × {sizes.get('ce_symbols', exp.CE_SYMBOLS)} symbols. Three things differ with "
        "QPSK. All streams of the starting precoder, its sensing streams included, are QPSK. The "
        "streams of a block are not made exactly orthogonal, because that would change the "
        "alphabet; the table has a control for this. The amplitude caps still come from the "
        "test signal of the study, a constant envelope with uniform phases.",
        "- **D2 and D3.** The precoders are made again as for the stored fronts (they are not "
        "stored) and driven by streams of either alphabet; these precoders are not calibrated again. "
        + (
            "In a second run the same search and calibration measure a QPSK block instead of the "
            "Gaussian one (marked calibrated again); the model inside the designs and the drive cap "
            "per element stay those for Gaussian signals. "
            + _limit_kept_text(data)
            + _searched_text(data)
            if plan["recalibrated"]
            else ""
        )
        + "Leakage ratio, mask margin and detection values are read on a "
        f"block of {n} symbols per seed, as in the study; SINDR and error-vector magnitude on a "
        f"block of {study.EVM_BLOCK * n} symbols, which here is not normalised (neither alphabet).",
        "- **Largest common drive.** For the linear designs the drive of all elements is changed "
        "together up to the point where a rule or the SINDR target, measured on the "
        f"{study.EVM_BLOCK * n}-symbol block of the first seed, stops it. The cap per element, "
        "which the study takes from a Gaussian test signal, is not applied here, so this is an upper "
        "estimate of what a new calibration of the drive alone could gain, for both alphabets. "
        f"Changes up to {OFFSET_RANGE_DB[1]:g} dB are searched; where nothing stops the drive below "
        "that, the value is a lower limit and is marked ≥.",
        f"- **Variants of {data['against']} for QPSK.** The stored precoder"
        + (
            ", the one calibrated again and, where there is one, the one searched again, each"
            if plan["recalibrated"]
            else ","
        )
        + " as it is and at its largest common drive; a variant counts if it meets the target and the "
        "rule on the block of the first seed. These are the designs that were tried, not a search for "
        f"the best {data['against']} for QPSK.",
        f"- **Seeds.** {seeds}; the first is the stored one. A seed draws the symbols of D4 and the "
        "blocks on which the linear designs are read. The precoders of D2 and D3 are those of the "
        "stored seed.",
        "- **Admissible** means that the SINDR target and the error-vector rule are met as measured. "
        "The leakage ratio and the mask are enforced by the drive caps, and the readings of the "
        "short blocks are listed, as in the study.",
        "",
    ]


def control_held(data: dict) -> bool:
    """Whether every control lies within the tolerance of the plan."""
    keys = ["illumination_db"] + ["largest_ratio_db"] * data["plan"]["ratio_checked"]
    return all(
        c[k] <= data["plan"]["tolerance_db"]
        for p in data["points"]
        for c in p["control"].values()
        for k in keys
    )


def _text_control(data) -> list[str]:
    tol, plan = data["plan"]["tolerance_db"], data["plan"]
    rows, worst = [], {}
    for p in data["points"]:
        for d, c in p["control"].items():
            old = worst.get(d, (0.0, 0.0))
            worst[d] = (max(old[0], c["illumination_db"]), max(old[1], c["largest_ratio_db"]))
            rows.append(
                (CASE_TEXT[p["case"]], f"{p['target_db']:.2f}", d)
                + tuple(f"{c[k]:+.1e}" for k in ("gs_db", "gs_matched_db", "sindr_db"))
                + (f"{100 * c['evm']:+.1e}", f"{c['share_data']:+.1e}")
                + (f"{c['ratio_db']['data_0']:+.1e}",)
            )
    held = control_held(data)
    what = "illuminations and detection ratios" if plan["ratio_checked"] else "illuminations"
    lines = [
        "## Control: Gaussian symbols and the stored seed",
        "",
        f"The same route with Gaussian symbols {'reproduces' if held else 'does not reproduce'} the "
        f"stored {what} within the accepted {tol:g} dB. Largest deviation of an illumination and of a "
        "detection ratio: "
        + "; ".join(f"{d} {a:.1e} and {b:.1e} dB" for d, (a, b) in worst.items())
        + ".",
        "",
    ]
    lines += _table(
        ("Case", "Target [dB]", "Design", "Illumination, symbol rate [dB]")
        + ("Illumination, matched [dB]", "SINDR [dB]", "EVM [% points]", "Share explained by data")
        + ("Detection ratio, data only, 0 dBi [dB]",),
        rows,
    )
    extra, moved, raised = [], [], []
    for p in data["points"]:
        a = [e for e in p["d4"] if e["symbols"] == "gaussian, not orthogonal" and e["numbers"]]
        for e in a:
            same = next(x for x in p["d4"] if x["symbols"] == "gaussian" and x["seed"] == e["seed"])
            x, y = e["numbers"], same["numbers"]
            qpsk = next(x for x in p["d4"] if x["symbols"] == "qpsk" and x["seed"] == e["seed"])
            if y and qpsk["numbers"]:
                moved.append(x["ratio_db"]["data_0"] - y["ratio_db"]["data_0"])
                raised.append(qpsk["numbers"]["ratio_db"]["data_0"] - y["ratio_db"]["data_0"])
                extra.append(
                    f"{CASE_TEXT[p['case']]}, {p['target_db']:.2f} dB: illumination "
                    f"{_signed(x['gs_matched_db'] - y['gs_matched_db'])} dB, explained share "
                    f"{x['share_data']:.3f} instead of {y['share_data']:.3f}, detection ratio at 0 dBi "
                    f"{_signed(x['ratio_db']['data_0'] - y['ratio_db']['data_0'])} dB"
                )
    if extra:
        what = (
            f"QPSK symbols change that detection ratio by {_ends(raised)} dB with the same seed. "
        )
        if all(m * q <= 0.0 for m, q in zip(moved, raised, strict=True)):
            what += (
                "Dropping the orthogonality moves it the other way, so it does not explain the "
                "difference between the alphabets."
            )
        else:
            what += (
                "Where both have the same sign, dropping the orthogonality explains part of the "
                "difference between the alphabets."
            )
        lines += [
            "D4 with Gaussian streams that are not made orthogonal, against the control (one seed "
            f"each): {'; '.join(extra)}. {what}",
            "",
        ]
    if plan["quick"]:
        lines += ["The short blocks of the quick run are other designs than the stored ones.", ""]
    return lines


def _reading(x: dict) -> list[str]:
    """Cells that D4 and the linear designs share."""
    return [
        f"{x['sindr_db']:.2f}",
        f"{100 * x['evm']:.1f}",
        f"{x['aclr_db']:.2f}",
        f"{x['mask_margin_db']:.2f}",
        f"{x['gs_db']:.2f}",
        f"{x['gs_shaped_db']:.2f}",
        f"{x['gs_matched_db']:.2f}",
        f"{x['share_data']:.3f}",
    ]


READING = ("SINDR [dB]", "EVM [%]", "Leakage ratio [dB]", "Mask margin [dB]")
READING += ("Illumination, symbol rate [dB]", "after pulse shaping, all frequencies [dB]")
READING += ("after pulse shaping, matched [dB]", "Share explained by user data")


def _text_d4(points) -> list[str]:
    rows = []
    for p in points:
        for e in p["d4"]:
            x = e["numbers"]
            cells = _reading(x) if x else ["–"] * len(READING)
            name = SYMBOL_TEXT.get(e["symbols"], "Gaussian, not orthogonal")
            factor = "–" if e["amplitude_factor"] is None else f"{e['amplitude_factor']:g}"
            rows.append(
                [CASE_TEXT[p["case"]], f"{p['target_db']:.2f}", name, e["seed"]]
                + [
                    "yes" if e["admissible"] else f"no ({e['reason'] or 'no design'})",
                    factor,
                    *cells,
                ]
            )
    head = ("Case", "Target [dB]", "Symbols", "Seed", "Admissible", "Amplitude factor", *READING)
    lines = ["## D4, every design", "", *_table(head, rows)]
    for kind in ALPHABETS:
        mine = [e for p in points for e in p["d4"] if e["symbols"] == kind]
        good = [e for e in mine if e["admissible"]]
        cost = max((e["numbers"]["short_cost_db"] for e in good), default=0.0)
        short = {}
        for e in good:
            for rule, v in e["numbers"]["short"].items():
                short.setdefault(rule, []).append(v)
        names = {"aclr": "leakage ratio", "mask": "mask"}
        text = "; ".join(
            f"{names[r]} short in {len(v)}, by up to {max(v):.2f} dB" for r, v in short.items()
        )
        if text:
            text += (
                f"; removing the largest one would cost {cost:.2f} dB of output power, estimated as in "
                "the detection report"
            )
        lines += [
            f"{SYMBOL_TEXT[kind]} symbols: {len(good)} of {len(mine)} searches end with an admissible "
            f"design. Readings of the leakage ratio and the mask: {text or 'none short of a rule'}.",
            "",
        ]
    return lines


STREAM_TEXT = {
    "gaussian": "Gaussian streams",
    "qpsk": "QPSK streams",
    AGAIN: "QPSK streams, designs calibrated again",
    MORE: "QPSK streams, D3 searched again",
}


def _text_linear(points, data) -> list[str]:
    rows, drive, against = [], [], data["against"]
    for p in points:
        for d, kinds in p["linear"].items():
            for kind, got in kinds.items():
                xs = [r["unchanged"] for r in got["seeds"]]
                long = [x["long_block"] for x in xs]
                cells = [_range([x["sindr_db"] for x in xs]) + _mark(p, d, kind)]
                cells += [_range([100 * x["evm"] for x in xs])]
                cells += [
                    _range([x["aclr_db"] for x in long]),
                    _range([x["mask_margin_db"] for x in long]),
                ]
                cells += [
                    _range([x[k] for x in xs]) for k in ("gs_db", "gs_shaped_db", "gs_matched_db")
                ]
                cells += [_range([x["share_data"] for x in xs], 3)]
                at = [CASE_TEXT[p["case"]], f"{p['target_db']:.2f}", d, SYMBOL_TEXT[kind]]
                rows.append([*at, f"{sum(x['admissible'] for x in xs)} of {len(xs)}", *cells])
                f, ys = got["drive"], [r["largest_drive"] for r in got["seeds"]]
                gain = [
                    y["gs_matched_db"] - x["gs_matched_db"] for x, y in zip(xs, ys, strict=True)
                ]
                more = [
                    y["ratio_db"]["data_0"] - x["ratio_db"]["data_0"]
                    for x, y in zip(xs, ys, strict=True)
                ]
                stop = STOP_TEXT[f["stopped_by"]]
                drive.append(
                    [
                        *at,
                        "≥ " * (f["stopped_by"] == "range") + _signed(f["offset_db"]),
                        stop,
                        _range(gain, signed=True),
                        _range(more, signed=True),
                    ]
                )
    lines = [
        "## D2 and D3 with either alphabet",
        "",
        "Mean and range over the seeds. Leakage ratio and mask margin are those of the long block. "
        "Admissible: in how many of the blocks the SINDR target and the error-vector rule are met; "
        "the calibration ends close to both, so that the blocks scatter around them. Unless named "
        "otherwise, the precoders are those of the stored fronts. ‡ marks a design that measures more "
        f"than {data['target_tolerance_db']:g} dB from the target, § one that misses the target or a "
        "rule on the block of the first seed (Gaussian: the stored record).",
        "",
    ]
    lines += _table(("Case", "Target [dB]", "Design", "Symbols", "Admissible", *READING), rows)
    for kind in (*ALPHABETS, AGAIN, MORE):
        seen = [
            (x["unchanged"], p)
            for p in points
            for kinds in p["linear"].values()
            if kind in kinds
            for x in kinds[kind]["seeds"]
        ]
        if not seen:
            continue
        high = max(
            x["unchanged"]["sindr_db"] - p["target_db"]
            for p in points
            for x in p["linear"][against].get(kind, {"seeds": []})["seeds"]
        )
        low = max(p["target_db"] - x["sindr_db"] for x, p in seen)
        over = max(100 * (x["evm"] - p["rules"]["evm_max"]) for x, p in seen)
        missed = sum(not x["admissible"] for x, _ in seen)
        lines += [
            f"{STREAM_TEXT[kind]}: {missed} of {len(seen)} blocks miss the target or the rule. "
            + (f"Largest shortfall of the SINDR: {low:.2f} dB. " if low > 0.0 else "")
            + f"Largest excess of the SINDR over the target, {against} only: {high:.2f} dB. "
            + f"Highest error-vector magnitude minus the rule: {over:+.2f} percentage points.",
            "",
        ]
    for d in data["plan"]["linear"]:
        parts = []
        for case in data["plan"]["targets_db"]:
            mine = [p["linear"][d] for p in points if p["case"] == case]

            def change(key, mine=mine):
                return [
                    b["unchanged"][key] - a["unchanged"][key]
                    for x in mine
                    for a, b in zip(x["gaussian"]["seeds"], x["qpsk"]["seeds"], strict=True)
                ]

            evm, gs = [100 * v for v in change("evm")], change("gs_matched_db")
            aclr = [
                b["unchanged"]["long_block"]["aclr_db"] - a["unchanged"]["long_block"]["aclr_db"]
                for x in mine
                for a, b in zip(x["gaussian"]["seeds"], x["qpsk"]["seeds"], strict=True)
            ]
            parts.append(
                f"{CASE_TEXT[case]}: error-vector magnitude {_ends(evm, 1)} percentage points, "
                f"leakage ratio {_ends(aclr)} dB, illumination (matched) {_ends(gs)} dB"
            )
        lines += [
            f"Change of {d} from Gaussian to QPSK streams, same seed. {'. '.join(parts)}.",
            "",
        ]
    lines += [
        "Largest common change of the drive at which the rules and the target are still met, what "
        "stops it, and what it brings (against the unchanged precoder with the same symbols). With "
        "Gaussian streams the change shows the scatter of the calibration and, where the cap per "
        "element binds, the part of the drive that this cap holds back.",
        "",
    ]
    head = ("Case", "Target [dB]", "Design", "Symbols", "Change of drive [dB]", "Stopped by")
    head += ("Illumination, matched [dB]", "Detection ratio, data only, 0 dBi [dB]")
    return lines + _table(head, drive)


STOP_TEXT = {
    "aclr": "leakage ratio",
    "mask": "mask",
    "evm": "error-vector magnitude",
    "drive": "10 dB element drive",
    "sindr": "SINDR target",
    "range": "nothing up to the end of the searched range",
}


def _text_ratio(data, other) -> list[str]:
    points, labels, none = data["points"], data["receivers"], {"seeds": []}
    kinds = [*ALPHABETS, AGAIN] if data["plan"]["recalibrated"] else ALPHABETS
    lines = [
        "## Detection ratio",
        "",
        f"Detection ratio [dB], mean and range over the seeds. ‡ and § mark a {other} that the "
        "detection report would not rank, as above.",
        "",
    ]
    for case in data["plan"]["targets_db"]:
        rows = []
        for p in (p for p in points if p["case"] == case):
            for name, label in labels.items():
                cells = [f"{p['target_db']:.2f}", label]
                for kind in kinds:
                    xs = [r["unchanged"] for r in p["linear"][other].get(kind, none)["seeds"]]
                    if kind != AGAIN:  # D4 is the same as with QPSK symbols
                        ys = [x["ratio_db"][name] for x in _numbered(p, kind)]
                        cells.append(_range(ys, 1))
                    mark = _mark(p, other, kind) if xs else ""
                    cells.append(_range([x["ratio_db"][name] for x in xs], 1) + mark)
                    cells.append(_range(_at_target(p, kind, "lead_db", name), 1, signed=True))
                rows.append(cells)
        head = ["Target [dB]", "Receiver"]
        for kind in kinds:
            t = SYMBOL_TEXT[kind]
            head += [f"D4, {t}"] * (kind != AGAIN) + [f"{other}, {t}", f"{other} − D4, {t}"]
        lines += [f"**{CASE_TEXT[case]}**", "", *_table(head, rows)]
    rows = []
    for case, pairs in data["summary"].items():
        for name in ("data_0", "data_10", "data_ref10", "perfect"):
            for pair, x in pairs.items():
                if not x["compared"]:
                    continue
                v = x["lead_db"][name]
                ranked = x["ranked"].get(name, {"n": 0, "told_apart": 0, "behind": 0})
                cells = [CASE_TEXT[case], labels[name], PAIR_TEXT[pair].format(other)]
                cells += [f"{v[k]} ({ranked[k]})" for k in ("n", "told_apart", "behind")]
                cells += [_signed(v["min"], 1)]
                rows.append([*cells, _signed(v["median"], 1), _signed(v["max"], 1)])
    tie = f"{data['tie_db']:g} dB"
    lines += [
        f"{other} minus D4 over all targets and seeds of a case [dB]. In brackets: the combinations "
        "that the detection report would rank.",
        "",
    ]
    head = ("Case", "Receiver", "Symbols", "Combinations", f"{other} leads by {tie} or more")
    head += (f"D4 leads by {tie} or more", "lowest", "median", "highest")
    return lines + _table(head, rows)


PAIR_TEXT = {
    "gaussian": "Gaussian in both",
    "qpsk": "QPSK in both, {} unchanged",
    "qpsk, largest drive": "QPSK in both, {} at its largest common drive",
    "qpsk, calibrated again": "QPSK in both, {} calibrated again",
    "qpsk D4 only": "QPSK in D4, Gaussian in {}",
    "qpsk, best": "QPSK in both, {} at its best variant",
    "qpsk, best ranked": "QPSK in both, {} at its best variant that would be ranked",
}


def _text_limits(data) -> list[str]:
    points, seeds = data["points"], data["plan"]["seeds"]
    high = [
        f"{np.log2(1 + 10 ** (p['target_db'] / 10)):.2f} bit/s/Hz at {p['target_db']:.2f} dB"
        for p in points
        if np.log2(1 + 10 ** (p["target_db"] / 10)) > 2.0
    ]
    rate = (
        "The comparison is at equal SINDR, not at equal rate. The rate of QPSK symbols is below the "
        "log2(1 + SINDR) of the study at every target, by little at the lowest ones"
    )
    rate += (
        f". QPSK carries at most 2 bit per symbol, so that it cannot reach that rate at all "
        f"where it is higher: {', '.join(high)}."
        if high
        else "."
    )
    return [
        "## What the check does not cover",
        "",
        "- Other user layouts. In the layout of both cases one user lies close to the sensing direction "
        f"(beam correlation {_range(sorted({round(p['beam_correlation'], 2) for p in points}), 2)}). An "
        f"earlier single run over {data['earlier']['layouts']} layouts with QPSK symbols in D4 only, "
        f"which is not repeated here, left D4 behind in {data['earlier']['still_behind']} of them.",
        "- 16QAM symbols and their own limit of 12.5 %, and any other alphabet.",
        f"- {data['against']} designed for QPSK: the model of the amplifier distortion inside the "
        "design and the drive cap per element hold for Gaussian signals; only the calibration "
        "against measured values was repeated"
        + (", with the further search named above" if _searched_text(data) else "")
        + ". A better design for QPSK may exist.",
        "- Multi-carrier transmission. The streams here are single-carrier. The time samples of "
        "many QPSK subcarriers are close to Gaussian, so the QPSK values cannot be carried over to "
        "an OFDM downlink without a run of their own.",
        "- D2c, the clipped and filtered variant.",
        f"- The scatter beyond the seeds used ({len(seeds)}): the ranges are those of these seeds.",
        f"- {rate}",
        "",
    ]


def _text_code(data) -> list[str]:
    c = data["code"]
    same = all(v == c["package"] for v in c["stored_package"].values())
    return [
        "## Code state",
        "",
        f"Commit {c['commit']}, package sources {c['package']} "
        f"({'the same as' if same else 'not the same as'} those of the stored fronts), computing "
        f"functions of this script {c['computation']}; Python {c['python']}, numpy {c['numpy']}, "
        f"scipy {c['scipy']}, jax {c['jax']}. Processor time {data['cpu_seconds'] / 3600:.1f} h. "
        "Command: `scripts/c3_alphabet_check.py"
        f"{' --quick' if data['plan']['quick'] else ''}"
        f"{' --all-targets' if max(map(len, data['plan']['targets_db'].values())) > 3 else ''}`.",
        "",
    ]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, default=ROOT / "results/c3/data")
    ap.add_argument("--out", type=Path, default=ROOT / "results/c3/alphabet")
    ap.add_argument("--work", type=Path, default=None, help="keep the result of every job here")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--quick", action="store_true", help="one case, target and seed, short blocks")
    ap.add_argument("--all-targets", action="store_true", help="every stored target, not three")
    ap.add_argument("--render", action="store_true", help="only write the text from alphabet.json")
    args = ap.parse_args(argv)
    if args.render:
        data = json.loads((args.out / "alphabet.json").read_text())
        (args.out / "ALPHABET.md").write_text(render(data))
        return 0
    state = code_state()
    fronts = {c: json.loads((args.data / f"front_{c}.json").read_text()) for c in CASES}
    make = quick_plan if args.quick else all_targets_plan if args.all_targets else full_plan
    plan = make(fronts)
    jobs = plan_jobs(plan, fronts)
    results = _run_all(jobs, args.workers, args.work, state)
    for more in (second_jobs, third_jobs):
        results |= _run_all(more(jobs, results), args.workers, args.work, state)
    data = json.loads(json.dumps(collect(plan, fronts, results, state)))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "alphabet.json").write_text(json.dumps(data, indent=1) + "\n")
    (args.out / "ALPHABET.md").write_text(render(data))
    print(f"{args.out / 'ALPHABET.md'}: {data['cpu_seconds']:.0f} s of processor time")
    return 0


if __name__ == "__main__":
    sys.exit(main())
