"""Write results/c3/RESULTS_NOTES.md: the Turkish interpretation of the C3 results.

The results are read from ``results/c3/summary.json`` and the result files next to it, through the
same reader as the paper (``c3_paper.Results``). Sentences whose truth depends on the numbers are
chosen from them; scenario values and values from the literature are typed by hand. The numbers of
separate runs that are not stored (DEC-45) are taken from the texts of ``c3_report``, those of the
check with QPSK user symbols (DEC-48, DEC-53) from ``results/c3/alphabet/alphabet.json``, if it is there.
Run after ``c3_report.py``.

    uv run python scripts/c3_notes.py [--results results/c3]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import c3_paper as cp
import c3_report as rep

from satisac import study, waveform

ROOT = Path(__file__).resolve().parents[1]


def t(x, nd: int = 2, sign: bool = False) -> str:
    """Number in Turkish notation (decimal comma)."""
    return cp.f(x, nd, sign).replace(".", ",")


def sci(x: float) -> str:
    """Small number as mantissa × 10^exponent in Turkish notation."""
    mant, exp = f"{x:.1e}".split("e")
    return f"{mant.replace('.', ',')} × 10^{int(exp)}".replace("-", "−")


def up(x: float, nd: int = 2) -> str:
    """Rounded up, for "en çok" and "içinde"."""
    return cp.at_most(x, nd).replace(".", ",")


def rng(pair, nd: int = 2, sign: bool = False) -> str:
    lo, hi = t(pair[0], nd, sign), t(pair[1], nd, sign)
    return lo if lo == hi else f"{lo} ile {hi}"


def three(g: dict, sign: bool = False) -> str:
    return " / ".join(t(g[k], 2, sign) for k in ("low", "middle", "high")) + " dB"


NUMBER = r"([+-]?\d+(?:\.\d+)?)"  # what ``#`` stands for in the patterns of :func:`said`
WORDS = {"three": "üç", "four": "dört", "twelve": "on iki"}


def said(text: str, pattern: str, where: str = "scripts/c3_report.py") -> list[str]:
    """The numbers that a text states (of ``c3_report``, or of the file ``where``), in Turkish notation.

    ``pattern``: a regular expression with ``#`` for a number and ``@`` for a number word. It is an
    error if the text does not say it (any more).
    """
    m = re.search(
        pattern.replace("#", NUMBER).replace("@", f"({'|'.join(WORDS)})"), " ".join(text.split())
    )
    if m is None:
        raise ValueError(f"not stated in {where}: {pattern}")
    return [WORDS.get(x, x.replace(".", ",").replace("-", "−")) for x in m.groups()]


def tr_case(case: str) -> str:
    """Turkish name of a case."""
    if case.startswith(f"{cp.SWEEP}@"):
        limit = case.partition("@")[2]
        return "sınır taraması, " + ("sınır yok" if limit == "none" else f"{limit} dB sınırı")
    text = cp.CASE_TEXT.get(case, case).replace(" (main case)", "")
    for a, b in (
        ("no emission limit", "yayın sınırı yok"),
        ("fixed terminals", "sabit terminaller"),
        ("nadir cell", "nadir hücre"),
        ("soft limiter", "yumuşak sınırlayıcı"),
        ("Ku band", "Ku bandı"),
        ("main case", "ana durum"),
    ):
        text = text.replace(a, b)
    text = re.sub(r"cell at (\S+)° elevation", r"\1° yükselişte hücre", text)
    return re.sub(r"reference back-off (\S+) dB", r"referans geri çekilme \1 dB", text)


RULE_TR = {
    "aclr": "sızıntı oranı",
    "mask": "yayın maskesi",
    "evm": "hata vektörü büyüklüğü",
    "drive cap": "aşırı sürüş sınırı",
    "none": "hiçbir kural",
}
GROUP_TR = {
    "emission limit": f"{cp.ACLR_DB:g} dB sınırlı, referans doyma güçlü S bandı durumlarında",
    "DC cap": "DC sınırı altında",
    "no emission limit": "yayın sınırı yokken",
    "limit sweep": "sınır taramasında",
    "Ku band": "Ku bandında",
    "Ku band, DC cap": "Ku bandında DC sınırı altında",
}


def group_name(key: str) -> str:
    """Turkish name of a group of cases of the report, for "in ..."."""
    if key in GROUP_TR:
        return GROUP_TR[key]
    back_off = re.search(r"(\S+) dB", key)
    text = f"referans geri çekilme {back_off[1]} dB iken" if back_off else key
    return text + (", DC sınırı altında" if key.endswith(", DC cap") else "")


def s_band(n: int) -> str:
    """The cases of ``c3_paper.LIMITED``, with all that sets them apart from the other cases."""
    return f"S bandında {cp.ACLR_DB:g} dB sınırlı, referans doyma güçlü {n} durum"


D4_EVM_NOTE = (
    "D4'ün hata vektörü büyüklüğü kullanıcılar arası girişimi de sayar, çünkü D4'ün simge akışları yoktur; "
    "doğrusal tasarımlarınki saymaz."
)


def rules_tr(r: cp.Results, case: str = cp.MAIN) -> str:
    """The emission rules a case was computed with, in words."""
    stored = (r.front.get(case, {}).get("limits") or {}).get("emission")
    e = stored or {"aclr_min_db": cp.ACLR_DB}
    parts = [f"en az {e['aclr_min_db']:g} dB komşu kanal sızıntı oranı"]
    if e.get("mask_delta_db") is not None:
        parts.append("bant dışı yayın maskesi")
    if e.get("evm_max") is not None:
        limit = f"{100 * e['evm_max']:g}".replace(".", ",")
        parts.append(f"her kullanıcıda en çok %{limit} hata vektörü büyüklüğü (EVM)")
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " ve " + parts[-1]


def tr_design(name: str) -> str:
    """``D3`` or, for the record name ``D3@dc0.60``, ``D3 (DC yükü ≤ 0,6)``."""
    base, _, cap = name.partition("@dc")
    return f"{base} (DC yükü ≤ {float(cap):g})".replace(".", ",") if cap else base


def evm_notes(
    r: cp.Results, cases, designs=("D2", "D3", "D4"), bounds: bool = True, scope: str = ""
) -> list[str]:
    """Where the error-vector magnitude rule binds, and what that means for the bounds.

    ``bounds``: whether the section quotes distances to D1c or D1g. ``scope``: which cases the counts
    cover, in words.
    """
    where = f" ({scope})" if scope else ""
    counts = cp.evm_counts(r, cases, designs)
    unknown = cp.evm_unknown(r, cases, counts)
    if not counts and not unknown:
        return []
    parts = [
        f"{tr_design(d)}: {c['found']} noktanın {c['binding']} tanesinde"
        for d, c in counts.items()
        if c["binding"] is not None
    ]
    out = []
    if parts:
        out.append(f"- EVM kuralının bağladığı noktalar{where}. {'; '.join(parts)}.")
    stopped = [f"{tr_design(d)}: {c['stopped']}" for d, c in counts.items() if c["stopped"]]
    if stopped:
        out.append(
            f"- EVM kuralını tutan tasarımı bütçe içinde bulunmayan hedef sayısı{where}. {'; '.join(stopped)}. Buralarda "
            "SINDR hedefini tutan tasarım var, kuralı tutan bulunmadı (tablolarda `EVM`)."
        )
    if bounds and cp.evm_binds(counts):
        out.append(
            "- D1c ve D1g sınırları bu kuralı bilmez. Kuralın bağladığı yerde tasarımın sınırına uzaklığı "
            "kuralın bedelini de içerir."
        )
    elif bounds and unknown:
        out.append(
            "- D1c ve D1g sınırları EVM kuralını bilmez; saklanan sonuçlar kuralın nerede bağladığını söylemiyor. "
            "Tasarımın sınırına uzaklığı kuralın bedelini de içerebilir."
        )
    if any(d.startswith("D4") for d in designs):
        out.append(f"- {D4_EVM_NOTE}")
    return out


def bound_note(r: cp.Results, cases) -> str:
    """Reservation for a distance of D2 or D3 to D1g; empty if the rule on the error-vector
    magnitude does not bind for these designs in the cases quoted."""
    counts = cp.evm_counts(r, cases, ("D2", "D3"))
    if cp.evm_binds(counts):
        return (
            " (D1g, EVM kuralını bilmez; kural buradaki hedeflerin bir kısmında bağladığı için bu uzaklık "
            "kuralın bedelini de içerir)"
        )
    if cp.evm_unknown(r, cases, counts):
        return " (D1g, EVM kuralını bilmez; bu uzaklık kuralın bedelini de içerebilir)"
    return ""


def front_targets(r: cp.Results, case: str, name: str, made_for: float) -> list[float]:
    """Targets at which the front of a design shows the design made for ``made_for``."""
    taken = {
        e["target_db"]: (e["taken_design"], e["made_for_db"])
        for e in r.summary["front_reading"].get(case, {}).get(name, [])
    }
    targets = [p["gamma_db"] for p in r.front[case]["points"]]
    return [t for t in targets if taken.get(t, (name, t)) == (name, made_for)]


def advantage(r: cp.Results) -> dict:
    """:func:`c3_paper.advantage`, with the points of D4 at a lower amplitude counted only if the
    front shows them: the difference is that of the fronts as read, and these can take another design
    at the target (DEC-42)."""
    a, gap = cp.advantage(r), r.need(cp.MAIN, "D4 - D3, shaped")
    if not a["lowered"]:
        return a
    last = cp.last_target(r, "D4", 0.5 * (gap["from_rate"] + gap["to_rate"]))
    n = 0
    for p in r.front[cp.MAIN]["points"]:
        rec = p["designs"].get("D4") or {}
        if rec.get("feasible") and (rec.get("amplitude_factor") or 1.0) < 1.0:
            shown = front_targets(r, cp.MAIN, "D4", p["gamma_db"])
            n += any(t <= last for t in shown)
    other = a["rule"] or a["unknown"] or n
    return a | {"lowered": n, "follows": a["off"] <= cp.POWER_TOL_DB and not other}


def _cause(a: dict, names: list[str], again: bool = False) -> str:
    """Clause that says where the entries ``names`` of :func:`c3_paper.causes` act."""
    parts, rule = [], {d: a["rule"][d] for d in names if d in a["rule"]}
    if rule:
        seen = [
            f"{d}: {c['found']} noktanın {c['binding']} tanesinde"
            for d, c in rule.items()
            if c["binding"]
        ]
        seen += [
            f"{d}: kuralı tutan tasarım bulunmayan {c['stopped']} hedef"
            for d, c in rule.items()
            if c["stopped"]
        ]
        rule_name = "kural" if again else "bu oranın içermediği EVM kuralı"
        parts.append(f"{rule_name} ana durumda bağlıyor ({'; '.join(seen)})")
    if "unknown" in names:
        parts.append(
            "saklanan sonuçlar, bu oranın içermediği EVM kuralının nerede bağladığını söylemiyor"
        )
    if "lowered" in names:
        parts.append(f"D4 {a['lowered']} noktada izin verilen genliğin altında gönderiyor")
    return "; ".join(parts)


def cause_notes(a: dict) -> str:
    """Sentences for an advantage of D4 that is not put down to the power ratio alone, without the
    last full stop."""
    fits, rest = cp.causes(a)
    if a["off"] <= cp.POWER_TOL_DB:
        return (
            f"Ana durumda düşük ve orta hızlarda fark bu orana {up(a['off'])} dB içinde eşit. Öte yandan {_cause(a, rest)}; "
            "bu hızlarda farkın üzerinde net bir etkisi görünmüyor"
        )
    sides = [
        f"en çok {up(a[side])} dB {name}"
        for side, name in (("above", "üstünde"), ("below", "altında"))
        if a[side] > cp.POWER_TOL_DB
    ]
    text = f"Ana durumda düşük ve orta hızlarda fark bu oranın {' ve '.join(sides)}"
    if not fits:
        text += "; oran tek başına farkı açıklamıyor"
    if fits:
        text += f". Sapmaya katkısı olabilecekler: {_cause(a, fits)}"
    if rest:
        text += f". Ters yönde etkileyenler: {_cause(a, rest, any(d in a['rule'] for d in fits))}"
    return text


def behind_notes(gap: dict) -> str:
    """The sentences of :func:`c3_paper.behind_text`."""
    text, low, middle = "", gap["low"], gap["middle"]
    if min(low, middle) < -0.005 <= max(low, middle):
        text += (
            f" En düşük ortak hızda D4, D3'ten {t(abs(low))} dB daha {'fazla' if low >= 0 else 'az'} "
            "aydınlatma veriyor."
        )
    if gap["min"] < min(low, middle, 0.0) - 0.005:
        text += f" Ortak aralığın bir yerinde D4, D3'ün {up(-gap['min'])} dB altında."
    return text


def linear_gain_notes(r: cp.Results) -> str:
    """The sentence of :func:`c3_paper.linear_gain_text`."""
    most = cp.within(r.need(cp.MAIN, "D3 - D2"))
    parts = [
        f"{tr_case(c)}: {_pair(g)}"
        for c in r.cases(cp.KU, "D3 - D2")
        if cp.within(g := r.need(c, "D3 - D2")) > most + 0.005
    ]
    if not parts:
        return ""
    return (
        " Ku bandında iki tasarım ana durumdakinden daha ayrık; D3 − D2, düşük / orta hız, simge hızı "
        f"modelinde: {'; '.join(parts)}."
    )


def next_larger(r: cp.Results, cases) -> list[dict]:
    """The next larger amplitude tried at the D4 points below the full one, from the stored trials."""
    stored = r.summary["calibration"].get("d4_next_larger_amplitude", [])
    return [larger for case, *_, larger in stored if case in cases and larger is not None]


def amplitude_notes(r: cp.Results, cases, lowered: list, fronts: bool) -> str:
    """How far the amplitude search resolves the D4 points ``lowered``, and which of them no front
    shows."""
    steps, text = next_larger(r, cases), ""
    if steps:
        db = [x["db"] for x in steps]
        text += (
            f" Denenen bir üst genlik çıkış gücünde {rng((min(db), max(db)))} dB yukarıdadır. Saklanan tasarım, "
            "denenen genliklerdeki kabul edilebilir tasarımların en çok aydınlatanıdır; aradaki genliklerde ya da "
            "denenenlerin en küçüğünün altında daha çok aydınlatan bir tasarım bulunabilir."
        )
        ends = [x for x in steps if x["lowest"]]
        if ends:
            text += f" {len(ends)} noktada saklanan genlik, denenenlerin en küçüğüdür"
            rising = sum(x["admissible"] for x in ends)
            if rising:
                text += f"; bunların {rising} tanesinde aydınlatma genlik küçüldükçe hâlâ artıyordu"
            text += "."
    if fronts:
        hidden = sum(not front_targets(r, case, name, g) for case, name, g, *_ in lowered)
        if hidden:
            which = (
                "Bu noktaların hiçbiri"
                if hidden == len(lowered)
                else f"Bu {len(lowered)} noktanın {hidden} tanesi"
            )
            text += f" {which} cephede görünmez: cephe orada daha yüksek bir hedef için yapılmış tasarımı alır."
    return text


def calibration_notes(r: cp.Results, cases, fronts: bool = True, scope: str = "") -> list[str]:
    """At which measured SINDR the designs are compared, and what the calibration leaves open; empty
    without a stored calibration. ``fronts``: the cases are fronts, not targets of the sweep.
    ``scope``: which cases the counts cover, in words."""
    c, out = cp.calibration_facts(r, cases), []
    if c["n"]:
        n, worth = c["designs"], c["worth"]
        text = (
            f"- Ayarlama{f' ({scope})' if scope else ''}: D2, D3 ve D4 darbe biçimlendirilmiş sinyalde ölçülen SINDR ve EVM değerine göre "
            "ayarlanır. Aynı hedef için yapılan tasarımların ölçülen SINDR değerleri ayarlamanın "
            f"{t(cp.CAL_WINDOW_DB, 1)} dB'lik penceresi içinde eşittir"
        )
        if c["over"]:
            which = ", ".join(f"{d}: {k}" for d, k in c["over"].items())
            text += f"; {c['n']} noktanın {sum(c['over'].values())} tanesi hedefini bundan fazla aşıyor ({which})"
        text += (
            f". Ayar ölçümünde en küçük SINDR ile hedef arasındaki fark {t(c['below'], 2, True)} ile "
            f"{t(c['above'], 2, True)} dB arasında ({c['n']} nokta{', DC sınırlılar dahil' if c['capped'] else ''}). "
        )
        if c["idle"]:
            text += (
                f"Pencerenin üstünde kalan noktaların {c['idle']} tanesinde tasarımı artık SINDR nişanı belirlemiyor; "
                "nişanı düşürmek noktayı hedefe geri getirmez"
            )
            if c["idle_d2"]:
                text += (
                    f" (EVM kuralının bağladığı D2 noktası: {c['idle_d2']}; D2'nin hatasını yalnızca daha büyük geri "
                    "çekilme ya da pay düşürür)"
                )
            text += ". "
        text += (
            "Aynı hedefteki bir karşılaştırmada pencere içindeki bir SINDR farkının yol açacağı aydınlatma farkı "
            "ayırt edilemez"
        )
        if worth["sindr"] is not None:
            text += f" (bu cephelerde en çok {up(worth['sindr'])} dB)"
        text += (
            "; hedefini bundan fazla aşan nokta başka bir SINDR değerindedir." if c["over"] else "."
        )
        if fronts:
            text += (
                " Cepheler ise hedefte değil, ulaşılan eşit hızda karşılaştırılır; hedefini aşan nokta kendi "
                "cephesi boyunca kayar."
            )
        if worth["evm"] is not None:
            text += (
                f" EVM sınırının saklanan tasarımı belirlediği yerde ayarlama kuralın en çok %{100 * study.EVM_CLOSE:g} altında "
                f"bitebilir; bunun karşılığı bu cephelerde en çok {up(worth['evm'])} dB aydınlatmadır ve tasarımlar "
                "arasında bu büyüklükteki farklar ayırt edilemez."
            )
        if c["far"]:
            text += (
                f" {c['n']} noktanın {len(c['far'])} tanesinde EVM kuralı bağlıyor, ama saklanan tasarım kuralın "
                f"%{100 * study.EVM_CLOSE:g}'ten fazla altında. Üç neden olabilir: sınır o tasarımı belirlemiyor, tasarım bütçesi "
                "daha önce bitti ya da pencerenin içinde de bir tasarım bulundu ama saklanan daha çok aydınlatıyor "
                "(hedef, parantezde ölçülen değer): "
                + "; ".join(
                    f"{tr_case(case)}, {tr_design(name)}: "
                    + ", ".join(f"{t(g)} dB (%{t(100 * v, 1)})" for g, v in points)
                    for (case, name), points in cp.by_front(c["far"]).items()
                )
                + "."
            )
        text += f" Nokta başına tasarım sayısı: {rng((n[0], n[-1]), 0)}."
        if c["block"] is not None:
            text += (
                " D2 ve D3 için darbe biçimlendirmeden sonra gösterilen değerler daha kısa bir bloktandır; "
                f"oradaki en küçük SINDR ayarlanandan {up(c['block'])} dB'ye kadar farklı."
            )
        out.append(text)
    if c["outside"]:
        out.append(
            f"- Ayarlama penceresinin dışında biten tasarım: {c['n']} noktanın {c['outside']} tanesi. Oralarda aynı "
            "türden daha iyi bir tasarım bulunabilir."
        )
    if c["taken"]:
        out.append(
            f"- D2, D3'ün adaylarından biridir; {c['d3']} D3 noktasının {c['taken']} tanesi aynı noktanın D2 "
            "tasarımıdır."
        )
    if c["short"]:
        parts = "; ".join(f"{tr_design(d)}: {n}" for d, n in c["short"].items())
        out.append(
            "- Darbe biçimlendirmeden sonra SINDR hedefini tutan tasarımı bütçe içinde bulunmayan hedef sayısı. "
            f"{parts}."
        )
    if c["silent"]:
        parts = "; ".join(f"{tr_design(d)}: {n}" for d, n in c["silent"].items())
        out.append(
            "- Kendi simge hızı modelinin koşullarını bile tutan tasarımı bulunmayan hedef sayısı. "
            f"{parts}."
        )
    if c["lowered"]:
        parts = "; ".join(
            f"{tr_case(case)}, {tr_design(name)}: "
            + ", ".join(f"{t(g)} dB ({f'{factor:g}'.replace('.', ',')})" for g, factor in points)
            for (case, name), points in cp.by_front(c["lowered"]).items()
        )
        text = (
            "- İzin verilen genlikte bütçe içinde kabul edilebilir D4 tasarımı bulunmayan, daha düşük genlikte "
            f"saklanan noktalar (hedef, parantezde genliğin payı). {parts}."
        )
        text += amplitude_notes(r, cases, c["lowered"], fronts)
        out.append(text)
    if c["d4"] and fronts and cp.MAIN in cases:
        out.append(
            "- D4 için düşük genlikler yalnızca tam genlikte kabul edilebilir bir tasarım bulunmadığında denenir. Bu "
            "yüzden tam genlikte saklanan bir D4 noktası, en çok aydınlatan genlikte olmayabilir."
        )
    if c["d4"] and fronts and cp.KU[0] in cases:
        own, other = said(rep.AMPLITUDE_EXAMPLE, r"target of # dB.*design made for # dB there")
        out.append(
            f"- Ana Ku durumunda ayrı bir koşu, {own} dB hedefi için daha düşük genlikte daha çok aydınlatan bir "
            f"tasarım buldu; saklanan tasarım tam genliktedir. Cephe o hedefte {other} dB için yapılmış tasarımı alır."
        )
    if c["loose"]:
        out.append(
            f"- {c['d4']} D4 noktasının {c['loose']} tanesinde blok çözücüsü bir blokta kendi nişanını ya da sınırını "
            "tutturamadı. Bunlar ayarlamanın düğmeleridir, koşul değildir; noktalar ölçülen değerleriyle kabul "
            "edilebilir."
        )
    return out


def low_middle(g: dict) -> str:
    """Values at the start and in the middle of a common range, with signs."""
    return f"{t(g['low'], 2, True)} / {t(g['middle'], 2, True)} dB"


def dc_gaps(r: cp.Results, case: str) -> dict[str, dict]:
    """D4 - D3 at equal DC power after pulse shaping, per definition; {} if one is not stored."""
    caps = r.front[case]["spec"].get("caps") or []
    labels = {
        f"DC yükü en çok {t(cap, 1 if round(cap, 1) == cap else 2)} iken": f"D4 - D3 at DC {cap:g}, shaped"
        for cap in caps
    }
    labels |= {
        "birim DC güç başına": "D4 - D3 per unit DC power, shaped",
        "yeniden boyutlanmış yükselteçler için kestirimde": "D4 - D3 resized, noise-limited, shaped",
    }
    found = {name: r.gap(case, label) for name, label in labels.items()}
    ok = caps and all(g and None not in (g["low"], g["middle"]) for g in found.values())
    return found if ok else {}


def seed_spread() -> dict[str, float]:
    """Spread of D4 over the seeds of its design at the lowest target of each main case (dB), as
    ``SEED_SPREAD`` of the report states it."""
    found = said(
        rep.SEED_SPREAD, r"over # dB \(S band\) and # dB \(Ku band\) at the lowest targets"
    )
    return dict(zip(rep.SEED_CASES, (float(x.replace(",", ".")) for x in found), strict=True))


def middle_spread() -> list[str]:
    """The checked target next to the middle rate of the main case and the spread of D4 over its seeds
    there (dB), as ``SEED_SPREAD`` of the report states them, for the statement that the stored seed
    gives the lowest value there."""
    return said(
        rep.SEED_SPREAD,
        r"At # dB, the target next to the middle rate of the S-band case, it is # dB and the stored seed "
        r"gives the lowest value",
    )


def seed_close(r: cp.Results, cases, main: str) -> str:
    """Which D4 - D3 of the cases, after pulse shaping, are no larger than the spread of D4 over its
    seeds in the main case ``main`` of the same band; empty without one."""
    if not seed_notes(r):
        return ""
    spread = seed_spread()[main]
    names = {"low": "düşük hız", "middle": "orta hız", "high": "son"}
    near = [
        (c, f"{tr_case(c)}, {name}: {t(g[k], 2, True)} dB")
        for c in cases
        if (g := r.gap(c, "D4 - D3, shaped"))
        for k, name in names.items()
        if g[k] is not None and abs(g[k]) <= spread
    ]
    if not near:
        return ""
    return (
        f"D4'ün tohum yayılımından ({'Ku bandı' if main in cp.KU else 'S bandı'} ana durumunda, en düşük hedefte "
        f"ölçülen {t(spread)} dB) büyük olmayan D4 − D3 değerleri (düşük, orta ve son içinde): "
        + "; ".join(x for _, x in near)
        + "."
        + (
            " Orada tohum değiştirilmedi; işaret yalnızca saklanan tohum için biliniyor."
            if not {c for c, _ in near} & set(rep.SEED_CASES)
            else ""
        )
    )


def dc_behind(r: cp.Results) -> str:
    """That D4 lies below D3 at equal DC power at the low and middle rates of the main case, if this
    holds under every definition stored; else empty. Without the last full stop."""
    found = dc_gaps(r, cp.MAIN)
    if not found or max(g[k] for g in found.values() for k in ("low", "middle")) >= 0:
        return ""
    text = (
        "Eşit DC güçte ana durumda, düşük ve orta hızlarda, D4 hesaplanan bütün tanımlarda D3'ün altında "
        "(darbe biçimlendirmeden sonra, düşük / orta hız: "
        + "; ".join(f"{name} {low_middle(g)}" for name, g in found.items())
        + ")"
    )
    spread = seed_spread()[cp.MAIN]
    near = {
        k: _first_up(" ve ".join(f"{name} {rate} hızdaki" for name in names))
        for k, rate in (("low", "düşük"), ("middle", "orta"))
        if (names := [name for name, g in found.items() if abs(g[k]) <= spread])
    }
    if "low" in near:
        text += (
            f". {near['low']} fark, D4'ün ana durumda en düşük hedefte tohumdan tohuma "
            f"ölçülen yayılımından ({t(spread)} dB) büyük değil; orada işaret kesin sayılmamalı"
        )
    if "middle" in near:
        target, there = middle_spread()
        text += (
            f". {near['middle']} fark küçük: D4'ün aydınlatması, orta hıza en yakın ölçülen hedefte ({target} dB) üç "
            f"tohum arasında {there} dB genişliğinde bir aralığa yayılıyor ve en düşük değeri orada saklanan tohum "
            "veriyor. Bu yüzden farkın büyüklüğü de işareti de kesin sayılmamalı"
        )
    return text


def _first_up(text: str) -> str:
    """First letter as a Turkish capital."""
    return {"i": "İ", "ı": "I"}.get(text[0], text[0].upper()) + text[1:]


def ku_linear(r: cp.Results) -> str:
    """D3 - D2 at the low and middle rates of the Ku-band cases, for a sentence on the S band."""
    cases = r.cases(cp.KU, "D3 - D2")
    if not cases:
        return ""
    most = max(r.need(c, "D3 - D2")[k] for c in cases for k in ("low", "middle"))
    return f"Ku bandındaki {len(cases)} durumda en çok {up(most)} dB"


def largest_gain_scope(r: cp.Results) -> str:
    """In the summary: which case the largest D3 - D2 belongs to, if that case has link margins."""
    e = cp.largest_low_middle(r, r.cases(cp.LIMITED, "D3 - D2"))
    if e is None or not e["margins_db"]:
        return ""
    return f"; bu değer bağlantı payları eklenmiş tek değişkede, öbür {e['others']} durumda en çok {up(e['others_db'])} dB"


def _summary_text(r: cp.Results, lowmid: float, n: int) -> str:
    m = cp.MAIN
    d4s, d4c, s = r.need(m, "D4 - D3, shaped"), r.gap(m, "D4 - D2c, shaped"), cp.dc_signs(r, m)
    why, more = advantage(r), "fazla" if d4s["middle"] >= 0 else "az"
    text = (
        (
            "Yayın sınırı altında belirleyici olan, sinyal ailesinin yükselteçten çıkarmasına izin verilen "
            "güçtür. "
            if why["follows"]
            else ""
        )
        + "Yükselteç modelini eniyilemeye katan doğrusal tasarım (D3), iyi ayarlanmış sıradan "
        f"tasarıma (D2) göre simge hızı modelinde düşük ve orta hızlarda en çok {up(lowmid)} dB kazandırıyor "
        f"({s_band(n)}{largest_gain_scope(r)})"
        + (f"; {ku}" if (ku := ku_linear(r)) else "")
        + ". Sertifikalı bir üst sınır (D1g), iki tasarımın da ulaştığı hızlarda daha iyi "
        "bir eniyileyicinin en çok ne ekleyebileceğini gösteriyor"
        f"{bound_note(r, r.cases(cp.LIMITED, 'D1g - D2'))}; hız aralığının uzayıp uzamayacağı hakkında bir "
        "şey söylemiyor. Sabit zarflı gönderim (D4) ana durumda darbe biçimlendirmeden sonra orta hızda "
        f"yaklaşık {t(abs(d4s['middle']), 1)} dB daha {more} aydınlatma veriyor. Darbe biçimlendirilmiş iki "
        f"sinyalin izinli ortalama çıkış güçleri arasındaki oran {rng(r.power(m)['shaped']['ratio_db'])} dB."
        + ("" if why["follows"] else f" {cause_notes(why)}.")
        + behind_notes(d4s)
    )
    if d4c is not None:
        text += (
            " Kırpma ve süzme eklenmiş sıradan doğrusal tasarım (D2c) ana durumda ortak hız aralığının "
            f"tamamında D4'e {up(cp.within(d4c))} dB içinde kalıyor"
        )
        others = [c for c in r.cases(cp.LIMITED, "D4 - D2c, shaped") if c != m]
        if others:
            v = r.span(others, "D4 - D2c, shaped", "middle")
            text += (
                f"; D2c'nin hesaplandığı öbür {len(others)} yayın sınırlı S bandı durumunda (referans doyma gücüyle) "
                f"orta hızda D4 − D2c {rng(v, sign=True)} dB"
            )
        text += "."
    if cp._opposite(s):
        text += " Eşit DC güçte düşük ve orta hızlarda sonucun işareti, “eşit”in tanımına bağlı."
    elif behind := dc_behind(r):
        text += f" {behind}."
    return text


def _below_reason(r: cp.Results, targets: list) -> str:
    """Why the D2 designs at these targets do not count for D2c, from the reading of their block."""
    rules = set()
    for e in targets:
        front = r.front[e["case"]]
        other = rep.MEMBER["D2c"] + e["design"].removeprefix("D2c")
        _, made_for, rec, admissible = rep.front_origin(front, other)[e["target_db"]]
        point = next(p for p in front["points"] if p["gamma_db"] == made_for)
        limits = point.get("limits") or front.get("limits")
        aclr = ((limits or {}).get("emission") or {}).get("aclr_min_db", cp.ACLR_DB)
        seen = rep.emission_reading(rec, aclr, limits)
        if not admissible or not seen["short"] or seen["evm_above"] or seen["not_measured"]:
            return "o D2 tasarımı, orada D2c için sayılmanın koşullarını tutmuyor"
        rules |= set(seen["short"])
    names = " ya da ".join(
        RULE_READ[k] + "nın" * (k == "aclr") + "nin" * (k == "mask") for k in rules
    )
    return f"o D2 tasarımı raporlanan bloğunda {names} altında okunduğu için D2c'ye sayılmıyor"


def _below_notes(r: cp.Results) -> str:
    """Where and why the front of D2c reads below that of D2 (DEC-46); empty where it does not."""
    below = r.summary.get("front_reading_d2c_below_d2") or {}
    targets, most = below.get("targets") or [], below.get("at_equal_rate")
    parts = []
    if targets:
        parts.append(
            f"aynı hedefte {len(targets)} yerde ("
            + "; ".join(
                f"{tr_case(e['case'])}, {tr_design(e['design'])}, {t(e['target_db'])} dB hedefi: {up(e['lower_by_db'])} dB"
                for e in targets
            )
            + f"), çünkü {_below_reason(r, targets)}"
        )
    if most:
        parts.append(
            "hedeflerin arasında, çünkü bir D2c noktası aynı hedefin D2 noktasından daha düşük hızda olabilir ve "
            f"cepheler noktalar arasında doğru parçasıdır. Eşit hızda en büyük fark {up(most['lower_by_db'])} dB "
            f"({tr_case(most['case'])}, {tr_design(most['design'])}, {t(most['rate'])} bit/s/Hz)"
        )
    if not parts:
        return ""
    return (
        "Darbe biçimlendirmeden sonra D2c cephesi yer yer D2 cephesinin altında okunuyor: "
        + "; ".join(parts)
        + "."
    )


def _views_notes(r: cp.Results) -> str:
    """What the reading by measured illumination means for the other views, with its size."""
    lower = r.summary.get("front_reading_lower")
    if lower is None:
        return ""
    text = (
        "Seçim, ölçüldüğü yerde, darbe biçimlendirmeden sonraki aydınlatmaya göre yapılır. Simge hızındaki "
        "değerler ve birim DC güç başına değerler aynı tasarımındır; bu yüzden hedefin kendi tasarımından düşük "
        "olabilir"
    )
    per_dc = ", ".join(rep.PER_DC_DESIGNS)
    parts = []
    if found := lower["symbol rate"]:
        entries = "; ".join(
            f"{tr_case(e['case'])}, {tr_design(e['design'])}, {t(e['target_db'])} dB hedefi"
            for e in found
        )
        parts.append(
            f"simge hızında (DC sınırlılar dahil) {len(found)} kayıtta, en çok {up(found[0]['lower_by_db'])} dB "
            f"({entries})"
        )
    if found := lower["per DC power"]:
        parts.append(
            f"birim DC güç başına (DC sınırı olmayan {per_dc}) {len(found)} kayıtta (durum, tasarım ve hedef ayrı "
            f"sayılır), en çok {up(found[0]['lower_by_db'])} dB"
        )
    return text + (f": {'; '.join(parts)}." if parts else "; bu cephelerde böyle bir hedef yok.")


def _reading_notes(r: cp.Results) -> list[str]:
    """How a front is read, and where that changes a stored front by more than a trifle: one entry
    per paragraph."""
    same = f"{rep.SAME_RATE:g}".replace(".", ",")
    out = [
        "Cephelerin okunması: bir SINDR hedefi için yapılmış tasarım daha düşük her hedefe de hizmet "
        "eder; kullanıcılar istenenden fazlasını alır. Hata vektörü büyüklüğü kuralının bağladığı yerde "
        "böyle bir tasarım, düşük hedef için yapılmış olandan daha çok aydınlatabilir, çünkü istenen "
        "sinyal büyüdükçe bağıl hata küçülür ve dizi daha çok güç yayabilir. Bu yüzden D2, D2c, D3 ve "
        "D4 cepheleri (DC sınırlı ya da sınırsız) her hedefte, o hedef ve daha yüksek hedefler için saklanmış "
        "uygun tasarımlar içinde en çok aydınlatanı alır (uygun: kendi SINDR hedefini ve hata vektörü büyüklüğü "
        "kuralını ölçüldüğü gibi tutan). D2c için D2 tasarımları da sayılır (raporlanan bloklarında "
        "sızıntı oranını ve maskeyi de tutuyorlarsa): kırpılmamış D2c sinyali o türden bir tasarımdır ve "
        "D2c araması ona yalnızca bir pay ızgarası üzerinde ulaşır. Nokta, hedef için yapılmış tasarımın "
        "hızına, alınan tasarımın hızı daha düşükse ona çizilir. Bir tasarım daha düşük her hıza da "
        "hizmet ettiği için bu cephelerin her biri, durumun en düşük hedefinde istenen hızdan, en çok "
        f"aydınlatan uygun tasarımla başlar; saklanan bir nokta bu hızın altında ya da {same} bit/s/Hz'den az "
        "üstündeyse cephe o noktadan başlar."
    ]
    if text := _views_notes(r):
        out.append(text)
    cases = [c for c in cp.LIMITED + cp.FREE + cp.KU + cp.SENSITIVITY if c in r.gaps]
    items = []
    for c in cases:
        counts = cp.reading_counts(r, c)
        large = {d: n for d, n in counts.items() if n["gain_db"] >= cp.READING_SMALL_DB}
        if large:
            parts = [
                f"{d} {n['n']} hedefte, en çok {up(n['gain_db'])} dB" for d, n in large.items()
            ]
            items.append(f"- {tr_case(c)}: {'; '.join(parts)}.")
    limit = t(cp.READING_SMALL_DB)
    if items:
        out.append(
            f"Bu okumanın {limit} dB ya da daha çok yükselttiği, DC sınırı olmayan cepheler (saklanan {len(cases)} "
            "durumun hepsine bakıldı; hedef sayısı, cephenin başka bir tasarım aldığı hedeflerin sayısıdır):\n\n"
            + "\n".join(items)
        )
    else:
        out.append(
            f"Saklanan durumlarda DC sınırı olmayan hiçbir cephe bu yüzden {limit} dB ya da daha fazla değişmiyor."
        )
    if text := _below_notes(r):
        out.append(text)
    return out


def _range_notes(r: cp.Results) -> list[str]:
    """Definition of the common rate range (``COMMON_RANGE`` of the report), with what it leaves out."""
    out = [
        "Ortak hız aralığı: her çiftin, karşılaştırıldığı düzeyde (simge hızı ya da darbe biçimlendirmeden "
        "sonra) kendi aralığı vardır. Aralık, iki cephenin ilk hızlarının büyüğünde başlar. Uzun cephenin, kısa "
        "cephenin son noktasını aşmayan son saklanan noktasında biter; iki tasarımın da noktasının bulunduğu en "
        "yüksek hedefte iki hızın küçüğü de böyle bir nokta sayılır ve bu hızların büyüğü alınır. Düşük hız "
        "aralığın başı, orta hız başı ile sonunun ortalaması, son da aralığın sonudur. Aralığın sonu, onunla "
        "birlikte ortası, çifte bağlıdır: ayrı çiftlerin orta ve son değerleri genelde ayrı hızlardadır ve "
        "birbirine eklenmez. Son, örneklenen hedeflerden gelir, tasarımların en iyi hâlde ulaşabileceği yerden "
        "değil; bu yüzden ayrı durumların son değerleri birbiriyle karşılaştırılamaz."
    ]
    starts = [
        [g["from_rate"] for g in gaps.values() if isinstance(g, dict) and "from_rate" in g]
        for gaps in r.gaps.values()
    ]
    spread = max((max(x) - min(x) for x in starts if x), default=0.0)
    text = f"Bir durumun çiftlerinin ilk hızları birbirinden en çok {up(spread, 3)} bit/s/Hz ayrı"
    if spread <= rep.ONE_START:
        text += (
            "; aynı durumun ve düzeyin düşük hız değerleri bu yüzden birbiriyle karşılaştırılabilir"
        )
    out.append(text + ".")
    pairs = [
        (label, g)
        for label in ("D3 - D2", "D4 - D3", "D4 - D3, shaped", "D4 - D2c, shaped")
        if (g := r.gap(cp.MAIN, label))
    ]
    out.append(
        "Ana durumda aralığın başı / ortası / sonu (bit/s/Hz): "
        + "; ".join(
            f"{tr_label(label)}: "
            + " / ".join(
                t(x) for x in (g["from_rate"], 0.5 * (g["from_rate"] + g["to_rate"]), g["to_rate"])
            )
            for label, g in pairs
        )
        + "."
    )
    out.append(
        "Aralığın sonundan kısa cephenin son noktasına kadar uzun cephe yalnızca iki nokta arasındaki kirişle "
        "bilinir; bu parça aralığa dahil değildir."
    )
    side = {"at least": "en az ", "at most": "en çok ", "": ""}
    beyond = cp.beyond_range(r)
    if beyond:
        items = []
        for c, label, last in beyond:
            value = cp.side_value(last).removeprefix(last["side"]).strip().replace(".", ",")
            items.append(f"{tr_label(label)}, {tr_case(c)}: {side[last['side']]}{value}")
        out.append(
            f"Uzun cephe bu kirişten okunursa, {cp.ACLR_DB:g} dB sınırlı, referans doyma güçlü S bandı durumlarının "
            "şu karşılaştırmalarında kısa cephenin son noktasındaki uzaklık, aralığın içindeki en büyük uzaklıktan "
            "fazla: "
            + "; ".join(items)
            + ". “En az” ve “en çok”, uzun cephe iki noktası arasında aşağı "
            "büküldüğünde geçerlidir."
        )
    return out


def tr_label(label: str) -> str:
    """Turkish name of a difference of the summary."""
    return label.replace(" - ", " − ").replace(", shaped", " (darbe biçimlendirmeden sonra)")


def _power_notes(r: cp.Results, lim: dict) -> list[str]:
    p2, p3, shaped = lim["p2"], lim["p3"], r.power(cp.MAIN)["shaped"]
    out = [
        "### B1. Aynı yayın sınırı iki sinyal ailesine farklı çıkış gücü bırakıyor",
        "",
        f"- Ana durumun kuralları: {rules_tr(r)}. "
        + (
            "İlk ikisi elemanın sürüşünü sınırlar. Sonuncusu kullanıcının aldığı sinyalle ilgilidir; "
            "tasarımları sınırlar, aşağıdaki iki sürüşe girmez."
            if cp.evm_rule(r) is not None
            else "Aşağıdaki sürüşler bu kurallardan gelir."
        ),
        f"- Gauss benzeri sinyal (D2, D3): sürüş en çok {t(p2['drive_db'])} dB (doyma giriş gücüne göre); "
        f"eleman başına çıkış gücünün simge hızındaki tasarım değeri P_g = {t(p2['p_g'])} P_sat.",
        f"- Sabit zarflı sinyal (D4): {t(p2['ce_obo_db'])} dB çıkış geri çekilmesi; simge hızındaki tasarım "
        f"değeri P_c = {t(p2['p_c'])} P_sat.",
        f"- Tasarım değerlerinin oranı {t(p2['ratio_db'])} dB. Bu değer zarfı her an sabit sayar; simge hızı "
        "modelinin varsayımı budur.",
        f"- Sızıntısı ölçülen darbe biçimlendirilmiş sinyallerin ortalama çıkış gücü doymaya göre "
        f"{rng(shaped['gauss_db'])} dB (Gauss) ve {rng(shaped['ce_db'])} dB (simge anlarında sabit zarf). "
        f"Oran: **{rng(shaped['ratio_db'])} dB**. Güç ölçerin göstereceği oran budur.",
        "- İki oran aynı sinyallere ve aynı sürüşlere aittir. Yükseltecin, darbenin ve sınırın özelliğidir; "
        "ön kodlayıcıya bağlı değildir.",
        *calibration_notes(
            r,
            cp.LIMITED + cp.FREE,
            scope="S bandı, referans doyma gücü, yayın sınırlı ve sınırsız durumlar",
        ),
        f"- Rapp s = 3 için tasarım değerleri: P_g = {t(p3['p_g'])}, P_c = {t(p3['p_c'])}, oran "
        f"{t(p3['ratio_db'])} dB.",
        "- Güven: sürüş sınırları zaman bölgesinde, darbe biçimlendirilmiş sinyalin sızıntı oranı ve maske "
        "payı ölçülerek bulunur (`study.drive_limits`). Tek bir yükselteç ve bir spektrum ölçümüyle sınanabilecek olan, "
        "darbe biçimlendirilmiş sinyallerin oranıdır (`QUESTIONS.md`, K7).",
        "",
    ]
    return out


def largest_gain_note(r: cp.Results, cases) -> str:
    """To which case the largest D3 - D2 at the low and middle rates belongs, and that of the others."""
    e = cp.largest_low_middle(r, cases)
    if e is None:
        return ""
    where = "en düşük ortak hızda" if e["key"] == "low" else "ortak aralığın ortasında"
    margins = " bağlantı payları eklenmiş değişkede" if e["margins_db"] else ""
    return (
        f" Düşük ve orta hızların en büyüğü{margins} ({tr_case(e['case'])}), {where} ({t(e['rate'], 3)} bit/s/Hz); "
        f"öbür {e['others']} durumda en çok {up(e['others_db'])} dB."
    )


def _linear_notes(r: cp.Results, lim: dict, cases: list, lowmid: float) -> list[str]:
    m, chk = cp.MAIN, r.summary["checks"]
    whole = max(cp.within(r.need(c, "D3 - D2")) for c in cases)
    n_lim, bad = chk["d3_by_group"].get("emission limit", (0, 0))
    others = {k: v for k, v in chk["d3_by_group"].items() if k != "emission limit"}
    own = cp.calibration_facts(r, cases, capped=False)
    bounds = r.cases(cp.LIMITED, "D1g - D2")
    small = lowmid < 0.05
    head = (
        "Yükselteç-farkında eniyileme düşük ve orta hızlarda kazandırmıyor"
        if small
        else "Yükselteç-farkında eniyilemenin kazancı"
    )
    out = [
        f"### B2. {head} (Soru 1)",
        "",
        f"- Ana durumda D3 − D2, simge hızında (düşük / orta / son): {three(r.need(m, 'D3 - D2'), True)}.",
        f"- {s_band(len(cases))}: düşük ve orta hızda en çok {up(lowmid)} dB, ortak hız "
        f"aralığının tamamında en çok {up(whole)} dB.{largest_gain_note(r, cases)}",
        f"- D3'ün D2'nin altında kaldığı nokta sayısı: bu durumlarda {n_lim} noktada {bad}"
        + (
            "; ayrı sayılan öbür karşılaştırmalarda "
            + ", ".join(f"{group_name(k)} {v[0]} noktada {v[1]}" for k, v in others.items())
            if others
            else ""
        )
        + "."
        + (
            " D2 aynı hedefte D3'ün adaylarından biridir, bu yüzden D3 orada D2'nin altında olamaz; bu durumlarda "
            f"{own['d3']} noktanın {own['taken']} tanesinde D3, D2 tasarımının kendisidir."
            if own["d3"]
            else ""
        )
        + (
            f" Bunların dışında bütün durumlarda toplam {chk['d3_below_d2_evm']} noktada D3, D2'nin altında ya "
            "da yok, ama orada EVM kuralı bağlıyor; ayarlama iki tasarıma orada farklı sınırlar verir."
            if chk.get("d3_below_d2_evm")
            else ""
        ),
        "- D1g − D2 (aynı sürüş sınırıyla, Gauss sinyalli bir doğrusal tasarımın iki tasarımın da ulaştığı "
        f"hızlarda kazanabileceği en büyük pay): ana durumda {three(r.need(m, 'D1g - D2'))}; "
        f"aynı {len(bounds)} durumda orta hızda {rng(r.span(bounds, 'D1g - D2', 'middle'))} dB, farkın en büyük "
        f"olduğu hızda {rng(r.span(bounds, 'D1g - D2', 'max'))} dB.",
    ]
    missing, proven = r.missing_d2(cases)
    if missing:
        out.append(
            f"- Bu durumlarda {missing} hedefte D3 noktası var, D2 araması nokta bulamadı. Bunların {proven} "
            "tanesinde hedef, D2'nin kendi ulaştığı en büyük ortak SINDR değerinin altında; yani eksik nokta "
            "aramanın hatasıdır, D2'nin özelliği değil. Bu hedefler karşılaştırmanın dışındadır."
        )
    cov = r.summary.get("coverage", {}).get(m, {}).get("D2")
    if cov and cov["uncovered_to_db"] > cov["uncovered_from_db"]:
        end = t(cov["uncovered_to_db"], 1)
        out.append(
            f"- Karşılaştırmanın kapsamadığı aralık: ana durumda D1g, D2'nin son noktasından "
            f"({t(cov['uncovered_from_db'], 1)} dB SINDR) sonra "
            + (f"{end} dB'ye kadar" if cov["to_is_max_min"] else f"en az {end} dB'ye kadar")
            + " tasarım veriyor. Daha uzun bir hız aralığı bu sınırla dışlanmıyor."
        )
    if small:
        out.append(
            f"- Yorum: sızıntı oranını ve maskeyi tutan en yüksek sürüşte Gauss sinyalin bozulması eleman "
            f"çıkışında yararlı kısmın {t(lim['p2']['sdr_db'], 1)} dB altında. Bozulmayı yok sayıp geri "
            "çekilmesini ve payını iyi seçen tasarım düşük ve orta hızlarda neredeyse hiçbir şey kaybetmiyor. "
            "Yüksek hız ucundaki değerler bir cephenin bittiği yeri gösterir, tipik "
            "kazancı değil."
        )
    out += evm_notes(r, cases, ("D2", "D3"), scope=f"aynı {len(cases)} durum")
    out += [
        "- Güven: D1g bir önermeye (Önerme 1) dayanır ve her noktada ikili sertifikayla denetlenir "
        f"(ikili boşluk {sci(chk['certificate_gap_db_min'])} ile {sci(chk['certificate_gap_db_max'])} dB "
        f"arasında; DC sınırı olmayan {chk['gauss_bound_checked']} noktada {chk['gauss_bound_violations']} "
        "ihlal).",
        "",
    ]
    return out


def _ahead(r: cp.Results, cases) -> bool:
    """D4 lies above D3 at every common rate of the cases, at symbol rate and after pulse shaping."""
    labels = ("D4 - D3", "D4 - D3, shaped")
    return min(r.need(c, x)["min"] for x in labels for c in r.cases(cases, x)) > 0


def _envelope_notes(r: cp.Results, lim: dict, cases: list) -> list[str]:
    m = cp.MAIN
    d4, d4s, design = r.need(m, "D4 - D3"), r.need(m, "D4 - D3, shaped"), lim["p2"]["ratio_db"]
    ahead = _ahead(r, cases)
    line = f"- Ana durumda, simge hızında D4 − D3 (düşük / orta / son): {three(d4, True)}."
    if abs(d4["low"] - design) < 0.05:
        line += (
            f" En düşük hızdaki değer, tasarım değerlerinin oranına ({t(design)} dB) "
            f"{up(abs(d4['low'] - design))} dB içinde eşit."
        )
    return [
        "### B3. "
        + (
            "Sabit zarf doğrusal tasarımın üstünde (Soru 2)"
            if ahead
            else "Sabit zarf her hızda üstte değil (Soru 2)"
        ),
        "",
        line,
        f"- Ana durumda D4'ün kendi üst sınırına uzaklığı, simge hızında (D1c − D4): {three(r.need(m, 'D1c - D4'))}.",
        f"- Darbe biçimlendirmeden sonra D4 − D3: ana durumda {three(d4s, True)}; {s_band(len(cases))} "
        "içinde orta hızda "
        f"{rng(r.span(cases, 'D4 - D3, shaped', 'middle'), sign=True)} dB. Ana durumda karşılaştırılacak oran, "
        f"darbe biçimlendirilmiş sinyallerin güç oranıdır ({rng(r.power(m)['shaped']['ratio_db'])} dB). Simge hızı "
        "modeli sabit zarflı sinyalin gücünü yalnızca simge anlarındaki değeriyle sayar; ölçümde beklenecek "
        "olan ikinci değerdir.",
        *(
            [
                " ".join(
                    ["- D4'ün tohuma bağlı yayılımı: Bölüm 4.", seed_close(r, cases, cp.MAIN)]
                ).rstrip()
            ]
            if seed_notes(r)
            else []
        ),
        *evm_notes(r, cases, ("D4",), scope=f"aynı {len(cases)} durum"),
        *([f"- {cause_notes(why)}."] if not (why := advantage(r))["follows"] else []),
        *_alphabet_illumination(r),
        "- Bedeli: blok başına dışbükey olmayan eniyileme, bloğun bütün simgelerini önceden bilme, "
        "CP-OFDM ile uyumsuzluk, aynı donanımda daha yüksek DC tüketimi.",
        "",
    ]


def _targets_tr(targets) -> str:
    """``−14,79; 1,71 ve 6,61 dB``."""
    names = [t(x) for x in targets]
    return " ve ".join(["; ".join(names[:-1]), names[-1]] if len(names) > 1 else names) + " dB"


def _main_tr(case: str) -> str:
    """Short name of a main case, for a text that has given the full one."""
    names = {cp.MAIN: "S bandı ana durumu", cp.KU[0]: "Ku bandı ana durumu"}
    return names.get(case) or tr_case(case)


def _at_targets_tr(some, every) -> str:
    """Some targets of the QPSK check, in the locative: ``1,71 ile 6,61 dB arasındaki 6 hedefte``."""
    kind, named = cp.detection.split_targets(some, every)
    if kind == "all":
        return f"{len(every)} hedefin hepsinde"
    if kind == "run":
        return f"{t(named[0])} ile {t(named[1])} dB arasındaki {len(some)} hedefte"
    if kind == "but":
        return f"{_targets_tr(named)} dışındaki {len(some)} hedefte"
    return f"{_targets_tr(some)} hedef{'lerinde' if len(some) > 1 else 'inde'}"


def _not_compared_tr(check) -> str:
    """The targets of the check without a comparison, in a sentence, or ""."""
    found = {}
    for x in check.data.get("left_out", []):
        found.setdefault(x["case"], []).append(x["target_db"])
    where = " / ".join(f"{tr_case(c)}: {_targets_tr(v)}" for c, v in found.items())
    return (
        f"Saklanan cephede D3 olmadığı için karşılaştırılmayan hedefler: {where}. " if where else ""
    )


def _illumination(check, case: str, pair: str) -> list[float]:
    """D4 - D3 after pulse shaping (dB) over all targets and seeds of a case."""
    return [v for g in check.targets(case) for v in check.illumination_db(case, g, pair)]


def _alphabet_illumination(r: cp.Results) -> list[str]:
    """How D4 - D3 in illumination moves with the alphabet of the user symbols (DEC-48, DEC-53)."""
    if (check := cp.symbol_check(r)) is None:
        return []
    d = cp.detection
    stored, best, ranked = (
        cp.alphabet_change(check, k) for k in (d.QPSK, d.QPSK_BEST, d.QPSK_RANKED)
    )
    every = {c: check.targets(c) for c in check.cases}
    compared = "; ".join(
        f"{_main_tr(c)} ({tr_case(c)}) {len(v)} hedefte ({t(v[0])} ile {t(v[-1])} dB arasında)"
        for c, v in every.items()
    )
    left = {}
    for x in check.data.get("left_out", []):
        left.setdefault(x["case"], []).append(x["target_db"])
    missing = " / ".join(f"{_main_tr(c)}, {_targets_tr(v)}" for c, v in left.items())
    lines = [
        "- Bu fark kullanıcı simgelerinin dağılımına da duyarlı (DEC-48, DEC-53). Cepheler Gauss dağılımlı "
        "simgelerle hesaplandı. QPSK simgeleriyle ayrı bir kontrol yapıldı (`results/c3/alphabet/ALPHABET.md`):",
        f"  - Karşılaştırılan: aynı SINDR hedefi için yapılmış D3 ve D4, darbe biçimlendirmeden sonra, "
        f"{len(check.seeds)} tohumla. {compared}."
        + (f" Saklanan cephede D3 olmayan hedefler dışarıda kaldı: {missing}." if missing else ""),
        "  - QPSK için birkaç D3 seçeneği denendi. SINDR hedefini ve EVM kuralını tutanlardan en çok aydınlatanı alındı.",
    ]
    for c in every:
        a, b = (_illumination(check, c, k) for k in (d.GAUSSIAN, d.QPSK_BEST))
        if a and b:
            lines.append(
                f"  - {_main_tr(c)}, D4 − D3: Gauss {rng((min(a), max(a)), sign=True)} dB, "
                f"QPSK {rng((min(b), max(b)), sign=True)} dB."
            )
    lines.append(
        f"  - Aynı hedefte ve tohumda Gauss'tan QPSK'ye geçince D4 − D3 {rng(best, sign=True)} dB değişiyor. D3 "
        f"saklandığı gibi kullanılırsa değişim {rng(stored, sign=True)} dB."
    )
    off, off_best = (
        " / ".join(
            f"{_main_tr(c)}, {_at_targets_tr(x, v)}"
            for c, v in every.items()
            if (x := check.unranked(c, k, cp.MATCHED))
        )
        for k in (d.QPSK, d.QPSK_BEST)
    )
    if off or off_best:
        lines.append(
            f"  - Uyarı: bazı hedeflerde D3, hedefinden {t(d.SINDR_TOL_DB)} dB'den çok sapıyor ya da hedefi veya bir "
            "kuralı tutmuyor. Oradaki değerler tam eşit SINDR'da bir karşılaştırma değildir."
        )
        lines += [
            f"    - {name}: {at}."
            for name, at in (("Saklanan D3", off), ("En çok aydınlatan seçenek", off_best))
            if at
        ]
    if off_best:
        lines.append(
            f"    - Yalnızca hedefe {t(d.SINDR_TOL_DB)} dB içinde kalan seçenekler alınırsa değişim "
            f"{rng(ranked, sign=True)} dB."
        )
    return lines


def _symbol_notes(r: cp.Results) -> list[str]:
    """The condition on the lead of D3 over D4 for a receiver with the user data, and what QPSK gives."""
    lines = [
        "  - **Kullanıcı verisini bilen alıcıda D3'ün D4'e üstünlüğü Gauss dağılımlı kullanıcı simgeleri için "
        "geçerlidir (DEC-48, DEC-53).** "
        "Raporun bütün tasarımları ve tespit sayıları bu simgelerle hesaplandı. Kullanıcı verisini ya da bütün "
        "simge akışlarını bilen bir alıcıda sıra, bilinen simgelerin dalga biçiminin ne kadarını açıkladığına "
        "bağlı; D4 için bu pay simgelerin dağılımıyla değişiyor."
        + (
            f" EVM sınırı (%{100 * waveform.EVM_QPSK:g}) ise standardın QPSK için verdiği değerdir.".replace(
                ".5)", ",5)"
            )
            if cp.evm_rule(r) == waveform.EVM_QPSK
            else ""
        )
    ]
    decided = (
        "  - Karar (DEC-51): Gauss simgeleri çalışmanın ana durumu olarak kalıyor; QPSK yalnızca iki ana duruma "
        "ekleniyor. Öbür cepheler için QPSK sonucu yok (`docs/c3/QUESTIONS.md`, A12)."
    )
    check = cp.symbol_check(r)
    if check is None:
        return [
            *lines,
            "  - QPSK simgeleriyle yapılan kontrolün sonuç dosyası burada yok.",
            decided,
        ]
    d, tie = cp.detection, t(check.tie_db, 1)
    lines.append(
        f"  - QPSK simgeleriyle kontrol (`results/c3/alphabet/ALPHABET.md`): {len(check.seeds)} tohumla D4 QPSK "
        "simgeleriyle yeniden tasarlandı, D3 QPSK akışlarıyla sürüldü. Aşağıda yalnızca kullanıcı verisini bilen, "
        "referans anteni olmayan alıcıda D3 − D4 tespit oranı farkı var; tohumlar üzerinde en küçük ile en büyük "
        "değer. Her hedefte ve kazançta denenen kabul edilebilir seçeneklerin (SINDR hedefini ve EVM kuralını "
        "tutan D3'lerin) en iyisi alındı; bunun QPSK için en iyi D3 olduğu gösterilmedi. "
        f"{tie} dB'den küçük fark ayırt edilmez. {_not_compared_tr(check)}".rstrip()
    )
    if check.later_search():
        case, target = d.LATER_SEARCH
        before, after = [check.lead_db(case, target, k) for k in (d.AGAIN, d.QPSK_BEST)]
        lines.append(
            f"  - {tr_case(case)}, {t(target)} dB: D3'ün QPSK için araması, sonuca ilk bakıştan sonra genişletildi "
            f"(DEC-53). Bu D3'ün lehinedir: 0 dBi'de D3 − D4 {rng((min(before), max(before)), sign=True)} dB yerine "
            f"{rng((min(after), max(after)), sign=True)} dB. Başka hedefin değeri değişmedi."
        )
    off = {
        g: " / ".join(
            f"{tr_case(c)}, {_at_targets_tr(x, check.targets(c))}"
            for c in check.cases
            if (x := check.unranked(c, d.QPSK_BEST, (key,)))
        )
        for key, g in d.CHECK_GAINS
    }
    if any(off.values()):
        lines.append(
            "  - Tespit raporu bu QPSK çiftlerinin bir kısmını sıralamazdı: tasarımlardan biri hedeften "
            f"{t(d.SINDR_TOL_DB)} dB'den çok sapıyor ya da hedefi veya bir kuralı tutmuyor. En iyi seçenek her kazanç "
            "için ayrı alındı, bu yüzden liste kazanca göre değişiyor."
        )
        lines += [f"    - Sıralanmazdı, {t(g, 0)} dBi: {at}." for g, at in off.items() if at]
    words = {
        "kept": f"D3 bütün tohumlarda en az {tie} dB önde kalıyor",
        "some": f"D3 yalnızca bazı tohumlarda en az {tie} dB önde",
        "tie": f"D3'ün üstünlüğü {tie} dB'nin altına iniyor",
        "gone": "D3 bütün tohumlarda D4'ün gerisinde",
        "none": "D3 Gauss simgeleriyle de önde değildi",
    }
    lines.append(f"  - D3'ün üstünlüğü QPSK ile ne oluyor (“önde”: en az {tie} dB):")
    for case in check.cases:
        for key, g in d.CHECK_GAINS:
            parts, found = [], check.outcomes(case, key)
            for k, targets in found.items():
                values = [
                    [v for x in targets for v in check.lead_db(case, x, pair, key)]
                    for pair in (d.GAUSSIAN, d.QPSK_BEST)
                ]
                if targets:
                    gauss, qpsk = (rng((min(v), max(v)), sign=True) for v in values)
                    parts.append(
                        f"{_at_targets_tr(targets, check.targets(case))} {words[k]} "
                        f"(QPSK {qpsk} dB; Gauss {gauss} dB)"
                    )
            line = f"    - {tr_case(case)}, uyduya doğru {t(g, 0)} dBi: {'; '.join(parts)}."
            every, some = check.not_apart(case, key, found["gone"])
            if every:
                v = [-x for y in every for x in check.lead_db(case, y, d.QPSK_BEST, key)]
                line += (
                    f" {_at_targets_tr(every, check.targets(case))} D4 yalnızca {rng((min(v), max(v)))} dB önde; iki "
                    "tasarım orada ayırt edilemiyor."
                )
            if some:
                line += f" {_at_targets_tr(some, check.targets(case))} D4'ün farkı bazı tohumlarda {tie} dB'nin altında."
            lines.append(line)
    for case in check.cases:
        if close := check.close(case):
            v = [-x for g in close for x in check.lead_db(case, g, d.QPSK_BEST)]
            lines.append(
                f"  - {tr_case(case)}, {_targets_tr(close)}, 0 dBi: D4 burada {rng((min(v), max(v)))} dB önde, ama bu "
                f"değer {tie} dB sınırına yakın. Kesin olan D3'ün önde olmadığıdır, D4'ün önde olduğu değil."
            )
    (a, b), (c, e) = (check.shares(k) for k in ("gaussian", "qpsk"))
    lines.append(
        f"  - Kontrolde görülen neden: algılama yönünde D4 dalga biçiminin kullanıcı verisiyle açıklanan payı Gauss "
        f"simgeleriyle {rng((a, b))}, QPSK simgeleriyle {rng((c, e))}. Kapsam dışı: öbür durumlar ve kullanıcı "
        "yerleşimleri, 16QAM, çok taşıyıcılı sinyaller (zaman örnekleri Gauss dağılımına yakındır, QPSK değerleri "
        "onlara taşınmaz), baştan QPSK için tasarlanmış bir D3 ve D2c."
    )
    return [*lines, decided]


def _clipping_notes(r: cp.Results) -> list[str]:
    m = cp.MAIN
    out = ["### B4. Kırpma ve süzme eklenmiş doğrusal tasarım (D2c)", ""]
    d2c, d4c = r.gap(m, "D2c - D3, shaped"), r.gap(m, "D4 - D2c, shaped")
    if d2c is None or d4c is None:
        n = r.d2c(m)["n"]
        line = (
            f"- Ana durumda saklanan {n} D2c noktası var; ortak bir hız aralığında karşılaştırmaya yetmiyor."
            if n
            else "- Ana durumda D2c noktası yok."
        )
        return [*out, line, ""]
    cases = r.cases(cp.LIMITED, "D4 - D2c, shaped")
    out += [
        "- Bu bölümün farkları darbe biçimlendirmeden sonradır. D2c cephesi, okuma kuralı gereği uygun D2 "
        "tasarımlarını da içerir.",
        f"- Ana durumda D2c − D3 (düşük / orta / son): {three(d2c, True)}.",
        f"- Ana durumda D4 − D2c: {three(d4c, True)}. Ortak hız aralığının tamamında en küçük "
        f"{t(d4c['min'], 2, True)}, en büyük {t(d4c['max'], 2, True)} dB. **İki cephe birbirine "
        f"{up(cp.within(d4c))} dB içinde.**",
        f"- D2c'nin hesaplandığı {len(cases)} yayın sınırlı S bandı durumunda (referans doyma gücüyle) orta hızda: "
        "D2c − D3 "
        f"{rng(r.span(cases, 'D2c - D3, shaped', 'middle'), sign=True)} dB; D4 − D2c "
        f"{rng(r.span(cases, 'D4 - D2c, shaped', 'middle'), sign=True)} dB.",
    ]
    for c in cases:
        if c != m:
            g = r.need(c, "D4 - D2c, shaped")
            out.append(
                f"- {tr_case(c)}: D4 − D2c {three(g, True)}; ortak aralıkta en büyük {t(g['max'], 2, True)} dB."
            )
    fm, facts = r.d2c(m), [r.d2c(c) for c in cases]
    if fm.get("n_hardest"):
        text = (
            f"- Aramanın seçimi: ana durumun {fm['n']} noktasından {fm['n_hardest']} tanesinde ızgaradaki en "
            f"sert kırpma düzeyi (etkin değerin {t(-fm['hardest_clip_db'], 0)} dB altı). Süzmeden sonra "
            f"tepe-ortalama oranı {rng(fm['papr_hardest'], 1)} dB olan bir sinyal kalıyor: doğrusal ön "
            "kodlayıcının sinyalinin fazı, neredeyse sabit zarfla. Düşük SINDR hedefleri kırpma bozulmasını "
            "kaldırıyor."
        )
        out.append(text)
    out += _rival_notes(r, cases)
    if cp.within(d4c) < 0.5:
        out.append(
            "- Ana durumda D4'ün blok düzeyindeki eniyilemesi, kırpma ve süzmenin verdiğinin üstüne az şey ekliyor. "
            "Bu, ana durum için söylenebilir; öbür durumların farkı yukarıdadır."
        )
    total, leaky = sum(x["n"] for x in facts), sum(x["n_leaky"] for x in facts)
    hard, high, low, drive = (
        sum(x.get(k, 0) for x in facts)
        for k in ("n_hardest", "n_margin_high", "n_margin_low", "n_drive_edge")
    )
    missed = sum(x["n_sindr_missed"] for x in facts)
    masked, over = (sum(x.get(k, 0) for x in facts) for k in ("n_mask_missed", "n_evm_missed"))
    v = cp.d2c_validation(facts)
    warn = []
    if hard or high:
        line = (
            f"Bu durumların {total} D2c noktasından {hard} tanesi en sert kırpma düzeyinde, {high} tanesi en "
            "büyük tasarım payında, yani arama aralığının ucunda; D2c kırpmanın yapabileceğinin alt "
            "kestirimidir."
        )
        if not v["two_block"]:
            line += " Izgarayı genişleten ayrı deneme: `VALIDATION.md`, Bölüm 3."
        warn.append(line)
    if low or drive:
        warn.append(
            f"{total} D2c noktasından {low} tanesi aramanın en küçük tasarım payında, {drive} tanesi sürüş "
            "aralığının bir ucunda."
        )
    if v["two_block"]:
        text = (
            "D2c tasarım payı, kırpma düzeyi ve sürüş üzerinde bir aramadır. Arama bir simge bloğunda "
            "yapılır; nokta ikinci bir blokta kabul edilir ve o ikinci bloktan raporlanır, yani raporlanan "
            f"blok seçime katılır. {v['two_block']} noktadan {v['passed']} tanesi ikinci blokta geçti"
        )
        if v["passed"] < v["two_block"]:
            text += f"; doğrulanmamış {v['two_block'] - v['passed']} nokta, arama bloğunun en iyi noktasıdır"
        if v["n"] > v["two_block"]:
            text += (
                f"; {v['n'] - v['two_block']} nokta ise bir blokta seçildi ve bağımsız bir bloktan "
                "raporlandı"
            )
        text += "."
    else:
        text = (
            "D2c üç parametreli bir ızgara aramasıdır; bir simge bloğunda kabul edilir, başka bir blokta "
            "ölçülüp raporlanır."
        )
    text += (
        f" Raporlama bloğunda {total} noktadan {leaky} tanesi sızıntı oranı kuralının altında okunuyor"
        + (f", {masked} tanesi yayın maskesinin altında okunuyor" if masked else "")
        + (
            f", {over} tanesi EVM kuralını kısa blok için tanınan paydan fazla kaçırıyor"
            if over
            else ""
        )
        + f", {missed} tanesi SINDR hedefini kaçırıyor."
        + (" Eksiklerin büyüklüğü ve bedeli Bölüm 4'te." if leaky or masked else "")
    )
    warn.append(text)
    warn.append(
        "Karşılaştırma hedefte değil, ulaşılan hızdadır"
        + (": SINDR hedefini kaçıran nokta ulaştığı hızda çizilir." if missed else ".")
    )
    change = r.summary.get("d2c_block_change_db_max")
    if change:
        warn.append(
            f"Bir D2c noktasının aydınlatması bloktan bloğa {up(change)} dB'ye kadar değişiyor; bu "
            "büyüklükteki farklar ayırt edilemez."
        )
    out += [
        "- Uyarılar. " + " ".join(f"({i}) {w}" for i, w in enumerate(warn, 1)),
        "- Bakılacak yer: `RESULTS.md`, D2c için seçilen çalışma noktaları ve arama sağlığı tabloları; "
        "`fig_fronts_shaped.png` (içi boş işaret: SINDR hedefini ya da EVM kuralını kaçıran, sızıntı oranı ya "
        "da yayın maskesi kuralının ne kadar az olursa olsun altında okunan, ya da bir kural için ölçülmüş "
        "değeri olmayan nokta).",
        "",
    ]
    return out


def clipping_gain(r: cp.Results, cases) -> dict[str, dict]:
    """D2c - D2 after pulse shaping over the common range of the two fronts as read, per case."""
    found = {c: rep._gap(r.front[c], "D2c", "D2", True) for c in cases}
    return {c: g for c, g in found.items() if g}


def _rival_notes(r: cp.Results, cases) -> list[str]:
    """What clipping adds to D2, and which linear design is the closest to D4, from the fronts."""
    gain, out = clipping_gain(r, cases), []
    if gain:
        near = [g[k] for g in gain.values() for k in ("low", "middle")]
        ends = [g["high"] for g in gain.values()]
        line = "- D2c − D2: "
        if cp.MAIN in gain:
            line += f"ana durumda {three(gain[cp.MAIN], True)}; "
        line += (
            f"bu {len(gain)} durumda düşük ve orta hızlarda {rng((min(near), max(near)), sign=True)} dB, aralığın "
            f"sonunda {rng((min(ends), max(ends)), sign=True)} dB."
        )
        if max(near) < 0.05 and max(ends) >= 0.05:
            line += (
                f" Kırpma düşük ve orta hızlarda D2'ye bir şey eklemiyor; {len(gain)} durumun "
                f"{sum(x >= 0.05 for x in ends)} tanesinde aralığın sonunda kazandırıyor."
            )
        out.append(line)
    pair = [r.need(c, "D2c - D3, shaped") for c in r.cases(cases, "D2c - D3, shaped")]
    if pair and max(g[k] for g in pair for k in ("low", "middle")) < 0:
        ahead = sum(g["high"] > 0 for g in pair)
        out.append(
            f"- Yorum: bu {len(pair)} durumun hepsinde düşük ve orta hızlarda sabit zarfın en güçlü doğrusal rakibi "
            "D3'tür"
            + (
                f"; aralığın sonunda, {ahead} durumda, tepe azaltması yapılmış doğrusal tasarımdır (D2c)."
                if ahead
                else "."
            )
        )
    free = (r.summary.get("d2c_against_d2") or {}).get("free")
    if free:
        out.append(
            f"- İki aramanın farkı: D2c aramasının kırpma seçmediği ve aynı hedefte D2 tasarımının bulunduğu, DC "
            f"sınırı olmayan {free['n']} noktanın (bütün durumlar ve sınır taraması) {free['below']} tanesinde "
            f"saklanan D2c noktası D2'nin altında; farkın ortancası {t(free['median'], 2, True)} dB. Bu, iki "
            "aramanın, bloklarının ve ulaşılan SINDR değerlerinin farkıdır; kırpmanın bedeli ya da kazancı değildir."
        )
    return out


def _dc_notes(r: cp.Results) -> list[str]:
    m = cp.MAIN
    s = cp.dc_signs(r, m)
    title = (
        "Eşit DC güçte, düşük ve orta hızlarda, işaret tanıma bağlı"
        if cp._opposite(s)
        else "Eşit DC güçte sabit zarf ana durumda, düşük ve orta hızlarda, geride"
        if (behind := dc_behind(r))
        else "Eşit DC güç"
    )
    out = [f"### B5. {title}", "", "- Kapsam: aksi yazılmadıkça yalnızca ana durum."]
    if not cp._opposite(s) and behind:
        out.append(f"- {behind}.")
    for cap in r.front[m]["spec"].get("caps") or []:
        for level, tail in (("simge hızı", ""), ("darbe biçimlendirmeden sonra", ", shaped")):
            a, b = (
                r.gap(m, f"D4 - D3 at DC {cap:g}{tail}"),
                r.gap(m, f"D3 - D2 at DC {cap:g}{tail}"),
            )
            if a is None:
                continue
            line = f"- Yükselteçler sabit, ortalama DC yükü en çok {t(cap)}, {level}: D4 − D3 = {three(a, True)}"
            if b is not None:
                line += f"; D3 − D2 orta hızda {t(b['middle'], 2, True)} dB"
            out.append(line + ".")
        d = r.gap(m, f"D2c - D3 at DC {cap:g}, shaped")
        out.append(
            f"- Aynı DC sınırında D2c − D3 (dalga biçimi düzeyinde): {three(d, True)}."
            if d
            else f"- DC yükü {t(cap)} için D2c karşılaştırması yok: arama yeterli sayıda kabul edilebilir nokta "
            "bulamadı. Bu, kırpma hakkında bir şey söylemez."
        )
    capped = [
        f"{d}@dc{cap:.2f}"
        for cap in r.front[m]["spec"].get("caps") or []
        for d in ("D2", "D3", "D4")
    ]
    out += _other_caps(r)
    out += evm_notes(r, [m], capped, bounds=False, scope="ana durum")
    unit = r.gap(m, "D4 - D3 per unit DC power, shaped")
    if unit and s["low"] and s["middle"]:
        resized = r.need(m, "D4 - D3 resized, noise-limited, shaped")

        apart = s["middle"][1] - s["middle"][0] > s["low"][1] - s["low"][0]

        def two(g):
            return f"{t(g['low'], 2, True)} / {t(g['middle'], 2, True)} dB"

        out += [
            f"- Birim DC güç başına aydınlatma, darbe biçimlendirmeden sonra, düşük / orta hız: D4 − D3 = "
            f"{two(unit)}.",
            f"- Yükselteçler yeniden boyutlanırsa, gürültüyle sınırlı bağlantı için kestirim, düşük / orta "
            f"hız: D4 − D3 = {two(resized)}.",
            "- Birinci ölçüt yalnızca aydınlatmayı ölçekler; yeniden boyutlanmış yükselteç karşılaştırması "
            "değildir. İkincisi kullanıcıların SINDR değerini de aynı oranda ölçekler. Buradaki bağlantılar ne "
            "yalnız gürültüyle ne yalnız girişimle sınırlı; gerçek değerin ikisinin arasında olması beklenir. "
            + ("Hız arttıkça ikisi ayrışıyor; y" if apart else "Y")
            + "üksek hız için ne değer ne işaret veriyoruz. Bunun için yeniden boyutlanmış "
            "yükselteçlerle bir tasarım koşusu gerekir.",
        ]
    out.append(
        "- Yorum: B sınıfı yasada DC güç zarfın ortalamasını, yayılan güç karesinin ortalamasını izler; aynı "
        "DC güçte dalgalı zarf daha çok güç yayar."
    )
    if cp._opposite(s):
        out.append(
            "- Sabit donanımda DC sınırı sabit zarfı geri çekiyor; yükselteç yeniden boyutlandırılabiliyorsa "
            "sabit zarf düşük ve orta hızlarda önde."
        )
    return [
        *out,
        "- Hangi tanımın geçerli olduğu bir faydalı yük sorusudur: `QUESTIONS.md`, K3.",
        "",
    ]


def _other_caps(r: cp.Results) -> list[str]:
    """D4 - D3 under a DC cap in the other cases that have one."""
    parts = []
    for c in cp.LIMITED + cp.KU:
        gaps = [
            g
            for cap in (r.front[c]["spec"].get("caps") or [] if c in r.gaps else [])
            if (g := r.gap(c, f"D4 - D3 at DC {cap:g}, shaped"))
        ]
        if c != cp.MAIN and gaps:
            v = [g[k] for g in gaps for k in ("low", "middle")]
            parts.append(f"{tr_case(c)}: {rng((min(v), max(v)), sign=True)} dB")
    if not parts:
        return []
    return [
        "- DC sınırı konan öbür durumlarda D4 − D3, darbe biçimlendirmeden sonra, düşük ve orta hızlarda, "
        f"bütün DC sınırları birlikte: {'; '.join(parts)}."
    ]


def sweep_gains(r: cp.Results, g: float) -> dict[str, list]:
    """D4 - D3 in the limit sweep at one target, per limit (None without one of the two), at symbol
    rate and after pulse shaping (in-band)."""
    symbol, shaped = (r.summary["limits"][f"{n}@{g:g}"] for n in ("D3", "D4")), []
    for a in r.sweep["aclr_db"]:
        designs = r.sweep["points"][rep._sweep_name(a, g)]["designs"]
        v = [
            rep._measured_gain(rec) if (rec := designs.get(n) or {}).get("feasible") else None
            for n in ("D3", "D4")
        ]
        shaped.append(None if None in v else cp.db(v[1] / v[0]))
    pairs = zip(*symbol, strict=True)
    return {
        "simge hızı": [None if None in (a, b) else b - a for a, b in pairs],
        "darbe biçimlendirmeden sonra": shaped,
    }


def grows_from(limits: list, series: list[list]) -> int | None:
    """Index of the limit from which every series grows at every further step (at least two of them);
    None without one."""
    for k in range(len(limits)):
        left = [[x for x in v[k:] if x is not None] for v in series]
        left = [v for v in left if v]
        if not left or min(map(len, left)) < 3:
            return None
        if all(b > a for v in left for a, b in zip(v, v[1:], strict=False)):
            return k
    return None


def _step_notes(r: cp.Results, gains: dict, start: int, worth: float) -> str:
    """The steps from the limit ``start`` on that are too small to be told apart, and the total growth."""
    limits, small_steps, totals = r.sweep["aclr_db"], [], []
    for g, by in gains.items():
        for level, v in by.items():
            found = [
                (a, x) for a, x in zip(limits[start:], v[start:], strict=True) if x is not None
            ]
            if not found:
                continue
            totals.append(found[-1][1] - found[0][1])
            small_steps += [
                f"{t(g, 0)} dB hedefi, {level}, {'sınır yok' if a is None else f'{a:g}'} → {b:g} dB: "
                f"{t(y - x, 2, True)} dB"
                for (a, x), (b, y) in zip(found, found[1:], strict=False)
                if y - x < worth
            ]
    first = "Sınır yokken" if limits[start] is None else f"{limits[start]:g} dB'den"
    text = (
        f"{first} başlayıp D4 ve D3'ün ikisinin de bulunduğu son sınıra kadar toplam artış bunun üstünde (hedef ve "
        f"düzeylerin en küçüğü {t(min(totals))} dB)"
    )
    if small_steps:
        text += f"; şu adımlar tek başına altında: {'; '.join(small_steps)}"
    return text + "."


def _limit_notes(r: cp.Results) -> list[str]:
    s = r.summary
    cells = s.get("limits_cells")
    if not cells:
        return []
    sweep = r.sweep
    labels = ["sınır yokken" if a is None else f"{a:g} dB sınırında" for a in sweep["aclr_db"]]
    targets = sorted(sweep["gamma_db"], reverse=True)
    gains = {g: sweep_gains(r, g) for g in targets}
    start = grows_from(
        sweep["aclr_db"],
        [v for by in gains.values() for v in by.values() if any(x is not None for x in v)],
    )
    worth = cp.calibration_facts(r, [cp.MAIN])["worth"]["sindr"]
    if start is not None and worth is not None:  # the growth must exceed what can be told apart
        total = [
            x[-1] - x[0]
            for by in gains.values()
            for v in by.values()
            if (x := [y for y in v[start:] if y is not None])
        ]
        start = start if min(total) > worth else None
    if start is None:
        title = "Yayın sınırının taranması"
    elif start == 0:
        title = "Sınır sıkılaştıkça sabit zarfın üstünlüğü büyüyor"
    else:
        title = f"Sınır {sweep['aclr_db'][start]:g} dB'nin üstüne sıkılaştıkça sabit zarfın üstünlüğü büyüyor"
    out = [
        f"### B6. {title}",
        "",
        "- Tarama ana durumda ve eşit SINDR hedefinde yapıldı, eşit hızda değil. Hedefi tutturan, darbe "
        "biçimlendirmeden sonra ölçülen SINDR'dır; simge hızındaki SINDR değerleri iki tasarımda ayrıdır."
        + (
            " “Sınır yokken” sütununda hiçbir yayın kuralı yoktur: sızıntı oranı, maske ve EVM kuralı birlikte "
            "kalkar."
            if None in sweep["aclr_db"] and cp.evm_rule(r, cp.SWEEP) is not None
            else ""
        ),
    ]
    for g in targets:
        for level, v in gains[g].items():
            found = [(x, y) for x, y in zip(labels, v, strict=True) if y is not None]
            if found:
                out.append(
                    f"- SINDR hedefi {t(g, 0)} dB, {level}: D4 − D3 "
                    + ", ".join(f"{x} {t(y, 2, True)} dB" for x, y in found)
                    + "."
                )
    if worth is not None:
        out.append(
            f"- Ayarlamanın SINDR penceresi ana durumun cephelerinde en çok {up(worth)} dB aydınlatmaya karşılık "
            "gelir; iki sınır arasında bundan küçük bir değişim ayırt edilemez."
            + (f" {_step_notes(r, gains, start, worth)}" if start is not None else "")
        )
    for d in ("D2", "D3", "D4"):
        for g in targets:
            row, at = cells[f"{d}@{g:g}"], f"{t(g, 0)} dB hedefinde"
            marks = {
                mark: [x for x, c in zip(labels, row, strict=True) if c == mark]
                for mark in ("–", cp.NOT_ALLOWED, cp.NOT_REACHED, cp.NOT_FOUND)
            }
            for a, x, c in zip(sweep["aclr_db"], labels, row, strict=True):
                if c == "–":
                    designs = sweep["points"][rep._sweep_name(a, g)]["designs"]
                    names = " ve ".join(rep._bounds_without_design(designs, d))
                    out.append(
                        f"- {d}: {at}, {x}, üst sınırın{f' ({names})' if names else ''} da tasarımı yok; üst sınır bu "
                        "hedefi dışlıyor, eksik nokta aramanın hatası değil."
                    )
            if stopped := marks[cp.NOT_ALLOWED]:
                out.append(
                    f"- {d}: {at}, {', '.join(stopped)}, EVM kuralını tutan tasarım bulunmadı."
                )
            if short := marks[cp.NOT_REACHED]:
                out.append(
                    f"- {d}: {at}, {', '.join(short)}, yapılan tasarımların hiçbiri darbe biçimlendirmeden sonra "
                    "hedefi tutmadı."
                )
            if lost := marks[cp.NOT_FOUND]:
                out.append(
                    f"- {d}: {at}, {', '.join(lost)}, arama nokta bulamadı, ama üst sınır noktaya izin veriyor. Bu, "
                    f"{d}'nin hedefi tutamadığını göstermez."
                )
    out += evm_notes(r, [cp.SWEEP], scope="taramanın bütün hedefleri ve sınırları")
    out += calibration_notes(r, [cp.SWEEP], fronts=False, scope="tarama")
    for c in r.cases(cp.FREE, "D1g - D2"):
        a, b = r.need(c, "D3 - D2"), r.need(c, "D1g - D2")
        out.append(
            f"- {tr_case(c)}: D3 − D2 {three(a, True)}, ortak aralıkta en çok {up(a['max'])} dB; D1g − D2 orta "
            f"hızda {t(b['middle'])}, en çok {up(b['max'])} dB."
        )
    if r.cases(cp.FREE, "D1g - D2"):
        out.append(
            "- Yayın sınırı yokken D1g ile D2 arasında kalan yerin ne kadarının gerçek olduğu bu deneylerle "
            "ayırt edilemiyor: sınır yükselteç sert sürüldüğünde gevşek olabilir (bozulmayı yok sayar) ya da "
            "D3 zayıf bir durağan noktada kalıyor olabilir."
        )
    return [*out, ""]


def _pair(g: dict | None) -> str:
    """Values at the lowest and the middle rate."""
    if g is None:
        return "yok"
    return " / ".join("–" if g[k] is None else t(g[k], 2, True) for k in ("low", "middle")) + " dB"


def _ku_notes(r: cp.Results) -> list[str]:
    """The Ku-band cases, read from the stored summary; nothing if they are not stored."""
    cases = [c for c in cp.KU if r.gaps.get(c)]
    if not cases:
        return []
    out = [
        "### B7. İkinci durum: Ku bandı",
        "",
        f"- Kurallar: {rules_tr(r, cases[0])}. Bu bandın sayıları S bandı için verilen sayılara girmez.",
    ]
    b = cp.binding_values(r, cases[0])
    if b:
        out.append(
            f"- Sürüşü durduran kural (Rapp s = 2 deneme sinyalleri): Gauss sinyalde {RULE_TR[b['gaussian'][0]]} "
            f"({t(b['gaussian'][1], 2, True)} dB sürüş), sabit zarfta {RULE_TR[b['ce'][0]]} "
            f"({t(b['ce'][1], 2, True)} dB)."
        )
    power = r.summary.get("permitted_power", {}).get(cases[0])
    if power:
        out.append(
            f"- İzinli çıkış güçlerinin oranı: tasarım değeri {t(power['symbol']['ratio_db'])} dB, darbe "
            f"biçimlendirilmiş sinyallerde {rng(power['shaped']['ratio_db'])} dB."
        )
    for c in cases:
        out.append(
            f"- {tr_case(c)}, düşük / orta hız: D3 − D2 {_pair(r.gap(c, 'D3 - D2'))}; darbe biçimlendirmeden "
            f"sonra D4 − D3 {_pair(r.gap(c, 'D4 - D3, shaped'))}, D4 − D2c "
            f"{_pair(r.gap(c, 'D4 - D2c, shaped'))}."
        )
    gain = clipping_gain(r, cases)
    if gain:
        ends = min(g["min"] for g in gain.values()), max(g["max"] for g in gain.values())
        line = (
            f"- D2c − D2, darbe biçimlendirmeden sonra, bu {len(gain)} durumun ortak aralığının tamamında: "
            f"{rng(ends, sign=True)} dB."
        )
        if ends[1] < 0.05:
            line += " Kırpma burada hiçbir hızda bir şey kazandırmıyor."
        out.append(line)
    scope = f"Ku bandı, {len(cases)} durum"
    out += evm_notes(r, cases, scope=scope)
    return [*out, *calibration_notes(r, cases, scope=scope), ""]


def _sensitivity_notes(r: cp.Results) -> list[str]:
    """The main case with other saturation powers, read from the stored summary."""
    s = r.summary.get("sensitivity") or {}
    cases = [c for c in s if r.gaps.get(c)]
    if len(cases) < 2:
        return []
    out = [
        "### B8. Doyma gücüne duyarlılık",
        "",
        "- Doyma gücünün kaynağı yok: 3GPP EIRP değerinin doymanın ne kadar altında yayıldığı varsayımından "
        "gelir. Ana durum başka referans geri çekilmelerle yinelendi; sürüş sınırları değişmez.",
    ]
    for c in cases:
        short = s[c]["reference_point"]["shortfall_db"]
        out.append(
            f"- {tr_case(c)} ({t(s[c]['p_sat_w'])} W), düşük / orta hız: D3 − D2 "
            f"{_pair(r.gap(c, 'D3 - D2'))}; darbe biçimlendirmeden sonra D4 − D3 "
            f"{_pair(r.gap(c, 'D4 - D3, shaped'))}."
            + (
                f" Bu durum kendi varsayımıyla {t(short)} dB çelişiyor: sürüş sınırları Gauss sinyalden "
                "referans geri çekilmeden fazlasını istiyor."
                if short > 0.005
                else ""
            )
        )
    out += evm_notes(r, cases, bounds=False, scope=f"bu {len(cases)} durum, ana durum dahil")
    own = [c for c in cases if c not in cp.LIMITED]
    scope = f"ana durum dışındaki {len(own)} durum"
    return [*out, *calibration_notes(r, own, scope=scope), ""]


def sign_changes(facts: dict) -> tuple[int, list[tuple[str, str, str, float, float]]]:
    """Low, middle and end values of differences between D2, D3 and D4 that exist under both limits
    of the error-vector magnitude: how many there are, and (case, label, place, value under the main
    limit, value under the tighter one) of those that change their sign. As in the report, values
    below 0.005 dB have no sign."""
    n, changed = 0, []
    for case, e in facts.items():
        for label, g in e["gaps"].items():
            if label.split(" ")[0] in rep.BOUNDS or label.split(" ")[2].rstrip(",") in rep.BOUNDS:
                continue
            for where in ("low", "middle", "high"):
                x, y = (g[k][where] for k in rep.EVM16_KEYS)
                if x is None or y is None:
                    continue
                n += 1
                if x * y < 0 and min(abs(x), abs(y)) >= 0.005:
                    changed.append((case, label, where, x, y))
    return n, changed


def _unresolved(facts: dict, changed: list) -> str:
    """Why the changes of sign show no other order of the designs, by the rule of the report: in each
    the smaller value is no larger than the shortfall of the QPSK front of one of its two designs or,
    if D4 is one of them, the spread of D4 over its seeds that counts at this place
    (``c3_report.resolved_by_seeds``). Empty if one change fails it."""
    (lo, hi), (lo_up, hi_up) = rep.D4_SEED_SPREAD_DB, rep.D4_SEED_SPREAD_HIGHER_DB
    short, seed, places = {}, [], set()
    for case, label, where, x, y in changed:
        pair = label.split(" ")[0], label.split(" ")[2].rstrip(",")
        cap = label.partition(" at DC ")[2].split(",")[0]
        tag = f"@dc{float(cap):.2f}" if cap else ""
        size = min(abs(x), abs(y))
        left, name = max(
            (facts[case]["above_main"].get(n + tag, {}).get("db", 0.0), n + tag) for n in pair
        )
        if size <= left:
            entry = f"{tr_design(name)}, {tr_case(case)}: {up(left)} dB"
            found = short.setdefault(" − ".join(pair), [])
            if entry not in found:
                found.append(entry)
        elif "D4" in pair and size <= rep.resolved_by_seeds(where, case):
            seed.append(" − ".join(pair))
            places.add((case, where))
        else:
            return ""
    parts = [
        f"{pair} değişimlerinde küçük değer, QPSK cephesinin 16QAM cephesinin altında kaldığı paydan (arama payı, aşağıda) büyük değil "
        f"({'; '.join(found)})"
        for pair, found in short.items()
    ]
    if seed:
        near = ""
        if (cp.MAIN, "middle") in places:
            near = " S bandında orta hıza en yakın ölçülen hedefte, {} dB'de, {} dB;".format(
                *middle_spread()
            )
        parts.append(
            f"{' ve '.join(dict.fromkeys(seed))} değişimlerinde küçük değer, D4'ün tohum yayılımından büyük değil "
            f"(düşük hedeflerde {t(lo)} ile {t(hi)} dB; iki ana durumun karşılaştırılan ve 0 dB'nin üstündeki "
            f"hedeflerinde, cephenin aldığı tasarımda {t(lo_up)} ile {t(hi_up)} dB;{near} 16QAM sınırıyla ölçülmedi)"
        )
    return f" {'; '.join(parts)}. Bu değişimler tasarımların başka bir sırasını göstermez."


def _evm16_notes(r: cp.Results) -> list[str]:
    """The main cases under the error-vector magnitude limit of 16QAM, from the summary."""
    facts = r.summary.get("evm16qam") or {}
    if not facts:
        return []
    old, new = rep.EVM16_KEYS

    def pct(key):
        values = sorted({e["evm_max"][key] for e in facts.values()})
        return " / ".join(f"%{100 * v:g}".replace(".", ",") for v in values)

    out = [
        "### B9. 16QAM sınırına duyarlılık",
        "",
        f"- {'; '.join(tr_case(c) for c in facts)} cepheleri, QPSK'nın EVM sınırı ({pct(old)}) yerine 16QAM'in "
        f"sınırıyla ({pct(new)}) yeniden hesaplandı"
        + (
            "; durum, tohum, hedefler, sürüş sınırları ve üst sınırlar aynı"
            if all(e["same_but_evm"] for e in facts.values())
            else ""
        )
        + ". 16QAM sinyali benzetilmedi, iki koşu takımında da kullanıcı simgeleri Gauss dağılımlıdır; hız yine log2(1 + SINDR). D2c bu sınırla koşulmadı. Üst sınırlar EVM "
        "kuralını bilmez. Tablolar: `RESULTS.md`, 16QAM bölümü.",
    ]
    for case, e in facts.items():
        parts = []
        for label in ("D3 - D2", "D4 - D3, shaped"):
            if label in e["gaps"]:
                a, b = (e["gaps"][label][k] for k in (old, new))
                parts.append(f"{tr_label(label)} {three(a, True)} yerine {three(b, True)}")
        out.append(f"- {tr_case(case)}, düşük / orta / son: {'; '.join(parts)}.")
        level = e["levels"].get("shaped")
        if level:
            drops = [
                f"{d} {t(level[d][new] - level[d][old], 2, True)} dB"
                for d in ("D2", "D3", "D4")
                if d in level
            ]
            line = (
                f"  - En düşük ortak hızda ({t(level['rate'])} bit/s/Hz) cephelerin aydınlatması, darbe "
                f"biçimlendirmeden sonra, QPSK sınırına göre: {', '.join(drops)}."
            )
            fewer = [
                f"{d} {n[old]['with_design']} yerine {n[new]['with_design']}"
                for d, n in e["targets"].items()
                if "@" not in d and n[old]["with_design"] != n[new]["with_design"]
            ]
            if fewer:
                line += f" Tasarımı bulunan hedef sayısı değişiyor: {', '.join(fewer)}."
            out.append(line)
    out.append(
        "- Ortak aralık iki sınırda ayrı bitebilir; o zaman orta ve son değerler ayrı hızlardadır ve değişimleri "
        "yalnızca sınırın etkisi değildir."
    )
    n, changed = sign_changes(facts)
    if n:
        line = f"- D2, D3 ve D4 arasındaki farkların iki sınırda da bulunan {n} düşük, orta ve son değerinden "
        if not changed:
            line += "hiçbiri işaret değiştirmiyor."
        else:
            names = {"low": "düşük hız", "middle": "orta hız", "high": "son"}
            line += (
                f"{len(changed)} tanesi işaret değiştiriyor: "
                + "; ".join(
                    f"{tr_gap(label)}, {tr_case(case)}, {names[where]} ({t(x, 2, True)} yerine {t(y, 2, True)} dB)"
                    for case, label, where, x, y in changed
                )
                + "."
            )
            if all(" at DC " in x[1] or "per unit DC" in x[1] for x in changed):
                line += (
                    " Hepsi eşit DC güç karşılaştırmasıdır; DC sınırı olmadan, sabit donanımda, eşit hızdaki "
                    "farkların hepsi işaretini koruyor."
                )
            line += _unresolved(facts, changed)
        out.append(line)
    above, chord = [], False
    for case, e in facts.items():
        for d, v in e["above_main"].items():
            if v["db"] < 0.005:
                continue
            text, same = f"{tr_design(d)}, {tr_case(case)}: {up(v['db'])} dB", v["at_target_db"]
            if same is not None and same < 0.005:
                text, chord = text + " (yalnızca hedefler arasında)", True
            elif same is not None and same - v["db"] >= 0.005:
                text += f" (aynı hedefte {up(same)} dB)"
            above.append((v["db"], text))
    above.sort(reverse=True)
    if above:
        out.append(
            "- Aramanın payı: 16QAM sınırını tutan tasarım QPSK sınırını da tutar, bu yüzden aramalar en iyiyi bulsa, "
            "değerlerde saçılma olmasa ve cepheler noktaların arasında da bilinse QPSK cephesi hiçbir yerde altta "
            "kalmazdı. Darbe biçimlendirmeden sonra, eşit hızda, en çok şu kadar altta kalıyor: "
            + "; ".join(x for _, x in above)
            + "."
            + (
                " “Yalnızca hedefler arasında”: ortak hedeflerin hiçbirinde QPSK cephesi altta değil; neden arama "
                "değil, cephenin iki noktası arasındaki doğru parçasıdır."
                if chord
                else ""
            )
            + " İki sınır arasında bu büyüklükteki değişimler ayırt edilemez."
        )
    return [*out, ""]


def tr_gap(label: str) -> str:
    """Turkish name of a difference at equal DC power (or of any other one)."""
    text = tr_label(label).replace(" per unit DC power", ", birim DC güç başına")
    text = text.replace(
        " resized, noise-limited", ", yeniden boyutlanmış yükselteçlerle (kestirim)"
    )
    return re.sub(r" at DC (\d)\.(\d+)", r", DC yükü ≤ \1,\2", text)


def _answers(r: cp.Results, cases: list, lowmid: float) -> list[str]:
    m = cp.MAIN
    bounds = r.cases(cp.LIMITED, "D1g - D2")
    mid, most = (r.span(bounds, "D1g - D2", k)[1] for k in ("middle", "max"))
    free = [r.need(c, "D3 - D2")["max"] for c in r.cases(cp.FREE, "D3 - D2")]
    one = (
        f"yayın sınırı altında ({s_band(len(cases))}), simge hızı modelinde, düşük ve orta hızlarda D2'ye göre en "
        f"çok {up(lowmid)} dB; sertifikalı sınıra göre orta hızda en çok {up(mid)} dB kazanılabilir"
        f"{bound_note(r, bounds)}. Ortak hız aralığının tamamında bu pay en çok {up(most)} dB; hız aralığının "
        "uzaması dışlanmıyor."
    )
    if free:
        one += f" Yayın sınırı yokken (S bandında {len(free)} durum) D3 en çok {up(max(free))} dB kazandırıyor."
    one += linear_gain_notes(r)
    ahead = _ahead(r, cases)
    two = (
        f"aynı donanımda ve aynı yayın sınırında, {s_band(len(cases))} içinde "
        + ("evet, ortak aralıkların tamamında" if ahead else "her hızda değil")
        + f"; darbe biçimlendirmeden sonra ana durumda orta hızda "
        f"{t(r.need(m, 'D4 - D3, shaped')['middle'], 2, True)} dB."
    )
    if close := seed_close(r, cases, m):
        two += f" {close}"
    d4c = r.gap(m, "D4 - D2c, shaped")
    if d4c is not None:
        two += (
            f" Kırpma ve süzme eklenmiş doğrusal tasarım ana durumda D4'e {up(cp.within(d4c))} dB içinde "
            "kalıyor; öbür durumlarda fark hıza ve duruma bağlı (B4)."
        )
    ku = r.cases(cp.KU, "D4 - D3, shaped")
    if ku:
        v = r.span(ku, "D4 - D3, shaped", "middle")
        two += (
            f" Ku bandındaki {len(ku)} durumda darbe biçimlendirmeden sonra orta hızda D4 − D3 "
            f"{rng(v, sign=True)} dB."
        )
        if close := seed_close(r, ku, cp.KU[0]):
            two += f" {close}"
    if cp._opposite(cp.dc_signs(r, m)):
        two += " Eşit DC güçte düşük ve orta hızlarda işaret tanıma bağlı; yüksek hızda işaret bilinmiyor (B5)."
    elif behind := dc_behind(r):
        two += f" {behind} (B5)."
    return [
        "## 3. İki sorunun yanıtı",
        "",
        f"- **Soru 1** (yükselteç-farkında tasarım ne kazandırır?): {one}",
        f"- **Soru 2** (sabit zarf doğrusal tasarımdan iyi mi?): {two}",
        "",
    ]


RULE_READ = {"aclr": "sızıntı oranı", "mask": "yayın maskesi"}


def small(x: float) -> str:
    """A positive number of dB; "0,01'den az" where two decimals would print zero."""
    return t(x) if x >= 0.005 else "0,01'den az"


def emission_notes(r: cp.Results) -> list[str]:
    """How far the stored designs read short of leakage ratio and mask, and what that is worth."""
    read = cp.readings(r)
    if not read:
        return []
    points, short, unread, unranked = (
        sum(e[k] for e in read.values()) for k in ("points", "short", "not_measured", "not_ranked")
    )
    tie, cost = max(e["tie_db"] for e in read.values()), cp.largest_cost(read.values())
    text = (
        "- Yayın kurallarına göre okumalar: sürüş sınırları uzun deneme sinyallerinin sızıntı oranını ve maskeyi "
        "tutmasını sağlar; saklanan tasarımlar ise kısa olan raporlama bloğunda okunur ve okuma düzeltilmez. "
        f"Yayın sınırı olan {len(read)} durumda, DC sınırı olmayan {points} tasarımın {short} tanesi bu iki kuraldan birinin altında okunuyor."
    )
    if short:
        text += (
            " Bedel, aynı ailenin deneme sinyalinde, eksiği kazanana kadar sürüşü düşürmenin yaklaşık çıkış gücü "
            "kaybıdır. "
        )
        if cost is not None and cost < tie:
            text += (
                f"Bedellerin hepsi {t(tie, 1)} dB'nin altında; tespit raporunun iki tasarımı sıralamak için "
                "aradığı en küçük fark budur."
            )
        else:
            n = sum(
                e["largest_cost_db"] is None or e["largest_cost_db"] >= tie for e in read.values()
            )
            text += (
                f"{len(read)} durumun {n} tanesinde bir bedel, tespit raporunun iki tasarımı sıralamak için aradığı "
                f"en küçük fark olan {t(tie, 1)} dB'ye ulaşıyor ya da kestirimin dışında kalıyor."
            )
    if unread:
        text += f" {unread} tasarımda bir kural için ölçülmüş değer yok."
    if unranked:
        text += (
            f" Tespit raporu {unranked} tasarımı böyle bir bedel, eksik değer ya da kuralın üstündeki EVM yüzünden "
            "sıralamaya almıyor."
        )
    out = [text]
    for case, e in read.items():
        line = f"  - {tr_case(case)}: {e['points']} tasarımın {e['short']} tanesi"
        if e["short"]:
            design, rule, target = e["largest_shortfall_at"]
            cost = e["largest_cost_db"]
            line += (
                f"; en büyük eksik {small(e['largest_shortfall_db'])} dB ({design}, {RULE_READ[rule]}, hedef "
                f"{t(target)} dB), en büyük bedel "
                + ("kestirimin dışında" if cost is None else f"{small(cost)} dB çıkış gücü")
            )
        out.append(line + ".")
    return out + _one_sided_notes(r, read)


def _one_sided_notes(r: cp.Results, read: dict) -> list[str]:
    """Why the readings of D3 and D4 fall to one side, from the texts of the report (DEC-45). Each is
    written only if the case it speaks about is among the readings."""
    out = []
    if any(d in e["designs"] for e in read.values() for d in ("D3", "D4")):
        out.append(
            "- Okumalar neden tek yana düşüyor: deneme sinyalinde her eleman kendi simgelerini taşır, D3 ve D4 "
            "tasarımlarında elemanların sinyalleri birbiriyle ilişkilidir; tayflarının toplamı bu yüzden daha az "
            "ortalanır (D2 ve D2c için bu incelenmedi). Bir durumun bütün hedefleri aynı simge çekilişiyle okunur, yani bir cephe boyunca okumalar "
            "bağımsız gözlemler değildir. Listedeki eksik, saklanan çekilişin eksiğidir, olabilecek en büyük eksik "
            "değildir."
        )
    if "D4" in read.get(cp.KU[0], {}).get("designs", {}):
        x = said(
            rep.ONE_SIDED_KU,
            r"smallest of # window margins.*?read # dB on average.*?scatters by # to # dB instead of # dB.*?Over @ "
            r"symbol draws at one target \(# dB\).*?mean # dB, 95 % interval # to # dB\)\. Single blocks of # other "
            r"draws.*?from # to # dB against the mask \(# short, median # dB\), at a cost of up to # dB",
        )
        out.append(
            f"  - Ana Ku durumunda D4 (ayrı koşular): maske payı {x[0]} pencere payının en küçüğüdür ve bu yüzden düşük "
            f"okunur; sürüş sınırındaki sıradan sabit zarflı bloklar ortalama {x[1]} dB okunuyor. D4 bloklarında tek "
            f"pencerenin saçılması {x[4]} dB yerine {x[2]} ile {x[3]} dB. Tek bir hedefte ({x[6]} dB) {x[5]} simge "
            f"çekilişinin ortalamasında tasarım, deneme sinyalinin beklenen tayfının üstünde değil (ortalama {x[7]} "
            f"dB, %95 aralığı {x[8]} ile {x[9]} dB). Aynı hedefte başka {x[10]} çekilişin tek blokları maskeye göre "
            f"{x[11]} ile {x[12]} dB arasında okunuyor ({x[13]} tanesi kısa, ortanca {x[14]} dB); bedeli en çok "
            f"{x[15]} dB çıkış gücü."
        )
    if "D3" in read.get(cp.MAIN, {}).get("designs", {}):
        x = said(
            rep.ONE_SIDED_S,
            r"target # dB\), read on # other draws.*?leakage ratio of # dB and is short of it in # %",
        )
        out.append(
            f"  - Ana S bandı durumunda D3 (ayrı koşu, tek tasarım, hedef {x[0]} dB): başka {x[1]} simge çekilişinde "
            f"sızıntı oranına göre ortalama pay {x[2]} dB, çekilişlerin %{x[3]} kadarında kısa. S bandında D4 için "
            "böyle bir ortalama yok."
        )
    return out


def seed_notes(r: cp.Results) -> list[str]:
    """The spread of D4 over the seeds of its design (``SEED_SPREAD`` of the report)."""
    if not set(rep.SEED_CASES) <= set(r.gaps) or not cp.calibration_facts(r, [cp.MAIN])["n"]:
        return []
    a = said(
        rep.SEED_SPREAD,
        r"ranges over # dB at the designs.*?made for # dB in the S band and # dB in the Ku band; @ seeds\) and "
        r"over # dB \(S band\) and # dB \(Ku band\) at the lowest targets themselves \(@ seeds\)",
    )
    b = said(
        rep.SEED_SPREAD,
        r"hardly moves with the seed \(# dB at symbol rate\).*?standard deviation # to # dB over # blocks",
    )
    c = said(
        rep.SEED_SPREAD,
        r"at least # / # / # dB in the S band and # / # / # dB in the Ku band for @ seeds",
    )
    d = said(
        rep.SEED_SPREAD,
        r"At every target .*? @ seeds were run.*?ranges over # to # dB in the S band \(# to # dB\) and # to # dB in "
        r"the Ku band \(# to # dB\)\. At # dB in the Ku band the designs made for the target itself range over # dB",
    )
    e = said(
        rep.SEED_SPREAD, r"Just below 0 dB in the S band, at # and # dB, the spread is # and # dB"
    )
    (exception,) = said(rep.SEED_SPREAD, r"at # dB the stored seed is not the lowest")
    return [
        f"- D4'ün tohuma bağlı yayılımı (iki ana durum, düşük hedefler, az sayıda tohumla ayrı koşular): kanal içi "
        f"aydınlatma, darbe biçimlendirmeden sonra, cephelerin alt uçta aldığı tasarımlarda (S bandında {a[1]} dB, Ku "
        f"bandında {a[2]} dB hedefi için yapılanlar; {a[3]} tohum) {a[0]} dB, en düşük hedeflerin kendisinde "
        f"({a[6]} tohum) S bandında {a[4]} dB, Ku bandında {a[5]} dB genişliğinde bir aralığa yayılıyor. Bu "
        "düşük hedeflerde tohumların sırası hedeften hedefe korunuyor ve saklanan tohum, denenenlerin en düşük "
        "değerlerini verdi. D3'ün tasarımı "
        f"tohumla neredeyse değişmiyor (simge hızında {b[0]} dB); darbe biçimlendirilmiş değeri raporlanan blokla "
        f"değişiyor ({b[3]} blokta standart sapma {b[1]} ile {b[2]} dB).",
        f"- D3 ve D4 birlikte yeniden tasarlandığında, en düşük ortak hızda darbe biçimlendirmeden sonraki D4 − D3, "
        f"{c[6]} tohumda S bandında en az {c[0]} / {c[1]} / {c[2]} dB, Ku bandında en az {c[3]} / {c[4]} / {c[5]} dB: "
        "işaret ve kabaca büyüklük korunuyor, ikinci ondalık basamak korunmuyor. Saklanan değerler "
        "değiştirilmedi, çünkü tohumu sonradan değiştirmek bir seçme olurdu.",
        f"- İki ana durumda D3 ile D4'ün karşılaştırıldığı her hedefte {d[0]} tohum koşuldu (`alphabet/ALPHABET.md`). "
        f"Bunlardan 0 dB'nin üstündekilerde, bir cephenin aldığı D4 tasarımının aydınlatması S bandında {d[1]} ile "
        f"{d[2]} dB, Ku bandında {d[5]} ile {d[6]} dB genişliğinde bir aralığa yayılıyor. Ku bandında {d[9]} dB "
        f"hedefinin kendisi için yapılan tasarımlarda aralık {d[10]} dB. 0 dB'nin hemen altında, S bandında {e[0]} ve "
        f"{e[1]} dB hedeflerinde, aralık {e[2]} ve {e[3]} dB. {exception} dB'de en düşük değeri saklanan "
        "tohum vermiyor. Öbür durumlar için D4'ün tohum yayılımı bilinmiyor; D2 ile D2c için hiçbir hedefte "
        "ölçülmedi.",
    ]


def _count(by_group: dict, kind: str) -> str:
    """Entries of one kind of the search list per group of cases, in words."""
    return ", ".join(f"{group_name(g)} {n[kind]}" for g, n in by_group.items() if n[kind])


KIND_TR = {  # kinds of the search list that come from the search or the calibration
    "max-min": "kendi en büyük ortak SINDR değerinin altındaki bir hedefte eksik nokta",
    "d3-d2": "D2 noktası bulunan hedefte eksik D3 noktası",
    "d2c-plain": "kırpılmamış D2 sinyalinin koşulları tuttuğu hedefte eksik D2c noktası",
    "d2c-miss": "raporlama bloğunda hedefi ya da bir yayın kuralını kaçıran D2c noktası",
    "edge": "arama aralığının ucunda biten D2c noktası",
    "bound": "çözücünün sertifikasız olarak çözümsüz dediği üst sınır",
}


def search_notes(r: cp.Results) -> list[str]:
    """The search list of the report, by what its entries can mean."""
    health = r.summary["search_health"]
    counts, by_group, entries = health["counts"], health["counts_by_group"], health["list"]
    out = [
        f"- Arama sağlığı (`RESULTS.md`): bütün durumlarda ve sınır taramasında {health['entries']} kayıt."
    ]
    if n := counts["d4-missing"]:
        capped = sum(e["kind"] == "d4-missing" and "@dc" in e["design"] for e in entries)
        out.append(
            f"  - Eksik D4 noktası: {n} kayıtta (durum, DC sınırı ve hedef ayrı sayılır; {_count(by_group, 'd4-missing')}) aynı DC koşulunda D2 ya da D3 "
            f"noktası var, D4 noktası yok; bunların {capped} tanesi DC sınırlı. DC sınırı D4'ün genliğini doğrudan "
            "sınırlar; bu noktalar D4'ün gerçek bir sınırı olabilir. Saklanan veriler aramanın eksiği mi, tasarımın "
            "sınırı mı olduğunu ayırt etmiyor."
        )
    if n := counts["d2-d3"]:
        out.append(
            f"  - {n} kayıtta (durum, DC sınırı ve hedef ayrı sayılır; {_count(by_group, 'd2-d3')}) D3 noktası var, D2 noktası yok. Bu bir arama hatası "
            "olabilir, D2'nin gerçek sınırı da olabilir; saklanan veriler ayırt etmiyor."
        )
    rest = [
        f"{text}: {counts[k]} ({_count(by_group, k)})" for k, text in KIND_TR.items() if counts[k]
    ]
    if rest:
        n = sum(counts[k] for k in KIND_TR)
        out.append(
            f"  - Öbür {n} kayıt: {'; '.join(rest)}. Bunlar aramadan ya da ayarlamadan gelir, tasarımın özelliği "
            "sayılmaz."
        )
    text = (
        f"  - Bulunan D2c noktası: {health['d2c_points']}; raporlama bloğunda hedefi ya da bir yayın kuralını kaçıran: "
        f"{counts['d2c-miss']}."
    )
    if cap := health.get("d2c_at_overdrive_cap"):
        text += (
            f" {cap} D2c noktasının ortalama sürüşü, bütün tasarımların ortak aşırı sürüş sınırındadır; bu, arama "
            "aralığının ucu sayılmaz."
        )
    return [*out, text]


def _trust(r: cp.Results) -> list[str]:
    s, chk = r.summary, r.summary["checks"]
    out = ["## 4. Ne kadar güvenilir", ""]
    out.append(
        f"- Saklanan çalışma noktası (bütün durumlar): {chk['points']}. Tutarsızlık sayısı: {chk['failures']}. DC sınırı olmayan "
        f"{chk['bound_checked']} D2, D3 ve D4 noktası D1c ile, {chk['gauss_bound_checked']} D2 ve D3 noktası "
        f"D1g ile karşılaştırıldı; sınırın üstünde kalan {chk['bound_violations'] + chk['gauss_bound_violations']}. "
        f"DC sınırlı {chk['bound_loose_checked']} nokta ayrı sayıldı; orada sınır gevşektir, çünkü DC sınırını "
        "bilmez."
    )
    if "d3_starts_solved" in chk:
        out.append(
            f"- D3 araması: {chk['d3_records']} D3 kaydının (bütün durumlar, DC sınırlılar ve sınır taraması dahil) "
            f"{chk['d3_without_design']} tanesinde tasarım yok. {chk['d3_short_as_measured']} kayıtta tasarım yapıldı, "
            "ama hiçbiri darbe biçimlendirmeden sonra hedefi tutmadı; "
            f"{chk['d3_none_made']} kayıtta hiç tasarım yapılamadı. Çözücünün çözüldü dediği {chk['d3_starts_solved']} "
            f"başlangıçtan ortak değerlendiricinin reddettiği: {chk['d3_starts_rejected']}. Yalnızca her kaydın son "
            "ayarlama denemesinin başlangıçları saklanır; önceki denemelerinkiler bu sayıda yoktur."
        )
    out += search_notes(r)
    judged = [
        g
        for case, e in s.get("time_sharing", {}).items()
        if case in cp.LIMITED + cp.FREE + cp.SENSITIVITY
        for g in e.values()
        if g is not None and g.get("gain_db") is not None
    ]
    if judged:
        out.append(
            f"- DC sınırı olmayan ve yeterince noktası bulunan {len(judged)} S bandı cephesinde (referans geri çekilmesi değiştirilen durumlar "
            f"dahil), saklanan noktalarda, aynı "
            f"tasarımın iki çalışma noktası arasında zaman paylaşımı en çok "
            f"{up(max(g['gain_db'] for g in judged))} dB kazandırıyor."
        )
    out += emission_notes(r)
    out += seed_notes(r)
    td = [v["model_vs_time_domain_sindr_db"] for v in s.get("robustness", {}).values()]
    if td:
        out.append(
            "- Doğrusal tasarımların analitik SINDR değeri, Gauss dağılımlı simgelerle, zaman bölgesi benzetimiyle "
            f"{up(max(td))} dB içinde örtüşüyor (ana durumda {len(td)} çalışma noktası). Sonlu alfabelerle (QPSK gibi) "
            "bulunan değerler: `RESULTS.md`, “Checks of the modelling assumptions”."
        )
    return [
        *out,
        "- Testler, kasıtlı hata denemesi ve D2 aramasının yoğun ızgarayla karşılaştırması: "
        "`docs/c3/VALIDATION.md`.",
        "- D3 ve D4 birkaç başlangıçtan bulunan durağan noktalardır; küresel en iyi oldukları "
        "gösterilmedi. D3 için D1g, D4 için D1c, aynı hızda daha iyi bir eniyileyicinin kazanabileceğini "
        "sınırlar.",
        "",
    ]


def _map_notes(m: dict) -> str:
    """Order with a perfect reference and shares of one map of the detection report."""
    first = m["first_with_perfect_reference"]
    shares = [
        f"{name} %{100 * x:.0f}"
        for name, x in m["shares"].items()
        if name in ("D3", "D4") or (name in rep.READ_FROM_ABOVE and x >= 0.005)
    ]
    text = f"{first[0]} önde" if len(first) == 1 else f"{' ve '.join(first)} ayırt edilemiyor"
    text += f"; haritada {', '.join(shares)}, ayırt edilemeyen %{100 * m['shares']['not told apart']:.0f}"
    if left := [n for n in rep.READ_FROM_ABOVE if n not in m["shares"]]:
        text += f" (haritada olmayan: {', '.join(left)}, nedeni raporda)"
    return text


def _front_takes(entry: dict, maps: dict) -> list[str]:
    """Where the front takes another design than the one a map of the detection report compares, if
    that one illuminates at least ``c3_paper.READING_SMALL_DB`` more."""
    out = []
    for g in sorted(maps, key=float):
        level = min(entry["levels"], key=lambda x: abs(x["target_db"] - float(g)))
        for name, e in level["designs"].items():
            if name in maps[g]["data"]["shares"] and e["front_gain_db"] >= cp.READING_SMALL_DB:
                out.append(
                    f"{t(float(g))} dB hedefinde {name} için {t(e['front_made_for_db'])} dB hedefinin "
                    f"{tr_design(e['front_design'])} tasarımı ({t(e['front_gain_db'], 2, True)} dB)"
                )
    return out


def detection_notes(r: cp.Results) -> list[str]:
    """What these notes leave out about detection, and the result of the detection report at the
    three targets of the maps of the two main cases, from its stored values."""
    out = "- Algılama başarımı: bu notlardaki sayılar yalnızca bir yöne gönderilen güçtür."
    folder = r.root / "detection"
    if not (folder / "detection.json").exists() or not (folder / "DETECTION.md").exists():
        return [out + " Alıcı, parazit yankı, tespit ve kestirim burada yok."]
    d, report = json.loads((folder / "detection.json").read_text()), folder / "DETECTION.md"
    lines = [
        out + " Yerdeki, işbirliği yapan bir alıcıyla tespit ayrı bir modelle hesaplandı: "
        "`results/c3/detection/DETECTION.md` (model: `docs/c3/DETECTION_MODEL.md`). O rapor tasarımları eşit hızda "
        "değil, eşit kullanıcı SINDR hedefinde, saklanan noktalarda karşılaştırır (DEC-43); iki tasarımı en az "
        f"{t(d['tie_db'], 1)} dB fark olmadan ayırmaz. Benzetilmiş parazit yankı ile menzil ve hız kestirimi "
        "çalışılmadı."
    ]
    found = []
    for case in (cp.MAIN, cp.KU[0]):
        entry = d["cases"].get(case, {})
        maps = entry.get("maps") or {}
        if len(maps) != 3:
            continue
        targets = sorted(maps, key=float)
        parts = [
            f"{name} hedef ({t(float(g))} dB): {_map_notes(maps[g]['data'])}"
            for g, name in zip(targets, ("en düşük", "orta", "en yüksek"), strict=True)
        ]
        line = f"  - {tr_case(case)}, {'; '.join(parts)}."
        if taken := _front_takes(entry, maps):
            line += (
                " Rapor o hedef için yapılmış tasarımı karşılaştırır; buradaki cepheler şu hedeflerde daha çok "
                f"aydınlatan başka bir tasarımı alır: {'; '.join(taken)}."
            )
        found.append(line)
    if found:
        lines.append(
            "  - Aşağıda, raporun üç hedefinde, önce kusursuz referansla sıra, sonra kullanıcı verisini bilen "
            "alıcının haritasında önde olan tasarımın alan payı var. Haritanın eksenleri alıcının uyduya doğru "
            "kazancı ile referans antenin kazancıdır; pay çizilen haritanın alanıdır, olasılık değildir. Değerler "
            "Gauss dağılımlı kullanıcı simgeleri içindir; bu koşul ve QPSK ile kontrol aşağıda."
        )
    lines += found
    said_there = " ".join(report.read_text().split())
    if "holds for the stored seed only" in said_there:
        v = said(
            said_there,
            r"At the target # dB the lead of D3 over D4 with a perfect reference, and on the whole map, holds for "
            r"the stored seed only.*?D4 illuminates # and # dB less than D3 after pulse shaping, instead of # dB\. "
            r"The two are then not told apart with a perfect reference.*?and on # and # % for one that knows the "
            r"user data\. D4 is ahead nowhere on the map",
            "results/c3/detection/DETECTION.md",
        )
        where = [
            tr_case(c)
            for c, e in d["cases"].items()
            if v[0] in {t(float(g)) for g in e.get("maps") or {}}
        ]
        lines.append(
            f"  - {', '.join(where)}, {v[0]} dB hedefi: D3'ün D4'e bu üstünlüğü yalnızca saklanan tohum için "
            f"geçerli. İki başka tohumla D4, D3'ten {v[3]} dB yerine {v[1]} ve {v[2]} dB az aydınlatıyor; iki tasarım "
            "o zaman kusursuz referansla ayırt edilemiyor. Kullanıcı verisini bilen alıcıda D3 haritanın "
            f"%{v[4]} ve %{v[5]} kadarında önde, D4 hiçbir yerinde önde değil. Bu koşular da Gauss dağılımlı "
            "simgelerledir."
        )
    return [*lines, *_symbol_notes(r)] if found else lines


def notes(r: cp.Results, lim: dict) -> str:
    m = cp.MAIN
    cases = r.cases(cp.LIMITED, "D3 - D2")
    lowmid = max(abs(r.need(c, "D3 - D2")[k]) for c in cases for k in ("low", "middle"))
    s = cp.dc_signs(r, m)
    relation = ""
    if s["capped"] and s["low"] and s["middle"]:
        a = s["capped"]
        relation = (
            f"Buradaki karşılaştırmalar düşük / orta hızda sabit donanım ve DC sınırıyla "
            f"{t(a['low'], 2, True)} / {t(a['middle'], 2, True)} dB, birim DC güç başına "
            f"{low_middle(r.need(m, 'D4 - D3 per unit DC power, shaped'))}, yeniden boyutlanmış yükselteçler için "
            f"kestirimde {low_middle(r.need(m, 'D4 - D3 resized, noise-limited, shaped'))} veriyor (D4 − D3). "
        )
    out = [
        "# C3 — Sonuçların yorumu",
        "",
        "> **Bu dosya nasıl üretildi.** Sonuç sayıları `scripts/c3_notes.py` tarafından "
        "`results/c3/summary.json` ve yanındaki sonuç dosyalarından alınır. Senaryo değerleri (dizi, "
        "kullanıcı sayısı, 24 dB) ve kaynaklardan alınan değer (−45 dB) elle "
        "yazılmıştır. Sonuç dosyalarında saklanmayan ayrı koşuların sayıları (DEC-45) "
        "`scripts/c3_report.py` içindeki metinlerden alınır ve “ayrı koşu” diye anılır. Çevresindeki cümleler yorumdur; doğruluğu sayılara bağlı olanlar sayılara "
        "göre seçilir. Aday ve danışman bu yorumu henüz kontrol etmedi. İncelemelerin durumu: "
        "`docs/c3/VALIDATION.md`, Bölüm 4.",
        "",
        "Tablolar ve şekiller: `RESULTS.md`. Tanımlar: `docs/c3/FORMULATION.md`. Sorular ve kontrol "
        "listesi: `docs/c3/QUESTIONS.md`.",
        "",
        "Aksi yazılmadıkça farklar desibel cinsindendir ve **eşit en düşük kullanıcı hızında** algılama yönündeki "
        "aydınlatma farkıdır (B6'daki tarama eşit SINDR hedefinde karşılaştırır). Üçlü değerler sırasıyla ortak hız "
        "aralığının başı, ortası ve sonu içindir. “En çok” ve “içinde” "
        "diyen değerler yukarı yuvarlanır. “Ana durum”: 8 × 8 dizi, dört elde taşınır kullanıcı, nadir "
        f"hücre, Rapp yükselteç (s = 2); yayın kuralları: {rules_tr(r)}.",
        "",
        " ".join(_range_notes(r)),
        "",
        "\n\n".join(_reading_notes(r)),
        "",
        "## 1. Tek paragrafta",
        "",
        _summary_text(r, lowmid, len(cases)),
        "",
        "## 2. Bulgular",
        "",
        *_power_notes(r, lim),
        *_linear_notes(r, lim, cases, lowmid),
        *_envelope_notes(r, lim, r.cases(cp.LIMITED, "D4 - D3, shaped")),
        *_clipping_notes(r),
        *_dc_notes(r),
        *_limit_notes(r),
        *_ku_notes(r),
        *_sensitivity_notes(r),
        *_evm16_notes(r),
        *_answers(r, r.cases(cp.LIMITED, "D4 - D3"), lowmid),
        *_trust(r),
        "## 5. Gösterilmeyenler",
        "",
        *detection_notes(r),
        "- Bellekli ya da faz bozulmalı yükselteç; ön bozma; elemanlar arası farklar ve arızalı "
        "eleman.",
        "- CP-OFDM; sabit zarflı sinyalin dalga biçimi düzeyinde tasarımı.",
        "- Yeniden boyutlanmış yükselteçlerle tasarım: eşit DC güçteki o karşılaştırma bir kestirimdir.",
        *([] if cp.has_mask(r) else ["- 3GPP bant dışı yayın maskesi."]),
        "- Donanım ölçümü.",
        "- Literatürde aynı sorunun çalışılmadığı: tarama ön düzeydedir, özgünlük iddiası yoktur.",
        "",
        "## 6. Önceki çalışmayla ilişki",
        "",
        "Mollén, Larsson ve Eriksson (2016), karasal büyük ölçekli MIMO'da, Rapp yükselteç, B sınıfı "
        "tüketim yasası ve çok daha sıkı bir yayın sınırıyla (−45 dB) sabit zarflı ve doğrusal ön "
        "kodlamanın tükettiği gücü yaklaşık eşit bulur. "
        + relation
        + "Onların düzeni burada yeniden üretilmedi: kanal, anten ve kullanıcı sayısı, hız ölçütü ve yayın sınırı "
        "farklı, yükselteç boyutu her sinyale göre ölçekleniyor. Bu yüzden "
        "buradaki sonuç onların bulgusunu ne doğrular ne çürütür. Makalenin ön baskısı (arXiv v1) tam metin okundu "
        "(`docs/c3/literature/records/mollen2016.md`); dergi sürümü görülmedi ve aday makaleyi henüz okumadı. Atıf "
        "yapmadan önce sayfa ve denklem numaraları dergi sürümüyle karşılaştırılmalı.",
        "",
        "## 7. Beklenenle fark",
        "",
        "Çalışmaya, yükselteç modelini eniyilemeye katmanın belirgin bir kazanç vereceği beklentisiyle "
        "başladık. Karşılaştırma adil kurulunca (temel çizgi geri çekilmesini ve payını seçebiliyor, "
        "sürüş yayın sınırıyla sınırlı, üst sınır aynı çıkış gücünde) kazanç, simge hızı modelinde, düşük ve orta "
        f"hızlarda en çok {up(lowmid)} dB oldu ({s_band(len(cases))})"
        + (f"; {ku}" if (ku := ku_linear(r)) else "")
        + ". Elde kalan: ortak bir model, sertifikalı bir üst sınır ve hangi inceliğin ne "
        "kadar kazandırdığının sayısal yanıtı. Tezin biçimi DEC-32 ile kararlaştırıldı (`QUESTIONS.md`, K1); yeni "
        "sayıların bu kararı değiştirip değiştirmediği aynı dosyadaki A2 sorusudur.",
        "",
    ]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", type=Path, default=ROOT / "results" / "c3")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)
    try:
        r = cp.Results(args.results)
        text = notes(r, cp.drive_limit_values(r))
    except cp.MissingResult as e:
        print(f"c3_notes: {e}", file=sys.stderr)
        return 1
    path = args.out or (args.results / "RESULTS_NOTES.md")
    path.write_text(text)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
