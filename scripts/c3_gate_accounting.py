"""Gate G2 of DEC-51: array gain of D4 against D3 with one definition of the error-vector magnitude.

    uv run python scripts/c3_gate_accounting.py --work DIR [--out results/c3/gate] [--budget SECONDS]

The in-band and the total illumination of a design are its radiated power times the array gain it has
towards the sensing direction. In the stored fronts D4 (constant envelope) radiates more than D3
(amplifier-aware linear precoder) and has less array gain. Both are held to the same number, 17.5 %,
but not to the same quantity:

- Linear designs (D2, D3). At symbol rate ``sqrt(distortion / signal)`` (``Evaluation.evm``,
  ``firstorder._model``): interference between the streams is left out. After pulse shaping the
  matched-filter samples of a user are fitted by least squares on *all* streams of the precoder
  (``streams`` of ``waveform.evaluate_outputs``), and what the fit leaves is the error.
- D4. At symbol rate what one real scaling of the received block leaves of the user's *own* symbols,
  after pulse shaping (no ``streams`` given) what one complex gain on the own symbols leaves. The
  error therefore holds the interference between the users.

Both are taken over the power of the own symbols, without receiver noise. The SINDR counts
interference, distortion and noise for every design and is not touched here.

*Two common definitions.* ``own``: all that is no multiple of the user's own symbols is error, for
every design (definition A; the designs D2 and D3 are made again). ``streams``: only what no linear
combination of the streams explains is error, for every design (definition B; D4 is made again).
Designs are made again under the changed definition: it enters the constraint of the solver, the
back-off search of D2, the calibration on pulse-shaped signals and the measured values. The functions
of the package are replaced for the time of a call; nothing under ``src/satisac`` is changed.

*Rule of decision*, fixed before the deciding run (:func:`decide`).

- Array gain of a design: total illumination of the sensing direction over the total radiated power,
  both after pulse shaping over the simulated band, from the reported block of the design; 0 dB is a
  beam to which all elements add in phase. The loss is that of D3 minus that of D4, both made for the
  same target and with the same seed.
- Definition A compares D3 made under ``own`` with D4 as in the study, definition B compares D3 as in
  the study with D4 made under ``streams``. The D4 of definition B is the brighter (symbol rate, as in
  the study) of its own search and the D4 of the study, which is admissible under ``streams`` too.
- A definition holds if the median of the loss over the three seeds is at least 0.5 dB at each of the
  three middle targets of the main Ku case. A seed without an admissible design on either side is
  listed and left out; with fewer than two seeds left at a target that target is not computed.
- The gate holds only if it holds for every definition that could be computed. It fails if a computed
  median is below 0.5 dB. It is undecided if none is, but a target is not computed, or if the control
  misses the stored records by more than 0.05 dB.
- Two more readings are given and do not decide: the in-band illumination (matched filter) over the
  total radiated power, and the symbol-rate values. When this rule was written, the stored records
  (one seed, unequal definitions) were known: losses of 0.73, 0.93 and 0.46 dB in the deciding
  reading and 0.74, 1.03 and 0.58 dB in the in-band one. The deciding reading is the stricter one.

*Changed after the run had started.* The rule is unchanged. The solver of definition B at first let the
first block of a D4 design choose the linear map for the others. After one design of the deciding case
(2.437 dB, seed of the fronts, loss 0.69 dB) later blocks were found not to reach their limits, which
left D4 weaker than necessary and so favoured the gate. The blocks are now designed together, which
gives D4 more illumination at the same limit. All jobs were run again with this solver.
"""

import argparse
import contextlib
import dataclasses
import functools
import hashlib
import inspect
import json
import os
import subprocess
import sys
import time
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # before the first import of numpy
import c3_experiments as exp  # noqa: E402
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

from satisac import pa, study, waveform  # noqa: E402
from satisac.designs import constant_envelope as ce  # noqa: E402
from satisac.designs import firstorder  # noqa: E402
from satisac.evaluate import Evaluation  # noqa: E402

KU, S = "k8_vsat_p2_k4", "s8_nadir_p2_k4"
DECIDING = {KU: (2.437, 4.437, 5.937)}
# The middle rate of D4 - D3 in the S case is 1.26 bit/s/Hz, 1.46 dB: the two targets next to it
REPORTED = {S: (1.713, -0.287)}
SEEDS = (exp.SEED, 20261301, 20261302)  # the first is that of the stored fronts
THRESHOLD_DB = 0.5
CONTROL_TOL_DB = 0.05
MIN_SEEDS = 2
OWN, STREAMS = "own", "streams"
STUDY = {"linear": STREAMS, "d4": OWN}  # what the study uses
DEFINITIONS = {
    "A": {"D3": OWN, "D4": OWN, "label": "all interference counted, for D3 too"},
    "B": {"D3": STREAMS, "D4": STREAMS, "label": "error is what no linear combination explains"},
}
AS_STORED = {"D3": STREAMS, "D4": OWN, "label": "unequal definitions of the study"}
READINGS = ("total", "in_band", "symbol")


def _db(x) -> float:
    return float(10.0 * np.log10(x))


# --------------------------------------------------------------------------- changed definitions


@contextlib.contextmanager
def replaced(*changes):
    """Set ``(owner, name, value)`` attributes while the context is open.

    The compiled functions of the solvers are dropped at both ends: they hold the definition with
    which they were traced and their cache does not know about it.
    """
    before = [(owner, name, vars(owner)[name]) for owner, name, _ in changes]
    solvers = (firstorder._compiled, ce._compiled)
    try:
        for owner, name, value in changes:
            setattr(owner, name, value)
        for solver in solvers:
            solver.cache_clear()
        yield
    finally:
        for owner, name, value in before:
            setattr(owner, name, value)
        for solver in solvers:
            solver.cache_clear()


def _own_error_model(original):
    """``firstorder._model`` with interference and distortion over the signal as last value."""

    def model(w, hh, a_t, amp, hardware, qmax, order):
        sindr, illum, illum_lin, p_in, p_out, _ = original(w, hh, a_t, amp, hardware, qmax, order)
        k = hh.shape[0]
        sent = w[:, :k]
        if hardware == "amplifier":
            sent = pa.bussgang_gain(amp, jnp.maximum(p_in, pa._TINY), order, jnp)[:, None] * sent
        gain = jnp.diagonal(hh @ sent)
        signal = jnp.real(gain) ** 2 + jnp.imag(gain) ** 2
        error = signal / sindr - 1.0  # the noise has power one
        evm_power = (jnp.maximum(error, 0.0) + firstorder.DISTORTION_FLOOR) / signal
        return sindr, illum, illum_lin, p_in, p_out, evm_power

    return model


def _own_calibration_values(scn, w, n_symbols, seed):
    """``study.calibration_values`` with everything but the user's own symbols as error."""
    wf = _calibration_block(scn, w, n_symbols, seed, False)
    return float(wf.sindr.min()), float(wf.evm.max())


def _calibration_block(scn, w, n_symbols, seed, fit_streams, emission=None):
    """The pulse-shaped calibration block of a linear precoder, that of ``calibration_values``."""
    rng = np.random.default_rng([seed, study.EVM_STREAM])
    s = study._normalised_block(w.shape[1], study.EVM_BLOCK * n_symbols, rng)
    streams = s if fit_streams else None
    return waveform.evaluate_block(scn, w @ s, s[: scn.k], emission=emission, streams=streams)


def linear_error_of_own_symbols():
    """D2 and D3 are made with all interference counted as error while the context is open."""
    evm = property(lambda ev: np.sqrt((ev.interference + np.maximum(ev.distortion, 0)) / ev.signal))
    return replaced(
        (firstorder, "_model", _own_error_model(firstorder._model)),
        (Evaluation, "evm", evm),
        (study, "calibration_values", _own_calibration_values),
    )


def stream_fit(hh, y, symbols):
    """Least-squares coefficients (K, K) of the received signals on the user streams."""
    return np.linalg.lstsq(symbols.T, (hh @ y).T, rcond=None)[0].T


def evm_of_streams(r, symbols, fit):
    """Error left by ``fit`` over the power of the user's own part, a ratio for every user."""
    left = np.mean(np.abs(r - fit @ symbols) ** 2, axis=1)
    signal = np.abs(np.diagonal(fit)) ** 2 * np.mean(np.abs(symbols) ** 2, axis=1)
    return np.sqrt(left / signal)


def _block_metrics_of_streams(original):
    """``_block_metrics`` whose error is what no linear map of the user streams of the block explains.

    Returned is the ``mse0`` for which ``(1 / mse0 - 1)**-0.5`` is the error-vector magnitude.
    """

    def metrics(theta, hh, a_t, symbols, a_out, scaling, evm_scaling, fixed):
        rate, illum, _ = original(theta, hh, a_t, symbols, a_out, scaling, evm_scaling, fixed)
        r = hh @ (a_out * jnp.exp(1j * theta))
        gram = symbols @ jnp.conj(symbols).T
        fit = jnp.linalg.solve(gram.T, (r @ jnp.conj(symbols).T).T).T
        rest = r - fit @ symbols
        left = jnp.sum(jnp.real(rest) ** 2 + jnp.imag(rest) ** 2, axis=1)
        own = jnp.diagonal(fit)
        power = jnp.sum(jnp.real(symbols) ** 2 + jnp.imag(symbols) ** 2, axis=1)
        signal = (jnp.real(own) ** 2 + jnp.imag(own) ** 2) * power
        return rate, illum, left / (left + signal)

    return metrics


def solve_blocks_of_streams(
    scn, gamma=None, n_blocks=3, n_symbols=256, rng=None, start=None, **kwargs
):
    """``solve_blocks`` with the error-vector magnitude of definition B; needs the context below.

    Without a limit on the error the blocks are those of the study. With a limit the blocks, with the
    same symbols as there, are designed together as one, so that one linear map from the user streams
    to the users, and one scaling per user, are chosen for all of them. In the study the first block
    chooses the scaling for the others; a map chosen that way left later blocks that no longer
    reached their limit.
    """
    if kwargs.get("evm_max") is None:
        pooled = ce.solve_blocks(scn, gamma, n_blocks, n_symbols, rng, start, **kwargs)
    else:
        streams = kwargs["w_init"].shape[1]
        drawn = [
            ce.symbol_streams.draw("gaussian", (streams, n_symbols), rng) for _ in range(n_blocks)
        ]
        rows = [np.linalg.qr(s.conj().T)[0].conj().T for s in drawn]  # as in the solver
        sym = np.sqrt(n_symbols) * np.concatenate(rows, axis=1)
        prepared = types.SimpleNamespace(draw=lambda *_: sym)
        begin = None if start is None else start.blocks[0]
        kept, ce.symbol_streams = ce.symbol_streams, prepared
        try:
            block = ce.solve_constant_envelope(
                scn, gamma, sym.shape[1], rng, start=begin, orthogonal=False, **kwargs
            )
        finally:
            ce.symbol_streams = kept
        pooled = ce.pool(scn, [block])
    y = np.concatenate([b.y for b in pooled.blocks], axis=1)
    sym = np.concatenate([b.symbols for b in pooled.blocks], axis=1)
    evm = evm_of_streams(scn.hh @ y, sym, stream_fit(scn.hh, y, sym))
    return dataclasses.replace(pooled, evm=evm)


def d4_error_of_streams():
    """D4 is made with only the part outside the span of the user streams as error."""
    measure = waveform.evaluate_block

    def evaluate_block(scn, x_block, symbols, *args, streams=None, **kwargs):
        streams = symbols if streams is None else streams
        return measure(scn, x_block, symbols, *args, streams=streams, **kwargs)

    return replaced(
        (ce, "_block_metrics", _block_metrics_of_streams(ce._block_metrics)),
        (study, "solve_blocks", solve_blocks_of_streams),
        (waveform, "evaluate_block", evaluate_block),
    )


# --------------------------------------------------------------------------- jobs


def _trimmed(rec: dict) -> dict:
    """A record of ``study.point`` without the sensing record and the double list of trials."""
    out = {k: v for k, v in rec.items() if k != "starts"}
    if "shaped" in out:
        out["shaped"] = {k: v for k, v in out["shaped"].items() if k != "sensing"}
    if "evm" in out:
        out["evm"] = {k: v for k, v in out["evm"].items() if k != "trials"}
    return out


def _both(evaluate) -> dict:
    """Largest error-vector magnitude over the users of the same block in both definitions."""
    return {name: float(evaluate(name == STREAMS).evm.max()) for name in (OWN, STREAMS)}


def _point(spec, gamma_db, seed, designs):
    scn, limits = exp._scenario(spec), exp._limits(spec)
    sizes = {k: spec[k] for k in ("ce_blocks", "backoff_points") if k in spec}
    return study.point(
        scn,
        gamma_db,
        limits,
        ce_symbols=spec.get("ce_symbols", exp.CE_SYMBOLS),
        shaped_symbols=spec.get("shaped_symbols", exp.SHAPED_SYMBOLS),
        seed=seed,
        designs=designs,
        **({"ce_blocks": exp.CE_BLOCKS, "backoff_points": 14} | sizes),
    )["designs"]


def linear_job(spec: dict, gamma_db: float, accounting: str, seed: int) -> dict:
    """D2 and D3 under one definition, with what their calibration block measures under both."""
    kept, make_record = {}, study._evaluated

    def keep(scn, ev, w, *args, **extra):
        kept["D2" if "design_backoff_db" in extra else "D3"] = w
        return make_record(scn, ev, w, *args, **extra)

    changed = linear_error_of_own_symbols() if accounting == OWN else contextlib.nullcontext()
    with changed, replaced((study, "_evaluated", keep)):
        records = _point(spec, gamma_db, seed, ("D2", "D3"))
    scn, limits = exp._scenario(spec), exp._limits(spec)
    out = {}
    for name in ("D2", "D3"):
        out[name] = {"record": _trimmed(records[name])}
        w = kept.get(name)
        if w is None:
            continue
        n = spec.get("shaped_symbols", exp.SHAPED_SYMBOLS)
        block = functools.partial(_calibration_block, scn, w, n, seed, emission=limits.emission)
        wf = block(True)
        out[name]["evm_measured"] = _both(block)
        out[name]["long_block"] = {
            "gs": wf.sensing_gain / scn.n**2,
            "gs_matched": wf.sensing_gain_matched / scn.n**2,
            "obo_db": _db(1.0 / np.mean(wf.p_out)),
            "aclr_db": wf.aclr_db,
            "mask_margin_db": wf.mask_margin_db,
        }
    return out


def d4_job(spec: dict, gamma_db: float, accounting: str, seed: int) -> dict:
    """D4 under one definition, with what its blocks measure under both."""
    kept, make_record = {}, study.shaped_blocks

    def keep(scn, pooled, emission=None):
        kept["pooled"] = pooled
        return make_record(scn, pooled, emission)

    changed = d4_error_of_streams() if accounting == STREAMS else contextlib.nullcontext()
    with changed, replaced((study, "shaped_blocks", keep)):
        record = _point(spec, gamma_db, seed, ("D4",))["D4"]
    out = {"record": _trimmed(record)}
    if kept:
        scn = exp._scenario(spec)
        x, sym = study._block_drive(scn, kept["pooled"])

        def block(fit_streams):
            return waveform.evaluate_block(scn, x, sym, streams=sym if fit_streams else None)

        out["evm_measured"] = _both(block)
        out["block_gs"] = [float(b.illum_total.min()) / scn.n**2 for b in kept["pooled"].blocks]
    return {"D4": out}


WORKERS = {"linear": linear_job, "d4": d4_job}


def plan() -> dict:
    """Jobs by name: controls and designs of the deciding case, then those of the other case."""
    jobs = {}
    for cases in (DECIDING, REPORTED):
        for seed in SEEDS:
            for case, targets in cases.items():
                for target in targets:
                    for what in WORKERS:
                        for accounting in (STUDY[what], STREAMS if STUDY[what] == OWN else OWN):
                            name = f"{case}_{target:.3f}_{what}_{accounting}_{seed}"
                            jobs[name] = (what, case, target, accounting, seed)
    return jobs


def computation(what: str, accounting: str) -> str:
    """Hash of what a kind of job depends on in this script; the texts below do not change it."""
    parts = [replaced, _trimmed, _both, _point, WORKERS[what]]
    if what == "linear":
        parts += [_calibration_block]
        if accounting == OWN:
            parts += [_own_error_model, _own_calibration_values, linear_error_of_own_symbols]
    elif accounting == STREAMS:
        parts += [stream_fit, evm_of_streams, _block_metrics_of_streams]
        parts += [solve_blocks_of_streams, d4_error_of_streams]
    text = "".join(inspect.getsource(f) for f in parts)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def run(work: Path, fronts: dict, budget: float | None) -> dict:
    """Results of the jobs by name; stored ones are read, new ones are made one after the other."""
    package = exp._code_hash()
    begin, done = time.perf_counter(), {}
    work.mkdir(parents=True, exist_ok=True)
    for name, (what, case, target, accounting, seed) in plan().items():
        path = work / f"{name}.json"
        key = {"package": package, "computation": computation(what, accounting)}
        if path.exists():
            old = json.loads(path.read_text())
            if old["key"] == key:
                done[name] = old["result"]
                continue
        if budget is not None and time.perf_counter() - begin > budget:
            continue
        gamma = next(
            p["gamma_db"] for p in fronts[case]["points"] if abs(p["gamma_db"] - target) < 1e-3
        )
        start = time.perf_counter()
        result = WORKERS[what](fronts[case]["spec"], gamma, accounting, seed)
        result = json.loads(json.dumps(result)) | {"seconds": time.perf_counter() - start}
        path.write_text(json.dumps({"key": key, "result": result}))
        print(f"  {name}: {result['seconds']:.0f} s", flush=True)
        done[name] = result
    return done


# --------------------------------------------------------------------------- numbers


def readings(rec: dict) -> dict:
    """Illumination, radiated power and array gain (dB) of a record in the three readings."""
    shaped = rec["shaped"]
    out = {}
    for name, gain, power in (
        ("total", _db(shaped["gs"]), -shaped["obo_db"]),
        ("in_band", _db(shaped["gs_matched"]), -shaped["obo_db"]),
        ("symbol", _db(rec["gs"]), -rec["obo_db"]),
    ):
        out[name] = {"illumination": gain, "power": power, "array_gain": gain - power}
    return out


def summary(got: dict) -> dict:
    """What is stored of one design."""
    rec = got["record"]
    out = {"feasible": bool(rec["feasible"]), "reason": rec.get("reason")}
    cal, evm = rec.get("calibration"), rec.get("evm")
    if cal:
        keys = ("sindr_aim_db", "sindr_measured_db", "in_window", "designs", "seconds")
        out |= {k: cal[k] for k in keys}
        out["admissible_trials"] = sum(t["admissible"] for t in cal["trials"])
    if evm:
        out["evm_limit"], out["evm_model"] = evm["design_limit"], evm["model_max"]
        out["evm_calibration"], out["evm_rule"] = evm["calibration_measured"], evm["rule"]
    for key in ("amplitude_factor", "taken", "converged", "at_drive_limit"):
        if key in rec:
            out[key] = rec[key]
    if out["feasible"]:
        out["readings"] = readings(rec)
        out["evm_measured"] = got["evm_measured"]
        out["shaped_block"] = {k: rec["shaped"][k] for k in ("min_sindr_db", "aclr_db")}
        out["shaped_block"]["mask_margin_db"] = rec["shaped"].get("mask_margin_db")
        if "long_block" in got:
            long = got["long_block"]
            out["array_gain_long_block"] = _db(long["gs"]) + long["obo_db"]
        if "block_gs" in got:
            out["block_illumination"] = [_db(g) for g in got["block_gs"]]
    return out


def designs_at(results: dict, case: str, target: float, seed: int) -> dict:
    """Designs of one target and seed by name and definition, e.g. ``D3/own``."""
    out = {}
    for what in WORKERS:
        for accounting in (OWN, STREAMS):
            got = results.get(f"{case}_{target:.3f}_{what}_{accounting}_{seed}")
            for name in ("D2", "D3", "D4"):
                if got and name in got:
                    out[f"{name}/{accounting}"] = summary(got[name])
    # The D4 of the study is admissible with fewer kinds of error counted as well
    free, own = out.get(f"D4/{STREAMS}"), out.get(f"D4/{OWN}")
    if free and own:
        ok = [d for d in (free, own) if d["feasible"]]
        best = max(ok, key=lambda d: d["readings"]["symbol"]["illumination"], default=free)
        out["D4/streams, best"] = best | {"taken": "study" if best is own else "own search"}
    return out


def compare(designs: dict, d3: str, d4: str) -> dict | None:
    """D4 minus D3 in illumination and its two parts, and the loss of array gain."""
    a, b = designs.get(d3), designs.get(d4)
    if not (a and b and a["feasible"] and b["feasible"]):
        return None
    out = {}
    for name in READINGS:
        x, y = a["readings"][name], b["readings"][name]
        out[name] = {k: y[k] - x[k] for k in x} | {"loss": x["array_gain"] - y["array_gain"]}
    return out


def decide(losses: dict) -> dict:
    """The rule of the module text. ``losses[definition][target]`` lists the loss (dB) of every
    seed, None without an admissible pair; a definition without any value was not computed."""
    out = {"definitions": {}, "threshold_db": THRESHOLD_DB}
    for name, targets in losses.items():
        rows, seen = {}, any(x is not None for v in targets.values() for x in v)
        for target, values in targets.items():
            have = [x for x in values if x is not None]
            median = float(np.median(have)) if len(have) >= MIN_SEEDS else None
            holds = None if median is None else median >= THRESHOLD_DB
            rows[target] = {"loss_db": values, "median_db": median, "holds": holds}
        state = [r["holds"] for r in rows.values()]
        verdict = "fails" if False in state else "undecided" if None in state else "holds"
        out["definitions"][name] = {"targets": rows, "verdict": verdict if seen else "not computed"}
    state = [d["verdict"] for d in out["definitions"].values() if d["verdict"] != "not computed"]
    if "fails" in state:
        out["verdict"] = "fails"
    else:
        out["verdict"] = "holds" if state and set(state) == {"holds"} else "undecided"
    return out


def control(fronts: dict, points: list) -> dict:
    """The designs of the study made here against the stored records, seed of the fronts."""
    rows = []
    for p in points:
        if p["seed"] != exp.SEED:
            continue
        stored = next(
            x["designs"]
            for x in fronts[p["case"]]["points"]
            if abs(x["gamma_db"] - p["target_db"]) < 1e-3
        )
        for name, accounting in (("D2", STREAMS), ("D3", STREAMS), ("D4", OWN)):
            mine = p["designs"].get(f"{name}/{accounting}")
            if not mine or not (mine["feasible"] and stored[name]["feasible"]):
                rows.append([p["case"], p["target_db"], name, None])
                continue
            old = readings(stored[name])
            off = [abs(mine["readings"][r][k] - old[r][k]) for r in READINGS for k in old[r]]
            rows.append([p["case"], p["target_db"], name, max(off)])
    seen = [r[3] for r in rows if r[3] is not None]
    worst = max(seen, default=None)
    ok = bool(rows) and len(seen) == len(rows) and worst <= CONTROL_TOL_DB
    return {"rows": rows, "largest_db": worst, "tolerance_db": CONTROL_TOL_DB, "ok": ok}


def permitted_ratio(front: dict) -> dict:
    """Permitted output power of the constant-envelope over that of the Gaussian test signal (dB)."""
    lim = front["limits"]
    return {
        "shaped": _db(lim["p_out_ce_shaped"] / lim["p_out_gauss_shaped"]),
        "symbol": -lim["ce_obo_db"] - _db(lim["p_out_gauss"]),
    }


def collect(results: dict, fronts: dict) -> dict:
    points, losses = [], {name: {} for name in DEFINITIONS}
    for cases in (DECIDING, REPORTED):
        for case, targets in cases.items():
            for target in targets:
                for seed in SEEDS:
                    d = designs_at(results, case, target, seed)
                    row = {"case": case, "target_db": target, "seed": seed, "designs": d}
                    row["decides"] = cases is DECIDING
                    row["compared"] = {
                        "as stored": compare(d, "D3/streams", "D4/own"),
                        "A": compare(d, "D3/own", "D4/own"),
                        "B": compare(d, "D3/streams", "D4/streams, best"),
                        "B, own search": compare(d, "D3/streams", "D4/streams"),
                    }
                    points.append(row)
    verdicts = {}
    for reading in READINGS:
        losses = {
            name: {
                f"{t:.3f}": [
                    None if p["compared"][name] is None else p["compared"][name][reading]["loss"]
                    for p in points
                    if p["case"] == KU and p["target_db"] == t
                ]
                for t in DECIDING[KU]
            }
            for name in (*DEFINITIONS, "as stored")
        }
        verdicts[reading] = decide({k: losses[k] for k in DEFINITIONS})
        stored = decide({"as stored": losses["as stored"]})
        verdicts[reading]["as stored"] = stored["definitions"]["as stored"]
    check = control(fronts, points)
    verdict = verdicts["total"]["verdict"]
    git = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    )
    return {
        "gate": "G2",
        "verdict": verdict if check["ok"] else "undecided",
        "deciding_reading": "total",
        "readings": verdicts,
        "control": check,
        "permitted_ratio_db": {c: permitted_ratio(f) for c, f in fronts.items()},
        "jobs": {"planned": len(plan()), "done": len(results)},
        "seconds": sum(r["seconds"] for r in results.values()),
        "code": {
            "package": exp._code_hash(),
            "computation": {f"{w}/{a}": computation(w, a) for w in WORKERS for a in (OWN, STREAMS)},
            "commit": git.stdout.strip() or None,
        },
        "seeds": list(SEEDS),
        "points": points,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, default=ROOT / "results/c3/data")
    ap.add_argument("--out", type=Path, default=ROOT / "results/c3/gate")
    ap.add_argument("--work", type=Path, required=True, help="the result of every job is kept here")
    ap.add_argument("--budget", type=float, default=None, help="start no job after these seconds")
    args = ap.parse_args(argv)
    cases = (*DECIDING, *REPORTED)
    fronts = {c: json.loads((args.data / f"front_{c}.json").read_text()) for c in cases}
    results = run(args.work, fronts, args.budget)
    data = collect(results, fronts)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "g2.json").write_text(json.dumps(data, indent=1) + "\n")
    print(f"{data['jobs']['done']} of {data['jobs']['planned']} jobs; verdict: {data['verdict']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
