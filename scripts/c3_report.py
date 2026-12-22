"""Tables and figures of candidate C3 from the files written by scripts/c3_experiments.py.

    uv run python scripts/c3_report.py [--data results/c3/data] [--out results/c3]

Writes results/c3/RESULTS.md and results/c3/fig_*.png. Only files that exist are reported, so
the report can be produced from a partial run; missing parts are listed at the top.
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
    "D1": {"color": "#257de0", "marker": "o", "ls": "-", "label": "D1 per-element, ideal (bound)"},
    "D2": {"color": "#f47230", "marker": "s", "ls": "-", "label": "D2 unaware, best back-off"},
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


def _series(front: dict, name: str):
    """(min rate, sensing gain in dB) of the feasible points of one design, sorted by rate."""
    pts = []
    for p in front["points"]:
        r = p["designs"].get(name)
        if r and r.get("feasible") and r.get("gs", 0) > 0:
            pts.append((r["min_rate"], _db(r["gs"]), p["gamma_db"], r))
    pts.sort(key=lambda t: t[0])
    return pts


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


def _front_axes(ax, front, designs=("D0", "D1", "D2", "D3", "D4"), suffix="", labels=True):
    for name in designs:
        st = STYLE[name]
        key = name if name in ("D0", "D1") else name + suffix
        pts = _series(front, key)
        if not pts:
            continue
        x, y = [p[0] for p in pts], [p[1] for p in pts]
        ax.plot(x, y, color=st["color"], marker=st["marker"], ls=st["ls"], label=st["label"])
        if labels:
            ax.annotate(
                name,
                (x[-1], y[-1]),
                xytext=(4, 0),
                textcoords="offset points",
                fontsize=7.5,
                va="center",
            )
    ax.set_xlabel("minimum user rate [bit/s/Hz]")


def report_fronts(fronts: dict, out: Path, md: list) -> None:
    md.append("## Fronts — minimum user rate against illumination\n")
    md.append(
        "Illumination `G_s` is relative to one coherent beam with every element at saturation "
        "(0 dB = `N² P_sat`). Each point is a design that meets its SINDR target in the evaluator.\n"
    )
    main = [n for n in ("s8_mid_p2_k4", "s8_nadir_p2_k4", "s8_fixed_p2_k4", "quick") if n in fronts]
    if main:
        fig, axes = plt.subplots(1, len(main), figsize=(3.9 * len(main), 3.3), squeeze=False)
        for ax, name in zip(axes[0], main, strict=True):
            fr = fronts[name]
            _front_axes(ax, fr)
            ax.set_title(
                f"{fr['spec']['key']}: full-beam SNR {fr['meta']['full_beam_snr_db']:.1f} dB"
            )
        axes[0][0].set_ylabel("illumination $G_s$ [dB rel. $N^2 P_{sat}$]")
        axes[0][-1].legend(fontsize=7, loc="lower left")
        fig.savefig(out / "fig_fronts.png")
        plt.close(fig)
        md.append("![fronts](fig_fronts.png)\n")

    for name, fr in fronts.items():
        md.append(f"### {name}\n")
        meta, mm = fr["meta"], fr["max_min_db"]
        md.append(
            f"{meta['payload']}; {meta['terminal']}; {meta['k']} users; cell centre at "
            f"{meta['elevation_deg']:g}° elevation; full-beam SNR at saturation "
            f"{meta['full_beam_snr_db']:.1f} dB; Rapp p = {fr['spec']['p']:g}.\n"
        )
        md.append(
            "Largest common SINDR without sensing [dB]: "
            + ", ".join(f"{k} {v:.2f}" for k, v in mm.items())
            + ".\n"
        )
        rows = []
        for p in sorted(fr["points"], key=lambda q: q["gamma_db"]):
            d = p["designs"]

            def gs(n, d=d):
                r = d.get(n)
                return _f(_db(r["gs"])) if r and r.get("feasible") else "–"

            def extra(n, key, d=d):
                r = d.get(n)
                return _f(r[key]) if r and r.get("feasible") and key in r else "–"

            gap = d["D1"].get("certificate_gap_db")
            rows.append(
                [
                    f"{p['gamma_db']:.2f}",
                    gs("D0"),
                    gs("D1"),
                    gs("D2"),
                    gs("D3"),
                    gs("D4"),
                    extra("D2", "obo_db"),
                    extra("D3", "obo_db"),
                    extra(
                        "D3",
                        "distortion_share",
                    ),
                    "–" if gap is None else f"{gap:.0e}",
                ]
            )
        md.append(
            _table(
                [
                    "target [dB]",
                    "D0",
                    "D1",
                    "D2",
                    "D3",
                    "D4",
                    "OBO D2 [dB]",
                    "OBO D3 [dB]",
                    "distortion share D3",
                    "D1 certificate gap [dB]",
                ],
                rows,
            )
        )
        md.append("")
        caps = sorted(
            {k.split("@dc")[1] for p in fr["points"] for k in p["designs"] if "@dc" in k},
            reverse=True,
        )
        if caps:
            rows = []
            for p in sorted(fr["points"], key=lambda q: q["gamma_db"]):
                row = [f"{p['gamma_db']:.2f}"]
                for cap in caps:
                    for n in ("D2", "D3", "D4"):
                        r = p["designs"].get(f"{n}@dc{cap}")
                        row.append(_f(_db(r["gs"])) if r and r.get("feasible") else "–")
                rows.append(row)
            head = ["target [dB]"] + [f"{n} dc≤{cap}" for cap in caps for n in ("D2", "D3", "D4")]
            md.append(
                "Under a DC-power cap (fraction of all elements at saturation), `G_s` in dB:\n"
            )
            md.append(_table(head, rows))
            md.append("")

    # back-off chosen by D2 and D3
    if main:
        fig, axes = plt.subplots(
            1, len(main), figsize=(3.9 * len(main), 2.9), squeeze=False, sharey=True
        )
        for ax, name in zip(axes[0], main, strict=True):
            for d in ("D2", "D3"):
                pts = _series(fronts[name], d)
                if pts:
                    st = STYLE[d]
                    ax.plot(
                        [p[0] for p in pts],
                        [p[3]["obo_db"] for p in pts],
                        color=st["color"],
                        marker=st["marker"],
                        label=st["label"],
                    )
            ax.set_title(fronts[name]["spec"]["key"])
            ax.set_xlabel("minimum user rate [bit/s/Hz]")
        axes[0][0].set_ylabel("mean output back-off [dB]")
        axes[0][-1].legend(fontsize=7)
        fig.savefig(out / "fig_backoff.png")
        plt.close(fig)
        md.append("### Back-off chosen by the designs\n\n![back-off](fig_backoff.png)\n")

    # equal DC power
    name = "s8_nadir_p2_k4"
    if name in fronts:
        fr = fronts[name]
        caps = sorted(
            {k.split("@dc")[1] for p in fr["points"] for k in p["designs"] if "@dc" in k},
            reverse=True,
        )
        panels = [("", "no DC cap")] + [(f"@dc{c}", f"DC load ≤ {c}") for c in caps]
        fig, axes = plt.subplots(
            1, len(panels), figsize=(3.6 * len(panels), 3.1), squeeze=False, sharey=True
        )
        for ax, (suffix, title) in zip(axes[0], panels, strict=True):
            _front_axes(ax, fr, designs=("D1", "D2", "D3", "D4"), suffix=suffix)
            ax.set_title(title)
        axes[0][0].set_ylabel("illumination $G_s$ [dB rel. $N^2 P_{sat}$]")
        axes[0][0].legend(fontsize=7, loc="lower left")
        fig.savefig(out / "fig_dc.png")
        plt.close(fig)
        md.append("### Equal DC power (s8_nadir)\n\n![dc](fig_dc.png)\n")

    # D4 against D3 by number of users and spacing
    groups = {
        "number of users": [
            ("s8_nadir_p2_k2", "K = 2"),
            ("s8_nadir_p2_k4", "K = 4"),
            ("s8_nadir_p2_k7", "K = 7"),
        ],
        "user spacing": [
            ("s8_nadir_p2_k4_sp1.0", "1.0 bw"),
            ("s8_nadir_p2_k4", "1.5 bw"),
            ("s8_nadir_p2_k4_sp2.0", "2.0 bw"),
        ],
    }
    if any(n in fronts for g in groups.values() for n, _ in g if n != "s8_nadir_p2_k4"):
        fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.0), sharey=True)
        rows = []
        for ax, (title, members) in zip(axes, groups.items(), strict=True):
            for (n, label), col in zip(members, ORDINAL, strict=True):
                if n not in fronts:
                    continue
                xs, ys = [], []
                for p in sorted(fronts[n]["points"], key=lambda q: q["gamma_db"]):
                    d3, d4 = p["designs"].get("D3"), p["designs"].get("D4")
                    if d3 and d4 and d3.get("feasible") and d4.get("feasible"):
                        xs.append(d3["min_rate"])
                        ys.append(_db(d4["gs"] / d3["gs"]))
                        rows.append([title, label, f"{p['gamma_db']:.2f}", _f(ys[-1])])
                ax.plot(xs, ys, color=col, marker="o", label=label)
            ax.axhline(0.0, color=MUTED, lw=0.8)
            ax.set_title(f"by {title}")
            ax.set_xlabel("minimum user rate [bit/s/Hz]")
            ax.legend(fontsize=7.5)
        axes[0].set_ylabel("$G_s$ of D4 over D3 [dB]")
        fig.savefig(out / "fig_crossover.png")
        plt.close(fig)
        md.append("### Constant envelope against amplifier-aware linear precoding\n")
        md.append("![crossover](fig_crossover.png)\n")
        md.append(_table(["sweep", "case", "target [dB]", "D4 over D3 [dB]"], rows))
        md.append("")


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
        "2.7 beamwidths on the y axis). The number after the name is the SINDR target in dB.\n"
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
    name = "D2 at 0 dB IBO" if "D2 at 0 dB IBO" in rec["designs"] else next(iter(rec["designs"]))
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
        ax.set_title(f"{title} ({name}, target {rec['gamma_db']:g} dB)")
        ax.set_xlabel("$u_x$ offset [beamwidths]")
    axes[0].set_ylabel("$u_y$ offset [beamwidths]")
    axes[0].legend(fontsize=7, loc="upper left")
    fig.colorbar(im, ax=axes, label="dB relative to the peak of the linear part", shrink=0.9)
    fig.savefig(out / "fig_pattern.png")
    plt.close(fig)
    md.append("![pattern](fig_pattern.png)\n")


# --------------------------------------------------------------------------- robustness


def report_robustness(data: dict, out: Path, md: list) -> None:
    md.append("## Checks of the modelling assumptions\n")
    for off, rec in data.items():
        md.append(f"### Operating point {rec['gamma_db']:.2f} dB ({off} dB below the D1 maximum)\n")
        rows = [
            [r["qmax"], r["order"], f"{_db(r['gs']):.4f}", f"{r['min_sindr_db']:.4f}"]
            for r in rec["truncation"]
        ]
        md.append("Series truncation (D3 point):\n")
        md.append(_table(["q_max", "quadrature order", "G_s [dB]", "min SINDR [dB]"], rows))
        md.append("")
        rows = []
        for name, kinds in rec["time_domain"].items():
            for kind, v in kinds.items():
                rows.append([name, kind, f"{_db(v['gs']):.3f}", f"{v['min_sindr_db']:.3f}"])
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
                    f"{w['input_papr_db']:.1f}",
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
                    "G_s shaped, matched [dB]",
                    "SINDR symbol rate [dB]",
                    "SINDR shaped [dB]",
                    "input PAPR [dB]",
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
        md.append("Constant envelope, block length:\n")
        md.append(_table(["symbols", "feasible", "G_s [dB]", "min SINDR [dB]", "seconds"], rows))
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
                "–",
                f"{_db(s['gs']):.2f}",
                "–",
                f"{s['min_sindr_db']:.2f}",
                f"{s['dc_load']:.2f}",
                "0.0",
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
                    f"{r['dc_load']:.2f}",
                    f"{r['input_papr_db']:.1f}",
                ]
            )
        md.append("Constant envelope after pulse shaping, against the mean input drive:\n")
        md.append(
            _table(
                [
                    "case",
                    "drive [dB rel. saturation]",
                    "G_s total [dB]",
                    "G_s matched [dB]",
                    "min SINDR [dB]",
                    "DC load",
                    "input PAPR [dB]",
                ],
                rows,
            )
        )
        md.append("")
    # figure for the last operating point: two measures, two panels
    rec = data[list(data)[-1]]
    ce = rec["constant_envelope"]
    x = [r["drive_db"] for r in ce["shaped"]]
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 2.9))
    axes[0].plot(
        x,
        [r["min_sindr_db"] for r in ce["shaped"]],
        color=STYLE["D4"]["color"],
        marker="D",
        label="D4 pulse shaped",
    )
    axes[0].axhline(
        ce["symbol_rate"]["min_sindr_db"],
        color=STYLE["D4"]["color"],
        ls=":",
        label="D4 symbol-rate model",
    )
    axes[0].axhline(rec["gamma_db"], color=MUTED, lw=0.8, label="target")
    axes[0].set_ylabel("minimum SINDR [dB]")
    axes[1].plot(
        x,
        [_db(r["gs_matched"]) for r in ce["shaped"]],
        color=STYLE["D4"]["color"],
        marker="D",
        label="D4 pulse shaped",
    )
    axes[1].axhline(
        _db(ce["symbol_rate"]["gs"]),
        color=STYLE["D4"]["color"],
        ls=":",
        label="D4 symbol-rate model",
    )
    if "D3" in rec["pulse_shaped"]:
        axes[1].axhline(
            _db(rec["pulse_shaped"]["D3"]["shaped"]["gs_matched"]),
            color=STYLE["D3"]["color"],
            ls="--",
            label="D3 pulse shaped",
        )
    axes[1].set_ylabel("illumination $G_s$, matched [dB]")
    for ax in axes:
        ax.set_xlabel("mean input drive [dB rel. saturation]")
        ax.legend(fontsize=7)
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
        "Generated by `scripts/c3_report.py` from the files in `" + str(args.data) + "`.\n",
    ]
    missing = []
    b1 = _load(args.data / "b1_per_element.json")
    fronts = {
        p.stem[len("front_") :]: json.loads(p.read_text())
        for p in sorted(args.data.glob("front_*.json"))
    }
    pattern = _load(args.data / "pattern.json")
    robust = _load(args.data / "robustness.json")
    for name, obj in (("b1", b1), ("fronts", fronts), ("pattern", pattern), ("robustness", robust)):
        if not obj:
            missing.append(name)
    if missing:
        md.append("**Not available in this run:** " + ", ".join(missing) + ".\n")
    if b1:
        report_b1(b1, args.out, md)
    if fronts:
        report_fronts(fronts, args.out, md)
    if pattern:
        report_pattern(pattern, args.out, md)
    if robust:
        report_robustness(robust, args.out, md)
    (args.out / "RESULTS.md").write_text("\n".join(md) + "\n")
    print(f"wrote {args.out / 'RESULTS.md'} ({len(missing)} parts missing)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
