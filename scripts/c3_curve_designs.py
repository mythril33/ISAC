"""D2, D3 and the stronger baselines on softer amplifier curves (DEC-59).

    uv run python scripts/c3_curve_designs.py --work DIR [--workers 4] [--stage study]
    uv run python scripts/c3_curve_designs.py --render

Every point is computed by the unchanged code of the gate G1 (:mod:`c3_gate_baselines`); only the
amplifier, the case and the targets differ. Finished parts are kept in ``--work``, so that a run
can be stopped and continued. Stages in order: ``study`` (D2 and D3), ``variants``, ``both``,
``capped``; each includes the ones before it. Writes results/c3/data/curve_designs.json and
results/c3/CURVE_DESIGNS.md.
"""

import argparse
import ast
import dataclasses
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from multiprocessing import get_context
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import c3_gate_baselines as gate  # noqa: E402  (sets the thread counts before numpy)
import numpy as np  # noqa: E402

from satisac import pa  # noqa: E402
from satisac.evaluate import evaluate, evaluate_monte_carlo  # noqa: E402
from satisac.post.pa_curves import FR3_CURVES, MeasuredCurve  # noqa: E402

exp = gate.exp
GAN = FR3_CURVES["GaN PA, 8 GHz, 100 MHz"]
CURVES = {
    "rapp2": pa.Rapp(2.0),
    "rapp1": pa.Rapp(1.0),
    "gan3.9": MeasuredCurve(GAN, 3.9),
    "gan2.0": MeasuredCurve(GAN, 2.0),
}
TARGETS_DB = {"Ku": gate.TARGETS_DB, "S": (-14.787, -2.787, 1.713, 5.213)}
FRONTS = {"Ku": "front_k8_vsat_p2_k4.json", "S": "front_s8_nadir_p2_k4.json"}
STAGES = {
    "study": ("study",),
    "variants": ("study", "users", "taper", "scalar"),
    "both": ("study", "users", "taper", "scalar", "both"),
    "capped": ("study", "users", "taper", "scalar", "both", f"both@dc{gate.DC_CAP:.2f}"),
}
MC_SYMBOLS = 1 << 18
OUT = ROOT / "results/c3"


class StageDone(Exception):
    pass


def jobs() -> list[tuple]:
    """(curve, case, layout, target), the control and the stored layout first."""
    out = [("rapp2", "Ku", "stored", TARGETS_DB["Ku"][0])]
    out += [(c, "S", "stored", t) for c in CURVES for t in TARGETS_DB["S"]]
    out += [(c, "Ku", "stored", t) for c in CURVES if c != "rapp2" for t in TARGETS_DB["Ku"]]
    return out + [
        (c, "Ku", layout, t)
        for layout in gate.LAYOUTS[1:]
        for c in ("rapp1", "gan3.9")
        for t in TARGETS_DB["Ku"]
    ]


def stages_of(job) -> tuple:
    """The Ku control needs D2 and D3 only: the gate holds the rest with s = 2."""
    return STAGES["study"] if job[:2] == ("rapp2", "Ku") else STAGES["capped"]


def configure(curve: str, case: str) -> dict:
    """Point the gate at another amplifier and case; returns the specification of the case."""
    spec = json.loads((OUT / "data" / FRONTS[case]).read_text())["spec"]
    exp._amp = lambda _spec: CURVES[curve]
    gate.case = lambda: {"spec": spec}
    targets = TARGETS_DB[case]
    offset = 0 if case == "Ku" else 10  # the Ku seeds are those of the gate
    gate._job_seed = lambda layout, gamma_db: [
        gate.LAYOUT_SEED,
        gate.LAYOUTS.index(layout),
        offset + targets.index(gamma_db),
    ]
    return spec


def folder(work: Path, job) -> Path:
    return work / job[0] / job[1]


def run(job, stage: str, work: str, state: dict) -> tuple:
    curve, case, layout, gamma_db = job
    configure(curve, case)
    state = state | {"package": f"{state['package']} {CURVES[curve]!r} {pa_curves_hash()}"}
    allowed = [n for n in STAGES[stage] if n in stages_of(job)]
    keep = gate._store(folder(Path(work), job), layout, gamma_db, state, np.inf)

    def store(name, compute):
        if name == "qpsk":
            return {}, None
        if name not in allowed:
            raise StageDone
        return keep(name, compute)

    begin = time.monotonic()
    try:
        gate.point_job(layout, gamma_db, store)
    except StageDone:
        pass
    return job, time.monotonic() - begin


def pa_curves_hash() -> str:
    """Hash of the code of the curves; comments and layout do not count."""
    text = (ROOT / "src/satisac/post/pa_curves.py").read_text(encoding="utf-8")
    return hashlib.sha256(ast.dump(ast.parse(text)).encode()).hexdigest()[:16]


def beyond(amp, w_in) -> float | None:
    """Share of the (symbol-rate, Gaussian) samples above the measured range, mean over elements."""
    if not isinstance(amp, MeasuredCurve):
        return None
    p = np.sum(np.abs(w_in) ** 2, axis=1)
    return float(np.mean(np.exp(-(amp.r_measured**2) / np.maximum(p, 1e-30))))


def checked(job, work: str) -> dict:
    """The stored parts of a point: numbers, differences, Monte Carlo check of every design."""
    curve, case, layout, gamma_db = job
    spec = configure(curve, case)
    scn, at = gate.scenario(spec, layout), folder(Path(work), job) / f"{layout}_{gamma_db:g}"
    designs, precoders = {}, {}
    for name in stages_of(job):
        path = at / f"{name}.json"
        if not path.exists():
            continue
        result = json.loads(path.read_text())["result"]
        designs |= result if name == "study" else {name: result}
        with np.load(at / f"{name}.npz") as z:
            precoders |= {(k if name == "study" else name): z[k] for k in z.files}
    out = {"curve": curve, "case": case, "layout": layout, "target_db": gamma_db}
    out["designs"] = {n: gate.numbers(r, gamma_db) for n, r in designs.items()}
    for name, w in precoders.items():
        if not out["designs"][name]["feasible"]:
            continue
        ev = evaluate(scn, w)
        mc = evaluate_monte_carlo(scn, w, MC_SYMBOLS, np.random.default_rng([20261231, 1]))
        out["designs"][name] |= {
            "mc_gs_db": gate._db(ev.sensing_gain / float(mc.illum_total.min())),
            "mc_sindr_db": float(np.max(np.abs(10.0 * np.log10(ev.sindr / mc.sindr)))),
            "beyond": beyond(scn.amp, w),
        }
    if all(n in designs for n in STAGES["capped"][1:]):
        out["compared"] = gate.compared(out)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--work", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--stage", choices=STAGES, default="capped")
    parser.add_argument("--render", action="store_true", help="write the text from the json only")
    args = parser.parse_args()
    path = OUT / "data" / "curve_designs.json"
    if not args.render:
        if args.work is None:
            parser.error("--work is needed to compute")
        state, todo = gate.code_state(), jobs()
        with ProcessPoolExecutor(args.workers, mp_context=get_context("spawn")) as pool:
            for stage in list(STAGES)[: list(STAGES).index(args.stage) + 1]:
                tasks = [pool.submit(run, j, stage, str(args.work), state) for j in todo]
                for t in as_completed(tasks):
                    job, spent = t.result()
                    print(f"{stage} {job}: {spent:.0f} s", flush=True)
                points = list(pool.map(checked, todo, [str(args.work)] * len(todo)))
                data = {
                    "stage": stage,
                    "curves": {n: repr(a) for n, a in CURVES.items()},
                    "headroom_db": {
                        n: a.headroom_db
                        for n, a in CURVES.items()
                        if dataclasses.is_dataclass(a) and hasattr(a, "headroom_db")
                    },
                    "code": state | {"pa_curves": pa_curves_hash()},
                    "points": points,
                }
                path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
                print(f"stage {stage} done", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
