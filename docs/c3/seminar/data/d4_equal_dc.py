"""Constant envelope under a DC cap, re-solved so that the *shaped* signal draws the cap.

In the study the envelope amplitude is set to the cap at symbol rate, and the pulse-shaped
signal then draws 4 to 5 % less than the cap. The linear designs draw about the full cap, so
that comparison is not at equal DC power. Here the symbol-rate amplitude is raised until the
shaped DC load equals the cap. Run from anywhere inside the project environment:

    python docs/c3/seminar/data/d4_equal_dc.py

It reads ``front_s8_nadir_p2_k4.json`` and writes ``d4_equal_dc.json`` next to itself.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "scripts"))
import c3_experiments as E  # noqa: E402

from satisac import study  # noqa: E402

FRONT = json.loads((HERE / "front_s8_nadir_p2_k4.json").read_text())
SPEC, RUN = FRONT["spec"], FRONT["run"]


def solve(job):
    gamma_db, cap = job
    scn, limits = E._scenario(SPEC), E._limits(SPEC)
    gamma = float(10.0 ** (gamma_db / 10.0))
    _, w1c = study._ideal(scn, gamma, "per_element", limits.p_out_max)
    if w1c is None:
        return {"gamma_db": gamma_db, "cap": cap, "feasible": False}
    a_out, rec = cap, None
    for _ in range(4):
        rec = study._constant_envelope(
            scn, gamma, a_out, w1c, RUN["ce_blocks"], RUN["ce_symbols"], RUN["seed"]
        )
        load = rec["shaped"]["dc_load"]
        if abs(load - cap) <= 0.002 * cap:
            break
        a_out = min(a_out * cap / load, limits.a_out)
    return {
        "gamma_db": gamma_db,
        "cap": cap,
        "a_out": a_out,
        "feasible": rec["feasible"],
        "shaped": rec["shaped"],
    }


if __name__ == "__main__":
    jobs = [(p["gamma_db"], cap) for cap in SPEC["caps"] for p in FRONT["points"]]
    with ProcessPoolExecutor(max_workers=3) as pool:
        out = list(pool.map(solve, jobs))
    (HERE / "d4_equal_dc.json").write_text(json.dumps(out, indent=1))
    for r in out:
        sh = r.get("shaped") or {}
        print(
            r["cap"],
            r["gamma_db"],
            r["feasible"],
            round(r.get("a_out", 0), 3),
            round(sh.get("dc_load", 0), 4),
            round(sh.get("min_rate", 0), 3),
            round(sh.get("aclr_db", 0), 2),
        )
