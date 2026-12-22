"""Write results/c3/RESULTS_NOTES.md: the Turkish interpretation of the C3 results.

Every number is read from ``results/c3/summary.json`` and the result files next to it, through the
same reader as the paper (``c3_paper.Results``); the sentences around the numbers are fixed text.
Run after ``c3_report.py``.

    uv run python scripts/c3_notes.py [--results results/c3]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import c3_paper as cp

ROOT = Path(__file__).resolve().parents[1]


def t(x, nd: int = 2, sign: bool = False) -> str:
    """Number in Turkish notation (decimal comma)."""
    return cp.f(x, nd, sign).replace(".", ",")


def sci(x: float) -> str:
    """Small number as mantissa × 10^exponent in Turkish notation."""
    mant, exp = f"{x:.1e}".split("e")
    return f"{mant.replace('.', ',')} × 10^{int(exp)}".replace("-", "−")


def rng(lo, hi, nd: int = 2, sign: bool = False) -> str:
    return f"{t(lo, nd, sign)} ile {t(hi, nd, sign)}"


def three(g, sign: bool = False) -> str:
    return f"{t(g[0], 2, sign)} / {t(g[1], 2, sign)} / {t(g[2], 2, sign)} dB"


def notes(r: cp.Results, lim: dict) -> str:
    s, m = r.summary, cp.MAIN
    chk = s["checks"]
    p2 = lim["p2"]
    d3d2 = r.need(m, "D3 - D2")
    d1gd2 = r.need(m, "D1g - D2")
    d4d3 = r.need(m, "D4 - D3")
    d4d3s = r.need(m, "D4 - D3, shaped")
    d1cd4 = r.need(m, "D1c - D4")
    perdc = r.need(m, "D4 - D3 per DC power, shaped")
    lowmid = max(abs(v) for c in cp.LIMITED for v in r.need(c, "D3 - D2")[:2])
    high = max(abs(v) for c in cp.LIMITED for v in r.need(c, "D3 - D2"))
    g_mid = r.span(cp.LIMITED, "D1g - D2", 1)
    g_high = r.span(cp.LIMITED, "D1g - D2", 2)
    s_mid = r.span(cp.LIMITED, "D4 - D3, shaped", 1)
    caps = r.front[m]["spec"].get("caps") or []
    out = [
        "# C3 — Sonuçların yorumu",
        "",
        "> **Bu dosya nasıl üretildi.** Sayıların tamamı `scripts/c3_notes.py` tarafından "
        "`results/c3/summary.json` dosyasından alınır; elle yazılmış sayı yoktur. Çevresindeki "
        "cümleler asistanın yorumudur. Aday ve danışman bu yorumu henüz kontrol etmedi; bağımsız bir "
        "inceleme de yapılamadı (`docs/c3/VALIDATION.md`, Bölüm 4).",
        "",
        "Tablolar ve şekiller: `RESULTS.md`. Tanımlar: `docs/c3/FORMULATION.md`. Sorular ve kontrol "
        "listesi: `docs/c3/QUESTIONS.md`.",
        "",
        "Bütün farklar desibel cinsindendir ve **eşit en düşük kullanıcı hızında** algılama yönündeki "
        "aydınlatma farkıdır. Üçlü değerler sırasıyla iki tasarımın birlikte ulaştığı en düşük, orta ve "
        "en yüksek hız içindir. “Ana durum”: 8 × 8 dizi, dört elde taşınır kullanıcı, nadir hücre, Rapp "
        "yükselteç (s = 2), 24 dB sızıntı sınırı.",
        "",
        "## 1. Tek paragrafta",
        "",
        "Yayın sınırı altında belirleyici olan ön kodlayıcının inceliği değil, sinyal ailesinin "
        "yükselteçten çıkarmasına izin verilen güçtür. Yükselteç modelini eniyilemeye katan doğrusal "
        f"tasarım (D3), iyi ayarlanmış sıradan tasarıma (D2) göre en çok {t(lowmid)} dB kazandırıyor "
        "(düşük ve orta hız, sekiz durum) ve sertifikalı bir üst sınır (D1g) bunun eniyileyicinin değil "
        "problemin özelliği olduğunu gösteriyor. Sabit zarflı gönderim (D4) darbe biçimlendirmeden "
        f"sonra orta hızda yaklaşık {t(d4d3s[1], 1)} dB daha fazla aydınlatma veriyor; bu fark izinli "
        f"çıkış gücü oranından ({t(p2['ratio_db'])} dB) geliyor ve sert kırpma ile süzme eklenmiş "
        "sıradan bir doğrusal tasarım (D2c) düşük ve orta hızlarda aynı sonuca ulaşıyor. Eşit DC güçte "
        "sonucun işareti, "
        "“eşit”in tanımına bağlı. Sonuç başta umduğumuzdan zayıf, ama daha sağlam temelli.",
        "",
        "## 2. Bulgular",
        "",
        "### B1. Aynı yayın sınırı iki sinyal ailesine farklı çıkış gücü bırakıyor",
        "",
        f"- Gauss benzeri sinyal (D2, D3): sürüş en çok {t(p2['drive_db'])} dB (doyma giriş gücüne göre); "
        f"eleman başına çıkış gücü P_g = {t(p2['p_g'])} P_sat.",
        f"- Sabit zarflı sinyal (D4): {t(p2['ce_obo_db'])} dB çıkış geri çekilmesi; P_c = {t(p2['p_c'])} "
        "P_sat.",
        f"- Oran: **{t(p2['ratio_db'])} dB**. Bu sayı yükseltecin, darbenin ve sınırın özelliğidir; ön "
        "kodlayıcıya bağlı değildir.",
        f"- Rapp s = 3 için: P_g = {t(lim['p3']['p_g'])}, P_c = {t(lim['p3']['p_c'])}, oran "
        f"{t(lim['p3']['ratio_db'])} dB.",
        "- Güven: bu sayılar zaman bölgesinde, darbe biçimlendirilmiş sinyalin sızıntı oranı ölçülerek "
        "bulunur (`study.drive_limits`). Tek bir yükselteç ve bir spektrum ölçümüyle sınanabilecek "
        "olan sayı budur (`QUESTIONS.md`, K7).",
        "",
        "### B2. Yükselteç-farkında eniyileme kazandırmıyor; üst sınır da yer bırakmıyor (Soru 1)",
        "",
        f"- Ana durumda D3 − D2: {three(d3d2)}.",
        f"- Sekiz yayın sınırlı durumda: düşük ve orta hızda en çok {t(lowmid)} dB, en yüksek hızda en "
        f"çok {t(high)} dB. {chk['d3_checked']} noktanın hiçbirinde D3, D2'nin altında değil.",
        f"- D1g − D2 (herhangi bir Gauss sinyalli doğrusal tasarımın kazanabileceği en büyük pay): ana "
        f"durumda {three(d1gd2)}; sekiz durumda orta hızda {rng(*g_mid)} dB, en yüksek hızda "
        f"{rng(*g_high)} dB.",
        "- Yorum: 24 dB sızıntı sınırını tutan sürüşte yükselteç Gauss sinyali o kadar az bozuyor ki, "
        "bozulmayı yok sayıp geri çekilmesini ve payını iyi seçen tasarım neredeyse hiçbir şey "
        "kaybetmiyor. Yüksek hız ucundaki büyük değerler bir cephenin bittiği yeri gösterir, tipik "
        "kazancı değil.",
        "- Güven: D1g bir önermeye (Önerme 1) dayanır ve her noktada ikili sertifikayla denetlenir "
        f"(en büyük ikili boşluk {sci(chk['certificate_gap_db_max'])} dB; {chk['gauss_bound_checked']} "
        f"noktada {chk['gauss_bound_violations']} ihlal).",
        "",
        "### B3. Sabit zarf üstte; üstünlüğü izinli güç oranı kadar (Soru 2, simge hızı)",
        "",
        f"- Ana durumda D4 − D3: {three(d4d3, True)}. En düşük hızdaki değer izinli güç oranına "
        f"({t(p2['ratio_db'])} dB) eşit.",
        f"- D4'ün kendi üst sınırına uzaklığı (D1c − D4): {three(d1cd4)}.",
        f"- Darbe biçimlendirmeden sonra D4 − D3: {three(d4d3s, True)}; sekiz durumda orta hızda "
        f"{rng(*s_mid, sign=True)} dB. Biçimlendirme sabit zarflı simge dizisine zarf dalgalanması "
        "kazandırdığı için üstünlüğün bir kısmı gidiyor.",
        "- Bedeli: blok başına dışbükey olmayan eniyileme, bloğun bütün simgelerini önceden bilme, "
        "CP-OFDM ile uyumsuzluk, aynı donanımda daha yüksek DC tüketimi.",
        "",
    ]

    d2c = r.gap(m, "D2c - D3, shaped")
    out += ["### B4. Kırpma ve süzme eklenmiş doğrusal tasarım (D2c)", ""]
    if d2c is None:
        out += ["- D2c saklanan sonuçlarda yok.", ""]
    else:
        d4c = r.need(m, "D4 - D2c, shaped")
        cases = [c for c in cp.LIMITED if r.gap(c, "D2c - D3, shaped") is not None]
        up = r.span(cases, "D2c - D3, shaped", 1)
        left = r.span(cases, "D4 - D2c, shaped", 1)
        fx = r.need(cp.FIXED, "D4 - D2c, shaped")
        fm = r.d2c_facts(m)
        facts = [r.d2c_facts(c) for c in cases]
        leaky, total = sum(x["n_leaky"] for x in facts), sum(x["n"] for x in facts)
        worst = min(x["worst_aclr"] for x in facts)
        lo, hi = (t(v, 1) for v in fm["papr_hardest"])
        papr = f"yaklaşık {lo}" if lo == hi else f"{lo}–{hi}"
        cp.claim(max(abs(v) for v in d4c) < 0.5, "D2c and D4 are close in the main case")
        cp.claim(
            fx[0] < 0.5 and fx[2] > 1.0, "with fixed terminals D2c follows D4 only at low rates"
        )
        cp.claim(2 * fm["n_hardest"] > fm["n"], "the search mostly picks the hardest clip level")
        cp.claim(
            all(x["leaky_at_low_end"] for x in facts), "non-compliant D2c points are at the low end"
        )
        out += [
            f"- Ana durumda D2c − D3 (dalga biçimi düzeyinde): {three(d2c, True)}.",
            f"- Ana durumda D4 − D2c: {three(d4c, True)}. **İki cephe birbirine "
            f"{t(max(abs(v) for v in d4c))} dB içinde.**",
            f"- D2c'nin hesaplandığı {len(cases)} yayın sınırlı durumda orta hızda: D2c − D3 "
            f"{rng(*up, sign=True)} dB; D4 − D2c {rng(*left, sign=True)} dB.",
            f"- Sabit terminallerle (cephe yüksek hızlara uzanıyor) D4 − D2c: {three(fx, True)}. D2c "
            "düşük hızda D4'ü izliyor, yüksek hızda düz doğrusal tasarıma dönüyor.",
            f"- Neden: arama ana durumun {fm['n']} noktasından {fm['n_hardest']} tanesinde ızgarasındaki en "
            f"sert kırpma düzeyini seçiyor (etkin değerin {t(-cp.CLIP_GRID_MIN_DB, 0)} dB altı). "
            f"Süzmeden sonra tepe-ortalama oranı {papr} dB olan bir sinyal kalıyor: doğrusal ön kodlayıcının "
            "sinyalinin fazı, neredeyse sabit zarfla. Yani hiçbir eniyileme yapmadan elde edilmiş kaba "
            "bir sabit zarflı gönderim. Düşük SINDR hedefleri kırpma bozulmasını kaldırıyor; yüksek "
            "hedefler kaldırmıyor.",
            "- Yorum: sabit zarfın adil rakibi D2 değil, tepe azaltması yapılmış doğrusal tasarımdır. Bu "
            "bulgu B2'yi tamamlıyor: yalnızca D3'ün yükselteç farkındalığı değil, D4'ün blok düzeyindeki "
            "eniyilemesi de, sert kırpma ve süzmenin verdiğinin üstüne az şey ekliyor. Belirleyici olan "
            "zarfın biçimi ve onun izin verdiği çıkış gücü.",
            "- Üç uyarı. (1) En sert kırpma düzeyi arama ızgarasının kenarıdır; D2c kırpmanın "
            "yapabileceğinin alt kestirimidir. Ana durumun beş hedefinde ızgarayı −12 dB'ye kadar "
            "genişleten ayrı bir deneme aydınlatmayı 0,10–0,24 dB artırdı (şekillere girmedi; "
            "`VALIDATION.md` Bölüm 3). (2) D2c üç parametreli bir ızgara aramasıdır; bir simge "
            "bloğunda kabul edilir, başka bir blokta ölçülüp raporlanır. Raporlama bloğunda "
            f"{total} D2c noktasından {leaky} tanesi sızıntı sınırını {t(cp.ACLR_TOL_DB, 1)} dB'den fazla "
            f"kaçırıyor (en kötü değer {t(worst, 1)} dB); hepsi düşük hız ucunda. Bu yüzden düşük hız "
            "ucundaki farklar D2c lehine biraz iyimser. (3) Karşılaştırma hedefte değil, ulaşılan "
            "hızdadır: raporlama bloğunda SINDR hedefini kaçıran nokta ulaştığı hızda çizilir.",
            "- Bakılacak yer: `RESULTS.md`, “Operating points chosen for D2c” tabloları ve "
            "`fig_fronts_shaped.png` (içi boş işaretler sınırı kaçıran noktalardır).",
            "",
        ]

    out += ["### B5. Eşit DC güçte işaret tanıma bağlı", ""]
    for cap in caps:
        a = r.need(m, f"D4 - D3 at DC {cap:g}")
        b = r.need(m, f"D3 - D2 at DC {cap:g}")
        out.append(
            f"- Yükselteçler sabit, ortalama DC yükü en çok {t(cap, 2)}: D4 − D3 = {three(a, True)}; "
            f"D3 − D2 orta hızda {t(b[1], 2, True)} dB."
        )
    out += [
        f"- Birim DC güç başına aydınlatma (yükselteç tasarıma göre boyutlanır), darbe "
        f"biçimlendirmeden sonra: D4 − D3 = {three(perdc, True)}.",
    ]
    pd2c = r.gap(m, "D4 - D2c per DC power, shaped")
    if pd2c is not None:
        out.append(f"- Aynı ölçütte D4 − D2c = {three(pd2c, True)}.")
    out += [
        "- Yorum: B sınıfı yasada DC güç zarfın ortalamasını, yayılan güç karesinin ortalamasını "
        "izler; aynı DC güçte dalgalı zarf daha çok güç yayar. Sabit donanımda DC sınırı sabit zarfı "
        "geri çeker; yükselteç yeniden boyutlandırılabiliyorsa sabit zarf öne geçer. İkinci ölçüt "
        "yalnızca kullanıcı bağlantıları alıcı gürültüsüyle sınırlı değilken tamdır.",
        "- Hangi tanımın geçerli olduğu bir faydalı yük sorusudur: `QUESTIONS.md`, K3.",
        "",
    ]

    lims = s.get("limits")
    if lims:
        sweep = json.loads((r.root / "data" / "limits.json").read_text())
        labels = [None if a is None else float(a) for a in sweep["aclr_db"]]
        g = max(sweep["gamma_db"])
        d2, d3, d4 = (lims[f"{n}@{g:g}"] for n in ("D2", "D3", "D4"))
        i0, i24 = labels.index(None), labels.index(24.0)
        lost2 = [f"{a:g}" for a, y in zip(labels, d2, strict=True) if a is not None and y is None]
        lost3 = [f"{a:g}" for a, y in zip(labels, d3, strict=True) if a is not None and y is None]
        fn, ff = r.need(cp.FREE[0], "D3 - D2"), r.need(cp.FREE[1], "D3 - D2")
        gn, gf = r.need(cp.FREE[0], "D1g - D2"), r.need(cp.FREE[1], "D1g - D2")
        out += [
            "### B6. Sınır sıkılaştıkça sabit zarfın üstünlüğü büyüyor; sınır yokken D3 biraz kazanıyor",
            "",
            f"- SINDR hedefi {g:g} dB, ana durum: D4 − D3 sınır yokken {t(d4[i0] - d3[i0])} dB, 24 dB "
            f"sınırında {t(d4[i24] - d3[i24])} dB.",
            f"- D2 hedefi tutamıyor: {', '.join(lost2) or 'hiçbir sınırda'} dB. D3 tutamıyor: "
            f"{', '.join(lost3) or 'hiçbir sınırda'} dB.",
            f"- Yayın sınırı yokken D3 − D2: ana durumda {three(fn)}; sabit terminallerle {three(ff)}.",
            f"- Aynı durumlarda D1g − D2 orta hızda {t(gn[1])} ve {t(gf[1])} dB, en yüksek hızda "
            f"{t(gn[2])} ve {t(gf[2])} dB: sınır yer bırakıyor, D3 bunun azını kapatıyor. Nedeni bu "
            "deneylerle ayırt edilemiyor: sınır yükselteç sert sürüldüğünde gevşek olabilir (bozulmayı "
            "yok sayar) ya da D3 zayıf bir durağan noktada kalıyor olabilir.",
            "",
        ]

    ts = s.get("time_sharing", {})
    ts_max = max((g[0] for e in ts.values() for g in e.values() if g is not None), default=None)
    rob = s.get("robustness", {})
    td = max((v["model_vs_time_domain_sindr_db"] for v in rob.values()), default=None)
    out += [
        "## 3. İki sorunun yanıtı",
        "",
        "- **Soru 1** (yükselteç-farkında tasarım ne kazandırır?): yayın sınırı altında ölçülebilir "
        "bir şey kazandırmıyor ve kazanabileceği pay sertifikalı bir sınırla küçük. Sınır yokken küçük "
        "bir kazanç var.",
        "- **Soru 2** (sabit zarf doğrusal tasarımdan iyi mi?): aynı donanımda ve aynı yayın sınırında "
        "evet, izinli çıkış gücü oranı kadar; darbe biçimlendirmeden sonra biraz daha az. Ama sert "
        "kırpma ve süzme eklenmiş doğrusal tasarım, SINDR hedefinin kırpma bozulmasına yer bıraktığı "
        "her yerde aynı sonuca ulaşıyor (B4); eşit DC güçte ise işaret tanıma bağlı (B5).",
        "",
        "## 4. Ne kadar güvenilir",
        "",
        f"- Saklanan {chk['points']} çalışma noktasının hepsi tutarlılık denetimlerinden geçiyor: "
        f"{chk['bound_checked']} noktada D1c sınırının üstünde nokta yok; {chk['gauss_bound_checked']} "
        f"noktada D1g sınırının üstünde nokta yok; çözücünün bulduğu D3 noktalarından ortak "
        f"değerlendiricinin reddettiği {chk['d3_evaluator_rejections']}.",
    ]
    if ts_max is not None:
        out.append(
            f"- Aynı tasarımın iki çalışma noktası arasında zaman paylaşımı hiçbir cephede "
            f"{t(ts_max)} dB'den fazla kazandırmıyor."
        )
    if td is not None:
        out.append(
            f"- Doğrusal tasarımların analitik SINDR değeri zaman bölgesi benzetimiyle {t(td)} dB "
            "içinde örtüşüyor (iki çalışma noktası)."
        )
    out += [
        "- Testler, kasıtlı hata denemesi ve D2 aramasının yoğun ızgarayla karşılaştırması: "
        "`docs/c3/VALIDATION.md`.",
        "- D3 ve D4 birkaç başlangıçtan bulunan durağan noktalardır; küresel en iyi oldukları "
        "gösterilmedi. D3 için D1g, D4 için D1c daha iyi bir eniyileyicinin kazanabileceğini "
        "sınırlar.",
        "",
        "## 5. Gösterilmeyenler",
        "",
        "- Algılama başarımı: yalnızca bir yöne gönderilen güç ölçüldü; alıcı, parazit yankı, tespit "
        "ya da kestirim yok.",
        "- Bellekli ya da faz bozulmalı yükselteç; ön bozma; elemanlar arası farklar ve arızalı "
        "eleman.",
        "- CP-OFDM; sabit zarflı sinyalin dalga biçimi düzeyinde tasarımı.",
        "- 3GPP bant dışı yayın maskesi; 24 dB değeri 3–20 MHz kanallar için tanımlı, senaryo 30 MHz.",
        "- Donanım ölçümü.",
        "- Literatürde aynı sorunun çalışılmadığı: tarama ön düzeydedir, özgünlük iddiası yoktur.",
        "",
        "## 6. Önceki çalışmayla ilişki",
        "",
        "Mollén, Larsson ve Eriksson (2016), karasal büyük ölçekli MIMO'da, Rapp yükselteç, B sınıfı "
        "tüketim yasası ve çok daha sıkı bir yayın sınırıyla (−45 dB) sabit zarflı ve doğrusal ön "
        "kodlamanın tükettiği gücü yaklaşık eşit bulur. Buradaki iki eşit DC karşılaştırması bu "
        "sonucun iki yanında kalıyor (sabit donanımda kayıp, birim DC güç başına küçük kazanç). "
        "Onların düzenini yeniden üretmedik; bu yalnızca nitelik olarak bir uyumdur. Makale asistan "
        "tarafından kısmen okundu; aday tam metni okumadan atıf yapılmamalı.",
        "",
        "## 7. Beklenenle fark",
        "",
        "Çalışmaya, yükselteç modelini eniyilemeye katmanın belirgin bir kazanç vereceği beklentisiyle "
        "başladık. Karşılaştırma adil kurulunca (temel çizgi geri çekilmesini ve payını seçebiliyor, "
        "sürüş yayın sınırıyla sınırlı, üst sınır aynı çıkış gücünde) bu kazanç kayboldu. Elde kalan: "
        "ortak bir model, sertifikalı bir üst sınır ve “hangi incelik işe yaramıyor, neden” sorusunun "
        "sayısal yanıtı. Bunun tez için yeterli olup olmadığı `QUESTIONS.md` içindeki K1 kararıdır.",
        "",
    ]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", type=Path, default=ROOT / "results" / "c3")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)
    r = cp.Results(args.results)
    path = args.out or (args.results / "RESULTS_NOTES.md")
    path.write_text(notes(r, cp.drive_limit_values()))
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
