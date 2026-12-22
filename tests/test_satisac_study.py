"""The operating-point driver: record contents and the order of the designs."""

import json

import numpy as np

from satisac import pa, study
from satisac.array import UPA
from satisac.scenario import Scenario


def _scenario():
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = np.array([[0.0, 0.0], [1.3 * bw, 0.0]])
    return Scenario(
        arr, users, np.full(2, 100.0 / arr.n**2), np.array([[0.5 * bw, -bw]]), pa.Rapp(2.0), 2
    )


def test_point_orders_the_designs_and_is_serialisable():
    scn = _scenario()
    out = study.point(
        scn,
        3.0,
        ibo_grid_db=(-6.0, 0.0, 3.0, 6.0),
        margin_grid_db=(0.0, 2.0),
        dc_caps=(0.7,),
        ce_symbols=64,
    )
    json.dumps(out)  # plain numbers only
    d = out["designs"]
    assert set(d) == {"D0", "D1", "D2", "D3", "D4", "D2@dc0.70", "D3@dc0.70", "D4@dc0.70"}
    assert all(d[name]["feasible"] for name in ("D0", "D1", "D2", "D3", "D4"))
    tol = 1 + 1e-6
    assert d["D1"]["gs"] <= d["D0"]["gs"] * tol
    assert d["D1"]["gs"] <= d["D1"]["gs_dual_bound"] * tol
    assert abs(d["D1"]["certificate_gap_db"]) < 1e-3
    for name in ("D2", "D3", "D4"):
        assert d[name]["gs"] <= d["D1"]["gs"] * tol  # Proposition 1
        assert d[name]["min_sindr_db"] >= 3.0 - 0.01
    assert d["D3"]["gs"] >= d["D2"]["gs"] * (1 - 1e-3)  # D3 starts from D2
    # capped points respect the cap and cannot beat the uncapped ones
    for name in ("D2", "D3", "D4"):
        capped = d[name + "@dc0.70"]
        if capped["feasible"]:
            assert capped["dc_load"] <= 0.7 * (1 + 3e-3)
            assert capped["gs"] <= d[name]["gs"] * (1 + 1e-3)
    assert d["D4@dc0.70"]["dc_load"] == 0.7


def test_infeasible_target_skips_the_bounded_designs():
    out = study.point(_scenario(), 40.0, ibo_grid_db=(0.0,), margin_grid_db=(0.0,), ce_symbols=32)
    assert not out["designs"]["D1"]["feasible"]
    assert out["designs"]["D3"] == {"feasible": False, "reason": "D1 infeasible"}


def test_max_min_is_ordered_by_the_bounds():
    mm = study.max_min(_scenario(), ibo_grid_db=(-3.0, 0.0, 3.0), ce_symbols=64)
    assert mm["D0"] >= mm["D1"] - 1e-3
    for name in ("D2", "D3", "D4"):
        assert mm[name] <= mm["D1"] + 1e-3
    assert mm["D3"] >= mm["D2"] - 0.05
