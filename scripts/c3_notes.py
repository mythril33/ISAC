"""Write results/c3/RESULTS_NOTES.md: the Turkish interpretation of the C3 results.

The results are read from ``results/c3/summary.json`` and the result files next to it, through the
same reader as the paper (``c3_paper.Results``). Sentences whose truth depends on the numbers are
chosen from them; scenario values and values from the literature are typed by hand.
Run after ``c3_report.py``.

    uv run python scripts/c3_notes.py [--results results/c3]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import c3_paper as cp

from satisac import study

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
        ("45° cell", "45° hücre"),
        ("soft limiter", "yumuşak sınırlayıcı"),
        ("Ku band", "Ku bandı"),
        ("main case", "ana durum"),
    ):
        text = text.replace(a, b)
    return re.sub(r"reference back-off (\S+) dB", r"referans geri çekilme \1 dB", text)


RULE_TR = {
    "aclr": "sızıntı oranı",
    "mask": "yayın maskesi",
    "evm": "hata vektörü büyüklüğü",
    "drive cap": "aşırı sürüş sınırı",
    "none": "hiçbir kural",
}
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


def evm_notes(r: cp.Results, cases, designs=("D2", "D3", "D4"), bounds: bool = True) -> list[str]:
    """Where the error-vector magnitude rule binds, and what that means for the bounds.

    ``bounds``: whether the section quotes distances to D1c or D1g.
    """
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
        out.append(f"- EVM kuralının bağladığı noktalar. {'; '.join(parts)}.")
    stopped = [f"{tr_design(d)}: {c['stopped']}" for d, c in counts.items() if c["stopped"]]
    if stopped:
        out.append(
            f"- EVM kuralını tutan tasarımı bütçe içinde bulunmayan hedef sayısı. {'; '.join(stopped)}. Buralarda "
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
            f"Düşük ve orta hızlarda fark bu orana {up(a['off'])} dB içinde eşit. Öte yandan {_cause(a, rest)}; "
            "bu hızlarda farkın üzerinde net bir etkisi görünmüyor"
        )
    sides = [
        f"en çok {up(a[side])} dB {name}"
        for side, name in (("above", "üstünde"), ("below", "altında"))
        if a[side] > cp.POWER_TOL_DB
    ]
    text = f"Düşük ve orta hızlarda fark bu oranın {' ve '.join(sides)}"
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


def calibration_notes(r: cp.Results, cases, fronts: bool = True) -> list[str]:
    """At which measured SINDR the designs are compared, and what the calibration leaves open; empty
    without a stored calibration. ``fronts``: the cases are fronts, not targets of the sweep."""
    c, out = cp.calibration_facts(r, cases), []
    if c["n"]:
        n, worth = c["designs"], c["worth"]
        text = (
            "- Ayarlama: D2, D3 ve D4 darbe biçimlendirilmiş sinyalde ölçülen SINDR ve EVM değerine göre "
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
                f"%{100 * study.EVM_CLOSE:g}'ten fazla altında: ya sınır o tasarımı belirlemiyor ya da tasarım bütçesi "
                "bitti (hedef, parantezde ölçülen değer): "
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
        if step := cp.step_db(c["lowered"]):
            text += (
                f" Denenen bir üst genlik çıkış gücünde {rng(step)} dB yukarıdadır; D4 orada ancak bu adım kadar "
                "çözünürlükle bilinir."
            )
        out.append(text)
    if c["loose"]:
        out.append(
            f"- {c['d4']} D4 noktasının {c['loose']} tanesinde blok çözücüsü bir blokta kendi nişanını ya da sınırını "
            "tutturamadı. Bunlar ayarlamanın düğmeleridir, koşul değildir; noktalar ölçülen değerleriyle kabul "
            "edilebilir."
        )
    return out


def _summary_text(r: cp.Results, lowmid: float, n: int) -> str:
    m = cp.MAIN
    d4s, d4c, s = r.need(m, "D4 - D3, shaped"), r.gap(m, "D4 - D2c, shaped"), cp.dc_signs(r, m)
    why, more = cp.advantage(r), "fazla" if d4s["middle"] >= 0 else "az"
    text = (
        (
            "Yayın sınırı altında belirleyici olan, sinyal ailesinin yükselteçten çıkarmasına izin verilen "
            "güçtür. "
            if why["follows"]
            else ""
        )
        + "Yükselteç modelini eniyilemeye katan doğrusal tasarım (D3), iyi ayarlanmış sıradan "
        f"tasarıma (D2) göre düşük ve orta hızlarda en çok {up(lowmid)} dB kazandırıyor (hesaplanan {n} "
        "yayın sınırlı durum). Sertifikalı bir üst sınır (D1g), iki tasarımın da ulaştığı hızlarda daha iyi "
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
            text += f"; öbür {len(others)} durumda orta hızda D4 − D2c {rng(v, sign=True)} dB"
        text += "."
    if cp._opposite(s):
        text += " Eşit DC güçte düşük ve orta hızlarda sonucun işareti, “eşit”in tanımına bağlı."
    return text + " Sonuç başta umduğumuzdan zayıf."


def _reading_notes(r: cp.Results) -> list[str]:
    """How a front is read, and where that changes a stored front by more than a trifle."""
    out = [
        "Cephelerin okunması: bir SINDR hedefi için yapılmış tasarım daha düşük her hedefe de hizmet "
        "eder; kullanıcılar istenenden fazlasını alır. Hata vektörü büyüklüğü kuralının bağladığı yerde "
        "böyle bir tasarım, düşük hedef için yapılmış olandan daha çok aydınlatabilir, çünkü istenen "
        "sinyal büyüdükçe bağıl hata küçülür ve dizi daha çok güç yayabilir. Bu yüzden D2, D2c, D3 ve "
        "D4 cepheleri her hedefte, o hedef ve daha yüksek hedefler için saklanmış uygun tasarımlar "
        "içinde en çok aydınlatanı alır. D2c için D2 tasarımları da sayılır (raporlanan bloklarında "
        "sızıntı oranını ve maskeyi de tutuyorlarsa): kırpılmamış D2c sinyali o türden bir tasarımdır ve "
        "D2c araması ona yalnızca bir pay ızgarası üzerinde ulaşır. Nokta, hedef için yapılmış tasarımın "
        "hızına, alınan tasarımın hızı daha düşükse ona çizilir. Bir tasarım daha düşük her hıza da "
        "hizmet ettiği için bu cephelerin her biri, durumun en düşük hedefinde istenen hızdan, en çok "
        "aydınlatan uygun tasarımla başlar."
    ]
    cases = [c for c in (cp.MAIN, *cp.KU, *cp.SENSITIVITY) if c in r.gaps]
    items = []
    for c in cases:
        counts = cp.reading_counts(r, c)
        large = {d: n for d, n in counts.items() if n["gain_db"] >= cp.READING_SMALL_DB}
        if large:
            parts = [
                f"{d} {n['n']} hedefte, en çok {up(n['gain_db'])} dB" for d, n in large.items()
            ]
            items.append(f"{tr_case(c)}: {'; '.join(parts)}")
    small = t(cp.READING_SMALL_DB)
    if items:
        out.append(
            "Bu okuma şu cepheleri yükseltiyor: "
            + ". ".join(items)
            + f". Bu durumların başka hiçbir "
            f"cephesi {small} dB ya da daha fazla değişmiyor."
        )
    else:
        out.append(
            f"Burada verilen durumlarda hiçbir cephe bu yüzden {small} dB ya da daha fazla değişmiyor."
        )
    return out


def _range_notes(r: cp.Results) -> list[str]:
    """Definition of the common rate range, with what it leaves out."""
    out = [
        "Ortak hız aralığı: iki cephe, ikisinin de o hızda ya da altında saklanan bir noktasının bulunduğu "
        "son hıza kadar karşılaştırılır. Oradan kısa cephenin son noktasına kadar uzun cephe yalnızca iki "
        "nokta arasındaki kirişle bilinir; bu parça aralığa dahil değildir."
    ]
    side = {"at least": "en az ", "at most": "en çok ", "": ""}
    beyond = cp.beyond_range(r)
    if beyond:
        items = []
        for c, label, last in beyond:
            value = cp.side_value(last).removeprefix(last["side"]).strip().replace(".", ",")
            name = label.replace(" - ", " − ").replace(", shaped", ", darbe biçimlendirmeden sonra")
            items.append(f"{name}, {tr_case(c)}: {side[last['side']]}{value}")
        out.append(
            "Uzun cephe bu kirişten okunursa, kısa cephenin son noktasındaki uzaklık şu karşılaştırmalarda "
            "aralığın içindeki en büyük uzaklıktan fazla: "
            + "; ".join(items)
            + ". “En az” ve “en çok”, uzun cephe iki noktası arasında aşağı "
            "büküldüğünde geçerlidir."
        )
    return out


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
        *calibration_notes(r, cp.LIMITED + cp.FREE),
        f"- Rapp s = 3 için tasarım değerleri: P_g = {t(p3['p_g'])}, P_c = {t(p3['p_c'])}, oran "
        f"{t(p3['ratio_db'])} dB.",
        "- Güven: sürüş sınırları zaman bölgesinde, darbe biçimlendirilmiş sinyalin sızıntı oranı ve maske "
        "payı ölçülerek bulunur (`study.drive_limits`). Tek bir yükselteç ve bir spektrum ölçümüyle sınanabilecek olan, "
        "darbe biçimlendirilmiş sinyallerin oranıdır (`QUESTIONS.md`, K7).",
        "",
    ]
    return out


def _linear_notes(r: cp.Results, lim: dict, cases: list, lowmid: float) -> list[str]:
    m, chk = cp.MAIN, r.summary["checks"]
    whole = max(cp.within(r.need(c, "D3 - D2")) for c in cases)
    n_lim, bad = chk["d3_by_group"].get("emission limit", (0, 0))
    names = {
        "DC cap": "DC sınırı altında",
        "no emission limit": "yayın sınırı yokken",
        "limit sweep": "sınır taramasında",
        "Ku band": "Ku bandında",
        "Ku band, DC cap": "Ku bandında DC sınırı altında",
    }

    def group_name(key: str) -> str:
        if key in names:
            return names[key]
        back_off = re.search(r"(\S+) dB", key)
        text = f"referans geri çekilme {back_off[1]} dB iken" if back_off else key
        return text + (", DC sınırı altında" if key.endswith(", DC cap") else "")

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
        f"- Ana durumda D3 − D2: {three(r.need(m, 'D3 - D2'), True)}.",
        f"- {len(cases)} yayın sınırlı durumda: düşük ve orta hızda en çok {up(lowmid)} dB, ortak hız "
        f"aralığının tamamında en çok {up(whole)} dB.",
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
        f"{len(bounds)} durumda orta hızda {rng(r.span(bounds, 'D1g - D2', 'middle'))} dB, farkın en büyük "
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
    out += evm_notes(r, cases, ("D2", "D3"))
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
    line = f"- Ana durumda, simge hızında D4 − D3: {three(d4, True)}."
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
        f"- D4'ün kendi üst sınırına uzaklığı (D1c − D4): {three(r.need(m, 'D1c - D4'))}.",
        f"- Darbe biçimlendirmeden sonra D4 − D3: {three(d4s, True)}; {len(cases)} durumda orta hızda "
        f"{rng(r.span(cases, 'D4 - D3, shaped', 'middle'), sign=True)} dB. Karşılaştırılacak oran, darbe "
        f"biçimlendirilmiş sinyallerin güç oranıdır ({rng(r.power(m)['shaped']['ratio_db'])} dB). Simge hızı "
        "modeli sabit zarflı sinyalin gücünü yalnızca simge anlarındaki değeriyle sayar; ölçümde beklenecek "
        "olan ikinci değerdir.",
        *evm_notes(r, cases, ("D4",)),
        *([f"- {cause_notes(why)}."] if not (why := cp.advantage(r))["follows"] else []),
        "- Bedeli: blok başına dışbükey olmayan eniyileme, bloğun bütün simgelerini önceden bilme, "
        "CP-OFDM ile uyumsuzluk, aynı donanımda daha yüksek DC tüketimi.",
        "",
    ]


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
        f"- Ana durumda D2c − D3 (dalga biçimi düzeyinde): {three(d2c, True)}.",
        f"- Ana durumda D4 − D2c: {three(d4c, True)}. Ortak hız aralığının tamamında en küçük "
        f"{t(d4c['min'], 2, True)}, en büyük {t(d4c['max'], 2, True)} dB. **İki cephe birbirine "
        f"{up(cp.within(d4c))} dB içinde.**",
        f"- D2c'nin hesaplandığı {len(cases)} yayın sınırlı durumda orta hızda: D2c − D3 "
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
    if cp.within(d4c) < 0.5:
        out.append(
            "- Yorum: sabit zarfın adil rakibi D2 değil, tepe azaltması yapılmış doğrusal tasarımdır. Ana "
            "durumda D4'ün blok düzeyindeki eniyilemesi, kırpma ve süzmenin verdiğinin üstüne az şey ekliyor. "
            "Bu, ana durum için söylenebilir; öbür durumların farkı yukarıdadır."
        )
    else:
        out.append(
            "- Yorum: sabit zarfın adil rakibi D2 değil, tepe azaltması yapılmış doğrusal tasarımdır."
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
        + f", {missed} tanesi SINDR hedefini kaçırıyor. Eksiklerin büyüklüğü ve bedeli Bölüm 4'te."
    )
    warn.append(text)
    warn.append(
        "Karşılaştırma hedefte değil, ulaşılan hızdadır: SINDR hedefini kaçıran nokta ulaştığı hızda çizilir."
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


def _dc_notes(r: cp.Results) -> list[str]:
    m = cp.MAIN
    s = cp.dc_signs(r, m)
    title = (
        "Eşit DC güçte, düşük ve orta hızlarda, işaret tanıma bağlı"
        if cp._opposite(s)
        else "Eşit DC güç"
    )
    out = [f"### B5. {title}", ""]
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
    out += evm_notes(r, [m], capped, bounds=False)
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
            "yalnız gürültüyle ne yalnız girişimle sınırlı; gerçek değer ikisinin arasındadır. "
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


def _limit_notes(r: cp.Results) -> list[str]:
    s = r.summary
    cells = s.get("limits_cells")
    if not cells:
        return []
    sweep = r.sweep
    labels = ["sınır yokken" if a is None else f"{a:g} dB sınırında" for a in sweep["aclr_db"]]
    g = max(sweep["gamma_db"])
    d3, d4 = (s["limits"][f"{n}@{g:g}"] for n in ("D3", "D4"))
    gain = [
        (x, b - a)
        for x, a, b in zip(labels, d3, d4, strict=True)
        if a is not None and b is not None
    ]
    v = [x for _, x in gain]
    rising = len(v) > 1 and all(b > a for a, b in zip(v, v[1:], strict=False))
    out = [
        "### B6. "
        + (
            "Sınır sıkılaştıkça sabit zarfın üstünlüğü büyüyor"
            if rising
            else "Yayın sınırının taranması"
        ),
        "",
        f"- SINDR hedefi {g:g} dB, ana durum, simge hızı: D4 − D3 "
        + ", ".join(f"{x} {t(y, 2, True)} dB" for x, y in gain)
        + ".",
    ]
    for d in ("D2", "D3", "D4"):
        row = cells[f"{d}@{g:g}"]
        lost = [x for x, c in zip(labels, row, strict=True) if c == cp.NOT_FOUND]
        none = [x for x, c in zip(labels, row, strict=True) if c == "–"]
        if none:
            out.append(
                f"- {d}: {', '.join(none)} üst sınırın da tasarımı yok; bu hedef ulaşılamaz."
            )
        stopped = [x for x, c in zip(labels, row, strict=True) if c == cp.NOT_ALLOWED]
        if stopped:
            out.append(f"- {d}: {', '.join(stopped)} EVM kuralını tutan tasarım bulunmadı.")
        short = [x for x, c in zip(labels, row, strict=True) if c == cp.NOT_REACHED]
        if short:
            out.append(
                f"- {d}: {', '.join(short)} yapılan tasarımların hiçbiri darbe biçimlendirmeden sonra hedefi "
                "tutmadı."
            )
        if lost:
            out.append(
                f"- {d}: {', '.join(lost)} arama nokta bulamadı, ama üst sınır noktaya izin veriyor. Bu, "
                f"{d}'nin hedefi tutamadığını göstermez."
            )
    out += evm_notes(r, [cp.SWEEP])
    out += calibration_notes(r, [cp.SWEEP], fronts=False)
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
        f"- Kurallar: {rules_tr(r, cases[0])}. Bu durumun sayıları S bandı cümlelerinin hiçbirine girmez.",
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
    return [*out, *evm_notes(r, cases), *calibration_notes(r, cases), ""]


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
    out += evm_notes(r, cases, bounds=False)
    own = [c for c in cases if c not in cp.LIMITED]
    return [*out, *calibration_notes(r, own), ""]


def _answers(r: cp.Results, cases: list, lowmid: float) -> list[str]:
    m = cp.MAIN
    bounds = r.cases(cp.LIMITED, "D1g - D2")
    mid, most = (r.span(bounds, "D1g - D2", k)[1] for k in ("middle", "max"))
    free = [r.need(c, "D3 - D2")["max"] for c in r.cases(cp.FREE, "D3 - D2")]
    one = (
        f"yayın sınırı altında, hesaplanan {len(cases)} durumda, düşük ve orta hızlarda en çok {up(lowmid)} "
        f"dB; sertifikalı sınıra göre orta hızda en çok {up(mid)} dB kazanılabilir"
        f"{bound_note(r, bounds)}. Ortak hız aralığının tamamında bu pay en çok {up(most)} dB; hız aralığının "
        "uzaması dışlanmıyor."
    )
    if free:
        one += f" Yayın sınırı yokken D3 en çok {up(max(free))} dB kazandırıyor."
    one += linear_gain_notes(r)
    ahead = _ahead(r, cases)
    two = (
        "aynı donanımda ve aynı yayın sınırında, hesaplanan durumlarda "
        + ("evet" if ahead else "her hızda değil")
        + f"; darbe biçimlendirmeden sonra ana durumda orta hızda "
        f"{t(r.need(m, 'D4 - D3, shaped')['middle'], 2, True)} dB."
    )
    d4c = r.gap(m, "D4 - D2c, shaped")
    if d4c is not None:
        two += (
            f" Kırpma ve süzme eklenmiş doğrusal tasarım ana durumda D4'e {up(cp.within(d4c))} dB içinde "
            "kalıyor; öbür durumlarda fark hıza ve duruma bağlı (B4)."
        )
    if cp._opposite(cp.dc_signs(r, m)):
        two += " Eşit DC güçte düşük ve orta hızlarda işaret tanıma bağlı; yüksek hızda işaret bilinmiyor (B5)."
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
        f"DC sınırı olmayan {points} tasarımın {short} tanesi bu iki kuraldan birinin altında okunuyor."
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
    return out


def _trust(r: cp.Results) -> list[str]:
    s, chk = r.summary, r.summary["checks"]
    health, n = s["search_health"], r.search_counts()
    n_d2c = health.get("d2c_points_by_group", {}).get("emission limit", health["d2c_points"])
    out = ["## 4. Ne kadar güvenilir", ""]
    out.append(
        f"- Saklanan çalışma noktası (bütün durumlar): {chk['points']}. Tutarsızlık sayısı: {chk['failures']}. DC sınırı olmayan "
        f"{chk['bound_checked']} D2, D3 ve D4 noktası D1c ile, {chk['gauss_bound_checked']} D2 ve D3 noktası "
        f"D1g ile karşılaştırıldı; sınırın üstünde kalan {chk['bound_violations'] + chk['gauss_bound_violations']}. "
        f"DC sınırlı {chk['bound_loose_checked']} nokta ayrı sayıldı; orada sınır gevşektir, çünkü DC sınırını "
        "bilmez."
    )
    out.append(
        f"- Çözücünün bulduğu bütün noktaların ortak değerlendiricide reddedildiği D3 hedefi: "
        f"{chk['d3_evaluator_rejections']} / {chk['d3_records']}."
    )
    missing = n["max-min"] + n["d3-d2"] + n["d2c-plain"]
    out.append(
        f"- Arama sağlığı (`RESULTS.md`): bütün durumlarda {health['entries']} kayıt. {cp.ACLR_DB:g} dB "
        f"sınırlı, referans doyma güçlü S bandı durumlarında {missing} hedefte nokta eksik, oysa başka "
        f"bir sonuç noktanın var olduğunu gösteriyor; {n_d2c} D2c noktasından "
        f"{n['d2c-miss']} tanesi raporlama bloğunda hedefi ya da bir yayın kuralını kaçırıyor; {n['edge']} tanesi "
        "arama aralığının ucunda. Bunlar aramadan gelir, tasarımın özelliği sayılmaz."
        + (
            f" Ayrıca {n['d2-d3']} hedefte D3 noktası var, D2 noktası yok. Bu bir arama hatası olabilir, D2'nin "
            "gerçek sınırı da olabilir; saklanan veriler ayırt etmiyor."
            if n["d2-d3"]
            else ""
        )
    )
    judged = [
        g
        for case, e in s.get("time_sharing", {}).items()
        if case in cp.LIMITED + cp.FREE
        for g in e.values()
        if g is not None and g.get("gain_db") is not None
    ]
    if judged:
        out.append(
            f"- DC sınırı olmayan ve yeterince noktası bulunan {len(judged)} S bandı cephesinde, saklanan noktalarda, aynı "
            f"tasarımın iki çalışma noktası arasında zaman paylaşımı en çok "
            f"{up(max(g['gain_db'] for g in judged))} dB kazandırıyor."
        )
    out += emission_notes(r)
    td = [v["model_vs_time_domain_sindr_db"] for v in s.get("robustness", {}).values()]
    if td:
        out.append(
            f"- Doğrusal tasarımların analitik SINDR değeri zaman bölgesi benzetimiyle {up(max(td))} dB içinde "
            f"örtüşüyor ({len(td)} çalışma noktası)."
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
            f"{t(a['low'], 2, True)} / {t(a['middle'], 2, True)} dB, yeniden boyutlanmış yükselteçler için iki "
            f"kestirimle {rng(s['low'], sign=True)} / {rng(s['middle'], sign=True)} dB veriyor. "
        )
    out = [
        "# C3 — Sonuçların yorumu",
        "",
        "> **Bu dosya nasıl üretildi.** Sonuç sayıları `scripts/c3_notes.py` tarafından "
        "`results/c3/summary.json` ve yanındaki sonuç dosyalarından alınır. Senaryo değerleri (dizi, "
        "kullanıcı sayısı, 24 dB) ve kaynaklardan alınan değer (−45 dB) elle "
        "yazılmıştır. Çevresindeki cümleler yorumdur; doğruluğu sayılara bağlı olanlar sayılara "
        "göre seçilir. Aday ve danışman bu yorumu henüz kontrol etmedi. İncelemelerin durumu: "
        "`docs/c3/VALIDATION.md`, Bölüm 4.",
        "",
        "Tablolar ve şekiller: `RESULTS.md`. Tanımlar: `docs/c3/FORMULATION.md`. Sorular ve kontrol "
        "listesi: `docs/c3/QUESTIONS.md`.",
        "",
        "Bütün farklar desibel cinsindendir ve **eşit en düşük kullanıcı hızında** algılama yönündeki "
        "aydınlatma farkıdır. Üçlü değerler sırasıyla iki tasarımın birlikte ulaştığı hız aralığının başı, "
        "ortası ve sonu içindir. Sondaki değer cephelerden birinin bittiği yerdedir. “En çok” ve “içinde” "
        "diyen değerler yukarı yuvarlanır. “Ana durum”: 8 × 8 dizi, dört elde taşınır kullanıcı, nadir "
        f"hücre, Rapp yükselteç (s = 2); yayın kuralları: {rules_tr(r)}.",
        "",
        " ".join(_range_notes(r)),
        "",
        " ".join(_reading_notes(r)),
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
        *_answers(r, r.cases(cp.LIMITED, "D4 - D3"), lowmid),
        *_trust(r),
        "## 5. Gösterilmeyenler",
        "",
        "- Algılama başarımı: yalnızca bir yöne gönderilen güç ölçüldü; alıcı, parazit yankı, tespit "
        "ya da kestirim yok.",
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
        + "Onların düzenini yeniden üretmedik ve onların tüketilen güç tanımı bizimkinden farklı; bu yüzden "
        "buradaki sonuç onların bulgusunu ne doğrular ne çürütür. Makalenin yalnızca bir kısmı okundu; "
        "tam metin okunmadan atıf yapılmamalı.",
        "",
        "## 7. Beklenenle fark",
        "",
        "Çalışmaya, yükselteç modelini eniyilemeye katmanın belirgin bir kazanç vereceği beklentisiyle "
        "başladık. Karşılaştırma adil kurulunca (temel çizgi geri çekilmesini ve payını seçebiliyor, "
        "sürüş yayın sınırıyla sınırlı, üst sınır aynı çıkış gücünde) kazanç düşük ve orta hızlarda en çok "
        f"{up(lowmid)} dB oldu. Elde kalan: ortak bir model, sertifikalı bir üst sınır ve hangi inceliğin ne "
        "kadar kazandırdığının sayısal yanıtı. Bunun tez için yeterli olup olmadığı `QUESTIONS.md` içindeki "
        "K1 kararıdır.",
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
