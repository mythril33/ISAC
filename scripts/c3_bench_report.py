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
only. NOT IN THE LIST: the clipping levels -3, 0 and +3 dB. ``c3_bench_capture.py`` refuses them, because
it takes the families of ``c3_echo.FAMILIES``, which are those of E6.

``report`` reads one folder of captures of one sampling rate and writes ``sweep.json`` and ``SWEEP.md``.
At the main rate (20 MS/s) E1, E2 and E3 are judged, at another rate E3 alone (Step 5). A capture is the
``.npz`` and the ``.json`` of ``c3_bench_capture.py``. All six signals of Step 4 are needed;
``--without-other-clips`` writes the report without the three clipping levels named above. Records 0 to 7
are the first run, 0 to 15 both runs.

Where the plan can be read in two ways the report gives both results, and "belirsiz" (undetermined) if
they differ:

- E3 "all families": the three of the dry run (Gaussian, constant envelope, clipping -6 dB), or all six
  signals of Step 4;
- E2 and E3 after a repetition: the first eight records, or all sixteen.

If a capture or a sweep is refused, or a signal is missing, the command names every refusal with its
reason and writes nothing. Existing files are never replaced. Exit code: 0, every criterion judged here is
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
OTHER_CLIPS = {"clip-3": -3.0, "clip+0": 0.0, "clip+3": 3.0}
FAMILIES = tool.FAMILIES | {name: ("gaussian", clip) for name, clip in OTHER_CLIPS.items()}
FAMILY_TEXT = tool.FAMILY_TEXT | {
    "clip-3": "Kırpma −3 dB",
    "clip+0": "Kırpma 0 dB",
    "clip+3": "Kırpma +3 dB",
}
LIMITS = {f"{limit:.0f}": limit for limit in sorted(steps.RADIO_ACLR_DB)}  # "24" and "30"
N_RECORDS = tool.SETTINGS["n_records"]
FRAMES = 5  # frames of every capture (Step 4)
MAIN_RATE = 20e6
RATES = (5e6, 10e6, 20e6, 30e6, 40e6)  # Section 3
EDGE_DB = 0.01  # rounding of a planned level

ADVANTAGE_TEXT = {
    "supported": "destekleniyor",
    "refuted": "çürütüldü",
    "partial": "kısmi: üstünlük beklenenden küçük",
    "repeat": "tekrar",
    "undecided": "belirsiz",
}


# ----------------------------------------------------------------------------- inputs
def signal(settings: dict, family: str, seed) -> bench.ProbeWave:
    """``c3_echo.signal`` for all six signals of Step 4."""
    kind, clip = FAMILIES[family]
    rng = np.random.default_rng(list(seed))
    occupancy = settings["occupancy"]
    return bench.probe_wave(kind, settings["n_symbols"], rng, clip_db=clip, occupancy=occupancy)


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


def planned_levels(prediction: dict, wave: bench.ProbeWave) -> np.ndarray:
    """Levels of the sweep that covers both limits (Step 4), below the peak rule of a buffer."""
    levels = bench.sweep_levels(prediction["30"]["drive_db"], prediction["24"]["drive_db"])
    return levels[levels + wave.papr_db < bench.MAX_PEAK_DBFS]


# ----------------------------------------------------------------------------- plan of Step 4
def make_plan(curve, tx_gain, rx_gain, settings, prediction=None, second_run=False) -> list[dict]:
    """Entries for ``c3_bench_capture.py run``, for the families that it can play."""
    if settings["pilot_dbfs"] != tool.SETTINGS["pilot_dbfs"]:
        raise Refused(f"c3_bench_capture.py plays the pilot at {tool.SETTINGS['pilot_dbfs']} dB")
    entries = []
    for record in range(N_RECORDS, 2 * N_RECORDS) if second_run else range(N_RECORDS):
        for family in playable():
            seed = tool.signal_seed(settings, FAMILIES[family][0], record)
            if prediction is not None and family in prediction["signals"]:
                signals = prediction["signals"][family]
                if record >= len(signals):
                    raise Refused(f"the prediction file has no record {record} of {family}")
                seed = [int(v) for v in signals[record]["seed"]]
            wave = signal(settings, family, seed)
            for level in planned_levels(predicted(curve, wave), wave):
                values = (family, record, seed, settings["n_symbols"], float(level))
                values += (float(tx_gain), float(rx_gain), FRAMES, 1)
                entries.append(dict(zip(cap.ENTRY_FIELDS, values, strict=True)))
    return cap.checked_plan(entries)


def playable() -> list[str]:
    return [family for family in FAMILIES if family in tool.FAMILIES]


def run_plan(args) -> int:
    settings = tool.SETTINGS | {"n_symbols": args.symbols}
    curve, tx_gain = read_curve(args.curve)
    prediction = None
    if args.prediction is not None:
        prediction = read_json(args.prediction)
        check_prediction(prediction, curve, settings)
    entries = make_plan(curve, tx_gain, args.rx_gain, settings, prediction, args.second_run)
    cap.write_json(args.out, entries)
    sweeps = len({(e["family"], e["record"]) for e in entries})
    print(f"wrote {args.out}: {len(entries)} captures, {sweeps} sweeps")
    left_out = [f for f in FAMILIES if f not in playable()]
    if left_out:
        print(f"not in the list: {', '.join(left_out)}; c3_bench_capture.py refuses these families")
    print("c3_bench_capture.py records one noise capture per run; the plan wants two per sweep")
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
    """One level of a sweep; a damaged or overloaded capture raises."""
    fr = tool._frame(settings, wave, c)  # stops if another signal was played
    if c["capture"].size < FRAMES * fr.buffer.size:
        raise Refused(f"fewer than {FRAMES} frames")
    tool.check_samples(c["capture"], c["noise"], fr)
    got = bench.measure_frame(c["capture"], fr, wave, c["noise"], c["full_scale"])
    keep = ("p_out_db", "aclr_db", "sdr_db", "pilot_gain_db", "floor_clamped", "peak_dbfs")
    return {"level_dbfs": c["level_dbfs"]} | {k: got[k] for k in keep}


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
            c = steps.load(path, steps.STEP1_FIELDS)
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
            sweep["noise"].add(hashlib.sha256(c["noise"].tobytes()).digest())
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
    """Measured value at one limit; refuses a sweep whose levels do not enclose the limit."""
    limit = LIMITS[name]
    if rows[0]["aclr_db"] < limit:
        raise Refused(
            f"misses the {name} dB limit already at its lowest level: "
            "extend the window by 2 dB downwards and repeat the sweep"
        )
    got = bench.permitted_from_sweep(rows, limit)
    if got["censored"]:
        raise Refused(
            f"still meets the {name} dB limit at its highest level: "
            "extend the window by 2 dB upwards, as far as the peak rule allows, and repeat the sweep"
        )
    above = int(np.searchsorted([r["level_dbfs"] for r in rows], got["level_db"], side="left"))
    if any(r["floor_clamped"] for r in rows[max(above - 1, 0) : above + 1]):
        raise Refused(f"the noise floor covers an adjacent channel at the {name} dB limit")
    return got


def evaluate(sweeps: dict, curve) -> list[str]:
    """Adds ``predicted`` and ``measured`` to every sweep; returns the refusals."""
    bad = []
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
        sweep["measured"] = {}
        # an unfinished sweep is not also blamed for the limit that it did not reach
        for name in LIMITS if not why else ():
            try:
                sweep["measured"][name] = permitted(rows, name)
            except Refused as err:
                why.append(str(err))
        bad += [f"{family}, record {record}: {text}" for text in why]
    return bad


def radio_limits(step1: dict, tx_gain_db: float, highest_dbfs: float) -> tuple[dict, list[str]]:
    """Which limits the radio alone allows to test (Section 2: 10 dB better than the limit).

    Read from ``step1.json``. The condition belongs to every level in use; it is not shown if the
    highest Gaussian level of the sweeps lies more than one step above those of Step 1."""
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
    covered = top is not None and highest_dbfs <= top + tool.MAX_STEP_DB
    info["tested"] = [n for n, v in verdicts.items() if v == echo.PASSED and covered]
    if verdicts["24"] != echo.PASSED:
        bad.append(
            f"the radio alone does not meet the condition of the 24 dB limit: {leak['aclr_db']} dB, "
            f"at least {steps.RADIO_ACLR_DB[24.0]:.0f} dB"
        )
    elif not covered:
        bad.append(
            f"Step 1 measured the leakage of the radio up to {top} dB full scale, the Gaussian "
            f"sweeps go up to {highest_dbfs:.2f} dB: the condition of the limits is not shown there"
        )
    return info, bad


# ----------------------------------------------------------------------------- criteria
def one_verdict(verdicts: list[str]) -> str:
    """Verdict of a criterion that can be read in more than one way."""
    return verdicts[0] if len(set(verdicts)) == 1 else echo.UNDETERMINED


def _met(ok: bool) -> str:
    return echo.PASSED if ok else echo.FAILED


def judge(sweeps: dict, tested: list[str], main_rate: bool = True) -> dict:
    """The rows of E1, E2 and E3 from ``measured`` and ``predicted`` of every sweep.

    ``tested`` names the limits that the radio allows to test; the others stay descriptive."""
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
        if before["advantage"] != "repeat":
            raise Refused(
                f"sixteen records, but the first eight already give '{before['advantage']}'; the plan "
                "repeats only after 'repeat': evaluate the records 0 to 7 alone"
            )
        e1["first_run"] = before
    low = ratio("30", last)
    e1["at_30_db"] = {k: low[k] for k in ("mean_db", "se_db", "predicted_db", "pairs_db")}
    e1["at_30_db"]["minus_predicted_db"] = low["minus_predicted_db"] if "30" in tested else None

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
    read = list(e2["readings"].values())
    e2["a"] = one_verdict([_met(r["a"]["agrees"]) for r in read])
    e2["at_least_ce"] = one_verdict([_met(r["a"]["at_least_ce"]) for r in read])
    e2["b"] = one_verdict([_met(r["b"]["passed"]) for r in read])

    # ---- E3
    def difference(family, limit, among, quantity="p_out_db"):
        one, two = (values(s, family, limit, quantity, among) for s in ("predicted", "measured"))
        return one - two

    e3 = {"readings": []}
    for run, among in runs.items():
        for group, families in (("three", ACCEPTANCE), ("six", tuple(FAMILIES))):
            means = {
                f"{f}@{limit}": float(np.mean(difference(f, limit, among)))
                if f in present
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
            for side in ("predicted", "measured"):
                for q in ("p_out_db", "sdr_db"):
                    row[f"{side}_{q}"] = float(np.mean(values(side, family, limit, q, among)))
                crossings = values(side, family, limit, "n_crossings", among)
                row[f"{side}_several_crossings"] = int(np.sum(crossings > 1))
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


def question_text(e1: dict) -> str:
    """The answer to the first question of Section 1, in the words of the plan."""
    if e1["question_1"]:
        return "evet"
    if e1["advantage"] == "repeat":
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


def extra_rate_text(verdict: str) -> str:
    """The proposal of Section 0.1 for the one extra rate, which follows from E3 at the main rate."""
    if verdict == echo.PASSED:
        return "40 MS/s (açılmazsa 30 MS/s)"
    if verdict == echo.UNDETERMINED:
        return "E3'ün okuması seçilmeden belli değil"
    return "5 MS/s"


def report(result: dict) -> str:
    code, bench_info, radio = result["code"], result["bench"], result["radio_alone"]
    e1, e2, e3 = (result[k] for k in ("E1", "E2", "E3"))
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
        "" if radio["met"] else "**Adım 1'in koşullarından biri sağlanmamış ya da hükümsüz.**",
    )
    lines += ["## Kabul satırları", ""]
    if not main:
        lines += _wrap("Ek hızda yalnızca E3'e hüküm verilir (Bölüm 6, Adım 5).")
    lines += [tool.table(["Ölçüt", "Bulunan", "Gereken", "Sonuç"], acceptance_rows(result)), ""]
    if main:
        lines += _wrap(f"**Bölüm 1'deki birinci sorunun yanıtı:** {question_text(e1)}.")
        if "first_run" in e1:
            b = e1["first_run"]
            lines += _wrap(
                f"İlk sekiz çift: {NUM(b['mean_db'])} ± {NUM(b['se_db'])} dB, tekrar. E1'in hükmü on altı",
                "çiftin tamamındandır.",
            )
        if e2["b"] != echo.PASSED:
            lines += _wrap(
                "E2b tutmuyor ya da iki okuması ayrılıyor: SDR farkından yükselteç hakkında bir şey",
                "söylenmez; önce zincirdeki yankı ve hatalar aranır.",
            )
    lines += _wrap(
        f"E3: **{tool.VERDICT_TEXT[e3['verdict']]}**. Plan “bütün aileler” ile kuru provadaki üç aileyi",
        "mi, Adım 4'ün altı sinyalini mi kastettiğini söylemez"
        + (
            "; tekrardan sonra E2 ve E3'ün hangi kayıtlarla hesaplanacağını da söylemez"
            if len(e2["readings"]) > 1
            else ""
        )
        + ". Okumalar farklı sonuç verirse “belirsiz” yazılır.",
    )
    if main:
        lines += _wrap(
            f"Ek örnekleme hızı, Bölüm 0.1'deki öneriye göre: {extra_rate_text(e3['verdict'])}."
        )
    low = e1["at_30_db"]
    lines += ["## Betimleyici satırlar", ""]
    if not main:
        lines += _wrap(
            f"24 dB sınırında oran: {NUM(e1['mean_db'])} ± {NUM(e1['se_db'])} dB (öngörü",
            f"{NUM(e1['predicted_db'])} dB).",
        )
    far = low["minus_predicted_db"]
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
        row.append("tek" if not any(several) else f"**birden çok** ({several[0]} / {several[1]})")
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
        f"Eğri ({result['curve_file']}) örnekleme hızını taşımaz; aynı hızda ölçüldüğü denetlenmedi."
    ]
    if bench_info["noise_captures_per_sweep"] < 2:
        notes.append(
            "Süpürme başına tek gürültü kaydı var; plan başta ve sonda birer kayıt ister (Adım 4)."
        )
    if not result["compared_with_prediction_file"]:
        notes.append("E6'nın öngörü dosyası verilmedi; tohumlar ve eğri onunla karşılaştırılmadı.")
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
    bad += evaluate(sweeps, curve)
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
    radio = None
    if "tx_gain_db" in common:
        gain = common["tx_gain_db"]
        if abs(gain - curve_gain) > tool.SAME_SETTING_DB:
            bad.append(
                f"the curve was measured at a transmit gain of {curve_gain} dB, not {gain} dB"
            )
        levels = [
            r["level_dbfs"] for (f, _), s in sweeps.items() if f == "gaussian" for r in s["rows"]
        ]
        try:
            radio, more = radio_limits(step1, gain, max(levels, default=-math.inf))
        except Refused as err:
            more = [str(err)]
        bad += more
    if bad:
        raise Refused(f"{total} captures read, nothing is evaluated\n  " + "\n  ".join(bad))

    wave = sweeps["gaussian", 0]["wave"]
    channel = rate / wave.sps * (1.0 + wave.rolloff) / wave.occupancy
    main_rate = math.isclose(rate, MAIN_RATE, rel_tol=1e-6)
    own = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]
    result = {
        "code": tool.code_version() | {"script": own},
        "n_symbols": args.symbols,
        "provisional": args.symbols != tool.SETTINGS["n_symbols"] or radio["provisional"],
        "bench": common
        | {"captures": total, "sweeps": len(sweeps), "channel_hz": channel}
        | {"noise_captures_per_sweep": min(len(s["noise"]) for s in sweeps.values())},
        "radio_alone": radio,
        "curve_file": args.curve.name,
        "compared_with_prediction_file": prediction is not None,
        "records": max(r for _, r in sweeps) + 1,
    }
    result |= judge(sweeps, radio["tested"], main_rate)
    kept = ("seed", "rows", "predicted", "measured")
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
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--symbols", type=int, default=tool.SETTINGS["n_symbols"])
    p = sub.add_parser("report", help="rows of E1, E2 and E3 from the captures of one rate")
    p.add_argument("--captures", type=Path, required=True)
    p.add_argument("--curve", type=Path, required=True, help="curve.npz of Step 3, same rate")
    p.add_argument("--radio", type=Path, required=True, help="step1.json of Step 1")
    p.add_argument("--prediction", type=Path, help="prediction file of E6, to be compared")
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
