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

*Layouts.* Five, as DEC-51 asks for: the stored one and the four of gate G1, drawn by the same rule
(:func:`drawn_layouts`) with the same seed, 20261225, which was fixed in the script of G1 before
its run on a drawn layout. The cell, the array, the terminal, the number of users and the
sensing direction stay; no layout is replaced because of its result.

*Rule of decision* (:func:`decide`).

- Array gain of a design: total illumination of the sensing direction over the total radiated power,
  both after pulse shaping over the simulated band, from the reported block of the design; 0 dB is a
  beam to which all elements add in phase. The loss is that of D3 minus that of D4, both made for the
  same target and layout and with the symbols of the seed of the stored fronts.
- Definition A compares D3 made under ``own`` with a D4 that keeps the rule under ``own``, definition B
  compares D3 as in the study with a D4 that keeps the rule under ``streams``. Of the D4 made here that
  are admissible under a definition the brightest is taken (symbol rate, as in the study). Under A
  these are the D4 of the study, whose blocks are designed one after the other, and one whose blocks
  are designed together. Under B the search under ``streams`` is added; a D4 that is admissible under
  ``own`` is so under ``streams``.
- A definition holds if the median of the loss over the five layouts is at least 0.5 dB at each of the
  three middle targets of the main Ku case. A layout without an admissible design on either side is
  listed and left out; with fewer than three layouts left at a target that target is not computed.
- The gate holds only if it holds for every definition that could be computed. It fails if a computed
  median is below 0.5 dB. It is undecided if none is, but a target is not computed, or if the control
  misses the stored records by more than 0.05 dB.
- Gaussian symbols decide. Reported next to them and without a vote: the in-band illumination (matched
  filter) over the total radiated power; the symbol-rate values; two more seeds of the symbols on the
  stored layout; QPSK on the five layouts; the main S case.

*This rule is not the one of the earlier version, and it is not blind.* The version of this script that
was committed before the run used the stored layout only, with three seeds of the symbols in the
place of the five layouts, and did not say that this departs from DEC-51. It gave "fails" (B: 0.37,
0.43 and 0.33 dB; A: 0.68, 0.92 and 0.56 dB). When the rule above was written, all results on the stored
layout were known, and so was a check of the four drawn layouts at two of the three targets, with
medians below 0.5 dB under both definitions. What the rule does is to follow DEC-51; the threshold, the
targets, the definitions and the reading that decides are unchanged. Under A the D4 with joint
blocks is new among the designs that are compared: the earlier version let it compete under B only,
which gave the two definitions a D4 of different strength. It works against the gate.

*Changed after the earlier run had started.* The solver of definition B at first let the first block of
a D4 design choose the linear map for the others. After one design of the deciding case (2.437 dB,
stored layout, loss 0.69 dB) later blocks were found not to reach their limits, which left D4 weaker
than necessary and so favoured the gate. The blocks are now designed together, which gives D4 more
illumination at the same limit. All jobs were run again with this solver.

*QPSK.* D2 and D3 are made for Gaussian signals, as the solver knows no other, and calibrated and
measured on QPSK streams; D4 is designed for QPSK symbols. The streams are not made orthogonal, which
would change the alphabet. Seeds and rules are those of ``c3_alphabet_check.py``. The version of this
part that was committed before the run read D2 and D3 on a Gaussian reported block by mistake, and had
no second calibration where the one of the study finds no D3 (:func:`qpsk_linear_job`); the linear
jobs with QPSK were run again. With QPSK the D3 made under ``own`` can be the brighter one under
``streams`` too, so the brighter of the two is compared there. No Gaussian value is touched by this.
QPSK on the four drawn layouts was added after the gate had been decided, with the functions, seed and
rules of the stored layout; it completes what DEC-51 asks to be reported and has no vote.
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
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # before the first import of numpy
import c3_experiments as exp  # noqa: E402
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402

from satisac import pa, scenarios, study, symbols, waveform  # noqa: E402
from satisac.designs import constant_envelope as ce  # noqa: E402
from satisac.designs import firstorder  # noqa: E402
from satisac.evaluate import Evaluation  # noqa: E402

KU, S = "k8_vsat_p2_k4", "s8_nadir_p2_k4"
DECIDING = {KU: (2.437, 4.437, 5.937)}
# The middle rate of D4 - D3 in the S case is 1.26 bit/s/Hz, 1.46 dB: the two targets next to it
REPORTED = {S: (1.713, -0.287)}
SEEDS = (exp.SEED, 20261301, 20261302)  # of the symbols; the first, of the stored fronts, decides
# Layouts of the users: those of gate G1 (``c3_gate_baselines.py``)
DRAWN = 4
LAYOUT_SEED = 20261225
RADIUS_BW = 1.5  # of the disc the users are drawn in
MIN_SPACING_BW = 1.2
LAYOUTS = ("stored", *(f"random_{i + 1}" for i in range(DRAWN)))
GAUSSIAN, QPSK = "gaussian", "qpsk"
THRESHOLD_DB = 0.5
CONTROL_TOL_DB = 0.05
LEAST_LAYOUTS = 3  # layouts with a value that a decision needs at a target
OWN, STREAMS = "own", "streams"
DEFINITIONS = {
    "A": "all interference counted, for D3 too",
    "B": "error is what no linear combination explains",
}
COMPARED = {  # designs that are compared, by name; the first two decide
    "A": ("D3/own", "D4/own, best"),
    "B": ("D3/streams", "D4/streams, best"),
    "as stored": ("D3/streams", "D4/own"),
    "A, D4 of the study": ("D3/own", "D4/own"),
    "A, joint": ("D3/own", "D4 joint/own"),
    "B, own search": ("D3/streams", "D4/streams"),
    "B, brighter D3": ("D3/streams, best", "D4/streams, best"),
}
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


# --------------------------------------------------------------------------- layouts and alphabet


def least_distance(at) -> float:
    gap = np.linalg.norm(at[:, None] - at[None], axis=-1)
    return float(np.min(gap[~np.eye(len(at), dtype=bool)]))


def drawn_layouts(seed: int = LAYOUT_SEED, count: int = DRAWN, users: int = 4) -> np.ndarray:
    """User offsets from the cell centre in beamwidths, shape (count, users, 2): those of G1.

    Uniform in the disc of radius ``RADIUS_BW``, the user spacing of the scenario; a draw of four is
    drawn again as a whole if two users are closer than ``MIN_SPACING_BW``.
    """
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < count:
        radius = RADIUS_BW * np.sqrt(rng.random(users))
        angle = 2.0 * np.pi * rng.random(users)
        at = np.stack([radius * np.cos(angle), radius * np.sin(angle)], axis=1)
        if least_distance(at) >= MIN_SPACING_BW:
            out.append(at)
    return np.array(out)


def _with_users(scn, layout: str):
    """The scenario with the users of ``layout``; everything else is kept."""
    if layout == "stored":
        return scn
    payload, terminal = scn.meta["payload"], scn.meta["terminal"]
    centre = scenarios.cell_centre(payload, scn.meta["elevation_deg"])
    users = centre + scn.meta["beamwidth_u"] * drawn_layouts()[LAYOUTS.index(layout) - 1]
    gain = scenarios.user_gain(payload, terminal, users)
    return dataclasses.replace(scn, user_u=users, user_gain=gain)


def users_at(layout: str):
    """The scenarios of the cases have the users of ``layout`` while the context is open."""
    build = exp._scenario
    return replaced((exp, "_scenario", lambda spec: _with_users(build(spec), layout)))


def offsets(scn) -> dict:
    """Directions relative to the cell centre, in beamwidths."""
    centre = scenarios.cell_centre(scn.meta["payload"], scn.meta["elevation_deg"])
    users = (scn.user_u - centre) / scn.meta["beamwidth_u"]
    target = (scn.target_u[0] - centre) / scn.meta["beamwidth_u"]
    return {
        "users_bw": users.tolist(),
        "sensing_bw": target.tolist(),
        "sensing_to_nearest_user_bw": float(np.min(np.linalg.norm(users - target, axis=1))),
    }


def _qpsk_block(n_streams, n_symbols, rng):
    """In the place of ``study._normalised_block``; a transform would change the alphabet."""
    return symbols.draw(QPSK, (n_streams, n_symbols), rng)


def _qpsk_blocks_of_study(*args, **kwargs):
    return ce.solve_blocks(*args, kind=QPSK, orthogonal=False, **kwargs)


def _joint_blocks_of_qpsk(
    scn, gamma=None, n_blocks=3, n_symbols=256, rng=None, start=None, **kwargs
):
    """:func:`solve_blocks_of_streams` for QPSK symbols, those of the blocks of the study."""
    if kwargs.get("evm_max") is None:
        pooled = _qpsk_blocks_of_study(scn, gamma, n_blocks, n_symbols, rng, start, **kwargs)
    else:
        size = (kwargs["w_init"].shape[1], n_symbols)
        sym = np.concatenate([symbols.draw(QPSK, size, rng) for _ in range(n_blocks)], axis=1)
        begin = None if start is None else start.blocks[0]
        with mock.patch.object(ce, "symbol_streams", types.SimpleNamespace(draw=lambda *_: sym)):
            block = ce.solve_constant_envelope(
                scn, gamma, sym.shape[1], rng, start=begin, orthogonal=False, kind=QPSK, **kwargs
            )
        pooled = ce.pool(scn, [block])
    y = np.concatenate([b.y for b in pooled.blocks], axis=1)
    sym = np.concatenate([b.symbols for b in pooled.blocks], axis=1)
    evm = evm_of_streams(scn.hh @ y, sym, stream_fit(scn.hh, y, sym))
    return dataclasses.replace(pooled, evm=evm)


def qpsk_streams():
    """D4 is designed for QPSK symbols, and D2 and D3 are calibrated and measured on them."""
    return replaced(
        (study, "_normalised_block", _qpsk_block),
        (study, "solve_blocks", _qpsk_blocks_of_study),
        (sys.modules[__name__], "solve_blocks_of_streams", _joint_blocks_of_qpsk),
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


def qpsk_linear_job(spec: dict, gamma_db: float, accounting: str, seed: int) -> dict:
    """:func:`linear_job` within :func:`qpsk_streams`, with a reported block of QPSK streams too.

    Where the calibration of the study finds no admissible D3 of its own, which leaves the D2 in its
    place, D3 is made once more with a calibration that does not raise the limit of a design far
    below the rule, as in ``c3_alphabet_check.py`` (``limit_kept_job``).
    """
    drawn = types.SimpleNamespace(draw=lambda _, *args: symbols.draw(QPSK, *args))
    with replaced((study, "symbols", drawn)):
        out = linear_job(spec, gamma_db, accounting, seed)
        if not any(t["admissible"] for t in out["D3"]["record"]["calibration"]["trials"]):
            with replaced((study, "EVM_CLOSE", 1.0)):
                again = linear_job(spec, gamma_db, accounting, seed)["D3"]
            again["record"]["limit_kept"] = True
            out["D3"] = again
    return out


WORKERS = {"linear": linear_job, "d4": d4_job, "d4 joint": d4_joint_job}
KINDS = (  # what a comparison needs: worker and definition
    ("linear", STREAMS),
    ("linear", OWN),
    ("d4", OWN),
    ("d4", STREAMS),
    ("d4 joint", OWN),
)


@dataclasses.dataclass(frozen=True)
class Point:
    """Where designs are compared. ``part`` says what for: only ``gate`` decides."""

    case: str
    target: float
    seed: int = SEEDS[0]
    layout: str = "stored"
    alphabet: str = GAUSSIAN
    part: str = "gate"

    def job(self, what: str, accounting: str) -> str:
        name = f"{self.case}_{self.target:.3f}_{what}_{accounting}_{self.seed}"
        name += "" if self.layout == "stored" else f"_{self.layout}"
        return name + ("" if self.alphabet == GAUSSIAN else f"_{self.alphabet}")


def points() -> list:
    """All points: those of the gate, then more symbols, QPSK and the other case."""
    middle = DECIDING[KU]
    out = [Point(KU, t, layout=layout) for layout in LAYOUTS for t in middle]
    out += [Point(KU, t, seed=seed, part="symbols") for seed in SEEDS[1:] for t in middle]
    out += [Point(KU, t, layout=x, alphabet=QPSK, part="qpsk") for x in LAYOUTS for t in middle]
    out += [Point(S, t, seed=seed, part="other case") for seed in SEEDS for t in REPORTED[S]]
    return out


def plan() -> dict:
    """Jobs by name: the point, the worker and the definition. No joint D4 in the other case."""
    return {
        p.job(*kind): (p, *kind)
        for p in points()
        for kind in KINDS
        if p.part != "other case" or kind[0] != "d4 joint"
    }


def computation(
    what: str, accounting: str, layout: str = "stored", alphabet: str = GAUSSIAN
) -> str:
    """Hash of what a kind of job depends on in this script; the texts below do not change it."""
    parts = [replaced, _trimmed, _both, _point, WORKERS[what]]
    if what == "linear":
        parts += [_calibration_block]
        if accounting == OWN:
            parts += [_own_error_model, _own_calibration_values, linear_error_of_own_symbols]
    elif what == "d4 joint":
        parts += [d4_job, stream_fit, evm_of_streams, solve_blocks_of_streams, _joint_blocks_of_own]
    elif accounting == STREAMS:
        parts += [stream_fit, evm_of_streams, _block_metrics_of_streams]
        parts += [solve_blocks_of_streams, d4_error_of_streams]
    values = ""
    if layout != "stored":
        parts += [least_distance, drawn_layouts, _with_users, users_at]
        values += str((DRAWN, LAYOUT_SEED, RADIUS_BW, MIN_SPACING_BW, LAYOUTS))
    if alphabet != GAUSSIAN:
        parts += [_qpsk_block, _qpsk_blocks_of_study, _joint_blocks_of_qpsk, qpsk_streams]
        parts += [qpsk_linear_job] if what == "linear" else []
    text = "".join(inspect.getsource(f) for f in parts) + values
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def make(point: Point, what: str, accounting: str, front: dict) -> dict:
    """One job: the designs of ``what`` under one definition, and what they measure."""
    target = next(
        p["gamma_db"] for p in front["points"] if abs(p["gamma_db"] - point.target) < 1e-3
    )
    streams, worker = contextlib.nullcontext(), WORKERS[what]
    if point.alphabet == QPSK:
        streams = qpsk_streams()
        worker = qpsk_linear_job if what == "linear" else worker
    with users_at(point.layout), streams:
        return worker(front["spec"], target, accounting, point.seed)


def run(work: Path, fronts: dict, budget: float | None, share: tuple = (0, 1)) -> dict:
    """Results of the jobs by name; stored ones are read, new ones are made one after the other.

    With ``share`` = (i, n) only every n-th job is looked at, beginning with the i-th, so that n
    processes can fill the same directory.
    """
    package = exp._code_hash()
    begin, done = time.perf_counter(), {}
    work.mkdir(parents=True, exist_ok=True)
    for name, (point, what, accounting) in list(plan().items())[share[0] :: share[1]]:
        path = work / f"{name}.json"
        made_with = computation(what, accounting, point.layout, point.alphabet)
        key = {"package": package, "computation": made_with}
        if path.exists():
            old = json.loads(path.read_text())
            if old["key"] == key:
                done[name] = old["result"]
                continue
        if budget is not None and time.perf_counter() - begin > budget:
            continue
        start = time.perf_counter()
        result = json.loads(json.dumps(make(point, what, accounting, fronts[point.case])))
        result |= {"seconds": time.perf_counter() - start}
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


def designs_at(results: dict, point: Point) -> dict:
    """Designs of one point by name and definition, e.g. ``D3/own``, and the brightest."""
    out = {}
    for what, accounting in KINDS:
        for name, got in results.get(point.job(what, accounting), {}).items():
            if name != "seconds":
                out[f"{name}/{accounting}"] = summary(got)
    both = ("D4/own", "D4 joint/own")
    choices = {
        "D4/own, best": both,
        "D4/streams, best": ("D4/streams", *both),
        "D3/streams, best": ("D3/streams", "D3/own"),
    }
    for best, names in choices.items():
        made = {n: out[n] for n in names if n in out}
        ok = {n: d for n, d in made.items() if d["feasible"]}
        if point.part != "other case" and len(made) < len(names):
            continue  # not all of them are made yet
        if ok:
            name = max(ok, key=lambda n: ok[n]["readings"]["symbol"]["illumination"])
            out[best] = ok[name] | {"chosen": name}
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
    layout, None without an admissible pair; a definition without any value was not computed."""
    out = {"definitions": {}, "threshold_db": THRESHOLD_DB}
    for name, targets in losses.items():
        rows, seen = {}, any(x is not None for v in targets.values() for x in v)
        for target, values in targets.items():
            have = [x for x in values if x is not None]
            median = float(np.median(have)) if len(have) >= LEAST_LAYOUTS else None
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


def control(fronts: dict, rows_: list) -> dict:
    """The designs of the study made here against the stored records, seed of the fronts."""
    rows = []
    for p in rows_:
        if (p["seed"], p["layout"], p["alphabet"]) != (exp.SEED, "stored", GAUSSIAN):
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


# Medians of the version of this script that took three seeds of the stored layout for the five layouts,
# at the three targets, kept for the record (commit 70e16ad of this branch)
EARLIER = {"verdict": "fails", "A": [0.676, 0.923, 0.561], "B": [0.372, 0.429, 0.331]}


def middle_rate() -> dict:
    """Middle of the common range of rates of D3 and D4 in the S case, as in the report."""
    summary_ = json.loads((ROOT / "results/c3/summary.json").read_text())
    gap = summary_["gaps"][S]["D4 - D3, shaped"]
    rate = 0.5 * (gap["from_rate"] + gap["to_rate"])
    return {"rate": rate, "sindr_db": _db(2.0**rate - 1.0)}


def losses_of(rows: list, name: str, reading: str) -> dict:
    """Loss of array gain at the points of the gate: target to one value per layout."""
    out = {}
    for p in rows:
        if p["part"] == "gate":
            got = p["compared"][name]
            value = None if got is None else got[reading]["loss"]
            out.setdefault(f"{p['target_db']:.3f}", []).append(value)
    return out


def qpsk_control(rows: list) -> list:
    """D2, D3 and D4 with QPSK against ``results/c3/alphabet``, at the targets that both hold.

    Total illumination after pulse shaping (dB) of the designs under the definitions of the study.
    """
    check = json.loads((ROOT / "results/c3/alphabet/alphabet.json").read_text())
    out = []
    for p in rows:
        for q in check["points"]:
            here = q["case"] == p["case"] and abs(q["target_db"] - p["target_db"]) < 1e-3
            if p["alphabet"] != QPSK or p["layout"] != "stored" or not here:
                continue
            theirs = {
                name: got["qpsk, calibrated again"]["seeds"][0]["unchanged"]
                for name, got in q["linear"].items()
            }
            theirs["D4"] = next(
                d["numbers"] for d in q["d4"] if (d["symbols"], d["seed"]) == (QPSK, p["seed"])
            )
            for name, key in (("D2", "D2/streams"), ("D3", "D3/streams"), ("D4", "D4/own")):
                mine = p["designs"][key]["readings"]["total"]["illumination"]
                out.append([p["target_db"], name, mine, theirs[name]["gs_shaped_db"]])
    return out


def collect(results: dict, fronts: dict) -> dict:
    rows = []
    for point in points():
        d = designs_at(results, point)
        row = {"case": point.case, "target_db": point.target, "seed": point.seed}
        row |= {"layout": point.layout, "alphabet": point.alphabet, "part": point.part}
        row |= {"designs": d, "compared": {n: compare(d, *pair) for n, pair in COMPARED.items()}}
        rows.append(row)
    verdicts = {}
    for reading in READINGS:
        verdicts[reading] = decide({n: losses_of(rows, n, reading) for n in DEFINITIONS})
        others = [n for n in COMPARED if n not in DEFINITIONS]
        shown = decide({n: losses_of(rows, n, reading) for n in others})
        verdicts[reading]["not deciding"] = shown["definitions"]
    check = control(fronts, rows)
    verdict = verdicts["total"]["verdict"]
    kinds = {(w, a, p.layout != "stored", p.alphabet): p for p, w, a in plan().values()}
    git = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False
    )
    placed = {}
    for layout in LAYOUTS:
        with users_at(layout):
            placed[layout] = offsets(exp._scenario(fronts[KU]["spec"]))
    return {
        "gate": "G2",
        "verdict": verdict if check["ok"] else "undecided",
        "deciding_reading": "total",
        "readings": verdicts,
        "control": check,
        "qpsk_control": qpsk_control(rows) if len(results) == len(plan()) else [],
        "permitted_ratio_db": {c: permitted_ratio(f) for c, f in fronts.items()},
        "jobs": {"planned": len(plan()), "done": len(results)},
        "seconds": sum(r["seconds"] for r in results.values()),
        "code": {
            "package": exp._code_hash(),
            "computation": {
                "/".join((w, a, p.layout, p.alphabet)): computation(w, a, p.layout, p.alphabet)
                for (w, a, _, _), p in sorted(kinds.items())
            },
            "commit": git.stdout.strip() or None,
        },
        "layouts": placed,
        "layout_seed": LAYOUT_SEED,
        "seeds": list(SEEDS),
        "threshold_db": THRESHOLD_DB,
        "evm_rule": exp.EVM_RULE,
        "symbols": {
            "reported_block": exp.SHAPED_SYMBOLS,
            "calibration_block": study.EVM_BLOCK * exp.SHAPED_SYMBOLS,
        },
        "middle_of_s_case": middle_rate(),
        "first_solver": FIRST_SOLVER,
        "earlier_version": EARLIER,
        "points": rows,
    }


# --------------------------------------------------------------------------- text

NAMES = {
    "as stored": "study (unequal)",
    "A, D4 of the study": "A, D4 of the study only",
    "A, joint": "A, joint blocks only",
    "B, own search": "B, search under B only",
}


def _s(x, nd=2) -> str:
    return "–" if x is None else f"{x:+.{nd}f}"


def _p(x, nd=2) -> str:
    return "–" if x is None else f"{round(x, nd) + 0.0:.{nd}f}"  # no "-0.00"


def _table(head, rows) -> str:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(lines + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def _median(values):
    have = [v for v in values if v is not None]
    return float(np.median(have)) if have else None


def _spread(values, nd=2) -> str:
    have = [v for v in values if v is not None]
    return f"{_s(min(have), nd)} to {_s(max(have), nd)}" if have else "–"


def _rows(data: dict, *parts, target=None) -> list:
    """The points of these parts, at one target or at all."""
    return [p for p in data["points"] if p["part"] in parts and target in (None, p["target_db"])]


def _targets(rows: list) -> list:
    return list(dict.fromkeys(p["target_db"] for p in rows))


def _values(rows: list, name: str, key: str, reading: str = "total") -> list:
    """D4 - D3 (or the loss) at every point of ``rows``, None without a pair."""
    got = [p["compared"][name] for p in rows]
    return [None if c is None else c[reading][key] for c in got]


def _symbols(data: dict, target=None) -> list:
    """The stored layout with every seed, in the order of the seeds."""
    return [
        p
        for seed in data["seeds"]
        for p in _rows(data, "gate", "symbols", target=target)
        if p["layout"] == "stored" and p["seed"] == seed
    ]


def _verdict_text(data: dict) -> str:
    total = data["readings"]["total"]
    parts = []
    for name, label in DEFINITIONS.items():
        v = total["definitions"][name]
        medians = ", ".join(_p(r["median_db"]) for r in v["targets"].values())
        parts.append(
            f"definition {name} ({label}): **{v['verdict']}**, {medians} dB at "
            f"{', '.join(v['targets'])} dB"
        )
    opening = {
        "holds": "**The gate holds.**",
        "fails": "**The gate fails.**",
        "undecided": "**The gate is undecided.**",
    }[data["verdict"]]
    return (
        f"{opening} Median over the {len(data['layouts'])} user layouts of the loss of array gain, "
        f"threshold {data['threshold_db']} dB; " + "; ".join(parts) + "."
    )


def _consequence(data: dict) -> str:
    if data["verdict"] == "holds":
        return "What DEC-51 attaches to a failure of G2 does not apply."
    if data["verdict"] == "undecided":
        return "Nothing may be built on the loss of array gain before the gate is decided."
    power = [v for name in DEFINITIONS for v in _all(data, name, "power")]
    return (
        "By DEC-51 candidate (e) is then reduced to its term of radiated power. No text on it may "
        "claim that D4 loses array gain against D3. The term that is left is not fixed either: "
        f"{_spread(power)} dB over targets, layouts and definitions with Gaussian symbols, "
        f"{_spread(_qpsk_values(data, 'power'))} dB with QPSK."
    )


def _sign_text(data: dict) -> str:
    """Whether the sign of the difference is the same on every layout, both definitions."""
    words = []
    for name in DEFINITIONS:
        gate_rows = [p for p in _rows(data, "gate") if p["compared"][name]]
        more = [p for p in gate_rows if p["compared"][name]["total"]["loss"] < 0.0]
        text = (
            f"under {name} D4 has more array gain than D3 at {len(more)} of {len(gate_rows)} points"
        )
        if more:
            most = max(p["compared"][name]["total"]["array_gain"] for p in more)
            where = [x for x in data["layouts"] if any(p["layout"] == x for p in more)]
            text += f" (layouts {', '.join(map(_layout, where))}), by up to {_p(most)} dB"
        words.append(text)
    stored = {n: _spread(_values(_symbols(data), n, "loss")).replace("+", "") for n in DEFINITIONS}
    changes = any(x is not None and x < 0 for n in DEFINITIONS for x in _all(data, n, "loss"))
    out = "Sign of the difference, over targets and layouts: " + "; ".join(words) + "."
    if changes:
        out += (
            f" The sign changes with the layout. The loss on the stored layout ({stored['A']} dB under "
            f"A and {stored['B']} dB under B, over targets and seeds of the symbols) belongs to that "
            "layout and is no property of transmission with a constant envelope."
        )
    return out


def _all(data: dict, name: str, key: str) -> list:
    return _values(_rows(data, "gate"), name, key)


def _layout(name: str) -> str:
    return name.replace("random_", "drawn ")


def _earlier_text(data: dict) -> str:
    old = data["earlier_version"]
    a, b = (", ".join(_p(x) for x in old[n]) for n in DEFINITIONS)
    return (
        "**This is a corrected version.** The version before it departed from DEC-51 without saying "
        "so: it took the stored layout alone, with three seeds of the symbols in the place of the five "
        f'layouts. Its verdict was "{old["verdict"]}" too (medians over the seeds: A {a} dB, B {b} dB), but '
        "it concluded that D4 loses array gain in every pair and that only the size asked for is "
        "missing. That conclusion is withdrawn. The rule used now was committed before the run on the "
        "drawn layouts, but not blind: the results on the stored layout were known, and a check of the "
        "drawn layouts at two of the three targets had already given medians below the threshold under "
        "both definitions. Under A the D4 with joint blocks now competes as well, as it did under B; "
        "this works against the gate. Threshold, targets, definitions and deciding reading are those "
        "of before."
    )


def _loss_table(data: dict, reading: str = "total") -> str:
    v = data["readings"][reading]
    shown = v["definitions"] | {
        n: v["not deciding"][n] for n in ("A, D4 of the study", "as stored")
    }
    rows = []
    for name, d in shown.items():
        for target, r in d["targets"].items():
            holds = {True: "yes", False: "**no**", None: "not computed"}[r["holds"]]
            if name not in DEFINITIONS:
                holds = f"({holds.strip('*')})"
            values = [*map(_p, r["loss_db"]), _p(r["median_db"]), holds]
            rows.append([NAMES.get(name, name), target, *values])
    head = ["definition", "target [dB]", *map(_layout, data["layouts"]), "median [dB]"]
    return _table([*head, f"at least {data['threshold_db']} dB"], rows)


def _other_readings(data: dict) -> str:
    out = []
    labels = {"in_band": "in-band illumination over total radiated power", "symbol": "symbol rate"}
    for reading, label in labels.items():
        words = []
        for name, d in data["readings"][reading]["definitions"].items():
            medians = ", ".join(_p(r["median_db"]) for r in d["targets"].values())
            words.append(f"{name} {medians} dB ({d['verdict']})")
        out.append(f"- {label}: " + "; ".join(words) + ".")
    return "\n".join(out)


def _layout_table(data: dict) -> str:
    """Where the users are, and the array gain of the two designs of definition B there."""
    rows = []
    for name, at in data["layouts"].items():
        here = [p for p in _rows(data, "gate") if p["layout"] == name]
        gains = []
        for design in COMPARED["B"]:
            got = [p["designs"].get(design) for p in here]
            gains += [
                _s(d["readings"]["total"]["array_gain"]) if d and d["feasible"] else "–"
                for d in got
            ]
        users = ", ".join(f"({x:.2f}, {y:.2f})" for x, y in at["users_bw"])
        rows.append([_layout(name), users, _p(at["sensing_to_nearest_user_bw"]), *gains])
    targets = [f"{t:.3f}" for t in _targets(_rows(data, "gate"))]
    head = ["layout", "users [beamwidths]", "sensing direction to nearest user"]
    return _table([*head, *(f"{d} at {t}" for d in ("D3", "D4") for t in targets)], rows)


def _power_table(data: dict) -> str:
    rows = []
    for name in DEFINITIONS:
        for target in _targets(_rows(data, "gate")):
            values = _values(_rows(data, "gate", target=target), name, "power")
            rows.append([name, f"{target:.3f}", *map(_s, values), _s(_median(values))])
    head = ["definition", "target [dB]", *map(_layout, data["layouts"]), "median [dB]"]
    return _table(head, rows)


def _split_table(data: dict) -> str:
    rows = []
    for part in ("gate", "other case"):
        for target in _targets(_rows(data, part)):
            here = _rows(data, part, target=target)
            ratio = data["permitted_ratio_db"][here[0]["case"]]["shaped"]
            for name in ("as stored", *DEFINITIONS):
                keys = ("illumination", "power", "array_gain")
                cells = [_s(_median(_values(here, name, k))) for k in keys]
                label = NAMES.get(name, name)
                rows.append([here[0]["case"], f"{target:.3f}", label, *cells, _s(ratio)])
    head = ["case", "target [dB]", "definition", "illumination", "radiated power", "array gain"]
    return _table([*head, "permitted-power ratio"], rows)


def _seed_table(data: dict) -> str:
    rows = []
    for name in (*DEFINITIONS, "as stored"):
        for target in _targets(_rows(data, "gate")):
            here = _symbols(data, target)
            loss, power = (_values(here, name, key) for key in ("loss", "power"))
            cells = [*map(_p, loss), _p(_median(loss)), *map(_s, power)]
            rows.append([NAMES.get(name, name), f"{target:.3f}", *cells])
    seeds = data["seeds"]
    head = ["definition", "target [dB]", *(f"loss, {s}" for s in seeds), "loss, median"]
    return _table([*head, *(f"power, {s}" for s in seeds)], rows)


def _cause_text(data: dict) -> str:
    """What the search of D4 does and what the accounting does, over the layouts."""
    rows = []
    for target in _targets(_rows(data, "gate")):
        here = _rows(data, "gate", target=target)
        names = ("A, D4 of the study", "A, joint", "A", "B")
        rows.append([f"{target:.3f}", *(_p(_median(_values(here, n, "loss"))) for n in names)])

    def change(before, after):
        pairs = zip(_all(data, before, "loss"), _all(data, after, "loss"), strict=True)
        return np.array([a - b for b, a in pairs if a is not None and b is not None])

    joint, rest = change("A, D4 of the study", "A, joint"), change("A", "B")
    if not (joint.size and rest.size):
        return "Not computed."
    # the point at which the joint design changes most, and the amplitudes of the two D4 there
    rows_there = [p for p in _rows(data, "gate") if p["compared"]["A, joint"]]
    most = max(rows_there, key=lambda p: abs(joint[rows_there.index(p)]))
    factors = [most["designs"][k]["amplitude_factor"] for k in ("D4 joint/own", "D4/own")]
    every = [
        r["median_db"]
        for reading in data["readings"].values()
        for d in (reading["definitions"] | reading["not deciding"]).values()
        for r in d["targets"].values()
        if r["median_db"] is not None
    ]
    here = _symbols(data)
    kept = [f"{_median(_values(_symbols(data, t), 'A', 'loss')):.3f}" for t in _targets(here)]
    head = ["target [dB]", *(f"{NAMES.get(n, n)}, median" for n in names)]
    return f"""The search under B designs the blocks of D4 together, the study one after the other. The D4 with joint blocks and interference counted as error separates the two effects. Loss of array gain in dB over the layouts:

{_table(head, rows)}

Point by point the joint design alone changes the loss by {_spread(joint)} dB (mean {_s(joint.mean())}), the step from A to B by {_spread(rest)} dB (mean {_s(rest.mean())}). The largest change by the joint design is at one point ({_layout(most["layout"])}, {most["target_db"]:.3f} dB), where the two D4 are admissible at different amplitudes ({factors[0]:g} and {factors[1]:g} of the drive cap): the array gain of a D4 depends on which of them its search ends with. The verdict does not. Over all comparisons and all three readings of the array gain the largest median is {_p(max(every))} dB.

On the stored layout, the only one of the version before, the medians of A over the three seeds are {", ".join(kept)} dB once the brighter of the two D4 is taken; with the D4 of the study alone they were {", ".join(f"{x:.3f}" for x in data["earlier_version"]["A"])} dB."""


QPSK_PAIRS = {"A": "A", "B": "B, brighter D3"}


def _qpsk_values(data: dict, key: str) -> list:
    got = [_values(_rows(data, "qpsk"), name, key) for name in QPSK_PAIRS.values()]
    return [v for values in got for v in values if v is not None]


def _qpsk_text(data: dict) -> str:
    rows, made = [], _rows(data, "qpsk")
    loss, power, light = (_qpsk_values(data, k) for k in ("loss", "power", "illumination"))
    if not loss:
        return "Not computed."
    layouts = [x for x in data["layouts"] if any(p["layout"] == x for p in made)]
    labels = {
        "loss": "loss of array gain",
        "power": "radiated power",
        "illumination": "illumination",
    }
    for key, label in labels.items():
        for name, pair in QPSK_PAIRS.items():
            for target in _targets(made):
                here = [p for p in made if p["target_db"] == target]
                got = {p["layout"]: v for p in here for v in _values([p], pair, key)}
                show = _p if key == "loss" else _s
                mid = _median(list(got.values()))
                cells = ["–" if got.get(x) is None else show(got[x]) for x in layouts]
                rows.append(
                    [label, name, f"{target:.3f}", *cells, "–" if mid is None else show(mid)]
                )
    head = ["quantity", "definition", "target [dB]", *map(_layout, layouts), "median [dB]"]

    other = [p for p in made if p["designs"].get("D3/streams, best", {}).get("chosen") == "D3/own"]
    over = {
        key: [
            p["designs"][key]["sindr_measured_db"] - p["target_db"]
            for p in made
            if p["designs"][key]["feasible"]
            and p["designs"][key]["sindr_measured_db"] > p["target_db"] + 0.15
        ]
        for key in ("D3/own", "D3/streams")
    }
    high = [
        f"{k} at {len(v)} of {len(made)} points, by up to {_p(max(v))} dB"
        for k, v in over.items()
        if v
    ]
    control = [abs(a - b) for *_, a, b in data["qpsk_control"]]
    text = f"""Loss of array gain is that of D4 against D3 (a negative value means that D4 has more), the other two are D4 minus D3.

{_table(head, rows)}

With QPSK D4 has more array gain than D3 at {sum(v < 0 for v in loss)} of {len(loss)} pairs of point and definition (loss {_spread(loss)} dB). The difference in radiated power is {_spread(power)} dB, that in illumination {_spread(light)} dB; D4 illuminates more at {sum(v > 0 for v in light)} of {len(light)}. With Gaussian symbols the power term is {_spread([v for n in DEFINITIONS for v in _all(data, n, "power")])} dB on the same layouts. It is therefore tied to the alphabet as well as to the layout."""
    if other:
        text += (
            f" Under B the D3 made under A is the brighter one at {len(other)} of {len(made)} points "
            "and is the one compared; it keeps the rule of B as well. At the Gaussian points of the "
            f"gate this happens at {_other_d3(data)}."
        )
    if high:
        text += (
            " Above the target by more than 0.15 dB: "
            + "; ".join(high)
            + ". Such a D3 does not use the "
            "whole room that its target leaves, and a better one may exist."
        )
    if control:
        text += (
            " Control: under the definitions of the study D2, D3 and D4 agree with `results/c3/alphabet` "
            f"{'exactly' if max(control) == 0 else f'within {max(control):.1e} dB'} in illumination, at "
            f"the targets that both hold ({len(control)} values)."
        )
    return text


def _other_d3(data: dict) -> str:
    chosen = [p["designs"]["D3/streams, best"]["chosen"] for p in _rows(data, "gate")]
    return f"{chosen.count('D3/own')} of {len(chosen)}"


def _design_table(data: dict, part: str) -> str:
    names = {
        "D2/streams": "D2, streams (study)",
        "D2/own": "D2, own",
        "D3/streams": "D3, streams (study)",
        "D3/own": "D3, own",
        "D4/own": "D4, own (study)",
        "D4 joint/own": "D4, own, joint blocks",
        "D4/streams": "D4, streams",
        "D4/own, best": "D4 taken for A",
        "D4/streams, best": "D4 taken for B",
    }
    rows = []
    for target in _targets(_rows(data, part)):
        for key, label in names.items():
            got = [p["designs"].get(key) for p in _rows(data, part, target=target)]
            got = [d for d in got if d]
            ok = [d for d in got if d["feasible"]]
            if not got:
                continue

            def mid(f, ok=ok):
                return _median([f(d) for d in ok])

            factor = "/".join(f"{d['amplitude_factor']:g}" for d in ok if "amplitude_factor" in d)
            total = [mid(lambda d, k=k: d["readings"]["total"][k]) for k in PARTS]
            rows.append(
                [
                    f"{target:.3f}",
                    label,
                    f"{len(ok)} of {len(got)}",
                    _p(mid(lambda d: d["sindr_measured_db"])),
                    _p(mid(lambda d: 100 * d["evm_measured"][OWN]), 1),
                    _p(mid(lambda d: 100 * d["evm_measured"][STREAMS]), 1),
                    *map(_s, total),
                    factor or "–",
                ]
            )
    head = ["target [dB]", "design", "admissible", "SINDR [dB]", "error, own [%]"]
    head += ["error, streams [%]", "illumination", "power", "array gain", "amplitude factors"]
    return _table(head, rows)


PARTS = ("illumination", "power", "array_gain")


def _change(data: dict, after: str, before: str, key: str) -> list:
    """Change of a value of a design from one definition to the other, at the points of the gate."""
    pairs = [(p["designs"].get(after), p["designs"].get(before)) for p in _rows(data, "gate")]
    return [
        a["readings"]["total"][key] - b["readings"]["total"][key]
        for a, b in pairs
        if a and b and a["feasible"] and b["feasible"]
    ]


def render(data: dict) -> str:
    rule = 100 * data["evm_rule"]
    middle, sizes, early = data["middle_of_s_case"], data["symbols"], data["first_solver"]
    ku_ratio, s_ratio = (data["permitted_ratio_db"][c] for c in (KU, S))
    control, layouts = data["control"], len(data["layouts"])
    made = [(key, d) for p in data["points"] for key, d in p["designs"].items() if d["feasible"]]
    long = [
        d["array_gain_long_block"] - d["readings"]["total"]["array_gain"]
        for key, d in made
        if key.startswith("D3")
    ]
    residual = [
        abs(c[r]["illumination"] - c[r]["power"] - c[r]["array_gain"])
        for p in data["points"]
        for c in p["compared"].values()
        if c
        for r in READINGS
    ]
    taken = {
        a: [
            p["designs"][f"D4/{a}, best"]["chosen"]
            for p in _rows(data, "gate")
            if f"D4/{a}, best" in p["designs"]
        ]
        for a in (OWN, STREAMS)
    }
    mask = {
        a: [
            p["designs"][f"D4/{a}, best"]["shaped_block"]["mask_margin_db"]
            for p in _rows(data, "gate")
            if f"D4/{a}, best" in p["designs"]
        ]
        for a in (OWN, STREAMS)
    }
    now = next(
        p["designs"][f"D4/{STREAMS}"]["readings"]["total"]["illumination"]
        for p in _rows(data, "gate", target=early["target_db"])
        if p["layout"] == "stored"
    )
    other = _rows(data, "other case")
    other_rows = []
    for name in (*DEFINITIONS, "as stored"):
        for t in _targets(other):
            loss = _values(_rows(data, "other case", target=t), name, "loss")
            other_rows.append(
                [NAMES.get(name, name), f"{t:.3f}", *map(_p, loss), _p(_median(loss))]
            )
    worst = control["largest_db"]
    within = "exactly" if worst == 0 else "not all" if worst is None else f"within {worst:.1e} dB"
    stored_power = {n: _spread(_values(_symbols(data), n, "power")) for n in DEFINITIONS}
    other_power = {n: _spread(_values(other, n, "power")) for n in DEFINITIONS}
    return f"""# Gate G2: array gain of D4 against D3 with one definition of the error-vector magnitude

Question of DEC-51: with the error-vector magnitude defined in the same way for D3 (amplifier-aware linear precoder) and D4 (constant envelope), does D4 still lose at least {data["threshold_db"]} dB of array gain at the middle targets of the main Ku case, in the median over five user layouts? Written by `scripts/c3_gate_accounting.py` from `g2.json`; the rule is in the text of that script. {data["jobs"]["done"]} of {data["jobs"]["planned"]} planned jobs are done.

## Verdict

{_verdict_text(data)}

{_consequence(data)}

{_sign_text(data)}

{_earlier_text(data)}

## How the study defines the error

| | symbol rate (design) | after pulse shaping (measured, rule {rule:g} %) |
|---|---|---|
| D2, D3 | distortion of the amplifiers over the power of the own symbols; interference between streams left out (`evaluate.Evaluation.evm`, `designs/firstorder._model`) | what a least-squares fit on **all streams** of the precoder leaves (`waveform.evaluate_outputs` with `streams`; `study.calibration_values`, `study.shaped_linear`) |
| D4 | what one real scaling leaves of the user's **own** symbols: interference, distortion and phase error together (`designs/constant_envelope._block_metrics`) | what one complex gain on the **own** symbols leaves (`waveform.evaluate_outputs` without `streams`; `study._constant_envelope`, `study.shaped_blocks`) |

Both are relative to the power of the own symbols and without receiver noise. The SINDR counts interference, distortion and noise for every design. So the same number, {rule:g} %, was a stricter demand on D4.

Two common definitions were used. **A**: everything that is no multiple of the own symbols is error; D3 (and D2) are designed and calibrated again. **B**: only what no linear combination of the streams explains is error; D4 is designed and calibrated again. Under both the brightest of the admissible D4 made here is compared: under A the D4 of the study and one with jointly designed blocks, under B these two and the search under B.

## Loss of array gain that decides

Array gain: total illumination of the sensing direction over total radiated power, after pulse shaping, 0 dB if all elements add in phase. Loss: array gain of D3 minus that of D4, same target, same layout, symbols of seed {data["seeds"][0]}. A negative value means that D4 has more array gain. Main Ku case (`{KU}`), Gaussian symbols. Entries in parentheses do not decide.

{_loss_table(data)}

Readings that do not decide, medians over the layouts at the same three targets:

{_other_readings(data)}

## The layouts

The drawn layouts are those of gate G1: same rule, seed {data["layout_seed"]}. The sensing direction is at ({", ".join(_p(x) for x in data["layouts"]["stored"]["sensing_bw"])}) beamwidths from the cell centre in all of them. Array gain in dB of the two designs of definition B:

{_layout_table(data)}

## Radiated power, the term that is left of candidate (e)

D4 minus D3 in radiated power after pulse shaping, dB, by layout. The emission rules permit the constant-envelope test signal of one element {_s(ku_ratio["shaped"])} dB more power than the Gaussian one.

{_power_table(data)}

Over targets and layouts the term is {_spread(_all(data, "A", "power"))} dB under A and {_spread(_all(data, "B", "power"))} dB under B; on the stored layout alone, over targets and seeds of the symbols, {stored_power["A"]} dB and {stored_power["B"]} dB. A range from the stored layout alone overstates it. It lies above the permitted-power ratio by {_spread([None if x is None else x - ku_ratio["shaped"] for x in _all(data, "B", "power")])} dB under B, so that the ratio is close to it on some layouts and far from it on others: under the error rule D3 stays below the power its drive cap permits, by an amount that depends on the layout. With QPSK it is {_spread(_qpsk_values(data, "power"))} dB, see below. In S band (stored layout, Gaussian) the term is {other_power["A"]} dB (A) and {other_power["B"]} dB (B) against a ratio of {_s(s_ratio["shaped"])} dB.

## The difference and its two parts

D4 minus D3 in dB. Ku band: medians over the layouts; S band: over three seeds of the symbols on the stored layout; each quantity by itself, so that a row need not add up. The last column is the ratio of the output powers which the leakage ratio and the mask permit to the two single-element test signals, after pulse shaping (at symbol rate {_s(ku_ratio["symbol"])} dB in Ku band and {_s(s_ratio["symbol"])} dB in S band).

{_split_table(data)}

**What is an identity.** The illumination is the radiated power times the array gain, because the array gain is defined as their quotient. That the difference splits into two terms holds for any two designs, any definition of the error and any data (largest residue here {max(residual):.0e} dB). It is no result. The same is true of the statement that a permitted-power ratio cannot be the whole difference if the array gains differ.

**What is a finding**, of this scenario, these layouts and Gaussian symbols: D4 radiates more than D3 at every point ({_spread([*_all(data, "A", "power"), *_all(data, "B", "power")])} dB) and illuminates more at every point ({_spread([*_all(data, "A", "illumination"), *_all(data, "B", "illumination")])} dB). The difference in array gain ({_spread(_all(data, "A", "array_gain"))} dB under A, {_spread(_all(data, "B", "array_gain"))} dB under B) has no fixed sign.

Effect of the accounting in Ku band, by point: counting interference for D3 changes its array gain by {_spread(_change(data, "D3/own", "D3/streams", "array_gain"))} dB and its radiated power by {_spread(_change(data, "D3/own", "D3/streams", "power"))} dB. Not counting it for D4 changes the array gain of D4 by {_spread(_change(data, "D4/streams, best", "D4/own, best", "array_gain"))} dB.

## Other symbols on the stored layout

Three seeds of the Gaussian symbols on the stored layout, loss of array gain and difference in radiated power in dB. This is what the version before decided on. The values scatter less with the symbols than with the layout.

{_seed_table(data)}

## Accounting or search

{_cause_text(data)}

## QPSK

Seed {data["seeds"][0]}, the same layouts and targets. D3 is made for Gaussian signals and calibrated and measured on QPSK streams, D4 is designed for QPSK symbols. DEC-51 asks for this next to the Gaussian result; it does not decide. The four drawn layouts were computed after the verdict.

{_qpsk_text(data)}

## Other case

Main S case (`{S}`) at the two targets next to the middle of the common range of rates of D3 and D4 ({middle["rate"]:.2f} bit/s/Hz, {middle["sindr_db"]:.2f} dB), stored layout, without the D4 with joint blocks under A. It does not decide, and after the result in Ku band it must not be read as a property that other layouts share. Loss of array gain in dB:

{_table(["definition", "target [dB]", *map(str, data["seeds"]), "median [dB]"], other_rows)}

## The designs

"own" and "streams" name the definition a design was made under; both errors are measured on the calibration block (D4: its own blocks). Illumination, power and array gain in dB, after pulse shaping, total.

Ku band, medians over the layouts:

{_design_table(data, "gate")}

S band, medians over the seeds, stored layout:

{_design_table(data, "other case")}

D2 has no knob for interference: it can only aim higher, so under A it ends far above its target. Its row under A says what that search finds, not what a linear design blind to the amplifier could reach with a limit on interference. It takes no part in the gate.

## Control

With the definitions of the study the same route gives the stored D2, D3 and D4 records of the stored layout and the seed {data["seeds"][0]} {within} in illumination, power and array gain, all three readings (tolerance {control["tolerance_db"]} dB): {"passed" if control["ok"] else "**not passed**"}.

## Limits

- {layouts} user layouts, one of them the stored one; one position of the sensing direction, one amplifier model (Rapp, s = 2), one seed of the symbols per layout. Five layouts show that the sign is not fixed. They do not give a distribution of the difference.
- With QPSK the D3 is not designed again for the alphabet, only calibrated on it. Several of these D3 exceed their target (see above), so the QPSK values of D4 minus D3 may be too favourable to D4.
- Under B the users' interference is no error, but it stays in the SINDR. A receiver that knows only its own stream measures more than {rule:g} % for the D3 and the D4 of B; the table of the designs gives that error as well.
- D3 and D4 are stationary points of non-convex searches. The loss compares the designs that these searches find, each chosen for its illumination, not for its array gain.
- The D4 of the study lets its first block choose the scaling; the search under B designs its blocks together (one linear map for all). The solver of B was changed after one design had been seen. With the solver committed at the beginning, in which the first block chose the linear map, that design (stored layout, {early["target_db"]} dB, seed {data["seeds"][0]}) had an illumination of {_s(early["illumination_db"])} dB and a loss of {_p(early["loss_db"])} dB, but its later blocks missed their limits and it measured an error of {100 * early["evm"]:.1f} % where {rule:g} % is allowed. The present solver finds a design at the same point that is admissible under the same rule and brighter ({_s(now)} dB). The other points were not run with that solver. The change makes the gate harder to pass, not easier.
- The D4 taken for A is the one with joint blocks at {taken[OWN].count("D4 joint/own")} of {len(taken[OWN])} points of the gate, else that of the study; the D4 taken for B comes from the search under B at {taken[STREAMS].count("D4/streams")} of {len(taken[STREAMS])}.
- The drive caps are those of the study for every design (test signals of one element). The reported blocks of the D4 taken read {_spread(mask[OWN])} dB against the emission mask under A and {_spread(mask[STREAMS])} dB under B. A negative value is a block that reads short. DEC-40 and DEC-45 treat such readings of single blocks as a property of the reading and state them; what they would cost was not estimated for the designs made here.
- The array gain of D3 is read on the reported block of {sizes["reported_block"]} symbols, as in the stored records. On its calibration block of {sizes["calibration_block"]} symbols it differs by {_spread(long)} dB.
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", type=Path, default=ROOT / "results/c3/data")
    ap.add_argument("--out", type=Path, default=ROOT / "results/c3/gate")
    ap.add_argument("--work", type=Path, default=None, help="the result of every job is kept here")
    ap.add_argument("--render", action="store_true", help="only write the text from g2.json")
    ap.add_argument("--budget", type=float, default=None, help="start no job after these seconds")
    ap.add_argument("--share", default=None, help="i/n: only make every n-th job, no report")
    args = ap.parse_args(argv)
    if args.render:
        data = json.loads((args.out / "g2.json").read_text())
        (args.out / "G2.md").write_text(render(data))
        return 0
    if args.work is None:
        ap.error("--work is needed to compute")
    cases = (*DECIDING, *REPORTED)
    fronts = {c: json.loads((args.data / f"front_{c}.json").read_text()) for c in cases}
    if args.share is not None:
        i, n = map(int, args.share.split("/"))
        run(args.work, fronts, args.budget, (i, n))
        return 0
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
