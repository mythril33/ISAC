"""Reproduce the deterministic audit numbers (N0: no ephemeris error) with the clean code.

Targets come from docs/thesis-audit/audit_evidence/audit_probe_log.txt (P1-P9) and
original_scripts_rerun_log.txt (E1, E2). Some conventions of the earlier code are stated in the
audit documents and some are not; this script recovers the missing ones from the targets, lists
the alternatives it tried and writes results/n0_reproduction.md. A target that does not match is
reported, never tuned away.

Each row has a kind. "hedef": the pass criterion compares with the audit value, at the precision
the audit printed. "eşik": a physics check against a fixed threshold; the audit value is shown
for reference only, because round-off-level residuals are not expected to repeat digit for digit.

Run from the repository root:  uv run python scripts/repro_audit_n0.py
"""

import platform
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

import leoloc
from leoloc import legacy
from leoloc.constants import OMEGA_EARTH, R_EARTH, C
from leoloc.fisher import (
    along_track_design,
    blind_covariance,
    equivalent_fim,
    fisher_information,
    jacobian,
    position_rms_bound,
    predict,
    rank_and_condition,
    weights,
)
from leoloc.frames import elevation_deg
from leoloc.measurements import ClockModel, geometry
from leoloc.orbits import WalkerDelta, inertial_velocity, propagate_ecef

OUT = Path(__file__).resolve().parents[1] / "results" / "n0_reproduction.md"
# Alternatives for the Earth rotation rate: 2 pi over the mean sidereal day (86164.0905 s, rotation
# relative to the equinox) and over the stellar day (86164.098903691 s, inertial rotation).
OMEGA_SIDEREAL_DAY = 7.2921159e-5
OMEGA_STELLAR_DAY = 7.2921151467e-5
TARGET, THRESHOLD = "hedef", "eşik"


@dataclass
class Row:
    code: str
    quantity: str
    target: str
    obtained: str
    tolerance: str
    ok: bool
    kind: str


ROWS: list[Row] = []


def check(code, quantity, target, obtained, tolerance, ok, kind=TARGET):
    ROWS.append(Row(code, quantity, str(target), str(obtained), tolerance, bool(ok), kind))


def close(value: float, target: float, rtol: float) -> bool:
    return abs(value / target - 1.0) < rtol


def same_text(value: float, fmt: str, target: str) -> bool:
    return format(value, fmt) == target


# --------------------------------------------------------------------------------------------
# Search for the undocumented conventions
# --------------------------------------------------------------------------------------------


def closest_satellite(walker, user, t):
    """Index of the satellite with the smallest range over ``t`` (chunked over time)."""
    best_r = np.full(walker.n_sats, np.inf)
    for chunk in np.array_split(t, max(1, t.size // 600)):
        pos, _ = propagate_ecef(walker, chunk)
        best_r = np.minimum(best_r, np.linalg.norm(pos - user, axis=-1).min(axis=0))
    return int(np.argmin(best_r))


def pass_of(walker, k, user, omega=OMEGA_EARTH):
    """Closest approach of satellite k on the 0.1 s grid of probe P2."""
    t = np.arange(0, 600, 0.1)
    pos, vel = propagate_ecef(walker, t, sats=np.array([k]), omega_rad_s=omega)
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
    for name, omega in (
        ("WGS84: 7,292115e-5", OMEGA_EARTH),
        ("2π / yıldız günü (86164,0989 s): 7,2921151467e-5", OMEGA_STELLAR_DAY),
        ("2π / ortalama yıldız günü (86164,0905 s): 7,2921159e-5", OMEGA_SIDEREAL_DAY),
    ):
        t_ca, r_ca, rate = pass_of(legacy.WALKER, k, legacy.user_pos(), omega)
        rows.append((name, t_ca, r_ca / 1e3, rate))
    return rows


P4_AIDED = (0.4797192992534783, 0.25462133285121746, 0.43627002884316135)
P4_UNAIDED = (0.47971991852556417, 0.25462352167233976, 0.4366859470040012)


def enu_sigmas(h, w):
    cov = np.linalg.inv(fisher_information(h, w))
    return np.array([np.sqrt(e @ cov[:3, :3] @ e) for e in legacy.basis()]), np.sqrt(cov[3, 3])


def search_altitude_aid():
    """Which altitude pseudo-measurement reproduces the aided row of probe P4?"""
    obs = legacy.observations(30)
    h, w = legacy.design(obs, use_pr=False, altitude_aid=False)
    radial = legacy.user_pos() / np.linalg.norm(legacy.user_pos())
    rows = [("yardım yok", *enu_sigmas(h, w))]
    for name, direction, sigma in (
        ("yer merkezli yarıçap ‖p_u‖, σ = 10 m", radial, 10.0),
        ("elipsoit yüksekliği (yerel düşey doğrultusu), σ = 10 m", legacy.basis()[2], 10.0),
        ("yer merkezli yarıçap ‖p_u‖, σ = 5 m", radial, 5.0),
        ("yer merkezli yarıçap ‖p_u‖, σ = 20 m", radial, 20.0),
    ):
        row = np.r_[direction, 0.0]
        rows.append((name, *enu_sigmas(np.vstack([h, row]), np.append(w, 1.0 / sigma**2))))
    return [(name, sig, np.abs(sig / np.array(P4_AIDED) - 1).max()) for name, sig, _ in rows]


def search_clock_model():
    """Condition number of the P9 matrix with delay under the two clock models."""
    rows = []
    for model in (ClockModel.LEGACY, ClockModel.CONSISTENT):
        conds = []
        for window in (10, 60, 300):
            obs = legacy.observations(window)
            x = legacy.true_state(True)
            h = jacobian(obs, x, use_pr=True, clock_model=model, t0_s=legacy.T0_S)
            d, _ = along_track_design(obs, legacy.WALKER, legacy.user_pos(), use_pr=True)
            j = fisher_information(np.hstack([h, d]), weights(obs, use_pr=True))
            conds.append(f"{rank_and_condition(j)[1]:.1e}")
        rows.append((model, conds))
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
    el = elevation_deg(los, legacy.basis()[2])
    same_counts = int((el > 20.0).sum()) == int((el >= 20.0).sum())
    return rows, float(np.abs(el - 20.0).min()), same_counts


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
    check(
        "P1",
        "Yarıçap hatası [m]",
        "1,9e-9",
        f"{radius_err:.1e}",
        "< 1e-6",
        radius_err < 1e-6,
        THRESHOLD,
    )
    h = 1e-3
    plus, _ = propagate_ecef(walker, t + h)
    minus, _ = propagate_ecef(walker, t - h)
    fd_err = np.abs((plus - minus) / (2 * h) - vel).max()
    check(
        "P1",
        "ECEF hızı ↔ merkezi fark [m/s]",
        "2,5e-6",
        f"{fd_err:.1e}",
        "< 1e-5",
        fd_err < 1e-5,
        THRESHOLD,
    )
    pos, _ = propagate_ecef(walker, np.arange(0.0, 6000.0, 5.0))
    lat = np.degrees(np.arcsin(np.abs(pos[..., 2]).max() / walker.semi_major_axis_m))
    check("P1", "En büyük enlem [°]", "53,0", f"{lat:.10f}", "± 1e-9", abs(lat - 53.0) < 1e-9)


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
        "bağıl 1e-9",
        close(r_ca / 1e3, 558.4254327150205, 1e-9),
    )
    check(
        "P2",
        "Bu anda mesafe değişim hızı [m/s]",
        "1,9899211404781454",
        f"{rate:.13f}",
        "± 1e-6 m/s",
        abs(rate - 1.9899211404781454) < 1e-6,
    )
    pos, vel = propagate_ecef(legacy.WALKER, t, sats=np.array([k]))
    rng, _, rng_rate = geometry(pos[:, 0], vel[:, 0], user)
    i = int(np.argmin(rng))
    bound = abs(np.gradient(rng_rate, 0.1)[i]) * 0.1
    check(
        "P2",
        "Izgara adımında hız değişimi |r̈|·Δt [m/s]",
        "8,735443595294782",
        f"{bound:.13f}",
        "bağıl 1e-6",
        close(bound, 8.735443595294782, 1e-6),
    )
    fd_err = np.abs(np.gradient(rng, 0.1)[5:-5] - rng_rate[5:-5]).max()
    check(
        "P2",
        "Mesafe değişim hızı ↔ d(mesafe)/dt, en büyük fark [m/s]",
        "0,0015676314469601493",
        f"{fd_err:.16f}",
        "bağıl 1e-6",
        close(fd_err, 0.0015676314469601493, 1e-6),
    )


def p3():
    """Jacobian against central differences, with the altitude row the audit probe included."""
    for use_pr in (False, True):
        obs = legacy.observations(30)
        x = legacy.true_state(use_pr)
        h, _ = legacy.design(obs, use_pr=use_pr, altitude_aid=True)

        def model(state, use_pr=use_pr, obs=obs):
            z = predict(obs, state, use_pr=use_pr, clock_model=legacy.CLOCK.model, t0_s=legacy.T0_S)
            return np.append(z, np.linalg.norm(state[:3]))

        h_fd = np.zeros_like(h)
        for j in range(x.size):
            step = np.zeros(x.size)
            step[j] = 1.0 if j < 3 else 1e-3
            h_fd[:, j] = (model(x + step) - model(x - step)) / (2 * step[j])
        err = np.abs(h - h_fd).max(axis=1)
        blocks = [("Doppler satırları", err[: obs.n])]
        if use_pr:
            blocks.append(("gecikme satırları", err[obs.n : 2 * obs.n]))
        blocks.append(("yükseklik satırı", err[-1:]))
        detail = "; ".join(f"{name} {block.max():.1e}" for name, block in blocks)
        target = "6,9e-8" if use_pr else "4,5e-10"
        label = "Doppler + gecikme" if use_pr else "Doppler"
        check(
            "P3",
            f"Jacobian ↔ sonlu fark, {label} (yükseklik satırıyla)",
            target,
            f"{err.max():.1e} ({detail})",
            "< 1e-6",
            err.max() < 1e-6,
            THRESHOLD,
        )


def e1():
    obs = legacy.observations(300)
    mean_visible = obs.n / 300
    check(
        "E1",
        "Ortalama görünür uydu (0–299 s penceresi varsayıldı)",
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


E2_TARGETS = {False: "1.2 / 0.7 / 0.5 / 0.3 / 0.2", True: "0.8 / 0.5 / 0.3 / 0.2 / 0.1"}


def e2():
    for use_pr, target in E2_TARGETS.items():
        crb = [
            position_rms_bound(np.linalg.inv(legacy.fim(w, use_pr=use_pr, altitude_aid=True)))
            for w in (10, 30, 60, 120, 300)
        ]
        label = "Doppler + gecikme" if use_pr else "Doppler"
        check(
            "E2",
            f"CRB {label}, 10 / 30 / 60 / 120 / 300 s [m]",
            target,
            " / ".join(f"{c:.3f}" for c in crb),
            "basılan hane",
            " / ".join(f"{c:.1f}" for c in crb) == target,
        )


def p4():
    obs = legacy.observations(30)
    for aid, sigmas_target in ((False, P4_UNAIDED), (True, P4_AIDED)):
        h, w = legacy.design(obs, use_pr=False, altitude_aid=aid)
        sig, sd = enu_sigmas(h, w)
        label = "yükseklik yardımıyla" if aid else "yardımsız"
        cond = np.linalg.cond(fisher_information(h, w))
        check(
            "P4",
            f"Koşul sayısı, Doppler 30 s, {label}",
            "1,67e+05",
            f"{cond:.3e}",
            "basılan hane",
            same_text(cond, ".2e", "1.67e+05"),
        )
        rel = np.abs(sig / np.array(sigmas_target) - 1).max()
        check(
            "P4",
            f"σ Doğu/Kuzey/Yukarı [m], {label}",
            " / ".join(f"{t:.7f}" for t in sigmas_target),
            " / ".join(f"{v:.7f}" for v in sig) + f" (bağıl fark {rel:.0e})",
            "bağıl 1e-9",
            rel < 1e-9,
        )
        check(
            "P4",
            f"σ saat kayması [m/s], {label}",
            "0,0024",
            f"{sd:.5f}",
            "basılan hane",
            same_text(sd, ".4f", "0.0024"),
        )


def p5():
    targets = {(False, 10): "1.171", (False, 60): "0.487", (True, 10): "0.793", (True, 60): "0.325"}
    for (use_pr, window), target in targets.items():
        crb = position_rms_bound(
            np.linalg.inv(legacy.fim(window, use_pr=use_pr, altitude_aid=True))
        )
        label = "Doppler + gecikme" if use_pr else "Doppler"
        check(
            "P5",
            f"CRB {label}, {window} s, yükseklik yardımıyla [m]",
            target,
            f"{crb:.5f}",
            "basılan hane",
            same_text(crb, ".3f", target),
        )


P6_TARGETS = [
    ("P6b", 1.0, legacy.CARRIER_HZ, "0.49"),
    ("P6b", 10.0, legacy.CARRIER_HZ, "4.79"),
    ("P6b", 100.0, legacy.CARRIER_HZ, "38.87"),
    ("P6b", 1000.0, legacy.CARRIER_HZ, "376.91"),
    ("P6c", 1.0, 2e9, "2.74"),
]


def p6_crb():
    """The CRB columns of P6b and P6c (Doppler only, 60 s, with the altitude aid)."""
    for code, sigma_fd_hz, carrier_hz, target in P6_TARGETS:
        obs = legacy.observations(60, sigma_fd_hz=sigma_fd_hz, carrier_hz=carrier_hz)
        both = []
        for aid in (True, False):
            h, w = legacy.design(obs, use_pr=False, altitude_aid=aid)
            both.append(position_rms_bound(np.linalg.inv(fisher_information(h, w))))
        check(
            code,
            f"CRB Doppler 60 s, σ_f = {sigma_fd_hz:.0f} Hz, f_c = {tr(f'{carrier_hz / 1e9:g}')} GHz, "
            "yükseklik yardımıyla [m]",
            target,
            f"{both[0]:.3f} (yardımsız {both[1]:.3f})",
            "basılan hane",
            same_text(both[0], ".2f", target),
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


def report(walker_rows, omega_rows, mask_search, aid_rows, clock_rows) -> str:
    mask_rows, mask_margin, same_counts = mask_search
    n_ok = sum(r.ok for r in ROWS)
    targets = [r for r in ROWS if r.kind == TARGET]
    thresholds = [r for r in ROWS if r.kind == THRESHOLD]
    lines = [
        "# N0 yeniden üretimi: denetim sayıları temiz kodla",
        "",
        f"`scripts/repro_audit_n0.py` · leoloc {leoloc.__version__} · "
        f"Python {platform.python_version()} · numpy {np.__version__}. Bu dosya betik tarafından yazılır; elle düzenlenmez.",
        "",
        "Hedefler: `docs/thesis-audit/audit_evidence/audit_probe_log.txt` (P1–P9) ve "
        "`original_scripts_rerun_log.txt` (E1, E2). Kapsam N0'dır: efemeris hatası yok, yalnızca deterministik büyüklükler. "
        "P9 efemeris hatasını bilgi matrisine nuisance olarak katar ama gürültülü kestirim yapmaz.",
        "",
        f"**Sonuç: {n_ok}/{len(ROWS)} satır GEÇTİ, {len(ROWS) - n_ok} satır FARK.** "
        f"Hedef karşılaştırması: {sum(r.ok for r in targets)}/{len(targets)}. "
        f"Eşik denetimi: {sum(r.ok for r in thresholds)}/{len(thresholds)}.",
        "",
        "İki satır türü var:",
        "",
        "- **hedef**: geçme ölçütü denetimin yazdığı değerle karşılaştırır. Tolerans, denetimin o sayıyı yazdığı hassasiyettir: "
        "16 haneyle yazılan sayılarda bağıl 1e-9 ya da daha sıkı, yuvarlanmış sayılarda basılan hane.",
        "- **eşik**: sabit bir eşiğe karşı fizik denetimi. Denetimin değeri yalnızca bilgi için gösterilir; "
        "yuvarlama düzeyindeki bir artığın hane hane yinelenmesi beklenmez.",
        "",
        "## Eski kodun kabulleri",
        "",
        "### Denetim belgelerinde yazılı olan, hedeflerle doğrulanan kabuller",
        "",
        "| Kabul | Değer | Yazıldığı yer | Doğrulayan hedef |",
        "|---|---|---|---|",
        "| Ölçüm gürültüsü | σ_f = 1 Hz (σ_ṙ = c/f_c · 1 Hz), σ_ρ = 3 m | `MATHEMATICAL_MODEL_REVIEW.md` 2.5 | P4, P5 |",
        "| Yükseklik yardımı | Yer merkezli yarıçap ‖p_u‖ için sözde ölçüm, σ = 10 m | aynı belge, Bölüm 1 ve 2.7 | P4 yardımlı satırı (bağıl 1e-9); aşağıdaki alternatif tablosu |",
        "| Saat modeli | Sabit sapma ve ondan bağımsız kayma (eski, tutarsız model; yalnızca yeniden üretim için) | aynı belge, 2.3 | P9, Doppler + gecikme, 60 s ve 300 s koşul sayıları; aşağıdaki tablo |",
        "| Saat değerleri | Sapma 300 m, kayma 0,5 m/s | aynı belge, 2.3 | N0 hedefleriyle sınanamaz: Jacobian bu değerlere bağlı değil |",
        "| Dünya dönüş açısı | θ = ω_E · t; t = 0'da açı 0 | aynı belge, 2.1 | P2 |",
        "| Zaman ızgarası | t = 0, 1, …, W − 1 s | `audit_leo2.py`, `audit_leo3.py` | P9 ölçüm sayıları |",
        "",
        "### Hedeflerden geri çıkarılan kabuller",
        "",
        "Bunlar belgelerde yazılı değildi ya da yanlış yazılmıştı. Denenen alternatifler en altta.",
        "",
        "| Kabul | Değer | Belirleyen hedef |",
        "|---|---|---|",
        "| Walker faz parametresi ve uydu numaralandırması | F = 1; k = düzlem · 22 + yuva (düzlem öncelikli) | P2: en yakın uydu 1563, an 333,9 s, mesafe 558,4254 km |",
        "| Kullanıcı konumu | WGS84 elipsoidi (jeodezik enlem) | P2: küre modeli mesafeyi yaklaşık 9 km kısa verir |",
        "| Dünya dönüş hızının değeri | ω_E = 7,292115e-5 rad/s (WGS84) | P2: mesafe değişim hızı 1e-10 içinde |",
        '| Yerel düşey | Elipsoit normali. Denetim belgesi bunu "küresel doğrultu, 0,2°\'den küçük hata" diye anmıştı; '
        "jeodezik enlemdeki birim vektör elipsoit normalinin kendisidir, yaklaşıklık yoktur (DEC-18) | P4 (σ bileşenleri) ve P9 (60 s ve 300 s ölçüm sayıları) |",
        "| Yükseklik maskesi | 20° | P9 ve E1: görünür uydu ve ölçüm sayıları |",
        "",
        "Hedeflerin belirleyemediği iki şey:",
        "",
        f'- Maskenin "büyük" mü "büyük ya da eşit" mi olduğu. 300 s\'lik pencerede maskeye en yakın çift {tr(f"{mask_margin:.1e}")}° uzakta; '
        f'iki karşılaştırma {"aynı" if same_counts else "farklı"} sayıları veriyor. Kod "kesin büyük" kullanır; bu yeni kodun seçimidir.',
        "- E1'in penceresi. Özgün tanım depoda yok; 0–299 s varsayıldı. Bir ondalıkla yazılmış 17,8 ve 238 değerleri pencereyi tek başına belirlemez.",
        "",
        "## Yeniden üretim tablosu",
        "",
        "| Kod | Büyüklük | Denetimin değeri | Elde edilen | Tür | Tolerans | Sonuç |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in ROWS:
        lines.append(
            f"| {r.code} | {r.quantity} | {tr(r.target)} | {tr(r.obtained)} | {r.kind} | {r.tolerance} | {'GEÇTİ' if r.ok else '**FARK**'} |"
        )
    lines += [
        "",
        "P3 üzerine not: denetimin Doppler için yazdığı 4,5e-10 yükseklik satırının yuvarlama artığıdır; "
        "Doppler satırlarının kendi artığı 2,0e-10'dur. Her iki sayı da yuvarlama düzeyindedir.",
        "",
        "## Bu betiğin dışında kalanlar",
        "",
        "- P5'in RMSE ve NEES sütunları, P6, P6b ve P6c'nin RMSE sütunları ve P7 bir kestirici ve Monte Carlo gerektirir "
        "(#16 ve #13; `scripts/baseline_m2.py`).",
        "- E2'nin RMSE sütunları Monte Carlo'dur. E3–E6 konumlama dışıdır.",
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
        match = abs(t_ca - 333.9) < 1e-6 and close(r_ca, 558.4254327150205, 1e-9)
        lines.append(
            f"| {f} | {order} | {earth} | {tr(f'{t_ca:.1f}')} | {tr(f'{r_ca:.4f}')} | {'evet' if match else 'hayır'} |"
        )
    lines += [
        "",
        "### Dünya dönüş hızı",
        "",
        "| ω_E [rad/s] | En yakın geçiş anı [s] | Mesafe [km] | Mesafe değişim hızı [m/s] | P2 ile uyum (1e-6 m/s) |",
        "|---|---|---|---|---|",
    ]
    for name, t_ca, r_ca, rate in omega_rows:
        match = abs(rate - 1.9899211404781454) < 1e-6 and close(r_ca, 558.4254327150205, 1e-9)
        lines.append(
            f"| {name} | {tr(f'{t_ca:.1f}')} | {tr(f'{r_ca:.13f}')} | {tr(f'{rate:.13f}')} | {'evet' if match else 'hayır'} |"
        )
    lines += [
        "| Hedef (P2) | 333,9 | 558,4254327150205 | 1,9899211404781454 | |",
        "",
        "### Yükseklik yardımı",
        "",
        "Doppler, 30 s. Hedef (P4 yardımlı satırı): "
        + " / ".join(tr(f"{v:.7f}") for v in P4_AIDED)
        + " m.",
        "",
        "| Sözde ölçüm | σ Doğu / Kuzey / Yukarı [m] | Hedeften en büyük bağıl fark | Uyum (1e-9) |",
        "|---|---|---|---|",
    ]
    for name, sig, rel in aid_rows:
        cells = " / ".join(tr(f"{v:.7f}") for v in sig)
        lines.append(
            f"| {name} | {cells} | {tr(f'{rel:.1e}')} | {'evet' if rel < 1e-9 else 'hayır'} |"
        )
    lines += [
        "",
        "### Saat modeli",
        "",
        "P9 matrisinin koşul sayısı, Doppler + gecikme, pencere 10 / 60 / 300 s. Hedef: 4,4e+6 / 6,6e+6 / 3,0e+7.",
        "",
        "| Model | 10 s | 60 s | 300 s | Uyum |",
        "|---|---|---|---|---|",
    ]
    clock_target = ["4.4e+06", "6.6e+06", "3.0e+07"]
    names = {
        ClockModel.LEGACY: "sabit sapma, bağımsız kayma (eski)",
        ClockModel.CONSISTENT: "b(t) = b0 + d·(t − t0) (tutarlı)",
    }
    for model, conds in clock_rows:
        cells = " | ".join(tr(c) for c in conds)
        lines.append(
            f"| {names[model]} | {cells} | {'evet' if conds == clock_target else 'hayır'} |"
        )
    lines += [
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
    mask_search = search_mask_and_up()
    aid_rows = search_altitude_aid()
    clock_rows = search_clock_model()
    for step in (p1, p2, p3, e1, e2, p4, p5, p6_crb, p9):
        step()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        report(walker_rows, omega_rows, mask_search, aid_rows, clock_rows), encoding="utf-8"
    )
    n_fail = sum(not r.ok for r in ROWS)
    n_target = sum(r.kind == TARGET for r in ROWS)
    print(
        f"{len(ROWS) - n_fail}/{len(ROWS)} rows pass ({n_target} target comparisons, "
        f"{len(ROWS) - n_target} threshold checks); report written to {OUT.relative_to(OUT.parents[1])}"
    )
    for r in ROWS:
        if not r.ok:
            print(f"  MISMATCH {r.code} {r.quantity}: target {r.target}, obtained {r.obtained}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
