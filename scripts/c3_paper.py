"""Assemble paper.md from the section files and the stored results.

The results quoted in the abstract, the results, the discussion and the conclusion are read from
``results/c3/summary.json`` or from the result files next to it. Sentences whose truth depends on
the numbers are chosen or completed from them. "At most" and "within" round upwards. The
drive limits in ``sections_model.md`` are computed here (:func:`model_numbers`); the parameters of
the scenario and the other numbers in the ``sections_*.md`` files are typed by hand. The script
stops if a number it needs is missing or if the summary was written by an earlier report. If the
stored results lack a rule or the calibration that the sections describe, the paper says so. The
check with QPSK user symbols (DEC-48, DEC-53) is read from ``alphabet/alphabet.json`` next to the summary, if
it is there; the same holds for the gate G1 (``gate/g1.json``), the softer amplifier curves (DEC-59,
``data/curve_designs.json``) and their explanation (``data/curve_explanation.json``).

    uv run python scripts/c3_paper.py [--results results/c3] [--out docs/c3/paper/paper.md]

Then ``docs/c3/paper/build.sh`` turns paper.md into paper.html and paper.pdf.
"""

from __future__ import annotations

import argparse
import copy
import dataclasses
import inspect
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3_curve_designs as curves  # noqa: E402  (sets the thread counts before numpy)
import c3_detection as detection  # noqa: E402
import c3_report as rep  # noqa: E402
import numpy as np  # noqa: E402

from satisac import pa, scenarios, study, waveform  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "docs" / "c3" / "paper"
MAIN = "s8_nadir_p2_k4"
# the leakage-ratio limit of the emission-limited cases (LIMITED)
ACLR_DB = scenarios.emission_limit("s8_nadir").aclr_min_db
POWER_TOL_DB = 0.2  # D4 - D3 this close to the ratio of the output powers may be explained by it
CAL_WINDOW_DB = study.SINDR_WINDOW_DB
SWEEP = "limit sweep"  # the case under which the report counts the points of limits.json
NOT_FOUND = "n.f."  # mark of the report for a missing point that the bound does not exclude
NOT_ALLOWED = "EVM"  # mark of the report for a target the error-vector magnitude rule rules out
NOT_REACHED = "SINDR"  # the same if no design made there measures the target after pulse shaping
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
# Kept out of LIMITED: statements over the emission-limited cases are about 24 dB in S band and
# one assumption on the saturation power.
KU = ("k8_vsat_p2_k4", "k8_vsat_p3_k4")
SENSITIVITY = ("s8_nadir_p2_k4_obo3", "s8_nadir_p2_k4_obo7")
FIGURE_CASES = ("s8_mid_p2_k4", MAIN, FIXED)  # those of fig_fronts.png and fig_fronts_shaped.png
SPECTRAL = {"aclr": "leakage ratio", "mask": "emission mask"}  # names in the emission readings
CASE_TEXT = {
    "s8_mid_p2_k4": f"8 × 8, {rep.cell_text('s8_mid')}, Rapp s = 2, K = 4",
    "s8_nadir_p2_k4": "8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)",
    "s8_fixed_p2_k4": "8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4",
    "s8_nadir_p3_k4": "8 × 8, nadir cell, Rapp s = 3, K = 4",
    "s8_nadir_soft_k4": "8 × 8, nadir cell, soft limiter, K = 4",
    "s8_nadir_p2_k2": "8 × 8, nadir cell, Rapp s = 2, K = 2",
    "s8_nadir_p2_k7": "8 × 8, nadir cell, Rapp s = 2, K = 7",
    "s16_nadir_p2_k4": "16 × 16, nadir cell, Rapp s = 2, K = 4",
    "s8_nadir_p2_k4_free": "8 × 8, nadir cell, Rapp s = 2, K = 4, no emission limit",
    "s8_fixed_p2_k4_free": "8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4, no emission limit",
    "s8_nadir_p2_k4_obo3": "8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 3 dB",
    "s8_nadir_p2_k4_obo7": "8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 7 dB",
    "k8_vsat_p2_k4": "8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4",
    "k8_vsat_p3_k4": "8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4",
}


def case_text(case: str) -> str:
    """Description of a case; ``limit sweep@24`` is the sweep at 24 dB (:meth:`Results.points`)."""
    name, _, limit = case.partition("@")
    if name != SWEEP or not limit:
        return CASE_TEXT.get(case, case)
    return "sweep without a limit" if limit == "none" else f"sweep at {limit} dB"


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


def at_most(x: float, nd: int = 2) -> str:
    """``x`` rounded up, for sentences of the form "at most" and "within"."""
    return f(math.ceil(x * 10**nd - 1e-9) / 10**nd, nd)


def values(pair, nd: int = 2, sign: bool = False) -> str:
    """A range as "a to b", or one value when both ends print the same."""
    lo, hi = f(pair[0], nd, sign), f(pair[1], nd, sign)
    return lo if lo == hi else f"{lo} to {hi}"


def span_signed(pair) -> str:
    return values(pair, 2, True)


def pair_text(pair) -> str:
    """Two estimates, with signs."""
    lo, hi = f(pair[0], 2, True), f(pair[1], 2, True)
    return lo if lo == hi else f"{lo} and {hi}"


def span_text(lo: float, hi: float, nd: int = 1) -> str:
    """A range, or one value when both ends round to the same number."""
    return f"about {f(lo, nd)}" if f(lo, nd) == f(hi, nd) else f"{f(lo, nd)}–{f(hi, nd)}"


def report_text(text: str, changes=()) -> str:
    """A text of the report as the paper prints it: without backticks and after ``changes``.

    ``changes``: pairs (old, new). A pair whose old words are not in the text is an error, so that a
    new wording of the report cannot leave a wrong sentence here.
    """
    for old, new in changes:
        if old not in text:
            raise ValueError(f"the text of c3_report.py no longer contains {old!r}")
        text = text.replace(old, new)
    return text.replace("`", "")


def table(header, rows) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


# keys of the summary
NEEDED = ("gaps", "search_health", "permitted_power", "calibration", "emission_readings")
NEEDED += ("front_reading",)


class MissingResult(ValueError):
    """The stored results do not hold what the texts need."""


class Results:
    def __init__(self, root: Path) -> None:
        self.root = root
        path = root / "summary.json"
        if not path.exists():
            raise MissingResult(f"{path} does not exist: run scripts/c3_report.py first")
        self.summary = json.loads(path.read_text())
        lacking = [k for k in NEEDED if k not in self.summary]
        if "d3_by_group" not in self.summary.get("checks", {}):
            lacking.append("checks/d3_by_group")
        if lacking:
            raise MissingResult(
                f"{path} was written by an earlier version of scripts/c3_report.py (without "
                f"{', '.join(lacking)}): run that script again on the stored data, then this one"
            )
        self.gaps = self.summary["gaps"]
        self.front = {
            p.stem.removeprefix("front_"): json.loads(p.read_text())
            for p in sorted((root / "data").glob("front_*.json"))
        }
        sweep = root / "data" / "limits.json"
        self.sweep = json.loads(sweep.read_text()) if sweep.exists() else None
        self.gate = self._optional("gate", "g1.json")
        self.curves = self._optional("data", "curve_designs.json")
        self.explanation = self._optional("data", "curve_explanation.json")
        if MAIN not in self.gaps:
            raise MissingResult(
                f"{path} has no main case ({MAIN}), about which the texts are written"
            )
        if absent := sorted(set(self.gaps) - set(self.front)):
            raise MissingResult(f"no result file in {root / 'data'} for {', '.join(absent)}")

    def _optional(self, *parts) -> dict | None:
        path = self.root.joinpath(*parts)
        return json.loads(path.read_text()) if path.exists() else None

    def points(self, cases):
        """(case, point) of the stored points. The sweep counts as one case per limit, named
        ``limit sweep@24`` or ``limit sweep@none``."""
        for case in cases:
            if case != SWEEP:
                yield from ((case, p) for p in self.front.get(case, {}).get("points", ()))
            elif self.sweep:
                for a in self.sweep["aclr_db"]:
                    key = "none" if a is None else f"{a:g}"
                    for name, p in self.sweep["points"].items():
                        if name.split("_")[0] == key:
                            yield f"{SWEEP}@{key}", p

    def gap(self, case: str, label: str) -> dict | None:
        """Difference of two fronts as written by the report, or None if a design is absent.

        Keys: low, middle, high (at the ends and the middle of the common range), max, min (over
        the whole range), max_at, min_at, from_rate, to_rate, reached_rate.
        """
        return self.gaps.get(case, {}).get(label) or None

    def need(self, case: str, label: str) -> dict:
        g = self.gap(case, label)
        if g is None:
            raise MissingResult(f"missing in summary.json: {case} / {label}")
        return g

    def cases(self, group, label: str) -> list[str]:
        """Cases of a group for which a difference is stored."""
        return [c for c in group if self.gap(c, label) is not None]

    def span(self, cases, label: str, key: str) -> tuple[float, float]:
        """Smallest and largest value of one key over the cases that have it."""
        v = [self.need(c, label)[key] for c in self.cases(cases, label)]
        v = [x for x in v if x is not None]
        return min(v), max(v)

    def d2c(self, case: str) -> dict:
        """What the D2c search chose along one front and how its points came out."""
        return self.summary.get("d2c", {}).get(case) or {"n": 0}

    def missing_d2(self, cases) -> tuple[int, int]:
        """Targets without a D2 point although D3 has one: (all, of these proven search failures)."""
        rows = [
            e
            for e in self.summary["search_health"]["list"]
            if e["design"] == "D2" and e["case"] in cases and e["kind"] in ("max-min", "d2-d3")
        ]
        return len(rows), sum(e["kind"] == "max-min" for e in rows)

    def search_counts(self, group: str = "emission limit") -> dict:
        """Entries of the search list per kind in one group."""
        health = self.summary["search_health"]
        return health.get("counts_by_group", {}).get(group, health["counts"])

    def power(self, case: str) -> dict:
        """Permitted output powers: ``symbol`` (design values) and ``shaped`` (measured signals)."""
        p = self.summary.get("permitted_power", {}).get(case)
        if p is None:
            raise MissingResult(f"missing in summary.json: permitted_power / {case}")
        return p

    def larger_d3_gains(self, floor_db: float) -> list[tuple[str, float]]:
        """(description, largest D3 - D2 over the common range) wherever it exceeds ``floor_db``.

        Over the S-band cases with the reference saturation power (LIMITED and FREE).
        """
        out = []
        for case, entry in self.gaps.items():
            if case not in LIMITED + FREE:
                continue
            for label, g in entry.items():
                if not label.startswith("D3 - D2") or label.endswith("shaped") or not g:
                    continue
                if g["max"] > floor_db:
                    cap = label.partition(" at DC ")[2]
                    out.append((case, cap, g["max"]))
        return sorted(out, key=lambda t: -t[2])


def within(g: dict) -> float:
    """Largest distance between two fronts over their common range (dB)."""
    return max(abs(g["max"]), abs(g["min"]))


RANGE_LABELS = ("D3 - D2", "D4 - D3", "D4 - D3, shaped", "D4 - D2c, shaped")


def beyond_range(r: Results) -> list[tuple[str, str, dict]]:
    """(case, label, last) where the last point of the shorter front shows a larger distance.

    ``last`` is the difference at the last point of the shorter front. It is listed if this
    point lies beyond the common range and the value exceeds the largest one inside the range.
    """
    out = []
    for label in RANGE_LABELS:
        for c in r.cases(LIMITED, label):
            g = r.need(c, label)
            last = g.get("last")
            if (
                last
                and last["rate"] > g["to_rate"] + 1e-9
                and abs(last["value"]) > within(g) + 0.005
            ):
                out.append((c, label, last))
    return out


def side_value(last: dict) -> str:
    """The value at the last point with "at least" or "at most" where it is a limit."""
    if last["side"] == "at most":
        return f"at most {at_most(last['value'])} dB"
    value = f"{f(math.floor(last['value'] * 100 + 1e-9) / 100, 2)} dB"
    return f"{last['side']} {value}".strip()


def d2c_validation(facts: list[dict]) -> dict:
    """Sums of the validation counts of several fronts (see ``d2c_validation`` of the report)."""
    parts = [x.get("validation") or {"n": x["n"], "two_block": 0, "passed": 0} for x in facts]
    return {k: sum(v[k] for v in parts) for k in ("n", "two_block", "passed")}


def triple(g: dict, sign: bool = False) -> str:
    """The values at the low end, the middle and the end of the common range."""
    v = [f(g[k], 2, sign) for k in ("low", "middle", "high")]
    return f"{v[0]}, {v[1]} and {v[2]}"


def section_file(name: str, numbers: dict | None = None) -> str:
    """A hand-written section with its manual numbering removed (pandoc numbers the sections).

    ``{{name}}`` in the text is replaced by ``numbers[name]``; a name without a value is an error.
    """
    text = (HERE / name).read_text().strip()
    names = set(re.findall(r"\{\{(\w+)\}\}", text))
    if unknown := names - set(numbers or {}):
        raise ValueError(f"no value for {', '.join(sorted(unknown))} in {name}")
    for key in names:
        text = text.replace("{{" + key + "}}", numbers[key])
    return re.sub(r"^(#+) \d+(?:\.\d+)*\.? ", r"\1 ", text, flags=re.M)


def main_rules(r: Results | None = None) -> waveform.EmissionLimit:
    """Emission rules of the main case: those stored with its front, else those of its band."""
    front = r.front.get(MAIN, {}) if r else {}
    stored = front.get("limits", {}).get("emission")
    return waveform.EmissionLimit(**stored) if stored else scenarios.emission_limit("s8_nadir")


def has_mask(r: Results) -> bool:
    """Whether the stored main case was computed with the out-of-band emission mask as a rule."""
    stored = r.front.get(MAIN, {}).get("limits", {}).get("emission")
    return bool(stored) and stored["mask_delta_db"] is not None


def evm_rule(r: Results, case: str = MAIN) -> float | None:
    """Largest error-vector magnitude (ratio) stored as a rule of a case, or None."""
    limits = [r.front.get(case, {}).get("limits")]
    if case == SWEEP:
        limits = [p.get("limits") for _, p in r.points([SWEEP])]
    rules = [((x or {}).get("emission") or {}).get("evm_max") for x in limits]
    return next((x for x in rules if x is not None), None)


def rules_text(r: Results, case: str = MAIN) -> str:
    """The emission rules a case was computed with, in words."""
    e = (r.front.get(case, {}).get("limits") or {}).get("emission") or {"aclr_min_db": ACLR_DB}
    parts = [f"an adjacent-channel leakage ratio of at least {e['aclr_min_db']:g} dB"]
    if e.get("mask_delta_db") is not None:
        parts.append("the out-of-band emission mask")
    if e.get("evm_max") is not None:
        parts.append(f"an error-vector magnitude of at most {100 * e['evm_max']:g} % at every user")
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def evm_counts(r: Results, cases, designs=("D2", "D3", "D4")) -> dict:
    """Per design (without DC cap), summed over ``cases``: points found, points at which the
    error-vector magnitude rule binds (None if not stored), targets it leaves without a design."""
    out = {}
    for case in cases:
        for d, e in (r.summary.get("evm_rule") or {}).get(case, {}).items():
            if d not in designs:
                continue
            c = out.setdefault(d, {"found": 0, "binding": None, "stopped": 0})
            c["found"] += e["found"]
            c["stopped"] += len(e["stopped"])
            if e["binding"] is not None:
                c["binding"] = (c["binding"] or 0) + e["binding"]
    return out


def evm_binds(counts: dict) -> bool:
    return any(c["binding"] or c["stopped"] for c in counts.values())


def evm_unknown(r: Results, cases, counts: dict) -> bool:
    """The rule is set, but the records do not say at which points it binds."""
    return any(c["binding"] is None and c["found"] for c in counts.values()) or (
        not counts and any(evm_rule(r, c) is not None for c in cases)
    )


D4_EVM_NOTE = (
    "The error-vector magnitude of D4 also counts interference between the users, because D4 has no "
    "symbol streams to fit; that of the linear designs does not."
)


def design_text(name: str) -> str:
    """``D3`` or, for the record name ``D3@dc0.60``, ``D3 (DC load ≤ 0.6)``."""
    base, _, cap = name.partition("@dc")
    return f"{base} (DC load ≤ {float(cap):g})" if cap else base


def binding_text(counts: dict) -> str:
    """ "2 of 5 points of D2, ..." for the designs whose records say where the rule binds."""
    return ", ".join(
        f"{c['binding']} of {c['found']} points of {design_text(d)}"
        for d, c in counts.items()
        if c["binding"] is not None
    )


def stopped_text(counts: dict) -> str:
    return targets_text({d: c["stopped"] for d, c in counts.items() if c["stopped"]})


def evm_text(
    r: Results, cases, designs=("D2", "D3", "D4"), bounds: bool = True, lead: str = ""
) -> str:
    """Where the error-vector magnitude rule binds, and what that means for the bounds.

    ``bounds``: whether the passage quotes distances to D1c or D1g. ``lead``: words put before the
    counts, if there are any.
    """
    counts = evm_counts(r, cases, designs)
    unknown = evm_unknown(r, cases, counts)
    if not counts and not unknown:
        return ""
    text, seen, stopped = "", binding_text(counts), stopped_text(counts)
    if seen:
        text += f"The error-vector magnitude rule binds at {seen}. "
    if stopped:
        text += "Because of it" if seen else "Because of the error-vector magnitude rule"
        text += f" the search found no admissible design at {stopped} within its budget. "
    if lead and text:
        text = f"{lead} {text[0].lower()}{text[1:]}"
    if bounds and evm_binds(counts):
        text += (
            "The bounds D1c and D1g do not know this rule: where it binds, the distance of a design from "
            "its bound contains the cost of the rule. "
        )
    elif bounds and unknown:
        text += (
            "The bounds D1c and D1g do not know the error-vector magnitude rule, and the stored results do "
            "not say where it binds: the distance of a design from its bound may contain the cost of the rule. "
        )
    if any(d.startswith("D4") for d in designs):
        text += D4_EVM_NOTE
    return text.strip()


def bound_note(r: Results, cases) -> str:
    """Reservation for a distance of D2 or D3 to D1g, for the end of a sentence; empty if the
    error-vector magnitude rule does not bind for these designs in the cases quoted."""
    counts = evm_counts(r, cases, ("D2", "D3"))
    if evm_binds(counts):
        return (
            " (the bound does not know the error-vector magnitude rule, which binds at some targets here, "
            "so the distance to it contains the cost of the rule)"
        )
    if evm_unknown(r, cases, counts):
        return (
            " (the bound does not know the error-vector magnitude rule, so the distance to it may contain "
            "the cost of the rule)"
        )
    return ""


def used_points(r: Results, design: str, rate: float) -> list[tuple]:
    """The points of the main case, after pulse shaping, that set the value of a front at ``rate``.

    (rate, illumination, target, record) as the report reads the front, up to the first point at
    ``rate`` or above it; the record is the one the front takes at the target.
    """
    points = rep._series(r.front[MAIN], design, shaped=True)
    n = sum(p[0] < rate for p in points)
    return points[: n + 1]


def last_target(r: Results, design: str, rate: float) -> float:
    """Target of the last of the :func:`used_points`; infinite if no point reaches ``rate``."""
    points = used_points(r, design, rate)
    if not points or points[-1][0] < rate:
        return math.inf
    return max((p[2] for p in points if p[2] is not None), default=-math.inf)


def rule_acts(r: Results, design: str, count: dict, rate: float) -> bool:
    """Whether the error-vector magnitude rule binds at a record that sets the front up to ``rate``,
    or leaves no design at a target up to there.

    Also true if the records do not hold all the binding points that the summary counts.
    """
    stopped = r.summary["evm_rule"][MAIN][design]["stopped"]
    recs = [p["designs"].get(design) or {} for p in r.front[MAIN]["points"]]
    at = [x for x in recs if x.get("feasible") and (x.get("evm") or {}).get("binding")]
    if len(at) < (count["binding"] or 0):
        return True
    last = last_target(r, design, rate)
    used = [p[3] for p in used_points(r, design, rate)]
    return any((x.get("evm") or {}).get("binding") for x in used) or any(g <= last for g in stopped)


def advantage(r: Results) -> dict:
    """D4 - D3 of the main case after pulse shaping against the ratio of the permitted output powers.

    ``above`` and ``below``: how far the difference lies above and below the ratio at most, at the
    lowest common rate and in the middle (dB); ``off``: the larger of the two. ``rule``: the counts
    of the error-vector magnitude rule for each of D3 and D4 that it binds for or leaves without a
    design; ``unknown``: the rule is set and the records do not say where it binds; ``lowered``:
    designs of D4 below the full amplitude among those that set the values at these rates. The
    records counted are those the fronts take (:func:`used_points`), not those made for a target and
    replaced by a brighter one. ``follows``: the ratio alone may be given as the reason.
    That needs agreement within ``POWER_TOL_DB``, no entry in ``rule`` (the ratio does not know it)
    and D4 at the full amplitude.
    """
    gap, ratio = r.need(MAIN, "D4 - D3, shaped"), r.power(MAIN)["shaped"]["ratio_db"]
    counts = evm_counts(r, [MAIN], ("D3", "D4"))
    off = [gap[k] - v for k in ("low", "middle") for v in ratio]
    out = {"above": max(off), "below": -min(off), "off": max(abs(v) for v in off)}
    middle = 0.5 * (gap["from_rate"] + gap["to_rate"])
    binds = {d: c for d, c in counts.items() if evm_binds({d: c})}
    out["rule"] = {d: c for d, c in binds.items() if rule_acts(r, d, c, middle)}
    out["unknown"] = not binds and evm_unknown(r, [MAIN], counts)
    used = {id(p[3]): p[3] for p in used_points(r, "D4", middle)}.values()
    out["lowered"] = sum((x.get("amplitude_factor") or 1.0) < 1.0 for x in used)
    other = out["rule"] or out["unknown"] or out["lowered"]
    return out | {"follows": out["off"] <= POWER_TOL_DB and not other}


def causes(a: dict) -> tuple[list[str], list[str]]:
    """What besides the power ratio acts on D4 - D3: (what fits the sign of the deviation, the rest).

    Entries: ``D3`` and ``D4`` for the error-vector magnitude rule at this design, ``unknown`` for a
    rule without stored counts, ``lowered`` for points of D4 at a lower amplitude. What costs D3
    illumination raises the difference, what costs D4 illumination lowers it.
    """
    up, down = a["above"] > POWER_TOL_DB, a["below"] > POWER_TOL_DB
    acts = {d: up if d == "D3" else down for d in a["rule"]}
    acts |= {"unknown": up or down} if a["unknown"] else {}
    acts |= {"lowered": down} if a["lowered"] else {}
    return [k for k, fits in acts.items() if fits], [k for k, fits in acts.items() if not fits]


def _cause(a: dict, names: list[str], counts: bool, again: bool = False) -> str:
    """Clause that says where the entries ``names`` of :func:`causes` act; ``again``: the
    error-vector magnitude rule was introduced before."""
    parts, rule = [], {d: a["rule"][d] for d in names if d in a["rule"]}
    if rule:
        seen = binding_text({d: c for d, c in rule.items() if c["binding"]})
        does = [f"binds at {seen}"] if seen else []
        if stopped := stopped_text(rule):
            does.append(f"is met by no design found at {stopped}")
        if not counts:
            every = [d for d, c in rule.items() if c["binding"] and c["binding"] == c["found"]]
            some = [d for d in rule if d not in every]
            where = [f"at some targets of {' and '.join(some)}"] if some else []
            where += [f"at all targets of {' and '.join(every)}"] if every else []
            does = [f"acts {' and '.join(where)}"]
        parts.append(
            (
                "the rule "
                if again
                else "the error-vector magnitude rule, which this ratio does not contain, "
            )
            + " and ".join(does)
            + " in the main case"
        )
    if "unknown" in names:
        parts.append(
            "the results do not say where the error-vector magnitude rule binds, which this ratio does not "
            "contain"
        )
    if "lowered" in names:
        parts.append(
            f"D4 transmits below the amplitude its drive cap allows at {a['lowered']} "
            f"point{'s' if a['lowered'] > 1 else ''} that set{'' if a['lowered'] > 1 else 's'} these values"
        )
    return ", and ".join(parts)


def cause_text(a: dict, counts: bool = True) -> str:
    """Sentences for an advantage of D4 that is not put down to the power ratio alone.

    ``counts``: name the numbers of points (left out in the abstract). Without the last full stop.
    """

    def sentence(text):
        return text[0].upper() + text[1:]

    fits, rest = causes(a)
    if a["off"] <= POWER_TOL_DB:
        return (
            f"The difference is within {at_most(a['off'])} dB of this ratio at the low and middle rates of the main case. "
            f"{sentence(_cause(a, rest, counts))}; no net effect on the difference is visible at these rates"
        )
    sides = [
        f"up to {at_most(a[side])} dB {side}"
        for side in ("above", "below")
        if a[side] > POWER_TOL_DB
    ]
    text = f"At the low and middle rates of the main case the difference lies {' and '.join(sides)} this ratio"
    if not fits:
        text += ", and the ratio alone does not explain it"
    if fits:
        text += f". {sentence(_cause(a, fits, counts))}; this can contribute to the deviation"
    if rest:
        again = any(d in a["rule"] for d in fits)
        text += f". {sentence(_cause(a, rest, counts, again))}; this acts in the opposite direction"
    return text


def more_text(x: float, nd: int = 1) -> str:
    """ "2.0 dB more" or "0.3 dB less"."""
    return f"{f(abs(x), nd)} dB {'more' if x >= 0 else 'less'}"


def behind_text(gap: dict) -> str:
    """Sentence for the rates at which D4 lies below D3 although the middle rate does not say so.

    The value at the lowest common rate if its sign is not that of the middle one, and the smallest
    one over the range if it is negative and below both. Empty if there is nothing to add.
    """
    text, low, middle = "", gap["low"], gap["middle"]
    if min(low, middle) < -0.005 <= max(low, middle):
        text += (
            f" At the lowest common rate the constant envelope gives {more_text(low, 2)} illumination than the "
            "amplifier-aware design."
        )
    if gap["min"] < min(low, middle, 0.0) - 0.005:
        text += (
            f" At some common rate the constant envelope gives {at_most(-gap['min'])} dB less than the "
            "amplifier-aware design."
        )
    return text


def linear_gain_text(r: Results) -> str:
    """The Ku-band cases in which D3 and D2 are further apart than in the main case: D3 - D2 at symbol
    rate and, if stored, D4 - D3 after pulse shaping, each at the lowest common rate and in the middle."""
    most = within(r.need(MAIN, "D3 - D2"))
    cases = [c for c in r.cases(KU, "D3 - D2") if within(r.need(c, "D3 - D2")) > most + 0.005]
    if not cases:
        return ""
    names = [re.search(r"Rapp s = \d", CASE_TEXT[c])[0] for c in cases]

    def two(label):
        gaps = [(n, r.gap(c, label)) for n, c in zip(names, cases, strict=True)]
        v = [(n, f(g["low"], 2, True), f(g["middle"], 2, True)) for n, g in gaps if g]
        parts = [
            f"{v[0][1]} dB at the lowest common rate and {v[0][2]} dB in the middle ({v[0][0]})"
        ]
        return join([*parts, *(f"{a} and {b} dB ({n})" for n, a, b in v[1:])])

    text = (
        " In Ku band the amplifier-aware (D3) and the distortion-unaware precoder (D2) are further apart than "
        f"in the main case: at symbol rate D3 − D2 is {two('D3 - D2')}"
    )
    if r.gap(cases[0], "D4 - D3, shaped"):
        text += f"; after pulse shaping D4 − D3 is {two('D4 - D3, shaped')}"
    return text + "."


def calibration_facts(r: Results, cases, capped: bool = True) -> dict:
    """What the calibration of D2, D3 and D4 on their pulse-shaped signals did, over all records,
    or, with ``capped=False``, over those without a DC cap.

    ``n`` designs with a calibration (``capped``: some under a DC cap), ``below`` and ``above``:
    smallest and largest measured SINDR against the target (dB); ``over``: per design, points more
    than ``CAL_WINDOW_DB`` above it; ``idle``: how many of them the records mark as inside the
    window, because the SINDR aim no longer acts on the design, and ``idle_d2`` those of these that
    are D2 where the error-vector magnitude rule binds; ``far``: (case, record name, target, measured
    value) of the points at which this rule binds and the kept design measures more than
    ``study.EVM_CLOSE`` below it;
    ``outside``: designs that the records mark as outside a window whose setting still acts;
    ``designs``: numbers of designs per point, sorted; ``block``: largest difference between the
    SINDR of the calibration measurement and of the reported block for D2 and D3 (dB); ``worth``:
    what the windows for the SINDR and the error-vector magnitude are worth in illumination along
    the fronts (dB, largest value, None if not stored); ``lowered``: (case, record name, target,
    factor, distance to the next larger amplitude tried in dB of output power, what the report found
    there) of the D4 points below the full amplitude, the last two None if the summary does not hold
    them; ``worth_at``: (value, record name, target, case) of the second window per point, largest
    first;
    ``d4`` points of D4, ``loose`` of them from a block solver that missed its own aim or limit;
    ``d3`` points of D3 that had D2 as a candidate, ``taken`` of them that are this D2; ``short``
    and ``silent``: per record name the targets at which no design was found that reaches the target
    after pulse shaping, and those without a stored reason.
    """
    out = {"n": 0, "below": None, "above": None, "over": {}, "outside": 0, "designs": []}
    out |= {"block": None, "lowered": [], "d4": 0, "loose": 0, "d3": 0, "taken": 0}
    out["capped"] = False
    listed = r.summary["calibration"].get("d4_next_larger_amplitude", [])
    larger = {(case, name, where): seen for case, name, where, _, seen in listed}
    out |= {"short": {}, "silent": {}, "idle": 0, "idle_d2": 0, "far": []}
    errors, blocks = [], []
    for case, p in r.points(cases):
        for name, rec in p["designs"].items():
            base, cal = name.split("@")[0], rec.get("calibration") or {}
            if base not in ("D2", "D3", "D4") or ("@" in name and not capped):
                continue
            if not rec.get("feasible"):
                if rec.get("reason") == study.SINDR_REASON:
                    out["short"][name] = out["short"].get(name, 0) + 1
                elif cal and "reason" not in rec:
                    out["silent"][name] = out["silent"].get(name, 0) + 1
                continue
            factor = rec.get("amplitude_factor") or 1.0
            if factor < 1.0:
                name_, _, limit = case.partition("@")
                where = f"{p['gamma_db']:.2f}" + (f" (limit {limit} dB)" if limit else "")
                seen = larger.get((name_, name, where))
                step = seen["db"] if seen else None
                out["lowered"].append((case, name, p["gamma_db"], factor, step, seen))
            out["d4"] += "converged" in rec
            out["loose"] += rec.get("converged") is False
            out["d3"] += "taken" in rec
            out["taken"] += rec.get("taken") == "D2"
            if cal.get("sindr_measured_db") is None:
                continue
            out["capped"] |= "@" in name
            evm = rec.get("evm") or {}
            seen = evm.get("calibration_measured")
            if evm.get("binding") and seen is not None:
                if seen < (1.0 - study.EVM_CLOSE) * evm["rule"]:
                    out["far"].append((case, name, p["gamma_db"], seen))
            errors.append(cal["sindr_measured_db"] - p["gamma_db"])
            if errors[-1] > CAL_WINDOW_DB + 1e-9:
                out["over"][base] = out["over"].get(base, 0) + 1
                idle = cal.get("in_window") is True
                out["idle"] += idle
                out["idle_d2"] += idle and base == "D2" and bool(evm.get("binding"))
            out["outside"] += cal.get("in_window") is False
            out["designs"].append(cal["designs"])
            if base != "D4":
                blocks.append(abs(rec["shaped"]["min_sindr_db"] - cal["sindr_measured_db"]))
    if errors:
        out |= {"n": len(errors), "below": min(errors), "above": max(errors)}
        out |= {"designs": sorted(out["designs"]), "block": max(blocks, default=None)}
    stored = r.summary["calibration"].get("window_worth", {})
    worth = [w for c in cases for w in stored.get(c, {}).values()]
    out["worth"] = {
        k: max((w[k][1] for w in worth if w[k] is not None), default=None) for k in ("sindr", "evm")
    }
    at = []
    for c in cases:
        for p in r.front.get(c, {}).get("points", ()):
            for name in stored.get(c, {}):
                w = rep._window_worth({"points": [p]}, name)
                if w and w["evm"]:
                    at.append((w["evm"][1], name, p["gamma_db"], c))
    out["worth_at"] = sorted(at, key=lambda e: -e[0])
    return out


def by_front(points) -> dict:
    """{(case, record name): [(target, value), ...]} of the lists in :func:`calibration_facts`."""
    out = {}
    for case, name, g, value, *_ in points:
        out.setdefault((case, name), []).append((g, value))
    return out


def step_db(lowered) -> list[float] | None:
    """Smallest and largest distance of these D4 points to the next larger amplitude tried, in dB of
    output power, as the report found it in the stored trials; None without a stored value."""
    v = [entry[4] for entry in lowered if entry[4] is not None]
    return [min(v), max(v)] if v else None


def targets_text(counts: dict) -> str:
    """ "2 targets of D2, 1 target of D4 (DC load ≤ 0.6)"."""
    return ", ".join(
        f"{n} target{'s' if n > 1 else ''} of {design_text(d)}" for d, n in counts.items()
    )


def worth_place(c: dict) -> str:
    """Where the largest worth of the window of the error-vector magnitude lies, and the largest at all
    other targets; empty if it does not stand out or the points do not say."""
    at, most = c["worth_at"], c["worth"]["evm"]
    if not at or abs(at[0][0] - most) > 1e-9:
        return ""
    _, name, target, case = at[0]
    rest = max((v for v, _, g, k in at if (g, k) != (target, case)), default=0.0)
    if rest > 0.5 * most:
        return ""
    return (
        f" ({design_text(name)} at the target of {f(target)} dB, {case_text(case)}; at every other target at "
        f"most {at_most(rest)} dB)"
    )


def larger_amplitude_text(lowered) -> str:
    """What the search of D4 saw at the next larger amplitude, for the points below the full one."""
    step, seen = step_db(lowered), [e for e in lowered if e[4] is not None]
    if not step:
        return ""

    def place(e):
        name = design_text(e[1])
        return f"{f(e[2])} dB, {case_text(e[0])}" + (f", {name[4:-1]}" if "@" in e[1] else "")

    far = max(seen, key=lambda e: e[4])
    text = f"The next larger amplitude tried is {values(step)} dB of output power higher"
    if step[1] - step[0] > 0.1:
        text += f" (largest at {place(far)})"
    dimmer = [e for e in seen if e[5]["admissible"]]
    if dimmer:
        many = f"{len(dimmer)} of these {len(seen)} targets"
        where = many if len(dimmer) < len(seen) else "each of these targets"
        text += f"; at {where} it has an admissible design that illuminates less"
    text += ". "
    if lowest := [e for e in seen if e[5]["lowest"]]:
        text += (
            "The stored amplitude is the lowest one tried at "
            + "; ".join(place(e) for e in lowest)
            + ", so a still lower one was not examined there. "
        )
    return text


def calibration_text(r: Results, cases, fronts: bool = True, brief: bool = False) -> str:
    """At which measured SINDR the designs are compared, and what the calibration leaves open; empty
    for results without a calibration. ``fronts``: the cases are fronts, not targets of the sweep;
    ``brief``: without the explanations, which the first section of the results gives."""
    c = calibration_facts(r, cases)
    text = ""
    if c["n"]:
        n, worth, over = c["designs"], c["worth"], c["over"]
        window = f"{CAL_WINDOW_DB:g} dB window"
        if brief:
            text += (
                "*Calibration of these cases.* The measured SINDRs of D2, D3 and D4 agree with the target to "
                f"within the {window}"
            )
        else:
            text += (
                "D2, D3 and D4 are calibrated on their pulse-shaped signals (Section 3). Designs made for one "
                f"target agree in measured SINDR to within the {window} of the calibration"
            )
        if over:
            which = ", ".join(f"{d}: {k}" for d, k in over.items())
            text += (
                f", except at {sum(over.values())} of the {c['n']} points ({which}), where a design exceeds its "
                "target by more"
            )
        text += (
            ". On the calibration measurement the smallest SINDR over the users lies "
            f"{values((c['below'], c['above']), 2, True)} dB from its target over the {c['n']} points"
            + (", those under a DC cap included. " if c["capped"] else ". ")
        )
        if c["idle"]:
            text += (
                f"At {c['idle']} of the points above the window the SINDR aim no longer sets the design, and a "
                "lower aim would not bring it back to the target"
            )
            if c["idle_d2"]:
                text += (
                    f" (D2 where the error-vector magnitude rule binds: {c['idle_d2']}; only a larger back-off or "
                    "margin lowers the error of D2)"
                )
            text += ". "
        if not (fronts and brief):
            text += (
                "In a comparison at one target, an illumination difference that a change of the SINDR within the "
                "window would cause is not resolved"
                + (
                    f" (up to {at_most(worth['sindr'])} dB along these fronts)"
                    if worth["sindr"] is not None
                    else ""
                )
                + (
                    ", and a point that exceeds its target by more is at another SINDR. "
                    if over
                    else ". "
                )
            )
        if fronts and not brief:
            text += (
                "The fronts are compared at equal achieved rate instead, where an exceeded target moves a "
                "point along its front. "
            )
        if worth["evm"] is not None:
            text += (
                "Where the limit on the error-vector magnitude acts on the kept design, the calibration may end "
                f"up to {100 * study.EVM_CLOSE:g} % below the rule; this is worth up to {at_most(worth['evm'])} dB of illumination "
                "along these fronts"
                + worth_place(c)
                + ", and differences of this size between designs are not resolved there. "
            )
        if c["far"]:
            text += (
                f"At {len(c['far'])} of the {c['n']} points the error-vector magnitude rule binds and the kept "
                f"design measures more than {100 * study.EVM_CLOSE:g} % below it, because the limit does not act on "
                "this design or the budget of designs ended first (target, in brackets the measured value): "
                + "; ".join(
                    f"{case_text(case)}, {design_text(name)}: "
                    + ", ".join(f"{f(g)} dB ({f(100 * v, 1)} %)" for g, v in points)
                    for (case, name), points in by_front(c["far"]).items()
                )
                + ". "
            )
        if c["block"] is not None:
            text += (
                "After pulse shaping, tables and figures show D2 and D3 on a shorter block of symbols, whose "
                f"smallest SINDR differs from the calibrated one by up to {at_most(c['block'])} dB. "
            )
        text += f"Designs made per point: {values((n[0], n[-1]), 0)}. "
    if c["outside"]:
        text += (
            f"{c['outside']} of the {c['n']} kept designs ended outside a window whose setting still acts, so a "
            "better design of the same kind may exist there. "
        )
    if c["taken"]:
        text += (
            f"At {c['taken']} of {c['d3']} points D3 is the D2 design of the same point, which is one of its "
            "candidates. "
        )
    if c["short"]:
        text += (
            "No design was found within the budget that reaches the SINDR target after pulse shaping at "
            f"{targets_text(c['short'])}. "
        )
    if c["silent"]:
        text += (
            "No design was found that meets even the requirements of its own symbol-rate model at "
            f"{targets_text(c['silent'])}. "
        )
    if c["lowered"]:
        text += (
            "At the following targets no admissible D4 design was found within the budget at the amplitude its "
            "cap allows, and D4 is stored at the given share of it: "
            + "; ".join(
                case_text(case)
                + (f", {design_text(name)[4:-1]}" if "@" in name else "")
                + ": "
                + ", ".join(f"{f(g)} dB ({factor:g})" for g, factor in points)
                for (case, name), points in by_front(c["lowered"]).items()
            )
            + ". "
        )
        text += larger_amplitude_text(c["lowered"])
    if c["loose"]:
        text += (
            f"At {c['loose']} of {c['d4']} points of D4 the block solver missed its own aim or limit in some block. "
            "These are settings of the calibration; the points are admissible on their measured values. "
        )
    return text.strip()


def evm_above(r: Results, cases) -> dict:
    """Per design: points whose reported block is above the error-vector magnitude rule of the case.

    ``n`` of ``points``, ``largest`` value relative to the rule. The calibration measurement, on which
    compliance is judged where a record has one, is another block for D2 and D3.
    """
    out = {}
    for case in cases:
        rule = evm_rule(r, case)
        for p in r.front.get(case, {}).get("points", ()) if rule is not None else ():
            for name, rec in p["designs"].items():
                seen = (rec.get("shaped") or {}).get("evm_max")
                base = name.split("@")[0]
                if base not in ("D2", "D3", "D4") or not rec.get("feasible") or seen is None:
                    continue
                e = out.setdefault(base, {"n": 0, "points": 0, "largest": 0.0})
                e["points"] += 1
                e["n"] += seen > rule
                e["largest"] = max(e["largest"], seen / rule)
    return {d: e for d, e in out.items() if e["n"]}


def missing_in_results(r: Results, lim: dict) -> list[str]:
    """What sections_model.md and sections_designs.md describe and the stored main case lacks."""
    front = r.front.get(MAIN, {})
    out = []
    if not has_mask(r):
        out.append("without the out-of-band emission mask")
    if evm_rule(r) is None:
        out.append("without the rule on the error-vector magnitude")
    if not calibration_facts(r, [MAIN])["n"]:
        out.append("without the calibration of D2, D3 and D4 on their pulse-shaped signals")
    stored = (front.get("limits") or {}).get("gauss_drive_db")
    if stored is not None and abs(stored - lim["p2"]["drive_db"]) > 0.05:
        out.append(
            f"with a Gaussian drive cap of {f(stored)} dB in place of {f(lim['p2']['drive_db'])} dB"
        )
    return out


def design_numbers(r: Results | None = None) -> dict:
    """The settings of the calibration that ``sections_designs.md`` and ``sections_limits.md`` quote.

    The block lengths are those stored with the main case; without them, those the study uses.
    """
    run = (r.front.get(MAIN, {}).get("run") if r else None) or {}
    default = inspect.signature(study.point).parameters["shaped_symbols"].default
    reported = run.get("linear_shaped_symbols", default)
    steps = study.AMPLITUDE_FACTORS
    fine = min(a - b for a, b in zip(steps, steps[1:], strict=False)) / 2**study.AMPLITUDE_HALVINGS
    step = [20.0 * math.log10(1.0 + fine / x) for x in (steps[0] - fine, steps[-1])]
    return {
        "report_symbols": f"{reported}",
        "cal_symbols": f"{run.get('calibration_symbols', study.EVM_BLOCK * reported)}",
        "cal_window_db": f"{CAL_WINDOW_DB:g}",
        "evm_window": f"{100 * study.EVM_CLOSE:g}",
        "amplitudes": " and then ".join(f"{v:g}" for v in steps[1:]),
        "halvings": {1: "once", 2: "twice"}.get(
            study.AMPLITUDE_HALVINGS, f"{study.AMPLITUDE_HALVINGS} times"
        ),
        "amplitude_step": f"{fine:g}",
        "amplitude_step_db": values((min(step), max(step))),
    }


def model_numbers(lim: dict, r: Results | None = None) -> dict:
    """The numbers of the hand-written sections: drive limits and rules of the model, and the
    settings of the calibration (:func:`design_numbers`).

    Without a stored rule on the error-vector magnitude its value is the one the model has in the
    study; :func:`missing_in_results` then makes the paper say that the results lack the rule.
    """
    p2 = lim["p2"]
    return design_numbers(r) | {
        "aclr_db": f"{ACLR_DB:g}",
        "drive_db": f(p2["drive_db"]),
        "p_g": f(p2["p_g"]),
        "p_c": f(p2["p_c"]),
        "ce_obo_db": f(p2["ce_obo_db"]),
        "ratio_db": f(p2["ratio_db"]),
        "evm_max": f"{100 * ((evm_rule(r) if r else None) or waveform.EVM_QPSK):g}",
    }


def drive_limit_values(r: Results | None = None) -> dict:
    """Symbol-rate design values of the drive limits of the main case (:func:`main_rules`).

    They follow from the leakage ratio and the mask; the error-vector magnitude is no drive cap.
    """
    out, rules = {}, dataclasses.replace(main_rules(r), evm_max=None)
    for key, amp in (("p2", pa.Rapp(2.0)), ("p3", pa.Rapp(3.0))):
        lim = study.drive_limits(amp, rules)
        p_g = float(pa.output_power(amp, lim.p_gauss))
        useful = float(abs(pa.bussgang_gain(amp, lim.p_gauss)) ** 2 * lim.p_gauss)
        out[key] = {
            "drive_db": db(lim.p_gauss),
            "compression_db": -db(useful / lim.p_gauss),
            "sdr_db": db(useful / (p_g - useful)),
            "p_g": p_g,
            "p_c": float(lim.a_out**2),
            "ce_obo_db": -db(lim.a_out**2),
            "ratio_db": db(lim.a_out**2 / p_g),
        }
    return out


def dc_signs(r: Results, case: str) -> dict:
    """The comparisons at equal DC power of one case, reduced to what may be quoted.

    ``capped``: D4 - D3 under the largest DC cap, after shaping if stored. ``low`` and ``middle``:
    the two estimates of the comparison with resized amplifiers, sorted; None if one is missing.
    No value is given for the high-rate end, where the estimates do not agree.
    """
    caps = r.front[case]["spec"].get("caps") or []
    capped = None
    if caps:
        label = f"D4 - D3 at DC {caps[0]:g}"
        capped = r.gap(case, label + ", shaped") or r.gap(case, label)
    a = r.gap(case, "D4 - D3 per unit DC power, shaped")
    b = r.gap(case, "D4 - D3 resized, noise-limited, shaped")
    pair = {}
    for key in ("low", "middle"):
        v = [g[key] for g in (a, b) if g is not None and g[key] is not None]
        pair[key] = sorted(v) if len(v) == 2 else None
    return {"cap": caps[0] if caps else None, "capped": capped, **pair}


def variants(r: Results) -> list[tuple[str, str]]:
    """(what is changed, to what) for the variants of the main case that are stored."""
    stored = r.cases(LIMITED, "D4 - D3, shaped")

    def values_of(options):
        return [text for case, text in options if case in stored]

    out = []
    if v := values_of((("s8_nadir_p3_k4", "Rapp $s = 3$"), ("s8_nadir_soft_k4", "soft limiter"))):
        out.append(("the amplifier model", f"a sharper amplifier ({', '.join(v)})"))
    if v := values_of((("s8_nadir_p2_k2", "two"), ("s8_nadir_p2_k7", "seven"))):
        out.append(("the number of users", f"{' or '.join(v)} users"))
    for case, what, text in (
        ("s16_nadir_p2_k4", "the array size", "a 16 × 16 array"),
        ("s8_mid_p2_k4", "the cell position", f"a {rep.cell_text('s8_mid')}"),
        (FIXED, "the terminal class", "fixed terminals"),
    ):
        if case in stored:
            out.append((what, text))
    return out


def join(parts) -> str:
    """ "a, b and c"."""
    parts = list(parts)
    return " and ".join([", ".join(parts[:-1]), parts[-1]] if len(parts) > 1 else parts)


def largest_low_middle(r: Results, cases) -> dict | None:
    """The case with the largest D3 - D2 (in size) at the lowest common and the middle rate, against the
    largest one of the other cases; None if the two print the same or there is one case only.

    ``case``, ``key`` (``low`` or ``middle``), ``rate`` (bit/s/Hz), ``margins_db`` (link margins of the
    terminals of the case), ``db`` (its size), ``others`` (how many), ``others_db``.
    """
    size = {c: max((abs(r.need(c, "D3 - D2")[k]), k) for k in ("low", "middle")) for c in cases}
    top = max(size, key=size.get)
    rest = [v for c, (v, _) in size.items() if c != top]
    if not rest or at_most(max(rest)) == at_most(size[top][0]):
        return None
    g, key = r.need(top, "D3 - D2"), size[top][1]
    return {
        "case": top,
        "key": key,
        "rate": g["from_rate"] if key == "low" else 0.5 * (g["from_rate"] + g["to_rate"]),
        "margins_db": scenarios.REFERENCE[r.front[top]["spec"]["key"]][1].margins_db,
        "db": size[top][0],
        "others": len(rest),
        "others_db": max(rest),
    }


def largest_text(r: Results, cases, brief: bool = False, sentence: bool = False) -> str:
    """Where the largest D3 - D2 at low and middle rates is found: a clause on "this value", to follow it
    directly, or a ``sentence`` that repeats the value, for places where other values stand in between.
    """
    e = largest_low_middle(r, cases)
    if e is None:
        return ""
    where = "the variant with link margins" if e["margins_db"] else "one case"
    place = f"{RATE_NAME[e['key']]}, {f(e['rate'], 3)} bit/s/Hz"
    if not brief:
        place = f"{CASE_TEXT[e['case']]}, at the {place}"
    text = (
        f"belongs to {where} ({place}), and the other {e['others']} cases stay at or below "
        f"{at_most(e['others_db'])} dB"
    )
    if sentence:
        value = f"The value of {at_most(e['db'])} dB for the low and middle rates"
        return f"{value} {text} at their low and middle rates. "
    return f"this value {text}"


def variant_notes(r: Results) -> str:
    """What the variants change besides what their name says, from the metadata of the stored fronts."""
    stored, meta = r.cases(LIMITED, "D4 - D3, shaped"), {c: fr["meta"] for c, fr in r.front.items()}
    main, out = meta[MAIN], []

    def snr(case):
        return f"full-beam signal-to-noise ratio is {f(meta[case]['full_beam_snr_db'], 1)} dB"

    mid, large = "s8_mid_p2_k4", "s16_nadir_p2_k4"
    if mid in stored:
        margins = scenarios.REFERENCE["s8_mid"][1].margins_db
        out.append(
            f"The variant with the {rep.cell_text('s8_mid')} also has {f(margins)} dB of link margins (3 dB for "
            "shadowing and 2.2 dB for scintillation as in TR 38.821, whose link budget is for 30° elevation, and "
            f"0.07 dB for the atmosphere); its {snr(mid)}, against {f(main['full_beam_snr_db'], 1)} dB in the main case."
        )
    if large in stored:
        out.append(
            f"The 16 × 16 array has the Set-1 EIRP density of TR 38.821, {scenarios.S16.eirp_density_dbw_per_mhz:g} "
            f"dBW/MHz in place of {scenarios.S8.eirp_density_dbw_per_mhz:g} dBW/MHz. At the same reference back-off of "
            f"{meta[large]['reference_obo_db']:g} dB this gives {f(meta[large]['p_sat_w'])} W of saturation power per "
            f"element in place of {f(main['p_sat_w'])} W; the {snr(large)}, and the users are closer together, "
            "because their spacing is 1.5 beamwidths of a narrower beam."
        )
    if FIXED in stored:
        own, hand = scenarios.FIXED, scenarios.HANDHELD
        out.append(
            f"The fixed terminals have an antenna gain of {own.rx_gain_dbi:g} dBi in place of {hand.rx_gain_dbi:g} dBi "
            f"and a noise figure of {own.noise_figure_db:g} dB like the handheld ones. They are an assumption of this "
            f"study and no 3GPP terminal, and give a case with a high signal-to-noise ratio: the {snr(FIXED)}."
        )
    return " ".join(out) + " " if out else ""


def results_section(r: Results, lim: dict) -> str:
    out = ["# Results", ""]
    out += _scenario_text(r, lim)
    out += _linear_text(r, lim)
    out += _envelope_text(r)
    out += _clipping_text(r)
    out += _limit_text(r)
    out += _dc_text(r)
    out += _ku_text(r)
    out += _sensitivity_text(r)
    out += _checks_text(r)
    out += _evm16_text(r)
    out += _curves_section(r)
    return "\n".join(out)


READING_SMALL_DB = 0.05  # a front that changes by less than this is called unchanged


def reading_counts(r: Results, case: str) -> dict:
    """Per design of a case, without the DC-capped variants: the number of targets at which its front
    takes another design than the one made for the target, and the largest gain in illumination (dB)
    from it."""
    by = r.summary["front_reading"].get(case, {})
    out = {}
    for name in ("D2", "D2c", "D3", "D4"):
        gains = [e["taken_db"] - e["own_db"] for e in by.get(name, [])]
        out[name] = {"n": len(gains), "gain_db": max(gains, default=0.0)}
    return out


def _reading_case(r: Results, case: str) -> str | None:
    counts = reading_counts(r, case)
    large = {d: c for d, c in counts.items() if c["gain_db"] >= READING_SMALL_DB}
    if not large:
        return None
    parts = [
        f"{d} at {c['n']} of its targets, by at most {at_most(c['gain_db'])} dB"
        for d, c in large.items()
    ]
    return f"{' and '.join(parts)} ({CASE_TEXT[case]})"


def d2c_below_text(r: Results) -> str:
    """Where and by how much the front of D2c still reads below that of D2; empty where it does not."""
    below = r.summary.get("front_reading_d2c_below_d2") or {}
    targets, most = below.get("targets"), below.get("at_equal_rate")
    if not targets and not most:
        return ""

    def at(e):
        return f"{at_most(e['lower_by_db'])} dB ({case_text(e['case'])}{cap(e)}"

    def cap(e):
        return f", {design_text(e['design'])[5:-1]}" if "@" in e["design"] else ""

    text = " After pulse shaping the front of D2c still reads below that of D2 at some places."
    if targets:
        far = max(targets, key=lambda e: e["lower_by_db"])
        n = len({e["case"] for e in targets})
        text += (
            f" At {len(targets)} target{'s' if len(targets) > 1 else ''} in {n} case{'s' if n > 1 else ''} it does "
            f"so by at most {at(far)}, target {f(far['target_db'])} dB)"
        )
        if all(e["refused"] for e in targets):
            text += (
                ": the design that the front of D2 shows there does not count for D2c, because its reported "
                "block reads short of the leakage ratio or the mask or it misses its target or a rule as measured"
            )
        text += "."
    if most:
        text += (
            f" At equal rate it does so by at most {at(most)}, {f(most['rate'])} bit/s/Hz); there also because "
            "the points of the two fronts can sit at different rates and are joined by straight lines."
        )
    return text


def _views_text(r: Results) -> str:
    """The reading goes by the measured illumination; what that means for the two other views."""
    lower = r.summary.get("front_reading_lower") or {}
    parts = [
        f"by at most {at_most(max(e['lower_by_db'] for e in lower[k]))} dB {what}"
        for k, what in (("symbol rate", "at symbol rate"), ("per DC power", "per unit DC power"))
        if lower.get(k)
    ]
    if not parts:
        return ""
    return (
        " The design is chosen by its illumination after pulse shaping where that is measured; the other values "
        "of the same design can therefore lie below those of the design made for the target, here "
        f"{' and '.join(parts)}."
    )


def _reading_text(r: Results) -> str:
    """How a front is read (the rule of the report), and where that changes a stored front by more
    than a trifle."""
    text = report_text(
        rep.READING_RULE,
        (
            (" (with or without a DC cap) therefore take", " therefore take"),
            (
                "The tables of each case further down list every design as it was computed for its own target.",
                "The variants under a DC cap are read in the same way. The results file also lists every design as "
                "it was computed for its own target.",
            ),
        ),
    ).strip()
    cases = [c for c in (MAIN, *LIMITED, *KU, *SENSITIVITY, *FREE) if c in r.gaps]
    changed = [x for c in dict.fromkeys(cases) if (x := _reading_case(r, c))]
    if changed:
        text += " This raises the front of " + "; of ".join(changed) + "."
        text += f" No other front of these cases changes by {READING_SMALL_DB:g} dB or more."
    else:
        text += (
            f" In the cases reported here no front changes by {READING_SMALL_DB:g} dB or more "
            "through this."
        )
    if changed:
        text += " The designs under a DC cap are not counted here."
    return text + _views_text(r) + d2c_below_text(r)


def _rates_text(r: Results) -> str:
    """Start, middle and end of the common ranges of the main S-band and the main Ku-band case."""
    parts = []
    for case, what in ((MAIN, "main case"), (KU[0], "Ku-band case with Rapp $s = 2$")):
        seen = []
        for label in RANGE_LABELS:
            if g := r.gap(case, label):
                rates = (g["from_rate"], 0.5 * (g["from_rate"] + g["to_rate"]), g["to_rate"])
                name = label.replace(" - ", " − ").removesuffix(", shaped")
                level = "after pulse shaping" if label.endswith("shaped") else "at symbol rate"
                seen.append(f"{join(f(x) for x in rates)} for {name} {level}")
        if seen:
            parts.append(f"In the {what} these three rates are, in bit/s/Hz, {'; '.join(seen)}.")
    return " ".join(parts)


def _range_text(r: Results) -> str:
    """Definition of the common range (that of the report), with what it leaves out."""
    text = "Two fronts are compared at equal rate over their common range. " + report_text(
        rep.COMMON_RANGE,
        (
            (
                "Every row has its own common range, that of its two designs at its level.",
                "Every difference has its own common range, that of its two designs at its level (symbol rate or "
                "after pulse shaping).",
            ),
            (" (`from rate`)", ""),
            (" (`to rate`)", ""),
            ("`low`, `middle` and `end` are", "“Low”, “middle” and “end” are"),
            ("values of different rows", "values of different pairs of designs"),
        ),
    )
    text = (
        text.strip()
        + " "
        + _rates_text(r)
        + " From the end of the range to the last point of the shorter front the longer front is known only by a "
        "chord between two points, so this last piece is not part of the range; statements such as “over the "
        "common range” and “at any common rate” refer to the range so defined."
    )
    beyond = beyond_range(r)
    if beyond:
        text += (
            " If the longer front is read on that chord, the two fronts are further apart at the last point of "
            "the shorter one than anywhere inside the range for "
            + "; ".join(
                f"{label.replace(' - ', ' − ').replace(', shaped', ' after pulse shaping')}, "
                f"{CASE_TEXT[c]}: {side_value(last)}"
                for c, label, last in beyond
            )
            + '. "At least" and "at most" hold if the longer front bends down between its two points.'
        )
    return text


def _scenario_text(r: Results, lim: dict) -> list[str]:
    p2, power, changed = lim["p2"], r.power(MAIN), variants(r)
    payload = scenarios.S8
    shaped = power["shaped"]
    return [
        "## Scenario and drive limits",
        "",
        f"The main case is an 8 × 8 array at 600 km and {payload.carrier_hz / 1e9:g} GHz with "
        f"{payload.bandwidth_hz / 1e6:g} MHz of bandwidth, a cell at nadir, "
        "four handheld users 1.5 beamwidths apart and one sensing direction between them. "
        + (f"Variants change {join(what for what, _ in changed)}. " if changed else "")
        + variant_notes(r)
        + f"“The emission-limited cases” below are the {len(r.cases(LIMITED, 'D4 - D3, shaped'))} S-band cases "
        f"computed with a leakage-ratio limit of {ACLR_DB:g} dB and the reference saturation power, the main case "
        "included; the Ku-band cases and those with another saturation power are named where they are counted. "
        + "Powers are in units of the saturation power of one element and illumination is relative to "
        "one coherent beam with every element at saturation, $N^2 P_\\mathrm{sat}$.",
        "",
        f"The emission rules of the main case are {rules_text(r)}. "
        + (
            "The first two cap the drive of an element; the last one acts on the designs, because it is about "
            "the signal that a user receives. "
            + (
                "Its value is the one for QPSK, while the user symbols of the designs are Gaussian (Section "
                "“Variants and checks”). "
                if evm_rule(r) == waveform.EVM_QPSK
                else ""
            )
            if evm_rule(r) is not None
            else ""
        )
        + "With the Rapp amplifier ($s = 2$) and these drive caps, a Gaussian "
        f"signal may be driven up to {f(p2['drive_db'], 2)} dB relative to the saturation input power; the "
        f"design value of its output power is $P_\\mathrm{{g}} = {f(p2['p_g'], 2)}\\,P_\\mathrm{{sat}}$ per "
        f"element. For the constant envelope the design value is an output back-off of "
        f"{f(p2['ce_obo_db'], 2)} dB, $P_\\mathrm{{c}} = {f(p2['p_c'], 2)}\\,P_\\mathrm{{sat}}$. The ratio of "
        f"the two design values is {f(p2['ratio_db'], 2)} dB. It takes the envelope as constant at all "
        "times, as the symbol-rate model does. The pulse-shaped signals whose leakage was measured radiate "
        f"{values(shaped['gauss_db'])} dB (Gaussian) and {values(shaped['ce_db'])} dB (constant envelope at the "
        f"symbol instants) relative to saturation: their ratio is {values(shaped['ratio_db'])} dB, and this is "
        "the permitted output power ratio that a power meter would show. Both ratios belong to the same "
        "signals at the same drives. They are properties of the amplifier, the pulse and the limit, not of "
        "the precoder.",
        "",
        _range_text(r),
        "",
        _reading_text(r),
        "",
        *([cal, ""] if (cal := calibration_text(r, LIMITED + FREE)) else []),
    ]


def d3_gains(r: Results, points) -> list[dict]:
    """D3 - D2 at equal target (symbol rate, designs as computed) at the points that have both.

    ``case``, ``target``, ``gain`` (dB), ``binds``: the error-vector magnitude rule binds for D2,
    ``drives``: mean drives of D2 and D3 (dB), ``last``: no higher target of the case has both.
    """
    out = []
    for case, p in points:
        a, b = (p["designs"].get(d) or {} for d in ("D3", "D2"))
        if not (a.get("feasible") and b.get("feasible")):
            continue
        out.append(
            {
                "case": case,
                "target": p["gamma_db"],
                "gain": db(a["gs"]) - db(b["gs"]),
                "binds": bool((b.get("evm") or {}).get("binding")),
                "drives": (b.get("mean_drive_db"), a.get("mean_drive_db")),
            }
        )
    for e in out:
        e["last"] = e["target"] == max(x["target"] for x in out if x["case"] == e["case"])
    return out


def _span(v, nd: int = 2, sign: bool = False) -> str:
    v = list(v)
    return values((min(v), max(v)), nd, sign)


def _where_d3_gains(r: Results, cases) -> str:
    """Where D3 is above D2 at one target: with the drives of both, and over all these cases."""
    rows = d3_gains(r, r.points(cases))
    own = [e for e in rows if e["case"] == MAIN]
    bound, free = [e for e in own if e["binds"]], [e for e in own if not e["binds"]]
    if not bound or not free or any(None in e["drives"] for e in own):
        return ""
    if min(e["gain"] for e in bound) <= max(e["gain"] for e in free if not e["last"]):
        return ""
    text = (
        "Compared at one target instead of one rate, at symbol rate and with the designs made for that target, "
        "the gain lies where the error-vector magnitude rule binds for D2, which can lower its error only by "
        f"backing off or by a larger margin. In the main case these are {len(bound)} targets: D3 − D2 is "
        f"{_span((e['gain'] for e in bound), sign=True)} dB there, at a mean drive of "
        f"{_span(e['drives'][0] for e in bound)} dB for D2 and {_span(e['drives'][1] for e in bound)} dB for D3. At "
        f"the {len(free)} other targets D3 − D2 is {_span((e['gain'] for e in free), sign=True)} dB."
    )
    bound, free = [e for e in rows if e["binds"]], [e for e in rows if not e["binds"]]
    inner, last = ([e for e in free if e["last"] is x] for x in (False, True))
    if inner and last:
        top = max(last, key=lambda e: e["gain"])
        text += (
            f" Over the {len(cases)} emission-limited cases it is {_span((e['gain'] for e in bound), sign=True)} dB "
            f"where the rule binds for D2 and at most {at_most(max(e['gain'] for e in inner))} dB elsewhere, except at "
            "the highest target that both designs reach in a case, where it is up to "
            f"{at_most(top['gain'])} dB ({CASE_TEXT[top['case']]})."
        )
    return text


def _linear_text(r: Results, lim: dict) -> list[str]:
    chk, m = r.summary["checks"], MAIN
    cases = r.cases(LIMITED, "D3 - D2")
    d3d2, d1gd2 = r.need(m, "D3 - D2"), r.need(m, "D1g - D2")
    lowmid = max(abs(r.need(c, "D3 - D2")[k]) for c in cases for k in ("low", "middle"))
    whole = max(within(r.need(c, "D3 - D2")) for c in cases)
    smallest = min(r.need(c, "D3 - D2")["min"] for c in cases)
    bound_cases = r.cases(LIMITED, "D1g - D2")
    g_low, g_mid, g_max = (r.span(bound_cases, "D1g - D2", k) for k in ("low", "middle", "max"))
    n_lim, bad_lim = chk["d3_by_group"].get("emission limit", (0, 0))
    named = {
        "DC cap": "under a DC cap",
        "no emission limit": "without an emission limit",
        "limit sweep": "in the sweep of the limit",
        "Ku band": "in Ku band",
        "Ku band, DC cap": "in Ku band under a DC cap",
    }
    others = ", ".join(
        f"{v[0]} {named.get(k) or 'with ' + k.replace(', DC cap', ' under a DC cap')}"
        for k, v in chk["d3_by_group"].items()
        if k != "emission limit"
    )
    missing, proven = r.missing_d2(cases)
    shown = sum(c in r.front for c in FIGURE_CASES)
    budgets = {1: "one link budget"}.get(shown, f"{'two' if shown == 2 else 'three'} link budgets")
    text = (
        (
            "Under the emission limit the amplifier-aware design D3 and the distortion-unaware baseline D2 "
            "coincide at low and middle rates. "
            if lowmid < 0.05
            else "Under the emission limit the amplifier-aware design D3 differs from the distortion-unaware "
            "baseline D2 also at low and middle rates. "
        )
        + f"In the main case D3 − D2 is {triple(d3d2, True)} dB at the lowest common rate, the middle and the "
        f"end of the common range. Over the {len(cases)} emission-limited cases the difference is at most "
        f"{at_most(lowmid)} dB at the low and middle rates and at most {at_most(whole)} dB anywhere in the "
        "common range. "
        + largest_text(r, cases, sentence=True)
        + (
            f"D3 is below D2 at none of the {n_lim} operating points of these cases"
            if bad_lim == 0
            else f"D3 is below D2 at {bad_lim} of the {n_lim} operating points of these cases"
        )
        + (
            f" (and at {chk['d3_below_d2'] - bad_lim or 'none'} of the others: {others})"
            if others
            else ""
        )
        + "."
    )
    own = calibration_facts(r, cases, capped=False)
    if own["d3"]:
        text += (
            " D2 is one of the candidates of D3 (Section 3), so D3 cannot be below it at the same target; at "
            f"{own['taken']} of the {own['d3']} points D3 is this D2 design."
        )
    if chk.get("d3_below_d2_evm"):
        text += (
            f" At {chk['d3_below_d2_evm']} further points of all cases D3 is below D2 or missing where the "
            "error-vector magnitude rule binds; the calibration gives the two designs different limits there."
        )
    if smallest < -0.005:
        text += f" At equal rate the difference is nowhere below −{at_most(-smallest)} dB"
        if bad_lim == 0 and not chk.get("d3_below_d2_evm"):
            text += "; a negative value here comes from reading both fronts between points whose own SINDRs differ"
        text += "."
    if missing:
        text += (
            f" At {missing} further targets of these cases D3 has a point and the D2 search found none. At "
            f"{proven} of them the target lies below the largest common SINDR that D2 reaches, so the missing "
            "point is a failure of the search and not a property of D2. These targets lie outside the "
            "comparison."
        )
    cov = r.summary.get("coverage", {}).get(m, {}).get("D2")
    beyond = ""
    if cov and cov["uncovered_to_db"] > cov["uncovered_from_db"]:
        at_least = "" if cov["to_is_max_min"] else "at least "
        beyond = (
            f" Above the last point of D2 it says nothing: in the main case D1g still has designs at SINDR "
            f"targets from {f(cov['uncovered_from_db'], 1)} dB up to {at_least}{f(cov['uncovered_to_db'], 1)} dB, "
            "so a longer rate range of an amplifier-aware design is not excluded."
        )
    rows = []
    for c in cases:
        a, b = r.need(c, "D3 - D2"), r.gap(c, "D1g - D2")
        cells = [f(a[k], 2, True) for k in ("low", "middle", "max")]
        cells += [f(b[k], 2) for k in ("low", "middle", "max")] if b else ["–"] * 3
        rows.append([CASE_TEXT[c], *cells])
    return [
        "## Linear precoding: baseline, amplifier-aware design and their bound (Q1)",
        "",
        f"![Minimum user rate against illumination at symbol rate for {budgets}. Dashed and "
        "dotted lines are upper bounds; D1g bounds D2 and D3 only.](fig_fronts.png){width=100%}",
        "",
        text,
        "",
        *([where, ""] if (where := _where_d3_gains(r, cases)) else []),
        "The bound D1g limits what a better optimiser could add. D1g is the best that any "
        "transmission with per-element output power $P_\\mathrm{g}$ can do, with ideal amplifiers. In the "
        f"main case the baseline D2 is {triple(d1gd2)} dB below it (lowest, middle and end of the common "
        f"range); over the {len(bound_cases)} emission-limited cases {values(g_low)} dB at the low end, "
        f"{values(g_mid)} dB in the middle and {values(g_max)} dB at the rate where the distance is "
        "largest. At the rates that both D2 and D1g reach, no amplifier-aware linear precoder with "
        "Gaussian signalling and the same drive cap can gain more than this over the baseline, whatever the "
        "optimiser." + beyond + " "
        "At the largest drive that the leakage ratio and the mask permit, the distortion of a Gaussian signal "
        f"at the element output is {f(lim['p2']['sdr_db'], 1)} dB below its useful part.",
        "",
        *([evm, ""] if (evm := evm_text(r, cases, ("D2", "D3"))) else []),
        table(
            ["Case", "D3 − D2 low", "middle", "largest", "D1g − D2 low", "middle", "largest"],
            rows,
        ),
        "",
        ": Illumination differences in dB at equal minimum rate, emission-limited cases, symbol rate: at the "
        "lowest common rate, in the middle of the common range and the largest over the common range. Near "
        "the end of the range, where a front stops, a value depends on the sampled targets.",
        "",
    ]


def rates_as_measured(r: Results, case: str) -> dict | None:
    """D4 - D3 with the symbol-rate illumination at the rates that the pulse-shaped signals reach."""
    front = copy.deepcopy(r.front[case])
    for p in front["points"]:
        for name in ("D3", "D4"):
            rec = p["designs"].get(name) or {}
            if rec.get("feasible") and rec.get("shaped"):
                rec["min_rate"] = rec["shaped"]["min_rate"]
    return rep._gap(front, "D4", "D3")


RATE_NAME = {"low": "lowest common rate", "middle": "middle rate"}


def _off_ratio(r: Results, cases) -> str:
    """How far the shaped D4 - D3 lies below and above the power ratio of its own case."""
    cases = r.cases(cases, "D4 - D3, shaped")
    gaps = {c: r.need(c, "D4 - D3, shaped") for c in cases}
    ratio = {c: r.power(c)["shaped"]["ratio_db"] for c in cases}
    if len(cases) < 2:
        return ""
    ks = ("low", "middle")
    text = ""
    most, case = max((max(ratio[c]) - gaps[c][k], c) for c in cases for k in ks)
    if most > POWER_TOL_DB:
        text = (
            f"Over the {len(cases)} emission-limited cases D4 − D3 after pulse shaping lies at most {at_most(most)} dB "
            f"below the ratio of its own case at the low and middle rates ({CASE_TEXT[case]}). "
        )
    above = {c: {k: gaps[c][k] - min(ratio[c]) for k in ks} for c in cases}
    above = {c: v for c, v in above.items() if max(v.values()) > POWER_TOL_DB}
    if above:
        parts = [
            " and ".join(
                f"by {f(x)} dB at the {RATE_NAME[k]}" for k, x in v.items() if x > POWER_TOL_DB
            )
            + f" ({CASE_TEXT[c]})"
            for c, v in above.items()
        ]
        text += (
            f"It lies more than {POWER_TOL_DB:g} dB above the ratio of its own case at these rates in {len(above)} "
            f"of the {len(cases)} cases: {'; '.join(parts)}. "
        )
    return text


def _envelope_text(r: Results) -> list[str]:
    m = MAIN
    d4d3, d4d3s = r.need(m, "D4 - D3"), r.need(m, "D4 - D3, shaped")
    d1cd4, power = r.need(m, "D1c - D4"), r.power(m)
    design, shaped = power["symbol"]["ratio_db"], power["shaped"]["ratio_db"]
    cases = r.cases(LIMITED, "D4 - D3")
    ahead = min(r.need(c, "D4 - D3")["min"] for c in cases) > 0
    behind = [
        c for c in r.cases(cases, "D4 - D3, shaped") if r.need(c, "D4 - D3, shaped")["min"] < 0
    ]
    off = abs(d4d3["low"] - design)
    text = (
        f"At symbol rate the constant-envelope design D4 lies above D3 at every common rate of the {len(cases)} "
        "emission-limited cases. "
        if ahead
        else "At symbol rate the constant-envelope design D4 does not lie above D3 everywhere. "
    )
    if behind:
        text += f"After pulse shaping it lies below D3 at some common rate in {len(behind)} of these cases. "
    text += (
        f"The symbol-rate difference D4 − D3 is {triple(d4d3, True)} dB in the main case (lowest common rate, middle, end "
        "of the common range)"
    )
    text += (
        ", largest at the end, where the linear front bends down before the other. "
        if d4d3["high"] > max(d4d3["low"], d4d3["middle"])
        else ". "
    )
    if off < 0.05:
        text += (
            f"The value at the lowest rate is within {at_most(off)} dB of the {f(design, 2)} dB between the "
            "design values of the two output powers"
        )
        why = advantage(r)
        if not (why["rule"] or why["unknown"] or why["lowered"]):
            text += ", so this value follows from the two power limits and not from the precoders"
        text += ". "
    text += (
        f"D4 is {triple(d1cd4)} dB below its own bound D1c. After pulse shaping, with the achieved rate and the "
        f"in-band illumination measured on the waveform, D4 − D3 is {triple(d4d3s, True)} dB. "
    )
    if abs(d4d3s["low"] - np.mean(shaped)) < 0.1:
        text += (
            f"At low rates this equals the ratio of the mean output powers of the two pulse-shaped signals, "
            f"{values(shaped)} dB, to within {at_most(max(abs(d4d3s['low'] - v) for v in shaped))} dB. "
        )
    if d4d3["middle"] > d4d3s["middle"]:
        text += (
            "The larger symbol-rate value counts the constant-envelope signal at an output power that it has "
            "only at the symbol instants; the shaped value is the one that a measurement should show. "
        )
        mixed = rates_as_measured(r, m)
        if mixed and d4d3["high"] - mixed["high"] > 0.05:
            text += (
                "It also places D4 at the rate of its symbol-rate model, which the pulse-shaped signal does not "
                "reach: with the symbol-rate illumination at the measured rates D4 − D3 is "
                f"{triple(mixed, True)} dB. The value at the end of the range depends most on this and on where "
                "each front stops. "
            )
    text += _off_ratio(r, cases)
    text = text.strip()
    if evm := evm_text(r, cases):
        text += " " + evm
    judged = (
        " SINDR and error-vector magnitude of D2, D3 and D4 are judged on their calibration measurement; the "
        "leakage ratio, the mask and all values of D2c are read on the block shown."
        if calibration_facts(r, cases)["n"]
        else ""
    )
    rows = []
    for c in r.cases(cases, "D4 - D3, shaped"):
        a, b, e, p = (
            r.need(c, "D4 - D3"),
            r.need(c, "D4 - D3, shaped"),
            r.need(c, "D1c - D4"),
            r.power(c),
        )
        row = [CASE_TEXT[c], f(p["symbol"]["ratio_db"], 2)]
        row += [f(a["low"], 2, True), f(a["middle"], 2, True), values(p["shaped"]["ratio_db"])]
        rows.append([*row, f(b["low"], 2, True), f(b["middle"], 2, True), f(e["middle"], 2)])
    return [
        "## Constant envelope against linear precoding (Q2)",
        "",
        text,
        "",
        table(
            [
                "Case",
                "power ratio, design value",
                "D4 − D3 symbol rate, low",
                "middle",
                "power ratio, pulse shaped",
                "D4 − D3 shaped, low",
                "middle",
                "D1c − D4 middle",
            ],
            rows,
        ),
        "",
        ": Constant envelope against the amplifier-aware linear design, in dB at equal minimum rate, next to "
        "the ratio of the permitted output powers at the same level of evaluation.",
        "",
        "![The same designs after pulse shaping, with the clipping-and-filtering baseline D2c. A hollow "
        "marker is a point that misses its SINDR target or the error-vector magnitude rule of its case, reads "
        "short of the leakage ratio or the emission mask by however little, or lacks a measured value for a "
        f"rule (Section “Variants and checks” gives the shortfalls).{judged}"
        "](fig_fronts_shaped.png){width=100%}",
        "",
    ]


def _clipping_gain(r: Results, cases) -> str:
    """What clipping adds to D2: D2c - D2 after pulse shaping, over the cases given."""
    gaps = {c: g for c in cases if (g := rep._gap(r.front[c], "D2c", "D2", True))}
    if not gaps:
        return ""
    near = max(abs(g[k]) for g in gaps.values() for k in ("low", "middle"))
    ends = {c: g["high"] for c, g in gaps.items()}
    if near >= 0.05:
        lows, mids = ([g[k] for g in gaps.values()] for k in ("low", "middle"))
        text = (
            f"Against D2 itself D2c is {_span(lows, sign=True)} dB at the lowest common rate and "
            f"{_span(mids, sign=True)} dB in the middle after pulse shaping"
        )
    else:
        text = (
            f"At the lowest common rate and in the middle the front of D2c lies within {at_most(near)} dB of that "
            "of D2 in all of these cases, so clipping adds nothing there"
        )
        if all(r.need(c, "D2c - D3, shaped")[k] < 0 for c in gaps for k in ("low", "middle")):
            text += " and D3 is the stronger linear design"
    gains = {c: v for c, v in ends.items() if v > 0.05}
    if gains:
        text += f"; at the end of the range it adds {_span(gains.values())} dB"
        if rest := [CASE_TEXT[c] for c in ends if c not in gains]:
            text += f", except in {'; '.join(rest)}, where it adds nothing"
    return text + ". "


def _clipping_text(r: Results) -> list[str]:
    m = MAIN
    cases = r.cases(LIMITED, "D4 - D2c, shaped")
    if m not in cases or r.gap(m, "D2c - D3, shaped") is None:
        n = r.d2c(m)["n"]
        if n:
            return [
                f"The stored results hold {n} point{'s' if n > 1 else ''} of the clipping-and-filtering "
                "baseline D2c in the main case, too few for a comparison over a common range of rates.",
                "",
            ]
        return ["The clipping-and-filtering baseline D2c has no point in the main case.", ""]
    d2c, d4c = r.need(m, "D2c - D3, shaped"), r.need(m, "D4 - D2c, shaped")
    up, left = (r.span(cases, k, "middle") for k in ("D2c - D3, shaped", "D4 - D2c, shaped"))
    far = max(cases, key=lambda c: within(r.need(c, "D4 - D2c, shaped")))
    fm = r.d2c(m)
    resolution = r.summary.get("d2c_block_change_db_max")
    gains = [
        (r.need(c, "D2c - D3, shaped")["middle"], r.need(c, "D4 - D3, shaped")["middle"])
        for c in cases
    ]
    text = (
        "A linear design with crest-factor reduction is a further competitor of D4. The clipping-and-filtering baseline D2c, searched and evaluated at waveform level, is "
        f"{triple(d2c, True)} dB relative to D3 in the main case (lowest common rate, middle, end), and D4 is "
        f"{triple(d4c, True)} dB relative to D2c. Over the whole common range of the main case D4 − D2c lies "
        f"between {f(d4c['min'], 2, True)} and {f(d4c['max'], 2, True)} dB, so the two fronts are within "
        f"{at_most(within(d4c))} dB of each other. Over the {len(cases)} emission-limited cases for which D2c was "
        f"computed (of {len(r.cases(LIMITED, 'D4 - D3'))}), D2c is {span_signed(up)} dB relative to D3 at the middle "
        f"rate and D4 is {span_signed(left)} dB relative to D2c; the largest distance of the two fronts is "
        f"{at_most(within(r.need(far, 'D4 - D2c, shaped')))} dB ({CASE_TEXT[far]}). "
    )
    text += _clipping_gain(r, cases)
    if min(min(g) for g in gains) > 0:  # a share needs an advantage of D4
        shares = [a / b for a, b in gains]
        text += (
            f"In dB, D2c thus has {100 * min(shares):.0f} to {100 * max(shares):.0f} % of the advantage of D4 "
            "over D3 at the middle rate. "
        )
    if resolution:
        text += (
            f"The illumination of a D2c point changes by up to {at_most(resolution)} dB from one block of "
            "symbols to another, so differences of that size are not resolved."
        )
    out = [text, ""]
    if 2 * fm.get("n_hardest", 0) > fm["n"]:
        reason = (
            f"What the search chooses explains this. At {fm['n_hardest']} of the {fm['n']} points of the main "
            f"case it picks the hardest clip level of its grid, {f(-fm['hardest_clip_db'], 0)} dB below the "
            "root-mean-square amplitude, which after filtering leaves a signal with a peak-to-average ratio of "
            f"{span_text(*fm['papr_hardest'])} dB: the phase of the linear precoder's signal at a nearly constant "
            "envelope, obtained without block-level optimisation. Low SINDR targets tolerate the clipping "
            "distortion."
        )
        ff = r.d2c(FIXED)
        if ff["n"]:
            reason += (
                f" With fixed terminals, where the front reaches higher rates, the search clips this hard at "
                f"{ff['n_hardest']} of {ff['n']} points and not at all at {ff['n_unclipped']}."
            )
        out += [reason, ""]
    facts = [r.d2c(c) for c in cases]
    total, leaky = sum(x["n"] for x in facts), sum(x["n_leaky"] for x in facts)
    missed = sum(x["n_sindr_missed"] for x in facts)
    masked, over = (sum(x.get(k, 0) for x in facts) for k in ("n_mask_missed", "n_evm_missed"))
    n_clip, n_high, n_low, n_drive = (
        sum(x.get(k, 0) for x in facts)
        for k in ("n_hardest", "n_margin_high", "n_margin_low", "n_drive_edge")
    )
    cautions = []
    if n_clip or n_high:
        cautions.append(
            f"Of the {total} D2c points of these cases {n_clip} are at the hardest clip level and {n_high} at "
            "the largest design margin of the search, so D2c is a lower estimate of what clipping can do"
        )
    if n_low or n_drive:
        cautions.append(
            f"{n_low} of the {total} D2c points are at the smallest design margin of the search and {n_drive} at "
            "an end of its drive range"
        )
    v = d2c_validation(facts)
    if v["two_block"]:
        protocol = (
            "D2c is a search over design margin, clip level and drive on one block of symbols; a point is "
            "accepted on a second block and reported from that second block, so the reported block takes part "
            f"in the choice. {v['passed']} of {v['two_block']} points passed on it"
        )
        if v["passed"] < v["two_block"]:
            protocol += (
                f" and {v['two_block'] - v['passed']} did not (these are the best points of the search block and "
                "are not validated)"
            )
        if v["n"] > v["two_block"]:
            protocol += (
                f"; {v['n'] - v['two_block']} further points were chosen on one block and reported from an "
                "independent one"
            )
    else:
        protocol = (
            "D2c is a grid search over three parameters, chosen on one block of symbols and reported from "
            "another"
        )
    cautions.append(
        protocol
        + f"; on the reporting block {leaky} of the {total} points read short of the leakage ratio"
        + (f", {masked} of the emission mask" if masked else "")
        + (
            f", {over} miss the error-vector magnitude rule by more than the tolerance for a short block"
            if over
            else ""
        )
        + f" and {missed} miss the SINDR target"
        + (
            f" (by up to {at_most(max(x['worst_sindr_shortfall_db'] for x in facts))} dB)"
            if missed
            else ""
        )
    )
    if leaky or masked:
        read = [r.summary["emission_readings"].get(c, {}) for c in cases]
        own = [e["designs"]["D2c"] for e in read if "D2c" in e.get("designs", {})]
        if own:
            cautions.append(
                "Removing the shortfall of one of these D2c points from the leakage ratio or the mask would cost "
                + cost_text(largest_cost(own))
            )
    if above := evm_above(r, cases):
        cautions.append(
            (
                "Whether D2, D3 and D4 meet the error-vector magnitude rule is judged on their calibration "
                "measurement; on the reported block the value is above the rule at "
                if calibration_facts(r, cases)["n"]
                else "The error-vector magnitude on the reported block is above the rule at "
            )
            + ", ".join(f"{e['n']} of {e['points']} points of {d}" for d, e in above.items())
            + f", by at most {at_most(100 * (max(e['largest'] for e in above.values()) - 1), 1)} % of the rule"
        )
    cautions.append(
        "The comparison is at achieved rate, not at target: a point that misses its SINDR target is plotted at "
        "the rate it achieved"
    )
    return [*out, "Cautions. " + ". ".join(cautions) + ".", ""]


def _excluded_text(r: Results) -> str:
    """Entries of the sweep at which D1g is certified to have no design and D2 and D3 have none."""
    parts = []
    for case, p in r.points([SWEEP]):
        rec = p["designs"]
        if (rec.get("D1g") or {}).get("infeasible_certified") and not any(
            (rec.get(d) or {}).get("feasible") for d in ("D2", "D3")
        ):
            limit = case.partition("@")[2]
            parts.append(f"at {limit} dB and the target of {f(p['gamma_db'], 0)} dB")
    if not parts:
        return ""
    return (
        f"D2 and D3 have no design {join(parts)} because their bound D1g is certified to have none there; "
        "pulse shaping is not the reason. "
    )


def _gains_with_the_rule(rows: list[dict]) -> bool:
    """Whether D3 is above D2 only at entries of the sweep at which the error-vector magnitude rule
    binds for D2, and the more so the looser the leakage limit is."""
    bound = [e for e in rows if e["binds"]]
    free = [e["gain"] for e in rows if not e["binds"]]
    if not bound or not free or max(free) >= 0.05:
        return False
    for g in {e["target"] for e in bound}:
        v = sorted(
            (float(e["case"].partition("@")[2]), e["gain"]) for e in bound if e["target"] == g
        )
        if any(b[1] > a[1] + 0.005 for a, b in pairs(v)):
            return False
    return True


def _sweep_gain_text(r: Results) -> str:
    """D3 - D2 along the sweep at each target, and whether it exists only where the rule binds."""
    rows = d3_gains(r, r.points([SWEEP]))
    text = ""
    for g in sorted({e["target"] for e in rows}):
        parts = [
            f"{f(e['gain'])} dB "
            + (
                "without a limit"
                if e["case"].endswith("none")
                else f"at {e['case'].partition('@')[2]} dB"
            )
            for e in rows
            if e["target"] == g
        ]
        text += f"D3 − D2 at the target of {f(g, 0)} dB is {', '.join(parts)}. "
    if _gains_with_the_rule(rows):
        bound = [e["gain"] for e in rows if e["binds"]]
        text += (
            f"It is {_span(bound)} dB at the {len(bound)} entries of the sweep at which the error-vector magnitude "
            f"rule binds for D2 and less than 0.05 dB at the {len(rows) - len(bound)} others: the gain of D3 comes "
            "with this rule and grows when the leakage limit is loosened while the rule stays. "
        )
    return text


def _limit_text(r: Results) -> list[str]:
    cells, sweep = r.summary.get("limits_cells"), r.sweep
    if not cells:
        return []
    labels = ["none" if a is None else f"{a:g}" for a in sweep["aclr_db"]]
    g = max(sweep["gamma_db"])
    names = [n for n in ("D1c", "D1g", "D2", "D3", "D4") if f"{n}@{g:g}" in cells]
    rows = [[n] + [str(c).replace("-", "−") for c in cells[f"{n}@{g:g}"]] for n in names]
    lims = r.summary["limits"]
    d3, d4 = lims[f"D3@{g:g}"], lims[f"D4@{g:g}"]
    gain = [None if a is None or b is None else b - a for a, b in zip(d3, d4, strict=True)]
    known = [(x, v) for x, v in zip(labels, gain, strict=True) if v is not None]
    text, cal = "", calibration_facts(r, [SWEEP])
    if known:
        text = (
            "At this target and at symbol rate the advantage of the constant envelope over D3 is "
            + ", ".join(
                f"{f(v, 2)} dB " + ("without a limit" if x == "none" else f"at {x} dB")
                for x, v in known
            )
            + ". "
        )
        v = [v for _, v in known]
        if all(b > a for a, b in zip(v, v[1:], strict=False)):
            counts = evm_counts(r, [SWEEP])
            other = evm_binds(counts) or evm_unknown(r, [SWEEP], counts) or cal["lowered"]
            text += (
                "It grows as the limit tightens"
                + (
                    ""
                    if other
                    else ", because the Gaussian drive must back off faster than the constant-envelope drive"
                )
                + ". "
            )
    if any(NOT_FOUND in row for row in rows):
        text += (
            f"At the entries marked {NOT_FOUND} the search found no point although the bound of the signal "
            "family leaves it open; they do not show that the design cannot meet the target. "
        )
    if any(NOT_ALLOWED in row for row in rows):
        text += (
            f"At the entries marked {NOT_ALLOWED} no design was found within the budget that meets the "
            "error-vector magnitude rule, which the bounds do not know. "
        )
    if any(NOT_REACHED in row for row in rows):
        text += (
            f"At the entries marked {NOT_REACHED} designs were made, and none of them measures the target after "
            "pulse shaping, which the bounds do not know either. "
        )
    text += _excluded_text(r)
    if evm := evm_text(r, [SWEEP], lead="Over all targets of the sweep"):
        text += evm + " "
    text += _sweep_gain_text(r)
    gains = r.larger_d3_gains(0.1)
    if gains:
        parts = [
            f"{f(v, 2)} dB ({CASE_TEXT.get(c, c)}{f', DC load ≤ {cap}' if cap else ''})"
            for c, cap, v in gains
        ]
        text += (
            "The amplifier-aware design gains more than 0.1 dB over the baseline somewhere in the common "
            f"range in {len(parts)} of the comparisons at symbol rate stored for the S-band cases with the "
            "reference saturation power (with and without an emission limit or a DC cap); the values are "
            + "; ".join(parts)
            + ". "
        )
    else:
        text += (
            "In none of the comparisons stored for the S-band cases with the reference saturation power does the "
            "amplifier-aware design gain more than 0.1 dB over the baseline. "
        )
    free = r.cases(FREE, "D1g - D2")
    if free:
        parts = []
        for c in free:
            a, b = r.need(c, "D3 - D2"), r.need(c, "D1g - D2")
            parts.append(
                f"{f(a['middle'], 2)} of {f(b['middle'], 2)} dB in the middle and at most {at_most(a['max'])} of "
                f"{at_most(b['max'])} dB over the common range ({CASE_TEXT[c]})"
            )
        text += (
            "Without a limit the bound leaves room, and D3 uses this part of it: "
            + "; ".join(parts)
            + ". Whether "
            "the rest is out of reach because the bound is loose when the amplifiers are driven hard (it "
            "ignores the distortion), or because D3 stops at a poor stationary point, these experiments "
            "cannot tell."
        )
    marks = {
        "–": "A dash: the upper bound of the signal family has no design at this target",
        NOT_FOUND: f"{NOT_FOUND}: no point found, although the bound leaves it open",
        NOT_ALLOWED: f"{NOT_ALLOWED}: no design found that meets the error-vector magnitude rule",
        NOT_REACHED: f"{NOT_REACHED}: no design found that measures the target after pulse shaping",
    }
    legend = "".join(f". {v}" for k, v in marks.items() if any(k in row for row in rows))
    return [
        "## Sweep of the emission limit",
        "",
        "![Illumination at fixed SINDR targets against the leakage-ratio limit (main case; the other emission "
        "rules stay in place except at the entry without a limit).](fig_limits.png){width=80%}",
        "",
        table(["Design"] + [f"{x} dB" if x != "none" else "no limit" for x in labels], rows),
        "",
        f": Illumination in dB at an SINDR target of {f(g, 0)} dB against the leakage-ratio limit, main "
        "case, symbol rate"
        + (
            "; the target is that of the signal after pulse shaping for D2, D3 and D4, and the symbol-rate one "
            "for the bounds"
            if cal["n"]
            else ""
        )
        + f"{legend}.",
        "",
        text.strip(),
        "",
        *([more, ""] if (more := calibration_text(r, [SWEEP], fronts=False, brief=True)) else []),
    ]


def _resized_text(r: Results) -> str:
    """The two estimates with resized amplifiers over all emission-limited cases, and their signs."""
    signs = {c: dc_signs(r, c) for c in r.cases(LIMITED, "D4 - D3, shaped")}
    signs = {c: s for c, s in signs.items() if s["low"] and s["middle"]}
    if len(signs) < 2:
        return ""
    low, mid = ([v for s in signs.values() for v in s[k]] for k in ("low", "middle"))
    text = (
        f" Over the {len(signs)} emission-limited cases the two estimates lie between {f(min(low), 2, True)} and "
        f"{f(max(low), 2, True)} dB at the lowest common rate and between {f(min(mid), 2, True)} and "
        f"{f(max(mid), 2, True)} dB in the middle"
    )
    ahead = [c for c, s in signs.items() if min(s["low"] + s["middle"]) > 0]
    split = [
        c
        for c, s in signs.items()
        if s["low"][0] * s["low"][1] < 0 or s["middle"][0] * s["middle"][1] < 0
    ]
    if ahead and len(ahead) < len(signs):
        text += (
            "; both favour the constant envelope at both rates in "
            + "; ".join(CASE_TEXT[c] for c in ahead)
            + " only"
        )
    text += "."
    if split:
        text += f" The two have opposite signs at one of these rates in {'; '.join(CASE_TEXT[c] for c in split)}."
    return text


def _dc_text(r: Results) -> list[str]:
    m, rows, clip = MAIN, [], []

    def row(case, what, level, a, b=None, c=None, end=True):
        v = [f(a["low"], 2, True) if a["low"] is not None else "–"]
        v += [f(a["middle"], 2, True) if a["middle"] is not None else "–"]
        v += [f(a["high"], 2, True) if end else "not given"]
        v += [f(x["middle"], 2, True) if x else "–" for x in (b, c)]
        rows.append([CASE_TEXT[case], what, level, *v])

    for c in (m, FIXED):
        if c not in r.front:
            continue
        for cap in r.front[c]["spec"].get("caps") or ():
            for level, tail in (("symbol rate", ""), ("shaped", ", shaped")):
                a = r.gap(c, f"D4 - D3 at DC {cap:g}{tail}")
                if a is None:
                    continue
                d2c = r.gap(c, f"D2c - D3 at DC {cap:g}, shaped") if tail else None
                if d2c:
                    clip.append((c, cap, d2c))
                row(
                    c,
                    f"fixed amplifiers, DC load ≤ {cap:g}",
                    level,
                    a,
                    r.gap(c, f"D3 - D2 at DC {cap:g}{tail}"),
                    d2c,
                )
        for what, key in (
            ("illumination per unit DC power", "D4 - D3 per unit DC power, shaped"),
            (
                "resized amplifiers, noise-limited estimate",
                "D4 - D3 resized, noise-limited, shaped",
            ),
        ):
            a = r.gap(c, key)
            if a:
                row(c, what, "shaped", a, end=False)
    if not rows:
        return []
    s = dc_signs(r, m)
    out = [
        "## Equal DC power",
        "",
        "At equal hardware the constant-envelope design consumes more DC power, because it radiates "
        "more. “Equal DC power” can mean two things: amplifiers of fixed size under a cap on their "
        "consumption, or amplifiers sized so that both designs draw the same power.",
        "",
        table(
            [
                "Case",
                "Comparison",
                "Level",
                "D4 − D3 low",
                "middle",
                "end",
                "D3 − D2 middle",
                "D2c − D3 middle",
            ],
            rows,
        ),
        "",
        ": Illumination differences in dB at equal minimum rate (class-B law). Level: design values at symbol "
        "rate, or measured after pulse shaping; the DC cap acts at symbol rate for D2, D3 and D4, so after "
        "shaping D4 draws somewhat less than the cap. No value is given at the end of the range for the "
        "last two comparisons, because they disagree there. A dash: not defined or no point found.",
        "",
    ]
    capped = [
        f"{d}@dc{cap:.2f}"
        for cap in (r.front[m]["spec"].get("caps") or ())
        for d in ("D2", "D3", "D4")
    ]
    if evm := evm_text(r, [c for c in (m, FIXED) if c in r.front], capped, bounds=False):
        out += [evm, ""]
    if s["capped"]:
        a = s["capped"]
        sentence = (
            f"*Fixed amplifiers.* If the amplifiers are given and the mean DC power is capped at a fraction of "
            f"their saturated consumption (here {s['cap']:g}), D4 is {triple(a, True)} dB relative to D3 in the "
            "main case after pulse shaping"
        )
        if a["max"] < 0:
            sentence += ": the constant-envelope design must back its envelope off and lies below D3 at every common rate"
        sentence += (
            ". Under the class-B law a Gaussian signal of the same DC power has a larger mean output power "
            "than a constant envelope has, because DC power follows the mean envelope and radiated power "
            "the mean square."
        )
        if clip:
            v = [x["middle"] for _, _, x in clip]
            sentence += (
                f" The clipping baseline D2c is {span_signed((min(v), max(v)))} dB relative to D3 at the middle "
                f"rate in the {len(clip)} capped comparisons for which its search found points."
            )
            own = [
                g["middle"]
                for c, cap, _ in clip
                if (g := rep._gap(r.front[c], f"D2c@dc{cap:.2f}", f"D2@dc{cap:.2f}", True))
            ]
            if own and max(map(abs, own)) < 0.05:
                sentence += (
                    f" The front of D2c lies within {at_most(max(map(abs, own)))} dB of that of D2 under the same cap "
                    "there, so this distance to D3 is that of a linear design without clipping."
                )
        out += [sentence, ""]
        lost = sum(
            e["kind"] == "d2c-plain" and e["case"] not in KU + SENSITIVITY
            for e in r.summary["search_health"]["list"]
        )
        absent = [
            (c, cap)
            for c in (m, FIXED)
            for cap in (r.front.get(c, {}).get("spec", {}).get("caps") or ())
            if not any(x[:2] == (c, cap) for x in clip)
        ]
        if absent:
            text = "D2c is missing under " + "; ".join(
                f"DC load ≤ {cap:g} ({CASE_TEXT[c]})" for c, cap in absent
            )
            text += ": its search found too few admissible points there, which says nothing about clipping"
            if lost:
                text += (
                    f". At {lost} capped or uncapped targets the unclipped D2 signal itself is admissible as "
                    "measured, so a point exists that the search missed"
                )
            out += [text + ".", ""]
    if s["low"] and s["middle"]:
        lo, mid = s["low"], s["middle"]
        sentence = (
            "*Resized amplifiers.* If the saturation power may be chosen so that both designs draw the same DC "
            "power, two things change together: the illumination scales with the saturation power, and so does "
            "the received signal of the users against the receiver noise. The illumination per unit DC power "
            "contains the first effect only and is right if the user links are limited by interference; the "
            "noise-limited estimate scales the SINDR as well. The links here are between the two, and so is the "
            f"true value. For D4 − D3 in the main case after pulse shaping the two estimates give "
            f"{pair_text(lo)} dB at the lowest common rate and {pair_text(mid)} dB in the middle"
        )
        if min(lo + mid) > 0:
            sentence += ", in favour of the constant envelope"
        sentence += (
            ". "
            + (
                "They move apart as the rate grows, and at "
                if mid[1] - mid[0] > lo[1] - lo[0]
                else "At "
            )
            + "high rates we state neither a value nor a sign; that needs a design run with resized amplifiers."
        )
        out += [sentence + _resized_text(r), ""]
    return [
        *out,
        "Which definition applies is a payload question (given amplifiers and a power budget, or "
        "amplifiers sized for the waveform)"
        + (
            ", and at low and middle rates the sign of the answer depends on it in the main case."
            if _opposite(s)
            else "."
        ),
        "",
    ]


RULE_TEXT = {
    "aclr": "leakage ratio",
    "mask": "emission mask",
    "evm": "error-vector magnitude",
    "drive cap": "cap on the overdrive",
    "none": "no rule",
}


def _cell(g: dict | None, key: str, sign: bool = True) -> str:
    return "–" if g is None or g.get(key) is None else f(g[key], 2, sign)


def binding_values(r: Results, case: str) -> dict | None:
    """The two test signals of a case: the rule that stops each and its drive (dB); None if not stored."""
    b = r.summary.get("binding", {}).get(case)
    if not b:
        return None
    return {k: (b[k]["binding"], b[k]["drive_db"]) for k in ("gaussian", "ce")}


def _ku_ratio_text(r: Results, cases) -> str:
    """D4 - D3 of the Ku-band cases against the ratio of the permitted powers, and what stops D3."""
    known = [
        (c, g, r.summary["permitted_power"][c]["shaped"]["ratio_db"])
        for c in cases
        if (g := r.gap(c, "D4 - D3, shaped")) and c in r.summary.get("permitted_power", {})
    ]
    above = [(g["middle"] - max(ratio)) for _, g, ratio in known]
    if not above or min(above) <= POWER_TOL_DB:
        return ""
    text = (
        f"At the middle rate this is {_span(above)} dB more than the ratio of the permitted output powers of the "
        "case, so the ratio alone does not explain it. "
    )
    held = []
    for c, _, _ in known:
        cap = (r.front[c].get("limits") or {}).get("gauss_drive_db")
        recs = [p["designs"].get("D3") or {} for p in r.front[c]["points"]]
        drives = [
            x.get("mean_drive_db")
            for x in recs
            if (x.get("evm") or {}).get("binding") and x.get("feasible")
        ]
        if cap is None or not drives or None in drives or max(drives) > cap - 0.5:
            return text
        held.append(
            f"{_span(drives, sign=True)} dB at the {len(drives)} targets at which the rule binds against a cap of "
            f"{f(cap, 2, True)} dB ({CASE_TEXT[c]})"
        )
    return text + (
        "The error-vector magnitude rule and not the drive cap holds D3 back there: its mean drive is "
        + "; ".join(held)
        + ". "
    )


def _ku_dc_text(r: Results, cases) -> str:
    """D4 - D3 of the Ku-band cases under the DC caps, after pulse shaping."""
    parts = []
    for c in cases:
        for cap in (r.front.get(c, {}).get("spec") or {}).get("caps") or ():
            if g := r.gap(c, f"D4 - D3 at DC {cap:g}, shaped"):
                parts.append(
                    f"{f(g['low'], 2, True)} and {f(g['middle'], 2, True)} dB (DC load ≤ {cap:g}, {CASE_TEXT[c]})"
                )
    if not parts:
        return ""
    return (
        "With amplifiers of fixed size under a cap on their DC power D4 − D3 after pulse shaping is, at the lowest "
        f"common rate and in the middle, {'; '.join(parts)}. "
    )


def _ku_text(r: Results) -> list[str]:
    """The Ku-band cases, read from the stored summary; nothing if they are not stored."""
    cases = [c for c in KU if r.gaps.get(c)]
    if not cases:
        return []
    m = cases[0]
    meta = r.front.get(m, {}).get("meta", {})
    text = "The second case has the same array with "
    if "carrier_hz" in meta:
        text += (
            f"a carrier of {meta['carrier_hz'] / 1e9:g} GHz, a channel of {meta['bandwidth_hz'] / 1e6:g} MHz, very "
            f"small aperture terminals and a full-beam SNR of {f(meta['full_beam_snr_db'], 1)} dB. "
        )
    else:
        text += "the carrier, channel and terminals of a Ku-band link. "
    text += (
        f"Its emission rules are {rules_text(r, m)}. The array stands in for the 3GPP satellite and is not "
        "that satellite. No statement about the S-band cases includes these numbers. "
    )
    b = binding_values(r, m)
    if b:
        text += (
            f"The Gaussian test signal is stopped by the {RULE_TEXT[b['gaussian'][0]]} at a drive of "
            f"{f(b['gaussian'][1], 2, True)} dB and the signal of constant envelope by the "
            f"{RULE_TEXT[b['ce'][0]]} at {f(b['ce'][1], 2, True)} dB"
        )
        power = r.summary.get("permitted_power", {}).get(m)
        if power:
            text += (
                f"; the ratio of the permitted output powers is {f(power['symbol']['ratio_db'], 2)} dB as design "
                f"value and {values(power['shaped']['ratio_db'])} dB for the pulse-shaped signals"
            )
        text += ". "
    if evm := evm_text(r, cases):
        text += evm + " "
    if d32 := r.gap(m, "D3 - D2"):
        text += (
            f"At symbol rate D3 − D2 is {f(d32['low'], 2, True)} dB at the lowest common rate and "
            f"{f(d32['middle'], 2, True)} dB in the middle in the case with Rapp $s = 2$. "
        )
    groups = {}
    for c in cases:
        g = r.gap(c, "D4 - D3, shaped")
        if g and g["middle"] is not None:
            v = g["middle"]
            word = "above" if v > 0.005 else "below" if v < -0.005 else "level with"
            groups.setdefault(word, []).append((c, g))
    for word, found in groups.items():
        values_ = "; ".join(
            f"{f(g['middle'], 2, True)} dB, and {f(g['low'], 2, True)} dB at the lowest common rate ({CASE_TEXT[c]})"
            for c, g in found
        )
        text += (
            f"After pulse shaping and at the middle rate of the common range D4 is {word} D3 in the "
            f"case{'s' if len(found) > 1 else ''} named here: D4 − D3 is {values_}. "
        )
    text += _ku_ratio_text(r, cases) + _ku_dc_text(r, cases)
    absent = [
        e
        for e in r.summary["search_health"]["list"]
        if e["kind"] == "d4-missing" and e["case"] in cases
    ]
    if absent:
        capped = sum("@" in e["design"] for e in absent)
        text += (
            f"At {len(absent)} targets of these cases, {'all' if capped == len(absent) else capped} of them under a "
            "DC cap, no D4 design was found although D2 or D3 has one; Section “Variants and checks” says what this "
            "leaves open. "
        )
    labels = ("D3 - D2", "D4 - D3, shaped", "D4 - D2c, shaped")
    rows = [
        [CASE_TEXT[c]]
        + [_cell(r.gap(c, label), k) for label in labels for k in ("low", "middle")]
        + [_cell(r.gap(c, label), "middle", False) for label in ("D1g - D2", "D1c - D4")]
        for c in cases
    ]
    head = ["Case", "D3 − D2 low", "middle", "D4 − D3 shaped, low", "middle"]
    head += ["D4 − D2c shaped, low", "middle", "D1g − D2 middle", "D1c − D4 middle"]
    return [
        "## Second case: Ku band",
        "",
        text.strip(),
        "",
        *([cal, ""] if (cal := calibration_text(r, cases, brief=True)) else []),
        table(head, rows),
        "",
        ": Illumination differences in dB at equal minimum rate in the Ku-band cases, at the lowest common rate "
        "and in the middle of the common range; symbol rate unless marked. A dash: not computed or no common "
        "range.",
        "",
        *(_ku_cost_section(r) if m == KU[0] else []),
        *_gate_section(r),
    ]


SOFT = ("rapp1", "gan3.9")  # the curves of DEC-59 that were run with the five layouts
CURVE_TEXT = {
    "rapp2": "Rapp, $s = 2$ (main curve)",
    "rapp1": "Rapp, $s = 1$",
    "gan3.9": "GaN fit, 3.9 dB",
    "gan2.0": "GaN fit, 2.0 dB",
}
GATE_TARGETS = curves.gate.TARGETS_DB
COUNT = {2: "two", 3: "three", 4: "four", 5: "five"}


def join_db(v, nd: int = 2, sign: bool = False) -> str:
    return join(f(x, nd, sign) for x in v)


def targets_db(v) -> str:
    return f"{join(f(t, 1) for t in v)} dB"


def above_target(design: dict, target: float) -> float | None:
    """SINDR of the worst user minus the target, as calibrated (dB); None if it is not stored."""
    seen = (design.get("calibration") or {}).get("sindr_measured_db")
    return None if seen is None else seen - target


def dc_rows(r: Results, case: str, cap: float = 0.6) -> list[dict]:
    """D3 - D2 along one front with what it costs in DC power, design against design per target.

    ``gain``, ``loads`` (D2, D3) and ``per_dc`` without a DC cap; ``capped`` and ``capped_loads`` under
    the cap, None where one of the two is missing. ``over`` and ``capped_over``: how far D2 exceeds its
    SINDR target.
    """
    out = []
    for p in r.front.get(case, {}).get("points", ()):
        d = p["designs"]
        pair = [d.get(n) or {} for n in ("D2", "D3")]
        held = [d.get(f"{n}@dc{cap:.2f}") or {} for n in ("D2", "D3")]
        if not all(x.get("feasible") for x in pair):
            continue
        e = {"target": p["gamma_db"], "loads": [x["dc_load"] for x in pair]}
        e["gain"] = db(pair[1]["gs"] / pair[0]["gs"])
        e["per_dc"] = e["gain"] - db(e["loads"][1] / e["loads"][0])
        both = all(x.get("feasible") for x in held)
        e["capped"] = db(held[1]["gs"] / held[0]["gs"]) if both else None
        e["capped_loads"] = [x["dc_load"] for x in held] if both else None
        e["over"], e["capped_over"] = (
            above_target(pair[0], e["target"]),
            above_target(held[0], e["target"]),
        )
        out.append(e)
    return out


def _own_load_text(r: Results, target: float, brief: bool = False) -> str:
    """D3 designed again at the DC load of the capped D2 at one target, if it was computed."""
    for e in (r.explanation or {}).get("lowest", ()):
        if abs(e["target_db"] - target) < 1e-3 and e["D3"]["feasible"]:
            left = f(e["D3"]["gs_db"] - e["stored_d2_gs_db"], 1)
            if brief:
                return f"; at that load {left} dB"
            return f"; at D2's own load it is {left} dB (one redesign)"
    return ""


def dc_cost_text(r: Results, brief: bool = False) -> str:
    """What is left of D3 - D2 in the main Ku-band case under the larger DC cap; empty if not stored.

    ``brief``: for the abstract, without the labels of the designs and the redesign.
    """
    cap = 0.6
    rows = [e for e in dc_rows(r, KU[0], cap) if e["capped"] is not None]
    if len(rows) < 2:
        return ""
    low = rows[0]
    below = low["capped_loads"][0] < cap * (1 - curves.LOAD_TOL)
    if brief and below and (equal := equal_load_text(r, brief=True)):
        return (
            f"{equal} At the lowest common rate (one layout) the cap leaves {f(low['capped'])} dB, but D2 "
            f"draws only {f(low['capped_loads'][0])}{_own_load_text(r, low['target'], brief)}."
        )
    text = (
        f" With the DC load held to at most {f(cap)}{' (1 at full saturation)' if brief else ', in the stored layout,'} "
        f"{'the gain over the baseline' if brief else 'D3 − D2'} is {f(low['capped'])} dB at the lowest common rate"
    )
    if below:
        text += (
            f", where {'the baseline' if brief else 'D2'} draws only {f(low['capped_loads'][0])}"
        )
        text += "" if brief else _own_load_text(r, low["target"])
    rest = [e for e in rows if e["capped_loads"][0] >= cap * (1 - curves.LOAD_TOL)]
    if below and rest and rest == rows[-len(rest) :]:
        text += (
            f"{' (one layout)' if brief else ''}. From {f(rest[0]['target'], 1)} to {f(rest[-1]['target'], 1)} dB it is "
            f"at most {at_most(max(e['capped'] for e in rest))} dB"
        )
    return text + "."


def ku_points(r: Results) -> dict | None:
    """The Ku-band points by (curve, case, layout, target): those of the gate for the main curve, those
    of the runs on softer curves if they are stored. None without the gate."""
    if r.gate is None:
        return None
    at = {
        (p["curve"], p["case"], p["layout"], p["target_db"]): p
        for p in (r.curves or {}).get("points", ())
    }
    return at | {("rapp2", "Ku", p["layout"], p["target_db"]): p for p in r.gate["points"]}


def _extra_dc(p: dict, base: str) -> float:
    """DC power that D3 draws in addition to a baseline (ratio minus one)."""
    return p["designs"]["D3"]["dc_load"] / p["designs"][base]["dc_load"] - 1.0


def ku_medians(r: Results, curve: str) -> dict | None:
    """Medians over the five layouts per target and ranges over all points; None if not stored.

    ``d2``, ``best``, ``per_dc`` (against the best baseline by that measure) and ``capped`` (D3 - D2
    under the DC cap): one value per target. ``least`` and ``most``: single values of ``best``.
    ``dc`` and ``dc_best``: smallest and largest additional DC power against D2 and the best
    baseline, ``above_d2``: largest lead of the best baseline over D2, ``loads``: smallest and
    largest DC load of D2 under the cap, ``below_cap``: points at which it draws less than D3 there.
    ``capped_best``: points at which the best baseline is a design made under the cap.
    """
    at = ku_points(r)
    keys = [[(curve, "Ku", n, t) for n in curves.gate.LAYOUTS] for t in GATE_TARGETS]
    if at is None or any(k not in at for row in keys for k in row):
        return None
    sets = [[at[k] for k in row] for row in keys]
    points = [p for row in sets for p in row]

    def median(what):
        return [float(np.median([what(p) for p in row])) for row in sets]

    def over(tag, key="gs_db"):
        return lambda p: p["designs"]["D3" + tag][key] - p["designs"]["D2" + tag][key]

    best = [p["compared"]["illumination"] for p in points]
    capped = [[p["designs"][n + curves.CAPPED]["dc_load"] for n in ("D2", "D3")] for p in points]
    lead = [
        p["designs"][b["best"]]["gs_db"] - p["designs"]["D2"]["gs_db"]
        for p, b in zip(points, best, strict=True)
    ]
    extra = [_extra_dc(p, b["best"]) for p, b in zip(points, best, strict=True)]
    return {
        "d2": median(over("")),
        "best": median(lambda p: p["compared"]["illumination"]["db"]),
        "per_dc": median(lambda p: p["compared"]["per_dc"]["db"]),
        "capped": median(over(curves.CAPPED)),
        "least": min(b["db"] for b in best),
        "most": max(b["db"] for b in best),
        "dc": (min(_extra_dc(p, "D2") for p in points), max(_extra_dc(p, "D2") for p in points)),
        "dc_best": (min(extra), max(extra)),
        "above_d2": max(lead),
        "capped_best": sum("@" in b["best"] for b in best),
        "loads": (min(a for a, _ in capped), max(a for a, _ in capped)),
        "below_cap": sum(b > a * (1 + curves.LOAD_TOL) for a, b in capped),
        "points": len(points),
    }


def percent(pair) -> str:
    """A range of ratios in whole per cent."""
    return f"{values([100 * x for x in pair], 0)} %"


def equal_load(r: Results, curve: str) -> list[dict] | None:
    """D3 - D2 per target at the DC load that D2 draws under the cap, None if not stored.

    Where the two loads differ, D3 is the one designed again for the load of D2. ``median``,
    ``least`` and ``most`` are taken over the five layouts.
    """
    if "equal_load" not in (r.curves or {}) or (at := ku_points(r)) is None:
        return None
    again = {(e["curve"], e["layout"], e["target_db"]): e["D3"] for e in r.curves["equal_load"]}
    out = []
    for t in GATE_TARGETS:
        v = []
        for layout in curves.gate.LAYOUTS:
            d = at[curve, "Ku", layout, t]["designs"]
            d3 = again.get((curve, layout, t), d["D3" + curves.CAPPED])
            v.append(curves.gate.difference(d3, d["D2" + curves.CAPPED]))
        m = curves.gate.median_of(v)
        out.append({k: m[f"{k}_db"] for k in ("median", "least")} | {"most": m["largest_db"]})
    return out


OVER_DB = 1.0  # D2 this far above its SINDR target does not count as held at the target


def overshoot(r: Results, curve: str) -> list[dict] | None:
    """The points of :func:`equal_load` one by one: how far D2 and D3 exceed the SINDR target.

    ``d2``, ``d3``: smallest SINDR over the users minus the target, as calibrated (dB). ``gain``:
    D3 - D2 at the DC load of D2. ``target``: the SINDR target.
    """
    if "equal_load" not in (r.curves or {}) or (at := ku_points(r)) is None:
        return None
    again = {(e["curve"], e["layout"], e["target_db"]): e["D3"] for e in r.curves["equal_load"]}
    out = []
    for t in GATE_TARGETS:
        for layout in curves.gate.LAYOUTS:
            d = at[curve, "Ku", layout, t]["designs"]
            d2, d3 = (d[n + curves.CAPPED] for n in ("D2", "D3"))
            d3 = again.get((curve, layout, t), d3)
            out.append(
                {
                    "target": t,
                    "d2": d2["sindr_excess_db"],
                    "d3": d3["sindr_excess_db"],
                    "gain": d3["gs_db"] - d2["gs_db"],
                }
            )
    return out


def overshoot_text(r: Results, brief: bool = False) -> str:
    """Softer curves: the gain at equal DC load is not one at equal SINDR; empty if it cannot be said.

    Said in this form only while every gain above those of the other points belongs to a point at
    which D2 exceeds its target by more than ``OVER_DB``.
    """
    sets = [overshoot(r, c) for c in SOFT]
    if None in sets:
        return ""
    rows = [e for v in sets for e in v]
    over = [e for e in rows if e["d2"] > OVER_DB]
    rest = [e for e in rows if e["d2"] <= OVER_DB]
    if not over or not rest or max(e["gain"] for e in over) <= max(e["gain"] for e in rest):
        return ""
    top = at_most(max(e["gain"] for e in rest))
    if brief:
        return f"; above {top} dB only where D2 exceeds its target by over {OVER_DB:g} dB"
    return (
        " The values at equal DC load are differences at equal SINDR target and not at equal SINDR: at "
        f"{len(over)} of the {len(rows)} points on the two softer curves D2, which the error-vector magnitude rule stops, "
        f"exceeds its target by more than {OVER_DB:g} dB (by up to {f(max(e['d2'] for e in over))} dB), and there D3 − D2 is "
        f"{_span(e['gain'] for e in over)} dB. At the other {len(rest)} points it is {_span(e['gain'] for e in rest)} dB. "
        f"At the {len(over)} points D3 gives up SINDR that D2 still delivers, so these values are no gains at equal rate."
    )


def redesign_change(r: Results) -> float:
    """Largest change of D2 when it is designed again for the load it already had (dB)."""
    at = ku_points(r)
    return max(
        abs(
            e["D2"]["gs_db"]
            - at[e["curve"], "Ku", e["layout"], e["target_db"]]["designs"]["D2" + curves.CAPPED][
                "gs_db"
            ]
        )
        for e in r.curves["equal_load"]
    )


def spread(rows: list[dict]) -> str:
    """Smallest and largest single layout over the targets."""
    return f"{f(min(x['least'] for x in rows))} to {f(max(x['most'] for x in rows))} dB"


IN_SHORT = "given amplifiers and no DC limit: gain; at equal DC load with the main curve: none"


def equal_load_text(r: Results, brief: bool = False) -> str:
    """Ku band, main curve: what is left at the DC load of D2, over the layouts; empty if not stored.

    The short form of the result is added only if it is true: the rule of the gate is met, and no
    median at equal load is larger than the change that a second design of D2 brings.
    """
    main = equal_load(r, "rapp2")
    if main is None:
        return ""
    change, medians = redesign_change(r), join_db(x["median"] for x in main)
    if brief:
        text = (
            f" At D2's DC load under a {f(curves.gate.DC_CAP)} cap (saturation: 1), "
            f"{medians} dB remain (largest layout {f(max(x['most'] for x in main))} dB)."
        )
    else:
        text = (
            f" At the DC load that D2 draws under a cap of {f(curves.gate.DC_CAP)} the medians of D3 − D2 over the "
            f"{COUNT[len(curves.gate.LAYOUTS)]} layouts are {medians} dB at these targets, with single layouts from "
            f"{spread(main)}. Differences of {f(change)} dB or less carry no meaning, because D2 designed again for the "
            "same load moves by up to that much."
        )
    if holds(ku_medians(r, "rapp2")) and max(x["median"] for x in main) <= change:
        text += f" {'In short, at these Ku-band targets' if brief else 'In short, for these targets in Ku band'}: {IN_SHORT}."
    return text


def holds(m: dict) -> bool:
    """The rule of the gate: a median of at least 0.5 dB over the best baseline at each target."""
    return min(m["best"]) >= curves.gate.GATE_DB


def ku_gain_text(r: Results, brief: bool = False) -> str:
    """The Ku-band gain over the strongest baselines tried, with its DC cost; empty without the gate.

    The DC statement stands in the same sentence or the next one, so that no text can quote the
    gain without it.
    """
    m = ku_medians(r, "rapp2")
    if m is None:
        return ""
    n = COUNT[len(curves.gate.LAYOUTS)]
    return (
        " In Ku band, with given amplifiers and no limit on the DC power, "
        f"{'an amplifier-aware design' if brief else 'D3'} gains "
        f"{join_db(m['best'])} dB over the best {'baseline' if brief else 'of several baselines'} at SINDR targets of {targets_db(GATE_TARGETS)} "
        f"({f'{n}-layout medians' if brief else f'medians over {n} user layouts'}) and draws {percent(m['dc_best'])} "
        "more DC power."
    )


def _soft_equal_text(r: Results, brief: bool) -> str:
    """The softer curves at the DC load of D2. The GaN fit never stands without its reservation."""
    rows = [equal_load(r, c) for c in SOFT]
    if None in rows:
        return ""
    if brief:
        every = [x for v in rows for x in v]
        a, b = (values(sorted(x["median"] for x in v)[:: len(v) - 1]) for v in rows)
        return (
            f"; at equal DC load it is {a} dB with one and {b} dB with the other (single layouts {spread(every)}), "
            f"which is assumed above its measured range{overshoot_text(r, brief)}."
        )
    return (
        " At the DC load that D2 draws under the cap, the medians are "
        + " and ".join(
            f"{join_db(x['median'] for x in v)} dB (single layouts {spread(v)}) with the "
            + ("Rapp curve $s = 1$" if c == "rapp1" else "GaN fit")
            for c, v in zip(SOFT, rows, strict=True)
        )
        + f". {gan_note(r)}{overshoot_text(r)}"
    )


def gan_note(r: Results) -> str:
    """Why the GaN rows at equal load are no finding about a measured amplifier."""
    at, tag = ku_points(r), "D3" + curves.CAPPED
    v = [
        at["gan3.9", "Ku", n, t]["designs"][tag]["beyond"]
        for n in curves.gate.LAYOUTS
        for t in GATE_TARGETS
    ]
    lower = sum(e["curve"] == "gan3.9" for e in r.curves.get("equal_load", ()))
    return (
        f"Under the cap {percent((min(v), max(v)))} of the input samples of D3 lie above the measured range of that "
        "fit, where the curve is assumed, so its values are no finding about a measured amplifier."
        + (
            f" This share is that of D3 at the cap itself; for the {lower} designs of D3 made again at a lower load it was "
            "not stored."
            if lower
            else ""
        )
    )


def soft_curves_text(r: Results, brief: bool = False) -> str:
    """The softer amplifier curves, for the abstract (``brief``), discussion and conclusion."""
    found = [m for c in SOFT if (m := ku_medians(r, c))]
    if len(found) < len(SOFT):
        return ""
    least = math.floor(100 * min(min(m["best"]) for m in found) + 1e-9) / 100
    if all(holds(m) for m in found):
        text = f" With two softer {'' if brief else 'amplifier '}curves this median gain without a DC limit is at least {f(least)} dB"
        if not (more := _soft_equal_text(r, brief)):
            return text + "."
        return text + (more if brief else "." + more)
    return (
        " With softer amplifier curves the median gain falls below "
        f"{curves.gate.GATE_DB:g} dB at some target ({f(least)} dB), so the statement holds for the main curve only."
    )


def _s_over_text(rows: list[dict]) -> str:
    """Where D2 passes its target by more than OVER_DB, D3 - D2 is no difference at equal SINDR."""
    known = [e for e in rows if None not in (e["over"], e["capped_over"])]
    far = [e for e in known if max(e["over"], e["capped_over"]) > OVER_DB]
    if not far:
        return ""
    return (
        f" At {targets_db(e['target'] for e in far)} these are not differences at equal SINDR: D2 exceeds its target by "
        f"{join_db((e['over'] for e in far), 1)} dB, under the cap by {join_db((e['capped_over'] for e in far), 1)} dB."
    )


def s_dc_text(r: Results) -> str:
    """D3 against D2 in the main S-band case with and without the larger DC cap; empty if not stored."""
    rows = [e for e in dc_rows(r, MAIN) if e["capped"] is not None]
    rows = [e for e in rows if min(abs(e["target"] - t) for t in curves.TARGETS_DB["S"]) < 1e-3]
    if len(rows) < 2:
        return ""
    extra = max(e["loads"][1] / e["loads"][0] - 1.0 for e in rows)
    return (
        f" In the main S-band case D3 − D2 is {join_db(e['gain'] for e in rows)} dB at the SINDR targets "
        f"{targets_db(e['target'] for e in rows)} without a DC limit, where D3 draws up to {f(100 * extra, 0)} % "
        f"more DC power, and {join_db(e['capped'] for e in rows)} dB with the DC load held to at most 0.60"
        + (
            ", which both designs use fully."
            if all(min(e["capped_loads"]) >= 0.6 * (1 - curves.LOAD_TOL) for e in rows)
            else "."
        )
        + _s_over_text(rows)
    )


def _ku_cost_section(r: Results) -> list[str]:
    """DC power beside the gain of D3 along the Ku-band front."""
    rows = dc_rows(r, KU[0])
    known = [e for e in rows if e["capped"] is not None]
    if len(known) < 2:
        return []
    extra = [e["loads"][1] / e["loads"][0] - 1.0 for e in rows]
    short = [e for e in known if e["capped_loads"][0] < 0.6 * (1 - curves.LOAD_TOL)]
    text = (
        "*What the gain of D3 costs in DC power.* The gain of D3 over D2 is a statement about given amplifiers "
        "without a limit on the DC power: D3 drives the amplifiers harder and draws "
        f"{percent((min(extra), max(extra)))} more DC power than D2 over the targets of the main Ku-band case "
        f"(table below).{dc_cost_text(r)}"
    )
    if len(short) > 1:
        text += (
            f" At the {COUNT.get(len(short), len(short))} lowest targets, {targets_db(e['target'] for e in short)}, D2 "
            "stays below the cap, because the error-vector magnitude rule stops it, while D3 uses the whole cap: the "
            f"{join_db(e['capped'] for e in short)} dB there are not differences at equal consumption."
        )
        again = [e for e in (r.explanation or {}).get("lowest", ()) if "D2" in e]
        if far := [e for e in again if e["D2"]["sindr_excess_db"] > OVER_DB]:
            text += (
                f" Nor are all of them at equal SINDR: designed again at its own load, D2 exceeds the target by "
                f"{join_db((e['D2']['sindr_excess_db'] for e in far), 1)} dB at {targets_db(e['target_db'] for e in far)}."
            )
    text += (
        " A cap on the DC load describes a limit of the supply; per unit of DC power D3 − D2 is "
        f"{_span((e['per_dc'] for e in rows), sign=True)} dB."
    )

    def loads(v):
        return f"{f(v[0])} / {f(v[1])}" if v else "–"

    return [
        text,
        "",
        table(
            [
                "SINDR target [dB]",
                "D3 − D2, no DC limit",
                "DC load D2 / D3",
                "D3 − D2 per unit DC power",
                "D3 − D2, DC load ≤ 0.60",
                "DC load D2 / D3",
            ],
            [
                [
                    f(e["target"]),
                    f(e["gain"], 2, True),
                    loads(e["loads"]),
                    f(e["per_dc"], 2, True),
                    "–" if e["capped"] is None else f(e["capped"], 2, True),
                    loads(e["capped_loads"]),
                ]
                for e in rows
            ],
        ),
        "",
        ": Main Ku-band case, stored user layout: D3 − D2 in dB at equal SINDR target, symbol rate, each design as "
        "computed for its own target. A dash: no design of one of the two.",
        "",
    ]


def _gate_section(r: Results) -> list[str]:
    """The Ku-band gain against stronger baselines and in further layouts (gate G1)."""
    m = ku_medians(r, "rapp2")
    if m is None:
        return []
    n = len(curves.gate.LAYOUTS)
    verdict = "It is met" if holds(m) else "It is not met"
    return [
        f"*Stronger baselines and other user positions.* At the targets {targets_db(GATE_TARGETS)} the comparison was "
        "repeated with baselines that have more freedom than D2, which has one back-off and one margin: a power knob "
        "per user, a power limit per element, a distortion level added to the noise, and the first two together. Like "
        "D2 they know the curve of a single element; none of them models where the distortion of the array goes. "
        "The designs made under the DC cap are admitted as candidates for the best baseline as well, because they are "
        f"also valid without it ({m['capped_best']} of {m['points']} points here). "
        f"{COUNT[n].capitalize()} layouts of the four users were used, the stored one and {COUNT[n - 1]} drawn at random. "
        "The rule was written before the run: the median over the layouts of D3 minus the best baseline is at least "
        f"{curves.gate.GATE_DB:g} dB at each target. {verdict}: the medians are {join_db(m['best'])} dB, with single "
        f"values from {f(m['least'])} to {f(m['most'])} dB; the best baseline lies at most {at_most(m['above_d2'])} dB "
        f"above D2. This again holds for given amplifiers without a DC limit: D3 draws {percent(m['dc_best'])} more DC "
        f"power than the best baseline. Per unit of DC power the medians are {join_db(m['per_dc'])} dB, and D3 − D2 with "
        f"the DC load held to at most {curves.gate.DC_CAP:.2f} has the medians {join_db(m['capped'])} dB."
        + equal_load_text(r),
        "",
    ]


def _curves_section(r: Results) -> list[str]:
    """D2, D3 and the stronger baselines on softer amplifier curves (DEC-59); needs the gate as well."""
    at, main = ku_points(r), ku_medians(r, "rapp2")
    soft = {c: m for c in SOFT if (m := ku_medians(r, c))}
    s_targets = curves.TARGETS_DB["S"]
    if main is None or len(soft) < len(SOFT):
        return []
    equal = {c: equal_load(r, c) for c in ("rapp2", *SOFT)}
    with_equal = all(equal.values())

    def cell(v):
        return " / ".join(f(x) for x in v)

    rows = []
    for c, m in (("rapp2", main), *soft.items()):
        row = ["Ku, 5 layouts", CURVE_TEXT[c], cell(m["d2"]), cell(m["best"]), percent(m["dc"])]
        rows.append([*row, cell(m["capped"])])
    s_rows = {}
    for c in curves.CURVES:
        pts = [at.get((c, "S", "stored", t)) for t in s_targets]
        if None in pts:
            continue
        d = [p["designs"] for p in pts]
        s_rows[c] = {
            "d2": [x["D3"]["gs_db"] - x["D2"]["gs_db"] for x in d],
            "best": [p["compared"]["illumination"]["db"] for p in pts],
            "dc": [_extra_dc(p, "D2") for p in pts],
            "capped": [
                x["D3" + curves.CAPPED]["gs_db"] - x["D2" + curves.CAPPED]["gs_db"] for x in d
            ],
        }
        e = s_rows[c]
        row = ["S, 1 layout", CURVE_TEXT[c], cell(e["d2"]), cell(e["best"])]
        rows.append([*row, percent((max(0.0, min(e["dc"])), max(e["dc"]))), cell(e["capped"])])
    beyond = [
        at["gan3.9", "Ku", n, t]["designs"]["D3"]["beyond"]
        for n in curves.gate.LAYOUTS
        for t in GATE_TARGETS
    ]
    verdict = (
        "The rule stated in Section “Second case: Ku band”, a median of at least 0.5 dB over the best baseline at each "
        "target, was applied to each curve; it is met on both."
        if all(holds(m) for m in soft.values())
        else "The rule of a median of at least 0.5 dB over the best baseline at each target is not met on both curves, so "
        "the Ku-band statement is restricted to the main curve."
    )
    text = (
        "The Rapp law with $s = 2$ is an assumption. D2, D3 and the stronger baselines were therefore designed again on "
        "softer curves, with the rules, targets and search settings of the two main cases: the Rapp law with $s = 1$, "
        "and a memoryless polynomial with phase shift that was fitted to a measured GaN amplifier at 8 GHz "
        "[@thys2026], continued above its measured range by an assumed law that saturates 3.9 dB (as a check 2.0 dB) "
        "above the end of the measured curve. Every design knows the curve it is used on. The reading was "
        f"fixed before the run. {verdict}"
    )
    ku = (
        "*Ku band.* The median gain over the best baseline is "
        + " and ".join(f"{join_db(m['best'])} dB ({CURVE_TEXT[c]})" for c, m in soft.items())
        + f" against {join_db(main['best'])} dB with the main curve, again with given amplifiers and no DC limit: D3 "
        f"draws {' and '.join(percent(m['dc']) for m in soft.values())} more DC power than D2. With the DC load held to at "
        f"most {curves.gate.DC_CAP:.2f} the medians of D3 − D2 are "
        + " and ".join(f"{join_db(m['capped'])} dB" for m in soft.values())
        + ". These are not values at equal DC power: D2 stays below the cap that D3 uses fully at "
        + join(
            f"{m['below_cap']} of {m['points']} points ({CURVE_TEXT[c]})" for c, m in soft.items()
        )
        + f", with a load down to {f(min(m['loads'][0] for m in soft.values()))}."
    )
    if with_equal:
        ku += (
            " D3 was therefore designed again, with the same search and calibration, at the DC load that D2 draws there; "
            "this run was added after the results were seen and carries no verdict (second table). With the main curve "
            f"the medians are {join_db(x['median'] for x in equal['rapp2'])} dB."
            f"{_soft_equal_text(r, brief=False)} Over all three curves D3 exceeds its target by at most "
            f"{at_most(max(e['d3'] for c in equal for e in overshoot(r, c)))} dB, and with the main curve D2 by at most "
            f"{at_most(max(e['d2'] for e in overshoot(r, 'rapp2')))} dB. Differences of {f(redesign_change(r))} dB or less "
            "carry no meaning."
        )
    ku += (
        f" Without a DC limit {percent((min(beyond), max(beyond)))} of the input samples of D3 lie above the measured range "
        "in the GaN rows, so these rows describe a soft curve with a phase shift and not a measured amplifier."
    )
    out = ["## Sensitivity to the amplifier curve", "", text, "", ku, ""]
    if len(s_rows) == len(curves.CURVES):
        ref = s_rows["rapp2"]["d2"]
        moved = max(
            abs(a - b)
            for c, e in s_rows.items()
            for a, b in zip(e["d2"], ref, strict=True)
            if c != "rapp2"
        )
        equal_dc = [c for c in s_rows if c != "rapp2" and max(map(abs, s_rows[c]["dc"])) < 0.005]
        s_text = (
            f"*S band.* Only the stored layout was run, so there is no verdict. D3 − D2 changes by at most {at_most(moved)} dB "
            f"between the curves at the targets {targets_db(s_targets)}, and no trend is seen."
        )
        if equal_dc:
            s_text += (
                " On the softer curves the leakage rule stops both designs, which then draw the same DC power to within "
                "0.5 %: there the differences are values at equal DC power as well."
            )
        far = []
        for t in s_targets:
            v = [at[c, "S", "stored", t]["designs"]["D2"]["sindr_excess_db"] for c in curves.CURVES]
            if min(v) > OVER_DB:
                far.append(f"{_span(v, 1)} dB at the target {f(t, 1)} dB")
        if far:
            s_text += (
                f" Not all of them are values at equal SINDR: without a DC limit D2 exceeds its target by {join(far)} on the "
                f"{COUNT[len(curves.CURVES)]} curves of the table."
                + _s_over_text(
                    [
                        e
                        for e in dc_rows(r, MAIN)
                        if e["capped"] is not None
                        and min(abs(e["target"] - t) for t in s_targets) < 1e-3
                    ]
                ).replace(" At ", " With the main curve, at ", 1)
            )
        out += [s_text, ""]
    head = [
        "Band",
        "Amplifier curve",
        "D3 − D2",
        "D3 − best baseline",
        "additional DC power of D3 over D2",
        "D3 − D2, DC load ≤ 0.60",
    ]
    out += [
        table(head, rows),
        "",
        f": Illumination differences in dB at the SINDR targets {targets_db(GATE_TARGETS)} (Ku band, medians over five "
        f"layouts) and {targets_db(s_targets)} (S band, one layout); symbol rate. Without a DC limit unless marked. GaN "
        "fit: the number is the assumed distance of the saturation above the end of the measured curve.",
        "",
    ]
    if with_equal:
        out += [
            table(
                [
                    "Amplifier curve (Ku band)",
                    "DC load of both",
                    *(f"target {f(t, 1)} dB" for t in GATE_TARGETS),
                    "D2 above its SINDR target",
                ],
                [
                    [
                        CURVE_TEXT[c],
                        values(m["loads"], 2),
                        *(
                            f"{f(x['median'])} ({values((x['least'], x['most']), 2)})"
                            for x in equal[c]
                        ),
                        cell(
                            max(e["d2"] for e in overshoot(r, c) if e["target"] == t)
                            for t in GATE_TARGETS
                        ),
                    ]
                    for c, m in (("rapp2", main), *soft.items())
                ],
            ),
            "",
            ": D3 − D2 in dB with D3 at the DC load that D2 draws under the cap of 0.60: median over the five layouts "
            "and, in brackets, the smallest and the largest layout. Last column: how far D2 exceeds its target in dB, the "
            "largest layout at each of the three targets. Added after the results were seen. The GaN fit is assumed above "
            "its measured range.",
            "",
        ]
    return [*out, *_explanation_text(r)]


def explained(r: Results) -> dict | None:
    """Numbers of the explanation, reduced over the points; None if they are not stored."""
    points = (r.explanation or {}).get("points")
    if not points:
        return None
    ku = {c: [p for p in points if (p["curve"], p["case"]) == (c, "Ku")] for c in ("rapp2", *SOFT)}
    if any(len(v) != len(curves.gate.LAYOUTS) * len(GATE_TARGETS) for v in ku.values()):
        return None
    main = {(p["layout"], p["target_db"]): p for p in ku["rapp2"]}

    def lost(p, n):
        return main[p["layout"], p["target_db"]][n]["gs_db"] - p[n]["gs_db"]

    every = [p for v in ku.values() for p in v]
    return {
        "no_evm": max(p["no_evm_db"] for p in every),
        "distortion": {
            n: (
                min(p[n]["distortion_db"] for p in every),
                max(p[n]["distortion_db"] for p in every),
            )
            for n in ("D2", "D3")
        },
        "loss": {n: float(np.median([lost(p, n) for p in ku["rapp1"]])) for n in ("D2", "D3")},
        "misfit": max(abs(p["D2"]["even_loss_db"] - lost(p, "D2")) for p in ku["rapp1"]),
        "even_d3": float(np.median([p["D3"]["even_loss_db"] for p in ku["rapp1"]])),
        "gan": {
            "misfit": max(abs(p["D2"]["even_loss_db"] - lost(p, "D2")) for p in ku["gan3.9"]),
            "loss": {n: float(np.median([lost(p, n) for p in ku["gan3.9"]])) for n in ("D2", "D3")},
            "even": {
                n: float(np.median([p[n]["even_loss_db"] for p in ku["gan3.9"]]))
                for n in ("D2", "D3")
            },
        },
        "drive": [
            p["D3"]["mean_drive_db"] - p["D2"]["mean_drive_db"]
            for p in sorted(ku["rapp2"], key=lambda p: p["target_db"])
        ],
    }


def _explanation_text(r: Results) -> list[str]:
    e, main, soft = explained(r), ku_medians(r, "rapp2"), ku_medians(r, "rapp1")
    if e is None or main is None or soft is None:
        return []
    a, b, gan = e["distortion"]["D2"], e["distortion"]["D3"], e["gan"]
    text = (
        "*An explanation, made after the results were seen.* It is restricted to the Ku-band case as computed (8 × 8 "
        "elements, four users, Gaussian symbols, an error-vector magnitude limit of 17.5 %, no DC limit). There the "
        f"median gain of D3 over D2 grows from {join_db(main['d2'])} dB with $s = 2$ to {join_db(soft['d2'])} dB with "
        "$s = 1$. In the designs made without the error-vector magnitude rule, with which the calibration starts, the "
        f"difference is at most {at_most(e['no_evm'])} dB at these targets. With the rule, the radiated distortion of D2 "
        f"lies {f(a[0], 0)} to {f(a[1], 0)} dB relative to its linear part, while D3 works at {f(b[0], 0)} to "
        f"{f(b[1], 0)} dB. Going from $s = 2$ to $s = 1$ costs D2 {f(e['loss']['D2'], 1)} dB of illumination and D3 "
        f"{f(e['loss']['D3'], 1)} dB (medians). The output power at which an evenly driven array has the distortion ratio "
        f"of D2 predicts the loss of D2 within {at_most(e['misfit'])} dB, but only {f(e['even_d3'], 1)} dB of that of D3. "
        "For the GaN fit, which also shifts the phase, the same estimate is worse: it misses the loss of D2 by up to "
        f"{at_most(gan['misfit'])} dB (medians {f(gan['even']['D2'], 1)} dB estimated, {f(gan['loss']['D2'], 1)} dB found) and "
        f"gives {f(gan['even']['D3'], 1)} of the {f(gan['loss']['D3'], 1)} dB of D3. "
        "The explanation was not tested on a prediction made in advance, and it does not carry over to S band, where, "
        "with a leakage ratio of at least 24 dB and this error-vector magnitude limit, the leakage rule stops both designs on "
        "the softer curves."
    )
    return [text, ""]


def pairs(items) -> list[tuple]:
    """Neighbouring items."""
    items = list(items)
    return list(zip(items, items[1:], strict=False))


def _sensitivity_text(r: Results) -> list[str]:
    """The main case with other saturation powers, read from the stored summary."""
    s = r.summary.get("sensitivity") or {}
    cases = [c for c in s if r.gaps.get(c)]
    if len(cases) < 2:
        return []
    rows, spans, shaped = [], [], "D4 - D3, shaped"
    for c in cases:
        ref = s[c]["reference_point"]
        rows.append(
            [CASE_TEXT.get(c, c), f(s[c]["p_sat_w"], 2), f(ref["shortfall_db"], 2)]
            + [
                _cell(r.gap(c, label), "middle")
                for label in ("D3 - D2", "D4 - D3, shaped", "D4 - D2c, shaped")
            ]
        )
        if (g := r.gap(c, shaped)) and g["middle"] is not None:
            spans.append(g["middle"])
    text = (
        "The saturation power is not sourced: it follows from the assumption that the 3GPP EIRP is radiated "
        "at a given back-off below saturation. The main case was repeated with other values of this reference "
        "back-off, which change the saturation power and with it the signal-to-noise ratio of the users, but "
        "not the drive caps. "
    )
    if spans:
        text += (
            f"After pulse shaping D4 − D3 at the middle rate is {values((min(spans), max(spans)), 2, True)} dB over "
            f"these {len(spans)} cases. "
        )
    short = [(c, s[c]["reference_point"]["shortfall_db"]) for c in cases]
    for c, v in short:
        if v > 0.005:
            text += (
                f"The case “{CASE_TEXT.get(c, c)}” contradicts its own assumption by {f(v, 2)} dB: the drive "
                "caps ask a Gaussian signal for more back-off than the reference back-off. "
            )
    known = [c for c in cases if s[c].get("gs_same_reference_db", {}).get("D4") is not None]
    if len(known) == len(cases):
        text += (
            f"At a minimum rate of {f(s[known[0]]['rate'], 2)} bit/s/Hz and in the power reference of the main "
            "case, the in-band illumination of D4 is "
            + ", ".join(
                f"{f(s[c]['gs_same_reference_db']['D4'], 2)} dB ({f(s[c]['p_sat_w'], 2)} W)"
                for c in known
            )
            + ". "
        )
        steps = [
            (
                db(s[b]["p_sat_w"] / s[a]["p_sat_w"]),
                s[b]["gs_same_reference_db"]["D4"] - s[a]["gs_same_reference_db"]["D4"],
            )
            for a, b in pairs(sorted(known, key=lambda c: s[c]["p_sat_w"]))
        ]
        if all(y > x + 0.05 for x, y in steps):
            text += (
                f"From one value to the next the illumination rises by {_span(y for _, y in steps)} dB and the "
                f"saturation power by {_span(x for x, _ in steps)} dB: it rises faster, because the signal-to-noise "
                "ratio of the users grows with the saturation power as well. "
            )
    if evm := evm_text(r, cases, bounds=False):
        text += evm + " "
    cal = calibration_text(r, [c for c in cases if c not in LIMITED], brief=True)
    head = ["Case", "saturation power [W]", "reference EIRP out of reach by [dB]"]
    head += ["D3 − D2 middle", "D4 − D3 shaped, middle", "D4 − D2c shaped, middle"]
    return [
        "## Sensitivity to the saturation power",
        "",
        text.strip(),
        "",
        *([f"For the other values of the back-off: {cal}", ""] if cal else []),
        table(head, rows),
        "",
        ": The main case at other saturation powers; differences in dB at the middle of the common range.",
        "",
    ]


def _opposite(s: dict) -> bool:
    """D4 loses under the DC cap and gains with resized amplifiers (low and middle rates)."""
    if not (s["capped"] and s["low"] and s["middle"]):
        return False
    return max(s["capped"]["low"], s["capped"]["middle"]) < 0 < min(s["low"] + s["middle"])


def largest_cost(entries) -> float | None:
    """Largest cost (dB) in entries of ``emission_readings``; None if one is beyond the estimate."""
    costs = [e["largest_cost_db"] for e in entries]
    return None if None in costs else max(costs, default=0.0)


def small(x: float) -> str:
    """A positive number of dB; "less than 0.01" where two decimals would print zero."""
    return f(x) if x >= 0.005 else "less than 0.01"


def cost_text(cost: float | None) -> str:
    if cost is None:
        return "more output power than the estimate covers"
    return f"at most {at_most(cost)} dB of output power"


def readings(r: Results) -> dict:
    """The emission readings per case, in the order in which the paper names the cases."""
    read = r.summary["emission_readings"]
    order = [c for c in LIMITED + KU + SENSITIVITY if c in read]
    return {c: read[c] for c in [*order, *(c for c in read if c not in order)]}


def short_counts(r: Results, case: str, design: str) -> tuple[int, int]:
    """(designs that read short of the leakage ratio or the mask, designs) along one stored front; for
    D4 the designs at the full amplitude of the drive cap only."""
    front, short, n = r.front.get(case, {}), 0, 0
    for p in front.get("points", ()):
        rec = p["designs"].get(design) or {}
        if not rec.get("feasible") or not rec.get("shaped"):
            continue
        if design == "D4" and (rec.get("amplitude_factor") or 1.0) < 1.0:
            continue
        seen = rep.emission_reading(
            rec, rep._aclr(front["spec"]), p.get("limits") or front.get("limits")
        )
        n += 1
        short += bool(seen["short"])
    return short, n


def leakage_margins(r: Results, cases, design: str) -> list[float]:
    """Leakage ratio on the reported block minus the limit (dB), for the stored designs of one kind."""
    out = []
    for c in cases:
        front = r.front.get(c, {})
        for p in front.get("points", ()):
            rec = p["designs"].get(design) or {}
            rules = (p.get("limits") or front.get("limits") or {}).get("emission") or {}
            limit = rules.get("aclr_min_db", rep._aclr(front["spec"]))
            value = (rec.get("shaped") or {}).get("aclr_db")
            if rec.get("feasible") and None not in (limit, value):
                out.append(value - limit)
    return out


def one_sided_text(r: Results, read: dict) -> str:
    """Where the shortfalls of D3 and D4 lie on one side, with the counts of every front of the scope."""
    names = {"D4": "D4 designs at the full amplitude", "D3": "D3 designs"}
    cases = [c for c in (MAIN, *KU) if c in read]
    count = {(c, d): short_counts(r, c, d) for c in cases for d in names}
    bands = {"the main case": [c for c in cases if c == MAIN]}
    bands["Ku band"] = [c for c in cases if c in KU]
    sided = {
        d: [
            b
            for b, cs in bands.items()
            if cs and all(2 * count[c, d][0] > count[c, d][1] for c in cs)
        ]
        for d in names
    }
    if not any(sided.values()):
        return ""
    who = " and ".join(f"of {d} in {join(b)}" for d, b in sided.items() if b)
    each = "; ".join(
        join(f"{count[c, d][0]} of {count[c, d][1]} {names[d]}" for d in names if count[c, d][1])
        + f" ({case_text(c)})"
        for c in cases
        if any(count[c, d][1] for d in names)
    )
    text = (
        f" The shortfalls {who} are one-sided: more than half of the designs of a front read short of the leakage "
        f"ratio or the mask. Short are, in the main case and the Ku-band cases and without a DC cap, {each}."
    )
    for d in names:
        for band, cs in bands.items():
            if not cs or not sum(count[c, d][1] for c in cs):
                continue
            margins = leakage_margins(r, cs, d)
            if not margins:
                continue
            if not any(count[c, d][0] for c in cs):
                if min(margins) > 0:
                    text += (
                        f" {d} has no short reading in {band}: its leakage ratio lies {_span(margins)} dB above the "
                        "limit there."
                    )
            elif d == "D3" and band in sided[d] and min(margins) < 0 < max(margins):
                text += (
                    f" The leakage ratio of {d} in {band} lies on both sides of the limit, by "
                    f"{_span(margins, sign=True)} dB, so for {d} this is a majority and no more."
                )
    return (
        text
        + " All targets of a case are read on the same draw of symbols, so these readings are close to one "
        "observation, and the band of the test signal describes neither design. What separate runs with other "
        "draws show, and which excess they leave open, is said in the Limitations under “Readings of the leakage "
        "ratio and the mask”."
    )


def emission_text(r: Results) -> list[str]:
    """How far the stored designs read short of leakage ratio and mask, and what that is worth."""
    read = readings(r)
    if not read:
        return []
    points, short, unread, unranked = (
        sum(e[k] for e in read.values()) for k in ("points", "short", "not_measured", "not_ranked")
    )
    tie = max(e["tie_db"] for e in read.values())
    text = (
        "The drive caps make long test signals of one element meet the leakage ratio and the emission mask. A "
        "stored design is read on its reported block, which is short, and its reading is not corrected. "
        + (f"{short} of the" if short else "None of the")
        + f" {points} designs without a DC cap in the cases with an emission limit "
        + (
            "read below one of these two rules, by however little."
            if short
            else "reads below one of these two rules."
        )
    )
    if short:
        cost = largest_cost(read.values())
        text += (
            " The table gives the largest shortfall of each case and the output power that removing a shortfall "
            "would cost, estimated on the test signal of the same family (constant envelope for D4, Gaussian for "
            "the others), whose drive is lowered from the cap until it has gained the shortfall. "
        )
        if cost is not None and cost < tie:
            text += (
                f"Every such cost is below {tie:g} dB, the smallest difference by which the comparison with the "
                "separate detection model (Section 2.5) ranks two designs."
            )
        else:
            n = sum(
                e["largest_cost_db"] is None or e["largest_cost_db"] >= tie for e in read.values()
            )
            text += (
                f"In {n} of the {len(read)} cases such a cost reaches {tie:g} dB, the smallest difference by which "
                "the comparison with the separate detection model (Section 2.5) ranks two designs, or is beyond the "
                "estimate."
            )
    if unread:
        text += (
            f" For {unread} of the {points} designs a value is missing under a rule of the case."
        )
    if unranked:
        text += (
            f" That comparison leaves {unranked} of the {points} designs out of its ranking for such a "
            "cost, a missing value or an error-vector magnitude above the rule."
        )
    text += one_sided_text(r, read)
    rows = []
    for case, e in read.items():
        cells = ["–"] * 3
        if e["short"]:
            design, rule, target = e["largest_shortfall_at"]
            cost = e["largest_cost_db"]
            cells = [small(e["largest_shortfall_db"])]
            cells += [f"{design}, {SPECTRAL[rule]}, target {f(target)} dB"]
            cells += ["beyond the estimate" if cost is None else small(cost)]
        rows.append([case_text(case), e["points"], e["short"], *cells])
    head = ["Case", "designs", "short of a rule", "largest shortfall [dB]", "where"]
    return [
        text,
        "",
        table([*head, "largest cost of removing one [dB of output power]"], rows),
        "",
        ": Readings of the stored designs D2, D2c, D3 and D4 against the leakage ratio and the emission mask. "
        "The largest shortfall and the largest cost of a case can belong to different designs. The table rounds "
        "to the nearest 0.01 dB; a value given with “at most” in the text is rounded up and can be 0.01 dB larger.",
        "",
    ]


def _checks_text(r: Results) -> list[str]:
    s, chk = r.summary, r.summary["checks"]
    cases = r.cases(LIMITED, "D4 - D3, shaped")
    spans = [r.span(cases, "D4 - D3, shaped", k) for k in ("low", "middle")]
    changed, n = [text for _, text in variants(r)], len(cases)
    out = f"The tables above include the variants: {join(changed)}. " if changed else ""
    out += (
        f"After pulse shaping D4 − D3 is {span_signed(spans[0])} dB at the lowest common rate and "
        f"{span_signed(spans[1])} dB in the middle "
        + (
            f"over the {n} emission-limited cases. "
            if n > 1
            else "in the one emission-limited case. "
        )
        + "At the end of the rate range of a linear design the differences can become "
        "large because that front ends; these values describe where a front stops, not a typical gain."
    )
    health, c = s["search_health"], r.search_counts()
    n_d2c = health.get("d2c_points_by_group", {}).get("emission limit", health["d2c_points"])
    text = (
        (
            f"{chk['points']} operating points are stored over all cases, those of the other band and of the "
            "sensitivity runs included; the checks of this paragraph up to the searches run over all of them. The dual bounds lie between "
            f"{chk['certificate_gap_db_min']:.1e} and {chk['certificate_gap_db_max']:.1e} dB above the primal values "
            f"({chk['certificates']} bounds). "
        )
        .replace("e-0", "e-")
        .replace("-", "−")
    )
    if chk["failures"] == 0:
        text += (
            f"None of {chk['gauss_bound_checked']} D2 or D3 points without a DC cap lies above D1g and none of "
            f"{chk['bound_checked']} points of D2, D3 and D4 above D1c; {chk['bound_loose_checked']} points under a "
            "DC cap were compared with the same bounds, which are loose there because they ignore the cap; "
            f"none of {chk['d2c_bound_checked']} D2c points lies above D1."
        )
    else:
        text += f"{chk['failures']} consistency checks fail; they are listed in the results file."
    text += d3_starts_text(chk) + sharing_text(s)
    missing = c["max-min"] + c["d3-d2"] + c["d2c-plain"]
    text += (
        f" The searches are less certain. In the S-band cases with the {ACLR_DB:g} dB limit and the reference "
        f"saturation power, {missing} targets have no point although other stored "
        f"results show that one exists, {c['d2c-miss']} of {n_d2c} D2c points miss their "
        f"target or an emission rule on the reporting block, and {c['edge']} have a parameter at an end of "
        "its search range. The results file lists them, and those of the other cases."
    )
    if c["d2-d3"]:
        text += (
            f" At {c['d2-d3']} further targets D3 has a point and D2 has none; the stored data do not decide "
            "whether the D2 search failed there or D2 cannot meet the target."
        )
    if c.get("d4-missing"):
        absent = [
            e
            for e in health["list"]
            if e["kind"] == "d4-missing"
            and e["group"] == "emission limit"
            and "@" not in e["design"]
        ]
        text += (
            f" At {c['d4-missing']} targets of these cases no D4 design was found although D2 or D3 has one, "
            + (
                "all under a DC cap"
                if not absent
                else "all but "
                + "; ".join(
                    f"one ({CASE_TEXT[e['case']]}, target {f(e['gamma_db'])} dB)" for e in absent
                )
                + " under a DC cap"
                if len(absent) < c["d4-missing"]
                else "none of them under a DC cap"
            )
            + ". This can be a real limit of D4 or a failure of its search; the stored data do not decide."
        )
    td = [v["model_vs_time_domain_sindr_db"] for v in s.get("robustness", {}).values()]
    if td:
        text += (
            " With Gaussian symbols the analytical SINDR of the linear designs agrees with a time-domain simulation "
            f"to within {at_most(max(td))} dB at the {len(td)} operating points of the main case that were examined."
        )
    b1 = s.get("b1")
    if b1:
        text += (
            f" With ideal amplifiers the per-element limit costs at most {at_most(b1['largest_loss_db'])} dB "
            f"against a total power budget in the {b1['cases']} of {b1['stored']} geometries and targets that both "
            "D0 and D1 can serve"
        )
        n = b1["only_per_element_infeasible"]
        text += (
            f"; in {n} further case{'s' if n > 1 else ''} D0 meets the target and D1 has no design, so the loss has "
            "no finite value there."
            if n
            else "."
        )
    out = ["## Variants and checks", "", out + scatter_text(r), "", *alphabet_text(r)]
    return [*out, *emission_text(r), text, ""]


def symbol_check(r: Results) -> detection.SymbolCheck | None:
    """The check with QPSK user symbols, or None if it is not among the results."""
    return detection.SymbolCheck.load(r.root / "alphabet" / "alphabet.json")


def checked_where(check: detection.SymbolCheck) -> str:
    """Targets and cases of the check in words."""
    if set(check.cases) == {MAIN, KU[0]}:
        s, ku = (len(check.targets(c)) for c in (MAIN, KU[0]))
        return f"{s} SINDR targets of the main case in S band and {ku} of the main case in Ku band"
    return join(
        f"{len(check.targets(c))} SINDR target{'s' if len(check.targets(c)) > 1 else ''} of the case {CASE_TEXT[c]}"
        for c in check.cases
    )


def alphabet_change(check: detection.SymbolCheck, pair: str) -> tuple[float, float]:
    """Smallest and largest change of D4 - D3 in illumination from Gaussian symbols to a QPSK pair,
    over the cases, targets and seeds of the check."""
    change = [
        b - a
        for case, target in check.points
        for a, b in zip(
            *(check.illumination_db(case, target, k) for k in (detection.GAUSSIAN, pair)),
            strict=False,
        )
    ]
    return min(change), max(change)


MATCHED = ("gs_matched_db",)  # illumination after pulse shaping, among the values of the check


def _band(case: str) -> str:
    """Short name of a case of the check."""
    return {MAIN: "S band", KU[0]: "Ku band"}.get(case) or CASE_TEXT.get(case, case)


def not_compared(check: detection.SymbolCheck) -> str:
    """The targets of the check without a comparison, in a sentence, or ""."""
    found = {}
    for x in check.data.get("left_out", []):
        found.setdefault(x["case"], []).append(x["target_db"])
    if not found:
        return ""
    names = join(f"{join(f(t) for t in v)} dB ({_band(c)})" for c, v in found.items())
    return f" At {names} there is no comparison, because the stored fronts have no D3 there."


def _alphabet_signs(check: detection.SymbolCheck) -> str:
    """The sign of D4 - D3 with Gaussian symbols and with QPSK and the best variant, in sentences."""
    either = "has either sign, depending on the set of symbols,"
    words = {-1: "is negative for every set of symbols", 1: "is positive for every set of symbols"}

    def sign(case, target, pair):
        v = check.illumination_db(case, target, pair)
        return None if not v else -1 if max(v) < 0.0 else 1 if min(v) > 0.0 else 0

    groups = {}  # (case, sign with Gaussian symbols, sign with QPSK): targets
    for case, target in check.points:
        a, b = (sign(case, target, k) for k in (detection.GAUSSIAN, detection.QPSK_BEST))
        if b is not None:
            groups.setdefault((case, a, b), []).append(target)
    text, same = "", {-1: [], 1: []}
    for (case, a, b), targets in groups.items():
        at = f"{join(f(t) for t in sorted(targets))} dB ({CASE_TEXT[case].replace(' (main case)', ', main case')})"
        if a == b != 0:
            same[a].append((at, len(targets)))
            continue
        text += (
            f" At {at} D4 − D3 {words.get(a, either)} with Gaussian symbols and {words.get(b, either)} with QPSK "
            "and the variant that illuminates most."
        )
    if same[-1]:
        text += (
            f" At {join(x for x, _ in same[-1])} D4 illuminates less than D3 for every set of symbols, with "
            "Gaussian symbols as with QPSK and the variant that illuminates most."
        )
    if same[1]:
        n = sum(k for _, k in same[1])
        text += (
            f" At the {'other ' if text else ''}{n} target{'s' if n > 1 else ''} it illuminates "
            "more for every set, with both."
        )
    return text


def _without_mark(check: detection.SymbolCheck) -> str:
    """Targets at which no variant is without the mark, in a sentence, or ""."""
    none = [
        f"{f(t)} dB ({_band(c)})"
        for c, t in check.points
        if not check.illumination_db(c, t, detection.QPSK_RANKED)
    ]
    return f" At {join(none)} every variant has the mark." if none else ""


def _target_groups(check: detection.SymbolCheck, case: str) -> list[tuple[str, list[float]]]:
    """The targets of a case below and above 0 dB, with the words for the table."""
    parts = [[t for t in check.targets(case) if (t > 0.0) == up] for up in (False, True)]
    return [
        (f"{f(v[0])} to {f(v[-1])} ({len(v)})" if len(v) > 1 else f(v[0]), v) for v in parts if v
    ]


def alphabet_text(r: Results) -> list[str]:
    """How D4 - D3 after pulse shaping moves with the alphabet of the user symbols."""
    text = "All fronts use Gaussian user symbols"
    if evm_rule(r) == waveform.EVM_QPSK:
        text += f", while the error-vector magnitude limit of {100 * waveform.EVM_QPSK:g} % is the value for QPSK"
    check = symbol_check(r)
    if check is None:
        return [text + ". A check with QPSK symbols is not among the results read here.", ""]
    n = len(check.seeds)
    stored, best, ranked = (
        alphabet_change(check, k)
        for k in (detection.QPSK, detection.QPSK_BEST, detection.QPSK_RANKED)
    )
    text += (
        f". A separate check with QPSK symbols covers {checked_where(check)}, with {n} sets of symbols."
        f"{not_compared(check)} D4 was designed again on QPSK symbols, and D3 was driven by QPSK streams, as stored "
        "and in variants adapted to QPSK; "
        "a variant counts if it meets the SINDR target and the error-vector magnitude rule, and the one of these "
        "that illuminates most is not shown to be the best D3 for QPSK. The table gives the range of D4 − D3 "
        "after pulse shaping; the values of each target are in the report of the check. It compares designs made "
        "for the same SINDR target, whereas the fronts are compared at "
        "equal rate and can take a design made for a higher target, so its values are not those of the tables "
        f"above. Relative to Gaussian symbols D4 − D3 changes by {span_signed(stored)} dB with D3 as stored and by "
        f"{span_signed(best)} dB with the variant of D3 that illuminates most"
    )
    if best[0] < 0.0 < best[1]:
        text += ", so the change has no common sign"
    text += "."
    if any(check.unranked(c, detection.QPSK_BEST, MATCHED) for c in check.cases):
        both = any(check.unranked(c, detection.QPSK, MATCHED) for c in check.cases)
        text += (
            f" {'Both ranges include' if both else 'The second range includes'} pairs marked ‡ in the table, for "
            "which the comparison at equal SINDR does not hold; with the best of the variants without that mark the "
            f"change is {span_signed(ranked)} dB." + _without_mark(check)
        )
    if check.later_search():
        case, target = detection.LATER_SEARCH
        text += (
            f" At {f(target)} dB ({_band(case)}) the search for the variants of D3 was extended after a first look "
            "at the result; this favours D3 and changes no other target."
        )
    text += " The value of D4 − D3 is therefore sensitive to the alphabet at these targets."
    text += _alphabet_signs(check)
    text += (
        " Other cases and user layouts, 16QAM symbols, multi-carrier signals, D2c and a D3 designed for QPSK from "
        "the start were not checked, and the fronts "
        "were not computed again. The check is reported in `results/c3/alphabet/ALPHABET.md` in the repository."
    )
    rows = []
    for case in check.cases:
        for name, targets in _target_groups(check, case):
            cells = []
            for k in detection.PAIRS:
                v = [x for g in targets for x in check.illumination_db(case, g, k)]
                off = sum(g in check.unranked(case, k, MATCHED) for g in targets)
                cells.append(
                    f"{span_signed((min(v), max(v)))}{f' ‡ {off}' * bool(off)}" if v else "–"
                )
            rows.append([CASE_TEXT[case], name, *cells])
    header = ["Case", "SINDR targets [dB] (number)", "Gaussian symbols", "QPSK, D3 as stored"]
    return [
        text,
        "",
        table([*header, "QPSK, variant of D3 that illuminates most"], rows),
        "",
        f": D4 − D3 in illumination after pulse shaping [dB] at equal SINDR target, smallest to largest over the "
        f"targets and {n} sets of symbols."
        + (
            f" ‡: at this number of the targets a design measures more than {detection.SINDR_TOL_DB:g} dB from the "
            "target, or misses the target or an emission rule."
            if any("‡" in c for row in rows for c in row)
            else ""
        ),
        "",
    ]


def alphabet_clause(r: Results) -> str:
    """The same for the discussion, in one sentence; empty without the check."""
    if (check := symbol_check(r)) is None:
        return ""
    pairs = detection.QPSK, detection.QPSK_BEST, detection.QPSK_RANKED
    stored, best, ranked = (span_signed(alphabet_change(check, k)) for k in pairs)
    return (
        "The difference also depends on the alphabet of the user symbols: between designs made for the same SINDR "
        f"target (not on the fronts, which were not computed again), at {checked_where(check)} and for "
        f"{len(check.seeds)} sets of symbols, QPSK in place of "
        f"Gaussian symbols changes it by {stored} dB with D3 as stored and by {best} "
        "dB with the variant of D3 that illuminates most among the admissible ones tried"
        + (
            f", or by {ranked} dB if that variant also has to measure within {detection.SINDR_TOL_DB:g} dB of the "
            "target"
            if ranked != best
            else ""
        )
        + " (Section “Variants and checks”). "
    )


def d3_starts_text(chk: dict) -> str:
    """What the common evaluator did with the solved starts of D3, and the targets without a D3."""
    solved, rejected = chk["d3_starts_solved"], chk["d3_starts_rejected"]
    text = (
        f" The solver reports {solved} of the stored starts of D3 as solved, and the common evaluator accepts "
        f"{'all of them' if not rejected else f'{solved - rejected} of them'}; only the starts of the last "
        "calibration trial of each target are stored, so nothing is said about the earlier trials."
    )
    if chk["d3_without_design"]:
        text += (
            f" At {chk['d3_without_design']} of {chk['d3_records']} targets there is no D3 design"
        )
        made = chk["d3_short_as_measured"], chk["d3_none_made"]
        if any(made):
            text += (
                f": at {made[0]} of them designs were made and none measures the target after pulse shaping, at "
                f"{made[1]} none was made at all"
            )
        text += "."
    return text


def sharing_text(s: dict) -> str:
    """Largest gain of time sharing at the stored points, over the fronts long enough to judge."""
    judged = [
        g["gain_db"]
        for e in s.get("time_sharing", {}).values()
        for g in e.values()
        if g is not None and g.get("gain_db") is not None
    ]
    if not judged:
        return ""
    return (
        f" Time sharing between two stored operating points of the same design would gain at most "
        f"{at_most(max(judged))} dB at a stored point. This covers the {len(judged)} fronts of all cases without a DC cap that "
        f"have {rep.MIN_HULL_POINTS} or more points (D2, D3 and D4 at symbol rate, D2c after pulse shaping; both "
        "bands); shorter fronts are not judged."
    )


def d3_block_scatter() -> str:
    """The scatter of a D3 design over blocks of symbols, as the report words it."""
    found = re.search(r"standard deviation (\S+ to \S+ dB) over (\d+) blocks", rep.SEED_SPREAD)
    if not found:
        raise ValueError("c3_report.py no longer gives the scatter of D3 over blocks")
    return f"{found[1]} (standard deviation over {found[2]} blocks)"


def scatter_text(r: Results) -> str:
    """Spread of D4 over seeds and scatter of D3 over blocks, with the small differences they touch."""
    if not all(c in r.gaps and r.front[c]["points"] for c in rep.SEED_CASES):
        return ""
    lo, hi = rep.D4_SEED_SPREAD_DB
    text = (
        " All fronts use one set of random symbols. In separate runs at low targets of the two main cases the "
        f"illumination of D4 after pulse shaping spread over {f(lo)} to {f(hi)} dB for a few sets of symbols, and that of "
        f"one D3 design moved with the reported block by {d3_block_scatter()}. At the compared targets above 0 dB of both cases "
        f"the D4 design that a front takes spread over {values(rep.D4_SEED_SPREAD_HIGHER_DB)} dB (three sets); for the "
        "other cases no such spread is available (Limitations, “Random symbols”)."
    )
    gaps = {c: r.gap(c, "D4 - D3, shaped") for c in LIMITED + KU + SENSITIVITY}
    near = [
        f"{f(g['low'], 2, True)} dB, {CASE_TEXT[c]}"
        for c, g in gaps.items()
        if g and abs(g["low"]) <= hi
    ]
    if near:
        text += (
            " The value of D4 − D3 at the lowest common rate is no larger than the largest spread of D4 found "
            f"at low targets, {f(hi)} dB, in {len(near)} case{'s' if len(near) > 1 else ''} ({'; '.join(near)}); "
            "these runs do not secure its sign there."
        )
    return text


EVM16_GAPS = ("D3 - D2", "D4 - D3", "D4 - D3, shaped")


def plain_names(text: str) -> str:
    """Cases and designs of a report text in the words of the paper."""
    for case, words in CASE_TEXT.items():
        text = text.replace(f"`{case}`", f"“{words}”")
    text = re.sub(r"\bD(\w+)@dc(\d\.\d+)", lambda m: f"D{m[1]} (DC load ≤ {float(m[2]):g})", text)
    text = re.sub(r"(D\w+) - (D\w+)", r"\1 − \2", text)
    return re.sub(r"(?<![\w.])-(?=\d)", "−", text).replace("`", "")


def _evm16_text(r: Results) -> list[str]:
    """The two main cases with the error-vector magnitude limit of 16QAM, from the summary."""
    facts = r.summary.get("evm16qam") or {}
    if not facts:
        return []
    rule = next(iter(facts.values()))["evm_max"]
    wide, tight = (f"{100 * rule[k]:g} %" for k in ("qpsk", "16qam"))
    text = (
        f"The fronts of D2, D3 and D4 in {'the two main cases' if len(facts) == 2 else 'one case'} were computed "
        f"again with an error-vector magnitude limit of {tight}, the value for 16QAM, in place of {wide}. The rates "
        "are computed as before, and no 16QAM signal is simulated: the user symbols are Gaussian in both sets "
        "of runs. D2c was not run with this limit, and no other "
        "case was."
    )
    if all(e["same_but_evm"] for e in facts.values()):
        text += " Nothing but this limit differs between the two sets of runs."
    drops = [
        v["qpsk"] - v["16qam"]
        for e in facts.values()
        for d, v in e["levels"]["shaped"].items()
        if d in ("D2", "D3", "D4")
    ]
    if min(drops) > 0:
        text += (
            f" At the lowest common rate the three fronts lie {_span(drops)} dB lower after pulse shaping, without "
            "a DC cap."
        )
    fewer = [
        f"{design_text(d)}: {v['16qam']['with_design']} in place of {v['qpsk']['with_design']} "
        f"({CASE_TEXT[c]})"
        for c, e in facts.items()
        for d, v in e["targets"].items()
        if v["16qam"]["with_design"] != v["qpsk"]["with_design"]
    ]
    if fewer:
        text += f" The number of targets with a design changes for {'; '.join(fewer)}."
    order = re.sub(
        r" \((?:DEC-\d+|from `alphabet/alphabet\.json`)\)", "", rep._evm16_order_text(facts)
    )
    order = order.replace("named in the next paragraph", "named below")
    note = " ".join(x for x in (order, rep._evm16_search_text(facts)) if x)
    rows = [
        [CASE_TEXT[c], label.replace(" - ", " − ").removesuffix(", shaped")]
        + ["shaped" if label.endswith("shaped") else "symbol rate"]
        + [
            f"{_cell(e['gaps'][label]['qpsk'], k)} / {_cell(e['gaps'][label]['16qam'], k)}"
            for k in ("low", "middle", "high")
        ]
        for c, e in facts.items()
        for label in EVM16_GAPS
        if label in e["gaps"]
    ]
    return [
        "## Sensitivity to the error-vector magnitude limit",
        "",
        text,
        "",
        table(["Case", "Difference", "Level", "low", "middle", "end"], rows),
        "",
        f": Differences in dB at equal minimum rate under the limit of {wide} / {tight}. Each value belongs to the "
        "common range of its pair under its own limit; where the two ranges differ, the middle and the end are at "
        "different rates.",
        "",
        plain_names(note),
        "",
    ]


def others_text(cases) -> str:
    """The cases of ``LIMITED`` besides the main one for which D2c is stored, with their scope."""
    n = len(cases)
    return (
        f"the {f'{n} ' if n > 1 else ''}other S-band case{'s' if n > 1 else ''} with the same leakage-ratio limit "
        "and reference saturation power for which this baseline was computed"
    )


S_USABLE = (-2.787, 1.713)  # targets of about 0.6 and 1.3 bit/s/Hz


def s_gain_text(r: Results) -> str:
    """The S-band gain at the two middle targets of the main case, where rates are usable."""
    known = dc_rows(r, MAIN)
    rows = [e for t in S_USABLE for e in known if abs(e["target"] - t) < 1e-3]
    if len(rows) < len(S_USABLE):
        return ""
    text = (
        f" In the main S-band case the gain over D2 is {join_db(e['gain'] for e in rows)} dB at "
        f"{targets_db(e['target'] for e in rows)}"
    )
    if None not in (over := [e["over"] for e in rows]):
        text += f" (D2 {join_db(over, 1)} dB above target)"
    if all(e["capped"] is not None for e in rows):
        text += f"; {join_db(e['capped'] for e in rows)} dB under the DC cap"
    return text + "."


def abstract(r: Results, lim: dict) -> str:
    """At most 290 words, led by the values at usable rates.

    The Ku-band gain never stands without its DC cost (:func:`ku_gain_text`, :func:`dc_cost_text`).
    No distance to a bound and no cause of the lead of D4 is quoted here: both need reservations
    that the discussion and the conclusion carry.
    """
    d4 = r.need(MAIN, "D4 - D3, shaped")
    ku, gain_s = ku_gain_text(r, brief=True), s_gain_text(r)
    text = (
        "We simulate low-Earth-orbit integrated sensing and communication with saturating, memoryless amplifiers under "
        "emission and error-vector rules, comparing sensing-direction power at equal target "
        "signal-to-interference-noise-and-distortion ratio (SINDR). The simplest baseline (D2), linear precoding with best "
        "back-off, knows the amplifier curve but not where distortion goes."
        + (
            ku + dc_cost_text(r, brief=True) + soft_curves_text(r, brief=True)
            if ku
            else linear_gain_text(r)
        )
        + gain_s
        + (" There," if gain_s else " In the main S-band case")
        + f" constant-envelope transmission gives {more_text(d4['middle'])} than the amplifier-aware design at the middle rate"
    )
    s = dc_signs(r, MAIN)
    if s["capped"]:
        text += f" and {more_text(s['capped']['middle'])} under the DC cap"
        if s["middle"]:
            text += f" (resized amplifiers: {pair_text(s['middle'])} dB)"
    text += "." + behind_text(d4)
    d4c = r.gap(MAIN, "D4 - D2c, shaped")
    if d4c is not None:
        text += f" Clipping and filtering stays within {at_most(within(d4c))} dB of the constant-envelope design here."
    return text


def _finding_text(r: Results, p2: dict, free: list[float]) -> str:
    """On which rule the gain of D3 depends, as far as the stored runs show it."""
    text = (
        f"At the drive cap of {f(p2['drive_db'], 1)} dB a memoryless Rapp amplifier compresses a Gaussian signal by "
        f"{f(p2['compression_db'], 1)} dB and leaves its distortion {f(p2['sdr_db'], 1)} dB below the useful part at the "
        "element output."
    )
    rule = evm_rule(r)
    test = ((r.front[MAIN].get("limits") or {}).get("signals") or {}).get("gaussian") or {}
    if rule is not None and test.get("evm"):
        text += (
            f" The Gaussian test signal at this cap has an error-vector magnitude of {f(100 * test['evm'], 1)} %, against a "
            f"rule of {100 * rule:g} %, so the distortion is close to what the rule allows."
        )
    rows = d3_gains(r, r.points([SWEEP]))
    bound = [e for e in rows if e["binds"]]
    if _gains_with_the_rule(rows):
        text += (
            " The gain of D3 depends on this rule. In the sweep of the leakage limit in the main case it exists only "
            "where the rule binds for D2, which then has to back off; it grows as the leakage limit is loosened while "
            f"the rule stays (up to {at_most(max(e['gain'] for e in bound))} dB at equal target)"
        )
        if off := [e["gain"] for e in rows if e["case"].endswith("@none")]:
            text += (
                f", and it is at most {at_most(max(off))} dB in the runs without either rule"
                if max(off) >= 0.005
                else ", and it is zero to two decimals in the runs without either rule"
            )
        text += "."
    if free:
        text += (
            f" Over whole fronts D3 gains up to {at_most(max(free))} dB in the cases without an emission limit"
            + (
                ", which have no rule on the error-vector magnitude either."
                if rule is not None
                else "."
            )
        )
    unbound = [e for e in d3_gains(r, r.points(LIMITED)) if not e["binds"]]
    top = max(unbound, key=lambda e: e["gain"], default=None)
    if rule is not None and top and top["gain"] >= curves.gate.GATE_DB:
        text += (
            " The rule is not the only source of a gain: at one target near the end of a front "
            f"({CASE_TEXT[top['case']]}, {f(top['target'])} dB) D3 gains {f(top['gain'])} dB where the rule does not bind for D2."
        )
    if ku_medians(r, SOFT[-1]):
        return text + (
            " Phase distortion was studied for D2 and D3 only, on one soft curve (Section “Sensitivity to the amplifier "
            "curve”); an amplifier with memory was not studied and could change the finding."
        )
    return (
        text
        + " An amplifier with memory or phase distortion was not studied and could change the finding."
    )


def ku_summary_text(r: Results) -> str:
    """Gain of D3 in Ku band against the strongest baselines, its DC cost and the softer curves."""
    if gain := ku_gain_text(r):
        return gain + dc_cost_text(r) + equal_load_text(r) + soft_curves_text(r) + s_dc_text(r)
    return ""


EQUAL_POWER_TEXT = (
    "At equal consumed power or equal rate, an advantage of distortion-aware linear precoding is reported by @aghdam2020, "
    "@aghdam2021 and @feys2025 for terrestrial arrays and by @qureshi2026 for a LEO array, while in our Ku-band case "
    "little is left under a DC cap. The settings differ in several respects. Their baselines are zero forcing or a fixed "
    "design for linear amplifiers that is only rescaled, whereas D2 chooses its back-off and margin on measured values. "
    "They measure a rate or the power needed for it, and not the illumination of a sensing direction. They have no rule on "
    "the error-vector magnitude and no drive cap from an emission rule. In @feys2025 the amplifiers are resized for each "
    "precoder, and the phase distortion does not weaken with back-off. In @qureshi2026 the design that ignores the "
    "amplifier draws 8.3 to 52 % more power, and it met all user targets in only 8 to 100 % of the instances, depending on "
    "the load. From Fig. 8 of @aghdam2020 we read a consumed power that is about 0.3 dB lower for two designs scaled to one "
    "rate, and about 0.8 dB lower for a design made for low consumption. We did not reproduce these settings and do not "
    "know which of the differences matters."
)


def discussion(r: Results, lim: dict) -> str:
    p2, m = lim["p2"], MAIN
    cases = r.cases(LIMITED, "D3 - D2")
    lowmid = max(abs(r.need(c, "D3 - D2")[k]) for c in cases for k in ("low", "middle"))
    whole = max(within(r.need(c, "D3 - D2")) for c in cases)
    free = [r.need(c, "D3 - D2")["max"] for c in r.cases(FREE, "D3 - D2")]
    d4c, s = r.gap(m, "D4 - D2c, shaped"), dc_signs(r, m)
    why, d4s = advantage(r), r.need(m, "D4 - D3, shaped")
    power = r.power(m)["shaped"]["ratio_db"]
    if why["follows"]:
        source = (
            "*What a constant envelope buys is permitted output power.* The advantage of D4 at low rates "
            "follows from the ratio of the two permitted output powers and is not a beamforming effect. "
        )
        practical = (
            " The practical question behind Q2 is therefore one of waveform and crest factor (how large an "
            "output power a given signal family may use under the emission requirement) more than one of "
            "precoder design."
        )
    else:
        source = (
            "*Where the difference between D4 and D3 comes from.* After pulse shaping D4 − D3 is "
            f"{f(d4s['low'], 2, True)} dB at the lowest common rate and {f(d4s['middle'], 2, True)} dB in the "
            f"middle; the ratio of the two permitted output powers is {values(power)} dB. {cause_text(why)}. "
        )
        practical = ""
    note = f" {D4_EVM_NOTE}" if evm_rule(r) is not None else ""
    clipping = ""
    if d4c is not None:
        others = [c for c in r.cases(LIMITED, "D4 - D2c, shaped") if c != m]
        clipping = (
            f" A linear precoder with clipping and filtering stays within {at_most(within(d4c))} dB of D4 "
            "over the common range of the main case at a fraction of the cost"
        )
        if others:
            v = max(r.need(c, "D4 - D2c, shaped")["max"] for c in others)
            clipping += (
                f"; in {others_text(others)} it falls behind by up to {at_most(v)} dB at some rate"
            )
        clipping += "."
    earlier = (
        "*Relation to earlier work.* @mollen2016 found the consumed power of constant-envelope and "
        "linear precoding about equal in terrestrial massive MIMO with a much stricter emission limit. "
    )
    if s["capped"] and s["low"] and s["middle"]:
        earlier += (
            f"Our comparison with fixed amplifiers under a DC cap gives {f(s['capped']['low'], 2, True)} and "
            f"{f(s['capped']['middle'], 2, True)} dB for the constant envelope at the lowest and the middle rate; "
            f"for resized amplifiers our two estimates give {pair_text(s['low'])} dB at the lowest and "
            f"{pair_text(s['middle'])} dB at the middle rate. "
        )
    earlier += (
        "We did not reproduce their setting, and neither comparison uses their definition of consumed power, so "
        "this neither confirms nor contradicts their finding."
    )
    return "\n".join(
        [
            "# Discussion",
            "",
            (
                "*The emission limit, not the precoder, is the binding constraint.*"
                if lowmid < 0.1
                else "*What the amplifier model inside the optimisation adds.*"
            )
            + " We expected the amplifier "
            "model inside the optimisation to pay off, as it does in published studies with other "
            "baselines (below). Once the baseline is allowed to choose its back-off and "
            "margin and the drive is capped by the emission rules, the gain is at most "
            f"{at_most(lowmid)} dB at low and middle rates and at most {at_most(whole)} dB at any common rate of the "
            f"{len(cases)} emission-limited cases in S band (Section “Scenario and drive limits”). "
            + largest_text(r, cases, brief=True, sentence=True)
            + "The bound D1g limits what any other optimiser could add at "
            f"these rates{bound_note(r, r.cases(LIMITED, 'D1g - D2'))}. "
            f"{_finding_text(r, p2, free)}" + linear_gain_text(r),
            "",
            *(
                ["*What the gain costs in DC power.*" + cost, ""]
                if (cost := ku_summary_text(r))
                else []
            ),
            source
            + alphabet_clause(r)
            + "A constant envelope is paid for with a non-convex optimisation per block, knowledge of all "
            "symbols of the block, incompatibility with CP-OFDM and a higher DC consumption on the same "
            "hardware." + note + clipping + practical,
            "",
            earlier,
            *(["", EQUAL_POWER_TEXT] if ku_medians(r, "rapp2") else []),
            "",
            "*What would make the question interesting again.* The permitted output powers are measurable "
            "quantities. A single amplifier, a signal generator and a spectrum measurement suffice to "
            "check the ratio for Gaussian, clipped and constant-envelope signals under the emission "
            "rules. For the Rapp amplifier with $s = 2$ a power meter should show "
            f"{values(r.power(m)['shaped']['ratio_db'])} dB between the Gaussian signal and the signal of "
            f"constant envelope at the symbol instants, not the {f(p2['ratio_db'], 2)} dB of the symbol-rate "
            "design values. A waveform-level constant-envelope design and amplifiers with memory are the modelling "
            "steps that could change the conclusions. For sensing, a detection model with a receiver exists apart "
            "from this paper (Section 2.5); its results do not enter the comparison of the "
            "designs, and the illumination does not replace it.",
            "",
        ]
    )


def waveform_pays(r: Results, case: str) -> bool:
    """D4 - D3 after pulse shaping is more than twice the largest distance of D3 from D2."""
    d4 = r.need(case, "D4 - D3, shaped")
    return within(r.need(case, "D3 - D2")) < 0.5 * min(d4["low"], d4["middle"])


def conclusion(r: Results, lim: dict) -> str:
    """Three paragraphs: S band, Ku band in the short form of the abstract, constant envelope and limits."""
    m = MAIN
    g, d32 = r.need(m, "D1g - D2"), r.need(m, "D3 - D2")
    d4 = r.need(m, "D4 - D3, shaped")
    d4c, s, why = r.gap(m, "D4 - D2c, shaped"), dc_signs(r, m), advantage(r)
    limited = [
        c for c in r.cases(LIMITED + KU + SENSITIVITY, "D3 - D2") if r.gap(c, "D4 - D3, shaped")
    ]
    others = [
        name
        for group, name in ((KU, "in Ku band"), (SENSITIVITY, "with another saturation power"))
        if any(c in group for c in limited)
    ]
    scope = (
        "In the one emission-limited case computed"
        if len(limited) == 1
        else f"In all {len(limited)} emission-limited cases computed"
        + (f", those {join(others)} included," if others else "")
    )
    models = (
        "memoryless amplifier models"
        if ku_medians(r, SOFT[-1])
        else "one memoryless amplifier model"
    )
    ku = ku_gain_text(r, brief=True)
    s_band = (
        "For a LEO direct-radiating array with a saturating amplifier per element and "
        f"{rules_text(r)}, a distortion-unaware linear ISAC precoder with well-chosen "
        f"back-off (D2) is within {at_most(within(g))} dB of a certified bound for its signal family at "
        f"all rates that both reach in the main case{bound_note(r, [m])}, and an amplifier-aware precoder (D3) illuminates the "
        f"sensing direction there at most {at_most(d32['max'])} dB more than this distortion-unaware precoder at any rate "
        "they have in common. A better design may extend the rate "
        "range." + (s_dc_text(r) if ku else linear_gain_text(r))
    )
    ku_band = ""
    if ku:
        ku_band = ku + dc_cost_text(r, brief=True) + soft_curves_text(r, brief=True)
        ku_band += (
            " Details: Sections “Second case: Ku band” and “Sensitivity to the amplifier curve”."
        )
    text = (
        f"In the main S-band case constant-envelope transmission illuminates the sensing direction {more_text(d4['middle'])} than the "
        "amplifier-aware precoder at the middle rate after pulse shaping"
        + (
            ", because the emission requirement permits it a larger output power."
            if why["follows"]
            else "; the ratio of the permitted output powers is "
            f"{values(r.power(m)['shaped']['ratio_db'], 1)} dB. {cause_text(why)}."
        )
        + behind_text(d4)
    )
    if s["capped"]:
        text += f" Under the DC cap the constant envelope gives {more_text(s['capped']['middle'])} at the middle rate"
        if s["middle"]:
            text += f"; for resized amplifiers two estimates give {pair_text(s['middle'])} dB"
        text += "."
    if ku and (d4_ku := r.gap(KU[0], "D4 - D3, shaped")):
        text += (
            f" In the main Ku-band case this difference (D4 − D3) is {f(d4_ku['low'], 2, True)} dB at the lowest common rate and "
            f"{f(d4_ku['middle'], 2, True)} dB in the middle, without a DC limit."
        )
    if d4c is not None:
        text += (
            f" In the main S-band case clipping and filtering comes within {at_most(within(d4c))} dB "
            "of the constant envelope over the common rate range"
        )
        others = [c for c in r.cases(LIMITED, "D4 - D2c, shaped") if c != m]
        if others:
            v = r.span(others, "D4 - D2c, shaped", "middle")
            text += (
                f"; in {others_text(others)} the constant envelope is {span_signed(v)} dB relative "
                "to it at the middle rate"
            )
        text += "."
    if _opposite(s):
        text += (
            " At equal DC power the sign at low and middle rates depends on whether the amplifiers are "
            "fixed or resized; at high rates it is open."
        )
    text += (
        (
            f" {scope} D4 gains more than twice as much over D3 after pulse shaping, at the lowest and at the middle "
            "rate, as D3 gains over D2 at any common rate. Under an emission-limited drive and with given amplifiers, "
            "effort is better spent on the waveform and the amplifier operating point than on amplifier-aware "
            "precoder optimisation."
            if all(waveform_pays(r, c) for c in limited)
            else ""
        )
        + f" The study is numerical, uses {models} and an illumination metric, and has not been checked "
        "against hardware."
    )
    paragraphs = [p.strip() for p in (s_band, ku_band, text) if p]
    return "\n".join(["# Conclusion", "", "\n\n".join(paragraphs), ""])


FRONT = """---
title: "Payload-aware ISAC transmit design for LEO satellites: what a saturating amplifier per element and an emission limit leave to the precoder"
author: "Draft for internal review; authors to be added"
lang: en-GB
---

::: {.notice}
**Status of this draft.** Text, code and experiments have not yet been checked by the candidate and the
supervisor. Statements about the literature rest on a preliminary search and on works read partly or at
abstract level; no claim of novelty is made. The results
quoted in the abstract and in the Results, Discussion and Conclusion sections are inserted by
`scripts/c3_paper.py` from the result files of the repository, and the drive limits in the model section are
computed by the same script. The parameters of the scenario (array size, orbit, carrier, bandwidth) and the
other numbers in those sections are typed by hand.OLDER
:::

**Abstract.** ABSTRACT

"""


def older_text(r: Results, lim: dict) -> str:
    """Notice for results computed without parts of the model the sections describe."""
    lacking = missing_in_results(r, lim)
    if not lacking:
        return ""
    return (
        "\n\n**The stored results do not follow the whole model described here.** The main case was computed "
        + "; ".join(lacking)
        + ". The rules that the results were computed with are listed at the start of the Results section."
    )


def paper_parts(r: Results) -> list[str]:
    lim = drive_limit_values(r)
    numbers = model_numbers(lim, r)
    if older := older_text(r, lim):
        print(f"warning: {older.replace('*', '').strip()}", file=sys.stderr)
    return [
        FRONT.replace("ABSTRACT", abstract(r, lim)).replace("OLDER", older),
        section_file("sections_intro.md"),
        section_file("sections_model.md", numbers),
        section_file("sections_designs.md", numbers),
        results_section(r, lim),
        discussion(r, lim),
        section_file("sections_limits.md", numbers),
        section_file("sections_related.md"),
        conclusion(r, lim),
        "# References {-}\n",
    ]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", type=Path, default=ROOT / "results" / "c3")
    ap.add_argument("--out", type=Path, default=HERE / "paper.md")
    args = ap.parse_args(argv)
    try:
        parts = paper_parts(Results(args.results))
    except MissingResult as e:
        print(f"c3_paper: {e}", file=sys.stderr)
        return 1
    args.out.write_text("\n\n".join(p.strip() for p in parts) + "\n")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
