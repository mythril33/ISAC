"""Tek uydu, dört zaman dilimi: konum için eşdeğer Fisher bilgisinin koşul sayısı.

Emenonye, Dhillon ve Buehrer (IEEE TIT 2025) tek uydudan dört zaman diliminde 3B konumun
tanımlanabilir olduğunu, FIM'in pozitif tanımlılığına bakarak gösteriyor. Makalenin benzetiminde
uydunun hız yönü her zaman diliminde yeniden rastgele çekiliyor. Bu betik aynı soruyu gerçek bir
geçişte sorar: Walker 72x22/1, 550 km, 53 derece; ECEF, Dünya'nın dönüşü dahil. Bağlantı başına
sabit ofset (gecikmede zaman, Doppler'de frekans ofseti) Schur tümleyeniyle elenir; gürültü
birimdir, bu yüzden koşul sayısı ölçek bağımsızdır. Karşılaştırma için aynı ilk konum ve hızla
makaledeki gibi her dilimde yeni yön alan geometri de hesaplanır.

Çalıştırma:
    uv run python docs/literatur/tek_uydu_kosul.py > docs/literatur/tek_uydu_kosul_ciktisi.txt
"""

import numpy as np

from leoloc.frames import enu_basis, geodetic_to_ecef
from leoloc.measurements import geometry
from leoloc.orbits import WalkerDelta, propagate_ecef

WALKER = WalkerDelta(
    n_planes=72, sats_per_plane=22, phasing=1, altitude_m=550e3, inclination_deg=53.0
)
LAT, LON = 45.0, 10.0
USER = geodetic_to_ecef(LAT, LON, 0.0)
UP = enu_basis(LAT, LON)[2]


def efim_condition(g: np.ndarray) -> float:
    """Bir sabit ofset elendikten sonra 3B konum EFIM'inin koşul sayısı (birim gürültü).

    Ofseti elemek, türev matrisinden sütun ortalamasını çıkarmaktır: EFIM = Gcᵀ Gc. Koşul sayısı
    Gc'nin tekil değerlerinden (s1 / s3)² olarak alınır; normal denklemler kurulmaz. En küçük
    tekil değer yuvarlama düzeyindeyse EFIM sayısal olarak tekildir ve sonuç ``inf`` olur.
    """
    sv = np.linalg.svd(g - g.mean(axis=0), compute_uv=False)
    if sv[2] <= sv[0] * max(g.shape) * np.finfo(float).eps:
        return float("inf")
    return float((sv[0] / sv[2]) ** 2)


def show(cond: float) -> str:
    return "sayısal olarak tekil" if np.isinf(cond) else f"{cond:.1e}"


def gradients(sat_pos: np.ndarray, sat_vel: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mesafe ve mesafe değişim hızının kullanıcı konumuna göre türevleri, dilim başına."""
    rng, los, _ = geometry(sat_pos, sat_vel, USER)
    v_perp = sat_vel - np.sum(sat_vel * los, axis=-1)[:, None] * los
    return -los, -v_perp / rng[:, None]


def elevations(sat_pos: np.ndarray) -> np.ndarray:
    los = (sat_pos - USER) / np.linalg.norm(sat_pos - USER, axis=1)[:, None]
    return np.degrees(np.arcsin(np.clip(los @ UP, -1.0, 1.0)))


def main() -> None:
    t = np.arange(0.0, 6000.0, 2.0)
    pos, vel = propagate_ecef(WALKER, t)
    _, los, _ = geometry(pos, vel, USER)
    el = np.degrees(np.arcsin(np.clip(los @ UP, -1.0, 1.0)))
    k_t, k_s = np.unravel_index(np.argmax(el), el.shape)
    print(f"Kullanıcı {LAT} K, {LON} D. Uydu {k_s}.")
    print(f"En yüksek nokta t = {t[k_t]:.0f} s, {el[k_t, k_s]:.1f} derece.")
    rng = np.random.default_rng(7)
    for dt in (10.0, 80.0):
        ts = t[k_t] + dt * (np.arange(4) - 1.5)
        p, v = propagate_ecef(WALKER, ts, sats=np.array([k_s]))
        p, v = p[:, 0, :], v[:, 0, :]
        g_toa, g_dop = gradients(p, v)
        dirs = rng.normal(size=(4, 3))
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        speed = float(np.linalg.norm(v[0]))
        pa = np.array([p[0] + k * dt * speed * dirs[k] for k in range(4)])
        a_toa, a_dop = gradients(pa, speed * dirs)
        print(f"Dilim aralığı {dt:.0f} s; yükseklik açıları {np.round(elevations(p), 1)} derece")
        for name, g_t, g_d in (("gerçek geçiş", g_toa, g_dop), ("makaledeki gibi", a_toa, a_dop)):
            c_t, c_d = efim_condition(g_t), efim_condition(g_d)
            print(f"  {name:16s}: koşul sayısı gecikme {show(c_t)}, Doppler {show(c_d)}")
    print(
        "Not: tek bir geçiş (bu kullanıcı için en yüksek noktası en büyük olan) ve rastgele "
        "yönlerin tek bir çekilişi (tohum 7). Sayılar bir aralık tahmini değil, bu iki örneğin "
        "değerleridir."
    )


if __name__ == "__main__":
    main()
