"""Build the interactive explanation of the thesis work: docs/anlatim/calisma_anlatimi.html.

Usage:  uv run python scripts/build_anlatim.py

Reads the stored results, reports and the decision log of the repository, computes the values of
the current scenario with satisac, and inlines everything with the sources in docs/anlatim/src
into one self-contained HTML page. After changing models.js run scripts/check_anlatim_models.py.
The build takes about a minute (the drive limits under the emission rules are computed here).
"""

import json
import math
import re
import subprocess
from pathlib import Path

import numpy as np
from scipy.special import roots_genlaguerre

from satisac import array, pa, scenarios, study, waveform

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "anlatim" / "src"
OUT = ROOT / "docs" / "anlatim" / "calisma_anlatimi.html"
DATA = ROOT / "results" / "c3" / "data"
LOG = ROOT / "docs" / "thesis-audit" / "DECISION_LOG.md"

CASES = {
    "s8_nadir_p2_k4": "Ana durum: S bandı 8×8, nadir, 4 kullanıcı",
    "s8_mid_p2_k4": "S bandı 8×8, 50° yükseklik açısı",
    "s16_nadir_p2_k4": "S bandı 16×16, nadir",
    "s8_fixed_p2_k4": "Sabit terminal (10 dBi)",
    "s8_nadir_p2_k2": "Ana durum, 2 kullanıcı",
    "s8_nadir_p2_k7": "Ana durum, 7 kullanıcı",
    "s8_nadir_p3_k4": "Ana durum, Rapp s = 3",
    "s8_nadir_soft_k4": "Ana durum, sert sınırlayıcı",
    "s8_nadir_p2_k4_free": "Ana durum, yayın sınırı yok",
    "s8_fixed_p2_k4_free": "Sabit terminal, yayın sınırı yok",
}
DESIGNS = ["D0", "D1", "D1c", "D1g", "D2", "D3", "D4", "D2c"]


def db(x):
    return None if x is None or x <= 0 else round(10.0 * math.log10(x), 3)


def rnd(x, n=3):
    return None if x is None else round(float(x), n)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def fronts():
    out = []
    for name, label in CASES.items():
        front = load(DATA / f"front_{name}.json")
        series = {}
        for point in front["points"]:
            for key, rec in point["designs"].items():
                design, _, cap = key.partition("@dc")
                cap = cap or "none"
                s = series.setdefault(cap, {}).setdefault(design, {"sym": [], "wave": []})
                if not rec.get("feasible"):
                    continue
                if "gs" in rec:
                    s["sym"].append(
                        [rnd(rec["min_rate"]), db(rec["gs"]), rnd(point["gamma_db"], 2)]
                    )
                if "shaped" in rec:
                    w = rec["shaped"]
                    s["wave"].append(
                        [
                            rnd(w["min_rate"]),
                            db(w["gs"]),
                            rnd(point["gamma_db"], 2),
                            rnd(w["aclr_db"], 2),
                        ]
                    )
        limit = front["limits"]["label"]
        out.append(
            {
                "key": name,
                "label": label,
                "aclr": 24.0 if limit.startswith("ACLR") else None,
                "series": series,
            }
        )
    return out


def limit_sweep():
    raw = load(DATA / "limits.json")
    out = []
    for gamma in raw["gamma_db"]:
        for aclr in raw["aclr_db"]:
            key = f"{'none' if aclr is None else int(aclr)}_{int(gamma)}"
            point = raw["points"][key]["designs"]
            row = {"gamma": gamma, "aclr": aclr, "sym": {}, "wave": {}}
            for design, rec in point.items():
                if not rec.get("feasible"):
                    continue
                if "gs" in rec:
                    row["sym"][design] = db(rec["gs"])
                if "shaped" in rec:
                    row["wave"][design] = db(rec["shaped"]["gs"])
            out.append(row)
    return out


def per_element():
    out = []
    for case in load(DATA / "b1_per_element.json")["cases"]:
        if case.get("loss_db") is None:
            continue
        sweep = case["sweep"]
        sep = case["sep_bw"]
        out.append([sweep, case["key"], case["gamma_db"], sep, rnd(case["loss_db"], 4)])
    return out


def gaps():
    summary = load(ROOT / "results" / "c3" / "summary.json")
    keep = {}
    for case, table in summary["gaps"].items():
        keep[case] = {
            k: ([rnd(v, 3) for v in vals] if vals else None)
            for k, vals in table.items()
            if k not in ("max_min_db",)
        }
    return {"cases": keep, "checks": summary["checks"], "b1": summary["b1"]}


def hero():
    """ACLR and output power against drive for a Gaussian and a constant-envelope test signal."""
    amp = pa.Rapp(2.0)
    drives = np.arange(-10.0, 10.01, 0.25)  # 10 dB is the drive cap of the package
    occupancies = {"3gpp": 19.08 / 20.0, "tezgah": 1.0}
    taps = waveform.rrc_taps(8, 12, 0.25)
    out = {"drive": [rnd(d, 2) for d in drives], "curves": {}}
    for kind in ("gaussian", "ce"):
        sym = waveform._test_symbols(kind, 65536, 0)
        x = waveform.shape(sym[None, :], 8, taps)
        power, aclr = [], {k: [] for k in occupancies}
        for d in drives:
            y = pa.amplify(amp, 10.0 ** (d / 20.0) * x)
            power.append(rnd(10.0 * np.log10(np.mean(np.abs(y) ** 2))))
            for k, occ in occupancies.items():
                aclr[k].append(rnd(waveform.aclr_db(y, 8, 0.25, occ)))
        out["curves"][kind] = {"out": power, "aclr": aclr}
    return out


def first_numbers():
    """Permitted output power of the two test signals under the rules of DEC-35 and DEC-36."""
    amp = pa.Rapp(2.0)
    out = {}
    for band, key in (("S", "s8_nadir"), ("Ku", "k8_vsat")):
        limit = scenarios.emission_limit(key)
        limits = study.drive_limits(amp, limit)
        n = waveform._stream_length(limit, None)
        row = {
            "gauss_drive_db": db(limits.p_gauss),
            "ce_design_out": rnd(limits.p_out_max, 4),
            "design_ratio_db": rnd(
                db(limits.p_out_max) - db(pa.output_power(amp, limits.p_gauss)), 3
            ),
        }
        for rule, evm in (("no_evm", None), ("evm", waveform.EVM_QPSK)):
            lim = scenarios.emission_limit(key, evm_max=evm)
            entry = {}
            for kind in ("gaussian", "ce"):
                drive = waveform.compliant_drive(amp, lim, kind)
                margins = waveform.stream_margins(amp, drive, lim, kind)
                entry[kind] = {
                    "drive_db": db(drive),
                    "out_db": db(waveform.shaped_output_power(amp, drive, kind, n_symbols=n)),
                    "evm_pct": rnd(100.0 * margins["evm_value"], 1),
                    "binding": waveform.binding_rule(margins, drive >= 10.0 * (1 - 1e-9)),
                }
            row[rule] = entry
        out[band] = row
    return out


def scenario_table():
    out = {}
    for band, key in (("S", "s8_nadir"), ("Ku", "k8_vsat")):
        scn = scenarios.build(key, pa.Rapp(2.0), n_users=4)
        p = scn.meta["payload"]
        t = scn.meta["terminal"]
        out[band] = {
            "carrier_ghz": p.carrier_hz / 1e9,
            "bandwidth_mhz": p.bandwidth_hz / 1e6,
            "occupied_mhz": p.occupied_hz / 1e6,
            "symbol_rate_mhz": rnd(p.symbol_rate_hz / 1e6, 3),
            "eirp_density": p.eirp_density_dbw_per_mhz,
            "p_sat_w": rnd(p.p_sat_w, 4),
            "terminal": t.name,
            "rx_gain": t.rx_gain_dbi,
            "nf": t.noise_figure_db,
            "ta": t.antenna_temperature_k,
            "elevation": scn.meta["elevation_deg"],
            "full_beam_snr_db": rnd(scn.meta["full_beam_snr_db"], 2),
            "altitude_km": p.altitude_m / 1e3,
            "target_u": [rnd(v, 6) for v in scn.target_u[0]],
        }
    return out


def array_lab():
    scn = scenarios.build("s8_nadir", pa.Rapp(2.0), n_users=4)
    nodes, weights = roots_genlaguerre(96, 1.0)  # weight t exp(-t)
    return {
        "users": [[rnd(v, 6) for v in u] for u in scn.user_u],
        "target": [rnd(v, 6) for v in scn.target_u[0]],
        "gain": [rnd(g, 8) for g in scn.user_gain],
        "beamwidth": rnd(array.UPA(8, 8).beamwidth_u()[0], 5),
        "quad": {
            "t": [float(f"{v:.10g}") for v in nodes],
            "w": [float(f"{v:.6g}") for v in weights],
        },
    }


def markdown_rows(text, heading):
    """Cells of the table rows between ``heading`` and the next heading of the same level."""
    block = text.split(heading, 1)[1].split("\n## ", 1)[0]
    rows = [line for line in block.splitlines() if line.startswith("|")]
    return [[c.strip() for c in line.strip("|").split("|")] for line in rows[2:]]


def number(text):
    return float(text.replace(" ", "").replace("−", "-").replace(",", "."))


def c1_tables():
    text = (ROOT / "results" / "m2_baseline.md").read_text(encoding="utf-8")
    table_c = []
    for r in markdown_rows(text, "## Tablo C"):
        kind, window = r[0].rsplit(",", 1)
        table_c.append(
            {
                "kind": kind,
                "window": int(window.strip().split()[0]),
                "rmse": number(r[4]),
                "crb": number(r[5]),
            }
        )
    table_e = []
    for r in markdown_rows(text, "## Tablo E"):
        parts = [p.strip() for p in r[0].split(", ")]
        table_e.append(
            {
                "kind": parts[0],
                "window": int(parts[1].split()[0]),
                "eph": number(parts[2].split("=")[1].split()[0]),
                "sf": number(parts[3].split("=")[1].split()[0]),
                "rmse": number(r[4]),
                "mismatch": number(r[5]),
                "crb0": number(r[8]),
            }
        )
    assert len(table_c) == 6, len(table_c)
    assert len(table_e) == 17, len(table_e)
    return {"c": table_c, "e": table_e}


def bench_tables():
    text = (ROOT / "results" / "c3" / "bench_dryrun.md").read_text(encoding="utf-8")
    section = text.split("## A.", 1)[1].split("## B.", 1)[0]
    main, clip = section.split("Clipped and filtered", 1)
    rows = []
    for line in main.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("|") and len(cells) == 8 and cells[1].isdigit():
            rows.append(
                {
                    "amp": cells[0],
                    "limit": int(cells[1]),
                    "gauss": float(cells[2]),
                    "ce": float(cells[3]),
                    "ratio": float(cells[4]),
                    "sdr": cells[7],
                }
            )
    clips = []
    for line in clip.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("|") and len(cells) == 7 and cells[1].isdigit():
            clips.append({"amp": cells[0], "limit": int(cells[1]), "values": cells[2:]})
    assert len(rows) == 21, len(rows)
    assert len(clips) == 9, len(clips)
    return {"main": rows, "clip": clips}


def decisions():
    entries = load(SRC / "decisions.json")
    logged = set(re.findall(r"^### (DEC-\d+)", LOG.read_text(encoding="utf-8"), re.M))
    have = {e["id"] for e in entries}
    if logged != have:
        raise SystemExit(f"decisions.json and the log differ: {sorted(logged ^ have)}")
    return entries


def commit():
    run = subprocess.run(
        ["git", "log", "-1", "--format=%h", "--", "results", "docs/c3", "docs/thesis-audit"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    return run.stdout.strip()


def main():
    entries = decisions()
    data = {
        "meta": {"commit": commit(), "status_date": max(e["date"] for e in entries)},
        "hero": hero(),
        "scenario": scenario_table(),
        "first": first_numbers(),
        "lab": array_lab(),
        "fronts": fronts(),
        "limits": limit_sweep(),
        "b1": per_element(),
        "gaps": gaps(),
        "bench": bench_tables(),
        "c1": c1_tables(),
        "decisions": entries,
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    blob = blob.replace("</", "<\\/")
    page = (SRC / "page.html").read_text(encoding="utf-8")
    for mark, value in (
        ("/*{{CSS}}*/", (SRC / "style.css").read_text(encoding="utf-8")),
        ("/*{{MODELS}}*/", (SRC / "models.js").read_text(encoding="utf-8")),
        ("/*{{APP}}*/", (SRC / "app.js").read_text(encoding="utf-8")),
        ("{{DATA}}", blob),
    ):
        if page.count(mark) != 1:
            raise SystemExit(f"page.html must contain {mark} exactly once")
        page = page.replace(mark, value)
    OUT.write_text(page, encoding="utf-8")
    print(
        f"wrote {OUT.relative_to(ROOT)}  ({len(page.encode()) / 1024:.0f} kB, data {len(blob.encode()) / 1024:.0f} kB)"
    )


if __name__ == "__main__":
    main()
