"""M2 baseline: estimator, Monte Carlo and clock model against their bounds.

Writes results/m2_baseline.md with five tables.

A. The audit's Monte Carlo tables (P5, P6, P6b, P6c, P7) on the audit's own random streams,
   compared line by line with docs/thesis-audit/audit_evidence/audit_probe_log.txt.
B. Finding F-15 (mean NEES 5.47 with five states): the same stream continued, other seeds, and
   other estimators on the same data. Information only.
C. The new baseline: consistent clock, no altitude aid, independent streams.
D. The constant-bias estimator on consistent-clock data (issue #13).
E. The estimator that ignores along-track orbit errors, against its first-order covariance.

Pass rules: DEC-14 and DEC-22 in docs/thesis-audit/DECISION_LOG.md. A row that fails is reported;
no threshold or seed is changed. The script exits with a non-zero code if any row fails.

Run from the repository root:  uv run python scripts/baseline_m2.py
"""

import difflib
import math
import multiprocessing
import os
import platform
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import NormalDist

import numpy as np

import leoloc
from leoloc import legacy
from leoloc.baseline import BASE_SEED, BIAS_M, DRIFT_M_S, T0_S, Kind, Row, RowResult, run
from leoloc.estimation import gauss_newton, measurement_block
from leoloc.fisher import fisher_information, position_rms_bound, true_state
from leoloc.measurements import Clock, ClockModel, simulate
from leoloc.montecarlo import chi2_z, judge, sidak_level, two_sided_z

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "m2_baseline.md"
AUDIT_LOG = ROOT / "docs" / "thesis-audit" / "audit_evidence" / "audit_probe_log.txt"

N_MATCHED, N_BLIND = 4000, 2000
BAND_MATCHED, BAND_BLIND = (0.95, 1.05), (0.90, 1.10)
F15_SEEDS = tuple(range(101, 113))
F15_RUNS_PER_SEED = 2000
F15_CONTINUED = 4000
P6B_SIGMAS = (1.0, 10.0, 100.0, 1000.0)
P6B_LINE = re.compile(
    r"sig_fd=\s*(?P<sigma>\d+) Hz: RMSE eph100=\s*(?P<rmse100>[\d.]+) m \| "
    r"RMSE eph0=\s*(?P<rmse0>[\d.]+) m \(CRB (?P<crb>[\d.]+)\)"
)
D_NOISE_CASES = ((1.0, 3.0), (10.0, 3.0), (1.0, 30.0))
"""(Doppler noise in Hz, pseudorange noise in m) for the note under table D."""
NORMAL = NormalDist()


def tr(x: str) -> str:
    """Turkish decimal comma and a short exponent (1.9e-09 -> 1,9e-9). For numbers and table
    cells only: every full stop in ``x`` becomes a comma."""
    return re.sub(r"e([+-])0*(\d)", r"e\1\2", x).replace(".", ",")


def num(x: float, fmt: str) -> str:
    return tr(format(x, fmt))


# --- Table A: the audit's Monte Carlo tables, in the audit's print format ----------------------


def a_p5(use_pr: bool, window_s: int) -> list[str]:
    a = legacy.audit_monte_carlo(window_s, 400, seed=10, use_pr=use_pr)
    r, b = a.rmse_m, float(a.bound_m.mean())
    return [
        f"  use_pr={use_pr!s:5} W={window_s:3d}s RMSE={r:.3f} CRB={b:.3f} ratio={r / b:.3f} "
        f"NEES={a.nees.mean():.2f} (dim {a.errors.shape[1]}) |bias|={a.bias_m:.3f}"
    ]


def a_p6(use_pr: bool, eph_m: float) -> list[str]:
    cells = []
    for window_s in (10, 60, 300):
        if window_s == 300 and eph_m != 100.0:
            cells.append("    -  ")
            continue
        n_runs = 300 if window_s < 300 else 120
        a = legacy.audit_monte_carlo(window_s, n_runs, seed=20, use_pr=use_pr, eph_m=eph_m)
        cells.append(f"{a.rmse_m:8.1f}")
    return [f"  use_pr={use_pr!s:5} eph={eph_m:6.0f} m  RMSE@10/60/300 s =" + "".join(cells)]


def a_p6b(sigma_fd_hz: float) -> list[str]:
    kw = {"use_pr": False, "sigma_fd_hz": sigma_fd_hz}
    with_error = legacy.audit_monte_carlo(60, 200, seed=30, eph_m=100.0, **kw)
    without = legacy.audit_monte_carlo(60, 200, seed=31, **kw)
    return [
        f"  sig_fd={sigma_fd_hz:6.0f} Hz: RMSE eph100={with_error.rmse_m:8.1f} m | "
        f"RMSE eph0={without.rmse_m:8.2f} m (CRB {without.bound_m.mean():.2f})"
    ]


def a_p6c() -> list[str]:
    kw = {"use_pr": False, "carrier_hz": 2e9}
    without = legacy.audit_monte_carlo(60, 200, seed=40, **kw)
    with_error = legacy.audit_monte_carlo(60, 200, seed=41, eph_m=100.0, **kw)
    return [
        f"  eph0 RMSE={without.rmse_m:.2f} CRB={without.bound_m.mean():.2f}; "
        f"eph100 RMSE={with_error.rmse_m:.1f}"
    ]


def a_p7(window_s: int) -> list[str]:
    as_is, consistent_truth = legacy.audit_clock_probe(window_s)
    return [
        f"  W={window_s:3d}s drift=0.5 m/s: RMSE sim-as-is={as_is:.2f} m | "
        f"with consistent clock truth={consistent_truth:.2f} m"
    ]


def table_a_tasks() -> list[tuple[str, object, tuple]]:
    tasks = [("P5", a_p5, (use_pr, w)) for use_pr in (False, True) for w in (10, 60)]
    tasks += [
        ("P6", a_p6, (use_pr, eph)) for use_pr in (False, True) for eph in (10.0, 100.0, 1000.0)
    ]
    tasks += [("P6b", a_p6b, (sigma,)) for sigma in P6B_SIGMAS]
    tasks += [("P6c", a_p6c, ())]
    tasks += [("P7", a_p7, (w,)) for w in (10, 60, 300)]
    return tasks


# --- Table B: finding F-15 ------------------------------------------------------------------


def b_continued() -> np.ndarray:
    """NEES of the audit's row (Doppler and delay, 10 s) with its stream continued."""
    return legacy.audit_monte_carlo(10, F15_CONTINUED, seed=10, use_pr=True).nees


def b_other_seed(seed: int) -> float:
    a = legacy.audit_monte_carlo(10, F15_RUNS_PER_SEED, seed=seed, use_pr=True)
    return float(a.nees.mean())


def b_same_data() -> dict[str, float]:
    """Mean NEES of four estimators on the first 400 data sets of the audit's stream."""
    rng = np.random.default_rng(10)
    truth = legacy.true_state(use_pr=True)
    nees: dict[str, list[float]] = {"audit": [], "truth_start": [], "linear": [], "no_aid": []}
    for _ in range(400):
        obs, x0 = legacy.audit_run(10, rng, use_pr=True)
        aided = legacy.audit_problem(obs, use_pr=True)
        r, a = aided(truth)
        info = a.T @ a
        plain = measurement_block(
            obs, use_pr=True, clock_model=legacy.CLOCK.model, t0_s=legacy.T0_S
        )
        _, a_plain = plain(truth)
        estimates = {
            "audit": (gauss_newton(aided, x0, tol=legacy.AUDIT_TOL).x, info),
            "truth_start": (gauss_newton(aided, truth, tol=legacy.AUDIT_TOL).x, info),
            "linear": (truth - np.linalg.solve(info, a.T @ r), info),
            "no_aid": (gauss_newton(plain, x0, tol=legacy.AUDIT_TOL).x, a_plain.T @ a_plain),
        }
        for name, (x, information) in estimates.items():
            e = x - truth
            nees[name].append(float(e @ information @ e))
    return {name: float(np.mean(values)) for name, values in nees.items()}


def f15_expected_nees() -> float:
    """Expected NEES of the audit's aided estimator (Doppler and delay, 10 s).

    The altitude row has no noise of its own in the data, so the error covariance is
    P_aided J P_aided with J the information of the measurements alone, and the expected NEES is
    trace(J P_aided): a little below the number of states.
    """
    obs = legacy.observations(10)
    h, w = legacy.design(obs, use_pr=True, altitude_aid=False)
    h_aided, w_aided = legacy.design(obs, use_pr=True, altitude_aid=True)
    aided_cov = np.linalg.inv(fisher_information(h_aided, w_aided))
    return float(np.trace(fisher_information(h, w) @ aided_cov))


# --- Tables C, D, E: rows of the new baseline --------------------------------------------------


def name_of(use_pr: bool) -> str:
    return "Doppler + gecikme" if use_pr else "Doppler"


def rows_c() -> list[Row]:
    return [
        Row(f"C/{'pr' if use_pr else 'rr'}/{w}", Kind.MATCHED, w, use_pr, N_MATCHED)
        for use_pr in (False, True)
        for w in (10, 60, 300)
    ]


def rows_d() -> list[Row]:
    cases = [(0.5, 10), (0.5, 60), (0.5, 300), (30.0, 300), (300.0, 300)]
    return [
        Row(f"D/{drift:g}/{w}", Kind.MISMATCH, w, True, N_MATCHED, drift_m_s=drift)
        for drift, w in cases
    ]


def rows_e() -> list[Row]:
    rows = []
    for use_pr in (False, True):
        tag = "pr" if use_pr else "rr"
        for eph in (10.0, 100.0, 1000.0):
            for w in (10, 60, 300):
                if w == 300 and eph != 100.0:
                    continue
                rows.append(Row(f"E/{tag}/{eph:g}/{w}", Kind.BLIND, w, use_pr, N_BLIND, eph_m=eph))
    return rows


def rows_e_noise() -> list[Row]:
    return [
        Row(f"E/rr/100/60/fd{s:g}", Kind.BLIND, 60, False, N_BLIND, eph_m=100.0, sigma_fd_hz=s)
        for s in P6B_SIGMAS[1:]
    ]


def p6b_bounds() -> list[tuple[float, float, float]]:
    """(Doppler noise, bound without the altitude aid, bound with it) for Doppler only, 60 s."""
    out = []
    for sigma in P6B_SIGMAS:
        obs = legacy.observations(60, sigma_fd_hz=sigma)
        bounds = []
        for aid in (False, True):
            h, w = legacy.design(obs, use_pr=False, altitude_aid=aid)
            bounds.append(position_rms_bound(np.linalg.inv(fisher_information(h, w))))
        out.append((sigma, bounds[0], bounds[1]))
    return out


def d_noise_dependence() -> list[tuple[float, float, float]]:
    """(Doppler noise, pseudorange noise, position bias) of the constant-bias estimator on
    noise-free consistent-clock data: 300 s, drift 0.5 m/s. The bias depends on the two noise
    values through the weights only."""
    user = legacy.user_pos()
    clock = Clock(bias_m=BIAS_M, drift_m_s=DRIFT_M_S, t0_s=T0_S, model=ClockModel.CONSISTENT)
    truth = true_state(user, clock, use_pr=True, t0_s=T0_S)
    out = []
    for sigma_fd, sigma_pr in D_NOISE_CASES:
        obs = simulate(
            legacy.WALKER,
            user,
            legacy.basis()[2],
            legacy.epochs(300),
            carrier_hz=legacy.CARRIER_HZ,
            mask_deg=legacy.MASK_DEG,
            sigma_fd_hz=sigma_fd,
            sigma_pr_m=sigma_pr,
            clock=clock,
            sats=legacy.candidates(300),
        )
        block = measurement_block(obs, use_pr=True, clock_model=ClockModel.LEGACY, t0_s=T0_S)
        sol = gauss_newton(block, truth)
        if not sol.converged:
            raise RuntimeError(f"noise-free solve ended as {sol.status}")
        out.append((sigma_fd, sigma_pr, float(np.linalg.norm(sol.x[:3] - user))))
    return out


# --- Report ----------------------------------------------------------------------------------


def code_cell(line: str) -> str:
    """A log line as a code span inside a table cell (a bare | would end the cell)."""
    return "`" + line.strip().replace("|", "\\|") + "`"


def mark(ok: bool) -> str:
    return "GEÇTİ" if ok else "KALDI"


def interval(r: RowResult) -> str:
    low, high = r.stats.ratio_interval()
    return tr(f"{r.stats.ratio:.3f} [{low:.3f}; {high:.3f}]")


def se_pair(r: RowResult) -> str:
    return f"{r.stats.ratio_se:.4f} / {r.stats.ratio_se_empirical:.4f}"


def band(limits: tuple[float, float]) -> str:
    return f"{num(limits[0], '.2f')}–{num(limits[1], '.2f')}"


def p_text(p: float) -> str:
    return tr(f"{p:.2f}" if p >= 0.01 else f"{p:.1e}")


def report(a_lines, audit_lines, b, c, d, e, e_noise, bounds, d_noise) -> tuple[str, bool]:
    out: list[str] = []
    add = out.append
    all_ok = True

    add("# M2 baseline: kestirici, Monte Carlo ve saat modeli")
    add("")
    add(
        f"`scripts/baseline_m2.py` · leoloc {leoloc.__version__} · Python {platform.python_version()} · "
        f"numpy {np.__version__}. Bu dosya betik tarafından yazılır; elle düzenlenmez."
    )
    add("")
    add(
        "Geçme kuralları `docs/thesis-audit/DECISION_LOG.md` içindedir (DEC-14 ve DEC-22). Sıra şöyleydi: "
        "DEC-14, yeni baseline'ın (C ve E tabloları) hiçbir sonucu üretilmeden önce yazıldı; ondan önce yalnızca "
        "başka tohumlarla, bellekte prototip koşuları yapılmıştı. DEC-22, bu betiğin ilk koşusundan ve D "
        "tablosunun herhangi bir Monte Carlo koşusundan önce yazıldı; o sırada D için yalnızca 0,5 m/s ve 300 s "
        "gürültüsüz yanlılığı (3,268 m) biliniyordu. A tablosunun hedef satırları ise denetim kaydında zaten "
        f"duruyordu. Yeni satırların taban tohumu {BASE_SEED}; her satırın ve her koşunun kendi bağımsız akışı "
        "var. Kalan bir satır için eşik ya da tohum değiştirilmez."
    )
    add("")
    add(
        "Senaryo önceki simülasyonun senaryosudur (Walker 72×22, 550 km, 53°; Ankara; 11,325 GHz; maske 20°; "
        "aksi yazılmadıkça 1 Hz Doppler ve 3 m gecikme gürültüsü). Bu gürültü değerleri kaynaklı değildir "
        "(DEC-17): tablolar kestiriciyi kendi sınırına karşı sınar, başarım sonucu değildir."
    )
    add("")
    add(
        "Terimler. *Pencere*: gözlem süresi; ölçümler t = 0'dan başlar ve saniyede birdir. *Çift*: bir anda bir "
        "uydunun ölçümü, (an, uydu) çifti. *RMSE*: konum hatasının karekök ortalama karesi (üç boyut). *Sınır* "
        "ya da *CRB*: Cramér-Rao sınırı; konum için kovaryansın konum bloğunun izinin karekökü. *NEES*: "
        "normalize edilmiş kestirim hatası karesi eᵀP⁻¹e; beklenen değeri durum sayısıdır. *SSR/sd*: ağırlıklı "
        "artık kareleri toplamı bölü serbestlik derecesi; beklenen değeri 1'dir. *MC*: Monte Carlo. *se*: "
        "standart hata. *z*: istatistiğin, beklenen değerinden standart sapma cinsinden uzaklığı. *Yanlılık*: "
        "kestiricinin ortalama hatası (bias); saatin *sapması* (b) ile karıştırılmamalıdır."
    )
    add("")
    summary_at = len(out)

    # ---- A
    found = [(code, line, line.rstrip() in audit_lines) for code, line in a_lines]
    n_ok = sum(ok for _, _, ok in found)
    n_numbers = sum(
        len(re.findall(r"\d+\.\d+", line.replace("drift=0.5 m/s", "")))
        for _, line, ok in found
        if ok
    )
    all_ok &= n_ok == len(found)
    add("## A. Denetimin Monte Carlo tabloları, denetimin kendi akışlarıyla")
    add("")
    add(
        "Her satır denetim betiklerinin yazdırma biçimiyle yeniden üretilir ve "
        "`audit_evidence/audit_probe_log.txt` içinde harfi harfine (satır sonu boşlukları dışında) aranır. "
        "Bunun için önceki kodun kabulleri gerekir: tablo hücresi başına tek sıralı rastgele akış, koşu içinde "
        "sabit çekiliş sırası (1584 uydunun yörünge-boyu hatası, Doppler gürültüsü, gecikme gürültüsü, başlangıç "
        "tahmini), inanılan geometriye uygulanan maske, yükseklik yardımı ve eski saat modeli "
        "(`src/leoloc/legacy.py`)."
    )
    add("")
    add(
        f"**{n_ok}/{len(found)} satır kayıtta harfi harfine bulundu** (bulunan satırlarda {n_numbers} sayı)."
    )
    add("")
    add("| Tablo | Yeniden üretilen satır | Kayıtta |")
    add("|---|---|---|")
    for code, line, ok in found:
        cell = code_cell(line)
        if not ok:
            near = difflib.get_close_matches(line.rstrip(), sorted(audit_lines), n=1)
            cell += f"<br>kayıttaki en yakın satır: {code_cell(near[0]) if near else '—'}"
        add(f"| {code} | {cell} | {'var' if ok else 'YOK'} |")
    add("")
    add(
        "Tohumlar: P5 10; P6 20; P6b 30 (100 m) ve 31 (0 m); P6c 40 ve 41; P7 5. Koşu sayıları: P5 400; "
        "P6 300 (300 s'de 120); P6b ve P6c 200; P7 100. P7 gerçek değerden başlatılır ve ikinci sütunda aynı "
        "çekilişlerin sözde-mesafelerine d·t eklenir."
    )
    add("")

    # The verdicts of table C are needed for the reading of table B.
    n_tests_c = 3 * len(c)
    verdicts_c = [judge(r.stats, band=BAND_MATCHED, n_tests=n_tests_c) for r in c]

    # ---- B
    nees = b["continued"]
    blocks = [float(nees[i : i + 400].mean()) for i in range(0, nees.size, 400)]
    others = b["others"]
    same = b["same_data"]
    expected = b["expected"]
    dim = 5

    def part(first: int, last: int) -> tuple[float, float]:
        """Mean NEES and z of runs first..last (counted from one) of the continued stream."""
        x = nees[first - 1 : last]
        return float(x.mean()), chi2_z(float(x.sum()), x.size * dim)

    z400 = part(1, 400)[1]
    p400 = 2 * NORMAL.cdf(-abs(z400))
    pooled = float(np.mean(others))
    n_pooled = len(others) * F15_RUNS_PER_SEED
    z_pooled = chi2_z(pooled * n_pooled, n_pooled * dim)
    half = two_sided_z(0.05) * math.sqrt(2 * dim / F15_RUNS_PER_SEED)
    outside = sum(abs(x - dim) > half for x in others)
    add("## B. Bulgu F-15: ortalama NEES 5,47 (beş durum, 400 koşu)")
    add("")
    add(
        "Bilgi tablosu; geçme ölçütü yok (DEC-22). Satır: Doppler + gecikme, 10 s, denetimin kestiricisi "
        "(yükseklik yardımlı). z değerleri beklenen değer 5 alınarak hesaplanır. Yükseklik yardımının referansı "
        f"gürültüsüz olduğu için bu kestiricinin beklenen değeri tam 5 değil, {num(expected, '.3f')}'dır; fark "
        f"en büyük örnekte ({n_pooled} koşu) "
        f"{num((dim - expected) / math.sqrt(2 * dim / n_pooled), '.1f')} standart sapmadır."
    )
    add("")
    add("| Sınama | Ortalama NEES | z |")
    add("|---|---|---|")
    add(tr(f"| Denetimin akışı (tohum 10), koşu 1–400 | {part(1, 400)[0]:.2f} | {z400:+.2f} |"))
    add(
        f"| Aynı akışın devamı, 400'lük bloklar | {tr(' / '.join(f'{x:.2f}' for x in blocks))} | — |"
    )
    for first, last in ((1, 1200), (401, nees.size), (1201, nees.size), (1, nees.size)):
        mean, z = part(first, last)
        add(tr(f"| Aynı akış, koşu {first}–{last} | {mean:.3f} | {z:+.2f} |"))
    add(
        tr(
            f"| Başka {len(others)} tohum ({F15_SEEDS[0]}–{F15_SEEDS[-1]}), her biri {F15_RUNS_PER_SEED} koşu: "
            f"ortalama (en az; en çok) | {pooled:.3f} ({min(others):.3f}; {max(others):.3f}) | {z_pooled:+.2f} |"
        )
    )
    add("")
    add(
        f"Tek bir tohumda {F15_RUNS_PER_SEED} koşu için %95 aralığı 5 ± {num(half, '.3f')}. "
        f"{len(others)} tohumun {outside} tanesi bu aralığın dışında. "
        f"İlk 400 koşunun z değeri iki yanlı {num(p400, '.4f')} olasılığa karşılık gelir. Denetim dört P5 "
        "satırı yazdırdı ve F-15 bunlardan biridir; dört satırın en az birinde bu büyüklükte bir sapmanın "
        f"olasılığı en çok {num(min(1.0, 4 * p400), '.3f')} (Bonferroni üst sınırı; dört satır aynı tohumu "
        "paylaşır). "
        "1–1200 ve 1201–4000 gibi aralıkların sınırları sonuca bakılarak seçildi; onların z değerleri bir sınama "
        "değil, fazlalığın akışın neresinde olduğunun betimlemesidir."
    )
    add("")
    add("Aynı 400 veri kümesinde (tohum 10) başka kestiriciler:")
    add("")
    add("| Kestirici | Ortalama NEES |")
    add("|---|---|")
    add(tr(f"| Denetimin kestiricisi (10 km'lik başlangıç hatası) | {same['audit']:.3f} |"))
    add(tr(f"| Aynı kestirici, gerçek değerden başlatılmış | {same['truth_start']:.3f} |"))
    add(tr(f"| Gerçek değer çevresinde tek doğrusal adım (yineleme yok) | {same['linear']:.3f} |"))
    add(tr(f"| Yükseklik yardımı olmadan (kendi kovaryansıyla) | {same['no_aid']:.3f} |"))
    add("")
    spread = max(same.values()) - min(same.values())
    first, rest = part(1, 1200), part(1201, nees.size)
    conditions = {
        "aynı veride dört kestirici aynı değeri veriyor (fark 0,02'den küçük)": spread < 0.02,
        f"başka {len(others)} tohumun en çok biri %95 aralığının dışında": outside <= 1,
        "başka tohumların toplu z değeri %95 düzeyinin içinde": abs(z_pooled) < two_sided_z(0.05),
        "C tablosunun bütün satırları NEES sınamasını geçiyor": all(v.nees_ok for v in verdicts_c),
    }
    if all(conditions.values()):
        add(
            f"Okuma: aynı veri kümelerinde dört kestirici de aynı değeri veriyor ({num(same['audit'], '.2f')}); "
            "fazlalık yinelemeden, başlangıç tahmininden ya da yükseklik yardımından gelmiyor, gürültü "
            f"çekilişlerinin kendisinde. Aynı akışta ilk 1200 koşunun ortalaması {num(first[0], '.2f')}, sonraki "
            f"{nees.size - 1200} koşununki {num(rest[0], '.2f')}. Bağımsız {len(others)} tohumun {n_pooled} koşusunda ortalama {num(pooled, '.2f')}; "
            f"bu tohumların {outside} tanesi %95 aralığının dışında. C tablosunun bağımsız akışlarında da "
            "fazlalık yok. Buna göre kestiricide sistematik bir kusura kanıt yoktur ve 5,47, 10 numaralı tohumun "
            "ilk koşularındaki bir örnekleme dalgalanmasıyla uyumludur. Bu bir kanıt değil, kalan en olası "
            "açıklamadır: dalgalanma küçük değildir (yukarıdaki olasılıklar) ve aynı akışta 1200 koşu boyunca "
            "sürmüştür."
        )
    else:
        failed = "; ".join(name for name, ok in conditions.items() if not ok)
        add(
            "Okuma: 5,47 için 'örnekleme dalgalanmasıyla uyumlu' denemez, çünkü şu koşul sağlanmıyor: "
            f"{failed}. Neden araştırılmalıdır."
        )
    add("")

    # ---- C
    ok_c = sum(v.passed for v in verdicts_c)
    all_ok &= ok_c == len(c)
    level_c = sidak_level(n_tests_c)
    add("## C. Yeni baseline: tutarlı saat modeli, yükseklik yardımı yok")
    add("")
    add(
        f"Eşleşen model: veriyi üreten model kestiricinin modelidir, b(t) = b0 + d·(t − t0). Satır başına "
        f"{N_MATCHED} koşu. Başlangıç tahmini: konumda eksen başına 10 km standart sapma, saat durumları sıfır. "
        f"Kural (DEC-14): oranın %95 aralığı {band(BAND_MATCHED)} içinde; NEES, artık (SSR) ve ortalama hata "
        f"testleri tablodaki {n_tests_c} test için Šidák düzeyinde (test başına {num(level_c, '.2e')}; "
        f"|z| ≤ {num(two_sided_z(level_c), '.2f')}); yakınsamayan koşu yok."
    )
    add("")
    add(
        "Sütunlar: *se*, oranın standart hatasıdır; ilki öngörülen kovaryanstan, ikincisi örnekten hesaplanır. "
        "*%95'i aşan test*, satırın tutarlılık testlerinden (NEES, SSR, ortalama hata) kaçının tek başına %95 "
        "düzeyini aştığını sayar; bilgi içindir, geçme ölçütü Šidák düzeyidir."
    )
    add("")
    add(f"**{ok_c}/{len(c)} satır GEÇTİ.**")
    add("")
    add(
        "| Ölçüm | Pencere | Çift | RMSE [m] | Sınır [m] | Oran [%95 aralığı] | se (öngörü / örnek) | NEES (z) | "
        "SSR/sd (z) | Ort. hata p | Yakınsamayan | En çok yineleme | %95'i aşan test | Sonuç |"
    )
    add("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r, v in zip(c, verdicts_c, strict=True):
        s = r.stats
        add(
            f"| {name_of(r.row.use_pr)} | {r.row.window_s:g} s | {r.n_pairs} | "
            + tr(
                f"{s.rmse_m:.4f} | {s.bound_m:.4f} | {interval(r)} | {se_pair(r)} | "
                f"{s.nees_mean:.3f} ({s.nees_z:+.2f}) | {s.ssr_per_dof:.5f} ({s.ssr_z:+.2f}) | "
            )
            + f"{p_text(s.bias_p)} | {s.n_not_converged} | {r.max_iterations} | {v.nominal_exceedances} | "
            f"{mark(v.passed)} |"
        )
    add("")
    add(
        "Eşleşen tutarlı modelde konum hatası saat kaymasının değerine bağlı değildir (model d ve b0'da "
        "doğrusaldır); bu, `tests/test_baseline.py` içinde bir değişmezlik testiyle gösterilir."
    )
    add("")

    # ---- D
    n_tests_d = 2 * len(d)
    verdicts_d = [judge(r.stats, band=BAND_MATCHED, n_tests=n_tests_d) for r in d]
    ok_d = sum(v.passed for v in verdicts_d)
    all_ok &= ok_d == len(d)
    level_d = sidak_level(n_tests_d)
    add("## D. Saat modeli uyumsuzluğu: sabit-sapma kestiricisi, tutarlı saatli veride (#13)")
    add("")
    add(
        "Önceki simülasyonun kestiricisi saat sapmasını pencere boyunca sabit sayar; gerçekte sapma d·(t − t0) "
        "kadar büyür. Sonuç bir varyans artışı değil, kestirimde bir yanlılıktır (bias). Tabloda üç değer yan "
        "yana durur: gürültüsüz veriden kestirimin konum hatası, kapalı biçimli birinci derece ifade "
        "(HᵀWH)⁻¹HᵀW·Δ ve Monte Carlo ortalaması. *Bağıl fark*, ilk ikisinin konum vektörleri arasındaki farkın "
        "normunun gürültüsüz yanlılığın normuna oranıdır. "
        f"Satır başına {N_MATCHED} koşu, Doppler + gecikme, yükseklik yardımı yok."
    )
    add("")
    add(
        "Kural (DEC-22): hatalar gürültüsüz kestirime göre ortalanır ve eşleşen satır kuralıyla sınanır (artık "
        "testi hariç). Ortalanmış oranın paydası sabit-sapma modelinin kendi sınırıdır (o modelin gürültüsüz "
        "kestirimdeki Fisher bilgisinin tersi); tutarlı modelin sınırı karşılaştırma için ayrı sütundadır. "
        f"Šidák düzeyi {n_tests_d} test için {num(level_d, '.2e')} (|z| ≤ {num(two_sided_z(level_d), '.2f')}). "
        "Kapalı biçimin eşiği yoktur."
    )
    add("")
    add(f"**{ok_d}/{len(d)} satır GEÇTİ.**")
    add("")
    add(
        "| Kayma d [m/s] | Pencere | Gürültüsüz yanlılık [m] | Kapalı biçim [m] | Bağıl fark | "
        "MC ortalama hata [m] | Sabit-sapma modelinin sınırı [m] | Ortalanmış oran [%95 aralığı] | "
        "se (öngörü / örnek) | Ortalanmış NEES (z) | Ortalanmış ort. hata p | %95'i aşan test | "
        "Toplam RMSE [m] | Tutarlı modelin sınırı [m] | Yakınsamayan | Sonuç |"
    )
    add("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r, v in zip(d, verdicts_d, strict=True):
        s = r.stats
        add(
            tr(
                f"| {r.row.drift_m_s:g} | {r.row.window_s:g} s | {r.offset_m:.4f} | {r.offset_linear_m:.4f} | "
                f"{r.offset_rel_diff:.1e} | {r.mean_error_m:.4f} | {s.bound_m:.3f} | {interval(r)} | "
                f"{se_pair(r)} | {s.nees_mean:.3f} ({s.nees_z:+.2f}) | "
            )
            + f"{p_text(s.bias_p)} | {v.nominal_exceedances} | "
            + tr(f"{r.rmse_total_m:.3f} | {r.matched_bound_m:.3f} | ")
            + f"{s.n_not_converged} | {mark(v.passed)} |"
        )
    add("")
    add(
        "0,5 m/s 1,7e-9 kesirli frekans hatasıdır; 30 ve 300 m/s (1e-7 ve 1e-6) örnek değerlerdir. Gerçekçi "
        "osilatör aralığının kaynağı K2 okumasında doğrulanacak (açık madde, #13)."
    )
    add("")
    cases = "; ".join(
        f"{num(fd, 'g')} Hz ve {num(pr, 'g')} m ile {num(bias, '.2f')} m"
        for fd, pr, bias in d_noise
    )
    add(
        "Yanlılığın metre değeri iki gürültü değerinin oranına bağlıdır: kestirici Doppler ile gecikme "
        "arasındaki çelişkiyi ağırlıklarına göre paylaştırır. 300 s ve 0,5 m/s için gürültüsüz yanlılık: "
        f"{cases}. Bu gürültü değerleri kaynaklı olmadığı için (DEC-17) tablodaki metre değerleri bir başarım "
        "sonucu değil, kusurun bu senaryodaki büyüklüğüdür; kalıcı olan, yanlılığın pencereyle ve kaymayla "
        "büyümesi ve tutarlı modelde hiç bulunmamasıdır."
    )
    add("")

    # ---- E
    verdicts_e = [judge(r.stats, band=BAND_BLIND, n_tests=1, matched=False) for r in e + e_noise]
    ok_e = sum(v.passed for v in verdicts_e)
    all_ok &= ok_e == len(verdicts_e)
    add("## E. Yörünge hatasını yok sayan kestirici, birinci derece öngörüye karşı")
    add("")
    add(
        "Her uydunun gerçek yörüngesi inandığımız yörüngeden yörünge boyunca kaydırılır (uydular arasında "
        "bağımsız, sıfır ortalamalı Gauss); ölçümler kaydırılmış yörüngeden doğrusal olmayan modelle üretilir. "
        "Kestirici bu hatayı bilmez. Öngörü: P = (HᵀWH)⁻¹ + A·Σ·Aᵀ. "
        f"Satır başına {N_BLIND} koşu, yükseklik yardımı yok. Kural (DEC-14): oranın %95 aralığı "
        f"{band(BAND_BLIND)} içinde. NEES, ortalama hata testi ve yakınsamayan koşu sayısı yazılır ama bu "
        "tabloda geçme ölçütü değildir: öngörü kovaryansı bir yaklaşıklıktır ve DEC-14 yakınsama koşulunu "
        f"yalnızca eşleşen satırlar için koyar. Son {len(e_noise)} satır (σ_f = 10, 100 ve 1000 Hz) DEC-22 ile "
        "eklendi."
    )
    add("")
    add(f"**{ok_e}/{len(verdicts_e)} satır GEÇTİ.**")
    add("")
    add(
        "| Ölçüm | σ_f [Hz] | Yörünge hatası [m] | Pencere | RMSE [m] | Öngörü [m] | Oran [%95 aralığı] | "
        "se (öngörü / örnek) | NEES (z) | Ort. hata p | %95'i aşan test | Hatasız sınır [m] | Yakınsamayan | "
        "Sonuç |"
    )
    add("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r, v in zip(e + e_noise, verdicts_e, strict=True):
        s = r.stats
        add(
            f"| {name_of(r.row.use_pr)} | {r.row.sigma_fd_hz:g} | {r.row.eph_m:g} | {r.row.window_s:g} s | "
            + tr(
                f"{s.rmse_m:.2f} | {s.bound_m:.2f} | {interval(r)} | {se_pair(r)} | "
                f"{s.nees_mean:.2f} ({s.nees_z:+.1f}) | "
            )
            + f"{p_text(s.bias_p)} | {v.nominal_exceedances} | "
            + tr(f"{r.matched_bound_m:.2f} | ")
            + f"{s.n_not_converged} | {mark(v.passed)} |"
        )
    add("")
    add("### Denetimin P6b satırları: yükseklik yardımıyla ve yardımsız (DEC-15)")
    add("")
    add(
        "Doppler, 60 s. Denetimin sütunları yükseklik yardımlı kestiriciden gelir ve yardımın referansı gerçek "
        "yarıçapın kendisidir; bu yüzden yüksek gürültüde iyimserdir. Denetim sayıları A tablosunun kayıtta "
        "bulunan satırlarından okunur. Yardımsız sütunlar yukarıdaki E tablosunun satırlarıdır; denetimle aynı "
        "akışta değildir. Son sütun iki Monte Carlo değerinin oranıdır: 1'e yakınsa yardımın etkisi yok, "
        "1'in altındaysa denetimin değeri yardım yüzünden daha küçük."
    )
    add("")
    add(
        "| σ_f [Hz] | Sınır, yardımsız [m] | Sınır, yardımlı [m] | Denetim: CRB / hatasız RMSE [m] | "
        "Denetim: 100 m hatada RMSE [m] | Yardımsız öngörü, 100 m [m] | Yardımsız MC, 100 m [m] | "
        "Denetim ÷ yardımsız MC |"
    )
    add("|---|---|---|---|---|---|---|---|")
    audit_p6b = {}
    for code, line, ok in found:
        match = P6B_LINE.search(line)
        if code == "P6b" and ok and match:
            audit_p6b[float(match["sigma"])] = match
    unaided = {r.row.sigma_fd_hz: r for r in e_noise}
    unaided[1.0] = next(
        r for r in e if not r.row.use_pr and r.row.eph_m == 100.0 and r.row.window_s == 60
    )
    for sigma, free, aided in bounds:
        r = unaided[sigma]
        m = audit_p6b.get(sigma)
        if m is None:
            crb_cell = rmse100_cell = ratio_cell = "—"
        else:
            crb_cell, rmse100_cell = f"{m['crb']} / {m['rmse0']}", m["rmse100"]
            ratio_cell = f"{float(m['rmse100']) / r.stats.rmse_m:.2f}"
        add(
            tr(
                f"| {sigma:g} | {free:.2f} | {aided:.2f} | {crb_cell} | {rmse100_cell} | "
                f"{r.stats.bound_m:.1f} | {r.stats.rmse_m:.1f} | {ratio_cell} |"
            )
        )
    add("")

    # ---- summary
    total = len(found) + len(c) + len(d) + len(verdicts_e)
    passed = n_ok + ok_c + ok_d + ok_e
    summary = [
        f"**Sonuç: {passed}/{total} satır GEÇTİ.** A: {n_ok}/{len(found)} ({n_numbers} sayı). "
        f"C: {ok_c}/{len(c)}. D: {ok_d}/{len(d)}. E: {ok_e}/{len(verdicts_e)}. B bilgi tablosudur.",
        "",
    ]
    out[summary_at:summary_at] = summary
    return "\n".join(out) + "\n", all_ok


def call(task):
    _, fun, args = task
    return fun(*args)


def main() -> int:
    start = time.time()
    # Worker processes are spawned after this, so their numpy runs single-threaded; the rows are
    # the unit of parallelism.
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[var] = "1"
    c_rows, d_rows, e_rows, e_noise_rows = rows_c(), rows_d(), rows_e(), rows_e_noise()
    a_tasks = table_a_tasks()
    tasks = list(a_tasks)
    tasks += [("B", b_continued, ()), ("B", b_same_data, ())]
    tasks += [("B", b_other_seed, (seed,)) for seed in F15_SEEDS]
    tasks += [("row", run, (row,)) for row in c_rows + d_rows + e_rows + e_noise_rows]
    # Longest rows first, so that the pool stays busy to the end.
    order = sorted(
        range(len(tasks)),
        key=lambda i: (
            -(tasks[i][2][0].window_s * tasks[i][2][0].n_runs if tasks[i][0] == "row" else 0)
        ),
    )
    context = multiprocessing.get_context("spawn")
    results: list = [None] * len(tasks)
    with ProcessPoolExecutor(max_workers=os.cpu_count(), mp_context=context) as pool:
        futures = {i: pool.submit(call, tasks[i]) for i in order}
        for i, future in futures.items():
            results[i] = future.result()

    it = iter(results)
    a_lines = [(code, line) for code, _, _ in a_tasks for line in next(it)]
    b = {"continued": next(it), "same_data": next(it), "others": [next(it) for _ in F15_SEEDS]}
    b["expected"] = f15_expected_nees()
    c = [next(it) for _ in c_rows]
    d = [next(it) for _ in d_rows]
    e = [next(it) for _ in e_rows]
    e_noise = [next(it) for _ in e_noise_rows]

    audit_lines = {line.rstrip() for line in AUDIT_LOG.read_text(encoding="utf-8").splitlines()}
    text, ok = report(a_lines, audit_lines, b, c, d, e, e_noise, p6b_bounds(), d_noise_dependence())
    OUT.write_text(text, encoding="utf-8")
    first = next(line for line in text.splitlines() if line.startswith("**Sonuç"))
    print(first.replace("**", ""))
    print(f"report written to {OUT.relative_to(ROOT)} ({time.time() - start:.0f} s)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
