"""Detection tables and figures: stored points at one target, receivers, map and report text.

The records are synthetic: flat or stepped spectra with chosen illumination and coherence, so that
every expected number follows from the closed form of the detection ratio. The cells of the
generated tables are read by their row and column labels and compared with a link budget and a
detection ratio written out here, not with the functions of the script.
"""

import copy
import importlib.util
import itertools
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.optimize import brentq
from scipy.stats import rice

from satisac import link, pa, scenarios, waveform
from satisac.post import detection as post
from satisac.post import emission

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


def direction(gs_db, **eta):
    """Flat spectra over the occupied band: every overlap is 1 / WIDTH."""
    i_ch = N2 * 10.0 ** (gs_db / 10.0)
    flat = np.full(BINS, i_ch / BINS)
    refs = {
        n: {
            "eta": e,
            "xi": 1.0 / WIDTH,
            "explained": (e * flat).tolist(),
            "unexplained": ((1.0 - e) * flat).tolist(),
        }
        for n, e in (dict.fromkeys(MODELS, 0.999) | eta).items()
    }
    return {"i_ch": i_ch, "illum_total": i_ch, "spectrum": flat.tolist(), "references": refs}


def sensing(*directions):
    edges = (WIDTH * (np.arange(BINS + 1) / BINS - 0.5)).tolist()
    return {"bin_edges": edges, "n_symbols": 512, "directions": list(directions)}


def rec(sindr_db, gs_db, eta_u, eta_s=None, calibrated=None, **shaped):
    one = direction(gs_db, R1u=eta_u, R1s=eta_u if eta_s is None else eta_s)
    sh = {"min_sindr_db": sindr_db, "gs_matched": 10 ** (gs_db / 10), "aclr_db": 24.5}
    sh |= {"evm_max": 0.1, "sensing": sensing(one)}
    out = {"feasible": True, "shaped": sh | shaped}
    return out if calibrated is None else out | {"calibration": {"sindr_measured_db": calibrated}}


def bound(gs_db):
    return {"feasible": True, "gs": 10 ** (gs_db / 10) / 2, "gs_dual_bound": 10 ** (gs_db / 10)}


def front(points, key="s8_nadir", evm=None, elevations=(85.0,), **spec):
    """``points``: {target: {design: record}}; geometry of the reference scenario."""
    payload = scenarios.REFERENCE[key][0]
    us = [scenarios.cell_centre(payload, e) + np.array([0.05, -0.04]) for e in elevations]
    meta = {"n": 64, "target_u": [u.tolist() for u in us], "full_beam_snr_db": 16.5}
    meta |= {"p_sat_w": payload.p_sat_w, "symbol_rate_hz": payload.symbol_rate_hz}
    limits = {"emission": {"evm_max": evm}}
    pts = [{"gamma_db": g, "designs": d, "limits": limits} for g, d in points.items()]
    return {"spec": {"key": key, "p": 2.0} | spec, "meta": meta, "points": pts}


def three_designs(**kwargs):
    """D4 has more illumination, D3 is better explained by the user data."""
    d2, d3, d4 = (-4.5, 0.90), (-4.0, 0.98), (-2.0, 0.78)
    low = {"D1c": bound(-1.0), "D2": rec(0.02, *d2), "D3": rec(0.1, *d3), "D4": rec(-0.1, *d4)}
    d2, d3, d4 = (-6.5, 0.90), (-6.0, 0.98), (-3.0, 0.78)
    high = {"D1c": bound(-2.0), "D2": rec(4.0, *d2), "D3": rec(4.1, *d3), "D4": rec(3.95, *d4)}
    return front({0.0: low, 4.0: high}, **kwargs)


def case(fr=None, **budget):
    return det.Case("x", three_designs() if fr is None else fr, det.Budget(**budget))


def at_targets(**have):
    """Case with records of each design at the targets given for it."""
    points = {}
    for d, targets in have.items():
        for g in targets:
            points.setdefault(g, {})[d] = rec(g, -3.0, 0.9)
    return case(front(dict(sorted(points.items()))))


# ------------------------------------------------------------------ stored points at one target


def test_nothing_is_read_between_two_stored_points():
    """The share explained by the user data falls from 98 % to 20 %: no value lies in between."""
    c = case(front({g: {"D3": rec(g, -4.0, e)} for g, e in ((0.0, 0.98), (7.0, 0.2))}))
    assert c.points_at(3.5) == {} and c.stored_target(3.5) is None
    assert det.point_at(c.series["D3"], 0.04) is c.series["D3"][0]
    assert det.point_at(c.series["D3"], 0.06) is None and det.point_at([], 0.0) is None
    entry = det.evaluate_case(c, [7.0])["levels"][0]["designs"]["D3"]
    assert entry["share"]["R1u"] == pytest.approx(0.2)


def test_levels_are_targets_at_which_the_three_designs_have_a_record():
    five = (0.0, 1.0, 2.0, 3.0, 4.0)
    c = at_targets(D2=five[:-1], D3=five, D4=five[1:], D2c=(3.0,))
    assert c.targets_db == [1.0, 2.0, 3.0] and c.levels == [1.0, 2.0, 3.0]
    assert at_targets(D2=five, D3=five, D4=five).levels == [0.0, 2.0, 4.0]
    entries = det.evaluate_case(c)["levels"]  # D2c neither removes levels nor is read elsewhere
    assert ["D2c" in e["designs"] for e in entries] == [False, False, True]
    assert at_targets(D2=five, D3=five).levels == []
    assert at_targets(D2=(0.0,), D3=(0.0,), D4=(1.0,)).levels == []


def test_measured_sindr_comes_from_the_calibration_where_there_is_one():
    points = {0.0: {"D2": rec(0.4, -4, 0.9, calibrated=0.05), "D3": rec(0.05, -4, 0.9)}}
    points[0.0]["D4"] = rec(0.05, -4, 0.9, calibrated=-0.4)
    c = case(front(points))
    got = {d: (s[0]["sindr_db"], s[0]["sindr_from"]) for d, s in c.series.items()}
    assert got["D2"] == (0.05, "calibration") and got["D3"] == (0.05, "reported block")
    assert [c.series[d][0]["comparable"] for d in ("D2", "D3", "D4")] == [True, True, False]


def test_a_design_the_front_takes_from_a_higher_target_is_named_and_changes_no_value(tmp_path):
    # D4 illuminates more at 4 dB than at 0 dB; D2 and D3 fall with the target
    low = {"D1c": bound(-1.0), "D2": rec(0.0, -4.5, 0.9), "D3": rec(0.0, -4.0, 0.98)}
    high = {"D1c": bound(-2.0), "D2": rec(4.0, -6.5, 0.9), "D3": rec(4.0, -6.0, 0.98)}
    low["D4"], high["D4"] = rec(0.0, -3.5, 0.78), rec(4.0, -2.5, 0.78)
    fr = front({0.0: low, 4.0: high})
    c = case(fr)
    at_low, at_high = c.series["D4"]
    # every value stays that of the design made for the target
    assert at_low["shaped"] is low["D4"]["shaped"] and at_low["sindr_db"] == 0.0
    assert at_low["on_target"] and at_low["comparable"]
    assert (at_low["front_made_for_db"], at_high["front_made_for_db"]) == (4.0, 4.0)
    note = at_low["states"][-1]
    assert "takes at this target the D4 design made for 4.00 dB" in note
    assert "illuminates 1.00 dB more and gives the users 4.00 dB" in note
    assert "keeps the D4 design made for this target" in note and at_high["states"] == []
    assert all(q["front_made_for_db"] == q["target_db"] for d in ("D2", "D3") for q in c.series[d])
    md, summary = [], {}
    det.report_detection({"x": fr}, tmp_path, md, summary, None, None, det.Budget())
    assert "- D4, target 0.00 dB: the front of D4 in the results report takes" in "\n".join(md)
    # a gain below what is worth a remark, or a design above that misses its own target: no note
    high["D4"] = rec(4.0, -3.5 + 0.5 * det.FRONT_NOTE_DB, 0.78)
    assert case(front({0.0: low, 4.0: high})).series["D4"][0]["states"] == []
    high["D4"] = rec(3.5, -2.5, 0.78)
    quiet = case(front({0.0: low, 4.0: high})).series["D4"][0]
    assert quiet["states"] == [] and quiet["front_made_for_db"] == 0.0


def test_a_d2_design_on_the_front_of_d2c_is_named_as_one(tmp_path):
    """The front of D2c takes the D2 design of the same target; the comparison keeps D2c."""
    fr = three_designs()
    for p, own in zip(fr["points"], (-5.0, -6.8), strict=True):
        p["designs"]["D2c"] = rec(p["gamma_db"], own, 0.9)
    points = case(fr).series["D2c"]
    assert [q["front_design"] for q in points] == ["D2", "D2"]
    assert [q["front_made_for_db"] for q in points] == [0.0, 4.0]
    assert [q["front_gain_db"] for q in points] == pytest.approx([0.5, 0.3])
    assert "takes at this target the D2 design made for 0.00 dB" in points[0]["states"][-1]
    assert "gives the users 0.02 dB" in points[0]["states"][-1]
    assert "keeps the D2c design made for this target" in points[0]["states"][-1]
    # the values of D2c are its own
    entry = det.evaluate_case(case(fr), [0.0])["levels"][0]["designs"]["D2c"]
    assert entry["i_ch_db"] == pytest.approx(-5.0) and entry["front_design"] == "D2"
    # a sweep of single points is no front of the results report
    assert det.usable_points(fr, "D2c", on_front=False)[0]["states"] == []
    md, summary = [], {}
    fr["points"][1]["designs"]["D3"] = {"feasible": False}
    limits = {"spec": fr["spec"], "points": {"24_0": fr["points"][0], "24_4": fr["points"][1]}}
    det.report_detection({"s": fr}, tmp_path, md, summary, limits)
    sweep = "\n".join(md).split("### Sweep of the leakage limit")[1].split("### Scatter")[0]
    assert "front of" not in sweep
    line = (
        "No feasible design, and therefore no row: D3 at a limit of 24 dB and a target of 4.00 dB."
    )
    assert line in sweep


def test_the_map_says_where_the_front_takes_another_design(tmp_path, monkeypatch):
    """D3 leads D4 by 0.5 dB at 0 dB; the D4 design of the front, 1 dB stronger, would lead it."""
    low = {"D2": rec(0.0, -5.0, 0.9), "D3": rec(0.0, -3.0, 0.9), "D4": rec(0.0, -3.52, 0.9)}
    high = {"D2": rec(4.0, -6.5, 0.9), "D3": rec(4.0, -6.0, 0.9), "D4": rec(4.0, -2.52, 0.9)}
    titles, savefig = [], det.plt.Figure.savefig

    def keep(fig, path, **kwargs):
        titles.extend(ax.get_title() for ax in fig.axes)
        savefig(fig, path, **kwargs)

    monkeypatch.setattr(det.plt.Figure, "savefig", keep)
    md = []
    det.report_detection({"s": front({0.0: low, 4.0: high})}, tmp_path, md, {})
    text = "\n".join(md)
    rows = table_after(text, "Designs marked")
    assert set(rows) == {"0.00 ¶", "4.00"}
    (line,) = [x for x in text.splitlines() if x.startswith("¶ At the target")]
    assert (
        "The front of D4 takes there the D4 design made for 4.00 dB, which illuminates 1.00" in line
    )
    assert "D3 minus D4" in line and "-0.48 instead of +0.52 dB with a perfect reference" in line
    assert "not at equal user SINDR" in line
    marked = [t for t in titles if "¶" in t]
    assert len(marked) == 1 and "target 0.00 dB" in marked[0]
    assert "¶ front of D4 illuminates 1.00 dB more" in marked[0]
    # where no order would turn, the differences are not stated
    low["D3"] = rec(0.0, -4.0, 0.9)
    md = []
    det.report_detection({"s": front({0.0: low, 4.0: high})}, tmp_path, md, {})
    (line,) = [x for x in "\n".join(md).splitlines() if x.startswith("¶ At the target")]
    assert "minus" not in line


def test_the_seed_remark_stands_only_beside_the_designs_it_was_measured_on():
    def text(seed=20261222, name="k8_vsat_p2_k4", d4=-3.587, target=-9.563):
        records = {"D2": rec(target, -5.0, 0.9), "D3": rec(target, -3.0, 0.9)}
        fr = front({target: records | {"D4": rec(target, d4, 0.9)}}, key="k8_vsat")
        fr["run"] = {"seed": seed}
        c = det.Case(name, fr, det.Budget())
        return det._seed_text(c, det.evaluate_case(c)["levels"][0])

    assert "holds for the stored seed only (DEC-45)" in text()
    assert "0.44 and 0.29 dB less than D3 after pulse shaping, instead of 0.59 dB" in text()
    assert "93 and 55 % of the map for a receiver with only the recording" in text()
    assert text(seed=1) == text(name="other") == text(d4=-3.5) == text(target=-8.0) == ""


def test_a_design_off_its_target_is_marked_on_both_sides_and_not_ranked():
    for off, fine in ((0.14, True), (-0.14, True), (0.16, False), (-0.16, False)):
        fr = three_designs()
        fr["points"][1]["designs"]["D4"]["shaped"]["min_sindr_db"] = 4.0 + off
        c = case(fr)
        entry = det.evaluate_case(c, [4.0])["levels"][0]
        assert entry["designs"]["D4"]["comparable"] is fine
        assert ("D4" in [d for d, _ in det.ranked(entry, "perfect", 0.0)]) is fine
        assert ("D4" in det.map_values(c, 4.0, "R1u")["names"]) is fine
        assert entry["designs"]["D4"]["on_target"] is fine and entry["designs"]["D4"]["rules_met"]
        assert ("D4" in entry["ranked"]) is fine


@pytest.mark.parametrize(
    ("change", "words"),
    [
        (
            {"aclr_db": 20.0},
            r"leakage ratio 4.00 dB short \(removing it: [01]\.\d\d dB of output power\)",
        ),
        (
            {"mask_margin_db": -5.0},
            r"emission mask 5.00 dB short \(removing it: [01]\.\d\d dB [^.]*\)",
        ),
        ({"evm_max": 0.19}, r"error-vector magnitude 19.0 % \(rule 17.5 %\)"),
        ({"mask_margin_db": None}, "emission mask not measured"),
        ({"aclr_db": float("nan")}, "leakage ratio not measured"),
    ],
)
def test_a_design_that_misses_an_emission_rule_is_marked_and_not_ranked(tmp_path, change, words):
    fr = three_designs(evm=0.175)
    assert det.map_values(case(fr), 4.0, "R1u")["names"] == ["D2", "D3", "D4"]
    fr["points"][1]["designs"]["D4"]["shaped"] |= change
    c = case(fr)
    assert det.map_values(c, 4.0, "R1u")["names"] == ["D2", "D3"]
    md, summary = [], {}
    det.report_detection({"s": fr}, tmp_path, md, summary)
    text = "\n".join(md)
    line = rf"- D4 §, target 4.00 dB: the stored point has {words}\. It is shown and not ranked\."
    assert re.search(line, text)
    low, high = summary["detection"]["cases"]["s"]["levels"]
    assert low["ranked"] == ["D2", "D3", "D4"] and high["ranked"] == ["D2", "D3"]
    row = high["designs"]["D4"]
    assert (row["on_target"], row["rules_met"], row["comparable"]) == (True, False, False)
    maps = summary["detection"]["cases"]["s"]["maps"]
    assert "D4" in maps["0.00"]["data"]["shares"] and "D4" not in maps["4.00"]["data"]["shares"]
    table = table_after(text, "**Detection ratio [dB] at the user SINDR target 4.00 dB")
    row = table["perfect reference (R3, matched bound)"]
    assert "D4 §" in row and "D4" not in row["Order (lead of the first, margin needed)"]
    assert "D4 §" in table_after(text, "Stored points at the user SINDR target 4.00 dB")


def test_a_design_short_by_less_than_two_designs_must_differ_stays_ranked(tmp_path):
    fr = three_designs()
    fr["points"][1]["designs"]["D4"]["shaped"]["aclr_db"] = 23.5
    fr["points"][1]["designs"]["D2"]["shaped"]["min_sindr_db"] = 4.5
    md, summary = [], {}
    det.report_detection({"s": fr}, tmp_path, md, summary)
    text, stored = "\n".join(md), summary["detection"]["cases"]["s"]
    row = stored["levels"][1]["designs"]["D4"]
    assert (row["rules_met"], row["rules_rank"], row["comparable"]) == (False, True, True)
    assert row["shortfall_db"] == {"aclr": 0.5} and 0 < row["shortfall_cost_db"] < 0.5
    cost = f"{row['shortfall_cost_db']:.2f} dB of output power"
    remark = "- D4 †, target 4.00 dB: the stored point has leakage ratio 0.50 dB short"
    assert f"{remark} (removing it: {cost})." in text
    # marks in the first column of the reading table
    table = table_after(text, "Stored points at the user SINDR target 4.00 dB")
    assert set(table) == {"D2 ‡", "D3", "D4 †"}
    assert (
        stored["levels"][1]["ranked"] == ["D3", "D4"]
        and "D4" in stored["maps"]["4.00"]["data"]["shares"]
    )
    # the numbers of the case are those the other report prints from the same function
    readings = summary["detection"]["emission_readings"]["s"]
    assert readings == det.rep.emission_readings(fr)
    assert (readings["points"], readings["short"], readings["largest_shortfall_db"]) == (6, 1, 0.5)
    assert readings["largest_cost_db"] == row["shortfall_cost_db"]
    lines = []
    det.rep.write_emission_readings({"s": readings}, lines)
    assert "\n".join(lines) in text and "- `s`: 1 of 6 stored designs read short" in text


def test_detail_tables_are_at_a_target_with_an_order(tmp_path):
    """Three targets, one ranked design at the middle one: the tables are not taken there."""
    points = {g: {d: rec(g, -3.0, 0.9) for d in ("D2", "D3", "D4")} for g in (0.0, 3.0, 6.0)}
    for d in ("D2", "D4"):
        points[3.0][d]["shaped"]["min_sindr_db"] = 4.0
    md = []
    det.report_detection({"s": front(points)}, tmp_path, md, {})
    named = re.findall(
        r"\*\*Detection ratio \[dB\] at the user SINDR target ([\d.]+) dB", "\n".join(md)
    )
    assert len(named) == 1 and named[0] in ("0.00", "6.00")


def test_note_on_a_missing_neighbour_stands_only_where_there_is_an_order(tmp_path):
    note = "no other stored target to take the slope"
    fr = front({0.0: {d: rec(0.0, -3.0, 0.9) for d in ("D2", "D3", "D4")}})
    md = []
    det.report_detection({"s": fr, "t": fr}, tmp_path, md, {})
    main, other = "\n".join(md).split("### Other cases")
    assert main.count(note) == 1 and other.count(note) == 1
    assert re.search(rf"\(`t`\): D2, D3, D4: {note}", other)
    for d in ("D2", "D4"):
        fr["points"][0]["designs"][d]["shaped"]["min_sindr_db"] = 1.0
    md = []
    det.report_detection({"s": fr, "t": fr}, tmp_path, md, {})
    assert note not in "\n".join(md)


def test_limits_of_the_front_hold_for_points_without_their_own():
    fr = three_designs(evm=0.175)
    for p in fr["points"]:
        fr["limits"] = p.pop("limits")
    fr["points"][1]["designs"]["D4"]["shaped"]["evm_max"] = 0.3
    assert [q["rules_met"] for q in case(fr).series["D4"]] == [True, False]


def test_states_of_the_calibration_are_named(tmp_path):
    fr = three_designs()
    d = fr["points"][1]["designs"]
    d["D3"]["taken"] = "D2"
    d["D4"] |= {"amplitude_factor": 0.975, "converged": False}
    fr["points"][0]["designs"]["D4"] |= {"amplitude_factor": 1.0, "converged": True}
    fr["points"][0]["designs"]["D3"]["taken"] = "D3"
    md = []
    det.report_detection({"s": fr}, tmp_path, md, {})
    lines = [x for x in "\n".join(md).splitlines() if x.startswith("- D")]
    assert len(lines) == 2
    assert lines[0] == "- D3, target 4.00 dB: D3 is the D2 design of the same target."
    assert "target 4.00 dB: D4 is at 0.975 times the amplitude" in lines[1]
    assert "the block solver of D4 missed its own aim or limit" in lines[1]


def test_no_order_and_no_map_with_fewer_than_two_ranked_designs(tmp_path):
    fr = three_designs()
    for d in ("D2", "D4"):
        fr["points"][1]["designs"][d]["shaped"]["min_sindr_db"] = 5.0
    md, summary = [], {}
    det.report_detection({"s": fr, "t": fr}, tmp_path, md, summary)
    text = "\n".join(md)
    plain = "At the target 4.00 dB only D3 is ranked: there is no order and no map for it."
    assert text.count(plain) == 1
    result = summary["detection"]["cases"]["s"]
    assert list(result["maps"]) == ["0.00"]  # the other level keeps its map
    (row,) = [v for k, v in table_after(text, "Designs that miss their").items() if "(`t`)" in k]
    assert row["perfect reference (R3, matched bound)"] == "only D3 ranked, no order"
    # one ranked design at every level: values without a map
    for d in ("D2", "D4"):
        fr["points"][0]["designs"][d]["shaped"]["min_sindr_db"] = 1.0
    md, out = [], tmp_path / "one"
    out.mkdir()
    det.report_detection({"s": fr}, out, md, summary)
    text = "\n".join(md)
    assert text.count("only D3 is ranked: there is no order and no map") == 2
    assert "maps" not in summary["detection"]["cases"]["s"] and "first with a perfect" not in text
    assert sorted(p.name for p in out.glob("*.png")) == [
        "fig_det_ratio_s.png",
        "fig_det_sigma_s.png",
    ]
    orders = {
        r["Order (lead of the first, margin needed)"]
        for r in table_after(text, "**Detection ratio [dB] at").values()
    }
    assert orders == {"only D3 ranked, no order"}


def test_figures_leave_out_designs_that_are_not_ranked(tmp_path, monkeypatch):
    fr = three_designs()
    fr["points"][1]["designs"]["D4"]["shaped"]["mask_margin_db"] = -5.0
    seen = {}
    monkeypatch.setattr(
        det.plt.Figure,
        "savefig",
        lambda fig, path: seen.update(
            {path.name: [{x.get_label()[:2] for x in ax.get_lines()} for ax in fig.axes]}
        ),
    )
    c = case(fr)
    entry = det.evaluate_case(c)["levels"][1]
    det.ratio_figure(c, entry, tmp_path / "ratio")
    det.cross_section_figure(c, entry, tmp_path / "sigma")
    assert len(seen["ratio"]) == 4 and len(seen["sigma"]) == 1
    for labels in seen["ratio"] + seen["sigma"]:
        assert labels & {"D2", "D3", "D4"} == {"D2", "D3"}


# ------------------------------------------------------------------ told apart


def test_needed_margin_is_the_sindr_difference_times_the_steeper_slope():
    need = det.needed_margin([0.0, 0.3, 0.1], [2.0, 7.0, 1.0])
    want = [[0.5, 2.1, 0.5], [2.1, 0.5, 1.4], [0.5, 1.4, 0.5]]
    assert need == pytest.approx(np.array(want))
    grid = det.needed_margin([0.0, 0.3], np.array([[2.0, 0.0], [1.0, 9.0]]))
    assert grid.shape == (2, 2, 2) and grid[0, 1] == pytest.approx([0.6, 2.7])


def steep_front():
    """The share of D3 explained by the user data falls with the SINDR; D4 does not change."""
    eta, points = {0.0: 0.98, 1.0: 0.90, 3.0: 0.85}, {}
    for g, e in eta.items():
        points[g] = {"D2": rec(g + 0.1, -9.0, 0.5), "D3": rec(g + 0.1, -4.0, e)}
        points[g]["D4"] = rec(g - 0.1, -4.0, 0.85)
    return front(points), eta


def test_orders_and_map_use_the_local_slope_of_the_stored_points():
    fr, eta = steep_front()
    c = case(fr)
    i_ch = N2 * 10**-0.4
    y = {g: closed_form(c, i_ch, e, 1 - e, 10.0) for g, e in eta.items()}
    y4 = closed_form(c, i_ch, 0.85, 0.15, 10.0)
    entry = det.evaluate_case(c, [1.0])["levels"][0]
    slope = max(abs(y[1.0] - y[0.0]) / 1.0, abs(y[3.0] - y[1.0]) / 2.0)  # targets 1 and 2 dB away
    cell = entry["designs"]["D3"]["receivers"]["data/none"]["10"]
    assert cell["slope_db_per_db"] == pytest.approx(slope, abs=1e-3) and slope > 5.0
    lead, need = y[1.0] - y4, 0.2 * slope
    assert 0.5 < lead < 2.0
    # 0.2 dB of SINDR between D3 and D4: the lead is above 0.5 dB and is told apart only if it
    # exceeds the slope times this difference
    assert det.order_of(entry, "data/none", 10.0) == (
        f"D3 {'>' if lead >= need else '='} D4 > D2 ({lead:.1f} dB, needs {need:.1f} dB)"
    )
    m = det.map_values(c, 1.0, "R1u")
    col = list(det.MAP_G_D).index(10.0)
    i, j = m["names"].index("D3"), m["names"].index("D4")
    assert m["need_none"][i, j, col] == pytest.approx(need, abs=1e-3)
    assert m["need"][j, i, 0, col] == pytest.approx(need, abs=0.05)  # hardly any recording
    # the same measured SINDR: 0.5 dB, whatever the slope
    for p in fr["points"]:
        p["designs"]["D4"]["shaped"]["min_sindr_db"] += 0.2
    entry = det.evaluate_case(case(fr), [1.0])["levels"][0]
    want = f"D3 > D4 > D2 ({lead:.1f} dB, needs 0.5 dB)"
    assert det.order_of(entry, "data/none", 10.0) == want


def test_a_lead_smaller_than_the_slope_margin_is_not_ranked_anywhere(tmp_path, monkeypatch):
    fr, _ = steep_front()
    # D3 falls by more than 20 dB to the next target: 0.2 dB of SINDR is worth more than its lead
    flat = sensing(direction(-4.0, R1u=0.05, R1s=0.05))
    fr["points"][2]["designs"]["D3"]["shaped"]["sensing"] = flat
    fr["points"][0]["designs"]["D3"]["shaped"]["sensing"] = sensing(
        direction(-4.0, R1u=0.9999, R1s=0.9999)
    )
    c = case(fr)
    entry = det.evaluate_case(c, [1.0])["levels"][0]
    assert det.order_of(entry, "data/none", 10.0).startswith("D3 = D4 > D2 (")
    m = det.map_values(c, 1.0, "R1u")
    lead, margin, clear = det.leader(m["none"], m["need_none"])
    col = list(det.MAP_G_D).index(10.0)
    assert m["names"][lead[col]] == "D3" and margin[col] > det.TIE_DB and not clear[col]
    assert det.restoring_gain(m, "D4", 10.0) == "none needed"
    # the picture: grey at this gain, in the map (weak recording) and in the strip below it
    fr["points"][1]["designs"]["D2"]["shaped"]["mask_margin_db"] = -8.0
    c, figures = case(fr), []
    monkeypatch.setattr(det.plt.Figure, "savefig", lambda fig, path: figures.append(fig))
    det.map_figure(c, det.evaluate_case(c, [1.0]), tmp_path / "map.png")
    ax = figures[0].axes[0]
    grid, strip = (image.get_array() for image in ax.images[:2])
    grey = pytest.approx(det.colors.to_rgb(det.UNDECIDED))
    assert grid.shape[:2] == m["grid"].shape[1:] and strip.shape[0] == 1
    assert grid[0, col].tolist() == grey and strip[0, col].tolist() == grey
    assert ax.get_title().endswith("not ranked: D2 §")


def test_slope_without_and_with_a_usable_neighbour():
    points = {g: {"D3": rec(s, -4.0, e)} for g, s, e in ((0.0, 0.0, 0.9), (0.2, 0.1, 0.5))}
    c = case(front(points))
    first = c.series["D3"][0]
    assert c.slope("D3", first, RX["data/none"], 0.0) is None  # 0.1 dB apart says nothing
    points[2.0] = {"D3": rec(2.0, -4.0, 0.5)}
    c = case(front(points))
    i_ch = N2 * 10**-0.4
    want = closed_form(c, i_ch, 0.9, 0.1, 0.0) - closed_form(c, i_ch, 0.5, 0.5, 0.0)
    got = c.slope("D3", c.series["D3"][0], RX["data/none"], 0.0)
    assert got == pytest.approx(want / 2.0, abs=1e-3)
    # on the lower side of the last point the nearest one counts, not the lowest: no change of share
    assert c.slope("D3", c.series["D3"][2], RX["data/none"], 0.0) == pytest.approx(0.0, abs=1e-9)


def test_ranked_designs_without_a_neighbour_are_named(tmp_path):
    fr = three_designs()
    fr["points"] = fr["points"][1:]
    md = []
    det.report_detection({"s": fr}, tmp_path, md, {})
    assert "- D2, D3, D4: no other stored target to take the slope" in "\n".join(md)
    md = []
    det.report_detection({"s": three_designs()}, tmp_path, md, {})
    assert "no other stored target" not in "\n".join(md)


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
    assert c.ratio_db(point, RX["mixed/data/10"], g_d) == pytest.approx(mixed, abs=1e-3)
    best = max(alone, recorded, mixed)
    assert c.ratio_db(point, RX["data/10"], g_d) == pytest.approx(best, abs=1e-3)


def test_grids_give_the_values_of_the_tables():
    c = case()
    m = det.map_values(c, 4.0, "R1u")
    row, col = list(det.MAP_G_REF).index(0.0), list(det.MAP_G_D).index(10.0)
    result = det.evaluate_case(c, [4.0])["levels"][0]["designs"]
    for i, d in enumerate(m["names"]):
        cells = result[d]["receivers"]
        assert m["grid"][i, row, col] == pytest.approx(cells["data/0"]["10"]["ratio_db"], abs=1e-9)
        assert m["none"][i, col] == pytest.approx(cells["data/none"]["10"]["ratio_db"], abs=1e-9)


def test_loss_probability_and_cross_section_belong_together():
    c = case()
    row = det.evaluate_case(c, [4.0])["levels"][0]["designs"]["D4"]["receivers"]
    need = 10 * np.log10(post.required_gamma(det.PD, det.PFA))
    for cells in row.values():
        for v in cells.values():
            assert v["loss_db"] == pytest.approx(row["perfect"]["0"]["ratio_db"] - v["ratio_db"])
            # the ratio is proportional to the cross section at these echo levels
            want = c.budget.rcs_dbsm + need - v["ratio_db"]
            assert v["cross_section_dbsm"] == pytest.approx(want, abs=2e-3)
    assert det.probabilities(need)[0] == pytest.approx(det.PD, abs=1e-9)
    assert det.probabilities(-60.0) == pytest.approx((det.PFA, det.PFA), rel=1e-3)


def test_clutter_raises_the_cross_section_and_removes_the_level(tmp_path):
    """Clutter of 9 times the direct path acts like 10 dB more gain towards the satellite."""
    point, need = case().series["D4"][0], post.required_gamma(det.PD, det.PFA)
    c = case(chi=9.0)
    for key in ("data/none", "data/0", "recording/10"):
        want = -12.81 + 10 * np.log10(need) - case().ratio_db(point, RX[key], 10.0)
        assert c.cross_section_dbsm(point, RX[key], 0.0) == pytest.approx(want, abs=2e-3)
    # the formula of the second-order level has no clutter
    keys = det.evaluate_case(c, [4.0])["levels"][0]["designs"]["D4"]["receivers"]
    assert keys and not any(k.startswith("level") for k in keys)
    md = []
    det.report_detection({"s": three_designs()}, tmp_path, md, {}, budget=det.Budget(chi=9.0))
    assert "| second-order level" not in "\n".join(md)


def test_losses_move_the_map_and_clutter_acts_like_gain():
    """The two statements of the introduction."""
    point = case().series["D4"][0]
    free, lossy = case(losses_db=0.0), case(losses_db=5.0)
    a = free.ratio_db(point, RX["data/0"], 0.0, 2.0)
    b = lossy.ratio_db(point, RX["data/0"], 5.0, 7.0)
    assert a - b == pytest.approx(5.0, abs=1e-3)  # the echo itself is 5 dB weaker
    clutter = case(chi=9.0).ratio_db(point, RX["data/0"], 0.0)
    assert clutter == pytest.approx(case().ratio_db(point, RX["data/0"], 10.0), abs=1e-9)


def test_bound_is_the_dual_value_of_the_same_stored_target():
    c = case()
    scale = 10 * np.log10(c.unit[0].a_e * c.budget.t_int_s * N2)
    assert c.bound_db(0.0) == pytest.approx(-1.0 + scale)
    assert c.bound_db(4.0) == pytest.approx(-2.0 + scale)
    assert c.bound_db(2.0) is None and c.bound_db(4.1) is None


# ------------------------------------------------------------------ map


def test_leader_margin_and_shares():
    names = ["D3", "D4"]
    grid = np.array([[[3.0, 1.0, 1.0]], [[1.0, 1.2, 4.0]]])
    lead, margin, clear = det.leader(grid)
    assert lead.tolist() == [[0, 1, 1]] and margin == pytest.approx(np.array([[2.0, 0.2, 3.0]]))
    assert clear.tolist() == [[True, False, True]]
    need = np.full((2, 2, 1, 3), 0.5)
    shares = det.map_summary({"names": names, "grid": grid, "need": need})
    assert shares == pytest.approx({"D3": 1 / 3, "D4": 1 / 3, "not told apart": 1 / 3})
    need[0, 1, 0, 0] = need[1, 0, 0, 0] = 2.1
    shares = det.map_summary({"names": names, "grid": grid, "need": need})
    assert shares == pytest.approx({"D3": 0.0, "D4": 1 / 3, "not told apart": 2 / 3})
    # the third design is further behind, but harder to tell apart
    values, need = np.array([5.0, 4.0, 3.5]), np.full((3, 3), 0.5)
    need[0, 2] = need[2, 0] = 2.0
    assert det.leader(values[:, None], need[..., None])[2].tolist() == [False]


def test_restoring_gain_is_the_first_gain_without_a_later_deficit():
    n_ref, n_d = len(det.MAP_G_REF), len(det.MAP_G_D)
    other = np.zeros((n_ref, n_d))
    d4 = np.where(det.MAP_G_REF[:, None] < 3.0, -1.0, 0.0) * np.ones((1, n_d))
    m = {"names": ["D3", "D4"], "grid": np.array([other, d4]), "none": np.zeros((2, n_d))}
    m |= {"need": np.full((2, 2, n_ref, n_d), 0.5), "need_none": np.full((2, 2, n_d), 0.5)}
    assert det.restoring_gain(m, "D4", 0.0) == 3.0
    assert det.restoring_gain(m, "D3", 0.0) == "none needed"
    m["none"] = np.array([np.zeros(n_d), np.full(n_d, 2.0)])
    assert det.restoring_gain(m, "D3", 0.0) == det.MAP_G_REF[0]
    m["grid"] = np.array([other, d4 - 1.0])
    assert det.restoring_gain(m, "D4", 0.0) is None
    m["need"][:] = m["need_none"][:] = 2.5  # nothing is told apart any more
    assert det.restoring_gain(m, "D4", 0.0) == "none needed"


def test_with_a_good_recording_the_map_gives_the_order_of_the_perfect_reference():
    c = case()
    m = det.map_values(c, 0.0, "R1u")
    lead, *_ = det.leader(m["grid"])
    assert m["names"][lead[-1, 0]] == "D4"
    # strong direct path, no recording: the design the user data explain better
    lead, *_ = det.leader(m["none"])
    assert m["names"][lead[-1]] == "D3"
    gain = det.restoring_gain(m, "D4", 10.0)
    assert det.MAP_G_REF[0] < gain < det.MAP_G_REF[-1]


def test_order_text_does_not_rank_small_differences():
    order = [("D4", 5.0), ("D2", 3.0), ("D3", 2.8)]
    assert det.order_text(order) == "D4 > D2 = D3 (2.0 dB, needs 0.5 dB)"
    assert det.order_text(order[:1]) == "only D4 ranked, no order"
    assert det.order_text([]) == "no design ranked, no order"
    # D4 is told apart from D2 but not from D3: no ">" that would claim it
    need = np.full((3, 3), 0.5)
    need[0, 2] = need[2, 0] = 2.4
    assert det.order_text(order, need) == "D4 = D2 = D3 (2.2 dB over D3, needs 2.4 dB)"
    # a wider margin between two later designs is printed too
    need = np.full((3, 3), 0.5)
    need[1, 2] = need[2, 1] = 1.9
    order[2] = ("D3", 1.9)
    want = "D4 > D2 = D3 (2.0 dB, needs 0.5 dB; D2 over D3 1.1 dB, needs 1.9 dB)"
    assert det.order_text(order, need) == want


def test_numbers_that_decide_are_not_rounded_away():
    """A lead at the margin and a miss at the tolerance are printed so that they can be read."""
    assert det.order_text([("D4", 0.51), ("D3", 0.0)]) == "D4 > D3 (0.51 dB, needs 0.50 dB)"
    assert det.order_text([("D4", 0.49), ("D3", 0.0)]) == "D4 = D3 (0.49 dB, needs 0.50 dB)"
    assert det.order_text([("D4", 0.6), ("D3", 0.0)]) == "D4 > D3 (0.6 dB, needs 0.5 dB)"
    miss = det._miss_text(0.1439, -0.0110)
    assert miss == "measures 0.144 dB, 0.155 dB above the target of -0.011 dB"
    assert det._miss_text(2.5, 3.0) == "measures 2.50 dB, 0.50 dB below the target of 3.00 dB"


def test_margins_name_the_steepest_slope_and_the_close_leads():
    """Flat spectra and a perfect reference: the ratio changes like the illumination."""
    low = {"D2": rec(0.0, -5.0, 0.9), "D3": rec(0.0, -3.0, 0.9), "D4": rec(0.0, -2.48, 0.9)}
    high = {"D2": rec(2.0, -13.0, 0.9), "D3": rec(2.0, -4.0, 0.9), "D4": rec(2.0, -3.0, 0.9)}
    cases = {"x": case(front({0.0: low, 2.0: high}))}
    md = []
    out = det._margins(cases, {"x": det.evaluate_case(cases["x"])}, md)
    steepest = out["steepest_slopes"]["perfect"]
    assert steepest["db_per_db"] == pytest.approx(4.0, abs=1e-6)
    assert (steepest["design"], steepest["targets_db"]) == ("D2", [0.0, 2.0])
    assert out["largest_slope_margin_db"] == 0.0  # equal measured SINDR
    (first,) = [c for c in out["close"] if c["receiver"] == "perfect"]
    assert first["designs"] == ["D4", "D3"] and first["lead_db"] == pytest.approx(0.52)
    text = "\n".join(md)
    assert "4.0 dB per dB with a perfect reference (D2, `x`, between the targets 0.00 and" in text
    assert "`x`, target 0.00 dB: " in text and "D4 over D3 0.52 dB" in text


def test_readings_short_on_one_side_and_cases_without_a_rule_are_named(tmp_path):
    fr, free = three_designs(), three_designs(aclr=None)
    for p in fr["points"]:
        p["designs"]["D4"]["shaped"]["aclr_db"] = 23.7 - 0.01 * p["gamma_db"]
    md = []
    det.report_detection({"s": fr, "free": free}, tmp_path, md, {})
    text = "\n".join(md)
    assert "neither the leakage ratio nor the mask is a rule there: `free`." in text
    assert "D4 in `s`, leakage ratio: 2 designs, short by 0.30 to 0.34 dB (test signal" in text
    assert "describe neither D3 nor D4" in text
    fr["points"][0]["designs"]["D4"]["shaped"]["aclr_db"] = 24.1
    md = []
    det.report_detection({"s": fr}, tmp_path, md, {})
    assert "Shortfalls on one side" not in "\n".join(md)


def test_one_sided_mask_readings_count_the_d4_designs_at_the_cap():
    """Designs below the cap have margin by their drive; the draws of DEC-45 belong to one case."""

    def text(name, seed=20261222, factor=0.9):
        points = {g: {"D4": rec(g, -2.0, 0.9, mask_margin_db=m)} for g, m in margins.items()}
        points[0.0]["D4"]["amplitude_factor"] = factor
        c, md = case(front(points) | {"run": {"seed": seed}}), []
        # shortfalls smaller than the lowest margin of the test signal are on one side as well
        band = {"mask": (-0.26, -0.04, 0.08)}
        for p in c.series["D4"]:
            p["shortfall_db"] = {"mask": max(0.0, -margins[p["target_db"]])}
        det._reading_notes({name: c}, {name: {"designs": {"D4": {"band": band}}}}, md)
        return "\n".join(md)

    margins = {0.0: 7.0, 4.0: -0.11, 6.0: -0.35}
    main = text("k8_vsat_p2_k4")
    assert "D4 in `k8_vsat_p2_k4`, emission mask: 2 designs, short by 0.11 to 0.35 dB" in main
    assert "-0.22 to +0.16 dB" in main
    for other in (text("k8_vsat_p3_k4"), text("k8_vsat_p2_k4", seed=1)):
        assert "2 designs, short by" in other and "+0.16 dB" not in other
    assert "Shortfalls on one side" not in text("k8_vsat_p2_k4", factor=1.0)


def test_blocks_of_one_design_name_their_case_and_a_missed_target():
    def shaped(sindr, gs):
        return rec(sindr, gs, 0.9)["shaped"]

    one = {"symbol_rate": {"gs": 0.4}, "shaped": shaped(-0.7, -4.0)}
    entry = front({}) | {"gamma_db": -3.0, "pulse_shaped": {"D2": one}}
    entry["d2_reference"] = {"output": {"gs": 0.4, "shaped": shaped(-0.6, -3.8)}}
    pooled = [{"shaped": shaped(-2.95, gs)} for gs in (-2.0, -2.3)]
    entry["constant_envelope"] = {"pooled": pooled}
    blocks = det.block_ratios({"-3": entry}, det.Budget())
    assert np.ptp(blocks[0]["ratio_db"]["perfect"]) == pytest.approx(0.2)
    md = []
    det._scatter({}, blocks, md)
    rows = table_after("\n".join(md), "different sets of symbols")
    (d2, d4) = rows["8 × 8, nadir cell, Rapp s = 2, K = 4"]
    assert d2["Design"] == "D2 ‡" and d4["Design"] == "D4"
    assert d2["SINDR target [dB]"] == d4["SINDR target [dB]"] == "-3.00"
    # the text states the largest spread of the sets, and the seeds only for the runs of DEC-45
    others = [blocks[0] | {"target_db": 3.0}, blocks[0] | {"design": "D3"}]
    text = det._spread_text({}, [*others, *blocks])
    most = max(np.ptp(v) for v in blocks[0]["ratio_db"].values())
    far = max(np.ptp(v) for v in blocks[0]["ratio_10dbi_db"].values())
    assert f"design moves by up to {most:.2f} dB at 0 dBi and {far:.2f} dB at 10 dBi" in text
    assert most > 0.19
    most = max(np.ptp(blocks[1]["ratio_db"][k]) for k in ("perfect", "data/0"))
    assert (
        f"D4 design by up to {most:.2f} dB at 0 dBi with a perfect reference" in text
        and most > 0.29
    )
    # with the band, the case and the targets of the sets
    places = "8 × 8, nadir cell, Rapp s = 2, K = 4, user SINDR targets -3 and 3 dB; "
    assert f"(S band, {places}no other case or target has such sets)" in text
    ku = [b | {"case": "Ku band, 100 MHz"} for b in (blocks[1], blocks[1] | {"design": "D3"})]
    assert "(Ku band, 100 MHz, user SINDR target -3 dB; " in det._spread_text({}, ku)
    assert "seed" not in text
    runs = dict.fromkeys(det.SEED_SPREAD_CASES)
    for name in runs:
        fr = three_designs()
        fr["run"] = {"seed": 20261222}
        runs[name] = case(fr)
    text = det._spread_text(runs, [])
    assert "0.34 dB (S band) and 0.39 dB (Ku band)" in text
    assert "the stored seed gave the lowest values of those run" in text
    assert "for the other cases the spread is not known" in text
    points = json.loads((ROOT / "results/c3/alphabet/alphabet.json").read_text())["points"]
    high = []  # the range at the targets above 0 dB, from the stored check
    for p in points:
        if p["target_db"] > 0:
            own = [e["numbers"] for e in p["d4"] if e["symbols"] == "gaussian"][:3]
            values = [e["gs_shaped_db"] for e in own]
            high.append(max(values) - min(values))
    high = sorted(high)
    span = f"D4 made for one target range over {high[0]:.2f} to {high[-1]:.2f} dB (three seeds"
    assert span in text and f"elsewhere at most {high[-2]:.2f} dB)" in text
    assert "At their compared targets above 0 dB" in text
    assert "and at -2.79 and -0.29 dB in S band over 0.17 to 0.19 dB; for the other cases" in text


def test_tied_leaders_and_the_share_on_which_a_design_is_behind(tmp_path):
    """D2 and D3 are the same design, D4 is 6 dB behind: grey everywhere, and D4 is behind."""
    points = {}
    for g in (0.0, 3.0):
        points[g] = {d: rec(g, -2.0, 0.9) for d in ("D2", "D3")} | {"D4": rec(g, -8.0, 0.9)}
    md, summary = [], {}
    det.report_detection({"s": front(points)}, tmp_path, md, summary)
    m = summary["detection"]["cases"]["s"]["maps"]["3.00"]["recording"]
    assert m["first_with_perfect_reference"] == ["D2", "D3"]
    assert m["shares"]["not told apart"] == 1.0 and m["behind"] == {"D2": 0.0, "D3": 0.0, "D4": 1.0}
    (row, *_) = table_after("\n".join(md), "Designs marked")["3.00"]
    assert row["first with a perfect reference"] == "D2 = D3"
    assert row["D4 behind [% of map]"] != "0" and row["D4 first [% of map]"] == "0"


# ------------------------------------------------------------------ remarks and stored cases


def test_remarks_name_the_rules_a_measured_signal_misses():
    def remarks(change, calibrated=0.0):
        fr = three_designs(evm=0.175)
        r = fr["points"][0]["designs"]["D3"]
        r["shaped"] |= change
        if calibrated != 0.0:
            r["evm"] = {"calibration_measured": calibrated}
        return case(fr).series["D3"][0]["remarks"]

    text = "; ".join(remarks({"aclr_db": 23.6, "evm_max": 0.19, "mask_margin_db": -0.5}))
    for part in ("ratio 0.40 dB short", "mask 0.50 dB short", "19.0 % (rule 17.5 %)"):
        assert part in text
    # nothing is allowed below the leakage limit, and 0.3 dB for the scatter of a reported block
    assert "0.01 dB short" in remarks({"aclr_db": 23.99, "evm_max": 0.18})[0]
    assert remarks({"aclr_db": 24.0, "evm_max": 0.18}) == []
    assert len(remarks({"evm_max": 0.183})) == 1  # 0.39 dB as an amplitude ratio
    # the calibration measurement decides, not the short reported block, and without a tolerance
    assert "19.0 %" in remarks({"evm_max": 0.17}, 0.19)[0]
    assert len(remarks({}, 0.1751)) == 1
    assert remarks({"evm_max": 0.19}, 0.174) == []
    assert "19.0 %" in remarks({"evm_max": 0.19}, None)[0]  # an old record, or no value
    assert remarks({"evm_max": 0.19}, float("nan")) == ["error-vector magnitude not measured"]


def test_a_search_without_validation_is_a_remark_and_no_missed_rule():
    fr = three_designs()
    fr["points"][0]["designs"]["D2"]["validated"] = False
    point = case(fr).series["D2"][0]
    assert point["remarks"] == ["not validated by the search"]
    assert point["rules_met"] and point["comparable"]


def test_a_front_of_another_scenario_is_left_out():
    old = three_designs()
    old["meta"]["p_sat_w"] *= 1.5
    plain = three_designs()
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


# ------------------------------------------------------------------ the generated report


def tables(text):
    """Tables of a report: (text above, {first cell of the row: {column label: cell}})."""
    found, above, lines = [], "", text.splitlines()
    for i, line in enumerate(lines):
        if not line.startswith("|"):
            above = line or above
        elif not lines[i - 1].startswith("|"):
            head, _, *rows = itertools.takewhile(lambda x: x.startswith("|"), lines[i:])
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in (head, *rows)]
            table = {}
            for r in cells[1:]:
                table.setdefault(r[0], []).append(dict(zip(cells[0], r, strict=True)))
            found.append((above, table))
    return found


def table_after(text, words):
    """Rows {first cell: {column: cell}} of the only table with ``words`` in the line above it."""
    (found,) = [t for above, t in tables(text) if words in above]
    return {k: v[0] if len(v) == 1 else v for k, v in found.items()}


# receivers as the specification lists them (Section 10): gain, noise figure, antenna temperature
ECHO_RECEIVER = {"s8_nadir": (24.3, 3.0, 290.0), "k8_vsat": (34.3, 2.5, 150.0)}
GAINS = {"0 dBi": 0.0, "10 dBi": 10.0, "like the echo antenna": "own"}
# row label: ways (correlate with, cancel with), gain of the reference antenna
ROWS = {"perfect reference (R3, matched bound)": ([("R3", "R3")], None)}
for _text, _ref in (("user data", "R1u"), ("all streams", "R1s")):
    ROWS[f"{_text}, no reference antenna"] = ([(_ref, _ref)], None)
    for _gain, _g in GAINS.items():
        _ways = [(_ref, _ref), (_ref, "R3n"), ("R3n", "R3n")]
        ROWS[f"{_text}, reference antenna {_gain}"] = (_ways, _g)
        _label = f"mixed: recording cancels, {_text} correlate, reference antenna {_gain}"
        ROWS[_label] = ([(_ref, "R3n")], _g)
for _gain, _g in GAINS.items():
    ROWS[f"recording only, reference antenna {_gain}"] = ([("R3n", "R3n")], _g)
    ROWS[f"second-order level, user data, reference antenna {_gain}"] = ("level", _g)
ROWS["second-order level, user data, no reference antenna"] = ("level", None)
for _label, _ref in (
    ("amplifier inputs (R1x)", "R1x"),
    ("amplifier model, exact (R2)", "R2"),
    ("amplifier model, wrong smoothness", "R2a_0.0dB"),
    ("amplifier model, wrong smoothness, drive 0.5 dB off", "R2a_0.5dB"),
    ("amplifier model, wrong smoothness, drive 1 dB off", "R2a_1.0dB"),
):
    ROWS[_label] = ([(_ref, _ref)], None)

ELEVATIONS = (85.0, 60.0)
# (in-channel illumination in dB, share explained by each reference) per sensing direction
WEAK = {"R1x": 0.97, "R2": 0.999, "R2a_0.0dB": 0.99, "R2a_0.5dB": 0.95, "R2a_1.0dB": 0.88}
TRUTH = {
    "D2": [(-6.0, WEAK | {"R1u": 0.60, "R1s": 0.96}), (-3.0, WEAK | {"R1u": 0.40, "R1s": 0.98})],
    "D3": [(-5.0, WEAK | {"R1u": 0.97, "R1s": 0.99}), (-1.0, WEAK | {"R1u": 0.90, "R1s": 0.94})],
    "D4": [(-2.0, WEAK | {"R1u": 0.75, "R1s": 0.80}), (0.5, WEAK | {"R1u": 0.55, "R1s": 0.65})],
}
TARGETS = (0.0, 3.0, 6.0)
MIDDLE = "at the user SINDR target 3.00 dB"


def db(x):
    return 10.0 * np.log10(x)


def by_hand(key, u, r_r=1000.0):
    """Echo over the noise density (12.81 dB below 1 m^2) and direct path per symbol at 0 dBi."""
    payload, (gain, nf, t_ant) = scenarios.REFERENCE[key][0], ECHO_RECEIVER[key]
    lam, u2 = link.C_LIGHT / payload.carrier_hz, float(np.dot(u, u))
    r_o = link.R_EARTH + payload.altitude_m
    r_t = r_o * np.sqrt(1.0 - u2) - np.sqrt(link.R_EARTH**2 - r_o**2 * u2)
    noise = 1.380649e-23 * (t_ant + 290.0 * (10 ** (nf / 10) - 1.0)) * 10**0.5  # 5 dB losses
    flux = payload.p_sat_w * np.pi * np.sqrt(1.0 - u2) / (4 * np.pi * r_t**2)
    a_d = flux * lam**2 / (4 * np.pi) / noise / payload.symbol_rate_hz
    a_e = flux * 10**-1.281 / (4 * np.pi * r_r**2)
    return a_e * 10 ** (gain / 10) * lam**2 / (4 * np.pi) / noise, a_d, r_t


def ratio_by_hand(key, design, label, g_d, r_r=1000.0, t_int=0.1, g_ref=None):
    """Detection ratio (dB): the best way in each design, the weakest direction counts."""
    ways, gain = ROWS[label]
    g_ref = gain if g_ref is None else g_ref
    g_ref = ECHO_RECEIVER[key][0] if g_ref == "own" else g_ref
    payload = scenarios.REFERENCE[key][0]
    per_way = {}
    for elevation, (gs, eta) in zip(ELEVATIONS, TRUTH[design], strict=True):
        u = scenarios.cell_centre(payload, elevation) + np.array([0.05, -0.04])
        a_e, a_d, _ = by_hand(key, u, r_r)
        i_ch = N2 * 10 ** (gs / 10)
        rho_r = 0.0 if g_ref is None else a_d * 10 ** (g_ref / 10) * i_ch / WIDTH
        rho_d = a_d * 10 ** (g_d / 10) * i_ch / WIDTH
        if ways == "level":
            r0, r1 = (1 - eta["R1u"]) * rho_r, (1 - eta["R1u"]) * rho_d
            g = eta["R1u"] + (1 - eta["R1u"]) * (r0 + r1) / (1 + r0 + r1)
            per_way.setdefault("level", []).append(
                a_e * t_int * i_ch * g * (1 + r0) / (1 + r0 + r1)
            )
            continue
        share = eta | {"R3": 1.0, "R3n": rho_r / (1 + rho_r)}
        for p, c in ways:
            value = a_e * t_int * i_ch * share[p] / (1 + rho_d * (1 - share[c]))
            per_way.setdefault((p, c), []).append(value)
    return db(max(min(v) for v in per_way.values()))


def steady_probability(ratio_db):
    return rice.sf(np.sqrt(-2 * np.log(1e-6)), np.sqrt(2 * 10 ** (ratio_db / 10)))


NEED_DB = brentq(lambda g: steady_probability(g) - 0.9, 0.0, 20.0)


def truth_front(key="s8_nadir", **kwargs):
    points = {}
    for g in TARGETS:
        designs = {"D1c": bound(1.0 - g / 10)}
        for d, directions in TRUTH.items():
            designs[d] = rec(g + 0.03, 0.0, 0.5)
            # at the other targets the user data explain less: tables of the wrong level fail
            shift = (g - 3.0) / 100
            designs[d]["shaped"]["sensing"] = sensing(
                *(
                    direction(gs - g / 2 + 1.5, **{n: e - shift for n, e in eta.items()})
                    for gs, eta in directions
                )
            )
        points[g] = designs
    return front(points, key=key, elevations=ELEVATIONS, **kwargs)


KEYS = {"s8_nadir": "Main case", "k8_vsat": "Contrast case"}


@pytest.fixture(scope="module")
def full_report(tmp_path_factory):
    """Text of the two full cases, S and Ku band, and the axes of their figures by file name."""
    out, axes = tmp_path_factory.mktemp("full"), {}
    fronts = {f"{k}_p2_k4": truth_front(k) for k in KEYS}
    save = det.plt.Figure.savefig

    def keep(fig, path, **kwargs):
        save(fig, path, **kwargs)
        axes[Path(path).name] = fig.axes

    md, summary = [], {}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(det.plt.Figure, "savefig", keep)
        det.report_detection(fronts, out, md, summary)
    parts = "\n".join(md).split("\n### ")
    text = {k: next(p for p in parts if p.startswith(title)) for k, title in KEYS.items()}
    return text, axes, summary["detection"]


@pytest.mark.parametrize("key", KEYS)
def test_table_cells_against_the_closed_form(full_report, key):
    """Every cell of the loss, cross-section and probability tables, by row and column label."""
    text = full_report[0][key]
    loss = table_after(text, f"Loss against the matched bound [dB] {MIDDLE}")
    sigma = table_after(text, f"Smallest detectable cross section [dBsm] {MIDDLE}")
    pd = table_after(text, f"Detection ratio [dB] {MIDDLE}, 0 dBi towards the satellite")
    assert set(loss) == set(sigma) == set(ROWS)
    assert set(pd) == {r for r in ROWS if not r.startswith("second-order")}
    first = "perfect reference (R3, matched bound)"
    for label in ROWS:
        assert set(loss[label]) == {"Receiver"} | {
            f"{d}, {g} dBi" for d in TRUTH for g in (-10, 0, 10)
        }
        for d in TRUTH:
            for g in (-10, 0, 10):
                ratio = ratio_by_hand(key, d, label, g)
                want = ratio_by_hand(key, d, first, 0.0) - ratio
                assert float(loss[label][f"{d}, {g} dBi"]) == pytest.approx(want, abs=0.06), label
                want = -12.81 + NEED_DB - ratio
                assert float(sigma[label][f"{d}, {g} dBi"]) == pytest.approx(want, abs=0.06), label
            if label in pd:
                ratio = ratio_by_hand(key, d, label, 0.0)
                cell = [float(x) for x in re.findall(r"-?\d+\.\d+", pd[label][d])]
                swerling = 1e-6 ** (1 / (1 + 10 ** (ratio / 10)))
                assert cell[0] == pytest.approx(ratio, abs=0.06), (label, d)
                assert cell[1:] == pytest.approx([steady_probability(ratio), swerling], abs=0.006)


@pytest.mark.parametrize("key", KEYS)
def test_echo_budget_table_against_the_closed_form(full_report, key):
    text, payload = full_report[0][key], scenarios.REFERENCE[key][0]
    table = table_after(text, f"Echo budget: smallest cross section [dBsm] {MIDDLE}")
    r_t = max(
        by_hand(key, scenarios.cell_centre(payload, e) + np.array([0.05, -0.04]))[2]
        for e in ELEVATIONS
    )
    lam = link.C_LIGHT / payload.carrier_hz
    v2 = 3.986004418e14 / (link.R_EARTH + payload.altitude_m)
    starred = set()
    for t in (0.01, 0.1, 1.0):
        rows = table.get(f"{t * 1e3:g} ms", []), table.get(f"{t * 1e3:g} ms *", [])
        rows = [r if isinstance(r, list) else [r] for r in rows]
        assert sorted(r["Distance"] for r in rows[0] + rows[1]) == [
            "0.5 km",
            "1 km",
            "10 km",
            "5 km",
        ]
        for star, group in enumerate(rows):
            for row in group:
                r_r = 1e3 * float(row["Distance"].split()[0])
                walk = link.C_LIGHT / (payload.occupied_hz * 400.0)
                doppler = (v2 * r_r / (r_t**2 * lam)) ** -0.5
                assert (t > min(walk, doppler)) == bool(star)
                starred.add(bool(star))
                for label, name in (
                    ("perfect reference (R3, matched bound)", "perfect reference"),
                    ("user data, reference antenna 0 dBi",) * 2,
                ):
                    for d in TRUTH:
                        want = -12.81 + NEED_DB - ratio_by_hand(key, d, label, 0.0, r_r, t)
                        assert float(row[f"{name}, {d}"]) == pytest.approx(want, abs=0.06)
    # in Ku band 10 ms already exceed the 7.6 ms of range walk over 98.3 MHz
    assert starred == ({True, False} if key == "s8_nadir" else {True})


@pytest.mark.parametrize("key", KEYS)
def test_sentences_of_a_full_case(full_report, key):
    text, payload = full_report[0][key], scenarios.REFERENCE[key][0]
    us = [scenarios.cell_centre(payload, e) + np.array([0.05, -0.04]) for e in ELEVATIONS]
    links = [by_hand(key, u) for u in us]
    level = db(max(a_d for _, a_d, _ in links) * N2)
    assert f"{level:.1f} dB per symbol at 0 dBi, losses included" in text
    assert f"has {ECHO_RECEIVER[key][0]:g} dBi towards the target" in text
    rate = link.C_LIGHT / (payload.occupied_hz * 0.1)
    assert f"allows a path rate of at most {rate:.0f} m/s" in text
    # Doppler-rate limits of the footnote: the largest slant range, 10 km to 0.5 km of distance
    lam, r_t = link.C_LIGHT / payload.carrier_hz, max(r for *_, r in links)
    v2 = 3.986004418e14 / (link.R_EARTH + payload.altitude_m)
    slow, fast = (1e3 * (v2 * r_r / (r_t**2 * lam)) ** -0.5 for r_r in (500.0, 10000.0))
    assert f"{fast:.0f} to {slow:.0f} ms from the residual Doppler rate" in text
    if key == "k8_vsat":  # weaker in Ku band, by the difference of the two link budgets
        s_band = scenarios.REFERENCE["s8_nadir"][0]
        us = [scenarios.cell_centre(s_band, e) + np.array([0.05, -0.04]) for e in ELEVATIONS]
        weaker = db(max(by_hand("s8_nadir", u)[1] for u in us) * N2) - level
        assert weaker > 0
        assert f"direct path of the Ku-band case is {weaker:.0f} dB weaker relative" in text
    d1c = db(max(a_e for a_e, _, _ in links) * 0.1 * N2) + 0.7
    assert f"bound D1c on the illumination at this target gives {d1c:.1f} dB" in text
    read = table_after(text, "Stored points at the user SINDR target 3.00 dB")
    for d, directions in TRUTH.items():
        row = read[d]
        assert row["Measured SINDR [dB]"] == "3.03" and row["Measured on"] == "reported block"
        assert float(row["In-channel illumination [dB]"]) == min(gs for gs, _ in directions)
        for name, ref in (
            ("user data", "R1u"),
            ("all streams", "R1s"),
            ("amplifier inputs", "R1x"),
        ):
            want = 100 * min(eta[ref] for _, eta in directions)
            assert float(row[f"Share explained by {name} [%]"]) == pytest.approx(want, abs=0.06)


@pytest.mark.parametrize("key", KEYS)
def test_cross_section_figure_shows_the_table(full_report, key):
    ax = full_report[1][f"fig_det_sigma_{key}_p2_k4.png"][0]
    labels = {t.get_text(): y for t, y in zip(ax.get_yticklabels(), ax.get_yticks(), strict=True)}
    assert set(labels) == set(ROWS)
    curves = {c.get_label()[:2]: c for c in ax.get_lines() if c.get_label()[:2] in TRUTH}
    assert set(curves) == set(TRUTH)
    for d, curve in curves.items():
        for label, y in labels.items():
            i = int(np.argmin(np.abs(curve.get_ydata() - y)))
            assert abs(curve.get_ydata()[i] - y) < 0.3
            want = -12.81 + NEED_DB - ratio_by_hand(key, d, label, 0.0)
            assert curve.get_xdata()[i] == pytest.approx(want, abs=0.01), (d, label)


def test_ratio_figure_shows_the_closed_form_and_names_the_bound(full_report):
    axes = full_report[1]["fig_det_ratio_s8_nadir_p2_k4.png"]
    labels = (
        "perfect reference (R3, matched bound)",
        "user data, no reference antenna",
        "user data, reference antenna 0 dBi",
        "recording only, reference antenna 0 dBi",
    )
    for ax, label in zip(axes, labels, strict=True):
        title = ax.get_title().replace("\n", " ")
        assert title == label.replace(" (R3, matched bound)", "")
        for d in TRUTH:
            (curve,) = [c for c in ax.get_lines() if c.get_label().startswith(d)]
            for g in (-20.0, 10.0, 30.0):
                y = curve.get_ydata()[int(np.argmin(np.abs(curve.get_xdata() - g)))]
                assert y == pytest.approx(ratio_by_hand("s8_nadir", d, label, g), abs=0.01)
    names = [t.get_text() for t in axes[1].get_legend().get_texts()]
    assert [n.split()[0] for n in names] == ["D2", "D3", "D4", "D1c"]


@pytest.mark.parametrize("key", KEYS)
def test_map_is_drawn_the_right_way_up(full_report, key):
    """The cell of the drawn image at a gain pair has the colour of the design that leads there.

    Read from the image the axes hold (array, extent, origin), not from rendered pixels: names
    and lines drawn over the map, and the machine that renders it, play no part.
    """
    axes = full_report[1][f"fig_det_map_{key}_p2_k4.png"]
    ax = axes[1]  # user data, target 3 dB
    labels = [t.get_text() for t in axes[0].get_yticklabels()]  # shared by the row
    ticks = dict(zip(ax.get_yticks(), labels, strict=True))
    assert {y: t for y, t in ticks.items() if t != "none"} == {
        y: f"{y:g}" for y in (-20, -10, 0, 10, 20, 30)
    }
    # the map is the taller of the two images of the axes; the other is the strip below it
    image = max(ax.images, key=lambda im: abs(im.get_extent()[3] - im.get_extent()[2]))
    cells = np.asarray(image.get_array(), dtype=float)[..., :3]
    left, right, bottom, top = image.get_extent()
    n_rows, n_cols = cells.shape[:2]
    known, seen = "user data, reference antenna 0 dBi", set()
    for g_ref in (-18.0, -7.0, 13.0, 27.0, 34.0):
        for g_d in (-17.0, -5.0, 5.0, 17.0, 27.0):
            values = {d: ratio_by_hand(key, d, known, g_d, g_ref=g_ref) for d in TRUTH}
            order = sorted(values, key=values.get, reverse=True)
            if values[order[0]] - values[order[1]] < 0.7:
                continue
            col = int((g_d - left) / (right - left) * n_cols)
            row = int((g_ref - bottom) / (top - bottom) * n_rows)
            if image.origin == "upper":  # row 0 of the array is then at the top of the extent
                row = n_rows - 1 - row
            hue = cells[row, col]
            assert np.ptp(hue) > 0.1, (g_d, g_ref)  # a design colour, not the grey of a tie
            hue = (hue - hue.max()) / np.ptp(hue)  # the tints change the strength only

            def distance(d, hue=hue):
                c = np.array(det.colors.to_rgb(det.rep.STYLE[d]["color"]))
                return np.abs((c - c.max()) / np.ptp(c) - hue).max()

            assert min(TRUTH, key=distance) == order[0], (g_d, g_ref)
            seen.add((order[0], g_ref > 0))
    assert len({d for d, _ in seen}) > 1, "the map of the test needs two leading designs"


def test_marks_and_remarks_reach_every_table(tmp_path):
    """D4 measures 0.5 dB low at the middle target; D3 leaks at the same point; D2c is second."""
    fronts = {n: truth_front(spacing_bw=s) for n, s in (("s8_nadir_p2_k4", 1.0), ("other", 1.0))}
    fronts["other"]["spec"]["target_offset_bw"] = [0.5, 0.5]
    fronts["obo3"] = truth_front(spacing_bw=1.0, obo=3.0)
    fronts["obo3"]["meta"]["p_sat_w"] *= 10**-0.2
    for fr in fronts.values():
        designs = fr["points"][1]["designs"]
        designs["D4"]["shaped"]["min_sindr_db"] = 2.5
        designs["D3"]["shaped"]["aclr_db"] = 20.0
        designs["D2c"] = rec(3.03, -9.0, 0.5)
        designs["D2c"]["shaped"]["sensing"] = sensing(*[direction(-9.0, R1u=0.5, R1s=0.5)] * 2)
    md, summary = [], {}
    limits = {
        "spec": fronts["s8_nadir_p2_k4"]["spec"],
        "points": {"24_3": fronts["other"]["points"][1]},
    }
    det.report_detection(fronts, tmp_path, md, summary, limits)
    text = "\n".join(md)
    signal = emission.Signal(pa.Rapp(2.0), waveform.EmissionLimit(24.0), "gaussian")
    cost = emission.cost_db(signal, "aclr", 4.0)
    assert cost > det.TIE_DB
    marked = "D4 ‡: measures 2.50 dB, 0.50 dB below the target of 3.00 dB"
    main, others = text.split("### Other cases")
    others, saturation = others.split("### Saturation power")
    saturation, sweep = saturation.split("### Sweep of the leakage limit")
    sweep, scatter = sweep.split("### Scatter")
    leak = f"leakage ratio 4.00 dB short (removing it: {cost:.2f} dB of output power)"
    for part in (main, others, saturation, scatter):
        assert (
            marked in part
            and f"D3 §, target 3.00 dB: the stored point has {leak}. It is shown" in part
        )
    assert "- 8 × 8, nadir cell, Rapp s = 2, K = 4 (`other`): D4 ‡" in others
    for words in ("Loss against", "Smallest detectable", "Echo budget", "Detection ratio [dB] at"):
        header = next(iter(table_after(main, f"**{words}").values()))
        header = header[0] if isinstance(header, list) else header
        assert any("D4 ‡" in h for h in header) and not any("D3 ‡" in h for h in header)
        assert any("D3 §" in h for h in header)
    detection = summary["detection"]
    assert detection["cases"]["s8_nadir_p2_k4"]["echo_budget"]["not_ranked"] == ["D3", "D4"]
    order = table_after(main, "**Detection ratio [dB] at")["perfect reference (R3, matched bound)"]
    lead = ratio_by_hand("s8_nadir", "D2", "perfect reference (R3, matched bound)", 0.0)
    order = order["Order (lead of the first, margin needed)"]
    assert order.startswith("D2 > D2c (") and order.endswith(", needs 0.5 dB)") and lead > 0
    rows = table_after(saturation, "Smallest cross section")
    first = "perfect reference (R3, matched bound)"
    cells = [float(rows[o][f"{first}, D2"]) for o in ("3 dB", "5 dB")]
    assert cells[0] - cells[1] == pytest.approx(2.0, abs=0.11)  # 2 dB less saturation power
    assert rows["3 dB"][f"{first}, D4"].endswith("‡")
    ((_, sweep_rows),) = tables(sweep)
    by_design = {r["Design"]: r for r in sweep_rows["24"]}
    assert by_design["D4"]["Measured SINDR [dB]"] == "2.50 ‡"
    assert by_design["D3"]["Remarks"] == leak and by_design["D2"]["Remarks"] == "–"
    assert by_design["D3"]["Measured SINDR [dB]"] == "3.03 §"
    for d in TRUTH:
        want = ratio_by_hand("s8_nadir", d, "user data, no reference antenna", 0.0)
        assert float(by_design[d]["user data, no reference antenna"]) == pytest.approx(
            want, abs=0.06
        )
    assert "| D4 ‡ |" in scatter and "| D3 § |" in scatter and "| D2 |" in scatter
    assert detection["scatter"]["layouts"][0]["not_ranked"]["D4"] == ["s8_nadir_p2_k4", "other"]


def test_other_cases_and_scatter_against_the_closed_form(tmp_path):
    """Three layouts with different illumination: every value is that of its own run."""
    shifts = {"s8_nadir_p2_k4": 0.0, "second": -1.0, "third": -5.0}
    fronts = {}
    for i, (name, shift) in enumerate(shifts.items()):
        fronts[name] = truth_front(target_offset_bw=[0.1 * i, 0.0])
        for p in fronts[name]["points"]:
            for d, directions in TRUTH.items():
                own = [direction(gs + shift, **eta) for gs, eta in directions]
                p["designs"][d]["shaped"]["sensing"] = sensing(*own)
    md = []
    det.report_detection(fronts, tmp_path, md, {})
    others, scatter = "\n".join(md).split("### Other cases")[1].split("### Scatter")
    first = "perfect reference (R3, matched bound)"
    best = {d: ratio_by_hand("s8_nadir", d, first, 0.0) for d in TRUTH}
    rows = table_after(others, "Designs that miss their")
    assert set(rows) == {
        f"8 × 8, nadir cell, Rapp s = 2, K = 4 (`{n}`) (without D2c)" for n in ("second", "third")
    }
    for label, row in rows.items():
        shift = shifts[re.search(r"`(.*)`", label)[1]]
        order, value = row[first].rsplit("; ", 1)
        assert order.startswith("D4 > D3 > D2 (")
        want = -12.81 + NEED_DB - best["D4"] - shift  # the first design, not another one
        assert float(value.split()[0]) == pytest.approx(want, abs=0.06)
    (rows,) = table_after(scatter, "Detection ratio [dB] over layouts").values()
    assert {r["Design"]: r["Runs"] for r in rows} == dict.fromkeys(TRUTH, "3")
    for r in rows:
        got = [float(x) for x in re.findall(r"-?\d+\.\d+", r[first])]
        mean = best[r["Design"]] - 2.0
        want = [mean, best[r["Design"]] - 5.0, best[r["Design"]]]
        assert got == pytest.approx(want, abs=0.06)


def test_orders_of_other_cases_use_the_slope_margin(tmp_path):
    fr, _ = steep_front()
    for p in fr["points"]:  # 0.28 dB of measured SINDR between D3 and D4
        p["designs"]["D3"]["shaped"]["min_sindr_db"] = p["gamma_db"] + 0.14
        p["designs"]["D4"]["shaped"]["min_sindr_db"] = p["gamma_db"] - 0.14
    md = []
    det.report_detection({"s": three_designs(), "t": fr}, tmp_path, md, {})
    (row,) = table_after("\n".join(md), "Designs that miss their").values()
    c, i_ch = case(fr), N2 * 10**-0.4
    y = {e: closed_form(c, i_ch, e, 1 - e, 0.0) for e in (0.98, 0.90, 0.85)}
    slope = max(y[0.98] - y[0.90], (y[0.90] - y[0.85]) / 2.0)
    assert 0.28 * slope > 0.6
    assert f"needs {0.28 * slope:.1f} dB" in row["user data, no reference antenna"]


def test_cases_without_a_common_target():
    """Saturation power and layouts: no value is moved to another target, and the text says so."""
    fronts = {"s8_nadir_p2_k4": three_designs(), "obo3": three_designs(obo=3.0)}
    fronts["obo3"]["meta"]["p_sat_w"] *= 10**-0.2
    fronts["shifted"] = three_designs(target_offset_bw=[0.5, 0.5])
    for name in ("obo3", "shifted"):
        for p in fronts[name]["points"]:
            p["gamma_db"] -= 0.5
    cases = {n: det.Case(n, fr, det.Budget()) for n, fr in fronts.items()}
    md = []
    out = det._sensitivity({n: cases[n] for n in ("s8_nadir_p2_k4", "obo3")}, md)
    assert not out["same_target"] and "not a comparison at equal user quality" in "\n".join(md)
    assert [c["target_db"] for c in out["cases"].values()] == [3.5, 4.0]
    md, cases["obo3"].targets_db = [], []
    assert det._sensitivity({n: cases[n] for n in ("s8_nadir_p2_k4", "obo3")}, md) is None
    assert "no target with D2, D3 and D4 together in `obo3`" in "\n".join(md)
    md = []
    out = det._scatter({n: cases[n] for n in ("s8_nadir_p2_k4", "shifted")}, [], md)
    text = "\n".join(md)
    assert out["layouts"] == [] and out["layouts_without_common_target"] == [
        ["s8_nadir_p2_k4", "shifted"]
    ]
    assert "share no stored target" in text and "one layout and one seed" not in text
    md = []
    det._scatter({"s8_nadir_p2_k4": cases["s8_nadir_p2_k4"]}, [], md)
    assert "one layout and one seed per case" in "\n".join(md)


def test_d2c_does_not_remove_the_other_designs(tmp_path):
    fr = truth_front()
    fr["points"][2]["designs"]["D2c"] = d2c = rec(6.05, -4.0, 0.9)
    d2c["shaped"]["sensing"]["directions"] *= 2
    md, summary = [], {}
    det.report_detection({"s8_nadir_p2_k4": fr}, tmp_path, md, summary)
    text = "\n".join(md)
    assert [
        "D2c" in e["designs"] for e in summary["detection"]["cases"]["s8_nadir_p2_k4"]["levels"]
    ] == [False, False, True]
    assert text.count("No feasible record at this target: D2c.") == 2
    assert table_after(text, "SINDR target 6.00 dB")["D2c"]["Measured SINDR [dB]"] == "6.05"
    assert (tmp_path / "fig_det_map_s8_nadir_p2_k4.png").exists()


def test_a_case_without_a_target_of_all_three_designs_says_why(tmp_path):
    fr = three_designs()
    fr["points"][0]["designs"]["D4"] = {"feasible": False}
    fr["points"][1]["designs"]["D2"] = {"feasible": False}
    md, summary = [], {}
    det.report_detection({"s": fr, "t": fr}, tmp_path, md, summary)
    text = "\n".join(md)
    assert text.count("D2 1, D3 2, D4 1 of 2") == 2  # full case and short table
    assert not list(tmp_path.glob("*.png"))


def test_whole_report(tmp_path):
    """Files, sections and wording of a run over every kind of input."""
    fronts = {
        "s8_nadir_p2_k4": three_designs(),
        "other_layout": three_designs(target_offset_bw=[0.5, 0.5]),
        "obo3": three_designs(),
        "k8_vsat_p2_k4": three_designs(key="k8_vsat"),
    }
    fronts["obo3"]["spec"]["obo"] = 3.0
    fronts["obo3"]["meta"]["p_sat_w"] *= 10**-0.2
    limits = {"spec": {"key": "s8_nadir", "p": 2.0}, "points": {}}
    limits["points"]["24_0"] = fronts["s8_nadir_p2_k4"]["points"][0]
    data = tmp_path / "data"
    data.mkdir()
    for n, fr in fronts.items():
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
        "No feasible stored point with a sensing record for: D2c",
        "No value is read between two operating points",
        "Illumination, shares and detection values are always those of the reported block",
    ):
        assert part in text, part
    for banned in ("sense worse", "ranking reverses", "novel", "nan", "inf ", "interpolat"):
        assert banned not in text.lower(), banned
    assert "level, not a bound" in text
    stored = json.loads((out / "detection.json").read_text())
    assert set(stored["cases"]) == set(fronts)
    # S band against Ku band: the difference of the two link budgets
    levels = [
        stored["cases"][n]["direct_level_at_0dbi_db"] for n in ("s8_nadir_p2_k4", "k8_vsat_p2_k4")
    ]
    assert levels[0] - levels[1] > 30.0


def test_targets_asked_for_by_hand_are_stored_ones(tmp_path):
    md, summary = [], {}
    det.report_detection({"s": three_designs()}, tmp_path, md, summary, sindr_levels=[2.0, 4.04])
    text = "\n".join(md)
    assert "No stored target within 0.05 dB of 2 dB. Stored targets: 0.00, 4.00 dB." in text
    assert [e["target_db"] for e in summary["detection"]["cases"]["s"]["levels"]] == [4.0]
    fr = three_designs()
    for r in fr["points"][0]["designs"].values():
        r.get("shaped", {})["min_sindr_db"] = 1.0
    md, out = [], tmp_path / "none"
    out.mkdir()
    det.report_detection({"s": fr}, out, md, summary, sindr_levels=[0.0])
    text = "\n".join(md)
    assert "nothing is compared" in text and "D2 ‡: measures 1.00 dB" in text
    assert set(table_after(text, "SINDR target 0.00 dB")) == {"D2 ‡", "D3 ‡", "D4 ‡"}
    assert not list(out.glob("*.png"))


def test_the_strip_names_every_part_and_the_names_keep_off_the_circles():
    fig, ax = det.plt.subplots()
    n = len(det.MAP_G_D)
    lead = np.where(np.arange(n) < 95, 0, 1)
    margin = np.where((np.arange(n) >= 60) & (np.arange(n) < 65), 0.1, 3.0)
    det._strip(ax, ["D3", "D4"], lead, margin, margin >= 0.5)
    texts = [t.get_text() for t in ax.texts]
    assert texts == ["D3", "=", "D3", "D4"]
    ax.clear()
    # numbers at the places where the margin passes 1, 2 and 4 dB inside the part of a design
    margin = np.where(np.arange(n) < 30, 0.7, np.where(np.arange(n) < 60, 1.5, 5.0))
    det._strip(ax, ["D3"], np.zeros(n, int), margin, np.arange(n) >= 20)
    ticks = {t.get_text(): t.get_position()[0] for t in ax.texts}
    assert ticks["1"] == det.MAP_G_D[30] - 0.25 and ticks["4"] == det.MAP_G_D[60] - 0.25
    assert set(ticks) == {"1", "4", "D3", "not told\napart"}
    ax.clear()
    shape = (len(det.MAP_G_REF), n)
    circles = [(5.0, 8.0)]  # the middle of the map
    placed = det._name_regions(ax, ["D4"], np.zeros(shape, int), np.ones(shape, bool), circles)
    (name,) = ax.texts
    x, y = name.get_position()
    assert abs(x - 5.0) > 4.0 or abs(y - 8.0) > 3.0
    assert placed == [(x, y)]
    ax.clear()  # the grey area has a name of two lines, which needs more room
    det._name_regions(ax, ["D4"], np.zeros(shape, int), np.zeros(shape, bool), circles)
    (name,) = ax.texts
    x, y = name.get_position()
    assert name.get_text() == "not told\napart" and (abs(x - 5.0) > 5.5 or abs(y - 8.0) > 4.5)
    ax.clear()
    # the name in the strip stands beside the number of a tick in the middle of the part
    margin = np.where(np.arange(n) < n // 2, 0.7, 1.5)
    det._strip(ax, ["D3"], np.zeros(n, int), margin, np.ones(n, bool))
    at = {t.get_text(): t.get_position()[0] for t in ax.texts}
    assert abs(at["D3"] - at["1"]) >= 3.0
    ax.clear()
    # a line of equal margin through a circle and a name: its number stands beside both
    margin = np.broadcast_to(1.0 + (det.MAP_G_REF[:, None] - 8.0) / 60.0, shape)
    det._margin_lines(ax, margin, [(5.0, 8.0), (-12.0, 8.0)])
    (number,) = ax.texts
    x, y = number.get_position()
    assert number.get_text() == "1 dB" and y == pytest.approx(8.0)
    assert abs(x - 5.0) > 6.0 and abs(x + 12.0) > 6.0
    det.plt.close(fig)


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


# --------------------------------------------------------------------------- user symbols


ALPHABET_JSON = ROOT / "results/c3/alphabet/alphabet.json"
KINDS = ("gaussian", "qpsk", "qpsk, best")
GAIN_KEYS = {"0 dBi": "data_0", "10 dBi": "data_10"}


def pair(kind, seed, lead, more=0.0, ranked=True):
    """Row of alphabet.json: D3 minus D4 with user data only, and D4 minus D3 in illumination."""
    leads = {"data_0": lead, "data_10": lead + 1.0, "data_ref0": lead - 1.0, "perfect": -more}
    gains = {"gs_matched_db": more}
    return {
        "pair": kind,
        "seed": seed,
        "lead_db": leads,
        "more_db": gains,
        "ranked": dict.fromkeys((*leads, *gains), ranked),
    }


def alphabet(leads, against="D3"):
    """Content of alphabet.json. ``leads``: {(case, target): {kind: D3 minus D4 by seed}}."""
    points = []
    for (name, target), kinds in leads.items():
        d4 = [
            {"symbols": k, "seed": 1, "numbers": {"share_data": share}}
            for k, share in (("gaussian", 0.85), ("qpsk", 0.98))
        ]
        pairs = [pair(k, i, v) for k, values in kinds.items() for i, v in enumerate(values)]
        points.append({"case": name, "target_db": target, "d4": d4, "pairs": pairs})
    data = {"tie_db": 0.5, "d4_symbol_scatter_db": 0.3, "against": against, "points": points}
    return json.loads(json.dumps(data))


SAME = {"gaussian": [3.0, 2.0], "qpsk": [-1.0, -2.0], "qpsk, best": [-0.9, -0.7]}


@pytest.fixture(scope="module")
def stored_check():
    check = det.SymbolCheck.load(ALPHABET_JSON)
    if check is None:
        pytest.skip("no stored check with QPSK symbols")
    return check, json.loads(ALPHABET_JSON.read_text())


def of_json(data, name, target, kind, key, group="lead_db"):
    """Values of one pair by seed, read from the file without the class of the script."""
    (point,) = [
        p for p in data["points"] if p["case"] == name and f"{p['target_db']:.2f}" == target
    ]
    return [r[group][key] for r in point["pairs"] if r["pair"] == kind]


def numbers(text):
    return [float(x) for x in re.findall(r"(?<![\w.])[+-]?\d+\.\d+", text)]


def named_targets(data, name, words):
    """The targets (as printed) that a phrase of the report names, with its own count checked."""
    every = sorted(p["target_db"] for p in data["points"] if p["case"] == name)
    every = [f"{t:.2f}" for t in every]
    said = re.findall(r"-?\d+\.\d+", words)
    if m := re.search(r"(all|the) (\d+) (?:compared )?targets (from|but) ", words):
        if m[3] == "but":
            found = [t for t in every if t not in said]
            assert int(m[2]) == len(every) and set(said) < set(every)
        else:
            found = every[every.index(said[0]) : every.index(said[1]) + 1]
            assert int(m[2]) == len(found) and (m[1] == "all") == (found == every)
        return found
    return said


@pytest.mark.parametrize(
    "some, words",
    [
        ([1, 2, 3, 4, 5, 6, 7, 8, 9], "all 9 compared targets from 1.00 to 9.00"),
        ([4, 5, 6, 7], "the 4 targets from 4.00 to 7.00"),
        ([1, 2, 3, 5, 6, 7, 8, 9], "all 9 compared targets but 4.00"),
        ([1, 2, 3, 6, 7, 8, 9], "all 9 compared targets but 4.00 and 5.00"),
        ([1, 3, 5, 7], "1.00, 3.00, 5.00 and 7.00"),
        ([4, 5, 6], "4.00, 5.00 and 6.00"),
        ([2], "2.00"),
    ],
)
def test_many_targets_are_named_by_their_range(some, words):
    assert det.targets_text(some, range(1, 10)) == words


def test_the_table_of_the_user_symbols_gives_the_values_of_the_check(stored_check):
    check, data = stored_check
    text = "\n".join(det._symbol_text(check, {}))
    rows = table_after(text, "D3 minus D4 in detection ratio [dB] for a receiver with the user")
    rows = [r for group in rows.values() for r in group]
    assert len(rows) == len(data["points"])
    columns = ("Gaussian symbols", "QPSK, D3 as stored", "QPSK, best variant of D3")
    for row in rows:
        at = row["Case"].strip("`"), row["SINDR target [dB]"]
        for gain, key in GAIN_KEYS.items():
            for column, kind in zip(columns, KINDS, strict=True):
                v = of_json(data, *at, kind, key)
                said = numbers(row[f"{gain}, {column}"])
                assert said == pytest.approx([min(v), max(v)], abs=0.0051)
    assert "results/c3/alphabet/ALPHABET.md" in text and "DEC-48, DEC-53" in text
    assert "`docs/c3/QUESTIONS.md`" in text and "open question" not in text


def test_the_targets_without_a_comparison_and_the_later_search_are_named(stored_check):
    check, data = stored_check
    lines = "\n".join(det._symbol_text(check, {})).splitlines()
    (line,) = [x for x in lines if x.startswith("Not compared: ")]
    out, d4, d3 = re.match(
        r"Not compared: (.*), where the stored front has no D3\. With QPSK symbols D4 has a design "
        r"for every seed at (.*)\. With QPSK symbols D3 calibrated for QPSK has one at (.*)\.$",
        line,
    ).groups()

    def places(text):
        return {
            (name, t)
            for part, name in re.findall(r"([^`]*) dB of `(\w+)`", text)
            for t in re.findall(r"-?\d+\.\d+", part)
        }

    left = {(x["case"], f"{x['target_db']:.2f}"): x for x in data["left_out"]}
    assert places(out) == set(left) and len(left) == 3 and d4 == "each of them"
    assert all(x["d4"]["qpsk"] == x["seeds"] and not x["stored"]["D3"] for x in left.values())
    assert places(d3) == {at for at, x in left.items() if x["again"]["D3"]} != set(left)
    # every target of the plan is compared or left out
    plan = sum(len(v) for v in data["plan"]["targets_db"].values())
    assert plan == len(data["points"]) + len(left)
    (line,) = [x for x in lines if "extended after a first look" in x]
    target, name, new, old = re.match(
        r"At (\S+) dB of `(\w+)` .* D3 minus D4 is (\S+ to \S+) dB instead of (\S+ to \S+) dB", line
    ).groups()
    for said, kind in ((new, "qpsk, best"), (old, "qpsk, calibrated again")):
        v = of_json(data, name, target, kind, "data_0")
        assert numbers(said) == pytest.approx([min(v), max(v)], abs=0.0051)
    bare = {k: v for k, v in data.items() if k != "left_out"}
    bare["points"] = [p for p in data["points"] if p["case"] != name]
    text = "\n".join(det._symbol_text(det.SymbolCheck(bare), {}))
    assert "Not compared" not in text and "first look" not in text


def test_the_sentences_on_the_user_symbols_agree_with_the_check(stored_check):
    """Every (case, gain) line: each range is that of its targets, and the words fit the values."""
    check, data = stored_check
    lines = [x for x in "".join(det._symbol_text(check, {})).splitlines() if x.startswith("- `")]
    assert len(lines) == 4
    apart = []
    for line in lines:
        name, gain = re.match(r"- `(\w+)`, (\d+ dBi) towards the satellite: ", line).groups()
        seen, gone = [], []
        for words, targets, qpsk, gauss in re.findall(
            r"(stays at 0\.5 dB or more|falls below the margin of 0\.5 dB|is gone \([^)]*\)) at "
            r"([^(]*) dB \((\S+ to \S+) instead of (\S+ to \S+) dB\)",
            line,
        ):
            targets = named_targets(data, name, targets)
            seen += targets
            a, b = (
                [v for t in targets for v in of_json(data, name, t, kind, GAIN_KEYS[gain])]
                for kind in ("gaussian", "qpsk, best")
            )
            assert numbers(qpsk) == pytest.approx([min(b), max(b)], abs=0.0051)
            assert numbers(gauss) == pytest.approx([min(a), max(a)], abs=0.0051)
            assert min(a) >= 0.5
            if words.startswith("stays"):
                assert min(b) >= 0.5
            elif words.startswith("falls"):
                assert max(b) < 0.5
            else:
                assert max(b) < 0.0
                gone = targets
        # where D4 is ahead by less than the margin, for every seed or for some, the line says so
        behind = {t: of_json(data, name, t, "qpsk, best", GAIN_KEYS[gain]) for t in gone}
        every = [t for t, v in behind.items() if min(v) > -0.5]
        some = [t for t, v in behind.items() if min(v) <= -0.5 < max(v)]
        said = re.search(
            r" At ([^()]*) dB D4 is ahead by only (\S+) to (\S+) dB, so the two are not told apart",
            line,
        )
        assert (named_targets(data, name, said[1]) if said else []) == every
        if said:
            v = [-x for t in every for x in behind[t]]
            assert [float(said[2]), float(said[3])] == pytest.approx([min(v), max(v)], abs=0.0051)
            apart.append((name, gain, every))
        said = re.search(
            r" At ((?:(?! dB )[^()])*) dB D4 is ahead by less than 0\.5 dB for some seeds", line
        )
        assert (named_targets(data, name, said[1]) if said else []) == some
        if "has no lead with Gaussian" in line:
            tail = line.partition("; at ")[2] or line.partition(": at ")[2]
            targets = named_targets(data, name, tail.partition(" dB D3 has")[0])
            seen += targets
            assert max(
                v for t in targets for v in of_json(data, name, t, "gaussian", GAIN_KEYS[gain])
            ) < (0.5)
        assert seen and sorted(map(float, seen)) == [
            float(f"{p['target_db']:.2f}") for p in data["points"] if p["case"] == name
        ]
    assert ("s8_nadir_p2_k4", "0 dBi", ["3.21", "4.21"]) in apart


def rows_of(data, kind):
    """(case, target as printed, row) of one pair of the check, read without the class."""
    for p in data["points"]:
        for r in p["pairs"]:
            if r["pair"] == kind:
                yield p["case"], f"{p['target_db']:.2f}", r


def test_shares_and_pairs_that_would_not_rank_are_those_of_the_check(stored_check):
    check, data = stored_check
    text = "\n".join(det._symbol_text(check, {}))
    want = []
    for symbols in ("gaussian", "qpsk"):
        v = [
            e["numbers"]["share_data"]
            for p in data["points"]
            for e in p["d4"]
            if e["symbols"] == symbols
        ]
        want += [min(v), max(v)]
    said = re.search(
        r"the user data explain (\S+) to (\S+) of the D4 waveform in the sensing direction with "
        r"Gaussian and (\S+) to (\S+) with QPSK symbols",
        text,
    )
    assert [float(x) for x in said.groups()] == pytest.approx(want, abs=0.0051)
    for words, kind in (("D3 as stored", "qpsk"), ("the best variant of D3", "qpsk, best")):
        (line,) = [
            x
            for x in text.splitlines()
            if x.startswith(f"With QPSK and {words}, this report would")
        ]
        at = line.partition("or a rule: ")[2].partition("`. The best")[0]
        found = {}
        for group in at.split("; "):
            gains, places = re.match(
                r"with (\S+(?: and \S+)?) dBi towards the satellite, (.*)", group
            ).groups()
            for gain in gains.split(" and "):
                found[f"data_{gain}"] = {
                    (name, t)
                    for part, name in re.findall(r"([^`]*) dB of `(\w+)", places)
                    for t in named_targets(data, name, part)
                }
        off = {
            key: {(c, t) for c, t, r in rows_of(data, kind) if not r["ranked"][key]}
            for key in ("data_0", "data_10")
        }
        assert found == off and all(off.values())
        # the best variant is another design at the other gain, the stored one is not
        assert ("can be another design" in line) == (kind == "qpsk, best")
        assert (off["data_0"] != off["data_10"]) == (kind == "qpsk, best")


def test_the_best_variant_is_the_best_of_the_admissible_ones(stored_check):
    """The stored D3 can have the larger ratio only where it is said not to be admissible."""
    check, data = stored_check
    text = "\n".join(det._symbol_text(check, {}))
    assert "largest detection ratio among the admissible ones tried" in text
    (line,) = [x for x in text.splitlines() if x.startswith("The stored D3 is not always")]
    said = re.findall(
        r"at ([^`]*) dB of `(\w+)` it misses the SINDR target by up to (\S+) dB", line
    )
    want = {}
    for p in data["points"]:
        x = p["linear"]["D3"]["qpsk"]["seeds"][0]["unchanged"]
        if not x["admissible"]:
            at = p["case"], f"{p['target_db']:.2f}"
            want[at] = p["target_db"] - x["sindr_db"]
    places = {(name, t) for words, name, _ in said for t in named_targets(data, name, words)}
    assert places == set(want) and want
    assert "on the block of the first seed" in line
    for _, name, high in said:
        v = [x for (c, _), x in want.items() if c == name]
        assert 0 < max(v) <= float(high) < max(v) + 0.0101
    larger = set()
    for key in ("data_0", "data_10"):
        for p in data["points"]:
            at = p["case"], f"{p['target_db']:.2f}"
            stored, best = (
                np.mean(of_json(data, *at, kind, key)) for kind in ("qpsk", "qpsk, best")
            )
            if stored > best + 1e-9:
                larger.add(at)
    assert larger and larger <= places


def test_a_small_lead_of_d4_is_named_in_every_case(stored_check):
    check, data = stored_check
    lines = "\n".join(det._symbol_text(check, {})).splitlines()
    lines = [x for x in lines if "What holds there is that D3 does not lead" in x]
    found = {}
    for line in lines:
        at, name, lo, hi = re.match(
            r"At (.*) dB of `(\w+)` D4 leads the best variant at 0 dBi by (\S+) to (\S+) dB\.", line
        ).groups()
        found[name] = re.findall(r"-?\d+\.\d+", at)
        v = [-x for t in found[name] for x in of_json(data, name, t, "qpsk, best", "data_0")]
        assert [float(lo), float(hi)] == pytest.approx([min(v), max(v)], abs=0.0051)
    want = {}
    for p in data["points"]:
        v = [-r["lead_db"]["data_0"] for r in p["pairs"] if r["pair"] == "qpsk, best"]
        if min(v) > 0 and 0.5 <= max(v) < 0.5 + data["d4_symbol_scatter_db"]:
            want.setdefault(p["case"], []).append(f"{p['target_db']:.2f}")
    assert found == want and set(want) == {"s8_nadir_p2_k4", "k8_vsat_p2_k4"}


def test_the_value_with_a_perfect_reference_is_that_of_the_check(stored_check):
    check, data = stored_check
    path = ROOT / "results/c3/data/front_k8_vsat_p2_k4.json"
    if not path.exists():
        pytest.skip("no stored fronts")
    c = det.Case("k8_vsat_p2_k4", json.loads(path.read_text()), det.Budget())
    texts = {
        f"{e['target_db']:.2f}": det._perfect_text(check, c, e)
        for e in det.evaluate_case(c)["levels"]
    }
    ((target, text),) = [(t, x) for t, x in texts.items() if x]
    qpsk, gauss = re.search(
        r"it is (\S+ to \S+) dB with QPSK and (\S+ to \S+) dB with Gaussian symbols", text
    ).groups()
    for said, kind in ((qpsk, "qpsk, best"), (gauss, "gaussian")):
        v = of_json(data, c.name, target, kind, "perfect")
        assert numbers(said) == pytest.approx([min(v), max(v)], abs=0.0051)


def test_the_check_was_made_on_the_stored_designs(stored_check):
    check, _ = stored_check
    cases = {}
    for name in check.cases:
        path = ROOT / f"results/c3/data/front_{name}.json"
        if not path.exists():
            pytest.skip("no stored fronts")
        cases[name] = det.Case(name, json.loads(path.read_text()), det.Budget())
    off, apart = det._own_values(cases, check)
    assert len(off) == len(apart) == 2 * len(check.points) and max(off) < 0.01
    text = "\n".join(det._symbol_text(check, cases))
    assert "other stored designs" not in text and "17.5 %, is the value that TS 38.108" in text
    bound = float(re.search(r"for that receiver is within (\S+) dB of its value", text)[1])
    assert max(apart) <= bound < max(apart) + 0.0101


def test_the_outcome_of_a_lead_follows_from_its_values_for_every_seed():
    leads = {
        ("a", 0.0): SAME | {"qpsk, best": [0.6, 0.5]},
        ("a", 1.0): SAME | {"qpsk, best": [0.6, 0.4]},
        ("a", 2.0): SAME | {"qpsk, best": [0.4, -0.9]},
        ("a", 3.0): SAME | {"qpsk, best": [-0.1, -0.7]},
        ("a", 4.0): SAME | {"gaussian": [0.4, -0.7]},
        ("a", 5.0): SAME | {"qpsk, best": [-1.0, -0.9]},
        ("a", 6.0): SAME | {"gaussian": [-0.6, -0.7], "qpsk, best": [-0.6, -0.55]},
        ("a", 7.0): SAME | {"gaussian": [-0.6, -0.7], "qpsk, best": [-0.4, -0.3]},
    }
    check = det.SymbolCheck(alphabet(leads))
    want = {"kept": [0.0], "some": [1.0], "tie": [2.0], "gone": [3.0, 5.0], "none": [4.0, 6.0, 7.0]}
    assert check.outcomes("a", "data_0") == want
    # at 4 and 5 dB D4 leads by more than margin and scatter, at 7 dB by less than the margin; at
    # 6 dB D3 has no lead with Gaussian symbols, and the lead of D4 is as close to the margin
    assert check.close("a") == [3.0, 6.0]
    assert check.not_apart("a", "data_0", want["gone"]) == ([], [3.0])
    assert check.not_apart("a", "data_0", [3.0, 5.0, 7.0]) == ([7.0], [3.0])
    text = "\n".join(det._symbol_text(check, {}))
    line = "At 3.00 and 6.00 dB of `a` D4 leads the best variant at 0 dBi by 0.10 to 0.70 dB"
    assert line in text
    assert "What holds there is that D3 does not lead, not that D4 does." in text


def test_a_missing_or_a_quick_check_is_none(tmp_path):
    path = tmp_path / "alphabet.json"
    assert det.SymbolCheck.load(path) is None
    path.write_text(json.dumps(alphabet({("a", 0.0): SAME}, against="D2")))
    assert det.SymbolCheck.load(path) is None
    path.write_text(json.dumps(alphabet({("a", 0.0): SAME})))
    assert det.SymbolCheck.load(path).targets("a") == [0.0]


def test_a_check_of_other_designs_is_called_so():
    fr = truth_front()
    fr["run"] = {"seed": 0}
    cases = {"s8_nadir_p2_k4": det.Case("s8_nadir_p2_k4", fr, det.Budget())}
    own = {}
    for kind in ("D3", "D4"):
        label = "user data, no reference antenna"
        own[kind] = [ratio_by_hand("s8_nadir", kind, label, g) for g in (0, 10)]
    lead = [a - b for a, b in zip(own["D3"], own["D4"], strict=True)]
    for shift, said in ((0.0, False), (0.2, True)):
        data = alphabet({("s8_nadir_p2_k4", 3.0): SAME})
        for r in data["points"][0]["pairs"]:
            r["lead_db"] |= {"data_0": lead[0] + shift, "data_10": lead[1] + shift}
        text = "\n".join(det._symbol_text(det.SymbolCheck(data), cases))
        assert ("**The check was made on other stored designs" in text) == said


def leads_by_hand(key, d3, d4, g_ref=None):
    """Gains of the ratio figure at which D3 leads D4 by 0.5 dB, for designs (gs in dB, share)."""
    payload = scenarios.REFERENCE[key][0]
    a_e, a_d, _ = by_hand(key, scenarios.cell_centre(payload, 85.0) + np.array([0.05, -0.04]))
    grid = np.arange(-20.0, 30.1, 0.5)

    def ratio(gs, eta):
        i_ch = N2 * 10 ** (gs / 10)
        return db(a_e * 0.1 * i_ch * eta / (1 + a_d * 10 ** (grid / 10) * i_ch / WIDTH * (1 - eta)))

    return grid[ratio(*d3) - ratio(*d4) >= 0.5]


def test_the_ratio_figure_states_a_lead_that_lies_beyond_the_gains_of_the_tables(tmp_path):
    """D3 is behind at every gain of the tables and leads only where the direct path is strong."""
    d3, d4 = (-4.0, 0.97), (-3.0, 0.85)
    points = {}
    for g in TARGETS:
        points[g] = {"D2": rec(g, -9.0, 0.5), "D3": rec(g, *d3), "D4": rec(g, *d4)}
    fr = front(points, key="k8_vsat")
    ahead = leads_by_hand("k8_vsat", d3, d4)
    assert 10.0 < ahead[0] < ahead[-1] == 30.0 and np.all(np.diff(ahead) == 0.5)
    covered = det.SymbolCheck(alphabet({("k8_vsat_p2_k4", t): SAME for t in TARGETS}))
    elsewhere = det.SymbolCheck(alphabet({("k8_vsat_p2_k4", 9.0): SAME}))
    for check, words in (
        (None, "The check with QPSK is not available."),
        (elsewhere, "The check with QPSK does not cover this case and target."),
        (covered, "is -0.90 to -0.70 dB at 0 dBi and +0.10 to +0.30 dB at 10 dBi"),
    ):
        md = []
        det.report_detection({"k8_vsat_p2_k4": fr}, tmp_path, md, {}, check=check)
        after = "\n".join(md).partition("![Detection ratio over the direct-path level]")[2]
        after = after.partition("**Detection ratio [dB]")[0]
        (line,) = [x for x in after.splitlines() if x.startswith("◊")]
        assert f"“user data, no reference antenna” from {ahead[0]:g} dBi on" in line
        assert "drawn from -20 to 30 dBi" in line and "for Gaussian user symbols" in line
        assert words in line and "perfect reference" not in line
        beyond = "At 0 and 10 dBi D3 has no such lead with Gaussian symbols either."
        assert (beyond in line) == (check is covered)
        assert ("The lead at the other gains was not checked" in line) == (check is covered)
        rows = table_after("\n".join(md), "**Detection ratio [dB] at the user")
        assert not any("◊" in r["Order (lead of the first, margin needed)"] for r in rows.values())


def test_the_gains_of_a_lead_in_words():
    ahead = np.zeros(len(det.MAP_G_D), dtype=bool)
    assert det._gain_runs(~ahead) == "at every gain drawn"
    ahead[(det.MAP_G_D <= -15) | ((det.MAP_G_D >= 0) & (det.MAP_G_D <= 2.5))] = True
    assert det._gain_runs(ahead) == "up to -15 dBi and from 0 to 2.5 dBi"
    ahead[det.MAP_G_D >= 20.5] = True
    assert det._gain_runs(ahead) == "up to -15 dBi, from 0 to 2.5 dBi and from 20.5 dBi on"


def test_no_note_stands_under_a_figure_without_a_lead_of_d3():
    records = {"D2": (-9.0, 0.5), "D3": (-4.0, 0.9), "D4": (-3.0, 0.95)}
    points = {g: {d: rec(g, *v) for d, v in records.items()} for g in TARGETS}
    c = case(front(points))
    assert det._figure_line(None, c, det.evaluate_case(c)["levels"][1]) == ""
    points[3.0]["D4"] = rec(3.5, -9.0, 0.5)  # off its target: not drawn, no comparison
    c = case(front(points))
    assert det._figure_line(None, c, {"target_db": 3.0}) == ""


def led_by_d3(order):
    """Whether an order as printed puts D3 ahead of D4, told apart."""
    groups = [g.split(" = ") for g in order.partition(" (")[0].split(" > ")]
    at = {d: i for i, g in enumerate(groups) for d in g}
    return {"D3", "D4"} <= set(at) and at["D3"] < at["D4"]


@pytest.fixture(scope="module")
def symbol_reports(tmp_path_factory):
    """The same fronts reported without the check and with one that covers the main case."""
    out = tmp_path_factory.mktemp("symbols")
    fronts = {"s8_nadir_p2_k4": truth_front(), "other": truth_front(target_offset_bw=[0.1, 0.0])}
    fronts["obo3"] = truth_front(obo=3.0)
    fronts["obo3"]["meta"]["p_sat_w"] *= 10**-0.2
    limits = {"spec": {"key": "s8_nadir", "p": 2.0}}
    limits["points"] = {"24_3": copy.deepcopy(fronts["s8_nadir_p2_k4"]["points"][1])}
    leads = {("s8_nadir_p2_k4", t): SAME for t in TARGETS}
    found = {}
    for name, check in (("without", None), ("with", det.SymbolCheck(alphabet(leads)))):
        md, summary = [], {}
        det.report_detection(fronts, out, md, summary, limits, check=check)
        found[name] = "\n".join(md), json.dumps(det._plain(summary["detection"]))
    return found


def test_the_check_changes_no_number_of_the_report(symbol_reports):
    assert symbol_reports["with"][1] == symbol_reports["without"][1]
    assert "alphabet" not in symbol_reports["with"][1]
    # nor any table but its own
    a, b = ([t for _, t in tables(symbol_reports[k][0])] for k in ("without", "with"))
    assert [t for t in b if "`s8_nadir_p2_k4`" not in t] == a


@pytest.mark.parametrize("which", ["without", "with"])
def test_no_lead_of_d3_stands_without_its_condition(symbol_reports, which):
    """Orders carry the mark exactly where D3 leads a receiver that uses data or streams; every
    table with such a lead is followed by the condition and by what the check gives."""
    text = symbol_reports[which][0]
    uses = [r.label for r in det.receivers() if "user data" in r.label or "all streams" in r.label]
    uses = [x for x in uses if not x.startswith("second-order")]
    marked = 0
    for above, table in tables(text):
        for label, rows in table.items():
            for row in rows:
                cells = {label: row.get("Order (lead of the first, margin needed)", "")}
                if not cells[label]:  # one column per receiver
                    cells = {k: v for k, v in row.items() if re.match(r"D\d\w? [>=] ", v)}
                for who, cell in cells.items():
                    assert ("◊" in cell) == (who in uses and led_by_d3(cell)), (above, who, cell)
                    marked += "◊" in cell
    assert marked == 4  # two rows of the main case, one column of each other case
    after = dict(re.findall(r"\*\*([^*\n]+)\*\*[^\n]*\n\n(?:\|[^\n]*\n)+\n([^\n]*)", text))
    for words in ("Loss against the matched bound", "Smallest detectable", "Detection ratio [dB]"):
        (line,) = [v for k, v in after.items() if k.startswith(words)]
        assert line.startswith("◊") and "This holds for Gaussian user symbols." in line
    lines = [x for x in text.splitlines() if x.startswith("◊")]
    assert len(lines) >= 3 + 2 + 3 + 3  # maps, figures, tables, other sections
    for line in lines:
        assert "This holds for Gaussian user symbols." in line
        if which == "without":
            assert "The check with QPSK is not available." in line
        else:
            assert "With QPSK, D3 minus D4 for the user data" in line or "covers only" in line
    top = text.partition("- **Equal SINDR target.**")[0]
    assert "**User symbols.**" in top and "result for Gaussian user symbols" in top
    if which == "without":
        assert "is not available here" in top and "ALPHABET.md" in top
        assert "With QPSK" not in text
    else:
        (line,) = [x for x in lines if x.startswith("◊ At the target 3.00 dB")]
        assert "-0.90 to -0.70 dB at 0 dBi (with Gaussian symbols +2.00 to +3.00 dB)" in line
        assert "+0.10 to +0.30 dB at 10 dBi (with Gaussian symbols +3.00 to +4.00 dB)" in line


def test_the_echo_budget_quotes_the_check_for_its_reference_antenna(tmp_path):
    """The table is for a reference antenna of 0 dBi; the check has other values without one."""
    records = {"D2": (-9.0, 0.5), "D3": (-3.0, 0.98), "D4": (-3.0, 0.5)}
    fr = front({g: {d: rec(g, *v) for d, v in records.items()} for g in TARGETS})
    check = det.SymbolCheck(alphabet({("s8_nadir_p2_k4", t): SAME for t in TARGETS}))
    md = []
    det.report_detection({"s8_nadir_p2_k4": fr}, tmp_path, md, {}, check=check)
    budget = "\n".join(md).partition("**Echo budget: smallest cross section")[2]
    (line,) = [x for x in budget.partition("\n#")[0].splitlines() if x.startswith("◊")]
    assert "a reference antenna of 0 dBi is -1.90 to -1.70 dB at 0 dBi" in line


def test_the_script_reads_the_check_beside_its_output(tmp_path, stored_check):
    data = tmp_path / "data"
    data.mkdir()
    (data / "front_s8_nadir_p2_k4.json").write_text(json.dumps(three_designs()))
    (tmp_path / "alphabet").mkdir()
    (tmp_path / "alphabet/alphabet.json").write_text(ALPHABET_JSON.read_text())
    texts = []
    for out in (tmp_path / "detection", tmp_path / "elsewhere/detection"):
        assert det.main(["--data", str(data), "--out", str(out)]) == 0
        texts.append((out / "DETECTION.md").read_text())
    assert "The lead was checked with QPSK symbols" in texts[0]
    assert "The check with QPSK does not cover this case and target." in texts[0]  # 0 and 4 dB
    assert "is not available here" in texts[1]
