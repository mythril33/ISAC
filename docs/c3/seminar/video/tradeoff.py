"""Curves and captions of the trade-off scene, from the main-case run.

    python tradeoff.py DATA_DIR OUTPUT.json

DATA_DIR is the --out directory of ``scripts/c3_experiments.py fronts`` (and ``cfr``).
Amplifier-limited designs use the pulse-shaped values, bounds their symbol-rate values, as
scripts/c3_report.py does. The captions state what the curves showed in this run; the script
stops if the numbers no longer support them.
"""

# ruff: noqa: E501  (the captions are one sentence per line, in two languages)

import glob
import json
import math
import sys

import numpy as np

BOUNDS = ("D0", "D1", "D1c", "D1g")


def db(x):
    return 10 * math.log10(x)


def load(data_dir):
    try:
        with open(f"{data_dir}/front_s8_nadir_p2_k4.json") as f:
            return json.load(f)["points"]
    except FileNotFoundError:
        files = glob.glob(f"{data_dir}/points/s8_nadir_p2_k4__[0-9]*.json")
        return [json.load(open(f)) for f in files]


def series(points, name):
    out = []
    for p in points:
        r = p["designs"].get(name)
        if not (r and r.get("feasible")):
            continue
        if name not in BOUNDS:
            sh = r.get("shaped")
            if not sh or sh["gs_matched"] <= 0:
                continue
            out.append((sh["min_rate"], db(sh["gs_matched"])))
        elif r.get("gs", 0) > 0:
            out.append((r["min_rate"], db(max(r["gs"], r.get("gs_dual_bound", r["gs"])))))
    return sorted(out)


def main(data_dir, path):
    points = load(data_dir)
    spec = [  # design, caption it appears with, delay, colour, dash, label
        (
            "D2",
            0,
            0.6,
            "#94A3B8",
            None,
            ["plain linear, tuned headroom", "sade doğrusal, ayarlı güç payı"],
        ),
        ("D3", 2, 0.0, "#60A5FA", [12, 14], ["distortion-aware", "bozulma farkındalıklı"]),
        ("D2c", 2, 0.8, "#2DD4BF", None, ["linear + hard clipping", "doğrusal + sert kırpma"]),
        (
            "D4",
            2,
            1.4,
            "#FB923C",
            None,
            ["constant envelope (idealised)", "sabit zarf (idealleştirilmiş)"],
        ),
        (
            "D1g",
            4,
            0.3,
            "#60A5FA",
            [3, 11],
            ["bound: linear, no clipping", "sınır: kırpmasız doğrusal"],
        ),
        (
            "D1c",
            4,
            0.9,
            "#FB923C",
            [3, 11],
            ["upper bound for constant envelope", "üst sınır, sabit zarf"],
        ),
    ]
    curves, got = [], {}
    for name, cap, delay, color, dash, label in spec:
        s = series(points, name)
        if len(s) < 2:
            continue
        got[name] = s
        curves.append(
            {
                "name": name,
                "cap": cap,
                "delay": delay,
                "color": color,
                "dash": dash,
                "label": label,
                "x": [round(a, 4) for a, _ in s],
                "y": [round(b, 3) for _, b in s],
            }
        )

    def at(name, r):
        x, y = zip(*got[name], strict=True)
        return float(np.interp(r, x, y))

    # what the captions say, checked over the rates the designs reach
    def gap(a, b):
        top = min(got[a][-1][0], got[b][-1][0])
        low = max(got[a][0][0], got[b][0][0])
        return [at(a, r) - at(b, r) for r in np.linspace(low, top, 200)]

    ce_gain, clip_gain = gap("D4", "D2"), gap("D2c", "D2")
    clip_vs_ce = [abs(v) for v in gap("D2c", "D4")]
    aware = [abs(v) for v in gap("D3", "D2")]
    assert min(ce_gain) > 1.5 and min(clip_gain) > 1.5, (min(ce_gain), min(clip_gain))
    assert max(clip_vs_ce) < 0.5, f"clipping and constant envelope are not close: {max(clip_vs_ce)}"
    assert max(aware) < 0.1, f"distortion awareness does change something: {max(aware)}"
    # with the same amplifiers under a cap on DC power the advantage must be gone
    # (the stored D4 points draw 4 to 5 % less than the cap after pulse shaping; re-solved at the full
    # cap with docs/c3/seminar/data/d4_equal_dc.py they are still 0.3 to 2.6 dB behind)
    for cap in ("0.45", "0.60"):
        for name in ("D2", "D2c", "D4"):
            got[f"{name}@{cap}"] = series(points, f"{name}@dc{cap}")
        assert max(gap(f"D4@{cap}", f"D2@{cap}")) < 0, (
            "constant envelope still ahead under a DC cap"
        )
        assert max(gap(f"D2c@{cap}", f"D2@{cap}")) < 0.3, "clipping still ahead under a DC cap"

    xmax = 2.5
    ymin = 2 * math.floor(min(min(c["y"]) for c in curves) / 2)
    caps = [
        [
            "For the whole 64-antenna satellite serving four users, the simulation maps the trade-off.",
            "Dört kullanıcılı, 64 antenli uydunun tamamı için benzetim bu ödünleşimi çiziyor.",
        ],
        [
            "The higher the rate every user gets, the less power is left for the target.",
            "Her kullanıcıya verilen hız arttıkça hedefe kalan güç azalır.",
        ],
        [
            "Constant envelope and very hard clipping both stay well above the plain (grey) design.",
            "Sabit zarf ve çok sert kırpma, sade (gri) tasarımın belirgin biçimde üstünde kalıyor.",
        ],
        [
            "Those two are close. Here, teaching the grey design about distortion adds very little.",
            "Bu ikisi yakın. Burada gri tasarımda bozulmayı hesaba katmak pek bir şey kazandırmıyor.",
        ],
        [
            "Dotted: upper bounds from ideal amplifiers with a power cap. Clipping is not covered.",
            "Noktalılar: güç tavanlı ideal yükselteçlerden üst sınırlar. Kırpmayı kapsamazlar.",
        ],
        [
            "But with a tight cap on the electrical power of those amplifiers, that advantage disappears.",
            "Ancak aynı yükselteçlerin elektrik gücüne sıkı bir sınır konursa bu üstünlük kayboluyor.",
        ],
        [
            "Preliminary: one user layout, one random run, and a model of the amplifier.",
            "Ön sonuç: kullanıcılar için tek yerleşim, tek rastgele deneme, yükselteç yerine model.",
        ],
    ]
    stats = {
        "ce_gain_db": [round(min(ce_gain), 2), round(max(ce_gain), 2)],
        "clip_gain_db": [round(min(clip_gain), 2), round(max(clip_gain), 2)],
        "clip_minus_ce_max_db": round(max(clip_vs_ce), 2),
        "aware_max_db": round(max(aware), 3),
    }
    with open(path, "w") as f:
        json.dump(
            {"curves": curves, "xmax": xmax, "ymin": ymin, "caps": caps, **stats}, f, indent=1
        )
    print("curves", [(c["name"], len(c["x"])) for c in curves], "ymin", ymin, stats)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
