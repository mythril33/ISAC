"""Figures for the C3 slide deck: single panels with large type, from the stored results.

Reads the files written by ``c3_experiments.py`` and writes PNG files that are legible when a
figure is shown about 1000 px wide on a 1920 x 1080 slide (type of 24 px and more).

    uv run python scripts/c3_slide_figures.py [--data results/c3/data] [--out results/c3/slides]

Colours and markers of the designs are those of the report (``c3_report.STYLE``). Labels are in
Turkish because the deck is.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3_report as rep  # noqa: E402

MAIN = "s8_nadir_p2_k4"
LABEL = {
    "D1": "D1 üst sınır (doyma gücü)",
    "D1c": "D1c üst sınır (izinli en büyük güç)",
    "D1g": "D1g üst sınır (D2 ve D3 için)",
    "D2": "D2 doğrusal, en iyi geri çekilme",
    "D2c": "D2c doğrusal, kırpma ve süzme",
    "D3": "D3 yükselteç-farkında",
    "D4": "D4 sabit zarf",
}
Y_LABEL = "aydınlatma [dB, N² · doyma gücüne göre]"
X_LABEL = "en düşük kullanıcı hızı [bit/s/Hz]"


def _setup() -> None:
    plt.rcParams.update(
        {
            "font.size": 18,
            "axes.titlesize": 19,
            "axes.labelsize": 18,
            "xtick.labelsize": 17,
            "ytick.labelsize": 17,
            "legend.fontsize": 16.5,
            "lines.linewidth": 3.0,
            "lines.markersize": 9.0,
            "grid.linewidth": 0.9,
            "figure.dpi": 200,
        }
    )


def _front(front: dict, designs, path: Path, shaped: bool = False) -> None:
    """One front. ``designs`` in drawing order; bounds keep their symbol-rate values."""
    fig, ax = plt.subplots(figsize=(9.0, 6.0))
    limit = rep._aclr(front["spec"])
    for name in designs:
        st = rep.STYLE[name]
        pts = rep._series(front, name, shaped)
        if not pts:
            continue
        x, y = [p[0] for p in pts], [p[1] for p in pts]
        stored = [
            i for i, p in enumerate(pts) if p[2] is not None
        ]  # not the added start of a front
        ax.plot(
            x,
            y,
            color=st["color"],
            ls=st["ls"],
            marker=st["marker"],
            markevery=stored,
            label=LABEL[name],
        )
        if not (st["marker"] and shaped) or name in rep.BOUNDS:
            continue
        # hollow as in the report: misses its target, reads short of a rule or lacks a value for one
        for xi, yi, p in zip(x, y, pts, strict=True):
            if p[2] is not None and rep.marked_hollow(p[3], p[2], limit, front.get("limits")):
                ax.plot(xi, yi, marker=st["marker"], color=st["color"], mfc="white", mew=2.0)
    ax.set_xlabel(X_LABEL)
    ax.set_ylabel(Y_LABEL)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.savefig(path)
    plt.close(fig)


def _limits(data: dict, gamma_db: float, path: Path) -> None:
    """Illumination against the leakage limit at one SINDR target (symbol-rate values)."""
    sweep = data["aclr_db"]
    finite = [a for a in sweep if a is not None]
    x_none = min(finite) - 4.0
    xs = [x_none if a is None else a for a in sweep]
    fig, ax = plt.subplots(figsize=(9.0, 6.0))
    for name in ("D1c", "D2", "D3", "D4"):
        st = rep.STYLE[name]
        pts = []
        for x, a in zip(xs, sweep, strict=True):
            key = f"{'none' if a is None else f'{a:g}'}_{gamma_db:g}"
            y = rep._gs(data["points"][key]["designs"].get(name))
            if y is not None:
                pts.append((x, y))
        if pts:
            ax.plot(
                *zip(*pts, strict=True),
                color=st["color"],
                marker=st["marker"],
                ls=st["ls"],
                label=LABEL[name],
            )
    ax.axvline(rep._aclr(data["spec"]), color=rep.MUTED, lw=1.5, ls=":")
    ax.set_xticks(xs)
    ax.set_xticklabels(["sınır yok" if a is None else f"{a:g}" for a in sweep])
    ax.set_xlabel("komşu kanal sızıntı oranı sınırı [dB]")
    ax.set_ylabel(Y_LABEL)
    ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.savefig(path)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=Path("results/c3/data"))
    ap.add_argument("--out", type=Path, default=Path("results/c3/slides"))
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    _setup()
    front = rep._load(args.data / f"front_{MAIN}.json")
    if front is None:
        print(f"missing front_{MAIN}.json in {args.data}")
        return 1
    _front(front, ("D1", "D1c", "D1g", "D2", "D3", "D4"), args.out / "front_symbol_rate.png")
    _front(front, ("D1", "D2", "D2c", "D3", "D4"), args.out / "front_shaped.png", shaped=True)
    limits = rep._load(args.data / "limits.json")
    if limits is not None:
        _limits(limits, max(limits["gamma_db"]), args.out / "limits.png")
    print(f"wrote {len(list(args.out.glob('*.png')))} figures to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
