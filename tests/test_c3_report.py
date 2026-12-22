"""Pure helpers of the C3 report, paper, notes and experiment scripts."""

import ast
import copy
import functools
import importlib.util
import json
import sys
from concurrent.futures import Future
from pathlib import Path

import numpy as np
import pytest

from satisac import pa, scenarios, waveform

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results" / "c3" / "data"


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp = _module("c3_experiments")
rep = _module("c3_report")
paper = _module("c3_paper")
notes = _module("c3_notes")


def lin(x_db):
    return 10.0 ** (x_db / 10.0)


def rate(gamma_db):
    return float(np.log2(1.0 + lin(gamma_db)))


def rec(gamma_db, gs_db, dc=0.5, **extra):
    """A design record that meets its target exactly, with the same values after shaping."""
    shaped = {"min_rate": rate(gamma_db), "min_sindr_db": gamma_db, "gs_matched": lin(gs_db)}
    shaped |= {"dc_load": dc, "aclr_db": 24.1, "obo_db": 3.0, "input_papr_db": 2.0}
    out = {"feasible": True, "gs": lin(gs_db), "min_rate": rate(gamma_db), "dc_load": dc}
    return out | {"min_sindr_db": gamma_db, "shaped": shaped} | extra


def bound(gamma_db, gs_db, gap=0.0):
    out = {"feasible": True, "gs": lin(gs_db), "min_rate": rate(gamma_db)}
    return out | {"gs_dual_bound": lin(gs_db + gap), "certificate_gap_db": gap}


NONE = {"feasible": False}


def front(points, **extra):
    """``points``: {target: {design: record}}."""
    pts = [{"gamma_db": g, "designs": d} for g, d in points.items()]
    return {"spec": {"name": "x", "aclr": 24.0}, "points": pts} | extra


# ------------------------------------------------------------------ differences of fronts


def curve(g):
    return -0.02 * (g + 10.0) ** 2


def test_gap_does_not_read_the_longer_front_on_the_chord_past_the_last_common_point():
    # Same curve for both designs, but D2 ends one point earlier and achieves a rate slightly
    # above the last common point of D3.
    pts = {g: {"D3": rec(g, curve(g)), "D2": rec(g, curve(g))} for g in (-8.0, -4.0, 0.0)}
    pts[0.0]["D2"]["min_rate"] += 0.02
    pts[8.0] = {"D3": rec(8.0, curve(8.0)), "D2": NONE}
    g = rep._gap(front(pts), "D3", "D2")
    assert g["to_rate"] == pytest.approx(rate(0.0))
    assert abs(g["high"]) < 0.1 and abs(g["min"]) < 0.1
    # the chord read at the end of D2 would have been wrong by about this much
    chord = np.interp(rate(0.0) + 0.02, [rate(0.0), rate(8.0)], [curve(0.0), curve(8.0)])
    assert chord < curve(0.0)


def test_gap_reports_the_extremes_over_the_whole_range():
    diffs = {-6.0: 0.1, -2.0: 0.0, 1.0: 0.9, 3.0: 0.2}
    pts = {g: {"D4": rec(g, -3.0 + d), "D2c": rec(g, -3.0)} for g, d in diffs.items()}
    g = rep._gap(front(pts), "D4", "D2c", shaped=True)
    assert g["max"] == pytest.approx(0.9) and g["max_at"] == pytest.approx(rate(1.0))
    assert g["min"] == pytest.approx(0.0, abs=1e-12) and g["min_at"] == pytest.approx(rate(-2.0))
    assert g["max"] > max(g["low"], g["middle"], g["high"])
    assert paper.within(g) == g["max"]
    assert rep._gap(front(dict(list(pts.items())[:1])), "D4", "D2c") is None


def test_gap_states_the_difference_at_the_last_point_of_the_shorter_front():
    # D4 bends down and has no point at the last rate of D3, which lies beyond the common range
    pts = {g: {"D4": rec(g, curve(g)), "D3": rec(g, curve(g) - 1.0)} for g in (-8.0, -4.0, 0.0)}
    pts[3.0] = {"D4": NONE, "D3": rec(3.0, curve(3.0) - 3.0)}
    pts[6.0] = {"D4": rec(6.0, curve(6.0)), "D3": NONE}
    g = rep._gap(front(pts), "D4", "D3")
    assert g["to_rate"] == pytest.approx(rate(0.0)) and g["max"] == pytest.approx(1.0)
    last = g["last"]
    assert last["rate"] == pytest.approx(rate(3.0)) and last["side"] == "at least"
    assert 1.0 < last["value"] < 3.0  # the true difference is 3 dB, read on the chord it is less
    assert rep._gap(front(pts), "D3", "D4")["last"]["side"] == "at most"
    same = {g: {"D4": rec(g, 0.0), "D3": rec(g, -1.0)} for g in (0.0, 2.0)}
    last = rep._gap(front(same), "D4", "D3")["last"]
    assert last["side"] == "" and last["value"] == pytest.approx(1.0)


def test_resized_gap_scales_illumination_and_sindr_by_the_dc_ratio():
    # constant DC loads, straight fronts in (rate, dB): the estimate has a closed form
    def line(r):
        return -1.0 - 2.0 * r

    grid = np.linspace(-6.0, 10.0, 60)
    pts = {g: {"D4": rec(g, line(rate(g)), dc=0.8), "D3": rec(g, -4.0, dc=0.6)} for g in grid}
    g = rep._resized_gap(front(pts), "D4", "D3")
    rho = 0.6 / 0.8
    r0 = g["from_rate"]
    before = np.log2(1.0 + (2.0**r0 - 1.0) / rho)  # rate of D4 at full size that shrinks to r0
    assert g["low"] == pytest.approx(line(before) + 10 * np.log10(rho) + 4.0, abs=0.01)
    unit = rep._gap(front(pts), "D4", "D3", shaped=True, per_dc=True)
    assert unit["low"] == pytest.approx(line(r0) + 4.0 + 10 * np.log10(rho), abs=1e-6)
    assert g["low"] < unit["low"]  # lower SINDR costs illumination
    assert g["high"] is None and g["reached_rate"] < g["to_rate"]


def test_numbers_are_rounded_against_the_claim_and_missing_cells_are_told_apart():
    assert rep._up(0.2201) == "0.23" and rep._up(0.22) == "0.22"
    assert paper.at_most(0.2201) == "0.23"
    assert rep._f(-0.001) == "0.00" and rep._f(None) == "–"
    found = {"D1g": bound(3.0, -5.0), "D2": NONE}
    assert rep._mark(found, "D2") == "n.f."
    assert rep._mark({"D1g": NONE, "D2": NONE}, "D2") == "–"
    assert rep._mark(found, "D3") == "–"  # not run
    # without a record of the family bound a looser bound or the stored reason excludes the point
    assert rep._mark({"D1": NONE, "D2": NONE}, "D2") == "–"
    assert rep._mark({"D1": NONE, "D4": NONE}, "D4") == "–"
    assert rep._mark({"D2": NONE | {"reason": "upper bound infeasible"}}, "D2") == "–"
    assert rep._mark({"D2c": NONE | {"reason": "no admissible point"}}, "D2c") == "n.f."


def test_time_sharing_is_judged_only_with_enough_points():
    few = {g: {"D3": rec(g, curve(g))} for g in (-8.0, -4.0, 0.0)}
    assert rep._time_sharing(front(few), "D3")["gain_db"] is None
    # a dent in the front: sharing between its neighbours is better there
    pts = {g: {"D3": rec(g, -6.0 if g == 0.0 else -3.0)} for g in range(-8, 5, 2)}
    ts = rep._time_sharing(front(pts), "D3")
    assert ts["gain_db"] == pytest.approx(3.0, abs=1e-6) and ts["rate"] == pytest.approx(rate(0.0))
    assert rep._time_sharing(front(pts), "D2") is None


# ------------------------------------------------------------------ B1, power, coverage


def test_b1_counts_name_the_cases_that_only_the_total_power_design_serves():
    def case(sep, d0, d1, **extra):
        out = {"sweep": "user-user", "key": "s8_nadir", "gamma_db": 10.0, "sep_bw": sep}
        return out | {"D0": {"feasible": d0}, "D1": {"feasible": d1}} | extra

    counts = rep.b1_counts(
        {
            "cases": [
                case(0.1, False, False),
                case(0.5, True, False),
                case(0.6, True, True, loss_db=2.2),
                case(1.0, True, True, loss_db=0.4),
            ]
        }
    )
    assert (counts["stored"], counts["cases"], counts["both_infeasible"]) == (4, 2, 1)
    assert counts["only_per_element_infeasible"] == 1
    assert counts["only_per_element_infeasible_list"][0]["sep_bw"] == 0.5
    assert counts["largest_loss_db"] == 2.2 and counts["largest_loss_case"]["sep_bw"] == 0.6


def test_permitted_power_prefers_the_stored_shaped_powers():
    limits = {"ce_obo_db": 1.0, "p_out_gauss": lin(-3.4)}
    d3, d4 = rec(0.0, -4.0, at_drive_limit=1.0), rec(0.0, -2.0)
    d3["shaped"]["obo_db"], d4["shaped"]["obo_db"] = 3.5, 1.5
    fr = front({0.0: {"D3": d3, "D4": d4}}, limits=limits)
    p = rep.permitted_power(fr)
    assert p["symbol"]["ratio_db"] == pytest.approx(2.4)
    assert p["shaped"]["ratio_db"] == pytest.approx([2.0, 2.0])
    limits |= {"p_out_gauss_shaped": lin(-3.45), "p_out_ce_shaped": lin(-1.55)}
    p = rep.permitted_power(fr)
    assert p["shaped"]["ratio_db"] == pytest.approx([1.9, 1.9]) and p["source"] == "drive limits"
    fr["spec"]["aclr"] = None
    assert rep.permitted_power(fr) is None


def test_coverage_uses_the_max_min_value_of_the_bound_once_it_is_stored():
    pts = {
        0.0: {"D1g": bound(0.0, -4.0), "D2": rec(0.0, -4.2)},
        4.0: {"D1g": bound(4.0, -6.0), "D2": NONE},
    }
    c = rep.coverage(front(pts, max_min_db={"D2": 3.0}), "D2")
    assert (c["uncovered_from_db"], c["uncovered_to_db"], c["to_is_max_min"]) == (0.0, 4.0, False)
    c = rep.coverage(front(pts, max_min_db={"D2": 3.0, "D1g": 5.5}), "D2")
    assert (c["uncovered_to_db"], c["to_is_max_min"]) == (5.5, True)


# ------------------------------------------------------------------ checks and search health


def full_point(g=0.0):
    d = {"D0": bound(g, 0.0), "D1": bound(g, -0.1), "D1c": bound(g, -1.2), "D1g": bound(g, -3.6)}
    d |= {"D2": rec(g, -3.8), "D3": rec(g, -3.7), "D4": rec(g, -1.5)}
    return d


def checks(designs, g=0.0):
    return rep.check_points({"x": front({g: designs})})


def test_a_consistent_point_passes_every_check():
    out = checks(full_point())
    assert out["failures"] == 0 and out["violations"] == []
    assert (out["bound_checked"], out["gauss_bound_checked"], out["d3_checked"]) == (3, 2, 1)
    assert out["d3_by_group"] == {"emission limit": [1, 0]}


@pytest.mark.parametrize(
    ("change", "counter"),
    [
        ({"D3": rec(0.0, -3.5)}, "gauss_bound_violations"),
        ({"D4": rec(0.0, -1.0)}, "bound_violations"),
        ({"D1g": NONE}, "gauss_bound_violations"),
        ({"D3": rec(0.0, -3.9)}, "d3_below_d2"),
        ({"D1": bound(0.0, -1.5)}, "order_violations"),
        ({"D1c": bound(0.0, -1.2, gap=-0.01)}, "certificate_failures"),
        ({"D2@dc0.60": rec(0.0, -2.0, dc=0.6)}, "dc_bound_violations"),
        ({"D2c": rec(0.0, 0.5)}, "d2c_bound_violations"),
    ],
)
def test_each_check_finds_its_defect(change, counter):
    out = checks(full_point() | change)
    assert out[counter] >= 1 and out["failures"] >= 1 and out["violations"]


def test_bound_is_the_larger_of_primal_and_dual_and_capped_points_count_apart():
    # the primal value of D1g is too low, its dual value is not: D3 is inside the bound
    out = checks(full_point() | {"D1g": bound(0.0, -3.75, gap=0.1), "D3": rec(0.0, -3.7)})
    assert out["failures"] == 0
    assert out["certificate_gap_db_max"] == pytest.approx(0.1)
    out = checks(full_point() | {"D2@dc0.60": rec(0.0, -4.5), "D3@dc0.60": rec(0.0, -4.4)})
    assert out["bound_checked"] == 3 and out["bound_loose_checked"] == 2
    assert out["dc_bound_checked"] == 2 and out["d3_by_group"]["DC cap"] == [1, 0]


def test_certified_infeasible_bound_excuses_only_a_design_short_of_its_target():
    certified = NONE | {"infeasible_certified": True}
    d2 = rec(0.0, -3.8, min_sindr_db=-0.005)
    base = {"D1g": certified, "D2": d2, "D3": NONE}
    out = rep.check_points({"x": front({0.0: base})})
    assert out["gauss_bound_violations"] == 0
    assert out["within_tolerance_above_certified_bound"] == 1
    base["D2"] = rec(0.0, -3.8, min_sindr_db=0.01)
    assert rep.check_points({"x": front({0.0: base})})["gauss_bound_violations"] == 1
    base |= {"D2": d2, "D1g": NONE | {"infeasible_certified": False}}
    assert rep.check_points({"x": front({0.0: base})})["gauss_bound_violations"] == 1


def test_search_health_lists_every_kind_of_failure():
    d2c = rec(0.0, -3.0, clip_db=-12.0, design_margin_db=1.0, validated=False)
    d2c["at_edge"] = {"margin": False, "clip": True, "drive": True}
    d2c["shaped"]["aclr_db"] = 23.5
    pts = {
        0.0: full_point() | {"D2c": d2c},
        1.0: full_point(1.0) | {"D2": NONE},
        2.0: full_point(2.0) | {"D2": NONE},
        3.0: full_point(3.0) | {"D3": NONE, "D2c": NONE | {"reason": "no admissible point"}},
        9.0: {"D1g": NONE | {"infeasible_certified": False}, "D2": NONE, "D3": NONE},
    }
    found = rep.search_health({"x": front(pts, max_min_db={"D2": 1.5, "D3": 2.5})})
    kinds = {(e["kind"], e["gamma_db"]) for e in found}
    assert kinds == {
        ("d2c-miss", 0.0),
        ("edge", 0.0),
        ("max-min", 1.0),
        ("d2-d3", 2.0),
        ("d3-d2", 3.0),
        ("d2c-plain", 3.0),
        ("bound", 9.0),
    }
    detail = {e["kind"]: e["detail"] for e in found}
    assert detail["edge"] == "clip, drive"
    assert "not validated" in detail["d2c-miss"] and "0.50 dB short" in detail["d2c-miss"]
    assert detail["d2c-plain"] == "no admissible point"


def test_d2_points_above_its_own_max_min_are_not_called_failures():
    pts = {2.0: full_point(2.0) | {"D2": NONE}}
    (e,) = rep.search_health({"x": front(pts, max_min_db={"D2": 1.5})})
    assert e["kind"] == "d2-d3" and "above the own max-min of 1.50 dB" in e["detail"]
    md = []
    rep.report_health({"x": front(pts, max_min_db={"D2": 1.5})}, None, md, {})
    assert "can be a real limit of D2" in md[1] and "not properties of a design" not in md[1]


def d2c_front(*settings):
    """A front of D2c points; ``settings``: (margin, at_edge, validated)."""
    pts = {}
    for i, (margin, edge, validated) in enumerate(settings):
        r = rec(float(i), -2.0, clip_db=3.0, design_margin_db=margin)
        r["at_edge"] = {"margin": False, "clip": False, "drive": False} | edge
        if validated is not None:
            r["validated"] = validated
        pts[float(i)] = {"D2c": r}
    return front(pts)


def test_the_two_ends_of_the_margin_range_are_counted_apart():
    fr = d2c_front(
        (0.0, {"margin": True}, True),
        (12.0, {"margin": True}, True),
        (4.0, {"drive": True}, True),
        (4.0, {}, False),
    )
    facts = rep.d2c_facts(fr)
    assert (facts["n_margin_low"], facts["n_margin_high"], facts["n_drive_edge"]) == (1, 1, 1)
    assert facts["validation"] == {"n": 4, "two_block": 4, "passed": 3}
    edges = {
        e["gamma_db"]: e["detail"] for e in rep.search_health({"x": fr}) if e["kind"] == "edge"
    }
    assert edges == {0.0: "smallest margin", 1.0: "largest margin", 2.0: "drive"}


def test_the_protocol_of_d2c_follows_the_records():
    old = rep.d2c_protocol({"n": 5, "two_block": 0, "passed": 0})
    assert "independent one that took no part in the choice" in old
    new = rep.d2c_protocol({"n": 5, "two_block": 5, "passed": 3})
    assert "accepted on a second block" in new and "3 of 5 points passed" in new
    assert "passed on it and 2 did not" in new and "independent" not in new
    both = rep.d2c_protocol({"n": 5, "two_block": 2, "passed": 2})
    assert "2 of 2 points passed on it. The other 3 D2c points" in both


def test_leakage_misses_count_every_design():
    d4 = rec(0.0, -1.5)
    d4["shaped"]["aclr_db"] = 23.6
    d2 = rec(0.0, -3.8)
    d2["shaped"]["aclr_db"] = 23.9
    out = rep.leakage_misses({"x": front({0.0: {"D2": d2, "D4": d4}})})
    assert (out["D2"]["below"], out["D2"]["missed"]) == (1, 0)
    assert out["D4"]["missed"] == 1 and out["D4"]["cases"] == ["x"]


def test_pattern_figure_shows_the_largest_distortion_on_the_product_direction():
    def case(d2, d3):
        shares = {"D2": d2, "D3": d3}
        return {
            "designs": {k: {"distortion_share_of_radiated": v} for k, v in shares.items()},
        }

    data = {"on_free_4": case(0.10, 0.17), "off_free_4": case(0.3, 0.3), "on_aclr_4": case(0.2, 0)}
    assert rep._pattern_choice(data) == ("on_free_4", "D3")


# ------------------------------------------------------------------ caching and redo


class Pool:
    """Runs jobs at once in this process."""

    def submit(self, fn, *args):
        fut = Future()
        fut.set_result(fn(*args))
        return fut


def counting(fn, calls):
    @functools.wraps(fn)
    def wrapped(*args):
        calls.append(args)
        return fn(*args)

    return wrapped


@pytest.fixture
def workers(monkeypatch):
    """Replaces the numerical workers; ``state`` sets the illumination they return."""
    state = {"gs": 0.5, "points": [], "max_min": [], "cfr": []}

    def point(spec, gamma_db, caps, designs):
        records = {n: rec(gamma_db, 0.0) | {"gs": state["gs"]} for n in designs}
        return {"gamma_db": gamma_db, "designs": records, "limits": {"ce_obo_db": 1.0}}

    def max_min(spec):
        return {"D2": state["gs"] * 10, "D3": 9.0, "D4": 8.0, "D1g": 10.0, "D1c": 12.0}

    def cfr(spec, gamma_db, caps):
        return {"D2c": rec(gamma_db, -2.0, clip_db=-6.0, design_margin_db=0.0)}

    monkeypatch.setattr(exp, "_work_point", counting(point, state["points"]))
    monkeypatch.setattr(exp, "_work_max_min", counting(max_min, state["max_min"]))
    monkeypatch.setattr(exp, "_work_cfr", counting(cfr, state["cfr"]))
    monkeypatch.setattr(exp, "_limits_record", lambda spec, lim=None: {"ce_obo_db": 1.0})
    monkeypatch.setattr(exp, "_meta", lambda sc, spec: {})
    return state


def read(path):
    return json.loads(path.read_text())


def test_every_back_off_search_uses_the_common_tolerance():
    tree = ast.parse((ROOT / "scripts" / "c3_experiments.py").read_text())
    calls = [
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "best_backoff"
    ]
    assert len(calls) == 3
    for call in calls:
        passed = {k.arg: ast.unparse(k.value) for k in call.keywords}
        assert passed.get("rel_tol") == "study.SINDR_SLACK"


def test_key_changes_with_the_settings_and_helpers_of_the_script(monkeypatch):
    spec = {"p": 2.0}

    def keys():
        targets = exp._targets(spec, {"D2": 9.0, "D3": 8.0, "D4": 7.0})
        return (
            exp._point_key(spec, 1.0, (), ("D2",)),
            exp._front_key(spec, targets),
            exp._limits_key(spec, (24.0,), (0.0,)),
        )

    base = keys()
    assert keys() == base
    for name in ("CE_BLOCKS", "CE_SYMBOLS", "SHAPED_SYMBOLS"):
        with monkeypatch.context() as m:
            m.setattr(exp, name, 7)
            assert all(a != b for a, b in zip(keys(), base, strict=True)), name
    with monkeypatch.context() as m:
        m.setattr(exp, "OFFSETS_DB", (3.0, 1.0))
        assert keys()[1] != base[1]
    with monkeypatch.context() as m:
        m.setattr(exp, "_scenario", lambda spec: None)
        assert all(a != b for a, b in zip(keys(), base, strict=True))


def test_key_changes_with_the_case_the_target_and_the_code(monkeypatch):
    base = exp._point_key({"p": 2.0}, 1.0, (0.6,), ("D2",))
    assert base == exp._point_key({"p": 2.0}, 1.0, (0.6,), ("D2",))
    for other in (
        exp._point_key({"p": 3.0}, 1.0, (0.6,), ("D2",)),
        exp._point_key({"p": 2.0}, 1.1, (0.6,), ("D2",)),
        exp._point_key({"p": 2.0}, 1.0, (0.45,), ("D2",)),
        exp._point_key({"p": 2.0}, 1.0, (0.6,), ("D3",)),
    ):
        assert other != base
    monkeypatch.setattr(exp, "_code_hash", lambda: "changed")
    assert exp._point_key({"p": 2.0}, 1.0, (0.6,), ("D2",)) != base


def test_stale_files_are_computed_again_and_fresh_ones_kept(tmp_path, workers, monkeypatch):
    exp.run_fronts(Pool(), tmp_path, True, False)
    n = len(workers["points"])
    assert n == 4 and "cache_key" in read(tmp_path / "front_quick.json")
    exp.run_fronts(Pool(), tmp_path, True, False)
    assert len(workers["points"]) == n
    monkeypatch.setattr(exp, "_code_hash", lambda: "changed")
    exp.run_fronts(Pool(), tmp_path, True, False)
    assert len(workers["points"]) == 2 * n


def test_forced_limit_sweep_removes_its_clipping_points(tmp_path, workers):
    exp.run_limits(Pool(), tmp_path, True, False)
    exp.run_cfr(Pool(), tmp_path, True, False)
    n = len(workers["cfr"])
    assert n == 2 and len(list((tmp_path / "points").glob("limits__cfr_*.json"))) == 2
    exp.run_limits(Pool(), tmp_path, True, True)
    assert not list((tmp_path / "points").glob("limits__cfr_*.json"))
    exp.run_cfr(Pool(), tmp_path, True, False)
    assert len(workers["cfr"]) == 2 * n


def test_redo_updates_the_point_cache_and_the_max_min_values(tmp_path, workers):
    exp.run_fronts(Pool(), tmp_path, True, False)
    exp.run_cfr(Pool(), tmp_path, True, False)
    workers["gs"] = 0.7
    exp.run_redo(Pool(), tmp_path, ("D2",), ["quick"])
    d = read(tmp_path / "front_quick.json")
    assert d["max_min_db"]["D2"] == pytest.approx(7.0) and d["max_min_db"]["D3"] == 9.0
    assert [p["designs"]["D2"]["gs"] for p in d["points"]] == [0.7, 0.7]
    assert [p["designs"]["D3"]["gs"] for p in d["points"]] == [0.5, 0.5]
    assert all("D2c" in p["designs"] for p in d["points"])
    assert d["redone"][0]["designs"] == ["D2"]
    # a run that has lost the front file finds the new D2 records in the point cache
    (tmp_path / "front_quick.json").unlink()
    n = len(workers["points"])
    exp.run_fronts(Pool(), tmp_path, True, False)
    d = read(tmp_path / "front_quick.json")
    assert len(workers["points"]) == n
    assert [p["designs"]["D2"]["gs"] for p in d["points"]] == [0.7, 0.7]
    assert d["max_min_db"]["D2"] == pytest.approx(7.0)
    with pytest.raises(ValueError, match="cfr --force"):
        exp.run_redo(Pool(), tmp_path, ("D2c",), ["quick"])


def test_fronts_follow_a_max_min_value_moved_by_redo(tmp_path, workers, capsys):
    exp.run_fronts(Pool(), tmp_path, True, False)
    path = tmp_path / "front_quick.json"
    assert [p["gamma_db"] for p in read(path)["points"]] == [0.0, 7.0]
    workers["gs"] = 1.2  # max-min of D2 moves from 5 to 12 dB, above the 9 dB of D3
    exp.run_redo(Pool(), tmp_path, ("D2",), ["quick"])
    assert "would use other targets" in capsys.readouterr().out
    assert exp._front_state(read(path)) == "other targets"
    exp.run_fronts(Pool(), tmp_path, True, False)  # the front file is still there
    d = read(path)
    assert [p["gamma_db"] for p in d["points"]] == [3.0, 10.0]
    assert exp._front_state(d) == "current"
    n = len(workers["points"])
    exp.run_fronts(Pool(), tmp_path, True, False)
    assert len(workers["points"]) == n


@pytest.mark.parametrize("trust", [False, True])
@pytest.mark.parametrize("old_key", [None, "other code"])
def test_redo_marks_old_files_as_current_only_on_request(tmp_path, workers, capsys, trust, old_key):
    exp.run_fronts(Pool(), tmp_path, True, False)
    exp.run_limits(Pool(), tmp_path, True, False)
    planted = (tmp_path / "front_quick.json", tmp_path / "limits.json")
    for path in planted:
        d = read(path)
        points = d["points"] if isinstance(d["points"], list) else list(d["points"].values())
        points[0]["designs"]["D4"]["gs"] = 0.123
        key = d.pop("cache_key")
        if old_key:
            d["cache_key"] = key | {"code": old_key}
        path.write_text(json.dumps(d))
    cache = {f: f.read_text() for f in (tmp_path / "points").glob("quick__*.json")}
    exp.run_redo(Pool(), tmp_path, ("D2",), ["quick", "limits"], trust)
    assert capsys.readouterr().out.count("WARNING") == 2
    assert read(planted[0])["redone"][0]["code_of_the_others"] == old_key
    if not trust:  # the point cache was not made from the stale file
        assert cache == {f: f.read_text() for f in (tmp_path / "points").glob("quick__*.json")}
    exp.run_fronts(Pool(), tmp_path, True, False)
    exp.run_limits(Pool(), tmp_path, True, False)
    stale = [
        "0.123" in path.read_text() for path in planted
    ]  # the planted D4 record survives only if the caller vouched for it
    assert stale == [trust, trust]


def test_redo_reaches_the_limit_sweep(tmp_path, workers):
    exp.run_limits(Pool(), tmp_path, True, False)
    workers["gs"] = 0.7
    exp.run_redo(Pool(), tmp_path, ("D2",), ["limits"])
    points = read(tmp_path / "limits.json")["points"].values()
    assert {p["designs"]["D2"]["gs"] for p in points} == {0.7}
    assert {p["designs"]["D3"]["gs"] for p in points} == {0.5}


# ------------------------------------------------------------------ cases and emission rules

ALL_SPECS = exp.front_specs(False) + exp.front_specs(True)


def test_every_case_gets_the_rules_of_its_band():
    for spec in ALL_SPECS:
        expected = scenarios.emission_limit(spec["key"], mask=True)
        if spec["name"].endswith("_free"):
            expected = None
        assert exp._emission(spec) == expected, spec["name"]
        assert rep._aclr(spec) == (None if expected is None else expected.aclr_min_db)
    # the sweep replaces the leakage ratio and leaves the mask and the filters in place
    base = {"key": "s8_nadir", "p": 2.0}
    band = scenarios.emission_limit("s8_nadir")
    swept = exp._emission(exp._sweep_spec(base, "16_3"))
    assert (swept.aclr_min_db, swept.mask_delta_db) == (16.0, band.mask_delta_db)
    assert swept.occupancy == band.occupancy
    assert exp._emission(exp._sweep_spec(base, "none_-3")) is None
    assert {24.0, 16.0, None} <= set(exp.ACLR_SWEEP_DB)


def test_one_constant_switches_the_modulation_quality_rule_on(monkeypatch):
    spec = {"key": "k8_vsat", "p": 2.0}

    def keys():
        return (
            exp._point_key(spec, 1.0, (), ("D2",)),
            exp._max_min_key(spec),
            exp._front_cfr_key(spec),
        )

    assert exp.EVM_RULE is None
    off = keys()
    monkeypatch.setattr(exp, "EVM_RULE", waveform.EVM_QPSK)
    for s in ALL_SPECS:
        limit = exp._emission(s)
        assert limit is None or limit.rules == ("aclr", "mask", "evm")
    assert exp._emission(exp._sweep_spec(spec, "30_3")).evm_max == waveform.EVM_QPSK
    assert all(a != b for a, b in zip(off, keys(), strict=True))  # no stored point is reused


def test_cases_are_grouped_alike_in_every_script():
    names = {s["name"]: rep.case_group(s) for s in exp.front_specs(False)}
    assert set(exp.CFR_FRONTS) <= set(names)
    for group, members in (
        (rep.LIMITED, paper.LIMITED),
        (rep.FREE, paper.FREE),
        (rep.KU, paper.KU),
        (rep.SENSITIVITY, paper.SENSITIVITY),
    ):
        assert {n for n, g in names.items() if g == group} == set(members)
    assert set(names) == set(paper.CASE_TEXT)
    titles = [rep._case_text(s) for s in exp.front_specs(False)]
    assert len(set(titles)) == len(titles)
    # another limit or band is another group
    assert rep.case_group({"key": "s8_nadir", "aclr": 30.0}) == "S band, 30 dB"
    assert rep.case_group({"key": "k8_vsat", "aclr": None}) == "Ku band, no emission limit"


def test_targets_lie_below_the_named_bound():
    max_min = {"D2": 5.0, "D3": 6.0, "D4": 7.0, "D1c": 9.0}
    assert exp._targets({"offsets": (3.0, 1.0)}, max_min) == [4.0, 6.0]
    spec = {"offsets": (3.0, 1.0), "targets_below": "D1c"}
    assert exp._targets(spec, max_min) == [6.0, 8.0]
    ku = [s for s in exp.front_specs(False) if s["key"] == "k8_vsat"]
    assert len(ku) == 2 and all(s["targets_below"] == "D1c" for s in ku)


@pytest.fixture(scope="module")
def s_band():
    """Spec, limits and stored limits record of the main case; the drive search takes seconds."""
    spec = {"name": "x", "key": "s8_nadir", "p": 2.0, "obo": 3.0}
    return spec, exp._limits(spec), exp._limits_record(spec)


def test_stored_limits_tell_which_rule_stops_which_signal(s_band):
    spec, lim, stored = s_band
    assert json.loads(json.dumps(stored)) == stored
    assert waveform.EmissionLimit(**stored["emission"]) == lim.emission
    signals = stored["signals"]
    assert signals["gaussian"]["binding"] == lim.binding_gauss
    assert signals["ce"]["binding"] == lim.binding_ce
    assert signals["gaussian"]["drive_db"] == pytest.approx(stored["gauss_drive_db"], abs=1e-9)
    assert signals["gaussian"]["evm"] == pytest.approx(lim.evm_gauss, rel=1e-9)
    assert signals["ce"]["evm"] == pytest.approx(lim.evm_ce, rel=1e-9)
    for s in signals.values():
        # both rules are met, and the binding one has no margin left (tolerance of binding_rule)
        margins = {"aclr": s["aclr_db"] - 24.0, "mask": s["mask_margin_db"]}
        assert min(margins.values()) >= 0.0
        assert margins[s["binding"]] <= 0.05


def test_meta_says_whether_the_reference_power_fits_the_rules(s_band):
    spec, lim, stored = s_band
    meta = exp._meta(exp._scenario(spec), spec)
    assert json.loads(json.dumps(meta)) == meta
    assert (meta["carrier_hz"], meta["bandwidth_hz"], meta["occupied_hz"]) == (2e9, 20e6, 19.08e6)
    assert meta["symbol_rate_hz"] == pytest.approx(19.08e6 / 1.25)
    assert meta["reference_obo_db"] == 3.0
    # EIRP and saturation power belong together: N^2 pi P_sat = EIRP at the reference back-off
    assert 10 * np.log10(64**2 * np.pi * meta["p_sat_w"] / meta["eirp_w"]) == pytest.approx(3.0)
    assert meta["binding"] == {"gaussian": lim.binding_gauss, "ce": lim.binding_ce}
    ref = meta["reference_point"]
    needed = -10 * np.log10(stored["p_out_gauss"])
    assert ref["permitted_obo_gauss_db"] == pytest.approx(needed)
    assert ref["shortfall_db"] == pytest.approx(max(0.0, needed - 3.0))
    assert ref["consistent"] == ("note" not in ref) == (needed <= 3.0)
    payload = scenarios.build("s8_nadir", pa.Rapp(2.0)).meta["payload"]
    at_5 = exp._reference_point(spec, payload, lim)  # 5 dB is more than the rules ask for
    assert at_5["shortfall_db"] == 0.0 and at_5["consistent"] and "note" not in at_5


# ------------------------------------------------------------------ report of the new cases


def stored_case(spec, shift=0.0, obo=5.0, aclr_db=24.1):
    """A front as the experiments store it, with made-up straight curves ``shift`` dB higher."""
    pts = {}
    for g in (-6.0, -2.0, 2.0, 5.0, 8.0):
        d = {"D0": bound(g, 1.0), "D1": bound(g, 0.9), "D1c": bound(g, 0.8), "D1g": bound(g, 0.7)}
        for name, level in (("D2", -4.0), ("D3", -3.9), ("D2c", -2.5), ("D4", -2.0)):
            r = rec(g, level + shift - 0.1 * rate(g), n_symbols=1024)
            r["shaped"] |= {"aclr_db": aclr_db, "evm_max": 0.123, "mask_margin_db": 1.5}
            d[name] = r
        d["D2c"] |= {"clip_db": 3.0, "design_margin_db": 1.0, "mean_drive_db": 0.0}
        d["D2c"] |= {"at_edge": {}, "validated": True}
        for name in ("D2", "D3", "D4"):
            d[f"{name}@dc0.60"] = copy.deepcopy(d[name])
        pts[g] = d
    payload = scenarios.REFERENCE[spec["key"]][0]
    p_sat = payload.p_sat_w * lin(obo - 5.0)
    signals = {
        "gaussian": {"binding": "aclr", "drive_db": -0.9, "evm": 0.166}
        | {"aclr_db": 24.0, "mask_margin_db": 7.0},
        "ce": {"binding": "mask", "drive_db": 5.0, "evm": 0.07}
        | {"aclr_db": 17.0, "mask_margin_db": 0.0},
    }
    ref = {"permitted_obo_gauss_db": 3.4, "shortfall_db": max(0.0, 3.4 - obo)}
    if obo < 3.4:
        ref["note"] = "NOTE ON THE REFERENCE POINT"
    meta = {"p_sat_w": p_sat, "full_beam_snr_db": 16.5, "payload": "P", "terminal": "T"}
    meta |= {"elevation_deg": 85.0, "k": 4, "carrier_hz": 1e9, "bandwidth_hz": 1e6}
    meta |= {"occupied_hz": 1e6, "symbol_rate_hz": 1e6, "eirp_w": 1.0, "reference_obo_db": obo}
    meta |= {"noise_temperature_k": 300.0, "reference_point": ref}
    limits = {"label": "RULES", "gauss_drive_db": -0.9, "ce_obo_db": 0.9, "signals": signals}
    limits |= {"p_out_gauss": lin(-3.4), "p_out_max": lin(-0.9)}
    limits["emission"] = {"aclr_min_db": 24.0, "mask_delta_db": 3.0, "evm_max": None}
    max_min = {"D1c": 9.5, "D1g": 9.4, "D2": 9.0, "D3": 9.1, "D4": 9.2}
    out = front(pts, meta=meta, limits=limits, max_min_db=max_min, run={"seed": 1})
    return out | {"spec": spec}


@pytest.fixture(scope="module")
def new_cases(tmp_path_factory):
    """Report made from synthetic fronts: main case, two saturation powers and the Ku band."""
    root = tmp_path_factory.mktemp("new")
    base = {"key": "s8_nadir", "p": 2.0, "caps": [0.6]}
    ku = {"key": "k8_vsat", "p": 2.0, "caps": [0.6], "targets_below": "D1c", "offsets": [3.5, 1.5]}
    fronts = {
        "s8_nadir_p2_k4": stored_case(base),
        "s8_nadir_p2_k4_obo3": stored_case(base | {"obo": 3.0}, shift=-0.5, obo=3.0),
        "s8_nadir_p2_k4_obo7": stored_case(base | {"obo": 7.0}, shift=0.5, obo=7.0),
        "k8_vsat_p2_k4": stored_case(ku, shift=1.0, aclr_db=15.0),
    }
    (root / "data").mkdir()
    for name, fr in fronts.items():
        fr["spec"] = fr["spec"] | {"name": name}
        (root / "data" / f"front_{name}.json").write_text(json.dumps(fr))
    assert rep.main(["--data", str(root / "data"), "--out", str(root)]) == 0
    return root, (root / "RESULTS.md").read_text(), read(root / "summary.json")


def test_counts_of_the_report_do_not_mix_bands_or_reference_powers(new_cases):
    _, _, summary = new_cases
    groups = summary["leakage"]["groups"]
    assert set(groups) == {rep.LIMITED, rep.SENSITIVITY, rep.KU}
    assert summary["leakage"]["limit_db"] == {rep.LIMITED: 24, rep.SENSITIVITY: 24, rep.KU: 16}
    # 24.1 dB meets the 24 dB of S band; 15 dB misses the 16 dB of the Ku band by one decibel
    assert [groups[g]["D4"]["missed"] for g in (rep.LIMITED, rep.SENSITIVITY, rep.KU)] == [0, 0, 5]
    assert groups[rep.KU]["D4"]["worst_shortfall_db"] == pytest.approx(1.0)
    assert summary["leakage"]["designs"] == groups[rep.LIMITED]
    by_group = summary["checks"]["d3_by_group"]
    assert by_group[rep.LIMITED] == [5, 0] and by_group["DC cap"] == [5, 0]
    assert by_group[rep.KU] == [5, 0] and by_group["Ku band, DC cap"] == [5, 0]
    assert by_group[rep.SENSITIVITY] == [10, 0]
    counts = summary["search_health"]["counts_by_group"]
    assert counts[rep.KU]["d2c-miss"] == 5 and counts[rep.LIMITED]["d2c-miss"] == 0


def test_report_shows_the_binding_rules_and_the_error_vector_magnitudes(new_cases):
    _, text, summary = new_cases
    row = "| k8_vsat_p2_k4 | RULES | constant envelope (D4) | emission mask | "
    assert row + "5.00 | 7.0 | 0.00 | 17.00 |" in text
    assert "| k8_vsat_p2_k4 | RULES | Gaussian (D2, D3) | leakage ratio | -0.90 | 16.6 |" in text
    assert summary["binding"]["k8_vsat_p2_k4"]["ce"]["binding"] == "mask"
    # one table per case: EVM and mask margin of D2, D3, D2c and D4 at every target
    assert text.count("| D2 EVM [%] | D2 mask margin [dB] |") == 4
    assert "| -6.00 |" + " 12.3 | 1.5 |" * 4 in text


def test_ku_section_has_its_own_figures(new_cases):
    root, text, _ = new_cases
    ku = text[text.index("## Second case: Ku band") : text.index("## Tables of every case")]
    assert "![ku](fig_ku.png)" in ku and "![dc](fig_ku_dc.png)" in ku
    assert "3.5, 1.5 dB below the largest common SINDR of the bound D1c (9.50 dB)" in ku
    assert (root / "fig_ku.png").exists() and (root / "fig_ku_dc.png").exists()
    assert not (root / "fig_variants.png").exists()  # neither Ku nor sensitivity is a variant


def test_sensitivity_table_compares_in_watts(new_cases):
    _, text, summary = new_cases
    s = summary["sensitivity"]
    assert set(s) == {"s8_nadir_p2_k4", "s8_nadir_p2_k4_obo3", "s8_nadir_p2_k4_obo7"}
    for name, db in (("_obo3", -2.0), ("", 0.0), ("_obo7", 2.0)):
        # the saturation power behind the same EIRP follows the reference back-off
        case = s["s8_nadir_p2_k4" + name]
        for d, own in case["gs_db"].items():
            assert case["gs_same_reference_db"][d] - own == pytest.approx(db)
    main, low = s["s8_nadir_p2_k4"]["gs_db"], s["s8_nadir_p2_k4_obo3"]["gs_db"]
    assert low["D4"] - main["D4"] == pytest.approx(-0.5)  # the shift the fronts were made with
    assert text.count("NOTE ON THE REFERENCE POINT") == 1


def test_a_point_outside_the_mask_is_no_proof_of_a_missed_clipping_point():
    pts = {3.0: full_point(3.0) | {"D2c": NONE | {"reason": "no admissible point"}}}
    kinds = [e["kind"] for e in rep.search_health({"x": front(pts)})]
    assert kinds == ["d2c-plain"]
    pts[3.0]["D2"]["shaped"]["mask_margin_db"] = -0.1
    assert rep.search_health({"x": front(pts)}) == []


# ------------------------------------------------------------------ texts from stored results


@pytest.fixture(scope="module")
def stored(tmp_path_factory):
    """Summary and texts made from the results in the repository."""
    if not (DATA / f"front_{paper.MAIN}.json").exists():
        pytest.skip("no stored results")
    root = tmp_path_factory.mktemp("c3")
    (root / "data").symlink_to(DATA)
    assert rep.main(["--data", str(root / "data"), "--out", str(root)]) == 0
    return paper.Results(root), paper.drive_limit_values()


def texts(r, lim):
    english = paper.results_section(r, lim) + paper.abstract(r, lim)
    english += paper.discussion(r, lim) + paper.conclusion(r, lim)
    return english, notes.notes(r, lim)


def test_texts_use_the_largest_difference_over_the_range(stored):
    r, lim = copy.deepcopy(stored)
    g = r.gaps[paper.MAIN]["D4 - D2c, shaped"]
    g |= {"low": -0.1, "middle": 0.1, "high": 0.0, "min": -0.1, "max": 0.7312}
    english, turkish = texts(r, lim)
    assert "within 0.74 dB of the constant-envelope design" in english
    assert "within 0.74 dB of the constant envelope over the common rate range" in english
    assert "0,74 dB içinde" in turkish


def test_texts_give_no_sign_and_no_value_at_high_rates_for_resized_amplifiers(stored):
    r, lim = copy.deepcopy(stored)
    for label in (
        "D4 - D3 per unit DC power, shaped",
        "D4 - D3 resized, noise-limited, shaped",
    ):
        for case in (paper.MAIN, paper.FIXED):
            r.gaps[case][label]["high"] = 7.77
            r.gaps[case][label]["max"] = 7.77
    english, turkish = texts(r, lim)
    assert "7.77" not in english and "7,77" not in turkish
    assert "to first order" not in english
    assert "neither a value nor a sign" in english and "ne değer ne işaret" in turkish


def test_sign_statement_of_the_dc_comparison_follows_the_data(stored):
    r, lim = copy.deepcopy(stored)
    for label in ("D4 - D3 at DC 0.6", "D4 - D3 at DC 0.6, shaped"):
        r.gaps[paper.MAIN][label] |= {"low": 0.4, "middle": 0.3, "high": 0.2, "max": 0.4}
    english, turkish = texts(r, lim)
    assert "the sign of the answer depends on it" not in english
    assert "loses its advantage" not in english
    assert "işaret tanıma bağlı" not in turkish


def test_agreement_of_d3_and_d2_is_stated_only_if_the_data_show_it(stored):
    r, lim = copy.deepcopy(stored)
    assert "coincide at low and middle rates" in texts(r, lim)[0]
    r.gaps[paper.MAIN]["D3 - D2"] |= {"middle": 0.4, "max": 0.5}
    english, turkish = texts(r, lim)
    assert "coincide" not in english and "at most 0.40 dB at the low and middle rates" in english
    assert "hızlarda kazandırmıyor" not in turkish


def test_power_ratio_is_given_at_both_levels(stored):
    r, lim = copy.deepcopy(stored)
    r.summary["permitted_power"][paper.MAIN]["shaped"]["ratio_db"] = [2.11, 2.11]
    english, turkish = texts(r, lim)
    assert "their ratio is 2.11 dB" in english and "a power meter should show 2.11 dB" in english
    assert "Oran: **2,11 dB**" in turkish


def test_paper_stops_if_a_needed_number_is_missing(stored):
    r, lim = copy.deepcopy(stored)
    del r.gaps[paper.MAIN]["D4 - D3, shaped"]
    with pytest.raises(ValueError, match="missing in summary.json"):
        texts(r, lim)


def test_texts_without_the_clipping_baseline(stored):
    r, lim = copy.deepcopy(stored)
    for entry in r.gaps.values():
        for label in [k for k in entry if "D2c" in k]:
            entry[label] = None
    english, turkish = texts(r, lim)
    assert "D2c is not in the stored results" in english
    assert "D2c saklanan sonuçlarda yok" in turkish


def d2c_facts_of(r, **change):
    for entry in r.summary["d2c"].values():
        entry |= change
    return r


def test_texts_describe_the_d2c_search_that_made_the_records(stored):
    r, lim = copy.deepcopy(stored)
    english, turkish = texts(d2c_facts_of(r, validation=None), lim)
    assert "chosen on one block of symbols and reported from another" in english
    assert "başka bir blokta" in turkish
    v = {"n": 10, "two_block": 10, "passed": 8}
    english, turkish = texts(d2c_facts_of(r, validation=v), lim)
    k = len(r.cases(paper.LIMITED, "D4 - D2c, shaped"))
    assert "grid search over three parameters" not in english
    assert f"{8 * k} of {10 * k} points passed on it" in english
    assert f"and {2 * k} did not" in english
    assert "ızgara aramasıdır" not in turkish and "blok seçime katılır" in turkish
    assert f"{10 * k} noktadan {8 * k} tanesi ikinci blokta geçti" in turkish


def test_texts_name_the_end_of_the_margin_range(stored):
    r, lim = copy.deepcopy(stored)
    d2c_facts_of(r, n_hardest=0, n_margin_high=0, n_margin_low=1, n_drive_edge=2)
    english, turkish = texts(r, lim)
    assert "largest design margin" not in english and "lower estimate" not in english
    assert "at the smallest design margin of the search" in english
    assert "en büyük tasarım payında" not in turkish and "en küçük tasarım payında" in turkish


def test_limits_without_an_emission_limit_are_rounded_up_in_both_texts(stored):
    r, lim = copy.deepcopy(stored)
    for case in paper.FREE:
        r.gaps[case]["D3 - D2"]["max"] = 0.6312
        r.gaps[case]["D1g - D2"]["max"] = 3.1012
    english, turkish = texts(r, lim)
    assert "at most 0.64 of 3.11 dB" in english and "D3 gains up to 0.64 dB" in english
    assert "en çok 0,64 dB" in turkish and "en çok 3,11 dB" in turkish


def test_texts_define_the_common_range_and_what_it_leaves_out(stored):
    r, lim = copy.deepcopy(stored)
    g = r.gaps[paper.MAIN]["D4 - D3, shaped"]
    g["last"] = {"rate": g["to_rate"] + 0.1, "value": g["max"] + 0.777, "side": "at least"}
    english, turkish = texts(r, lim)
    value = np.floor((g["max"] + 0.777) * 100) / 100
    assert "Two fronts are compared at equal rate over their common range" in english
    assert f"at least {value:.2f} dB" in english
    assert f"en az {value:.2f} dB".replace(".", ",") in turkish


def test_pooled_statements_leave_out_the_ku_band_and_the_sensitivity_cases(stored, tmp_path):
    """Fronts with absurd values under the new names change no statement about the 24 dB cases."""
    before, lim = stored
    data = tmp_path / "data"
    data.mkdir()
    for f in DATA.glob("*.json"):
        if f.name.split("_")[0] == "front" and f.stem.removeprefix("front_") in (
            *paper.KU,
            *paper.SENSITIVITY,
        ):
            continue
        (data / f.name).symlink_to(f)
    for name, extra in (
        ("k8_vsat_p2_k4", {"key": "k8_vsat"}),
        ("s8_nadir_p2_k4_obo3", {"obo": 3.0}),
    ):
        fr = read(DATA / f"front_{paper.MAIN}.json")
        fr["spec"] |= extra | {"name": name}
        for p in fr["points"]:
            for design, record in p["designs"].items():
                if design.split("@")[0] in ("D3", "D4", "D2c") and record.get("feasible"):
                    if "gs" in record:
                        record["gs"] *= 10.0
                    record["shaped"]["gs_matched"] *= 100.0
                    record["shaped"]["aclr_db"] = 5.0
        (data / f"front_{name}.json").write_text(json.dumps(fr))
    assert rep.main(["--data", str(data), "--out", str(tmp_path)]) == 0
    after = paper.Results(tmp_path)
    assert "k8_vsat_p2_k4" in after.gaps and "s8_nadir_p2_k4_obo3" in after.gaps
    without = {k: v for k, v in before.gaps.items() if k not in paper.KU + paper.SENSITIVITY}
    assert {k: v for k, v in after.gaps.items() if k in without} == without
    for part in (paper.abstract, paper.discussion, paper.conclusion):
        assert part(after, lim) == part(before, lim)
    for part in (paper._envelope_text, paper._clipping_text, paper._limit_text, paper._dc_text):
        assert part(after) == part(before)
    assert notes.notes(after, lim)


def test_texts_state_the_carrier_of_the_scenario(stored):
    english, turkish = texts(*stored)
    assert "2 GHz with 20 MHz of bandwidth" in english
    for text in (english, turkish, (paper.HERE / "sections_limits.md").read_text()):
        assert "30 MHz" not in text


def test_slide_figures_and_the_paper_run_on_the_stored_results(stored, tmp_path):
    r, _ = stored
    slides = _module("c3_slide_figures")
    with rep.plt.rc_context():
        assert slides.main(["--data", str(r.root / "data"), "--out", str(tmp_path)]) == 0
    assert (tmp_path / "limits.png").exists()
    out = tmp_path / "paper.md"
    assert paper.main(["--results", str(r.root), "--out", str(out)]) == 0
    assert "# Results" in out.read_text()
