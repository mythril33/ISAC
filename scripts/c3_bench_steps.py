"""Steps 1 and 3 of the bench measurement: from stored captures to the inputs of ``c3_echo.py``.

    python scripts/c3_bench_steps.py radio --captures bench_data/adim1 --out DIR [--tx-gain-db G]
    python scripts/c3_bench_steps.py curve --captures bench_data/adim3 --out DIR

Rules and thresholds: ``docs/c3/EXPERIMENT_PLAN.md``, Section 6, Steps 1 and 3, and Section 2, E6
("Radyonun payı hangi seviyede okunur?"). No hardware is touched here, and no capture is changed.

``radio`` (Step 1, no amplifier) writes ``STEP1.md``, ``step1.json`` and ``radio.json``, the table
that ``c3_echo.py predict`` reads. That table needs the transmit gain chosen in Step 2
(``--tx-gain-db``) and all of its 42 points. Without them only the report is written, and the
command is run again later into another folder. A capture repeated at the exact setting that
``predict`` asks for is put into the same folder of captures; it becomes one more row. ``curve``
(Step 3) writes ``STEP3.md``, ``step3.json`` and ``curve.npz``.

Existing files are never replaced. If a capture is refused, the command names every refused capture
with its reason and writes nothing: the plan has the cause removed and the capture repeated
(Section 9). Exit code: 0, every condition judged here is met and every file is written; 1, the
report is written, but a condition is not met or has no verdict, ``radio.json`` is missing, or the
signals are shorter than planned; 2, stopped, nothing written.

Files. A capture is an ``.npz`` with the fields of ``c3_echo.py`` and the transmit gain:

    capture       whole frames as received, complex: at least four; Step 1 is read from five
    noise         the same receiver with the transmitter off, at least two frames (Step 1 only);
                  ``noise_end``, the second one of ``c3_bench_capture.py``, is not read here
    buffer        the frame as played, full scale 1, before or after rounding to the converter
    family        "gaussian", "ce" or "clip-6"; Step 3 takes "gaussian" only
    record        number of the signal
    seed          seed of the signal, as ``c3_echo.signal`` takes it
    level_dbfs    mean level of the signal, dB relative to the full scale of the transmitter
    full_scale    largest component the receiver can deliver, in units of ``capture``; required
    tx_gain_db    transmit gain of the radio, dB

The signal is generated again from ``family`` and ``seed`` and must be the one in ``buffer``. Which
captures serve which purpose follows from the fields: Gaussian ones give the leakage ratio and the
gain curve of the radio, constant-envelope ones the table of the unexplained share, and ten or more
captures of one signal at one setting the repeatability.

One curve from eight signals. The aligned payloads, each in units of the gain that its own pilot
sees, are put together and binned once with ``bench.gain_curve``. The gain of a bin is then the
least-squares gain over the samples of all signals: the curve that one signal eight times as long
would give. In terms of ``r``, ``gain``, ``count`` this is the mean weighted with the input energy
``count r^2``, without the error of binning twice. Eight times the samples allow twice the bins
(``CURVE_BINS``) with about four times the samples in each. Rejected:

- the unweighted mean: a bin of 64 samples would count as much as one of 2000;
- weights ``count``: the variance of a gain falls with the input energy, not with the number;
- the eight finished curves put on common bins: their bins end at eight different peaks, so the
  signals enter a common bin with unequal shares and their pilot errors do not average out; each
  curve has also lost its largest amplitudes already to the smallest count;
- the mean of the eight fits: the prediction uses the curve, not the law;
- the best of the eight curves: a choice made after the measurement.
"""

import argparse
import hashlib
import io
import textwrap
import zipfile
import zlib
from pathlib import Path

import c3_echo as tool
import numpy as np

from satisac import bench
from satisac.post import echo

# ---- Step 1; thresholds of the table in Section 6, Step 1
RADIO_ACLR_DB = {24.0: 34.0, 30.0: 40.0}  # limit of the sweeps: least leakage ratio of the radio
PEAK_DBFS = (-20.0, -3.0)  # peak at the receiver, 3 to 20 dB below full scale
N_REPEAT = 10  # captures of one signal at one setting
MAX_POWER_SPREAD_DB = 0.05
# table of the unexplained share (Section 2, E6): 6 transmit gains 2 dB apart, 7 digital levels
TABLE_GAINS = 6
TABLE_GAIN_STEP_DB = 2.0
TABLE_LEVELS_DBFS = np.arange(-17.0, -10.5, 1.0)
SATURATION_DBFS = -16.0  # planned digital level of the saturation (Section 4.4)
# ---- Step 3 (Section 6, Step 3)
CURVE_SYMBOLS = 8192
CURVE_SIGNALS = 8
CURVE_FRAMES = 4
CURVE_DRIVE_DB = 1.0  # planned mean drive above saturation; without a tolerance
MAX_S_SPREAD = 0.05  # "the s values of the eight signals agree within 5 %"
CURVE_BINS = 192  # twice the default of ``bench.frame_curve``, see above

SAME = 1e-6  # dB; two settings closer than this are one
STEP3_FIELDS = ("capture", "buffer", "family", "record", "seed", "level_dbfs", "full_scale")
STEP3_FIELDS += ("tx_gain_db",)
STEP1_FIELDS = (*STEP3_FIELDS, "noise")
UNREADABLE = (OSError, EOFError, ValueError, TypeError, zipfile.BadZipFile, zlib.error)


class Refused(ValueError):
    """Captures that cannot be used, or that are not those of the step."""


# ----------------------------------------------------------------------------- captures
def load(path: Path, fields, optional=()) -> dict:
    """The fields of one capture file, checked for what the analysis itself does not notice.
    A field of ``optional`` that the file does not have is left out."""
    try:
        with np.load(path, allow_pickle=False) as c:
            missing = [k for k in fields if k not in c]
            got = {k: c[k] for k in (*fields, *optional) if k in c}
    except UNREADABLE as err:
        raise Refused(f"unreadable ({err})") from err
    if missing:
        raise Refused(f"no field {', '.join(missing)}")
    for key in ("level_dbfs", "full_scale", "tx_gain_db"):
        got[key] = float(got[key])
        if not np.isfinite(got[key]):
            raise Refused(f"{key} is not a number")
    if got["full_scale"] <= 0.0:
        raise Refused("full_scale must be positive")
    for key in ("capture", "noise", "noise_end", "buffer"):
        # a sample that is not a number passes every check of ``satisac.bench``
        if key in got and (got[key].ndim != 1 or not np.all(np.isfinite(got[key]))):
            raise Refused(f"{key} is not a row of finite samples")
    got["family"], got["record"] = str(got["family"]), int(got["record"])
    got["seed"] = [int(v) for v in np.atleast_1d(got["seed"])]
    return got


def measure_all(folder: Path, fields, settings: dict, measure) -> list[dict]:
    """``measure(capture, frame, wave)`` for every file of ``folder``.

    Raises :class:`Refused` with the reasons of all refused files."""
    paths = sorted(folder.glob("*.npz"))
    if not paths:
        raise Refused(f"no captures (*.npz) in {folder}")
    rows, refused, waves, seen = [], [], {}, {}
    for path in paths:
        try:
            c = load(path, fields)
            digest = hashlib.sha256(c["capture"].tobytes()).digest()
            if digest in seen:
                raise Refused(f"the same samples as {seen[digest]}")
            seen[digest] = path.name
            if c["family"] not in tool.FAMILIES:
                raise Refused(f"unknown family {c['family']!r}")
            key = c["family"], tuple(c["seed"])
            if key not in waves:
                waves[key] = tool.signal(settings, *key)
            fr = tool._frame(settings, waves[key], c)  # stops if another signal was played
            row = {k: c[k] for k in ("family", "record", "seed", "level_dbfs", "tx_gain_db")}
            row |= {"file": path.name, "frames": c["capture"].size // fr.buffer.size}
            rows.append(row | measure(c, fr, waves[key]))
        except (ValueError, TypeError) as err:  # damaged, overloaded, or not what it says it is
            refused.append(f"{path.name}: {err}")
    if refused:
        raise Refused(f"{len(refused)} of {len(paths)} captures refused\n  " + "\n  ".join(refused))
    return rows


def _db(x) -> float:
    return float(20.0 * np.log10(np.abs(x)))


def quality(c: dict, fr: bench.Frame) -> dict:
    """What the checks of ``bench.align`` found; they have refused a damaged capture already."""
    a = bench.align(c["capture"], fr.buffer)
    return {"continuity": a.continuity, "drift_samples": a.drift, "cfo": a.cfo}


# ----------------------------------------------------------------------------- Step 1
def measure_radio(c: dict, fr: bench.Frame, wave: bench.ProbeWave) -> dict:
    """Everything that Step 1 reads from one capture of the radio alone."""
    level = bench.measure_frame(c["capture"], fr, wave, c["noise"], c["full_scale"])
    tool.check_samples(c["capture"], c["noise"], fr)
    keep = ("p_out_db", "aclr_db", "sdr_db", "pilot_gain_db", "floor_clamped", "peak_dbfs")
    row = {k: level[k] for k in keep} | quality(c, fr)
    # floor in the whole sampled band against a signal at the planned level of the saturation
    floor = max(float(np.mean(np.abs(c["noise"]) ** 2)), 1e-300)
    row["floor_db"] = 10.0 * np.log10(floor) - row["pilot_gain_db"] - SATURATION_DBFS
    if c["family"] == "ce":
        row["unexplained_db"] = tool.radio_alone_db(c["capture"], fr, wave, c["full_scale"])
    if c["family"] == "gaussian":
        r, gain, count = bench.frame_curve(c["capture"], fr, full_scale=c["full_scale"])
        row["curve"] = {
            "r": r.tolist(),
            "gain": [[g.real, g.imag] for g in gain],
            "count": count.tolist(),
        }
    return row


def around(gains, chosen: float) -> list[float]:
    """The measured gain equal to ``chosen``, or the two next to it; empty outside the gains."""
    gains = np.array(sorted(gains))
    same = gains[np.abs(gains - chosen) <= SAME]
    if same.size:
        return same.tolist()
    low, high = gains[gains < chosen], gains[gains > chosen]
    return [float(low[-1]), float(high[0])] if low.size and high.size else []


def highest(rows: list[dict], tx_gain_db: float) -> dict:
    """The Gaussian capture of one transmit gain with the highest level."""
    at = [r for r in rows if r["family"] == "gaussian" and r["tx_gain_db"] == tx_gain_db]
    return max(at, key=lambda r: r["level_dbfs"])


def judge_leakage(rows: list[dict], tx_gain_db: float | None) -> dict:
    """Leakage ratio of the Gaussian signal, the worst over the levels, per transmit gain. The
    conditions are judged at the chosen gain (at the two measured ones around it), or at all."""
    by_gain = {}
    for r in rows:
        if r["family"] == "gaussian":
            by_gain.setdefault(r["tx_gain_db"], []).append(r)
    table = [
        {
            "tx_gain_db": g,
            "levels_dbfs": sorted({r["level_dbfs"] for r in v}),
            "aclr_db": min(r["aclr_db"] for r in v),
            "floor_clamped": any(r["floor_clamped"] for r in v),
        }
        for g, v in sorted(by_gain.items())
    ]
    used = list(by_gain) if tx_gain_db is None else around(by_gain, tx_gain_db)
    used = [t for t in table if t["tx_gain_db"] in used]
    worst = min((t["aclr_db"] for t in used), default=None)
    out = {"by_gain": table, "judged_at_gains_db": [t["tx_gain_db"] for t in used]}
    out |= {"aclr_db": worst, "verdicts": {}}
    for limit, needed in RADIO_ACLR_DB.items():
        # where the noise floor exceeds an adjacent channel the ratio is no measurement
        if worst is None or any(t["floor_clamped"] for t in used):
            verdict = echo.NO_VERDICT
        else:
            verdict = echo.PASSED if worst >= needed else echo.FAILED
        out["verdicts"][f"{limit:.0f}"] = {"needed_db": needed, "verdict": verdict}
    return out


def judge_peak(rows: list[dict]) -> dict:
    peaks = [r["peak_dbfs"] for r in rows]
    outside = [r["file"] for r in rows if not PEAK_DBFS[0] <= r["peak_dbfs"] <= PEAK_DBFS[1]]
    return {
        "lowest_dbfs": min(peaks),
        "highest_dbfs": max(peaks),
        "outside": outside,
        "verdict": echo.FAILED if outside else echo.PASSED,
    }


def judge_repeatability(rows: list[dict]) -> dict:
    """Spread of the output power over the captures of one signal at one setting.

    The power is that of ``bench.measure_frame``, which every later step uses: in units of the
    gain that the pilot of the same capture sees. The drift of that gain is recorded beside it.
    The plan does not say whether the spread is the range or the standard deviation; if the two
    readings disagree the result is undetermined.
    """
    groups = {}
    for r in rows:
        key = r["family"], tuple(r["seed"]), round(r["level_dbfs"], 6), round(r["tx_gain_db"], 6)
        groups.setdefault(key, []).append(r)
    out = []
    for (family, _, level, gain), v in groups.items():
        if len(v) < N_REPEAT:
            continue
        power, pilot = (np.array([r[k] for r in v]) for k in ("p_out_db", "pilot_gain_db"))
        spread = {"range_db": float(np.ptp(power)), "std_db": float(np.std(power, ddof=1))}
        met = [s < MAX_POWER_SPREAD_DB for s in spread.values()]
        out.append(
            {"family": family, "level_dbfs": level, "tx_gain_db": gain, "captures": len(v)}
            | spread
            | {"pilot_gain_range_db": float(np.ptp(pilot)), "verdict": agree(met)}
        )
    return {"groups": out, "verdict": worst_of([g["verdict"] for g in out])}


def agree(met: list[bool]) -> str:
    """Verdict of a criterion that can be read in more than one way."""
    if all(met):
        return echo.PASSED
    return echo.UNDETERMINED if any(met) else echo.FAILED


def worst_of(verdicts: list[str]) -> str:
    for v in (echo.FAILED, echo.UNDETERMINED, echo.PASSED):
        if v in verdicts:
            return v
    return echo.NO_VERDICT


def share_table(rows: list[dict]) -> dict:
    """The table of the unexplained share, and what is missing of its planned grid.

    Captures of one setting give one row, the mean of their shares as powers:
    ``c3_echo.radio_share`` interpolates and needs every level once. Rows off the grid (the
    repetition that ``predict`` may ask for) are kept.
    """
    points = {}
    for r in rows:
        if r["family"] == "ce":
            points.setdefault((round(r["tx_gain_db"], 6), round(r["level_dbfs"], 6)), []).append(r)

    def mean_db(v, sign=1.0):
        return float(sign * 10.0 * np.log10(np.mean(10.0 ** (sign * np.array(v) / 10.0))))

    table = [
        {
            "tx_gain_db": gain,
            "level_dbfs": level,
            "unexplained_db": mean_db([r["unexplained_db"] for r in v]),
            "sdr_db": mean_db([r["sdr_db"] for r in v], -1.0),
            "captures": len(v),
        }
        for (gain, level), v in sorted(points.items())
    ]
    complete, missing = [], []
    for gain in sorted({g for g, _ in points}):
        at = np.array([level for g, level in points if g == gain])
        absent = [x for x in TABLE_LEVELS_DBFS if np.min(np.abs(at - x)) > SAME]
        if not absent:
            complete.append(gain)
        elif len(absent) < TABLE_LEVELS_DBFS.size:
            missing.append({"tx_gain_db": gain, "levels_dbfs": [float(x) for x in absent]})
    steps = np.diff(complete)
    ok = len(complete) >= TABLE_GAINS and np.all(steps <= TABLE_GAIN_STEP_DB + SAME)
    return {
        "rows": table,
        "complete": bool(ok),
        "complete_gains_db": complete,
        "incomplete_gains": missing,
    }


def radio_step(rows: list[dict], tx_gain_db: float | None) -> dict:
    """Conditions and records of Step 1 from the measured rows."""
    result = {
        "tx_gain_db": tx_gain_db,
        "continuity": {
            "lowest": min(r["continuity"] for r in rows),
            "largest_drift_samples": max((r["drift_samples"] for r in rows), key=abs),
            "verdict": echo.PASSED,  # ``measure_all`` has stopped otherwise
        },
        "leakage": judge_leakage(rows, tx_gain_db),
        "peak": judge_peak(rows),
        "repeatability": judge_repeatability(rows),
        "floor_db": max(r["floor_db"] for r in rows),
        "table": share_table(rows),
        "captures": rows,
    }
    # the curve of the radio itself is kept at the highest level of every gain
    kept = {id(highest(rows, t["tx_gain_db"])) for t in result["leakage"]["by_gain"]}
    result["captures"] = [
        r if id(r) in kept else {k: v for k, v in r.items() if k != "curve"} for r in rows
    ]
    # a miss of the condition for the 30 dB limit makes its rows descriptive; the step goes on
    needed = [result[k]["verdict"] for k in ("continuity", "peak", "repeatability")]
    needed.append(result["leakage"]["verdicts"]["24"]["verdict"])
    result["met"] = all(v == echo.PASSED for v in needed)
    return result


def radio_json(result: dict) -> dict | None:
    """The table for ``c3_echo.py``; ``None`` while the gain or a planned point is missing."""
    if result["tx_gain_db"] is None or not result["table"]["complete"]:
        return None
    keys = ("tx_gain_db", "level_dbfs", "unexplained_db")
    rows = [{k: r[k] for k in keys} for r in result["table"]["rows"]]
    return {"tx_gain_db": result["tx_gain_db"], "rows": rows}


# ----------------------------------------------------------------------------- Step 3
def measure_signal(c: dict, fr: bench.Frame, wave: bench.ProbeWave) -> dict:
    """Curve, fit and compression point of one signal; the aligned payload is kept for the pool."""
    if c["family"] != "gaussian":
        raise Refused(f"family {c['family']}: the curve is measured with Gaussian signals")
    if c["capture"].size < CURVE_FRAMES * fr.buffer.size:
        raise Refused(f"fewer than {CURVE_FRAMES} frames")
    curve = bench.frame_curve(c["capture"], fr, full_scale=c["full_scale"])
    y, gain = bench.unframe(c["capture"], fr)
    row = describe(curve, c["level_dbfs"]) | quality(c, fr)
    row |= bench.check_overload(c["capture"], c["full_scale"])
    return row | {
        "pilot_gain_db": _db(gain),
        "curve": curve,
        "payload": (fr.buffer[fr.payload], y),
    }


def describe(curve, level_dbfs: float) -> dict:
    """Fitted law and model-free 1 dB compression point; amplitudes in dB full scale."""
    fit, point = bench.fit_characteristic(*curve), bench.compression_point(curve[0], curve[1])
    return {
        "s": fit.p,
        "saturation_dbfs": _db(fit.x_sat),
        "am_pm_deg": fit.am_pm_deg,
        "max_db": fit.max_db,
        "max_deg": fit.max_deg,
        "adequate": fit.adequate,
        "p1db_dbfs": None if point is None else _db(point["r_in"]),
        "drive_db": level_dbfs - _db(fit.x_sat),
        "largest_amplitude_dbfs": _db(curve[0][-1]),
    }


def pool(payloads: list[tuple[np.ndarray, np.ndarray]]):
    """One curve ``(r, gain, count)`` from the payloads of all signals, see the top of this file."""
    x, y = (np.concatenate(v) for v in zip(*payloads, strict=True))
    return bench.gain_curve(x, y, CURVE_BINS)


def difference_db(one, pooled) -> float:
    """Largest difference of the amplitude gain of one signal from the pooled curve, above the
    small-signal range of ``bench.table_chain`` (20 dB below the largest amplitude)."""
    r, gain, _ = one
    on = r >= 0.1 * r[-1]
    return float(
        np.max(np.abs(_each_db(gain[on]) - np.interp(r[on], pooled[0], _each_db(pooled[1]))))
    )


def _each_db(gain: np.ndarray) -> np.ndarray:
    return 20.0 * np.log10(np.abs(gain))


def judge_s(values) -> dict:
    """ "The s values of the eight signals agree within 5 %" (Section 6, Step 3).

    The plan does not name the reference: all values inside a band of 5 % of their mean (range), or
    none further than 5 % from the mean. If the two readings disagree the result is undetermined.
    """
    s = np.asarray(values, dtype=float)
    mean = float(np.mean(s))
    spread = {"range": float(np.ptp(s) / mean), "largest": float(np.max(np.abs(s / mean - 1.0)))}
    verdict = agree([v <= MAX_S_SPREAD for v in spread.values()])
    return {"mean": mean, "values": s.tolist(), **spread, "verdict": verdict}


def curve_step(rows: list[dict], n_signals: int = CURVE_SIGNALS):
    """Pooled curve and result of Step 3. The captures must be eight signals at one setting."""
    if len(rows) != n_signals:
        raise Refused(f"{len(rows)} captures; the plan has {n_signals} signals, one capture each")
    if len({tuple(r["seed"]) for r in rows}) != n_signals:
        raise Refused("two captures hold the same signal (seed); the plan has eight different ones")
    for key in ("tx_gain_db", "level_dbfs"):
        if np.ptp([r[key] for r in rows]) > SAME:
            raise Refused(f"{key} differs between the captures; one curve belongs to one setting")
    curve = pool([r["payload"] for r in rows])
    signals = [
        {k: v for k, v in r.items() if k not in ("curve", "payload")}
        | {"difference_db": difference_db(r["curve"], curve)}
        for r in rows
    ]
    level = rows[0]["level_dbfs"]
    s = judge_s([r["s"] for r in rows])
    return curve, {
        "tx_gain_db": rows[0]["tx_gain_db"],
        "level_dbfs": level,
        "pooled": describe(curve, level) | {"bins": curve[0].size, "samples": int(curve[2].sum())},
        "s": s,
        "pilot_gain_range_db": float(np.ptp([r["pilot_gain_db"] for r in rows])),
        "signals": signals,
        "met": s["verdict"] == echo.PASSED,
    }


# ----------------------------------------------------------------------------- text
NUM = tool.number


def _wrap(*parts: str) -> list[str]:
    """One paragraph of a report, wrapped, and the empty line after it."""
    return [*textwrap.wrap(" ".join(parts), 110, break_long_words=False), ""]


def _signed(x, digits=1) -> str:
    return NUM(x, digits, sign=True)


def _list(values, digits=1) -> str:
    return "; ".join(NUM(v, digits) for v in values) or "–"


def _head(title: str, command: str, result: dict) -> list[str]:
    code = result["code"]
    lines = [f"# {title}", ""]
    lines += _wrap(
        f"`scripts/c3_bench_steps.py {command}` ile üretildi. Kurallar:",
        "`docs/c3/EXPERIMENT_PLAN.md`, Bölüm 6.",
        f"Kod: `{code['commit']}`{' (işlenmemiş değişiklik var)' if code['modified'] else ''}.",
    )
    if result["provisional"]:
        lines += _wrap(
            f"**Geçici sonuç.** Sinyaller {result['n_symbols']} sembol; planın uzunluğu bu değil.",
            "Aşağıdaki hükümler kullanılmaz.",
        )
    return lines


def _conditions(result: dict) -> list[list[str]]:
    """Rows of the table of conditions of Step 1."""
    text = tool.VERDICT_TEXT
    c, p, leak = (result[k] for k in ("continuity", "peak", "leakage"))
    drift = _signed(c["largest_drift_samples"], 3)
    found = f"en düşük ilinti {NUM(c['lowest'], 4)}; en büyük kayma {drift} örnek"
    rows = [["Süreklilik", found, "≥ 0,995; ≤ 0,5 örnek", text[c["verdict"]]]]
    at = _list(leak["judged_at_gains_db"])
    for limit, v in leak["verdicts"].items():
        verdict = text[v["verdict"]]
        if limit == "30" and v["verdict"] == echo.FAILED:
            verdict += " (30 dB satırları betimleyici olur)"
        found = f"en düşük {NUM(leak['aclr_db'], 1)} dB; verici kazancı {at} dB"
        name = f"Gauss sızıntı oranı, {limit} dB sınırı için"
        rows.append([name, found, f"≥ {v['needed_db']:.0f} dB", verdict])
    found = f"{NUM(p['lowest_dbfs'], 1)} … {NUM(p['highest_dbfs'], 1)} dB; "
    found += f"aralık dışında {len(p['outside'])} kayıt"
    rows.append(["Alıcıdaki tepe, tam ölçeğe göre", found, "−20 … −3 dB", text[p["verdict"]]])
    for g in result["repeatability"]["groups"]:
        name = f"Tekrarlanabilirlik: {tool.FAMILY_TEXT[g['family']]}, {g['captures']} kayıt, "
        name += f"{NUM(g['level_dbfs'], 1)} dB, verici kazancı {NUM(g['tx_gain_db'], 1)} dB"
        found = f"aralık {NUM(g['range_db'], 3)} dB; standart sapma {NUM(g['std_db'], 3)} dB"
        rows.append([name, found, "< 0,05 dB", text[g["verdict"]]])
    if not result["repeatability"]["groups"]:
        found = f"aynı ayarda {N_REPEAT} kayıt yok"
        rows.append(["Tekrarlanabilirlik", found, "< 0,05 dB", "ölçülmedi"])
    return rows


def radio_report(result: dict) -> str:
    leak, table, outside = result["leakage"], result["table"], result["peak"]["outside"]
    chosen = result["tx_gain_db"]
    lines = _head("Adım 1: radyo tek başına", "radio", result)
    lines += _wrap(
        f"{len(result['captures'])} kayıt. Adım 2'de seçilen verici kazancı:",
        "henüz verilmedi." if chosen is None else f"{NUM(chosen)} dB.",
    )
    lines += ["## Kayıtlardan hesaplanan koşullar", ""]
    lines += [tool.table(["Koşul", "Bulunan", "Gereken", "Sonuç"], _conditions(result)), ""]
    if outside:
        lines += _wrap("Tepesi aralık dışında: " + ", ".join(f"`{f}`" for f in outside) + ".")
    lines += _wrap(
        "Tekrarlanabilirlikte güç, aynı kaydın pilotunun gördüğü kazanca göredir",
        "(`measure_frame`). Plan “dağılım” ile aralığı mı standart sapmayı mı kastettiğini",
        "söylemez; ikisi farklı sonuç verirse “belirsiz” yazılır. Pilot kazancının kendi",
        "aralığı (koşul yok):",
        _list([g["pilot_gain_range_db"] for g in result["repeatability"]["groups"]], 2) + " dB.",
    )
    lines += _wrap(
        "**Burada hüküm verilmeyen koşullar.** Yalıtım ve sızma (takılı zayıflatma ve yükseltecin",
        "değerleri gerekir), örnekleme hızı, verici kapısının gücü. Gürültü tabanı: plan onu",
        "yükseltecin doyum çıkışına göre ister; yükselteçsiz kayıtta bu değer yoktur. Kaydedilen:",
        f"taban, doyum için planlanan sayısal seviyedeki ({NUM(SATURATION_DBFS, 0)} dB) sinyale",
        f"göre en kötü {NUM(result['floor_db'], 1)} dB (bütün örneklenen bantta).",
    )
    lines += ["## Sızıntı oranı ve radyonun kendi eğrisi", ""]
    lines += _wrap(
        "Her verici kazancında bütün seviyelerin en kötü sızıntı oranı. Eğri en yüksek seviyedeki",
        "kayıttandır; burada en büyük genlikteki değeri, pilotun gördüğü kazanca göre yazılıdır",
        "(koşul yok; eğriler `step1.json` içinde).",
    )
    rows = []
    for t in leak["by_gain"]:
        end = complex(*highest(result["captures"], t["tx_gain_db"])["curve"]["gain"][-1])
        aclr = NUM(t["aclr_db"], 1) + (" (taban baskın)" if t["floor_clamped"] else "")
        row = [NUM(t["tx_gain_db"]), _list(t["levels_dbfs"]), aclr, _signed(_db(end), 2)]
        rows.append([*row, _signed(float(np.rad2deg(np.angle(end))))])
    head = ["Verici kazancı [dB]", "Seviyeler [dB]", "Sızıntı oranı [dB]", "Genlik kazancı [dB]"]
    lines += [tool.table([*head, "Faz [°]"], rows) if rows else "Gauss kaydı yok.", ""]
    lines += ["## Açıklanamayan pay ve bant içi SDR (sabit zarf)", ""]
    lines += _wrap(
        "Koşul yok; E6b ve E6c buradan tek bir değer okur (Bölüm 2, E6). Sütunlar verici kazancı,",
        "satırlar sayısal seviyedir. Hücre: açıklanamayan pay / SDR [dB].",
    )
    cells = {
        (r["tx_gain_db"], r["level_dbfs"]): f"{NUM(r['unexplained_db'], 1)} / {NUM(r['sdr_db'], 1)}"
        for r in table["rows"]
    }
    gains, levels = (sorted({key[i] for key in cells}) for i in (0, 1))
    rows = [[NUM(x), *(cells.get((g, x), "–") for g in gains)] for x in levels]
    head = ["Seviye [dB]", *(f"{NUM(g)} dB" for g in gains)]
    lines += [tool.table(head, rows) if cells else "Sabit zarflı kayıt yok.", ""]
    return "\n".join([*lines, *(f"- {x}" for x in table_gaps(result)), ""])


def table_gaps(result: dict) -> list[str]:
    """Why ``radio.json`` is not written, or that it is."""
    t, out = result["table"], []
    if not t["complete"]:
        gains = t["complete_gains_db"]
        out.append(
            f"Tablo eksik: yedi seviyesi de ölçülmüş {len(gains)} verici kazancı var "
            f"({_list(gains)} dB); plan 2 dB aralıklı {TABLE_GAINS} kazanç ister."
        )
        for m in t["incomplete_gains"]:
            out.append(f"{NUM(m['tx_gain_db'])} dB kazançta eksik: {_list(m['levels_dbfs'])} dB.")
    if result["tx_gain_db"] is None:
        out.append("Seçilen verici kazancı verilmedi (`--tx-gain-db`, Adım 2'den sonra).")
    return [*out, "`radio.json` yazılmadı."] if out else ["`radio.json` yazıldı."]


def curve_report(result: dict) -> str:
    s, one = result["s"], result["pooled"]
    lines = _head("Adım 3: yükselteç eğrisi", "curve", result)
    lines += _wrap(
        f"{len(result['signals'])} Gauss sinyali, verici kazancı {NUM(result['tx_gain_db'])} dB,",
        f"ortalama seviye {NUM(result['level_dbfs'])} dB tam ölçek. `radio.json` aynı verici",
        "kazancını taşımalıdır; `c3_echo.py predict` farklıysa durur.",
    )
    lines += ["## Hüküm: s değerleri %5 içinde tutarlı mı", ""]
    lines += _wrap(
        f"Ortalama s = {NUM(s['mean'], 3)}. En büyük ile en küçük arasındaki fark ortalamanın",
        f"yüzde {NUM(100 * s['range'])} kadarı; ortalamadan en büyük sapma yüzde",
        f"{NUM(100 * s['largest'])}. Sonuç: **{tool.VERDICT_TEXT[s['verdict']]}**.",
    )
    lines += _wrap(
        "Plan yüzdenin neye göre olduğunu söylemez. İki okuma (aralık; ortalamadan sapma) farklı",
        "sonuç verirse “belirsiz” yazılır.",
    )
    lines += ["## Tek tek sinyaller ve birleşik eğri", ""]

    def row(name, r, difference="–"):
        return [
            name,
            NUM(r["s"], 3) + ("" if r["adequate"] else " (uymadı)"),
            NUM(r["saturation_dbfs"]),
            _signed(r["am_pm_deg"]),
            NUM(r["p1db_dbfs"]),
            _signed(r["drive_db"], 2),
            f"{NUM(r['max_db'], 3)} / {NUM(r['max_deg'])}",
            NUM(r["largest_amplitude_dbfs"], 1),
            difference,
        ]

    rows = [row(str(r["record"]), r, NUM(r["difference_db"], 3)) for r in result["signals"]]
    head = ["Sinyal", "s", "Doyum [dB]", "Faz terimi [°]", "1 dB noktası, girişte [dB]"]
    head += ["Ortalama sürüş, doyuma göre [dB]", "En büyük uyum hatası [dB / °]"]
    head += ["En büyük genlik [dB]", "Birleşik eğriden en büyük fark [dB]"]
    lines += [tool.table(head, [*rows, row("**Birleşik**", one)]), ""]
    lines += _wrap(
        "Seviyeler verici dönüştürücüsünün tam ölçeğine göredir. “Uymadı”: Rapp eğrisi bir",
        "genlikte 0,2 dB ya da 1° değerinden çok ayrılıyor; o zaman s yalnızca betimlemedir ve",
        "öngörü eğrinin kendisiyle yapılır (Bölüm 10).",
    )
    lines += _wrap(
        f"Planlanan ortalama sürüş doyumun {NUM(CURVE_DRIVE_DB, 0)} dB üstüdür; plan pay vermez,",
        "değer yalnızca kaydedilir. 1 dB noktası modelsizdir; veri sayfasıyla elle",
        "karşılaştırılır. Pilot kazancının sinyaller arasındaki aralığı",
        f"{NUM(result['pilot_gain_range_db'])} dB (koşul yok).",
    )
    lines += _wrap(
        "Birleşik eğri (`curve.npz`): bütün sinyallerin örnekleri birlikte,",
        f"{one['samples']} örnek, {one['bins']} genlik aralığı.",
    )
    return "\n".join(lines)


# ----------------------------------------------------------------------------- command line
def code_version() -> dict:
    own = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]
    return tool.code_version() | {"script": own}


def write_new(folder: Path, files: dict[str, bytes]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        with (folder / name).open("xb") as f:  # never replaces a file
            f.write(content)


def run_radio(args) -> tuple[dict, dict]:
    """Result and files of Step 1."""
    settings = tool.SETTINGS | {"n_symbols": args.symbols, "pilot_dbfs": args.pilot_dbfs}
    result = _origin(args, tool.SETTINGS["n_symbols"])
    rows = measure_all(args.captures, STEP1_FIELDS, settings, measure_radio)
    result |= radio_step(rows, args.tx_gain_db)
    files = {"step1.json": tool._json(result), "STEP1.md": radio_report(result)}
    table = radio_json(result)
    if table is not None:
        files["radio.json"] = tool._json(table)
    for name in ("continuity", "peak", "repeatability"):
        print(f"{name}: {result[name]['verdict']}")
    for limit, v in result["leakage"]["verdicts"].items():
        print(f"leakage of the radio, {limit} dB limit: {v['verdict']}")
    if table is None:
        print("radio.json not written: it needs --tx-gain-db and all 42 points; see STEP1.md")
    return result, {k: v.encode() for k, v in files.items()}


def run_curve(args) -> tuple[dict, dict]:
    """Result and files of Step 3."""
    settings = tool.SETTINGS | {"n_symbols": args.symbols, "pilot_dbfs": args.pilot_dbfs}
    result = _origin(args, CURVE_SYMBOLS)
    curve, got = curve_step(measure_all(args.captures, STEP3_FIELDS, settings, measure_signal))
    result |= got
    stored = io.BytesIO()
    named = dict(zip(("r", "gain", "count"), curve, strict=True))
    np.savez(stored, **named, tx_gain_db=result["tx_gain_db"])
    print(f"s of the eight signals within 5 %: {result['s']['verdict']}")
    files = {"step3.json": tool._json(result).encode(), "STEP3.md": curve_report(result).encode()}
    return result, files | {"curve.npz": stored.getvalue()}


def _origin(args, planned_symbols: int) -> dict:
    return {
        "code": code_version(),
        "n_symbols": args.symbols,
        "pilot_dbfs": args.pilot_dbfs,
        "provisional": args.symbols != planned_symbols,
    }


OUTPUTS = {
    "radio": ("radio.json", "step1.json", "STEP1.md"),
    "curve": ("curve.npz", "step3.json", "STEP3.md"),
}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    steps = {
        "radio": (
            "Step 1: conditions of the radio alone and its table",
            tool.SETTINGS["n_symbols"],
        ),
        "curve": ("Step 3: one curve of the amplifier from eight signals", CURVE_SYMBOLS),
    }
    for name, (text, symbols) in steps.items():
        p = sub.add_parser(name, help=text)
        p.add_argument("--captures", type=Path, required=True)
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--symbols", type=int, default=symbols, help="symbols of a signal")
        p.add_argument("--pilot-dbfs", type=float, default=tool.SETTINGS["pilot_dbfs"])
        if name == "radio":
            p.add_argument("--tx-gain-db", type=float, help="transmit gain chosen in Step 2")
    args = parser.parse_args(argv)
    existing = [name for name in OUTPUTS[args.command] if (args.out / name).exists()]
    if existing:
        parser.error(f"{args.out} already holds {', '.join(existing)}; nothing is replaced")
    try:
        result, files = {"radio": run_radio, "curve": run_curve}[args.command](args)
    except ValueError as err:
        print(f"stopped: {err}")
        return 2
    write_new(args.out, files)
    print(f"wrote {', '.join(files)} to {args.out}")
    if result["provisional"]:
        print("provisional: the signals are not as long as the plan has them")
    done = len(files) == len(OUTPUTS[args.command])
    return 0 if result["met"] and done and not result["provisional"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
