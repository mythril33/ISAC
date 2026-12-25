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
  total radiated power, and the symbol-rate values.

*What was known when the rule was written.* The stored records (one seed, unequal definitions) had
been read: losses of 0.74, 1.03 and 0.58 dB in band and 0.73, 0.93 and 0.46 dB at symbol rate. The
version committed before the run called the second set the deciding reading and this reading the
stricter one. That was a mistake: in the deciding reading the same records give 0.76, 1.01 and
0.56 dB, and the symbol-rate reading is the strictest at all three targets. The rule was kept as it
was committed; the report gives the verdict in every reading.

*Changed after the run had started.* The rule is unchanged. The solver of definition B at first let the
first block of a D4 design choose the linear map for the others. After one design of the deciding case
(2.437 dB, seed of the fronts, loss 0.69 dB) later blocks were found not to reach their limits, which
left D4 weaker than necessary and so favoured the gate. The blocks are now designed together, which
gives D4 more illumination at the same limit. All jobs were run again with this solver. To separate
the effect of the joint design from that of the accounting, D4 is also designed with joint blocks
under the definition of the study (``d4 joint``; added after the results, does not decide).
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


def _joint_blocks_of_own(scn, *args, **kwargs):
    """The joint blocks of :func:`solve_blocks_of_streams` under the definition of the study."""
    pooled = solve_blocks_of_streams(scn, *args, **kwargs)
    return dataclasses.replace(pooled, evm=ce.pool(scn, pooled.blocks).evm)


def d4_joint_job(spec: dict, gamma_db: float, accounting: str, seed: int) -> dict:
    """D4 as in the study (interference is error) but with all its blocks designed together."""
    with replaced((study, "solve_blocks", _joint_blocks_of_own)):
        return {"D4 joint": d4_job(spec, gamma_db, accounting, seed)["D4"]}


WORKERS = {"linear": linear_job, "d4": d4_job}
EXTRA = {"d4 joint": d4_joint_job}  # added after the results, for the cause; does not decide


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
        if cases is DECIDING:
            for seed in SEEDS:
                for target in DECIDING[KU]:
                    name = f"{KU}_{target:.3f}_d4 joint_{OWN}_{seed}"
                    jobs[name] = ("d4 joint", KU, target, OWN, seed)
    return jobs


def computation(what: str, accounting: str) -> str:
    """Hash of what a kind of job depends on in this script; the texts below do not change it."""
    parts = [replaced, _trimmed, _both, _point, (WORKERS | EXTRA)[what]]
    if what == "linear":
        parts += [_calibration_block]
        if accounting == OWN:
            parts += [_own_error_model, _own_calibration_values, linear_error_of_own_symbols]
    elif what == "d4 joint":
        parts += [d4_job, stream_fit, evm_of_streams, solve_blocks_of_streams, _joint_blocks_of_own]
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
        result = (WORKERS | EXTRA)[what](fronts[case]["spec"], gamma, accounting, seed)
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
    got = results.get(f"{case}_{target:.3f}_d4 joint_{OWN}_{seed}")
    if got:
        out[f"D4 joint/{OWN}"] = summary(got["D4 joint"])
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


# The one design of the deciding case made with the solver of definition B that was committed before the
# run, in which the first block chose the linear map (Ku band, seed of the fronts). Kept for the record.
FIRST_SOLVER = {"target_db": 2.437, "illumination_db": -2.466, "loss_db": 0.693, "evm": 0.1506}


def middle_rate() -> dict:
    """Middle of the common range of rates of D3 and D4 in the S case, as in the report."""
    summary_ = json.loads((ROOT / "results/c3/summary.json").read_text())
    gap = summary_["gaps"][S]["D4 - D3, shaped"]
    rate = 0.5 * (gap["from_rate"] + gap["to_rate"])
    return {"rate": rate, "sindr_db": _db(2.0**rate - 1.0)}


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
                        "A, joint": compare(d, "D3/own", "D4 joint/own"),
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
    kinds = sorted({(job[0], job[3]) for job in plan().values()})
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
            "computation": {f"{w}/{a}": computation(w, a) for w, a in kinds},
            "commit": git.stdout.strip() or None,
        },
        "seeds": list(SEEDS),
        "threshold_db": THRESHOLD_DB,
        "evm_rule": exp.EVM_RULE,
        "symbols": {
            "reported_block": exp.SHAPED_SYMBOLS,
            "calibration_block": study.EVM_BLOCK * exp.SHAPED_SYMBOLS,
        },
        "middle_of_s_case": middle_rate(),
        "first_solver": FIRST_SOLVER,
        "points": points,
    }


# --------------------------------------------------------------------------- text


def _s(x, nd=2) -> str:
    return "–" if x is None else f"{x:+.{nd}f}"


def _p(x, nd=2) -> str:
    return "–" if x is None else f"{x:.{nd}f}"


def _table(head, rows) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(lines + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def _median(values):
    have = [v for v in values if v is not None]
    return float(np.median(have)) if have else None


def _parts(data: dict, case: str, target: float, name: str, reading: str = "total") -> dict:
    """Medians over the seeds of the difference D4 - D3 and its parts."""
    rows = [
        p["compared"][name]
        for p in data["points"]
        if p["case"] == case and p["target_db"] == target and p["compared"][name]
    ]
    keys = ("illumination", "power", "array_gain", "loss")
    return {k: _median([r[reading][k] for r in rows]) for k in keys}


def _targets(data: dict, case: str) -> list:
    return list(dict.fromkeys(p["target_db"] for p in data["points"] if p["case"] == case))


def _loss_rows(data: dict, reading: str) -> list:
    rows = []
    for name in (*DEFINITIONS, "as stored"):
        v = data["readings"][reading]
        v = v["as stored"] if name == "as stored" else v["definitions"][name]
        for target, r in v["targets"].items():
            shown = name if name in DEFINITIONS else "study (unequal)"
            holds = {True: "yes", False: "**no**", None: "not computed"}[r["holds"]]
            rows.append([shown, target, *map(_p, r["loss_db"]), _p(r["median_db"]), holds])
    return rows


def _loss_word(data: dict, reading: str, name: str) -> str:
    rows = data["readings"][reading]["definitions"][name]["targets"].values()
    return ", ".join(_p(r["median_db"]) for r in rows)


def _design_rows(data: dict, case: str) -> list:
    names = (("D2", STREAMS), ("D2", OWN), ("D3", STREAMS), ("D3", OWN), ("D4", OWN))
    names += (("D4", STREAMS), ("D4", "streams, best"))
    rows = []
    for target in _targets(data, case):
        for design, accounting in names:
            got = [
                p["designs"].get(f"{design}/{accounting}")
                for p in data["points"]
                if p["case"] == case and p["target_db"] == target
            ]
            ok = [d for d in got if d and d["feasible"]]

            def mid(f, ok=ok):
                return _median([f(d) for d in ok])

            study_uses = (design == "D4") == (accounting == OWN)
            label = f"{design}, {accounting}" + (" (study)" if study_uses else "")
            if accounting == "streams, best":
                label = "D4, streams, brighter of the two"
            factor = "–"
            if design == "D4" and ok:
                factor = "/".join(f"{d['amplitude_factor']:g}" for d in ok)
            rows.append(
                [
                    f"{target:.3f}",
                    label,
                    f"{len(ok)} of {len([d for d in got if d])}",
                    _p(mid(lambda d: d["sindr_measured_db"])),
                    _p(mid(lambda d: 100 * d["evm_measured"][OWN]), 1),
                    _p(mid(lambda d: 100 * d["evm_measured"][STREAMS]), 1),
                    _s(mid(lambda d: d["readings"]["total"]["illumination"])),
                    _s(mid(lambda d: d["readings"]["total"]["power"])),
                    _s(mid(lambda d: d["readings"]["total"]["array_gain"])),
                    factor,
                ]
            )
    return rows


def _split_rows(data: dict) -> list:
    rows = []
    for case in (KU, S):
        ratio = data["permitted_ratio_db"][case]["shaped"]
        for target in _targets(data, case):
            for name in ("as stored", *DEFINITIONS):
                m = _parts(data, case, target, name)
                shown = "study (unequal)" if name == "as stored" else name
                cells = [_s(m[k]) for k in ("illumination", "power", "array_gain")]
                rows.append([case, f"{target:.3f}", shown, *cells, _s(ratio)])
    return rows


def _spread(values) -> str:
    have = [v for v in values if v is not None]
    return f"{_s(min(have))} to {_s(max(have))}" if have else "–"


def _all(data, case, name, key, reading="total") -> list:
    return [
        p["compared"][name][reading][key]
        for p in data["points"]
        if p["case"] == case and p["compared"][name]
    ]


def _verdict_text(data: dict) -> str:
    total = data["readings"]["total"]
    parts = []
    for name, d in DEFINITIONS.items():
        v = total["definitions"][name]
        parts.append(
            f"definition {name} ({d['label']}): **{v['verdict']}**, median loss "
            f"{_loss_word(data, 'total', name)} dB at {', '.join(v['targets'])} dB"
        )
    opening = {
        "holds": "**The gate holds.**",
        "fails": "**The gate fails.**",
        "undecided": "**The gate is undecided.**",
    }[data["verdict"]]
    return f"{opening} Deciding reading, threshold {THRESHOLD_DB} dB; " + "; ".join(parts) + "."


def _other_readings(data: dict) -> str:
    out = []
    labels = {"in_band": "in-band illumination over total radiated power", "symbol": "symbol rate"}
    for reading, label in labels.items():
        words = [
            f"{name} {_loss_word(data, reading, name)} dB "
            f"({data['readings'][reading]['definitions'][name]['verdict']})"
            for name in DEFINITIONS
        ]
        out.append(f"- {label}: " + "; ".join(words) + ".")
    return "\n".join(out)


def _reason_text(data: dict) -> str:
    """In words: what differs between the definitions, and whether the verdict needs the reading."""
    read = {r: data["readings"][r]["verdict"] for r in READINGS}
    agree = len(set(read.values())) == 1
    first = "All three readings of the array gain give the same verdict for the gate."
    if not agree:
        first = "The readings disagree: " + ", ".join(f"{k} {v}" for k, v in read.items()) + "."
    a = data["readings"]["symbol"]["definitions"]["A"]["verdict"]
    total = data["readings"]["total"]["definitions"]["A"]["verdict"]
    if a != total:
        first += (
            f" Definition A alone depends on the reading: it {total} in the deciding one and {a} "
            "at symbol rate."
        )
    signs = _all(data, KU, "B", "array_gain")
    if all(x < 0 for x in signs):
        first += (
            f" D4 has less array gain than D3 in every pair under B too ({_spread(signs)} dB); "
            "it is the size asked for that is missing, not the sign."
        )
    return first


def _joint_text(data: dict) -> str:
    """What the joint design of the blocks does under the definition of the study."""
    rows, medians = [], []
    for target in _targets(data, KU):
        got = [
            p["compared"].get("A, joint")
            for p in data["points"]
            if p["case"] == KU and p["target_db"] == target
        ]
        loss = [None if g is None else g["total"]["loss"] for g in got]
        medians.append(_median(loss))
        both = [_parts(data, KU, target, n)["loss"] for n in DEFINITIONS]
        shown = [_p(x, 3) for x in (both[0], *loss, medians[-1], both[1])]
        rows.append([f"{target:.3f}", *shown])
    if None in medians:
        return "Not computed."
    head = ["target [dB]", "A, median", *(f"A, joint blocks, {s}" for s in data["seeds"])]
    below = sum(m < data["threshold_db"] for m in medians)
    seen = [p["compared"] for p in data["points"] if p["decides"] and p["compared"]["A, joint"]]

    def loss_of(name):
        return np.array([c[name]["total"]["loss"] for c in seen])

    gain, rest = loss_of("A") - loss_of("A, joint"), loss_of("A, joint") - loss_of("B")
    return f"""Under B the blocks of D4 are designed together, in the study one after the other. To see how much of the smaller loss under B comes from that and not from the accounting, D4 was also designed with joint blocks while interference stays an error for it, and compared with the D3 of definition A. This was added after the results and does not decide. Loss of array gain in dB:

{_table([*head, "A, joint blocks, median", "B, median"], rows)}

Seed by seed the joint design alone lowers the loss by {_spread(gain)} dB (mean {_s(gain.mean())}). The step from there to B, which changes the accounting and with it the D3 that is compared, lowers it by {_spread(rest)} dB (mean {_s(rest.mean())}). With joint blocks {below} of {len(medians)} medians of definition A are below {data["threshold_db"]} dB."""


def render(data: dict) -> str:
    threshold, rule = data["threshold_db"], 100 * data["evm_rule"]
    middle, sizes, early = data["middle_of_s_case"], data["symbols"], data["first_solver"]
    ku_ratio = data["permitted_ratio_db"][KU]
    s_ratio = data["permitted_ratio_db"][S]
    control = data["control"]
    failing = data["verdict"] == "fails"
    consequence = (
        "By DEC-51 candidate (e) is then reduced to its term of radiated power: the texts may not "
        "claim a loss of array gain of at least 0.5 dB over the middle targets."
        if failing
        else "What DEC-51 attaches to a failure of G2 does not apply."
        if data["verdict"] == "holds"
        else "Nothing may be built on the loss of array gain before the gate is decided."
    )
    long = [
        d["array_gain_long_block"] - d["readings"]["total"]["array_gain"]
        for p in data["points"]
        for key, d in p["designs"].items()
        if key.startswith("D3") and d["feasible"]
    ]
    residual = [
        abs(c[r]["illumination"] - c[r]["power"] - c[r]["array_gain"])
        for p in data["points"]
        for c in p["compared"].values()
        if c
        for r in READINGS
    ]
    own_search = [
        (p["compared"]["B, own search"], p["compared"]["B"]) for p in data["points"] if p["decides"]
    ]
    same = sum(bool(a and b) and a == b for a, b in own_search)
    d3_change = [
        p["designs"]["D3/own"]["readings"]["total"][k]
        - p["designs"]["D3/streams"]["readings"]["total"][k]
        for k in ("array_gain", "power")
        for p in data["points"]
        if p["case"] == KU
        and all(p["designs"].get(f"D3/{a}", {}).get("feasible") for a in STUDY_BOTH)
    ]
    half = len(d3_change) // 2
    d4_change = [
        p["designs"]["D4/streams, best"]["readings"]["total"]["array_gain"]
        - p["designs"]["D4/own"]["readings"]["total"]["array_gain"]
        for p in data["points"]
        if p["case"] == KU
        and p["designs"].get("D4/streams, best", {}).get("feasible")
        and p["designs"].get("D4/own", {}).get("feasible")
    ]
    mask = {
        a: [
            p["designs"][f"D4/{a}"]["shaped_block"]["mask_margin_db"]
            for p in data["points"]
            if p["decides"] and p["designs"][f"D4/{a}"]["feasible"]
        ]
        for a in STUDY_BOTH
    }
    now = next(
        p["designs"][f"D4/{STREAMS}"]["readings"]["total"]
        for p in data["points"]
        if p["case"] == KU
        and p["target_db"] == early["target_db"]
        and p["seed"] == data["seeds"][0]
    )
    worst = control["largest_db"]
    within = "exactly" if worst == 0 else "not all" if worst is None else f"within {worst:.1e} dB"
    return f"""# Gate G2: array gain of D4 against D3 with one definition of the error-vector magnitude

Question of DEC-51: with the error-vector magnitude defined in the same way for D3 (amplifier-aware linear precoder) and D4 (constant envelope), does D4 still lose at least {threshold} dB of array gain at the middle targets of the main Ku case? Written by `scripts/c3_gate_accounting.py` from `g2.json`; the rule is in the text of that script and was committed before the deciding run. {data["jobs"]["done"]} of {data["jobs"]["planned"]} planned jobs are done.

## Verdict

{_verdict_text(data)}

{consequence}

{_reason_text(data)}

## How the study defines the error

| | symbol rate (design) | after pulse shaping (measured, rule {rule:g} %) |
|---|---|---|
| D2, D3 | distortion of the amplifiers over the power of the own symbols; interference between streams left out (`evaluate.Evaluation.evm`, `designs/firstorder._model`) | what a least-squares fit on **all streams** of the precoder leaves (`waveform.evaluate_outputs` with `streams`; `study.calibration_values`, `study.shaped_linear`) |
| D4 | what one real scaling leaves of the user's **own** symbols: interference, distortion and phase error together (`designs/constant_envelope._block_metrics`) | what one complex gain on the **own** symbols leaves (`waveform.evaluate_outputs` without `streams`; `study._constant_envelope`, `study.shaped_blocks`) |

Both are relative to the power of the own symbols and without receiver noise. The SINDR counts interference, distortion and noise for every design. So the same number, {rule:g} %, was a stricter demand on D4.

Two common definitions were used. **A**: everything that is no multiple of the own symbols is error; D3 (and D2) are designed and calibrated again. **B**: only what no linear combination of the streams explains is error; D4 is designed and calibrated again. The D4 of definition B is the brighter of its own search and the D4 of the study, which is admissible under B as well.

## Loss of array gain that decides

Array gain: total illumination of the sensing direction over total radiated power, after pulse shaping, 0 dB if all elements add in phase. Loss: array gain of D3 minus that of D4, same target, same seed. Main Ku case (`{KU}`).

{_table(["definition", "target [dB]", *map(str, data["seeds"]), "median [dB]", f"at least {threshold} dB"], _loss_rows(data, "total"))}

Readings that do not decide, medians at the same three targets:

{_other_readings(data)}

## The difference and its two parts

D4 minus D3 in dB, medians over the seeds of each quantity by itself (so that a row need not add up to the last digit). The last column is the ratio of the output powers which the leakage ratio and the mask permit to the two single-element test signals, after pulse shaping (constant envelope over Gaussian; at symbol rate {_s(ku_ratio["symbol"])} dB in Ku band and {_s(s_ratio["symbol"])} dB in S band).

{_table(["case", "target [dB]", "definition", "illumination", "radiated power", "array gain", "permitted-power ratio"], _split_rows(data))}

**What is an identity.** The illumination is the radiated power times the array gain, because the array gain is defined as their quotient. That the difference splits into two terms holds for any two designs, any definition of the error and any data (largest residue here {max(residual):.0e} dB). It is no result. The same is true of the statement that a permitted-power ratio cannot be the whole difference if the array gains differ.

**What is a finding** (of this scenario, one user layout, Gaussian symbols): the size and sign of the two terms.

- Radiated power. In Ku band D4 radiates {_spread(_all(data, KU, "A", "power"))} dB more than D3 under A and {_spread(_all(data, KU, "B", "power"))} dB under B, while the permitted-power ratio is {_s(ku_ratio["shaped"])} dB. The ratio does not predict the term there: under the error rule D3 stays below the power its drive cap permits. In S band the term is {_spread(_all(data, S, "A", "power"))} dB (A) and {_spread(_all(data, S, "B", "power"))} dB (B) against a ratio of {_s(s_ratio["shaped"])} dB.
- Array gain. In Ku band D4 has {_spread(_all(data, KU, "A", "array_gain"))} dB (A) and {_spread(_all(data, KU, "B", "array_gain"))} dB (B) against D3, over the targets and seeds one by one.
- Effect of the accounting, Ku band. Counting interference for D3 changes its array gain by {_spread(d3_change[:half])} dB and its radiated power by {_spread(d3_change[half:])} dB. Not counting it for D4 changes the array gain of D4 by {_spread(d4_change)} dB.

## Accounting or joint blocks

{_joint_text(data)}

## Other case

Main S case (`{S}`) at the two targets next to the middle of the common range of rates of D3 and D4 ({middle["rate"]:.2f} bit/s/Hz, {middle["sindr_db"]:.2f} dB). It does not decide. Loss of array gain in dB, seeds in the order above:

{_table(["definition", "target [dB]", *map(str, data["seeds"]), "median [dB]"], [["study (unequal)" if n == "as stored" else n, f"{t:.3f}", *[_p(p["compared"][n]["total"]["loss"]) if p["compared"][n] else "–" for p in data["points"] if p["case"] == S and p["target_db"] == t], _p(_parts(data, S, t, n)["loss"])] for n in (*DEFINITIONS, "as stored") for t in _targets(data, S)])}

## The designs

Medians over the seeds. "own" and "streams" name the definition a design was made under; both errors are measured on the calibration block (D4: its own blocks). Illumination, power and array gain in dB, after pulse shaping, total.

Ku band:

{_table(["target [dB]", "design", "admissible", "SINDR [dB]", "error, own [%]", "error, streams [%]", "illumination", "power", "array gain", "amplitude factors"], _design_rows(data, KU))}

S band:

{_table(["target [dB]", "design", "admissible", "SINDR [dB]", "error, own [%]", "error, streams [%]", "illumination", "power", "array gain", "amplitude factors"], _design_rows(data, S))}

D2 has no knob for interference: it can only aim higher, so under A it ends far above its target. Its row under A says what that search finds, not what a linear design blind to the amplifier could reach with a limit on interference. It takes no part in the gate.

## Control

With the definitions of the study the same route gives the stored D2, D3 and D4 records of the seed {data["seeds"][0]} {within} in illumination, power and array gain, all three readings (tolerance {control["tolerance_db"]} dB): {"passed" if control["ok"] else "**not passed**"}.

## Limits

- One user layout, one amplifier model (Rapp, s = 2), Gaussian symbols; three seeds. The gate does not cover QPSK.
- Under B the users' interference is no error, but it stays in the SINDR. A receiver that knows only its own stream measures more than {rule:g} % for the D3 and the D4 of B; the table of the designs gives that error as well.
- D3 and D4 are stationary points of non-convex searches. The loss compares the designs that these searches find, each chosen for its illumination, not for its array gain.
- D4 under B designs its blocks together (one linear map for all). The D4 of the study lets its first block choose the scaling, and it is used unchanged under A. The solver of B was changed after one design had been seen. With the solver committed before the run, in which the first block chose the linear map, that design (Ku band, {early["target_db"]} dB, seed {data["seeds"][0]}) had an illumination of {_s(early["illumination_db"])} dB and a loss of {_p(early["loss_db"])} dB, but its later blocks missed their limits and it measured an error of {100 * early["evm"]:.1f} % where {rule:g} % is allowed. The present solver finds a design at the same target and seed that is admissible under the same rule and brighter ({_s(now["illumination"])} dB). The other points were not run with the first solver, so it is not known what B would have given with it. The change makes the gate harder to pass, not easier.
- The D4 used for B came from the search under B at {same} of {len(own_search)} deciding points (elsewhere the D4 of the study is brighter or a side is missing).
- The drive caps are those of the study for every design (test signals of one element). The reported blocks of D4 in Ku band read {_spread(mask[OWN])} dB against the emission mask as in the study and {_spread(mask[STREAMS])} dB under B. A negative value is a block that reads short. DEC-40 and DEC-45 treat such readings of single blocks as a property of the reading and state them; what they would cost was not estimated for the designs made here.
- The array gain of D3 is read on the reported block of {sizes["reported_block"]} symbols, as in the stored records. On its calibration block of {sizes["calibration_block"]} symbols it differs by {_spread(long)} dB.
"""


STUDY_BOTH = (OWN, STREAMS)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, default=ROOT / "results/c3/data")
    ap.add_argument("--out", type=Path, default=ROOT / "results/c3/gate")
    ap.add_argument("--work", type=Path, default=None, help="the result of every job is kept here")
    ap.add_argument("--render", action="store_true", help="only write the text from g2.json")
    ap.add_argument("--budget", type=float, default=None, help="start no job after these seconds")
    args = ap.parse_args(argv)
    if args.render:
        data = json.loads((args.out / "g2.json").read_text())
        (args.out / "G2.md").write_text(render(data))
        return 0
    if args.work is None:
        ap.error("--work is needed to compute")
    cases = (*DECIDING, *REPORTED)
    fronts = {c: json.loads((args.data / f"front_{c}.json").read_text()) for c in cases}
    results = run(args.work, fronts, args.budget)
    data = collect(results, fronts)
    args.out.mkdir(parents=True, exist_ok=True)
    data = json.loads(json.dumps(data))
    (args.out / "g2.json").write_text(json.dumps(data, indent=1) + "\n")
    (args.out / "G2.md").write_text(render(data))
    print(f"{data['jobs']['done']} of {data['jobs']['planned']} jobs; verdict: {data['verdict']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
