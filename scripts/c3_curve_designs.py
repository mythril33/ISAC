"""D2, D3 and the stronger baselines on softer amplifier curves (DEC-59).

    uv run python scripts/c3_curve_designs.py --work DIR [--workers 4] [--stage study]
    uv run python scripts/c3_curve_designs.py --render

Every point is computed by the unchanged code of the gate G1 (:mod:`c3_gate_baselines`); only the
amplifier, the case and the targets differ. Finished parts are kept in ``--work``, so that a run
can be stopped and continued. Stages in order: ``study`` (D2 and D3), ``variants``, ``both``,
``capped``; each includes the ones before it. Writes results/c3/data/curve_designs.json and
results/c3/CURVE_DESIGNS.md.
"""

import argparse
import ast
import dataclasses
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import c3_gate_baselines as gate  # noqa: E402  (sets the thread counts before numpy)
import numpy as np  # noqa: E402

from satisac import pa  # noqa: E402
from satisac.evaluate import evaluate, evaluate_monte_carlo  # noqa: E402
from satisac.post.pa_curves import FR3_CURVES, MeasuredCurve  # noqa: E402

exp = gate.exp
GAN = FR3_CURVES["GaN PA, 8 GHz, 100 MHz"]
CURVES = {
    "rapp2": pa.Rapp(2.0),
    "rapp1": pa.Rapp(1.0),
    "gan3.9": MeasuredCurve(GAN, 3.9),
    "gan2.0": MeasuredCurve(GAN, 2.0),
}
TARGETS_DB = {"Ku": gate.TARGETS_DB, "S": (-14.787, -2.787, 1.713, 5.213)}
FRONTS = {"Ku": "front_k8_vsat_p2_k4.json", "S": "front_s8_nadir_p2_k4.json"}
STAGES = {
    "study": ("study",),
    "variants": ("study", "users", "taper", "scalar"),
    "both": ("study", "users", "taper", "scalar", "both"),
    "capped": ("study", "users", "taper", "scalar", "both", f"both@dc{gate.DC_CAP:.2f}"),
}
MC_SYMBOLS = 1 << 18
OUT = ROOT / "results/c3"


class StageDone(Exception):
    pass


def jobs() -> list[tuple]:
    """(curve, case, layout, target), the control and the stored layout first."""
    out = [("rapp2", "Ku", "stored", TARGETS_DB["Ku"][0])]
    out += [(c, "S", "stored", t) for c in CURVES for t in TARGETS_DB["S"]]
    out += [(c, "Ku", "stored", t) for c in CURVES if c != "rapp2" for t in TARGETS_DB["Ku"]]
    return out + [
        (c, "Ku", layout, t)
        for layout in gate.LAYOUTS[1:]
        for c in ("rapp1", "gan3.9")
        for t in TARGETS_DB["Ku"]
    ]


def stages_of(job) -> tuple:
    """The Ku control needs D2 and D3 only: the gate holds the rest with s = 2."""
    return STAGES["study"] if job[:2] == ("rapp2", "Ku") else STAGES["capped"]


def configure(curve: str, case: str) -> dict:
    """Point the gate at another amplifier and case; returns the specification of the case."""
    spec = json.loads((OUT / "data" / FRONTS[case]).read_text())["spec"]
    exp._amp = lambda _spec: CURVES[curve]
    gate.case = lambda: {"spec": spec}
    targets = TARGETS_DB[case]
    offset = 0 if case == "Ku" else 10  # the Ku seeds are those of the gate
    gate._job_seed = lambda layout, gamma_db: [
        gate.LAYOUT_SEED,
        gate.LAYOUTS.index(layout),
        offset + targets.index(gamma_db),
    ]
    return spec


def folder(work: Path, job) -> Path:
    return work / job[0] / job[1]


def run(job, stage: str, work: str, state: dict) -> tuple:
    curve, case, layout, gamma_db = job
    configure(curve, case)
    state = state | {"package": f"{state['package']} {CURVES[curve]!r} {pa_curves_hash()}"}
    allowed = [n for n in STAGES[stage] if n in stages_of(job)]
    keep = gate._store(folder(Path(work), job), layout, gamma_db, state, np.inf)

    def store(name, compute):
        if name == "qpsk":
            return {}, None
        if name not in allowed:
            raise StageDone
        return keep(name, compute)

    begin = time.monotonic()
    try:
        gate.point_job(layout, gamma_db, store)
    except StageDone:
        pass
    return job, time.monotonic() - begin


def pa_curves_hash() -> str:
    """Hash of the code of the curves; comments and layout do not count."""
    text = (ROOT / "src/satisac/post/pa_curves.py").read_text(encoding="utf-8")
    # Python 3.13 leaves empty fields out unless told otherwise; 3.12 always writes them
    full = {"show_empty": True} if sys.version_info >= (3, 13) else {}
    return hashlib.sha256(ast.dump(ast.parse(text), **full).encode()).hexdigest()[:16]


def beyond(amp, w_in) -> float | None:
    """Share of the (symbol-rate, Gaussian) samples above the measured range, mean over elements."""
    if not isinstance(amp, MeasuredCurve):
        return None
    p = np.sum(np.abs(w_in) ** 2, axis=1)
    return float(np.mean(np.exp(-(amp.r_measured**2) / np.maximum(p, 1e-30))))


def checked(job, work: str) -> dict:
    """The stored parts of a point: numbers, differences, Monte Carlo check of every design."""
    curve, case, layout, gamma_db = job
    spec = configure(curve, case)
    scn, at = gate.scenario(spec, layout), folder(Path(work), job) / f"{layout}_{gamma_db:g}"
    designs, precoders = {}, {}
    for name in stages_of(job):
        path = at / f"{name}.json"
        if not path.exists():
            continue
        result = json.loads(path.read_text())["result"]
        designs |= result if name == "study" else {name: result}
        with np.load(at / f"{name}.npz") as z:
            precoders |= {(k if name == "study" else name): z[k] for k in z.files}
    out = {"curve": curve, "case": case, "layout": layout, "target_db": gamma_db}
    out["designs"] = {n: gate.numbers(r, gamma_db) for n, r in designs.items()}
    for name, w in precoders.items():
        if not out["designs"][name]["feasible"]:
            continue
        ev = evaluate(scn, w)
        mc = evaluate_monte_carlo(scn, w, MC_SYMBOLS, np.random.default_rng([20261231, 1]))
        out["designs"][name] |= {
            "mc_gs_db": gate._db(ev.sensing_gain / float(mc.illum_total.min())),
            "mc_sindr_db": float(np.max(np.abs(10.0 * np.log10(ev.sindr / mc.sindr)))),
            "beyond": beyond(scn.amp, w),
        }
    if all(n in designs for n in STAGES["capped"][1:]):
        out["compared"] = gate.compared(out)
    return out


# --------------------------------------------------------------------------- the same DC load


def unequal_loads(data: dict) -> list[tuple]:
    """(job, DC load of D2) of the Ku points where D2 stays below the cap that D3 uses fully."""
    out = []
    for (curve, case, layout, t), p in sorted(results(data).items()):
        d2, d3 = (p["designs"][n + CAPPED] for n in ("D2", "D3"))
        if case != "Ku" or not (d2["feasible"] and d3["feasible"]):
            continue
        if d3["dc_load"] > d2["dc_load"] * (1 + LOAD_TOL):
            out.append(((curve, case, layout, t), d2["dc_load"]))
    return out


def equal_load(task, work: str, state: dict) -> dict:
    """D3 designed again with the DC load of D2 as the cap; same search and calibration."""
    job, load = task
    curve, case, layout, gamma_db = job
    state = {k: v for k, v in state.items() if k != "commit"} | {"curves": pa_curves_hash()}
    key = {"job": list(job), "load": load, "state": state, "curve": repr(CURVES[curve])}
    path = Path(work) / "equal" / f"{curve}_{layout}_{gamma_db:g}.json"
    if path.exists() and (kept := json.loads(path.read_text()))["key"] == key:
        return kept["result"]
    spec = configure(curve, case)
    scn = gate.scenario(spec, layout)
    made = exp._point(scn, spec, gamma_db, exp._limits(spec), (load,), ("D2", "D3"))
    tag = f"@dc{load:.2f}"
    result = {"curve": curve, "layout": layout, "target_db": gamma_db, "load": load}
    for n in ("D2", "D3"):
        result[n] = gate.numbers(made["designs"][n + tag], gamma_db)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"key": key, "result": result}))
    return result


# --------------------------------------------------------------------------- text


NAMES = {
    "rapp2": "Rapp s = 2 (ana durum)",
    "rapp1": "Rapp s = 1",
    "gan3.9": "GaN, pay 3,9 dB",
    "gan2.0": "GaN, pay 2,0 dB",
}
CAPPED = f"@dc{gate.DC_CAP:.2f}"
CONTROL_TOL_DB = 0.05  # DEC-59
MC_TOL_DB = 0.1  # DEC-59
SENSITIVE_DB = 0.5  # DEC-59
LOAD_TOL = 1e-3  # smaller differences of the DC load are left alone


def num(x, digits: int = 2, sign: bool = False) -> str:
    if x is None:
        return "–"
    text = f"{x:{'+' if sign else ''}.{digits}f}"
    if float(text) == 0.0:
        text = text.lstrip("+-")
    return text.replace("-", "−").replace(".", ",")


def gain(d: dict) -> str:
    """A difference of :func:`gate.difference` in words."""
    if d["only"] is None:
        return num(d["db"], sign=True)
    return {"D3": "yalnız D3 ulaşıyor", "baseline": "yalnız rakip ulaşıyor"}.get(d["only"], "yok")


def gate_file() -> Path:
    return OUT / "gate" / "g1.json"


def over_d2(point: dict, tag: str = "") -> dict:
    return gate.difference(point["designs"]["D3" + tag], point["designs"]["D2" + tag])


def results(data: dict) -> dict:
    """Points by (curve, case, layout, target), with those of the gate for s = 2 in Ku."""
    at = {(p["curve"], p["case"], p["layout"], p["target_db"]): p for p in data["points"]}
    kept = json.loads(gate_file().read_text())["points"]
    return at | {("rapp2", "Ku", p["layout"], p["target_db"]): p for p in kept}


def ku_medians(at: dict, curve: str, what) -> dict:
    return {
        t: gate.median_of([what(at[curve, "Ku", layout, t]) for layout in gate.LAYOUTS])
        for t in TARGETS_DB["Ku"]
    }


def controls(data: dict) -> dict:
    """Largest deviation from the stored D2 and D3 with s = 2, and from the simulation (dB)."""
    worst = {"stored": 0.0, "mc": 0.0}
    for case, name in FRONTS.items():
        front = json.loads((OUT / "data" / name).read_text())["points"]
        old = {round(p["gamma_db"], 3): p["designs"] for p in front}
        for p in data["points"]:
            if p["curve"] == "rapp2" and p["case"] == case:
                for n in ("D2", "D3"):
                    change = p["designs"][n]["gs_db"] - gate._db(old[p["target_db"]][n]["gs"])
                    worst["stored"] = max(worst["stored"], abs(change))
    for p in data["points"]:
        for d in p["designs"].values():
            if d["feasible"]:
                worst["mc"] = max(worst["mc"], abs(d["mc_gs_db"]), abs(d["mc_sindr_db"]))
    return worst


def at_equal_load(data: dict) -> dict:
    """D3 at the DC load of D2 minus D2: medians over the layouts, by curve and target."""
    at = results(data)
    again = {(e["curve"], e["layout"], e["target_db"]): e for e in data["equal_load"]}

    def over(curve, layout, t):
        p = at[curve, "Ku", layout, t]
        e = again.get((curve, layout, t))
        if e is None:
            return over_d2(p, CAPPED)
        return gate.difference(e["D3"], p["designs"]["D2" + CAPPED])

    return {
        curve: {
            t: gate.median_of([over(curve, layout, t) for layout in gate.LAYOUTS])
            for t in TARGETS_DB["Ku"]
        }
        for curve in ("rapp2", "rapp1", "gan3.9")
    }


def redesign_spread(data: dict) -> float:
    """Largest change of D2 when it is designed again for the load it already had (dB)."""
    at = results(data)
    return max(
        abs(
            e["D2"]["gs_db"]
            - at[e["curve"], "Ku", e["layout"], e["target_db"]]["designs"]["D2" + CAPPED]["gs_db"]
        )
        for e in data["equal_load"]
    )


def below_cap(data: dict) -> str:
    """Of how many Ku points D2 under the cap draws less than D3, curve by curve."""
    left = [job[0] for job, _ in unequal_loads(data)]
    n = len(gate.LAYOUTS) * len(TARGETS_DB["Ku"])
    short = {"rapp2": "s = 2", "rapp1": "s = 1", "gan3.9": "GaN (3,9 dB)"}
    return ", ".join(f"{name} için {left.count(c)}/{n}" for c, name in short.items())


def load_range(data: dict, curve: str) -> tuple[float, float]:
    at = results(data)
    loads = [
        at[curve, "Ku", layout, t]["designs"]["D2" + CAPPED]["dc_load"]
        for layout in gate.LAYOUTS
        for t in TARGETS_DB["Ku"]
    ]
    return min(loads), max(loads)


def summary(data: dict) -> dict:
    """Every number the text rests on."""
    at = results(data)
    out = {"controls": controls(data), "ku": {}, "s": {}}
    for curve in ("rapp2", "rapp1", "gan3.9"):
        best = ku_medians(at, curve, lambda p: p["compared"]["illumination"])
        out["ku"][curve] = {
            "best": best,
            "verdict": gate.verdict(best),
            "d2": ku_medians(at, curve, over_d2),
            "capped": ku_medians(at, curve, lambda p: over_d2(p, CAPPED)),
        }
    for curve in CURVES:
        for t in TARGETS_DB["S"]:
            p = at[curve, "S", "stored", t]
            out["s"][curve, t] = {
                "d2": over_d2(p),
                "best": p["compared"]["illumination"],
                "capped": over_d2(p, CAPPED),
            }
    return out


def median_text(m: dict) -> str:
    if m["median_db"] is None:
        side = {"above": "yalnız D3 ulaşıyor", "below": "yalnız rakip ulaşıyor"}
        return side.get(m.get("beyond"), "yok")
    lost = f"; {m['missing']} yerleşimde ikisi de ulaşamıyor" if m["missing"] else ""
    return (
        f"{num(m['median_db'], sign=True)} ({num(m['least_db'], sign=True)} – "
        f"{num(m['largest_db'], sign=True)}{lost})"
    )


def render(data: dict) -> str:
    at, found = results(data), summary(data)
    word = {"holds": "**tuttu**", "fails": "**tutmadı**", "undecided": "karar verilemedi"}
    lines = [
        "# D2 ve D3, daha yumuşak yükselteç eğrileriyle",
        "",
        "`scripts/c3_curve_designs.py` üretir; elle değiştirilmez. Kurallar koşudan önce yazılıp gönderildi (DEC-59). Bu bir duyarlılık",
        "sınamasıdır: Rapp s = 2 ana durum olarak kalıyor, saklanan hiçbir sonuç değişmedi.",
        "",
        "**Soru.** D3'ün üstünlüğü, yani diziden çıkan bozulmayı hesaba katmanın kazancı, varsaydığımız yükselteç eğrisine mi bağlı?",
        "",
        "## Ku bandı: makalenin iddiası (G1'in kuralı)",
        "",
        "Aydınlatmada D3 eksi en iyi rakip, dB; beş kullanıcı yerleşiminin ortancası (en az – en çok). Kural: her hedefte ortanca en az",
        "0,5 dB.",
        "",
        "| Eğri | " + " | ".join(f"{num(t, 1)} dB" for t in TARGETS_DB["Ku"]) + " | G1 kuralı |",
        "|---|---|---|---|---|",
    ]
    for curve, r in found["ku"].items():
        cells = " | ".join(median_text(r["best"][t]) for t in TARGETS_DB["Ku"])
        lines.append(f"| {NAMES[curve]} | {cells} | {word[r['verdict']['gate']]} |")
    lines += [
        "",
        "Yalnızca D2'ye göre (dB, aynı biçimde):",
        "",
        "| Eğri | " + " | ".join(f"{num(t, 1)} dB" for t in TARGETS_DB["Ku"]) + " |",
        "|---|---|---|---|",
    ]
    for curve, r in found["ku"].items():
        cells = " | ".join(median_text(r["d2"][t]) for t in TARGETS_DB["Ku"])
        lines.append(f"| {NAMES[curve]} | {cells} |")
    lines += [
        "",
        f"DC yükü en çok {num(gate.DC_CAP)} iken D3 eksi D2 (hüküm verilmez):",
        "",
        "| Eğri | " + " | ".join(f"{num(t, 1)} dB" for t in TARGETS_DB["Ku"]) + " |",
        "|---|---|---|---|",
    ]
    for curve, r in found["ku"].items():
        cells = " | ".join(median_text(r["capped"][t]) for t in TARGETS_DB["Ku"])
        lines.append(f"| {NAMES[curve]} | {cells} |")
    if "equal_load" in data:
        lines += [
            "",
            "**Bu sınır eşit güç demek değildir.** D2'yi DC sınırından önce hata vektörü kuralı durdurabilir; D3 sınıra kadar kullanır.",
            f"D2'nin sınırın altında kaldığı Ku noktaları: {below_cap(data)}. Aşağıda D3, aynı arama ve kalibrasyonla,",
            "D2'nin gerçek DC yükünde yeniden tasarlandı. Bu hesap sonuçlar görüldükten sonra eklendi; hüküm verilmez.",
            "",
            "| Eğri | D2'nin yükü | "
            + " | ".join(f"{num(t, 1)} dB" for t in TARGETS_DB["Ku"])
            + " |",
            "|---|---|---|---|---|",
        ]
        for curve, r in at_equal_load(data).items():
            low, high = load_range(data, curve)
            cells = " | ".join(median_text(r[t]) for t in TARGETS_DB["Ku"])
            lines.append(f"| {NAMES[curve]} | {num(low)} – {num(high)} | {cells} |")
        lines += [
            "",
            f"Aynı hesapta D2 de yeniden tasarlandı ve saklanan D2'den en çok {num(redesign_spread(data))} dB ayrıldı. Bundan küçük farklar",
            "anlam taşımaz.",
        ]
    lines += [
        "",
        "## S bandı: tek yerleşim, hüküm yok",
        "",
        "Hücre: D3 eksi D2 / D3 eksi en iyi rakip, dB. **\\*** : s = 2'deki değerden 0,5 dB'den çok uzak.",
        "",
        "| Eğri | " + " | ".join(f"{num(t, 1)} dB" for t in TARGETS_DB["S"]) + " |",
        "|---|" + "---|" * len(TARGETS_DB["S"]),
    ]
    for curve in CURVES:
        cells = []
        for t in TARGETS_DB["S"]:
            parts = []
            for key in ("d2", "best"):
                d, ref = found["s"][curve, t][key], found["s"]["rapp2", t][key]
                far = None not in (d["db"], ref["db"]) and abs(d["db"] - ref["db"]) > SENSITIVE_DB
                parts.append(gain(d) + ("*" if far else ""))
            cells.append(" / ".join(parts))
        lines.append(f"| {NAMES[curve]} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Saklanan yerleşimde değerler",
        "",
        "Aydınlatma, doyumda çalışan ideal diziye göre dB. DC yükü tam sürüşe göre. Son sütun: girişin ölçülen aralığın üstüne çıkan payı (D2 / D3).",
        "",
        "| Bant | Hedef | Eğri | D2 | En iyi rakip | D3 | DC yükü, D2 / D3 | Aralık üstü örnek |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for case, targets in TARGETS_DB.items():
        for t in targets:
            for curve in CURVES:
                p = at[curve, case, "stored", t]
                d, best = p["designs"], p["compared"]["illumination"]["best"]
                values = [d["D2"].get("gs_db"), best and d[best]["gs_db"], d["D3"].get("gs_db")]
                load = " / ".join(num(d[n].get("dc_load")) for n in ("D2", "D3"))
                over = [d[n].get("beyond") for n in ("D2", "D3")]
                share = "–" if None in over else " / ".join(f"%{num(100 * v, 0)}" for v in over)
                cells = " | ".join(num(v) for v in values)
                lines.append(
                    f"| {case} | {num(t, 1)} | {NAMES[curve]} | {cells} | {load} | {share} |"
                )
    c = found["controls"]
    if c["stored"] > CONTROL_TOL_DB or c["mc"] > MC_TOL_DB:
        raise SystemExit(f"control failed: {c}")
    lines += [
        "",
        "## Kontroller ve sınırlar",
        "",
        f"- s = 2 ile koşulan beş noktada D2 ve D3 saklanan değerlerden en çok {num(c['stored'], 3)} dB ayrılıyor (izin verilen 0,05 dB).",
        f"- Her tasarımda çözümsel aydınlatma ve SINDR, eğrinin benzetimiyle en çok {num(c['mc'])} dB ayrılıyor (izin verilen 0,1 dB).",
        "- D2 de D3 de yükselteç eğrisini tam bilir. Eğrinin yanlış bilinmesi ve bellek etkisi burada yoktur.",
        "- Ku'da GaN satırları ölçülmüş bir yükselteci sınamaz: D3'ün girişinin çoğu ölçülen aralığın üstündedir, orada varsayılan",
        "  devam geçerlidir. Bu satırlar faz kaydıran yumuşak bir eğrinin sonucudur.",
        "- GaN eğrisi 8 GHz'te ölçülmüş bir yer yükselteci örneğidir; uydu yükselteci değildir (`PA_SENSITIVITY.md`).",
        "- Yayın sızıntısı ve maske her elemanda aynı kuralla sınırlıdır; sürüş tavanı ana durumlardaki gibi 10 dB'dir. Ku'da",
        "  yumuşak eğrilerde sürüşü yayın kuralı değil bu tavan keser; s = 2'de sızıntı kuralı 9,8 dB'de durdurur. Tavana yalnızca",
        "  D3'ün elemanları değer, yani tavan D3'ün lehine çalışmaz.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--work", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--stage", choices=STAGES, default="capped")
    parser.add_argument("--render", action="store_true", help="write the text from the json only")
    parser.add_argument(
        "--equal-load", action="store_true", help="after the run: D3 at the DC load of D2"
    )
    args = parser.parse_args()
    path = OUT / "data" / "curve_designs.json"
    if not args.render and args.work is None:
        parser.error("--work is needed to compute")
    if args.equal_load:
        data, state = json.loads(path.read_text()), gate.code_state()
        todo = unequal_loads(data)
        with ProcessPoolExecutor(args.workers, mp_context=get_context("spawn")) as pool:
            again = []
            tasks = [pool.submit(equal_load, t, str(args.work), state) for t in todo]
            for t in as_completed(tasks):
                again.append(t.result())
                print(f"equal load {len(again)}/{len(todo)}", flush=True)
        data["equal_load"] = sorted(again, key=lambda e: (e["curve"], e["layout"], e["target_db"]))
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    elif not args.render:
        state, todo = gate.code_state(), jobs()
        with ProcessPoolExecutor(args.workers, mp_context=get_context("spawn")) as pool:
            for stage in list(STAGES)[: list(STAGES).index(args.stage) + 1]:
                tasks = [pool.submit(run, j, stage, str(args.work), state) for j in todo]
                for t in as_completed(tasks):
                    job, spent = t.result()
                    print(f"{stage} {job}: {spent:.0f} s", flush=True)
                points = list(pool.map(checked, todo, [str(args.work)] * len(todo)))
                data = {
                    "stage": stage,
                    "curves": {n: repr(a) for n, a in CURVES.items()},
                    "headroom_db": {
                        n: a.headroom_db
                        for n, a in CURVES.items()
                        if dataclasses.is_dataclass(a) and hasattr(a, "headroom_db")
                    },
                    "code": state | {"pa_curves": pa_curves_hash()},
                    "points": points,
                }
                path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
                print(f"stage {stage} done", flush=True)
    data = json.loads(path.read_text())
    if data["stage"] == "capped":
        (OUT / "CURVE_DESIGNS.md").write_text(render(data), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
