"""Detection tables and figures of candidate C3 from the stored sensing records.

    uv run python scripts/c3_detection.py [--data results/c3/data] [--out results/c3/detection]

Reads the "sensing" records that ``c3_experiments.py`` stores with every pulse-shaped evaluation and
computes what ``docs/c3/DETECTION_MODEL.md`` (Section 9) asks for with ``satisac.post.detection``:
detection ratio, detection probability, loss against the matched bound and smallest detectable
cross section for each reference of the receiver, and the map over the direct-path level and the
gain of the reference antenna. Writes DETECTION.md, detection.json and fig_det_*.png. No design is
computed here. :func:`report_detection` adds the same section to another report.

Designs are compared at equal *achieved* user SINDR of the pulse-shaped signal. Values between two
stored points are read by linear interpolation (decibels against decibels); a design is never
extrapolated. Where only a nearest point exists it is named with its own SINDR.
"""

import argparse
import dataclasses
import itertools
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

DESIGNS = ("D2", "D2c", "D3", "D4")  # fixed order in every table and figure
SINDR_TOL_DB = (
    0.1  # nearest points further from the common SINDR than this are marked and not ranked
)
WIDE_BRACKET_DB = 5.5  # the fronts have a point at least every 5 dB; wider brackets are named
# Smaller differences are not ranked: about 1.5 standard deviations of the difference of two values
# limited by the direct path, each with 0.23 dB of scatter from one 2048-symbol block to the next
TIE_DB = 0.5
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


def receivers() -> list[Receiver]:
    """Receivers of the tables, in fixed order."""
    out = [Receiver("perfect", "perfect reference (R3, matched bound)", (("R3", "R3"),))]
    for name, stream, label in (("data", "R1u", "user data"), ("streams", "R1s", "all streams")):
        for g in (None, *G_REF_DBI, "own"):
            text = f"{label}, {_gain_text(g)}"
            out.append(Receiver(f"{name}/{_gain_key(g)}", text, _known(stream, g), g))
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


def usable_points(front: dict, design: str) -> list[dict]:
    """Points of a design with a sensing record, in order of the achieved SINDR.

    Each: ``sindr_db`` (achieved, pulse-shaped, smallest over users), ``gamma_db`` (target),
    ``shaped`` and ``remarks`` (what the measured signal misses).
    """
    out = []
    for p in front["points"]:
        r = p["designs"].get(design)
        shaped = (r or {}).get("shaped")
        if not (r and r.get("feasible") and shaped and shaped.get("sensing")):
            continue
        rules = (p.get("limits") or {}).get("emission") or {}
        aclr = rep._aclr(front["spec"])
        out.append(
            {
                "sindr_db": shaped["min_sindr_db"],
                "gamma_db": p["gamma_db"],
                "shaped": shaped,
                "remarks": _remarks(r, shaped, aclr, rules.get("evm_max")),
            }
        )
    return sorted(out, key=lambda q: q["sindr_db"])


def _remarks(rec: dict, shaped: dict, aclr, evm) -> list[str]:
    """Rules the measured signal misses by more than the tolerance of the report (in dB)."""
    out = []
    if aclr is not None and shaped.get("aclr_db", np.inf) < aclr - rep.ACLR_TOL_DB:
        out.append(f"leakage ratio {aclr - shaped['aclr_db']:.2f} dB short")
    if shaped.get("mask_margin_db", 0.0) < -rep.ACLR_TOL_DB:
        out.append(f"emission mask {-shaped['mask_margin_db']:.2f} dB short")
    if evm is not None and 20.0 * np.log10(shaped["evm_max"] / evm) > rep.ACLR_TOL_DB:
        out.append(f"error-vector magnitude {100 * shaped['evm_max']:.1f} % (rule {100 * evm:g} %)")
    if rec.get("validated") is False:
        out.append("not validated by the search")
    return out


@dataclass(frozen=True)
class Reading:
    """How a design is read at a common SINDR: ``points`` with ``weights``.

    ``kind``: "between" two stored points, "point" (a stored point at this SINDR, within
    ``SINDR_TOL_DB``) or "nearest" (a stored point further away, which is not comparable).
    """

    kind: str
    points: tuple
    weights: tuple
    sindr_db: float

    @property
    def comparable(self) -> bool:
        return self.kind != "nearest"

    @property
    def width_db(self) -> float:
        return self.points[-1]["sindr_db"] - self.points[0]["sindr_db"]

    def value(self, fn):
        """Weighted mean of ``fn(point)``, which returns decibels (arrays are allowed)."""
        parts = [np.asarray(fn(p), dtype=float) for p in self.points]
        if len(parts) == 1:
            return parts[0]
        return self.weights[0] * parts[0] + self.weights[1] * parts[1]


def read_at(points: list[dict], sindr_db: float) -> Reading | None:
    """Reading of a design at the achieved SINDR ``sindr_db``; None without any point."""
    if not points:
        return None
    x = [p["sindr_db"] for p in points]
    near = int(np.argmin(np.abs(np.subtract(x, sindr_db))))
    if x[near] == sindr_db:
        return Reading("point", (points[near],), (1.0,), x[near])
    if x[0] < sindr_db < x[-1]:
        i = int(np.searchsorted(x, sindr_db)) - 1
        w = (sindr_db - x[i]) / (x[i + 1] - x[i])
        return Reading("between", (points[i], points[i + 1]), (1.0 - w, w), sindr_db)
    kind = "point" if abs(x[near] - sindr_db) <= SINDR_TOL_DB else "nearest"
    return Reading(kind, (points[near],), (1.0,), x[near])


def common_levels(series: dict) -> list[float]:
    """Low end, middle and high end (dB) of the SINDR range all designs of ``series`` cover."""
    lo = max(p[0]["sindr_db"] for p in series.values())
    hi = min(p[-1]["sindr_db"] for p in series.values())
    if hi < lo:
        return []
    # rounded inwards, so that every design has points on both sides
    a, b = np.ceil(lo * 10 - 1e-9) / 10, np.floor(hi * 10 + 1e-9) / 10
    if b < a:
        return [float(0.5 * (lo + hi))]
    return [float(v) + 0.0 for v in dict.fromkeys((a, round(0.5 * (a + b), 1), b))]


# --------------------------------------------------------------------------- one case


class Case:
    """Stored front with the geometry its detection values need."""

    def __init__(self, name: str, front: dict, budget: Budget):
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
        self.series = {d: s for d in DESIGNS if (s := usable_points(front, d))}
        self.levels = common_levels(self.series) if self.series else []

    @property
    def text(self) -> str:
        return rep._case_text(self.front["spec"])

    @property
    def middle(self) -> float:
        return self.levels[len(self.levels) // 2]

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
        need = det.required_gamma(PD, PFA)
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

    def bound_db(self, sindr_db: float) -> float | None:
        """Matched detection ratio at the illumination of the bound D1c, or None.

        Read between the stored targets. D1c bounds D2, D3 and D4, not the clipped D2c, and does not
        know the modulation-quality rule.
        """
        pts = sorted(
            (p["gamma_db"], float(_db(rep._bound_gain(r))))
            for p in self.front["points"]
            if (r := p["designs"].get("D1c")) and r.get("feasible")
        )
        if not pts or not pts[0][0] <= sindr_db <= pts[-1][0]:
            return None
        gs = np.interp(sindr_db, [p[0] for p in pts], [p[1] for p in pts])
        # gs is the smallest illumination over the directions
        return float(gs + _db(max(t.a_e for t in self.unit) * self.budget.t_int_s * self.n2))


def probabilities(ratio_db) -> tuple[float, float]:
    """Detection probability of a steady and of a Swerling 1 target at ``PFA``."""
    g = float(link.undb(ratio_db))
    return float(det.pd_swerling0(g, PFA)), float(det.pd_swerling1(g, PFA))


def evaluate_case(case: Case, sindr_levels=None) -> dict:
    """Every number of the tables for one case, as plain values."""
    rxs = [r for r in receivers() if not (r.level and case.budget.chi)]
    matched = rxs[0]
    out = {
        "case": case.text,
        "direct_level_at_0dbi_db": case.direct_level_db(),
        "designs": list(case.series),
        "range_db": {
            d: [s[0]["sindr_db"], s[-1]["sindr_db"], len(s)] for d, s in case.series.items()
        },
        "levels": [],
    }
    for s_db in case.levels if sindr_levels is None else sindr_levels:
        entry = {"sindr_db": s_db, "designs": {}}
        for d, points in case.series.items():
            rd = read_at(points, s_db)
            first = rd.value(lambda p: case.ratio_db(p, matched, 0.0))
            row = {
                "kind": rd.kind,
                "sindr_db": rd.sindr_db,
                "comparable": rd.comparable,
                "stored_sindr_db": [p["sindr_db"] for p in rd.points],
                "stored_target_db": [p["gamma_db"] for p in rd.points],
                "bracket_db": rd.width_db,
                "remarks": sorted({r for p in rd.points for r in p["remarks"]}),
                "i_ch_db": float(rd.value(lambda p: _in_channel_db(p, case.n2))),
                "share": {
                    ref: [
                        min(
                            det.coherence(p["shaped"]["sensing"], t, ref)
                            for t in range(len(case.unit))
                        )
                        for p in rd.points
                    ]
                    for ref in ("R1u", "R1s", "R1x")
                },
                "receivers": {},
            }
            for rx in rxs:
                cells = {}
                for g in G_D_DBI:
                    ratio = float(rd.value(lambda p, rx=rx, g=g: case.ratio_db(p, rx, g)))
                    pd0, pd1 = probabilities(ratio)
                    cells[f"{g:g}"] = {
                        "ratio_db": ratio,
                        "loss_db": float(first) - ratio,
                        "pd_steady": pd0,
                        "pd_swerling1": pd1,
                        "cross_section_dbsm": float(
                            rd.value(lambda p, rx=rx, g=g: case.cross_section_dbsm(p, rx, g))
                        ),
                    }
                row["receivers"][rx.key] = cells
            entry["designs"][d] = row
        entry["bound_d1c_db"] = case.bound_db(s_db)
        out["levels"].append(entry)
    return out


def _in_channel_db(point: dict, n2: float) -> float:
    directions = point["shaped"]["sensing"]["directions"]
    return float(_db(min(d["i_ch"] for d in directions) / n2))


def ranked(entry: dict, rx_key: str, g_d: float) -> list[tuple[str, float]]:
    """Comparable designs of one SINDR level with their detection ratio, the largest first."""
    vals = [
        (d, r["receivers"][rx_key][f"{g_d:g}"]["ratio_db"])
        for d, r in entry["designs"].items()
        if r["comparable"]
    ]
    return sorted(vals, key=lambda v: -v[1])


def order_text(order: list) -> str:
    """``D4 +0.6, D2, D3``: the largest first, with its margin; "=" joins what is not told apart."""
    if not order:
        return "–"
    if len(order) == 1:
        return order[0][0]
    parts = [order[0][0]]
    for (_, a), (name, b) in itertools.pairwise(order):
        parts.append((" = " if a - b < TIE_DB else " > ") + name)
    return "".join(parts) + f" ({order[0][1] - order[1][1]:.1f} dB)"


# --------------------------------------------------------------------------- map


MAP_G_D = np.linspace(-20.0, 30.0, 101)
MAP_G_REF = np.linspace(-20.0, 36.0, 113)
MAP_KINDS = (
    ("data", "R1u", "receiver knows the user data"),
    ("recording", None, "receiver has only the recording"),
)


def map_values(case: Case, sindr_db: float, stream: str | None) -> dict:
    """Detection ratios (dB) over (reference gain, gain towards the satellite) for each design.

    Returns ``{"names", "grid": (designs, G_ref, G_d), "none": (designs, G_d) or None}``; ``none`` is
    the receiver without a reference antenna. Designs that cannot be read at this SINDR are left out.
    """
    pairs = (("R3n", "R3n"),) if stream is None else _known(stream, 0.0)
    rx = Receiver("map", "", pairs, 0.0)
    alone = None if stream is None else Receiver("map", "", _known(stream, None))
    names, grid, none = [], [], []
    for d, points in case.series.items():
        rd = read_at(points, sindr_db)
        if not rd.comparable:
            continue
        names.append(d)
        shape = (len(MAP_G_REF), len(MAP_G_D))
        z = rd.value(lambda p: case.ratio_db(p, rx, MAP_G_D[None, :], MAP_G_REF[:, None]))
        grid.append(np.broadcast_to(z, shape))
        if alone is not None:
            z = rd.value(lambda p: case.ratio_db(p, alone, MAP_G_D))
            none.append(np.broadcast_to(z, len(MAP_G_D)))
    return {
        "names": names,
        "grid": np.array(grid),
        "none": np.array(none) if none else None,
    }


def leader(values: np.ndarray):
    """Index of the largest entry along the first axis and its margin over the second (dB)."""
    if len(values) == 1:
        return np.zeros(values.shape[1:], int), np.full(values.shape[1:], np.inf)
    top = np.sort(values, axis=0)
    return np.argmax(values, axis=0), top[-1] - top[-2]


def map_summary(m: dict) -> dict:
    """Share of the map each design leads by at least ``TIE_DB``, and the share not told apart."""
    lead, margin = leader(m["grid"])
    out = {n: float(np.mean((lead == i) & (margin >= TIE_DB))) for i, n in enumerate(m["names"])}
    return out | {"not told apart": float(np.mean(margin < TIE_DB))}


def restoring_gain(m: dict, first: str, g_d: float) -> float | str | None:
    """Reference gain (dBi) from which ``first`` is not behind any other design by ``TIE_DB``.

    ``first`` is the design with the largest ratio for a perfect reference. "none needed" if that
    holds without a reference antenna and at every gain of the map; None if it does not hold at the
    largest gain. "Behind" means that another design is better by at least ``TIE_DB``.
    """
    col = int(np.argmin(np.abs(MAP_G_D - g_d)))
    i = m["names"].index(first)
    behind = np.max(m["grid"][:, :, col], axis=0) - m["grid"][i, :, col] >= TIE_DB
    if behind[-1]:
        return None
    if behind.any():
        return float(MAP_G_REF[int(np.flatnonzero(behind)[-1]) + 1])
    if m["none"] is None:  # nothing is detected without the recording
        return float(MAP_G_REF[0])
    alone = m["none"][:, col]
    return float(MAP_G_REF[0]) if np.max(alone) - alone[i] >= TIE_DB else "none needed"


# White strokes on the filled regions: a second mark next to the hue, because the orange of D2 and
# the yellow of D4 are close to each other. Regions are also named in the figure.
HATCH = {"D2": "///", "D2c": "....", "D3": "\\\\\\", "D4": None}
MARGINS_DB = (TIE_DB, 1.0, 2.0, 4.0)
TINTS = (0.45, 0.65, 0.82, 1.0)  # share of the hue for margins above each entry of MARGINS_DB
UNDECIDED = "#ececec"


def _tint(color: str, share: float):
    return 1.0 - share * (1.0 - np.array(colors.to_rgb(color)))


def _paint(names, lead, margin) -> np.ndarray:
    """RGB image: hue by the leading design, strength by its margin, grey below ``TIE_DB``."""
    img = np.empty((*lead.shape, 3))
    img[:] = colors.to_rgb(UNDECIDED)
    for i, name in enumerate(names):
        for low, share in zip(MARGINS_DB, TINTS, strict=True):
            img[(lead == i) & (margin >= low)] = _tint(rep.STYLE[name]["color"], share)
    return img


def _name_regions(ax, names, lead, margin, y) -> None:
    """Write the name of the leading design into every region large enough for it."""
    halo = [patheffects.withStroke(linewidth=2.5, foreground="white")]
    for i, name in [*enumerate(names), (-1, f"within\n{TIE_DB:g} dB")]:
        mask = margin < TIE_DB if i < 0 else (lead == i) & (margin >= TIE_DB)
        regions, n = ndimage.label(mask)
        for r in range(1, n + 1):
            depth = ndimage.distance_transform_edt(np.pad(regions == r, 1))[1:-1, 1:-1]
            if depth.max() < (13 if i < 0 else 5):
                continue
            row, col = np.unravel_index(np.argmax(depth), depth.shape)
            ax.text(
                MAP_G_D[col],
                y[row],
                name,
                ha="center",
                va="center",
                fontsize=7 if i < 0 else 9,
                fontweight="normal" if i < 0 else "bold",
                path_effects=halo,
                zorder=5,
            )


STRIP = (-29.0, -23.0)  # where the receiver without a reference antenna is drawn


def _map_axes(ax, case: Case, m: dict, title: str) -> None:
    names = m["names"]
    lead, margin = leader(m["grid"])
    x_edge = (MAP_G_D[0], MAP_G_D[-1])
    ax.imshow(
        _paint(names, lead, margin),
        origin="lower",
        extent=(*x_edge, MAP_G_REF[0], MAP_G_REF[-1]),
        aspect="auto",
        interpolation="nearest",
        zorder=1,
    )
    for i, name in enumerate(names):
        mask = (lead == i) & (margin >= TIE_DB)
        if HATCH[name] and mask.any() and not mask.all():
            cs = ax.contourf(
                MAP_G_D,
                MAP_G_REF,
                mask.astype(float),
                [0.5, 1.5],
                colors="none",
                hatches=[HATCH[name]],
            )
            cs.set(edgecolor=(1, 1, 1, 0.55), linewidth=0.0, zorder=2)
        elif HATCH[name] and mask.all():
            ax.fill_between(
                x_edge,
                *MAP_G_REF[[0, -1]],
                facecolor="none",
                hatch=HATCH[name],
                edgecolor=(1, 1, 1, 0.55),
                lw=0,
                zorder=2,
            )
    finite = margin[np.isfinite(margin)]
    shown = [v for v in MARGINS_DB if finite.size and finite.min() < v < finite.max()]
    if shown:
        cs = ax.contour(MAP_G_D, MAP_G_REF, margin, shown, colors=rep.INK, linewidths=0.6, zorder=3)
        ax.clabel(cs, fmt=lambda v: f"{v:g} dB", fontsize=6)
    _name_regions(ax, names, lead, margin, MAP_G_REF)
    if m["none"] is not None:
        lead, margin = leader(m["none"])
        ax.imshow(
            _paint(names, lead, margin)[None],
            origin="lower",
            extent=(*x_edge, *STRIP),
            aspect="auto",
            interpolation="nearest",
            zorder=1,
        )
        _name_strip(ax, names, lead, margin)
    else:
        ax.text(
            5.0, np.mean(STRIP), "no reference, no detection", ha="center", va="center", fontsize=7
        )
    own = case.receiver.gain_dbi
    ticks = [-20, -10, 0, 10, 20, 30]
    ax.set_yticks([np.mean(STRIP), *ticks], ["none", *map(str, ticks)])
    gains = [g for g in (*G_REF_DBI, own) for _ in G_D_DBI]
    ax.plot(G_D_DBI * 3, gains, "o", ms=2.5, color=rep.INK, mfc="white", mew=0.7, zorder=4)
    ax.set_xlim(x_edge)
    ax.set_ylim(STRIP[0], MAP_G_REF[-1])
    ax.grid(False)
    ax.set_title(title, fontsize=8)


def _name_strip(ax, names, lead, margin) -> None:
    code = np.where(margin < TIE_DB, -1, lead)
    cuts = np.flatnonzero(np.diff(code)) + 1
    for part in np.split(np.arange(len(code)), cuts):
        if len(part) < 14:
            continue
        name = names[code[part[0]]] if code[part[0]] >= 0 else f"within {TIE_DB:g} dB"
        ax.text(
            MAP_G_D[part].mean(),
            np.mean(STRIP),
            name,
            ha="center",
            va="center",
            fontsize=6.5 if code[part[0]] < 0 else 8,
            fontweight="normal" if code[part[0]] < 0 else "bold",
            path_effects=[patheffects.withStroke(linewidth=2.5, foreground="white")],
            zorder=5,
        )


def map_figure(case: Case, result: dict, path: Path) -> dict:
    """The main figure: which design has the largest detection ratio, and by how much."""
    levels = [e for e in result["levels"] if any(r["comparable"] for r in e["designs"].values())]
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
        s_db = entry["sindr_db"]
        order = order_text(ranked(entry, "perfect", 0.0))
        for row, (kind, stream, _) in enumerate(MAP_KINDS):
            m = map_values(case, s_db, stream)
            title = f"user SINDR {s_db:.1f} dB\nperfect reference: {order}" if row == 0 else ""
            _map_axes(axes[row][col], case, m, title)
            first = ranked(entry, "perfect", 0.0)[0][0]
            out.setdefault(f"{s_db:.1f}", {})[kind] = {
                "shares": map_summary(m),
                "first_with_perfect_reference": first,
                "restoring_gain_dbi": {f"{g:g}": restoring_gain(m, first, g) for g in G_D_DBI},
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
    """Name each curve at its end; labels stay as close to their curves as ``gap_pt`` allows."""
    fig.canvas.draw()
    for ax, ends in panels:
        ends = sorted(ends, key=lambda e: e[2])
        y = np.array([ax.transData.transform((x, v))[1] for _, x, v in ends]) * 72.0 / fig.dpi
        steps = gap_pt * np.arange(len(y))
        moved = isotonic_regression(y - steps).x + steps - y
        for (name, x, v), dy in zip(ends, moved, strict=True):
            ax.annotate(
                name, (x, v), (6, dy), textcoords="offset points", fontsize=7.5, va="center"
            )


def ratio_figure(case: Case, entry: dict, path: Path) -> None:
    """Detection ratio of each design against the gain of the echo antenna towards the satellite."""
    rxs = {r.key: r for r in receivers()}
    s_db = entry["sindr_db"]
    fig, axes = plt.subplots(1, 4, figsize=(11.5, 4.2), sharey=True, layout="constrained")
    panels = []
    for ax, (key, title) in zip(axes, RATIO_PANELS, strict=True):
        ends = []
        for d, points in case.series.items():
            rd = read_at(points, s_db)
            if not rd.comparable:
                continue
            y = rd.value(lambda p, key=key: case.ratio_db(p, rxs[key], MAP_G_D))
            y = np.broadcast_to(y, MAP_G_D.shape)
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
            need = float(_db(det.required_gamma(PD, PFA, model)))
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
    axes[1].legend(fontsize=7, loc="lower left")
    fig.suptitle(f"{case.text}; user SINDR {s_db:.1f} dB; {budget_text(case.budget)}", fontsize=9)
    _place_labels(fig, panels)
    fig.savefig(path)
    plt.close(fig)


def cross_section_figure(case: Case, entry: dict, path: Path) -> None:
    """Smallest detectable cross section of each design, one row per receiver, at 0 dBi."""
    rxs = [r for r in receivers() if r.key in next(iter(entry["designs"].values()))["receivers"]]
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
    ax.set_title(f"{case.text}\nuser SINDR {entry['sindr_db']:.1f} dB", fontsize=8.5, pad=14)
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
    return "" if row["comparable"] else " ‡"


def _reading_table(entry: dict, md: list) -> None:
    rows = []
    for d, r in entry["designs"].items():
        stored = " and ".join(rep._f(v) for v in r["stored_sindr_db"])
        how = {"between": "between", "point": "stored point", "nearest": "**nearest point**"}
        share = [
            f"{100 * v[0]:.1f}" + (f" / {100 * v[1]:.1f}" if len(v) > 1 else "")
            for v in r["share"].values()
        ]
        rows.append([d + _mark(r), f"{how[r['kind']]} {stored}", rep._f(r["i_ch_db"]), *share])
    header = [
        "Design",
        "Achieved SINDR of the stored points used [dB]",
        "In-channel illumination [dB]",
    ]
    header += [
        f"Share explained by {n} [%]" for n in ("user data", "all streams", "amplifier inputs")
    ]
    md.append(rep._table(header, rows) + "\n")


def _remark_lines(entry: dict, md: list) -> None:
    lines = []
    for d, r in entry["designs"].items():
        if r["remarks"]:
            lines.append(f"- {d}: a stored point used here has " + "; ".join(r["remarks"]) + ".")
        if r["bracket_db"] > WIDE_BRACKET_DB:
            lines.append(
                f"- {d}: the two stored points are {r['bracket_db']:.1f} dB of SINDR apart; the value "
                "between them is a rough reading."
            )
        if not r["comparable"]:
            lines.append(
                f"- {d} ‡: its nearest stored point has a SINDR of {r['sindr_db']:.2f} dB, "
                f"{abs(r['sindr_db'] - entry['sindr_db']):.2f} dB from the common one (tolerance "
                f"{SINDR_TOL_DB:g} dB). It is shown and not compared."
            )
    if lines:
        md.append("\n".join(lines) + "\n")


def _cells_table(entry: dict, field: str, md: list, gains=G_D_DBI, keys=None) -> None:
    """One row per receiver, one column per design and gain towards the satellite."""
    designs = entry["designs"]
    header = ["Receiver"]
    header += [f"{d}{_mark(r)}, {g:g} dBi" for g in gains for d, r in designs.items()]
    rows = []
    for rx in receivers():
        first = next(iter(designs.values()))["receivers"]
        if rx.key not in first or (keys and rx.key not in keys):
            continue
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
    for rx in receivers():
        if rx.level or rx.key not in next(iter(designs.values()))["receivers"]:
            continue
        cells = [r["receivers"][rx.key]["0"] for r in designs.values()]
        text = [
            f"{_num(c['ratio_db'])} ({c['pd_steady']:.2f} / {c['pd_swerling1']:.2f})" for c in cells
        ]
        rows.append([rx.label, *text, order_text(ranked(entry, rx.key, 0.0))])
    header = [
        "Receiver",
        *(d + _mark(r) for d, r in designs.items()),
        "Order (margin of the first)",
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
    header += [f"{r.label.split(' (')[0]}, {d}" for r in rxs for d in entry["designs"]]
    rows, stored = [], []
    for t in INTERVALS_S:
        for dist in RANGES_M:
            sub = Case(
                case.name, case.front, dataclasses.replace(case.budget, r_r_m=dist, t_int_s=t)
            )
            values = {}
            for rx in rxs:
                for d in entry["designs"]:
                    rd = read_at(case.series[d], entry["sindr_db"])
                    v = rd.value(lambda p, rx=rx, sub=sub: sub.cross_section_dbsm(p, rx, 0.0))
                    values[f"{rx.key}, {d}"] = float(v)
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
    return {"limits": limits, "rows": stored}


def _gain_words(g) -> str:
    if g is None:
        return "not within the map"
    if isinstance(g, str):
        return g
    return f"{MAP_G_REF[0]:g} dBi or less" if g == MAP_G_REF[0] else f"{g:g} dBi"


def _map_text(maps: dict, md: list) -> None:
    """Table of the map: shares of the area and the reference gain that restores the order."""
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
                [s, label[kind], *share, f"{100 * v['shares']['not told apart']:.0f}"]
                + [v["first_with_perfect_reference"], *gains]
            )
    header = ["User SINDR [dB]", "Receiver", *(f"{n} first [% of map]" for n in names)]
    header += [f"margin below {TIE_DB:g} dB [% of map]", "first with a perfect reference"]
    header += [f"reference gain from which it is not behind, at {g:g} dBi" for g in G_D_DBI]
    md.append(rep._table(header, rows) + "\n")
    md.append(
        "The percentages describe the area of the map as drawn (gains in decibels), not a probability. "
        f"A design is behind if another one is better by {TIE_DB:g} dB or more.\n"
    )


# --------------------------------------------------------------------------- sections


def _intro(b: Budget, md: list) -> None:
    need = [float(_db(det.required_gamma(PD, PFA, m))) for m in ("swerling0", "swerling1")]
    md.append(
        "Computed from the stored sensing records with `satisac.post.detection`; model, references and "
        "limits are defined in `docs/c3/DETECTION_MODEL.md`. A cooperative ground receiver near the "
        "target cancels the direct path and correlates over a coherent interval. The detection ratio "
        "is the signal-to-noise ratio behind the correlator, in the least favourable sensing direction.\n"
    )
    md.append(
        "- **Equal SINDR.** Designs are compared at the same achieved user SINDR of the pulse-shaped "
        "signal, not at the same target. Values between two stored points are interpolated linearly in "
        "decibels; no design is extrapolated.\n"
        f"- **Budget of the absolute values** (assumptions of the specification): {budget_text(b)}. The "
        "comparison of designs does not depend on the cross section, the distance or the interval, as long "
        "as the echo itself is far below the noise of one symbol (its level is given for each case). The losses lower the "
        "direct path and the recording as well: with 1 dB less of them every point of a map moves by "
        "1 dB towards lower gains on both axes. Clutter with a power chi times the "
        "direct path acts like a gain towards the satellite that is higher by the factor 1 + chi.\n"
        "- **Receivers.** A receiver that knows symbol streams and has a recording takes the best of "
        "three ways: streams alone, streams with the recording as canceller, recording alone.\n"
        f"- **Not told apart.** Differences below {TIE_DB:g} dB are not ranked: values limited by the direct "
        "path scatter by 0.1 to 0.2 dB from one block of symbols to the next.\n"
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


def _full_case(case: Case, out: Path, md: list, title: str, sindr_levels) -> dict:
    result = evaluate_case(case, sindr_levels)
    md.append(f"### {title}: {case.text}\n")
    if not result["levels"]:
        md.append("The stored points of the designs have no common range of achieved SINDR.\n")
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
    usable = [e for e in result["levels"] if any(r["comparable"] for r in e["designs"].values())]
    if not usable:
        md.append(
            f"No design has a stored point within {SINDR_TOL_DB:g} dB of the SINDR levels asked for.\n"
        )
        return result
    stem = f"fig_det_map_{case.name}.png"
    result["maps"] = map_figure(case, result, out / stem)
    md.append(f"![Design with the largest detection ratio]({stem})\n")
    md.append(
        "Colour and name: design with the largest detection ratio; a stronger colour is a larger margin "
        "over the next design, and the lines give that margin. Grey: margin below "
        f"{TIE_DB:g} dB. Strip at the bottom: no reference antenna. Circles: gains used in the tables. "
        'Above the columns: order with a perfect reference, with the margin of the first; "=" joins '
        "neighbours that are not told apart.\n"
    )
    _map_text(result["maps"], md)
    entry = usable[len(usable) // 2]
    for e in result["levels"]:
        md.append(f"**Stored points behind user SINDR {e['sindr_db']:.1f} dB**\n")
        _reading_table(e, md)
        _remark_lines(e, md)
    at = f"at user SINDR {entry['sindr_db']:.1f} dB"
    stem = f"fig_det_ratio_{case.name}.png"
    ratio_figure(case, entry, out / stem)
    md.append(f"![Detection ratio over the direct-path level]({stem})\n")
    if entry["bound_d1c_db"] is not None:
        md.append(
            f"The bound D1c on the illumination gives {entry['bound_d1c_db']:.1f} dB with a perfect reference. "
            "It holds for D2, D3 and D4, not for the clipped D2c, and it does not know the "
            "modulation-quality rule.\n"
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
    md.append(f"**Echo budget: smallest cross section [dBsm] {at}, 0 dBi towards the satellite**\n")
    result["echo_budget"] = _budget_table(case, entry, md)
    return result


SHORT_KEYS = ("perfect", "data/none", "data/0", "recording/0", "input")


def _short_cases(cases: dict, md: list) -> dict:
    """Other cases: order and smallest cross section at the middle of their SINDR range."""
    results, rows = {}, []
    for name, case in cases.items():
        results[name] = result = evaluate_case(case)
        if not result["levels"]:
            rows.append([case.text, "no common range", *("–" for _ in SHORT_KEYS)])
            continue
        entry = result["levels"][len(result["levels"]) // 2]
        cells = []
        for key in SHORT_KEYS:
            order = ranked(entry, key, 0.0)
            best = entry["designs"][order[0][0]]["receivers"][key]["0"]["cross_section_dbsm"]
            cells.append(f"{order_text(order)}; {_num(best)} dBsm")
        flags = sum(bool(r["remarks"]) for r in entry["designs"].values())
        missing = [d for d in DESIGNS if d not in case.series]
        text = case.text + (f" (without {', '.join(missing)})" if missing else "")
        text += f" ({flags} designs use points with remarks)" if flags else ""
        rows.append([text, rep._f(entry["sindr_db"], 1), *cells])
    labels = {r.key: r.label for r in receivers()}
    md.append("### Other cases, 0 dBi towards the satellite\n")
    md.append(
        "Order of the detection ratio with the margin of the first design, and the smallest cross section "
        "of the first design. The SINDR is the middle of the range of each case, so rows are not at equal "
        "SINDR and are not compared with each other.\n"
    )
    header = ["Case", "User SINDR [dB]", *(labels[k] for k in SHORT_KEYS)]
    md.append(rep._table(header, rows) + "\n")
    return results


def _sensitivity(cases: dict, md: list) -> dict | None:
    """Saturation power: cases that differ in the reference back-off only, at one common SINDR."""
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
    shared = [d for d in DESIGNS if all(d in c.series for c in group.values())]
    series = {(n, d): c.series[d] for n, c in group.items() for d in shared}
    levels = common_levels(series) if series else []
    if not levels:
        return None
    s_db = levels[len(levels) // 2]
    rows, out = [], {"sindr_db": s_db, "cases": {}}
    for n, c in group.items():
        entry = evaluate_case(c, [s_db])["levels"][0]
        vals = {
            f"{key}, {d}": entry["designs"][d]["receivers"][key]["0"]["cross_section_dbsm"]
            for key in ("perfect", "data/none", "data/0")
            for d in shared
        }
        out["cases"][n] = {"reference_obo_db": c.payload.reference_obo_db, "dbsm": vals}
        rows.append([f"{c.payload.reference_obo_db:g} dB", *(_num(v) for v in vals.values())])
    labels = {r.key: r.label for r in receivers()}
    header = ["Reference back-off"]
    header += [f"{labels[k]}, {d}" for k in ("perfect", "data/none", "data/0") for d in shared]
    md.append("### Saturation power of the main case\n")
    md.append(
        f"Smallest cross section [dBsm] at user SINDR {s_db:.1f} dB, 0 dBi towards the satellite.\n"
    )
    md.append(rep._table(header, rows) + "\n")
    return out


def _limit_sweep(limits: dict, budget: Budget, meta: dict | None, md: list) -> list | None:
    """Sweep of the leakage limit: one target, so every design stands at its own achieved SINDR."""
    if not limits or meta is None:
        return None
    rxs = {r.key: r for r in receivers()}
    rows, out = [], []
    for name, p in limits["points"].items():
        spec = limits["spec"] | {
            "aclr": None if name.startswith("none") else float(name.split("_")[0])
        }
        case = Case(name, {"spec": spec, "meta": meta, "points": [p]}, budget)
        for d, points in case.series.items():
            rd = read_at(points, p["gamma_db"])
            values = {k: float(case.ratio_db(rd.points[0], rxs[k], 0.0)) for k in SHORT_KEYS}
            out.append(
                {"limit_db": spec["aclr"], "target_db": p["gamma_db"], "design": d}
                | {"sindr_db": rd.sindr_db, "comparable": rd.comparable, "ratio_db": values}
                | {"remarks": rd.points[0]["remarks"]}
            )
            limit = "none" if spec["aclr"] is None else f"{spec['aclr']:g}"
            mark = "" if rd.comparable else " ‡"
            rows.append(
                [limit, rep._f(p["gamma_db"], 1), d, rep._f(rd.sindr_db) + mark]
                + [_num(v) for v in values.values()]
                + ["; ".join(rd.points[0]["remarks"]) or "–"]
            )
    if not rows:
        return None
    md.append("### Sweep of the leakage limit, 0 dBi towards the satellite\n")
    md.append(
        "Detection ratio [dB] of the stored points. The sweep has one point per design and target, so "
        "nothing is interpolated and the achieved SINDR differs between designs; ‡ marks points more "
        f"than {SINDR_TOL_DB:g} dB from their target. Rows with different achieved SINDR are not a "
        "comparison at equal user quality.\n"
    )
    header = ["Leakage limit [dB]", "Target [dB]", "Design", "Achieved SINDR [dB]"]
    header += [*(rxs[k].label for k in SHORT_KEYS), "Remarks"]
    md.append(rep._table(header, rows) + "\n")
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


def _scatter(cases: dict, robust, budget: Budget, md: list) -> dict:
    """Scatter over layouts and seeds, and between blocks of symbols of one design."""
    out = {"layouts": [], "blocks": []}
    md.append("### Scatter\n")
    keys = ("perfect", "data/none", "data/0")
    labels = {r.key: r.label for r in receivers()}
    rows = []
    for names in layout_groups({n: c.front for n, c in cases.items()}):
        shared = [d for d in DESIGNS if all(d in cases[n].series for n in names)]
        levels = (
            common_levels({(n, d): cases[n].series[d] for n in names for d in shared})
            if shared
            else []
        )
        if not levels:
            continue
        s_db = levels[len(levels) // 2]
        entries = [evaluate_case(cases[n], [s_db])["levels"][0] for n in names]
        group = {"cases": names, "sindr_db": s_db, "ratio_db": {}}
        for d in shared:
            row = [cases[names[0]].text, len(names), rep._f(s_db, 1), d]
            for key in keys:
                v = [e["designs"][d]["receivers"][key]["0"]["ratio_db"] for e in entries]
                group["ratio_db"][f"{key}, {d}"] = v
                row.append(f"{np.mean(v):.1f} ({np.min(v):.1f} to {np.max(v):.1f})")
            rows.append(row)
        out["layouts"].append(group)
    if rows:
        md.append(
            "Detection ratio [dB] over layouts and seeds, mean (smallest to largest), at equal SINDR:\n"
        )
        header = ["Case", "Runs", "User SINDR [dB]", "Design", *(labels[k] for k in keys)]
        md.append(rep._table(header, rows) + "\n")
    else:
        md.append(
            "**The data hold one layout and one seed per case. The scatter over layouts and seeds that the "
            "specification asks for cannot be stated from them.**\n"
        )
    rows = []
    rxs = {r.key: r for r in receivers()}
    for d, r, shaped in same_design_blocks(robust):
        front = {"spec": r["spec"], "meta": r["meta"], "points": []}
        case = Case("robustness", front, budget)
        vals = {k: [float(case.ratio_db({"shaped": s}, rxs[k], 0.0)) for s in shaped] for k in keys}
        sizes = [s["sensing"]["n_symbols"] for s in shaped]
        sindr = [s["min_sindr_db"] for s in shaped]
        out["blocks"].append({"design": d, "symbols": sizes, "sindr_db": sindr, "ratio_db": vals})
        rows.append(
            [d, ", ".join(map(str, sizes)), ", ".join(rep._f(v) for v in sindr)]
            + [", ".join(rep._f(v) for v in vals[k]) for k in keys]
        )
    if rows:
        md.append(
            "Detection ratio [dB] of one design evaluated on different sets of symbols, 0 dBi towards the "
            "satellite. The sets of D2 and D3 are independent; those of D4 are pooled from the same blocks "
            "(the first set is part of the later ones), so their spread is smaller than that of "
            "independent sets.\n"
        )
        header = ["Design", "Symbols", "Achieved SINDR [dB]", *(labels[k] for k in keys)]
        md.append(rep._table(header, rows) + "\n")
    return out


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
    result |= {"sindr_tolerance_db": SINDR_TOL_DB, "skipped": skipped, "cases": {}}
    summary["detection"] = result
    if cases:
        _intro(budget, md)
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
    result["scatter"] = _scatter(cases, robust, budget, md)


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
        "--sindr", type=float, nargs="+", help="user SINDR levels (dB) of the two full cases"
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
