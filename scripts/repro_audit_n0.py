"""Reproduce the deterministic audit numbers (N0: no ephemeris error) with the clean code.

Targets come from docs/thesis-audit/audit_evidence/audit_probe_log.txt (P1-P9) and
original_scripts_rerun_log.txt (E1). The conventions of the earlier code were not documented;
this script recovers them from the targets, lists every alternative it tried and writes
results/n0_reproduction.md. A target that does not match is reported, never tuned away.

Run from the repository root:  uv run python scripts/repro_audit_n0.py
"""

import platform
import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

import leoloc
from leoloc import legacy
from leoloc.constants import R_EARTH, C
from leoloc.fisher import (
    along_track_design,
    blind_covariance,
    equivalent_fim,
    fisher_information,
    jacobian,
    position_rms_bound,
    predict,
    rank_and_condition,
)
from leoloc.frames import elevation_deg
from leoloc.measurements import geometry
from leoloc.orbits import WalkerDelta, inertial_velocity, propagate_ecef

OUT = Path(__file__).resolve().parents[1] / "results" / "n0_reproduction.md"
OMEGA_IERS = 7.2921159e-5


@dataclass
class Row:
    code: str
    quantity: str
    target: str
    obtained: str
    tolerance: str
    ok: bool


ROWS: list[Row] = []


def check(code, quantity, target, obtained, tolerance, ok):
    ROWS.append(Row(code, quantity, str(target), str(obtained), tolerance, bool(ok)))


def same_text(value: float, fmt: str, target: str) -> bool:
    return format(value, fmt) == target


# --------------------------------------------------------------------------------------------
# Search for the undocumented conventions
# --------------------------------------------------------------------------------------------


def closest_satellite(walker, user, t, omega=None):
    """Index of the satellite with the smallest range over ``t`` (chunked over time)."""
    kwargs = {} if omega is None else {"omega_rad_s": omega}
    best_r = np.full(walker.n_sats, np.inf)
    for chunk in np.array_split(t, max(1, t.size // 600)):
        pos, _ = propagate_ecef(walker, chunk, **kwargs)
        best_r = np.minimum(best_r, np.linalg.norm(pos - user, axis=-1).min(axis=0))
    return int(np.argmin(best_r))


def pass_of(walker, k, user, omega=None):
    """Closest approach of satellite k on the 0.1 s grid of probe P2."""
    kwargs = {} if omega is None else {"omega_rad_s": omega}
    t = np.arange(0, 600, 0.1)
    pos, vel = propagate_ecef(walker, t, sats=np.array([k]), **kwargs)
    rng, _, rate = geometry(pos[:, 0], vel[:, 0], user)
    i = int(np.argmin(rng))
    return t[i], rng[i], rate[i]


def search_walker_and_earth():
    """F = 0..71, two index orders, two Earth models: which reproduce probe P2?"""
    user_wgs = legacy.user_pos()
    user_sph = (R_EARTH + legacy.H_M) * legacy.basis()[2]
    t = np.arange(0.0, 600.0, 1.0)
    s_per_plane, n_planes = legacy.WALKER.sats_per_plane, legacy.WALKER.n_planes
    found = []
    for f in range(n_planes):
        walker = WalkerDelta(n_planes, s_per_plane, f, 550e3, 53.0)
        for earth, user in (("WGS84", user_wgs), ("küre", user_sph)):
            k = closest_satellite(walker, user, t)
            plane, slot = divmod(k, s_per_plane)
            for order, index in (
                ("düzlem öncelikli", k),
                ("yuva öncelikli", slot * n_planes + plane),
            ):
                if index == 1563:
                    t_ca, r_ca, _ = pass_of(walker, k, user)
                    found.append((f, order, earth, t_ca, r_ca / 1e3))
    return found


def search_rotation_rate():
    rows = []
    k = 1563
    for name, omega in (("WGS84 7,292115e-5", None), ("IERS 7,2921159e-5", OMEGA_IERS)):
        t_ca, r_ca, rate = pass_of(legacy.WALKER, k, legacy.user_pos(), omega)
        rows.append((name, t_ca, r_ca / 1e3, rate))
    return rows


def search_mask_and_up():
    t = np.arange(0.0, 300.0, 1.0)
    pos, _ = propagate_ecef(legacy.WALKER, t)
    user = legacy.user_pos()
    diff = pos - user
    los = diff / np.linalg.norm(diff, axis=-1)[..., None]
    ups = {
        "elipsoit normali": legacy.basis()[2],
        "yer merkezli doğrultu": user / np.linalg.norm(user),
    }
    rows = []
    for up_name, up in ups.items():
        el = elevation_deg(los, up)
        for mask in (18.0, 19.0, 20.0, 21.0, 22.0, 25.0):
            counts = []
            for window in (10, 60, 300):
                vis = el[:window] > mask
                counts.append((int(vis.any(axis=0).sum()), int(vis.sum())))
            rows.append((up_name, mask, counts))
    return rows


# --------------------------------------------------------------------------------------------
# Reproduction targets
# --------------------------------------------------------------------------------------------


def p1():
    walker = legacy.WALKER
    t = np.array([0.0, 100.0, 200.0])
    pos, vel = propagate_ecef(walker, t)
    speed = np.linalg.norm(inertial_velocity(pos, vel), axis=-1) / 1e3
    expected = walker.speed_m_s / 1e3
    rel = np.abs(speed / 7.585088535158763 - 1).max()
    check(
        "P1",
        "Atalet hızı (min/max) [km/s]",
        "7,585088535158763",
        f"{speed.min():.15f} / {speed.max():.15f}",
        "bağıl 1e-12",
        rel < 1e-12 and abs(expected / 7.585088535158763 - 1) < 1e-12,
    )
    radius_err = np.abs(np.linalg.norm(pos, axis=-1) - walker.semi_major_axis_m).max()
    check("P1", "Yarıçap hatası [m]", "1,9e-9", f"{radius_err:.1e}", "< 1e-6", radius_err < 1e-6)
    h = 1e-3
    plus, _ = propagate_ecef(walker, t + h)
    minus, _ = propagate_ecef(walker, t - h)
    fd_err = np.abs((plus - minus) / (2 * h) - vel).max()
    check(
        "P1", "ECEF hızı ↔ merkezi fark [m/s]", "2,5e-6", f"{fd_err:.1e}", "< 1e-5", fd_err < 1e-5
    )
    pos, _ = propagate_ecef(walker, np.arange(0.0, 6000.0, 5.0))
    lat = np.degrees(np.arcsin(np.abs(pos[..., 2]).max() / walker.semi_major_axis_m))
    check("P1", "En büyük enlem [°]", "53,0", f"{lat:.3f}", "± 0,05", abs(lat - 53.0) < 0.05)


def p2():
    user = legacy.user_pos()
    t = np.arange(0, 600, 0.1)
    k = closest_satellite(legacy.WALKER, user, t)
    check("P2", "En yakın uydu (0,1 s ızgara)", "1563", f"{k}", "tam", k == 1563)
    t_ca, r_ca, rate = pass_of(legacy.WALKER, k, user)
    check(
        "P2",
        "En yakın geçiş anı [s]",
        "333,9",
        f"{t_ca:.1f}",
        "ızgara adımı",
        abs(t_ca - 333.9) < 1e-6,
    )
    check(
        "P2",
        "En yakın mesafe [km]",
        "558,4254327150205",
        f"{r_ca / 1e3:.13f}",
        "± 0,01 km",
        abs(r_ca / 1e3 - 558.4254327150205) < 0.01,
    )
    check(
        "P2",
        "Bu anda mesafe değişim hızı [m/s]",
        "1,9899211404781454",
        f"{rate:.13f}",
        "± 0,01 m/s",
        abs(rate - 1.9899211404781454) < 0.01,
    )


def p3():
    for use_pr in (False, True):
        obs = legacy.observations(30)
        x = legacy.true_state(use_pr)
        h = jacobian(obs, x, use_pr=use_pr, clock_model=legacy.CLOCK.model)
        h_fd = np.zeros_like(h)
        for j in range(x.size):
            step = np.zeros(x.size)
            step[j] = 1.0 if j < 3 else 1e-3
            plus = predict(obs, x + step, use_pr=use_pr, clock_model=legacy.CLOCK.model)
            minus = predict(obs, x - step, use_pr=use_pr, clock_model=legacy.CLOCK.model)
            h_fd[:, j] = (plus - minus) / (2 * step[j])
        err = np.abs(h - h_fd).max()
        target = "6,9e-8" if use_pr else "4,5e-10"
        label = "Doppler + gecikme" if use_pr else "Doppler"
        check("P3", f"Jacobian ↔ sonlu fark, {label}", target, f"{err:.1e}", "< 1e-6", err < 1e-6)


def e1():
    obs = legacy.observations(300)
    mean_visible = obs.n / 300
    check(
        "E1",
        "Ortalama görünür uydu (0–299 s)",
        "17,8",
        f"{mean_visible:.3f}",
        "yuvarlama",
        same_text(mean_visible, ".1f", "17.8"),
    )
    _, _, rate = geometry(obs.sat_pos, obs.sat_vel, legacy.user_pos())
    fd_max = np.abs(rate).max() * legacy.CARRIER_HZ / C / 1e3
    check(
        "E1",
        "En büyük mutlak Doppler kayması [kHz]",
        "238",
        f"{fd_max:.2f}",
        "yuvarlama",
        same_text(fd_max, ".0f", "238"),
    )


def p4():
    for aid, sigmas_target in (
        (False, (0.47971991852556417, 0.25462352167233976, 0.4366859470040012)),
        (True, (0.4797192992534783, 0.25462133285121746, 0.43627002884316135)),
    ):
        j = legacy.fim(30, use_pr=False, altitude_aid=aid)
        cov = np.linalg.inv(j)
        sig = np.array([np.sqrt(e @ cov[:3, :3] @ e) for e in legacy.basis()])
        label = "yükseklik yardımıyla" if aid else "yardımsız"
        cond = np.linalg.cond(j)
        check(
            "P4",
            f"Koşul sayısı, Doppler 30 s, {label}",
            "1,67e+05",
            f"{cond:.3e}",
            "%1",
            abs(cond / 1.67e5 - 1) < 0.01,
        )
        rel = np.abs(sig / np.array(sigmas_target) - 1).max()
        check(
            "P4",
            f"σ Doğu/Kuzey/Yukarı [m], {label}",
            " / ".join(f"{s:.4f}" for s in sigmas_target),
            " / ".join(f"{s:.4f}" for s in sig) + f" (bağıl fark {rel:.0e})",
            "%1",
            rel < 0.01,
        )
        if not aid:
            sd = np.sqrt(cov[3, 3])
            check(
                "P4",
                "σ saat kayması [m/s]",
                "0,0024",
                f"{sd:.5f}",
                "yuvarlama",
                same_text(sd, ".4f", "0.0024"),
            )


def p5():
    targets = {(False, 10): 1.171, (False, 60): 0.487, (True, 10): 0.793, (True, 60): 0.325}
    for (use_pr, window), target in targets.items():
        crb = position_rms_bound(
            np.linalg.inv(legacy.fim(window, use_pr=use_pr, altitude_aid=True))
        )
        label = "Doppler + gecikme" if use_pr else "Doppler"
        check(
            "P5",
            f"CRB {label}, {window} s [m]",
            f"{target:.3f}",
            f"{crb:.4f}",
            "%0,5",
            abs(crb / target - 1) < 0.005,
        )


P9_TARGETS = {
    (False, 10): (18, 174, 22, 22, "1.2e+10", "1.17", "93.9", "31.93"),
    (False, 60): (21, 1041, 25, 25, "4.3e+08", "0.49", "92.7", "3.65"),
    (False, 300): (38, 5354, 42, 42, "3.5e+08", "0.22", "45.8", "0.57"),
    (True, 10): (18, 348, 23, 23, "4.4e+06", "0.79", "50.5", "1.50"),
    (True, 60): (21, 2082, 26, 26, "6.6e+06", "0.33", "48.4", "0.56"),
    (True, 300): (38, 10708, 43, 43, "3.0e+07", "0.14", "28.2", "0.19"),
}


def p9():
    prior = 100.0
    for (use_pr, window), target in P9_TARGETS.items():
        obs = legacy.observations(window)
        h, w = legacy.design(obs, use_pr=use_pr, altitude_aid=False)
        d, sats = along_track_design(obs, legacy.WALKER, legacy.user_pos(), use_pr=use_pr)
        j = fisher_information(np.hstack([h, d]), w)
        rank, cond = rank_and_condition(j)
        nx = h.shape[1]
        no_eph = position_rms_bound(np.linalg.inv(fisher_information(h, w)))
        naive = position_rms_bound(blind_covariance(h, w, d, prior**2 * np.eye(sats.size)))
        j_e = equivalent_fim(j, nx, prior_information=np.eye(sats.size) / prior**2)
        bound = position_rms_bound(np.linalg.inv(j_e))
        got = (
            sats.size,
            h.shape[0],
            j.shape[0],
            rank,
            f"{cond:.1e}",
            f"{no_eph:.2f}",
            f"{naive:.1f}",
            f"{bound:.2f}",
        )
        label = f"{'Doppler + gecikme' if use_pr else 'Doppler'}, {window} s"
        check(
            "P9",
            f"Görünür uydu K ve ölçüm sayısı, {label}",
            f"{target[0]} / {target[1]}",
            f"{got[0]} / {got[1]}",
            "tam",
            got[:2] == target[:2],
        )
        check(
            "P9",
            f"Boyut, rank, koşul sayısı, {label}",
            f"{target[2]} / {target[3]} / {target[4]}",
            f"{got[2]} / {got[3]} / {got[4]}",
            "boyut ve rank tam; koşul 2 hane",
            got[2:5] == target[2:5],
        )
        check(
            "P9",
            f"CRB efemerissiz / kör kestirici öngörüsü / 100 m önselli sınır [m], {label}",
            f"{target[5]} / {target[6]} / {target[7]}",
            f"{got[5]} / {got[6]} / {got[7]}",
            "basılan hane",
            got[5:] == target[5:],
        )


# --------------------------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------------------------


def tr(x: str) -> str:
    """Turkish decimal comma and a short exponent (1.9e-09 -> 1,9e-9) for printed numbers."""
    return re.sub(r"e([+-])0*(\d)", r"e\1\2", x).replace(".", ",")


def report(walker_rows, omega_rows, mask_rows) -> str:
    n_ok = sum(r.ok for r in ROWS)
    lines = [
        "# N0 yeniden üretimi: denetim sayıları temiz kodla",
        "",
        f"Üretildi: {date.today().isoformat()} · `scripts/repro_audit_n0.py` · leoloc {leoloc.__version__} · "
        f"Python {platform.python_version()} · numpy {np.__version__}. Bu dosya betik tarafından yazılır; elle düzenlenmez.",
        "",
        "Hedefler: `docs/thesis-audit/audit_evidence/audit_probe_log.txt` (P1–P9) ve "
        "`original_scripts_rerun_log.txt` (E1). Kapsam N0'dır: efemeris hatası yok, yalnızca deterministik büyüklükler. "
        "P9 efemeris hatasını bilgi matrisine nuisance olarak katar ama gürültülü kestirim yapmaz.",
        "",
        f"**Sonuç: {n_ok}/{len(ROWS)} satır GEÇTİ, {len(ROWS) - n_ok} satır FARK.**",
        "",
        "## Geri çıkarılan kabuller",
        "",
        "Eski kodun bu kabulleri belgelerde yazılı değildi. Her biri aşağıdaki hedeflerden belirlendi; denenen alternatifler en altta.",
        "",
        "| Kabul | Değer | Belirleyen hedef |",
        "|---|---|---|",
        "| Walker faz parametresi ve uydu numaralandırması | F = 1; k = düzlem · 22 + yuva (düzlem öncelikli) | P2: en yakın uydu 1563, an 333,9 s, mesafe 558,4254 km |",
        "| Kullanıcı konumu | WGS84 elipsoidi (jeodezik enlem) | P2: küre modeli mesafeyi yaklaşık 9 km kısa verir |",
        "| Yerel düşey | Elipsoit normali | P4 (σ bileşenleri) ve P9 (görünürlük sayıları) |",
        "| Dünya dönüş hızı ve başlangıç açısı | ω_E = 7,292115e-5 rad/s (WGS84); t = 0'da açı 0 | P2: mesafe değişim hızı 1e-10 içinde |",
        "| Yükseklik maskesi | 20° (kesin büyük) | P9 ve E1: görünür uydu ve ölçüm sayıları |",
        "| Ölçüm gürültüsü | σ_f = 1 Hz (σ_ṙ = c/f_c · 1 Hz), σ_ρ = 3 m | P4, P5 (denetim belgelerinde de yazılı) |",
        "| Yükseklik yardımı | Yer merkezli yarıçap ‖p_u‖ için sözde ölçüm, σ = 10 m | P4 (yardımlı satır), P5 |",
        "| Saat | Sabit sapma 300 m, kayma 0,5 m/s (eski, tutarsız model; yalnızca yeniden üretim için) | P3, P9 (durum boyutu) |",
        "| Zaman ızgarası | t = 0, 1, …, W − 1 s | P9 ölçüm sayıları |",
        "",
        "## Yeniden üretim tablosu",
        "",
        "| Kod | Büyüklük | Hedef (denetim) | Elde edilen | Tolerans | Sonuç |",
        "|---|---|---|---|---|---|",
    ]
    for r in ROWS:
        lines.append(
            f"| {r.code} | {r.quantity} | {tr(r.target)} | {tr(r.obtained)} | {r.tolerance} | {'GEÇTİ' if r.ok else '**FARK**'} |"
        )
    lines += [
        "",
        "## Bu artışın dışında kalanlar",
        "",
        "- P5'in RMSE ve NEES sütunları, P6 (efemeris hatalı Monte Carlo), P7 (tutarlı saat modelinin etkisi) bir kestirici ve "
        "Monte Carlo gerektirir. Sonraki artışta yeniden üretilecek: #16 (Gauss-Newton, Monte Carlo, NEES) ve #13 (saat modeli).",
        "- E2–E6 tabloları: E2'nin CRB sütunu P5 ve P9 ile örtüşür; RMSE sütunları Monte Carlo'dur. E3–E6 konumlama dışıdır.",
        "",
        "## Kabul aramasının ayrıntısı",
        "",
        "### Walker fazı, numaralandırma ve yer modeli",
        "",
        "F = 0…71, iki numaralandırma ve iki yer modeli denendi (288 bileşim). En yakın uyduyu 1563 veren bileşimler:",
        "",
        "| F | Numaralandırma | Yer modeli | En yakın geçiş anı [s] | Mesafe [km] | P2 ile uyum |",
        "|---|---|---|---|---|---|",
    ]
    for f, order, earth, t_ca, r_ca in walker_rows:
        match = abs(t_ca - 333.9) < 1e-6 and abs(r_ca - 558.4254327150205) < 0.01
        lines.append(
            f"| {f} | {order} | {earth} | {tr(f'{t_ca:.1f}')} | {tr(f'{r_ca:.4f}')} | {'evet' if match else 'hayır'} |"
        )
    lines += [
        "",
        "### Dünya dönüş hızı",
        "",
        "| ω_E | En yakın geçiş anı [s] | Mesafe [km] | Mesafe değişim hızı [m/s] |",
        "|---|---|---|---|",
    ]
    for name, t_ca, r_ca, rate in omega_rows:
        lines.append(
            f"| {name} | {tr(f'{t_ca:.1f}')} | {tr(f'{r_ca:.13f}')} | {tr(f'{rate:.13f}')} |"
        )
    lines += [
        "| Hedef (P2) | 333,9 | 558,4254327150205 | 1,9899211404781454 |",
        "",
        "### Yükseklik maskesi ve yerel düşey",
        "",
        "Görünür uydu sayısı K ve ölçüm sayısı, pencere 10 / 60 / 300 s. Hedef: 18/174, 21/1041, 38/5354.",
        "",
        "| Yerel düşey | Maske [°] | 10 s | 60 s | 300 s | Uyum |",
        "|---|---|---|---|---|---|",
    ]
    target_counts = [(18, 174), (21, 1041), (38, 5354)]
    for up_name, mask, counts in mask_rows:
        cells = " | ".join(f"{k}/{n}" for k, n in counts)
        lines.append(
            f"| {up_name} | {mask:.0f} | {cells} | {'evet' if counts == target_counts else 'hayır'} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    walker_rows = search_walker_and_earth()
    omega_rows = search_rotation_rate()
    mask_rows = search_mask_and_up()
    for step in (p1, p2, p3, e1, p4, p5, p9):
        step()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(report(walker_rows, omega_rows, mask_rows), encoding="utf-8")
    n_fail = sum(not r.ok for r in ROWS)
    print(
        f"{len(ROWS) - n_fail}/{len(ROWS)} rows match; report written to {OUT.relative_to(OUT.parents[1])}"
    )
    for r in ROWS:
        if not r.ok:
            print(f"  MISMATCH {r.code} {r.quantity}: target {r.target}, obtained {r.obtained}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
