"""Tables and figures of candidate C3 from the files written by scripts/c3_experiments.py.

    uv run python scripts/c3_report.py [--data results/c3/data] [--out results/c3]

Writes results/c3/RESULTS.md, results/c3/summary.json (the numbers quoted in the paper and the
slides) and results/c3/fig_*.png. Only files that exist are reported, so the report can be
produced from a partial run; missing parts are listed at the top.
"""

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

# Fixed assignment of colours and markers to designs (never by rank). D0 is a reference line.
INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
STYLE = {
    "D0": {"color": MUTED, "marker": None, "ls": "--", "label": "D0 total power, ideal"},
    "D1": {"color": "#257de0", "marker": None, "ls": "--", "label": "D1 bound, saturation power"},
    "D1c": {"color": "#257de0", "marker": "o", "ls": "-", "label": "D1c bound, compliant power"},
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
    return json.loads(path.read_text()) if path.exists() else None


ACLR_TOL_DB = 0.3  # a shaped point this far below the limit is drawn hollow


BOUNDS = ("D0", "D1", "D1c", "D1g")


def _series(front: dict, name: str, shaped: bool = False, per_dc: bool = False):
    """(min rate, sensing gain in dB, target, record) of the feasible points of one design.

    With ``shaped`` the rate and the in-band illumination of the pulse-shaped evaluation are
    used (the point then sits where the shaped signal really operates, not at its target);
    the bounds keep their symbol-rate values, which bound the shaped metrics as well. With
    ``per_dc`` the illumination is divided by the DC load (illumination per unit DC power).
    """
    pts = []
    for p in front["points"]:
        r = p["designs"].get(name)
        if not (r and r.get("feasible")):
            continue
        if shaped and name.split("@")[0] not in BOUNDS:
            sh = r.get("shaped")
            if not sh or sh["gs_matched"] <= 0:
                continue
            y = _db(sh["gs_matched"]) - (_db(sh["dc_load"]) if per_dc else 0.0)
            pts.append((sh["min_rate"], y, p["gamma_db"], r))
        elif r.get("gs", 0) > 0 and not r.get("waveform_only"):
            y = _db(r["gs"]) - (_db(r["dc_load"]) if per_dc else 0.0)
            pts.append((r["min_rate"], y, p["gamma_db"], r))
    pts.sort(key=lambda t: t[0])
    return pts


def _at_rate(pts, rate: float):
    """Illumination (dB) of a front at a given rate by linear interpolation; None outside it."""
    x, y = [p[0] for p in pts], [p[1] for p in pts]
    if len(x) < 2 or not (x[0] <= rate <= x[-1]):
        return None
    return float(np.interp(rate, x, y))


def _gap(front, a: str, b: str, shaped: bool = False, per_dc: bool = False):
    """Illumination of design ``a`` minus design ``b`` (dB) at common rates: (low, mid, high)."""
    pa_, pb = _series(front, a, shaped, per_dc), _series(front, b, shaped, per_dc)
    if len(pa_) < 2 or len(pb) < 2:
        return None
    lo, hi = max(pa_[0][0], pb[0][0]), min(pa_[-1][0], pb[-1][0])
    if hi <= lo:
        return None
    return [_at_rate(pa_, r) - _at_rate(pb, r) for r in (lo, 0.5 * (lo + hi), hi)] + [lo, hi]


def _table(header, rows) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def _f(x, nd=2):
    return "–" if x is None else f"{x:.{nd}f}"


# --------------------------------------------------------------------------- B1


def report_b1(data, out: Path, md: list) -> None:
    cases = [c for c in data["cases"] if "loss_db" in c]
    keys = sorted({c["key"] for c in cases})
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
                    label=f"{g:g} dB, {key.split('_')[0][1:]}×{key.split('_')[0][1:]}",
                )
        ax.set_title(f"{sweep} separation")
        ax.set_xlabel("separation [half-power beamwidths]")
    axes[0].set_ylabel("loss of D1 against D0 [dB]")
    axes[1].legend(title="SINR target, array", fontsize=7.5, title_fontsize=7.5)
    fig.savefig(out / "fig_b1_loss.png")
    plt.close(fig)

    md.append("## B1 — per-element limit against total power (ideal amplifiers)\n")
    md.append("![loss](fig_b1_loss.png)\n")
    worst = max(cases, key=lambda c: c["loss_db"])
    above = [c for c in cases if c["sep_bw"] >= 1.0]
    width = max(c["loss_db_max"] - c["loss_db_min"] for c in cases)
    md.append(
        f"- {len(cases)} cases. Largest loss {worst['loss_db']:.2f} dB ({worst['sweep']}, "
        f"{worst['key']}, {worst['gamma_db']:g} dB, {worst['sep_bw']:g} beamwidths)."
    )
    if above:
        m = max(above, key=lambda c: c["loss_db"])
        md.append(f"- At one beamwidth or more the largest loss is {m['loss_db']:.3f} dB.")
    md.append(
        f"- Every loss is certified: the interval from the dual bounds is at most {width:.1e} dB wide.\n"
    )
    rows = []
    for key in keys:
        for sweep in ("user-user", "user-target"):
            for g in sorted({c["gamma_db"] for c in cases if c["key"] == key}):
                sel = {
                    c["sep_bw"]: c
                    for c in cases
                    if (c["sweep"], c["key"], c["gamma_db"]) == (sweep, key, g)
                }
                pick = [sel.get(s) for s in (0.2, 0.4, 0.6, 1.0, 1.6)]
                rows.append(
                    [key, sweep, f"{g:g}"] + [_f(c["loss_db"], 3) if c else "–" for c in pick]
                )
    md.append(
        _table(
            ["scenario", "sweep", "target [dB]", "0.2 bw", "0.4 bw", "0.6 bw", "1.0 bw", "1.6 bw"],
            rows,
        )
    )
    md.append("")


# --------------------------------------------------------------------------- fronts


# --------------------------------------------------------------------------- fronts

FRONT_DESIGNS = ("D1", "D1c", "D1g", "D2", "D3", "D4")


def _end_labels(ax, ends, min_gap_pt: float = 8.5) -> None:
    """Name each curve at its last point; labels that would overlap are pushed apart vertically."""
    if not ends:
        return
    ax.autoscale_view()
    to_pt = 72.0 / ax.figure.dpi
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
                if abs(qx - px) < 30.0 and abs(target - qy) < min_gap_pt:
                    target, moved = qy + min_gap_pt, True
        placed.append((px, target))
        ax.annotate(
            name,
            (x, y),
            xytext=(4, target - py),
            textcoords="offset points",
            fontsize=7.5,
            va="center",
        )


def _front_axes(ax, front, designs=FRONT_DESIGNS, suffix="", shaped=False, labels=True):
    limit = front["spec"].get("aclr", 24.0)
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
        ax.plot(x, y, color=st["color"], marker=None, ls=st["ls"], label=st["label"])
        if st["marker"]:
            ok = [
                not shaped
                or bound
                or limit is None
                or p[3]["shaped"]["aclr_db"] >= limit - ACLR_TOL_DB
                for p in pts
            ]
            for xi, yi, good in zip(x, y, ok, strict=True):
                ax.plot(
                    xi,
                    yi,
                    marker=st["marker"],
                    color=st["color"],
                    mfc=st["color"] if good else "white",
                    mew=1.2,
                    ls="none",
                )
        ends.append((name, x[-1], y[-1]))
    if labels:
        _end_labels(ax, ends)
    ax.set_xlabel("minimum user rate [bit/s/Hz]")


def _title(fr) -> str:
    return f"{fr['spec']['key']}: full-beam SNR {fr['meta']['full_beam_snr_db']:.1f} dB"


def _time_sharing(front: dict, name: str, shaped: bool = False):
    """Largest gain of time sharing over a front: (gain in dB, rate where it occurs).

    Sharing time between two operating points gives the average of their rates and of their
    illuminations (in linear units), so the reachable region is the upper concave hull of the
    front. Two end points are added: rate zero with the illumination of the lowest-rate point
    (a sensing-only slot radiates at least that), and, for the symbol-rate designs, the largest
    common rate of the design with zero illumination (both conservative).
    """
    pts = _series(front, name, shaped)
    if len(pts) < 3:
        return None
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
        gain = _db(float(np.interp(x, hx, hy)) / y)
        if gain > best[0]:
            best = (gain, x)
    return best


def _front_figure(fronts, names, path: Path, md: list, tag: str, **kwargs) -> None:
    names = [n for n in names if n in fronts]
    if not names:
        return
    fig, axes = plt.subplots(1, len(names), figsize=(3.9 * len(names), 3.3), squeeze=False)
    for ax, name in zip(axes[0], names, strict=True):
        _front_axes(ax, fronts[name], **kwargs)
        ax.set_title(_title(fronts[name]))
    axes[0][0].set_ylabel("illumination $G_s$ [dB rel. $N^2 P_{sat}$]")
    axes[0][-1].legend(fontsize=7, loc="lower left")
    fig.savefig(path)
    plt.close(fig)
    md.append(f"![{tag}]({path.name})\n")


def _gs(rec, key="gs"):
    if not rec or not rec.get("feasible") or rec.get(key, 0) <= 0:
        return None
    return _db(rec[key])


def _front_tables(name: str, fr: dict, md: list) -> None:
    lim = fr.get("limits", {})
    md.append(f"### {name}\n")
    mm = fr["max_min_db"]
    md.append(
        f"{fr['meta']['payload']}, {fr['meta']['terminal']}, elevation "
        f"{fr['meta']['elevation_deg']:g} degrees, K = {fr['meta']['k']}, full-beam SNR "
        f"{fr['meta']['full_beam_snr_db']:.1f} dB. Limits: {lim.get('label', '?')} "
        f"(Gaussian drive at most {lim.get('gauss_drive_db', float('nan')):.2f} dB, constant "
        f"envelope at {lim.get('ce_obo_db', float('nan')):.2f} dB output back-off). Largest common "
        "SINDR without sensing [dB]: " + ", ".join(f"{k} {v:.2f}" for k, v in mm.items()) + ".\n"
    )
    rows = []
    for p in fr["points"]:
        d = p["designs"]
        row = [f"{p['gamma_db']:.2f}"]
        row += [_f(_gs(d.get(n))) for n in ("D0", "D1", "D1c", "D1g", "D2", "D3", "D4")]
        row += [
            _f(d.get("D2", {}).get("mean_drive_db")),
            _f(d.get("D3", {}).get("mean_drive_db")),
            _f(d.get("D2", {}).get("dc_load")),
            _f(d.get("D3", {}).get("dc_load")),
            _f(d.get("D4", {}).get("dc_load")),
        ]
        rows.append(row)
    md.append("Symbol-rate model (the one the designs are made with); G_s in dB:\n")
    md.append(
        _table(
            [
                "target [dB]",
                "D0",
                "D1",
                "D1c",
                "D1g",
                "D2",
                "D3",
                "D4",
                "D2 drive [dB]",
                "D3 drive [dB]",
                "D2 DC",
                "D3 DC",
                "D4 DC",
            ],
            rows,
        )
    )
    md.append("")
    rows = []
    for p in fr["points"]:
        row = [f"{p['gamma_db']:.2f}"]
        for n in ("D2", "D3", "D2c", "D4"):
            r = p["designs"].get(n, {})
            s = r.get("shaped") if r.get("feasible") else None
            row += (
                ["–", "–", "–", "–"]
                if s is None
                else [
                    _f(s["min_sindr_db"]),
                    _f(_db(s["gs_matched"])),
                    _f(s["aclr_db"], 1),
                    _f(s["dc_load"]),
                ]
            )
        rows.append(row)
    head = ["target [dB]"]
    for n in ("D2", "D3", "D2c", "D4"):
        head += [f"{n} SINDR [dB]", f"{n} G_s in-band [dB]", f"{n} ACLR [dB]", f"{n} DC"]
    md.append("After pulse shaping (D2, D3, D4: the same transmit signals; D2c: its own):\n")
    md.append(_table(head, rows))
    md.append("")
    if any("D2c" in p["designs"] for p in fr["points"]):
        rows = []
        for p in fr["points"]:
            r = p["designs"].get("D2c", {})
            if r.get("feasible"):
                clip = "none" if r["clip_db"] is None else f"{r['clip_db']:g}"
                rows.append(
                    [
                        f"{p['gamma_db']:.2f}",
                        f"{r['design_margin_db']:g}",
                        clip,
                        _f(r["mean_drive_db"], 3),
                        _f(r["shaped"]["input_papr_db"]),
                        _f(r["shaped"]["obo_db"]),
                    ]
                )
        md.append("Operating points chosen for D2c:\n")
        md.append(
            _table(
                [
                    "target [dB]",
                    "design margin [dB]",
                    "clip level [dB rel. rms]",
                    "mean drive [dB]",
                    "input PAPR [dB]",
                    "output back-off [dB]",
                ],
                rows,
            )
        )
        md.append("")
    caps = fr["spec"].get("caps") or ()
    for cap in caps:
        tag = f"@dc{cap:.2f}"
        rows = []
        for p in fr["points"]:
            d = p["designs"]
            row = [f"{p['gamma_db']:.2f}"] + [_f(_gs(d.get(n + tag))) for n in ("D2", "D3", "D4")]
            row += [_f(d.get(n + tag, {}).get("dc_load")) for n in ("D2", "D3", "D4")]
            c = d.get("D2c" + tag, {})
            sh = c.get("shaped") if c.get("feasible") else None
            row += (
                ["–", "–", "–"]
                if sh is None
                else [_f(sh["min_sindr_db"]), _f(_db(sh["gs_matched"])), _f(sh["dc_load"])]
            )
            rows.append(row)
        md.append(
            f"DC load at most {cap:g} of all elements at saturation; G_s in dB. D2, D3, D4 are "
            "symbol-rate values; D2c is measured after pulse shaping (in-band):\n"
        )
        md.append(
            _table(
                [
                    "target [dB]",
                    "D2",
                    "D3",
                    "D4",
                    "D2 DC",
                    "D3 DC",
                    "D4 DC",
                    "D2c SINDR [dB]",
                    "D2c in-band",
                    "D2c DC",
                ],
                rows,
            )
        )
        md.append("")


def report_fronts(fronts: dict, out: Path, md: list, summary: dict) -> None:
    md.append("## Fronts — minimum user rate against illumination\n")
    md.append(
        "Illumination `G_s` is relative to one coherent beam with every element at saturation "
        "(0 dB = `N² P_sat`). Each point is a design that meets its SINDR target in the evaluator. "
        "`D1` is the upper bound with every element allowed its saturation power; `D1c` is the "
        "same bound at the largest output power the drive limits allow to any of the designs "
        "(that of a constant envelope); `D1g` is the same at the largest output power of a "
        "Gaussian signal at its drive cap, and bounds `D2` and `D3` only. The distance of a "
        "design from its bound is the most any further optimisation of that kind could gain.\n"
    )
    main = ("s8_mid_p2_k4", "s8_nadir_p2_k4", "s8_fixed_p2_k4", "quick")
    md.append("Drive limited by the leakage limit, symbol-rate model:\n")
    _front_figure(fronts, main, out / "fig_fronts.png", md, "fronts")
    md.append(
        "The same designs after pulse shaping (achieved rate and in-band illumination; a hollow "
        "marker is a point whose measured leakage ratio is below the limit):\n"
    )
    md.append(
        "`D2c` exists at this level only: the linear design is clipped and filtered before the "
        "amplifiers, and its drive is limited by its own measured leakage ratio.\n"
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
    variants = [n for n in fronts if n not in main and n not in free]
    if variants:
        cols = min(3, len(variants))
        rows_n = int(np.ceil(len(variants) / cols))
        fig, axes = plt.subplots(
            rows_n,
            cols,
            figsize=(3.9 * cols, 3.1 * rows_n),
            squeeze=False,
            sharey=True,
            layout="constrained",
        )
        for ax, name in zip(axes.ravel(), variants, strict=False):
            _front_axes(ax, fronts[name])
            ax.set_title(name)
        for ax in axes.ravel()[len(variants) :]:
            ax.set_axis_off()
        for row in axes:
            row[0].set_ylabel("illumination $G_s$ [dB]")
        axes.ravel()[0].legend(fontsize=7, loc="lower left")
        fig.savefig(out / "fig_variants.png")
        plt.close(fig)
        md.append("Variants of the main case (amplifier model, number of users, array size):\n")
        md.append("![variants](fig_variants.png)\n")

    # equal DC power
    with_caps = [n for n in fronts if fronts[n]["spec"].get("caps")]
    if with_caps:
        caps = fronts[with_caps[0]]["spec"]["caps"]
        fig, axes = plt.subplots(
            len(with_caps),
            len(caps),
            figsize=(3.9 * len(caps), 3.1 * len(with_caps)),
            squeeze=False,
            layout="constrained",
        )
        for i, name in enumerate(with_caps):
            for j, cap in enumerate(caps):
                ax = axes[i][j]
                _front_axes(ax, fronts[name], ("D1", "D2", "D3", "D4"), suffix=f"@dc{cap:.2f}")
                ax.set_title(f"{fronts[name]['spec']['key']}: DC load at most {cap:g}")
                if j == 0:
                    ax.set_ylabel("illumination $G_s$ [dB]")
        axes[0][0].legend(fontsize=7, loc="lower left")
        fig.savefig(out / "fig_dc.png")
        plt.close(fig)
        md.append(
            "Equal DC power (class-B law, mean output envelope; the cap is a fraction of the DC "
            "power of all elements at saturation):\n"
        )
        md.append("![dc](fig_dc.png)\n")

    # gaps at common rates
    rows = []
    summary["gaps"] = {}
    for name, fr in fronts.items():
        entry = {"max_min_db": fr["max_min_db"]}
        for label, a, b, shaped, per_dc in (
            ("D3 - D2", "D3", "D2", False, False),
            ("D4 - D3", "D4", "D3", False, False),
            ("D1g - D2", "D1g", "D2", False, False),
            ("D1g - D3", "D1g", "D3", False, False),
            ("D1c - D3", "D1c", "D3", False, False),
            ("D1c - D4", "D1c", "D4", False, False),
            ("D4 - D3, shaped", "D4", "D3", True, False),
            ("D2c - D3, shaped", "D2c", "D3", True, False),
            ("D4 - D2c, shaped", "D4", "D2c", True, False),
            ("D1 - D4, shaped", "D1", "D4", True, False),
            ("D4 - D3 per DC power, shaped", "D4", "D3", True, True),
            ("D4 - D2c per DC power, shaped", "D4", "D2c", True, True),
        ):
            g = _gap(fr, a, b, shaped, per_dc)
            entry[label] = g
            if g:
                rows.append([name, label, _f(g[3]), _f(g[4])] + [_f(v) for v in g[:3]])
        for cap in fr["spec"].get("caps") or ():
            tag = f"@dc{cap:.2f}"
            for label, a, b in (
                (f"D4 - D3 at DC {cap:g}", "D4" + tag, "D3" + tag),
                (f"D3 - D2 at DC {cap:g}", "D3" + tag, "D2" + tag),
            ):
                g = _gap(fr, a, b)
                entry[label] = g
                if g:
                    rows.append([name, label, _f(g[3]), _f(g[4])] + [_f(v) for v in g[:3]])
        summary["gaps"][name] = entry
    ts_rows = []
    summary["time_sharing"] = {}
    for name, fr in fronts.items():
        row, entry = [name], {}
        for design, shaped in (("D2", False), ("D3", False), ("D4", False), ("D2c", True)):
            g = _time_sharing(fr, design, shaped)
            entry[design] = g
            row.append("–" if g is None else f"{g[0]:.2f} (at {g[1]:.2f})")
        summary["time_sharing"][name] = entry
        ts_rows.append(row)
    md.append("### Would time sharing beat the fronts?\n")
    md.append(
        "Largest gain in illumination of sharing time between two operating points of the same "
        "design over the design's own front, in dB, and the minimum rate at which it occurs. "
        "Zero means the front is concave: time sharing gains nothing. No design here uses time "
        "sharing; where the number is large, the high-rate end of that front should be read as "
        "replaceable by a mixture of two lower-rate points and is not a strength of the "
        "designs above it.\n"
    )
    md.append(_table(["case", "D2", "D3", "D4", "D2c (shaped)"], ts_rows))
    md.append("")
    md.append("### Differences in illumination at equal minimum rate\n")
    md.append(
        "Linear interpolation of each front in (rate, dB); the three values are at the lowest, "
        'the middle and the highest rate both designs reach. "Shaped" rows use the achieved '
        'rate and the in-band illumination after pulse shaping. "Per DC power" rows divide the '
        "illumination by the DC load: to first order this is the comparison when the amplifiers "
        "may be resized to the same DC power (exact only if the user links are not limited by "
        "receiver noise).\n"
    )
    md.append(
        _table(
            ["case", "difference", "from rate", "to rate", "low [dB]", "middle [dB]", "high [dB]"],
            rows,
        )
    )
    md.append("")
    for name, fr in fronts.items():
        _front_tables(name, fr, md)


# --------------------------------------------------------------------------- consistency


def report_checks(fronts: dict, limits, md: list, summary: dict) -> None:
    """Checks that must hold at every operating point, counted over all stored points."""
    points = [(name, p) for name, fr in fronts.items() for p in fr["points"]]
    if limits:
        points += [(f"limits:{k}", p) for k, p in limits["points"].items()]
    tol = 1e-3  # 0.004 dB
    n_bound = n_bound_bad = n_cert = n_d3 = n_d3_below = n_solver = n_gauss = n_gauss_bad = 0
    worst_cert = 0.0
    worst_bound = worst_d3 = None
    for name, p in points:
        d = p["designs"]
        for key in ("D0", "D1", "D1c", "D1g"):
            if d.get(key, {}).get("feasible") and "certificate_gap_db" in d[key]:
                n_cert += 1
                worst_cert = max(worst_cert, abs(d[key]["certificate_gap_db"]))
        chain = [d.get(k) for k in ("D0", "D1", "D1c")]
        chain = [c["gs"] for c in chain if c and c.get("feasible")]
        ok = all(a >= b * (1 - tol) for a, b in zip(chain, chain[1:], strict=False))
        bound = d.get("D1c", {}).get("gs") if d.get("D1c", {}).get("feasible") else None
        gauss = d.get("D1g", {}).get("gs") if d.get("D1g", {}).get("feasible") else None
        for key, rec in d.items():
            base = key.split("@")[0]
            if base in ("D2", "D3", "D4") and rec.get("feasible") and bound:
                n_bound += 1
                if rec["gs"] > bound * (1 + tol) or not ok:
                    n_bound_bad += 1
                    worst_bound = (name, p["gamma_db"], key)
            if base in ("D2", "D3") and rec.get("feasible") and "D1g" in d:
                n_gauss += 1
                if gauss is None or rec["gs"] > gauss * (1 + tol):
                    n_gauss_bad += 1
                    worst_bound = (name, p["gamma_db"], key + " against D1g")
        for tag in {k[2:] for k in d if k.startswith("D3")}:
            d2, d3 = d.get("D2" + tag, {}), d.get("D3" + tag, {})
            if d2.get("feasible"):
                n_d3 += 1
                if not d3.get("feasible") or d3["gs"] < d2["gs"] * (1 - tol):
                    n_d3_below += 1
                    worst_d3 = (name, p["gamma_db"], "D3" + tag)
            if not d3.get("feasible") and any(
                s_.get("solver_feasible") for s_ in d3.get("starts", [])
            ):
                n_solver += 1
    md.append("## Consistency checks over all stored operating points\n")
    rows = [
        ["Dual certificate of D0, D1, D1c, D1g: largest gap [dB]", n_cert, f"{worst_cert:.1e}"],
        ["D2 or D3 points above D1g, the bound for Gaussian designs", n_gauss, n_gauss_bad],
        [
            "Amplifier-limited points above the D1c bound, or D0 >= D1 >= D1c violated",
            n_bound,
            n_bound_bad,
        ],
        ["Points where D3 is below D2 although D2 is feasible", n_d3, n_d3_below],
        ["D3 points the solver reached but the common evaluator rejected", len(points), n_solver],
    ]
    md.append(_table(["check", "points checked", "result"], rows))
    md.append("")
    if worst_bound:
        md.append(f"Bound violated first at {worst_bound}.\n")
    if worst_d3:
        md.append(f"D3 below D2, last case: {worst_d3}.\n")
    summary["checks"] = {
        "points": len(points),
        "certificate_gap_db_max": worst_cert,
        "bound_checked": n_bound,
        "bound_violations": n_bound_bad,
        "d3_checked": n_d3,
        "d3_below_d2": n_d3_below,
        "d3_evaluator_rejections": n_solver,
        "gauss_bound_checked": n_gauss,
        "gauss_bound_violations": n_gauss_bad,
    }


# --------------------------------------------------------------------------- emission limit


def report_limits(data: dict, out: Path, md: list, summary: dict) -> None:
    md.append("## Sweep of the emission limit\n")
    md.append(
        "Main case at fixed SINDR targets while the leakage limit that sets the drive limits is "
        "varied (`none`: drive up to 10 dB above saturation).\n"
    )
    sweep, gammas = data["aclr_db"], data["gamma_db"]
    finite = [a for a in sweep if a is not None]
    x_none = (min(finite) - 4.0) if finite else 0.0
    xs = [x_none if a is None else a for a in sweep]
    fig, axes = plt.subplots(1, len(gammas), figsize=(3.9 * len(gammas), 3.2), squeeze=False)
    summary["limits"] = {}
    for ax, g in zip(axes[0], gammas, strict=True):
        rows, ends = [], []
        for name in ("D1c", "D2", "D3", "D4"):
            st = STYLE[name]
            ys = []
            for a in sweep:
                key = f"{'none' if a is None else f'{a:g}'}_{g:g}"
                ys.append(_gs(data["points"][key]["designs"].get(name)))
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
            rows.append([name] + [_f(y) for y in ys])
            summary["limits"][f"{name}@{g:g}"] = ys
        _end_labels(ax, ends)
        ax.set_xticks(xs)
        ax.set_xticklabels(["none" if a is None else f"{a:g}" for a in sweep])
        ax.set_xlabel("leakage-ratio limit [dB]")
        ax.set_title(f"SINDR target {g:g} dB")
        md.append(f"Target {g:g} dB; G_s in dB:\n")
        md.append(_table(["design"] + ["none" if a is None else f"{a:g} dB" for a in sweep], rows))
        md.append("")
    axes[0][0].set_ylabel("illumination $G_s$ [dB rel. $N^2 P_{sat}$]")
    axes[0][-1].legend(fontsize=7, loc="lower left")
    fig.savefig(out / "fig_limits.png")
    plt.close(fig)
    md.append("![limits](fig_limits.png)\n")
    rows = []
    for a in sweep:
        key = f"{'none' if a is None else f'{a:g}'}_{gammas[0]:g}"
        lim = data["points"][key]["limits"]
        rows.append(
            [
                "none" if a is None else f"{a:g}",
                _f(lim["gauss_drive_db"]),
                _f(lim["ce_obo_db"]),
                _f(_db(lim["p_out_max"])),
            ]
        )
    md.append("Drive limits that follow from each leakage limit (Rapp, p = 2):\n")
    md.append(
        _table(
            [
                "limit [dB]",
                "Gaussian mean drive [dB]",
                "constant-envelope OBO [dB]",
                "largest output power [dB]",
            ],
            rows,
        )
    )
    md.append("")

    # the same sweep at waveform level, with the clip-and-filter baseline
    if not any("D2c" in p["designs"] for p in data["points"].values()):
        return
    names = ("D2", "D2c", "D4")
    fig, axes = plt.subplots(1, len(gammas), figsize=(3.9 * len(gammas), 3.2), squeeze=False)
    summary["limits_shaped"] = {}
    for ax, g in zip(axes[0], gammas, strict=True):
        rows, ends = [], []
        for name in names:
            st = STYLE[name]
            ys, sindr = [], []
            for a in sweep:
                rec = data["points"][f"{'none' if a is None else f'{a:g}'}_{g:g}"]["designs"]
                sh = rec.get(name, {}).get("shaped") if rec.get(name, {}).get("feasible") else None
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
            rows.append([name, "G_s in-band [dB]"] + [_f(y) for y in ys])
            rows.append([name, "achieved SINDR [dB]"] + [_f(v) for v in sindr])
            summary["limits_shaped"][f"{name}@{g:g}"] = {"gs_db": ys, "sindr_db": sindr}
        _end_labels(ax, ends)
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
    fig.savefig(out / "fig_limits_shaped.png")
    plt.close(fig)
    md.append("![limits shaped](fig_limits_shaped.png)\n")
    md.append(
        "In this figure the designs are not at exactly the same rate: D2 and D4 were designed at "
        "symbol rate and land where the shaped signal takes them (see the achieved SINDR rows); "
        "D2c is searched at waveform level and meets the target. The table of differences at "
        "equal achieved rate in the fronts section is the like-for-like comparison.\n"
    )


# --------------------------------------------------------------------------- pattern


def report_pattern(data: dict, out: Path, md: list) -> None:
    md.append("## Where the distortion goes\n")
    rows = []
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
    md.append(
        "Two users at ±0.9 beamwidths on the x axis; the sensing direction is on the third-order "
        "product of the two user beams (`on`, 2.7 beamwidths on the x axis) or away from it (`off`, "
        "2.7 beamwidths on the y axis). `aclr`: drive limited by the leakage limit; `free`: 10 dB "
        "overdrive allowed. The number after the name is the SINDR target in dB. The figure shows "
        "the naive design (ideal-amplifier design fed to the inputs at saturation), where the "
        "distortion is largest.\n"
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
            ],
            rows,
        )
    )
    md.append("")
    case = next((c for c in data if c.startswith("on")), None)
    if case is None:
        return
    rec = data[case]
    case = next((c for c in data if c.startswith("on_free")), case)
    rec = data[case]
    name = next((n for n in rec["designs"] if n.startswith("D2 naive")), next(iter(rec["designs"])))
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
        ax.set_title(f"{title} (D2 naive, target {rec['gamma_db']:g} dB)")
        ax.set_xlabel("$u_x$ offset [beamwidths]")
    axes[0].set_ylabel("$u_y$ offset [beamwidths]")
    axes[0].legend(fontsize=7, loc="upper left")
    fig.colorbar(im, ax=axes, label="dB relative to the peak of the linear part", shrink=0.9)
    fig.savefig(out / "fig_pattern.png")
    plt.close(fig)
    md.append("![pattern](fig_pattern.png)\n")


# --------------------------------------------------------------------------- robustness


# --------------------------------------------------------------------------- robustness


def report_robustness(data: dict, out: Path, md: list, summary: dict) -> None:
    md.append("## Checks of the modelling assumptions\n")
    summary["robustness"] = {}
    for key, rec in data.items():
        md.append(
            f"### Operating point: SINDR target {rec['gamma_db']:g} dB ({rec.get('limits', '')})\n"
        )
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
                    f"{w['aclr_db']:.1f}",
                    f"{s['dc_load']:.3f}",
                    f"{w['dc_load']:.3f}",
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
                ],
                rows,
            )
        )
        md.append("")
        rows = []
        for ref, v in rec.get("d2_reference", {}).items():
            if not v.get("feasible"):
                rows.append([ref, "no feasible point", "–", "–", "–", "–"])
                continue
            rows.append(
                [
                    ref,
                    f"{_db(v['gs']):.2f}",
                    f"{v['min_sindr_db']:.2f}",
                    f"{v['mean_drive_db']:.2f}",
                    f"{v['max_drive_db']:.2f}",
                    f"{v['shaped']['aclr_db']:.1f}",
                ]
            )
        if rows:
            md.append(
                "The two ways of driving a distortion-unaware design (`output`: drive compensates "
                "the gain compression and respects the drive limit; `input`: design fed to the "
                "inputs, any back-off down to 6 dB of overdrive):\n"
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
                f"{r['shaped']['aclr_db']:.1f}",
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
                    f"{r['aclr_db']:.1f}",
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
        y = [r[field] if field != "gs_matched" else _db(r[field]) for r in ce["shaped"]]
        ax.plot(x, y, color=st["color"], marker=st["marker"], label="D4 after pulse shaping")
        if ref is not None:
            ax.axhline(ref, color=MUTED, ls="--", lw=1.2, label="symbol-rate design value")
        else:
            ax.axhline(24.0, color=MUTED, ls="--", lw=1.2, label="reference limit, 24 dB")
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
    args = parser.parse_args(argv)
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
    fronts = {
        p.stem[len("front_") :]: json.loads(p.read_text())
        for p in sorted(args.data.glob("front_*.json"))
    }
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
        report_b1(b1, args.out, md)
        losses = [c["loss_db"] for c in b1["cases"] if "loss_db" in c]
        summary["b1"] = {"cases": len(losses), "largest_loss_db": max(losses)}
    if fronts:
        report_checks(fronts, limits, md, summary)
        report_fronts(fronts, args.out, md, summary)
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
