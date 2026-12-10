"""H4 mekanizmasının tek seferlik denemesi (tez kodu değildir).

Amaç: danışman paketindeki H4 anlatımının mantığını sınamak. Soru şu:
yayınlanan yörünge verisi hatalıyken, konumunu ve saat sapmasını kendi
ölçümlerinden kestiren bir terminalin servis uydusu için hesapladığı
gecikme ne kadar hatalıdır ve bu hata hangi terimden gelir?

Model bilerek en basit hâlindedir:
  - tek an, yalnızca sözde-mesafe (gecikme) ölçümü, Doppler yok;
  - ölçüm gürültüsü yok, uydu saatleri kusursuz (3. durum dışında);
  - K uydu, 550 km'lik küre üzerinde ve yükseklik maskesinin üstünde
    rastgele; gerçek bir takımyıldız geometrisi değil;
  - "along-track" yönü, her uydu için rastgele bir yatay yön;
  - ağırlıksız en küçük kareler; servis uydusu en yakın uydu.

Bu yüzden sayılar bir tez sonucu değil, yalnızca mekanizmanın yönünü
gösteren bir kontroldür. Çok anlı, Doppler'li ve önselli durum tezin
işidir (PLAN.md, N2 ve sonrası; K2 kapısından sonra).

Özdeşlik (her koşuda denetlenir):
    d_hesap - d_gerçek = (b - b_kestirim) - servis uydusunun uydurma artığı

Bu bir tanım özdeşliğidir: artığın tanımından ve ölçümün gürültüsüz olmasından çıkar, fiziksel
bir sonuç değildir. Denetim yalnızca betiğin kendi hesabını sınar. Ölçüm gürültüsü n_s varsa
sağ tarafa + n_s eklenir.

Yalnızca numpy kullanır. Çalıştırma (depo kökünden):
    python3 docs/danisman/h4_mekanizma_denemesi.py > docs/danisman/h4_mekanizma_ciktisi.txt
"""

import numpy as np

RE = 6_378_137.0  # Dünya ekvator yarıçapı [m]
H_LEO = 550e3  # irtifa [m]
K = 18  # görünür uydu sayısı (denetimde 10 s pencerede 18)
N_KOSU = 2000
HATA = 100.0  # her durumda hata büyüklüğü [m]
TOHUM = 20261209

DURUMLAR = [
    "1 ortak kayma: bütün uydular aynı vektörle",
    "2 bütün mesafelere aynı miktar",
    "3 bütün uydulara ortak zaman ofseti",
    "4 uydudan uyduya bağımsız along-track",
]


def uydular(rng, maske_derece):
    """Kullanıcı (0, 0, RE) noktasında; uydular maskenin üstündeki küre kapağında düzgün dağılır."""
    el = np.radians(maske_derece)
    psi_max = np.arccos(RE * np.cos(el) / (RE + H_LEO)) - el  # kapağın yer merkezli yarı açısı
    cos_psi = rng.uniform(np.cos(psi_max), 1.0, K)
    sin_psi = np.sqrt(1.0 - cos_psi**2)
    az = rng.uniform(0.0, 2.0 * np.pi, K)
    radyal = np.column_stack([sin_psi * np.cos(az), sin_psi * np.sin(az), cos_psi])
    konum = (RE + H_LEO) * radyal
    # along-track birim vektörü: radyale dik, rastgele yönde
    rastgele = rng.normal(size=(K, 3))
    yatay = rastgele - np.sum(rastgele * radyal, axis=1, keepdims=True) * radyal
    yatay /= np.linalg.norm(yatay, axis=1, keepdims=True)
    return np.array([0.0, 0.0, RE]), konum, yatay


def kestir(inanilan_konum, rho, x0):
    """Gauss-Newton: bilinmeyenler kullanıcı konumu (3) ve saat sapması (1, metre)."""
    x = x0.copy()
    for _ in range(25):
        fark = inanilan_konum - x[:3]
        mesafe = np.linalg.norm(fark, axis=1)
        jac = np.hstack([-fark / mesafe[:, None], np.ones((len(mesafe), 1))])
        adim = np.linalg.lstsq(jac, rho - (mesafe + x[3]), rcond=None)[0]
        x += adim
        if np.linalg.norm(adim) < 1e-7:
            return x, True
    return x, False


def kos(durum, maske_derece):
    rng = np.random.default_rng([TOHUM, DURUMLAR.index(durum), int(maske_derece)])
    satirlar = []
    yakinsamayan = 0
    for _ in range(N_KOSU):
        p_u, p_s, yatay = uydular(rng, maske_derece)
        b = rng.normal() * 300.0  # terminal saat sapması [m]
        los = p_s - p_u
        mesafe = np.linalg.norm(los, axis=1)
        los /= mesafe[:, None]
        servis = int(np.argmin(mesafe))

        yorunge_hatasi = np.zeros_like(p_s)
        ortak_zaman = 0.0
        if durum.startswith("1"):
            v = rng.normal(size=3)
            yorunge_hatasi = np.tile(HATA * v / np.linalg.norm(v), (K, 1))
        elif durum.startswith("2"):
            # her uydu kendi görüş doğrultusunda HATA kadar uzakta sanılıyor
            yorunge_hatasi = HATA * los
        elif durum.startswith("3"):
            ortak_zaman = HATA  # c·τ; bütün sözde-mesafelere eklenir, geometri değişmez
        else:
            yorunge_hatasi = rng.normal(size=(K, 1)) * HATA * yatay

        inanilan = p_s + yorunge_hatasi  # terminalin inandığı (yayınlanan) uydu konumları
        rho = mesafe + b + ortak_zaman  # ölçümler gerçek geometriden gelir
        x, yakinsadi = kestir(inanilan, rho, np.r_[p_u + rng.normal(size=3) * 1e3, 0.0])
        yakinsamayan += not yakinsadi

        d_gercek = mesafe[servis]
        d_oz = np.linalg.norm(inanilan[servis] - x[:3])  # öz-konumlayan terminal
        d_bilen = np.linalg.norm(inanilan[servis] - p_u)  # gerçek konumunu bilen terminal (GNSS'li)
        artik = rho[servis] - (d_oz + x[3])
        saat_terimi = b + ortak_zaman - x[3]
        ozdeslik = abs((saat_terimi - artik) - (d_oz - d_gercek))
        konum_hatasi = np.linalg.norm(x[:3] - p_u)
        satirlar.append(
            [konum_hatasi, d_oz - d_gercek, d_bilen - d_gercek, saat_terimi, artik, ozdeslik]
        )
    s = np.array(satirlar)
    kok = np.sqrt(np.mean(s[:, :5] ** 2, axis=0))
    return kok, s[:, 5].max(), yakinsamayan


def main():
    print("H4 mekanizmasının tek seferlik denemesi (tez sonucu değildir)")
    print(f"K = {K} uydu, 550 km, tek an, yalnızca sözde-mesafe, gürültüsüz;")
    print(f"hata büyüklüğü {HATA:.0f} m")
    print(f"Her satır {N_KOSU} rastgele geometrinin karekök ortalamasıdır (RMS, metre).")
    print("Sütunlar: konum = konum hatası; öz = hesaplanan gecikmenin hatası, öz-konumlayan")
    print("terminal; bilen = aynı hata, konumunu bilen terminal; saat = b - b_kestirim;")
    print("artık = servis uydusunun uydurma artığı")
    print("Kabuller: servis uydusu en yakın uydudur; 4. durumdaki hata yönü her uydu için")
    print("rastgele bir yatay yöndür (gerçek yörünge-boyu yön değil); tek tohum.")
    en_buyuk = 0.0
    yakinsamayan = 0
    for maske in (20.0, 10.0):
        print()
        print(f"Yükseklik maskesi {maske:.0f}°")
        print(f"{'durum':44s} {'konum':>8s} {'öz':>8s} {'bilen':>8s} {'saat':>8s} {'artık':>8s}")
        for durum in DURUMLAR:
            kok, sapma, kalan = kos(durum, maske)
            en_buyuk = max(en_buyuk, sapma)
            yakinsamayan += kalan
            print(f"{durum:44s} " + " ".join(f"{v:8.2f}" for v in kok))
    print()
    print(f"Tanım özdeşliğinden en büyük sapma (bütün koşular): {en_buyuk:.1e} m")
    print(f"Yakınsamayan koşu sayısı (bütün koşular): {yakinsamayan}")


if __name__ == "__main__":
    main()
