"""Danışman paketindeki hesaplanabilir sayıların kontrolü.

Her sayı ya burada yeniden hesaplanır ya da denetim kanıt günlüğüne
(docs/thesis-audit/audit_evidence/) bağlanır. Yalnızca numpy kullanır.

Çalıştırma (depo kökünden):
    python3 docs/danisman/sayi_kontrol.py > docs/danisman/sayi_kontrol_ciktisi.txt
"""

import datetime as dt

import numpy as np

C = 299_792_458.0  # ışık hızı [m/s]
MU = 3.986004418e14  # Dünya kütle çekim parametresi [m^3/s^2]
RE = 6_378_137.0  # Dünya ekvator yarıçapı [m]
H_LEO = 550e3  # denetlenen takımyıldızın irtifası [m]
F_KU = 11.325e9  # önceki simülasyonun taşıyıcı frekansı [Hz]
F_S = 2.0e9  # S-bant için yuvarlak örnek değer [Hz]


def baslik(metin):
    print()
    print(metin)
    print("-" * len(metin))


def yorunge():
    baslik("1. Dairesel LEO yörüngesi, 550 km")
    a = RE + H_LEO
    v = np.sqrt(MU / a)
    periyot = 2 * np.pi * np.sqrt(a**3 / MU)
    print(f"yörünge hızı sqrt(mu/a)          = {v:.3f} m/s  (denetim P1: 7585.088535 m/s)")
    print(f"yörünge periyodu                 = {periyot / 60:.1f} dk")
    return v


def en_buyuk_doppler(v):
    """Tepeden geçen uydu için en büyük mesafe değişim hızı.

    Dönmeyen Dünya varsayımı; kullanıcı ve uydu aynı düzlemde.
    Dünya dönüşü birkaç yüz m/s ekleyip çıkarabilir: değerler yaklaşıktır.
    """
    baslik("2. En büyük Doppler (tepeden geçiş, dönmeyen Dünya, yaklaşık)")
    a = RE + H_LEO
    phi = np.linspace(-0.5, 0.5, 200_001)  # uydunun yer merkezli açısı [rad]
    sat = a * np.stack([np.sin(phi), np.cos(phi)])
    hiz = v * np.stack([np.cos(phi), -np.sin(phi)])
    kul = np.array([[0.0], [RE]])
    los = sat - kul
    mesafe = np.linalg.norm(los, axis=0)
    rdot = np.sum(los * hiz, axis=0) / mesafe
    yukseklik_aci = np.degrees(np.arcsin(los[1] / mesafe))
    for maske in (0.0, 10.0, 25.0):
        gorunur = yukseklik_aci >= maske
        rmax = np.max(np.abs(rdot[gorunur]))
        print(
            f"yükseklik açısı >= {maske:4.1f} derece: |mesafe hızı| en çok {rmax / 1e3:.2f} km/s; "
            f"Doppler {rmax * F_KU / C / 1e3:6.1f} kHz @ 11,325 GHz, "
            f"{rmax * F_S / C / 1e3:5.1f} kHz @ 2 GHz"
        )


def along_track(v):
    baslik("3. 100 m along-track efemeris hatasının Doppler'e etkisi")
    delta = 100.0
    ivme = 87.0  # en yakın geçişte mesafe ivmesi, denetimde ölçülen [m/s^2]
    kayma = delta / v
    rdot_hata = ivme * kayma
    print(f"zaman kayması 100 m / v           = {kayma * 1e3:.2f} ms  (denetim: 13 ms)")
    print(f"mesafe hızı hatası 87 m/s^2 x kayma = {rdot_hata:.3f} m/s (denetim: yaklaşık 1,15 m/s)")
    print(f"Doppler hatası @ 11,325 GHz       = {rdot_hata * F_KU / C:.1f} Hz (denetim: 43 Hz)")
    print(f"Doppler hatası @ 2 GHz            = {rdot_hata * F_S / C:.1f} Hz")
    print(
        "Not: 87 m/s^2, denetimde simülasyondan ölçülen değerdir "
        "(MATHEMATICAL_MODEL_REVIEW.md, 2.4)."
    )


def gurultu_ve_saat():
    baslik("4. Doppler gürültüsü ve saat terimlerinin metre karşılığı")
    print(f"1 Hz Doppler gürültüsü = {C / F_KU:.4f} m/s mesafe hızı @ 11,325 GHz")
    print(f"1 Hz Doppler gürültüsü = {C / F_S:.4f} m/s mesafe hızı @ 2 GHz")
    print(f"1 mikrosaniye saat sapması = {C * 1e-6:.1f} m")
    for oran in (1e-9, 1e-7, 1e-6):
        print(f"kesirli frekans ofseti {oran:.0e} = {C * oran:8.2f} m/s saat kayması")
    print(f"0,5 m/s saat kayması = {0.5 / C:.2e} kesirli frekans ofseti (denetim: 1,7e-9)")


def eirp_siniri():
    baslik("5. Radyo Tüzüğü Madde 21 akı yoğunluğu sınırından en büyük EIRP")
    pfd = -116.0  # dBW/m^2/MHz, non-GSO FSS, 10,7-11,7 GHz, varış açısı > 25 derece
    bw_mhz = 240.0
    for h in (550e3, 700e3):
        yayilma = 10 * np.log10(4 * np.pi * h**2)
        eirp = pfd + 10 * np.log10(bw_mhz) + yayilma
        print(f"irtifa {h / 1e3:.0f} km, 240 MHz, en kısa mesafe: en büyük EIRP = {eirp:.1f} dBW")
    asim = 55.0 - (pfd + 10 * np.log10(bw_mhz) + 10 * np.log10(4 * np.pi * 700e3**2))
    print(f"55 dBW EIRP, 700 km'de sınırı {asim:.1f} dB aşar (denetim: 19,3 dB)")
    print(
        "Varsayımlar: düzgün spektral yoğunluk, serbest uzay, nadir mesafesi "
        "(denetim, audit_e3.py)."
    )


def gereksinimler(v):
    """3GPP NTN gereksinimlerinin süre, frekans ve mesafe karşılıkları.

    Kaynaklar: TS 38.211 V19.5.0 madde 4.1 (Tc), TS 38.133 V19.6.0 Tablo 7.1C.2-1 (Te_NTN) ve
    A.14.3.1.1.2 (T_GNSS_margin), TS 38.101-5 V19.6.0 madde 6.4.1 (±0,1 ppm).
    """
    baslik("7. 3GPP NTN gereksinimleri: süre, frekans ve mesafe karşılıkları")
    tc = 1.0 / (480e3 * 4096)  # TS 38.211 4.1: Tc = 1/(Δf_max · N_f)
    print(f"Tc = 1/(480 kHz x 4096) = {tc * 1e9:.4f} ns")
    print("Te_NTN (FR1-NTN, SSB SCS / UL SCS). TA iki yönlü olduğundan görüş doğrultusundaki")
    print("mesafe hatası δ, 2δ/c zamanlama hatası verir; bütçenin tamamı mesafeye harcanırsa:")
    for etiket, kat in (("15/15", 29), ("15/30 ve 30/15", 24), ("30/30", 22)):
        te = kat * 64 * tc
        print(
            f"  {etiket:15s} {kat}*64*Tc = {te * 1e9:6.1f} ns -> δ en çok {C * te / 2:6.1f} m "
            f"(tek yönlü c*Te = {C * te:6.1f} m)"
        )
    marj = 327.68 * tc
    print(
        f"T_GNSS_margin = 327,68*Tc = {marj * 1e9:.1f} ns; c*T = {C * marj:.1f} m; "
        f"iki yönlü yorumla δ = {C * marj / 2:.1f} m"
    )
    print(
        "  (Belirtim bu payı 'GNSS konum tanımı hatası' için ayırır; "
        "metreye çevirme bizim yorumumuz.)"
    )
    print("±0,1 ppm uplink frekans hatası (ideal ön-düzeltilmiş referansa göre):")
    for f in (1525e6, 1980e6, F_S):
        print(f"  {f / 1e6:6.0f} MHz: ±{0.1e-6 * f:6.1f} Hz")
    drdot = C * 0.1e-6
    print(f"  mesafe hızı karşılığı c x 1e-7 = ±{drdot:.2f} m/s (taşıyıcıdan bağımsız)")
    a = RE + H_LEO
    duyarlilik = v / H_LEO  # tepede |∂ṙ/∂p| = v_dik / ρ; ρ = 550 km, v_dik ≈ v
    print(
        f"  tepeden geçişte |dṙ/dp| ≈ v/h = {duyarlilik:.4f} 1/s -> yalnız konum hatasından "
        f"±0,1 ppm'e {drdot / duyarlilik:.0f} m"
    )
    print(
        f"  (dönmeyen Dünya, yörünge yarıçapı {a / 1e3:.0f} km; düşük yükseklik açısında pay büyür)"
    )


def sib19_nicemleme():
    """SIB19 efemeris nicemlemesinin görüş doğrultusundaki mesafe ve TA karşılığı.

    Kaynak: TS 38.331 V18.11.0 madde 6.3.2, EphemerisInfo (konum adımı 1,3 m, hız adımı 0,06 m/s)
    ve NTN-Config (ntn-UlSyncValidityDuration: s5 ... s240, s900). Yuvarlama hatası eksen başına
    düzgün ve bağımsız varsayılır; bu yüzden her doğrultudaki izdüşümün RMS'i eksen başına RMS'e
    eşittir. Hız hatasının konuma etkisi birinci mertebedir (yörünge dinamiği yok sayılır).
    """
    baslik("8. SIB19 efemeris nicemlemesi (TS 38.331 V18.11.0 madde 6.3.2)")
    adim_p, adim_v = 1.3, 0.06
    sp, sv = adim_p / np.sqrt(12.0), adim_v / np.sqrt(12.0)
    print(f"konum adımı {adim_p} m: eksen başına en çok ±{adim_p / 2:.2f} m, RMS {sp:.3f} m")
    print(f"hız adımı {adim_v} m/s: eksen başına en çok ±{adim_v / 2:.3f} m/s, RMS {sv:.4f} m/s")
    print(
        "Efemeris çağından bu yana geçen süreye göre görüş doğrultusundaki "
        "RMS hata ve TA karşılığı:"
    )
    marj = 327.68 / (480e3 * 4096)
    for sure in (5, 60, 120, 240, 900):
        los = float(np.hypot(sp, sv * sure))
        ta = 2.0 * los / C
        print(
            f"  {sure:4d} s: hız payı en çok ±{adim_v / 2 * sure:5.2f} m/eksen; "
            f"RMS {los:5.2f} m -> "
            f"TA {ta * 1e9:6.1f} ns; T_GNSS_margin'e oranı %{100 * ta / marj:.0f}"
        )
    print("  (Uydudan uyduya bağımsız bir hata; yörünge belirleme hatası buna eklenir.)")


def takvim():
    baslik("6. Takvim: T0 = 9 Aralık 2026, haftalar")
    aylar = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    t0 = dt.date(2026, 12, 9)
    for hafta in (2, 3, 6, 9, 14, 17, 24):
        gun = t0 + dt.timedelta(weeks=hafta)
        print(f"T0 + {hafta:2d} hafta = {gun.day} {aylar[gun.month - 1]} {gun.year}")


def main():
    print("Danışman paketi sayı kontrolü")
    print(f"numpy {np.__version__}")
    v = yorunge()
    en_buyuk_doppler(v)
    along_track(v)
    gurultu_ve_saat()
    eirp_siniri()
    takvim()
    gereksinimler(v)
    sib19_nicemleme()
    print()
    print("Denetim kanıt günlüğünden alınan, burada yeniden hesaplanmayan sayılar:")
    print("  RMSE/CRB 0,999-1,046 (400 koşu), Doppler 10 s CRB 1,171 m: audit_probe_log.txt, P5")
    print("  100 m efemeris hatası -> Doppler, 60 s: kör kestirici 93 m, sınır 3,65 m: P6, P9")
    print("  1/10/100/1000 Hz gürültüde oran 192/19/2,3/~1: PROJECT_AUDIT.md F-03 (P6b)")
    print("  Saat modeli, 300 s: 0,15 m -> 3,28 m: PROJECT_AUDIT.md F-05 (P7)")
    print("  Algılama menzilleri 41/129 km -> 4,5/14 km: PROJECT_AUDIT.md F-06 (audit_e3.py)")


if __name__ == "__main__":
    main()
