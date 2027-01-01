"""Steps 4 and 5 of the bench measurement: capture list of the sweeps, and the rows of E1 to E3.

    python scripts/c3_bench_report.py plan --curve DIR/curve.npz --prediction prediction.json \\
        --rx-gain G --out bench_data/plan_adim4.json
    python scripts/c3_bench_report.py report --captures bench_data/adim4 --curve DIR/curve.npz \\
        --radio DIR/step1.json --out DIR

Rules and thresholds: ``docs/c3/EXPERIMENT_PLAN.md``, Section 2 (E1, E2, E3) and Section 6, Steps 4
and 5. The thresholds live in ``satisac.bench``; this file adds none. No hardware is touched here and
no capture is changed.

``plan`` writes the sweeps in the format of ``c3_bench_capture.py run``: eight signals per family, each
from 2 dB below the level predicted for the 30 dB limit to 2 dB above that for the 24 dB limit, 0.5 dB
apart, below the peak rule of -1 dB. The signals are those of the prediction file of E6, which has to
exist before the first sweep; ``--second-run`` gives the second eight, for the one repetition that E1a may
ask for. ``--extra-rate`` takes the place of ``--prediction`` for Step 5: E6 is planned for the main rate
only. A sweep that missed a limit is extended and repeated: ``--only FAMILY:RECORD`` (more than once, if
needed) with ``--extend-down 2`` or ``--extend-up 2``, still below the peak rule. The list holds all six
signals of Step 4; ``--second-run`` holds the three of E6, which are the ones that the plan names for the
repetition. The signals, and the seeds of the clipping levels -3, 0 and +3 dB, which the prediction file
does not hold, come from ``c3_bench_capture.py`` (``signal_seed``, the same rule as in the file).

``report`` reads one folder of captures of one sampling rate and writes ``sweep.json`` and ``SWEEP.md``.
At the main rate (20 MS/s) E1, E2 and E3 are judged, at another rate E3 alone (Step 5). A capture is the
``.npz`` and the ``.json`` of ``c3_bench_capture.py``. All six signals of Step 4 are needed;
``--without-other-clips`` writes the report without the three clipping levels named above. Records 0 to 7
are the first run, 0 to 15 both runs. ``--prediction`` is required at the main rate: that file alone shows
that the curve belongs to these sweeps.

Every sweep has two noise captures. The one at its start is subtracted and gives the numbers and the
verdicts, as in ``c3_echo.py judge``. Everything is then computed again with the one at the end: the report
gives the largest change of the noise power and of a permitted power, and a verdict that is not the same
with both is written as "belirsiz" and counts as not met. There is no threshold for the change itself.
A capture without ``noise_end`` is read with the first one alone, and the report says so.

Where the plan can be read in two ways the report gives both results, and "belirsiz" (undetermined) if
they differ:

- E3 "all families": the three of the dry run (Gaussian, constant envelope, clipping -6 dB), or all six
  signals of Step 4;
- E2 and E3 after a repetition: the first eight records, or all sixteen.

If a capture or a sweep is refused, or a signal is missing, the command names every refusal with its
reason and writes nothing. A sweep that gives no value at the 30 dB limit alone does not stop the report,
because E1 and E2 are judged at 24 dB: the value is left out, and E3 has no verdict if the radio allows the
30 dB limit to be tested. Existing files are never replaced. Exit code: 0, every criterion judged here is
met; 1, the report is written, but a criterion is not met or has no verdict, or the signals are shorter
than planned; 2, stopped, nothing written.
"""

import argparse
import hashlib
import json
import math
import textwrap
from pathlib import Path

import c3_bench_capture as cap
import c3_bench_steps as steps
import c3_echo as tool
import numpy as np

from satisac import bench
from satisac.post import echo

Refused = steps.Refused
ACCEPTANCE = ("gaussian", "ce", "clip-6")  # E1, E2 and the dry run of E3
FAMILIES = cap.FAMILIES
FAMILY_TEXT = tool.FAMILY_TEXT | {
    "clip-3": "Kırpma −3 dB",
    "clip+0": "Kırpma 0 dB",
    "clip+3": "Kırpma +3 dB",
}
LIMITS = {f"{limit:.0f}": limit for limit in sorted(steps.RADIO_ACLR_DB)}  # "24" and "30"
JUDGED_LIMIT = "24"  # E1 and E2; the other limit counts for E3 alone (Section 2)
N_RECORDS = tool.SETTINGS["n_records"]
FRAMES = 5  # frames of every capture (Step 4)
MAIN_RATE = 20e6
RATES = (5e6, 10e6, 20e6, 30e6, 40e6)  # Section 3
EDGE_DB = 0.01  # rounding of a planned level
NOISE_FIELDS = ("p_out_db", "aclr_db", "floor_clamped")  # what a noise capture enters

# why a sweep gives no value at a limit: for the refusal, for the report
NOT_READ = {
    "low": (
        "misses the {} dB limit already at its lowest level: "
        "extend the window by 2 dB downwards and repeat the sweep",
        "en düşük seviyesinde bile sınır aşılmış; pencere 2 dB aşağı uzatılıp süpürme yinelenir",
    ),
    "high": (
        "still meets the {} dB limit at its highest level: "
        "extend the window by 2 dB upwards, as far as the peak rule allows, and repeat the sweep",
        "en yüksek seviyesinde bile sınır aşılmamış; pencere, tepe kuralının izin verdiği kadar, 2 dB "
        "yukarı uzatılıp süpürme yinelenir",
    ),
    "floor": (
        "the noise floor covers an adjacent channel at the {} dB limit",
        "gürültü tabanı bu sınırda bir komşu kanalı örtüyor",
    ),
}

ADVANTAGE_TEXT = {
    "supported": "destekleniyor",
    "refuted": "çürütüldü",
    "partial": "kısmi: üstünlük beklenenden küçük",
    "repeat": "tekrar",
    "undecided": "belirsiz",
}


class NotRead(Refused):
    """A sweep that gives no value at one limit; ``kind`` is a key of ``NOT_READ``."""

    def __init__(self, kind: str, limit: str):
        super().__init__(NOT_READ[kind][0].format(limit))
        self.kind = kind


# ----------------------------------------------------------------------------- inputs
signal = cap.signal  # all six signals of Step 4


def read_json(path: Path) -> dict:
    try:
        got = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise Refused(f"{path.name}: unreadable ({type(err).__name__})") from err
    if not isinstance(got, dict):
        raise Refused(f"{path.name}: not an object")
    return got


def read_curve(path: Path) -> tuple[tuple, float]:
    """The curve of Step 3 and the transmit gain at which it was measured."""
    try:
        with np.load(path, allow_pickle=False) as c:
            missing = [k for k in ("r", "gain", "count", "tx_gain_db") if k not in c]
            if missing:
                raise Refused(f"{path.name}: no field {', '.join(missing)}")
            curve, gain = tuple(c[k] for k in ("r", "gain", "count")), float(c["tx_gain_db"])
    except steps.UNREADABLE as err:
        if isinstance(err, Refused):
            raise
        raise Refused(f"{path.name}: unreadable ({type(err).__name__})") from err
    if not all(np.all(np.isfinite(v)) for v in (*curve, gain)):
        raise Refused(f"{path.name}: holds values that are not finite")
    return curve, gain


def check_prediction(prediction: dict, curve, settings: dict) -> None:
    """The prediction file of E6 must rest on the same curve and the same frame."""
    try:
        stored, frame = tool.curve_of(prediction), prediction["settings"]
        told = {k: frame[k] for k in ("n_symbols", "pilot_dbfs", "occupancy", "n_records")}
        prediction["signals"].keys()
    except (KeyError, TypeError, AttributeError) as err:
        raise Refused(f"the prediction file is not one of c3_echo.py ({err})") from err
    same = all(
        a.shape == np.shape(b) and np.allclose(a, b, rtol=1e-9, atol=0.0)
        for a, b in zip(stored, curve, strict=True)
    )
    if not same:
        raise Refused("the curve is not the one of the prediction file")
    for key, value in told.items():
        if value != settings[key]:
            raise Refused(f"{key} of the prediction file is {value}")


def predicted(curve, wave: bench.ProbeWave) -> dict:
    """Permitted level, power and in-band ratio from the measured curve, per limit (Step 5)."""
    return {name: tool.permitted_drive(curve, wave, limit) for name, limit in LIMITS.items()}


def planned_levels(prediction: dict, wave: bench.ProbeWave, down=0.0, up=0.0) -> np.ndarray:
    """Levels of the sweep that covers both limits (Step 4), below the peak rule of a buffer.

    ``down`` and ``up`` extend the window in dB, for a sweep that missed a limit."""
    low, high = (prediction[name]["drive_db"] for name in ("30", "24"))
    levels = bench.sweep_levels(low - down, high + up)
    return levels[levels + wave.papr_db < bench.MAX_PEAK_DBFS]


# ----------------------------------------------------------------------------- plan of Step 4
def one_sweep(text: str) -> tuple[str, int]:
    """``FAMILY:RECORD`` of the option ``--only``."""
    family, _, record = text.partition(":")
    if family not in FAMILIES or not record.isdecimal():
        raise argparse.ArgumentTypeError(f"{text!r} is not FAMILY:RECORD, e.g. ce:3")
    return family, int(record)


def extension(text: str) -> float:
    value = float(text)
    if not (math.isfinite(value) and value >= 0.0):
        raise argparse.ArgumentTypeError("an extension is a number of dB, at least 0")
    return value


def make_plan(
    curve, tx_gain, rx_gain, settings, prediction=None, second_run=False, only=(), down=0.0, up=0.0
) -> list[dict]:
    """Entries for ``c3_bench_capture.py run``: all six signals, or those of E6 in the second run.

    ``only`` names the sweeps (family, record) of the list, all if empty; ``down`` and ``up`` extend
    their windows."""
    if settings["pilot_dbfs"] != tool.SETTINGS["pilot_dbfs"]:
        raise Refused(f"c3_bench_capture.py plays the pilot at {tool.SETTINGS['pilot_dbfs']} dB")
    records = range(N_RECORDS, 2 * N_RECORDS) if second_run else range(N_RECORDS)
    families = tuple(tool.FAMILIES if second_run else FAMILIES)
    for family, record in only:
        if family not in families:
            raise Refused(f"the second run has no {family}: it repeats {', '.join(families)}")
        if record not in records:
            raise Refused(
                f"record {record} is not one of {records[0]} to {records[-1]}; "
                f"{N_RECORDS} to {2 * N_RECORDS - 1} belong to --second-run"
            )
    entries = []
    for record in records:
        for family in families:
            if only and (family, record) not in only:
                continue
            seed = cap.signal_seed(settings, family, record)
            if prediction is not None and family in prediction["signals"]:
                signals = prediction["signals"][family]
                if record >= len(signals):
                    raise Refused(f"the prediction file has no record {record} of {family}")
                seed = [int(v) for v in signals[record]["seed"]]
            wave = signal(settings, family, seed)
            at = predicted(curve, wave)
            levels = planned_levels(at, wave, down, up)
            if up and levels[-1] <= planned_levels(at, wave, down)[-1] + EDGE_DB:
                raise Refused(
                    f"{family}, record {record}: the peak rule of {bench.MAX_PEAK_DBFS:g} dB leaves no "
                    f"level above {levels[-1]:.2f} dB; this sweep cannot be extended upwards"
                )
            for level in levels:
                values = (family, record, seed, settings["n_symbols"], float(level))
                values += (float(tx_gain), float(rx_gain), FRAMES, 1)
                entries.append(dict(zip(cap.ENTRY_FIELDS, values, strict=True)))
    return cap.checked_plan(entries)


def run_plan(args) -> int:
    settings = tool.SETTINGS | {"n_symbols": args.symbols}
    curve, tx_gain = read_curve(args.curve)
    prediction = None
    if args.prediction is not None:
        prediction = read_json(args.prediction)
        check_prediction(prediction, curve, settings)
    more = {"only": args.only, "down": args.extend_down, "up": args.extend_up}
    entries = make_plan(curve, tx_gain, args.rx_gain, settings, prediction, args.second_run, **more)
    cap.write_json(args.out, entries)
    sweeps = len({(e["family"], e["record"]) for e in entries})
    print(f"wrote {args.out}: {len(entries)} captures, {sweeps} sweeps")
    if args.only or args.extend_down or args.extend_up:
        print(
            "move the earlier captures of these sweeps out of the folder before the report is made"
        )
    return 0


# ----------------------------------------------------------------------------- captures
def side_file(path: Path) -> dict:
    """What the capture script wrote beside the samples, as far as it is needed here."""
    side = path.with_suffix(".json")
    if not side.exists():
        raise Refused("no .json with the settings beside it")
    meta = read_json(side)
    try:
        setup, amp = meta["setup"], meta["setup"]["amplifier"]
        if setup["path"] != "cable" or amp is None:
            raise Refused("recorded without the amplifier")
        got = {"rate_hz": float(setup["rate_hz"]), "freq_hz": float(setup["freq_hz"])}
        got |= {"rx_gain_db": float(meta["entry"]["rx_gain_db"]), "radio": str(meta["radio"])}
        got |= {"simulated": bool(meta["simulated"]), "amplifier": str(amp["model"])}
        got |= {"pad_db": float(amp["pad_db"]), "supply_v": float(amp["supply_v"])}
    except (KeyError, TypeError) as err:
        raise Refused(f"{side.name} is not that of a capture ({err})") from err
    return got


def measure_capture(c: dict, wave: bench.ProbeWave, settings: dict) -> dict:
    """One level of a sweep; a damaged or overloaded capture raises.

    ``noise_end`` holds what the second noise capture changes, or ``None`` if there is none."""
    fr = tool._frame(settings, wave, c)  # stops if another signal was played
    if c["capture"].size < FRAMES * fr.buffer.size:
        raise Refused(f"fewer than {FRAMES} frames")
    tool.check_samples(c["capture"], c["noise"], fr)
    got = bench.measure_frame(c["capture"], fr, wave, c["noise"], c["full_scale"])
    keep = ("p_out_db", "aclr_db", "sdr_db", "pilot_gain_db", "floor_clamped", "peak_dbfs")
    row = {"level_dbfs": c["level_dbfs"]} | {k: got[k] for k in keep} | {"noise_end": None}
    if "noise_end" in c:
        tool.check_samples(None, c["noise_end"], fr)
        got = bench.measure_frame(c["capture"], fr, wave, c["noise_end"], c["full_scale"])
        row["noise_end"] = {k: got[k] for k in NOISE_FIELDS}
        row["noise_end"]["change_db"] = power_change_db(c["noise"], c["noise_end"])
    return row


def power_change_db(one: np.ndarray, two: np.ndarray) -> float | None:
    """Mean power of ``two`` over that of ``one``; ``None`` if either holds nothing but zeros."""
    one, two = (float(np.mean(np.abs(v) ** 2)) for v in (one, two))
    return 10.0 * math.log10(two / one) if one > 0.0 and two > 0.0 else None


def read_sweeps(folder: Path, settings: dict) -> tuple[dict, dict, list[str]]:
    """Measured rows of every sweep, the settings common to all captures, and the refusals.

    ``sweeps`` maps (family, record) to ``seed``, ``wave``, ``rows`` and ``refused``: whether a
    capture of the sweep was refused, so that its gap is not reported a second time."""
    paths = sorted(folder.glob("*.npz"))
    if not paths:
        raise Refused(f"no captures (*.npz) in {folder}")
    sweeps, found, seen, bad = {}, {}, {}, []
    for path in paths:
        sweep = None
        try:
            c = steps.load(path, steps.STEP1_FIELDS, ("noise_end",))
            if c["family"] not in FAMILIES:
                raise Refused(f"unknown family {c['family']!r}")
            key = c["family"], c["record"]
            if key not in sweeps:
                wave = signal(settings, c["family"], c["seed"])
                sweeps[key] = {"seed": c["seed"], "wave": wave, "rows": []}
                sweeps[key] |= {"refused": False, "noise": set()}
            sweep = sweeps[key]
            if c["seed"] != sweep["seed"]:
                raise Refused(f"another seed than the first capture of {key[0]}, record {key[1]}")
            digest = hashlib.sha256(c["capture"].tobytes()).digest()
            if digest in seen:
                raise Refused(f"the same samples as {seen[digest]}")
            seen[digest] = path.name
            common = side_file(path) | {"tx_gain_db": c["tx_gain_db"]}
            sweep["rows"].append(measure_capture(c, sweep["wave"], settings))
            for name in ("noise", "noise_end"):
                if name in c:
                    sweep["noise"].add(hashlib.sha256(c[name].tobytes()).digest())
            for name, value in common.items():
                found.setdefault(name, set()).add(value)
        except (ValueError, TypeError) as err:
            bad.append(f"{path.name}: {err}")
            if sweep is not None:
                sweep["refused"] = True
    for name, values in found.items():
        if len(values) > 1:
            bad.append(f"{name} differs between the captures: {sorted(values)}")
    for sweep in sweeps.values():
        sweep["rows"].sort(key=lambda r: r["level_dbfs"])
    return sweeps, {name: next(iter(v)) for name, v in found.items() if len(v) == 1}, bad


def missing_signals(keys, without_other_clips: bool) -> list[str]:
    """Signals of the plan without any capture: the first run whole, or both runs whole."""
    out = []
    runs = {f: sorted(r for g, r in keys if g == f) for f in FAMILIES}
    both = any(r >= N_RECORDS for f in ACCEPTANCE for r in runs[f])
    for family, got in runs.items():
        needed = family in ACCEPTANCE
        if not got and not needed and without_other_clips:
            continue
        twice = both if needed else any(r >= N_RECORDS for r in got)
        wanted = range(2 * N_RECORDS if twice else N_RECORDS)
        absent, odd = sorted(set(wanted) - set(got)), sorted(set(got) - set(wanted))
        if absent:
            text = f"{family}: no captures of the records {absent}"
            if not got and not needed:
                text += " (--without-other-clips writes the report without this family)"
            out.append(text)
        if odd:
            out.append(f"{family}: records {odd} are not in the plan")
    return out


def same_seeds(sweeps: dict) -> list[str]:
    """Records of a family that are not independent: they hold the same signal."""
    first, out = {}, []
    for (family, record), sweep in sorted(sweeps.items()):
        key = family, tuple(sweep["seed"])
        if key in first:
            out.append(f"{family}: records {first[key]} and {record} hold the same signal (seed)")
        first.setdefault(key, record)
    return out


# ----------------------------------------------------------------------------- one sweep
def unfinished(rows: list[dict], planned: np.ndarray) -> list[str]:
    """What is missing between the first and the last planned level of a sweep."""
    level = np.array([r["level_dbfs"] for r in rows])
    out = []
    if np.any(np.diff(level) <= EDGE_DB):
        return ["two captures at the same level: keep the captures of one sweep"]
    if level[0] > planned[0] + EDGE_DB:
        out.append(f"starts at {level[0]:.2f} dB, planned from {planned[0]:.2f} dB")
    if level[-1] < planned[-1] - EDGE_DB:
        out.append(f"ends at {level[-1]:.2f} dB, planned up to {planned[-1]:.2f} dB")
    for k in np.nonzero(np.diff(level) > tool.MAX_STEP_DB)[0]:
        out.append(f"no capture between {level[k]:.2f} and {level[k + 1]:.2f} dB")
    return [f"unfinished sweep: {text}" for text in out]


def permitted(rows: list[dict], name: str) -> dict:
    """Measured value at one limit; ``upper_dbfs`` is the higher of the two captures it is read from.
    Refuses a sweep whose levels do not enclose the limit."""
    limit = LIMITS[name]
    if rows[0]["aclr_db"] < limit:
        raise NotRead("low", name)
    got = bench.permitted_from_sweep(rows, limit)
    if got["censored"]:
        raise NotRead("high", name)
    above = int(np.searchsorted([r["level_dbfs"] for r in rows], got["level_db"], side="left"))
    if any(r["floor_clamped"] for r in rows[max(above - 1, 0) : above + 1]):
        raise NotRead("floor", name)
    return got | {"upper_dbfs": rows[above]["level_dbfs"]}


def with_noise_end(rows: list[dict]) -> list[dict]:
    """The rows as the second noise capture gives them; a row without one stays as it is."""
    return [
        r | {k: v for k, v in (r.get("noise_end") or {}).items() if k in NOISE_FIELDS} for r in rows
    ]


def evaluate(sweeps: dict, curve) -> tuple[list[str], list[str]]:
    """Adds ``predicted`` and ``measured`` to every sweep; returns the refusals and what is not read.

    At 24 dB every value is needed. A sweep without a value at 30 dB alone is not refused: its entry
    is ``None``, and ``not_read`` holds the reason. ``measured_end`` and ``not_read_end`` are the
    same with the noise capture at the end of the sweep."""
    bad, absent = [], []
    for (family, record), sweep in sorted(sweeps.items()):
        try:
            sweep["predicted"] = predicted(curve, sweep["wave"])
        except ValueError as err:
            bad.append(f"{family}, record {record}: {err}")
            continue
        if sweep["refused"]:
            continue
        rows = sweep["rows"]
        why = unfinished(rows, planned_levels(sweep["predicted"], sweep["wave"]))
        sweep["measured"], sweep["not_read"] = {}, {}
        sweep["measured_end"], sweep["not_read_end"] = {}, {}
        at_end = with_noise_end(rows)
        # an unfinished sweep is not also blamed for the limit that it did not reach
        for name in LIMITS if not why else ():
            try:
                sweep["measured"][name] = permitted(rows, name)
            except NotRead as err:
                sweep["measured"][name], sweep["not_read"][name] = None, err.kind
                if name == JUDGED_LIMIT:
                    why.append(str(err))
                else:
                    absent.append(f"{family}, record {record}: {err}")
            try:
                sweep["measured_end"][name] = permitted(at_end, name)
            except NotRead as err:
                sweep["measured_end"][name], sweep["not_read_end"][name] = None, err.kind
                # not named twice if the first noise capture gives no value either
                if name == JUDGED_LIMIT and sweep["measured"][name] is not None:
                    why.append(f"{err} (with the noise capture at the end of the sweep)")
        bad += [f"{family}, record {record}: {text}" for text in why]
    return bad, absent


def highest_read(sweeps: dict, sides=("measured", "measured_end")) -> float:
    """Highest capture level from which a value is read, over all families and both limits;
    ``sides``: with the noise capture at the start of the sweep, at its end, or with either."""
    got = [m for s in sweeps.values() for k in sides for m in s.get(k, {}).values() if m]
    return max((m["upper_dbfs"] for m in got), default=-math.inf)


def read_higher_at_end(sweeps: dict, top: float) -> str:
    """The cause, if the levels read pass ``top`` with the noise capture at the end alone."""
    if highest_read(sweeps, ("measured",)) > top + EDGE_DB:
        return ""
    over = [k for k, s in sorted(sweeps.items()) if highest_read({k: s}) > top + EDGE_DB]
    found = [(r.get("noise_end") or {}).get("change_db") for k in over for r in sweeps[k]["rows"]]
    largest = max((c for c in found if c is not None), key=abs, default=None)
    change = "" if largest is None else f"; the noise power changed by up to {largest:+.2f} dB"
    named = "; ".join(f"{family}, record {record}" for family, record in over)
    return (
        f"this level is reached only with the noise capture at the end of the sweep ({named}{change}): "
        "look for the cause and repeat these sweeps first; if the level stays, "
    )


def received_peaks(sweeps: dict) -> dict:
    """Lowest and highest peak at the receiver, and the captures outside the window of Step 1."""
    rows = [
        r | {"file": f"{family}, record {record}, {r['level_dbfs']:.2f} dB"}
        for (family, record), sweep in sorted(sweeps.items())
        for r in sweep["rows"]
    ]
    got = steps.judge_peak(rows)
    return {k: got[k] for k in ("lowest_dbfs", "highest_dbfs", "outside")}


def radio_limits(step1: dict, tx_gain_db: float, sweeps: dict) -> tuple[dict, list[str]]:
    """Which limits the radio alone allows to test (Section 2: 10 dB better than the limit).

    Read from ``step1.json``. The condition belongs to every level in use: Step 1 has to reach the
    highest one from which a value is read (:func:`highest_read`)."""
    highest_dbfs = highest_read(sweeps)
    try:
        gain, leak = step1["tx_gain_db"], step1["leakage"]
        verdicts = {name: leak["verdicts"][name]["verdict"] for name in LIMITS}
        used = [t for t in leak["by_gain"] if t["tx_gain_db"] in leak["judged_at_gains_db"]]
        top = min((max(t["levels_dbfs"]) for t in used), default=None)
        info = {"aclr_db": leak["aclr_db"], "highest_level_dbfs": top, "met": step1["met"]}
        info["provisional"] = bool(step1["provisional"])
    except (KeyError, TypeError) as err:
        raise Refused(f"the file of Step 1 has no {err}") from err
    bad = []
    if gain is None or abs(gain - tx_gain_db) > tool.SAME_SETTING_DB:
        bad.append(
            f"Step 1 was judged at a transmit gain of {gain} dB, the sweeps ran at {tx_gain_db}"
        )
    covered = top is not None and highest_dbfs <= top + EDGE_DB
    info["highest_read_dbfs"] = highest_dbfs
    info["tested"] = [n for n, v in verdicts.items() if v == echo.PASSED and covered]
    if verdicts["24"] != echo.PASSED:
        bad.append(
            f"the radio alone does not meet the condition of the 24 dB limit: {leak['aclr_db']} dB, "
            f"at least {steps.RADIO_ACLR_DB[24.0]:.0f} dB"
        )
    elif not covered:
        bad.append(
            f"Step 1 measured the leakage of the radio up to {top} dB full scale, the sweeps are read "
            f"up to {highest_dbfs:.2f} dB: the condition of the limits is not shown there; "
            + ("" if top is None else read_higher_at_end(sweeps, top))
            + "measure the leakage of the radio up to that level and evaluate Step 1 again"
        )
    return info, bad


# ----------------------------------------------------------------------------- criteria
def one_verdict(verdicts: list[str]) -> str:
    """Verdict of a criterion that can be read in more than one way."""
    return verdicts[0] if len(set(verdicts)) == 1 else echo.UNDETERMINED


def _met(ok: bool) -> str:
    return echo.PASSED if ok else echo.FAILED


def judge(sweeps: dict, tested: list[str], main_rate=True, second_noise=False) -> dict:
    """The rows of E1, E2 and E3 from ``measured`` and ``predicted`` of every sweep.

    ``tested`` names the limits that the radio allows to test; the others stay descriptive.
    ``second_noise``: these are the values of the second noise capture (:func:`judge_both`)."""
    present = [f for f in FAMILIES if any(g == f for g, _ in sweeps)]
    records = {f: sorted(r for g, r in sweeps if g == f) for f in present}
    first = records["gaussian"][:N_RECORDS]
    runs = {"first": first}
    if len(records["gaussian"]) > N_RECORDS:
        runs["both"] = records["gaussian"]
        if not main_rate:
            raise Refused("more than eight records; only E1a at the main rate is ever repeated")

    def values(side, family, limit, quantity, among):
        at = [r for r in records[family] if r in among]
        return np.array([sweeps[family, r][side][limit][quantity] for r in at])

    def read(families, limit, among):
        """Whether every sweep gave a value; a mean over the others alone would not be the plan's."""
        at = [(f, r) for f in families for r in records.get(f, []) if r in among]
        return bool(at) and all(sweeps[k]["measured"][limit] is not None for k in at)

    def paired(side, one, two, limit, among):
        """Differences of the output power, one per record."""
        return np.subtract(*(values(side, f, limit, "p_out_db", among) for f in (one, two)))

    def ratio(limit, run):
        guess = float(np.mean(paired("predicted", "ce", "gaussian", limit, runs[run])))
        pairs = paired("measured", "ce", "gaussian", limit, runs[run])
        got = bench.ratio_verdict(pairs, guess, pooled=run == "both")
        return got | {"predicted_db": guess, "pairs_db": pairs.tolist()}

    # ---- E1: the pooled records count, but only if the first run asked for the repetition
    last = "both" if "both" in runs else "first"
    e1 = ratio("24", last)
    if last == "both":
        before = ratio("24", "first")
        # whether a repetition was due is decided with the first noise capture alone
        if before["advantage"] != "repeat" and not second_noise:
            raise Refused(
                f"sixteen records, but the first eight already give '{before['advantage']}'; the plan "
                "repeats only after 'repeat': evaluate the records 0 to 7 alone"
            )
        e1["first_run"] = before
    low = dict.fromkeys(("mean_db", "se_db", "predicted_db", "pairs_db", "minus_predicted_db"))
    if read(("gaussian", "ce"), "30", runs[last]):
        low = {k: v for k, v in ratio("30", last).items() if k in low}
    e1["at_30_db"] = low | ({} if "30" in tested else {"minus_predicted_db": None})

    # ---- E2
    e2 = {"readings": {}}
    for run, among in runs.items():
        guess = float(np.mean(paired("predicted", "clip-6", "ce", "24", among)))
        a = bench.clipping_verdict(paired("measured", "clip-6", "ce", "24", among), guess)
        sdr = (values("measured", f, "24", "sdr_db", among) for f in ("ce", "clip-6"))
        e2["readings"][run] = {
            "a": a | {"predicted_db": guess},
            "b": bench.clipping_chain_check(*sdr),
        }
    given = list(e2["readings"].values())
    e2["a"] = one_verdict([_met(r["a"]["agrees"]) for r in given])
    e2["at_least_ce"] = one_verdict([_met(r["a"]["at_least_ce"]) for r in given])
    e2["b"] = one_verdict([_met(r["b"]["passed"]) for r in given])

    # ---- E3
    def difference(family, limit, among, quantity="p_out_db"):
        one, two = (values(s, family, limit, quantity, among) for s in ("predicted", "measured"))
        return one - two

    e3 = {"readings": []}
    for run, among in runs.items():
        for group, families in (("three", ACCEPTANCE), ("six", tuple(FAMILIES))):
            means = {
                f"{f}@{limit}": float(np.mean(difference(f, limit, among)))
                if read([f], limit, among)
                else None
                for f in families
                for limit in tested
            }
            got = bench.model_verdict(means)
            verdict = echo.NO_VERDICT if got["missing"] else _met(got["adequate"])
            e3["readings"].append({"run": run, "families": group, "verdict": verdict} | got)
    e3["verdict"] = one_verdict([r["verdict"] for r in e3["readings"]])

    # ---- everything measured, also what is not judged
    table = []
    for family in present:
        for limit in LIMITS:
            row = {"family": family, "limit_db": limit, "tested": limit in tested}
            among = records[family]
            row["records"] = len(among)
            whole = read([family], limit, among)
            for side in ("predicted", "measured"):
                got = side == "predicted" or whole
                for q in ("p_out_db", "sdr_db"):
                    mean = float(np.mean(values(side, family, limit, q, among))) if got else None
                    row[f"{side}_{q}"] = mean
                crossings = values(side, family, limit, "n_crossings", among) if got else None
                row[f"{side}_several_crossings"] = int(np.sum(crossings > 1)) if got else None
            mean, se = None, None
            if whole:
                mean, se = bench.mean_and_error(difference(family, limit, among))
            table.append(row | {"difference_db": mean, "se_db": se})
    needed = [e3["verdict"]]
    if main_rate:
        needed += [_met(e1["question_1"]), e2["a"], e2["b"]]
    return {
        "judged": ["E1", "E2", "E3"] if main_rate else ["E3"],
        "tested_limits_db": tested,
        "E1": e1,
        "E2": e2,
        "E3": e3,
        "table": table,
        "met": all(v == echo.PASSED for v in needed),
    }


def judge_both(sweeps: dict, tested: list[str], main_rate: bool = True) -> dict:
    """:func:`judge` with the noise capture at the start of every sweep; ``noise`` holds the same with
    the one at the end, and how far the two differ. Met is what is met with both."""
    result = judge(sweeps, tested, main_rate)
    at_end = {key: s | {"measured": s["measured_end"]} for key, s in sweeps.items()}
    end = judge(at_end, tested, main_rate, second_noise=True)
    floors, powers, compared = [], [], 0
    for (family, record), s in sorted(sweeps.items()):
        where = {"family": family, "record": record}
        second = [r["noise_end"] for r in s["rows"] if r.get("noise_end")]
        compared += len(second) == len(s["rows"])
        floors += [where | {"db": n["change_db"]} for n in second if n["change_db"] is not None]
        for limit, one in s["measured"].items():
            two = s["measured_end"][limit]
            if second and one is not None and two is not None:
                by = two["p_out_db"] - one["p_out_db"]
                powers.append(where | {"limit_db": limit, "db": by})
    largest = [max(v, key=lambda x: abs(x["db"]), default=None) for v in (floors, powers)]
    result["noise"] = {
        "captures_per_sweep": min(len(s["noise"]) for s in sweeps.values()),
        "sweeps_compared": compared,
        "largest_noise_change": largest[0],
        "largest_power_change": largest[1],
        "end": end,
    }
    result["noise"]["changed"] = [
        one[0]
        for one, two in zip(acceptance_rows(result), acceptance_rows(end), strict=True)
        if one[-1] != two[-1]
    ]
    result["met"] = result["met"] and end["met"]
    return result


# ----------------------------------------------------------------------------- text
NUM = tool.number
RUN_TEXT = {"first": "ilk sekiz kayıt", "both": "on altı kayıt"}
GROUP_TEXT = {"three": "üç aile", "six": "altı sinyal"}


def _signed(x, digits=2) -> str:
    return NUM(x, digits, sign=True)


def _wrap(*parts: str) -> list[str]:
    return [*textwrap.wrap(" ".join(parts), 110, break_long_words=False), ""]


def _entry(label: str | None) -> str:
    if label is None:
        return "–"
    family, limit = label.split("@")
    return f"{FAMILY_TEXT[family]}, {limit} dB"


def question_text(e1: dict, decides=True) -> str:
    """The answer to the first question of Section 1, in the words of the plan.

    ``decides``: false for the noise capture at the end, which orders no repetition."""
    if e1["question_1"]:
        return "evet"
    if e1["advantage"] == "repeat":
        if not decides:
            return "henüz yok; E1a bu kayıtla “tekrar” veriyor"
        return "henüz yok; E1a tekrar istiyor (ikinci sekiz sinyal: `plan --second-run`)"
    if e1["advantage"] == "undecided":
        return "yok; E1a belirsiz, üçüncü koşu yapılmaz"
    if e1["advantage"] == "supported":
        return "üstünlük var, ama modelin dediği kadar değil"
    if e1["agrees"]:
        return "model doğru öngörüyor, ama bu yükselteçte üstünlük küçük"
    return "hayır; E1a da E1b de tutmuyor"


def acceptance_rows(result: dict) -> list[list[str]]:
    text, rows = tool.VERDICT_TEXT, []
    main = "E1" in result["judged"]
    e1, e2, e3 = (result[k] for k in ("E1", "E2", "E3"))
    if main:
        low, high = (e1["mean_db"] + k * e1["se_db"] for k in (-2.0, 2.0))
        found = f"{NUM(e1['mean_db'])} ± {NUM(e1['se_db'])} dB; aralık {NUM(low)} … {NUM(high)} dB"
        needed = "alt uç ≥ 1,5 dB: destekleniyor; üst uç < 1,0 dB: çürütüldü"
        rows.append(["E1a, oran", found, needed, ADVANTAGE_TEXT[e1["advantage"]]])
        found = f"{_signed(e1['minus_predicted_db'])} dB (öngörü {NUM(e1['predicted_db'])} dB)"
        verdict = text[_met(e1["agrees"])]
        rows.append(["E1b, ölçülen − öngörülen oran", found, "en çok ±0,3 dB", verdict])
        for run, r in e2["readings"].items():
            note = f" ({RUN_TEXT[run]})" if len(e2["readings"]) > 1 else ""
            a, b = r["a"], r["b"]
            found = f"{_signed(a['mean_db'])} ± {NUM(a['se_db'])} dB; öngörüden farkı "
            found += f"{_signed(a['minus_predicted_db'])} dB"
            verdict = text[_met(a["agrees"])]
            rows.append([f"E2a, kırpma −6 dB − sabit zarf{note}", found, "en çok ±0,2 dB", verdict])
            found = f"ortalama − 2·SE = {_signed(a['mean_db'] - 2.0 * a['se_db'])} dB"
            verdict = "yazılabilir" if a["at_least_ce"] else "yazılamaz"
            name = f"“Kırpma en az sabit zarf kadar güç verir” cümlesi{note}"
            rows.append([name, found, "≥ 0", verdict])
            found = f"{NUM(b['mean_db'], 1)} ± {NUM(b['se_db'], 1)} dB"
            name = f"E2b, zincir denetimi: SDR, sabit zarf − kırpma{note}"
            rows.append([name, found, "≥ 10 dB", text[_met(b["passed"])]])
    for r in e3["readings"]:
        note = GROUP_TEXT[r["families"]]
        if len(e2["readings"]) > 1:
            note += f", {RUN_TEXT[r['run']]}"
        found = f"{NUM(r['largest_db'])} dB ({_entry(r['where'])})"
        if r["missing"]:
            found += "; ölçülmedi: " + "; ".join(_entry(k) for k in r["missing"])
        name = f"E3, en büyük ortalama fark ({note})"
        rows.append([name, found, "≤ 0,2 dB", text[r["verdict"]]])
    return rows


def rows_of_both(result: dict) -> list[list[str]]:
    """The acceptance rows; one whose verdict hangs on the choice of the noise capture has none."""
    out = []
    pairs = zip(acceptance_rows(result), acceptance_rows(result["noise"]["end"]), strict=True)
    for (*row, verdict), (*_, other) in pairs:
        if other != verdict:
            verdict = f"**belirsiz** (gürültü kaydı başta: {verdict}; sonda: {other})"
        out.append([*row, verdict])
    return out


def noise_text(noise: dict, sweeps: int) -> list[str]:
    """What the two noise captures of a sweep change; empty if no sweep has a second one."""
    if not noise["sweeps_compared"]:
        return []

    def most(found) -> str:
        if found is None:
            return "–"
        limit = f", {found['limit_db']} dB sınırı" if "limit_db" in found else ""
        where = f"{FAMILY_TEXT[found['family']]}, kayıt {found['record']}{limit}"
        return f"{_signed(found['db'])} dB ({where})"

    changed = "; ".join(noise["changed"])
    return _wrap(
        "**Gürültü kayıtları (verici kapalı).** Hükümler ve sayılar süpürmenin başındaki kayıtla",
        "hesaplandı; E6 da onu okur. Aynı hesap sondaki kayıtla yinelendi",
        f"({noise['sweeps_compared']} / {sweeps} süpürme). Gürültü gücündeki en büyük değişim, sonda eksi başta:",
        f"{most(noise['largest_noise_change'])}. Okunan izinli güçte en büyük değişim:",
        f"{most(noise['largest_power_change'])}. Bu iki değişim için eşik yoktur.",
        f"**Sonucu kayda göre değişen satırlar: {changed}. Bunlar “belirsiz” yazıldı; kabul ölçütü sağlanmış "
        "sayılmaz.**"
        if changed
        else "Hiçbir satırın sonucu değişmiyor.",
    )


def extra_rate_text(verdicts: list[str]) -> str:
    """The proposal of Section 0.1 for the one extra rate, which follows from E3 at the main rate: known
    as soon as every reading of E3 gives the same rate, also if their verdicts differ."""
    rates = {"40 MS/s (açılmazsa 30 MS/s)" if v == echo.PASSED else "5 MS/s" for v in verdicts}
    return rates.pop() if len(rates) == 1 else "E3'ün okuması seçilmeden belli değil"


def not_read_notes(result: dict) -> list[str]:
    """One line per sweep that gives no value at the 30 dB limit."""
    out = []
    for s in result["signals"]:
        end = {k: v for k, v in s["not_read_end"].items() if k not in s["not_read"]}
        for limit, kind in (*s["not_read"].items(), *end.items()):
            use = "Bu kaydı içeren okumada E3'e hüküm verilmez"
            if limit not in result["tested_limits_db"]:
                use = "Satır betimleyicidir, hükümleri etkilemez"
            where = f"{FAMILY_TEXT[s['family']]}, kayıt {s['record']}, {limit} dB sınırı"
            where += " sondaki gürültü kaydıyla" if limit in end else ""
            out.append(f"{where} okunamadı: {NOT_READ[kind][1]}. {use}.")
    return out


def report(result: dict) -> str:
    code, bench_info, radio = result["code"], result["bench"], result["radio_alone"]
    e1, e2, e3 = (result[k] for k in ("E1", "E2", "E3"))
    noise, end = result["noise"], result["noise"]["end"]
    main = "E1" in result["judged"]
    lines = ["# Adım 4 ve 5: süpürmeler, E1–E3", ""]
    lines += _wrap(
        "`scripts/c3_bench_report.py report` ile üretildi. Ölçütler: `docs/c3/EXPERIMENT_PLAN.md`,",
        f"Bölüm 2. Kod: `{code['commit']}`{' (işlenmemiş değişiklik var)' if code['modified'] else ''}.",
    )
    if bench_info["simulated"]:
        lines += _wrap("**Benzetilmiş kayıt. Bu bir ölçüm değildir.**")
    if result["provisional"]:
        lines += _wrap(
            f"**Geçici sonuç.** Sinyaller {result['n_symbols']} sembol ya da Adım 1'in dosyası geçici;",
            "planın uzunluğu bu değil. Aşağıdaki hükümler kullanılmaz.",
        )
    lines += _wrap(
        f"{bench_info['captures']} kayıt, {bench_info['sweeps']} süpürme, aile başına",
        f"{result['records']} sinyal. Örnekleme hızı {NUM(bench_info['rate_hz'] / 1e6, 1)} MS/s, kanal",
        f"genişliği {NUM(bench_info['channel_hz'] / 1e6)} MHz. Merkez frekansı",
        f"{NUM(bench_info['freq_hz'] / 1e6, 1)} MHz. Radyo: {bench_info['radio']}; yükselteç:",
        f"{bench_info['amplifier']}. Verici kazancı {NUM(bench_info['tx_gain_db'])} dB.",
    )
    tested = "24 ve 30 dB" if "30" in result["tested_limits_db"] else "yalnızca 24 dB"
    lines += _wrap(
        f"Radyonun tek başına sızıntı oranı en az {NUM(radio['aclr_db'], 1)} dB (Adım 1). Sınanan",
        f"sınırlar: {tested}."
        + ("" if "30" in result["tested_limits_db"] else " 30 dB satırları betimleyicidir."),
        f"Adım 1 bu oranı tam ölçeğe göre {NUM(radio['highest_level_dbfs'])} dB'ye kadar ölçtü; süpürmelerden",
        f"değer okunan en yüksek seviye {NUM(radio['highest_read_dbfs'])} dB.",
        "" if radio["met"] else "**Adım 1'in koşullarından biri sağlanmamış ya da hükümsüz.**",
    )
    peak, (least, most) = result["received_peak"], steps.PEAK_DBFS
    lines += _wrap(
        f"Alıcıdaki tepe seviye: tam ölçeğe göre {NUM(peak['lowest_dbfs'], 1)} …",
        f"{NUM(peak['highest_dbfs'], 1)} dB.",
        f"**{len(peak['outside'])} kayıtta tepe, Adım 1'in {NUM(least, 0)} … {NUM(most, 0)} dB'lik penceresinin "
        "dışında. Zayıf kayıtta alıcının gürültüsü, güçlü kayıtta alıcının sıkışması sızıntıyı "
        "ve SDR'yi değiştirir; tutmayan bir ölçüt için önce buna bakılır.**"
        if peak["outside"]
        else "",
    )
    lines += noise_text(noise, bench_info["sweeps"])
    lines += ["## Kabul satırları", ""]
    if not main:
        lines += _wrap("Ek hızda yalnızca E3'e hüküm verilir (Bölüm 6, Adım 5).")
    lines += [tool.table(["Ölçüt", "Bulunan", "Gereken", "Sonuç"], rows_of_both(result)), ""]
    if main:
        answer, other = question_text(e1), question_text(end["E1"])
        if other != answer:
            other = question_text(end["E1"], decides=False)
            answer = f"belirsiz; gürültü kaydı başta: “{answer}”, sonda: “{other}”"
        again = [e["advantage"] == "repeat" for e in (e1, end["E1"])]
        lines += _wrap(
            f"**Bölüm 1'deki birinci sorunun yanıtı:** {answer}.",
            "Tekrar gerekip gerekmediğine yalnızca baştaki gürültü kaydı karar verir; "
            f"burada tekrar {'yapılır' if again[0] else 'yapılmaz'}."
            if again[0] != again[1]
            else "",
        )
        if "first_run" in e1:
            b = e1["first_run"]
            lines += _wrap(
                f"İlk sekiz çift: {NUM(b['mean_db'])} ± {NUM(b['se_db'])} dB, tekrar. E1'in hükmü on altı",
                "çiftin tamamındandır.",
            )
        if e2["b"] != echo.PASSED or end["E2"]["b"] != echo.PASSED:
            lines += _wrap(
                "E2b tutmuyor ya da iki okuması ayrılıyor: SDR farkından yükselteç hakkında bir şey",
                "söylenmez; önce zincirdeki yankı ve hatalar aranır.",
            )
    lines += _wrap(
        f"E3: **{tool.VERDICT_TEXT[one_verdict([e3['verdict'], end['E3']['verdict']])]}**. Plan “bütün aileler” ile kuru provadaki üç aileyi",
        "mi, Adım 4'ün altı sinyalini mi kastettiğini söylemez"
        + (
            "; tekrardan sonra E2 ve E3'ün hangi kayıtlarla hesaplanacağını da söylemez"
            if len(e2["readings"]) > 1
            else ""
        )
        + ". Okumalar farklı sonuç verirse “belirsiz” yazılır.",
    )
    if main:
        rate, other = (
            extra_rate_text([r["verdict"] for r in e["readings"]]) for e in (e3, end["E3"])
        )
        if rate != other:
            rate = "iki gürültü kaydı ayrı sonuç veriyor, hız belli değil"
        again = any(set(s["not_read"]) & set(result["tested_limits_db"]) for s in result["signals"])
        lines += _wrap(
            f"Ek örnekleme hızı, Bölüm 0.1'deki öneriye göre: {rate}.",
            "Okunamayan süpürme yinelenirse hız yeni hükümle seçilir." if again else "",
        )
    low = e1["at_30_db"]
    lines += ["## Betimleyici satırlar", ""]
    if not main:
        lines += _wrap(
            f"24 dB sınırında oran: {NUM(e1['mean_db'])} ± {NUM(e1['se_db'])} dB (öngörü",
            f"{NUM(e1['predicted_db'])} dB).",
        )
    far = low["minus_predicted_db"]
    if low["mean_db"] is None:
        lines += _wrap("30 dB sınırında oran: –; okunamayan süpürmeler en altta yazılıdır.")
    else:
        lines += _wrap(
            f"30 dB sınırında oran: {NUM(low['mean_db'])} ± {NUM(low['se_db'])} dB; hüküm verilmez.",
            "Radyo 40 dB'yi vermediği için öngörüyle karşılaştırılmadı."
            if far is None
            else f"Ölçülen − öngörülen: {_signed(far)} dB (öngörü {NUM(low['predicted_db'])} dB).",
        )
    rows = []
    for t in result["table"]:
        several = [t[f"{side}_several_crossings"] for side in ("measured", "predicted")]
        row = [FAMILY_TEXT[t["family"]], t["limit_db"] + ("" if t["tested"] else " (betimleyici)")]
        row += [f"{NUM(t[f'{side}_p_out_db'])}" for side in ("predicted", "measured")]
        row.append(f"{_signed(t['difference_db'])} ± {NUM(t['se_db'])}")
        row.append(" / ".join(NUM(t[f"{s}_sdr_db"], 1) for s in ("predicted", "measured")))
        marked = " / ".join("–" if n is None else str(n) for n in several)
        single = "–" if None in several else "tek"
        row.append(f"**birden çok** ({marked})" if any(several) else single)
        rows.append(row)
    head = ["Sinyal", "Sınır [dB]", "Öngörülen güç [dB]", "Ölçülen güç [dB]"]
    head += ["Öngörü − ölçüm ± SE [dB]", "Bant içi SDR, öngörü / ölçüm [dB]", "Kesişim"]
    lines += [tool.table(head, rows), ""]
    lines += _wrap(
        "Güçler verici dönüştürücüsünün tam ölçeğine göredir ve pilotun gördüğü kazançla girişe",
        "indirgenmiştir. Bant içi SDR'ye hüküm verilmez (Bölüm 2, E3). Kesişim: sızıntı eğrisi sınırı",
        "birden çok kez keserse en düşük seviyedeki alınır; parantezde böyle ölçülen / öngörülen",
        "süpürme sayısı.",
    )
    notes = [
        *not_read_notes(result),
        f"Eğri ({result['curve_file']}) ve Adım 1'in dosyası ({result['radio_file']}) örnekleme hızını "
        "taşımaz; süpürmelerle aynı hızda ölçüldükleri denetlenmedi.",
    ]
    if noise["captures_per_sweep"] < 2:
        notes.append(
            "En az bir süpürmede tek gürültü kaydı var ya da ikincisi birincinin aynısı; plan başta ve "
            "sonda birer kayıt ister (Adım 4)."
        )
    if not result["compared_with_prediction_file"]:
        notes.append(
            "E6'nın öngörü dosyası verilmedi (ek hız); eğrinin bu yükseltece ait olduğu denetlenmedi."
        )
    absent = [FAMILY_TEXT[f] for f in FAMILIES if f not in {t["family"] for t in result["table"]}]
    if absent:
        notes.append(f"Kaydı olmayan sinyaller: {', '.join(absent)}.")
    lines += ["## Denetlenmeyen ya da eksik olanlar", ""]
    return "\n".join([*lines, *(f"- {n}" for n in notes), ""])


# ----------------------------------------------------------------------------- report
def run_report(args) -> dict:
    settings = tool.SETTINGS | {"n_symbols": args.symbols}
    curve, curve_gain = read_curve(args.curve)
    step1 = read_json(args.radio)
    prediction = None if args.prediction is None else read_json(args.prediction)
    sweeps, common, bad = read_sweeps(args.captures, settings)
    total = len(list(args.captures.glob("*.npz")))
    bad += missing_signals(sweeps, args.without_other_clips) + same_seeds(sweeps)
    refused, absent = evaluate(sweeps, curve)
    bad += refused
    if prediction is not None:
        try:
            check_prediction(prediction, curve, settings)
        except Refused as err:
            bad.append(str(err))
        for (family, record), sweep in sorted(sweeps.items()):
            known = prediction.get("signals", {}).get(family, [])
            if record < len(known) and list(known[record]["seed"]) != sweep["seed"]:
                bad.append(f"{family}, record {record}: not the signal of the prediction file")
    rate = common.get("rate_hz")
    if rate is not None and not any(math.isclose(rate, r, rel_tol=1e-6) for r in RATES):
        bad.append(f"{rate:g} samples/s is not a sampling rate of the plan")
    main_rate = rate is not None and math.isclose(rate, MAIN_RATE, rel_tol=1e-6)
    if main_rate and prediction is None:
        bad.append(
            "--prediction is missing: at the main rate the prediction file of E6 exists before the first "
            "sweep, and it alone shows that the curve belongs to these sweeps"
        )
    radio = None
    if "tx_gain_db" in common:
        gain = common["tx_gain_db"]
        if abs(gain - curve_gain) > tool.SAME_SETTING_DB:
            bad.append(
                f"the curve was measured at a transmit gain of {curve_gain} dB, not {gain} dB"
            )
        try:
            radio, more = radio_limits(step1, gain, sweeps)
        except Refused as err:
            more = [str(err)]
        bad += more
    for (family, record), sweep in sorted(sweeps.items()):
        rule = cap.signal_seed(settings, family, record)
        if family not in tool.FAMILIES and sweep["seed"] != rule:
            bad.append(f"{family}, record {record}: not the seed of the rule of the sweeps")
    if bad:
        bad += [f"{text} (alone, this would not stop the report)" for text in absent]
        raise Refused(f"{total} captures read, nothing is evaluated\n  " + "\n  ".join(bad))

    wave = sweeps["gaussian", 0]["wave"]
    channel = rate / wave.sps * (1.0 + wave.rolloff) / wave.occupancy
    own = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]
    result = {
        "code": tool.code_version() | {"script": own},
        "n_symbols": args.symbols,
        "provisional": args.symbols != tool.SETTINGS["n_symbols"] or radio["provisional"],
        "bench": common | {"captures": total, "sweeps": len(sweeps), "channel_hz": channel},
        "radio_alone": radio,
        "received_peak": received_peaks(sweeps),
        "curve_file": args.curve.name,
        "radio_file": args.radio.name,
        "compared_with_prediction_file": prediction is not None,
        "records": max(r for _, r in sweeps) + 1,
    }
    result |= judge_both(sweeps, radio["tested"], main_rate)
    kept = ("seed", "rows", "predicted", "measured", "not_read", "measured_end", "not_read_end")
    result["signals"] = [
        {"family": f, "record": r} | {k: s[k] for k in kept} for (f, r), s in sorted(sweeps.items())
    ]
    return result


def print_verdicts(result: dict) -> None:
    """In plain ASCII: a console of Windows need not show the characters of the report."""
    e1, e2, e3 = (result[k] for k in ("E1", "E2", "E3"))
    if "E1" in result["judged"]:
        print(f"E1a: {e1['advantage']} ({e1['mean_db']:.2f} +/- {e1['se_db']:.2f} dB)")
        print(f"E1b: {_met(e1['agrees'])} ({e1['minus_predicted_db']:+.2f} dB)")
        print(f"E2a: {e2['a']}; 'clipping gives at least the power': {e2['at_least_ce']}")
        print(f"E2b: {e2['b']}")
    for r in e3["readings"]:
        largest = "-" if r["largest_db"] is None else f"{r['largest_db']:.2f} dB, {r['where']}"
        print(f"E3, {r['families']} families, {r['run']} run(s): {r['verdict']} ({largest})")
    print(f"E3: {e3['verdict']}")
    changed = len(result["noise"]["changed"])
    if changed:
        print(
            f"{changed} rows give another verdict with the noise capture at the end of the sweeps: "
            "undetermined, see SWEEP.md"
        )
    for s in result["signals"]:
        for limit, kind in s["not_read"].items():
            print(
                f"no value: {s['family']}, record {s['record']}: {NOT_READ[kind][0].format(limit)}"
            )
    peak = result["received_peak"]
    if peak["outside"]:
        least, most = steps.PEAK_DBFS
        print(
            f"{len(peak['outside'])} captures peak outside {least:g} to {most:g} dB full scale at the "
            f"receiver ({peak['lowest_dbfs']:.1f} to {peak['highest_dbfs']:.1f} dB)"
        )


OUTPUTS = ("sweep.json", "SWEEP.md")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan", help="list of the captures of Step 4 for c3_bench_capture.py run")
    p.add_argument("--curve", type=Path, required=True, help="curve.npz of Step 3")
    which = p.add_mutually_exclusive_group(required=True)
    which.add_argument("--prediction", type=Path, help="prediction file of E6")
    which.add_argument("--extra-rate", action="store_true", help="Step 5, at another sampling rate")
    p.add_argument("--rx-gain", type=float, required=True)
    p.add_argument("--second-run", action="store_true", help="records 8 to 15, if E1a says so")
    text = "this sweep alone, e.g. ce:3; may be given more than once"
    p.add_argument(
        "--only", type=one_sweep, action="append", default=[], metavar="FAMILY:RECORD", help=text
    )
    for way in ("down", "up"):
        text = f"dB added to the window {way}wards; the plan extends by 2 dB if a limit is missed"
        p.add_argument(f"--extend-{way}", type=extension, default=0.0, metavar="DB", help=text)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--symbols", type=int, default=tool.SETTINGS["n_symbols"])
    p = sub.add_parser("report", help="rows of E1, E2 and E3 from the captures of one rate")
    p.add_argument("--captures", type=Path, required=True)
    p.add_argument("--curve", type=Path, required=True, help="curve.npz of Step 3, same rate")
    p.add_argument("--radio", type=Path, required=True, help="step1.json of Step 1")
    p.add_argument("--prediction", type=Path, help="prediction file of E6; required at 20 MS/s")
    p.add_argument("--without-other-clips", action="store_true")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--symbols", type=int, default=tool.SETTINGS["n_symbols"])
    args = parser.parse_args(argv)
    try:
        if args.command == "plan":
            if args.extra_rate and args.second_run:
                parser.error("only E1a at the main rate is ever repeated")
            return run_plan(args)
        existing = [name for name in OUTPUTS if (args.out / name).exists()]
        if existing:
            parser.error(f"{args.out} already holds {', '.join(existing)}; nothing is replaced")
        result = run_report(args)
        text = report(result)
        files = {"sweep.json": tool._json(result).encode(), "SWEEP.md": text.encode()}
        steps.write_new(args.out, files)
    except (ValueError, OSError) as err:
        print(f"stopped: {err}")
        return 2
    print_verdicts(result)
    print(f"wrote {', '.join(files)} to {args.out}")
    if result["provisional"]:
        print("provisional: the signals are not as long as the plan has them")
    return 0 if result["met"] and not result["provisional"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
