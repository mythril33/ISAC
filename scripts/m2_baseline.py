"""M2 baseline report: the estimator against its bounds, under the rules of DEC-14, DEC-22 and DEC-23.

Tables (docs/thesis-audit/DECISION_LOG.md):

A  The audit's Monte Carlo tables (P5, P6, P6b, P6c, P7) on the audit's own random streams. A line
   passes if it occurs character for character in audit_evidence/audit_probe_log.txt (DEC-22).
B  Finding F-15, information only: the audit's P5 row with delay (seed 10) continued to 4000 runs,
   twelve other seeds, and three other estimators on the audit's first 400 data sets (DEC-22).
C  Matched-model rows of the new baseline: consistent clock, no altitude aid, no orbit error
   (DEC-14, DEC-15, rows DEC-23).
D  Clock-model mismatch: constant-bias estimator on data with the consistent clock (DEC-22).
E  Ephemeris-blind estimator against the first-order mismatch covariance (DEC-14, DEC-22, DEC-23).

Rows run in parallel processes; every row has its own streams, so the numbers do not depend on
the number of processes or on the order of the rows.

Run from the repository root:
    uv run python scripts/m2_baseline.py            # full run, writes results/m2_baseline.md
    uv run python scripts/m2_baseline.py --smoke    # plumbing check: few runs, seed 1, no file
"""

import argparse
import math
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

import leoloc
from leoloc import legacy
from leoloc.estimation import gauss_newton, measurement_block, radius_block, stack
from leoloc.fisher import (
    along_track_design,
    blind_covariance,
    fisher_information,
    jacobian,
    measured,
    predict,
    weights,
)
from leoloc.fisher import true_state as fisher_true_state
from leoloc.measurements import Clock, ClockModel, Observations, add_noise, candidate_sats, simulate
from leoloc.montecarlo import consistency, judge, run_rng, sidak_level

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "m2_baseline.md"
AUDIT_LOG = ROOT / "docs" / "thesis-audit" / "audit_evidence" / "audit_probe_log.txt"

BASE_SEED = 20261210  # DEC-14
SMOKE_SEED = 1  # never used for a reported number
INIT_SIGMA_M = 10e3  # start point: truth + N(0, 10 km) per position axis, clock states zero (audit)
CLOCK = Clock(bias_m=300.0, drift_m_s=0.5, model=ClockModel.CONSISTENT)
T0_S = 0.0
N_SATS = legacy.WALKER.n_sats
UP = legacy.basis()[2]
USER = legacy.user_pos()
HREF = float(np.linalg.norm(USER))

RUNS_MATCHED, RUNS_BLIND, RUNS_MISMATCH = 4000, 2000, 4000  # DEC-14, DEC-22
BAND_MATCHED, BAND_BLIND = (0.95, 1.05), (0.90, 1.10)  # DEC-14
SIDAK_C, SIDAK_D = 18, 10  # DEC-22

# ----------------------------------------------------------------------------- scenario helpers


@dataclass(frozen=True)
class Scenario:
    window_s: int
    carrier_hz: float = legacy.CARRIER_HZ
    sigma_fd_hz: float = legacy.SIGMA_FD_HZ
    clock: Clock = CLOCK


_SATS: dict[int, np.ndarray] = {}


def sats_for(window_s: int) -> np.ndarray:
    if window_s not in _SATS:
        t = legacy.epochs(window_s)
        _SATS[window_s] = candidate_sats(legacy.WALKER, USER, UP, t, mask_deg=legacy.MASK_DEG)
    return _SATS[window_s]


def observe(sc: Scenario, along_track_m: np.ndarray | None = None) -> Observations:
    """Noise-free measurements of the scenario; the mask follows the believed orbits (DEC-16)."""
    return simulate(
        legacy.WALKER,
        USER,
        UP,
        legacy.epochs(sc.window_s),
        carrier_hz=sc.carrier_hz,
        mask_deg=legacy.MASK_DEG,
        sigma_fd_hz=sc.sigma_fd_hz,
        sigma_pr_m=legacy.SIGMA_PR_M,
        clock=sc.clock,
        along_track_m=along_track_m,
        sats=sats_for(sc.window_s),
    )


def solve(obs: Observations, x0: np.ndarray, *, use_pr: bool, model: ClockModel, aid: bool):
    block = measurement_block(obs, use_pr=use_pr, clock_model=model, t0_s=T0_S)
    problem = stack(block, radius_block(HREF, legacy.SIGMA_ALT_M)) if aid else block
    return gauss_newton(problem, x0)


def start_point(x_true: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    x0 = x_true.copy()
    x0[:3] += rng.normal(0.0, INIT_SIGMA_M, 3)
    x0[3:] = 0.0
    return x0


def information(obs: Observations, x: np.ndarray, *, use_pr: bool, model: ClockModel) -> tuple:
    h = jacobian(obs, x, use_pr=use_pr, clock_model=model, t0_s=T0_S)
    w = weights(obs, use_pr=use_pr)
    return h, w


def label(use_pr: bool) -> str:
    return "Doppler + gecikme" if use_pr else "Doppler"


# ----------------------------------------------------------------------------- table A


def audit_mc(window_s, runs, use_pr, eph_m, seed, sigma_fd_hz=1.0, carrier_hz=legacy.CARRIER_HZ):
    """The audit's `mc` (audit_leo2.py) on its own stream. Recovered draw order per run: one
    along-track draw for every satellite of the constellation, also when its sigma is zero; then
    all range-rate noise, all pseudorange noise; then the start point."""
    sc = Scenario(window_s, carrier_hz, sigma_fd_hz, legacy.CLOCK)
    rng = np.random.default_rng(seed)
    x_true = legacy.true_state(use_pr)
    base = observe(sc)
    h, w = legacy.design(base, use_pr=use_pr, altitude_aid=True)
    cov = np.linalg.inv(fisher_information(h, w))
    errors, nees = [], []
    for _ in range(runs):
        shift = rng.normal(0.0, eph_m, N_SATS)
        obs = add_noise(base if eph_m == 0.0 else observe(sc, shift), rng)
        x0 = start_point(x_true, rng)
        e = solve(obs, x0, use_pr=use_pr, model=ClockModel.LEGACY, aid=True).x - x_true
        errors.append(e[:3])
        nees.append(e @ np.linalg.solve(cov, e))
    errors = np.array(errors)
    rmse = math.sqrt(np.mean(np.sum(errors**2, axis=1)))
    return (
        rmse,
        math.sqrt(np.trace(cov[:3, :3])),
        float(np.mean(nees)),
        float(np.linalg.norm(errors.mean(axis=0))),
    )


def audit_p7(window_s, drift=0.5):
    clock = Clock(bias_m=300.0, drift_m_s=drift, model=ClockModel.LEGACY)
    base = observe(Scenario(window_s, clock=clock))
    x_true = np.r_[USER, drift, 300.0]
    rng = np.random.default_rng(5)
    as_is, consistent = [], []
    for _ in range(100):
        rng.normal(0.0, 0.0, N_SATS)
        obs = add_noise(base, rng)
        as_is.append(solve(obs, x_true.copy(), use_pr=True, model=ClockModel.LEGACY, aid=True).x)
        shifted = replace(obs, z_pr=obs.z_pr + drift * obs.t)
        consistent.append(
            solve(shifted, x_true.copy(), use_pr=True, model=ClockModel.LEGACY, aid=True).x
        )

    def rms(xs):
        return math.sqrt(np.mean([np.sum((x[:3] - USER) ** 2) for x in xs]))

    return (
        f"  W={window_s:3d}s drift={drift} m/s: RMSE sim-as-is={rms(as_is):.2f} m | "
        f"with consistent clock truth={rms(consistent):.2f} m"
    )


def table_a_part(part: str) -> list[str]:
    lines = []
    if part == "P5":
        for use_pr in (False, True):
            for w in (10, 60):
                r, b, n, mb = audit_mc(w, 400, use_pr, 0.0, 10)
                lines.append(
                    f"  use_pr={use_pr!s:5} W={w:3d}s RMSE={r:.3f} CRB={b:.3f} ratio={r / b:.3f} "
                    f"NEES={n:.2f} (dim {5 if use_pr else 4}) |bias|={mb:.3f}"
                )
    elif part == "P6":
        for use_pr in (False, True):
            for eph in (10.0, 100.0, 1000.0):
                row = []
                for w in (10, 60, 300):
                    if w == 300 and eph != 100.0:
                        row.append("   -  ")
                        continue
                    r, *_ = audit_mc(w, 300 if w < 300 else 120, use_pr, eph, 20)
                    row.append(f"{r:7.1f}")
                lines.append(
                    f"  use_pr={use_pr!s:5} eph={eph:6.0f} m  RMSE@10/60/300 s = " + " ".join(row)
                )
    elif part == "P6b":
        for sf in (1.0, 10.0, 100.0, 1000.0):
            r, *_ = audit_mc(60, 200, False, 100.0, 30, sigma_fd_hz=sf)
            r0, b0, *_ = audit_mc(60, 200, False, 0.0, 31, sigma_fd_hz=sf)
            lines.append(
                f"  sig_fd={sf:6.0f} Hz: RMSE eph100={r:8.1f} m | RMSE eph0={r0:8.2f} m (CRB {b0:.2f})"
            )
    elif part == "P6c":
        r, b, *_ = audit_mc(60, 200, False, 0.0, 40, carrier_hz=2e9)
        r1, *_ = audit_mc(60, 200, False, 100.0, 41, carrier_hz=2e9)
        lines.append(f"  eph0 RMSE={r:.2f} CRB={b:.2f}; eph100 RMSE={r1:.1f}")
    elif part == "P7":
        lines.extend(audit_p7(w) for w in (10, 60, 300))
    return lines


# ----------------------------------------------------------------------------- table B (F-15)


def audit_p5_runs(runs, seed):
    """Doppler + delay, 10 s, the audit's estimator and stream: errors and NEES per run, plus the
    data sets (noisy observations and start points) for the other estimators."""
    sc = Scenario(10, clock=legacy.CLOCK)
    rng = np.random.default_rng(seed)
    x_true = legacy.true_state(True)
    base = observe(sc)
    h, w = legacy.design(base, use_pr=True, altitude_aid=True)
    cov = np.linalg.inv(fisher_information(h, w))
    nees, sq, data = [], [], []
    for _ in range(runs):
        rng.normal(0.0, 0.0, N_SATS)
        obs = add_noise(base, rng)
        x0 = start_point(x_true, rng)
        e = solve(obs, x0, use_pr=True, model=ClockModel.LEGACY, aid=True).x - x_true
        nees.append(e @ np.linalg.solve(cov, e))
        sq.append(e[:3] @ e[:3])
        data.append((obs, x0))
    return np.array(nees), np.array(sq), math.sqrt(np.trace(cov[:3, :3])), data


def table_b_part(part):
    if part == "stream10":
        nees, sq, bound, _ = audit_p5_runs(4000, 10)
        return [
            (n, float(nees[:n].mean()), math.sqrt(sq[:n].mean()) / bound) for n in (400, 2000, 4000)
        ]
    if isinstance(part, int):
        nees, sq, bound, _ = audit_p5_runs(2000, part)
        return [(part, float(nees.mean()), math.sqrt(sq.mean()) / bound)]
    # part == "estimators": the audit's first 400 data sets under four estimators
    nees_audit, sq_audit, bound, data = audit_p5_runs(400, 10)
    x_true = legacy.true_state(True)
    base = observe(Scenario(10, clock=legacy.CLOCK))
    h_aid, w_aid = legacy.design(base, use_pr=True, altitude_aid=True)
    h_no, w_no = legacy.design(base, use_pr=True, altitude_aid=False)
    cov_aid = np.linalg.inv(fisher_information(h_aid, w_aid))
    cov_no = np.linalg.inv(fisher_information(h_no, w_no))

    rows = {
        "Denetimin kestiricisi (10 km uzaktan, irtifa satırı ile)": (nees_audit, sq_audit, cov_aid)
    }
    out = {
        "Gerçek değerden başlatılmış": [],
        "İrtifa satırı olmadan": [],
        "Tek doğrusal adım (gerçek değerde)": [],
    }
    for obs, x0 in data:
        x_a = solve(obs, x_true.copy(), use_pr=True, model=ClockModel.LEGACY, aid=True).x
        x_b = solve(obs, x0, use_pr=True, model=ClockModel.LEGACY, aid=False).x
        resid = measured(obs, use_pr=True) - predict(
            obs, x_true, use_pr=True, clock_model=ClockModel.LEGACY, t0_s=T0_S
        )
        resid = np.append(resid, 0.0)  # altitude row: the reference is the true radius
        x_c = x_true + cov_aid @ h_aid.T @ (w_aid * resid)
        for name, x, cov in (
            ("Gerçek değerden başlatılmış", x_a, cov_aid),
            ("İrtifa satırı olmadan", x_b, cov_no),
            ("Tek doğrusal adım (gerçek değerde)", x_c, cov_aid),
        ):
            e = x - x_true
            out[name].append((e @ np.linalg.solve(cov, e), e[:3] @ e[:3], cov))
    for name, vals in out.items():
        rows[name] = (np.array([v[0] for v in vals]), np.array([v[1] for v in vals]), vals[0][2])
    return [
        (name, float(n.mean()), math.sqrt(s.mean()) / math.sqrt(np.trace(c[:3, :3])))
        for name, (n, s, c) in rows.items()
    ]


# ----------------------------------------------------------------------------- tables C, D, E


@dataclass(frozen=True)
class RowSpec:
    table: str
    name: str
    use_pr: bool
    window_s: int
    runs: int
    eph_m: float = 0.0
    sigma_fd_hz: float = legacy.SIGMA_FD_HZ
    drift_m_s: float = 0.5
    seed: int = BASE_SEED
    extra: dict = field(default_factory=dict, compare=False)


def matched_row(spec: RowSpec):
    sc = Scenario(spec.window_s)
    x_true = fisher_true_state(USER, CLOCK, use_pr=spec.use_pr, t0_s=T0_S)
    base = observe(sc)
    h, w = information(base, x_true, use_pr=spec.use_pr, model=ClockModel.CONSISTENT)
    cov = np.linalg.inv(fisher_information(h, w))
    errors, ssr, dof, conv = [], [], [], []
    for i in range(spec.runs):
        obs = add_noise(base, run_rng(spec.seed, spec.name, "noise", i))
        x0 = start_point(x_true, run_rng(spec.seed, spec.name, "init", i))
        s = solve(obs, x0, use_pr=spec.use_pr, model=ClockModel.CONSISTENT, aid=False)
        errors.append(s.x - x_true)
        ssr.append(s.ssr)
        dof.append(s.n_residuals - x_true.size)
        conv.append(s.converged)
    c = consistency(
        np.array(errors), cov, ssr=np.array(ssr), dof=np.array(dof), converged=np.array(conv)
    )
    return spec, c, {"n_meas": base.n}


def mismatch_row(spec: RowSpec):
    clock = Clock(bias_m=300.0, drift_m_s=spec.drift_m_s, model=ClockModel.CONSISTENT)
    sc = Scenario(spec.window_s, clock=clock)
    x_true = np.r_[USER, spec.drift_m_s, 300.0]  # bias at t0 = 0
    base = observe(sc)
    model = ClockModel.LEGACY
    nf = solve(base, x_true.copy(), use_pr=True, model=model, aid=False)
    x_nf = nf.x
    h, w = information(base, x_nf, use_pr=True, model=model)
    cov = np.linalg.inv(fisher_information(h, w))
    # Closed-form first-order bias: the constant-bias model misses d (t - t0) in the pseudoranges.
    h0, w0 = information(base, x_true, use_pr=True, model=model)
    dz = np.concatenate([np.zeros(base.n), spec.drift_m_s * (base.t - T0_S)])
    first_order = np.linalg.solve(fisher_information(h0, w0), h0.T @ (w0 * dz))
    errors, conv = [], []
    for i in range(spec.runs):
        obs = add_noise(base, run_rng(spec.seed, spec.name, "noise", i))
        x0 = start_point(x_true, run_rng(spec.seed, spec.name, "init", i))
        s = solve(obs, x0, use_pr=True, model=model, aid=False)
        errors.append(s.x - x_nf)
        conv.append(s.converged)
    c = consistency(np.array(errors), cov, converged=np.array(conv))
    bias_nf = float(np.linalg.norm(x_nf[:3] - USER))
    bias_lin = float(np.linalg.norm(first_order[:3]))
    return spec, c, {"bias_nf": bias_nf, "bias_lin": bias_lin, "nf_converged": nf.converged}


def blind_row(spec: RowSpec):
    sc = Scenario(spec.window_s, sigma_fd_hz=spec.sigma_fd_hz)
    x_true = fisher_true_state(USER, CLOCK, use_pr=spec.use_pr, t0_s=T0_S)
    base = observe(sc)
    h, w = information(base, x_true, use_pr=spec.use_pr, model=ClockModel.CONSISTENT)
    design, sats = along_track_design(base, legacy.WALKER, USER, use_pr=spec.use_pr)
    cov = blind_covariance(h, w, design, spec.eph_m**2 * np.eye(sats.size))
    cov_matched = np.linalg.inv(fisher_information(h, w))
    errors, conv = [], []
    for i in range(spec.runs):
        shift = run_rng(spec.seed, spec.name, "orbit", i).normal(0.0, spec.eph_m, N_SATS)
        obs = add_noise(observe(sc, shift), run_rng(spec.seed, spec.name, "noise", i))
        x0 = start_point(x_true, run_rng(spec.seed, spec.name, "init", i))
        s = solve(obs, x0, use_pr=spec.use_pr, model=ClockModel.CONSISTENT, aid=False)
        errors.append(s.x - x_true)
        conv.append(s.converged)
    c = consistency(np.array(errors), cov, converged=np.array(conv))
    return spec, c, {"crb": math.sqrt(np.trace(cov_matched[:3, :3])), "k": sats.size}


def rows_c(runs: int, seed: int) -> list[RowSpec]:
    return [
        RowSpec("C", f"C/{'dd' if pr else 'd'}/{w}s", pr, w, runs, seed=seed)
        for pr in (False, True)
        for w in (10, 60, 300)
    ]


def rows_d(runs: int, seed: int) -> list[RowSpec]:
    cases = [(0.5, 10), (0.5, 60), (0.5, 300), (30.0, 300), (300.0, 300)]
    return [
        RowSpec("D", f"D/{d:g}mps/{w}s", True, w, runs, drift_m_s=d, seed=seed) for d, w in cases
    ]


def rows_e(runs: int, seed: int) -> list[RowSpec]:
    specs = []
    for pr in (False, True):
        for eph in (10.0, 100.0, 1000.0):
            for w in (10, 60, 300):
                if w == 300 and eph != 100.0:
                    continue
                name = f"E/{'dd' if pr else 'd'}/{eph:g}m/{w}s"
                specs.append(RowSpec("E", name, pr, w, runs, eph_m=eph, seed=seed))
    for sf in (10.0, 100.0, 1000.0):
        specs.append(
            RowSpec(
                "E",
                f"E/d/100m/60s/{sf:g}Hz",
                False,
                60,
                runs,
                eph_m=100.0,
                sigma_fd_hz=sf,
                seed=seed,
            )
        )
    return specs


def run_spec(spec: RowSpec):
    t = time.perf_counter()
    fn = {"C": matched_row, "D": mismatch_row, "E": blind_row}[spec.table]
    result = fn(spec)
    return (*result, time.perf_counter() - t)


# ----------------------------------------------------------------------------- report


def tr(x: float, fmt: str) -> str:
    return format(x, fmt).replace(".", ",")


def verdict_text(ok: bool | None) -> str:
    return "—" if ok is None else ("GEÇTİ" if ok else "KALDI")


def report_c(results) -> list[str]:
    level = sidak_level(SIDAK_C)
    out = [
        "## Tablo C — Eşleşen model (DEC-14, satırlar DEC-23)",
        "",
        f"Tutarlı saat (b0 = 300 m, d = 0,5 m/s, t0 = 0), irtifa yardımı yok, yörünge hatası yok. "
        f"Koşu başına başlangıç noktası: gerçek konum + N(0, 10 km), saat durumları sıfır. "
        f"Tutarlılık testleri Šidák düzeyinde ({SIDAK_C} test; her test için α = {tr(level, '.5f')}).",
        "",
        "| Satır | Ölçüm | N | Yakınsamayan | RMSE [m] | Sınır [m] | Oran (95 % GA) | SE öngörülen / deneysel | NEES (z) | SSR/dof (z) | Ort. hata p | Sonuç |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for spec, c, extra, _ in results:
        v = judge(c, band=BAND_MATCHED, n_tests=SIDAK_C)
        lo, hi = c.ratio_interval()
        out.append(
            f"| {label(spec.use_pr)}, {spec.window_s} s | {extra['n_meas']} | {c.n_runs} | {c.n_not_converged} "
            f"| {tr(c.rmse_m, '.4f')} | {tr(c.bound_m, '.4f')} | {tr(c.ratio, '.4f')} ({tr(lo, '.4f')}–{tr(hi, '.4f')}) "
            f"| {tr(c.ratio_se, '.4f')} / {tr(c.ratio_se_empirical, '.4f')} "
            f"| {tr(c.nees_mean, '.3f')} / {c.nees_dim} ({tr(c.nees_z, '+.2f')}) "
            f"| {tr(c.ssr_per_dof, '.4f')} ({tr(c.ssr_z, '+.2f')}) | {tr(c.bias_p, '.3f')} | {'GEÇTİ' if v.passed else 'KALDI'} |"
        )
    return out


def report_d(results) -> list[str]:
    level = sidak_level(SIDAK_D)
    out = [
        "## Tablo D — Saat modeli uyumsuzluğu (DEC-22)",
        "",
        "Veri tutarlı saatle (b(t) = b0 + d·t), kestirici sabit sapma modeliyle. Hatalar aynı kestiricinin "
        "gürültüsüz veriden verdiği kestirime göre merkezlenir ve o noktadaki sabit sapma modelinin ters Fisher "
        f"bilgisine karşı DEC-14'ün eşleşen satır kuralıyla değerlendirilir (artık testi yok; {SIDAK_D} test, "
        f"her biri α = {tr(level, '.5f')}). Birinci mertebe kapalı biçimli sapma bilgi içindir, eşiği yoktur.",
        "",
        "| Satır | N | Yakınsamayan | Sapma, gürültüsüz [m] | Sapma, birinci mertebe [m] | Bağıl fark | Merkezli RMSE [m] | Sınır [m] | Oran (95 % GA) | NEES (z) | Ort. hata p | Sonuç |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for spec, c, extra, _ in results:
        v = judge(c, band=BAND_MATCHED, n_tests=SIDAK_D)
        lo, hi = c.ratio_interval()
        rel = (extra["bias_lin"] - extra["bias_nf"]) / extra["bias_nf"]
        out.append(
            f"| d = {tr(spec.drift_m_s, 'g')} m/s, {spec.window_s} s | {c.n_runs} | {c.n_not_converged} "
            f"| {tr(extra['bias_nf'], '.4f')} | {tr(extra['bias_lin'], '.4f')} | {tr(100 * rel, '+.2f')} % "
            f"| {tr(c.rmse_m, '.4f')} | {tr(c.bound_m, '.4f')} | {tr(c.ratio, '.4f')} ({tr(lo, '.4f')}–{tr(hi, '.4f')}) "
            f"| {tr(c.nees_mean, '.3f')} / {c.nees_dim} ({tr(c.nees_z, '+.2f')}) | {tr(c.bias_p, '.3f')} "
            f"| {'GEÇTİ' if v.passed else 'KALDI'} |"
        )
    return out


def report_e(results) -> list[str]:
    out = [
        "## Tablo E — Efemerise kör kestirici (DEC-14, DEC-22, satırlar DEC-23)",
        "",
        "Her uydunun yörüngesi her koşuda N(0, σ_eph) büyüklüğünde, pencere boyunca sabit bir yörünge-boyu "
        "kaymasıyla bozulur; kestirici yayımlanan yörüngeye güvenir. Sınır birinci mertebe uyumsuzluk "
        "kovaryansıdır; bant 0,90–1,10. NEES ve ortalama hata testi yalnızca yazdırılır (DEC-14).",
        "",
        "| Satır | K | N | Yakınsamayan | RMSE [m] | Uyumsuzluk sınırı [m] | Oran (95 % GA) | SE öngörülen / deneysel | Efemerissiz CRB [m] | NEES (z) | Ort. hata p | Sonuç |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for spec, c, extra, _ in results:
        v = judge(c, band=BAND_BLIND, n_tests=1, matched=False)
        lo, hi = c.ratio_interval()
        out.append(
            f"| {label(spec.use_pr)}, {spec.window_s} s, σ_eph = {spec.eph_m:g} m, σ_f = {spec.sigma_fd_hz:g} Hz "
            f"| {extra['k']} | {c.n_runs} | {c.n_not_converged} | {tr(c.rmse_m, '.3f')} | {tr(c.bound_m, '.3f')} "
            f"| {tr(c.ratio, '.4f')} ({tr(lo, '.4f')}–{tr(hi, '.4f')}) | {tr(c.ratio_se, '.4f')} / {tr(c.ratio_se_empirical, '.4f')} "
            f"| {tr(extra['crb'], '.3f')} | {tr(c.nees_mean, '.2f')} / {c.nees_dim} ({tr(c.nees_z, '+.1f')}) "
            f"| {tr(c.bias_p, '.3f')} | {'GEÇTİ' if v.passed else 'KALDI'} |"
        )
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true", help="few runs on seed 1; writes no file")
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    args = ap.parse_args()

    seed = SMOKE_SEED if args.smoke else BASE_SEED
    n_m, n_b, n_d = (20, 20, 20) if args.smoke else (RUNS_MATCHED, RUNS_BLIND, RUNS_MISMATCH)
    specs = rows_c(n_m, seed) + rows_d(n_d, seed) + rows_e(n_b, seed)
    a_parts = ["P5", "P6", "P6b", "P6c", "P7"]
    b_parts = ["stream10", "estimators"] + ([] if args.smoke else list(range(11, 23)))
    if args.smoke:
        b_parts = ["estimators"]

    t_start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        fa = {p: pool.submit(table_a_part, p) for p in a_parts}
        fb = {p: pool.submit(table_b_part, p) for p in b_parts}
        fr = [pool.submit(run_spec, s) for s in specs]
        a_lines = [line for p in a_parts for line in fa[p].result()]
        b_res = {p: fb[p].result() for p in b_parts}
        results = [f.result() for f in fr]
    elapsed = time.perf_counter() - t_start

    audit_lines = set(AUDIT_LOG.read_text(encoding="utf-8").splitlines())
    a_ok = [line in audit_lines for line in a_lines]
    by_table = {t: [r for r in results if r[0].table == t] for t in "CDE"}
    c_pass = [judge(c, band=BAND_MATCHED, n_tests=SIDAK_C).passed for _, c, _, _ in by_table["C"]]
    d_pass = [judge(c, band=BAND_MATCHED, n_tests=SIDAK_D).passed for _, c, _, _ in by_table["D"]]
    e_pass = [
        judge(c, band=BAND_BLIND, n_tests=1, matched=False).passed for _, c, _, _ in by_table["E"]
    ]

    lines = [
        "# M2 baseline raporu: kestirici ve sınırları",
        "",
        f"`scripts/m2_baseline.py` · leoloc {leoloc.__version__} · Python {platform.python_version()} · "
        f"numpy {np.__version__} · temel tohum {seed} · süre {elapsed / 60:.1f} dk. "
        "Bu dosya betik tarafından yazılır; elle düzenlenmez.",
        "",
        "Kurallar: DEC-14 (kabul kuralı), DEC-15 (irtifa yardımı yok), DEC-16 (maske inanılan yörüngede), "
        "DEC-22 (A, B, D tabloları ve E'nin üç satırı), DEC-23 (C ve E'nin satır listesi).",
        "",
        f"**Özet:** A {sum(a_ok)}/{len(a_ok)} satır birebir · C {sum(c_pass)}/{len(c_pass)} · "
        f"D {sum(d_pass)}/{len(d_pass)} · E {sum(e_pass)}/{len(e_pass)} satır geçti. "
        "Kalan satırlar DEC-14'e göre eşik ve tohum değiştirilmeden incelenir.",
        "",
        "## Tablo A — Denetimin Monte Carlo tabloları, denetimin akışlarıyla (DEC-22)",
        "",
        "Geri çıkarılan çekiş sırası (koşu başına): takımyıldızın 1584 uydusunun tamamı için bir yörünge-boyu "
        "çekişi (σ = 0 olsa bile), sonra tüm mesafe hızı gürültüsü, tüm sözde mesafe gürültüsü, en son başlangıç "
        "noktası. Bu sıra olmadan P5'in ilk satırı RMSE = 1,212 verir (hedef 1,170).",
        "",
        "```",
        *[f"{'GEÇTİ' if ok else 'FARK '} {line}" for line, ok in zip(a_lines, a_ok, strict=True)],
        "```",
        "",
    ]
    if "stream10" in b_res or "estimators" in b_res:
        lines += [
            "## Tablo B — Bulgu F-15: Doppler + gecikme, 10 s satırının NEES fazlası (bilgi amaçlı)",
            "",
            "Denetimin kestiricisi ve senaryosu (sabit sapma, irtifa yardımı). Beklenen NEES 5, oran 1.",
            "",
            "| Akış | Koşu | Ortalama NEES | RMSE / CRB |",
            "|---|---|---|---|",
        ]
        for n, nees, ratio in b_res.get("stream10", []):
            lines.append(f"| tohum 10 (denetim) | {n} | {tr(nees, '.3f')} | {tr(ratio, '.4f')} |")
        for p in range(11, 23):
            for s, nees, ratio in b_res.get(p, []):
                lines.append(f"| tohum {s} | 2000 | {tr(nees, '.3f')} | {tr(ratio, '.4f')} |")
        lines += [
            "",
            "Denetimin ilk 400 veri kümesi, dört kestirici:",
            "",
            "| Kestirici | Ortalama NEES | RMSE / CRB |",
            "|---|---|---|",
        ]
        for name, nees, ratio in b_res.get("estimators", []):
            lines.append(f"| {name} | {tr(nees, '.3f')} | {tr(ratio, '.4f')} |")
        lines.append("")
    lines += (
        report_c(by_table["C"]) + [""] + report_d(by_table["D"]) + [""] + report_e(by_table["E"])
    )
    lines += ["", "## Satır süreleri", "", "| Satır | Süre [s] |", "|---|---|"]
    lines += [f"| {r[0].name} | {r[3]:.1f} |" for r in results]
    text = "\n".join(lines) + "\n"
    if args.smoke:
        print(text)
    else:
        OUT.write_text(text, encoding="utf-8")
        print(f"wrote {OUT.relative_to(ROOT)}")
    return 0 if all(a_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
