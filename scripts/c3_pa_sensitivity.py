"""Permitted output power with measured amplifier curves -> results/c3/PA_SENSITIVITY.md (DEC-58).

A sensitivity check beside the main results: the rules of the two main cases are applied to one
amplifier that follows a published curve instead of the Rapp law, through the same function as
in the study (:func:`satisac.study.drive_limits`). No design is run.

    uv run python scripts/c3_pa_sensitivity.py              # all rows, a few minutes
    uv run python scripts/c3_pa_sensitivity.py --render     # rewrite the report from the stored rows
"""

import argparse
import ast
import hashlib
import inspect
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np  # noqa: E402

from satisac import bench, pa, scenarios, study, waveform  # noqa: E402
from satisac.post.pa_curves import FR3_CURVES, MeasuredCurve  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "c3"
GAN = "GaN PA, 8 GHz, 100 MHz"
P1DB_OUT_DBM = (24.5, 25.0)  # section III-A of the paper, range over the drive levels
PEAK_DBM, SAT_DBM = 34.5, 36.4  # section II-D: largest measured output peak; data-sheet saturation
PEAK_COMPRESSION_DB = 5.2  # section II-D, at the largest measured output peak
MARGIN_DB = 0.5  # DEC-58: a larger change of the ratio counts as sensitive
CONTROL_TOL_DB = 0.01  # DEC-58
FREE_CAP_DB = 25.0  # drive cap of the extra Ku rows
SEEDS = range(1, 13)
STORED = {"S": "front_s8_nadir_p2_k4.json", "Ku": "front_k8_vsat_p2_k4.json"}
RULES = {
    "S": scenarios.emission_limit("s8_nadir"),
    "Ku": scenarios.emission_limit("k8_vsat"),
    "30": waveform.EmissionLimit(30.0, occupancy=scenarios.S8.occupancy),
}


def db(x) -> float:
    return float(10.0 * np.log10(x))


def p1db(coeffs) -> tuple[float, float]:
    """Input amplitude of the 1 dB compression point and the output at 1 above the output there (dB)."""
    curve = MeasuredCurve(coeffs)
    r = np.linspace(1e-4, 1.0, 200001)
    g = np.abs(curve.polynomial(r))
    at = int(np.argmax(g <= abs(coeffs[0]) * 10 ** (-1 / 20)))
    return float(r[at]), 20.0 * float(np.log10(g[-1] / (g[at] * r[at])))


def headrooms() -> dict:
    """Headroom of the GaN curve at the two output powers the paper states (dB, middle of P1dB)."""
    _, above = p1db(FR3_CURVES[GAN])
    end = np.mean(P1DB_OUT_DBM) + above
    return {"end": float(end), "peak": round(PEAK_DBM - end, 1), "sat": round(SAT_DBM - end, 1)}


def models() -> dict:
    """Every amplifier of the report: key -> (group, amplifier)."""
    h = headrooms()
    out = {
        "rapp1": ("rapp", pa.Rapp(1.0)),
        "rapp2": ("rapp", pa.Rapp(2.0)),
        "rapp3": ("rapp", pa.Rapp(3.0)),
        "soft": ("rapp", pa.SoftLimiter()),
    }
    for room in (0.0, 1.0, h["peak"], 3.0, h["sat"], 6.0):
        for phase in (True, False):
            name = f"gan|{room}|0.9|{int(phase)}"
            out[name] = ("gan", MeasuredCurve(FR3_CURVES[GAN], room, 0.9, phase))
    for room in (h["peak"], h["sat"]):
        for splice in (0.8, 0.95):
            out[f"gan|{room}|{splice}|1"] = (
                "splice",
                MeasuredCurve(FR3_CURVES[GAN], room, splice),
            )
    for name, coeffs in FR3_CURVES.items():
        if name != GAN:
            for room in (0.0, 2.0, 4.0):
                out[f"{name}|{room}"] = ("tlpa", MeasuredCurve(coeffs, room))
    return out


def share_beyond(amp, drive: float, kind: str, limit) -> float | None:
    """Share of the samples of the test signal that lie above the measured range."""
    if not isinstance(amp, MeasuredCurve):
        return None
    n = waveform._stream_length(limit, None)
    x = waveform._test_stream(kind, 8, 12, 0.25, n, 0)
    return float(np.mean(np.sqrt(drive) * np.abs(x) > amp.r_measured))


def row(job) -> dict:
    name, rule = job
    amp, limit = models()[name][1], RULES[rule]
    lim = study.drive_limits(amp, limit)
    found = {}
    for kind, shaped, bind in (
        ("gaussian", lim.p_out_gauss_shaped, lim.binding_gauss),
        ("ce", lim.p_out_ce_shaped, lim.binding_ce),
    ):
        drive = waveform.compliant_drive(amp, limit, kind)
        found[kind] = {
            "drive_db": db(drive),
            "out_db": db(shaped),
            "binding": bind,
            "beyond": share_beyond(amp, drive, kind, limit),
        }
    found["ratio_db"] = found["ce"]["out_db"] - found["gaussian"]["out_db"]
    return {"model": name, "rule": rule, **found}


def seed_row(job) -> dict:
    """Ratio at a leakage limit alone (24 or 30 dB) for another draw of the symbols."""
    name, seed, aclr = job
    amp = models()[name][1]
    limit = waveform.EmissionLimit(aclr, occupancy=RULES["S"].occupancy)
    out = [
        db(
            waveform.shaped_output_power(
                amp, waveform.compliant_drive(amp, limit, kind, seed=seed), kind, seed=seed
            )
        )
        for kind in ("gaussian", "ce")
    ]
    return {"model": name, "seed": seed, "aclr": aclr, "ratio_db": out[1] - out[0]}


def uncapped_row(name: str) -> dict:
    """The Ku row with the drive cap raised out of the way: what the rules alone permit."""
    amp, limit, found = models()[name][1], RULES["Ku"], {"model": name}
    for kind in ("gaussian", "ce"):
        drive = waveform.compliant_drive(amp, limit, kind, hi_db=FREE_CAP_DB)
        power = waveform.shaped_output_power(amp, drive, kind)
        found[kind] = {"drive_db": db(drive), "out_db": db(power)}
    found["ratio_db"] = found["ce"]["out_db"] - found["gaussian"]["out_db"]
    return found


def sources() -> str:
    """Hash of the curves and of the functions here that make the stored rows."""
    source = (ROOT / "src/satisac/post/pa_curves.py").read_text(encoding="utf-8")
    # Python 3.13 leaves empty fields out unless told otherwise; 3.12 always writes them
    full = {"show_empty": True} if sys.version_info >= (3, 13) else {}
    text = ast.dump(ast.parse(source), **full)
    makers = (headrooms, p1db, models, share_beyond, row, seed_row, uncapped_row, rapp_fits)
    text += repr(RULES) + "".join(inspect.getsource(f) for f in makers)
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def rapp_fits() -> list[dict]:
    """Rapp law fitted to the GaN curve over parts of its range: is the smoothness defined?"""
    curve, out = MeasuredCurve(FR3_CURVES[GAN]), []
    for top in (0.4, 0.6, 0.8, 0.95):
        r = np.linspace(0.02, top, 400)
        fit = bench.fit_characteristic(r, curve.polynomial(r), np.ones(r.size))
        out.append({"top": top, "s": fit.p, "max_db": fit.max_db})
    return out


def stored_ratio(rule: str) -> float:
    lim = json.loads((OUT / "data" / STORED[rule]).read_text())["limits"]
    return db(lim["p_out_ce_shaped"] / lim["p_out_gauss_shaped"])


def compute(workers: int) -> dict:
    h = headrooms()
    seeds = [f"gan|{room}|0.9|1" for room in (0.0, h["peak"], h["sat"])] + ["rapp2"]
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(row, [(m, r) for m in models() for r in RULES]))
        spread = list(
            pool.map(seed_row, [(m, s, a) for a in (24.0, 30.0) for m in seeds for s in SEEDS])
        )
        free = list(pool.map(uncapped_row, [seeds[3], seeds[1], seeds[2]]))
    return {
        "sources": sources(),
        "headroom": h,
        "rows": rows,
        "seeds": spread,
        "uncapped": free,
        "fits": rapp_fits(),
    }


def num(x: float, digits: int = 2, sign: bool = False) -> str:
    text = f"{x:{'+' if sign else ''}.{digits}f}"
    if float(text) == 0.0:
        text = text.lstrip("+-")
    return text.replace("-", "−").replace(".", ",")


BINDING = {"aclr": "sızıntı", "mask": "maske", "drive cap": "sürüş tavanı"}


def percent(share: float) -> str:
    return "<%1" if 0.0 < share < 0.01 else f"%{num(100 * share, 0)}"


def cell(entry: dict) -> str:
    shares = [entry[kind]["beyond"] for kind in ("gaussian", "ce")]
    text = num(entry["ratio_db"])
    return text if None in shares else f"{text} ({percent(shares[0])} / {percent(shares[1])})"


def report(data: dict) -> str:
    at = {(r["model"], r["rule"]): r for r in data["rows"]}
    h = data["headroom"]
    base = {rule: at["rapp2", rule]["ratio_db"] for rule in RULES}
    control = {rule: abs(base[rule] - stored_ratio(rule)) for rule in STORED}
    if max(control.values()) > CONTROL_TOL_DB:
        raise SystemExit(f"control failed: {control}")
    r1, above = p1db(FR3_CURVES[GAN])
    curve = MeasuredCurve(FR3_CURVES[GAN], h["sat"])
    x = np.logspace(-2, 2, 400001)
    squeeze = []
    for sp in (0.8, 0.9, 0.95):
        out = np.abs(MeasuredCurve(FR3_CURVES[GAN], h["sat"], sp).complex_gain(x**2)) * x
        at_peak = int(np.argmax(out >= 10 ** ((PEAK_DBM - SAT_DBM) / 20)))
        squeeze.append(num(-20 * float(np.log10(out[at_peak] / x[at_peak])), 1))
    edge = curve.polynomial(1.0) / curve.coeffs[0]
    edge_db, edge_deg = -20 * np.log10(abs(edge)), np.degrees(np.angle(edge))
    over_db = -20 * np.log10(r1)
    inside = [f"gan|{room}|{sp}|1" for room in (h["peak"], h["sat"]) for sp in (0.8, 0.9, 0.95)]
    measured = {r: [at[m, r]["ratio_db"] for m in inside] for r in RULES}

    def verdict(rule):
        change = max(abs(v - base[rule]) for v in measured[rule])
        if rule == "Ku":
            return change, "**sınanamadı**: sürüşü kural değil, 10 dB tavanı durduruyor"
        word = "aşıldı" if change > MARGIN_DB else "aşılmadı"
        note = {"S": "varsayılan devama bağlı", "30": "eşiğe yakın, aşağıya bakın"}[rule]
        return change, f"{word}; {note}"

    def paired(aclr, model):
        by = {(e["model"], e["seed"]): e["ratio_db"] for e in data["seeds"] if e["aclr"] == aclr}
        return [by[model, k] - by["rapp2", k] for k in SEEDS]

    gan30 = paired(30.0, f"gan|{h['sat']}|0.9|1")
    exceed = [e for e in data["rows"] if abs(e["ratio_db"] - base[e["rule"]]) > MARGIN_DB]
    if {e["rule"] for e in exceed} != {"30"}:
        raise SystemExit("the text says that only 30 dB rows exceed the criterion")

    def named(name):
        if name == "soft":
            return "ideal kırpıcı"
        room = name.split("|")[1]
        if name.startswith("gan"):
            return "faz kayması atılmış GaN"
        return f"{name.split('|')[0].replace('7.225', '7,225')}, pay {num(float(room), 0)}"

    groups = {}
    for e in exceed:
        groups.setdefault(named(e["model"]), []).append(e["ratio_db"] - base["30"])
    exceeding = "; ".join(
        f"{k} (+{num(min(v))}{'' if len(v) == 1 else ' – +' + num(max(v))} dB, {len(v)} satır)"
        for k, v in groups.items()
    )
    free = {e["model"]: e["ratio_db"] for e in data["uncapped"]}
    free_gan = [v for k, v in free.items() if k != "rapp2"]

    def span(rule, kind):
        v = [100 * at[m, rule][kind]["beyond"] for m in inside]
        return f"%{num(min(v), 0)}–{num(max(v), 0)}" if max(v) >= 0.5 else "%0"

    outside = {r: f"{span(r, 'gaussian')} / {span(r, 'ce')}" for r in RULES}
    flat = {r: at[f"gan|{h['sat']}|0.9|0", r]["ratio_db"] for r in RULES}
    level = {
        rule: [
            num(-at[m, rule]["gaussian"]["out_db"], 1)
            for m in ("rapp2", f"gan|{h['peak']}|0.9|1", f"gan|{h['sat']}|0.9|1")
        ]
        for rule in ("S", "30")
    }
    with_phase = at[f"gan|{h['sat']}|0.9|1", "30"]["ratio_db"]
    names = {"S": "S, 24 dB ve maske", "Ku": "Ku, 16 dB ve maske", "30": "30 dB, yalnız sızıntı"}
    lines = [
        "# Yükselteç eğrisine duyarlılık: izinli çıkış gücü",
        "",
        "`scripts/c3_pa_sensitivity.py` üretir; elle değiştirilmez. Kurallar bu tablo hesaplanmadan önce yazıldı (DEC-58). Ana sonuçlar",
        "değişmedi: hiçbir tasarım yeniden koşulmadı ve Rapp s = 2 ana durum olarak kalıyor.",
        "",
        "**Soru.** Yayın kuralları sabit zarflı sinyale Gauss benzeri sinyalden ne kadar çok ortalama çıkış gücü bırakıyor, ve bu",
        "oran varsaydığımız Rapp eğrisine mi bağlı?",
        "",
        "## Sonuç",
        "",
        "| Kural | Rapp s = 2 (ana durum) | GaN eğrisi; doyum 34,5 dBm (ölçülen en büyük tepe) ya da 36,4 dBm (üretici belgesi) | En büyük değişim | Ölçülen aralığın üstündeki örnek, Gauss / sabit zarf | 0,5 dB ölçütü |",
        "|---|---|---|---|---|---|",
    ]
    for rule in RULES:
        change, word = verdict(rule)
        lines.append(
            f"| {names[rule]} | {num(base[rule])} dB | {num(min(measured[rule]))} – {num(max(measured[rule]))} dB "
            f"| {num(change)} dB | {outside[rule]} | {word} |"
        )
    lines += [
        "",
        f"GaN sütunu altı durumu kapsar: iki doyum payı ({num(h['peak'], 1)} ve {num(h['sat'], 1)} dB) ve üç geçiş noktası. *Doyum payı*, doyum",
        "çıkışının ölçülmüş eğrinin bittiği yerdeki çıkıştan kaç dB yüksek olduğudur. *Geçiş noktası*, ölçülmüş eğriden varsayılan",
        "eğriye geçtiğimiz giriş genliğidir. Hükmü yalnızca bu altı duruma göre vermek, kurallar yazıldıktan sonra yapılmış bir seçimdir.",
        "",
        "**Nasıl okunmalı.**",
        "",
        "- Yalnızca **30 dB** satırı ölçülen aralığa dayanır (Gauss örneklerinin %0,002'si aralığı aşar). Ölçümün kendisi değil,",
        "  ölçüme uydurulmuş belleksiz eğrinin sonucudur. Eşiğe de yakındır: on iki başka simge dizisinde GaN ile s = 2 arasındaki",
        f'  fark ortalama {num(np.mean(gan30))} dB, en az {num(min(gan30))} ve en çok {num(max(gan30))} dB. Bu yüzden "eğri fark etmez" değil, "fark yaklaşık 0,4 dB\'dir ve',
        "  hep aynı yöndedir\" denmelidir. Bu satır kör bir sınama da değildir: kural yazıldığında pay 0 için 3,21 dB'lik bir deneme",
        "  sonucu biliniyordu.",
        "- **S** satırında sabit zarflı sinyalin çoğu ölçülen aralığın üstündedir. Oran, denenen bütün devamlarda ana duruma",
        "  yakın kalıyor; ama bu, varsayılan devamlar için geçerlidir.",
        "- **Ku** satırı bu eğriyi **sınamaz**. GaN eğrisi daha yumuşak olduğu için kurallara ulaşmadan bizim 10 dB'lik sürüş",
        f"  tavanımıza çarpıyor; s = 2 ise çarpmıyor. Tavan {num(FREE_CAP_DB, 0)} dB'ye çıkarılınca oran {num(min(free_gan))}–{num(max(free_gan))} dB'ye iner, s = 2'de {num(free['rapp2'])} dB'dir (daha kısa simge dizisiyle):",
        "  tablodaki değişimi eğri değil tavan yaratıyor. Örneklerin neredeyse hepsi zaten ölçülen aralığın dışındadır.",
        f"- **Bütün satırlara bakılınca** 0,5 dB ölçütü S ve Ku'da hiç aşılmıyor, 30 dB'de {len(exceed)} satırda aşılıyor: {exceeding}.",
        f"- **Faz kayması önemlidir.** 30 dB'de atılırsa oran {num(with_phase)} dB'den {num(flat['30'])} dB'ye çıkar; ana durumdan ({num(base['30'])} dB) uzaklığı",
        f"  {num(with_phase - base['30'])} dB'den {num(flat['30'] - base['30'])} dB'ye büyür. Yani ana duruma yakınlık, kazanç eğrisi ile faz kaymasının ters yöndeki etkilerinin",
        "  toplamıdır; yalnızca kazancı ölçmek yetmez.",
        f"- **Oran az değişse de güç düzeyi çok değişir.** Gauss sinyalinin izinli çıkışı 30 dB'de doyumun {level['30'][0]} dB altından (s = 2)",
        f"  {level['30'][1]}–{level['30'][2]} dB altına, S kuralında {level['S'][0]} dB altından {level['S'][1]}–{level['S'][2]} dB altına iner. s = 2 ile hesaplanan mutlak güçler ve",
        "  verimler bu yükselteç için geçerli değildir.",
        "",
        "**Söylemedikleri.** Bu tablo dizinin bütününe değil, tek bir yükseltece bakar; D3'ün D2'ye üstünlüğü ve eşit DC güçteki",
        "sonuçlar hakkında bir şey söylemez (onun için DEC-59). Eğriler yer kullanımı için 7–15 GHz'te ölçülmüştür; uydu yükselteci",
        "değildir ve bizim 2 ve 11 GHz'imizde ölçülmemiştir. Her modelden yalnızca bir örnek ölçülmüştür. Bellek hesaba katılmadı:",
        "makalede bellekli model hatayı GaN'da 1,4 dB, ikinci yükselteçte 2,2–4,6 dB azaltıyor. İkinci yükseltecin belleksiz model hatası",
        "(−28 ile −32 dB) 30 dB'lik sızıntı sınırıyla aynı büyüklüktedir; onun 30 dB sütunu bu yüzden zayıf kanıttır.",
        "",
        "## Eğriler ve eksik kalan bölge",
        "",
        "Kaynak: arXiv 2610.19889 (2026), Tablo III, belleksiz polinomlar. Yalnızca ölçülen en büyük giriş genliğine kadar",
        "geçerlidir. İzinli sürüşte sinyalin bir bölümü bunun üstüne çıkar; orada yükseltecin ne yaptığını polinom söylemez.",
        "Bu yüzden doyum payı ayrı bir parametredir. Pay 0 ise çıkış orada sabit tutulur. Pay artıysa ölçülmüş eğri aralığın 0,9'una",
        "kadar kullanılır, oradan sonra bir Rapp eğrisine geçilir. Bu eğri geçiş noktasında aynı çıkışı ve aynı eğimi verir, sonra",
        "seçilen düzeyde doyar. Faz geçişten sonra sabit tutulur.",
        "",
        "**Neden 0,9?** Makale eğrinin 1 dB sıkışma noktasının 9,7 dB üstünde, −3,5 dB kazanç ve 16,1 derece fazla bittiğini yazıyor.",
        f"Katsayılar |x| = 1'de {num(over_db, 1)} dB, −{num(edge_db, 1)} dB ve {num(edge_deg, 1)} derece veriyor; makalenin değerleri |x| ≈ 0,89'a denk geliyor. Aradaki",
        "bölgede polinom birden bükülür: dB başına kazanç kaybı 0,30'dan 0,95'e sıçrar. Bu büyük olasılıkla uydurmanın etkisidir,",
        "yükseltecin değil; nedenini belirleyemedik. Pay 0 satırları bu bükülmeyi içerir ve daha az güvenilirdir.",
        "",
        "**Tek sürüş düzeyi.** GaN katsayıları on bir sürüş düzeyinden yalnız birinindir (−20 dBm). Makaleye göre sürüş arttıkça küçük",
        "işaret kazancı 1,4 dB düşer ve düzeyler tek bir eğri üstünde değildir. Biz bu tek eğriyi bütün sürüşlerde ve iki sinyal için de",
        "kullanıyoruz; gerçek yükselteçte eğri sürüşle değişebilir. Bu etki burada yoktur.",
        "",
        f"GaN yükselteç için pay makaleden hesaplandı. Eğrinin sonu, 1 dB sıkışma noktasındaki çıkışın {num(above, 1)} dB üstündedir;",
        f"o nokta 24,5–25,0 dBm olduğuna göre eğri yaklaşık {num(h['end'], 1)} dBm'de biter. Makalede ölçülen en büyük tepe",
        f"34,5 dBm (pay {num(h['peak'], 1)} dB), üretici belgesindeki doyum 36,4 dBm'dir (pay {num(h['sat'], 1)} dB). Pay 0 bu yükselteç",
        "için gerçekçi değildir: ölçülmüş tepeleri bunun üstündedir. Eğrinin sonu makalenin kendi sayılarıyla hesaplanırsa paylar yaklaşık",
        "0,5 dB daha büyük çıkar; 1–6 dB arasındaki satırlar bu belirsizliği kapsar.",
        "",
        f"*Yoklama.* Pay {num(h['sat'], 1)} dB ile kurulan eğri 34,5 dBm çıkışta, geçiş noktasına göre (0,8; 0,9; 0,95) {'; '.join(squeeze)} dB sıkışıyor.",
        "Makale en yüksek sürüşte 5,2 dB yazıyor. İki değer farklı sürüş düzeylerine aittir; bu bir doğrulama değil, kaba bir yoklamadır.",
        "",
        "## Bütün satırlar",
        "",
        "Değer: sabit zarf eksi Gauss, izinli ortalama çıkış gücü, dB. Parantezde ölçülen aralığın üstünde kalan örneklerin payı: Gauss /",
        "sabit zarf. Pay büyüdükçe değer ölçüme değil, seçilen devama dayanır.",
        "",
        "| Yükselteç | Doyum payı | S, 24 dB ve maske | Ku, 16 dB ve maske | 30 dB, yalnız sızıntı |",
        "|---|---|---|---|---|",
    ]

    def line(label, room, name):
        return f"| {label} | {room} | " + " | ".join(cell(at[name, r]) for r in RULES) + " |"

    for name, label in (
        ("rapp1", "Rapp s = 1"),
        ("rapp2", "**Rapp s = 2 (ana durum)**"),
        ("rapp3", "Rapp s = 3"),
        ("soft", "ideal kırpıcı"),
    ):
        lines.append(line(label, "–", name))
    for phase, label in ((1, "GaN, 8 GHz"), (0, "GaN, 8 GHz, faz kayması atılmış")):
        for room in (0.0, 1.0, h["peak"], 3.0, h["sat"], 6.0):
            lines.append(line(label, f"{num(room, 1)} dB", f"gan|{room}|0.9|{phase}"))
    for name in FR3_CURVES:
        if name != GAN:
            label = name.replace("TLPA, ", "TLPA, ").replace("7.225", "7,225")
            for room in (0.0, 2.0, 4.0):
                lines.append(line(label, f"{num(room, 1)} dB", f"{name}|{room}"))
    lines += [
        "",
        "TLPA, makaledeki ikinci yükselteçtir (Talent Microwave, geniş bantlı); faz kayması 1 derecenin altındadır. Doyum çıkışı makalede",
        "yok; 0, 2 ve 4 dB yalnızca örnektir ve bu satırlardan hüküm çıkarılmaz.",
        "",
        "## Ayrıntı: GaN ve ana durum",
        "",
        "Sürüş ve çıkış doyuma göre dB; sürüşün 0 dB'si, doğrusal bir yükseltecin doyuma ulaşacağı düzeydir. Tavan 10 dB'dir.",
        "",
        "| Yükselteç | Kural | Sinyal | Sürüş | Çıkış | Durduran | Aralık üstü örnek |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, label in (
        ("rapp2", "Rapp s = 2"),
        ("gan|0.0|0.9|1", "GaN, pay 0"),
        (f"gan|{h['peak']}|0.9|1", f"GaN, pay {num(h['peak'], 1)}"),
        (f"gan|{h['sat']}|0.9|1", f"GaN, pay {num(h['sat'], 1)}"),
    ):
        for rule in RULES:
            for kind, word in (("gaussian", "Gauss"), ("ce", "sabit zarf")):
                e = at[name, rule][kind]
                share = "–" if e["beyond"] is None else f"%{num(100 * e['beyond'], 1)}"
                lines.append(
                    f"| {label} | {rule if rule != '30' else '30 dB'} | {word} | {num(e['drive_db'], 1)} | {num(e['out_db'])} "
                    f"| {BINDING.get(e['binding'], e['binding'])} | {share} |"
                )
    lines += [
        "",
        "## Sağlamlık",
        "",
        "**Geçiş noktası.** Polinomdan Rapp eğrisine geçilen yer (S kuralı, dB):",
        "",
        "| Doyum payı | 0,8 | 0,9 | 0,95 |",
        "|---|---|---|---|",
    ]
    for room in (h["peak"], h["sat"]):
        lines.append(
            f"| {num(room, 1)} dB | "
            + " | ".join(num(at[f"gan|{room}|{sp}|1", "S"]["ratio_db"]) for sp in (0.8, 0.9, 0.95))
            + " |"
        )
    lines += [
        "",
        "**Simge dizisi.** On iki başka rastgele dizi, yalnız sızıntı kuralı, 16 384 simge. Fark: aynı diziyle s = 2'den uzaklık.",
        "",
        "| Kural | Yükselteç | Oran, ortalama (en az – en çok) | Fark, ortalama (en az – en çok) |",
        "|---|---|---|---|",
    ]

    def spread(v, sign=False):
        return (
            f"{num(np.mean(v), sign=sign)} ({num(min(v), sign=sign)} – {num(max(v), sign=sign)}) dB"
        )

    for aclr in (24.0, 30.0):
        rows = [e for e in data["seeds"] if e["aclr"] == aclr]
        for name in dict.fromkeys(e["model"] for e in rows):
            v = [e["ratio_db"] for e in rows if e["model"] == name]
            main = name == "rapp2"
            label = "Rapp s = 2" if main else f"GaN, pay {num(float(name.split('|')[1]), 1)} dB"
            change = "–" if main else spread(paired(aclr, name), True)
            lines.append(f"| {num(aclr, 0)} dB | {label} | {spread(v)} | {change} |")
    lines += [
        "",
        "**Tek bir s değeri var mı?** Rapp eğrisi GaN polinomunun yalnızca bir bölümüne uydurulunca:",
        "",
        "| Kullanılan aralık (en büyük girişin payı) | Uydurulan s | En büyük kazanç hatası |",
        "|---|---|---|",
    ]
    for f in data["fits"]:
        lines.append(f"| {num(f['top'])} | {num(f['s'])} | {num(f['max_db'])} dB |")
    lines += [
        "",
        "Hayır. Her aralıkta kazanç iyi tutuyor, ama bulunan s aralık büyüdükçe düşüyor. Bütün değerler 2'den çok küçüktür: eğri",
        "varsaydığımızdan daha yumuşaktır. Uydurma faz kaymasını ve doyumu içermez.",
        "",
        f"**Kontrol.** Rapp s = 2 satırı saklanan sonuçları yineliyor: S {num(stored_ratio('S'))}, Ku {num(stored_ratio('Ku'))} dB; fark en çok",
        f"{num(max(control.values()), 3)} dB. Bu, aynı kodun aynı biçimde çağrıldığını gösterir; bağımsız bir doğrulama değildir.",
        f"GaN polinomu 1 dB sıkışma noktasında {num(float(np.degrees(np.angle(curve.polynomial(r1) / curve.coeffs[0]))), 1)} derece faz kayması veriyor; makale 5,2 derece yazıyor.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--render", action="store_true", help="use the stored rows")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    store = OUT / "data" / "pa_sensitivity.json"
    if not args.render:
        data = compute(args.workers)
        store.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    data = json.loads(store.read_text(encoding="utf-8"))
    (OUT / "PA_SENSITIVITY.md").write_text(report(data), encoding="utf-8")


if __name__ == "__main__":
    main()
