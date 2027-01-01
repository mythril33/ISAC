"""What D2 and D3 do on the amplifier curves of DEC-59: numbers behind the explanation in the paper.

    uv run python scripts/c3_curve_explanation.py --work DIR --gate-work DIR

Everything here was looked at after the results of ``c3_curve_designs.py`` and of the gate G1 were
known. No design of these runs is changed: the stored precoders of D2 and D3 are evaluated again,
which needs the work folders of both scripts (``--gate-work`` holds the Ku points with s = 2). Per
point and design:

- ``distortion_db``: radiated distortion over radiated linear part, summed over the elements;
- ``mean_drive_db``: mean input power per element over the input saturation power;
- ``even_loss_db``: illumination that an evenly driven array loses on this curve against s = 2 if
  its distortion ratio stays at the value the design has with s = 2;
- ``no_evm_db``: D3 - D2 of the first design of the calibration, which has no limit on the
  error-vector magnitude;
- ``wrong``: the same precoders with another true curve (s = 2 and s = 1 exchanged, Ku only).

``lowest`` holds D3 designed again with the DC load of the capped D2 as the cap, by the function of
``c3_curve_designs.py``, at the targets of the Ku front at which D2 stays below the cap of 0.60.
Writes results/c3/data/curve_explanation.json.
"""

import argparse
import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c3_curve_designs as curves  # noqa: E402  (sets the thread counts before numpy)
import numpy as np  # noqa: E402

from satisac import pa  # noqa: E402
from satisac.evaluate import evaluate  # noqa: E402

gate = curves.gate
OUT = curves.OUT / "data" / "curve_explanation.json"
WRONG = {"rapp2": "rapp1", "rapp1": "rapp2"}
DRIVES_DB = np.linspace(-25.0, 12.0, 3701)
DIGITS = 4


def db(x) -> float:
    return 10.0 * float(np.log10(x))


def parts(amp, p) -> tuple:
    """Linear and total output power of elements driven with the mean powers ``p``."""
    return np.abs(pa.bussgang_gain(amp, p)) ** 2 * p, pa.output_power(amp, p)


def distortion_db(amp, w) -> float:
    linear, total = parts(amp, np.sum(np.abs(w) ** 2, axis=1))
    return db(np.sum(total - linear) / np.sum(linear))


def even_output_db(amp, ratio_db: float) -> float:
    """Output power per element of an evenly driven array at a given distortion ratio."""
    linear, total = parts(amp, 10.0 ** (DRIVES_DB / 10.0))
    return float(np.interp(ratio_db, 10.0 * np.log10((total - linear) / linear), _db(total)))


def _db(x):
    return 10.0 * np.log10(x)


def jobs() -> list[tuple]:
    ku = [
        (c, "Ku", layout, t)
        for c in ("rapp2", "rapp1", "gan3.9")
        for layout in gate.LAYOUTS
        for t in gate.TARGETS_DB
    ]
    return ku + [(c, "S", "stored", t) for c in curves.CURVES for t in curves.TARGETS_DB["S"]]


def place(job, work: Path, gate_work: Path) -> Path:
    curve, case, layout, t = job
    root = gate_work if (curve, case) == ("rapp2", "Ku") else curves.folder(work, job)
    return root / f"{layout}_{t:g}"


def measured(scn, w) -> dict:
    e = evaluate(scn, w)
    return {
        "gs_db": db(e.sensing_gain / scn.n**2),
        "sindr_db": db(np.min(e.sindr)),
        "evm": float(np.max(e.evm)),
    }


def point(job, work: Path, gate_work: Path) -> dict:
    curve, case, layout, t = job
    scn = gate.scenario(curves.configure(curve, case), layout)
    at = place(job, work, gate_work)
    made = json.loads((at / "study.json").read_text())["result"]
    first = [made[n]["calibration"]["trials"][0] for n in ("D2", "D3")]
    if any(x["evm_limit"] is not None for x in first):
        raise SystemExit(f"{job}: the first design has a limit on the error-vector magnitude")
    out = {"curve": curve, "case": case, "layout": layout, "target_db": t}
    out["no_evm_db"] = db(first[1]["gs"] / first[0]["gs"])
    with np.load(at / "study.npz") as precoders:
        for n in ("D2", "D3"):
            w = precoders[n]
            out[n] = measured(scn, w) | {
                "distortion_db": distortion_db(scn.amp, w),
                "mean_drive_db": db(np.mean(np.sum(np.abs(w) ** 2, axis=1))),
            }
            if case == "Ku" and curve in WRONG:
                true = dataclasses.replace(scn, amp=curves.CURVES[WRONG[curve]])
                out[n]["wrong"] = measured(true, w)
    return out


def add_even_loss(points: list) -> None:
    main = curves.CURVES["rapp2"]
    for n in ("D2", "D3"):
        base = {
            (p["case"], p["layout"], p["target_db"]): p[n] for p in points if p["curve"] == "rapp2"
        }
        for p in points:
            r = base[p["case"], p["layout"], p["target_db"]]["distortion_db"]
            p[n]["even_loss_db"] = even_output_db(main, r) - even_output_db(
                curves.CURVES[p["curve"]], r
            )


def lowest(work: Path) -> list:
    front = json.loads(gate.FRONT.read_text())
    tag, out = curves.CAPPED, []
    for p in front["points"]:
        d2, d3 = (p["designs"].get(n + tag) or {} for n in ("D2", "D3"))
        if not (d2.get("feasible") and d3.get("feasible")):
            continue
        if d3["dc_load"] <= d2["dc_load"] * (1 + curves.LOAD_TOL):
            continue
        job = ("rapp2", "Ku", "stored", p["gamma_db"])
        again = curves.equal_load((job, d2["dc_load"]), str(work), {})
        keep = ("feasible", "gs_db", "sindr_excess_db", "evm", "dc_load")
        out.append(
            {"target_db": p["gamma_db"], "load": d2["dc_load"], "stored_d2_gs_db": db(d2["gs"])}
            | {n: {k: again[n][k] for k in keep if k in again[n]} for n in ("D2", "D3")}
        )
    return out


def rounded(x):
    if isinstance(x, float):
        return round(x, DIGITS)
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    return [rounded(v) for v in x] if isinstance(x, list) else x


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--gate-work", type=Path, required=True)
    args = ap.parse_args()
    points = [point(job, args.work, args.gate_work) for job in jobs()]
    add_even_loss(points)
    data = {"made_after_the_results": True, "points": points, "lowest": lowest(args.work)}
    OUT.write_text(json.dumps(rounded(data), indent=1) + "\n")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
