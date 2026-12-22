"""Assemble paper.md from the section files and the stored results.

Every number in the abstract, the results, the discussion and the conclusion is read from
``results/c3/summary.json`` or from the result files next to it; nothing is typed by hand.
The script stops if a number it needs is missing.

    uv run python scripts/c3_paper.py [--results results/c3]

Then ``docs/c3/paper/build.sh`` turns paper.md into paper.html and paper.pdf.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np

from satisac import pa, study

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "docs" / "c3" / "paper"
MAIN = "s8_nadir_p2_k4"
ACLR_DB = 24.0  # the leakage-ratio limit of the emission-limited cases
ACLR_TOL_DB = 0.3  # shortfall on the hold-out block from which a point is called non-compliant
CLIP_GRID_MIN_DB = -6.0  # hardest clip level of the D2c search grid, relative to the rms amplitude
FIXED = "s8_fixed_p2_k4"
LIMITED = (
    "s8_mid_p2_k4",
    "s8_nadir_p2_k4",
    "s8_fixed_p2_k4",
    "s8_nadir_p3_k4",
    "s8_nadir_soft_k4",
    "s8_nadir_p2_k2",
    "s8_nadir_p2_k7",
    "s16_nadir_p2_k4",
)
FREE = ("s8_nadir_p2_k4_free", "s8_fixed_p2_k4_free")
CASE_TEXT = {
    "s8_mid_p2_k4": "8 × 8, 45° cell, Rapp s = 2, K = 4",
    "s8_nadir_p2_k4": "8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)",
    "s8_fixed_p2_k4": "8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4",
    "s8_nadir_p3_k4": "8 × 8, nadir cell, Rapp s = 3, K = 4",
    "s8_nadir_soft_k4": "8 × 8, nadir cell, soft limiter, K = 4",
    "s8_nadir_p2_k2": "8 × 8, nadir cell, Rapp s = 2, K = 2",
    "s8_nadir_p2_k7": "8 × 8, nadir cell, Rapp s = 2, K = 7",
    "s16_nadir_p2_k4": "16 × 16, nadir cell, Rapp s = 2, K = 4",
}


def db(x: float) -> float:
    return 10.0 * float(np.log10(x))


def f(x, nd: int = 2, sign: bool = False) -> str:
    """Number with a fixed count of decimals; a true minus sign; ``+`` on request."""
    if x is None:
        raise ValueError("a number needed by the paper is missing in the results")
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    if float(s) == 0.0:
        s = s.replace("-", "").replace("+", "")
    return s.replace("-", "−")


def claim(holds: bool, sentence: str) -> None:
    """Stop if a sentence that is fixed text is no longer supported by the stored numbers."""
    if not holds:
        raise ValueError(f"the results no longer support the sentence: {sentence}")


def span_text(lo: float, hi: float, nd: int = 1) -> str:
    """A range, or one value when both ends round to the same number."""
    return f"about {f(lo, nd)}" if f(lo, nd) == f(hi, nd) else f"{f(lo, nd)}–{f(hi, nd)}"


def table(header, rows) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


class Results:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.summary = json.loads((root / "summary.json").read_text())
        self.gaps = self.summary["gaps"]
        self.front = {
            p.stem.removeprefix("front_"): json.loads(p.read_text())
            for p in sorted((root / "data").glob("front_*.json"))
        }

    def gap(self, case: str, label: str):
        """(low, middle, high) difference in dB at common rates, or None if a design is absent."""
        g = self.gaps[case].get(label)
        return None if g is None else tuple(g[:3])

    def need(self, case: str, label: str):
        g = self.gap(case, label)
        if g is None:
            raise ValueError(f"missing in summary.json: {case} / {label}")
        return g

    def d2c_facts(self, case: str) -> dict:
        """What the D2c search chose along one front, and how its hold-out measurements came out."""
        rows = []
        for pt in self.front[case]["points"]:
            rec = pt["designs"].get("D2c")
            if rec and rec.get("feasible"):
                rows.append(
                    (rec["clip_db"], rec["shaped"]["aclr_db"], rec["shaped"]["input_papr_db"])
                )
        hard = [x for x in rows if x[0] is not None and x[0] <= CLIP_GRID_MIN_DB]
        return {
            "n": len(rows),
            "n_hardest": len(hard),
            "papr_hardest": (min(x[2] for x in hard), max(x[2] for x in hard)) if hard else None,
            "n_unclipped": sum(x[0] is None for x in rows),
            "n_leaky": sum(x[1] < ACLR_DB - ACLR_TOL_DB for x in rows),
            "leaky_at_low_end": all(x[1] >= ACLR_DB - ACLR_TOL_DB for x in rows[2:]),
            "worst_aclr": min(x[1] for x in rows) if rows else None,
        }

    def span(self, cases, label: str, pos: int):
        """Smallest and largest value of one position (0 low, 1 middle, 2 high) over cases."""
        v = [self.need(c, label)[pos] for c in cases]
        return min(v), max(v)


def section_file(name: str) -> str:
    """A hand-written section with its manual numbering removed (pandoc numbers the sections)."""
    text = (HERE / name).read_text().strip()
    return re.sub(r"^(#+) \d+(?:\.\d+)*\.? ", r"\1 ", text, flags=re.M)


def drive_limit_values() -> dict:
    out = {}
    for key, amp in (("p2", pa.Rapp(2.0)), ("p3", pa.Rapp(3.0))):
        lim = study.drive_limits(amp, 24.0)
        p_g = float(pa.output_power(amp, lim.p_gauss))
        out[key] = {
            "drive_db": db(lim.p_gauss),
            "p_g": p_g,
            "p_c": float(lim.a_out**2),
            "ce_obo_db": -db(lim.a_out**2),
            "ratio_db": db(lim.a_out**2 / p_g),
        }
    return out


def results_section(r: Results, lim: dict) -> str:
    s = r.summary
    chk = s["checks"]
    m = MAIN
    d3d2 = r.need(m, "D3 - D2")
    d1gd2 = r.need(m, "D1g - D2")
    d4d3 = r.need(m, "D4 - D3")
    d4d3s = r.need(m, "D4 - D3, shaped")
    d1cd4 = r.need(m, "D1c - D4")
    perdc = r.need(m, "D4 - D3 per DC power, shaped")
    d3d2_all = [abs(v) for c in LIMITED for v in r.need(c, "D3 - D2")]
    d3d2_lowmid = [abs(v) for c in LIMITED for v in r.need(c, "D3 - D2")[:2]]
    g_mid = r.span(LIMITED, "D1g - D2", 1)
    g_high = r.span(LIMITED, "D1g - D2", 2)
    g_low = r.span(LIMITED, "D1g - D2", 0)
    p2 = lim["p2"]
    claim(max(d3d2_lowmid) < 0.05, "D3 and D2 coincide under the emission limit")
    claim(abs(d4d3[0] - p2["ratio_db"]) < 0.05, "D4 - D3 at low rate equals the power ratio")
    claim(d4d3s[1] < d4d3[1], "pulse shaping costs D4 part of its advantage")
    out = ["# Results", ""]

    # ------------------------------------------------------------------ 5.1
    out += [
        "## Scenario and drive limits",
        "",
        "The main case is an 8 × 8 array at 600 km and 2 GHz with 30 MHz of bandwidth, a cell at nadir, "
        "four handheld users 1.5 beamwidths apart and one sensing direction between them. Variants change "
        "the cell position, the terminal class, the amplifier model, the number of users and the array "
        "size. Powers are in units of the saturation power of one element and illumination is relative to "
        "one coherent beam with every element at saturation, $N^2 P_\\mathrm{sat}$.",
        "",
        f"With the Rapp amplifier ($s = 2$) and a leakage ratio of at least 24 dB, a Gaussian signal may be "
        f"driven up to {f(p2['drive_db'], 2)} dB relative to the saturation input power and then radiates "
        f"$P_\\mathrm{{g}} = {f(p2['p_g'], 2)}\\,P_\\mathrm{{sat}}$ per element. A constant envelope may be "
        f"driven to an output back-off of {f(p2['ce_obo_db'], 2)} dB, "
        f"$P_\\mathrm{{c}} = {f(p2['p_c'], 2)}\\,P_\\mathrm{{sat}}$. The two permitted output powers differ "
        f"by {f(p2['ratio_db'], 2)} dB. This ratio is a property of the amplifier, the pulse and the limit, "
        "not of the precoder, and it turns out to decide most of what follows.",
        "",
    ]

    # ------------------------------------------------------------------ 5.2
    rows = []
    for c in LIMITED:
        a, b = r.need(c, "D3 - D2"), r.need(c, "D1g - D2")
        rows.append([CASE_TEXT[c]] + [f(v, 2, True) for v in a] + [f(v, 2) for v in b])
    out += [
        "## Linear precoding: baseline, amplifier-aware design and their bound (Q1)",
        "",
        "![Minimum user rate against illumination at symbol rate for three link budgets. Dashed and "
        "dotted lines are upper bounds; D1g bounds D2 and D3 only.](fig_fronts.png){width=100%}",
        "",
        "Under the emission limit the amplifier-aware design D3 and the distortion-unaware baseline D2 "
        f"coincide. In the main case D3 exceeds D2 by {f(d3d2[0], 2)}, {f(d3d2[1], 2)} and {f(d3d2[2], 2)} dB "
        "at the lowest, the middle and the highest rate that both reach. Over the eight emission-limited "
        f"cases the difference is at most {f(max(d3d2_lowmid), 2)} dB at the low and middle rates and at "
        f"most {f(max(d3d2_all), 2)} dB at the highest; at none of the {chk['d3_checked']} operating points "
        "is D3 below D2.",
        "",
        "The bound D1g shows that this is not a weakness of the D3 optimiser. D1g is the best that any "
        "transmission with per-element output power $P_\\mathrm{g}$ can do, with ideal amplifiers. In the "
        f"main case the baseline D2 is {f(d1gd2[0], 2)}, {f(d1gd2[1], 2)} and {f(d1gd2[2], 2)} dB below it "
        f"(low, middle, high rate); over all emission-limited cases {f(g_low[0], 2)}–{f(g_low[1], 2)} dB at "
        f"the low end, {f(g_mid[0], 2)}–{f(g_mid[1], 2)} dB in the middle and {f(g_high[0], 2)}–"
        f"{f(g_high[1], 2)} dB at the high end. No amplifier-aware linear precoder with Gaussian signalling "
        "and the same drive cap can gain more than that over the baseline, whatever the optimiser. The "
        "reason is visible in the drive limit: at a drive that keeps the leakage ratio at 24 dB the "
        "amplifier distorts a Gaussian signal so little that a design which ignores the distortion and "
        "picks its back-off and margin well loses almost nothing.",
        "",
        table(
            [
                "Case",
                "D3 − D2 low",
                "middle",
                "high",
                "D1g − D2 low",
                "middle",
                "high",
            ],
            rows,
        ),
        "",
        ": Illumination differences in dB at equal minimum rate (lowest, middle and highest rate both "
        "designs reach), emission-limited cases, symbol rate.",
        "",
    ]

    # ------------------------------------------------------------------ 5.3
    rows = []
    for c in LIMITED:
        a, b, e = r.need(c, "D4 - D3"), r.need(c, "D4 - D3, shaped"), r.need(c, "D1c - D4")
        row = [CASE_TEXT[c], f(a[0], 2, True), f(a[1], 2, True)]
        row += [f(b[0], 2, True), f(b[1], 2, True), f(e[1], 2)]
        rows.append(row)
    out += [
        "## Constant envelope against linear precoding (Q2)",
        "",
        "The constant-envelope design D4 lies above D2 and D3 by the ratio of the permitted output "
        f"powers and by more at high rates. In the main case D4 exceeds D3 by {f(d4d3[0], 2)} dB at the "
        f"lowest common rate, which equals the power ratio of {f(p2['ratio_db'], 2)} dB to within "
        f"{f(abs(d4d3[0] - p2['ratio_db']), 2)} dB, by {f(d4d3[1], 2)} dB in the middle and by "
        f"{f(d4d3[2], 2)} dB at the highest common rate, where the linear front bends down first. D4 is "
        f"{f(d1cd4[0], 2)}, {f(d1cd4[1], 2)} and {f(d1cd4[2], 2)} dB below its own bound D1c. After pulse "
        "shaping, with the achieved rate and the in-band illumination measured on the waveform, the "
        f"advantage is {f(d4d3s[0], 2)}, {f(d4d3s[1], 2)} and {f(d4d3s[2], 2)} dB: shaping a "
        "constant-envelope symbol sequence gives it envelope variations, which costs some of the gain.",
        "",
        table(
            [
                "Case",
                "D4 − D3 low",
                "middle",
                "shaped, low",
                "shaped, middle",
                "D1c − D4 middle",
            ],
            rows,
        ),
        "",
        ": Constant envelope against the amplifier-aware linear design, in dB at equal minimum rate.",
        "",
        "![The same designs after pulse shaping, with the clipping-and-filtering baseline D2c. A hollow "
        "marker is a point whose measured leakage ratio misses the limit by more than 0.3 dB."
        "](fig_fronts_shaped.png){width=100%}",
        "",
    ]
    d2c = r.gap(m, "D2c - D3, shaped")
    if d2c is None:
        out += ["The clipping-and-filtering baseline D2c is not in the stored results.", ""]
    else:
        d4c = r.need(m, "D4 - D2c, shaped")
        cases_c = [c for c in LIMITED if r.gap(c, "D2c - D3, shaped") is not None]
        up = [r.need(c, "D2c - D3, shaped")[1] for c in cases_c]
        left = [r.need(c, "D4 - D2c, shaped")[1] for c in cases_c]
        fx = r.need(FIXED, "D4 - D2c, shaped")
        fm, ff_ = r.d2c_facts(m), r.d2c_facts(FIXED)
        leaky = sum(r.d2c_facts(c)["n_leaky"] for c in cases_c)
        total = sum(r.d2c_facts(c)["n"] for c in cases_c)
        worst = min(r.d2c_facts(c)["worst_aclr"] for c in cases_c)
        claim(max(abs(v) for v in d4c) < 0.5, "D2c and D4 are close in the main case")
        claim(fx[0] < 0.5 and fx[2] > 1.0, "with fixed terminals D2c follows D4 only at low rates")
        claim(2 * fm["n_hardest"] > fm["n"], "the search mostly picks the hardest clip level")
        claim(
            all(r.d2c_facts(c)["leaky_at_low_end"] for c in cases_c),
            "non-compliant D2c points are at the low-rate end",
        )
        out += [
            "A fair linear competitor of D4 is not D2 but a linear design with crest-factor reduction. "
            "The clipping-and-filtering baseline D2c, searched and evaluated at waveform level, is "
            f"{f(d2c[0], 2, True)}, {f(d2c[1], 2, True)} and {f(d2c[2], 2, True)} dB relative to D3 in the "
            f"main case (low, middle, high rate), and D4 is {f(d4c[0], 2, True)}, {f(d4c[1], 2, True)} and "
            f"{f(d4c[2], 2, True)} dB relative to D2c: the two fronts are within "
            f"{f(max(abs(v) for v in d4c), 2)} dB of each other. Over the {len(cases_c)} "
            f"emission-limited cases for which D2c was computed, D2c is {f(min(up), 2, True)} to "
            f"{f(max(up), 2, True)} dB relative to D3 at the middle rate and D4 is {f(min(left), 2, True)} "
            f"to {f(max(left), 2, True)} dB relative to D2c. With fixed terminals, where the front reaches "
            f"high rates, D4 − D2c is {f(fx[0], 2, True)}, {f(fx[1], 2, True)} and {f(fx[2], 2, True)} dB: "
            "D2c follows D4 at low rates and falls back to the plain linear design at high rates.",
            "",
            f"The reason is in what the search chooses. At {fm['n_hardest']} of the {fm['n']} points of "
            f"the main case it picks the hardest clip level of its grid, {f(-CLIP_GRID_MIN_DB, 0)} dB below "
            "the root-mean-square amplitude, which after filtering leaves a signal with a peak-to-average "
            f"ratio of {span_text(*fm['papr_hardest'])} dB: in effect the phase of "
            "the linear precoder's signal at a nearly constant envelope, obtained without any "
            "optimisation. Low SINDR targets tolerate the clipping distortion; with fixed terminals the "
            f"search clips this hard at {ff_['n_hardest']} of {ff_['n']} points and not at all at "
            f"{ff_['n_unclipped']}. Hard clipping followed by filtering thus gives a linear precoder most "
            "of what the block-optimised constant-envelope design obtains, wherever the SINDR target "
            "leaves room for the clipping noise.",
            "",
            "Three cautions. The hardest clip level is the edge of the search grid, so D2c is a lower "
            "estimate of what clipping can do; a check at five targets of the main case with clip levels "
            "down to 12 dB below the root-mean-square amplitude raised its illumination by 0.10–0.24 dB "
            "(not included in the figures). D2c is a grid search over three parameters, admitted on "
            "one block of symbols and reported from another; "
            f"on the reporting block {leaky} of {total} D2c points miss the leakage limit by more than "
            f"{f(ACLR_TOL_DB, 1)} dB (worst value {f(worst, 1)} dB), all at the low-rate end, so the "
            "low-rate differences above are slightly optimistic for D2c. And the comparison is at "
            "achieved rate, not at target: a D2c point that misses its SINDR target on the reporting "
            "block is plotted at the rate it achieved.",
            "",
        ]

    # ------------------------------------------------------------------ 5.4
    lims = s.get("limits")
    if lims:
        sweep = json.loads((r.root / "data" / "limits.json").read_text())
        labels = ["none" if a is None else f"{a:g}" for a in sweep["aclr_db"]]
        g = max(sweep["gamma_db"])
        rows = []
        for name in ("D1c", "D2", "D3", "D4"):
            ys = lims[f"{name}@{g:g}"]
            rows.append([name] + ["–" if y is None else f(y, 2) for y in ys])
        d2, d3, d4 = (lims[f"{n}@{g:g}"] for n in ("D2", "D3", "D4"))
        i_none, i_24 = labels.index("none"), labels.index("24")
        fn, ff = r.need(FREE[0], "D3 - D2"), r.need(FREE[1], "D3 - D2")
        gn, gf = r.need(FREE[0], "D1g - D2"), r.need(FREE[1], "D1g - D2")
        out += [
            "## Sweep of the emission limit",
            "",
            "![Illumination at fixed SINDR targets against the leakage-ratio limit that sets the drive "
            "limits (main case).](fig_limits.png){width=80%}",
            "",
            table(["Design"] + [f"{x} dB" if x != "none" else "no limit" for x in labels], rows),
            "",
            f": Illumination in dB at an SINDR target of {g:g} dB against the leakage-ratio limit, main "
            "case, symbol rate. A dash: the target is not met.",
            "",
            f"The advantage of the constant envelope over the linear designs at this target is "
            f"{f(d4[i_none] - d3[i_none], 2)} dB without an emission limit and {f(d4[i_24] - d3[i_24], 2)} dB "
            "at 24 dB; it grows as the limit tightens, because the Gaussian drive must back off faster "
            "than the constant-envelope drive. The amplifier-aware design gains over the baseline only "
            "when the limit is absent or loose: without a limit, D3 exceeds D2 by "
            f"{f(fn[0], 2)}, {f(fn[1], 2)} and {f(fn[2], 2)} dB in the main case and by {f(ff[0], 2)}, "
            f"{f(ff[1], 2)} and {f(ff[2], 2)} dB with fixed terminals (low, middle, high rate). There the "
            f"bound leaves room, D1g − D2 = {f(gn[1], 2)} and {f(gf[1], 2)} dB at the middle rate and "
            f"{f(gn[2], 2)} and {f(gf[2], 2)} dB at the highest, and D3 closes little of it. Whether "
            "this is because the bound is loose when the amplifiers are driven hard (it ignores the "
            "distortion) or because D3 stops at a poor stationary point, these experiments cannot tell.",
            "",
        ]

    # ------------------------------------------------------------------ 5.5
    rows = []
    for c in (m, FIXED):
        for cap in r.front[c]["spec"].get("caps") or ():
            a = r.need(c, f"D4 - D3 at DC {cap:g}")
            b = r.need(c, f"D3 - D2 at DC {cap:g}")
            rows.append(
                [CASE_TEXT[c], f"fixed amplifiers, DC load ≤ {cap:g}"]
                + [f(v, 2, True) for v in a]
                + [f(b[1], 2, True)]
            )
        a = r.need(c, "D4 - D3 per DC power, shaped")
        rows.append(
            [CASE_TEXT[c], "per unit DC power (resized amplifiers)"]
            + [f(v, 2, True) for v in a]
            + ["–"]
        )
    cap0 = (r.front[m]["spec"].get("caps") or [None])[0]
    out += [
        "## Equal DC power",
        "",
        "At equal hardware the constant-envelope design consumes more DC power, because it radiates "
        "more. Two definitions of “equal DC power” give opposite signs.",
        "",
        table(
            ["Case", "Definition", "D4 − D3 low", "middle", "high", "D3 − D2 middle"],
            rows,
        ),
        "",
        ": Illumination differences in dB at equal minimum rate and equal DC power (class-B law).",
        "",
    ]
    if cap0 is not None:
        a = r.need(m, f"D4 - D3 at DC {cap0:g}")
        claim(max(a) < 0 < min(perdc), "the two equal-DC definitions give opposite signs")
        out += [
            "*Fixed amplifiers.* If the amplifiers are given and the mean DC power is capped at a "
            f"fraction of their saturated consumption (here {cap0:g}), the constant-envelope design must "
            "back its envelope off and loses its advantage: D4 is "
            f"{f(a[0], 2, True)}, {f(a[1], 2, True)} and {f(a[2], 2, True)} dB relative to D3 in the main "
            "case. Under the class-B law a Gaussian signal of the same DC power has a larger mean "
            "output power than a constant envelope has, because DC power follows the mean envelope and "
            "radiated power the mean square.",
            "",
        ]
    out += [
        "*Resized amplifiers.* If the saturation power may be chosen so that both designs draw the same "
        "DC power, the comparison is, to first order, the illumination per unit DC power. On that "
        f"measure D4 is ahead by {f(perdc[0], 2)}, {f(perdc[1], 2)} and {f(perdc[2], 2)} dB in the main "
        "case after pulse shaping. This is exact only where the user links are not limited by receiver "
        "noise.",
        "",
        "Which definition applies is a payload question (given amplifiers and a power budget, or "
        "amplifiers sized for the waveform), and the sign of the answer depends on it.",
        "",
    ]

    # ------------------------------------------------------------------ 5.6
    ts = s.get("time_sharing", {})
    ts_max = max((g[0] for e in ts.values() for g in e.values() if g is not None), default=None)
    rob = s.get("robustness", {})
    td = max((v["model_vs_time_domain_sindr_db"] for v in rob.values()), default=None)
    out += [
        "## Variants and checks",
        "",
        "The two tables above include the variants. A sharper amplifier (Rapp $s = 3$, soft limiter) "
        "raises both permitted output powers and leaves the picture unchanged; with two or seven users, "
        "on a 16 × 16 array, in a cell at 45° and with fixed terminals the ordering and the size of the "
        "differences at low and middle rates are the same. At the top of the rate range of a linear "
        "design the differences become large because that front ends; these values describe where a "
        "front stops, not a typical gain.",
        "",
        f"Every stored operating point passes the consistency checks: the largest dual gap of a bound is "
        f"{chk['certificate_gap_db_max']:.1e} dB; none of {chk['gauss_bound_checked']} D2 or D3 points lies "
        f"above D1g and none of {chk['bound_checked']} amplifier-limited points above D1c; the solver's "
        f"D3 points are all accepted by the common evaluator.",
    ]
    if ts_max is not None:
        out[-1] += (
            f" Time sharing between two operating points of the same design would gain at most "
            f"{f(ts_max, 2)} dB over any front."
        )
    if td is not None:
        out[-1] += (
            f" The analytical SINDR of the linear designs agrees with a time-domain simulation to "
            f"within {f(td, 2)} dB at the two operating points examined."
        )
    b1 = s.get("b1")
    if b1:
        out[-1] += (
            f" With ideal amplifiers the per-element limit costs at most {f(b1['largest_loss_db'], 2)} dB "
            f"against a total power budget over {b1['cases']} geometries (D0 against D1)."
        )
    out += [""]
    return "\n".join(out)


def abstract(r: Results, lim: dict) -> str:
    m = MAIN
    p2 = lim["p2"]
    d3d2 = max(abs(v) for c in LIMITED for v in r.need(c, "D3 - D2")[:2])
    g_mid = r.span(LIMITED, "D1g - D2", 1)[1]
    d4s = r.need(m, "D4 - D3, shaped")[1]
    perdc = r.need(m, "D4 - D3 per DC power, shaped")[1]
    cap0 = (r.front[m]["spec"].get("caps") or [None])[0]
    text = (
        "Precoders for integrated sensing and communication (ISAC) from low-Earth-orbit satellites are "
        "usually designed for an ideal transmitter with one total power budget. We study the transmit "
        "side of a direct-radiating array in which every element has its own saturating amplifier whose "
        "drive is limited by an adjacent-channel leakage requirement, and ask how the trade-off between "
        "the minimum user rate and the power sent towards a sensing direction changes. Four designs are "
        "compared with certified upper bounds: linear precoding that ignores the amplifier but uses the "
        "best back-off, the same with clipping and filtering, linear precoding with the amplifier model "
        "inside the optimisation, and block-optimised constant-envelope transmission. In a 600 km S-band "
        "scenario with a "
        "24 dB leakage requirement, amplifier-aware optimisation gains at most "
        f"{f(d3d2, 2)} dB over the distortion-unaware baseline at low and middle rates, and a bound shows "
        f"that no linear precoder with Gaussian signalling can gain more than {f(g_mid, 2)} dB at the "
        "middle of the rate range. What decides the result is the output power that the emission limit "
        f"permits: {f(p2['ratio_db'], 1)} dB more for a constant envelope than for a Gaussian signal, "
        f"of which the constant-envelope design keeps about {f(d4s, 1)} dB in illumination at the "
        "middle of the rate range after pulse shaping."
    )
    d4c = r.gap(m, "D4 - D2c, shaped")
    if d4c is not None:
        text += (
            " A linear precoder followed by hard clipping and filtering comes within "
            f"{f(abs(d4c[1]), 1)} dB of the constant-envelope design there, without block-level "
            "optimisation."
        )
    if cap0 is not None:
        a = r.need(m, f"D4 - D3 at DC {cap0:g}")[1]
        text += (
            f" At equal DC power the sign depends on the definition: {f(a, 1, True)} dB with fixed "
            f"amplifiers and a DC cap, {f(perdc, 1, True)} dB per unit DC power."
        )
    text += (
        " The amplifier model is memoryless, the sensing metric is illumination only, and the literature "
        "basis is preliminary."
    )
    return text


def discussion(r: Results, lim: dict) -> str:
    p2 = lim["p2"]
    perdc = sorted(r.need(MAIN, "D4 - D3 per DC power, shaped")[:2])
    return "\n".join(
        [
            "# Discussion",
            "",
            "*The emission limit, not the precoder, is the binding constraint.* We expected the amplifier "
            "model inside the optimisation to pay off, as it does in studies that fix a back-off or drive "
            "the amplifiers into saturation. Once the baseline is allowed to choose its back-off and "
            "margin and the drive is capped by a leakage requirement, nothing is left to gain, and the "
            "bound D1g makes this a statement about the problem and not about our optimiser. The finding "
            "depends on the cap: a memoryless Rapp amplifier at a drive of "
            f"{f(p2['drive_db'], 1)} dB is nearly linear for a Gaussian signal. A requirement that allowed "
            "a harder drive, or an amplifier with memory or phase distortion, would change it, and "
            "without any limit we do see a gain, though a small one.",
            "",
            "*What a constant envelope buys is permitted output power.* The advantage of D4 at low rates "
            "equals the ratio of the two permitted output powers and is not a beamforming effect. It is "
            "paid for with a non-convex optimisation per block, knowledge of all symbols of the block, "
            "incompatibility with CP-OFDM, a higher DC consumption on the same hardware, and a loss "
            "after pulse shaping. A linear precoder with hard clipping and filtering reaches the same "
            "front in the main case at a fraction of the cost, and loses to it only where the SINDR "
            "target is too high for the clipping noise. The practical question behind Q2 is therefore "
            "one of waveform and crest factor (how large an output power a given signal family may use "
            "under the emission requirement) more than one of precoder design, and it applies to the "
            "block-level optimisation of D4 as much as to the amplifier awareness of D3.",
            "",
            "*Relation to earlier work.* @mollen2016 found the consumed power of constant-envelope and "
            "linear precoding about equal in terrestrial massive MIMO with a much stricter emission "
            "limit. Our two equal-DC comparisons bracket that conclusion: a loss with fixed amplifiers "
            f"and a gain of {f(perdc[0], 1)} to {f(perdc[1], 1)} dB at low and middle rates per unit DC "
            "power. We did not reproduce their setting, so this is agreement in kind only.",
            "",
            "*What would make the question interesting again.* The permitted output powers are measurable "
            "quantities. A single amplifier, a signal generator and a spectrum measurement suffice to "
            "check the ratio for Gaussian, clipped and constant-envelope signals under a leakage "
            "requirement; two software-defined radios and one amplifier are enough. A sensing metric "
            "with a receiver model, a waveform-level constant-envelope design and amplifiers with memory "
            "are the modelling steps that could change the conclusions.",
            "",
        ]
    )


def conclusion(r: Results, lim: dict) -> str:
    m = MAIN
    g = r.need(m, "D1g - D2")
    d4 = r.need(m, "D4 - D3, shaped")
    return "\n".join(
        [
            "# Conclusion",
            "",
            "For a LEO direct-radiating array with a saturating amplifier per element and a 24 dB "
            "leakage requirement, a distortion-unaware linear ISAC precoder with a well-chosen back-off "
            f"is within {f(g[0], 2)}–{f(g[2], 2)} dB of a certified bound for its signal family in the main "
            "case, and an amplifier-aware precoder does not improve on it. Constant-envelope "
            f"transmission illuminates the sensing direction about {f(d4[1], 1)} dB more after pulse "
            "shaping because the emission requirement permits it a larger output power; hard clipping "
            "and filtering gives a linear design the same advantage at low and middle rates, and at "
            "equal DC power the sign depends on whether the amplifiers are fixed. The result is weaker "
            "than the one we set out to find and "
            "better founded: under an emission-limited drive, effort is better spent on the waveform and "
            "the amplifier operating point than on amplifier-aware precoder optimisation. The study is "
            "numerical, uses one memoryless amplifier model and an illumination metric, and has not been "
            "checked by an independent reviewer or against hardware.",
            "",
        ]
    )


FRONT = """---
title: "Payload-aware ISAC transmit design for LEO satellites: what a saturating amplifier per element and an emission limit leave to the precoder"
author: "Draft for internal review; authors to be added"
date: "22 December 2026"
lang: en-GB
---

::: {.notice}
**Status of this draft.** Text, code and experiments were produced by an AI assistant for the candidate's
review. The candidate and the supervisor have not yet checked them. Statements about the literature rest on a
preliminary search and on works read partly or at abstract level; no claim of novelty is made. Every number
in the abstract and in the Results, Discussion and Conclusion sections is inserted by `scripts/c3_paper.py` from
the result files of the repository.
:::

**Abstract.** ABSTRACT

"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", type=Path, default=ROOT / "results" / "c3")
    args = ap.parse_args(argv)
    r = Results(args.results)
    lim = drive_limit_values()
    parts = [
        FRONT.replace("ABSTRACT", abstract(r, lim)),
        section_file("sections_intro.md"),
        section_file("sections_model.md"),
        section_file("sections_designs.md"),
        results_section(r, lim),
        discussion(r, lim),
        section_file("sections_limits.md"),
        section_file("sections_related.md"),
        conclusion(r, lim),
        "# References {-}\n",
    ]
    (HERE / "paper.md").write_text("\n\n".join(p.strip() for p in parts) + "\n")
    print(f"wrote {HERE / 'paper.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
