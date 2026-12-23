"""Dry run of the C3 bench measurement on simulated captures -> results/c3/bench_dryrun.md.

No hardware is involved. The analysis that will later read real captures is run here on a
simulated chain whose truth is known, to obtain (A) the values to expect for several amplifier
shapes, (B) the precision that a record length gives, (C) what the radio must deliver, (D) how
well the amplifier characteristic is recovered and how well it predicts the leakage sweeps,
(E) how well an array is reproduced by playing its elements one after another through one chain,
(F) the acceptance statistics E1 to E3 of the measurement plan on complete simulated records and
(G) damaged captures that the analysis must refuse.

    uv run python scripts/c3_bench_dryrun.py            # full run, tens of minutes
    uv run python scripts/c3_bench_dryrun.py --quick    # short records, for the CI smoke run
"""

import argparse
import json
import time
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.signal import periodogram

from satisac import bench, pa, scenarios, study, waveform
from satisac.designs.constant_envelope import drive_for_amplitude, solve_blocks
from satisac.designs.firstorder import solve_first_order
from satisac.symbols import draw

SEED = 20261222
LIMITS_DB = (24.0, 30.0, 36.0)
CLIPS_DB = (-6.0, -3.0, 0.0, 3.0)
X_SAT = 0.16  # saturation 16 dB below converter full scale: room for the peaks of every probe
PILOT_DBFS = 20.0 * np.log10(X_SAT) - 20.0  # pilot 20 dB below the saturation drive
PATH = 0.5 * np.exp(0.8j)
# where the adjacent channels lie: the 20 MHz channel of the study's main case. Of its rules only
# the leakage ratio is looked at here; the mask allows more drive for the two unclipped families
OCCUPANCY = scenarios.S8.occupancy
EMISSION = waveform.EmissionLimit(scenarios.ACLR_MIN_BELOW_10GHZ_DB, occupancy=OCCUPANCY)

# pass thresholds of the dry run, set with version 0.3 of the plan, before any measurement
TOL_FIT_P = 0.05  # relative error of the fitted smoothness, memoryless Rapp truth
TOL_FIT_XSAT = 0.02  # relative error of the fitted saturation amplitude
TOL_FIT_DEG = 1.0  # error of the fitted phase shift, memoryless Rapp truth
TOL_P1DB_DB = 0.3  # input 1 dB compression point against the closed form of the Rapp law
TOL_SWEEP_DB = 0.2  # measured permitted output power against an independent computation
TOL_PREDICT_DB = 0.2  # predicted minus measured permitted output power, memoryless truth
TOL_ARRAY_SINDR_DB = 0.2  # emulated minus direct, typical chain
TOL_ARRAY_GS_DB = 0.1

TRUTH_CHECK = "against known truth"
SELF_CHECK = "self-consistency"
REFUSAL_CHECK = "must be refused"


@dataclass(frozen=True)
class Expanding:
    """Rapp law whose gain rises by ``depth_db`` above amplitudes of about ``width``."""

    s: float
    depth_db: float
    width: float

    def complex_gain(self, r2, xp=np):
        rise = self.depth_db * (1.0 - np.exp(-r2 / self.width**2))
        return pa.Rapp(self.s).complex_gain(r2) * 10.0 ** (rise / 20.0)


@dataclass(frozen=True)
class EarlyPhase:
    """Rapp law whose phase turns at small amplitudes: ``deg v / (v0 + v)``, not ``v / (1 + v)``."""

    s: float
    deg: float
    v0: float

    def complex_gain(self, r2, xp=np):
        return pa.Rapp(self.s).complex_gain(r2) * np.exp(
            1j * np.deg2rad(self.deg) * r2 / (self.v0 + r2)
        )


def db(x) -> float:
    return float(10.0 * np.log10(x))


def stream(name: str, index: int = 0) -> np.random.Generator:
    """Independent generator per named purpose; no dependence on Python's hash seed."""
    return np.random.default_rng([SEED, sum(ord(c) * (i + 1) for i, c in enumerate(name)), index])


def probe_wave(*args, **kwargs) -> bench.ProbeWave:
    """:func:`satisac.bench.probe_wave` with the leakage ratio measured as in the main case."""
    return bench.probe_wave(*args, occupancy=OCCUPANCY, **kwargs)


def radio_c3(alone_db: float, n_symbols: int = 2048) -> float:
    """Cubic coefficient with which the radio alone shows this leakage ratio for a Gaussian
    probe sent at the mean level of the saturation drive (X_SAT)."""
    wave = probe_wave("gaussian", n_symbols, stream("radio"))
    x = X_SAT * wave.x

    def ratio(c3):
        y = x / np.sqrt(1.0 + 2.0 * c3 * np.abs(x) ** 2)  # as in bench.Chain
        return waveform.aclr_db(y[None, :], wave.sps, wave.rolloff, OCCUPANCY)

    lo, hi = 0.0, 1e3 / np.max(np.abs(x)) ** 2
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ratio(mid) >= alone_db else (lo, mid)
    if abs(ratio(lo) - alone_db) > 0.05:
        raise ValueError(f"the transmitter model cannot show a leakage ratio of {alone_db} dB")
    return lo


def typical(**over) -> dict:
    """Imperfections assumed for a typical radio. They are assumptions, not measured values."""
    base = dict(
        x_sat=X_SAT,
        path=PATH,
        delay=0.31,
        rx_noise=abs(PATH) * 10 ** (-50 / 20),  # 50 dB below the saturation output
        tx_noise_dbfs=20 * np.log10(X_SAT) - 55.0,  # 55 dB below the saturation drive
        tx_c3=radio_c3(45.0),
        dac_bits=12,
        adc_bits=12,
        phase_noise_deg=0.5,
        image_db=45.0,
        dc_offset=abs(PATH) * 10 ** (-45 / 20),
        gain_jitter_db=0.2,
        phase_jitter_deg=180.0,
    )
    return base | over


TYPICAL_TEXT = (
    "receiver noise 50 dB below the saturation output, transmitter noise floor 55 dB below the "
    "saturation drive, radio alone "
    "leaking at 45 dB, 12-bit converters, phase noise 0.5° rms, image -45 dB, offset -45 dB, "
    "gain drift 0.2 dB rms and arbitrary phase between captures"
)


def fmt(x, digits=2, sign=False) -> str:
    if x is None:
        return "–"
    return f"{x:+.{digits}f}" if sign else f"{x:.{digits}f}"


def table(header, rows) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


# ----------------------------------------------------------------------------- A: expected values
AMPS = (
    ("Rapp s = 1", dict(amp=pa.Rapp(1.0))),
    ("Rapp s = 2", dict(amp=pa.Rapp(2.0))),
    ("Rapp s = 3", dict(amp=pa.Rapp(3.0))),
    ("Rapp s = 5", dict(amp=pa.Rapp(5.0))),
    ("soft limiter", dict(amp=pa.SoftLimiter())),
    ("Rapp s = 2, phase 10°", dict(amp=pa.Rapp(2.0), am_pm_deg=10.0)),
    ("Rapp s = 2, phase 20°", dict(amp=pa.Rapp(2.0), am_pm_deg=20.0)),
    ("Rapp s = 2, phase 40°", dict(amp=pa.Rapp(2.0), am_pm_deg=40.0)),
    ("Rapp s = 2, phase 60°", dict(amp=pa.Rapp(2.0), am_pm_deg=60.0)),
)


def probes(n_symbols: int, name: str) -> dict:
    out = {
        "gaussian": probe_wave("gaussian", n_symbols, stream(name, 0)),
        "ce": probe_wave("ce", n_symbols, stream(name, 1)),
    }
    for clip in CLIPS_DB:
        out[f"clip{clip:+.0f}"] = probe_wave("gaussian", n_symbols, stream(name, 0), clip_db=clip)
    return out


def section_a(n_symbols: int) -> dict:
    waves = probes(n_symbols, "A")
    rows = []
    for label, kw in AMPS:
        chain = bench.Chain(**kw)
        for limit in LIMITS_DB:
            got = {k: bench.predict(chain, w, limit) for k, w in waves.items()}
            clips = {k: v for k, v in got.items() if k.startswith("clip") and v is not None}
            best = max(clips, key=lambda k: clips[k]["p_out_db"]) if clips else None
            rows.append(
                {
                    "amp": label,
                    "limit_db": limit,
                    "gaussian": got["gaussian"],
                    "ce": got["ce"],
                    "clips": {k: got[k] for k in got if k.startswith("clip")},
                    "best_clip": best,
                }
            )
    return {
        "n_symbols": n_symbols,
        "occupancy": OCCUPANCY,
        "papr_db": {k: w.papr_db for k, w in waves.items()},
        "rows": rows,
    }


# ----------------------------------------------------------------------------- B: precision
def section_b(lengths, n_seeds: int, n_truth: int, truth_records: int) -> dict:
    chain = bench.Chain(pa.Rapp(2.0))
    truth, truth_se = {}, {}
    for i, k in enumerate(("gaussian", "ce")):
        waves = (probe_wave(k, n_truth, stream("B-truth", 2 * j + i)) for j in range(truth_records))
        values = [bench.predict(chain, w, 24.0)["p_out_db"] for w in waves]
        truth[k], truth_se[k] = bench.mean_and_error(values)
    rows = []
    for length in lengths:
        vals = {"gaussian": [], "ce": []}
        for seed in range(n_seeds):
            for i, kind in enumerate(vals):
                wave = probe_wave(kind, length, stream(f"B-{length}", 2 * seed + i))
                vals[kind].append(bench.predict(chain, wave, 24.0)["p_out_db"])
        g, c = np.asarray(vals["gaussian"]), np.asarray(vals["ce"])
        rows.append(
            {
                "n_symbols": length,
                "gaussian_bias_db": float(g.mean() - truth["gaussian"]),
                "gaussian_std_db": float(g.std(ddof=1)),
                "ce_bias_db": float(c.mean() - truth["ce"]),
                "ce_std_db": float(c.std(ddof=1)),
                "ratio_mean_db": float((c - g).mean()),
                "ratio_std_db": float((c - g).std(ddof=1)),
            }
        )
    # interpolation error of a stepped sweep against the bisection on the same probe
    steps = []
    real = bench.Chain(pa.Rapp(2.0), x_sat=0.05, path=PATH)  # head room for +6 dB
    sat_out = 20 * np.log10(abs(PATH))
    for kind in ("gaussian", "ce"):
        wave = probe_wave(kind, lengths[-1], stream("B-step", 0))
        exact = bench.predict(real, wave, 24.0)
        for step in (2.0, 1.0, 0.5, 0.25):
            levels = 20 * np.log10(0.05) + exact["drive_db"] + 0.37 + np.arange(-6.0, 6.01, step)
            got = bench.permitted_from_sweep(
                bench.sweep(real, wave, levels, stream("B-step", 1), periods=1), 24.0
            )
            steps.append(
                {
                    "kind": kind,
                    "step_db": step,
                    "error_db": got["p_out_db"] - sat_out - exact["p_out_db"],
                }
            )
    return {
        "truth": truth,
        "truth_se": truth_se,
        "truth_records": truth_records,
        "truth_symbols": n_truth,
        "n_seeds": n_seeds,
        "rows": rows,
        "steps": steps,
    }


# ----------------------------------------------------------------------------- C: radio
def window(predicted: dict, wave) -> np.ndarray:
    """Levels of one sweep that covers both limits, from the predicted levels per limit (dBFS)."""
    levels = bench.sweep_levels(predicted[30.0], predicted[24.0])
    return levels[levels + wave.papr_db < bench.MAX_PEAK_DBFS]  # keep the peaks below full scale


def usable(got: dict | None) -> bool:
    """A permitted value that may enter a comparison: bracketed, and the only crossing."""
    return got is not None and not got["censored"] and got["n_crossings"] == 1


def measure(chain, waves, name, periods, subtract) -> dict:
    """Permitted output power of the two families from one pilot-referenced sweep per family, dB
    relative to the saturation drive level (so: output power of a chain of unit small-signal
    gain), for both limits."""
    ideal = bench.Chain(pa.Rapp(2.0))
    sat = 20 * np.log10(X_SAT)
    out = {24.0: {}, 30.0: {}}
    for i, (kind, wave) in enumerate(waves.items()):
        centre = {lim: sat + bench.predict(ideal, wave, lim)["drive_db"] for lim in out}
        rows = bench.sweep(
            chain,
            wave,
            window(centre, wave),
            stream(name, i),
            periods,
            subtract,
            pilot_dbfs=PILOT_DBFS,
        )
        for lim in out:
            got = bench.permitted_from_sweep(rows, lim)
            out[lim][kind] = got["p_out_db"] - sat if usable(got) else None
    return out


LEAK_PHASES = {"0": 0.0, "90": np.pi / 2, "180": np.pi}


def leak(level_db: float, phase: float) -> complex:
    return 10 ** (-level_db / 20) * np.exp(1j * phase)


def section_c(n_symbols: int, periods: int) -> dict:
    waves = {k: probe_wave(k, n_symbols, stream("C", i)) for i, k in enumerate(("gaussian", "ce"))}
    base = dict(amp=pa.Rapp(2.0), x_sat=X_SAT, path=PATH)
    sat = abs(PATH)

    def variants():
        for snr in (20, 30, 40, 50):
            kw = dict(rx_noise=sat * 10 ** (-snr / 20))
            yield f"receiver noise {snr} dB below saturation output", [kw], False
            yield f"receiver noise {snr} dB below saturation output, floor subtracted", [kw], True
        for alone in (28, 30, 34, 40, 50):
            yield f"radio alone leaks at {alone} dB", [dict(tx_c3=radio_c3(alone))], False
        for level in (30, 36, 40, 50):
            yield (
                f"direct leak transmitter to receiver, {level} dB below the path, worst phase",
                [dict(leak=leak(level, phase)) for phase in LEAK_PHASES.values()],
                False,
            )
        for level in (40, 50, 60):
            kw = dict(tx_noise_dbfs=20 * np.log10(X_SAT) - level)
            yield f"transmitter noise floor {level} dB below the saturation drive", [kw], False
        for bits in (12, 10, 8):
            yield f"{bits}-bit transmit converter", [dict(dac_bits=bits)], False
        for dbfs in (-6, -20, -40):
            kw = dict(adc_bits=12, path=10 ** (dbfs / 20) * np.exp(0.8j))
            yield (
                f"12-bit receive converter, saturation output at {dbfs} dB full scale",
                [kw],
                False,
            )
        for deg in (0.3, 1.0, 3.0):
            yield f"phase noise {deg}° rms", [dict(phase_noise_deg=deg)], False
        for image in (40, 30):
            yield f"image {image} dB below the signal", [dict(image_db=float(image))], False
        yield "offset 40 dB below saturation output", [dict(dc_offset=sat * 0.01)], False
        yield "gain drift 0.5 dB rms between captures", [dict(gain_jitter_db=0.5)], False
        both = typical()
        del both["x_sat"], both["path"]
        yield "typical radio (all assumed imperfections together)", [both], True

    ref = measure(bench.Chain(**base), waves, "C-ref", 1, False)
    limits = {f"{lim:.0f}": {"reference": ref[lim], "rows": []} for lim in ref}
    for label, cases, subtract in variants():
        runs = [
            measure(bench.Chain(**(base | kw)), waves, "C-" + label, periods, subtract)
            for kw in cases
        ]
        for lim in ref:
            err = {"gaussian": [], "ce": [], "ratio": []}
            for got in (r[lim] for r in runs):
                for k in ("gaussian", "ce"):
                    err[k].append(None if got[k] is None else got[k] - ref[lim][k])
                both_ok = None not in (err["gaussian"][-1], err["ce"][-1])
                err["ratio"].append(err["ce"][-1] - err["gaussian"][-1] if both_ok else None)
            worst = {k: None if None in v else max(v, key=abs) for k, v in err.items()}
            limits[f"{lim:.0f}"]["rows"].append(
                {"case": label}
                | {f"{k}_db": v for k, v in worst.items()}
                | (
                    {"by_phase": dict(zip(LEAK_PHASES, err["gaussian"], strict=True))}
                    if len(cases) > 1
                    else {}
                )
            )
    return {"n_symbols": n_symbols, "periods": periods, "limits": limits}


# ----------------------------------------------------------------------------- D: characteristic
ECHO = (1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.2)  # 0.2 one symbol later
TRUTHS = (
    ("Rapp s = 2", dict(amp=pa.Rapp(2.0)), "rapp"),
    ("Rapp s = 1.2, phase 10°", dict(amp=pa.Rapp(1.2), am_pm_deg=10.0), "rapp"),
    ("Rapp s = 3, phase -5°", dict(amp=pa.Rapp(3.0), am_pm_deg=-5.0), "rapp"),
    ("soft limiter (limit of the Rapp law)", dict(amp=pa.SoftLimiter()), "memoryless"),
    (
        "Rapp s = 3 with 2 dB gain expansion",
        dict(amp=Expanding(3.0, 2.0, 0.15)),
        "not a Rapp law",
    ),
    (
        "Rapp s = 2, phase 10° turning at small drive",
        dict(amp=EarlyPhase(2.0, 10.0, 0.05)),
        "not a Rapp law",
    ),
    (
        "Rapp s = 2, echo 0.1 one sample after the amplifier",
        dict(amp=pa.Rapp(2.0), post_taps=(1.0, 0.1)),
        "other",
    ),
    (
        "Rapp s = 2, echo 0.1 one sample before the amplifier",
        dict(amp=pa.Rapp(2.0), pre_taps=(1.0, 0.1)),
        "other",
    ),
    (
        "Rapp s = 2, echo 0.2 one symbol after the amplifier",
        dict(amp=pa.Rapp(2.0), post_taps=ECHO),
        "other",
    ),
    (
        "Rapp s = 2, echo 0.2 one symbol before the amplifier",
        dict(amp=pa.Rapp(2.0), pre_taps=ECHO),
        "other",
    ),
    (
        "Rapp s = 2, direct leak 30 dB below the path, phase 0°",
        dict(amp=pa.Rapp(2.0), leak=leak(30, 0.0)),
        "other",
    ),
    (
        "Rapp s = 2, direct leak 30 dB below the path, phase 180°",
        dict(amp=pa.Rapp(2.0), leak=leak(30, np.pi)),
        "other",
    ),
    (
        "Rapp s = 2, direct leak 40 dB below the path, phase 0°",
        dict(amp=pa.Rapp(2.0), leak=leak(40, 0.0)),
        "other",
    ),
)


# main case in numbers: 20 MHz channel, 106 resource blocks of 180 kHz occupied (TS 38.101-5)
HALF = 0.625  # half the occupied band, in symbol rates
NEXT = 1.25 * 20.0 / (106 * 0.18)  # centre of the adjacent channel, in symbol rates


def independent_truth(kw: dict, wave, limit: float) -> float:
    """Permitted output power of the bare amplifier, dB relative to the saturation drive.

    Written without the leakage, prediction and pilot code of :mod:`satisac.bench`: spectrum from
    scipy, band edges as numbers (channel up to 0.625 symbol rates from the centre, adjacent
    channels 0.685 to 1.935), reference gain by regression on a constant-envelope waveform
    20 dB below saturation, which is what the pilot is.
    """
    amp, turn = kw["amp"], np.deg2rad(kw.get("am_pm_deg", 0.0))

    def respond(u):
        v = np.abs(u) ** 2
        return u * amp.complex_gain(v) * np.exp(1j * turn * v / (1 + v))

    def output(drive_db):
        return respond(10 ** (drive_db / 20) * wave.x)

    def excess(drive_db):
        f, s = periodogram(output(drive_db), fs=8.0, return_onesided=False, detrend=False)
        channel = np.sum(s[np.abs(f) <= HALF])
        up = np.sum(s[(f > NEXT - HALF) & (f <= NEXT + HALF)])
        down = np.sum(s[(f < HALF - NEXT) & (f >= -NEXT - HALF)])
        return 10 * np.log10(channel / max(up, down)) - limit

    drives = np.arange(-16.0, 8.1, 1.0)
    ex = np.array([excess(x) for x in drives])
    i = int(np.nonzero((ex[:-1] >= 0) & (ex[1:] < 0))[0][0])
    drive = brentq(excess, drives[i], drives[i + 1], xtol=1e-3)
    weak = 0.1 * probe_wave("ce", 1024, stream("D-pilot")).x
    pilot_gain = abs(np.vdot(weak, respond(weak)) / np.vdot(weak, weak))
    return db(np.mean(np.abs(output(drive)) ** 2)) - 20 * np.log10(pilot_gain)


def characterise(chain, probe, name: str, periods: int):
    """Gain curve in units of the pilot gain, from the probe sent as a frame at 1 dB overdrive."""
    fr = bench.sweep_frame(probe, 20 * np.log10(X_SAT) + 1.0, PILOT_DBFS)
    full_scale = None if chain.adc_bits is None else 1.0
    return bench.frame_curve(chain.run(fr.buffer, stream(name), periods), fr, full_scale=full_scale)


def predict_table(curve, wave, limit: float) -> dict | None:
    """Prediction from the measured curve itself; levels and powers in dB full scale."""
    model = bench.table_chain(*curve)
    # mean drive up to 3 dB below the largest measured amplitude: the peaks of the Gaussian
    # probe then leave the measured range and meet the held output
    hi = 20 * np.log10(model.amp.r_max) - 3.0
    return bench.predict(model, wave, limit, lo_db=hi - 30.0, hi_db=hi)


def section_d(n_symbols: int, periods: int) -> dict:
    probe = probe_wave("gaussian", n_symbols, stream("D-probe"))
    waves = {k: probe_wave(k, n_symbols, stream("D", i)) for i, k in enumerate(("gaussian", "ce"))}
    rows = []
    for label, kw, kind in TRUTHS:
        chain = bench.Chain(**typical(**kw))
        curve = characterise(chain, probe, "D-char-" + label, periods)
        fit = bench.fit_characteristic(*curve)
        p1 = bench.compression_point(curve[0], curve[1])
        s_true = getattr(kw["amp"], "p", None)
        row = {
            "truth": label,
            "kind": kind,
            "p": fit.p,
            "x_sat": fit.x_sat,
            "am_pm_deg": fit.am_pm_deg,
            "max_drive_db": fit.max_drive_db,
            "max_db": fit.max_db,
            "max_deg": fit.max_deg,
            "adequate": fit.adequate,
            "p1db_in_db": None if p1 is None else 20 * np.log10(p1["r_in"] / X_SAT),
            "p_true": s_true,
            "am_pm_true": kw.get("am_pm_deg", 0.0),
            # closed form of the Rapp law: gain (1 + r^(2s))^(-1/(2s)) = -1 dB
            "p1db_true_db": None
            if kind != "rapp"
            else 10 / s_true * np.log10(10 ** (s_true / 10) - 1),
            "compare": {},
        }
        for i, (family, wave) in enumerate(waves.items()):
            tab = {lim: predict_table(curve, wave, lim) for lim in (24.0, 30.0)}
            fitted = {lim: bench.predict(fit.chain(), wave, lim) for lim in tab}
            # the sweep is placed with the measured curve; with the fit if the curve has no value
            place = {
                lim: tab[lim]["drive_db"]
                if usable(tab[lim])
                else fitted[lim]["drive_db"] + 20 * np.log10(fit.x_sat)
                for lim in tab
            }
            got = bench.sweep(
                chain,
                wave,
                window(place, wave),
                stream("D-" + label, i),
                periods,
                subtract_noise=True,
                pilot_dbfs=PILOT_DBFS,
            )
            for lim in tab:
                meas = bench.permitted_from_sweep(got, lim)
                ok = usable(meas)
                peak = 10 ** (tab[lim]["drive_db"] / 20) * np.abs(wave.x) if tab[lim] else None
                row["compare"][f"{family}@{lim:.0f}"] = {
                    "fit_minus_measured_db": fitted[lim]["p_out_db"]
                    + 20 * np.log10(fit.a_sat)
                    - meas["p_out_db"]
                    if ok and usable(fitted[lim])
                    else None,
                    "table_minus_measured_db": tab[lim]["p_out_db"] - meas["p_out_db"]
                    if ok and usable(tab[lim])
                    else None,
                    "table_minus_measured_sdr_db": tab[lim]["sdr_db"] - meas["sdr_db"]
                    if ok and usable(tab[lim])
                    else None,
                    "table_beyond": None if peak is None else float(np.mean(peak > curve[0].max())),
                    "measured_minus_truth_db": meas["p_out_db"]
                    - 20 * np.log10(X_SAT)
                    - independent_truth(kw, wave, lim)
                    if ok and kind != "other"
                    else None,
                }
        rows.append(row)
    return {"n_symbols": n_symbols, "periods": periods, "rows": rows}


# ----------------------------------------------------------------------------- E: emulated array
def element_waves(scn, limits, gamma_db: float, n_symbols: int, ce_blocks: int, ce_symbols: int):
    """Amplifier-input waveforms (N, T) and user symbols of three signal families.

    ``linear``: the ideal-amplifier design for the output power of a Gaussian signal at its drive
    cap, driven with Gaussian symbols at that cap (2 dB design margin for the distortion).
    ``clipped``: the same waveform clipped and filtered at -6 dB, scaled to the largest drive
    that still meets the leakage limit. ``ce``: constant-envelope blocks of the study's design
    D4. These stand for the families; they are not the tuned designs of the study.
    """
    taps = waveform.rrc_taps(8, 12, 0.25)
    gamma = 10.0 ** (gamma_db / 10.0)
    out = {}
    res = solve_first_order(scn, gamma * 10**0.2, "per_element", p_elem=limits.p_gauss)
    if not res.feasible:
        raise RuntimeError("the linear design of the dry run is infeasible")
    s = draw("gaussian", (res.w.shape[1], n_symbols), stream("E-symbols"))
    x_lin = waveform.shape(res.w @ s, 8, taps)
    out["linear"] = (x_lin, s[: scn.k])
    clipped = waveform.clip_and_filter(x_lin, 8, 0.25, -6.0)

    def ratio(scale_db):
        y = pa.amplify(scn.amp, 10 ** (scale_db / 20) * clipped)
        return waveform.aclr_db(y, 8, 0.25, OCCUPANCY)

    lo, hi = -10.0, 15.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if ratio(mid) >= EMISSION.aclr_min_db else (lo, mid)
    out["clipped"] = (10 ** (lo / 20) * clipped, s[: scn.k])
    w_init = solve_first_order(scn, gamma, "per_element", p_elem=limits.p_out_max).w
    pooled = solve_blocks(
        scn, gamma, ce_blocks, ce_symbols, stream("E-ce"), a_out=limits.a_out, w_init=w_init
    )
    y = np.concatenate([b.y for b in pooled.blocks], axis=1)
    sym = np.concatenate([b.symbols for b in pooled.blocks], axis=1)
    r_in = drive_for_amplitude(scn.amp, pooled.a_out)
    out["ce"] = (waveform.shape(r_in * y / pooled.a_out, 8, taps), sym)
    return out


def section_e(
    gamma_db: float, n_symbols: int, ce_blocks: int, ce_symbols: int, char_symbols: int
) -> dict:
    amp = pa.Rapp(2.0)
    scn = scenarios.build("s8_nadir", amp, n_users=4, spacing_bw=1.5, target_offset_bw=(0.75, -0.9))
    limits = study.drive_limits(amp, EMISSION)
    start = time.perf_counter()
    waves = element_waves(scn, limits, gamma_db, n_symbols, ce_blocks, ce_symbols)
    design_seconds = time.perf_counter() - start
    quiet = abs(PATH) * 10**-1.5
    other = dict(amp=pa.Rapp(1.2), am_pm_deg=10.0)
    chains = (
        ("ideal chain", dict(amp=amp, x_sat=X_SAT, path=PATH), True),
        ("typical radio", typical(amp=amp), True),
        ("typical radio, phase noise 2° rms", typical(amp=amp, phase_noise_deg=2.0), False),
        (
            "typical radio, receiver noise 30 dB below saturation",
            typical(amp=amp, rx_noise=quiet),
            False,
        ),
        ("typical radio, other amplifier (Rapp s = 1.2, phase 10°)", typical(**other), True),
    )
    probe = probe_wave("gaussian", char_symbols, stream("E-probe"))
    rows = []
    for label, kw, checked in chains:
        chain = bench.Chain(**kw)
        # the emulation is given the saturation amplitude fitted on the same chain, not the truth
        x_sat = bench.fit_characteristic(*characterise(chain, probe, "E-char-" + label, 2)).x_sat
        # without a phase shift the direct value comes from the study's own evaluation
        independent = chain.am_pm_deg == 0.0
        for family, (x_t, sym) in waves.items():
            if independent:
                direct = waveform.evaluate_waveform(
                    replace(scn, amp=chain.amp), x_t, sym, emission=EMISSION
                )
            else:
                direct = bench.evaluate_output(
                    scn, x_t, chain.nonlinearity(x_t), sym, emission=EMISSION
                )
            y_t = bench.sequential_array(
                chain, x_t, x_sat, stream("E-" + label + family), periods=2
            )
            emul = bench.evaluate_output(scn, x_t, y_t, sym, emission=EMISSION)
            rows.append(
                {
                    "chain": label,
                    "family": family,
                    "checked": checked,
                    "independent": independent,
                    "x_sat_error_db": 20 * np.log10(x_sat / X_SAT),
                    "direct": _array_record(scn, direct),
                    "emulated": _array_record(scn, emul),
                    "waveform_error_db": db(
                        np.mean(np.abs(y_t - chain.nonlinearity(x_t)) ** 2)
                        / np.mean(np.abs(chain.nonlinearity(x_t)) ** 2)
                    ),
                }
            )
    return {
        "gamma_db": gamma_db,
        "n": scn.n,
        "k": scn.k,
        "n_symbols": n_symbols,
        "design_seconds": design_seconds,
        "captures_per_family": scn.n,
        "rows": rows,
    }


def _array_record(scn, ev) -> dict:
    return {
        "min_sindr_db": db(ev.sindr.min()),
        "gs_db": db(ev.sensing_gain / scn.n**2),
        "aclr_db": ev.aclr_db,
        "obo_db": db(1.0 / np.mean(ev.p_out)),
    }


# ----------------------------------------------------------------------------- F: acceptance
RATIO_STD_DB = 0.054  # single-pair standard deviation of the ratio, 4096 symbols, if B has no row
TRUE_RATIOS_DB = (1.25, 1.5, 1.6, 1.8, 2.0)


def decision_probabilities(std_db: float, trials: int, n: int = 8) -> list[dict]:
    """How often each verdict of E1a is reached for a given true ratio, with the one repetition."""
    out = []
    for true in TRUE_RATIOS_DB:
        rng = stream("F-decide", int(round(100 * true)))
        count = dict.fromkeys(("supported", "refuted", "partial", "undecided"), 0)
        repeated = 0
        for _ in range(trials):
            values = true + std_db * rng.standard_normal(2 * n)
            verdict = bench.ratio_verdict(values[:n], true)["advantage"]
            if verdict == "repeat":
                repeated += 1
                verdict = bench.ratio_verdict(values, true, pooled=True)["advantage"]
            count[verdict] += 1
        out.append(
            {"true_db": true, "repeated": repeated / trials}
            | {k: v / trials for k, v in count.items()}
        )
    return out


def section_f(n_symbols: int, periods: int, n_records: int, std_db: float, trials: int) -> dict:
    """The planned evaluation from capture to verdict, on a memoryless amplifier and on one with
    strong memory, for which E3 must not find the memoryless model adequate."""
    cases = (
        ("Rapp s = 2", dict(amp=pa.Rapp(2.0)), True),
        ("Rapp s = 2, echo 0.2 one symbol before the amplifier", None, False),
    )
    families = (("gaussian", None), ("ce", None), ("gaussian", -6.0))
    names = ("gaussian", "ce", "clip-6")
    out = []
    for label, kw, memoryless in cases:
        chain = bench.Chain(**typical(**(kw or dict(amp=pa.Rapp(2.0), pre_taps=ECHO))))
        probe = probe_wave("gaussian", max(n_symbols, 2048), stream("F-probe"))
        curve = characterise(chain, probe, "F-char-" + label, periods)
        diff = {f"{k}@{lim:.0f}": [] for k in names for lim in (24.0, 30.0)}
        measured, predicted, sdr = ({k: [] for k in diff} for _ in range(3))
        for rec in range(n_records):
            for i, (name, (kind, clip)) in enumerate(zip(names, families, strict=True)):
                # the clipped probe carries the symbols of the Gaussian one of the same record
                wave = probe_wave(kind, n_symbols, stream("F-" + kind, rec), clip_db=clip)
                pred = {lim: predict_table(curve, wave, lim) for lim in (24.0, 30.0)}
                rows = bench.sweep(
                    chain,
                    wave,
                    window({lim: v["drive_db"] for lim, v in pred.items()}, wave),
                    stream(f"F-{label}-{rec}", i),
                    periods,
                    subtract_noise=True,
                    pilot_dbfs=PILOT_DBFS,
                )
                for lim, p in pred.items():
                    got, key = bench.permitted_from_sweep(rows, lim), f"{name}@{lim:.0f}"
                    if not usable(got) or not usable(p):
                        raise RuntimeError(f"section F: no value for {key} of {label}")
                    measured[key].append(got["p_out_db"])
                    predicted[key].append(p["p_out_db"])
                    diff[key].append(p["p_out_db"] - got["p_out_db"])
                    sdr[key].append((got["sdr_db"], p["sdr_db"]))

        def paired(values, one, two, lim):
            return np.subtract(values[f"{one}@{lim}"], values[f"{two}@{lim}"])

        e1 = {
            lim: bench.ratio_verdict(
                paired(measured, "ce", "gaussian", lim),
                float(np.mean(paired(predicted, "ce", "gaussian", lim))),
            )
            for lim in ("24", "30")
        }
        e2 = bench.clipping_verdict(
            paired(measured, "clip-6", "ce", "24"),
            float(np.mean(paired(predicted, "clip-6", "ce", "24"))),
        )
        chain_check = bench.clipping_chain_check(
            [m for m, _ in sdr["ce@24"]], [m for m, _ in sdr["clip-6@24"]]
        )
        means = {k: float(np.mean(v)) for k, v in diff.items()}  # over the records, before E3
        out.append(
            {
                "case": label,
                "memoryless": memoryless,
                "e1": e1,
                "e2": e2,
                "e2b": chain_check,
                "e3": bench.model_verdict(means),
                "differences_db": means,
                "sdr_db": {k: [float(x) for x in np.mean(v, axis=0)] for k, v in sdr.items()},
            }
        )
    return {
        "n_symbols": n_symbols,
        "periods": periods,
        "n_records": n_records,
        "ratio_std_db": std_db,
        "decisions": decision_probabilities(std_db, trials),
        "rows": out,
    }


# ----------------------------------------------------------------------------- G: refusals
def section_g(n_symbols: int) -> dict:
    """Captures with a defect that the analysis does not correct: each must raise an error."""
    wave = probe_wave("gaussian", n_symbols, stream("G"))
    fr = bench.sweep_frame(wave, 20 * np.log10(X_SAT) - 1.5, PILOT_DBFS)
    n, periods = fr.buffer.size, 5

    def capture(**kw):
        return bench.Chain(**typical(amp=pa.Rapp(2.0), **kw)).run(
            fr.buffer, stream("G-run"), periods
        )

    def lost(count):
        c = capture()
        at = int(2.4 * n)
        return np.concatenate([c[:at], c[at + count :]])[: (periods - 1) * n]

    def sweep_analysis(c):
        return bench.measure_frame(c, fr, wave, full_scale=1.0)

    probe = bench.sweep_frame(wave, 20 * np.log10(X_SAT) + 1.0, PILOT_DBFS)

    def characterisation(path):
        chain = bench.Chain(**typical(amp=pa.Rapp(2.0), path=path))
        return chain.run(probe.buffer, stream("G-char"), periods)

    def curve_analysis(c):
        return bench.frame_curve(c, probe, full_scale=1.0)

    drift = 1e6 * 0.9 / n  # 0.9 samples per period: the order of 25 ppm for the planned frame
    cases = (
        ("undamaged capture", lambda: capture(), False),
        ("one lost sample", lambda: lost(1), True),
        ("40 lost samples", lambda: lost(40), True),
        ("sample clocks 0.9 samples per period apart", lambda: capture(sro_ppm=drift), True),
        ("carrier offset 0.6 cycles per period", lambda: capture(cfo=0.6 / n), True),
        ("carrier offset 1.6 cycles per period", lambda: capture(cfo=1.6 / n), True),
        ("one period only", lambda: capture()[:n], True),
        ("saturation output 1.1 times receiver full scale", lambda: capture(path=1.1), True),
    )
    cases = [(*case, sweep_analysis) for case in cases] + [
        ("undamaged characterisation", lambda: characterisation(PATH), False, curve_analysis),
        (
            "characterisation, saturation output 1.1 times receiver full scale",
            lambda: characterisation(1.1),
            True,
            curve_analysis,
        ),
    ]
    rows = []
    for label, make, refuse, analyse in cases:
        try:
            analyse(make())
            message = None
        except bench.CaptureError as err:
            message = str(err)
        rows.append({"case": label, "refuse": refuse, "message": message})
    return {"n_symbols": n_symbols, "rows": rows}


# ----------------------------------------------------------------------------- report
def report(data: dict) -> tuple[str, list[str]]:
    checks = []  # (kind, name, passed)

    def check(kind, name, passed):
        checks.append((kind, name, bool(passed)))

    a, b, c, d, e, f, g = (data[k] for k in "ABCDEFG")
    out = [
        "# C3 bench measurement: dry run on simulated captures",
        "",
        "Produced by `scripts/c3_bench_dryrun.py`"
        + (" (quick mode)" if data["quick"] else "")
        + ".",
        "No hardware was used: every number below comes from a simulated chain. The radio",
        'imperfections called "typical" are assumptions, not measured values of any device:',
        TYPICAL_TEXT + ".",
        "Output powers are in dB relative to the saturation output power of the amplifier.",
        "",
        "## A. Values to expect: permitted output power at a leakage limit",
        "",
        f"Noise-free memoryless amplifier, {a['n_symbols']} symbols, root-raised-cosine pulse",
        "(roll-off 0.25), leakage ratio as in the study's main case: worse adjacent channel, occupied",
        f"band {100 * a['occupancy']:.1f} % of the channel bandwidth. The study's other rules (emission mask,",
        "error-vector magnitude) are not applied to the probes. `SDR` is the",
        "in-band signal-to-distortion ratio after the matched filter at the permitted power.",
        "Peak-to-average power ratio of the probes: "
        + ", ".join(f"{k} {v:.1f} dB" for k, v in a["papr_db"].items())
        + ".",
        "",
    ]

    def power(v):
        if v is None:
            return "–"
        return fmt(v["p_out_db"]) + (" (≥)" if v["censored"] else "")

    rows = []
    for r in a["rows"]:
        ga, ce = r["gaussian"], r["ce"]
        rows.append(
            [
                r["amp"],
                f"{r['limit_db']:.0f}",
                power(ga),
                power(ce),
                fmt(ce["p_out_db"] - ga["p_out_db"], sign=True) if ga and ce else "–",
                fmt(ga["drive_db"], sign=True) if ga else "–",
                fmt(ce["drive_db"], sign=True) if ce else "–",
                " / ".join(fmt(v["sdr_db"], 1) if v else "–" for v in (ga, ce)),
            ]
        )
    out.append(
        table(
            [
                "amplifier",
                "limit [dB]",
                "Gaussian [dB]",
                "const. envelope [dB]",
                "CE − Gaussian [dB]",
                "drive Gaussian [dB]",
                "drive CE [dB]",
                "SDR Gaussian / CE [dB]",
            ],
            rows,
        )
    )
    main = next(r for r in a["rows"] if r["amp"] == "Rapp s = 2" and r["limit_db"] == 24.0)
    by_limit = {}
    for r in a["rows"]:
        if r["ce"] and r["gaussian"] and not r["amp"].endswith(("40°", "60°")):
            by_limit.setdefault(r["limit_db"], []).append(
                r["ce"]["p_out_db"] - r["gaussian"]["p_out_db"]
            )
    out += [
        "",
        "Reading. For the amplifier model of the study (Rapp s = 2) and the limit of 24 dB the shaped",
        f"constant-envelope probe may radiate {main['ce']['p_out_db'] - main['gaussian']['p_out_db']:.2f} dB"
        " more than the Gaussian probe. Over the amplifier shapes of the table with a phase shift of at"
        " most 20° the ratio lies between "
        + "; ".join(
            f"{min(v):.2f} and {max(v):.2f} dB at {k:.0f} dB" for k, v in sorted(by_limit.items())
        )
        + ". It is larger for the rows with 40° and 60°.",
        "",
        "Clipped and filtered Gaussian probe (clip level in dB relative to its root-mean-square",
        "amplitude): permitted output power / in-band SDR, both in dB. The SDR includes the clipping",
        "noise, which is why a hard clip buys output power at the price of in-band quality.",
        "",
    ]
    clip_keys = [f"clip{cl:+.0f}" for cl in CLIPS_DB]
    out.append(
        table(
            ["amplifier", "limit [dB]"]
            + [f"clip {cl:+.0f} dB" for cl in CLIPS_DB]
            + ["const. envelope"],
            [
                [r["amp"], f"{r['limit_db']:.0f}"]
                + [
                    "–"
                    if r["clips"][k] is None
                    else f"{power(r['clips'][k])} / {r['clips'][k]['sdr_db']:.1f}"
                    for k in clip_keys
                ]
                + [f"{power(r['ce'])} / {r['ce']['sdr_db']:.1f}" if r["ce"] else "–"]
                for r in a["rows"]
                if r["limit_db"] == 24.0 or r["amp"] == "Rapp s = 2"
            ],
        )
    )
    out += [
        "",
        "## B. Precision from the record length",
        "",
        f"Rapp s = 2, limit 24 dB. Each row: {b['n_seeds']} independent probes of that length;",
        f"bias against the mean of {b['truth_records']} records of {b['truth_symbols']} symbols"
        f" (Gaussian {b['truth']['gaussian']:.3f} dB, constant envelope {b['truth']['ce']:.3f} dB; standard"
        f" errors {b['truth_se']['gaussian']:.3f} and {b['truth_se']['ce']:.3f} dB).",
        "",
        table(
            ["symbols", "Gaussian bias / std [dB]", "CE bias / std [dB]", "ratio mean / std [dB]"],
            [
                [
                    r["n_symbols"],
                    f"{r['gaussian_bias_db']:+.3f} / {r['gaussian_std_db']:.3f}",
                    f"{r['ce_bias_db']:+.3f} / {r['ce_std_db']:.3f}",
                    f"{r['ratio_mean_db']:.3f} / {r['ratio_std_db']:.3f}",
                ]
                for r in b["rows"]
            ],
        ),
        "",
        "Error of a stepped drive sweep with linear interpolation against bisection on the same probe:",
        "",
        table(
            ["probe", "step [dB]", "error of the permitted output power [dB]"],
            [[s["kind"], f"{s['step_db']:.2f}", f"{s['error_db']:+.3f}"] for s in b["steps"]],
        ),
        "",
        "## C. What the radio must deliver",
        "",
        f"Rapp s = 2, {c['n_symbols']} symbols, {c['periods']} periods per capture, sweep step 0.5 dB, saturation",
        f"drive at {20 * np.log10(X_SAT):.0f} dB full scale, every level sent as a frame with a pilot"
        f" at {PILOT_DBFS:.0f} dB full scale.",
        "Each row changes one property of the chain; the entries are the errors of the measured",
        "permitted output power against the ideal chain (same probes), and of their ratio. One sweep",
        "per signal covers both limits: from 2 dB below the level expected at 30 dB to 2 dB above the",
        "one expected at 24 dB. The error of a direct leak depends on its phase and changes sign: the",
        "rows give the largest error over the phases 0°, 90° and 180°, for a leak with the delay of the",
        "path (another delay was not simulated).",
        '"Radio alone leaks at X dB" is the leakage ratio of a Gaussian probe that the radio shows',
        "without amplifier at the mean level of the saturation drive (a compression that is cubic to",
        "first order and saturates).",
    ]
    for limit, block in c["limits"].items():
        out += [
            "",
            f"Limit {limit} dB (ideal chain: Gaussian {block['reference']['gaussian']:.2f} dB,"
            f" constant envelope {block['reference']['ce']:.2f} dB):",
            "",
            table(
                ["chain", "Gaussian [dB]", "CE [dB]", "ratio [dB]"],
                [
                    [
                        r["case"],
                        fmt(r["gaussian_db"], 2, True),
                        fmt(r["ce_db"], 2, True),
                        fmt(r["ratio_db"], 2, True),
                    ]
                    for r in block["rows"]
                ],
            ),
            "",
            "Gaussian error for a leak at the phases "
            + " / ".join(f"{p}°" for p in LEAK_PHASES)
            + ": "
            + "; ".join(
                r["case"].split(", ")[1].removesuffix(" below the path")
                + " "
                + " / ".join(fmt(v, 2, True) for v in r["by_phase"].values())
                for r in block["rows"]
                if "by_phase" in r
            )
            + " dB.",
        ]
    out += [
        "",
        "A dash means that the sweep did not bracket the limit exactly once: no level met it, every",
        "level met it, or noise at the low levels produced more than one crossing.",
        "",
        "## D. Recovering the amplifier characteristic and predicting the sweeps",
        "",
        f"Typical radio. Characterisation probe: Gaussian, {d['n_symbols']} symbols, mean drive 1 dB above",
        f"saturation, {d['periods']} periods, sent as a frame with the pilot of the sweeps, so that curve and",
        "sweep refer to the same small-signal gain. The fitted law is a Rapp amplitude curve with a phase",
        "term; the 1 dB compression point is read from the measured curve without a model. `largest",
        "error` is the largest error of the fitted law in any amplitude bin above the pilot level; the law",
        f"is rejected beyond {bench.FIT_MAX_DB} dB or {bench.FIT_MAX_DEG:.0f}°.",
        "",
    ]
    rows = []
    for r in d["rows"]:
        rows.append(
            [
                r["truth"],
                fmt(r["p"]),
                fmt(20 * np.log10(r["x_sat"] / X_SAT), 2, True),
                fmt(r["am_pm_deg"], 1, True),
                fmt(r["p1db_in_db"], 2, True) + " / " + fmt(r["p1db_true_db"], 2, True),
                fmt(r["max_drive_db"], 1, True),
                f"{r['max_db']:.2f} / {r['max_deg']:.1f}",
                "yes" if r["adequate"] else "no",
            ]
        )
        if r["kind"] == "rapp":
            name = f"D, {r['truth']}: "
            check(TRUTH_CHECK, name + "smoothness", abs(r["p"] / r["p_true"] - 1) <= TOL_FIT_P)
            check(TRUTH_CHECK, name + "saturation", abs(r["x_sat"] / X_SAT - 1) <= TOL_FIT_XSAT)
            check(
                TRUTH_CHECK,
                name + "phase",
                abs(r["am_pm_deg"] - r["am_pm_true"]) <= TOL_FIT_DEG,
            )
            check(
                TRUTH_CHECK,
                name + "1 dB compression point",
                r["p1db_in_db"] is not None
                and abs(r["p1db_in_db"] - r["p1db_true_db"]) <= TOL_P1DB_DB,
            )
            check(TRUTH_CHECK, name + "law accepted", r["adequate"])
        if r["kind"] == "not a Rapp law":
            check(REFUSAL_CHECK, f"D, {r['truth']}: fitted law rejected", not r["adequate"])
    out += [
        table(
            [
                "true amplifier",
                "fitted s",
                "fitted saturation drive, error [dB]",
                "fitted phase [°]",
                "1 dB compression, input: read / closed form [dB rel. saturation drive]",
                "largest drive in data [dB]",
                "largest error [dB] / [°]",
                "law accepted",
            ],
            rows,
        ),
        "",
        "Permitted output power predicted from the amplifier characteristic minus the one measured by",
        "a pilot-referenced drive sweep on the same chain (floor subtracted), in dB. `fit` uses the",
        "fitted Rapp law with phase term, `table` the measured gain curve itself (no law assumed;",
        "beyond the largest measured amplitude the output is held, which concerns at most "
        + f"{100 * max(x['table_beyond'] or 0 for r in d['rows'] for x in r['compare'].values()):.2f} %"
        + " of the samples).",
        "`truth` is the measured value minus the one computed for the bare amplifier with a separate",
        "leakage function; prediction and sweep share the leakage definition, so their difference is a",
        "self-consistency check only.",
        "With an echo of one symbol before the amplifier the gain is no longer a function of the",
        "instantaneous amplitude, and the predictions depart from the measurement by several tenths",
        "of a dB: that departure is what the measurement looks for when it asks whether a memoryless",
        "model is adequate. A dash in a `fit` or `table` entry means that the model or the sweep did not",
        "cross the limit exactly once; in a `truth` entry, that the chain is not a bare amplifier.",
        "",
    ]
    keys = ("gaussian@24", "ce@24", "gaussian@30", "ce@30")
    rows = []
    for r in d["rows"]:
        cells = [r["truth"]]
        for key in keys:
            cmp_ = r["compare"][key]
            fit_d, tab_d, true_d = (
                cmp_[k]
                for k in (
                    "fit_minus_measured_db",
                    "table_minus_measured_db",
                    "measured_minus_truth_db",
                )
            )
            cells.append(" / ".join(fmt(v, 2, True) for v in (fit_d, tab_d, true_d)))
            name = f"D, {r['truth']}, {key}: "
            if r["kind"] == "rapp":
                ok = fit_d is not None and abs(fit_d) <= TOL_PREDICT_DB
                check(SELF_CHECK, name + "fit prediction", ok)
            if r["kind"] != "other":
                ok = tab_d is not None and abs(tab_d) <= TOL_PREDICT_DB
                check(SELF_CHECK, name + "table prediction", ok)
                ok = true_d is not None and abs(true_d) <= TOL_SWEEP_DB
                check(TRUTH_CHECK, name + "sweep", ok)
        rows.append(cells)
    out += [
        table(
            [
                "true amplifier",
                "Gaussian, 24 dB: fit / table / truth",
                "CE, 24 dB: fit / table / truth",
                "Gaussian, 30 dB: fit / table / truth",
                "CE, 30 dB: fit / table / truth",
            ],
            rows,
        ),
        "",
        "In-band SDR predicted from the measured curve minus the one measured at the permitted power, in",
        "dB (descriptive; ripple and echoes count as distortion in the measured value, see Section F):",
        "",
        table(
            ["true amplifier", "Gaussian, 24 dB", "CE, 24 dB", "Gaussian, 30 dB", "CE, 30 dB"],
            [
                [r["truth"]]
                + [fmt(r["compare"][k]["table_minus_measured_sdr_db"], 2, True) for k in keys]
                for r in d["rows"]
            ],
        ),
        "",
        "## E. An array from one chain: elements played one after another",
        "",
        f"Scenario of the study's main case ({e['n']} elements, {e['k']} users), SINDR target"
        f" {e['gamma_db']:.0f} dB, {e['n_symbols']} symbols; {e['captures_per_family']} captures per signal family.",
        "`direct` applies the amplifier of the chain to all elements in software; `emulated` plays each",
        "element through the simulated chain, removes path, delay and drift with the pilot, and combines.",
        "The emulation uses the saturation amplitude fitted on the same chain. `direct` comes from the",
        "study's own evaluation; for the amplifier with a phase shift, which that evaluation does not",
        "know, it comes from the evaluation code of the bench (self-consistency only).",
        "The three families stand for the designs; they are not the tuned designs of the study, and",
        "these numbers are not results of the study.",
        "",
    ]
    rows = []
    for r in e["rows"]:
        dr, em = r["direct"], r["emulated"]
        ds, dg = em["min_sindr_db"] - dr["min_sindr_db"], em["gs_db"] - dr["gs_db"]
        rows.append(
            [
                r["chain"],
                r["family"],
                f"{dr['min_sindr_db']:.2f} / {em['min_sindr_db']:.2f}",
                f"{dr['gs_db']:.2f} / {em['gs_db']:.2f}",
                f"{dr['aclr_db']:.1f} / {em['aclr_db']:.1f}",
                f"{r['waveform_error_db']:.1f}",
                fmt(r["x_sat_error_db"], 2, True),
            ]
        )
        if r["checked"]:
            kind = TRUTH_CHECK if r["independent"] else SELF_CHECK
            ok = abs(ds) <= TOL_ARRAY_SINDR_DB and abs(dg) <= TOL_ARRAY_GS_DB
            check(kind, f"E, {r['chain']}, {r['family']}", ok)
    out += [
        table(
            [
                "chain",
                "family",
                "min SINDR direct / emulated [dB]",
                "illumination direct / emulated [dB]",
                "leakage ratio direct / emulated [dB]",
                "waveform error [dB]",
                "fitted saturation, error [dB]",
            ],
            rows,
        ),
        "",
        "## F. Acceptance statistics of the plan on simulated records",
        "",
        f"The planned evaluation from capture to verdict: {f['n_records']} records of {f['n_symbols']} symbols per",
        f"signal, {f['periods']} periods, typical radio, one sweep per record covering both limits, prediction",
        "from the measured curve (`table`). Thresholds: `EXPERIMENT_PLAN.md`, Section 2, version 0.3.",
        "",
        table(
            [
                "true amplifier",
                "E1: ratio ± SE, minus predicted [dB] (24 dB)",
                "E1a / E1b",
                "ratio ± SE [dB] (30 dB, descriptive)",
                "E2a: clip − CE ± SE, minus predicted [dB]",
                "E2a agrees / at least CE",
                "E2b: SDR, CE − clip [dB], chain check",
                "E3: largest difference of the record means [dB], where",
                "E3 adequate",
            ],
            [
                [
                    r["case"],
                    f"{r['e1']['24']['mean_db']:.2f} ± {r['e1']['24']['se_db']:.2f}, "
                    f"{r['e1']['24']['minus_predicted_db']:+.2f}",
                    f"{r['e1']['24']['advantage']} / {'yes' if r['e1']['24']['agrees'] else 'no'}",
                    f"{r['e1']['30']['mean_db']:.2f} ± {r['e1']['30']['se_db']:.2f}",
                    f"{r['e2']['mean_db']:+.2f} ± {r['e2']['se_db']:.2f}, "
                    f"{r['e2']['minus_predicted_db']:+.2f}",
                    " / ".join("yes" if r["e2"][k] else "no" for k in ("agrees", "at_least_ce")),
                    f"{r['e2b']['mean_db']:.1f}, {'passed' if r['e2b']['passed'] else 'failed'}",
                    f"{r['e3']['largest_db']:.2f}, {r['e3']['where']}",
                    "yes" if r["e3"]["adequate"] else "no",
                ]
                for r in f["rows"]
            ],
        ),
        "",
        "In-band SDR at the permitted power, measured / predicted, in dB. E2b (the clipped probe at least",
        "10 dB below the constant envelope) is set by the clipping in software if the amplifier has no",
        "memory: it checks the chain, not the amplifier. An echo lowers the SDR of the constant envelope",
        "and with it this difference, so its result in the row with the echo is not judged. No threshold is set for the in-band part of E3.",
        "",
        table(
            ["true amplifier"] + list(f["rows"][0]["sdr_db"]),
            [
                [r["case"]] + [" / ".join(fmt(x, 1) for x in v) for v in r["sdr_db"].values()]
                for r in f["rows"]
            ],
        ),
        "",
        "Probability of each verdict of E1a for a given true ratio: 8 pairs with a standard deviation of",
        f"{f['ratio_std_db']:.3f} dB per pair, the standard error estimated from the 8 pairs, one repetition with",
        "both runs pooled if the interval straddles a threshold (Monte Carlo, record noise only).",
        "",
        table(
            ["true ratio [dB]", "supported", "partial", "refuted", "undecided", "repeated"],
            [
                [f"{r['true_db']:.2f}"]
                + [
                    f"{r[k]:.3f}"
                    for k in ("supported", "partial", "refuted", "undecided", "repeated")
                ]
                for r in f["decisions"]
            ],
        ),
        "",
        "## G. Captures that must be refused",
        "",
        "The analysis corrects neither a sample-clock offset nor a carrier offset beyond half a cycle per",
        "period, and sees neither in a single period. It must refuse such captures, lost samples and",
        "receiver overload, in the sweeps and in the characterisation (an overloaded receiver looks like",
        "a compressing amplifier, which the fitted law does not reveal).",
        "",
        table(
            ["capture", "result"],
            [[r["case"], "accepted" if r["message"] is None else r["message"]] for r in g["rows"]],
        ),
        "",
    ]
    good = next(r for r in f["rows"] if r["memoryless"])
    bad = next(r for r in f["rows"] if not r["memoryless"])
    check(
        TRUTH_CHECK,
        f"F: E1a supported (true ratio {b['truth']['ce'] - b['truth']['gaussian']:.1f} dB)",
        good["e1"]["24"]["advantage"] == "supported",
    )
    check(SELF_CHECK, "F: E1b agreement with the prediction", good["e1"]["24"]["agrees"])
    check(SELF_CHECK, "F: E2a agreement with the prediction", good["e2"]["agrees"])
    check(SELF_CHECK, "F: E2b chain check for a memoryless amplifier", good["e2b"]["passed"])
    check(SELF_CHECK, "F: E3 adequate for a memoryless amplifier", good["e3"]["adequate"])
    check(REFUSAL_CHECK, "F: E3 not adequate for strong memory", not bad["e3"]["adequate"])
    for r in g["rows"]:
        kind = REFUSAL_CHECK if r["refuse"] else SELF_CHECK
        check(kind, f"G: {r['case']}", (r["message"] is not None) == r["refuse"])
    failures = [name for _, name, passed in checks if not passed]
    meaning = {
        TRUTH_CHECK: "the estimate is compared with a value computed by other code or in closed form: "
        "fitted law and 1 dB compression point of the Rapp amplifiers, measured permitted power of "
        "every memoryless amplifier (D), emulated array with an amplitude-only amplifier (E), E1a (F)",
        SELF_CHECK: "both sides share code (the leakage definition, the evaluation of the array), so a "
        "common error would not show: predictions against sweeps (D), array with a phase shift (E), "
        "E1b, E2 and E3 (F), undamaged captures (G)",
        REFUSAL_CHECK: "a wrong law, a memory effect or a damaged capture must be recognised (D, F, G)",
    }
    out += [
        "## Checks of this run",
        "",
        f"Tolerances: fitted smoothness {TOL_FIT_P:.0%}, saturation amplitude {TOL_FIT_XSAT:.0%}, phase"
        f" {TOL_FIT_DEG:.0f}°, 1 dB compression point {TOL_P1DB_DB} dB; sweep against truth {TOL_SWEEP_DB} dB;"
        f" prediction against sweep {TOL_PREDICT_DB} dB; array {TOL_ARRAY_SINDR_DB} dB (SINDR) and"
        f" {TOL_ARRAY_GS_DB} dB (illumination); F: thresholds of the plan.",
        "",
        table(
            ["kind", "passed", "meaning"],
            [
                [
                    kind,
                    f"{sum(ok for k, _, ok in checks if k == kind)} of {sum(k == kind for k, _, _ in checks)}",
                    text,
                ]
                for kind, text in meaning.items()
            ],
        ),
        "",
        "Descriptive, without a pass criterion: Sections A, B and C; in D the rows with an echo or a",
        'leak and every SDR; in E the rows "phase noise 2° rms" and "receiver noise 30 dB below',
        'saturation"; in F the 30 dB ratio, every SDR, E2b with the echo and the table of probabilities.',
        "",
        "Result: "
        + (
            f"all {len(checks)} checks of the table passed. The descriptive rows were not judged."
            if not failures
            else "FAILED: " + "; ".join(failures) + "."
        ),
        "",
    ]
    return "\n".join(out), failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("results/c3"))
    parser.add_argument("--only", default="ABCDEFG")
    args = parser.parse_args()
    q = args.quick
    data = {"quick": q, "seed": SEED}

    def ratio_std():
        """Standard deviation of one pair of 4096 symbols from section B, if this run has it."""
        rows = data.get("B", {}).get("rows", [])
        return next((r["ratio_std_db"] for r in rows if r["n_symbols"] == 4096), RATIO_STD_DB)

    plan = {
        "A": lambda: section_a(2048 if q else 16384),
        "B": lambda: section_b(
            (512, 1024) if q else (1024, 4096, 16384),
            4 if q else 16,
            4096 if q else 65536,
            2 if q else 8,
        ),
        "C": lambda: section_c(1024 if q else 4096, 2 if q else 4),
        "D": lambda: section_d(2048 if q else 8192, 2 if q else 4),
        "E": lambda: section_e(
            3.0, 256 if q else 1024, 1 if q else 3, 64 if q else 256, 2048 if q else 8192
        ),
        "F": lambda: section_f(
            1024 if q else 4096, 2 if q else 5, 3 if q else 8, ratio_std(), 500 if q else 20000
        ),
        "G": lambda: section_g(1024 if q else 4096),
    }
    cache = args.out / "data" / ("bench_dryrun_quick.json" if q else "bench_dryrun.json")
    if args.only != "ABCDEFG" and cache.exists():
        data = json.loads(cache.read_text())
    for name, run in plan.items():
        if name in args.only:
            start = time.perf_counter()
            data[name] = run()
            print(f"section {name}: {time.perf_counter() - start:.0f} s", flush=True)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(data, indent=1))
    text, failures = report(data)
    target = args.out / ("bench_dryrun_quick.md" if q else "bench_dryrun.md")
    target.write_text(text)
    print(
        f"wrote {target}; "
        + ("all checks passed" if not failures else f"{len(failures)} check(s) FAILED")
    )
    for f in failures:
        print("  FAILED", f)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
