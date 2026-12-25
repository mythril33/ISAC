"""Echo part of the bench measurement: detection ratio from captures of one amplifier (E6).

The question and the criteria are those of ``docs/c3/EXPERIMENT_PLAN.md``, Section 2, E6. The
captures are those of the drive sweeps; the echo, the direct path and the noise exist in software
only. The amplifier output ``q`` of a capture is split into the part a reference explains and the
rest (:func:`chain_record`), and the detection ratio follows from
:func:`satisac.post.detection.gamma`. :func:`echo_trial` adds an echo numerically and checks the
software, not the amplifier. :func:`echo_verdict` applies the criteria.

Names of the references, with the letters of the plan:

- ``"ideal"`` (İ): the digital waveform at the input of the amplifier, clipping included;
- ``"data"`` (İ-v): the waveform of the same symbols without clipping;
- ``"model"`` (M): the ideal waveform through the amplifier model fitted before the sweeps;
- ``"recorded"`` (K): other frames of the same capture.

Levels. ``a_e`` and ``a_d`` are the echo and the direct path per unit power of ``q``, relative to
the noise in one symbol rate. The echo is integrated over the block, so that a perfect reference
has ``Gamma = a_e n_symbols P``.
"""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from .. import bench, detect
from ..link import db, undb
from . import detection

REFERENCES = ("ideal", "data", "model", "recorded")
CONSTANT_ENVELOPE = "ce"  # name of the family that the radio alone is measured with

# Levels of docs/c3/EXPERIMENT_PLAN.md, Section 2, E6: ratios of the Gaussian family at its
# predicted permitted power
ECHO_DB = 13.0  # Gamma without direct path and with a perfect reference
ECHO_RANGE_DB = (7.0, 10.0, 13.0, 16.0, 19.0)  # tried numerically only
DIRECT_DB = (None, 12.0, 22.0)  # direct path per symbol; the columns of every table of Gamma
GUARD_SYMBOLS = 16  # smallest distance in delay between the echo and the direct path

# Criteria of docs/c3/EXPERIMENT_PLAN.md, Section 2, E6, version 0.5 [dB]
E6A_GAMMA_DB = 0.3  # no direct path: |prediction - measurement| of Gamma
E6A_ETA_DB = 0.1  # the same for the coherence alone
E6B_DB = 0.5  # 12 and 22 dB, references "ideal" and "data"
E6C_DB = 0.5  # 22 dB, reference "model"
E6_CHAIN_DB = 0.2  # loss of the recorded reference at 22 dB
E6_RADIO_MARGIN_DB = 10.0  # the radio alone must lie this far below what it is compared with
E6_TRIAL_DB = 0.2  # numerical echo against the formula, mean over the records
E6_TRIAL_MIN_DB = 7.0  # cells with a smaller Gamma are not checked
E6_LEAD_DB = 0.5  # smallest lead of a family that a text may state

PASSED, FAILED = "passed", "failed"
NO_VERDICT, UNDETERMINED = "no verdict", "undetermined"
_LOWEST_DB = -120.0  # shares below rounding errors are reported as this


# ---- records of one chain


def split_capture(capture: np.ndarray, fr: bench.Frame, n_reference: int = 2):
    """Payloads of two disjoint parts of a capture: ``(reference, echo)``.

    The first ``n_reference`` frames give the recorded reference, all others the signal that the
    echo and the direct path are made of. No frame is used twice: the noise of the capture would
    be correlated between the two and flatter the recorded reference. Each part goes through
    :func:`satisac.bench.unframe` on its own and needs two frames for its checks.
    """
    n = fr.buffer.size
    k = np.size(capture) // n
    if n_reference < 2 or k < n_reference + 2:
        raise bench.CaptureError(
            f"{k} frames cannot be split: {max(n_reference, 2)} for the recorded reference and at "
            "least 2 for the echo are needed"
        )
    cut = n_reference * n
    return bench.unframe(capture[:cut], fr)[0], bench.unframe(capture[cut : k * n], fr)[0]


def chain_record(q: np.ndarray, references: Mapping, wave: bench.ProbeWave) -> dict:
    """Sensing record of one amplifier output, in the format of :mod:`satisac.post.detection`.

    ``q`` is one period of the output, ``references`` maps names to waveforms of the same length;
    ``wave`` tells the sampling and the occupied band, to which everything is filtered. The
    record has one direction and the entries of :func:`satisac.detect.sensing_record`.
    """
    sps, rolloff = wave.sps, wave.rolloff
    bins = detect._bins(q.size, sps, rolloff, detect.N_BINS)
    n_symbols = q.size // sps

    def binned(lines):
        return np.bincount(bins, np.abs(lines) ** 2, detect.N_BINS).tolist()

    lines = detect._lines(q, sps, rolloff)
    stored = {}
    for name, p in references.items():
        p = detect._lines(p, sps, rolloff)
        part, e = detect._split_lines(lines, p, n_symbols)
        stored[name] = {
            "eta": part.eta,
            "xi": part.xi,
            "explained": binned(part.kappa * p),
            "unexplained": binned(e),
        }
    edges = (1.0 + rolloff) * (np.arange(detect.N_BINS + 1) / detect.N_BINS - 0.5)
    direction = {
        "illum_total": float(np.mean(np.abs(q) ** 2)),
        "i_ch": detect._power(lines),
        "spectrum": binned(lines),
        "references": stored,
    }
    return {"bin_edges": edges.tolist(), "n_symbols": n_symbols, "directions": [direction]}


# ---- detection ratio


@dataclass(frozen=True)
class Levels:
    """Echo and direct paths per unit power of ``q`` over the noise in one symbol rate."""

    a_e: float
    a_d: tuple[float, ...]  # one entry per element of DIRECT_DB

    @classmethod
    def anchored(cls, p_gaussian: float, n_symbols: int) -> "Levels":
        """Levels of the plan, from the predicted in-band power of the Gaussian family."""
        direct = tuple(0.0 if d is None else float(undb(d) / p_gaussian) for d in DIRECT_DB)
        return cls(float(undb(ECHO_DB) / (p_gaussian * n_symbols)), direct)


def cell_values(record: dict, levels: Levels) -> dict:
    """Per reference of a :func:`chain_record`, in dB: ``gamma_db`` for every direct path,
    ``eta_db``, ``unexplained_db`` (the share ``1 - eta``) and ``critical_db`` (the direct path per
    symbol at which the residual equals the noise). Shares below rounding errors read -120 dB."""
    out = {}
    for name, ref in record["directions"][0]["references"].items():
        gamma = [
            detection.gamma(
                record, 0, name, name, detection.LinkTerms(levels.a_e, a_d, 0.0, 1.0), _t(record)
            )
            for a_d in levels.a_d
        ]
        left = sum(ref["unexplained"]) / record["directions"][0]["i_ch"]
        critical = float(detection.critical_direct_level(record, 0, name, name))
        out[name] = {
            "gamma_db": [float(db(g)) for g in gamma],
            "eta_db": float(db(ref["eta"])),
            "unexplained_db": float(db(max(left, undb(_LOWEST_DB)))),
            "critical_db": float(db(min(critical, undb(-_LOWEST_DB)))),
        }
    return out


def _t(record) -> float:
    """Integration time in symbols: the levels refer to a symbol rate of one."""
    return float(record["n_symbols"])


# ---- numerical echo


def echo_delays(wave: bench.ProbeWave, count: int, rng: np.random.Generator) -> np.ndarray:
    """``count`` random delays in whole samples, ``GUARD_SYMBOLS`` or more from the direct path."""
    guard = GUARD_SYMBOLS * wave.sps
    return rng.integers(guard, wave.x.size - guard + 1, size=count)


def echo_trial(
    q: np.ndarray,
    references: Mapping,
    wave: bench.ProbeWave,
    a_e,
    a_d: float,
    delays: np.ndarray,
    rng: np.random.Generator,
    batch: int = 25,
) -> dict:
    """Detection ratio found with a numerical echo, one new noise block per entry of ``delays``.

    The receiver sees ``sqrt(a_d) q(t) + sqrt(a_e) q(t - tau) + n(t)`` in the occupied band. It
    removes the least-squares fit of the reference and correlates with the same reference. The
    ratio is ``|mean output at the echo|^2`` over the mean output power without echo; the latter
    is averaged over all delays at least ``GUARD_SYMBOLS`` from the direct path, on a grid of half
    symbols, which holds everything that a signal of this bandwidth has. ``a_e`` may be an array:
    the levels then share the noise. Returns ``{reference: ratio}`` (linear, shape of ``a_e``).

    A carrier leak in ``q`` leaves a line at zero frequency in the residual of the direct path. It
    adds the same amplitude at every delay, so more draws do not average it out; its sign changes
    from record to record.
    """
    m, sps = q.size, wave.sps
    n_symbols = m // sps
    if np.any(np.abs((np.asarray(delays) + m // 2) % m - m // 2) < GUARD_SYMBOLS * sps):
        raise ValueError("a delay lies too close to the direct path")
    _, keep = detect._in_band(m, sps, wave.rolloff)
    line = np.fft.ifftshift(np.arange(m) - m // 2)[keep]
    q = detect._lines(q, sps, wave.rolloff)
    refs = {k: detect._lines(p, sps, wave.rolloff) for k, p in references.items()}
    refs = {k: p / np.sqrt(detect._power(p)) for k, p in refs.items()}
    a_e = np.asarray(a_e, dtype=float)
    size = 2 * n_symbols
    far = slice(2 * GUARD_SYMBOLS, size - 2 * GUARD_SYMBOLS + 1)
    floor = dict.fromkeys(refs, 0.0)
    output = {k: np.zeros(a_e.shape, dtype=complex) for k in refs}

    def cancel(r, p):
        return r - (r @ p.conj())[:, None] * p

    for start in range(0, len(delays), batch):
        tau = np.asarray(delays[start : start + batch])
        noise = rng.standard_normal((2, tau.size, line.size)) / np.sqrt(2.0 * n_symbols)
        received = np.sqrt(a_d) * q + noise[0] + 1j * noise[1]
        shift = np.exp(-2j * np.pi * np.outer(tau, line) / m)
        for name, p in refs.items():
            left = cancel(received, p) * p.conj()
            spec = np.zeros((tau.size, size), dtype=complex)
            spec[:, line % size] = left
            power = np.abs(np.fft.ifft(spec, axis=1) * size) ** 2
            floor[name] += float(np.sum(np.mean(power[:, far], axis=1)))
            background = np.sum(left * shift.conj(), axis=1)
            echo = np.sum(cancel(shift * q, p) * (shift * p).conj(), axis=1)
            output[name] += np.sum(background) + np.sqrt(a_e) * np.sum(echo)
    return {k: np.abs(output[k]) ** 2 / len(delays) / floor[k] for k in refs}


def trial_against_formula(
    q: np.ndarray,
    references: Mapping,
    wave: bench.ProbeWave,
    levels: Levels,
    draws: int,
    rng: np.random.Generator,
) -> dict:
    """:func:`echo_trial` and the formula for every direct path and echo level of the plan.

    Returns, per reference, ``formula_db`` and ``trial_db`` as arrays (direct path, echo level).
    """
    record = chain_record(q, references, wave)
    a_e = levels.a_e * undb(np.array(ECHO_RANGE_DB) - ECHO_DB)
    out = {name: {"formula_db": [], "trial_db": []} for name in references}
    for a_d in levels.a_d:
        found = echo_trial(q, references, wave, a_e, a_d, echo_delays(wave, draws, rng), rng)
        for name, rows in out.items():
            terms = detection.LinkTerms(a_e, a_d, 0.0, 1.0)
            formula = detection.gamma(record, 0, name, name, terms, _t(record))
            rows["formula_db"].append(db(formula))
            rows["trial_db"].append(db(found[name]))
    return {k: {name: np.array(v) for name, v in rows.items()} for k, rows in out.items()}


def trial_check(records: Mapping) -> dict:
    """Largest difference between numerical echo and formula, each averaged over the records.

    ``records`` maps a label (a family) to a list of :func:`trial_against_formula`, one per
    record. Cells whose ratio stays below ``E6_TRIAL_MIN_DB`` are left out.
    """
    worst, cells = {"difference_db": 0.0, "where": None}, 0
    for family, rows in records.items():
        for name in rows[0]:
            formula = np.mean([r[name]["formula_db"] for r in rows], axis=0)
            difference = np.mean([r[name]["trial_db"] for r in rows], axis=0) - formula
            checked = formula >= E6_TRIAL_MIN_DB
            cells += int(np.count_nonzero(checked))
            for i, j in zip(*np.nonzero(checked), strict=True):
                if worst["where"] is None or abs(difference[i, j]) > abs(worst["difference_db"]):
                    where = [family, name, DIRECT_DB[i], ECHO_RANGE_DB[j]]
                    worst = {"difference_db": float(difference[i, j]), "where": where}
    if not cells:
        raise ValueError("no cell reaches the smallest ratio of the check")
    return worst | {"cells": cells, "passed": abs(worst["difference_db"]) <= E6_TRIAL_DB}


# ---- criteria


def _cells(table: Mapping, quantity: str, references, columns=None) -> dict:
    """``{(family, reference, direct path): values of the records}``."""
    out = {}
    for family, refs in table.items():
        for name in references:
            values = np.asarray(refs[name][quantity], dtype=float)
            if columns is None:
                out[family, name, None] = values
                continue
            if values.ndim != 2 or values.shape[1] != len(DIRECT_DB):
                raise ValueError("one row per record and one column per direct path are needed")
            for c in columns:
                out[family, name, DIRECT_DB[c]] = values[:, c]
    return out


def _largest(cells: Mapping, size=abs) -> dict:
    """Entry whose mean over the records is largest, by default in magnitude."""
    stats = {k: bench.mean_and_error(v) for k, v in cells.items()}
    where = max(stats, key=lambda k: size(stats[k][0]))
    family, reference, direct = where
    mean, se = stats[where]
    return {
        "mean_db": mean,
        "se_db": se,
        "family": family,
        "reference": reference,
        "direct_db": direct,
    }


def _difference(predicted: Mapping, measured: Mapping, *what) -> dict:
    one, two = _cells(predicted, *what), _cells(measured, *what)
    if one.keys() != two.keys() or any(one[k].shape != two[k].shape for k in one):
        raise ValueError("prediction and measurement do not hold the same families and records")
    return _largest({k: one[k] - two[k] for k in one})


def echo_verdict(
    predicted: Mapping, measured: Mapping, radio_alone_db: float | None, trial: dict | None = None
) -> dict:
    """Criteria E6a, E6b, E6c and the chain check on tables of prediction and measurement.

    ``predicted`` and ``measured`` are ``{family: {reference: {quantity: values}}}`` with the
    quantities of :func:`cell_values`, one entry (``gamma_db``: one row) per record.
    ``radio_alone_db`` is the unexplained share of the radio without amplifier, constant-envelope
    signal, at the level the plan fixes; ``None`` if it is not known, which counts as a condition
    that does not hold. ``trial`` is the result of :func:`trial_check`; if it failed, nothing is
    judged.

    Every difference (prediction minus measurement) is averaged over the records first; the
    statistic is the largest magnitude of these means. Verdicts:

    - ``"E6a"``: no direct path, all references, ``Gamma`` and coherence: passed or failed;
    - ``"E6b"``: 12 and 22 dB, ``"ideal"`` and ``"data"``: passed or failed, or no verdict if the
      radio alone does not lie ``E6_RADIO_MARGIN_DB`` below the share predicted for the constant
      envelope with the ideal reference;
    - ``"E6c"``: 22 dB, ``"model"``: passed; or failed if the chain check holds and the radio alone
      lies ``E6_RADIO_MARGIN_DB`` below the measured share of the model in the family with the
      largest difference; otherwise undetermined;
    - ``"chain"``: loss of the recorded reference at 22 dB against no direct path.
    """
    radio = np.inf if radio_alone_db is None else float(radio_alone_db)
    if np.isnan(radio):
        raise ValueError("the share of the radio alone is not a number")

    def share(table, family, name):
        return float(np.mean(table[family][name]["unexplained_db"]))

    def judged(ok):
        return PASSED if ok else FAILED

    gamma = _difference(predicted, measured, "gamma_db", REFERENCES, (0,))
    eta = _difference(predicted, measured, "eta_db", REFERENCES)
    ok = abs(gamma["mean_db"]) <= E6A_GAMMA_DB and abs(eta["mean_db"]) <= E6A_ETA_DB
    out = {"E6a": {"verdict": judged(ok), "gamma": gamma, "eta": eta}}

    recorded = _cells(measured, "gamma_db", ("recorded",), (0, 2))
    loss = {k: recorded[k[0], "recorded", None] - v for k, v in recorded.items() if k[2]}
    loss = _largest(loss, size=float)
    chain_ok = loss["mean_db"] <= E6_CHAIN_DB

    needed = share(predicted, CONSTANT_ENVELOPE, "ideal") - E6_RADIO_MARGIN_DB
    b = _difference(predicted, measured, "gamma_db", ("ideal", "data"), (1, 2))
    verdict = judged(abs(b["mean_db"]) <= E6B_DB) if radio <= needed else NO_VERDICT
    out["E6b"] = {"verdict": verdict, "gamma": b, "radio_needed_db": needed}

    c = _difference(predicted, measured, "gamma_db", ("model",), (2,))
    limit = share(measured, c["family"], "model") - E6_RADIO_MARGIN_DB
    if abs(c["mean_db"]) <= E6C_DB:
        verdict = PASSED
    else:
        verdict = FAILED if chain_ok and radio <= limit else UNDETERMINED
    out["E6c"] = {"verdict": verdict, "gamma": c, "radio_needed_db": limit}

    out["chain"] = {"verdict": judged(chain_ok), "loss": loss}
    if trial is not None and not trial["passed"]:
        for part in out.values():
            part["verdict"] = NO_VERDICT
    return out | {"radio_alone_db": radio_alone_db, "trial": trial}


def family_leads(measured: Mapping, verdict: Mapping) -> list[dict]:
    """Paired differences between the families, and whether a text may call one the better.

    The statement needs a mean lead of ``E6_LEAD_DB`` after two standard errors are taken off, and
    the verdict that covers the cell must hold: E6a without direct path; with one E6b for
    ``"ideal"`` and ``"data"``, E6c for ``"model"``, and E6a with the chain check for
    ``"recorded"``.
    """
    names = list(measured)
    holds = {k: verdict[k]["verdict"] == PASSED for k in ("E6a", "E6b", "E6c", "chain")}
    covering = {"ideal": holds["E6b"], "data": holds["E6b"], "model": holds["E6c"]}
    covering["recorded"] = holds["E6a"] and holds["chain"]
    rows = []
    for i, one in enumerate(names):
        for two in names[:i]:
            for name in REFERENCES:
                pair = (np.asarray(measured[f][name]["gamma_db"], dtype=float) for f in (one, two))
                difference = np.subtract(*pair)
                for c, direct in enumerate(DIRECT_DB):
                    mean, se = bench.mean_and_error(difference[:, c])
                    clear = abs(mean) - 2.0 * se >= E6_LEAD_DB
                    held = holds["E6a"] if direct is None else covering[name]
                    rows.append(
                        {
                            "one": one,
                            "two": two,
                            "reference": name,
                            "direct_db": direct,
                            "mean_db": mean,
                            "se_db": se,
                            "clear": bool(clear),
                            "may_be_stated": bool(clear and held),
                        }
                    )
    return rows
