"""Tables and figures of candidate C3 from the files written by scripts/c3_experiments.py.

    uv run python scripts/c3_report.py [--data results/c3/data] [--out results/c3]

Writes results/c3/RESULTS.md, results/c3/summary.json (the numbers quoted in the paper and the
notes) and results/c3/fig_*.png. Only files that exist are reported, so the report can be
produced from a partial run; missing parts are listed at the top. Every statement that depends on
the numbers is computed from them.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import patheffects  # noqa: E402

from satisac import pa, scenarios, study, waveform  # noqa: E402
from satisac.post import emission  # noqa: E402
from satisac.post.fronts import sources as front_sources  # noqa: E402

# Fixed assignment of colours and markers to designs (never by rank). D0 is a reference line.
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
STYLE = {
    "D0": {"color": MUTED, "marker": None, "ls": "--", "label": "D0 total power, ideal"},
    "D1": {"color": "#257de0", "marker": None, "ls": "--", "label": "D1 bound, saturation power"},
    "D1c": {
        "color": "#257de0",
        "marker": "o",
        "ls": "-",
        "label": "D1c bound, largest permitted power",
    },
    "D1g": {"color": "#257de0", "marker": None, "ls": ":", "label": "D1g bound for D2 and D3"},
    "D2": {"color": "#f47230", "marker": "s", "ls": "-", "label": "D2 unaware, best back-off"},
    "D2c": {"color": "#8e63ce", "marker": "v", "ls": "-", "label": "D2c linear, clip and filter"},
    "D3": {"color": "#00b894", "marker": "^", "ls": "-", "label": "D3 amplifier-aware"},
    "D4": {"color": "#f2a600", "marker": "D", "ls": "-", "label": "D4 constant envelope"},
}
ORDINAL = ["#84b9f3", "#257de0", "#0e3d7e"]  # one hue, light to dark, for ordered parameters
plt.rcParams.update(
    {
        "font.size": 9,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "axes.titlesize": 9.5,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
        "legend.frameon": False,
        "lines.linewidth": 2.0,
        "lines.markersize": 5.5,
        "figure.dpi": 150,
        "savefig.bbox": "tight",
    }
)


def _db(x):
    return 10.0 * np.log10(x)


def _load(path: Path):
    """Content of a result file without its cache key; None if the file does not exist."""
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    data.pop("cache_key", None)
    return data


SINDR_SLACK = 2e-3  # relative shortfall of a SINDR that still counts as meeting its target
SLACK_DB = -10.0 * float(np.log10(1.0 - SINDR_SLACK))
CERT_FLOOR_DB = -1e-4  # a dual bound further below its primal value than this is an error
SAME_RATE = 5e-3  # bit/s/Hz; stored rates closer than this belong to the same target
MIN_HULL_POINTS = 6  # fronts with fewer points say nothing about concavity between them
# outer values of the D2c grids of files that do not carry the field "at_edge"
OLD_MARGIN_EDGE_DB, OLD_CLIP_EDGE_DB = 3.0, -6.0
# the smallest margins searched are 0 dB (0.5 dB with --quick), the largest 2 dB or more
LOW_MARGIN_EDGE_DB = 1.0

BOUNDS = ("D0", "D1", "D1c", "D1g")
BOUND_OF = {"D2": "D1g", "D3": "D1g", "D4": "D1c", "D2c": "D1"}
# every bound that holds for a design, the tightest one first
ALL_BOUNDS_OF = {
    "D2": ("D1g", "D1c", "D1", "D0"),
    "D3": ("D1g", "D1c", "D1", "D0"),
    "D4": ("D1c", "D1", "D0"),
    "D2c": ("D1", "D0"),
}
NOT_FOUND = "n.f."
# table cell of a target at which only the error-vector magnitude rule stops a design
NOT_ALLOWED = "EVM"
EVM_REASON = "error-vector magnitude rule"  # stored reason of such a record
# the same for a target that no design found measures once its signal is pulse shaped
NOT_REACHED = "SINDR"
SINDR_REASON = "SINDR target after pulse shaping"
CALIBRATED = ("D2", "D3", "D4")  # designs whose records can carry a calibration measurement
BUDGET_TEXT = "no admissible design was found within the budget"  # says an infeasible record
# The mean drive of D2c runs from -12 dB to the overdrive cap of 10 dB on the largest element. A point
# at an end of that range is at the cap if its drive lies above this value.
UPPER_DRIVE_DB = 0.0
# largest excess of the reported block over the rule seen at designs that meet it on a long block
SHORT_BLOCK_EXCESS = 0.06  # relative, 2048 symbols
# allowed for the scatter of an error-vector magnitude that is known from the reported block only (no
# calibration measurement), in dB of error power (20 log10 of the ratio)
EVM_TOL_DB = 0.3
D4_EVM_NOTE = (
    "The error-vector magnitude of D4 also counts interference between the users, because D4 has no "
    "streams to fit; that of D2, D3 and D2c does not."
)


# groups in which cases are counted together; cases of different groups are never pooled
LIMITED, FREE, KU, SENSITIVITY = (
    "emission limit",  # S band at the leakage limit of its band
    "no emission limit",
    "Ku band",
    "reference back-off",  # main case with another saturation power; one group per back-off
)


def _payload(spec: dict) -> scenarios.Payload:
    return scenarios.REFERENCE[spec.get("key", "s8_nadir")][0]


def _is_ku(spec: dict) -> bool:
    return _payload(spec).carrier_hz >= 10.0e9


def _aclr(spec: dict) -> float | None:
    """Leakage-ratio limit of a case (dB): its own, else that of its band; None without a limit."""
    if "aclr" in spec:
        return spec["aclr"]
    return scenarios.emission_limit(spec.get("key", "s8_nadir")).aclr_min_db


def case_group(spec: dict) -> str:
    """The group a case is counted in: same band, same leakage limit, same reference back-off."""
    aclr, ku = _aclr(spec), _is_ku(spec)
    if aclr is None:
        return f"{KU}, {FREE}" if ku else FREE
    if aclr != _aclr({"key": spec.get("key", "s8_nadir")}):
        return f"{KU if ku else 'S band'}, {aclr:g} dB"
    if ku:
        return KU
    obo = spec.get("obo")
    return LIMITED if obo is None else f"{SENSITIVITY} {obo:g} dB"


def _cases_of(fronts: dict, *groups) -> dict:
    """The cases of the named groups; ``SENSITIVITY`` stands for all its reference back-offs."""

    def member(group):
        return group in groups or (SENSITIVITY in groups and group.startswith(SENSITIVITY))

    return {n: fr for n, fr in fronts.items() if member(case_group(fr["spec"]))}


def _evm_rule(limits: dict | None) -> float | None:
    """Largest error-vector magnitude (ratio) that stored drive limits carry as a rule, or None."""
    return ((limits or {}).get("emission") or {}).get("evm_max")


def evm_excess_db(evm: float | None, rule: float | None) -> float | None:
    """How far an error-vector magnitude lies above the rule, in dB of error power, or None."""
    if rule is None or evm is None:
        return None
    return float(20.0 * np.log10(max(evm, 1e-300) / rule))


def judged(rec: dict) -> dict:
    """The pulse-shaped values a feasible record is held to its target and to the rule by.

    ``sindr_db`` and ``evm`` (ratio, None if not stored) are those of the calibration measurement
    if the record has one: for D2 and D3 a long block of its own, for D4 the blocks of the design.
    Otherwise (D2c, and files made before the calibration) they are those of the reported block.
    ``sindr_calibrated`` and ``evm_calibrated`` tell which.
    """
    sh = rec["shaped"]
    sindr = (rec.get("calibration") or {}).get("sindr_measured_db")
    evm = (rec.get("evm") or {}).get("calibration_measured")
    return {
        "sindr_db": sh["min_sindr_db"] if sindr is None else sindr,
        "evm": sh.get("evm_max") if evm is None else evm,
        "sindr_calibrated": sindr is not None,
        "evm_calibrated": evm is not None,
    }


def _short_of_target(rec: dict, gamma_db: float) -> bool:
    return judged(rec)["sindr_db"] < gamma_db - SLACK_DB - 1e-9


def _above_rule(rec: dict, limits: dict | None) -> bool:
    """Whether a record misses the error-vector magnitude rule; the scatter of the reported block
    is allowed for (``EVM_TOL_DB``) only where there is no calibration measurement."""
    seen = judged(rec)
    over = evm_excess_db(seen["evm"], _evm_rule(limits))
    # "not <=": a value that is not a number does not meet the rule
    return over is not None and not over <= _evm_tolerance(seen)


def _evm_tolerance(seen: dict) -> float:
    return 0.0 if seen["evm_calibrated"] else EVM_TOL_DB


def _stopped_by_evm(rec: dict | None) -> bool:
    """Whether a design has no point because of the error-vector magnitude rule."""
    return bool(rec) and not rec.get("feasible") and rec.get("reason") == EVM_REASON


def _target_not_reached(rec: dict | None) -> bool:
    """Whether no design was found that measures the SINDR target after pulse shaping."""
    return bool(rec) and not rec.get("feasible") and rec.get("reason") == SINDR_REASON


def _evm_binds(rec: dict | None) -> bool:
    """Whether the error-vector magnitude rule shaped this record or left it without a design."""
    return _stopped_by_evm(rec) or bool(((rec or {}).get("evm") or {}).get("binding"))


def marked_hollow(rec: dict, gamma_db: float, aclr: float | None, limits: dict | None) -> bool:
    """Whether a pulse-shaped point misses its SINDR target or reads short of an emission rule of its
    case, or a rule was not measured (:func:`judged`). The figures draw such a point hollow."""
    return _short_of_target(rec, gamma_db) or not emission_reading(rec, aclr, limits)["met"]


# --------------------------------------------------------------------------- emission readings


def _emission_limit(shaped: dict, aclr: float | None, limits: dict | None):
    """The rules a record is judged by (an EmissionLimit), or None without any.

    ``aclr`` is the leakage-ratio limit of the case, ``limits`` the stored drive limits. The mask is
    a rule where they say so; files that do not say it carry a mask margin only where it was one.
    """
    stored = (limits or {}).get("emission") or {}
    mask = waveform.MASK_DELTA_LEO_DB if "mask_margin_db" in shaped else None
    return waveform.as_limit(
        waveform.EmissionLimit(
            aclr,
            stored.get("mask_delta_db", mask),
            stored.get("evm_max"),
            stored.get("occupancy", 1.0),
            stored.get("resolution", 0.02),
        )
    )


def emission_reading(rec: dict, aclr: float | None, limits: dict | None) -> dict:
    """Which emission rules a feasible record meets (:func:`satisac.post.emission.read`)."""
    seen, rules = judged(rec), _emission_limit(rec["shaped"], aclr, limits)
    return emission.read(rec["shaped"], rules, seen["evm"], _evm_tolerance(seen))


def _test_signal(design: str, shaped: dict, spec: dict, limits: dict | None):
    """The test signal of a design at the drive cap of its case, or None without a rule."""
    rules, kind = _emission_limit(shaped, _aclr(spec), limits), emission.family(design)
    if rules is None:
        return None
    amp = pa.SoftLimiter() if spec.get("amp") == "soft" else pa.Rapp(spec.get("p", 2.0))
    drive = (((limits or {}).get("signals") or {}).get(kind) or {}).get("drive_db")
    return emission.Signal(amp, rules, kind, drive)


def emission_judgement(design: str, rec: dict, spec: dict, limits: dict | None) -> dict:
    """The judgement of :func:`satisac.post.emission.judge` on a feasible stored record."""
    seen, signal = judged(rec), _test_signal(design, rec["shaped"], spec, limits)
    return emission.judge(rec["shaped"], signal, seen["evm"], _evm_tolerance(seen))


def _block_size(design: str, rec: dict, front: dict) -> tuple | None:
    """Elements, blocks and symbols per block of the reported record; None if not stored."""
    n = (front.get("meta") or {}).get("n") or _payload(front["spec"]).array.n
    if design == "D4" and rec.get("blocks") and rec.get("n_symbols"):
        return int(n), int(rec["blocks"]), int(rec["n_symbols"])
    symbols = (rec["shaped"].get("sensing") or {}).get("n_symbols") or rec.get("n_symbols")
    if symbols is None and design in ("D2", "D3"):
        symbols = (front.get("run") or {}).get("linear_shaped_symbols")
    return None if symbols is None else (int(n), 1, int(symbols))


def emission_readings(front: dict) -> dict | None:
    """How the stored designs of a front without a DC cap read against the emission rules.

    None without a rule on the leakage ratio or the mask. ``points``: pulse-shaped designs;
    ``short``: those that read short of the leakage ratio or the mask; ``largest_shortfall_db``
    (with ``largest_shortfall_at``: design, rule, target) and ``largest_cost_db`` over them, the
    latter the output power that removing a shortfall would cost (None: more than the estimate
    covers; the two maxima can belong to different points); ``not_measured``; ``evm_above``: above
    the error-vector magnitude rule; ``not_ranked``: left out of the ranking for any of these. The
    same per design under ``designs``, with the ``block`` of the record (elements, blocks, symbols
    per block), its ``test_signal`` and ``band``: lowest, median and highest margin (dB) of that
    signal at the cap in such blocks, for each of the two rules (None if the size is not stored).
    """

    def empty():
        return {
            "points": 0,
            "short": 0,
            "largest_shortfall_db": 0.0,
            "largest_shortfall_at": None,
        } | {
            "largest_cost_db": 0.0,
            "not_measured": 0,
            "evm_above": 0,
            "not_ranked": 0,
        }

    total, designs = empty(), {}
    for p in front["points"]:
        limits = p.get("limits") or front.get("limits")
        for design in ("D2", "D3", "D2c", "D4"):
            shaped = _shaped_of(p["designs"], design)
            if shaped is None:
                continue
            rec = p["designs"][design]
            signal = _test_signal(design, shaped, front["spec"], limits)
            if signal is None or study.drive_rules(signal.rules) is None:
                continue
            seen = emission_judgement(design, rec, front["spec"], limits)
            if design not in designs:
                size = _block_size(design, rec, front)
                designs[design] = empty() | {
                    "test_signal": signal.kind,
                    "block": size and list(size),
                    "band": size and emission.band(signal, size),
                }
            for e in (total, designs[design]):
                e["points"] += 1
                e["short"] += bool(seen["short"])
                e["not_measured"] += bool(seen["not_measured"])
                e["evm_above"] += seen["evm_above"]
                e["not_ranked"] += not seen["ranked"]
                for rule, short in seen["short"].items():
                    if short > e["largest_shortfall_db"]:
                        e["largest_shortfall_db"] = short
                        e["largest_shortfall_at"] = [design, rule, p["gamma_db"]]
                e["largest_cost_db"] = max(e["largest_cost_db"], seen["cost_db"])
    if not designs:
        return None
    for e in (total, *designs.values()):
        if not np.isfinite(e["largest_cost_db"]):
            e["largest_cost_db"] = None
    return total | {"tie_db": emission.TIE_DB, "designs": designs}


RULE_TEXT = emission.SPECTRAL | {"evm": "error-vector magnitude"}
SIGNAL_TEXT = {"ce": "constant envelope", "gaussian": "Gaussian"}


# Why readings of D3 and D4 fall to one side. The numbers are those of separate runs (DEC-45) and not
# of the stored data; each paragraph is written only next to the case it speaks about.
ONE_SIDED = (
    "**The band of the test signal describes neither D3 nor D4** (for D2 and D2c this was not checked). In "
    "the test signal every element carries symbols of its own. The elements of a D3 or D4 design carry "
    "related signals, so the sum over their spectra averages less than the band assumes. All targets of a case are read on the same draw of symbols, so the readings of a "
    "design along a front are close to one observation and not independent ones. This is why the readings "
    "of D4 in both bands, and of D3 in the S band, often fall to the same side of a rule along a front. A shortfall in the "
    "table is that of the stored draw and not the largest one possible."
)
ONE_SIDED_KU = (
    "Separate runs for D4 in the main Ku-band case: the mask margin is the smallest of 200 window margins "
    "and therefore reads low; ordinary constant-envelope blocks of the reported size at the drive cap read "
    "-0.06 dB on average and short of the mask in about three of four draws. In the D4 blocks one window "
    "scatters by 0.46 to 0.70 dB instead of 0.12 dB. Both Ku-band cases use the same symbols. Over twelve "
    "symbol draws at one target (5.94 dB) the design does not lie above the expected spectrum of the test "
    "signal (mean -0.04 dB, 95 % interval -0.22 to +0.16 dB). Single blocks of 11 other draws at this "
    "target read from -2.00 to +0.12 dB against the mask (10 short, median -0.50 dB), at a cost of up to "
    "0.28 dB of output power."
)
ONE_SIDED_S = (
    "Separate runs for D3 in the main S-band case: one design (target -5.79 dB), read on 60 other draws "
    "of symbols, has a mean margin to the leakage ratio of +0.007 dB and is short of it in 52 % of them. "
    "For D4 in the S band no such mean over draws is available."
)


def write_emission_readings(readings: dict, md: list) -> None:
    """Text and table of :func:`emission_readings` for the cases of ``readings``."""
    if not readings:
        return

    def cost(e):
        return emission.cost_text(e["largest_cost_db"])

    md.append(
        "**Readings against the leakage ratio and the emission mask.** The drive caps make long test "
        "signals meet both rules; the stored designs are read on their reported block, which is short. A "
        "reading at or above the rule is met, without a tolerance. For one short of a rule the table gives "
        "the shortfall and the output power that removing it would cost: the drive of the test signal of the "
        "design (constant envelope for D4, Gaussian for the others) is lowered from its cap until it has "
        "gained the shortfall, and the cost is the fall of its output power. A design whose cost is below "
        f"{emission.TIE_DB:g} dB, the smallest difference by which two designs are told apart, stays in the "
        "ranking of the detection report; one that costs more, is above the error-vector magnitude rule or "
        "lacks a measured value is not ranked. The last two columns give the lowest, the median and the "
        f"highest margin of the test signal at its cap over {len(emission.BAND_SEEDS)} seeds, in blocks of the "
        "size of the stored record (elements × blocks × symbols).\n"
    )
    notes = []
    if any(d in r["designs"] for r in readings.values() for d in ("D3", "D4")):
        notes.append(ONE_SIDED)
    if "D4" in readings.get("k8_vsat_p2_k4", {}).get("designs", {}):
        notes.append(ONE_SIDED_KU)
    if "D3" in readings.get("s8_nadir_p2_k4", {}).get("designs", {}):
        notes.append(ONE_SIDED_S)
    md += [text + "\n" for text in notes]
    rows = []
    for case, r in readings.items():
        for design, e in r["designs"].items():
            at = e["largest_shortfall_at"]
            where = "–" if at is None else f"{emission.SPECTRAL[at[1]]}, target {at[2]:.2f} dB"
            band = e["band"] or {}
            size = "not stored" if e["block"] is None else " × ".join(map(str, e["block"]))
            rows.append(
                [case, design, e["points"], e["short"]]
                + ["–" if at is None else _f(e["largest_shortfall_db"]), where]
                + ["–" if at is None else cost(e), e["not_measured"], e["not_ranked"]]
                + [f"{SIGNAL_TEXT[e['test_signal']]}, {size}"]
                + [" / ".join(map(_f, band[k])) if k in band else "–" for k in emission.SPECTRAL]
            )
    head = ["case", "design", "points", "short of a rule", "largest shortfall [dB]", "where"]
    head += ["largest cost of removing it", "not measured", "not ranked", "test signal and block"]
    head += ["leakage margin of the test signal [dB]", "mask margin of the test signal [dB]"]
    md.append(_table(head, rows))
    md.append("")
    lines = []
    for case, r in readings.items():
        text = f"- `{case}`: {r['short']} of {r['points']} stored designs read short of a rule"
        if r["short"]:
            design, rule, target = r["largest_shortfall_at"]
            text += (
                f", by up to {_f(r['largest_shortfall_db'])} dB ({design}, {emission.SPECTRAL[rule]}, target "
                f"{target:.2f} dB); largest cost of removing a shortfall: {cost(r)}"
            )
        lines.append(text + ".")
    md.append("\n".join(lines) + "\n")


def _names_text(names) -> str:
    """Names as a list in words."""
    names = list(names)
    return ", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + "".join(names[-1:])


def rules_text(emission: dict | None, skip=()) -> str:
    """The rules of a stored emission limit in words, without those named in ``skip``."""
    e = emission or {}
    parts = [
        ("aclr", "aclr_min_db", lambda v: f"the leakage ratio (at least {v:g} dB)"),
        ("mask", "mask_delta_db", lambda v: "the emission mask"),
        ("evm", "evm_max", lambda v: f"the error-vector magnitude (at most {100 * v:g} %)"),
    ]
    text = [say(e[key]) for name, key, say in parts if name not in skip and e.get(key) is not None]
    return _names_text(text)


def _bound_gain(rec: dict) -> float:
    """Illumination of a record; for a bound the larger of the primal and the dual value.

    The primal value of a convex problem is at most its optimum, so only the dual value (or
    anything above it) is an upper bound for other designs.
    """
    return max(rec["gs"], rec.get("gs_dual_bound", rec["gs"]))


READ_FROM_ABOVE = (
    "D2",
    "D2c",
    "D3",
    "D4",
)  # designs whose fronts take the best design at or above a target
# A family whose fronts also take the designs of another one: the signal of D2c without clipping
# is a design of the kind of D2, so every D2 design is a member of the family of D2c.
MEMBER = {"D2c": "D2"}


def _measured_gain(rec: dict) -> float | None:
    sh = rec.get("shaped")
    return sh["gs_matched"] if sh and sh.get("gs_matched", 0) > 0 else None


def _candidates(front: dict, name: str) -> tuple[list[tuple], bool]:
    """Feasible records of a design in a front and whether they are judged as measured.

    Each: (target, record, value compared, admissible). With a pulse-shaped evaluation on every
    feasible record the value is the in-band illumination measured after pulse shaping, and a
    design is admissible if it reaches its own SINDR target and keeps the rule on the
    error-vector magnitude, both as measured. Without one the value is the symbol-rate
    illumination and every feasible design with such a value counts.
    """
    rows = [(p, p["designs"].get(name)) for p in front["points"]]
    rows = [(p, r) for p, r in rows if r and r.get("feasible")]
    measured = [_measured_gain(r) for _, r in rows]
    if rows and all(v is not None for v in measured):
        ok = [
            not _short_of_target(r, p["gamma_db"])
            and not _above_rule(r, p.get("limits") or front.get("limits"))
            for p, r in rows
        ]
        return [
            (p["gamma_db"], r, v, a) for (p, r), v, a in zip(rows, measured, ok, strict=True)
        ], True
    values = [r.get("gs", 0.0) for _, r in rows]
    ok = [v > 0 and not r.get("waveform_only") for v, (_, r) in zip(values, rows, strict=True)]
    return [(p["gamma_db"], r, v, a) for (p, r), v, a in zip(rows, values, ok, strict=True)], False


def front_origin(front: dict, name: str) -> dict:
    """What the front of a design takes at each target of its own feasible records.

    ``{target: (design the record belongs to, target it was made for, record, admissible)}``.

    For D2, D2c, D3 and D4, with or without a DC cap, the front takes at each target the
    admissible design that illuminates most among those stored for this target and for all higher
    ones (:func:`satisac.post.fronts.sources`): a design made for a higher target gives the users
    more than asked, and where the rule on the error-vector magnitude binds it can radiate more.
    The illumination compared is the measured one after pulse shaping where every feasible record
    of the design has it, the symbol-rate one otherwise. A design is admissible by what its search
    enforces as measured: it reaches its own SINDR target and keeps the rule on the error-vector
    magnitude. The leakage ratio and the mask read on the one reported block are not asked here:
    all designs of a family in a case stand under the same drive caps and the readings are judged
    where they are reported (:func:`emission_readings`). Without a pulse-shaped evaluation there
    is nothing measured and every feasible design counts. A design that is not admissible is never
    taken by another target; at its own target it stays, with the marks of its miss, unless an
    admissible design from above illuminates more.

    The family of D2c also holds the designs of D2 (``MEMBER``): its signal without clipping is a
    design of that kind, but its search reaches it only on a grid of margins that ends before the
    margin D2 uses at low targets. At each target the front of D2c therefore also takes the
    admissible D2 design, of the same DC cap and made for this target or a higher one, if that
    illuminates more than what the front has so far. Such a design must meet on its reported block
    what the search of D2c enforces there, the leakage ratio and the mask, as well.

    For the other designs, and at targets without a feasible design of their own, nothing is
    taken: every target maps to its own record.
    """
    own, measured = _candidates(front, name)
    out = {t: (name, t, r, ok) for t, r, _, ok in own}
    base, _, cap = name.partition("@")
    if base not in READ_FROM_ABOVE or not own:
        return out
    targets, values, admissible = ([c[k] for c in own] for k in (0, 2, 3))
    taken = front_sources(targets, values, admissible)
    out = {
        t: (name, targets[j], own[j][1], admissible[j]) for t, j in zip(targets, taken, strict=True)
    }
    member = MEMBER.get(base)
    if member is None or not measured:
        return out
    member += "@" + cap if cap else ""
    others, others_measured = _candidates(front, member)
    if not others_measured:
        return out
    aclr = _aclr(front["spec"])
    limits = {p["gamma_db"]: p.get("limits") or front.get("limits") for p in front["points"]}
    others = [c for c in others if c[3] and emission_reading(c[1], aclr, limits[c[0]])["met"]]
    for t, j in zip(targets, taken, strict=True):
        above = [c for c in others if c[0] >= t]
        best = max(above, key=lambda c: c[2], default=None)
        if best is not None and best[2] > values[j]:
            out[t] = (member, best[0], best[1], True)
    return out


def front_reading(front: dict, name: str) -> dict:
    """What the front of a design takes at each target: {target: (target it was made for, record)}
    (:func:`front_origin`, which also names the design the record belongs to)."""
    return {t: (at, rec) for t, (_, at, rec, _) in front_origin(front, name).items()}


def taken_from_above(front: dict, name: str) -> list[dict]:
    """Targets at which the front of a design takes another record than the one made for the target.

    Each: ``target_db``, ``taken_design`` and ``made_for_db`` (the design the record taken belongs
    to and the target it was made for), and the illumination (dB) of the design made for the
    target itself and of the one taken, measured after pulse shaping (``measured``) or at symbol
    rate.
    """
    out = []
    origin = front_origin(front, name)
    for p in front["points"]:
        own = p["designs"].get(name)
        design, at, rec, _ = origin.get(p["gamma_db"], (name, p["gamma_db"], own, True))
        if rec is own:
            continue
        measured = _measured_gain(own) is not None and _measured_gain(rec) is not None
        gain = _measured_gain if measured else (lambda r: r["gs"])
        out.append(
            {
                "target_db": p["gamma_db"],
                "made_for_db": at,
                "taken_design": design,
                "own_db": float(_db(gain(own))),
                "taken_db": float(_db(gain(rec))),
                "measured": measured,
            }
        )
    return out


def _series(
    front: dict, name: str, shaped: bool = False, per_dc: bool = False, extend: bool = True
):
    """(min rate, sensing gain in dB, target, record) of the feasible points of one design.

    With ``shaped`` the rate and the in-band illumination of the pulse-shaped evaluation are
    used (the point then sits where the shaped signal really operates, not at its target);
    the bounds keep their symbol-rate values, which bound the shaped metrics as well. With
    ``per_dc`` the illumination is divided by the DC load (illumination per unit DC power).

    For D2, D2c, D3 and D4 the illumination and the record are those of the design the front
    takes at the target (:func:`front_origin`), which can be one made for a higher target. The
    point sits at the rate of the design made for the target itself, or at that of the design
    taken if that is lower, so that the design drawn reaches the rate it is drawn at.

    A design serves every rate below its own. With ``extend`` the front of these designs
    therefore starts at the rate asked for at the lowest target of the case: a first point is
    added there, with target None, if the stored points start later. It carries the design that
    the reading puts first among the admissible ones on the front (the largest illumination
    measured after pulse shaping, or at symbol rate without a measurement). Without an admissible
    design nothing is added.
    """
    pts, order = [], []
    base = name.split("@")[0]
    origin = front_origin(front, name)
    for p in front["points"]:
        own = p["designs"].get(name)
        if not (own and own.get("feasible")):
            continue
        _, _, r, ok = origin[p["gamma_db"]]
        if shaped and base not in BOUNDS:
            sh, mine = r.get("shaped"), own.get("shaped")
            if not mine or mine["gs_matched"] <= 0:
                continue
            if not sh or sh["gs_matched"] <= 0:
                sh, r, ok = mine, own, False
            y = _db(sh["gs_matched"]) - (_db(sh["dc_load"]) if per_dc else 0.0)
            pts.append((min(mine["min_rate"], sh["min_rate"]), y, p["gamma_db"], r))
        elif own.get("gs", 0) > 0 and not own.get("waveform_only"):
            if r.get("gs", 0) <= 0 or r.get("waveform_only"):
                r, ok = own, False
            y = _db(_bound_gain(r)) - (_db(r["dc_load"]) if per_dc else 0.0)
            pts.append((min(own["min_rate"], r["min_rate"]), y, p["gamma_db"], r))
        else:
            continue
        measured = _measured_gain(r)
        order.append((ok, measured if measured is not None else r.get("gs", 0.0)))
    if extend and base in READ_FROM_ABOVE and pts:
        low = min(p["gamma_db"] for p in front["points"])
        start = float(np.log2(1.0 + 10.0 ** (low / 10.0)))
        serving = [(v, q) for (ok, v), q in zip(order, pts, strict=True) if ok]
        if serving and start < min(q[0] for q in pts) - SAME_RATE:
            _, first = max(serving, key=lambda e: e[0])
            pts.append((start, first[1], None, first[3]))
    pts.sort(key=lambda t: t[0])
    return pts


def _common_range(pa_, pb):
    """Rates (lowest, highest) at which two fronts are compared, or None.

    The lower end is the larger of the two first rates. The upper end is the last stored point of
    the longer front that does not lie beyond the last point of the shorter one; the smaller of the
    two rates at the highest target both fronts have a point for counts as such a point too, and
    the larger of these rates is taken. It
    is not simply the smaller of the two last rates: the longer front would then be read on
    the chord from its last common point to the next one, which lies below a front that bends
    down, and the difference would be wrong by that sag.
    """
    if len(pa_) < 2 or len(pb) < 2:
        return None
    lo, last = max(pa_[0][0], pb[0][0]), min(pa_[-1][0], pb[-1][0])
    longer = pa_ if pa_[-1][0] > pb[-1][0] else pb
    ends = [p[0] for p in longer if p[0] <= last]
    ra, rb = ({p[2]: p[0] for p in q if p[2] is not None} for q in (pa_, pb))
    both = set(ra) & set(rb)
    if both:
        ends.append(min(ra[max(both)], rb[max(both)]))
    hi = max(ends, default=lo)
    return (lo, hi) if hi > lo else None


def _summary_of(rates, diff) -> dict:
    """Low, middle, high, largest and smallest value of a difference sampled at ``rates``.

    Values that do not exist (NaN) are None; ``to_rate`` is the end of the compared range and
    ``reached_rate`` the last rate with a value.
    """
    ok = np.isfinite(diff)
    if not ok.any():
        return {}
    r_ok, d_ok = rates[ok], diff[ok]
    mid = int(np.argmin(np.abs(rates - 0.5 * (rates[0] + rates[-1]))))
    pick = {"low": diff[0], "middle": diff[mid], "high": diff[-1]}
    out = {k: float(v) if np.isfinite(v) else None for k, v in pick.items()}
    i, j = int(np.argmax(d_ok)), int(np.argmin(d_ok))
    return out | {
        "from_rate": float(rates[0]),
        "to_rate": float(rates[-1]),
        "reached_rate": float(r_ok[-1]),
        "max": float(d_ok[i]),
        "max_at": float(r_ok[i]),
        "min": float(d_ok[j]),
        "min_at": float(r_ok[j]),
    }


def _rate_grid(lo: float, hi: float, *fronts) -> np.ndarray:
    """2001 equally spaced rates (so that the middle one is included) and all stored rates."""
    knots = [p[0] for pts in fronts for p in pts if lo < p[0] < hi]
    return np.union1d(np.linspace(lo, hi, 2001), knots)


def _gap(front, a: str, b: str, shaped: bool = False, per_dc: bool = False):
    """Illumination of design ``a`` minus design ``b`` (dB) at equal minimum rate, or None.

    Both fronts are interpolated linearly in (rate, dB). ``low``, ``middle`` and ``high`` are at
    the ends and the middle of the common range of :func:`_common_range`; ``max`` and ``min``
    are taken over the whole range. ``last`` describes the last point of the shorter front, which
    can lie beyond that range (:func:`_at_last_point`).
    """
    pa_, pb = _series(front, a, shaped, per_dc), _series(front, b, shaped, per_dc)
    ends = _common_range(pa_, pb)
    if ends is None:
        return None
    rates = _rate_grid(*ends, pa_, pb)
    ya = np.interp(rates, [p[0] for p in pa_], [p[1] for p in pa_])
    yb = np.interp(rates, [p[0] for p in pb], [p[1] for p in pb])
    return _summary_of(rates, ya - yb) | {"last": _at_last_point(pa_, pb)}


def _at_last_point(pa_, pb) -> dict:
    """Difference of two fronts (dB) at the last stored point of the shorter one.

    The longer front is read between two of its points there. If it bends down it lies above that
    chord, so the value is a lower limit if the first front is the longer one (``side``: "at least")
    and an upper limit if the second one is ("at most"); "" if both have a point at this rate
    (within ``SAME_RATE``: designs of the same target differ in rate by the accepted slack).
    """
    rate = min(pa_[-1][0], pb[-1][0])
    ya, yb = (float(np.interp(rate, [p[0] for p in q], [p[1] for p in q])) for q in (pa_, pb))
    longer = pa_ if pa_[-1][0] > pb[-1][0] else pb
    if any(abs(p[0] - rate) < SAME_RATE for p in longer):
        side = ""
    else:
        side = "at least" if longer is pa_ else "at most"
    return {"rate": float(rate), "value": ya - yb, "side": side}


def _resized_gap(front, a: str, b: str):
    """Noise-limited estimate of ``a`` minus ``b`` when ``a`` is resized to the DC power of ``b``.

    Values after pulse shaping. At every common rate the saturation power of design ``a`` is
    multiplied by the ratio ``rho`` of the DC loads (``b`` over ``a``) that makes the DC powers
    equal. Its illumination is multiplied by ``rho``; so is the SINDR of its users, which is
    right if receiver noise dominates interference and distortion. The rates are computed again
    and the comparison is at equal rate. If interference dominated, the SINDR would not change
    and the result would be the difference of the illumination per unit DC power. Rates that no
    stored point of the resized design reaches have no value.
    """
    pa_, pb = _series(front, a, True), _series(front, b, True)
    ends = _common_range(pa_, pb)
    if ends is None:
        return None
    sindr = np.array([2.0 ** p[0] - 1.0 for p in pa_])
    gain = np.array([p[1] for p in pa_])
    load = np.array([p[3]["shaped"]["dc_load"] for p in pa_])
    xb = [p[0] for p in pb]
    load_b = [p[3]["shaped"]["dc_load"] for p in pb]
    rates = _rate_grid(*ends, pa_, pb)
    diff = np.full(len(rates), np.nan)
    for i, rate in enumerate(rates):
        rho = np.interp(rate, xb, load_b) / load
        x = np.log2(1.0 + rho * sindr)
        order = np.argsort(x)
        if rate <= x[order[-1]]:
            y = np.interp(rate, x[order], (gain + _db(rho))[order])
            diff[i] = y - np.interp(rate, xb, [p[1] for p in pb])
    return _summary_of(rates, diff) or None


def _table(header, rows) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def _f(x, nd=2):
    if x is None:
        return "–"
    s = f"{x:.{nd}f}"
    return s.lstrip("-") if float(s) == 0.0 else s


def _up(x, nd=2):
    """``x`` rounded up: for sentences of the form "at most" and "within"."""
    return f"{math.ceil(x * 10**nd - 1e-9) / 10**nd:.{nd}f}"


def _mark(designs: dict, name: str) -> str:
    """Text of a table cell without a value.

    A dash if the design was not run or if an upper bound that holds for it has no design at this
    target either (the family bound, or D1c, D1 or D0 above it), whatever the search ended with. If
    the stored bounds leave the point open: "EVM" if the error-vector magnitude rule left the design
    without a point; "SINDR" if designs were made and none measures the target after pulse shaping;
    "n.f." (not found) otherwise. The bounds ignore a DC cap, so for a capped design "n.f." does not
    say that a point within the cap exists.
    """
    rec = designs.get(name)
    base = name.split("@")[0]
    if rec is None or base in BOUNDS or rec.get("reason") == "upper bound infeasible":
        return "–"
    if _bounds_without_design(designs, base):
        return "–"
    if _stopped_by_evm(rec):
        return NOT_ALLOWED
    return NOT_REACHED if _target_not_reached(rec) else NOT_FOUND


def _bounds_without_design(designs: dict, base: str) -> list[str]:
    """The stored upper bounds that hold for a design and have no design at this target."""
    return [b for b in ALL_BOUNDS_OF[base] if b in designs and not designs[b].get("feasible")]


# --------------------------------------------------------------------------- search health


def _at_edge(rec: dict) -> dict:
    """Which parameters of a D2c point sit at an end of their search range."""
    if "at_edge" in rec:
        return {k: bool(v) for k, v in rec["at_edge"].items()}
    clip = rec.get("clip_db")
    return {
        "margin": rec.get("design_margin_db", 0.0) >= OLD_MARGIN_EDGE_DB,
        "clip": clip is not None and clip <= OLD_CLIP_EDGE_DB,
    }


def _at_overdrive_cap(rec: dict) -> bool:
    """Whether the drive of a D2c point sits at the upper end of its range, the overdrive cap."""
    drive = rec.get("mean_drive_db")
    return bool(_at_edge(rec).get("drive")) and drive is not None and drive > UPPER_DRIVE_DB


def _margin_edge(rec: dict) -> str | None:
    """Which end of the searched range the design margin of a D2c point is: low, high or None."""
    if not _at_edge(rec).get("margin"):
        return None
    return "low" if rec.get("design_margin_db", 0.0) < LOW_MARGIN_EDGE_DB else "high"


def _edge_names(rec: dict) -> list[str]:
    """The parameters of a D2c point at an end of their search range, as text."""
    margin = {"low": "smallest margin", "high": "largest margin"}.get(_margin_edge(rec))
    return ([margin] if margin else []) + [
        k for k, v in _at_edge(rec).items() if v and k != "margin"
    ]


def _range_ends(rec: dict) -> list[str]:
    """:func:`_edge_names` without a drive at the overdrive cap, which is no end of a search range."""
    return [k for k in _edge_names(rec) if k != "drive" or not _at_overdrive_cap(rec)]


def d2c_validation(records) -> dict:
    """How D2c points were accepted: ``n``, ``two_block`` (accepted on a second block), ``passed``.

    Records of the present search carry ``validated``: the reported block took part in the choice.
    Records without the field were chosen on one block and reported from an independent one.
    """
    known = [r["validated"] for r in records if r.get("validated") is not None]
    return {"n": len(records), "two_block": len(known), "passed": sum(map(bool, known))}


def d2c_protocol(v: dict) -> str:
    """Sentences on how the stored D2c points were chosen and which block they are reported from."""
    new, old = v["two_block"], v["n"] - v["two_block"]
    text = []
    if new:
        text.append(
            "D2c is searched on one block of symbols, accepted on a second block and reported from that "
            f"second block, which therefore takes part in the choice; {v['passed']} of {new} points "
            "passed on it"
            + (
                f" and {new - v['passed']} did not. A point that did not pass is the best one of the "
                "search block and is marked as not validated."
                if v["passed"] < new
                else "."
            )
        )
    if old:
        text.append(
            (f"The other {old} D2c points were" if new else "D2c is")
            + " searched on one block of symbols and reported from an independent one that took no "
            "part in the choice."
        )
    return " ".join(text)


def _d2c_misses(rec: dict, gamma_db: float, aclr, limits: dict | None = None) -> list[str]:
    """What the chosen D2c point misses on the block it is reported from."""
    sh, out = rec["shaped"], []
    if _short_of_target(rec, gamma_db):
        out.append(f"SINDR {gamma_db - sh['min_sindr_db']:.2f} dB short")
    seen, rule = emission_reading(rec, aclr, limits), _evm_rule(limits)
    out += [f"{emission.SPECTRAL[k]} {v:.2f} dB short" for k, v in seen["short"].items()]
    if seen["evm_above"]:
        out.append(f"error-vector magnitude {100 * sh['evm_max']:.1f} % above {100 * rule:g} %")
    out += [f"{RULE_TEXT[k]} not measured" for k in seen["not_measured"]]
    if rec.get("validated") is False:
        out.append("marked as not validated by the search")
    return out


def _measured_admissible(rec: dict, gamma_db: float, aclr, limits: dict | None) -> bool:
    """Whether a record meets its target and every emission rule of its point as measured."""
    seen, evm = judged(rec), _evm_rule(limits)
    return (
        seen["sindr_db"] >= gamma_db - SLACK_DB
        and emission_reading(rec, aclr, limits)["met"]
        and (evm is None or seen["evm"] <= evm)  # without the tolerance for the reported block
    )


KIND_SHORT = {
    "max-min": "missing below its own max-min",
    "d2-d3": "D2 missing, D3 found",
    "d3-d2": "D3 missing, D2 found",
    "d4-missing": "D4 missing, D2 or D3 found",
    "d2c-plain": "D2c missing, unclipped D2 admissible",
    "d2c-miss": "D2c misses on the reporting block",
    "edge": "D2c at an end of a search range",
    "bound": "bound infeasible, no certificate",
}
KIND_TEXT = {
    "max-min": "design marked infeasible although its own max-min SINDR, a symbol-rate value, is above "
    "the target",
    "d2-d3": "D2 without a point where D3 has one (same cap); can be a real limit of D2, above "
    "all at targets above its own max-min",
    "d3-d2": "D3 without a point where D2 has one (same cap)",
    "d4-missing": "D4 without a point where D2 or D3 has one (same cap), whatever the stored reason; can be "
    "a real limit of D4",
    "d2c-plain": "D2c without a point although the unclipped D2 signal meets target, emission "
    "rules and cap as measured",
    "d2c-miss": "D2c point that misses its target or a rule of its case (leakage ratio, emission mask, "
    "error-vector magnitude) on the reporting block, or is marked as not validated",
    "edge": "D2c point with a parameter at an end of its search range; a drive at the overdrive cap does "
    "not count",
    "bound": "bound marked infeasible by the solver without a certificate",
}


def _stored_points(fronts: dict, limits):
    """(case, group, leakage limit, point, max-min values) of every stored operating point.

    The point carries the drive limits it was computed with; a front stores them once for all."""
    for name, fr in fronts.items():
        aclr, group = _aclr(fr["spec"]), case_group(fr["spec"])
        for p in fr["points"]:
            p = p | {"limits": p.get("limits") or fr.get("limits")}
            yield name, group, aclr, p, fr.get("max_min_db", {})
    if limits:
        for key, p in limits["points"].items():
            aclr = None if key.startswith("none") else float(key.split("_")[0])
            yield f"limits {key}", "limit sweep", aclr, p, {}


def _best_made(rec: dict, gamma_db: float) -> dict | None:
    """The design of a record without a point that measures the largest SINDR, from its trials.

    ``designs`` made, and how far that design lies below the target at symbol rate (``model``) and as
    measured after pulse shaping (dB, negative above it); None if no design was made."""
    trials = (rec.get("calibration") or {}).get("trials") or []
    made = [t for t in trials if t.get("ok") and t.get("sindr_measured_db") is not None]
    if not made:
        return None
    best = max(made, key=lambda t: t["sindr_measured_db"])
    model = best.get("sindr_model_db")
    return {
        "designs": len(made),
        "model_short_db": None if model is None else gamma_db - model,
        "measured_short_db": gamma_db - best["sindr_measured_db"],
    }


def _made_text(made: dict | None, rec: dict) -> str:
    """The outcome of :func:`_best_made` in words."""
    if made is None:
        return rec.get("reason", NO_REASON)
    text = f"{made['designs']} design{'s' if made['designs'] > 1 else ''}"
    if _stopped_by_evm(rec):
        return f"{text}, {EVM_REASON}"
    return f"{text}, {_f(made['measured_short_db'])} dB short as measured"


def search_health(fronts: dict, limits=None) -> list[dict]:
    """Points at which a search, and not the design, decided or may have decided the result."""
    found = []

    def add(kind, where, design, gamma_db, detail, **more):
        case, group = where
        entry = {"kind": kind, "case": case, "group": group, "design": design}
        found.append(entry | {"gamma_db": gamma_db, "detail": detail} | more)

    for case, group, aclr, p, mm in _stored_points(fronts, limits):
        d, g, where = p["designs"], p["gamma_db"], (case, group)
        for name, rec in d.items():
            base, _, cap = name.partition("@dc")
            if base in BOUNDS:
                if not rec.get("feasible") and rec.get("infeasible_certified") is False:
                    add("bound", where, name, g, "no certificate")
                continue
            tag = f"@dc{cap}" if cap else ""
            made = None if rec.get("feasible") else _best_made(rec, g)
            lost = base == "D4" and any(d.get(n + tag, {}).get("feasible") for n in ("D2", "D3"))
            # designs were made there, and what they measure decided: see calibration_facts. A D4 that
            # is missing beside a linear design is listed all the same, because it ends the D4 front
            if lost and (_stopped_by_evm(rec) or _target_not_reached(rec)):
                add("d4-missing", where, name, g, _made_text(made, rec), made=made)
            if _stopped_by_evm(rec) or _target_not_reached(rec):
                continue
            if not rec.get("feasible"):
                own = mm.get(base)
                if not cap and own is not None and own >= g:
                    detail = f"own max-min {own:.2f} dB"
                    if made is not None:
                        detail += "; " + _made_text(made, rec)
                    add("max-min", where, name, g, detail, made=made)
                elif lost:
                    add("d4-missing", where, name, g, _made_text(made, rec), made=made)
                elif base == "D2" and d.get("D3" + tag, {}).get("feasible"):
                    detail = "D3 has a point"
                    if not cap and own is not None:
                        detail += f"; above the own max-min of {own:.2f} dB"
                    add("d2-d3", where, name, g, detail)
                elif base == "D3" and d.get("D2" + tag, {}).get("feasible"):
                    add("d3-d2", where, name, g, "D2 has a point")
                plain = d.get("D2" + tag, {})
                if (
                    base == "D2c"
                    and plain.get("shaped")
                    and _measured_admissible(plain, g, aclr, p.get("limits"))
                    and (not cap or plain["shaped"]["dc_load"] <= float(cap))
                ):
                    add("d2c-plain", where, name, g, rec.get("reason", "no reason stored"))
                continue
            if base == "D2c":
                misses = _d2c_misses(rec, g, aclr, p.get("limits"))
                if misses:
                    add("d2c-miss", where, name, g, "; ".join(misses))
                edges = _range_ends(rec)
                if edges:
                    add("edge", where, name, g, ", ".join(edges))
    return found


def d2c_against_d2(fronts: dict, limits=None) -> dict:
    """In-band illumination of D2c without clipping minus that of D2, both made for the same target.

    The two are designs of one kind, so the difference tells how far the searches are apart. For the
    points without (``free``) and with a DC cap (``capped``): their number ``n``, how many of them
    are ``below`` D2, and the ``smallest``, ``median`` and ``largest`` difference (dB). ``at`` names
    the smallest and the largest, ``base`` the smallest of the main S-band case: difference, case,
    record name, target and SINDR of the reported block of D2c minus that of D2 (dB)."""
    found = {"free": [], "capped": []}
    for case, _, _, p, _ in _stored_points(fronts, limits):
        for name, rec in p["designs"].items():
            base, _, cap = name.partition("@")
            plain = p["designs"].get("D2" + ("@" + cap if cap else ""), {})
            if base != "D2c" or not rec.get("feasible") or rec.get("clip_db") is not None:
                continue
            if plain.get("feasible") and plain.get("shaped"):
                own, other = rec["shaped"], plain["shaped"]
                diff = float(_db(own["gs_matched"]) - _db(other["gs_matched"]))
                sindr = own["min_sindr_db"] - other["min_sindr_db"]
                found["capped" if cap else "free"].append((diff, case, name, p["gamma_db"], sindr))
    out = {}
    for k, v in found.items():
        if v:
            x, at = [f[0] for f in v], [min(v), max(v)]
            out[k] = {"n": len(v), "below": sum(d < 0 for d in x), "smallest": min(x)}
            out[k] |= {"median": float(np.median(x)), "largest": max(x), "at": at}
            out[k]["base"] = min((f for f in v if f[1] == SENSITIVITY_BASE), default=None)
    return out


def _d2c_against_d2_text(facts: dict) -> str:
    """Sentences on :func:`d2c_against_d2`; empty without a common point."""
    if not facts:
        return ""

    def place(at):
        _, case, name, target, sindr = at
        return f"`{case}`, {name}, target {target:.2f} dB, SINDR {_f(sindr)} dB against D2"

    parts = [
        f"{where} {e['below']} of {e['n']} points below D2, difference {_f(e['smallest'])} dB "
        f"({place(e['at'][0])}) to {_f(e['largest'])} dB ({place(e['at'][1])}), median {_f(e['median'])} dB"
        + (
            f", in the main S-band case down to {_f(e['base'][0])} dB ({place(e['base'])})"
            if e["base"] and e["base"] != e["at"][0]
            else ""
        )
        for k, where in (("free", "without a DC cap"), ("capped", "under a DC cap"))
        if (e := facts.get(k))
    ]
    return (
        "**The search of D2c against that of D2.** D2c without clipping is a design of the kind of D2. Where "
        "the search of D2c chose no clipping, its in-band illumination after pulse shaping compares with that "
        "of the D2 design made for the same target as follows (all cases of both bands and the limit sweep, "
        "each DC cap counted separately; each design on its reported block and at its own SINDR): "
        f"{'; '.join(parts)}. These differences belong to the two searches, their blocks and the SINDR "
        "each design reaches, and are no loss or gain of clipping. The fronts of D2c also take the designs of "
        "D2 that meet the leakage ratio and the mask on their reported block, so that a weaker search of D2c "
        "does not lower them there; where D2c clips, no such check exists.\n"
    )


def report_health(fronts: dict, limits, md: list, summary: dict) -> None:
    entries = search_health(fronts, limits)
    counts = {k: sum(e["kind"] == k for e in entries) for k in KIND_TEXT}
    groups = list(dict.fromkeys(g for _, g, _, _, _ in _stored_points(fronts, limits)))
    by_group = {
        g: {k: sum(e["kind"] == k and e["group"] == g for e in entries) for k in KIND_TEXT}
        for g in groups
    }
    d2c_of = {
        g: [
            rec
            for _, group, _, p, _ in _stored_points(fronts, limits)
            if group == g
            for name, rec in p["designs"].items()
            if name.split("@")[0] == "D2c" and rec.get("feasible")
        ]
        for g in groups
    }
    found = [rec for recs in d2c_of.values() for rec in recs]
    n_d2c = len(found)
    summary["d2c_validation"] = d2c_validation(found)
    summary["search_health"] = {"entries": len(entries), "counts": counts, "list": entries}
    summary["search_health"] |= {"d2c_points": n_d2c, "counts_by_group": by_group}
    summary["search_health"]["d2c_points_by_group"] = {g: len(v) for g, v in d2c_of.items()}
    at_cap = sum(map(_at_overdrive_cap, found))
    summary["search_health"]["d2c_at_overdrive_cap"] = at_cap
    summary["d2c_against_d2"] = d2c_against_d2(fronts, limits)
    md.append("## Search health\n")
    md.append(
        "Points at which the search decided, or may have decided, the stored result. A missing point "
        "of this list must not be read as a target that the design cannot meet. Two kinds are exceptions. "
        f"`{KIND_SHORT['d2-d3']}`: D2 is a more restricted design than D3, so these points can be a "
        f"real limit of D2. `{KIND_SHORT['d4-missing']}`: D4 is a design of another kind, whose amplitude a DC "
        "cap limits directly, so these points can be a real limit of D4. The stored data do not decide "
        "either. A value at an end of a search range "
        "could improve with a wider range; the upper end of the drive range is not such a case, "
        f"because it is the overdrive cap of all designs: {at_cap} D2c points are there, which is not "
        "counted. In the "
        f"tables of this report `{NOT_FOUND}` (not found) marks a missing point that the upper bounds of "
        "the design do not exclude, and a dash a point that a bound excludes or that was "
        f"not run. `{NOT_ALLOWED}` and `{NOT_REACHED}` mark targets for which designs were made, but "
        f"{BUDGET_TEXT}: with `{NOT_ALLOWED}` a design measures the target and none of these meets the "
        f"error-vector magnitude rule, with `{NOT_REACHED}` none measures the target after pulse shaping. "
        "These are outcomes of the calibration with a stored reason; its section lists them, and except for "
        f"the kind `{KIND_SHORT['d4-missing']}` they are not counted here. "
        f"{n_d2c} D2c points were found in all.\n"
    )
    md.append(
        _table(
            ["kind", "meaning", *groups, "all"],
            [
                [KIND_SHORT[k], KIND_TEXT[k], *(by_group[g][k] for g in groups), n]
                for k, n in counts.items()
            ],
        )
    )
    md.append("")
    grouped = {}
    for e in entries:
        detail = e["detail"] if e["kind"] in ("edge", "bound", "d2c-plain") else ""
        key = (e["kind"], e["case"], e["design"], detail)
        text = f"{e['gamma_db']:.2f}" + ("" if detail else f" ({e['detail']})")
        grouped.setdefault(key, []).append(text)
    if grouped:
        rows = [
            [KIND_SHORT[k], case, design, detail or "–"] + [", ".join(v)]
            for (k, case, design, detail), v in grouped.items()
        ]
        md.append(_table(["kind", "case", "design", "detail", "targets [dB]"], rows))
        md.append("")
    note = _max_min_note(entries)
    if note:
        md.append(note + "\n")
    lost = {(e["case"], e["design"]): e["gamma_db"] for e in reversed(entries) if "d4" in e["kind"]}
    ends = [
        not any(p["designs"].get(name, {}).get("feasible") and p["gamma_db"] > g for p in points)
        for (case, name), g in lost.items()
        if (points := fronts.get(case, {}).get("points"))
    ]
    if ends and all(ends):
        md.append(
            f"`{KIND_SHORT['d4-missing']}`: in every case and under every cap named there, D4 has no point at a "
            "higher target either. These points end the front of D4, and with it the range over which it is "
            "compared with D2 and D3.\n"
        )
    text = _d2c_against_d2_text(summary["d2c_against_d2"])
    if text:
        md.append(text)


def _max_min_note(entries: list) -> str:
    """Says which points below the own max-min SINDR are outcomes of the calibration; may be empty."""
    near = [
        e["made"]
        for e in entries
        if e["kind"] == "max-min"
        and e.get("made")
        and e["made"]["model_short_db"] is not None
        and e["made"]["model_short_db"] <= study.SINDR_WINDOW_DB
        and e["made"]["measured_short_db"] > SLACK_DB
    ]
    if not near:
        return ""
    n = sum(e["kind"] == "max-min" for e in entries)
    model = max(m["model_short_db"] for m in near)
    measured = [m["measured_short_db"] for m in near]
    return (
        f"`{KIND_SHORT['max-min']}`: the max-min SINDR is a symbol-rate value, but the target is asked for after "
        f"pulse shaping. At {len(near)} of the {n} points designs were made: the best one lies at most "
        f"{_up(max(model, 0.0), 3)} dB below the target at symbol rate and {_span((min(measured), max(measured)))} dB below it as "
        f"measured. These are ordinary outcomes of the calibration, of the kind marked `{NOT_REACHED}`. They "
        "carry no stored reason, and are therefore listed here, only because the solver missed its "
        "symbol-rate aim by that small amount."
    )


def leakage_misses(fronts: dict) -> dict:
    """Points of the uncapped fronts with a leakage limit, by design: how many miss it.

    The same for the error-vector magnitude where it is a rule: ``evm_above`` counts the points above
    it among the ``evm_points``, ``evm_missed`` those that miss it (:func:`_above_rule`) and
    ``evm_largest`` is the largest value (ratio). They are judged on the calibration measurement
    where the record has one (``evm_calibrated`` points); ``evm_reported_above`` and
    ``evm_reported_largest`` say the same of the reported block, for information. ``sindr_...`` is
    the counterpart for the SINDR target; ``sindr_reported_db`` holds the smallest and the largest
    distance of the reported block from the target. ``evm_scatter`` is the smallest and the largest
    relative difference of the reported block from the calibration measurement (None without one).

    Call it with the cases of one group (:func:`case_group`), so that every count refers to one
    limit. ``below`` counts the points below the leakage limit and ``missed`` those of them whose
    shortfall costs ``emission.TIE_DB`` of output power or more to remove, in the ``cases``;
    ``largest_cost_db`` is the largest such cost (None: more than the estimate covers).
    ``mask_below`` counts the points below the emission mask among the ``mask_points`` that were
    measured against it, ``mask_smallest_db`` is their smallest margin and
    ``mask_largest_cost_db`` the counterpart of the cost.
    """
    out = {}
    for name, fr in fronts.items():
        limit = _aclr(fr["spec"])
        if limit is None:
            continue
        for p in fr["points"]:
            for design in ("D2", "D3", "D2c", "D4"):
                sh = _shaped_of(p["designs"], design)
                if sh is None:
                    continue
                rec = p["designs"][design]
                seen, lim = judged(rec), p.get("limits") or fr.get("limits")
                e = out.setdefault(
                    design,
                    {"points": 0, "below": 0, "missed": 0, "worst_shortfall_db": 0.0, "cases": []}
                    | {"largest_cost_db": 0.0, "mask_points": 0, "mask_below": 0}
                    | {"mask_smallest_db": None, "mask_largest_cost_db": 0.0}
                    | {"evm_points": 0, "evm_above": 0, "evm_missed": 0, "evm_largest": None}
                    | {"evm_cases": [], "evm_calibrated": 0, "evm_reported_above": 0}
                    | {"evm_reported_largest": None, "sindr_points": 0, "sindr_calibrated": 0}
                    | {"sindr_missed": 0, "sindr_worst_shortfall_db": 0.0, "sindr_cases": []}
                    | {"sindr_largest_excess_db": 0.0, "sindr_reported_db": None}
                    | {"evm_scatter": None},
                )
                short = emission_reading(rec, limit, lim)["short"]
                signal = _test_signal(design, sh, fr["spec"], lim)
                cost = {rule: emission.cost_db(signal, rule, v) for rule, v in short.items()}
                e["points"] += 1
                e["below"] += "aclr" in short
                e["worst_shortfall_db"] = max(e["worst_shortfall_db"], short.get("aclr", 0.0))
                for rule, key in (("aclr", "largest_cost_db"), ("mask", "mask_largest_cost_db")):
                    e[key] = _larger_cost(e[key], cost.get(rule, 0.0))
                if cost.get("aclr", 0.0) >= emission.TIE_DB:
                    e["missed"] += 1
                    e["cases"] = sorted({*e["cases"], name})
                margin = sh.get("mask_margin_db")
                if margin is not None:
                    e["mask_points"] += 1
                    e["mask_below"] += margin < 0
                    lowest = e["mask_smallest_db"]
                    e["mask_smallest_db"] = margin if lowest is None else min(lowest, margin)
                off = seen["sindr_db"] - p["gamma_db"]
                e["sindr_points"] += 1
                e["sindr_calibrated"] += seen["sindr_calibrated"]
                e["sindr_worst_shortfall_db"] = max(e["sindr_worst_shortfall_db"], -off)
                e["sindr_largest_excess_db"] = max(e["sindr_largest_excess_db"], off)
                if _short_of_target(rec, p["gamma_db"]):
                    e["sindr_missed"] += 1
                    e["sindr_cases"] = sorted({*e["sindr_cases"], name})
                own = sh["min_sindr_db"] - p["gamma_db"]
                lo, hi = e["sindr_reported_db"] or (own, own)
                e["sindr_reported_db"] = [min(lo, own), max(hi, own)]
                over = evm_excess_db(seen["evm"], _evm_rule(lim))
                if over is not None:
                    e["evm_points"] += 1
                    e["evm_calibrated"] += seen["evm_calibrated"]
                    e["evm_above"] += over > 0
                    e["evm_largest"] = max(e["evm_largest"] or 0.0, seen["evm"])
                    if _above_rule(rec, lim):
                        e["evm_missed"] += 1
                        e["evm_cases"] = sorted({*e["evm_cases"], name})
                    if sh.get("evm_max") is not None:
                        e["evm_reported_above"] += sh["evm_max"] > _evm_rule(lim)
                        largest = max(e["evm_reported_largest"] or 0.0, sh["evm_max"])
                        e["evm_reported_largest"] = largest
                        if seen["evm_calibrated"]:
                            off = float(sh["evm_max"] / seen["evm"] - 1.0)
                            lo, hi = e["evm_scatter"] or (off, off)
                            e["evm_scatter"] = [min(lo, off), max(hi, off)]
    return out


def _larger_cost(a: float | None, b: float) -> float | None:
    """The larger of two costs; None stands for one the estimate does not cover."""
    return None if a is None or not np.isfinite(b) else max(a, b)


def leakage_worth(robust) -> float | None:
    """Illumination (dB) per dB of leakage ratio when the drive of a constant envelope changes.

    Slope of the measured drive sweep between the two drives around the limit of its case; the
    largest value over the operating points examined.
    """
    slopes = []
    for rec in (robust or {}).values():
        limit = _aclr(rec["spec"])
        rows = [r for r in rec["constant_envelope"]["shaped"] if r.get("aclr_db") is not None]
        rows.sort(key=lambda r: r["drive_db"])
        for a, b in zip(rows, rows[1:], strict=False):
            if a["aclr_db"] >= limit > b["aclr_db"]:
                gain = float(_db(b["gs_matched"]) - _db(a["gs_matched"]))
                slopes.append(gain / (a["aclr_db"] - b["aclr_db"]))
    return max(slopes, default=None)


def report_leakage(fronts: dict, robust, md: list, summary: dict) -> None:
    """Leakage ratio, mask margin and error-vector magnitude of the shaped points, per group."""
    groups = {}
    for name, fr in fronts.items():
        if _aclr(fr["spec"]) is not None:
            groups.setdefault(case_group(fr["spec"]), {})[name] = fr
    found = {g: leakage_misses(members) for g, members in groups.items()}
    limits = {g: _aclr(next(iter(m.values()))["spec"]) for g, m in groups.items()}
    worth = leakage_worth(robust)
    summary["leakage"] = {"designs": found.get(LIMITED, {}), "gain_db_per_db": worth}
    summary["leakage"] |= {"limit_db": limits, "groups": found}
    read = {name: r for name, fr in fronts.items() if (r := emission_readings(fr)) is not None}
    summary["emission_readings"] = read
    if not any(found.values()):
        return
    md.append("## Emission rules on the pulse-shaped points\n")
    text = (
        "Points of the fronts with a leakage limit and without a DC cap, counted separately for every band, "
        "leakage limit and reference back-off. The leakage ratio and the emission mask act on D2, D3 and D4 "
        "through a drive cap derived from single-element signals, so the array signal can miss them. The "
        "error-vector magnitude, where it is a rule, acts on the designs themselves (its table is below). "
    )
    d2c = {
        g: d2c_validation(
            [
                p["designs"]["D2c"]
                for fr in members.values()
                for p in fr["points"]
                if p["designs"].get("D2c", {}).get("feasible")
            ]
        )
        for g, members in groups.items()
    }
    new = {g: v for g, v in d2c.items() if v["two_block"]}
    if new:
        text += "On D2c they act on the block of the search and on the reported block; "
        text += ", ".join(f"{v['passed']} of {v['two_block']} points ({g})" for g, v in new.items())
        text += " passed on both, the others can miss a rule. "
    if any(v["n"] > v["two_block"] for v in d2c.values()):
        text += (
            "For the other D2c points" if new else "On D2c"
        ) + " it acts on the block of the search only, so the reported block can miss it. "
    head = ["group", "limit [dB]", "design", "points", "below the limit"]
    head += ["largest shortfall [dB]", "largest cost of removing it"]
    head += [f"cost of {emission.TIE_DB:g} dB or more", "cases with such a cost"]
    if worth is not None:
        text += (
            f"In the measured drive sweep of the constant envelope (main case), 1 dB of leakage ratio at the "
            f"limit is worth {worth:.2f} dB of in-band illumination. "
        )
    text += "The costs are those of the table of readings at the end of this section."
    md.append(text.strip() + "\n")
    rows, mask_rows, evm_rows, sindr_rows = [], [], [], []
    rules = {
        g: next((v for fr in m.values() if (v := _evm_rule(fr.get("limits"))) is not None), None)
        for g, m in groups.items()
    }
    for group, misses in found.items():
        for design, e in misses.items():
            row = [group, f"{limits[group]:g}", design, e["points"], e["below"]]
            row += [_f(e["worst_shortfall_db"])]
            row += [emission.cost_text(e["largest_cost_db"]) if e["below"] else "–"]
            rows.append([*row, e["missed"], ", ".join(e["cases"]) or "none"])
            if e["mask_points"]:
                mask_rows.append(
                    [group, design, e["mask_points"], e["mask_below"], _f(e["mask_smallest_db"])]
                    + [
                        emission.cost_text(e["mask_largest_cost_db"]) if e["mask_below"] else "–",
                    ]
                )
            if e["evm_points"]:
                own = e["evm_reported_largest"]
                evm_rows.append(
                    [group, _f(100.0 * rules[group], 1), design, e["evm_points"]]
                    + [e["evm_calibrated"], e["evm_above"], e["evm_missed"]]
                    + [_f(100.0 * e["evm_largest"], 1), ", ".join(e["evm_cases"]) or "none"]
                    + [e["evm_reported_above"], "–" if own is None else _f(100.0 * own, 1)]
                    + [
                        "–"
                        if e["evm_scatter"] is None
                        else _span([100 * v for v in e["evm_scatter"]], 1)
                    ]
                )
            sindr_rows.append(
                [group, design, e["sindr_points"], e["sindr_calibrated"], e["sindr_missed"]]
                + [_f(e["sindr_worst_shortfall_db"], 3), _f(e["sindr_largest_excess_db"])]
                + [", ".join(e["sindr_cases"]) or "none", _span(e["sindr_reported_db"])]
            )
    md.append(_table(head, rows))
    md.append("")
    md.append(
        "SINDR of the same points against their target. A point is judged on the calibration measurement "
        "where its record has one: for D2 and D3 a long block of symbols that is not the reported one, for D4 "
        "its designed blocks. The other points (D2c, and records without a calibration) are judged on the "
        f"reported block. A miss is a shortfall of more than {SLACK_DB:.3f} dB, the accepted tolerance. The last "
        "column is the distance of the reported block from the target, for information:\n"
    )
    head = ["group", "design", "points", "judged on the calibration", "misses"]
    head += ["largest shortfall [dB]", "largest excess [dB]", "cases with a miss"]
    md.append(_table([*head, "reported block minus target [dB]"], sindr_rows))
    md.append("")
    if evm_rows:
        md.append(
            "Largest error-vector magnitude over the users at the same points against the rule, judged in the "
            "same way. A value of the calibration measurement misses the rule as soon as it is above it. Where "
            "only the reported block is stored, its scatter is allowed for: the tolerance is "
            f"{EVM_TOL_DB:g} dB of error power (a factor of {10 ** (EVM_TOL_DB / 20):.3f}). The last three "
            "columns are those of the reported block, for information; a design that complies can lie above "
            f"the rule there, on 2048 symbols by up to about {100 * SHORT_BLOCK_EXCESS:g} % of its value in "
            "separate checks. The scatter is the relative difference of the reported block from the "
            f"calibration measurement at these points. {D4_EVM_NOTE}\n"
        )
        head = ["group", "rule [%]", "design", "points", "judged on the calibration"]
        head += ["above the rule", "misses", "largest value [%]", "cases with a miss"]
        head += ["reported block above the rule", "largest value there [%]", "scatter [% of value]"]
        md.append(_table(head, evm_rows))
        md.append("")
    if mask_rows:
        md.append(
            "Margin of the same points to the emission mask. The smallest margin over the mask is read from "
            "the spectrum of a short block, whose sampling scatter lowers it. In the D4 blocks the elements "
            "carry related signals, so the sum over them averages less"
            + (
                "; for D4 in the main Ku-band case separate runs found that one window of the spectrum scatters "
                "more than in the test signal (the numbers follow with the table of readings)"
                if "D4" in read.get("k8_vsat_p2_k4", {}).get("designs", {})
                else ""
            )
            + ". All targets of a case use the same symbols, so their readings are not independent:\n"
        )
        head = ["group", "design", "points", "below the mask", "smallest margin [dB]"]
        md.append(_table([*head, "largest cost of removing the shortfall"], mask_rows))
        md.append("")
    write_emission_readings(read, md)


# --------------------------------------------------------------------------- calibration


def _calibrated_records(fronts: dict, limits=None):
    """(case, group, target text, point, record name, record) of every stored D2, D3 and D4."""
    for case, group, aclr, p, _ in _stored_points(fronts, limits):
        where = f"{p['gamma_db']:.2f}"
        if case not in fronts:
            where += " (no limit)" if aclr is None else f" (limit {aclr:g} dB)"
        for name, rec in p["designs"].items():
            if name.split("@")[0] in CALIBRATED:
                yield case if case in fronts else group, group, where, p, name, rec


def _next_larger(rec: dict) -> dict | None:
    """The next larger amplitude tried for a D4 below its full amplitude, from the stored trials.

    ``factor`` of it, its distance ``db`` in output power, whether an ``admissible`` design (one that
    illuminates less) was found there, and whether the amplitude of the record is the ``lowest``
    tried. None if the trials do not say."""
    trials = (rec.get("calibration") or {}).get("trials") or []
    own, tried = rec["amplitude_factor"], {}
    for t in trials:
        if t.get("amplitude_factor") is not None:
            at = t["amplitude_factor"]
            tried[at] = tried.get(at, False) or bool(t.get("admissible"))
    larger = min((f for f in tried if f > own + 1e-9), default=None)
    if larger is None:
        return None
    return {
        "factor": larger,
        "db": 20.0 * float(np.log10(larger / own)),
        "admissible": tried[larger],
        "lowest": min(tried) >= own - 1e-9,
    }


def calibration_facts(fronts: dict, limits=None) -> dict:
    """Effort and outcome of the calibration of D2, D3 and D4, per case and record name.

    ``targets`` with a record, ``found`` of them with a design; ``designs``: smallest, median and
    largest number of designs made for a record, and ``seconds`` spent on them; ``infeasible``:
    the targets without a design by stored reason. The other entries are lists of targets:
    ``lower_amplitude``: with the amplitude factor and its resolution, the D4 points below the full
    amplitude; ``next_larger``: the same points with :func:`_next_larger`; ``not_converged``: with the amplitude factor and the measured values of each block
    (SINDR minus target in dB, error-vector magnitude as a ratio), the kept D4 designs whose block
    solver missed its own aim or limit; ``taken_from_d2``: the D3 points that are the D2 design;
    ``outside_window``: with the measured SINDR minus the target (dB) and the error-vector
    magnitude (None without the rule), the kept designs that did not end in the windows of the
    calibration. Empty if no record has a calibration.
    """
    out = {}
    if not _has_calibration(fronts, limits):
        return out
    for case, _, where, p, name, rec in _calibrated_records(fronts, limits):
        e = out.setdefault(case, {}).setdefault(
            name,
            {"targets": 0, "found": 0, "calibrated": 0, "designs": [], "seconds": 0.0}
            | {"infeasible": {}, "lower_amplitude": [], "not_converged": []}
            | {"taken_from_d2": [], "outside_window": [], "next_larger": []},
        )
        e["targets"] += 1
        cal = rec.get("calibration")
        if cal:
            e["calibrated"] += 1
            e["designs"].append(cal["designs"])
            e["seconds"] += cal["seconds"]
        if not rec.get("feasible"):
            e["infeasible"].setdefault(rec.get("reason", NO_REASON), []).append(where)
            continue
        e["found"] += 1
        factor = rec.get("amplitude_factor")
        if factor is not None and factor < 1.0:
            e["lower_amplitude"].append([where, factor, rec.get("amplitude_resolution")])
            e["next_larger"].append([where, factor, _next_larger(rec)])
        if rec.get("converged") is False:
            blocks = [v - p["gamma_db"] for v in rec.get("block_sindr_measured_db", ())]
            e["not_converged"].append([where, factor, blocks, rec.get("block_evm_measured", [])])
        if rec.get("taken") == "D2":
            e["taken_from_d2"].append(where)
        if cal and cal.get("in_window") is False:
            seen = judged(rec)
            evm = seen["evm"] if seen["evm_calibrated"] else None
            e["outside_window"].append([where, seen["sindr_db"] - p["gamma_db"], evm])
    for designs in out.values():
        for e in designs.values():
            n = e["designs"]
            e["designs"] = [min(n), float(np.median(n)), max(n)] if n else None
    return out


UNDECIDED_REASON = "upper bound not solved (undecided)"  # written before any design is made
NO_REASON = "no reason stored"  # no design met even the requirements of its own model
EVM_WINDOW_DB = -20.0 * float(np.log10(1.0 - study.EVM_CLOSE))


def _window_worth(front: dict, name: str) -> dict | None:
    """What the windows of the calibration are worth in illumination (dB) along one front.

    ``sindr``: ``SINDR_WINDOW_DB`` times the slope of the illumination over the measured SINDR
    between neighbouring points with the same amplitude. ``evm``: ``EVM_CLOSE``, in dB of error
    power, times the slope between the first design of a record and the kept one, for the points at
    which the rule binds and the designs made are its own. Each as (median, largest); None without
    a value. ``scatter``: largest distance between the SINDR of the reported block and that of the
    calibration (dB).
    """
    recs = [p["designs"].get(name) or {} for p in front["points"]]
    recs = [r for r in recs if r.get("feasible") and r.get("calibration")]
    if not recs:
        return None
    recs.sort(key=lambda r: r["calibration"]["sindr_measured_db"])
    sindr, evm = [], []
    for a, b in zip(recs, recs[1:], strict=False):
        rise = b["calibration"]["sindr_measured_db"] - a["calibration"]["sindr_measured_db"]
        if rise > study.SINDR_WINDOW_DB and a.get("amplitude_factor") == b.get("amplitude_factor"):
            slope = abs(float(_db(b["gs"]) - _db(a["gs"]))) / rise
            sindr.append(slope * study.SINDR_WINDOW_DB)
    for r in recs:
        trials, block = r["calibration"]["trials"], r.get("evm") or {}
        first = trials[0] if trials else {}
        if not (block.get("binding") and first.get("ok")) or r.get("taken") == "D2":
            continue
        if r.get("amplitude_factor", 1.0) != 1.0:
            continue
        fall = 20.0 * np.log10(first["evm_measured"] / block["calibration_measured"])
        if fall > EVM_WINDOW_DB:
            slope = abs(float(_db(first["gs"]) - _db(r["gs"]))) / fall
            evm.append(float(slope * EVM_WINDOW_DB))
    off = [abs(r["shaped"]["min_sindr_db"] - r["calibration"]["sindr_measured_db"]) for r in recs]
    return {
        "sindr": [float(np.median(sindr)), max(sindr)] if sindr else None,
        "evm": [float(np.median(evm)), max(evm)] if evm else None,
        "scatter": max(off),
    }


def _resolution_note(summary: dict, equal_target: bool, cases=None) -> str:
    """Sentences on the differences the calibration does not resolve; empty without one."""
    worth = {c: d for c, d in summary.get("calibration", {}).get("window_worth", {}).items() if d}
    chosen = [d for c, d in worth.items() if cases is None or c in cases]
    if not summary.get("calibration", {}).get("cases"):
        return ""

    def largest(kind):
        found = [w[kind] for d in chosen for w in d.values() if w and w[kind] is not None]
        return max((v[1] if kind != "scatter" else v for v in found), default=None)

    sindr, evm, scatter = (largest(k) for k in ("sindr", "evm", "scatter"))
    text = (
        "Resolution: the calibration of D2, D3 and D4 ends with a measured SINDR at most "
        f"{study.SINDR_WINDOW_DB:g} dB above the target and, where the limit on the design's own error-vector "
        "magnitude acts, a measured one at most "
        f"{100 * study.EVM_CLOSE:g} % ({EVM_WINDOW_DB:.2f} dB of error power) below the rule. A stored "
        "design can lie further off for three reasons: the setting does not act on it (the SINDR aim on a "
        "design that exceeds it, the limit on a design whose own error-vector magnitude stays below the "
        "limit), the number of designs allowed, or a setting that gave no design, ended the search first, or a design inside the window was "
        "found but the stored one illuminates more. "
    )
    parts = []
    if equal_target and sindr is not None:
        parts.append(f"{_up(sindr)} dB of illumination for the SINDR window")
    if evm is not None:
        parts.append(f"{_up(evm)} dB of illumination for the window of the error-vector magnitude")
    if parts:
        along = "Along the stored fronts" + (" of all cases" if cases is None else "")
        text += along + " this is worth up to " + " and ".join(parts) + ". "
    if not equal_target:
        text += (
            "At equal rate the position inside the SINDR window moves a point along its own front and not "
            "off it. "
        )
        if scatter is not None:
            text += (
                "In the `shaped` rows the rate is that of the reported block, whose SINDR differs from the "
                f"calibration measurement by up to {_up(scatter)} dB. "
            )
    text += (
        "Differences of this size between D2, D3 and D4, or between a design with and without a DC cap, "
        "are not resolved."
    )
    facts = summary["calibration"]["cases"]
    steps = [
        larger["db"]
        for c, designs in facts.items()
        if cases is None or c in cases
        for e in designs.values()
        for *_, larger in e["next_larger"]
        if larger is not None
    ]
    if steps:
        text += (
            " Where D4 is below its full amplitude, the next larger amplitude tried is up to "
            f"{_up(max(steps))} dB of output power away. The stored design illuminates most among the "
            "amplitudes tried; amplitudes between them, or below the lowest one, can give more."
        )
    return text


def _below_rule_reason(rec: dict) -> str | None:
    """Why a design may be stored further below the rule than ``EVM_CLOSE``, from its trials.

    The conditions are those of the calibration in ``satisac.study``. None if the record does not
    hold the values."""
    block = rec.get("evm") or {}
    trials = (rec.get("calibration") or {}).get("trials") or []
    limit, own, rule = (block.get(k) for k in ("design_limit", "model_max", "rule"))
    if limit is None or own is None or rule is None or not trials:
        return None
    if own < 0.96 * limit:
        return "the limit does not act on it"
    near = (1.0 - study.EVM_CLOSE) * rule
    inside = (t for t in trials if t.get("admissible") and t.get("evm_measured") is not None)
    if any(t["evm_measured"] >= near and t["gs"] <= rec["gs"] for t in inside):
        return "a design inside the window illuminates less"
    return "the search ended first"


def rule_distance(fronts: dict, limits=None) -> dict:
    """How far below the rule the designs measure that were made with a limit because of it.

    ``points``: number of these designs, ``by_design``: the same by design, ``rules``: the values of
    the rule; ``outside``: case, target, record name, distance below the rule (relative) and the
    reason (:func:`_below_rule_reason`) of those further below it than ``EVM_CLOSE``, the furthest
    first."""
    counts, rules, outside = dict.fromkeys(CALIBRATED, 0), set(), []
    for case, _, where, _, name, rec in _calibrated_records(fronts, limits):
        block = rec.get("evm") or {}
        measured, rule = block.get("calibration_measured"), block.get("rule")
        if not (rec.get("feasible") and block.get("binding") and rule) or measured is None:
            continue
        counts[name.split("@")[0]] += 1
        rules.add(rule)
        if measured < (1.0 - study.EVM_CLOSE) * rule:
            outside.append([case, where, name, 1.0 - measured / rule, _below_rule_reason(rec)])
    return {
        "points": sum(counts.values()),
        "by_design": counts,
        "rules": sorted(rules),
        "outside": sorted(outside, key=lambda e: -e[3]),
    }


def _rule_distance_text(facts: dict) -> str:
    """Sentences on :func:`rule_distance`; empty without a design made with a limit."""
    if not facts["points"]:
        return ""
    counts = ", ".join(f"{d} {n}" for d, n in facts["by_design"].items() if n)
    rules = " or ".join(f"{100 * v:g} %" for v in facts["rules"])
    head = (
        f"The error-vector magnitude rule ({rules}) binds for {facts['points']} stored designs ({counts}): they "
        "were made with a limit on their own error-vector magnitude. The count covers the fronts of the table "
        "above and the limit sweep, with each target and each DC cap counted separately; D2c, which has a "
        "search of its own, and fronts computed for another modulation are not in it. "
    )
    outside, close = facts["outside"], f"{100 * study.EVM_CLOSE:g} %"
    if not outside:
        return head + f"All of them measure at most {close} below the rule."
    listed = "; ".join(
        f"`{c}` {d} at {at} dB, {100 * v:.1f} %" + (f" ({why})" if why else "")
        for c, at, d, v, why in outside
    )
    return head + f"{len(outside)} of them measure more than {close} below the rule: {listed}."


def _d2c_resolution_note() -> str:
    return (
        "D2 and D2c come from different searches on blocks of different length. D2c without clipping is a "
        "design of the kind of D2; how far the two searches are apart at the same target is stated in the "
        "section on search health. A difference to D2 at a target where D2c does not clip is no gain or loss "
        "of clipping."
    )


def _amplitude_note() -> str:
    """Which amplitudes are tried for D4 and how far apart they are."""
    steps = study.AMPLITUDE_FACTORS
    lowest = min(a - b for a, b in zip(steps, steps[1:], strict=False))
    fine = lowest / 2**study.AMPLITUDE_HALVINGS
    db = [20.0 * np.log10(1.0 / (1.0 - fine)), 20.0 * np.log10(1.0 + fine / steps[-1])]
    return (
        "Lower amplitudes of D4 are tried only if the full amplitude has no admissible design, so a design "
        "stored at the full amplitude need not be the one that illuminates most. "
        f"D4 is tried at {', '.join(f'{v:g}' for v in steps)} times the amplitude its cap allows until an "
        "admissible design is found; the search ends earlier if no design at an amplitude converges, measures "
        f"the target or, without converging, measures less than {study.SINDR_WINDOW_DB:g} dB below it. The range between that amplitude and the next larger one tried is then "
        f"halved {study.AMPLITUDE_HALVINGS} times, with at most {study.HALVING_DESIGNS} designs each. Of the "
        "admissible designs of all amplitudes tried the one that illuminates most is stored; it is not always "
        "that of the largest amplitude. The halving resolves the largest amplitude with an admissible design to "
        f"{fine:g} of the full amplitude ({_span(db)} dB of output power); it does not resolve the amplitude "
        f"that illuminates most. A larger amplitude without a design means that "
        f"{BUDGET_TEXT}, not that none exists."
    )


AMPLITUDE_EXAMPLE = (  # DEC-45
    " In the main Ku-band case a separate run found a brighter design at a lower amplitude for the target of "
    "4.44 dB, whose stored design is at the full amplitude; the front takes the design made for 5.94 dB there."
)


def _lowest_amplitude_text(larger: list) -> str:
    """How many of the points of :func:`_next_larger` sit at the lowest amplitude tried."""
    lowest = [v for v in larger if v["lowest"]]
    if not lowest:
        return ""
    rising = sum(v["admissible"] for v in lowest)
    text = (
        f" At {len(lowest)} of the {len(larger)} points below, the stored amplitude is the lowest one tried, so "
        "that a still smaller one might illuminate more"
    )
    if rising:
        text += (
            f"; at {rising} of them the illumination was still rising towards smaller amplitudes"
        )
    return text + "."


def _list_table(md: list, text: str, head: list, rows: list, none: str) -> None:
    """``text`` and a table of ``rows``, or the sentence ``none`` if there are no rows."""
    md.append(text + "\n" if rows else none + "\n")
    if rows:
        md.append(_table(head, rows))
        md.append("")


D3_COMPARED = (
    "D2 and D3 are compared in symbol-rate illumination. The illumination of the reported pulse-shaped block "
    "is another quantity on other symbols, and there D3 can read below D2."
)


def _d3_compared(fronts: dict, limits=None) -> str:
    """``D3_COMPARED`` with how far below D2 the stored D3 reads after pulse shaping."""
    found = []
    for case, _, _, p, _ in _stored_points(fronts, limits):
        for name, rec in p["designs"].items():
            base, _, cap = name.partition("@")
            d2 = p["designs"].get("D2" + ("@" + cap if cap else ""), {})
            if base == "D3" and all(r.get("feasible") and r.get("shaped") for r in (rec, d2)):
                own, other = rec["shaped"]["gs_matched"], d2["shaped"]["gs_matched"]
                found.append((float(_db(own) - _db(other)), case, name, p["gamma_db"]))
    below = sorted(f for f in found if f[0] < -1e-4)  # equal designs differ by rounding
    if not below:
        return D3_COMPARED
    worst, case, name, target = below[0]
    free = [f[0] for f in below if "@" not in f[2]]
    text = (
        f" It does so at {len(below)} of {len(found)} pairs of D2 and D3 designs made for the same target (all "
        f"cases and the limit sweep, each DC cap counted separately), by up to {_up(-worst)} dB "
        f"(`{case}`, {name}, target {target:.2f} dB)"
    )
    if "@" in name:
        text += (
            f"; without a DC cap at {len(free)} pair{'s' * (len(free) > 1)}, by up to {_up(-free[0])} dB"
            if free
            else "; without a DC cap at no pair"
        )
    return (
        D3_COMPARED
        + text
        + ". D2 and D3 are read on the same symbols, so part of the scatter of one block is common to both; "
        "the scatter of their difference is not in the stored data. For the order of magnitude: in separate "
        "runs the value of a fixed D3 design alone had a standard deviation of 0.04 to 0.05 dB over 40 "
        "blocks of the reported length (lowest target of each of the two main cases)."
    )


def report_calibration(fronts: dict, limits, md: list, summary: dict) -> None:
    """Designs per point, amplitude of D4, infeasible records by reason and the resolution."""
    facts = calibration_facts(fronts, limits)
    summary["calibration"] = {"cases": facts, "window_worth": {}}
    if not facts:
        return
    worth = summary["calibration"]["window_worth"]
    for case, fr in fronts.items():
        worth[case] = {n: w for n in CALIBRATED if (w := _window_worth(fr, n)) is not None}
    md.append("## Calibration of D2, D3 and D4\n")
    md.append(
        "D2, D3 and D4 are designed at symbol rate and calibrated on their pulse-shaped signal: the SINDR "
        "aim and the limit on the design's own error-vector magnitude are changed until the measured values "
        "meet the target and the rule. A stored point is admissible on that measurement. "
        "The table counts the designs made per record (smallest / median / largest) and the time they took. "
        "`@dc` marks the designs under a DC cap.\n"
    )
    rows, low, missing, loose, taken, outside = [], [], [], [], [], []
    larger = []  # the entries of ``low`` with the next larger amplitude tried
    for case, designs in facts.items():
        for name, e in designs.items():
            n = "–" if e["designs"] is None else " / ".join(f"{v:g}" for v in e["designs"])
            w = worth.get(case, {}).get(name) or {}
            cells = [" / ".join(map(_f, w[k])) if w.get(k) else "–" for k in ("sindr", "evm")]
            rows.append([case, name, e["targets"], e["found"], n, f"{e['seconds']:.0f}", *cells])
            low += [[case, name, *entry] for entry in e["lower_amplitude"]]
            larger += [[case, name, *entry] for entry in e["next_larger"]]
            loose += [[case, name, *entry] for entry in e["not_converged"]]
            outside += [[case, name, *entry] for entry in e["outside_window"]]
            taken += [[case, name, where] for where in e["taken_from_d2"]]
            missing += [
                [case, name, reason, len(at), ", ".join(at)]
                for reason, at in e["infeasible"].items()
            ]
    head = ["case", "design", "targets", "points found", "designs per record", "seconds in all"]
    head += ["SINDR window is worth [dB]", "window of the error-vector magnitude is worth [dB]"]
    md.append(_table(head, rows))
    md.append("")
    md.append(
        "The last two columns give the illumination (median / largest along the front, designs without a DC "
        "cap): the SINDR window times the local slope of the front, and the window of the error-vector "
        "magnitude times the loss per decibel between the first design and the stored one. "
        + _resolution_note(summary, equal_target=True)
        + "\n"
    )
    summary["calibration"]["rule_distance"] = rule_distance(fronts, limits)
    text = _rule_distance_text(summary["calibration"]["rule_distance"])
    if text:
        md.append(text + "\n")
    summary["calibration"] |= {"d4_lower_amplitude": low, "d4_not_converged": loose}
    summary["calibration"]["d4_next_larger_amplitude"] = larger
    summary["calibration"] |= {"d3_taken_from_d2": taken, "outside_window": outside}
    if any(n.split("@")[0] == "D4" for d in facts.values() for n in d):
        _list_table(
            md,
            _amplitude_note()
            + (AMPLITUDE_EXAMPLE if "k8_vsat_p2_k4" in fronts else "")
            + _lowest_amplitude_text([v for *_, v in larger if v is not None])
            + " Points below the full amplitude:",
            ["case", "design", "target [dB]", "amplitude factor"]
            + ["resolution of the largest admissible amplitude", "next larger amplitude tried"]
            + ["distance to it [dB of output power]", "admissible design there"]
            + ["lowest amplitude tried"],
            [
                [c, n, at, f"{f:g}", "–" if s is None else f"{s:g}"]
                + (
                    ["–"] * 4
                    if v is None
                    else [f"{v['factor']:g}", _f(v["db"])]
                    + ["yes, illuminates less" if v["admissible"] else "none found"]
                    + ["yes" if v["lowest"] else "no"]
                )
                for (c, n, at, f, s), (*_, v) in zip(low, larger, strict=True)
            ],
            _amplitude_note() + " Every stored point is at the full amplitude.",
        )
        _list_table(
            md,
            "A D4 design is admissible on the values measured over all its blocks together. In the points "
            "below the block solver missed its own symbol-rate aim or limit in some block, which are settings "
            "of the calibration and no requirements. The values of each block measured alone are given for "
            "information; a single block can miss the target or the rule:",
            ["case", "design", "target [dB]", "amplitude factor"]
            + ["SINDR of each block minus target [dB]", "EVM of each block [%]"],
            [
                [c, n, at, "–" if f is None else f"{f:g}"]
                + [", ".join(_f(v) for v in sindr) or "–"]
                + [", ".join(_f(100.0 * v, 1) for v in evm) or "–"]
                for c, n, at, f, sindr, evm in loose
            ],
            "In every stored D4 design the block solver met its own aim and limit, or the records do not say.",
        )
    if any(n.split("@")[0] == "D3" for d in facts.values() for n in d):
        _list_table(
            md,
            "The D2 design of the same point meets every requirement of D3 and is a candidate of it. It was "
            "the one with the largest illumination, and D3 is therefore the same design as D2, at the targets "
            f"below. {_d3_compared(fronts, limits)}",
            ["case", "design", "target [dB]"],
            taken,
            f"No stored D3 point was taken from D2. {_d3_compared(fronts, limits)}",
        )
    _list_table(
        md,
        "Stored designs that ended outside the windows of the calibration. They are admissible, but exceed the "
        "target or stay below the rule by more than the window, so that a better design of the same kind may "
        "exist. A window counts only where its setting acts: D2 under the rule can exceed the target by "
        "more than the window, because only its back-off and its margin lower the error-vector magnitude, "
        "and is not listed for that; the column `largest excess` of the SINDR table in the section on the "
        "emission rules shows it:",
        ["case", "design", "target [dB]", "measured SINDR minus target [dB]", "measured EVM [%]"],
        [
            [c, n, at, _f(off), "–" if evm is None else _f(100.0 * evm, 1)]
            for c, n, at, off, evm in outside
        ],
        "Every stored design ended inside those windows of the calibration that count for it, or the records "
        "do not say. A window counts only where its setting acts: D2 under the rule can exceed the target by "
        "more than the window, because only its back-off and its margin lower the error-vector magnitude; "
        "the column `largest excess` of the SINDR table in the section on the emission rules shows by how much.",
    )
    by_reason = {}
    for _, _, reason, n, _ in missing:
        by_reason[reason] = by_reason.get(reason, 0) + n
    summary["calibration"]["infeasible_by_reason"] = by_reason
    if missing:
        md.append(
            "Targets without a stored design, by reason. Except for the two reasons about an upper bound such a "
            f"record says: {BUDGET_TEXT}. It is no proof that none exists. "
            f"`{EVM_REASON}`: some design measures the target, and none of these meets the rule. "
            f"`{SINDR_REASON}`: designs were made, and none measures the target. "
            f"`{NO_REASON}`: no design met even the requirements of its own model. "
            "`upper bound infeasible`: certified. "
            f"`{UNDECIDED_REASON}`: the bound was not solved, no design was tried, and nothing is decided. "
            + "In all: "
            + ", ".join(f"{reason} {n}" for reason, n in by_reason.items())
            + ".\n"
        )
        md.append(_table(["case", "design", "reason", "number", "targets [dB]"], missing))
    else:
        md.append("Every target with a record has a design.")
    md.append("")


# --------------------------------------------------------------------------- B1


def b1_counts(data: dict) -> dict:
    """Cases of the per-element comparison by outcome; those only D0 can serve are listed."""
    cases = data["cases"]
    both = [c for c in cases if "loss_db" in c]
    only_d0 = [c for c in cases if c["D0"]["feasible"] and not c["D1"]["feasible"]]
    neither = [c for c in cases if not c["D0"]["feasible"] and not c["D1"]["feasible"]]
    worst = max(both, key=lambda c: c["loss_db"])
    names = ("sweep", "key", "gamma_db", "sep_bw")
    return {
        "stored": len(cases),
        "cases": len(both),
        "both_infeasible": len(neither),
        "only_per_element_infeasible": len(only_d0),
        "only_per_element_infeasible_list": [
            {k: c[k] for k in names}
            | {k: c["D1"].get(k) for k in ("max_min_db", "infeasible_certified")}
            for c in only_d0
        ],
        "largest_loss_db": worst["loss_db"],
        "largest_loss_case": {k: worst[k] for k in names},
    }


def _array(key: str) -> str:
    n = key.split("_")[0][1:]
    return f"{n} × {n}"


def report_b1(data, out: Path, md: list, summary: dict) -> None:
    counts = summary["b1"] = b1_counts(data)
    cases = [c for c in data["cases"] if "loss_db" in c]
    keys = sorted({c["key"] for c in cases}, key=lambda k: (k != "s8_nadir", k))
    only_d0 = counts["only_per_element_infeasible_list"]
    top = 1.12 * counts["largest_loss_db"]
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.0), sharey=True)
    for ax, sweep in zip(axes, ("user-user", "user-target"), strict=True):
        for key in keys:
            gammas = sorted({c["gamma_db"] for c in cases if c["key"] == key})
            for g, col in zip(gammas, ORDINAL[-len(gammas) :], strict=False):
                sel = sorted(
                    (c for c in cases if (c["sweep"], c["key"], c["gamma_db"]) == (sweep, key, g)),
                    key=lambda c: c["sep_bw"],
                )
                if not sel:
                    continue
                main = key == keys[0]
                ax.plot(
                    [c["sep_bw"] for c in sel],
                    [c["loss_db"] for c in sel],
                    color=col,
                    marker="o" if main else "x",
                    ls="-" if main else ":",
                    lw=2.0 if main else 1.2,
                    label=f"{g:g} dB, {_array(key)}",
                )
                for c in only_d0:
                    if (c["sweep"], c["key"], c["gamma_db"]) == (sweep, key, g):
                        ax.plot(c["sep_bw"], top, marker=r"$\uparrow$", ms=11, color=col, ls="none")
                        ax.annotate(
                            "D1 has no design",
                            (c["sep_bw"], top),
                            xytext=(7, 0),
                            textcoords="offset points",
                            fontsize=7.5,
                            va="center",
                        )
        ax.set_title(f"{sweep} separation")
        ax.set_xlabel("separation [half-power beamwidths]")
    axes[0].set_ylabel("loss of D1 against D0 [dB]")
    axes[1].legend(title="SINR target, array", fontsize=7.5, title_fontsize=7.5)
    fig.savefig(out / "fig_b1_loss.png")
    plt.close(fig)

    md.append("## B1 — per-element limit against total power (ideal amplifiers)\n")
    md.append("![loss](fig_b1_loss.png)\n")
    above = [c for c in cases if c["sep_bw"] >= 1.0]
    width = max(c["loss_db_max"] - c["loss_db_min"] for c in cases)
    w = counts["largest_loss_case"]
    md.append(
        f"- {counts['stored']} geometries and targets were solved. Both designs meet the target in "
        f"{counts['cases']}; neither does in {counts['both_infeasible']}; D0 meets it and D1 does "
        f"not in {counts['only_per_element_infeasible']}."
    )
    for c in only_d0:
        text = (
            f"- D0 only: {c['sweep']}, {c['key']}, {c['gamma_db']:g} dB, {c['sep_bw']:g} beamwidths"
        )
        if c.get("max_min_db") is not None:
            text += f" (largest common SINR of D1 found: {c['max_min_db']:.2f} dB)"
        if c.get("infeasible_certified"):
            text += " (infeasibility certified)"
        proven = c.get("infeasible_certified") or (
            c.get("max_min_db") is not None and c["max_min_db"] < c["gamma_db"]
        )
        text += ". The loss has no finite value there (arrow in the figure)"
        md.append(text + ("." if proven else ", unless the solver missed a design of D1."))
    md.append(
        f"- Among the {counts['cases']} cases that both designs can serve, the largest loss is "
        f"{counts['largest_loss_db']:.2f} dB ({w['sweep']}, {w['key']}, {w['gamma_db']:g} dB, "
        f"{w['sep_bw']:g} beamwidths)."
    )
    if above:
        m = max(above, key=lambda c: c["loss_db"])
        md.append(
            f"- At one beamwidth or more the largest loss among them is {m['loss_db']:.3f} dB."
        )
    md.append(
        f"- Every one of these losses is certified: the interval from the dual bounds is at most "
        f"{width:.1e} dB wide.\n"
    )
    outcome = {}
    for c in data["cases"]:
        outcome[(c["key"], c["sweep"], c["gamma_db"], c["sep_bw"])] = (
            _f(c["loss_db"], 3)
            if "loss_db" in c
            else "D0 only"
            if c["D0"]["feasible"]
            else "neither"
        )
    rows = []
    for key in keys:
        for sweep in ("user-user", "user-target"):
            for g in sorted({c["gamma_db"] for c in cases if c["key"] == key}):
                pick = [
                    outcome.get((key, sweep, g, s), "–") for s in (0.2, 0.4, 0.5, 0.6, 1.0, 1.6)
                ]
                rows.append([key, sweep, f"{g:g}"] + pick)
    head = ["scenario", "sweep", "target [dB]"]
    md.append(_table(head + ["0.2 bw", "0.4 bw", "0.5 bw", "0.6 bw", "1.0 bw", "1.6 bw"], rows))
    md.append(
        "\nLoss in dB. `D0 only`: the total-power design meets the target and the per-element design "
        "does not; `neither`: no design found; a dash: not computed.\n"
    )


# --------------------------------------------------------------------------- fronts

FRONT_DESIGNS = ("D1", "D1c", "D1g", "D2", "D3", "D4")


def _place_labels(fig, panels, min_gap_pt: float = 8.5) -> None:
    """Name each curve at its last point; labels that would overlap are pushed apart vertically.

    ``panels`` is a list of (axes, [(name, x, y), ...]). The figure is drawn before the positions
    are computed, so that shared axes and the layout have their final state.
    """
    fig.canvas.draw()
    to_pt = 72.0 / fig.dpi
    for ax, ends in panels:
        items = sorted(
            ((ax.transData.transform((x, y)), name, x, y) for name, x, y in ends),
            key=lambda it: it[0][1],
        )
        placed = []  # (x in points, y in points) of labels already set
        for xy_px, name, x, y in items:
            px, py = xy_px[0] * to_pt, xy_px[1] * to_pt
            target = py
            moved = True
            while moved:  # labels are visited bottom-up, so a conflict is resolved by moving up
                moved = False
                for qx, qy in placed:
                    if abs(qx - px) < 30.0 and abs(target - qy) < min_gap_pt - 1e-6:
                        target, moved = qy + min_gap_pt, True
            placed.append((px, target))
            ax.annotate(
                name,
                (x, y),
                xytext=(5, target - py),
                textcoords="offset points",
                fontsize=7.5,
                va="center",
                path_effects=[patheffects.withStroke(linewidth=2.5, foreground="white")],
            )


def _front_axes(ax, front, designs=FRONT_DESIGNS, suffix="", shaped=False):
    """Draw one front; returns the curve ends for :func:`_place_labels`."""
    limit = _aclr(front["spec"])
    ends = []
    for name in designs:
        st = STYLE[name]
        bound = name in BOUNDS
        if shaped and name in ("D1c", "D1g"):
            continue
        pts = _series(front, name if bound else name + suffix, shaped)
        if not pts:
            continue
        x, y = [p[0] for p in pts], [p[1] for p in pts]
        ax.plot(x, y, color=st["color"], ls=st["ls"])
        # an empty line carries the legend entry: line and marker together
        ax.plot([], [], color=st["color"], ls=st["ls"], marker=st["marker"], label=st["label"])
        if st["marker"]:
            hollow = [
                shaped
                and not bound
                and p[2] is not None
                and marked_hollow(p[3], p[2], limit, front.get("limits"))
                for p in pts
            ]
            for xi, yi, h, p in zip(x, y, hollow, pts, strict=True):
                if p[2] is None:  # the start of the front, not a stored point
                    continue
                ax.plot(
                    xi,
                    yi,
                    marker=st["marker"],
                    color=st["color"],
                    mfc="white" if h else st["color"],
                    mew=1.2,
                    ls="none",
                )
        ends.append((name, x[-1], y[-1]))
    ax.set_xlabel("minimum user rate [bit/s/Hz]")
    return ends


def cell_text(key: str) -> str:
    """Position of the cell of a reference case: its centre at nadir, or the elevation it is seen at."""
    return f"cell at {scenarios.REFERENCE[key][2]:g}° elevation" if "mid" in key else "nadir cell"


def _case_text(spec: dict) -> str:
    """Plain description of a case from its spec."""
    key = spec["key"]
    parts = [_array(key), cell_text(key)]
    if _is_ku(spec):
        parts[:0] = [f"Ku band, {_payload(spec).bandwidth_hz / 1e6:g} MHz"]
        parts.append(f"terminals: {scenarios.REFERENCE[key][1].name}")
    if "fixed" in key:
        parts.append("fixed terminals")
    parts.append("soft limiter" if spec.get("amp") == "soft" else f"Rapp s = {spec['p']:g}")
    parts.append(f"K = {spec.get('n_users', 4)}")
    if spec.get("obo") is not None:
        parts.append(f"reference back-off {spec['obo']:g} dB")
    if _aclr(spec) is None:
        parts.append("no emission limit")
    elif _aclr(spec) != _aclr({"key": key}) or _is_ku(spec):
        parts.append(f"leakage limit {_aclr(spec):g} dB")
    return ", ".join(parts)


def _title(fr) -> str:
    return f"{_case_text(fr['spec'])}\nfull-beam SNR {fr['meta']['full_beam_snr_db']:.1f} dB"


def _time_sharing(front: dict, name: str, shaped: bool = False):
    """Largest gain of time sharing over a front, as a dict; None without any point.

    Sharing time between two operating points gives the average of their rates and of their
    illuminations (in linear units), so the reachable region is the upper concave hull of the
    front. Two end points are added: rate zero with the illumination of the lowest-rate point
    (a sensing-only slot radiates at least that), and, for the symbol-rate designs, the largest
    common rate of the design with zero illumination (both conservative). The hull is compared
    with the front at the stored points only; ``gain_db`` is None if there are too few of them.
    """
    pts = _series(front, name, shaped, extend=False)
    if not pts:
        return None
    if len(pts) < MIN_HULL_POINTS:
        return {"points": len(pts), "gain_db": None, "rate": None}
    xs = [0.0] + [q[0] for q in pts]
    ys = [10.0 ** (pts[0][1] / 10.0)] + [10.0 ** (q[1] / 10.0) for q in pts]
    top = front.get("max_min_db", {}).get(name.split("@")[0])
    if top is not None and not shaped and "@" not in name:
        r_top = float(np.log2(1.0 + 10.0 ** (top / 10.0)))
        if r_top > xs[-1]:
            xs.append(r_top)
            ys.append(0.0)
    hull = []  # upper concave hull, left to right
    for x, y in zip(xs, ys, strict=True):
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) >= 0:
                hull.pop()
            else:
                break
        hull.append((x, y))
    hx, hy = [h[0] for h in hull], [h[1] for h in hull]
    best = (0.0, xs[1])
    for x, y in zip(xs[1 : len(pts) + 1], ys[1 : len(pts) + 1], strict=True):
        gain = float(_db(float(np.interp(x, hx, hy)) / y))
        if gain > best[0]:
            best = (gain, x)
    return {"points": len(pts), "gain_db": best[0], "rate": best[1]}


HOLLOW = (
    "A hollow marker is a point that misses its SINDR target or the error-vector magnitude rule of its case, "
    "or whose reported block reads short of the leakage ratio or the emission mask, by however little; the "
    "table of readings gives each shortfall and what removing it would cost. SINDR and error-vector "
    "magnitude are judged on the calibration measurement where the record has one, and otherwise on the "
    f"reported block, for the error-vector magnitude then with a tolerance of {EVM_TOL_DB:g} dB of error power. "
    "After pulse shaping, the illumination drawn is that of the reported block of the design the front takes "
    "at the target; the rate drawn is that of the reported block of the design made for the target, or of "
    "the design taken if that is lower. Panels at symbol rate draw the symbol-rate values of the same "
    "designs, with filled markers only. Where the front takes another design (see the list of such targets), the marker "
    "judges the design taken, not the one made for the target. A front that starts at the rate asked for at "
    "the lowest target without a stored point there starts without a marker."
)


def _front_figure(fronts, names, path: Path, md: list, tag: str, **kwargs) -> None:
    names = [n for n in names if n in fronts]
    if not names:
        return
    fig, axes = plt.subplots(
        1, len(names), figsize=(4.2 * len(names), 3.6), squeeze=False, layout="constrained"
    )
    panels = []
    for ax, name in zip(axes[0], names, strict=True):
        panels.append((ax, _front_axes(ax, fronts[name], **kwargs)))
        ax.set_title(_title(fronts[name]), fontsize=8)
    axes[0][0].set_ylabel("illumination $G_s$ [dB rel. $N^2 P_{sat}$]")
    axes[0][-1].legend(fontsize=7, loc="lower left")
    _place_labels(fig, panels)
    fig.savefig(path)
    plt.close(fig)
    md.append(f"![{tag}]({path.name})\n")


def _gs(rec, key="gs"):
    if not rec or not rec.get("feasible") or rec.get(key, 0) <= 0:
        return None
    return _db(_bound_gain(rec) if key == "gs" else rec[key])


def _cell(designs: dict, name: str) -> str:
    y = _gs(designs.get(name))
    return _mark(designs, name) if y is None else _f(y)


def _field(designs: dict, name: str, key: str, nd: int = 2) -> str:
    """A field of a feasible record as text; a dash otherwise."""
    rec = designs.get(name) or {}
    return _f(rec.get(key), nd) if rec.get("feasible") else "–"


def d2c_facts(front: dict) -> dict:
    """What the D2c search chose along one uncapped front and how the points came out."""
    aclr = _aclr(front["spec"])
    rows = [
        (p["gamma_db"], p["designs"]["D2c"])
        for p in front["points"]
        if p["designs"].get("D2c", {}).get("feasible")
    ]
    if not rows:
        return {"n": 0}
    hard = [r for _, r in rows if _at_edge(r).get("clip") and (r["clip_db"] or 0.0) <= 0.0]
    papr = [r["shaped"]["input_papr_db"] for r in hard]
    short = [emission_reading(r, aclr, front.get("limits"))["short"] for _, r in rows]
    miss = ["aclr" in s for s in short]
    diff = [r["shaped"]["min_sindr_db"] - g for g, r in rows]
    change = [
        abs(_db(r["shaped"]["gs_matched"]) - _db(r["selection"]["gs_matched"]))
        for _, r in rows
        if r.get("selection")
    ]
    return {
        "n": len(rows),
        "n_hardest": len(hard),
        "hardest_clip_db": min((r["clip_db"] for r in hard), default=None),
        "papr_hardest": [min(papr), max(papr)] if papr else None,
        "n_unclipped": sum(r["clip_db"] is None for _, r in rows),
        "n_margin_high": sum(_margin_edge(r) == "high" for _, r in rows),
        "n_margin_low": sum(_margin_edge(r) == "low" for _, r in rows),
        "n_drive_edge": sum(bool(_at_edge(r).get("drive")) for _, r in rows),
        "validation": d2c_validation([r for _, r in rows]),
        "n_leaky": sum(miss),
        "n_evm_missed": sum(_above_rule(r, front.get("limits")) for _, r in rows),
        "n_mask_missed": sum("mask" in s for s in short),
        "leaky_at_low_end": not any(miss[2:]),
        "worst_aclr": min(
            (v for _, r in rows if (v := r["shaped"].get("aclr_db")) is not None), default=None
        ),
        "n_sindr_missed": sum(v < -SLACK_DB - 1e-9 for v in diff),
        "worst_sindr_shortfall_db": max(0.0, -min(diff)),
        "largest_sindr_excess_db": max(0.0, max(diff)),
        "block_change_db": [min(change), max(change)] if change else None,
        "n_symbols": rows[0][1].get("n_symbols"),
    }


def permitted_power(front: dict) -> dict | None:
    """Output powers per element (dB rel. saturation) that the emission rules permit.

    ``symbol``: the design values, which assume that the envelope between the symbols is the one at
    the symbols. ``shaped``: mean output powers of the pulse-shaped signals at the same drives,
    from the stored drive limits if they carry them, otherwise from the points at which every
    element of D3 is at its drive limit and D4 has a point as well (D4 always is). Both ratios
    describe the same two signals at the same drives; the second is what a power meter shows.
    """
    if _aclr(front["spec"]) is None:
        return None
    lim = front.get("limits", {})
    rows = [
        (d["D3"], d["D4"])
        for d in (p["designs"] for p in front["points"])
        if d.get("D3", {}).get("feasible")
        and d.get("D4", {}).get("feasible")
        and d["D3"].get("at_drive_limit", 0.0) >= 0.999
    ]
    stored = bool(lim.get("p_out_gauss_shaped") and lim.get("p_out_ce_shaped"))
    if "ce_obo_db" not in lim or not (rows or (stored and "p_out_gauss" in lim)):
        return None
    gauss = _db(lim["p_out_gauss"]) if "p_out_gauss" in lim else -rows[0][0]["obo_db"]
    ce = -lim["ce_obo_db"]
    if stored:
        g, c = _db(lim["p_out_gauss_shaped"]), _db(lim["p_out_ce_shaped"])
        shaped = {"gauss_db": [g, g], "ce_db": [c, c], "ratio_db": [c - g, c - g]}
        source = "drive limits"
    else:
        g = [-a["shaped"]["obo_db"] for a, _ in rows]
        c = [-b["shaped"]["obo_db"] for _, b in rows]
        ratio = [y - x for x, y in zip(g, c, strict=True)]
        shaped = {k: [min(v), max(v)] for k, v in zip(("gauss_db", "ce_db"), (g, c), strict=True)}
        shaped["ratio_db"] = [min(ratio), max(ratio)]
        source = f"D3 and D4 at {len(rows)} points"
    return {
        "symbol": {"gauss_db": float(gauss), "ce_db": ce, "ratio_db": float(ce - gauss)},
        "shaped": {k: [float(x) for x in v] for k, v in shaped.items()},
        "source": source,
    }


def _span(pair, nd=2) -> str:
    lo, hi = (_f(v, nd) for v in pair)
    return lo if lo == hi else f"{lo} to {hi}"


def coverage(front: dict, design: str) -> dict | None:
    """SINDR range above the last point of ``design`` in which its bound still has a design.

    The comparison of a design with its bound at equal rate says nothing about this range. The
    top of the range is the max-min SINDR of the bound if it is stored, otherwise the
    largest stored target at which the bound is feasible (the range is then at least that long).
    """
    bound = BOUND_OF[design]
    last = [
        max(
            (p["gamma_db"] for p in front["points"] if p["designs"].get(n, {}).get("feasible")),
            default=None,
        )
        for n in (design, bound)
    ]
    mm = front.get("max_min_db", {})
    if last[0] is None or last[1] is None:
        return None
    top = mm.get(bound)
    return {
        "bound": bound,
        "last_point_db": last[0],
        "own_max_min_db": mm.get(design),
        "bound_last_point_db": last[1],
        "bound_max_min_db": top,
        "uncovered_from_db": last[0],
        "uncovered_to_db": max(last[1], top if top is not None else last[1]),
        "to_is_max_min": top is not None,
    }


def _shaped_of(designs: dict, name: str):
    rec = designs.get(name, {})
    return rec.get("shaped") if rec.get("feasible") else None


def _above_aim_text(fr: dict) -> str:
    """Says where D2 exceeds the SINDR aim of its calibration at symbol rate; empty if nowhere."""
    recs = [p["designs"].get("D2") or {} for p in fr["points"]]
    recs = [r for r in recs if r.get("feasible") and r.get("calibration")]
    over = [r["min_sindr_db"] - r["calibration"]["sindr_aim_db"] for r in recs]
    above = [v for v in over if v > study.SINDR_WINDOW_DB]
    if not above:
        return ""
    return (
        f". D2 is not at its aim everywhere: at {len(above)} of {len(recs)} points its own symbol-rate SINDR "
        f"lies more than {study.SINDR_WINDOW_DB:g} dB above it, by up to {_up(max(above), 1)} dB, because only "
        "its back-off and its margin lower the error-vector magnitude. Its own SINDR decides the rate at "
        "which the symbol-rate fronts draw it, so such a D2 is not to be compared with the bounds of the same row"
    )


def _front_tables(name: str, fr: dict, md: list) -> None:
    lim = fr.get("limits", {})
    aclr = _aclr(fr["spec"])
    md.append(f"### {name}: {_case_text(fr['spec'])}\n")
    mm = fr["max_min_db"]
    md.append(
        f"{fr['meta']['payload']}, {fr['meta']['terminal']}, elevation "
        f"{fr['meta']['elevation_deg']:g} degrees, K = {fr['meta']['k']}, full-beam SNR "
        f"{fr['meta']['full_beam_snr_db']:.1f} dB. Limits: {lim.get('label', '?')} "
        f"(Gaussian drive at most {lim.get('gauss_drive_db', float('nan')):.2f} dB, constant "
        f"envelope at {lim.get('ce_obo_db', float('nan')):.2f} dB output back-off, symbol-rate "
        "design value). Largest common SINDR without sensing [dB]: "
        + ", ".join(f"{k} {v:.2f}" for k, v in mm.items() if isinstance(v, (int, float)))
        + ".\n"
    )
    rows = []
    for p in fr["points"]:
        d = p["designs"]
        row = [f"{p['gamma_db']:.2f}"]
        row += [_cell(d, n) for n in ("D0", "D1", "D1c", "D1g", "D2", "D3", "D4")]
        row += [_field(d, "D2", "mean_drive_db"), _field(d, "D3", "mean_drive_db")]
        row += [_field(d, n, "dc_load") for n in ("D2", "D3", "D4")]
        rows.append(row)
    calibrated = _has_calibration({name: fr})
    md.append(
        "Symbol-rate model (the one the designs are made with); G_s in dB"
        + (
            ". The bounds are at the target; D2, D3 and D4 are at the SINDR aim of their calibration, which "
            "can lie below the target (D2, D3) or above it (D4)" + _above_aim_text(fr)
            if calibrated
            else ""
        )
        + ":\n"
    )
    head = ["target [dB]", "D0", "D1", "D1c", "D1g", "D2", "D3", "D4"]
    head += ["D2 drive [dB]", "D3 drive [dB]", "D2 DC", "D3 DC", "D4 DC"]
    md.append(_table(head, rows))
    md.append("")
    rows = []
    for p in fr["points"]:
        d, row = p["designs"], [f"{p['gamma_db']:.2f}"]
        for n in ("D2", "D3", "D2c", "D4"):
            s = _shaped_of(d, n)
            if s is None:
                row += [_mark(d, n), "–", "–", "–"]
                continue
            missed = n == "D2c" and _d2c_misses(d[n], p["gamma_db"], aclr, p.get("limits"))
            row += [
                _f(s["min_sindr_db"]) + (" \\*" if missed else ""),
                _f(_db(s["gs_matched"])),
                _f(s.get("aclr_db"), 1),
                _f(s["dc_load"]),
            ]
        rows.append(row)
    head = ["target [dB]"]
    for n in ("D2", "D3", "D2c", "D4"):
        head += [f"{n} SINDR [dB]", f"{n} G_s in-band [dB]", f"{n} ACLR [dB]", f"{n} DC"]
    md.append(
        "After pulse shaping (D2, D3, D4: the same transmit signals; D2c: its own; `*`: the D2c point "
        "misses its target or an emission rule on the reporting block, see Search health):\n"
    )
    md.append(_table(head, rows))
    md.append("")
    _calibration_table(fr, md)
    _quality_table(fr, md)
    _sensing_and_dc_table(fr, md)
    if any("D2c" in p["designs"] for p in fr["points"]):
        rows, n_cap = [], 0
        for p in fr["points"]:
            r = p["designs"].get("D2c", {})
            if r.get("feasible"):
                clip = "none" if r["clip_db"] is None else f"{r['clip_db']:g}"
                edges, at_cap = _range_ends(r), _at_overdrive_cap(r)
                n_cap += at_cap
                rows.append(
                    [
                        f"{p['gamma_db']:.2f}",
                        f"{r['design_margin_db']:g}",
                        clip,
                        _f(r["mean_drive_db"], 3) + " (cap)" * at_cap,
                        ", ".join(edges) or "none",
                        _f(r["shaped"]["input_papr_db"]),
                        _f(r["shaped"]["obo_db"]),
                        "; ".join(_d2c_misses(r, p["gamma_db"], aclr, p.get("limits")))
                        or "nothing",
                    ]
                )
        md.append(
            "Operating points chosen for D2c"
            + (
                ". `(cap)`: the mean drive is at the overdrive cap of all designs, which is not counted as an "
                "end of a search range here and in Search health"
                if n_cap
                else ""
            )
            + ":\n"
        )
        head = ["target [dB]", "design margin [dB]", "clip level [dB rel. rms]", "mean drive [dB]"]
        head += ["at an end of its range", "input PAPR [dB]", "output back-off [dB]"]
        head += ["missed on the reporting block"]
        md.append(_table(head, rows))
        md.append("")
    for cap in fr["spec"].get("caps") or ():
        _cap_table(fr, cap, aclr, md)


def _has_calibration(fronts: dict, limits=None) -> bool:
    """Whether some stored record of D2, D3 or D4 carries a calibration measurement."""
    return any(rec.get("calibration") for *_, rec in _calibrated_records(fronts, limits))


def _worst_block(rec: dict) -> tuple[float, float] | None:
    """Smallest SINDR (dB) and largest error-vector magnitude of the blocks of a D4, each alone."""
    sindr, evm = rec.get("block_sindr_measured_db"), rec.get("block_evm_measured")
    return (min(sindr), max(evm)) if rec.get("feasible") and sindr and evm else None


def _calibration_table(fr: dict, md: list, tag: str = "") -> None:
    """Measured values that decide whether D2, D3 and D4 comply, along one front."""
    if not _has_calibration({"": fr}):
        return
    names = [n + tag for n in CALIBRATED]
    rule, rows = _evm_rule(fr.get("limits")), []
    for p in fr["points"]:
        row = [f"{p['gamma_db']:.2f}"]
        for n in names:
            rec = p["designs"].get(n) or {}
            cal = rec.get("calibration") or {}
            if rec.get("feasible") and rec.get("shaped"):
                seen = judged(rec)
                row += [_f(seen["sindr_db"])] + ([_f(100.0 * seen["evm"], 1)] if rule else [])
            else:
                row += [_mark(p["designs"], n)] + (["–"] if rule else [])
            row.append(cal.get("designs", "–"))
        d4 = p["designs"].get("D4" + tag) or {}
        factor, worst = d4.get("amplitude_factor"), _worst_block(d4)
        row.append("–" if factor is None else f"{factor:g}")
        row.append("–" if worst is None else _f(worst[0]))
        rows.append(row + ([] if not rule else ["–" if worst is None else _f(100.0 * worst[1], 1)]))
    md.append(
        "Calibration measurement of D2, D3 and D4 after pulse shaping, which decides whether a point complies"
        + (f" (error-vector magnitude at most {100 * rule:g} %)" if rule else "")
        + ", the number of designs made for it and the amplitude factor of D4. The values of D4 are measured "
        "over all its blocks together; the last columns give the worst value of a block measured alone, for "
        "information, which can miss the target or the rule:\n"
    )
    head = ["target [dB]"]
    for n in names:
        head += [f"{n} SINDR [dB]"] + ([f"{n} EVM [%]"] if rule else []) + [f"{n} designs"]
    head += [f"D4{tag} amplitude", f"D4{tag} SINDR, worst block [dB]"]
    md.append(_table(head + ([f"D4{tag} EVM, worst block [%]"] if rule else []), rows))
    md.append("")


def _quality_table(fr: dict, md: list) -> None:
    """Error-vector magnitude and mask margin of every design at its operating points."""
    designs, rows, stored = ("D2", "D3", "D2c", "D4"), [], False
    for p in fr["points"]:
        row = [f"{p['gamma_db']:.2f}"]
        for n in designs:
            sh = _shaped_of(p["designs"], n) or {}
            evm = sh.get("evm_max")
            stored |= evm is not None
            row += [
                "–" if evm is None else _f(100.0 * evm, 1),
                _f(sh.get("mask_margin_db"), 1),
            ]
        rows.append(row)
    if not stored:
        return
    evm_rule = _evm_rule(fr.get("limits"))
    md.append(
        "Largest error-vector magnitude over the users (what the transmitter adds that is no linear "
        "function of its symbol streams, without receiver noise) and margin to the emission mask, after "
        f"pulse shaping. {D4_EVM_NOTE} The "
        + (
            f"error-vector magnitude is a rule of this case (at most {100 * evm_rule:g} %)"
            if evm_rule
            else "error-vector magnitude is reported only; it is no rule of this case"
        )
        + (
            ". These are values of the reported block, for information; the calibration measurement above "
            "decides for D2, D3 and D4"
            if evm_rule and _has_calibration({"": fr})
            else ""
        )
        + ". Mask margins of these short blocks read low:\n"
    )
    head = ["target [dB]"]
    for n in designs:
        head += [f"{n} EVM [%]", f"{n} mask margin [dB]"]
    md.append(_table(head, rows))
    md.append("")


def _sensing_and_dc_table(fr: dict, md: list) -> None:
    """Sensing streams, illumination without the distortion part, and the two DC laws."""
    rows, shares, parts = [], {}, []
    for p in fr["points"]:
        d, row = p["designs"], [f"{p['gamma_db']:.2f}"]
        for n in ("D1c", "D1g", "D2", "D3"):
            rec = d.get(n) or {}
            share = rec.get("sensing_power_share") if rec.get("feasible") else None
            if share is not None:
                shares.setdefault(n, []).append(100.0 * share)
            row.append("–" if share is None else _f(100.0 * share, 1))
        for n in ("D2", "D3"):
            total, linear = _gs(d.get(n)), _gs(d.get(n), "gs_linear_part")
            if total is not None and linear is not None:
                parts.append(total - linear)
            row += [_f(total), _f(linear)]
        for n in ("D2", "D3", "D4"):
            row.append(f"{_field(d, n, 'dc_load', 3)} / {_field(d, n, 'dc_load_rms', 3)}")
        s = _shaped_of(d, "D2c")
        row.append("–" if s is None else f"{s['dc_load']:.3f} / {_f(s.get('dc_load_rms'), 3)}")
        rows.append(row)
    text = (
        "Sensing streams (share of the transmit power in %), illumination with and without the "
        "distortion part (D2 and D3 only: D4 is not split into a linear part and distortion), and the "
        "DC load under the envelope law / under the mean-power law (symbol rate; D2c after shaping). "
    )
    if shares:
        text += "Largest share of the sensing streams: "
        text += ", ".join(f"{n} {_f(max(v), 1)} %" for n, v in shares.items()) + ". "
    absent = [n for n in ("D2", "D3") if n not in shares]
    if absent:
        text += f"The share is not stored for {' and '.join(absent)}. "
    if parts:
        text += (
            f"The distortion part adds {_span((min(parts), max(parts)))} dB to the illumination."
        )
    md.append(text.strip() + "\n")
    head = ["target [dB]"] + [f"{n} sensing [%]" for n in ("D1c", "D1g", "D2", "D3")]
    for n in ("D2", "D3"):
        head += [f"{n} G_s total [dB]", f"{n} G_s linear part [dB]"]
    head += [f"{n} DC envelope / rms" for n in ("D2", "D3", "D4", "D2c")]
    md.append(_table(head, rows))
    md.append("")


def _cap_table(fr: dict, cap: float, aclr, md: list) -> None:
    tag = f"@dc{cap:.2f}"
    rows, n_missing, n_plain, reasons = [], 0, 0, set()
    for p in fr["points"]:
        d, g = p["designs"], p["gamma_db"]
        names = [n + tag for n in ("D2", "D3", "D4")]
        row = [f"{g:.2f}"] + [_cell(d, n) for n in names]
        row += [_field(d, n, "dc_load") for n in names]
        for n in (*names, "D2c" + tag):
            s = _shaped_of(d, n)
            row += (
                [_mark(d, n) if n.startswith("D2c") else "–", "–", "–"]
                if s is None
                else [_f(s["min_sindr_db"]), _f(_db(s["gs_matched"])), _f(s["dc_load"], 3)]
            )
        rows.append(row)
        c = d.get("D2c" + tag)
        if c is not None and not c.get("feasible"):
            n_missing += 1
            reasons.add(c.get("reason", "no reason stored"))
            s = _shaped_of(d, "D2" + tag)
            n_plain += bool(
                s
                and _measured_admissible(d["D2" + tag], g, aclr, p.get("limits"))
                and s["dc_load"] <= cap
            )
    md.append(
        f"DC load at most {cap:g} of all elements at saturation; G_s in dB. The columns up to `D4 DC` are "
        "symbol-rate values, the columns marked `shaped` are measured after pulse shaping. The cap "
        "is applied at symbol rate for D2, D3 and D4, so the loads after shaping are not equal; "
        f"for D2c it is applied to the measured load. The upper bounds ignore the cap: `{NOT_FOUND}` says "
        "here that the bound without a cap leaves the point open, and the cap itself may exclude it:\n"
    )
    head = ["target [dB]", "D2", "D3", "D4", "D2 DC", "D3 DC", "D4 DC"]
    for n in ("D2", "D3", "D4", "D2c"):
        head += [f"{n} shaped SINDR [dB]", f"{n} shaped in-band [dB]", f"{n} shaped DC"]
    md.append(_table(head, rows))
    md.append("")
    if n_missing:
        text = (
            f"The D2c search found no point at {n_missing} of {len(rows)} targets under this cap "
            f"(stored reason: {'; '.join(sorted(reasons))}). This is a statement about the search."
        )
        if n_plain:
            text += (
                f" At {n_plain} of these targets the unclipped D2 signal under the same cap meets the "
                "target, the emission rules and the cap as measured, so a D2c point exists there."
            )
        md.append(text + "\n")
    _calibration_table(fr, md, tag)


GAP_ROWS = (  # (label and key, a, b, after shaping, kind)
    ("D3 - D2", "D3", "D2", False, "gap"),
    ("D4 - D3", "D4", "D3", False, "gap"),
    ("D1g - D2", "D1g", "D2", False, "gap"),
    ("D1g - D3", "D1g", "D3", False, "gap"),
    ("D1c - D3", "D1c", "D3", False, "gap"),
    ("D1c - D4", "D1c", "D4", False, "gap"),
    ("D4 - D3, shaped", "D4", "D3", True, "gap"),
    ("D2c - D3, shaped", "D2c", "D3", True, "gap"),
    ("D4 - D2c, shaped", "D4", "D2c", True, "gap"),
    ("D1 - D4, shaped", "D1", "D4", True, "gap"),
    ("D4 - D3 per unit DC power, shaped", "D4", "D3", True, "per_dc"),
    ("D4 - D3 resized, noise-limited, shaped", "D4", "D3", True, "resized"),
    ("D4 - D2c per unit DC power, shaped", "D4", "D2c", True, "per_dc"),
    ("D4 - D2c resized, noise-limited, shaped", "D4", "D2c", True, "resized"),
)
CAP_PAIRS = (("D4", "D3"), ("D3", "D2"), ("D2c", "D3"), ("D4", "D2c"))


def front_gaps(fr: dict) -> dict:
    """All differences of one front by label (None where a design is missing)."""
    out = {}
    for label, a, b, shaped, kind in GAP_ROWS:
        if kind == "resized":
            out[label] = _resized_gap(fr, a, b)
        else:
            out[label] = _gap(fr, a, b, shaped, kind == "per_dc")
    for cap in fr["spec"].get("caps") or ():
        tag = f"@dc{cap:.2f}"
        for a, b in CAP_PAIRS:
            label = f"{a} - {b} at DC {cap:g}"
            if "D2c" not in (a, b):
                out[label] = _gap(fr, a + tag, b + tag)
            out[label + ", shaped"] = _gap(fr, a + tag, b + tag, True)
    return out


def _last_text(last: dict | None) -> str:
    if last is None:
        return "–"
    side = last["side"] + " " if last["side"] else ""
    return f"{side}{_f(last['value'])} (at {last['rate']:.2f})"


def evm_bound_cases(fronts: dict) -> list[str]:
    """Cases in which the error-vector magnitude rule shaped a stored design or left it out."""
    return [
        n
        for n, fr in fronts.items()
        if any(_evm_binds(rec) for p in fr["points"] for rec in p["designs"].values())
    ]


def _bounds_note(names) -> str:
    """Sentence on the bounds where the error-vector magnitude rule binds; empty without a case."""
    if not names:
        return ""
    return (
        "The bounds D1c and D1g do not know the error-vector magnitude rule. That rule binds in "
        + ", ".join(f"`{n}`" for n in names)
        + "; every gap of D2, D3 or D4 to D1c or D1g there contains the cost of the rule and is no "
        "measure of what a better design could gain."
    )


ONE_START = 0.02  # bit/s/Hz; first rates closer than this are read as one rate
COMMON_RANGE = (
    "Every row has its own common range, that of its two designs at its level. It starts at the "
    "lowest common rate, the larger of the first rates of the two fronts (`from rate`). It ends at the "
    "last stored point of the longer front that does not lie beyond the last stored point of the "
    "shorter one (`to rate`); at the highest target for which both designs have a point, the smaller of "
    "their two rates counts as such a point too, and the larger of these rates is taken. `low`, `middle` "
    "and `end` are the values at the start, at the mean of start and end, and at the end of this "
    "range. The end, and with it the middle, depends on the pair: `middle` and `end` values of "
    "different rows are in general at different rates and need not add up. The end follows "
    "from the sampled targets, not from what the designs can reach at best, so `end` values of "
    "different cases are not comparable."
)


def _start_text(found: dict) -> str:
    """How far the first rates of the rows of one case lie apart (``found``: the gaps per case)."""
    starts = [[g["from_rate"] for g in gaps.values() if g] for gaps in found.values()]
    spread = max((max(s) - min(s) for s in starts if s), default=None)
    if spread is None:
        return ""
    text = f"The first rates of the rows of one case differ by at most {_up(spread, 3)} bit/s/Hz"
    if spread <= ONE_START:
        text += ", so the `low` values of one case and level can be compared with each other"
    return text + "."


def _report_gaps(fronts: dict, md: list, summary: dict) -> None:
    md.append("### Differences in illumination at equal minimum rate\n")
    md.append(
        "Linear interpolation of each front in (rate, dB). " + COMMON_RANGE + " `largest` and "
        "`smallest` are taken over the whole common range (2001 rates and all stored rates), with "
        "the rate where they occur; a statement that two fronts lie within some distance refers to "
        "these. Between the samples a front that bends down lies above its chord. The last column is the "
        "difference at the last stored point of the shorter front, which can lie beyond the common "
        "range and is not part of `largest` and `smallest`. The longer front is on a chord there: `at least` "
        "and `at most` hold if it bends down between its two points.\n"
    )
    found = {name: front_gaps(fr) for name, fr in fronts.items()}
    note = _start_text(found)
    if note:
        md.append(note + "\n")
    md.append(
        "Level: `symbol rate` rows compare the design values at the designs' own symbol-rate rates, which "
        "differ from the target where a design was calibrated; `shaped` rows use the "
        "achieved rate and the in-band illumination after pulse shaping. Rows `at DC x` compare designs "
        "whose DC load is capped at `x` on amplifiers of fixed size (at symbol rate for D2, D3 and D4, on "
        "the measured signal for D2c).\n"
    )
    md.append(
        "`per unit DC power` rows divide the illumination by the DC load at equal rate. This is not a "
        "comparison of designs with resized amplifiers: a smaller amplifier also lowers the SINDR of the "
        "users, which this quotient ignores. `resized, noise-limited` rows estimate that comparison: the "
        "saturation power of the first design is scaled so that both draw the same DC power, its SINDR "
        "is scaled by the same factor (right if receiver noise dominates), the rate is computed again "
        "and the fronts are compared at equal rate. A dash means that no stored point of the resized design "
        "reaches the rate; the last rate it does reach follows in brackets. For links limited neither by noise nor by interference the true value lies "
        "between the two rows; it was not computed.\n"
    )
    summary["evm_binds_in"] = evm_bound_cases(fronts)
    note = _bounds_note(summary["evm_binds_in"])
    if note:
        md.append(note + "\n")
    if any(_evm_rule(fr.get("limits")) for fr in fronts.values()):
        md.append(
            f"The rows with D4 compare designs under the same rule for different quantities. {D4_EVM_NOTE}\n"
        )
    note = _resolution_note(summary, equal_target=False)
    if note and any(_shaped_of(p["designs"], "D2c") for f in fronts.values() for p in f["points"]):
        note += " " + _d2c_resolution_note()
    if note:
        md.append(note + "\n")
    rows = []
    summary["gaps"] = {}
    for name, fr in fronts.items():
        gaps = found[name]
        summary["gaps"][name] = {"max_min_db": fr["max_min_db"]} | gaps
        for label, g in gaps.items():
            if g:
                text = label.removesuffix(", shaped")
                level = "shaped" if label.endswith(", shaped") else "symbol rate"
                rows.append(
                    [name, text, level, _f(g["from_rate"]), _f(g["to_rate"])]
                    + [_f(g["low"]), _f(g["middle"])]
                    + [
                        _f(g["high"])
                        if g["high"] is not None
                        else f"– (to {g['reached_rate']:.2f})"
                    ]
                    + [f"{_f(g['max'])} (at {g['max_at']:.2f})"]
                    + [f"{_f(g['min'])} (at {g['min_at']:.2f})", _last_text(g.get("last"))]
                )
    head = ["case", "difference", "level", "from rate", "to rate", "low [dB]", "middle [dB]"]
    md.append(_table([*head, "end [dB]", "largest [dB]", "smallest [dB]", "last point [dB]"], rows))
    md.append("")
    block = {}
    for n, f in summary["d2c"].items():
        if f.get("block_change_db"):
            block.setdefault(case_group(fronts[n]["spec"]), []).append(f["block_change_db"])
    if block:
        span = {g: [min(v[0] for v in x), max(v[1] for v in x)] for g, x in block.items()}
        summary["d2c_block_change_db_by_group"] = span
        if LIMITED in span:
            summary["d2c_block_change_db_max"] = span[LIMITED][1]
        md.append(
            "Resolution of the D2c rows: between the block a D2c point was chosen on and the block it is "
            "reported from, its in-band illumination changes by "
            + "; ".join(f"{_span(v)} dB ({g})" for g, v in span.items())
            + ". Part of this is the selection. Differences to D2c smaller than the upper value of the group "
            "are not resolved by these data.\n"
        )


def _report_coverage(fronts: dict, md: list, summary: dict) -> None:
    summary["coverage"] = {n: {} for n in fronts}
    rows = []
    for name, fr in fronts.items():
        for design in ("D2", "D3", "D4"):
            c = summary["coverage"][name][design] = coverage(fr, design)
            if c is None or c["uncovered_to_db"] <= c["uncovered_from_db"]:
                continue
            top = f"{c['uncovered_to_db']:.2f}"
            rows.append(
                [name, design, c["bound"], _f(c["last_point_db"]), _f(c["own_max_min_db"])]
                + [_f(c["bound_last_point_db"]), _f(c["bound_max_min_db"])]
                + [
                    f"{c['uncovered_from_db']:.2f} to "
                    + ("" if c["to_is_max_min"] else "at least ")
                    + top
                ]
            )
    if not rows:
        return
    md.append("### Targets above the last point of a design\n")
    md.append(
        "The differences between a design and its bound cover the common rates only. Above the last stored "
        "point of a design its bound may still have designs, so the bound does not exclude that a better "
        "design of the same signal family extends the rate range. The last column is the SINDR range the "
        "comparison does not cover; it ends at the largest common SINDR of the bound without sensing "
        "if that is stored and otherwise at the last stored target at which the bound is feasible.\n"
    )
    head = ["case", "design", "bound", "last point [dB]", "own max-min [dB]"]
    head += ["last target of the bound [dB]", "max-min of the bound [dB]", "not covered [dB]"]
    note = _bounds_note([n for n in evm_bound_cases(fronts) if any(row[0] == n for row in rows)])
    if note:
        md.append(note + "\n")
    md.append(_table(head, rows))
    md.append("")


def _report_power(fronts: dict, md: list, summary: dict) -> None:
    summary["permitted_power"] = {}
    rows = []
    for name, fr in fronts.items():
        pp = permitted_power(fr)
        if pp is None:
            continue
        summary["permitted_power"][name] = pp
        a, b = pp["symbol"], pp["shaped"]
        rows.append(
            [name, _f(a["gauss_db"]), _f(a["ce_db"]), _f(a["ratio_db"])]
            + [_span(b["gauss_db"]), _span(b["ce_db"]), _span(b["ratio_db"]), pp["source"]]
        )
    if not rows:
        return
    md.append("### Output power that the emission rules permit\n")
    md.append(
        "Mean output power per element in dB relative to saturation, for a Gaussian signal and for a "
        "signal of constant envelope at the symbol instants, both at the largest drive that meets the "
        "leakage ratio and the emission mask of the case; a limit on the error-vector magnitude acts on the "
        "designs and not on these two signals. The symbol-rate columns are design values: they take the envelope of the second signal as "
        "constant at all times, and the bounds D1c and D1g use them. The pulse-shaped columns are the mean "
        "output powers of the signals whose leakage was measured; their ratio is what a power meter "
        "would show. The two ratios belong to the same signals at the same drives, so their difference is "
        "a difference in accounting.\n"
    )
    head = [
        "case",
        "Gaussian, symbol rate",
        "constant envelope, symbol rate",
        "ratio, design value",
    ]
    head += [
        "Gaussian, pulse shaped",
        "constant envelope, pulse shaped",
        "ratio, pulse shaped",
        "from",
    ]
    md.append(_table(head, rows))
    md.append("")


BINDING = {
    "aclr": "leakage ratio",
    "mask": "emission mask",
    "evm": "error-vector magnitude",
    "drive cap": "overdrive cap",
    "none": "none",
}
SIGNALS = (("gaussian", "Gaussian (D2, D3)"), ("ce", "constant envelope (D4)"))


def evm_facts(fronts: dict, limits=None) -> dict:
    """What the error-vector magnitude rule did to D2, D3 and D4, per case and record name.

    ``rule`` (ratio); ``targets`` with a record; ``found`` of them with a design; ``binding``: the
    rule and not the drive caps shaped the stored design, None if the records do not say;
    ``stopped``: the targets (dB) without a design because of the rule; ``largest_measured``: the
    largest pulse-shaped value (ratio) of the reported blocks, ``largest_calibrated`` that of the
    calibration measurements, by which the records are judged (None if not stored). Cases without the rule are left out. The limit
    sweep is one case, ``"limit sweep"``.
    """
    out = {}
    for case, group, _, p, _ in _stored_points(fronts, limits):
        for name, rec in p["designs"].items():
            if name.split("@")[0] not in ("D2", "D3", "D4"):
                continue
            block = rec.get("evm") or {}
            rule = block.get("rule", _evm_rule(p["limits"]))
            if rule is None:
                continue
            per_case = out.setdefault(case if case in fronts else group, {})
            e = per_case.setdefault(
                name,
                {"rule": rule, "targets": 0, "found": 0, "binding": None, "stopped": []}
                | {"largest_measured": None, "largest_calibrated": None},
            )
            e["targets"] += 1
            if _stopped_by_evm(rec):
                e["stopped"].append(p["gamma_db"])
            if not rec.get("feasible"):
                continue
            e["found"] += 1
            if "binding" in block:
                e["binding"] = (e["binding"] or 0) + bool(block["binding"])
            seen = (rec.get("shaped") or {}).get("evm_max")
            if seen is not None:
                e["largest_measured"] = max(e["largest_measured"] or 0.0, seen)
            seen = block.get("calibration_measured")
            if seen is not None:
                e["largest_calibrated"] = max(e["largest_calibrated"] or 0.0, seen)
    return out


def _report_evm_binding(fronts: dict, limits, md: list, summary: dict) -> None:
    """How often the error-vector magnitude rule binds for each design, from the stored records."""
    facts = summary["evm_rule"] = evm_facts(fronts, limits)
    if not facts:
        return
    rows = []
    for case, designs in facts.items():
        for name, e in designs.items():
            binding = "not stored" if e["binding"] is None else f"{e['binding']} of {e['found']}"
            stopped = ", ".join(f"{g:.2f}" for g in sorted(e["stopped"])) or "none"
            seen = [e["largest_calibrated"], e["largest_measured"]]
            rows.append(
                [case, name, _f(100.0 * e["rule"], 1), e["targets"], e["found"], binding]
                + [len(e["stopped"]), stopped]
                + ["–" if v is None else _f(100.0 * v, 1) for v in seen]
            )
    total = sum(len(e["stopped"]) for d in facts.values() for e in d.values())
    md.append(
        "The error-vector magnitude is a rule for the signal of every user, not for the test signals: a "
        "design is made without it first, and again under a limit on the model's value if the pulse-shaped "
        "signal exceeds it. The next table says, per case and design, at how many of the found points the "
        f"rule binds, and at which targets {BUDGET_TEXT} because of it (stored reason `{EVM_REASON}`, "
        f"`{NOT_ALLOWED}` in the tables; {total} records in all). `@dc` marks the designs under a DC cap. "
        "The largest common SINDR of a case is computed without the rule, so targets close to it can be "
        f"out of reach of the rule. {D4_EVM_NOTE}\n"
    )
    head = ["case", "design", "rule [%]", "targets", "points found", "rule binds at"]
    head += ["targets without a design because of the rule", "which [dB]"]
    head += ["largest calibration value [%]"]
    md.append(_table([*head, "largest value of the reported blocks [%]"], rows))
    md.append("")


def _report_binding(fronts: dict, md: list, summary: dict, limits=None) -> None:
    """Which emission rule stops each test signal, from the limits stored with the fronts, and how
    often the error-vector magnitude rule binds for the designs."""
    summary["binding"], rows = {}, []
    for name, fr in fronts.items():
        lim = fr.get("limits") or {}
        if not lim.get("signals"):
            continue
        summary["binding"][name] = {"label": lim["label"]} | lim["signals"]
        for kind, text in SIGNALS:
            s = lim["signals"][kind]
            rows.append(
                [name, lim["label"], text, BINDING[s["binding"]], _f(s["drive_db"])]
                + [_f(100.0 * s["evm"], 1), _f(s.get("mask_margin_db"))]
                + [_f(s.get("aclr_db"))]
            )
    if rows or evm_facts(fronts, limits):
        md.append("### Which rule binds\n")
    if rows:
        md.append(
            "The drive caps come from two single-element test signals. For each case and signal: the rule "
            "that stops the drive, the largest permitted mean drive relative to the saturation input power, "
            "and the error-vector magnitude, the margin to the emission mask and the leakage ratio measured "
            "at that drive, whether or not they are a rule of the case. The error-vector magnitude is a "
            "diagnostic here: it does not limit the drive of these signals. The clipped design D2c has no test "
            "signal: its own waveform is checked against the same rules.\n"
        )
        head = ["case", "rules", "signal", "binding rule", "drive [dB]", "EVM [%]"]
        md.append(_table([*head, "mask margin [dB]", "leakage ratio [dB]"], rows))
        md.append("")
    _report_evm_binding(fronts, limits, md, summary)


SENSITIVITY_BASE = "s8_nadir_p2_k4"  # the case whose saturation power the sensitivity cases change


def _report_sensitivity(fronts: dict, md: list, summary: dict) -> None:
    """The main case at other reference back-offs, i.e. with other saturation powers."""
    names = [n for n in fronts if n == SENSITIVITY_BASE or n in _cases_of(fronts, SENSITIVITY)]
    names = [n for n in names if fronts[n]["meta"].get("reference_point")]
    names.sort(key=lambda n: fronts[n]["meta"]["reference_obo_db"])
    if len(names) < 2 or SENSITIVITY_BASE not in names:
        return
    p_ref = fronts[SENSITIVITY_BASE]["meta"]["p_sat_w"]
    out = summary["sensitivity"] = {}
    rows = []
    for n in names:
        meta, ref = fronts[n]["meta"], fronts[n]["meta"]["reference_point"]
        gaps = front_gaps(fronts[n])
        cells = []
        for label in ("D3 - D2", "D4 - D3, shaped", "D4 - D2c, shaped"):
            g = gaps[label]
            cells += [_f(g[k]) if g else "–" for k in ("low", "middle")]
        rows.append(
            [
                n,
                f"{meta['reference_obo_db']:g}",
                _f(meta["p_sat_w"]),
                _f(meta["full_beam_snr_db"], 1),
            ]
            + [_f(ref["permitted_obo_gauss_db"]), _f(ref["shortfall_db"]), *cells]
        )
        out[n] = {"p_sat_w": meta["p_sat_w"], "reference_point": ref}
    md.append("### Sensitivity to the saturation power\n")
    md.append(
        "The saturation power is not sourced: it follows from the assumption that the 3GPP EIRP is "
        "radiated at a reference back-off below saturation. The main case is repeated with other reference "
        "back-offs. Only the saturation power changes, and with it the signal-to-noise ratio of the users; "
        "the drive limits do not. The permitted back-off is what the emission rules ask of a Gaussian "
        "signal (design value). Differences in illumination are at equal minimum rate, at the lowest "
        "common rate and in the middle of the common range of the pair in the case, as defined with the "
        "table of differences; these rates differ between the cases and between the pairs.\n"
    )
    head = ["case", "reference back-off [dB]", "saturation power [W]", "full-beam SNR [dB]"]
    head += ["permitted back-off, Gaussian [dB]", "reference EIRP out of reach by [dB]"]
    for label in ("D3 - D2", "D4 - D3, shaped", "D4 - D2c, shaped"):
        head += [f"{label}, low [dB]", "middle [dB]"]
    md.append(_table(head, rows))
    md.append("")
    for n in names:
        note = fronts[n]["meta"]["reference_point"].get("note")
        if note:
            md.append(f"- `{n}`: {note}\n")
    note = _resolution_note(summary, equal_target=False, cases=names)
    if note:
        md.append(note + "\n")
    # one common rate for all cases: the normalised curves do not share their power reference
    designs = ("D2", "D3", "D2c", "D4")
    curves = {(n, d): _series(fronts[n], d, True) for n in names for d in designs}
    present = [d for d in designs if all(len(curves[(n, d)]) > 1 for n in names)]
    if not present:
        return
    used = [curves[(n, d)] for n in names for d in present]
    lo, hi = max(c[0][0] for c in used), min(c[-1][0] for c in used)
    if hi <= lo:
        return
    rate, rows = 0.5 * (lo + hi), []
    for n in names:
        shift = float(_db(fronts[n]["meta"]["p_sat_w"] / p_ref))
        own = {
            d: float(np.interp(rate, *zip(*[(q[0], q[1]) for q in curves[(n, d)]], strict=True)))
            for d in present
        }
        out[n] |= {"rate": rate, "gs_db": own, "gs_same_reference_db": {}}
        out[n]["gs_same_reference_db"] = {d: v + shift for d, v in own.items()}
        rows.append([n, _f(shift)] + [f"{_f(v)} / {_f(v + shift)}" for v in own.values()])
    md.append(
        f"In-band illumination after pulse shaping at a minimum rate of {rate:.2f} bit/s/Hz, the middle of the "
        "range that all these fronts cover. Before the stroke relative to one coherent beam at the "
        "saturation power of the case itself, after it relative to that of the main case, which compares the "
        "cases in watts:\n"
    )
    md.append(_table(["case", "saturation power [dB]", *(f"{d} [dB]" for d in present)], rows))
    md.append("")


SEED_CASES = ("s8_nadir_p2_k4", "k8_vsat_p2_k4")  # the cases of the runs behind the text below
# Spread (dB) of the in-band illumination of D4 after pulse shaping over the seeds of its design. At
# low targets of the two main cases: smallest and largest range found (runs of DEC-45, not stored).
D4_SEED_SPREAD_DB = (0.22, 0.39)
# At the compared targets above 0 dB, per case and target (dB): three seeds of the check in
# results/c3/alphabet/alphabet.json (DEC-49, DEC-53). For each seed the design that a front takes, which
# is the brightest one made for the target or a higher one.
D4_SEED_SPREAD_AT_DB = {
    "s8_nadir_p2_k4": {1.71: 0.16, 3.21: 0.14, 4.21: 0.12, 5.21: 0.09, 6.01: 0.07, 6.61: 0.16},
    "k8_vsat_p2_k4": {
        **{2.44: 0.21, 4.44: 0.21, 5.94: 0.16, 7.44: 0.17},
        **{8.44: 0.15, 9.44: 0.11, 10.24: 0.05},
    },
}
D4_SEED_SPREAD_HIGHER_DB = tuple(
    pick(v for e in D4_SEED_SPREAD_AT_DB.values() for v in e.values()) for pick in (min, max)
)
# The same just below 0 dB in the main S-band case, where it is neither that of the low targets
# (D4_SEED_SPREAD_DB) nor counted among those above 0 dB (DEC-53).
D4_SEED_SPREAD_BELOW_DB = {-2.79: 0.19, -0.29: 0.17}
# The designs made for the target itself differ from this at one target above 0 dB: case, target, spread.
D4_OWN_SPREAD = ("k8_vsat_p2_k4", 4.44, 0.37)
MIDDLE_SEED_TARGET_DB = 1.71  # the checked target next to the middle rate of the main S-band case


def resolved_by_seeds(where: str, case: str) -> float:
    """Below this size (dB) the sign of a difference with D4 is not settled by the seeds tried.

    ``where``: ``low``, ``middle`` or ``high`` of a common range. At the low rate the smallest spread
    found at low targets, elsewhere the largest one found at the targets above 0 dB of the case, or
    of both main cases for a case without a spread of its own.
    """
    if where == "low":
        return D4_SEED_SPREAD_DB[0]
    own = D4_SEED_SPREAD_AT_DB.get(case)
    return max(own.values()) if own else D4_SEED_SPREAD_HIGHER_DB[1]


def seed_spread_below() -> str:
    """The spread of D4 just below 0 dB in the main S-band case, in words."""
    at, v = D4_SEED_SPREAD_BELOW_DB, sorted(D4_SEED_SPREAD_BELOW_DB.values())
    return f"and at {' and '.join(f'{t:.2f}' for t in at)} dB in S band over {v[0]:.2f} to {v[-1]:.2f} dB"


def _spread_range(case: str) -> str:
    v = D4_SEED_SPREAD_AT_DB[case].values()
    return f"{min(v):.2f} to {max(v):.2f} dB"


SEED_SPREAD = (  # DEC-45, DEC-49, DEC-53
    "The spread over seeds was measured in separate runs in the two main cases only and with few seeds. "
    "D4 was designed again with further seeds. Its in-band illumination after pulse shaping "
    "ranges over 0.22 dB at the designs that the fronts take at their low end (made for -5.79 dB in the S "
    "band and 2.44 dB in the Ku band; four seeds) and over 0.34 dB (S band) and 0.39 dB (Ku band) at the "
    "lowest targets themselves (three seeds). At these low targets the seeds keep their order "
    "from target to target, and the stored seed gave the lowest values of those run. "
    "The design of D3 hardly moves with the seed (0.02 dB at symbol rate); its value after pulse "
    "shaping moves with the one reported block (standard deviation 0.04 to 0.05 dB over 40 blocks, the "
    "stored block on the low side). With D3 and D4 both designed again, D4 - D3 after pulse shaping at "
    "the lowest common rate is at least +0.53 / +0.54 / +0.65 dB in the S band and +0.40 / +0.42 / +0.53 dB "
    "in the Ku band for three seeds: its sign and rough size hold, its second decimal does not. The stored "
    "values are kept, because replacing the seed afterwards would be a selection. At every target of the main "
    "cases at which D3 and D4 are compared three seeds were run (`alphabet/ALPHABET.md`). Above 0 dB "
    "the illumination of the D4 design that a front takes ranges over "
    f"{_spread_range('s8_nadir_p2_k4')} in the S band (1.71 to 6.61 dB) and {_spread_range('k8_vsat_p2_k4')} in "
    f"the Ku band (2.44 to 10.24 dB). At {D4_OWN_SPREAD[1]:.2f} dB in the Ku band the designs made for the target "
    f"itself range over {D4_OWN_SPREAD[2]:.2f} dB; for two of the three seeds a front takes a design made for a higher "
    "target there. At 1.71 dB, the target next to the middle rate of the S-band "
    f"case, it is {D4_SEED_SPREAD_AT_DB['s8_nadir_p2_k4'][MIDDLE_SEED_TARGET_DB]:.2f} dB and the stored seed gives "
    "the lowest value; at 6.61 dB the stored seed is not the lowest, and at 6.01 and 6.61 dB in the S band and "
    "4.44 and 10.24 dB in the Ku band the order of the seeds differs from that at the low targets. Just below 0 dB in "
    f"the S band, at {' and '.join(f'{t:.2f}' for t in D4_SEED_SPREAD_BELOW_DB)} dB, the spread is "
    f"{' and '.join(f'{v:.2f}' for v in D4_SEED_SPREAD_BELOW_DB.values())} dB. In the other "
    "cases the spread of D4 is not known, and for D2 and D2c no spread was measured."
)


def _d2c_found(point: dict) -> dict:
    """The D2c designs of a stored point, those under a DC cap included."""
    return {
        n: r for n, r in point["designs"].items() if n.split("@")[0] == "D2c" and r.get("feasible")
    }


def _report_settings(fronts: dict, md: list) -> None:
    found = {}
    for fr in fronts.values():
        for p in fr["points"]:
            if own := _d2c_found(p):
                found.setdefault(case_group(fr["spec"]), []).extend(own.values())
    counts = {g: d2c_validation(recs) for g, recs in found.items()}
    protocol = d2c_protocol(d2c_validation([r for recs in found.values() for r in recs]))
    if len(counts) > 1:
        passed = [
            f"{g} {v['passed']} of {v['two_block']}" for g, v in counts.items() if v["two_block"]
        ]
        if passed:
            protocol += f" Points that passed, by group: {'; '.join(passed)}."
    if any("@" in n for fr in fronts.values() for p in fr["points"] for n in _d2c_found(p)):
        protocol = (
            "The D2c points are counted here with and without a DC cap; the section on the emission rules "
            "counts those without a cap only. "
        ) + protocol
    md.append("### Seeds and block sizes\n")
    rows, seeds, codes = [], set(), set()
    for name, fr in fronts.items():
        run, spec = fr.get("run", {}), fr["spec"]
        d4 = next(
            (p["designs"]["D4"] for p in fr["points"] if "blocks" in p["designs"].get("D4", {})), {}
        )
        d2c = next((p["designs"]["D2c"] for p in fr["points"] if "D2c" in p["designs"]), {})
        seeds.add(run.get("seed"))
        codes |= {(r.get("code"), r.get("code_of_the_others")) for r in fr.get("redone", [])}
        rows.append(
            [name, run.get("linear_shaped_symbols", spec.get("shaped_symbols", 2048))]
            + [f"{d4.get('blocks', '–')} × {d4.get('n_symbols', '–')}"]
            + [f"2 × {d2c['n_symbols']}" if d2c.get("n_symbols") else "–"]
        )
    known = ", ".join(str(s) for s in sorted(s for s in seeds if s is not None))
    md.append(
        "Every value after pulse shaping comes from one fixed seed "
        + (f"({known})" if known else "(`SEED` in `scripts/c3_experiments.py`)")
        + "; the designs are measured on blocks of different length. "
        + (protocol + " " if protocol else "")
        + (
            f"D2 and D3 are calibrated on another block of {study.EVM_BLOCK} times the length of the reported "
            "one, D4 on its designed blocks. "
            if _has_calibration(fronts)
            else ""
        )
        + "\n"
    )
    if _has_calibration(fronts) and set(SEED_CASES) <= set(fronts):
        md.append(SEED_SPREAD + "\n")
    md.append(
        _table(
            ["case", "D2, D3 [symbols]", "D4 [blocks × symbols]", "D2c [blocks × symbols]"], rows
        )
    )
    md.append("")
    if codes:
        md.append(
            "Some records were replaced later (`redo`): "
            + "; ".join(
                f"code {a}, the other designs by code {b or 'unknown'}"
                for a, b in sorted(codes, key=str)
            )
            + ".\n"
        )


def _dc_figure(fronts: dict, names: list, path: Path, md: list, summary: dict) -> None:
    """Fronts under the DC caps, one row per case and one column per cap."""
    caps = fronts[names[0]]["spec"]["caps"]
    fig, axes = plt.subplots(
        len(names),
        len(caps),
        figsize=(4.2 * len(caps), 3.4 * len(names)),
        squeeze=False,
        layout="constrained",
    )
    panels = []
    for i, name in enumerate(names):
        for j, cap in enumerate(caps):
            ax = axes[i][j]
            ax.axhline(_db(cap), color=MUTED, ls="--", lw=1.2, label="bound from the DC cap")
            ends = _front_axes(ax, fronts[name], ("D2", "D3", "D4"), suffix=f"@dc{cap:.2f}")
            panels.append((ax, ends))
            ax.set_title(f"{_case_text(fronts[name]['spec'])}\nDC load at most {cap:g}", fontsize=8)
            if j == 0:
                ax.set_ylabel("illumination $G_s$ [dB]")
    axes[0][0].legend(fontsize=7, loc="lower left")
    _place_labels(fig, panels)
    fig.savefig(path)
    plt.close(fig)
    md.append(
        "DC load capped on amplifiers of fixed size, symbol-rate model (class-B law, mean output "
        "envelope; the cap is a fraction of the DC power of all elements at saturation). The dashed "
        "line is the largest illumination any signal can have under the cap, `10 log10(cap)`: "
        "no output exceeds saturation, so `E|y|^2 <= E|y|` for every element:\n"
    )
    md.append(f"![dc]({path.name})\n")
    note = _resolution_note(summary, equal_target=True, cases=names)
    if note:
        md.append(note + "\n")


def _all_rules(limits: dict) -> str:
    """Every rule of a case: those that set the drive limits (their stored label) and the rule on
    the error-vector magnitude, which the label does not name."""
    rule = _evm_rule(limits)
    text = limits.get("label", "?")
    return text if rule is None else f"{text}, error-vector magnitude at most {100 * rule:g} %"


def report_ku(fronts: dict, out: Path, md: list, summary: dict) -> None:
    """The Ku-band cases: conditions and fronts, apart from the S-band cases."""
    if not fronts:
        return
    md.append("## Second case: Ku band\n")
    name, fr = next(iter(fronts.items()))
    meta, lim = fr["meta"], fr.get("limits") or {}
    if "carrier_hz" in meta:
        md.append(
            f"{meta['payload']}, {meta['terminal']}: carrier {meta['carrier_hz'] / 1e9:g} GHz, channel "
            f"{meta['bandwidth_hz'] / 1e6:g} MHz (occupied {meta['occupied_hz'] / 1e6:g} MHz, symbol rate "
            f"{meta['symbol_rate_hz'] / 1e6:g} MHz), EIRP {_db(meta['eirp_w']):.1f} dBW, saturation power "
            f"{meta['p_sat_w']:.3f} W per element at a reference back-off of {meta['reference_obo_db']:g} dB, "
            f"noise temperature {meta['noise_temperature_k']:.0f} K, full-beam SNR per symbol "
            f"{meta['full_beam_snr_db']:.1f} dB. Rules: {_all_rules(lim)}. The 8 × 8 array stands in for "
            "the 3GPP satellite and is not that satellite. They are counted "
            "apart from the S-band cases wherever this report counts points per group; the consistency "
            "checks and the columns `all` run over every case.\n"
        )
    below = fr["spec"].get("targets_below")
    if below:
        text = ", ".join(f"{v:g}" for v in fr["spec"]["offsets"])
        md.append(
            f"SINDR targets of `{name}`: {text} dB below the largest common SINDR of the bound {below} "
            f"({fr['max_min_db'][below]:.2f} dB).\n"
        )
    fig, axes = plt.subplots(
        2, len(fronts), figsize=(4.2 * len(fronts), 7.0), squeeze=False, layout="constrained"
    )
    panels = []
    for j, front in enumerate(fronts.values()):
        panels.append((axes[0][j], _front_axes(axes[0][j], front)))
        shaped = _front_axes(axes[1][j], front, ("D1", "D2", "D2c", "D3", "D4"), shaped=True)
        panels.append((axes[1][j], shaped))
        axes[0][j].set_title(_title(front), fontsize=8)
        axes[1][j].set_title("after pulse shaping", fontsize=8)
    for row, label in zip(axes, ("symbol rate", "in-band, shaped"), strict=True):
        row[0].set_ylabel(f"illumination $G_s$, {label} [dB]")
        row[-1].legend(fontsize=7, loc="lower left")
    _place_labels(fig, panels)
    fig.savefig(out / "fig_ku.png")
    plt.close(fig)
    md.append(f"Fronts at symbol rate (top) and after pulse shaping (bottom). {HOLLOW}\n")
    md.append("![ku](fig_ku.png)\n")
    with_caps = [n for n in fronts if fronts[n]["spec"].get("caps")]
    if with_caps:
        _dc_figure(fronts, with_caps, out / "fig_ku_dc.png", md, summary)


def reading_facts(fronts: dict) -> dict:
    """Per case and design the targets at which the front takes a design made for a higher one."""
    out = {}
    for case, fr in fronts.items():
        names = sorted({n for p in fr["points"] for n in p["designs"]})
        rows = {n: taken_from_above(fr, n) for n in names if n.split("@")[0] in READ_FROM_ABOVE}
        if rows := {n: r for n, r in rows.items() if r}:
            out[case] = rows
    return out


PER_DC_DESIGNS = tuple(  # designs of the `per unit DC power` rows, which have no DC cap
    sorted({x for _, a, b, _, kind in GAP_ROWS if kind == "per_dc" for x in (a, b)})
)


def read_lower(fronts: dict) -> dict:
    """Targets at which a view shows a design taken from above lower than the one made for the target.

    The design is chosen by its illumination after pulse shaping (:func:`front_origin`), and every
    view of the front shows this one design. ``symbol rate``: illumination at symbol rate.
    ``per DC power``: illumination after pulse shaping per unit DC power, for the designs that the
    `per unit DC power` rows compare. Each entry: ``case``, ``design``, ``target_db`` and
    ``lower_by_db``, the largest first.
    """
    out = {"symbol rate": [], "per DC power": []}
    for case, fr in fronts.items():
        names = {n for p in fr["points"] for n in p["designs"]}
        for name in sorted(n for n in names if n.split("@")[0] in READ_FROM_ABOVE):
            for view, use in (("symbol rate", True), ("per DC power", name in PER_DC_DESIGNS)):
                dc = view == "per DC power"
                own = {p["gamma_db"]: p["designs"].get(name) for p in fr["points"]}
                for _, y, target, _ in _series(fr, name, dc, dc, extend=False) if use else ():
                    r = own[target]
                    sh = r["shaped"] if dc else r
                    y0 = _db(sh["gs_matched"] / sh["dc_load"]) if dc else _db(sh["gs"])
                    if y < y0 - 1e-9:
                        entry = {"case": case, "design": name, "target_db": target}
                        out[view].append(entry | {"lower_by_db": float(y0 - y)})
    return {k: sorted(v, key=lambda e: -e["lower_by_db"]) for k, v in out.items()}


def _reading_views_text(lower: dict) -> str:
    """What the reading by measured illumination means for the other views, with its size."""
    text = (
        "The design is chosen by its illumination after pulse shaping where that is measured. The "
        "symbol-rate values and the values per unit DC power are those of the same design and can "
        "therefore be lower than those of the design made for the target."
    )
    for view, what in (
        ("symbol rate", "At symbol rate"),
        (
            "per DC power",
            "Per unit DC power (after pulse shaping; "
            + _names_text(f"`{n}`" for n in PER_DC_DESIGNS)
            + " without a DC cap)",
        ),
    ):
        found = lower[view]
        if not found:
            text += f" {what} this does not happen in these fronts."
            continue
        e = found[0]
        targets = "target" if len(found) == 1 else "targets"
        text += (
            f" {what} this happens at {len(found)} {targets}, by at most {_up(e['lower_by_db'], 3)} dB "
            f"(`{e['case']}`, {e['design']}, target {e['target_db']:.2f} dB)."
        )
    return text


def clipping_below(fronts: dict) -> dict:
    """Where the front of D2c reads below that of D2 after pulse shaping, with or without a DC cap.

    ``targets``: the targets at which it does so at the same target, the largest difference first.
    Each entry: ``case``, ``design`` (of the front of D2c), ``target_db``, ``lower_by_db`` and
    ``refused``, whether the design D2 shows there does not count for D2c (:func:`front_origin`)
    because it misses its target or a rule, or its reported block reads short of the leakage ratio
    or the mask. ``at_equal_rate``: the largest difference over the common range of the two fronts
    and ``at_equal_rate_without``: the same over the fronts without an entry in ``targets``. Both are
    None or ``case``, ``design``, ``lower_by_db`` and ``rate``.
    """
    targets, equal = [], []
    for case, fr in fronts.items():
        limits = {p["gamma_db"]: p.get("limits") or fr.get("limits") for p in fr["points"]}
        for name in sorted({n for p in fr["points"] for n in p["designs"] if n[:3] == "D2c"}):
            other = MEMBER["D2c"] + name.removeprefix("D2c")
            mine = {t: y for _, y, t, _ in _series(fr, name, True, extend=False)}
            origin = front_origin(fr, other)
            hit = False
            for _, y, t, rec in _series(fr, other, True, extend=False):
                if t not in mine or mine[t] >= y - 1e-9:
                    continue
                hit = True
                made_for, admissible = origin[t][1], origin[t][3]
                met = emission_reading(rec, _aclr(fr["spec"]), limits[made_for])["met"]
                entry = {"case": case, "design": name, "target_db": t}
                entry |= {"lower_by_db": float(y - mine[t]), "refused": not (admissible and met)}
                targets.append(entry)
            gap = _gap(fr, name, other, True)
            if gap and gap["min"] <= -0.0005:
                entry = {"case": case, "design": name, "lower_by_db": -gap["min"]}
                equal.append((hit, entry | {"rate": gap["min_at"]}))
    equal.sort(key=lambda e: -e[1]["lower_by_db"])
    return {
        "targets": sorted(targets, key=lambda e: -e["lower_by_db"]),
        "at_equal_rate": next((e for _, e in equal), None),
        "at_equal_rate_without": next((e for hit, e in equal if not hit), None),
    }


def _clipping_text(below: dict) -> str:
    """Why and by how much the front of D2c reads below that of D2; empty where it does not."""
    targets, most = below["targets"], below["at_equal_rate"]
    if not targets and most is None:
        return ""

    def at(e):
        return f"{_up(e['lower_by_db'], 3)} dB (`{e['case']}`, {e['design']}, at {e['rate']:.2f} bit/s/Hz)"

    text = "After pulse shaping the front of `D2c` can still read below that of `D2`"
    if targets:
        text += ". At the same target it does so at " + "; ".join(
            f"{e['target_db']:.2f} dB in `{e['case']}` ({e['design']}, by {_up(e['lower_by_db'], 3)} dB)"
            for e in targets
        )
        if all(e["refused"] for e in targets):
            text += (
                ": the design that the front of `D2` shows there does not count for `D2c`, because its reported "
                "block reads short of the leakage ratio or the mask or it misses its target or a rule as "
                "measured"
            )
    if most is not None:
        text += (
            ". Between the targets it can do so because a point of `D2c` can sit at a lower rate than the "
            "point of `D2` for the same target, and the fronts are straight lines between their points. "
            f"At equal rate the largest difference is {at(most)}"
        )
        rest = below["at_equal_rate_without"]
        if rest is not None and rest != most:
            text += f"; over the fronts without such a target it is {at(rest)}"
    return text + "."


READING_RULE = (
    "A design made for a SINDR target serves every lower target too, and where a rule on the "
    "signal quality binds it can illuminate more than the design made for the lower target. The "
    "fronts of `D2`, `D2c`, `D3` and `D4` (with or without a DC cap) therefore take, at each target, "
    "the admissible stored design that illuminates most among those made for this target and for "
    "all higher ones. For `D2c` the designs of `D2` count as well, if they also meet the leakage "
    "ratio and the mask on their reported block: the signal of `D2c` without clipping is a design "
    "of that kind, which its own search reaches only on a grid of margins. A point is drawn at the "
    "rate of the design made for the target, or at that of the design taken if that is lower. "
    "Because a design serves every lower rate, each of these fronts starts at the rate asked for at "
    "the lowest target of the case, with the admissible design that illuminates most, unless a "
    f"stored point lies less than {SAME_RATE:g} bit/s/Hz above this rate or below it, where the front "
    "then starts. The lowest common rate of two such fronts is therefore the rate asked for at the "
    "lowest target up to such an offset. The differences between designs and the figures "
    "use the fronts read in this way. The tables of each case further down list every design as it "
    "was computed for its own target."
)


def _report_reading(fronts: dict, md: list, summary: dict) -> None:
    facts = reading_facts(fronts)
    summary["front_reading"] = facts
    md.append(READING_RULE + "\n")
    lower = summary["front_reading_lower"] = read_lower(fronts)
    md.append(_reading_views_text(lower) + "\n")
    below = summary["front_reading_d2c_below_d2"] = clipping_below(fronts)
    if note := _clipping_text(below):
        md.append(note + "\n")
    rows = [
        [
            case,
            name,
            f"{e['target_db']:.2f}",
            e["taken_design"],
            f"{e['made_for_db']:.2f}",
            _f(e["own_db"], 3),
            _f(e["taken_db"], 3),
            _f(e["taken_db"] - e["own_db"], 3),
            "after pulse shaping" if e["measured"] else "symbol rate",
        ]
        for case, by in facts.items()
        for name, entries in by.items()
        for e in entries
    ]
    head = ["case", "front of", "target [dB]", "design taken", "made for [dB]", "own G_s [dB]"]
    head += ["taken G_s [dB]", "difference [dB]", "illumination"]
    _list_table(
        md,
        "Targets at which a front takes another design than the one made for the target:",
        head,
        rows,
        "No front takes another design: at every target the design made for it is the admissible "
        "one that illuminates most.",
    )


def report_fronts(fronts: dict, out: Path, md: list, summary: dict, limits=None) -> None:
    summary["d2c"] = {n: d2c_facts(fr) for n, fr in fronts.items()}
    md.append("## Fronts — minimum user rate against illumination\n")
    md.append(
        "Illumination `G_s` is relative to one coherent beam with every element at saturation "
        "(0 dB = `N² P_sat`). Each point is a design that meets its SINDR target "
        + (
            "as measured after pulse shaping on the calibration measurement; the symbol-rate curves show "
            "it at the rate of its own symbol-rate SINDR. "
            if _has_calibration(fronts)
            else "in the evaluator. "
        )
        + "`D1` is the upper bound with every element allowed its saturation power; `D1c` is the "
        "same bound at the largest output power the drive limits allow to any of the designs "
        "(that of a constant envelope); `D1g` is the same at the largest output power of a "
        "Gaussian signal at its drive cap, and bounds `D2` and `D3` only. At a given rate, the "
        "distance of a design from its bound is the most any further optimisation of that kind "
        "could gain there, as long as the error-vector magnitude rule, which no bound knows, does not "
        "bind. Bounds are the dual values where these are above the primal ones.\n"
    )
    _report_reading(fronts, md, summary)
    main = ("s8_mid_p2_k4", "s8_nadir_p2_k4", "s8_fixed_p2_k4", "quick")
    shown = next((fronts[n] for n in main if n in fronts), {})
    rules = rules_text((shown.get("limits") or {}).get("emission"))
    md.append(
        "Signals under the emission rules of the case"
        + (f", {rules}" if rules else "")
        + ", symbol-rate model:\n"
    )
    _front_figure(fronts, main, out / "fig_fronts.png", md, "fronts")
    md.append(
        f"The same designs after pulse shaping (achieved rate and in-band illumination). {HOLLOW} "
        "`D2c` exists at this level only: the linear design is clipped and filtered before the "
        "amplifiers, and its own waveform is checked against every rule of the case.\n"
    )
    _front_figure(
        fronts,
        main,
        out / "fig_fronts_shaped.png",
        md,
        "fronts shaped",
        shaped=True,
        designs=("D1", "D2", "D2c", "D3", "D4"),
    )
    free = ("s8_nadir_p2_k4_free", "s8_fixed_p2_k4_free")
    if any(n in fronts for n in free):
        md.append("No emission limit (drive up to 10 dB above saturation), symbol-rate model:\n")
        _front_figure(fronts, free, out / "fig_fronts_free.png", md, "fronts free")
    variants = [n for n in _cases_of(fronts, LIMITED, FREE) if n not in main and n not in free]
    if variants:
        cols = min(3, len(variants))
        rows_n = int(np.ceil(len(variants) / cols))
        fig, axes = plt.subplots(
            rows_n,
            cols,
            figsize=(4.2 * cols, 3.4 * rows_n),
            squeeze=False,
            sharey=True,
            layout="constrained",
        )
        panels = []
        for ax, name in zip(axes.ravel(), variants, strict=False):
            panels.append((ax, _front_axes(ax, fronts[name])))
            ax.set_title(_title(fronts[name]), fontsize=8)
        for ax in axes.ravel()[len(variants) :]:
            ax.set_axis_off()
        for row in axes:
            row[0].set_ylabel("illumination $G_s$ [dB]")
        axes.ravel()[0].legend(fontsize=7, loc="lower left")
        _place_labels(fig, panels)
        fig.savefig(out / "fig_variants.png")
        plt.close(fig)
        md.append("Variants of the main case (amplifier model, number of users, array size):\n")
        md.append("![variants](fig_variants.png)\n")

    # equal DC power
    with_caps = [
        n for n in fronts if fronts[n]["spec"].get("caps") and not _is_ku(fronts[n]["spec"])
    ]
    if with_caps:
        _dc_figure(fronts, with_caps, out / "fig_dc.png", md, summary)

    _report_binding(fronts, md, summary, limits)
    _report_power(fronts, md, summary)

    ts_rows = []
    summary["time_sharing"] = {}
    for name, fr in fronts.items():
        row, entry = [name], {}
        for design, shaped in (("D2", False), ("D3", False), ("D4", False), ("D2c", True)):
            g = entry[design] = _time_sharing(fr, design, shaped)
            if g is None:
                row.append("–")
            elif g["gain_db"] is None:
                row.append(f"not judged ({g['points']} points)")
            elif g["gain_db"] < 0.005:
                row.append(f"0.00 ({g['points']} points)")
            else:
                row.append(f"{g['gain_db']:.2f} (at {g['rate']:.2f}; {g['points']} points)")
        summary["time_sharing"][name] = entry
        ts_rows.append(row)
    md.append("### Would time sharing beat the fronts?\n")
    md.append(
        "Largest gain in illumination of sharing time between two operating points of the same "
        "design over the design's own front, in dB, and the minimum rate at which it occurs; designs "
        "without a DC cap only. The test is made at the stored points: 0.00 means no gain at these "
        "points and does not exclude a convex part between them, and fronts with fewer than "
        f"{MIN_HULL_POINTS} points are not judged. No design here uses time sharing; where the number is "
        "large, that part of the front should be read as replaceable by a mixture of two other points "
        "and is not a strength of the designs above it.\n"
    )
    md.append(_table(["case", "D2", "D3", "D4", "D2c (shaped)"], ts_rows))
    md.append("")
    _report_gaps(fronts, md, summary)
    _report_coverage(fronts, md, summary)
    _report_sensitivity(fronts, md, summary)
    _report_settings(fronts, md)
    report_ku(_cases_of(fronts, KU), out, md, summary)
    md.append("## Tables of every case\n")
    note = _dashes_text(
        (f"in `{name}`, target {p['gamma_db']:.2f} dB", p)
        for name, fr in fronts.items()
        for p in fr["points"]
    )
    if note:
        md.append(note + "\n")
    for name, fr in fronts.items():
        _front_tables(name, fr, md)


# --------------------------------------------------------------------------- consistency


def _bound_state(bound, rec: dict, gamma_db: float, tol: float) -> str | None:
    """Outcome of comparing one feasible record with its bound at the same target.

    None if the bound was not computed; "ok"; "above"; "bound infeasible" (a design exists where
    the bound has none, so one of the two is wrong); "tolerance" (the infeasibility of the bound is
    certified and the design falls short of the target within the accepted slack).
    """
    if bound is None:
        return None
    if not bound.get("feasible"):
        short = rec.get("min_sindr_db", gamma_db) < gamma_db
        return "tolerance" if bound.get("infeasible_certified") and short else "bound infeasible"
    return "ok" if rec["gs"] <= _bound_gain(bound) * (1 + tol) else "above"


def _d1_at(front: dict | None, designs: dict, gamma_db: float, sh: dict) -> float:
    """Upper bound (linear) on the illumination of any signal that achieves the rate of ``sh``."""
    pts = _series(front, "D1") if front else []
    rate = sh["min_rate"]
    if len(pts) >= 2 and pts[0][0] <= rate <= pts[-1][0]:
        return 10.0 ** (float(np.interp(rate, [p[0] for p in pts], [p[1] for p in pts])) / 10.0)
    if sh["min_sindr_db"] >= gamma_db and designs.get("D1", {}).get("feasible"):
        return _bound_gain(designs["D1"])
    return 1.0


def _same_limits(case: str, fronts: dict) -> str:
    """Name shared by the stored points that differ in their target only."""
    return case if case in fronts else case.rpartition("_")[0]


def _bounding_point(rec: dict, name: str, p: dict, points: list) -> dict | None:
    """The stored point whose bound ``name`` holds for ``rec``, or None.

    A bound at a target holds for designs whose own symbol-rate SINDR reaches it. A calibrated design
    can lie below its target there. The bound falls with the target, so that of the largest stored
    target the design does reach holds for it, though loosely.
    """
    own = rec.get("min_sindr_db", p["gamma_db"])
    if own >= p["gamma_db"] - SLACK_DB - 1e-9:
        return p
    lower = [q for q in points if q["gamma_db"] <= own + SLACK_DB and name in q["designs"]]
    return max(lower, key=lambda q: q["gamma_db"], default=None)


def check_points(fronts: dict, limits=None, tol: float = 1e-3) -> dict:
    """Counts of the conditions that every stored operating point must meet (tol: 0.004 dB)."""
    out = {
        "points": 0,
        "certificates": 0,
        "certificate_gap_db_max": None,
        "certificate_gap_db_min": None,
        "certificate_failures": 0,
        "order_checked": 0,
        "order_violations": 0,
        "d3_records": 0,
        "d3_evaluator_rejections": 0,  # records of which the evaluator accepted no solved start
        "d3_starts_solved": 0,
        "d3_starts_rejected": 0,
        "d3_without_design": 0,
        "d3_short_as_measured": 0,
        "d3_none_made": 0,
        "within_tolerance_above_certified_bound": 0,
        "d3_by_group": {},
        "d3_below_d2_evm": 0,
        "d3_checked_evm": 0,
        "bound_at_lower_target": 0,
        "bound_without_lower_target": 0,
        "calibration_checked": 0,
        "calibration_violations": 0,
        "violations": [],
    }
    for name in (
        "gauss_bound",
        "bound",
        "gauss_bound_loose",
        "bound_loose",
        "dc_bound",
        "d2c_bound",
    ):
        out[f"{name}_checked"] = out[f"{name}_violations"] = 0
    gaps = []

    def count(name, state, where):
        if state is None:
            return
        out[f"{name}_checked"] += 1
        if state == "tolerance":
            out["within_tolerance_above_certified_bound"] += 1
        elif state != "ok":
            out[f"{name}_violations"] += 1
            out["violations"].append([*where, f"{name}: {state}"])

    stored = list(_stored_points(fronts, limits))
    targets = {}  # case (the limit sweep: one leakage limit) -> its points
    for case, _, _, p, _ in stored:
        targets.setdefault(_same_limits(case, fronts), []).append(p)

    def against(name, kind, rec, case, p, where):
        """Compare a record with the bound ``name``, at a lower target if its own SINDR asks for it."""
        point = _bounding_point(rec, name, p, targets[_same_limits(case, fronts)])
        if point is None:
            out["bound_without_lower_target"] += 1
            return
        out["bound_at_lower_target"] += point is not p
        bound = point["designs"].get(name)
        count(kind, _bound_state(bound, rec, point["gamma_db"], tol), where)

    for case, group, _, p, _ in stored:
        d, g = p["designs"], p["gamma_db"]
        out["points"] += 1
        for key in BOUNDS:
            rec = d.get(key, {})
            if rec.get("feasible") and "certificate_gap_db" in rec:
                gaps.append(rec["certificate_gap_db"])
                if rec["certificate_gap_db"] < CERT_FLOOR_DB:
                    out["violations"].append([case, g, key, "dual bound below the primal value"])
        # D0 >= D1 >= D1c >= D1g: also a bound without a design above one that has a design is wrong
        chain = [d[k] for k in BOUNDS if k in d]
        if len(chain) > 1:
            out["order_checked"] += 1
            bad = any(
                lower.get("feasible") and _bound_state(upper, lower, -np.inf, tol) != "ok"
                for upper, lower in zip(chain, chain[1:], strict=False)
            )
            if bad:
                out["order_violations"] += 1
                out["violations"].append([case, g, "bounds", "order D0 >= D1 >= D1c >= D1g"])
        for key, rec in d.items():
            base, _, cap = key.partition("@dc")
            if base in BOUNDS or not rec.get("feasible"):
                continue
            where = (case, g, key)
            if base == "D2c":
                sh = rec["shaped"]
                top = _d1_at(fronts.get(case), d, g, sh)
                count("d2c_bound", "ok" if sh["gs_matched"] <= top * (1 + tol) else "above", where)
                continue
            if rec.get("calibration"):
                missed = _short_of_target(rec, g) or _above_rule(rec, p.get("limits"))
                count("calibration", "target or rule missed" if missed else "ok", where)
            loose = "_loose" if cap else ""
            against("D1c", "bound" + loose, rec, case, p, where)
            if base in ("D2", "D3"):
                against("D1g", "gauss_bound" + loose, rec, case, p, where)
            if cap:
                count(
                    "dc_bound", "ok" if rec["gs"] <= rec["dc_load"] * (1 + tol) else "above", where
                )
        for tag in sorted({k[2:] for k in d if k.startswith("D3")}):
            d2, d3 = d.get("D2" + tag, {}), d["D3" + tag]
            out["d3_records"] += 1
            if d2.get("feasible"):
                capped = "DC cap" if group in (LIMITED, FREE) else f"{group}, DC cap"
                counts = out["d3_by_group"].setdefault(capped if tag else group, [0, 0])
                counts[0] += 1
                below = not d3.get("feasible") or d3["gs"] < d2["gs"] * (1 - tol)
                # records with "taken" had D2 as a candidate, so D3 below it is an error in any case
                apart = "taken" not in d3 and (_evm_binds(d3) or _evm_binds(d2))
                out["d3_checked_evm"] += apart
                if below and apart:
                    out["d3_below_d2_evm"] += 1
                elif below:
                    counts[1] += 1
                    out["violations"].append([case, g, "D3" + tag, "below D2"])
            # the starts of the last calibration trial, the only ones that are stored
            solved = [
                bool(s.get("feasible")) for s in d3.get("starts", []) if s.get("solver_feasible")
            ]
            out["d3_starts_solved"] += len(solved)
            out["d3_starts_rejected"] += solved.count(False)
            out["d3_evaluator_rejections"] += bool(solved) and not any(solved)
            if not d3.get("feasible"):
                out["d3_without_design"] += 1
                if d3.get("calibration"):
                    out["d3_none_made"] += _best_made(d3, g) is None
                    out["d3_short_as_measured"] += _target_not_reached(d3)
    if gaps:
        out |= {"certificate_gap_db_max": max(gaps), "certificate_gap_db_min": min(gaps)}
    out["certificates"] = len(gaps)
    out["certificate_failures"] = sum(v < CERT_FLOOR_DB for v in gaps)
    out["d3_checked"] = sum(v[0] for v in out["d3_by_group"].values())
    out["d3_below_d2"] = sum(v[1] for v in out["d3_by_group"].values())
    names = ("gauss_bound", "bound", "gauss_bound_loose", "bound_loose", "dc_bound", "d2c_bound")
    out["failures"] = (
        sum(out[f"{n}_violations"] for n in names)
        + out["certificate_failures"]
        + out["order_violations"]
        + out["d3_below_d2"]
        + out["calibration_violations"]
    )
    return out


def report_checks(fronts: dict, limits, md: list, summary: dict) -> None:
    """Checks that must hold at every operating point, counted over all stored points."""
    c = summary["checks"] = check_points(fronts, limits)
    md.append("## Consistency checks over all stored operating points\n")
    gap = "–"
    if c["certificates"]:
        gap = f"{c['certificate_gap_db_min']:.1e} to {c['certificate_gap_db_max']:.1e} dB"
    groups = ", ".join(f"{k} {v[0]}" for k, v in c["d3_by_group"].items())
    rows = [
        [
            f"Dual bounds of D0, D1, D1c, D1g more than {-CERT_FLOOR_DB:g} dB below the primal value; "
            f"gap (dual minus primal): {gap}",
            c["certificates"],
            c["certificate_failures"],
        ],
        [
            "Targets at which D0 >= D1 >= D1c >= D1g is violated",
            c["order_checked"],
            c["order_violations"],
        ],
        [
            "D2 or D3 points without DC cap above D1g, or feasible where D1g is not",
            c["gauss_bound_checked"],
            c["gauss_bound_violations"],
        ],
        [
            "D2, D3 or D4 points without DC cap above D1c, or feasible where D1c is not",
            c["bound_checked"],
            c["bound_violations"],
        ],
        [
            "D2 or D3 points under a DC cap against D1g (loose bound: it ignores the cap)",
            c["gauss_bound_loose_checked"],
            c["gauss_bound_loose_violations"],
        ],
        [
            "D2, D3 or D4 points under a DC cap against D1c (loose bound: it ignores the cap)",
            c["bound_loose_checked"],
            c["bound_loose_violations"],
        ],
        [
            "Points under a DC cap whose illumination exceeds their DC load (bound from `E|y|^2 <= E|y|`)",
            c["dc_bound_checked"],
            c["dc_bound_violations"],
        ],
        [
            "D2c points, in-band illumination above D1 at the achieved rate",
            c["d2c_bound_checked"],
            c["d2c_bound_violations"],
        ],
        [
            f"Points where D3 is below D2 in symbol-rate illumination although D2 is feasible ({groups})",
            c["d3_checked"],
            c["d3_below_d2"],
        ],
        *(
            [
                [
                    "The same in records made without D2 as a candidate of D3, where the error-vector magnitude "
                    "rule binds for one of them; reported and not counted as a violation, because each has a "
                    "design limit of its own",
                    c["d3_checked_evm"],
                    c["d3_below_d2_evm"],
                ]
            ]
            if c["d3_checked_evm"]
            else []
        ),
        [
            "D2, D3 or D4 points whose calibration measurement misses the SINDR target or the rule",
            c["calibration_checked"],
            c["calibration_violations"],
        ],
        [
            "Starts of D3 that the solver reports as solved and the common evaluator rejects (stored: those of "
            "the last calibration trial of each record)",
            c["d3_starts_solved"],
            c["d3_starts_rejected"],
        ],
    ]
    md.append(
        f"{c['points']} operating points (one target of one case each). A bound is the larger of its "
        "primal and its dual value. The last column counts violations.\n"
    )
    md.append(_table(["check", "checked", "violations"], rows))
    md.append("")
    limited = _cases_of(fronts, LIMITED)
    if limited:
        obo = {fr["meta"].get("reference_obo_db") for fr in limited.values()} - {None}
        md.append(
            f"The group `{LIMITED}` of this report holds only the S-band cases with the leakage limit of "
            f"{_aclr(next(iter(limited.values()))['spec']):g} dB at the reference back-off of the study"
            f"{f' ({min(obo):g} dB)' if len(obo) == 1 else ''}: "
            f"{_names_text(f'`{n}`' for n in limited)}. The Ku-band cases and the cases with another reference "
            "back-off are under emission rules as well; they are counted in groups of their own.\n"
        )
    if c["d3_short_as_measured"] or c["d3_none_made"]:
        md.append(
            f"{c['d3_without_design']} of {c['d3_records']} D3 records have no design. At "
            f"{c['d3_short_as_measured']} of them designs were made, but none measures the target after pulse "
            f"shaping; at {c['d3_none_made']} no design was made at all. This is an outcome of the solver and the "
            "calibration and not of the evaluator. The starts of earlier calibration trials are not stored, "
            "so the row on the evaluator covers the last trial of each record only.\n"
        )
    if c["bound_at_lower_target"] or c["bound_without_lower_target"]:
        md.append(
            "A calibrated design can meet its target after pulse shaping while its own symbol-rate SINDR lies "
            "below it; the bounds hold for symbol-rate values. Such a design is compared with the bound at "
            f"the next lower stored target it reaches ({c['bound_at_lower_target']} comparisons), which holds "
            f"but is loose; in {c['bound_without_lower_target']} cases there is no lower target and no "
            "comparison.\n"
        )
    if c["within_tolerance_above_certified_bound"]:
        md.append(
            f"{c['within_tolerance_above_certified_bound']} points lie at targets whose bound is certified "
            "infeasible; they fall short of the target within the accepted SINDR tolerance and are "
            "not counted as violations.\n"
        )
    if c["violations"]:
        md.append("**Violations:**\n")
        md.append(_table(["case", "target [dB]", "design", "what"], c["violations"]))
        md.append("")


# --------------------------------------------------------------------------- emission limit


def _sweep_name(aclr, gamma_db) -> str:
    """Key of one point of the limit sweep."""
    return f"{'none' if aclr is None else f'{aclr:g}'}_{gamma_db:g}"


def sweep_rules_text(points) -> str:
    """Which other rules hold along the sweep of the leakage limit, from the stored limits."""
    points = [p for p in points if (p["limits"].get("emission") or {}).get("aclr_min_db")]
    texts = [rules_text(p["limits"]["emission"], skip=("aclr",)) for p in points]
    if not any(texts):
        return ""
    if len(set(texts)) == 1:
        verb = "stay rules" if " and " in texts[0] else "stays a rule"
        return f"; {texts[0]} {verb} at every other point of the sweep"
    parts = {}
    for p, text in zip(points, texts, strict=True):
        parts.setdefault(text or "no other rule", set()).add(p["limits"]["emission"]["aclr_min_db"])
    return "; next to the leakage limit: " + "; ".join(
        f"{text} at {', '.join(f'{v:g}' for v in sorted(at))} dB" for text, at in parts.items()
    )


def _dashes_text(places) -> str:
    """What the searches did at the entries that are dashes because of a bound; empty without any.

    ``places``: (where in words, point) of a front or a sweep.
    """
    parts = []
    for where, p in places:
        d = p["designs"]
        for name in sorted(n for n in d if n.split("@")[0] in ("D2", "D3", "D4")):
            rec = d[name]
            no = _bounds_without_design(d, name.split("@")[0])
            if not no or not (_target_not_reached(rec) or _stopped_by_evm(rec)):
                continue
            trials = (rec.get("calibration") or {}).get("trials", ())
            seen = [
                t["sindr_measured_db"] for t in trials if t.get("sindr_measured_db") is not None
            ]
            certified = all(d[b].get("infeasible_certified") for b in no)
            parts.append(
                f"{name} {where} (no design of {' or '.join(no)}"
                + (", certified" if certified else "")
                + (f"; best measured SINDR {max(seen):.2f} dB" if seen else "")
                + ")"
            )
    if not parts:
        return ""
    return (
        "Entries with a dash at which the search did make designs: "
        + "; ".join(parts)
        + ". None of these designs is admissible. The dash says that the target is out of reach of the "
        "signal family by its bound, not that the search failed."
    )


def _sweep_dashes_text(data: dict) -> str:
    """The dashes of the limit sweep (:func:`_dashes_text`)."""

    def where(p):
        aclr = (p["limits"].get("emission") or {}).get("aclr_min_db")
        limit = "no limit" if aclr is None else f"{aclr:g} dB"
        return f"at {limit}, target {p['gamma_db']:g} dB"

    return _dashes_text((where(p), p) for p in data["points"].values())


def sweep_readings(data: dict) -> dict:
    """The stored designs of the limit sweep against the leakage ratio and the mask of their point.

    ``points``: pulse-shaped designs under such a rule; ``short``: design, leakage limit (dB),
    target (dB), the shortfalls by rule (dB) and the output power that removing them would cost
    (dB, None: more than the estimate covers) of those that read short; ``not_measured``: designs
    without a value for one of the rules."""
    out = {"points": 0, "short": [], "not_measured": 0}
    for p in data["points"].values():
        aclr = (p["limits"].get("emission") or {}).get("aclr_min_db")
        for design in ("D2", "D3", "D2c", "D4"):
            shaped = _shaped_of(p["designs"], design)
            spec = data["spec"] | {"aclr": aclr}
            signal = shaped and _test_signal(design, shaped, spec, p["limits"])
            if not signal or study.drive_rules(signal.rules) is None:
                continue
            seen = emission_judgement(design, p["designs"][design], spec, p["limits"])
            out["points"] += 1
            out["not_measured"] += any(k in emission.SPECTRAL for k in seen["not_measured"])
            if seen["short"]:
                cost = seen["cost_db"] if np.isfinite(seen["cost_db"]) else None
                out["short"].append([design, aclr, p["gamma_db"], seen["short"], cost])
    return out


def _sweep_readings_text(facts: dict) -> str:
    """Sentences on :func:`sweep_readings`; empty without a design under such a rule."""
    if not facts["points"]:
        return ""
    short = facts["short"]
    text = (
        f"Readings of the sweep: {len(short)} of the {facts['points']} stored designs under a leakage limit or "
        "the mask read short of one of the two on their reported block"
    )
    if short:
        worst = max(short, key=lambda e: max(e[3].values()))
        rule = max(worst[3], key=worst[3].get)
        counts = {d: sum(e[0] == d for e in short) for d in ("D2", "D3", "D2c", "D4")}
        costs = [e[4] for e in short]
        text += (
            f" ({', '.join(f'{d} {n}' for d, n in counts.items() if n)}), by up to {_f(worst[3][rule])} dB "
            f"({worst[0]}, {emission.SPECTRAL[rule]}, "
            + ("" if worst[1] is None else f"limit {worst[1]:g} dB, ")
            + f"target {worst[2]:g} dB); largest cost of removing a shortfall: "
            f"{emission.cost_text(None if None in costs else max(costs))}"
        )
    if facts["not_measured"]:
        text += f"; {facts['not_measured']} lack a value for one of the rules"
    return text + (
        ". The section on the emission rules and its table of readings count the fronts only; these designs are "
        "not in its numbers. The readings are judged as there."
    )


def report_limits(data: dict, out: Path, md: list, summary: dict) -> None:
    calibrated = _has_calibration({}, data)
    if calibrated and "calibration" not in summary:  # a run without fronts
        summary["calibration"] = {"cases": calibration_facts({}, data), "window_worth": {}}
    md.append("## Sweep of the emission limit\n")
    points = data["points"].values()
    md.append(
        "Main case at fixed SINDR targets while the leakage limit that sets the drive limits is "
        "varied (`none`: no emission rule, drive up to 10 dB above saturation)"
        + sweep_rules_text(points)
        + ". In the tables a dash means that an upper "
        "bound that holds for the design has no design at this target either; "
        f"`{NOT_FOUND}` means that the search found no point although the bound leaves it open"
        + (
            f", and `{NOT_ALLOWED}` that {BUDGET_TEXT} because of the error-vector magnitude rule. "
            + D4_EVM_NOTE
            if any(_evm_rule(p["limits"]) for p in points)
            else "."
        )
        + (
            f" `{NOT_REACHED}` says that {BUDGET_TEXT} because none measures the target after pulse shaping. "
            "D2, D3 and D4 meet the target as measured after pulse shaping, so their symbol-rate SINDR can "
            "differ from it. "
            + _resolution_note(summary, equal_target=True, cases=("limit sweep", SENSITIVITY_BASE))
            if calibrated
            else ""
        )
        + "\n"
    )
    if any(_evm_binds(rec) for p in points for rec in p["designs"].values()):
        md.append(_bounds_note(["limit sweep"]) + "\n")
    summary["limits_readings"] = sweep_readings(data)
    for note in (_sweep_dashes_text(data), _sweep_readings_text(summary["limits_readings"])):
        if note:
            md.append(note + "\n")
    sweep, gammas = data["aclr_db"], data["gamma_db"]
    finite = [a for a in sweep if a is not None]
    x_none = (min(finite) - 4.0) if finite else 0.0
    xs = [x_none if a is None else a for a in sweep]
    fig, axes = plt.subplots(
        1, len(gammas), figsize=(4.2 * len(gammas), 3.5), squeeze=False, layout="constrained"
    )
    summary["limits"], summary["limits_cells"] = {}, {}
    panels = []
    for ax, g in zip(axes[0], gammas, strict=True):
        rows, ends = [], []
        for name in ("D1c", "D1g", "D2", "D3", "D4"):
            st = STYLE[name]
            recs = [data["points"][_sweep_name(a, g)]["designs"] for a in sweep]
            ys = [_gs(rec.get(name)) for rec in recs]
            cells = [_cell(rec, name) for rec in recs]
            pts = [(x, y) for x, y in zip(xs, ys, strict=True) if y is not None]
            if pts:
                ax.plot(
                    *zip(*pts, strict=True),
                    color=st["color"],
                    marker=st["marker"],
                    ls=st["ls"],
                    label=st["label"],
                )
                ends.append((name, *pts[-1]))
            rows.append([name] + cells)
            summary["limits"][f"{name}@{g:g}"] = ys
            summary["limits_cells"][f"{name}@{g:g}"] = cells
        panels.append((ax, ends))
        ax.set_xticks(xs)
        ax.set_xticklabels(["none" if a is None else f"{a:g}" for a in sweep])
        ax.set_xlabel("leakage-ratio limit [dB]")
        ax.set_title(f"SINDR target {g:g} dB")
        md.append(f"Target {g:g} dB; G_s in dB:\n")
        md.append(_table(["design"] + ["none" if a is None else f"{a:g} dB" for a in sweep], rows))
        md.append("")
    axes[0][0].set_ylabel("illumination $G_s$ [dB rel. $N^2 P_{sat}$]")
    axes[0][-1].legend(fontsize=7, loc="lower left")
    _place_labels(fig, panels)
    fig.savefig(out / "fig_limits.png")
    plt.close(fig)
    md.append("![limits](fig_limits.png)\n")
    rows = []
    for a in sweep:
        lim = data["points"][_sweep_name(a, gammas[0])]["limits"]
        shaped = [lim.get(k) for k in ("p_out_gauss_shaped", "p_out_ce_shaped")]
        rows.append(
            ["none" if a is None else f"{a:g}", _f(lim["gauss_drive_db"]), _f(lim["ce_obo_db"])]
            + [_f(_db(lim["p_out_max"]))]
            + ["not stored" if not v else _f(_db(v)) for v in shaped]
            + [
                BINDING[lim["signals"][k]["binding"]] if lim.get("signals") else "not stored"
                for k, _ in SIGNALS
            ]
        )
    md.append(
        "Drive limits that follow from each leakage limit (Rapp, s = 2). The back-off and the largest "
        "output power of the constant envelope are symbol-rate design values; the two columns after them are "
        "the mean output powers of the pulse-shaped signals at the same drives:\n"
    )
    head = [
        "limit [dB]",
        "Gaussian mean drive [dB]",
        "constant-envelope back-off, design value [dB]",
    ]
    head += ["largest output power, design value [dB]", "Gaussian output, pulse shaped [dB]"]
    head += ["constant-envelope output, pulse shaped [dB]", "rule that stops the Gaussian signal"]
    md.append(_table([*head, "rule that stops the constant envelope"], rows))
    md.append("")

    # the same sweep at waveform level, with the clip-and-filter baseline
    if not any("D2c" in p["designs"] for p in data["points"].values()):
        return
    names = ("D2", "D2c", "D4")
    fig, axes = plt.subplots(
        1, len(gammas), figsize=(4.2 * len(gammas), 3.5), squeeze=False, layout="constrained"
    )
    summary["limits_shaped"] = {}
    panels, d2c_diff, d2c_recs = [], [], []
    for ax, g in zip(axes[0], gammas, strict=True):
        rows, ends = [], []
        for name in names:
            st = STYLE[name]
            ys, sindr, cells = [], [], []
            for a in sweep:
                rec = data["points"][_sweep_name(a, g)]["designs"]
                sh = _shaped_of(rec, name)
                cells.append(_mark(rec, name) if sh is None else _f(_db(sh["gs_matched"])))
                if name == "D2c" and sh is not None:
                    d2c_diff.append(sh["min_sindr_db"] - g)
                    d2c_recs.append(rec[name])
                ys.append(None if sh is None else _db(sh["gs_matched"]))
                sindr.append(None if sh is None else sh["min_sindr_db"])
            pts = [(x, y) for x, y in zip(xs, ys, strict=True) if y is not None]
            if pts:
                ax.plot(
                    *zip(*pts, strict=True),
                    color=st["color"],
                    marker=st["marker"],
                    label=st["label"],
                )
                ends.append((name, *pts[-1]))
            rows.append([name, "G_s in-band [dB]"] + cells)
            rows.append([name, "achieved SINDR [dB]"] + [_f(v) for v in sindr])
            summary["limits_shaped"][f"{name}@{g:g}"] = {"gs_db": ys, "sindr_db": sindr}
        panels.append((ax, ends))
        ax.set_xticks(xs)
        ax.set_xticklabels(["none" if a is None else f"{a:g}" for a in sweep])
        ax.set_xlabel("leakage-ratio limit [dB]")
        ax.set_title(f"SINDR target {g:g} dB, after pulse shaping")
        md.append(f"After pulse shaping, target {g:g} dB:\n")
        md.append(
            _table(
                ["design", "quantity"] + ["none" if a is None else f"{a:g} dB" for a in sweep], rows
            )
        )
        md.append("")
    axes[0][0].set_ylabel("in-band illumination [dB rel. $N^2 P_{sat}$]")
    axes[0][-1].legend(fontsize=7, loc="lower left")
    _place_labels(fig, panels)
    fig.savefig(out / "fig_limits_shaped.png")
    plt.close(fig)
    md.append("![limits shaped](fig_limits_shaped.png)\n")
    text = "In this figure the designs are not at exactly the same rate: D2 and D4 " + (
        "meet the target on the calibration measurement, which for D2 is another block than the one shown "
        "(see the achieved SINDR rows). D2 exceeds the target where only its back-off and its margin can "
        "lower the error-vector magnitude. "
        if calibrated
        else "were designed at symbol rate and land where the shaped signal takes them (see the achieved "
        "SINDR rows). "
    )
    if d2c_diff:
        short = [-v for v in d2c_diff if v < -SLACK_DB - 1e-9]
        text += d2c_protocol(d2c_validation(d2c_recs)) + " On the reported block it "
        if short:
            text += (
                f"falls short of the target at {len(short)} of {len(d2c_diff)} points, by up to "
                f"{_up(max(short))} dB, "
            )
        else:
            text += f"meets the target at all {len(d2c_diff)} points "
        text += f"and exceeds it by up to {_up(max(0.0, max(d2c_diff)))} dB. "
        summary["limits_d2c"] = {
            "points": len(d2c_diff),
            "missed": len(short),
            "worst_shortfall_db": max(short, default=0.0),
            "largest_excess_db": max(0.0, max(d2c_diff)),
        }
        if calibrated:
            text += _d2c_resolution_note() + " "
    text += (
        "The table of differences at equal achieved rate in the fronts section is the like-for-like "
        "comparison.\n"
    )
    md.append(text)


# --------------------------------------------------------------------------- other quality limit


EVM16_TITLE = "## Sensitivity to the modulation-quality limit (16QAM, 12.5 %)\n"
EVM16_KEYS = ("qpsk", "16qam")  # keys of the two limits in the summary, the main one first


def _without_evm(limits: dict | None) -> dict:
    """Stored drive limits without the error-vector magnitude rule."""
    lim = dict(limits or {})
    lim["emission"] = {k: v for k, v in (lim.get("emission") or {}).items() if k != "evm_max"}
    return lim


def _same_but_evm(a: dict, b: dict) -> bool:
    """Whether two stored fronts differ in the error-vector magnitude rule only: the same case,
    seed, targets, drive limits and bounds."""

    def bounds(fr):
        return [
            (p["gamma_db"], n, r.get("feasible"), r.get("gs"))
            for p in fr["points"]
            for n, r in sorted(p["designs"].items())
            if n in BOUNDS
        ]

    return (
        a["spec"] == b["spec"]
        and a.get("run") == b.get("run")
        and _without_evm(a.get("limits")) == _without_evm(b.get("limits"))
        and bounds(a) == bounds(b)
    )


def evm16_facts(main: dict, other: dict) -> dict:
    """One case under two limits of the error-vector magnitude: gaps, levels and points with a design.

    ``gaps``: every difference both fronts have (:func:`front_gaps`), each over its own common range.
    ``levels``: per level the lowest rate that all fronts named there cover under both limits, and the
    illumination of each at this rate. ``targets``: per design the number of targets with a design and
    the number of these at which the rule binds, as computed. ``above_main``: per design the largest
    value of its front under the tighter limit minus that under the main one, after pulse shaping: at
    equal rate (``db``, ``rate``) and at the same target (``at_target_db``, None without a common one).
    """
    pair = dict(zip(EVM16_KEYS, (main, other), strict=True))
    gaps = {k: front_gaps(fr) for k, fr in pair.items()}
    out = {
        "evm_max": {k: _evm_rule(fr.get("limits")) for k, fr in pair.items()},
        "same_but_evm": _same_but_evm(main, other),
        "gaps": {
            label: {k: gaps[k][label] for k in EVM16_KEYS}
            for label, g in gaps[EVM16_KEYS[0]].items()
            if g and gaps[EVM16_KEYS[1]].get(label)
        },
        "levels": {},
        "targets": {},
        "above_main": {},
    }
    names = [{n for p in fr["points"] for n in p["designs"]} for fr in pair.values()]
    shared = sorted(n for n in names[0] & names[1] if n.split("@")[0] in READ_FROM_ABOVE)
    for level in ("symbol rate", "shaped"):
        curves = {
            n: {k: _series(fr, n, level == "shaped") for k, fr in pair.items()} for n in shared
        }
        curves = {n: c for n, c in curves.items() if all(c.values())}
        if not curves:
            continue
        rate = max(q[0][0] for c in curves.values() for q in c.values())
        out["levels"][level] = {"rate": rate} | {
            n: {
                k: float(np.interp(rate, [p[0] for p in q], [p[1] for p in q]))
                for k, q in c.items()
            }
            for n, c in curves.items()
        }
    for n in shared:
        tight, wide = (_series(fr, n, True) for fr in (other, main))
        ends = _common_range(tight, wide)
        if ends is not None:
            rates = _rate_grid(*ends, tight, wide)
            y = [np.interp(rates, *zip(*[p[:2] for p in q], strict=True)) for q in (tight, wide)]
            found = _summary_of(rates, y[0] - y[1])
            values = [{t: y for _, y, t, _ in q if t is not None} for q in (tight, wide)]
            same = [values[0][t] - values[1][t] for t in values[0].keys() & values[1].keys()]
            out["above_main"][n] = {
                "db": found["max"],
                "rate": found["max_at"],
                "at_target_db": float(max(same)) if same else None,
            }
        recs = {k: [p["designs"].get(n) for p in fr["points"]] for k, fr in pair.items()}
        out["targets"][n] = {
            k: {
                "with_design": sum(bool(r and r.get("feasible")) for r in rs),
                "rule_binds": sum(bool(r and r.get("feasible")) and _evm_binds(r) for r in rs),
                "of": len(rs),
            }
            for k, rs in recs.items()
        }
    return out


def _evm16_figure(cases: dict, path: Path) -> None:
    """Fronts under the tighter limit, with those of the main limit as thin dotted lines."""
    fig, axes = plt.subplots(
        2, len(cases), figsize=(4.2 * len(cases), 7.0), squeeze=False, layout="constrained"
    )
    panels = []
    for j, (main, other) in enumerate(cases.values()):
        for ax, shaped in zip(axes[:, j], (False, True), strict=True):
            for name in ("D2", "D3", "D4"):
                pts = _series(main, name, shaped)
                ax.plot(
                    [p[0] for p in pts],
                    [p[1] for p in pts],
                    color=STYLE[name]["color"],
                    ls=":",
                    lw=1.2,
                )
            panels.append((ax, _front_axes(ax, other, shaped=shaped)))
            ax.plot([], [], color=MUTED, ls=":", lw=1.2, label="same design, QPSK limit")
        axes[0][j].set_title(_title(other).replace(", Rapp", ",\nRapp"), fontsize=8)
        axes[1][j].set_title("after pulse shaping", fontsize=8)
    for row, label in zip(axes, ("symbol rate", "in-band, shaped"), strict=True):
        row[0].set_ylabel(f"illumination $G_s$, {label} [dB]")
    handles = axes[0][0].get_legend_handles_labels()
    fig.legend(*handles, fontsize=7, loc="outside lower center", ncols=3)
    _place_labels(fig, panels)
    fig.savefig(path)
    plt.close(fig)


def _evm16_order_text(facts: dict) -> str:
    """Whether the sign of a difference between two designs depends on the limit."""
    changed, compared = [], 0
    plain, unresolved, with_d4 = True, True, False
    for case, f in facts.items():
        for label, g in f["gaps"].items():
            a, b = label.split(" ")[0], label.split(" ")[2].rstrip(",")
            if a in BOUNDS or b in BOUNDS:
                continue
            cap = label.partition(" at DC ")[2].split(",")[0]
            tag = f"@dc{float(cap):.2f}" if cap else ""
            short = [f["above_main"].get(n + tag, {}).get("db", 0.0) for n in (a, b)]
            for where in ("low", "middle", "high"):
                x, y = (g[k][where] for k in EVM16_KEYS)
                if x is None or y is None:
                    continue
                compared += 1
                if x * y < 0 and min(abs(x), abs(y)) >= 0.005:
                    at = "end" if where == "high" else where
                    changed.append(f"{label} in `{case}`, {at} ({_f(x)} and {_f(y)} dB)")
                    plain &= bool(cap) or "per unit DC power" in label or "resized" in label
                    size = max([*short, resolved_by_seeds(where, case) if "D4" in (a, b) else 0.0])
                    unresolved &= min(abs(x), abs(y)) <= size
                    with_d4 |= "D4" in (a, b)
    if not compared:
        return ""
    text = (
        f"Of the {compared} low, middle and end values of differences between D2, D3 and D4 that exist "
        "under both limits, "
    )
    if not changed:
        return text + "none changes its sign (values below 0.005 dB are not counted as a sign)."
    text += f"{len(changed)} change the sign (QPSK and 16QAM limit): " + "; ".join(changed) + "."
    if plain:
        text += (
            " The differences in illumination at equal rate without a DC cap, on amplifiers of fixed size, "
            "all keep their sign."
        )
    if unresolved:
        text += (
            " In each change listed, at least one of the two values is no larger than what the searches "
            "leave open: the shortfall of the QPSK front named in the next paragraph"
        )
        if with_d4:
            (lo, hi), (a, b) = D4_SEED_SPREAD_DB, D4_SEED_SPREAD_HIGHER_DB
            text += (
                f", or for D4 its spread over design seeds, {lo:g} to {hi:g} dB at low targets of these two "
                f"cases (DEC-45) and, for the design that a front takes, {a:g} to {b:g} dB at their compared targets above "
                "0 dB (from `alphabet/alphabet.json`), measured with the QPSK limit only"
            )
        text += ". These changes do not show a different order of the designs."
    return text


def _evm16_search_text(facts: dict) -> str:
    """How far a front under the tighter limit lies above the one under the wider limit."""
    above, between = [], False
    for case, f in facts.items():
        for n, v in f["above_main"].items():
            if v["db"] < 0.005:
                continue
            same = v["at_target_db"]
            only = same is not None and same < 0.005
            between |= only
            t = f"{n} in `{case}` by {_up(v['db'])} dB at {v['rate']:.2f} bit/s/Hz"
            if same is not None and same - v["db"] >= 0.005:
                t += f" and by {_up(same)} dB at the same target"
            above.append((v["db"], t + (" (between targets only)" if only else "")))
    text = (
        "A design that keeps the 16QAM limit keeps the QPSK limit too, so a front under the QPSK limit "
        "would lie nowhere below the one under the 16QAM limit if both searches found the best design, "
        "every value were free of scatter and the fronts were known between their stored points. After "
        "pulse shaping and at equal rate "
    )
    if not above:
        return text + "this holds for all fronts."
    above.sort(key=lambda e: -e[0])
    text += "it lies below, at most: " + "; ".join(t for _, t in above) + "."
    if between:
        text += (
            " `Between targets only`: at no common target is the QPSK front lower, so the straight line "
            "between two of its points is the cause, not the search."
        )
    return text + " Changes between the two limits of this size are not resolved."


def report_evm16(
    fronts: dict, other: dict, source: Path, out: Path, md: list, summary: dict
) -> None:
    """The main cases under the error-vector magnitude limit of 16QAM next to the main results."""
    md.append(EVM16_TITLE)
    cases = {n: (fronts[n], fr) for n, fr in other.items() if n in fronts}
    cases = dict(
        sorted(cases.items(), key=lambda c: _is_ku(c[1][0]["spec"]))
    )  # S band before Ku band
    if not cases:
        md.append(f"Not available in this run: no front of a reported case in `{source}`.\n")
        return
    facts = summary["evm16qam"] = {n: evm16_facts(*pair) for n, pair in cases.items()}

    def pct(key):
        found = sorted({f["evm_max"][key] for f in facts.values() if f["evm_max"][key] is not None})
        return " / ".join(f"{100 * v:g} %" for v in found) or "no limit"

    heads = [f"QPSK, {pct('qpsk')}", f"16QAM, {pct('16qam')}"]
    md.append(
        f"The fronts of {', '.join(f'`{n}`' for n in cases)} were computed again with the "
        f"error-vector magnitude limit of 16QAM ({pct('16qam')}) in place of that of QPSK "
        f"({pct('qpsk')}); the files are in `{source}`. The rates are "
        "`log2(1 + SINDR)` as before and no 16QAM signal is simulated. The bounds do not know the rule and "
        "are the same under both limits. The clipping baseline D2c was not run with this limit. The "
        "fronts are read by the same rule as those above.\n"
    )
    differ = [n for n, f in facts.items() if not f["same_but_evm"]]
    md.append(
        (
            "Case, seed, targets, drive limits and bounds are the same in both sets of files"
            if not differ
            else "**The files of "
            + ", ".join(f"`{n}`" for n in differ)
            + " differ in more than this limit (case, seed, targets, drive limits or bounds)**"
        )
        + ".\n"
    )
    _evm16_figure(cases, out / "fig_evm16qam.png")
    md.append(
        "Fronts under the 16QAM limit at symbol rate (top) and after pulse shaping (bottom); the thin "
        "dotted lines are D2, D3 and D4 under the QPSK limit. Hollow markers are defined as in the figures "
        "above, with the 16QAM limit as the rule.\n"
    )
    md.append("![evm16qam](fig_evm16qam.png)\n")
    rows = [
        [case, n]
        + [f"{t[k]['with_design']} of {t[k]['of']}" for k in EVM16_KEYS]
        + [f"{t[k]['rule_binds']} of {t[k]['with_design']}" for k in EVM16_KEYS]
        for case, f in facts.items()
        for n, t in f["targets"].items()
    ]
    md.append("Targets with a design, and at how many of these the rule binds, as computed:\n")
    md.append(
        _table(
            ["case", "design"]
            + [f"with a design ({h})" for h in heads]
            + [f"rule binds at ({h})" for h in heads],
            rows,
        )
    )
    md.append("")
    rows = [
        [case, level, _f(v["rate"], 3), n]
        + [_f(v[n][k]) for k in EVM16_KEYS]
        + [_f(v[n]["16qam"] - v[n]["qpsk"])]
        for case, f in facts.items()
        for level, v in f["levels"].items()
        for n in v
        if n != "rate"
    ]
    md.append(
        "Illumination of each front at the lowest common rate, here the lowest rate that all fronts "
        "of the case in this table cover under both limits:\n"
    )
    head = ["case", "level", "rate [bit/s/Hz]", "front of", *(f"G_s, {h} [dB]" for h in heads)]
    md.append(_table([*head, "change [dB]"], rows))
    md.append("")
    rows = []
    for case, f in facts.items():
        for label, g in f["gaps"].items():
            q = [g[k] for k in EVM16_KEYS]
            level = "shaped" if label.endswith(", shaped") else "symbol rate"
            rows.append(
                [case, label.removesuffix(", shaped"), level]
                + [f"{_f(v['from_rate'])} to {_f(v['to_rate'])}" for v in q]
                + [
                    " / ".join(_f(v[at]) for v in q)
                    for at in ("low", "middle", "high", "max", "min")
                ]
            )
    md.append(
        "Differences in illumination at equal minimum rate; before the stroke under the QPSK limit, after "
        "it under the 16QAM limit. The columns are those of the table of differences above, and each "
        "value belongs to the common range of its own pair under its own limit: where the two ranges "
        "differ, the middle and above all the end values are at different rates. A dash: the "
        "resized design does not reach the rate.\n"
    )
    md.append(
        _table(
            ["case", "difference", "level", "range, QPSK [bit/s/Hz]", "range, 16QAM [bit/s/Hz]"]
            + [f"{x} [dB]" for x in ("low", "middle", "end", "largest", "smallest")],
            rows,
        )
    )
    md.append("")
    md.extend(t + "\n" for t in (_evm16_order_text(facts), _evm16_search_text(facts)) if t)


# --------------------------------------------------------------------------- pattern


def _pattern_choice(data: dict) -> tuple[str, str]:
    """(case, design) of the pattern figure: the largest distortion share, on-direction cases first.

    The case without emission limit is preferred, because the distortion is largest there.
    """
    cases = [c for c in data if c.startswith("on_free")] or [c for c in data if c.startswith("on")]
    options = [(c, n) for c in cases or data for n in data[c]["designs"]]
    return max(options, key=lambda o: data[o[0]]["designs"][o[1]]["distortion_share_of_radiated"])


def _meets(req: dict) -> str:
    """Which requirements a design meets as measured, as text of a table cell."""
    parts = [f"target {'met' if req['meets_target'] else 'missed'}"]
    if req["meets_rule"] is not None:
        parts.append(f"rule {'met' if req['meets_rule'] else 'missed'}")
    return ", ".join(parts)


def pattern_requirements(data: dict) -> str:
    """Sentences on what the designs of the pattern section were made for, from the stored file."""
    recs = [d for rec in data.values() for d in rec["designs"].values()]
    if not all("requirements" in d for d in recs):
        return (
            "D2 and D3 of this section are made at symbol rate under the drive caps alone; neither the "
            "pulse-shaped SINDR nor the error-vector magnitude is enforced. "
        )
    rule = next((v for d in recs if (v := d["requirements"]["rule"]) is not None), None)
    text = (
        "D2 and D3 are made and calibrated like those of the fronts: they meet the SINDR target after pulse "
        "shaping"
        + (
            f" and, in the cases with emission rules, an error-vector magnitude of at most {100 * rule:g} %"
            if rule
            else ""
        )
        + ". `D2 naive` is held to neither; the table shows what every design measures on the calibration "
        "block. "
    )
    missing = [
        f"{name} in `{case}` ({reason})"
        for case, rec in data.items()
        for name, reason in rec.get("missing", {}).items()
    ]
    return text + (f"For {', '.join(missing)}: {BUDGET_TEXT}. " if missing else "")


def report_pattern(data: dict, out: Path, md: list) -> None:
    md.append("## Where the distortion goes\n")
    rows = []
    measured = all("requirements" in d for rec in data.values() for d in rec["designs"].values())
    for case, rec in data.items():
        for name, d in rec["designs"].items():
            rows.append(
                [
                    case,
                    name,
                    _f(d["min_sindr_db"]),
                    _f(d["obo_db"]),
                    _f(_db(d["gs"])),
                    _f(_db(d["gs_linear_part"])),
                    _f(_db(max(d["gs_distortion_part"], 1e-12))),
                    _f(100 * d["distortion_share_of_radiated"], 1),
                    _f(max(d["distortion_to_noise_at_users_db"]), 1),
                    _f(d["distortion_peak_over_linear_peak_db"], 1),
                ]
            )
            if measured:
                req = d["requirements"]
                rows[-1] += [_f(req["sindr_measured_db"]), _f(100.0 * req["evm_measured"], 1)]
                rows[-1].append(_meets(req))
    case, name = _pattern_choice(data)
    share = data[case]["designs"][name]["distortion_share_of_radiated"]
    md.append(
        "Two users at ±0.9 beamwidths on the x axis; the sensing direction is on the third-order "
        "product of the two user beams (`on`, 2.7 beamwidths on the x axis) or away from it (`off`, "
        "2.7 beamwidths on the y axis). `aclr`: drive limited by the emission rules (leakage ratio and mask); `free`: 10 dB "
        "overdrive allowed. The number after the name is the SINDR target in dB. `D2 naive` is the "
        "ideal-amplifier design fed to the inputs with its per-element limit at saturation. "
        + pattern_requirements(data)
        + "The "
        f"figure shows {name} in case `{case}`, the entry with the largest distortion share "
        f"({100 * share:.1f} % of the radiated power) among the cases of that kind.\n"
    )
    md.append(
        _table(
            [
                "case",
                "design",
                "min SINDR [dB]",
                "OBO [dB]",
                "G_s total [dB]",
                "G_s linear part [dB]",
                "G_s distortion part [dB]",
                "distortion share of radiated power [%]",
                "distortion over noise at worst user [dB]",
                "distortion peak over linear peak [dB]",
            ]
            + (
                ["SINDR after pulse shaping [dB]", "EVM after pulse shaping [%]", "requirements"]
                if measured
                else []
            ),
            rows,
        )
    )
    md.append("")
    rec = data[case]
    d = rec["designs"][name]
    axis = np.asarray(rec["axis_bw"])
    lin, dis = np.asarray(d["pattern_linear"]), np.asarray(d["pattern_distortion"])
    peak = lin.max()
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.4), sharey=True)
    for ax, pat, title in zip(axes, (lin, dis), ("linear part", "distortion"), strict=True):
        z = np.clip(_db(np.maximum(pat, 1e-12) / peak), -50, 0).T
        im = ax.pcolormesh(axis, axis, z, cmap="Blues", vmin=-50, vmax=0, shading="auto")
        ax.grid(False)
        u = np.asarray(rec["users_bw"])
        t = np.asarray(rec["target_bw"])
        ax.plot(u[:, 0], u[:, 1], "o", mfc="none", mec=INK, ms=8, label="users")
        ax.plot(
            t[0], t[1], "s", mfc="none", mec="#f47230", ms=9, mew=1.6, label="sensing direction"
        )
        ax.set_title(f"{title} ({name.split(' (')[0]}, target {rec['gamma_db']:g} dB)")
        ax.set_xlabel("$u_x$ offset [beamwidths]")
    axes[0].set_ylabel("$u_y$ offset [beamwidths]")
    axes[0].legend(fontsize=7, loc="upper left")
    fig.colorbar(im, ax=axes, label="dB relative to the peak of the linear part", shrink=0.9)
    fig.savefig(out / "fig_pattern.png")
    plt.close(fig)
    md.append("![pattern](fig_pattern.png)\n")


# --------------------------------------------------------------------------- robustness


def _evm_cell(sh: dict) -> str:
    return "–" if sh.get("evm_max") is None else _f(100.0 * sh["evm_max"], 1)


def robustness_requirements(rec: dict) -> str:
    """Sentences on what the designs of one operating point of the checks were made for."""
    if "calibrated" not in rec:
        return (
            "The designs of this operating point are made at symbol rate under the drive caps alone; neither "
            "the pulse-shaped SINDR nor a limit on the error-vector magnitude is enforced."
        )
    rule, parts, absent = rec["evm_rule"], [], []
    for name, e in rec["calibrated"].items():
        if not e["feasible"]:
            absent.append(f"{name} ({e.get('reason', NO_REASON)})")
            continue
        evm = (e.get("evm") or {}).get("calibration_measured")
        parts.append(
            f"{name} {e['calibration']['sindr_measured_db']:.2f} dB"
            + (f" and {100 * evm:.1f} %" if evm is not None else "")
        )
    text = (
        "D2 and D3 are made and calibrated like those of the fronts: they meet the SINDR target"
        + (f" and an error-vector magnitude of at most {100 * rule:g} %" if rule else "")
        + " after pulse shaping on the calibration measurement"
        + (f" ({'; '.join(parts)})" if parts else "")
        + ". "
    )
    if absent:
        text += f"For {', '.join(absent)}: {BUDGET_TEXT}. "
    s = rec["constant_envelope"]["settings"]
    if not s["calibrated"]:
        return text + (
            "The constant-envelope blocks are made for the target at symbol rate and at the amplitude of the "
            "drive cap; they are not held to the target or to a rule after pulse shaping."
        )
    limit = s["evm_limit"]
    return text + (
        "The constant-envelope blocks have other lengths, numbers and alphabets than the calibrated D4. They "
        f"take over its settings (SINDR aim {_f(s['sindr_aim_db'])} dB, "
        + (f"own error-vector magnitude at most {100 * limit:.1f} %, " if limit else "")
        + f"{s['amplitude_factor']:g} times the amplitude of the drive cap) and are not calibrated again, so a "
        "block can miss the target or the rule after pulse shaping; the tables show what was measured."
    )


def report_robustness(data: dict, out: Path, md: list, summary: dict) -> None:
    md.append("## Checks of the modelling assumptions\n")
    summary["robustness"] = {}
    for key, rec in data.items():
        md.append(
            f"### Operating point: SINDR target {rec['gamma_db']:g} dB ({rec.get('limits', '')})\n"
        )
        md.append(robustness_requirements(rec) + "\n")
        rows = [
            [r["qmax"], r["order"], f"{_db(r['gs']):.4f}", f"{r['min_sindr_db']:.4f}"]
            for r in rec["truncation"]
        ]
        md.append("Series truncation (D3 point):\n")
        md.append(_table(["q_max", "quadrature order", "G_s [dB]", "min SINDR [dB]"], rows))
        md.append("")
        rows = []
        worst = 0.0
        for name, kinds in rec["time_domain"].items():
            for kind, v in kinds.items():
                rows.append([name, kind, f"{_db(v['gs']):.3f}", f"{v['min_sindr_db']:.3f}"])
                if kind == "gaussian":
                    worst = max(worst, abs(v["min_sindr_db"] - kinds["model"]["min_sindr_db"]))
        summary["robustness"][key] = {"model_vs_time_domain_sindr_db": worst}
        md.append("Analytical model against time-domain simulation at one sample per symbol:\n")
        md.append(_table(["design", "symbols", "G_s [dB]", "min SINDR [dB]"], rows))
        md.append("")
        rows = []
        for name, v in rec["pulse_shaped"].items():
            s, w = v["symbol_rate"], v["shaped"]
            rows.append(
                [
                    name,
                    f"{_db(s['gs']):.2f}",
                    f"{_db(w['gs']):.2f}",
                    f"{_db(w['gs_matched']):.2f}",
                    f"{s['min_sindr_db']:.2f}",
                    f"{w['min_sindr_db']:.2f}",
                    _f(w.get("aclr_db"), 1),
                    f"{s['dc_load']:.3f}",
                    f"{w['dc_load']:.3f}",
                    _evm_cell(w),
                ]
            )
        md.append(
            "Pulse shaping (root-raised cosine, roll-off 0.25, 8 samples per symbol), linear designs:\n"
        )
        md.append(
            _table(
                [
                    "design",
                    "G_s symbol rate [dB]",
                    "G_s shaped, total [dB]",
                    "G_s shaped, in-band [dB]",
                    "SINDR symbol rate [dB]",
                    "SINDR shaped [dB]",
                    "ACLR [dB]",
                    "DC symbol rate",
                    "DC shaped",
                    "EVM shaped [%]",
                ],
                rows,
            )
        )
        md.append("")
        rows = []
        for ref, v in rec.get("d2_reference", {}).items():
            if not v.get("feasible"):
                rows.append([ref, "no feasible point", *["–"] * 7])
                continue
            rows.append(
                [
                    ref,
                    f"{_db(v['gs']):.2f}",
                    f"{v['min_sindr_db']:.2f}",
                    f"{v['mean_drive_db']:.2f}",
                    f"{v['max_drive_db']:.2f}",
                    _f(v["shaped"].get("aclr_db"), 1),
                ]
            )
            req = v.get("requirements")
            rows[-1] += (
                [_f(req["sindr_measured_db"]), _f(100.0 * req["evm_measured"], 1), _meets(req)]
                if req
                else ["not stored"] * 3
            )
        if rows:
            md.append(
                "The two ways of driving a distortion-unaware design (`output`: drive compensates "
                "the gain compression and respects the drive limit; `input`: design fed to the "
                "inputs, any back-off down to 6 dB of overdrive)"
                + (
                    ". `output` is the calibrated D2; `input` is the best design with the same SINDR aim and the "
                    "same limit on its own error-vector magnitude, and it is not calibrated itself"
                    if "calibrated" in rec
                    else ""
                )
                + ":\n"
            )
            md.append(
                _table(
                    [
                        "reference",
                        "G_s [dB]",
                        "min SINDR [dB]",
                        "mean drive [dB]",
                        "largest drive [dB]",
                        "ACLR shaped [dB]",
                        "SINDR after pulse shaping [dB]",
                        "EVM after pulse shaping [%]",
                        "requirements",
                    ],
                    rows,
                )
            )
            md.append("")
        ce = rec["constant_envelope"]
        rows = [
            [
                r["n_symbols"],
                r["feasible"],
                f"{_db(r['gs']):.3f}",
                f"{r['min_sindr_db']:.3f}",
                f"{r['seconds']:.0f}",
            ]
            for r in ce["block_length"]
        ]
        md.append("Constant envelope, block length (one block, best real scaling of the block):\n")
        md.append(_table(["symbols", "feasible", "G_s [dB]", "min SINDR [dB]", "seconds"], rows))
        md.append("")
        rows = [
            [
                r["blocks"],
                r["feasible"],
                f"{_db(r['gs']):.3f}",
                f"{r['min_sindr_db']:.3f}",
                ", ".join(f"{v:.2f}" for v in r["block_sindr_db"]),
                f"{r['shaped']['min_sindr_db']:.2f}",
                _f(r["shaped"].get("aclr_db"), 1),
                _evm_cell(r["shaped"]),
            ]
            for r in ce.get("pooled", [])
        ]
        if rows:
            md.append(
                "Constant envelope, blocks of 256 symbols that share one receiver scaling per user:\n"
            )
            md.append(
                _table(
                    [
                        "blocks",
                        "feasible",
                        "G_s [dB]",
                        "pooled SINDR [dB]",
                        "block SINDR [dB]",
                        "SINDR shaped [dB]",
                        "ACLR shaped [dB]",
                        "EVM shaped [%]",
                    ],
                    rows,
                )
            )
            md.append("")
        rows = [
            [r["kind"], r["feasible"], f"{_db(r['gs']):.3f}", f"{r['min_sindr_db']:.3f}"]
            for r in ce["alphabet"]
        ]
        md.append("Constant envelope, finite alphabets (256 symbols, not orthogonalised):\n")
        md.append(_table(["symbols", "feasible", "G_s [dB]", "min SINDR [dB]"], rows))
        md.append("")
        s = ce["symbol_rate"]
        rows = [
            [
                "symbol rate (design)",
                f"{s['symbol_rate_drive_db']:.2f}",
                f"{_db(s['gs']):.2f}",
                "–",
                f"{s['min_sindr_db']:.2f}",
                "–",
                f"{s['dc_load']:.3f}",
            ]
        ]
        for r in ce["shaped"]:
            rows.append(
                [
                    "pulse shaped",
                    f"{r['drive_db']:g}",
                    f"{_db(r['gs']):.2f}",
                    f"{_db(r['gs_matched']):.2f}",
                    f"{r['min_sindr_db']:.2f}",
                    _f(r.get("aclr_db"), 1),
                    f"{r['dc_load']:.3f}",
                ]
            )
        md.append("Constant envelope after pulse shaping, against the mean input drive:\n")
        md.append(
            _table(
                [
                    "case",
                    "drive [dB rel. saturation]",
                    "G_s total [dB]",
                    "G_s in-band [dB]",
                    "min SINDR [dB]",
                    "ACLR [dB]",
                    "DC load",
                ],
                rows,
            )
        )
        md.append("")
    # figure for the last operating point: three measures, three panels, one series
    ce = rec["constant_envelope"]
    x = [r["drive_db"] for r in ce["shaped"]]
    st = STYLE["D4"]
    panels = (
        ("min_sindr_db", "minimum SINDR [dB]", ce["symbol_rate"]["min_sindr_db"]),
        ("gs_matched", "in-band illumination $G_s$ [dB]", _db(ce["symbol_rate"]["gs"])),
        ("aclr_db", "leakage ratio [dB]", None),
    )
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.0))
    for ax, (field, label, ref) in zip(axes, panels, strict=True):
        y = [r.get(field) for r in ce["shaped"]]
        y = [np.nan if v is None else _db(v) if field == "gs_matched" else v for v in y]
        ax.plot(x, y, color=st["color"], marker=st["marker"], label="D4 after pulse shaping")
        if ref is not None:
            ax.axhline(ref, color=MUTED, ls="--", lw=1.2, label="symbol-rate design value")
        else:
            limit = _aclr(rec["spec"])
            ax.axhline(limit, color=MUTED, ls="--", lw=1.2, label=f"leakage limit, {limit:g} dB")
            ax.set_ylim(top=60)
        ax.set_xlabel("mean input drive [dB rel. saturation]")
        ax.set_ylabel(label)
        ax.legend(fontsize=7)
    fig.suptitle(
        f"Constant envelope and pulse shaping, SINDR target {rec['gamma_db']:g} dB",
        fontsize=9.5,
        fontweight="bold",
    )
    fig.savefig(out / "fig_shaped.png")
    plt.close(fig)
    md.append("![shaped](fig_shaped.png)\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--data", type=Path, default=Path("results/c3/data"))
    parser.add_argument("--out", type=Path, default=Path("results/c3"))
    parser.add_argument(
        "--data-evm16qam",
        type=Path,
        help="fronts computed with the 16QAM limit (default: the data directory's name with _evm16qam)",
    )
    args = parser.parse_args(argv)
    source16 = args.data_evm16qam or args.data.with_name(args.data.name + "_evm16qam")
    args.out.mkdir(parents=True, exist_ok=True)
    md = [
        "# C3 results\n",
        "Generated by `scripts/c3_report.py` from the files in `" + str(args.data) + "`. "
        "The model, the designs D0–D4 and the experiments are defined in "
        "`docs/c3/FORMULATION.md`.\n",
    ]
    summary = {}
    missing = []
    b1 = _load(args.data / "b1_per_element.json")
    fronts = {p.stem[len("front_") :]: _load(p) for p in sorted(args.data.glob("front_*.json"))}
    limits = _load(args.data / "limits.json")
    pattern = _load(args.data / "pattern.json")
    robust = _load(args.data / "robustness.json")
    parts = (("b1", b1), ("fronts", fronts), ("limits", limits), ("pattern", pattern))
    for name, obj in (*parts, ("robustness", robust)):
        if not obj:
            missing.append(name)
    if missing:
        md.append("**Not available in this run:** " + ", ".join(missing) + ".\n")
    if b1:
        report_b1(b1, args.out, md, summary)
    if fronts:
        report_checks(fronts, limits, md, summary)
        report_health(fronts, limits, md, summary)
        report_leakage(fronts, robust, md, summary)
        report_calibration(fronts, limits, md, summary)
        report_fronts(fronts, args.out, md, summary, limits)
        fronts16 = {
            p.stem[len("front_") :]: _load(p) for p in sorted(source16.glob("front_*.json"))
        }
        report_evm16(fronts, fronts16, source16, args.out, md, summary)
    if limits:
        report_limits(limits, args.out, md, summary)
    if pattern:
        report_pattern(pattern, args.out, md)
    if robust:
        report_robustness(robust, args.out, md, summary)
    (args.out / "RESULTS.md").write_text("\n".join(md) + "\n")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(f"wrote {args.out / 'RESULTS.md'} ({len(missing)} parts missing)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
