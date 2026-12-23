"""Detection tables and figures: readings at equal SINDR, receivers, map and report text.

The records are synthetic: flat or stepped spectra with chosen illumination and coherence, so that
every expected number follows from the closed form of the detection ratio.
"""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from satisac import link, scenarios
from satisac.post import detection as post

ROOT = Path(__file__).resolve().parents[1]
WIDTH, BINS = 1.25, 40
MODELS = ("R1x", "R2", "R2a_0.0dB", "R2a_0.5dB", "R2a_1.0dB")


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


det = _module("c3_detection")
RX = {r.key: r for r in det.receivers()}
N2 = 64.0**2


def sensing(gs_db, eta_u, eta_s=None, directions=1):
    """Flat spectra over the occupied band: every overlap is 1 / WIDTH."""
    i_ch = N2 * 10.0 ** (gs_db / 10.0)
    flat = np.full(BINS, i_ch / BINS)
    refs = {"R1u": eta_u, "R1s": eta_u if eta_s is None else eta_s} | dict.fromkeys(MODELS, 0.999)
    refs = {
        n: {
            "eta": e,
            "xi": 1.0 / WIDTH,
            "explained": (e * flat).tolist(),
            "unexplained": ((1.0 - e) * flat).tolist(),
        }
        for n, e in refs.items()
    }
    one = {"i_ch": i_ch, "illum_total": i_ch, "spectrum": flat.tolist(), "references": refs}
    edges = (WIDTH * (np.arange(BINS + 1) / BINS - 0.5)).tolist()
    return {"bin_edges": edges, "n_symbols": 512, "directions": [one] * directions}


def rec(sindr_db, gs_db, eta_u, eta_s=None, **shaped):
    sh = {"min_sindr_db": sindr_db, "gs_matched": 10 ** (gs_db / 10), "aclr_db": 24.5}
    sh |= {"evm_max": 0.1, "sensing": sensing(gs_db, eta_u, eta_s)}
    return {"feasible": True, "shaped": sh | shaped}


def bound(gs_db):
    return {"feasible": True, "gs": 10 ** (gs_db / 10), "gs_dual_bound": 10 ** (gs_db / 10)}


def front(points, key="s8_nadir", evm=None, **spec):
    """``points``: {target: {design: record}}; geometry of the reference scenario."""
    payload = scenarios.REFERENCE[key][0]
    u = scenarios.cell_centre(payload, 85.0) + np.array([0.05, -0.04])
    meta = {"n": 64, "target_u": [u.tolist()], "full_beam_snr_db": 16.5}
    meta |= {"p_sat_w": payload.p_sat_w, "symbol_rate_hz": payload.symbol_rate_hz}
    limits = {"emission": {"evm_max": evm}}
    pts = [{"gamma_db": g, "designs": d, "limits": limits} for g, d in points.items()]
    return {"spec": {"key": key, "p": 2.0} | spec, "meta": meta, "points": pts}


def two_designs(**kwargs):
    """D4 has more illumination, D3 is better explained by the user data."""
    return front(
        {
            0.0: {"D1c": bound(-1.0), "D3": rec(0.1, -4.0, 0.98), "D4": rec(-0.3, -2.0, 0.78)},
            4.0: {"D1c": bound(-2.0), "D3": rec(4.1, -6.0, 0.98), "D4": rec(3.7, -3.0, 0.78)},
        },
        **kwargs,
    )


def case(fr=None, **budget):
    return det.Case("x", two_designs() if fr is None else fr, det.Budget(**budget))


# ------------------------------------------------------------------ equal achieved SINDR


def test_designs_are_read_at_the_achieved_sindr_and_not_at_the_target():
    c = case()
    d4 = det.read_at(c.series["D4"], 0.7)  # a quarter of the way from -0.3 to 3.7
    assert d4.kind == "between" and d4.weights == pytest.approx((0.75, 0.25))
    want = -2.25 + 10 * np.log10(c.unit[0].a_e * c.budget.t_int_s * N2)
    assert d4.value(lambda p: c.ratio_db(p, RX["perfect"], 0.0)) == pytest.approx(want, abs=1e-9)


def test_common_levels_lie_inside_every_range():
    c = case()
    assert c.levels == [0.1, 1.9, 3.7]
    for level in c.levels:
        assert all(det.read_at(s, level).comparable for s in c.series.values())
    apart = {"a": [{"sindr_db": 0.0}, {"sindr_db": 1.0}], "b": [{"sindr_db": 2.0}]}
    assert det.common_levels(apart) == []


def test_a_design_is_never_extrapolated_and_a_distant_nearest_point_is_not_ranked():
    pts = case().series["D4"]
    inside, outside = det.read_at(pts, 3.7 + 0.09), det.read_at(pts, 3.7 + 0.2)
    assert inside.kind == "point" and inside.comparable and len(inside.points) == 1
    assert outside.kind == "nearest" and not outside.comparable and outside.sindr_db == 3.7
    assert det.read_at([], 0.0) is None
    entry = det.evaluate_case(case(), [4.0])["levels"][0]
    assert not entry["designs"]["D4"]["comparable"] and entry["designs"]["D3"]["comparable"]
    assert [d for d, _ in det.ranked(entry, "perfect", 0.0)] == ["D3"]
    assert det.map_values(case(), 4.0, "R1u")["names"] == ["D3"]


def test_points_are_sorted_by_the_achieved_value():
    """Two targets whose shaped signals come out in the other order."""
    fr = front({0.0: {"D3": rec(0.5, -4.0, 0.9)}, 0.4: {"D3": rec(0.2, -5.0, 0.9)}})
    assert [p["sindr_db"] for p in det.usable_points(fr, "D3")] == [0.2, 0.5]


# ------------------------------------------------------------------ detection ratio


def closed_form(c, i_ch, eta, left, g_d):
    """Gamma without the third term, for flat spectra: overlap 1 / WIDTH."""
    t = c.unit[0]
    floor = t.a_d * 10 ** (g_d / 10) * i_ch * left / WIDTH
    return 10 * np.log10(t.a_e * c.budget.t_int_s * i_ch * eta / (1 + floor))


@pytest.mark.parametrize("g_d", [-10.0, 0.0, 10.0])
def test_ratio_against_the_closed_form_and_choice_of_the_best_way(g_d):
    c = case()
    point = c.series["D4"][0]
    i_ch = N2 * 10**-0.2
    alone = closed_form(c, i_ch, 0.78, 0.22, g_d)
    assert c.ratio_db(point, RX["data/none"], g_d) == pytest.approx(alone, abs=1e-3)
    rho = c.unit[0].a_ref * 10.0 * i_ch / WIDTH
    recorded = closed_form(c, i_ch, rho / (1 + rho), 1 / (1 + rho), g_d)
    mixed = closed_form(c, i_ch, 0.78, 1 / (1 + rho), g_d)
    assert c.ratio_db(point, RX["recording/10"], g_d) == pytest.approx(recorded, abs=1e-3)
    best = max(alone, recorded, mixed)
    assert c.ratio_db(point, RX["data/10"], g_d) == pytest.approx(best, abs=1e-3)


def test_grids_give_the_values_of_the_tables():
    c = case()
    m = det.map_values(c, 1.9, "R1u")
    row, col = list(det.MAP_G_REF).index(0.0), list(det.MAP_G_D).index(10.0)
    result = det.evaluate_case(c, [1.9])["levels"][0]["designs"]
    for i, d in enumerate(m["names"]):
        cells = result[d]["receivers"]
        assert m["grid"][i, row, col] == pytest.approx(cells["data/0"]["10"]["ratio_db"], abs=1e-9)
        assert m["none"][i, col] == pytest.approx(cells["data/none"]["10"]["ratio_db"], abs=1e-9)


def test_loss_probability_and_cross_section_belong_together():
    c = case()
    row = det.evaluate_case(c, [3.7])["levels"][0]["designs"]["D4"]["receivers"]
    need = 10 * np.log10(post.required_gamma(det.PD, det.PFA))
    for cells in row.values():
        for v in cells.values():
            assert v["loss_db"] == pytest.approx(row["perfect"]["0"]["ratio_db"] - v["ratio_db"])
            # the ratio is proportional to the cross section at these echo levels
            want = c.budget.rcs_dbsm + need - v["ratio_db"]
            assert v["cross_section_dbsm"] == pytest.approx(want, abs=2e-3)
    assert det.probabilities(need)[0] == pytest.approx(det.PD, abs=1e-9)
    assert det.probabilities(-60.0) == pytest.approx((det.PFA, det.PFA), rel=1e-3)


def test_losses_move_the_map_and_clutter_acts_like_gain():
    """The two statements of the introduction."""
    point = case().series["D4"][0]
    free, lossy = case(losses_db=0.0), case(losses_db=5.0)
    a = free.ratio_db(point, RX["data/0"], 0.0, 2.0)
    b = lossy.ratio_db(point, RX["data/0"], 5.0, 7.0)
    assert a - b == pytest.approx(5.0, abs=1e-3)  # the echo itself is 5 dB weaker
    clutter = case(chi=9.0).ratio_db(point, RX["data/0"], 0.0)
    assert clutter == pytest.approx(case().ratio_db(point, RX["data/0"], 10.0), abs=1e-9)


def test_the_weakest_direction_counts():
    fr = two_designs()
    fr["meta"]["target_u"] *= 2
    for p in fr["points"]:
        s = sensing(-2.0, 0.78, directions=1)["directions"][0]
        weak = sensing(-7.0, 0.78, directions=1)["directions"][0]
        p["designs"]["D4"]["shaped"]["sensing"]["directions"] = [s, weak]
        p["designs"]["D3"]["shaped"]["sensing"]["directions"] *= 2
    c = case(fr)
    want = -7.0 + 10 * np.log10(c.unit[0].a_e * c.budget.t_int_s * N2)
    assert c.ratio_db(c.series["D4"][0], RX["perfect"], 0.0) == pytest.approx(want)


def test_bound_uses_the_dual_value_between_targets():
    c = case()
    scale = 10 * np.log10(c.unit[0].a_e * c.budget.t_int_s * N2)
    assert c.bound_db(2.0) == pytest.approx(-1.5 + scale)
    assert c.bound_db(4.1) is None


# ------------------------------------------------------------------ map


def test_leader_margin_and_shares():
    names = ["D3", "D4"]
    grid = np.array([[[3.0, 1.0, 1.0]], [[1.0, 1.2, 4.0]]])
    lead, margin = det.leader(grid)
    assert lead.tolist() == [[0, 1, 1]] and margin == pytest.approx(np.array([[2.0, 0.2, 3.0]]))
    shares = det.map_summary({"names": names, "grid": grid, "none": None})
    assert shares == pytest.approx({"D3": 1 / 3, "D4": 1 / 3, "not told apart": 1 / 3})


def test_restoring_gain_is_the_first_gain_without_a_later_deficit():
    n_ref, n_d = len(det.MAP_G_REF), len(det.MAP_G_D)
    other = np.zeros((n_ref, n_d))
    d4 = np.where(det.MAP_G_REF[:, None] < 3.0, -1.0, 0.0) * np.ones((1, n_d))
    m = {"names": ["D3", "D4"], "grid": np.array([other, d4]), "none": np.zeros((2, n_d))}
    assert det.restoring_gain(m, "D4", 0.0) == 3.0
    assert det.restoring_gain(m, "D3", 0.0) == "none needed"
    m["none"] = np.array([np.zeros(n_d), np.full(n_d, 2.0)])
    assert det.restoring_gain(m, "D3", 0.0) == det.MAP_G_REF[0]
    m["grid"] = np.array([other, d4 - 1.0])
    assert det.restoring_gain(m, "D4", 0.0) is None


def test_with_a_good_recording_the_map_gives_the_order_of_the_perfect_reference():
    c = case()
    m = det.map_values(c, 0.1, "R1u")
    lead, _ = det.leader(m["grid"])
    assert m["names"][lead[-1, 0]] == "D4"
    # strong direct path, no recording: the design the user data explain better
    lead, _ = det.leader(m["none"])
    assert m["names"][lead[-1]] == "D3"
    gain = det.restoring_gain(m, "D4", 10.0)
    assert det.MAP_G_REF[0] < gain < det.MAP_G_REF[-1]


def test_order_text_does_not_rank_small_differences():
    assert det.order_text([("D4", 5.0), ("D2", 3.0), ("D3", 2.8)]) == "D4 > D2 = D3 (2.0 dB)"
    assert det.order_text([("D4", 5.0)]) == "D4" and det.order_text([]) == "–"


# ------------------------------------------------------------------ remarks and stored cases


def test_remarks_name_the_rules_a_measured_signal_misses():
    r = rec(0.0, -2.0, 0.8, aclr_db=23.6, evm_max=0.19, mask_margin_db=-0.5)
    r["validated"] = False
    text = "; ".join(det._remarks(r, r["shaped"], 24.0, 0.175))
    for part in ("0.40 dB short", "mask 0.50", "19.0 % (rule 17.5 %)", "not validated"):
        assert part in text
    near = rec(0.0, -2.0, 0.8, aclr_db=23.8, evm_max=0.18)  # within 0.3 dB of both rules
    assert det._remarks(near, near["shaped"], 24.0, 0.175) == []
    assert det._remarks(near, near["shaped"], None, None) == []
    over = rec(0.0, -2.0, 0.8, evm_max=0.183)  # 0.39 dB as an amplitude ratio
    assert len(det._remarks(over, over["shaped"], 24.0, 0.175)) == 1


def test_a_front_of_another_scenario_is_left_out():
    old = two_designs()
    old["meta"]["p_sat_w"] *= 1.5
    plain = two_designs()
    for p in plain["points"]:
        for r in p["designs"].values():
            r.get("shaped", {}).pop("sensing", None)
    md, summary = [], {}
    det.report_detection({"old": old, "plain": plain}, Path("."), md, summary)
    skipped = summary["detection"]["skipped"]
    assert "p_sat_w" in skipped["old"] and skipped["plain"] == "no sensing records"
    assert "No stored front" in "\n".join(md)


def test_layout_groups_and_blocks_of_one_design():
    fronts = {n: {"spec": {"name": n, "key": "k", "p": 2.0}} for n in "abc"}
    fronts["b"]["spec"]["target_offset_bw"] = [0.5, 0.5]
    fronts["c"]["spec"]["p"] = 3.0
    assert det.layout_groups(fronts) == [["a", "b"]]
    sh = rec(0.0, -2.0, 0.8)["shaped"]
    entry = {"pulse_shaped": {"D2": {"symbol_rate": {"gs": 0.4}, "shaped": sh}}}
    entry["d2_reference"] = {"output": {"gs": 0.4, "shaped": sh}}
    assert [d for d, *_ in det.same_design_blocks({"0": entry})] == ["D2"]
    entry["d2_reference"]["output"]["gs"] = 0.4001  # another design
    assert det.same_design_blocks({"0": entry}) == []


def test_whole_report(tmp_path):
    """Files, sections and wording of a run over every kind of input."""
    fronts = {
        "s8_nadir_p2_k4": two_designs(),
        "other_layout": two_designs(target_offset_bw=[0.5, 0.5]),
        "obo3": two_designs(),
        "k8_vsat_p2_k4": two_designs(key="k8_vsat"),
    }
    fronts["obo3"]["spec"]["obo"] = 3.0
    fronts["obo3"]["meta"]["p_sat_w"] *= 10**-0.2
    limits = {"spec": {"key": "s8_nadir", "p": 2.0}, "points": {}}
    limits["points"]["24_0"] = fronts["s8_nadir_p2_k4"]["points"][0]
    data = tmp_path / "data"
    data.mkdir()
    for n, fr in fronts.items():
        fr["points"][0]["designs"]["D3"]["shaped"]["aclr_db"] = 23.0
        (data / f"front_{n}.json").write_text(json.dumps(fr))
    (data / "limits.json").write_text(json.dumps(limits))
    out = tmp_path / "out"
    assert det.main(["--data", str(data), "--out", str(out)]) == 0
    text = (out / "DETECTION.md").read_text()
    for name in ("s8_nadir_p2_k4", "k8_vsat_p2_k4"):
        for kind in ("map", "ratio", "sigma"):
            assert (out / f"fig_det_{kind}_{name}.png").stat().st_size > 10_000
            assert f"(fig_det_{kind}_{name}.png)" in text
    for part in (
        "### Main case",
        "### Contrast case",
        "### Other cases",
        "### Saturation power",
        "### Sweep of the leakage limit",
        "mean (smallest to largest)",
        "leakage ratio 1.00 dB short",
        "No feasible stored point with a sensing record for: D2, D2c",
        "-0.30 ‡",
    ):
        assert part in text, part
    for banned in ("sense worse", "ranking reverses", "novel", "nan", "inf "):
        assert banned not in text.lower(), banned
    assert "level, not a bound" in text
    stored = json.loads((out / "detection.json").read_text())
    assert set(stored["cases"]) == set(fronts)
    # S band against Ku band: the difference of the two link budgets
    levels = [
        stored["cases"][n]["direct_level_at_0dbi_db"] for n in ("s8_nadir_p2_k4", "k8_vsat_p2_k4")
    ]
    assert levels[0] - levels[1] > 30.0


def test_levels_asked_for_by_hand_may_have_no_comparable_design(tmp_path):
    md, summary = [], {}
    det.report_detection({"s": two_designs()}, tmp_path, md, summary, sindr_levels=[20.0])
    assert "No design has a stored point" in "\n".join(md)
    assert not list(tmp_path.glob("*.png"))


def test_direct_level_is_the_link_budget_of_the_package():
    c = case(losses_db=0.0)
    payload, u = scenarios.REFERENCE["s8_nadir"][0], c.targets[0]
    r_t = link.slant_range(payload.altitude_m, link.nadir_angle(u))
    t_sys = post.S_BAND_RECEIVER.t_sys_k
    want = link.element_snr(
        payload.p_sat_w,
        np.pi * np.sqrt(1 - u @ u),
        r_t,
        payload.wavelength,
        1.0,
        t_sys,
        payload.symbol_rate_hz,
    )
    assert c.direct_level_db() == pytest.approx(10 * np.log10(want * N2), abs=1e-9)
