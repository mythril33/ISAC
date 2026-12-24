"""Detection tables and figures of candidate C3 from the stored sensing records.

    uv run python scripts/c3_detection.py [--data results/c3/data] [--out results/c3/detection]

Reads the "sensing" records that ``c3_experiments.py`` stores with every pulse-shaped evaluation and
computes what ``docs/c3/DETECTION_MODEL.md`` (Section 9) asks for with ``satisac.post.detection``:
detection ratio, detection probability, loss against the matched bound and smallest detectable
cross section for each reference of the receiver, and the map over the direct-path level and the
gain of the reference antenna. Writes DETECTION.md, detection.json and fig_det_*.png. No design is
computed here. :func:`report_detection` adds the same section to another report.

Designs are compared at stored operating points with the same user SINDR target; nothing is read
between two points. The measured SINDR of every design is printed. A design that measures more than
``SINDR_TOL_DB`` from the target is marked and not ranked. The fronts of the results report can
take, at a target, another admissible design because it illuminates more: one of the family made for
a higher target, and for D2c also a D2 design made for this target or a higher one that meets the
leakage ratio and the mask on its reported block (:func:`c3_report.front_origin`). Here every design
stays the one of its own family made for the target (equal user SINDR, DEC-43), and a note names the
design the front takes. The readings of the emission rules are judged by
:mod:`satisac.post.emission`: a design that reads short of the leakage ratio or the mask is marked,
and ranked only if removing the shortfall would cost less output power than two designs must differ
by. With fewer than two ranked designs there is no order and no map. Two designs are
told apart by :func:`needed_margin`.
"""

import argparse
import dataclasses
import functools
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.optimize import isotonic_regression

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3_report as rep  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import colors, patheffects  # noqa: E402

from satisac import link  # noqa: E402
from satisac.post import detection as det  # noqa: E402
from satisac.post import emission  # noqa: E402

DESIGNS = ("D2", "D2c", "D3", "D4")  # fixed order in every table and figure
CORE = ("D2", "D3", "D4")  # the levels are targets at which all of these have a record
# A design that measures further from its target than this is marked and not ranked: the calibration
# ends within about 0.1 dB, the rest is for records measured on a short block only
SINDR_TOL_DB = 0.15
# Targets closer than this count as the same one (levels asked for by hand, different fronts)
SAME_TARGET_DB = 0.05
TIE_DB = emission.TIE_DB  # smaller differences are never ranked
PFA, PD = 1e-6, 0.9
G_D_DBI = (-10.0, 0.0, 10.0)  # gains towards the satellite of the tables
G_REF_DBI = (0.0, 10.0)  # gains of the reference antenna of the tables, next to "none" and "own"
CROSS_SECTIONS = (("small UAV", -12.81), ("vehicle", 11.25), ("30 dBsm", 30.0))
RANGES_M = (500.0, 1000.0, 5000.0, 10000.0)
INTERVALS_S = (0.01, 0.1, 1.0)
PATH_RATE_M_S = 400.0  # target motion behind the range-walk limit
# spec entries that change the positions, the symbols or the points of a front, but not the case
LAYOUT_KEYS = ("name", "offsets", "caps", "seed", "spacing_bw", "target_offset_bw", "rotation_deg")


@dataclass(frozen=True)
class Budget:
    """Echo budget of the absolute values. The comparison of designs does not depend on it."""

    r_r_m: float = 1000.0
    t_int_s: float = 0.1
    rcs_dbsm: float = -12.81
    losses_db: float = 5.0
    chi: float = 0.0


@dataclass(frozen=True)
class Receiver:
    """What a receiver has: the pairs (detector, canceller) it can choose from.

    ``g_ref``: gain of its reference antenna (dBi), "own" for the gain of its echo antenna, or None.
    ``level`` marks the second-order level, which is no receiver.
    """

    key: str
    label: str
    pairs: tuple
    g_ref: float | str | None = None
    level: bool = False


def _known(stream: str, g_ref) -> tuple:
    """Pairs open to a receiver that knows symbol streams, with or without a recording."""
    alone = ((stream, stream),)
    return alone if g_ref is None else (*alone, (stream, "R3n"), ("R3n", "R3n"))


def _gain_text(g_ref) -> str:
    if g_ref is None:
        return "no reference antenna"
    return "reference antenna " + ("like the echo antenna" if g_ref == "own" else f"{g_ref:g} dBi")


# symbol streams a receiver can know: key, reference of the record, label
KNOWN = (("data", "R1u", "user data"), ("streams", "R1s", "all streams"))


def receivers() -> list[Receiver]:
    """Receivers of the tables, in fixed order."""
    out = [Receiver("perfect", "perfect reference (R3, matched bound)", (("R3", "R3"),))]
    for name, stream, label in KNOWN:
        for g in (None, *G_REF_DBI, "own"):
            text = f"{label}, {_gain_text(g)}"
            out.append(Receiver(f"{name}/{_gain_key(g)}", text, _known(stream, g), g))
    for name, stream, label in KNOWN:
        for g in (*G_REF_DBI, "own"):
            text = f"mixed: recording cancels, {label} correlate, {_gain_text(g)}"
            out.append(Receiver(f"mixed/{name}/{_gain_key(g)}", text, ((stream, "R3n"),), g))
    for g in (*G_REF_DBI, "own"):
        text = f"recording only, {_gain_text(g)}"
        out.append(Receiver(f"recording/{_gain_key(g)}", text, (("R3n", "R3n"),), g))
    for key, ref, text in (
        ("input", "R1x", "amplifier inputs (R1x)"),
        ("model", "R2", "amplifier model, exact (R2)"),
        ("model/0.0", "R2a_0.0dB", "amplifier model, wrong smoothness"),
        ("model/0.5", "R2a_0.5dB", "amplifier model, wrong smoothness, drive 0.5 dB off"),
        ("model/1.0", "R2a_1.0dB", "amplifier model, wrong smoothness, drive 1 dB off"),
    ):
        out.append(Receiver(key, text, ((ref, ref),)))
    for g in (None, *G_REF_DBI, "own"):
        text = f"second-order level, user data, {_gain_text(g)}"
        out.append(Receiver(f"level/{_gain_key(g)}", text, (), g, True))
    return out


def _gain_key(g_ref) -> str:
    return "none" if g_ref is None else g_ref if g_ref == "own" else f"{g_ref:g}"


# --------------------------------------------------------------------------- stored points


def _db(x):
    with np.errstate(divide="ignore"):
        return 10.0 * np.log10(x)


@functools.cache
def _required_gamma(model: str = "swerling0") -> float:
    """Detection ratio for ``PD`` at ``PFA``; found by a root search, needed for every cell."""
    return det.required_gamma(PD, PFA, model)


def _payload(front: dict):
    """Payload of a case. Raises ValueError if the stored case is not the scenario of the package."""
    spec, meta = front["spec"], front.get("meta", {})
    payload = rep._payload(spec)
    if spec.get("obo") is not None:
        payload = dataclasses.replace(payload, reference_obo_db=float(spec["obo"]))
    for name in ("p_sat_w", "symbol_rate_hz", "carrier_hz"):
        have, want = meta.get(name), getattr(payload, name)
        if have is not None and not np.isclose(have, want, rtol=1e-6):
            raise ValueError(f"stored {name} = {have:g}, the scenario of the package has {want:g}")
    return payload


def _echo_receiver(payload) -> det.SensingReceiver:
    return det.S_BAND_RECEIVER if payload.carrier_hz < 10.0e9 else det.KU_BAND_RECEIVER


def measured_sindr(rec: dict) -> tuple[float, str]:
    """Measured user SINDR (dB, smallest over the users) of a record and where it was measured."""
    value = (rec.get("calibration") or {}).get("sindr_measured_db")
    if value is not None:
        return float(value), "calibration"
    return float(rec["shaped"]["min_sindr_db"]), "reported block"


def usable_points(front: dict, design: str, on_front: bool = True) -> list[dict]:
    """Points of a design with a sensing record, in order of the SINDR target.

    Each: ``target_db``, ``sindr_db`` (measured, see :func:`measured_sindr`), ``sindr_from``,
    ``on_target`` (measured within ``SINDR_TOL_DB`` of the target), ``rules_met`` (every emission
    rule measured and met), ``rules_rank`` (met, or short by an amount that costs less than two
    designs must differ by), ``shortfall_db`` (by rule) and ``shortfall_cost_db``, ``comparable``
    (``on_target`` and ``rules_rank``: the point is ranked), ``shaped``, ``amplitude_factor`` (of
    D4: 1 at its drive cap), ``remarks`` (what the
    measured signal misses) and ``states`` (what the calibration says about the design, and
    whether the front of the results report takes another design at this target). What that front
    takes: ``front_design`` and ``front_made_for_db`` (the design and the target it was made for;
    the own ones if it takes no other), ``front_gain_db`` (how much more that design illuminates
    after pulse shaping), ``front_sindr_db`` (what it measures) and ``front_shaped``.

    ``on_front`` is False for points that belong to no front of the results report.
    """
    out = []
    origin = rep.front_origin(front, design) if on_front else {}
    for p in front["points"]:
        r = p["designs"].get(design)
        shaped = (r or {}).get("shaped")
        if not (r and r.get("feasible") and shaped and shaped.get("sensing")):
            continue
        limits = p.get("limits") or front.get("limits") or {}
        sindr, source = measured_sindr(r)
        on_target = bool(abs(sindr - p["gamma_db"]) <= SINDR_TOL_DB)
        seen = rep.emission_judgement(design, r, front["spec"], limits)
        unproven = ["not validated by the search"] if r.get("validated") is False else []
        own = (design, p["gamma_db"], r, True)
        taken_design, made_for, taken, _ = origin.get(p["gamma_db"], own)
        gain = 0.0 if taken is r else _gain_db(taken, r)
        out.append(
            {
                "target_db": p["gamma_db"],
                "sindr_db": sindr,
                "sindr_from": source,
                "on_target": on_target,
                "rules_met": seen["met"],
                "rules_rank": seen["ranked"],
                "shortfall_db": seen["short"],
                "shortfall_cost_db": seen["cost_db"],
                "comparable": on_target and seen["ranked"],
                "shaped": shaped,
                "amplitude_factor": r.get("amplitude_factor"),
                "remarks": _rule_remarks(seen, r, rep._evm_rule(limits)) + unproven,
                "states": _states(design, r),
                "front_design": taken_design,
                "front_made_for_db": made_for,
                "front_gain_db": gain,
                "front_sindr_db": measured_sindr(taken)[0],
                "front_shaped": taken["shaped"],
            }
        )
        out[-1]["states"] += _front_note(design, out[-1])
    return sorted(out, key=lambda q: q["target_db"])


FRONT_NOTE_DB = 0.05  # a front that gains less than this from another design is not remarked on


def _gain_db(rec: dict, other: dict) -> float:
    """How much more a record illuminates than another one, in band after pulse shaping (dB)."""
    return float(_db(rec["shaped"]["gs_matched"]) - _db(other["shaped"]["gs_matched"]))


def _front_differs(point: dict) -> bool:
    """Whether the front takes another design at this target that is worth a remark."""
    return point["front_gain_db"] >= FRONT_NOTE_DB


def _front_design_text(point: dict) -> str:
    """The design the front takes instead, with its lead in illumination and its SINDR."""
    return (
        f"the {point['front_design']} design made for {point['front_made_for_db']:.2f} dB, which "
        f"illuminates {point['front_gain_db']:.2f} dB more and gives the users "
        f"{point['front_sindr_db']:.2f} dB"
    )


def _front_note(design: str, point: dict) -> list[str]:
    """Note that the front of the results report takes another design at this target."""
    if not _front_differs(point):
        return []
    return [
        f"the front of {design} in the results report takes at this target "
        f"{_front_design_text(point)}; the comparison here is at equal user SINDR and keeps the "
        f"{design} design made for this target"
    ]


def _rule_remarks(seen: dict, rec: dict, evm_rule: float | None) -> list[str]:
    """What a judgement of :func:`satisac.post.emission.judge` says, in words."""
    out = [emission.short_text(seen)] if seen["short"] else []
    if seen["evm_above"]:
        value = rep.judged(rec)["evm"]
        out.append(f"error-vector magnitude {100 * value:.1f} % (rule {100 * evm_rule:g} %)")
    return out + [f"{rep.RULE_TEXT[k]} not measured" for k in seen["not_measured"]]


def _states(design: str, rec: dict) -> list[str]:
    """What the record says about how the calibration ended, where that needs a word."""
    out = []
    if rec.get("taken") == "D2":
        out.append(f"{design} is the D2 design of the same target")
    factor = rec.get("amplitude_factor")
    if factor is not None and factor < 1.0:
        out.append(f"{design} is at {factor:g} times the amplitude its cap allows")
    if rec.get("converged") is False:
        out.append(
            f"the block solver of {design} missed its own aim or limit in some block, which is a setting "
            "and no requirement"
        )
    return out


def point_at(points: list[dict], target_db: float) -> dict | None:
    """The stored point of a design at the target ``target_db``, or None. Nothing is interpolated."""
    near = min(points, key=lambda p: abs(p["target_db"] - target_db), default=None)
    if near is None or abs(near["target_db"] - target_db) > SAME_TARGET_DB:
        return None
    return near


def low_middle_high(targets: list[float]) -> list[float]:
    """First, middle and last of the sorted targets, without repetition."""
    if not targets:
        return []
    return list(dict.fromkeys((targets[0], _middle(targets), targets[-1])))


def _middle(values: list):
    return values[len(values) // 2]


def shared_targets(cases: list) -> list[float]:
    """Targets of the first case at which all cases have their three designs (``CORE``)."""
    first, *others = [c.targets_db for c in cases]
    return [t for t in first if all(any(abs(t - x) <= SAME_TARGET_DB for x in o) for o in others)]


# --------------------------------------------------------------------------- one case


class Case:
    """Stored front with the geometry its detection values need."""

    def __init__(self, name: str, front: dict, budget: Budget, on_front: bool = True):
        self.name, self.front, self.budget = name, front, budget
        self.payload = _payload(front)
        base = _echo_receiver(self.payload)
        self.receiver = dataclasses.replace(
            base, direct_gain_dbi=0.0, reference_gain_dbi=0.0, losses_db=budget.losses_db
        )
        rcs = float(link.undb(budget.rcs_dbsm))
        self.targets = [np.asarray(u) for u in front["meta"]["target_u"]]
        self.unit = [
            det.link_terms(self.payload, self.receiver, u, budget.r_r_m, rcs) for u in self.targets
        ]
        self.n2 = float(front["meta"]["n"]) ** 2
        self.series = {d: s for d in DESIGNS if (s := usable_points(front, d, on_front))}
        self.targets_db = [  # stored targets at which D2, D3 and D4 all have a record
            p["target_db"]
            for p in self.series.get(CORE[0], [])
            if all(point_at(self.series.get(d, []), p["target_db"]) for d in CORE)
        ]
        self.levels = low_middle_high(self.targets_db)

    @property
    def text(self) -> str:
        return rep._case_text(self.front["spec"])

    def points_at(self, target_db: float) -> dict:
        """Stored point of every design that has one at this target."""
        found = {d: point_at(s, target_db) for d, s in self.series.items()}
        return {d: p for d, p in found.items() if p is not None}

    def stored_target(self, target_db: float) -> float | None:
        """The stored target meant by ``target_db`` (within ``SAME_TARGET_DB``), or None."""
        points = self.points_at(target_db).values()
        near = min(points, key=lambda p: abs(p["target_db"] - target_db), default=None)
        return None if near is None else near["target_db"]

    def slope(self, design: str, point: dict, rx: Receiver, g_d, g_ref="receiver"):
        """Local slope of the detection ratio against the measured SINDR (dB per dB), or None.

        The larger magnitude of the two slopes to the neighbouring stored points of the design, on
        either side the nearest one that measures at least ``SINDR_TOL_DB`` away. None without
        such a point. The slope widens the margin of :func:`needed_margin`; no value is read
        between points.
        """
        series, at = self.series[design], point["sindr_db"]
        i = next(k for k, p in enumerate(series) if p is point)
        here, slopes = self.ratio_db(point, rx, g_d, g_ref), []
        for side in (series[:i][::-1], series[i + 1 :]):
            near = next((p for p in side if abs(p["sindr_db"] - at) >= SINDR_TOL_DB), None)
            if near is not None:
                rise = self.ratio_db(near, rx, g_d, g_ref) - here
                slopes.append(np.abs(rise / (near["sindr_db"] - at)))
        return np.max(slopes, axis=0) if slopes else None

    def direct_level_db(self) -> float:
        """Direct path per symbol of one coherent saturated beam at 0 dBi, over the noise (dB)."""
        return float(_db(max(t.a_d for t in self.unit) * self.n2))

    def terms(self, g_d, g_ref) -> list[det.LinkTerms]:
        """Link terms at gains towards the satellite (dBi, arrays allowed); None: no antenna."""
        if isinstance(g_ref, str):
            g_ref = self.receiver.gain_dbi
        ref = 0.0 if g_ref is None else link.undb(g_ref)
        return [
            dataclasses.replace(t, a_d=t.a_d * link.undb(g_d), a_ref=t.a_ref * ref)
            for t in self.unit
        ]

    def ratio_db(self, point: dict, rx: Receiver, g_d, g_ref="receiver"):
        """Detection ratio (dB) of one stored point; the best pair of the receiver is taken."""
        rec, b = point["shaped"]["sensing"], self.budget
        terms = self.terms(g_d, rx.g_ref if isinstance(g_ref, str) else g_ref)
        if rx.level:
            values = [
                np.min(
                    [det.second_order_level(rec, t, x, b.t_int_s) for t, x in enumerate(terms)], 0
                )
            ]
        else:
            values = [det.smallest_gamma(rec, p, c, terms, b.t_int_s, b.chi) for p, c in rx.pairs]
        return _db(np.max(np.broadcast_arrays(*values), axis=0))

    def cross_section_dbsm(self, point: dict, rx: Receiver, g_d: float) -> float:
        """Smallest cross section (dB above 1 m^2) with probability ``PD`` for a steady target."""
        rec, b = point["shaped"]["sensing"], self.budget
        need = _required_gamma()
        rcs = float(link.undb(b.rcs_dbsm))
        terms = self.terms(g_d, rx.g_ref)
        if rx.level:  # proportional to the echo
            return b.rcs_dbsm + float(_db(need)) - float(self.ratio_db(point, rx, g_d))
        per_m2 = [dataclasses.replace(t, a_e=t.a_e / rcs) for t in terms]
        return float(
            _db(
                min(
                    det.smallest_cross_section(rec, p, c, per_m2, b.t_int_s, need, b.chi)
                    for p, c in rx.pairs
                )
            )
        )

    def bound_db(self, target_db: float) -> float | None:
        """Matched detection ratio at the illumination of the bound D1c, or None.

        Of the stored target only: a value read between two targets would lie below the bound.
        D1c bounds D2, D3 and D4, not the clipped D2c, and does not know the modulation-quality
        rule.
        """
        for p in self.front["points"]:
            r = p["designs"].get("D1c")
            if abs(p["gamma_db"] - target_db) <= SAME_TARGET_DB and r and r.get("feasible"):
                # gs is the smallest illumination over the directions
                scale = max(t.a_e for t in self.unit) * self.budget.t_int_s * self.n2
                return float(_db(rep._bound_gain(r) * scale))
        return None


def probabilities(ratio_db) -> tuple[float, float]:
    """Detection probability of a steady and of a Swerling 1 target at ``PFA``."""
    g = float(link.undb(ratio_db))
    return float(det.pd_swerling0(g, PFA)), float(det.pd_swerling1(g, PFA))


# what a point says about itself in detection.json
POINT_KEYS = ("sindr_db", "sindr_from", "on_target", "rules_met", "rules_rank", "shortfall_db")
POINT_KEYS += ("shortfall_cost_db", "comparable", "remarks", "states")
POINT_KEYS += ("front_design", "front_made_for_db", "front_gain_db", "front_sindr_db")


def evaluate_case(case: Case, targets_db=None) -> dict:
    """Every number of the tables for one case, as plain values.

    ``targets_db``: stored SINDR targets (dB); those of ``case.levels`` if left out.
    """
    rxs = [r for r in receivers() if not (r.level and case.budget.chi)]
    matched = rxs[0]
    out = {
        "case": case.text,
        "direct_level_at_0dbi_db": case.direct_level_db(),
        "designs": list(case.series),
        "targets_db": {d: [p["target_db"] for p in s] for d, s in case.series.items()},
        "levels": [],
    }
    for target in case.levels if targets_db is None else targets_db:
        entry = {"target_db": target, "designs": {}}
        for d, point in case.points_at(target).items():
            first = float(case.ratio_db(point, matched, 0.0))
            row = {k: point[k] for k in POINT_KEYS}
            row |= {
                "i_ch_db": _in_channel_db(point, case.n2),
                "share": {
                    ref: min(
                        det.coherence(point["shaped"]["sensing"], t, ref)
                        for t in range(len(case.unit))
                    )
                    for ref in ("R1u", "R1s", "R1x")
                },
                "receivers": {},
            }
            for rx in rxs:
                cells = {}
                for g in G_D_DBI:
                    ratio = float(case.ratio_db(point, rx, g))
                    pd0, pd1 = probabilities(ratio)
                    slope = case.slope(d, point, rx, g)
                    cells[f"{g:g}"] = {
                        "ratio_db": ratio,
                        "loss_db": first - ratio,
                        "slope_db_per_db": None if slope is None else float(slope),
                        "pd_steady": pd0,
                        "pd_swerling1": pd1,
                        "cross_section_dbsm": case.cross_section_dbsm(point, rx, g),
                    }
                row["receivers"][rx.key] = cells
            entry["designs"][d] = row
        entry["ranked"] = [d for d, r in entry["designs"].items() if r["comparable"]]
        entry["bound_d1c_db"] = case.bound_db(target)
        out["levels"].append(entry)
    return out


def _in_channel_db(point: dict, n2: float) -> float:
    directions = point["shaped"]["sensing"]["directions"]
    return float(_db(min(d["i_ch"] for d in directions) / n2))


def ranked(entry: dict, rx_key: str, g_d: float) -> list[tuple[str, float]]:
    """Comparable designs at one SINDR target with their detection ratio, the largest first."""
    vals = [
        (d, r["receivers"][rx_key][f"{g_d:g}"]["ratio_db"])
        for d, r in entry["designs"].items()
        if r["comparable"]
    ]
    return sorted(vals, key=lambda v: -v[1])


def needed_margin(sindr_db, slopes) -> np.ndarray:
    """Difference (dB) from which two designs are told apart, for every pair of designs.

    The larger of ``TIE_DB`` and the difference of the two measured SINDRs times the steeper of the
    two local slopes (see :meth:`Case.slope`). ``slopes``: one array per design, all of one shape.
    """
    x, slopes = np.asarray(sindr_db, dtype=float), np.asarray(slopes, dtype=float)
    apart = np.abs(x[:, None] - x[None, :]).reshape(len(x), len(x), *(1,) * (slopes.ndim - 1))
    return np.maximum(TIE_DB, apart * np.maximum(slopes[:, None], slopes[None, :]))


def order_text(order: list, need=TIE_DB) -> str:
    """``D4 > D2 = D3 (2.0 dB, needs 0.5 dB)``: the largest first.

    ">" stands where every design before it is told apart from every design after it, else "=".
    ``need``: margin for each pair, in the sequence of ``order``. In brackets: the lead of the first
    design over the one that is hardest to tell apart from it (named unless it is the second), and
    the margin this pair needs, with two decimals where one would not tell them apart. After it every other pair of neighbours that needs more than
    ``TIE_DB``, with its difference.
    """
    if len(order) < 2:
        return f"{f'only {order[0][0]}' if order else 'no design'} ranked, no order"
    names, values = zip(*order, strict=True)
    lead = np.subtract.outer(values, values)
    need = np.broadcast_to(need, lead.shape)
    text = names[0]
    for k in range(1, len(names)):
        text += (" > " if np.all(lead[:k, k:] >= need[:k, k:]) else " = ") + names[k]
    k = 1 + int(np.argmin(lead[0, 1:] - need[0, 1:]))
    over = f" over {names[k]}" if k > 1 else ""
    nd = 2 if f"{lead[0, k]:.1f}" == f"{need[0, k]:.1f}" else 1
    text += f" ({lead[0, k]:.{nd}f} dB{over}, needs {need[0, k]:.{nd}f} dB"
    for i in range(len(names) - 1):
        # as printed: a margin that reads 0.5 dB is the one stated for every pair
        if (i, i + 1) != (0, k) and round(float(need[i, i + 1]), 1) > TIE_DB:
            text += (
                f"; {names[i]} over {names[i + 1]} {lead[i, i + 1]:.1f} dB, "
                f"needs {need[i, i + 1]:.1f} dB"
            )
    return text + ")"


def tied_leaders(entry: dict, rx_key: str, g_d: float) -> list[str]:
    """The ranked design with the largest ratio and those it is not told apart from, in order."""
    order = ranked(entry, rx_key, g_d)
    need = _needed(entry, rx_key, g_d, order)
    return [d for k, (d, v) in enumerate(order) if k == 0 or order[0][1] - v < need[0, k]]


def _needed(entry: dict, rx_key: str, g_d: float, order: list) -> np.ndarray:
    """Margin for every pair of the ranked designs ``order`` of one entry."""
    rows = [entry["designs"][d] for d, _ in order]
    slopes = [r["receivers"][rx_key][f"{g_d:g}"]["slope_db_per_db"] or 0.0 for r in rows]
    return needed_margin([r["sindr_db"] for r in rows], slopes)


def order_of(entry: dict, rx_key: str, g_d: float) -> str:
    """Order of the ranked designs of one entry in words, see :func:`order_text`."""
    order = ranked(entry, rx_key, g_d)
    if len(order) < 2:
        return order_text(order)
    return order_text(order, _needed(entry, rx_key, g_d, order))


# --------------------------------------------------------------------------- map


MAP_G_D = np.linspace(-20.0, 30.0, 101)
MAP_G_REF = np.linspace(-20.0, 36.0, 113)
MAP_KINDS = (
    ("data", "R1u", "receiver knows the user data"),
    ("recording", None, "receiver has only the recording"),
)


def map_values(case: Case, target_db: float, stream: str | None) -> dict:
    """Detection ratios (dB) over (reference gain, gain towards the satellite) for each design.

    Returns ``{"names", "grid": (designs, G_ref, G_d), "none": (designs, G_d) or None}`` and the
    margins that tell two designs apart, ``"need"`` and ``"need_none"``, with one more leading axis
    (see :func:`needed_margin`). ``none`` is the receiver without a reference antenna. Designs
    without a comparable point at this target are left out.
    """
    points = {d: p for d, p in case.points_at(target_db).items() if p["comparable"]}
    sindr = [p["sindr_db"] for p in points.values()]

    def over(rx, shape, *gains):
        values, slopes = [], []
        for d, point in points.items():
            values.append(np.broadcast_to(case.ratio_db(point, rx, *gains), shape))
            slope = case.slope(d, point, rx, *gains)
            slopes.append(np.broadcast_to(0.0 if slope is None else slope, shape))
        return np.array(values), needed_margin(sindr, slopes)

    pairs = (("R3n", "R3n"),) if stream is None else _known(stream, 0.0)
    shape = (len(MAP_G_REF), len(MAP_G_D))
    gains = MAP_G_D[None, :], MAP_G_REF[:, None]
    grid, need = over(Receiver("map", "", pairs, 0.0), shape, *gains)
    out = {"names": list(points), "grid": grid, "need": need, "none": None, "need_none": None}
    if stream is not None:
        alone = Receiver("map", "", _known(stream, None))
        out["none"], out["need_none"] = over(alone, shape[1:], MAP_G_D)
    return out


def leader(values: np.ndarray, need=TIE_DB):
    """The largest entry along the first axis, for two designs or more.

    Returns its index, its margin over the second (dB), and whether it is told apart from every
    other entry (``need``: margin for each pair, or one number).
    """
    top = np.sort(values, axis=0)
    lead = np.argmax(values, axis=0)
    need = np.broadcast_to(need, (len(values), *values.shape))
    need = np.take_along_axis(need, lead[None, None], axis=0)[0]
    itself = np.arange(len(values)).reshape(-1, *(1,) * lead.ndim) == lead
    return lead, top[-1] - top[-2], np.all((top[-1] - values >= need) | itself, axis=0)


def map_summary(m: dict) -> dict:
    """Share of the map on which each design leads and is told apart, and the remaining share."""
    lead, _, clear = leader(m["grid"], m["need"])
    out = {n: float(np.mean((lead == i) & clear)) for i, n in enumerate(m["names"])}
    return out | {"not told apart": float(np.mean(~clear))}


def behind_shares(m: dict) -> dict:
    """Share of the map on which each design is behind: another one is better by the margin that
    tells the two apart. It covers the grey area as well, where two others can lead together."""
    lead = m["grid"][:, None] - m["grid"][None, :]  # first over second design
    behind = np.any(lead >= m["need"], axis=0)
    return {n: float(np.mean(behind[i])) for i, n in enumerate(m["names"])}


def restoring_gain(m: dict, first: str, g_d: float) -> float | str | None:
    """Reference gain (dBi) from which ``first`` is not behind any other design.

    ``first`` is the design with the largest ratio for a perfect reference (of tied ones the one
    named first). "none needed" if that holds without a reference antenna and at every gain of the
    map; None if it does not hold at the largest gain. "Behind" means that another design is better by the margin that tells them apart.
    """
    col = int(np.argmin(np.abs(MAP_G_D - g_d)))
    i = m["names"].index(first)
    grid = m["grid"][:, :, col]
    behind = np.any(grid - grid[i] >= m["need"][i, :, :, col], axis=0)
    if behind[-1]:
        return None
    if behind.any():
        return float(MAP_G_REF[int(np.flatnonzero(behind)[-1]) + 1])
    if m["none"] is None:  # nothing is detected without the recording
        return float(MAP_G_REF[0])
    alone = m["none"][:, col]
    behind = np.any(alone - alone[i] >= m["need_none"][i, :, col])
    return float(MAP_G_REF[0]) if behind else "none needed"


# White strokes on the filled regions: a second mark next to the hue, because the orange of D2 and
# the yellow of D4 are close to each other. Regions are also named in the figure.
HATCH = {"D2": "///", "D2c": "....", "D3": "\\\\\\", "D4": None}
MARGINS_DB = (TIE_DB, 1.0, 2.0, 4.0)
TINTS = (0.45, 0.65, 0.82, 1.0)  # share of the hue for margins above each entry of MARGINS_DB
UNDECIDED = "#ececec"


def _tint(color: str, share: float):
    return 1.0 - share * (1.0 - np.array(colors.to_rgb(color)))


def _paint(names, lead, margin, clear) -> np.ndarray:
    """RGB image: hue by the leading design, strength by its margin, grey if not told apart."""
    img = np.empty((*lead.shape, 3))
    img[:] = colors.to_rgb(UNDECIDED)
    for i, name in enumerate(names):
        for low, share in zip(MARGINS_DB, TINTS, strict=True):
            img[(lead == i) & clear & (margin >= low)] = _tint(rep.STYLE[name]["color"], share)
    return img


def _halo() -> list:
    return [patheffects.withStroke(linewidth=2.5, foreground="white")]


def _table_gains(case: Case) -> list[tuple[float, float]]:
    """(gain towards the satellite, reference gain) of the table cells, drawn as circles."""
    return [(g, r) for r in (*G_REF_DBI, case.receiver.gain_dbi) for g in G_D_DBI]


def _name_regions(ax, names, lead, clear, circles) -> list[tuple[float, float]]:
    """Write the name of the leading design into every region large enough, beside the circles.

    Returns the positions of the names.
    """
    placed = []
    for i, name in [*enumerate(names), (-1, "not told\napart")]:
        mask = ~clear if i < 0 else (lead == i) & clear
        smallest = 13 if i < 0 else 5
        width, height = (5.5, 4.5) if i < 0 else (4.0, 3.0)  # room of a circle and half the name
        free = np.ones(lead.shape, dtype=bool)
        for g_d, g_ref in circles:
            free &= (np.abs(MAP_G_D[None, :] - g_d) > width) | (
                np.abs(MAP_G_REF[:, None] - g_ref) > height
            )
        regions, n = ndimage.label(mask)
        for r in range(1, n + 1):
            depth = ndimage.distance_transform_edt(np.pad(regions == r, 1))[1:-1, 1:-1]
            if depth.max() < smallest:
                continue
            beside = np.where(free, depth, 0.0)
            depth = beside if beside.max() >= min(smallest, 7) else depth
            row, col = np.unravel_index(np.argmax(depth), depth.shape)
            placed.append((MAP_G_D[col], MAP_G_REF[row]))
            ax.text(
                MAP_G_D[col],
                MAP_G_REF[row],
                name,
                ha="center",
                va="center",
                fontsize=7 if i < 0 else 9,
                fontweight="normal" if i < 0 else "bold",
                path_effects=_halo(),
                zorder=5,
            )
    return placed


STRIP = (-31.0, -23.0)  # where the receiver without a reference antenna is drawn
NAMED_DB = 4.0  # narrower parts of the strip are named above it


def _hatch(ax, name: str, mask: np.ndarray, y) -> None:
    """White strokes of a design over the part ``mask`` (rows ``y``, columns ``MAP_G_D``)."""
    if not (HATCH[name] and mask.any()):
        return
    white = (1, 1, 1, 0.55)
    if mask.all():
        ax.fill_between(
            MAP_G_D[[0, -1]],
            y[0],
            y[-1],
            facecolor="none",
            hatch=HATCH[name],
            edgecolor=white,
            lw=0,
            zorder=2,
        )
        return
    cs = ax.contourf(
        MAP_G_D, y, mask.astype(float), [0.5, 1.5], colors="none", hatches=[HATCH[name]]
    )
    cs.set(edgecolor=white, linewidth=0.0, zorder=2)


def _margin_lines(ax, margin: np.ndarray, avoid) -> None:
    """Lines of equal margin, each with one label where it is far from the points ``avoid``."""
    shown = [v for v in MARGINS_DB if margin.min() < v < margin.max()]
    if not shown:
        return
    cs = ax.contour(MAP_G_D, MAP_G_REF, margin, shown, colors=rep.INK, linewidths=0.6, zorder=3)
    taken = np.array(avoid, dtype=float)
    size = np.array([6.0, 3.5])  # half the room of a label and a name (dB): wider than high
    lower = np.array([MAP_G_D[0], MAP_G_REF[0]]) + (3.5, 2.0)
    upper = np.array([MAP_G_D[-1], MAP_G_REF[-1]]) - (3.5, 2.0)
    for level, parts in zip(shown, cs.allsegs, strict=True):
        if not any(len(p) for p in parts):
            continue  # not drawn
        line = np.concatenate([p for p in parts if len(p)])
        inside = line[np.all((line >= lower) & (line <= upper), axis=1)]
        line = inside if len(inside) else np.clip(line, lower, upper)
        room = np.min(np.max(np.abs(line[:, None] - taken) / size, axis=2), axis=1)
        at = line[int(np.argmax(np.minimum(room, 1.5)))]  # the first place with room enough
        taken = np.vstack([taken, at])
        ax.text(
            *at,
            f"{level:g} dB",
            fontsize=6,
            ha="center",
            va="center",
            path_effects=_halo(),
            zorder=4,
        )


def _map_axes(ax, case: Case, m: dict, title: str) -> None:
    names = m["names"]
    lead, margin, clear = leader(m["grid"], m["need"])
    x_edge = (MAP_G_D[0], MAP_G_D[-1])
    ax.imshow(
        _paint(names, lead, margin, clear),
        origin="lower",
        extent=(*x_edge, MAP_G_REF[0], MAP_G_REF[-1]),
        aspect="auto",
        interpolation="nearest",
        zorder=1,
    )
    for i, name in enumerate(names):
        _hatch(ax, name, (lead == i) & clear, MAP_G_REF)
    circles = _table_gains(case)
    placed = _name_regions(ax, names, lead, clear, circles)
    _margin_lines(ax, margin, circles + placed)
    if m["none"] is not None:
        _strip(ax, names, *leader(m["none"], m["need_none"]))
    else:
        ax.text(
            5.0, np.mean(STRIP), "no reference, no detection", ha="center", va="center", fontsize=7
        )
    ticks = [-20, -10, 0, 10, 20, 30]
    ax.set_yticks([np.mean(STRIP), *ticks], ["none", *map(str, ticks)])
    ax.plot(*zip(*circles, strict=True), "o", ms=2.5, color=rep.INK, mfc="white", mew=0.7, zorder=4)
    ax.set_xlim(x_edge)
    ax.set_ylim(STRIP[0], MAP_G_REF[-1])
    ax.grid(False)
    ax.set_title(title, fontsize=8)


def _strip(ax, names, lead, margin, clear) -> None:
    """The receiver without a reference antenna: colour, hatching, limits and names of the parts.

    Ticks with a number at the lower edge: where the margin passes a value of ``MARGINS_DB``.
    """
    ax.imshow(
        _paint(names, lead, margin, clear)[None],
        origin="lower",
        extent=(MAP_G_D[0], MAP_G_D[-1], *STRIP),
        aspect="auto",
        interpolation="nearest",
        zorder=1,
    )
    for i, name in enumerate(names):
        mask = (lead == i) & clear
        _hatch(ax, name, np.broadcast_to(mask, (2, len(mask))), np.array(STRIP))
    code = np.where(clear, lead, -1)
    cuts = np.flatnonzero(np.diff(code)) + 1
    step = MAP_G_D[1] - MAP_G_D[0]
    ax.vlines(MAP_G_D[cuts] - step / 2, *STRIP, color=rep.INK, lw=0.6, zorder=3)
    last, numbers = -np.inf, []
    for k in np.flatnonzero(np.diff(np.digitize(margin, MARGINS_DB[1:]))) + 1:
        if not (clear[k - 1] and clear[k]):
            continue
        x = MAP_G_D[k] - step / 2
        ax.vlines(x, STRIP[0], STRIP[0] + 1.2, color=rep.INK, lw=0.6, zorder=4)
        if x - last < 3.0:
            continue  # no room for another number
        last = x
        numbers.append(x)
        value = max(v for v in MARGINS_DB if v <= max(margin[k - 1], margin[k]))
        ax.text(
            np.clip(x, MAP_G_D[0] + 1.0, MAP_G_D[-1] - 1.0),
            STRIP[0] + 1.3,
            f"{value:g}",
            ha="center",
            va="bottom",
            fontsize=5,
            path_effects=_halo(),
            zorder=5,
        )
    for part in np.split(np.arange(len(code)), cuts):
        tie = code[part[0]] < 0
        width = len(part) * step
        wide = width >= (2.0 * NAMED_DB if tie else NAMED_DB)
        name = names[code[part[0]]]
        if tie:
            one_line = width >= 3.5 * NAMED_DB
            name = ("not told apart" if one_line else "not told\napart") if wide else "="
        x = MAP_G_D[part].mean()
        if wide:  # beside the numbers of the ticks if there is room, as near the middle as possible
            half = 5.5 if tie and width >= 3.5 * NAMED_DB else 2.0
            inside = MAP_G_D[part][np.abs(MAP_G_D[part] - x) <= width / 2 - half]
            off = [v for v in inside if all(abs(v - n) >= half + 1.0 for n in numbers)]
            x = min(off, key=lambda v: abs(v - x), default=x)
        ax.text(
            x if wide else np.clip(x, MAP_G_D[0] + 1.5, MAP_G_D[-1] - 1.5),
            (np.mean(STRIP) if tie else STRIP[1] - 2.6) if wide else STRIP[1] + 0.3,
            name,
            ha="center",
            va="center" if wide else "bottom",
            fontsize=(6 if tie else 8) if wide else 5,
            fontweight="normal" if tie else "bold",
            path_effects=_halo(),
            zorder=5,
        )


def map_figure(case: Case, result: dict, path: Path) -> dict:
    """The main figure: which design has the largest detection ratio, and by how much.

    One column for every level with two ranked designs or more.
    """
    levels = [e for e in result["levels"] if len(e["ranked"]) > 1]
    fig, axes = plt.subplots(
        2,
        len(levels),
        figsize=(3.1 * len(levels) + 0.6, 5.6),
        sharex=True,
        sharey=True,
        squeeze=False,
        layout="constrained",
    )
    out = {}
    for col, entry in enumerate(levels):
        target = entry["target_db"]
        order = order_of(entry, "perfect", 0.0).replace("; ", "\n")
        left_out = _not_ranked(entry)
        order += f"\nnot ranked: {', '.join(left_out)}" if left_out else ""
        for d in _off_front(entry):
            order += (
                f"\n¶ front of {d} illuminates {entry['designs'][d]['front_gain_db']:.2f} dB more"
            )
        for row, (kind, stream, _) in enumerate(MAP_KINDS):
            m = map_values(case, target, stream)
            title = (
                f"user SINDR target {target:.2f} dB\nperfect reference:\n{order}"
                if row == 0
                else ""
            )
            _map_axes(axes[row][col], case, m, title)
            first = tied_leaders(entry, "perfect", 0.0)
            gains = {f"{g:g}": restoring_gain(m, first[0], g) for g in G_D_DBI}
            out.setdefault(f"{target:.2f}", {})[kind] = {
                "shares": map_summary(m),
                "behind": behind_shares(m),
                "first_with_perfect_reference": first,
                "restoring_gain_dbi": gains,
            }
        axes[1][col].set_xlabel("echo antenna gain towards satellite [dBi]", fontsize=8)
    for row, (_, _, text) in enumerate(MAP_KINDS):
        axes[row][0].set_ylabel(f"{text}\nreference antenna gain [dBi]", fontsize=8)
    fig.suptitle(
        f"Largest detection ratio, with its margin over the next design\n{case.text}; direct path of a "
        f"full beam at 0 dBi: {case.direct_level_db():.1f} dB per symbol",
        fontsize=9,
    )
    fig.savefig(path)
    plt.close(fig)
    return out


# --------------------------------------------------------------------------- other figures


RATIO_PANELS = (
    ("perfect", "perfect reference"),
    ("data/none", "user data,\nno reference antenna"),
    ("data/0", "user data,\nreference antenna 0 dBi"),
    ("recording/0", "recording only,\nreference antenna 0 dBi"),
)


def _place_labels(fig, panels, gap_pt: float = 8.5) -> None:
    """Name each curve at its end, with a thin line from the end of the curve to its name.

    Names stay as close to their curves as ``gap_pt`` allows.
    """
    fig.canvas.draw()
    for ax, ends in panels:
        ends = sorted(ends, key=lambda e: e[2])
        y = np.array([ax.transData.transform((x, v))[1] for _, x, v in ends]) * 72.0 / fig.dpi
        steps = gap_pt * np.arange(len(y))
        moved = isotonic_regression(y - steps).x + steps - y
        for (name, x, v), dy in zip(ends, moved, strict=True):
            line = {"arrowstyle": "-", "lw": 0.6, "color": rep.MUTED, "shrinkA": 0, "shrinkB": 0}
            ax.annotate(
                name,
                (x, v),
                (12, dy),
                textcoords="offset points",
                fontsize=7.5,
                va="center",
                arrowprops=line,
            )


def ratio_figure(case: Case, entry: dict, path: Path) -> None:
    """Detection ratio of each design against the gain of the echo antenna towards the satellite."""
    rxs = {r.key: r for r in receivers()}
    target = entry["target_db"]
    fig, axes = plt.subplots(1, 4, figsize=(11.5, 4.2), sharey=True, layout="constrained")
    panels = []
    for ax, (key, title) in zip(axes, RATIO_PANELS, strict=True):
        ends = []
        for d, point in case.points_at(target).items():
            if not point["comparable"]:
                continue
            y = np.broadcast_to(case.ratio_db(point, rxs[key], MAP_G_D), MAP_G_D.shape)
            st = rep.STYLE[d]
            ax.plot(
                MAP_G_D,
                y,
                color=st["color"],
                marker=st["marker"],
                markevery=20,
                ms=4.5,
                label=st["label"],
            )
            ends.append((d, MAP_G_D[-1], y[-1]))
        if key == "perfect" and entry["bound_d1c_db"] is not None:
            st, y = rep.STYLE["D1c"], entry["bound_d1c_db"]
            ax.plot(MAP_G_D[[0, -1]], [y, y], color=st["color"], ls="--", label=st["label"])
            ends.append(("D1c", MAP_G_D[-1], y))
        for model, text in (("swerling0", "steady"), ("swerling1", "Swerling 1")):
            need = float(_db(_required_gamma(model)))
            ax.axhline(need, color=rep.MUTED, lw=0.9, ls=":")
            if key == "recording/0":
                ax.text(
                    30.0,
                    need + 0.4,
                    f"$P_d$ = {PD:g}, {text}",
                    fontsize=7,
                    color=rep.MUTED,
                    ha="right",
                )
        ax.set_title(title, fontsize=8.5)
        ax.set_xlabel("echo antenna gain towards satellite [dBi]", fontsize=8)
        panels.append((ax, ends))
    axes[0].set_ylabel("detection ratio $\\Gamma$ [dB]")
    # the first panel has every curve, the bound included; the second one has room for the names
    axes[1].legend(*axes[0].get_legend_handles_labels(), fontsize=7, loc="lower left")
    fig.suptitle(
        f"{case.text}; user SINDR target {target:.2f} dB; {budget_text(case.budget)}"
        + _not_drawn(entry),
        fontsize=9,
    )
    _place_labels(fig, panels)
    fig.savefig(path)
    plt.close(fig)


def _reported(entry: dict) -> list[Receiver]:
    """Receivers that the entry has values for (the level is left out with clutter)."""
    keys = {k for r in entry["designs"].values() for k in r["receivers"]}
    return [r for r in receivers() if r.key in keys]


def cross_section_figure(case: Case, entry: dict, path: Path) -> None:
    """Smallest detectable cross section of each design, one row per receiver, at 0 dBi."""
    rxs = _reported(entry)
    fig, ax = plt.subplots(figsize=(8.2, 0.27 * len(rxs) + 1.3), layout="constrained")
    y = np.arange(len(rxs))[::-1]
    shift = dict(zip(DESIGNS, (0.24, 0.08, -0.08, -0.24), strict=True))
    seen = []
    for d, row in entry["designs"].items():
        if not row["comparable"]:
            continue
        x = np.array([row["receivers"][r.key]["0"]["cross_section_dbsm"] for r in rxs])
        x = np.where(np.isfinite(x), x, np.nan)
        st = rep.STYLE[d]
        ax.plot(
            x,
            y + shift[d],
            ls="none",
            marker=st["marker"],
            color=st["color"],
            ms=5,
            label=st["label"],
        )
        seen.append(x)
    lo, hi = np.nanmin(seen) - 2.0, np.nanmax(seen) + 2.0
    for name, value in CROSS_SECTIONS:
        if lo < value < hi:
            ax.axvline(value, color=rep.MUTED, lw=0.9, ls=":")
            ax.text(value, len(rxs) - 0.35, name, fontsize=7, color=rep.MUTED, ha="center")
    ax.set_xlim(lo, hi)
    ax.set_ylim(-0.6, len(rxs) - 0.4)
    ax.set_yticks(y, [r.label for r in rxs], fontsize=7.5, color=rep.INK)
    ax.grid(axis="y", visible=False)
    b = case.budget
    ax.set_xlabel(
        f"smallest cross section [dBsm], {b.r_r_m / 1e3:g} km, {b.t_int_s:g} s, 0 dBi towards satellite"
    )
    fig.legend(fontsize=7, loc="outside lower center", ncols=2)
    ax.set_title(
        f"{case.text}\nuser SINDR target {entry['target_db']:.2f} dB{_not_drawn(entry)}",
        fontsize=8.5,
        pad=14,
    )
    fig.savefig(path)
    plt.close(fig)


# --------------------------------------------------------------------------- text


def budget_text(b: Budget) -> str:
    text = (
        f"{b.rcs_dbsm:g} dBsm at {b.r_r_m / 1e3:g} km, {b.t_int_s:g} s, {b.losses_db:g} dB losses"
    )
    return text + (f", clutter {b.chi:g} times the direct path" if b.chi else "")


def _num(x, nd=1) -> str:
    return rep._f(x, nd) if x is not None and np.isfinite(x) else "not reached"


def _mark(row: dict) -> str:
    """‡: off its SINDR target; §: not ranked for an emission rule; †: reads short, but ranked."""
    marks = "" if row["on_target"] else "‡"
    marks += "§" if not row["rules_rank"] else "" if row["rules_met"] else "†"
    return f" {marks}" if marks else ""


def _not_ranked(entry: dict) -> list[str]:
    """Designs of an entry that are not ranked, each with its marks."""
    return [d + _mark(r) for d, r in entry["designs"].items() if not r["comparable"]]


def _not_drawn(entry: dict) -> str:
    """Line of a figure title that names the designs it leaves out."""
    left_out = _not_ranked(entry)
    return f"\nnot ranked and not drawn: {', '.join(left_out)}" if left_out else ""


def _not_drawn_line(entry: dict, md: list) -> None:
    left_out = _not_ranked(entry)
    if left_out:
        md.append(
            f"Not drawn, because not ranked at this target: {', '.join(left_out)}. The tables show "
            "their values.\n"
        )


def _off_front(entry: dict) -> list[str]:
    """Ranked designs of an entry in whose place their front takes another design."""
    return [d for d in entry["ranked"] if _front_differs(entry["designs"][d])]


def _reading_table(entry: dict, md: list) -> None:
    rows = [
        [d + _mark(r), rep._f(r["sindr_db"]), r["sindr_from"], rep._f(r["i_ch_db"])]
        + [f"{100 * v:.1f}" for v in r["share"].values()]
        for d, r in entry["designs"].items()
    ]
    header = ["Design", "Measured SINDR [dB]", "Measured on", "In-channel illumination [dB]"]
    header += [
        f"Share explained by {n} [%]" for n in ("user data", "all streams", "amplifier inputs")
    ]
    md.append(rep._table(header, rows) + "\n")
    absent = [d for d in DESIGNS if d not in entry["designs"]]
    if absent:
        md.append(f"No feasible record at this target: {', '.join(absent)}.\n")


def _miss_text(sindr_db: float, target_db: float) -> str:
    """How far a design measures from its target, with enough decimals to show it as a miss."""
    off, nd = sindr_db - target_db, 2
    while nd < 4 and round(abs(off), nd) <= SINDR_TOL_DB:
        nd += 1
    return (
        f"measures {sindr_db:.{nd}f} dB, {abs(off):.{nd}f} dB {'above' if off > 0 else 'below'} the "
        f"target of {target_db:.{nd}f} dB"
    )


def _remark_lines(entry: dict, md: list, case: str = "") -> None:
    """What limits the values of an entry; ``case`` names it where several cases share a table."""
    lines, target = [], f"target {entry['target_db']:.2f} dB"
    for d, r in entry["designs"].items():
        name = f"{case}: {d}" if case else d
        if r["remarks"]:
            mark, end = "", ""
            if not r["rules_rank"]:
                mark, end = " §", " It is shown and not ranked."
            elif not r["rules_met"]:
                mark = " †"
                end = f" That is less than the {TIE_DB:g} dB two designs must differ by; it stays ranked."
            lines.append(
                f"- {name}{mark}, {target}: the stored point has "
                + "; ".join(r["remarks"])
                + "."
                + end
            )
        if not r["on_target"]:
            lines.append(
                f"- {name} ‡: {_miss_text(r['sindr_db'], entry['target_db'])} (tolerance "
                f"{SINDR_TOL_DB:g} dB). It is shown and not ranked."
            )
        if r["states"]:
            lines.append(f"- {name}, {target}: " + "; ".join(r["states"]) + ".")
    if lines:
        md.append("\n".join(lines) + "\n")


def _unranked_text(entry: dict) -> str:
    """Why an entry has no order: fewer than two ranked designs."""
    which = f"only {entry['ranked'][0]} is" if entry["ranked"] else "no design is"
    return (
        f"At the target {entry['target_db']:.2f} dB {which} ranked: there is no order and no map "
        "for it."
    )


def _slope_lines(entry: dict, md: list, case: str = "") -> None:
    """Names ranked designs without a neighbouring point, whose slope is not known."""
    rows = entry["designs"]
    alone = [
        d
        for d in entry["ranked"]
        if rows[d]["receivers"]["perfect"]["0"]["slope_db_per_db"] is None
    ]
    if alone and len(entry["ranked"]) > 1:
        md.append(
            f"- {case + ': ' if case else ''}{', '.join(alone)}: no other stored target to take the "
            "slope against the SINDR from; the margins of the orders do not cover it.\n"
        )


def _cells_table(entry: dict, field: str, md: list, gains=G_D_DBI) -> None:
    """One row per receiver, one column per design and gain towards the satellite."""
    designs = entry["designs"]
    header = ["Receiver"]
    header += [f"{d}{_mark(r)}, {g:g} dBi" for g in gains for d, r in designs.items()]
    rows = []
    for rx in _reported(entry):
        rows.append(
            [rx.label]
            + [
                _num(r["receivers"][rx.key][f"{g:g}"][field])
                for g in gains
                for r in designs.values()
            ]
        )
    md.append(rep._table(header, rows) + "\n")


def _probability_table(entry: dict, md: list) -> None:
    designs = entry["designs"]
    rows = []
    for rx in _reported(entry):
        if rx.level:
            continue
        cells = [r["receivers"][rx.key]["0"] for r in designs.values()]
        text = [
            f"{_num(c['ratio_db'])} ({c['pd_steady']:.2f} / {c['pd_swerling1']:.2f})" for c in cells
        ]
        rows.append([rx.label, *text, order_of(entry, rx.key, 0.0)])
    header = [
        "Receiver",
        *(d + _mark(r) for d, r in designs.items()),
        "Order (lead of the first, margin needed)",
    ]
    md.append(rep._table(header, rows) + "\n")


def interval_limits(case: Case) -> dict:
    """Limits of the coherent interval (s) without motion compensation, for the case."""
    r_t = max(
        float(link.slant_range(case.payload.altitude_m, link.nadir_angle(u))) for u in case.targets
    )
    return {
        "range_walk_s": det.range_walk_limit(PATH_RATE_M_S, case.payload.occupied_hz),
        "doppler_rate_s": {
            f"{r:g}": det.doppler_rate_limit(case.payload, r_t, r) for r in RANGES_M
        },
    }


def _budget_table(case: Case, entry: dict, md: list) -> dict:
    """Smallest cross section over the distance and the coherent interval, for two receivers."""
    limits = interval_limits(case)
    rxs = [r for r in receivers() if r.key in ("perfect", "data/0")]
    header = ["Interval", "Distance"]
    header += [
        f"{r.label.split(' (')[0]}, {d}{_mark(row)}"
        for r in rxs
        for d, row in entry["designs"].items()
    ]
    points = case.points_at(entry["target_db"])
    rows, stored = [], []
    for t in INTERVALS_S:
        for dist in RANGES_M:
            sub = Case(
                case.name, case.front, dataclasses.replace(case.budget, r_r_m=dist, t_int_s=t)
            )
            values = {
                f"{rx.key}, {d}": sub.cross_section_dbsm(points[d], rx, 0.0)
                for rx in rxs
                for d in entry["designs"]
            }
            over = t > min(limits["range_walk_s"], limits["doppler_rate_s"][f"{dist:g}"])
            rows.append(
                [f"{t * 1e3:g} ms" + (" *" if over else ""), f"{dist / 1e3:g} km"]
                + [_num(v) for v in values.values()]
            )
            stored.append({"t_int_s": t, "r_r_m": dist, "beyond_limit": over, "dbsm": values})
    md.append(rep._table(header, rows) + "\n")
    doppler = limits["doppler_rate_s"].values()
    md.append(
        f"\\* The interval is longer than a limit without motion compensation: "
        f"{limits['range_walk_s'] * 1e3:.0f} ms from range walk at {PATH_RATE_M_S:g} m/s; "
        f"{min(doppler) * 1e3:.0f} to {max(doppler) * 1e3:.0f} ms from the residual Doppler rate, for "
        "the largest to the smallest distance of the table.\n"
    )
    not_ranked = [d for d, r in entry["designs"].items() if not r["comparable"]]
    return {
        "target_db": entry["target_db"],
        "not_ranked": not_ranked,
        "limits": limits,
        "rows": stored,
    }


def _gain_words(g) -> str:
    if g is None:
        return "not within the map"
    if isinstance(g, str):
        return g
    return f"{MAP_G_REF[0]:g} dBi or less" if g == MAP_G_REF[0] else f"{g:g} dBi"


# What further seeds gave at the lowest target of the Ku-band case (DEC-45): D3 and D4 both designed
# anew from each seed, this script run on them. Stated only beside the stored designs it was measured
# against: ``stored_db`` is D4 - D3 in illumination after pulse shaping of the stored seed.
SEED_RUNS = {
    "case": "k8_vsat_p2_k4",
    "target_db": -9.563,
    "seed": 20261222,
    "stored_db": -0.587,
    "others_db": (-0.440, -0.287),
    "d3_first": {"recording": (93, 55), "data": (98, 95)},  # % of the map
}


def _seed_text(case: Case, entry: dict) -> str:
    """That the lead of D3 at the lowest Ku-band target holds for the stored seed only, or ""."""
    run, points = SEED_RUNS, case.points_at(entry["target_db"])
    if (
        case.name != run["case"]
        or (case.front.get("run") or {}).get("seed") != run["seed"]
        or abs(entry["target_db"] - run["target_db"]) > SAME_TARGET_DB
        or not {"D3", "D4"} <= set(points)
        or abs(_gain_db(points["D4"], points["D3"]) - run["stored_db"]) > 0.005
    ):
        return ""

    def both(values, form):
        return " and ".join(format(v, form) for v in values)

    return (
        f"At the target {entry['target_db']:.2f} dB the lead of D3 over D4 with a perfect reference, and on the "
        "whole map, holds for the stored seed only (DEC-45). With D3 and D4 both designed anew from two further seeds, D4 illuminates "
        f"{both([-v for v in run['others_db']], '.2f')} dB less than D3 after pulse shaping, instead of "
        f"{-run['stored_db']:.2f} dB. The two are then not told apart with a perfect reference, and D3 is "
        f"first on {both(run['d3_first']['recording'], 'd')} % of the map for a receiver with only the "
        f"recording and on {both(run['d3_first']['data'], 'd')} % for one that knows the user data. D4 is "
        "ahead nowhere on the map in these runs.\n"
    )


FRONT_RECEIVERS = (
    ("perfect", "with a perfect reference"),
    ("data/0", "with the user data and a reference antenna of 0 dBi"),
    ("recording/0", "with only the recording of such an antenna"),
)


def _front_text(case: Case, entry: dict, design: str) -> str:
    """What the comparison at a target does not show: the design the front takes instead.

    Where the order of the design and the best other ranked one would turn for one of
    ``FRONT_RECEIVERS``, the differences with the design of the front are stated as well.
    """
    point = case.points_at(entry["target_db"])[design]
    text = (
        f"¶ At the target {entry['target_db']:.2f} dB the design ranked as {design} is not the one on the "
        f"front of the results report. The front of {design} takes there {_front_design_text(point)}. The "
        "comparison is at equal user SINDR, so the value here is not the most that this design family "
        "illuminates with at least the SINDR of the target."
    )
    rxs = {r.key: r for r in receivers()}
    other = next((d for d, _ in ranked(entry, "perfect", 0.0) if d != design), None)
    if other is None or not point["front_shaped"].get("sensing"):
        return text + "\n"
    rival, leads = case.points_at(entry["target_db"])[other], []
    for key, words in FRONT_RECEIVERS:
        base = float(case.ratio_db(rival, rxs[key], 0.0))
        own, front = (
            base - float(case.ratio_db({"shaped": s}, rxs[key], 0.0))
            for s in (point["shaped"], point["front_shaped"])
        )
        leads.append((own, front, words))
    if any(own * front < 0 for own, front, _ in leads):
        parts = ", ".join(f"{front:+.2f} instead of {own:+.2f} dB {w}" for own, front, w in leads)
        text += (
            f" With the design of the front, {other} minus {design} in detection ratio at 0 dBi towards "
            f"the satellite would be {parts}; that comparison is not at equal user SINDR."
        )
    return text + "\n"


def _map_text(case: Case, result: dict, md: list) -> None:
    """Table of the map: shares of the area and the reference gain that restores the order."""
    maps = result["maps"]
    marked = {f"{e['target_db']:.2f}": e for e in result["levels"] if _off_front(e)}
    names = [
        n for n in DESIGNS if any(n in k["shares"] for lv in maps.values() for k in lv.values())
    ]
    label = {kind: text for kind, _, text in MAP_KINDS}
    rows = []
    for s, kinds in maps.items():
        for kind, v in kinds.items():
            share = [f"{100 * v['shares'][n]:.0f}" if n in v["shares"] else "–" for n in names]
            gains = [_gain_words(g) for g in v["restoring_gain_dbi"].values()]
            rows.append(
                [
                    s + " ¶" * (s in marked),
                    label[kind],
                    *share,
                    f"{100 * v['shares']['not told apart']:.0f}",
                ]
                + [f"{100 * v['behind']['D4']:.0f}" if "D4" in v["behind"] else "–"]
                + [" = ".join(v["first_with_perfect_reference"]), *gains]
            )
    header = ["SINDR target [dB]", "Receiver", *(f"{n} first [% of map]" for n in names)]
    header += [
        "not told apart [% of map]",
        "D4 behind [% of map]",
        "first with a perfect reference",
    ]
    header += [
        f"reference gain from which the first one named is not behind, at {g:g} dBi"
        for g in G_D_DBI
    ]
    md.append(rep._table(header, rows) + "\n")
    md.append(
        "The percentages describe the area of the map as drawn (gains in decibels), not a probability. "
        "A design is behind if another one is better by at least the margin that tells them apart. The share "
        "on which D4 is behind includes the part of the area not told apart where other designs lead together "
        "and D4 is clearly behind them. Designs joined by an equals sign are not told apart with a perfect "
        "reference.\n"
    )
    for entry in result["levels"]:
        if f"{entry['target_db']:.2f}" not in maps:
            continue
        md.extend(_front_text(case, entry, d) for d in _off_front(entry))
        if text := _seed_text(case, entry):
            md.append(text)


# --------------------------------------------------------------------------- sections


# Spread over seeds and blocks of symbols in the two main cases (DEC-45), in dB of illumination:
# range of D4 designed anew at the targets whose designs the fronts take at their low end (four
# seeds) and at the lowest targets themselves (three seeds); D3 at symbol rate over seeds; standard
# deviation of the pulse-shaped D3 over 40 blocks.
SEED_SPREAD_TEXT = (
    "From one seed to another the illumination of D4 after pulse shaping ranges over 0.22 dB at the "
    "targets whose designs the fronts take at their low end (-5.79 dB in S band, 2.44 dB in Ku band; four "
    "seeds) and over 0.34 dB (S band) and 0.39 dB (Ku band) at the lowest targets (three seeds); the stored seed gave "
    "the lowest values of those run. The design of D3 hardly moves with the seed (0.02 dB at symbol rate); its value after pulse shaping has a "
    "standard deviation of 0.04 to 0.05 dB over 40 blocks of symbols. These numbers are from separate runs "
    "at low targets of the two main cases (DEC-45); for higher targets and the other cases no spread over "
    "seeds is available. "
)
SEED_SPREAD_CASES = ("s8_nadir_p2_k4", "k8_vsat_p2_k4")


def _spread_text(cases: dict, blocks: list) -> str:
    """The measured scatter that the smallest margin is to be read against."""

    def largest(designs, *cells):
        spans = [np.ptp(b[g][k]) for b in blocks if b["design"] in designs for g, k in cells]
        return f"{max(spans):.2f} dB"

    text = ""
    if {"D3", "D4"} <= {b["design"] for b in blocks}:
        targets = {}
        for b in blocks:
            targets.setdefault(b["case"], set()).add(b["target_db"])
        places = "; ".join(
            f"{'' if case.startswith('Ku band') else 'S band, '}{case}, user SINDR "
            f"target{'s' * (len(v) > 1)} {' and '.join(f'{t:g}' for t in sorted(v))} dB"
            for case, v in targets.items()
        )
        at0 = [("ratio_db", k) for k in SCATTER_KEYS]
        at10 = [("ratio_10dbi_db", k) for k in ("data/none", "data/0")]
        text += (
            "Between the sets of symbols of the section on scatter "
            f"({places}; no other case or target has such sets) the detection ratio of one D2 or D3 design "
            f"moves by up to {largest(('D2', 'D3'), *at0)} at 0 dBi and {largest(('D2', 'D3'), *at10)} at 10 dBi "
            "towards the satellite (the latter with the user data, with or without a reference antenna of 0 dBi), that of one D4 "
            f"design by up to {largest(('D4',), at0[0], at0[2])} at 0 dBi with a perfect reference or "
            f"a reference antenna of 0 dBi, and with the user data alone by up to {largest(('D4',), at0[1])} at 0 dBi and "
            f"{largest(('D4',), ('ratio_10dbi_db', 'data/none'))} at 10 dBi. The sets of D4 are nested, so "
            "independent ones can differ by more. "
        )
    runs = [(cases[n].front.get("run") or {}) for n in SEED_SPREAD_CASES if n in cases]
    if len(runs) == 2 and all(r.get("seed") == SEED_RUNS["seed"] for r in runs):
        text += SEED_SPREAD_TEXT
    return text


def _intro(b: Budget, md: list, spread: str = "") -> None:
    need = [float(_db(_required_gamma(m))) for m in ("swerling0", "swerling1")]
    md.append(
        "Computed from the stored sensing records with `satisac.post.detection`; model, references and "
        "limits are defined in `docs/c3/DETECTION_MODEL.md`. A cooperative ground receiver near the "
        "target cancels the direct path and correlates over a coherent interval. The detection ratio "
        "is the signal-to-noise ratio behind the correlator, in the least favourable sensing direction.\n"
    )
    md.append(
        "- **Equal SINDR target.** Designs are compared at stored operating points with the same target "
        "for the user SINDR of the pulse-shaped signal. No value is read between two operating points. "
        "The measured SINDR of each design is printed: that of its calibration where the record has "
        "one, else that of the reported block. Illumination, shares and detection values are always those "
        "of the reported block, so for a calibrated record they come from another block of symbols than "
        "the SINDR, except for D4, whose blocks are the design. A design that measures more than "
        f"{SINDR_TOL_DB:g} dB from the target is marked with ‡ and not ranked. The levels are the lowest, the middle and the highest stored target at "
        "which D2, D3 and D4 all have a feasible record; D2c is shown where it has one. The fronts of the "
        "results report are read differently: at a target they take the admissible design that illuminates "
        "most among those made for this target or a higher one. Admissible is a design that measures its own "
        "SINDR target and keeps the rule on the error-vector magnitude; for D2c the admissible D2 designs "
        "that also meet the leakage ratio and the mask on their reported block are included. Where the front "
        f"takes another design than the one compared here and that one illuminates at least {FRONT_NOTE_DB:g} dB "
        "more, a note names it, and if the design compared is ranked, ¶ marks the target at the maps; the "
        "value here is then not the most the design family can illuminate with at least this SINDR.\n"
        f"- **Budget of the absolute values** (assumptions of the specification): {budget_text(b)}. The "
        "comparison of designs does not depend on the cross section, the distance or the interval, as long "
        "as the echo itself is far below the noise of one symbol (its level is given for each case). The losses lower the "
        "direct path and the recording as well: with 1 dB less of them every point of a map moves by "
        "1 dB towards lower gains on both axes. Clutter with a power chi times the "
        "direct path acts like a gain towards the satellite that is higher by the factor 1 + chi.\n"
        "- **Equal emission rules.** The leakage ratio and the mask margin are read from the reported block, "
        "the error-vector magnitude from the calibration where the record has one. A design that reads short "
        "of the leakage ratio or the mask is stated with its shortfall and with the output power that "
        "removing it would cost, estimated on the test signal behind its drive cap (the table of readings "
        f"below). With a cost below {TIE_DB:g} dB, the smallest difference that is ever ranked, it is marked "
        "with † and stays ranked; otherwise it is marked with § and not ranked, like a design above the "
        "error-vector magnitude rule or one without a measured value for a rule of its case. With fewer than "
        "two ranked designs there is no order and no map.\n"
        "- **Receivers.** A receiver that knows symbol streams and has a recording takes the best of "
        "three ways: streams alone, streams with the recording as canceller, recording alone. The second "
        'way has rows of its own ("mixed").\n'
        f"- **Told apart.** Two designs are told apart from the larger of two margins on: {TIE_DB:g} dB, "
        "and the difference of the two measured SINDRs (up to "
        f"{2 * SINDR_TOL_DB:g} dB) times the local slope of the detection ratio against the measured SINDR. "
        "The slope is the steeper one of the two designs, towards the neighbouring stored targets, for "
        "the same receiver and gains; the largest slopes are given at the end, under the margins of the "
        f"orders. The {TIE_DB:g} dB are a rule of the comparison, not a measured uncertainty. {spread}"
        "An order whose lead is close to its margin can turn into a tie with other symbols or another "
        "seed, and a tie into an order. In an order, "
        '">" stands where every design before it is told apart from every design after it, else "=". '
        "In brackets: the lead of the first design over the one that is hardest to tell apart from it "
        "(named unless it is the second), and the margin this pair needs; then any other pair of "
        f"neighbours that needs more than {TIE_DB:g} dB.\n"
        f"- **Detection probability**: false-alarm probability {PFA:g} per cell; {PD:g} needs {need[0]:.2f} dB "
        f"for a steady and {need[1]:.2f} dB for a Swerling 1 target. Smallest cross sections are for the "
        "steady target.\n"
        "- **Shares.** What the user data leave unexplained has different causes: for D2, D2c and D3 the "
        "sensing streams and the distortion or clipping, for D4 mainly the symbol-level design, which "
        "is not distortion.\n"
        "- The second-order level is an upper reference curve for a receiver with the user data and a "
        "recording. It is a level, not a bound.\n"
        "- Points with a cap on the DC power are not part of this section.\n"
    )


MAIN_CASES = ("s8_nadir_p2_k4", "quick")
CONTRAST_CASES = ("k8_vsat_p2_k4", "quick_ku")


def _pick(cases: dict, preferred, ku: bool) -> str | None:
    """The preferred case, else the first one of the band that has an emission limit."""
    for n in preferred:
        if n in cases:
            return n
    specs = {n: c.front["spec"] for n, c in cases.items()}
    rest = [n for n, s in specs.items() if rep._is_ku(s) == ku and rep._aclr(s) is not None]
    return rest[0] if rest else None


def _no_level_text(case: Case) -> str:
    """Why a case has no level: how many stored targets each of the three designs has."""
    have = ", ".join(f"{d} {len(case.series.get(d, []))}" for d in CORE)
    return (
        "at no stored target do D2, D3 and D4 all have a feasible record with sensing data "
        f"(targets with one: {have} of {len(case.front['points'])})"
    )


def _asked_targets(case: Case, asked, md: list) -> list[float]:
    """Stored targets for the values asked for by hand; a value without one is named."""
    found = {v: case.stored_target(v) for v in asked}
    absent = [f"{v:g}" for v, t in found.items() if t is None]
    if absent:
        stored = sorted({p["target_db"] for s in case.series.values() for p in s})
        md.append(
            f"No stored target within {SAME_TARGET_DB:g} dB of {', '.join(absent)} dB. Stored targets: "
            f"{', '.join(rep._f(t) for t in stored)} dB.\n"
        )
    return list(dict.fromkeys(t for t in found.values() if t is not None))


def _stored_points(levels: list, md: list) -> None:
    """Measured values and remarks of every level, each under its target."""
    for e in levels:
        md.append(f"**Stored points at the user SINDR target {e['target_db']:.2f} dB**\n")
        _reading_table(e, md)
        _remark_lines(e, md)
        _slope_lines(e, md)


def _full_case(case: Case, out: Path, md: list, title: str, sindr_levels) -> dict:
    md.append(f"### {title}: {case.text}\n")
    asked = None if sindr_levels is None else _asked_targets(case, sindr_levels, md)
    result = evaluate_case(case, asked)
    if not result["levels"]:
        if asked is None:
            text = _no_level_text(case)
            md.append(f"{text[0].upper()}{text[1:]}. Nothing is compared.\n")
        return result
    echo = float(_db(max(t.a_e / t.symbol_rate_hz for t in case.unit) * case.n2))
    md.append(
        "One coherent beam of saturated elements arrives over the direct path with "
        f"{case.direct_level_db():.1f} dB per symbol at 0 dBi, losses included; the tested echo antenna has "
        f"{case.receiver.gain_dbi:g} dBi towards the target. Without motion compensation the interval of "
        f"{case.budget.t_int_s:g} s allows a path rate of at most "
        f"{det.range_walk_limit(case.budget.t_int_s, case.payload.occupied_hz):.0f} m/s. The echo of such a beam "
        f"has {echo:.0f} dB per symbol.\n"
    )
    missing = [d for d in DESIGNS if d not in case.series]
    if missing:
        md.append(f"No feasible stored point with a sensing record for: {', '.join(missing)}.\n")
    usable = [e for e in result["levels"] if len(e["ranked"]) > 1]
    shown = usable or [e for e in result["levels"] if e["ranked"]]
    if not shown:
        _stored_points(result["levels"], md)
        md.append("No design is ranked at these targets; nothing is compared.\n")
        return result
    if usable:
        stem = f"fig_det_map_{case.name}.png"
        result["maps"] = map_figure(case, result, out / stem)
        md.append(f"![Design with the largest detection ratio]({stem})\n")
        md.append(
            "Colour and name: design with the largest detection ratio; a stronger colour is a larger "
            "margin over the next design, and the lines give that margin. Grey: the first two or more designs "
            "are not told apart; another one can be clearly behind them there (the table gives the share of the "
            "map on which D4 is behind). Strip at "
            "the bottom: no reference antenna; its ticks give the same margin in dB, and an equals sign "
            "above it marks a narrow part that is not told apart. Circles: gains used in the tables. Above "
            "the columns: order with a perfect reference; ¶ names a ranked design in whose place the front of the "
            "results report takes one that illuminates more (see below the table). Designs marked ‡ or § "
            "below are not on the map.\n"
        )
        _map_text(case, result, md)
    for e in result["levels"]:
        if len(e["ranked"]) < 2:
            md.append(_unranked_text(e) + "\n")
    entry = _middle(shown)
    _stored_points(result["levels"], md)
    at = f"at the user SINDR target {entry['target_db']:.2f} dB"
    stem = f"fig_det_ratio_{case.name}.png"
    ratio_figure(case, entry, out / stem)
    md.append(f"![Detection ratio over the direct-path level]({stem})\n")
    _not_drawn_line(entry, md)
    if entry["bound_d1c_db"] is not None:
        md.append(
            f"The bound D1c on the illumination at this target gives {entry['bound_d1c_db']:.1f} dB with a "
            "perfect reference. It holds for D2, D3 and D4 if they meet the target, not for the clipped "
            "D2c, and it does not know the modulation-quality rule.\n"
        )
    md.append(
        f"**Detection ratio [dB] {at}, 0 dBi towards the satellite** (in brackets: detection probability, "
        "steady / Swerling 1)\n"
    )
    _probability_table(entry, md)
    md.append(f"**Loss against the matched bound [dB] {at}**, by gain towards the satellite\n")
    _cells_table(entry, "loss_db", md)
    md.append(f"**Smallest detectable cross section [dBsm] {at}**, by gain towards the satellite\n")
    _cells_table(entry, "cross_section_dbsm", md)
    stem = f"fig_det_sigma_{case.name}.png"
    cross_section_figure(case, entry, out / stem)
    md.append(f"![Smallest detectable cross section]({stem})\n")
    _not_drawn_line(entry, md)
    md.append(f"**Echo budget: smallest cross section [dBsm] {at}, 0 dBi towards the satellite**\n")
    result["echo_budget"] = _budget_table(case, entry, md)
    return result


SHORT_KEYS = ("perfect", "data/none", "data/0", "recording/0", "input")


def _short_cases(cases: dict, md: list) -> dict:
    """Other cases: order and smallest cross section at the middle one of their targets."""
    results, rows, notes = {}, [], []
    for name, case in cases.items():
        results[name] = result = evaluate_case(case)
        label = f"{case.text} (`{name}`)"  # runs can differ in the layout or the seed only
        if not result["levels"]:
            rows.append([label, "–", *("–" for _ in SHORT_KEYS)])
            notes.append(f"- {label}: {_no_level_text(case)}.\n")
            continue
        entry = _middle(result["levels"])
        cells = []
        for key in SHORT_KEYS:
            order = ranked(entry, key, 0.0)
            if len(order) < 2:
                cells.append(order_text(order))
                continue
            best = entry["designs"][order[0][0]]["receivers"][key]["0"]["cross_section_dbsm"]
            cells.append(f"{order_of(entry, key, 0.0)}; {_num(best)} dBsm")
        absent = [d for d in DESIGNS if d not in entry["designs"]]
        text = label + (f" (without {', '.join(absent)})" if absent else "")
        rows.append([text, rep._f(entry["target_db"]), *cells])
        _remark_lines(entry, notes, label)
        _slope_lines(entry, notes, label)
    labels = {r.key: r.label for r in receivers()}
    md.append("### Other cases, 0 dBi towards the satellite\n")
    md.append(
        "Order of the detection ratio with the lead of the first design and the margin it needs, and the smallest cross section "
        "of the first design, at the middle one of the stored targets of each case. Rows are not at equal "
        "SINDR and are not compared with each other. Designs that miss their target or a rule, and what the "
        "calibration says about a design, are named "
        "below the table.\n"
    )
    header = ["Case", "SINDR target [dB]", *(labels[k] for k in SHORT_KEYS)]
    md.append(rep._table(header, rows) + "\n")
    if notes:
        md.append("".join(notes))
    elsewhere = [
        f"`{name}` ({d} at {e['target_db']:.2f} dB, {e['designs'][d]['front_gain_db']:.2f} dB)"
        for name, r in results.items()
        for e in r["levels"]
        if e is not _middle(r["levels"])
        for d in _off_front(e)
    ]
    text = "The lowest and the highest target of each case, with their remarks, are in `detection.json` only. "
    if elsewhere:
        text += (
            "At these of them the front of the results report takes another design than the one ranked, and "
            f"it illuminates more by the amount given: {', '.join(elsewhere)}. "
        )
    md.append(text.rstrip() + "\n")
    return results


def _sensitivity(cases: dict, md: list) -> dict | None:
    """Saturation power: cases that differ in the reference back-off only.

    At a target all of them store; without one, each case at its target nearest to the middle one
    of the main case, with a sentence that the rows are not at equal SINDR.
    """
    base = cases.get(MAIN_CASES[0])
    if base is None:
        return None

    def rest(c):
        return {
            k: v for k, v in c.front["spec"].items() if k not in ("name", "obo", "caps", "offsets")
        }

    group = {n: c for n, c in cases.items() if rest(c) == rest(base)}
    group = dict(sorted(group.items(), key=lambda i: i[1].payload.reference_obo_db))
    if len({c.payload.reference_obo_db for c in group.values()}) < 2:
        return None
    empty = [n for n, c in group.items() if not c.targets_db]
    if empty:
        md.append("### Saturation power of the main case\n")
        names = ", ".join(f"`{n}`" for n in empty)
        md.append(f"Not stated: no target with D2, D3 and D4 together in {names}.\n")
        return None
    common = shared_targets([base, *group.values()])
    goal = _middle(common or base.targets_db)
    entries = {}
    for n, c in group.items():
        target = min(c.targets_db, key=lambda t: abs(t - goal))
        entries[n] = evaluate_case(c, [target])["levels"][0]
    shared = [d for d in DESIGNS if all(d in e["designs"] for e in entries.values())]
    keys = ("perfect", "data/none", "data/0")
    rows, notes, out = [], [], {"same_target": bool(common), "cases": {}}
    for n, entry in entries.items():
        obo = group[n].payload.reference_obo_db
        rows_of = entry["designs"]
        vals = {
            f"{key}, {d}": rows_of[d]["receivers"][key]["0"]["cross_section_dbsm"]
            for key in keys
            for d in shared
        }
        out["cases"][n] = {
            "reference_obo_db": obo,
            "target_db": entry["target_db"],
            "not_ranked": [d for d in shared if not rows_of[d]["comparable"]],
            "dbsm": vals,
        }
        cells = [_num(vals[f"{key}, {d}"]) + _mark(rows_of[d]) for key in keys for d in shared]
        rows.append([f"{obo:g} dB", rep._f(entry["target_db"]), *cells])
        _remark_lines(entry, notes, f"{obo:g} dB")
    labels = {r.key: r.label for r in receivers()}
    header = ["Reference back-off", "SINDR target [dB]"]
    header += [f"{labels[k]}, {d}" for k in keys for d in shared]
    md.append("### Saturation power of the main case\n")
    md.append(
        "Smallest cross section [dBsm] at one stored SINDR target, 0 dBi towards the satellite.\n"
        if common
        else "Smallest cross section [dBsm], 0 dBi towards the satellite. The cases store no common SINDR "
        "target; each one is shown at its target nearest to the middle one of the main case. **The rows "
        "are at different targets and are not a comparison at equal user quality.**\n"
    )
    md.append(rep._table(header, rows) + "\n")
    if notes:
        md.append("".join(notes))
    return out


def _limit_sweep(limits: dict, budget: Budget, meta: dict | None, md: list) -> list | None:
    """Sweep of the leakage limit at fixed targets: every stored point with its measured SINDR."""
    if not limits or meta is None:
        return None
    rxs = {r.key: r for r in receivers()}
    rows, out, absent = [], [], []
    for name, p in limits["points"].items():
        spec = limits["spec"] | {
            "aclr": None if name.startswith("none") else float(name.split("_")[0])
        }
        # the results report reads no front from the sweep: every design is the one of its point
        case = Case(name, {"spec": spec, "meta": meta, "points": [p]}, budget, on_front=False)
        none = [d for d in DESIGNS if (p["designs"].get(d) or {}).get("feasible") is False]
        if none:
            limit = (
                "without a limit" if spec["aclr"] is None else f"at a limit of {spec['aclr']:g} dB"
            )
            absent.append(f"{' and '.join(none)} {limit} and a target of {p['gamma_db']:.2f} dB")
        for d, point in case.points_at(p["gamma_db"]).items():
            values = {k: float(case.ratio_db(point, rxs[k], 0.0)) for k in SHORT_KEYS}
            out.append(
                {"limit_db": spec["aclr"], "target_db": p["gamma_db"], "design": d}
                | {k: point[k] for k in POINT_KEYS}
                | {"ratio_db": values}
            )
            limit = "none" if spec["aclr"] is None else f"{spec['aclr']:g}"
            rows.append(
                [limit, rep._f(p["gamma_db"]), d, rep._f(point["sindr_db"]) + _mark(point)]
                + [_num(v) for v in values.values()]
                + ["; ".join(point["remarks"] + point["states"]) or "–"]
            )
    if not rows:
        return None
    md.append("### Sweep of the leakage limit, 0 dBi towards the satellite\n")
    md.append(
        "Detection ratio [dB] of the stored points. Rows are compared at the same target only; ‡ marks "
        f"designs that measure more than {SINDR_TOL_DB:g} dB from it, which are not at equal user quality, "
        "§ designs that are not ranked for an emission rule and † designs that read short of one and stay "
        "ranked.\n"
    )
    header = ["Leakage limit [dB]", "Target [dB]", "Design", "Measured SINDR [dB]"]
    header += [*(rxs[k].label for k in SHORT_KEYS), "Remarks"]
    md.append(rep._table(header, rows) + "\n")
    if absent:
        md.append(f"No feasible design, and therefore no row: {'; '.join(absent)}.\n")
    return out


def layout_groups(fronts: dict) -> list[list[str]]:
    """Names of fronts that differ in the layout or the seed only (groups of two or more)."""
    groups = {}
    for n, fr in fronts.items():
        same = {k: v for k, v in fr["spec"].items() if k not in LAYOUT_KEYS}
        groups.setdefault(json.dumps(same, sort_keys=True), []).append(n)
    return [g for g in groups.values() if len(g) > 1]


def same_design_blocks(robust: dict | None) -> list[tuple[str, dict, list]]:
    """Designs that ``robustness.json`` evaluates on more than one set of symbols.

    Returns (design, entry of the file, shaped records). Two linear records belong to one design
    if their symbol-rate illumination is the same number.
    """
    out = []
    for r in (robust or {}).values():
        if not isinstance(r, dict) or "pulse_shaped" not in r:
            continue
        linear = {
            "D2": r.get("d2_reference", {}).get("output", {}),
            "D3": r.get("D3", {}),
        }
        for d, other in linear.items():
            first = r["pulse_shaped"].get(d)
            if not first or "gs" not in other or "shaped" not in other:
                continue
            if np.isclose(first["symbol_rate"]["gs"], other["gs"], rtol=1e-9, atol=0.0):
                out.append((d, r, [first["shaped"], other["shaped"]]))
        pooled = [b["shaped"] for b in r.get("constant_envelope", {}).get("pooled", [])]
        if len(pooled) > 1:
            out.append(("D4", r, pooled))
    return [(d, r, s) for d, r, s in out if all("sensing" in x for x in s)]


SCATTER_KEYS = ("perfect", "data/none", "data/0")


def block_ratios(robust: dict | None, budget: Budget) -> list[dict]:
    """Detection ratios of one design on different sets of symbols (:func:`same_design_blocks`).

    Each: ``case`` in words, ``target_db``, ``design``, ``symbols`` and ``sindr_db`` of the sets and
    the ratios by receiver at 0 dBi (``ratio_db``) and 10 dBi towards the satellite.
    """
    out, rxs = [], {r.key: r for r in receivers()}
    for d, r, shaped in same_design_blocks(robust):
        case = Case("robustness", {"spec": r["spec"], "meta": r["meta"], "points": []}, budget)
        ratios = {
            name: {
                k: [float(case.ratio_db({"shaped": s}, rxs[k], g)) for s in shaped]
                for k in SCATTER_KEYS
            }
            for name, g in (("ratio_db", 0.0), ("ratio_10dbi_db", 10.0))
        }
        out.append(
            {"case": case.text, "target_db": r.get("gamma_db"), "design": d}
            | {"symbols": [s["sensing"]["n_symbols"] for s in shaped]}
            | {"sindr_db": [s["min_sindr_db"] for s in shaped]}
            | ratios
        )
    return out


def _scatter(cases: dict, blocks: list, md: list) -> dict:
    """Scatter over layouts and seeds, and between blocks of symbols of one design."""
    out = {"layouts": [], "blocks": blocks}
    md.append("### Scatter\n")
    keys = SCATTER_KEYS
    labels = {r.key: r.label for r in receivers()}
    rows, notes, apart = [], [], []
    for names in layout_groups({n: c.front for n, c in cases.items()}):
        members = [cases[n] for n in names]
        common = shared_targets(members)
        if not common:
            apart.append(names)
            continue
        goal = _middle(common)
        entries = [evaluate_case(c, [c.stored_target(goal)])["levels"][0] for c in members]
        shared = [d for d in DESIGNS if all(d in e["designs"] for e in entries)]
        group = {"cases": names, "target_db": goal, "not_ranked": {}, "ratio_db": {}}
        for d in shared:
            of_d = [e["designs"][d] for e in entries]
            group["not_ranked"][d] = [
                n for n, r in zip(names, of_d, strict=True) if not r["comparable"]
            ]
            worst = {k: all(r[k] for r in of_d) for k in ("on_target", "rules_met", "rules_rank")}
            row = [members[0].text, len(names), rep._f(goal), d + _mark(worst)]
            for key in keys:
                v = [e["designs"][d]["receivers"][key]["0"]["ratio_db"] for e in entries]
                group["ratio_db"][f"{key}, {d}"] = v
                row.append(f"{np.mean(v):.1f} ({np.min(v):.1f} to {np.max(v):.1f})")
            rows.append(row)
        for n, e in zip(names, entries, strict=True):
            _remark_lines(e, notes, f"`{n}`")
        out["layouts"].append(group)
    out["layouts_without_common_target"] = apart
    if rows:
        md.append(
            "Detection ratio [dB] over layouts and seeds, mean (smallest to largest), at the same stored"
            " SINDR target:\n"
        )
        header = ["Case", "Runs", "SINDR target [dB]", "Design", *(labels[k] for k in keys)]
        md.append(rep._table(header, rows) + "\n")
        if notes:
            md.append("".join(notes))
    if apart:
        text = "; ".join(", ".join(f"`{n}`" for n in names) for names in apart)
        md.append(
            "These runs differ in the layout or the seed only, but share no stored target at which D2, D3 "
            f"and D4 all have a record; their scatter is not stated: {text}.\n"
        )
    if not rows and not apart:
        md.append(
            "**The data hold one layout and one seed per case. The scatter over layouts and seeds that the "
            "specification asks for cannot be stated from them.**\n"
        )
    rows = []
    for b in blocks:
        off = b["target_db"] is not None and any(
            abs(v - b["target_db"]) > SINDR_TOL_DB for v in b["sindr_db"]
        )
        rows.append(
            [b["case"], rep._f(b["target_db"]), b["design"] + (" ‡" if off else "")]
            + [", ".join(map(str, b["symbols"])), ", ".join(rep._f(v) for v in b["sindr_db"])]
            + [", ".join(rep._f(v) for v in b["ratio_db"][k]) for k in keys]
        )
    if rows:
        md.append(
            "Detection ratio [dB] of one design evaluated on different sets of symbols, 0 dBi towards the "
            "satellite. The sets of D2 and D3 are independent; those of D4 are pooled from the same blocks "
            "(the first set is part of the later ones), so their spread is smaller than that of "
            f"independent sets. ‡ marks designs that measure more than {SINDR_TOL_DB:g} dB from the target "
            "on a set.\n"
        )
        header = ["Case", "SINDR target [dB]", "Design", "Symbols", "SINDR of each set [dB]"]
        md.append(rep._table([*header, *(labels[k] for k in keys)], rows) + "\n")
    return out


SLOPE_KEYS = (
    ("perfect", "with a perfect reference"),
    ("data/none", "with the user data and no reference antenna"),
    ("data/0", "with the user data and a reference antenna of 0 dBi"),
    ("recording/0", "with only the recording of such an antenna"),
)
NEAR_DB = 0.05  # a lead this close to its margin is named


def steepest_slopes(cases: dict) -> dict:
    """Steepest change of the detection ratio between two neighbouring stored points (dB per dB).

    By receiver of ``SLOPE_KEYS``, at 0 dBi towards the satellite, over all cases and designs, with
    the case, the design and the two targets. Neighbours are taken as in :meth:`Case.slope`.
    """
    out, rxs = {}, {r.key: r for r in receivers()}
    for key, _ in SLOPE_KEYS:
        for name, case in cases.items():
            for d, series in case.series.items():
                ratio = [float(case.ratio_db(p, rxs[key], 0.0)) for p in series]
                for i, p in enumerate(series):
                    for j in range(i + 1, len(series)):
                        apart = series[j]["sindr_db"] - p["sindr_db"]
                        if abs(apart) >= SINDR_TOL_DB:
                            break
                    else:
                        continue
                    slope = abs((ratio[j] - ratio[i]) / apart)
                    if slope > out.get(key, {"db_per_db": -1.0})["db_per_db"]:
                        out[key] = {"db_per_db": slope, "case": name, "design": d}
                        out[key]["targets_db"] = [p["target_db"], series[j]["target_db"]]
    return out


def _margins(cases: dict, results: dict, md: list) -> dict:
    """How steep the slopes are, how far they widen the margins, and which leads are close."""
    slopes, widest, close = steepest_slopes(cases), 0.0, []
    for name, result in results.items():
        for e in result["levels"]:
            if len(e["ranked"]) < 2:
                continue
            for key in e["designs"][e["ranked"][0]]["receivers"]:
                for g in G_D_DBI:
                    order = ranked(e, key, g)
                    rows = [e["designs"][d] for d, _ in order]
                    at = np.array([r["sindr_db"] for r in rows])
                    slope = [r["receivers"][key][f"{g:g}"]["slope_db_per_db"] or 0.0 for r in rows]
                    term = np.abs(np.subtract.outer(at, at)) * np.maximum.outer(slope, slope)
                    widest = max(widest, float(term.max()))
            for key in SHORT_KEYS:
                order = ranked(e, key, 0.0)
                need = _needed(e, key, 0.0, order)
                for i, (a, x) in enumerate(order):
                    for j, (b, y) in list(enumerate(order))[i + 1 :]:
                        if abs(x - y - need[i, j]) < NEAR_DB:
                            pair = {"case": name, "target_db": e["target_db"], "receiver": key}
                            pair |= {"designs": [a, b], "lead_db": x - y, "needs_db": need[i, j]}
                            close.append(pair)
    out = {"steepest_slopes": slopes, "largest_slope_margin_db": widest, "close": close}
    md.append("### Margins of the orders\n")
    if slopes:
        parts = [
            f"{v['db_per_db']:.1f} dB per dB {words} ({v['design']}, `{v['case']}`, between the targets "
            f"{v['targets_db'][0]:.2f} and {v['targets_db'][1]:.2f} dB)"
            for key, words in SLOPE_KEYS
            if (v := slopes.get(key))
        ]
        md.append(
            "Steepest change of the detection ratio with the measured SINDR between two neighbouring stored "
            f"points of a design, over all cases, at 0 dBi towards the satellite: {'; '.join(parts)}.\n"
        )
    text = (
        "At the levels and gains of the tables the difference of the measured SINDRs times the slope is at "
        f"most {widest:.2f} dB between two ranked designs"
    )
    md.append(
        text
        + (
            f", so the margin is {TIE_DB:g} dB for every pair.\n"
            if widest <= TIE_DB
            else f"; where it exceeds {TIE_DB:g} dB it is the margin.\n"
        )
    )
    if close:
        labels = {r.key: r.label for r in receivers()}
        lines = {}
        for c in close:
            at = f"- `{c['case']}`, target {c['target_db']:.2f} dB: "
            pair = f"{c['designs'][0]} over {c['designs'][1]} {c['lead_db']:.2f} dB"
            lines.setdefault(at, {}).setdefault(pair, []).append(labels[c["receiver"]])
        md.append(
            f"Leads within {NEAR_DB:g} dB of the margin, at 0 dBi towards the satellite, over the "
            "receivers of the table of the other cases and all levels. Whether such a pair is told apart is "
            "decided by less than the scatter stated above:\n"
        )
        md.append(
            "\n".join(
                at + "; ".join(f"{pair} ({', '.join(who)})" for pair, who in pairs.items()) + "."
                for at, pairs in lines.items()
            )
            + "\n"
        )
    return out


# Outcome of the runs behind DEC-45 for the mask of D4: one target of this case, twelve draws
MASK_DRAWS_CASE = "k8_vsat_p2_k4"
MASK_DRAWS_TEXT = (
    f"Over twelve draws of symbols at the target 5.94 dB of `{MASK_DRAWS_CASE}` the spectrum of the D4 "
    "design does not lie above the expected one of the test signal (mean difference -0.04 dB, 95 % "
    "interval -0.22 to +0.16 dB), so the common side there is no sign of excess emission. "
)


def one_sided(cases: dict, read: dict) -> list[dict]:
    """Families whose stored designs all read short of a rule (two designs or more).

    D4 designs below the amplitude of their drive cap are left out: they have margin by their lower
    drive. Each: ``case``, ``design``, ``rule``, ``shortfall_db`` of the designs counted, and
    ``band_db`` (lowest and highest margin of the test signal at the cap).
    """
    out = []
    for name in read:
        for d, series in cases[name].series.items():
            band = (read[name]["designs"].get(d) or {}).get("band") or {}
            factors = [p["amplitude_factor"] for p in series]
            at_cap = [p for p, a in zip(series, factors, strict=True) if a is None or a >= 1.0]
            for rule, (low, _, high) in band.items():
                short = [p["shortfall_db"].get(rule, 0.0) for p in at_cap]
                if len(short) > 1 and min(short) > 0.0:
                    out.append({"case": name, "design": d, "rule": rule})
                    out[-1] |= {"shortfall_db": short, "band_db": [low, high]}
    return out


def _reading_notes(cases: dict, read: dict, md: list) -> None:
    """What the table of readings leaves out, and shortfalls that lie on one side."""
    absent = [f"`{n}`" for n in cases if n not in read]
    if absent:
        md.append(
            "Not in the table, because neither the leakage ratio nor the mask is a rule there: "
            f"{', '.join(absent)}.\n"
        )
    md.append(
        "The margins of the test signal in the table are those of independent element signals. They describe "
        "neither D3 nor D4, whose elements carry related signals (DEC-45).\n"
    )
    sided = one_sided(cases, read)
    if not sided:
        return
    items = [
        f"{e['design']} in `{e['case']}`, {emission.SPECTRAL[e['rule']]}: {len(e['shortfall_db'])} designs, "
        f"short by {min(e['shortfall_db']):.2f} to {max(e['shortfall_db']):.2f} dB (test signal "
        f"{e['band_db'][0]:.2f} to {e['band_db'][1]:.2f} dB)"
        for e in sided
    ]
    text = (
        "Shortfalls on one side: in these families every stored design reads short of the rule named; of D4 "
        f"only the designs at the full amplitude of the drive cap are counted. {'; '.join(items)}. All targets "
        "of a case use the same symbols, so these readings are close to one draw read several times, and "
        "their common side says nothing about their scatter. Other draws were examined only for the mask of "
        "D4 in Ku band and for the leakage ratio of D3 in S band, each at one target (DEC-45). "
    )
    runs = {
        e["case"]: cases[e["case"]].front.get("run") or {} for e in sided if e["rule"] == "mask"
    }
    if runs.get(MASK_DRAWS_CASE, {}).get("seed") == SEED_RUNS["seed"]:
        text += MASK_DRAWS_TEXT
    md.append(text.rstrip() + "\n")


def report_detection(
    fronts: dict,
    out: Path,
    md: list,
    summary: dict,
    limits: dict | None = None,
    robust: dict | None = None,
    budget: Budget | None = None,
    sindr_levels=None,
) -> None:
    """Append the detection section to ``md``, its numbers to ``summary["detection"]``.

    ``fronts``, ``limits`` and ``robust`` are the contents of the result files as
    ``c3_report._load`` returns them. Figures are written to ``out``.
    """
    budget = budget or Budget()
    md.append("## Detection by a ground receiver\n")
    cases, skipped = {}, {}
    for name, fr in fronts.items():
        try:
            case = Case(name, fr, budget)
        except ValueError as err:
            skipped[name] = str(err)
            continue
        if case.series:
            cases[name] = case
        else:
            skipped[name] = "no sensing records"
    result = {"budget": dataclasses.asdict(budget), "pfa": PFA, "pd": PD, "tie_db": TIE_DB}
    result |= {
        "sindr_tolerance_db": SINDR_TOL_DB,
        "same_target_db": SAME_TARGET_DB,
        "skipped": skipped,
        "cases": {},
    }
    read = {n: r for n, c in cases.items() if (r := rep.emission_readings(c.front)) is not None}
    result["emission_readings"] = read
    summary["detection"] = result
    blocks = block_ratios(robust, budget)
    if cases:
        _intro(budget, md, _spread_text(cases, blocks))
        rep.write_emission_readings(read, md)
        if read:
            _reading_notes(cases, read, md)
    if skipped:
        md.append("Left out: " + "; ".join(f"`{n}` ({why})" for n, why in skipped.items()) + ".\n")
    if not cases:
        md.append("No stored front carries sensing records of the present scenario.\n")
        return
    main = _pick(cases, MAIN_CASES, False)
    ku = _pick(cases, CONTRAST_CASES, True)
    for name, title in ((main, "Main case"), (ku, "Contrast case")):
        if name is not None:
            result["cases"][name] = _full_case(cases[name], out, md, title, sindr_levels)
    if ku is not None and main is not None:
        diff = cases[main].direct_level_db() - cases[ku].direct_level_db()
        md.append(
            f"The direct path of the Ku-band case is {diff:.0f} dB weaker relative to the noise at the same "
            "gain. That is an input from the link budgets, not a finding.\n"
        )
    rest = {n: c for n, c in cases.items() if n not in (main, ku)}
    if rest:
        result["cases"] |= _short_cases(rest, md)
    result["sensitivity"] = _sensitivity(cases, md)
    same = [c for c in cases.values() if _same_case(c.front["spec"], (limits or {}).get("spec"))]
    result["limit_sweep"] = _limit_sweep(
        limits, budget, same[0].front["meta"] if same else None, md
    )
    result["scatter"] = _scatter(cases, blocks, md)
    result["margins"] = _margins(cases, result["cases"], md)


def _same_case(spec: dict, other: dict | None) -> bool:
    """Whether two specs describe the same scenario (layout, users and saturation power)."""
    names = ("key", "p", "amp", "n_users", "spacing_bw", "target_offset_bw", "obo")
    defaults = {"n_users": 4}
    return other is not None and all(
        spec.get(n, defaults.get(n)) == other.get(n, defaults.get(n)) for n in names
    )


def _plain(x):
    """Content for a JSON file: no NaN or infinity (None instead), no numpy types."""
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, list | tuple):
        return [_plain(v) for v in x]
    if isinstance(x, bool | np.bool_):
        return bool(x)
    if isinstance(x, float | np.floating):
        return float(f"{x:.6g}") if np.isfinite(x) else None
    return x


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--data", type=Path, default=Path("results/c3/data"))
    parser.add_argument("--out", type=Path, default=Path("results/c3/detection"))
    parser.add_argument("--range-km", type=float, default=Budget.r_r_m / 1e3)
    parser.add_argument("--interval", type=float, default=Budget.t_int_s, help="seconds")
    parser.add_argument("--rcs", type=float, default=Budget.rcs_dbsm, help="dBsm")
    parser.add_argument("--losses", type=float, default=Budget.losses_db, help="dB")
    parser.add_argument("--clutter", type=float, default=0.0, help="power over the direct path")
    parser.add_argument(
        "--sindr",
        type=float,
        nargs="+",
        help="stored user SINDR targets (dB) of the two full cases",
    )
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    budget = Budget(args.range_km * 1e3, args.interval, args.rcs, args.losses, args.clutter)
    fronts = {p.stem[len("front_") :]: rep._load(p) for p in sorted(args.data.glob("front_*.json"))}
    md = ["# C3 detection results\n"]
    md.append(f"Generated by `scripts/c3_detection.py` from the files in `{args.data}`.\n")
    summary = {}
    extra = [rep._load(args.data / f"{n}.json") for n in ("limits", "robustness")]
    levels = sorted(args.sindr) if args.sindr else None
    report_detection(fronts, args.out, md, summary, *extra, budget, levels)
    (args.out / "DETECTION.md").write_text("\n".join(md) + "\n")
    text = json.dumps(_plain(summary["detection"]), indent=1, allow_nan=False)
    (args.out / "detection.json").write_text(text + "\n")
    print(f"wrote {args.out / 'DETECTION.md'} ({len(summary['detection']['cases'])} cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
