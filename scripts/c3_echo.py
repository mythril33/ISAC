"""Echo part of the bench measurement (E6): prediction before the sweeps, judgement after them.

    uv run python scripts/c3_echo.py predict --curve curve.npz --radio radio.json --out prediction.json
    uv run python scripts/c3_echo.py judge --prediction prediction.json --captures bench_data/adim4 --out DIR

Questions, rules and criteria: ``docs/c3/EXPERIMENT_PLAN.md``, Section 2, E6; the calculation is
``satisac.post.echo``. No hardware is touched here. ``predict`` writes everything that is fixed before
Step 4 into one file and never overwrites one. ``judge`` reads the stored captures, stops if their
seeds or signals are not those of the prediction, and writes ``echo.json`` and ``ECHO.md``.

The prediction also holds the signals of the one repetition of the sweeps that criterion E1a may ask
for; the levels of the echo and of the direct path come from the first run alone. ``judge`` takes the
captures of the first run or those of both runs together, and nothing in between.

Files. ``curve.npz``: ``r``, ``gain``, ``count`` of ``bench.frame_curve`` (Step 3) and,
from ``c3_bench_steps.py``, ``tx_gain_db``, which must be that of the table. ``radio.json``: the table
of Step 1, ``{"tx_gain_db": chosen gain, "rows": [{"tx_gain_db", "level_dbfs", "unexplained_db"}, ...]}``.
A capture is an ``.npz`` with ``capture`` (five frames), ``noise`` (transmitter off, at least two frames),
``buffer`` (the frame as played, full scale 1, before or after rounding to the converter), ``family``,
``record``, ``seed``, ``level_dbfs`` and ``full_scale``.
"""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np

from satisac import bench, detect, pa, scenarios
from satisac.post import echo

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = {"gaussian": ("gaussian", None), "ce": ("ce", None), "clip-6": ("gaussian", -6.0)}
SETTINGS = {
    "limit_db": scenarios.ACLR_MIN_BELOW_10GHZ_DB,
    "occupancy": scenarios.S8.occupancy,
    "n_symbols": 4096,
    "n_records": 8,
    "n_repeat": 8,  # further signals per family, played only if E1a asks for a repetition
    "seed": 20261222,
    "pilot_dbfs": -35.92,  # 20 dB below a saturation 16 dB below full scale (plan, Section 4.4)
}
TRIAL_DRAWS = 400  # noise draws per record of the numerical echo (plan, Section 2, E6)
# Largest relative difference (rms) between a played frame and the one of the prediction. Rounding to
# a 12-bit converter leaves 0.0011 to 0.0017 at the levels of the sweeps; a level that is wrong by
# 0.1 dB gives 0.012.
SAME_SIGNAL = 4e-3
MAX_STEP_DB = 0.55  # between the two captures around the limit: one step of the sweep, 0.5 dB
SAME_SETTING_DB = 0.1  # a repeated capture of the radio alone counts for a point this close
FIELDS = ("capture", "noise", "buffer", "family", "record", "seed", "level_dbfs", "full_scale")
FAMILY_TEXT = {"gaussian": "Gauss", "ce": "Sabit zarf", "clip-6": "Kırpma −6 dB"}
REFERENCE_TEXT = {"ideal": "İ", "data": "İ-v", "model": "M", "recorded": "K"}
VERDICT_TEXT = {
    echo.PASSED: "geçti",
    echo.FAILED: "kaldı",
    echo.NO_VERDICT: "hüküm yok",
    echo.UNDETERMINED: "belirsiz",
}


class Mismatch(ValueError):
    """The captures do not belong to the prediction."""


# ----------------------------------------------------------------------------- signals
def signal_seed(settings: dict, kind: str, record: int) -> list[int]:
    """Seed of one signal. The clipped family shares the symbols of the Gaussian one."""
    name = "E6-" + kind
    return [settings["seed"], sum(ord(c) * (i + 1) for i, c in enumerate(name)), record]


def signal(settings: dict, family: str, seed, clipped: bool = True) -> bench.ProbeWave:
    kind, clip = FAMILIES[family]
    return bench.probe_wave(
        kind,
        settings["n_symbols"],
        np.random.default_rng(list(seed)),
        clip_db=clip if clipped else None,
        occupancy=settings["occupancy"],
    )


def fingerprint(x: np.ndarray) -> list[float]:
    """Four random projections of a waveform. They change with any of its samples, by as much as the
    waveform does, and so survive the rounding errors of another machine."""
    rng = np.random.default_rng(0)
    return [float(np.vdot(rng.standard_normal(x.size), v)) for v in (x.real, x.imag) * 2]


# ----------------------------------------------------------------------------- amplifier model
def model_of_curve(curve) -> dict:
    """The model behind the reference M, frozen: the fitted law, or the curve if the fit is refused."""
    fit = bench.fit_characteristic(*curve)
    return {
        "used": "fit" if fit.adequate else "curve",
        "x_sat": fit.x_sat,
        "p": fit.p,
        "am_pm_deg": fit.am_pm_deg,
        "max_db": fit.max_db,
        "max_deg": fit.max_deg,
    }


def amplify(model: dict, curve, x: np.ndarray) -> np.ndarray:
    """Waveform ``x`` (DAC units) through the frozen model; its scale is of no importance."""
    if model["used"] == "curve":
        return bench.table_chain(*curve).nonlinearity(x)
    law = bench.Chain(pa.Rapp(model["p"]), model["am_pm_deg"])
    return law.nonlinearity(x / model["x_sat"])


def permitted_drive(curve, wave: bench.ProbeWave, limit_db: float) -> dict:
    """Prediction of the permitted level from the curve; levels and powers in dB full scale."""
    chain = bench.table_chain(*curve)
    # up to 3 dB below the largest measured amplitude, as in the dry run of the bench measurement
    hi = 20 * np.log10(chain.amp.r_max) - 3.0
    got = bench.predict(chain, wave, limit_db, lo_db=hi - 30.0, hi_db=hi)
    if got is None or got["censored"]:
        raise ValueError(
            f"no permitted level for a {wave.kind} signal up to {hi:.1f} dB full scale, 3 dB below the "
            "largest amplitude of the curve: repeat Step 3 at a higher drive"
        )
    return got


# ----------------------------------------------------------------------------- prediction
def radio_share(table: dict, level_dbfs: float) -> float | None:
    """Unexplained share of the radio alone at ``level_dbfs`` and the chosen transmit gain.

    Linear interpolation in dB, first over the level, then over the gain: the fine adjustment of
    Step 2 leaves the gain between two rows. Outside the table a capture repeated at that setting and
    added as a row counts if it is within ``SAME_SETTING_DB``. ``None`` if there is none: then the
    condition of E6b counts as not met.
    """
    gain, rows = table["tx_gain_db"], {}
    for r in table["rows"]:
        rows.setdefault(r["tx_gain_db"], []).append((r["level_dbfs"], r["unexplained_db"]))
    at_level = []
    for g in sorted(rows):
        level, share = zip(*sorted(rows[g]), strict=True)
        if level[0] - 1e-6 <= level_dbfs <= level[-1] + 1e-6:
            at_level.append((g, float(np.interp(level_dbfs, level, share))))
    if at_level and at_level[0][0] - 1e-6 <= gain <= at_level[-1][0] + 1e-6:
        return float(np.interp(gain, *zip(*at_level, strict=True)))

    def distance(r):
        return max(abs(r["tx_gain_db"] - gain), abs(r["level_dbfs"] - level_dbfs))

    nearest = min(table["rows"], key=distance, default=None)
    if nearest is None or distance(nearest) > SAME_SETTING_DB + 1e-9:
        return None
    return float(nearest["unexplained_db"])


def code_version() -> dict:
    """Commit, whether the tracked files differ from it, and a hash of the sources used here."""

    def git(*args):
        try:
            done = subprocess.run(
                ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
            )
        except (OSError, subprocess.CalledProcessError):
            return None
        return done.stdout.strip()

    changed = git("status", "--porcelain", "--untracked-files=no")
    digest = hashlib.sha256()
    package = Path(bench.__file__).parent
    for path in (*sorted(package.rglob("*.py")), Path(__file__)):
        digest.update(path.name.encode() + b"\0" + path.read_bytes() + b"\0")
    return {
        "commit": git("rev-parse", "HEAD"),
        "modified": None if changed is None else bool(changed),
        "sources": digest.hexdigest()[:16],
    }


def stack(rows: list[dict]) -> dict:
    """Cells of the records, ``{reference: {quantity: [one entry per record]}}``."""
    return {k: {q: [r[k][q] for r in rows] for q in rows[0][k]} for k in rows[0]}


def first_records(cells: dict, n: int) -> dict:
    """The tables of :func:`stack` per family, cut to the first ``n`` records."""
    return {
        family: {k: {q: v[:n] for q, v in ref.items()} for k, ref in refs.items()}
        for family, refs in cells.items()
    }


def references(settings, model, curve, family, seed, wave, level_dbfs) -> dict:
    """The references that the receiver can compute: ideal, data and model."""
    x = 10.0 ** (level_dbfs / 20.0) * wave.x
    data = wave if wave.clip_db is None else signal(settings, family, seed, clipped=False)
    return {"ideal": x, "data": data.x, "model": amplify(model, curve, x)}


def make_prediction(curve, radio: dict, settings: dict | None = None) -> dict:
    """Everything that is fixed before the sweeps, from the measured curve and the radio alone.

    The signals after the first ``n_records`` of a family are those of a repetition. They get their
    own cells, but the levels and the setting of the radio alone do not depend on them.
    """
    settings = SETTINGS | (settings or {})
    n = settings["n_records"]
    curve = tuple(np.asarray(c) for c in curve)
    chain, model = bench.table_chain(*curve), model_of_curve(curve)
    signals, outputs = {f: [] for f in FAMILIES}, {f: [] for f in FAMILIES}
    for family, (kind, _) in FAMILIES.items():
        for record in range(n + settings["n_repeat"]):
            seed = signal_seed(settings, kind, record)
            wave = signal(settings, family, seed)
            got = permitted_drive(curve, wave, settings["limit_db"])
            y = chain.nonlinearity(10.0 ** (got["drive_db"] / 20.0) * wave.x)
            refs = references(settings, model, curve, family, seed, wave, got["drive_db"])
            outputs[family].append(echo.chain_record(y, refs | {"recorded": y}, wave))
            signals[family].append(
                {
                    "seed": seed,
                    "level_dbfs": got["drive_db"],
                    "p_out_db": got["p_out_db"],
                    "n_crossings": got["n_crossings"],
                    "fingerprint": fingerprint(wave.x),
                }
            )
    power = np.mean([r["directions"][0]["i_ch"] for r in outputs["gaussian"][:n]])
    levels = echo.Levels.anchored(float(power), settings["n_symbols"])
    level = float(np.mean([s["level_dbfs"] for s in signals[echo.CONSTANT_ENVELOPE][:n]]))
    return {
        "what": "prediction for E6, docs/c3/EXPERIMENT_PLAN.md, Section 2; not to be changed",
        "code": code_version(),
        "settings": settings,
        "curve": {
            "r": curve[0].tolist(),
            "gain": [[g.real, g.imag] for g in curve[1].astype(complex)],
            "count": curve[2].tolist(),
        },
        "model": model,
        "levels": {"a_e": levels.a_e, "a_d": list(levels.a_d)},
        "signals": signals,
        "cells": {f: stack([echo.cell_values(r, levels) for r in v]) for f, v in outputs.items()},
        "radio_alone": {
            "table": radio,
            "tx_gain_db": radio["tx_gain_db"],
            "level_dbfs": level,
            "unexplained_db": radio_share(radio, level),
        },
    }


# ----------------------------------------------------------------------------- judgement
def _frame(settings, wave, capture) -> bench.Frame:
    """The frame that must have been played; stops if the stored buffer is another signal."""
    fr = bench.sweep_frame(wave, float(capture["level_dbfs"]), settings["pilot_dbfs"])
    played = np.asarray(capture["buffer"])
    if played.shape != fr.buffer.shape or np.linalg.norm(
        played - fr.buffer
    ) > SAME_SIGNAL * np.linalg.norm(fr.buffer):
        raise Mismatch("a played frame is not the signal of the prediction")
    return fr


def check_samples(capture, noise, fr: bench.Frame) -> None:
    """Refuses what passes every check of ``satisac.bench``: samples that are no numbers, and a noise
    capture taken with the transmitter on, which is subtracted from the output as if it were noise."""
    for name, v in (("capture", capture), ("noise", noise)):
        if v is not None and not np.all(np.isfinite(v)):
            raise bench.CaptureError(f"the {name} holds samples that are not finite")
    if noise is not None and np.any(noise):
        found = bench.align(noise, fr.buffer, check=False).correlation
        if found >= bench.MIN_REFERENCE_CORRELATION:
            raise bench.CaptureError("the noise capture holds the signal: the transmitter was on")


def measure_signal(prediction: dict, family: str, record: int, captures: list, draws: int) -> dict:
    """Measured cells of one signal, interpolated to its permitted level, from the captures around
    it; with ``draws``, also the numerical echo on the capture next to that level."""
    settings, model = prediction["settings"], prediction["model"]
    curve = curve_of(prediction)
    levels = echo.Levels(prediction["levels"]["a_e"], tuple(prediction["levels"]["a_d"]))
    expected = prediction["signals"][family][record]
    label = f"{family}, record {record}"
    for c in captures:
        if [int(v) for v in np.asarray(c["seed"])] != list(expected["seed"]):
            raise Mismatch(f"{label}: the seed of a capture is not that of the prediction")
    wave = signal(settings, family, expected["seed"])
    if not np.allclose(fingerprint(wave.x), expected["fingerprint"], rtol=0.0, atol=1e-5):
        raise Mismatch(f"{label}: the seed no longer gives the signal of the prediction")
    captures = sorted(captures, key=lambda c: float(c["level_dbfs"]))
    frames = [_frame(settings, wave, c) for c in captures]
    for c, fr in zip(captures, frames, strict=True):
        check_samples(c["capture"], c["noise"], fr)
    rows = [
        {"level_dbfs": float(c["level_dbfs"])}
        | bench.measure_frame(c["capture"], fr, wave, c["noise"], float(c["full_scale"]))
        for c, fr in zip(captures, frames, strict=True)
    ]
    got = bench.permitted_from_sweep(rows, settings["limit_db"])
    if got is None or got["censored"]:
        raise ValueError(f"{label}: the captures do not enclose the limit; extend the sweep")
    at = [r["level_dbfs"] for r in rows]
    above = int(np.searchsorted(at, got["level_db"], side="left"))
    above = min(max(above, 1), len(at) - 1)
    near, cells, kept = at[above - 1 : above + 1], [], []
    if near[1] - near[0] > MAX_STEP_DB:
        raise ValueError(
            f"{label}: the captures around the limit are {near[1] - near[0]:.2f} dB apart; the two "
            "neighbouring levels of the sweep are needed"
        )
    for i in (above - 1, above):
        recorded, q = echo.split_capture(captures[i]["capture"], frames[i])
        refs = references(settings, model, curve, family, expected["seed"], wave, at[i])
        refs["recorded"] = recorded
        cells.append(echo.cell_values(echo.chain_record(q, refs, wave), levels))
        kept.append((q, refs))

    def between(name, quantity):
        one, two = (np.asarray(c[name][quantity]) for c in cells)
        t = (got["level_db"] - near[0]) / (near[1] - near[0])
        return (one + t * (two - one)).tolist()

    out = {k: {q: between(k, q) for q in cells[0][k]} for k in cells[0]}
    trial = None
    if draws:
        q, refs = kept[int(np.argmin(np.abs(np.array(near) - got["level_db"])))]
        if wave.clip_db is None:
            del refs["data"]  # the same waveform as "ideal"
        rng = np.random.default_rng([*expected["seed"], list(FAMILIES).index(family), 1])
        trial = echo.trial_against_formula(q, refs, wave, levels, draws, rng)
    return {"cells": out, "sweep": got, "trial": trial}


def curve_of(prediction: dict):
    c = prediction["curve"]
    return np.array(c["r"]), np.array(c["gain"]) @ np.array([1.0, 1j]), np.array(c["count"])


def judge(prediction: dict, captures: dict, draws: int = TRIAL_DRAWS) -> dict:
    """Measurement against prediction. ``captures`` maps (family, record) to the captures of a signal
    (the fields named at the top of this file). Every signal of the first run must be there, or every
    signal of both runs. With fewer than ``TRIAL_DRAWS`` draws the result is marked as provisional: the
    plan makes the software check a condition of every verdict."""
    n, repeat = (prediction["settings"][k] for k in ("n_records", "n_repeat"))
    if any(record >= n for _, record in captures):
        n += repeat
    wanted = {(f, i) for f in prediction["signals"] for i in range(n)}
    if captures.keys() != wanted:
        odd = sorted(captures.keys() ^ wanted)
        raise Mismatch(f"signals without a capture, or not in the prediction: {odd[:5]}")
    predicted = first_records(prediction["cells"], n)
    cells, sweeps, trials = {}, {}, {}
    for family in prediction["signals"]:
        got = [measure_signal(prediction, family, i, captures[family, i], draws) for i in range(n)]
        cells[family] = stack([g["cells"] for g in got])
        sweeps[family] = [g["sweep"] for g in got]
        trials[family] = [g["trial"] for g in got]
    trial = echo.trial_check(trials) | {"draws": draws} if draws else None
    verdict = echo.echo_verdict(
        predicted, cells, prediction["radio_alone"]["unexplained_db"], trial
    )
    return {
        "code": code_version(),
        "predicted_with": prediction["code"],
        "records": n,
        "provisional": draws < TRIAL_DRAWS,
        "cells": cells,
        "sweeps": sweeps,
        "verdict": verdict,
        "leads": echo.family_leads(cells, verdict),
    }


def load_captures(folder: Path) -> dict:
    """Captures of a folder by (family, record). The arrays are read when they are used."""
    out = {}
    for path in sorted(folder.glob("*.npz")):
        c = np.load(path, allow_pickle=False)
        missing = [k for k in FIELDS if k not in c]
        if missing:
            raise Mismatch(f"{path.name}: no field {', '.join(missing)}")
        if str(c["family"]) in FAMILIES:
            out.setdefault((str(c["family"]), int(c["record"])), []).append(c)
    return out


def radio_alone_db(capture, fr: bench.Frame, wave: bench.ProbeWave, full_scale: float) -> float:
    """Unexplained share of a capture without amplifier (Step 1), read as the share of E6 is."""
    check_samples(capture, None, fr)
    if bench.check_overload(capture, full_scale)["clipped_fraction"]:
        raise bench.CaptureError("receiver overload: more attenuation is needed without amplifier")
    _, q = echo.split_capture(capture, fr)
    q, p = (detect.in_channel(v, wave.sps, wave.rolloff) for v in (q, wave.x))
    return float(10.0 * np.log10(max(1.0 - detect.split(q, p, wave.sps).eta, 1e-12)))


# ----------------------------------------------------------------------------- text
def number(x, digits=2, sign=False) -> str:
    """Number with a decimal comma and a true minus sign."""
    if x is None or not np.isfinite(x):
        return "–"
    text = f"{x:+.{digits}f}" if sign else f"{x:.{digits}f}"
    return text.replace("-", "−").replace(".", ",")


def table(header, rows) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def direct_text(direct) -> str:
    return "yol yok" if direct is None else f"{direct:.0f} dB"


def where_text(part: dict) -> str:
    place = [FAMILY_TEXT[part["family"]], REFERENCE_TEXT[part["reference"]]]
    return ", ".join(place + ([direct_text(part["direct_db"])] if "direct_db" in part else []))


def cells_table(predicted: dict, measured: dict | None = None) -> str:
    """Gamma per family, reference and direct path, the unexplained share and the critical level;
    the measurement next to the prediction, for Gamma with its standard error over the records. A
    dash: the reference explains everything."""

    def values(cells, *path):  # one row per record
        v = np.asarray(cells[path[0]][path[1]][path[2]], dtype=float)
        return v.reshape(len(v), -1)

    def cell(*path):
        two = [values(t, *path) for t in (predicted, measured) if t is not None]
        out = []
        for c in range(two[0].shape[1]):
            means = [v[:, c].mean() for v in two]
            text = " / ".join(number(m if abs(m) < 119.0 else None) for m in means)
            if measured is not None and path[2] == "gamma_db":
                text += f" ± {number(bench.mean_and_error(two[1][:, c])[1])}"
            out.append(text)
        return out

    rows = []
    for family in predicted:
        for name in echo.REFERENCES:
            if name == "data" and FAMILIES[family][1] is None:
                continue
            row = [FAMILY_TEXT[family], REFERENCE_TEXT[name], *cell(family, name, "gamma_db")]
            row += cell(family, name, "unexplained_db") + cell(family, name, "critical_db")
            rows.append(row)
    head = ["Aile", "Referans", "Yol yok", "12 dB", "22 dB", "Açıklanamayan pay [dB]"]
    head.append("Artığın gürültüye eşit olduğu yol [dB]")
    return table(head, rows)


def verdict_table(verdict: dict) -> str:
    def stat(part):
        return (
            f"{number(part['mean_db'], sign=True)} ± {number(part['se_db'])} ({where_text(part)})"
        )

    a, b, c, k = (verdict[key] for key in ("E6a", "E6b", "E6c", "chain"))
    eta = {key: v for key, v in a["eta"].items() if key != "direct_db"}
    rows = [
        ["E6a", f"Γ: {stat(a['gamma'])}; η: {stat(eta)}", "0,3 / 0,1", VERDICT_TEXT[a["verdict"]]],
        ["E6b", stat(b["gamma"]), "0,5", VERDICT_TEXT[b["verdict"]]],
        ["E6c", stat(c["gamma"]), "0,5", VERDICT_TEXT[c["verdict"]]],
        ["Zincir denetimi", stat(k["loss"]), "0,2", VERDICT_TEXT[k["verdict"]]],
    ]
    head = ["Hüküm", "En büyük fark, öngörü − ölçüm ± standart hata [dB]", "Eşik [dB]", "Sonuç"]
    return table(head, rows)


def report(prediction: dict, result: dict) -> str:
    v = result["verdict"]
    trial, radio = v["trial"], prediction["radio_alone"]
    same = result["code"]["sources"] == prediction["code"]["sources"]
    lines = [
        "# E6: öngörü ve ölçüm",
        "",
        "`scripts/c3_echo.py judge` ile üretildi. Kurallar: `docs/c3/EXPERIMENT_PLAN.md`, Bölüm 2, E6.",
        "Yankı, doğrudan yol ve gürültü yazılımda eklenmiştir; ölçülen, yükselteç çıkışıdır.",
        "",
        f"Kod: öngörü `{prediction['code']['commit']}`, değerlendirme `{result['code']['commit']}`; "
        + ("kaynaklar aynı." if same else "**kaynaklar farklı; fark açıklanmalıdır.**"),
        "",
        *(
            [
                f"**Geçici sonuç.** Sayısal yankı denetimi kayıt başına {TRIAL_DRAWS} çekimle yapılmadı. "
                "Plan bu denetim olmadan E6 için hüküm vermez; aşağıdaki hükümler kullanılmaz.",
                "",
            ]
            if result["provisional"]
            else []
        ),
        f"Aile başına {result['records']} kayıt"
        + (
            "."
            if result["records"] == prediction["settings"]["n_records"]
            else ": ilk süpürme ile E1a gereği yinelenen süpürme birlikte."
        ),
        "",
        "## Tespit oranı Γ [dB]: öngörü / ölçüm ± standart hata",
        "",
        cells_table(first_records(prediction["cells"], result["records"]), result["cells"]),
        "",
        "## Hükümler",
        "",
        verdict_table(v),
        "",
        f"Radyonun tek başına payı: {number(radio['unexplained_db'], 1)} dB "
        f"({number(radio['level_dbfs'], 1)} dB tam ölçekte). E6b için en çok "
        f"{number(v['E6b']['radio_needed_db'], 1)} dB; E6c kalırsa yükselteç hakkında yazmak için en çok "
        f"{number(v['E6c']['radio_needed_db'], 1)} dB olmalı.",
        "",
        "Yazılım denetimi (sayısal yankı): "
        + (
            "yapılmadı."
            if trial is None
            else f"kayıt başına {trial['draws']} çekim, {trial['cells']} hücrede en büyük fark {number(trial['difference_db'], sign=True)} dB "
            f"(eşik 0,2 dB): {VERDICT_TEXT[echo.PASSED if trial['passed'] else echo.FAILED]}."
        ),
        "",
        "## Aileler arasındaki farklar [dB]",
        "",
        "“Yazılabilir”: fark, 2 standart hata çıkarıldıktan sonra da en az 0,5 dB ve ilgili hüküm tutuyor.",
        "",
        table(
            ["Aileler", "Referans", "Doğrudan yol", "Fark ± standart hata", "Yazılabilir"],
            [
                [
                    f"{FAMILY_TEXT[r['one']]} − {FAMILY_TEXT[r['two']]}",
                    REFERENCE_TEXT[r["reference"]],
                    direct_text(r["direct_db"]),
                    f"{number(r['mean_db'], sign=True)} ± {number(r['se_db'])}",
                    "evet" if r["may_be_stated"] else "hayır",
                ]
                for r in result["leads"]
            ],
        ),
        "",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------------------------- command line
def _json(value) -> str:
    return json.dumps(value, indent=1, ensure_ascii=False, allow_nan=False) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("predict", help="write the prediction file; before Step 4")
    p.add_argument("--curve", type=Path, required=True)
    p.add_argument("--radio", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--records", type=int, default=SETTINGS["n_records"])
    p.add_argument("--repeat", type=int, default=SETTINGS["n_repeat"])
    p.add_argument("--symbols", type=int, default=SETTINGS["n_symbols"])
    p.add_argument("--seed", type=int, default=SETTINGS["seed"])
    p.add_argument("--pilot-dbfs", type=float, default=SETTINGS["pilot_dbfs"])
    p.add_argument(
        "--accept-missing-radio",
        action="store_true",
        help="write the prediction although the radio alone was not measured at its level; E6b then "
        "has no verdict",
    )
    p = sub.add_parser("judge", help="compare the captures with the prediction")
    p.add_argument("--prediction", type=Path, required=True)
    p.add_argument("--captures", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument(
        "--draws", type=int, default=TRIAL_DRAWS, help="noise draws of the software check"
    )
    args = parser.parse_args(argv)

    if args.command == "predict":
        if args.out.exists():
            parser.error(f"{args.out} exists; a prediction is written once and not changed")
        with np.load(args.curve, allow_pickle=False) as c:
            curve = c["r"], c["gain"], c["count"]
            curve_gain = float(c["tx_gain_db"]) if "tx_gain_db" in c else None
        radio_table = json.loads(args.radio.read_text(encoding="utf-8"))
        if curve_gain is not None and not (
            abs(curve_gain - radio_table["tx_gain_db"]) <= SAME_SETTING_DB
        ):
            print(
                f"stopped: the curve was measured at a transmit gain of {curve_gain:.2f} dB, the table "
                f"of the radio is read at {radio_table['tx_gain_db']:.2f} dB"
            )
            return 2
        settings = {
            "n_records": args.records,
            "n_repeat": args.repeat,
            "n_symbols": args.symbols,
            "seed": args.seed,
            "pilot_dbfs": args.pilot_dbfs,
        }
        prediction = make_prediction(curve, radio_table, settings)
        radio = prediction["radio_alone"]
        if radio["unexplained_db"] is None:
            print(
                "the radio alone is needed at a transmit gain of "
                f"{radio['tx_gain_db']:.2f} dB and a level of {radio['level_dbfs']:.2f} dB full scale, "
                "which its table does not hold"
            )
            if not args.accept_missing_radio:
                print("wrote nothing: repeat the capture at this setting and add it as a row")
                return 2
        text = _json(prediction)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as f:  # never replaces a file
            f.write(text)
        print(f"wrote {args.out}; commit it before the first capture of Step 4")
        if radio["unexplained_db"] is None:
            print("E6b will have no verdict")
        if prediction["code"]["modified"] is not False:
            print("the code differs from the last commit: commit it first and predict again")
        return 0

    prediction = json.loads(args.prediction.read_text(encoding="utf-8"))
    try:
        result = judge(prediction, load_captures(args.captures), args.draws)
    except ValueError as err:  # a mismatch, a damaged capture, or a limit that is not enclosed
        print(f"stopped: {err}")
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "echo.json").write_text(_json(result), encoding="utf-8")
    (args.out / "ECHO.md").write_text(report(prediction, result), encoding="utf-8")
    for key in ("E6a", "E6b", "E6c", "chain"):
        print(f"{key}: {result['verdict'][key]['verdict']}")
    if result["provisional"]:
        print(f"provisional: the software check needs {TRIAL_DRAWS} draws per record")
    print(f"wrote {args.out / 'ECHO.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
