"""The operating-point driver: record contents and the order of the designs."""

import json

import numpy as np
import pytest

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


LIMITS = study.DriveLimits("test", 0.7, 0.88, 0.7806)


def test_drive_limits_follow_the_leakage_limit():
    amp = pa.Rapp(2.0)
    strict = study.drive_limits(amp, 30.0)
    ref = study.drive_limits(amp, 24.0)
    free = study.drive_limits(amp, None)
    assert strict.p_gauss < ref.p_gauss < free.p_gauss == 10.0
    assert strict.a_out < ref.a_out < free.a_out < 1.0
    for lim in (strict, ref, free):
        assert lim.p_out_max == pytest.approx(
            max(float(pa.output_power(amp, np.asarray(lim.p_gauss))), lim.a_out**2)
        )
        assert lim.p_out_max <= 1.0


def test_point_orders_the_designs_and_is_serialisable():
    scn = _scenario()
    out = study.point(
        scn,
        3.0,
        LIMITS,
        backoff_points=5,
        margin_grid_db=(0.0, 2.0),
        dc_caps=(0.5,),
        ce_blocks=2,
        ce_symbols=64,
        shaped_symbols=512,
    )
    json.dumps(out)  # plain numbers only
    d = out["designs"]
    names = {"D0", "D1", "D1c", "D2", "D3", "D4", "D2@dc0.50", "D3@dc0.50", "D4@dc0.50"}
    assert set(d) == names
    assert all(d[name]["feasible"] for name in ("D0", "D1", "D1c", "D2", "D3", "D4"))
    tol = 1 + 1e-6
    assert d["D1c"]["gs"] <= d["D1"]["gs"] * tol <= d["D0"]["gs"] * tol**2
    assert d["D1"]["gs"] <= d["D1"]["gs_dual_bound"] * tol
    assert abs(d["D1"]["certificate_gap_db"]) < 1e-3
    assert abs(d["D1c"]["certificate_gap_db"]) < 1e-3
    for name in ("D2", "D3", "D4"):
        assert d[name]["gs"] <= d["D1c"]["gs"] * tol  # upper bound that respects the limits
        assert d[name]["min_sindr_db"] >= 3.0 - 0.01
        shaped = d[name]["shaped"]
        assert set(shaped) >= {"min_sindr_db", "gs", "gs_matched", "aclr_db", "dc_load"}
        assert abs(shaped["min_sindr_db"] - d[name]["min_sindr_db"]) < 1.5
    assert d["D3"]["gs"] >= d["D2"]["gs"] * (1 - 1e-3)  # D3 starts from D2
    assert d["D2"]["mean_drive_db"] <= 10 * np.log10(0.7) + 1e-6
    # capped points respect the cap and cannot beat the uncapped ones
    for name in ("D2", "D3", "D4"):
        capped = d[name + "@dc0.50"]
        if capped["feasible"]:
            assert capped["dc_load"] <= 0.5 * (1 + 3e-3)
            assert capped["gs"] <= d[name]["gs"] * (1 + 1e-3)
    assert d["D4@dc0.50"]["dc_load"] == 0.5
    assert d["D4"]["dc_load"] == 0.88


def test_infeasible_target_skips_the_bounded_designs():
    out = study.point(_scenario(), 40.0, LIMITS, backoff_points=2, ce_symbols=32)
    assert not out["designs"]["D1"]["feasible"]
    assert out["designs"]["D3"] == {"feasible": False, "reason": "upper bound infeasible"}


def test_max_min_is_ordered_by_the_bounds():
    mm = study.max_min(_scenario(), LIMITS, backoff_points=4, ce_blocks=2, ce_symbols=64)
    assert mm["D0"] >= mm["D1"] - 1e-3 >= mm["D1c"] - 2e-3
    for name in ("D2", "D3", "D4"):
        assert mm[name] <= mm["D1c"] + 1e-3
    assert mm["D3"] >= mm["D2"] - 0.05
