"""Pure helpers of the C3 report, paper, notes and experiment scripts."""

import argparse
import ast
import copy
import dataclasses
import functools
import importlib.util
import itertools
import json
import math
import re
import sys
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from satisac import pa, scenarios, study, waveform
from satisac.post import emission

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results" / "c3" / "data"
DATA_16QAM = ROOT / "results" / "c3" / "data_evm16qam"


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


# ------------------------------------------------------------------ how a front is read


def reading_front():
    """D4 and D2c rise with the target up to 2 dB; D3 falls; the bound is read as computed."""
    gains = {-10.0: -3.1, -5.0: -2.8, 2.0: -2.2, 5.0: -2.5, 8.0: -4.0}
    points = {}
    for g, y in gains.items():
        points[g] = {"D4": rec(g, y), "D3": rec(g, -3.0 - 0.1 * (g + 10.0)), "D2c": rec(g, y - 1.0)}
        points[g] |= {"D1": bound(g, 0.0), "D4@dc0.60": rec(g, y - 0.5)}
    return front(points)


def test_a_front_takes_the_best_admissible_design_at_or_above_each_target():
    fr = reading_front()
    made_for = {t: at for t, (at, _) in rep.front_reading(fr, "D4").items()}
    assert made_for == {-10.0: 2.0, -5.0: 2.0, 2.0: 2.0, 5.0: 5.0, 8.0: 8.0}
    assert rep.front_reading(fr, "D4")[-10.0][1] is fr["points"][2]["designs"]["D4"]
    for shaped in (False, True):
        pts = rep._series(fr, "D4", shaped)
        # the rate stays the one asked for at the target; the illumination is that of the
        # design taken
        assert [p[0] for p in pts] == pytest.approx([rate(g) for g in (-10.0, -5.0, 2.0, 5.0, 8.0)])
        assert [p[1] for p in pts] == pytest.approx([-2.2, -2.2, -2.2, -2.5, -4.0])
        assert [p[2] for p in pts] == [-10.0, -5.0, 2.0, 5.0, 8.0]
        assert pts[0][3] is fr["points"][2]["designs"]["D4"]
    # the capped variant is read by its own records, a falling front stays as it is
    assert [at for at, _ in rep.front_reading(fr, "D4@dc0.60").values()] == [
        2.0,
        2.0,
        2.0,
        5.0,
        8.0,
    ]
    assert all(t == at for t, (at, _) in rep.front_reading(fr, "D3").items())


def test_the_bounds_are_read_as_computed_and_the_clipping_baseline_like_the_other_designs():
    fr = reading_front()
    assert all(t == at for t, (at, _) in rep.front_reading(fr, "D1").items())
    assert [p[1] for p in rep._series(fr, "D1")] == pytest.approx([0.0] * 5)
    assert [at for at, _ in rep.front_reading(fr, "D2c").values()] == [2.0, 2.0, 2.0, 5.0, 8.0]
    assert [p[1] for p in rep._series(fr, "D2c", True)] == pytest.approx(
        [-3.2, -3.2, -3.2, -3.5, -5.0]
    )


def member_front():
    """D2c with the D2 designs of the same targets; D2 is better at -10 and 2 dB, worse at 8 dB."""
    d2 = {-10.0: -3.0, 2.0: -3.1, 8.0: -6.0}
    d2c = {-10.0: -3.6, 2.0: -3.3, 8.0: -5.0}
    points = {g: {"D2": rec(g, d2[g]), "D2c": rec(g, d2c[g])} for g in d2}
    for g in d2:
        points[g] |= {"D2@dc0.60": rec(g, d2[g] - 1.0), "D2c@dc0.60": rec(g, d2c[g] - 0.2)}
    return front(points)


def test_the_front_of_the_clipping_baseline_also_takes_the_designs_without_clipping():
    fr = member_front()
    origin = rep.front_origin(fr, "D2c")
    assert [(o[0], o[1]) for o in origin.values()] == [("D2", -10.0), ("D2", 2.0), ("D2c", 8.0)]
    assert origin[-10.0][2] is fr["points"][0]["designs"]["D2"]
    assert [p[1] for p in rep._series(fr, "D2c", True)] == pytest.approx([-3.0, -3.1, -5.0])
    # with it D2c is nowhere below D2
    gap = rep._gap(fr, "D2c", "D2", shaped=True)
    assert gap["min"] == pytest.approx(0.0, abs=1e-12) and gap["high"] == pytest.approx(1.0)
    # a capped front takes the designs of the same cap only, and only where they are better
    capped = rep.front_origin(fr, "D2c@dc0.60")
    assert [o[0] for o in capped.values()] == ["D2c@dc0.60"] * 3
    # D2 itself is read from its own designs
    assert {o[0] for o in rep.front_origin(fr, "D2").values()} == {"D2"}
    facts = rep.reading_facts({"x": fr})["x"]["D2c"]
    assert [(e["target_db"], e["taken_design"], e["made_for_db"]) for e in facts] == [
        (-10.0, "D2", -10.0),
        (2.0, "D2", 2.0),
    ]


def test_a_design_without_clipping_counts_only_if_it_keeps_what_the_clipping_search_enforces():
    fr = member_front()
    fr["points"][0]["designs"]["D2"]["shaped"]["aclr_db"] = 23.95  # short on its reported block
    origin = rep.front_origin(fr, "D2c")
    # the D2 design for -10 dB is out; the one for 2 dB serves -10 dB as well
    assert [(o[0], o[1]) for o in origin.values()] == [("D2", 2.0), ("D2", 2.0), ("D2c", 8.0)]
    fr = member_front()
    fr["limits"] = {"emission": {"evm_max": 0.175}}
    for p in fr["points"]:
        for r in p["designs"].values():
            r["evm"] = {"calibration_measured": 0.17}
    fr["points"][1]["designs"]["D2"]["evm"] = {"calibration_measured": 0.19}  # above the rule
    origin = rep.front_origin(fr, "D2c")
    assert [(o[0], o[1]) for o in origin.values()] == [("D2", -10.0), ("D2c", 2.0), ("D2c", 8.0)]


def overshoot_front():
    """D2 cannot go below 0 dB of SINDR: its designs for -10 and -5 dB give the users 0 dB."""
    points = {}
    for g, y3 in {-10.0: -3.0, -5.0: -3.2, 0.0: -3.6, 5.0: -4.5}.items():
        points[g] = {"D3": rec(g, y3), "D2": rec(max(g, 0.0), -4.0 if g <= 0 else -4.6)}
    return front(points)


def test_a_front_starts_at_the_rate_asked_for_at_the_lowest_target():
    fr = overshoot_front()
    for shaped in (False, True):
        pts = rep._series(fr, "D2", shaped)
        # three stored designs sit at the rate of 0 dB; the front starts at that of -10 dB
        assert [p[2] for p in pts] == [None, -10.0, -5.0, 0.0, 5.0]
        assert pts[0][0] == pytest.approx(rate(-10.0)) and pts[0][1] == pytest.approx(-4.0)
        assert [p[0] for p in pts[1:4]] == pytest.approx([rate(0.0)] * 3)
        stored = rep._series(fr, "D2", shaped, extend=False)
        assert [p[2] for p in stored] == [-10.0, -5.0, 0.0, 5.0]
        # a front whose first design sits at the lowest rate asked for gets no further point
        assert [p[2] for p in rep._series(fr, "D3", shaped)] == [-10.0, -5.0, 0.0, 5.0]
        gap = rep._gap(fr, "D3", "D2", shaped)
        # compared from the lowest rate asked for, where D2 serves with its design for 0 dB
        assert gap["low"] == pytest.approx(1.0) and gap["high"] == pytest.approx(0.1)
        assert gap["max"] == pytest.approx(1.0)


def test_the_start_of_a_front_is_the_design_the_reading_puts_first_and_needs_an_admissible_one():
    fr = overshoot_front()
    fr["points"][3]["designs"]["D2"] = rec(5.0, -3.5)  # the design for 5 dB illuminates most
    pts = rep._series(fr, "D2", True)
    assert pts[0][2] is None and pts[0][1] == pytest.approx(-3.5)
    assert pts[0][3] is fr["points"][3]["designs"]["D2"]
    # every point shows a design that reaches the rate it is drawn at
    assert all(p[0] <= p[3]["shaped"]["min_rate"] + 1e-12 for p in pts)
    fr = overshoot_front() | {"limits": {"emission": {"evm_max": 0.175}}}
    for p in fr["points"]:
        p["designs"]["D2"]["evm"] = {"calibration_measured": 0.19}  # none keeps the rule
    assert [p[2] for p in rep._series(fr, "D2", True)] == [-10.0, -5.0, 0.0, 5.0]
    # the bounds are not extended
    fr = front({g: {"D1": bound(g, 0.0)} for g in (0.0, 5.0)} | {-10.0: {"D1": NONE}})
    assert [p[2] for p in rep._series(fr, "D1")] == [0.0, 5.0]


def test_a_point_taken_from_another_design_sits_at_a_rate_that_design_reaches():
    # the design for 0 dB gives the users 3 dB; the one for 2 dB illuminates more but gives 2 dB
    fr = front(
        {0.0: {"D4": rec(3.0, -3.0)}, 2.0: {"D4": rec(2.0, -2.5)}, 6.0: {"D4": rec(6.0, -4.0)}}
    )
    pts = rep._series(fr, "D4", True, extend=False)
    assert [p[2] for p in pts] == [0.0, 2.0, 6.0]
    assert [p[1] for p in pts] == pytest.approx([-2.5, -2.5, -4.0])
    assert pts[0][0] == pytest.approx(rate(2.0))


@pytest.mark.parametrize("name", ["D2", "D3", "D4", "D4@dc0.60", "D3@dc0.45"])
def test_no_front_read_rises_with_the_target(name):
    for seed in range(20):
        gains = [-2.0 - ((seed * 7919 + i * 104729) % 300) / 100.0 for i in range(9)]
        fr = front(
            {float(2 * i - 8): {name: rec(float(2 * i - 8), y)} for i, y in enumerate(gains)}
        )
        for shaped, per_dc in ((False, False), (True, False)):
            read = [p[1] for p in rep._series(fr, name, shaped, per_dc)]
            assert all(a >= b - 1e-12 for a, b in itertools.pairwise(read))


def test_a_design_that_misses_its_target_or_the_quality_rule_is_not_taken_from_above():
    limits = {"emission": {"evm_max": 0.175}}
    fr = reading_front() | {"limits": limits}
    best = fr["points"][2]["designs"]["D4"]
    best["calibration"] = {"sindr_measured_db": 1.5}  # half a dB short of its own target of 2 dB
    # the next best design above (-2.5 dB, made for 5 dB) serves the two lower targets; the
    # design that misses stays at its own target, where it is marked, and nothing is read lower
    assert [at for at, _ in rep.front_reading(fr, "D4").values()] == [5.0, 5.0, 2.0, 5.0, 8.0]
    best["calibration"] = {"sindr_measured_db": 2.0}
    best["evm"] = {"calibration_measured": 0.19}  # above the rule
    assert [at for at, _ in rep.front_reading(fr, "D4").values()] == [5.0, 5.0, 2.0, 5.0, 8.0]
    best["evm"] = {"calibration_measured": 0.17}
    assert [at for at, _ in rep.front_reading(fr, "D4").values()] == [2.0, 2.0, 2.0, 5.0, 8.0]


def test_a_leakage_reading_of_the_reported_block_does_not_decide_what_a_front_takes():
    fr = reading_front()
    fr["points"][2]["designs"]["D4"]["shaped"]["aclr_db"] = 23.95  # short on the one block
    assert [at for at, _ in rep.front_reading(fr, "D4").values()] == [2.0, 2.0, 2.0, 5.0, 8.0]
    # the figure still marks the point by the reading of the design it shows
    pts = rep._series(fr, "D4", True)
    assert rep.marked_hollow(pts[0][3], pts[0][2], 24.0, None)


def test_without_measured_values_the_symbol_rate_illumination_decides():
    fr = reading_front()
    for p in fr["points"]:
        del p["designs"]["D4"]["shaped"]
    assert [at for at, _ in rep.front_reading(fr, "D4").values()] == [2.0, 2.0, 2.0, 5.0, 8.0]
    assert [p[1] for p in rep._series(fr, "D4")] == pytest.approx([-2.2, -2.2, -2.2, -2.5, -4.0])
    assert rep._series(fr, "D4", True) == []


def test_a_target_without_a_design_of_its_own_gets_no_point_from_above():
    fr = reading_front()
    fr["points"][0]["designs"]["D4"] = NONE
    assert [p[2] for p in rep._series(fr, "D4", extend=False)] == [-5.0, 2.0, 5.0, 8.0]
    assert -10.0 not in rep.front_reading(fr, "D4")
    # the front still starts at the rate asked for there, with the design that illuminates most
    pts = rep._series(fr, "D4")
    assert [p[2] for p in pts] == [None, -5.0, 2.0, 5.0, 8.0]
    assert pts[0][0] == pytest.approx(rate(-10.0)) and pts[0][1] == pytest.approx(-2.2)


def test_the_report_lists_what_was_taken_from_above_and_the_gaps_use_it():
    fr = reading_front()
    facts = rep.reading_facts({"x": fr})
    assert set(facts["x"]) == {"D2c", "D4", "D4@dc0.60"}
    assert [(e["target_db"], e["made_for_db"]) for e in facts["x"]["D4"]] == [
        (-10.0, 2.0),
        (-5.0, 2.0),
    ]
    first = facts["x"]["D4"][0]
    assert first["measured"] and first["own_db"] == pytest.approx(-3.1)
    assert first["taken_db"] == pytest.approx(-2.2)
    md, summary = [], {}
    rep._report_reading({"x": fr}, md, summary)
    assert summary["front_reading"] == facts
    text = "\n".join(md)
    assert "| x | D4 | -10.00 | D4 | 2.00 | -3.100 | -2.200 | 0.900 | after pulse shaping |" in text
    # D4 - D3 at the lowest rate: the design taken (-2.2 dB) against D3 (-3.0 dB), not the own one
    assert rep._gap(fr, "D4", "D3")["low"] == pytest.approx(0.8)
    md, summary = [], {}
    rep._report_reading(
        {"x": front({0.0: {"D4": rec(0.0, -2.0)}, 3.0: {"D4": rec(3.0, -3.0)}})}, md, summary
    )
    assert summary["front_reading"] == {} and "No front takes another design" in "\n".join(md)


def test_views_other_than_the_measured_illumination_can_read_a_design_taken_lower():
    points = {0.0: {"D3": rec(0.0, -3.0, dc=0.5)}, 3.0: {"D3": rec(3.0, -2.9, dc=0.6)}}
    points[3.0]["D3"]["gs"] = lin(-3.2)  # brighter after pulse shaping, darker at symbol rate
    fr = front(points)
    lower = rep.read_lower({"x": fr})
    (at_symbol_rate,), (per_dc,) = lower["symbol rate"], lower["per DC power"]
    assert at_symbol_rate["target_db"] == 0.0 and per_dc["target_db"] == 0.0
    assert at_symbol_rate["lower_by_db"] == pytest.approx(0.2)
    assert per_dc["lower_by_db"] == pytest.approx(10.0 * np.log10(0.6 / 0.5) - 0.1)
    md, summary = [], {}
    rep._report_reading({"x": fr}, md, summary)
    text = "\n".join(md)
    assert summary["front_reading_lower"] == lower
    assert "(after pulse shaping; `D2c`, `D3` and `D4` without a DC cap) this happens at 1" in text
    assert "At symbol rate this happens at 1 target, by at most 0.200 dB (`x`, D3" in text
    # a front that takes its own designs loses nothing in any view
    own = {"x": front({0.0: {"D3": rec(0.0, -2.0)}, 3.0: {"D3": rec(3.0, -3.0)}})}
    assert rep.read_lower(own) == {"symbol rate": [], "per DC power": []}
    text = rep._reading_views_text(rep.read_lower(own))
    assert "At symbol rate this does not happen in these fronts." in text


def test_the_clipping_baseline_can_read_lower_between_the_targets():
    # the point of D2c takes the brighter D2 design but sits at the lower rate of its own
    points = {g: {"D2": rec(g, y), "D2c": rec(g, y)} for g, y in ((-5.0, -2.0), (3.0, -6.0))}
    points[0.0] = {"D2": rec(0.0, -3.0), "D2c": rec(0.0, -3.5)}
    points[0.0]["D2c"]["shaped"]["min_rate"] = rate(-1.0)
    fr = front(points)
    assert rep.front_origin(fr, "D2c")[0.0][0] == "D2"
    short = -rep._gap(fr, "D2c", "D2", True)["min"]
    assert short > 0.1
    below = rep.clipping_below({"x": fr})
    assert below["targets"] == [] and below["at_equal_rate"] == below["at_equal_rate_without"]
    assert below["at_equal_rate"]["lower_by_db"] == pytest.approx(short)
    text = rep._clipping_text(below)
    assert f"the largest difference is {rep._up(short, 3)} dB (`x`, D2c" in text
    assert "At the same target" not in text and "does not count" not in text
    level = {"x": front({g: {"D2": rec(g, -g), "D2c": rec(g, -g)} for g in (0.0, 3.0)})}
    assert rep._clipping_text(rep.clipping_below(level)) == ""


@pytest.mark.parametrize("tag", ["", "@dc0.60"])
def test_the_clipping_baseline_reads_lower_at_a_target_whose_other_design_reads_short(tag):
    fr = front(
        {
            g: {"D2" + tag: rec(g, y), "D2c" + tag: rec(g, y - loss)}
            for g, y, loss in ((-5.0, -2.0, 0.0), (0.0, -3.0, 0.2), (3.0, -6.0, 0.0))
        }
    )
    assert rep.clipping_below({"x": fr})["targets"] == []  # the D2 design counts for D2c
    fr["points"][1]["designs"]["D2" + tag]["shaped"]["aclr_db"] = 23.98  # reads short by 0.02 dB
    below = rep.clipping_below({"x": fr})
    (e,) = below["targets"]
    assert (e["case"], e["design"], e["target_db"], e["refused"]) == ("x", "D2c" + tag, 0.0, True)
    assert e["lower_by_db"] == pytest.approx(0.2)
    # at equal rate the largest difference is this one, and no front is without such a target
    assert below["at_equal_rate"]["rate"] == pytest.approx(rate(0.0))
    assert below["at_equal_rate_without"] is None
    md, summary = [], {}
    rep._report_reading({"x": fr}, md, summary)
    text = "\n".join(md)
    assert summary["front_reading_d2c_below_d2"] == below
    assert f"At the same target it does so at 0.00 dB in `x` (D2c{tag}, by 0.200 dB)" in text
    assert "does not count for `D2c`, because its reported block reads short" in text


# ------------------------------------------------------------------ differences of fronts


@pytest.mark.parametrize("last_of_a", [-0.2, 0.2])
def test_the_common_range_follows_the_printed_definition(last_of_a):
    # both have a point for 0 dB, at slightly different rates; only A goes on to 6 dB
    a = [(1.0, 0.0, -5.0, None), (2.0 + last_of_a, -1.0, 0.0, None), (3.0, -4.0, 6.0, None)]
    b = [(1.1, 0.0, -5.0, None), (2.0, -1.0, 0.0, None)]
    # the shared target counts with the smaller of its two rates
    assert rep._common_range(a, b) == rep._common_range(b, a) == (1.1, min(2.0, 2.0 + last_of_a))
    # a stored point of the longer front between that rate and the end of the shorter one is later
    a.insert(2, (2.4, -2.0, 3.0, None))
    b.append((2.5, -2.0, 4.0, None))
    assert rep._common_range(a, b) == (1.1, 2.4)


def test_the_gap_tables_say_that_every_pair_has_its_own_range(new_cases):
    _, text, summary = new_cases
    part = section(text, "Fronts — minimum user rate against illumination")
    assert part.count(rep.COMMON_RANGE) == 1
    assert "Every row has its own common range" in part and "need not add up" in part
    starts = [
        [v["from_rate"] for v in c.values() if isinstance(v, dict) and "from_rate" in v]
        for c in summary["gaps"].values()
    ]
    spread = max(max(s) - min(s) for s in starts)
    assert f"The first rates of the rows of one case differ by at most {rep._up(spread, 3)}" in part


def test_low_values_are_called_comparable_only_if_the_rows_start_together():
    def text(*starts):
        return rep._start_text(
            {"x": {i: {"from_rate": r} for i, r in enumerate(starts)} | {"y": None}}
        )

    assert "at most 0.010 bit/s/Hz, so the `low` values" in text(1.0, 1.01)
    assert text(1.0, 1.5).endswith("at most 0.500 bit/s/Hz.")
    assert rep._start_text({"x": {"y": None}}) == ""


def test_the_gap_table_shows_the_range_of_each_row(new_cases):
    _, text, summary = new_cases
    part = section(text, "Fronts — minimum user rate against illumination")
    g = summary["gaps"]["s8_nadir_p2_k4"]["D3 - D2"]
    assert f"| {rep._f(g['from_rate'])} | {rep._f(g['to_rate'])} |" in part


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
    # both fronts fall with the target, so each target keeps the design made for it
    base = {g: -3.0 - 0.5 * (g + 6.0) for g in diffs}
    pts = {g: {"D4": rec(g, base[g] + d), "D2c": rec(g, base[g])} for g, d in diffs.items()}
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
    # a bound without a design decides, whatever the search ended with
    for reason, mark in ((rep.SINDR_REASON, "SINDR"), (rep.EVM_REASON, "EVM")):
        ended = NONE | {"reason": reason}
        assert rep._mark({"D1g": NONE, "D2": ended}, "D2") == "–"
        assert rep._mark({"D1g": bound(0.0, -1.0), "D2": ended}, "D2") == mark
        assert rep._mark({"D1g": NONE, "D1c": bound(0.0, -1.0), "D4": ended}, "D4") == mark
    assert rep._mark({"D2c": NONE | {"reason": "no admissible point"}}, "D2c") == "n.f."


def test_time_sharing_is_judged_only_with_enough_points():
    few = {g: {"D3": rec(g, curve(g))} for g in (-8.0, -4.0, 0.0)}
    assert rep._time_sharing(front(few), "D3")["gain_db"] is None
    # a dent in the front: sharing between its neighbours is better there
    dent = {g: -6.0 if g == 0.0 else -3.0 for g in range(-8, 5, 2)}
    pts = {g: {"D1": rec(g, y), "D3": rec(g, y), "D2c": rec(g, y)} for g, y in dent.items()}
    ts = rep._time_sharing(front(pts), "D1")  # a bound is read as computed
    assert ts["gain_db"] == pytest.approx(3.0, abs=1e-6) and ts["rate"] == pytest.approx(rate(0.0))
    # D3 and D2c need no sharing there: the design made for the next target serves this one and
    # fills the dent
    for name in ("D3", "D2c"):
        assert rep._time_sharing(front(pts), name)["gain_db"] == pytest.approx(0.0, abs=1e-9)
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
    """``missed``: removing the shortfall costs the 0.5 dB two designs must differ by, or more."""
    d4 = rec(0.0, -1.5)
    d4["shaped"]["aclr_db"] = 20.5
    d2 = rec(0.0, -3.8)
    d2["shaped"]["aclr_db"] = 23.9
    out = rep.leakage_misses({"x": front({0.0: {"D2": d2, "D4": d4}})})
    assert (out["D2"]["below"], out["D2"]["missed"]) == (1, 0)
    assert out["D4"]["missed"] == 1 and out["D4"]["cases"] == ["x"]
    assert 0 < out["D2"]["largest_cost_db"] < 0.1 and 0.5 < out["D4"]["largest_cost_db"] < 1.5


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
    assert len(calls) == 1  # the other searches are those of the driver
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
        expected = scenarios.emission_limit(spec["key"], mask=True, evm_max=exp.EVM_RULE)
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


@pytest.mark.parametrize("rule", [None, waveform.EVM_QPSK, waveform.EVM_16QAM])
def test_the_error_vector_magnitude_rule_reaches_every_case_and_every_cache_key(monkeypatch, rule):
    spec = {"key": "k8_vsat", "p": 2.0}

    def keys():
        return (
            exp._point_key(spec, 1.0, (), ("D2",)),
            exp._max_min_key(spec),
            exp._front_cfr_key(spec),
            exp._limits_key({"key": "s8_nadir", "p": 2.0}, (24.0,), (0.0,)),
        )

    monkeypatch.setattr(exp, "EVM_RULE", 0.05)
    other = keys()
    exp.use_evm_rule(rule)
    for s in ALL_SPECS:
        limit = exp._emission(s)
        assert limit is None or limit.evm_max == rule
        assert limit is None or ("evm" in limit.rules) == (rule is not None)
    assert exp._emission(exp._sweep_spec(spec, "30_3")).evm_max == rule
    assert all(a != b for a, b in zip(other, keys(), strict=True))  # no stored point is reused


def test_the_rule_can_be_set_from_the_command_line(monkeypatch, tmp_path):
    assert [exp.evm_rule(t) for t in ("qpsk", "16QAM", "64qam", "none", "0.1")] == [
        waveform.EVM_QPSK,
        waveform.EVM_16QAM,
        waveform.EVM_64QAM,
        None,
        0.1,
    ]
    for wrong in ("12.5", "0", "nan", "8psk"):
        with pytest.raises(argparse.ArgumentTypeError):
            exp.evm_rule(wrong)
    default = exp.EVM_RULE
    monkeypatch.setattr(exp, "EVM_RULE", default)  # undone after the test
    seen = []
    monkeypatch.setattr(exp, "run_b1", lambda *_: seen.append(exp.EVM_RULE))
    with pytest.raises(SystemExit):  # the main result directory holds the default rule alone
        exp.main(["b1", "--evm-rule", "0.11"])
    assert not seen and exp.EVM_RULE == default
    started = []

    def pool(workers, initializer, initargs):
        started.append((initializer, initargs))
        return ThreadPoolExecutor(workers)

    monkeypatch.setattr(exp, "ProcessPoolExecutor", pool)
    args = ["b1", "--evm-rule", "0.11", "--workers", "1", "--out", str(tmp_path)]
    assert exp.main(args) == 0
    assert seen == [0.11]
    # a worker process starts from the default and gets the value from its initializer
    exp.EVM_RULE = default
    (initializer, initargs) = started[0]
    initializer(*initargs)
    assert exp.EVM_RULE == 0.11


def test_sensing_records_are_stored_short_and_old_files_stay_readable(tmp_path):
    point = {"eta": 0.99998612345678, "snr": 1234.56789012, "n": 1024, "none": None, "ok": True}
    data = {"gs": 1.23456789012345, "sensing": {"a": [point], "eta": 0.5123456789}}
    path = tmp_path / "x" / "new.json"
    exp._save(path, {"designs": {"D2": data}})
    text = path.read_text()
    new = json.loads(text)["designs"]["D2"]
    assert "\n" not in text and ": " not in text
    assert new["gs"] == data["gs"]  # everything but the sensing records keeps all digits
    seen = new["sensing"]["a"][0]
    assert seen["snr"] == 1234.57 and new["sensing"]["eta"] == 0.512346
    assert (seen["n"], seen["none"], seen["ok"]) == (1024, None, True)
    # what limits a detection is the distance of the coherence from 1
    assert 1.0 - seen["eta"] == pytest.approx(1.0 - point["eta"], rel=1e-5)
    exp._save(path, json.loads(text))
    assert path.read_text() == text  # reading and writing again changes nothing
    # a cached point: a file in the old layout and one in the new layout give the same record
    old = tmp_path / "old.json"
    old.write_text(json.dumps({"cache_key": {"k": 1}, "designs": {"D2": data}}, indent=1))
    kept = exp._cached(old, {"k": 1}, pytest.fail)
    assert kept == {"designs": {"D2": data}}
    fresh = tmp_path / "fresh.json"
    exp._cached(fresh, {"k": 1}, lambda: {"designs": {"D2": data}})
    assert exp._cached(fresh, {"k": 1}, pytest.fail) == {"designs": {"D2": new}}
    assert rep._load(old)["designs"]["D2"]["gs"] == rep._load(fresh)["designs"]["D2"]["gs"]


def test_cases_are_grouped_alike_in_every_script():
    names = {s["name"]: rep.case_group(s) for s in exp.front_specs(False)}
    assert set(exp.CFR_FRONTS) <= set(names)
    for group, members in (
        (rep.LIMITED, paper.LIMITED),
        (rep.FREE, paper.FREE),
        (rep.KU, paper.KU),
    ):
        assert {n for n, g in names.items() if g == group} == set(members)
    back_offs = {n: g for n, g in names.items() if g.startswith(rep.SENSITIVITY)}
    assert set(back_offs) == set(paper.SENSITIVITY)
    assert len(set(back_offs.values())) == len(back_offs)  # never counted together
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
    low, high = (f"{rep.SENSITIVITY} {x} dB" for x in (3, 7))
    assert set(groups) == {rep.LIMITED, low, high, rep.KU}
    assert summary["leakage"]["limit_db"] == {rep.LIMITED: 24, low: 24, high: 24, rep.KU: 16}
    # 24.1 dB meets the 24 dB of S band; 15 dB misses the 16 dB of the Ku band by one decibel
    assert [groups[g]["D4"]["below"] for g in (rep.LIMITED, low, high, rep.KU)] == [0, 0, 0, 5]
    # what one decibel costs a constant envelope is less than the 0.5 dB that would count
    assert groups[rep.KU]["D4"]["missed"] == 0
    assert 0.05 < groups[rep.KU]["D4"]["largest_cost_db"] < 0.5
    assert groups[rep.KU]["D4"]["worst_shortfall_db"] == pytest.approx(1.0)
    assert summary["leakage"]["designs"] == groups[rep.LIMITED]
    by_group = summary["checks"]["d3_by_group"]
    assert by_group[rep.LIMITED] == [5, 0] and by_group["DC cap"] == [5, 0]
    assert by_group[rep.KU] == [5, 0] and by_group["Ku band, DC cap"] == [5, 0]
    assert by_group[low] == by_group[high] == [5, 0]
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
    if DATA_16QAM.is_dir():
        (root / "data_evm16qam").symlink_to(DATA_16QAM)
    assert rep.main(["--data", str(root / "data"), "--out", str(root)]) == 0
    return paper.Results(root), paper.drive_limit_values()


def texts(r, lim):
    english = paper.results_section(r, lim) + paper.abstract(r, lim)
    english += paper.discussion(r, lim) + paper.conclusion(r, lim)
    return english, notes.notes(r, lim)


def test_texts_say_how_a_front_is_read_and_which_fronts_that_raises(stored):
    r, lim = copy.deepcopy(stored)
    r.summary["front_reading"] = {}
    english, turkish = texts(r, lim)
    assert (
        "The fronts of D2, D2c, D3 and D4 therefore take, at each target, the admissible" in english
    )
    assert "each of these fronts starts at the rate asked for at the lowest target" in english
    assert "For D2c the designs of D2 count as well" in english
    assert "en düşük hedefinde istenen hızdan" in turkish and "D2 tasarımları da sayılır" in turkish
    assert "no front changes by 0.05 dB or more through this" in english
    assert "hiçbir cephe bu yüzden 0,05 dB ya da daha fazla değişmiyor" in turkish

    def taken(design, own, got):  # an entry as rep.taken_from_above writes it
        return {
            "target_db": -9.0,
            "made_for_db": -5.0,
            "taken_design": design,
            "own_db": own,
            "taken_db": got,
            "measured": True,
        }

    r.summary["front_reading"] = {
        paper.MAIN: {
            "D4": [taken("D4", -3.0, -2.262), taken("D4", -2.5, -2.4)],
            "D2": [taken("D2", -4.394, -4.39)],  # a trifle: not named
            # the capped variants are listed in the report only
            "D4@dc0.60": [taken("D4@dc0.60", -5.0, -3.0)],
        }
    }
    english, turkish = texts(r, lim)
    assert "This raises the front of D4 at 2 of its targets, by at most 0.74 dB (" in english
    assert "No other front of these cases changes by 0.05 dB or more." in english
    assert (
        "D2 at 1 of its targets" not in english
        and "2.00 dB" not in english.split("This raises")[1][:200]
    )
    assert "D4 2 hedefte, en çok 0,74 dB" in turkish and "D2 1 hedefte" not in turkish
    del r.summary["front_reading"]
    with pytest.raises(KeyError):
        texts(r, lim)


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
    for c in r.cases(paper.LIMITED, "D3 - D2"):  # whatever the stored results show
        r.gaps[c]["D3 - D2"] |= {"low": 0.01, "middle": 0.02}
    english, turkish = texts(r, lim)
    assert "coincide at low and middle rates" in english
    assert "baseline D2 also at low and middle rates" not in english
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
    english, turkish = texts(r, lim)  # points are stored, but no comparison over a common range
    assert "baseline D2c in the main case, too few for a comparison over a common range" in english
    assert "D2c noktası var; ortak bir hız aralığında karşılaştırmaya yetmiyor." in turkish
    r.summary["d2c"] = {}
    english, turkish = texts(r, lim)
    assert "The clipping-and-filtering baseline D2c has no point in the main case." in english
    assert "Ana durumda D2c noktası yok." in turkish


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
    ku = paper.linear_gain_text(after)  # the one statement about the Ku band; it names its case
    # D3 of the copy is 10 dB above that of the main case, whatever D3 - D2 is there
    main, copied = before.gaps[paper.MAIN]["D3 - D2"], after.gaps["k8_vsat_p2_k4"]["D3 - D2"]
    assert copied["low"] == pytest.approx(main["low"] + 10.0, abs=1e-6)
    assert f"{copied['low']:+.2f} dB at the lowest common rate" in ku and "Ku band" in ku
    # The closing statement of the conclusion counts the Ku-band and sensitivity cases and is made
    # only if all of them show it; D3 - D2 of 10 dB in the two added cases withdraws it.
    closing = re.compile(
        r" In (all \d+|the one) emission-limited cases? computed.*?precoder optimisation\."
    )
    assert "more than twice as much" not in paper.conclusion(after, lim)
    for part in (paper.abstract, paper.discussion, paper.conclusion):
        pooled = [part(r, lim).replace(paper.linear_gain_text(r), "") for r in (after, before)]
        assert closing.sub("", pooled[0]) == closing.sub("", pooled[1])
    for part in (paper._envelope_text, paper._clipping_text, paper._limit_text, paper._dc_text):
        assert part(after) == part(before)

    def searches(r):  # the first statement counts the points of all cases and says so
        return "\n".join(paper._checks_text(r)).partition("The searches are less certain")[2]

    assert searches(after) and searches(after) == searches(before)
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


# ------------------------------------------------------------------ the error-vector magnitude rule

RULE = 0.175


def evm_block(binding, measured=0.17):
    trial = {"design_limit": 0.16 if binding else None, "model_max": 0.15, "measured": measured}
    trial |= {"gs": 1.0, "admissible": True}
    out = {"rule": RULE, "binding": binding, "design_limit": trial["design_limit"]}
    return out | {"model_max": 0.15, "calibration_measured": measured, "trials": [trial]}


def with_rule(fr, block=True, excess_db=0.0):
    """The front with the rule: D2 and D3 bind at the first target, D2 has no design at the next."""
    fr = copy.deepcopy(fr)
    fr["limits"]["emission"]["evm_max"] = RULE
    for i, p in enumerate(fr["points"]):
        for name, record in p["designs"].items():
            base = name.split("@")[0]
            if base in ("D2", "D3", "D4", "D2c"):
                record["shaped"]["evm_max"] = RULE * 10 ** ((excess_db if i == 0 else -1.0) / 20)
            if block and base in ("D2", "D3", "D4"):
                record["evm"] = evm_block(i == 0 and base != "D4")
        if i == 1:
            p["designs"]["D2"] = {"feasible": False, "reason": rep.EVM_REASON}
            if block:
                p["designs"]["D2"]["evm"] = evm_block(True, 0.2)
    return fr


MAIN_SPEC = {"name": "s8_nadir_p2_k4", "key": "s8_nadir", "p": 2.0, "caps": [0.6]}
KU_SPEC = {"name": "k8_vsat_p2_k4", "key": "k8_vsat", "p": 2.0, "caps": [0.6]}
KU_SPEC |= {"targets_below": "D1c", "offsets": [3.5, 1.5]}


@pytest.fixture(scope="module", params=[True, False], ids=["with block", "without block"])
def ruled(request, tmp_path_factory):
    """Report of synthetic cases that carry the rule, with and without the block of the designs."""
    root = tmp_path_factory.mktemp("ruled")
    block = request.param
    fronts = [
        with_rule(stored_case(MAIN_SPEC), block, 0.2),
        with_rule(stored_case(KU_SPEC, shift=1.0), block, 1.0),
        stored_case(MAIN_SPEC | {"name": "s8_nadir_p2_k4_obo3", "obo": 3.0}, -0.5, 3.0),
    ]
    (root / "data").mkdir()
    for fr in fronts:
        (root / "data" / f"front_{fr['spec']['name']}.json").write_text(json.dumps(fr))
    assert rep.main(["--data", str(root / "data"), "--out", str(root)]) == 0
    return block, root, (root / "RESULTS.md").read_text(), read(root / "summary.json")


def test_points_above_the_rule_are_counted_per_group_with_the_leakage_tolerance(ruled):
    block, _, text, summary = ruled
    groups = summary["leakage"]["groups"]
    s, ku = groups[rep.LIMITED], groups[rep.KU]
    for d in ("D2", "D3", "D2c", "D4"):  # 0.2 dB above is counted, but is within the 0.3 dB
        n = 4 if d == "D2" else 5
        for e in (s[d], ku[d]):
            assert e["evm_reported_above"] == 1  # the reported block, for information
        assert ku[d]["evm_reported_largest"] == pytest.approx(RULE * 10**0.05)
        if block and d != "D2c":  # judged on the calibration measurement, which meets the rule
            for e in (s[d], ku[d]):
                assert (e["evm_points"], e["evm_above"], e["evm_missed"]) == (n, 0, 0)
                assert (e["evm_calibrated"], e["evm_largest"], e["evm_cases"]) == (n, 0.17, [])
            continue
        assert s[d]["evm_calibrated"] == 0
        assert (s[d]["evm_points"], s[d]["evm_above"], s[d]["evm_missed"]) == (n, 1, 0)
        assert (ku[d]["evm_points"], ku[d]["evm_above"], ku[d]["evm_missed"]) == (n, 1, 1)
        assert ku[d]["evm_largest"] == pytest.approx(RULE * 10**0.05)
        assert ku[d]["evm_cases"] == ["k8_vsat_p2_k4"]
    # a case without the rule has no such points
    assert groups[f"{rep.SENSITIVITY} 3 dB"]["D4"]["evm_points"] == 0
    assert "## Emission rules on the pulse-shaped points" in text
    # D2c of the Ku band misses the rule at one point, that of the S band at none
    counts = summary["search_health"]["counts_by_group"]
    assert counts[rep.KU]["d2c-miss"] == 1 and counts[rep.LIMITED]["d2c-miss"] == 0
    assert summary["search_health"]["d2c_points_by_group"][rep.KU] == 5
    assert summary["d2c"]["k8_vsat_p2_k4"]["n_evm_missed"] == 1


def test_report_says_how_often_the_rule_binds_and_names_the_targets_it_closes(ruled):
    block, _, text, summary = ruled
    facts = summary["evm_rule"]
    assert set(facts) == {"s8_nadir_p2_k4", "k8_vsat_p2_k4"}
    for case in facts.values():
        d2, d3, d4 = case["D2"], case["D3"], case["D4"]
        assert (d2["targets"], d2["found"], d2["stopped"]) == (5, 4, [-2.0])
        assert (d3["found"], d3["stopped"]) == (5, [])
        # without the block the report does not claim that the rule never binds
        assert [d["binding"] for d in (d2, d3, d4)] == ([1, 1, 0] if block else [None] * 3)
        assert case["D3@dc0.60"]["binding"] == (1 if block else None)
    row = "| k8_vsat_p2_k4 | D2 | 17.5 | 5 | 4 | " + ("1 of 4" if block else "not stored")
    assert row + " | 1 | -2.00 |" in text
    assert "error-vector magnitude rule" in text
    # such a target is no failed search
    kinds = {k for g in summary["search_health"]["counts_by_group"].values() for k in g if g[k]}
    assert kinds <= {"d2c-miss"}
    assert not re.search(r"\{\w+\}", text)  # no placeholder left unfilled
    assert summary["checks"]["d3_below_d2"] == 0 and summary["checks"]["bound_violations"] == 0


def test_gaps_to_the_bounds_and_values_of_d4_carry_their_reservation(ruled):
    _, _, text, summary = ruled
    assert set(summary["evm_binds_in"]) == {"s8_nadir_p2_k4", "k8_vsat_p2_k4"}
    note = rep._bounds_note(summary["evm_binds_in"])
    assert "do not know the error-vector magnitude rule" in note and "obo3" not in note
    assert text.count(note) >= 2  # with the gaps and with the coverage
    assert rep.D4_EVM_NOTE in text
    assert rep._bounds_note([]) == ""


def test_a_target_closed_by_the_rule_is_marked_and_not_a_failed_search():
    d = full_point(3.0) | {"D2": {"feasible": False, "reason": rep.EVM_REASON}}
    assert rep._mark(d, "D2") == rep.NOT_ALLOWED
    assert rep._mark(d | {"D2": NONE}, "D2") == rep.NOT_FOUND
    assert [e for e in rep.search_health({"x": front({3.0: d})}) if e["design"] == "D2"] == []


def test_hollow_markers_and_clipping_misses_follow_both_rules():
    limits = {"emission": {"aclr_min_db": 24.0, "evm_max": RULE}}
    r = rec(0.0, 0.0, clip_db=3.0)
    sh = r["shaped"]
    for aclr, excess, hollow in ((24.1, 0.2, False), (24.1, 0.4, True), (23.99, -3.0, True)):
        sh |= {"aclr_db": aclr, "evm_max": RULE * 10 ** (excess / 20)}
        assert rep.marked_hollow(r, 0.0, 24.0, limits) is hollow
        assert bool(rep._d2c_misses(r, 0.0, 24.0, limits)) is hollow
    sh |= {"aclr_db": 24.1, "evm_max": 0.3}
    assert rep._d2c_misses(r, 0.0, 24.0, limits) == [
        "error-vector magnitude 30.0 % above 17.5 %",
    ]
    # the value alone is no rule: records of a run without it, or without a stored value
    assert not rep.marked_hollow(r, 0.0, 24.0, {"emission": {"evm_max": None}})
    assert rep._d2c_misses(r, 0.0, 24.0) == []
    # an active rule without a value, or with one that is no number, was not measured
    del sh["evm_max"]
    assert rep.marked_hollow(r, 0.0, 24.0, limits)
    assert rep._d2c_misses(r, 0.0, 24.0, limits) == ["error-vector magnitude not measured"]
    sh |= {"evm_max": 0.1, "aclr_db": float("nan")}
    assert rep._d2c_misses(r, 0.0, 24.0, limits) == ["leakage ratio not measured"]
    sh["aclr_db"] = 24.0
    assert not rep.marked_hollow(r, 0.0, 24.0, limits)
    sh["min_sindr_db"] = -0.05
    assert rep.marked_hollow(r, 0.0, 24.0, limits)


def test_sweep_sentence_names_the_rules_that_were_stored():
    def point(aclr, mask=3.0, evm=RULE):
        return {
            "limits": {"emission": {"aclr_min_db": aclr, "mask_delta_db": mask, "evm_max": evm}}
        }

    free = {"limits": {"emission": None}}
    both = rep.sweep_rules_text([free, point(16.0), point(24.0)])
    assert "the emission mask and the error-vector magnitude (at most 17.5 %) stay rules" in both
    assert "stays a rule" in rep.sweep_rules_text([point(16.0, evm=None)])
    assert rep.sweep_rules_text([free, point(16.0, None, None)]) == ""
    mixed = rep.sweep_rules_text([point(16.0), point(24.0, None, None)])
    assert "at 16 dB" in mixed and "no other rule at 24 dB" in mixed


def test_permitted_power_needs_no_point_of_d3_at_its_drive_limit():
    limits = {"ce_obo_db": 1.0, "p_out_gauss": lin(-3.4)}
    fr = front(
        {0.0: {"D3": rec(0.0, -4.0, at_drive_limit=0.7), "D4": rec(0.0, -2.0)}}, limits=limits
    )
    assert rep.permitted_power(fr) is None  # nothing stored that says what the signals radiate
    limits |= {"p_out_gauss_shaped": lin(-3.45), "p_out_ce_shaped": lin(-1.55)}
    p = rep.permitted_power(fr)
    assert p["shaped"]["ratio_db"] == pytest.approx([1.9, 1.9]) and p["source"] == "drive limits"


def test_paper_and_notes_report_the_ku_case_and_the_sensitivity(ruled):
    block, root, _, _ = ruled
    r = paper.Results(root)
    ku, own = "\n".join(paper._ku_text(r)), "\n".join(notes._ku_notes(r))
    assert (
        "leakage ratio of at least 24 dB, the out-of-band emission mask and an error-vector" in ku
    )
    assert "stopped by the leakage ratio at a drive of −0.90 dB" in ku
    assert "envelope by the emission mask at +5.00 dB" in ku
    assert "yayın maskesi (+5,00 dB)" in own
    assert "D4 is above D3" in ku and paper.CASE_TEXT["k8_vsat_p2_k4"] in ku
    assert paper.D4_EVM_NOTE in ku and notes.D4_EVM_NOTE in own
    assert "do not know this rule" in ku and "bu kuralı bilmez" in own
    assert ("binds at 1 of 4 points of D2, 1 of 5 points of D3, 0 of 5 points of D4" in ku) is block
    assert "no admissible design at 1 target of D2" in ku and "D2: 1" in own
    text, own = "\n".join(paper._sensitivity_text(r)), "\n".join(notes._sensitivity_notes(r))
    assert "contradicts its own assumption by 0.40 dB" in text and "0,40 dB çelişiyor" in own
    watts = [r.summary["sensitivity"][c]["p_sat_w"] for c in ("s8_nadir_p2_k4_obo3",)]
    assert f"({watts[0]:.2f} W)" in text
    # no text about cases that are not stored
    r.gaps = {paper.MAIN: r.gaps[paper.MAIN]}
    for part in (paper._ku_text, paper._sensitivity_text):
        assert part(r) == []
    assert notes._ku_notes(r) == [] and notes._sensitivity_notes(r) == []


def test_texts_state_the_rule_and_its_reservations_where_it_binds(stored):
    r, lim = copy.deepcopy(stored)
    cases = [c for c in paper.LIMITED if c in r.gaps]
    for c in cases:
        rules = scenarios.emission_limit("s8_nadir", mask=True, evm_max=RULE)
        r.front[c]["limits"]["emission"] = dataclasses.asdict(rules)
    one = {"rule": RULE, "targets": 6, "found": 5, "binding": 2, "stopped": [1.0]}
    one |= {"largest_measured": 0.17}
    r.summary["evm_rule"] = {c: {d: dict(one) for d in ("D2", "D3", "D4")} for c in cases}
    english, turkish = texts(r, lim)
    assert "error-vector magnitude of at most 17.5 % at every user" in english
    assert f"binds at {2 * len(cases)} of {5 * len(cases)} points of D2" in english
    assert "do not know this rule" in english and paper.D4_EVM_NOTE in english
    assert "%17,5 hata vektörü büyüklüğü" in turkish and notes.D4_EVM_NOTE in turkish
    assert "bu kuralı bilmez" in turkish
    # drive caps come from the other two rules, whatever the third one is
    assert paper.drive_limit_values(r) == paper.drive_limit_values()


def test_statements_about_the_searches_count_the_24_db_cases_alone(stored):
    r, lim = copy.deepcopy(stored)
    health = r.summary["search_health"]
    group = health["counts_by_group"][rep.LIMITED]
    group["d2c-miss"] = 3
    health["d2c_points_by_group"][rep.LIMITED] = 41
    health["counts"]["d2c-miss"], health["d2c_points"] = 977, 988
    english, turkish = texts(r, lim)
    assert "3 of 41 D2c points" in english
    assert "977" not in english and "988" not in english
    # the notes give the totals of all cases under that scope, and the share of each group
    assert "bütün durumlarda ve sınır taramasında" in turkish
    assert "Bulunan D2c noktası: 988" in turkish
    assert f"kaçıran D2c noktası: 977 ({notes.group_name(rep.LIMITED)} 3)" in turkish


def test_numbers_of_the_model_section_are_computed():
    lim = paper.drive_limit_values()
    numbers = paper.model_numbers(lim)
    raw = (paper.HERE / "sections_model.md").read_text()
    text = paper.section_file("sections_model.md", numbers)
    assert "{{" not in text and "extrapolation" not in raw
    p2 = lim["p2"]
    for key in ("p_g", "p_c", "ce_obo_db", "ratio_db", "drive_db"):
        assert "{{" + key + "}}" in raw and f"{p2[key]:.2f}" in text.replace("−", "-")
    band = study.drive_limits(pa.Rapp(2.0), scenarios.emission_limit("s8_nadir"))
    assert p2["p_g"] == pytest.approx(float(pa.output_power(pa.Rapp(2.0), band.p_gauss)))
    assert p2["ce_obo_db"] == pytest.approx(-20 * np.log10(band.a_out))
    limits = (paper.HERE / "sections_limits.md").read_text()  # this file is typed by hand
    assert f"{100 * waveform.EVM_QPSK:g} %" in limits and f"{paper.ACLR_DB:g} dB" in limits
    with pytest.raises(ValueError, match="no value for"):
        paper.section_file("sections_model.md", {})


CLAIMS = r"\bnovel(?!ty)|for the first time|\bwe are the first|\bfirst work\b|\bnew result|ilk kez"
MAKERS = r"\bAI\b|assistant|automated reader|language model|asistan|yapay zek"


def test_no_text_claims_novelty_or_says_who_wrote_it(stored):
    r, lim = stored
    english, turkish = texts(r, lim)
    parts = [english, turkish, paper.FRONT, (r.root / "RESULTS.md").read_text()]
    parts += [f.read_text() for f in paper.HERE.glob("sections_*.md")]
    for text in parts:
        assert not re.search(CLAIMS, text, re.I), re.search(CLAIMS, text, re.I)
        assert not re.search(MAKERS, text, re.I), re.search(MAKERS, text, re.I)


# ------------------------------------------------------------------ calibrated designs


def calibrate(record, gamma_db, sindr=0.03, evm=None, designs=3, factor=None, aim=0.0):
    """The record with a calibration measurement ``sindr`` (dB) above the target."""
    trial = {"sindr_aim_db": gamma_db, "sindr_measured_db": gamma_db + sindr, "gs": record["gs"]}
    trial |= {"evm_measured": evm or 0.2, "ok": True, "admissible": True}
    first = trial | {"evm_measured": 0.2, "gs": record["gs"] * lin(0.5), "admissible": False}
    cal = {"sindr_target_db": gamma_db, "sindr_aim_db": gamma_db + aim, "designs": designs}
    cal |= {"sindr_measured_db": gamma_db + sindr, "seconds": 7.0, "trials": [first, trial]}
    record["calibration"] = cal
    if evm is not None:
        record["evm"] = evm_block(True, evm)
    if factor is not None:
        record["amplitude_factor"] = factor
    return record


def calibrated_case(spec):
    """A case under the rule whose records carry calibrations.

    The reported blocks of D2 and D3 miss the target and the rule slightly. D4 has a lower amplitude
    at the third target and no design at the last, D2 has none at the second (rule) and the fourth
    (target). The first D3 is the D2 design. The block solver of the third D4 did not converge, and
    the fifth D3 lies outside the window.
    """
    fr = with_rule(stored_case(spec), True, 0.1)
    for i, p in enumerate(fr["points"]):
        g = p["gamma_db"]
        for name, record in p["designs"].items():
            base = name.split("@")[0]
            if base not in rep.CALIBRATED or not record["feasible"]:
                continue
            factor = None if base != "D4" else 0.9 if i == 2 else 1.0
            calibrate(record, g, evm=0.172, designs=2 + i, factor=factor)
            record["calibration"]["in_window"] = not (name == "D3" and i == 4)
            if base == "D3":
                record["taken"] = "D2" if i == 0 else "D3"
            if base == "D4":
                record |= {"converged": i != 2, "amplitude_resolution": 0.025 if i == 2 else None}
                record["block_sindr_measured_db"] = [g + 0.05, g - 0.02]
                record["block_evm_measured"] = [0.17, 0.181]
            if base == "D4" and i == 2:  # an admissible, dimmer design two steps of 0.025 above
                first, kept = record["calibration"]["trials"]
                dimmer = kept | {"gs": kept["gs"] * lin(-0.3), "amplitude_factor": 0.95}
                record["calibration"]["trials"] = [
                    first | {"amplitude_factor": 1.0},
                    kept | {"amplitude_factor": 0.9},
                    dimmer,
                    first | {"amplitude_factor": 0.975},
                ]
            if base != "D4":
                record["shaped"]["min_sindr_db"] = g - 0.04
        if i == 3:
            p["designs"]["D2"] = {"feasible": False, "reason": rep.SINDR_REASON}
        if i == 4:
            p["designs"]["D4"] = {"feasible": False, "reason": rep.EVM_REASON}
            p["designs"]["D4"]["amplitude_factor"] = None
    return fr


@pytest.fixture(scope="module")
def calibrated(tmp_path_factory):
    root = tmp_path_factory.mktemp("calibrated")
    (root / "data").mkdir()
    for spec in (MAIN_SPEC, KU_SPEC):
        fr = calibrated_case(spec)
        (root / "data" / f"front_{spec['name']}.json").write_text(json.dumps(fr))
    assert rep.main(["--data", str(root / "data"), "--out", str(root)]) == 0
    return root, (root / "RESULTS.md").read_text(), read(root / "summary.json")


def section(text, title):
    return text.partition(f"## {title}\n")[2].partition("\n## ")[0]


def test_stored_reasons_are_those_of_the_driver():
    assert (rep.EVM_REASON, rep.SINDR_REASON) == (study.EVM_REASON, study.SINDR_REASON)


def test_records_are_judged_on_the_calibration_measurement_where_they_have_one():
    limits = {"emission": {"aclr_min_db": 24.0, "evm_max": RULE}}
    r = calibrate(rec(3.0, -3.0), 3.0, sindr=0.02, evm=0.174)
    r["shaped"] |= {"min_sindr_db": 2.9, "evm_max": 0.19}
    assert not rep.marked_hollow(r, 3.0, 24.0, limits)
    # nothing is allowed for scatter there: a value just above the rule misses it
    for bad in ({"evm": 0.1751}, {"sindr": -0.02}):
        good = {"sindr": 0.02, "evm": 0.174}
        assert rep.marked_hollow(calibrate(r, 3.0, **good | bad), 3.0, 24.0, limits)
    old = {k: v for k, v in r.items() if k not in ("calibration", "evm")}
    assert rep.judged(old) == {"sindr_db": 2.9, "evm": 0.19} | dict.fromkeys(
        ("sindr_calibrated", "evm_calibrated"), False
    )
    assert rep.marked_hollow(old, 3.0, 24.0, limits)
    out = rep.leakage_misses({"x": front({3.0: {"D2": r, "D3": old}})})
    assert (out["D2"]["sindr_calibrated"], out["D2"]["sindr_missed"]) == (1, 1)  # the last ``bad``
    assert out["D2"]["sindr_worst_shortfall_db"] == pytest.approx(0.02)
    assert (out["D3"]["sindr_calibrated"], out["D3"]["sindr_missed"]) == (0, 1)
    assert out["D3"]["sindr_worst_shortfall_db"] == pytest.approx(0.1)


def test_report_counts_no_miss_of_calibrated_points_and_shows_the_reported_block(calibrated):
    _, text, summary = calibrated
    for e in (summary["leakage"]["designs"][d] for d in ("D2", "D3", "D4")):
        assert e["sindr_missed"] == e["evm_missed"] == 0
        assert e["sindr_calibrated"] == e["sindr_points"] == e["evm_calibrated"]
        assert e["sindr_largest_excess_db"] == pytest.approx(0.03)
        assert e["evm_reported_above"] == 1
    assert summary["leakage"]["designs"]["D3"]["sindr_reported_db"] == pytest.approx([-0.04] * 2)
    part = section(text, "Emission rules on the pulse-shaped points")
    assert "| emission limit | D3 | 5 | 5 | 0 | 0.000 | 0.03 | none | -0.04 |" in part
    assert summary["checks"]["calibration_violations"] == 0
    assert summary["checks"]["calibration_checked"] == 2 * (3 + 5 + 4 + 15)
    assert summary["evm_rule"]["s8_nadir_p2_k4"]["D3"]["largest_calibrated"] == 0.172


def test_report_states_the_effort_the_lower_amplitudes_and_the_reasons(calibrated):
    _, text, summary = calibrated
    cal = summary["calibration"]
    assert cal["infeasible_by_reason"] == {rep.EVM_REASON: 4, rep.SINDR_REASON: 2}
    d3 = cal["cases"]["s8_nadir_p2_k4"]["D3"]
    assert (d3["designs"], d3["seconds"], d3["found"]) == ([2, 4, 6], 35.0, 5)
    names = [["D4", "2.00", 0.9, 0.025], ["D4@dc0.60", "2.00", 0.9, 0.025]]
    assert cal["d4_lower_amplitude"] == [
        [s["name"], *n] for s in (KU_SPEC, MAIN_SPEC) for n in names
    ]
    part = section(text, "Calibration of D2, D3 and D4")
    for case, *row in cal["d4_lower_amplitude"]:
        tail = "0.95 | 0.47 | yes, illuminates less | yes"
        assert f"| {case} | {' | '.join(map(str, row))} | {tail} |" in part
    assert "At 4 of the 4 points below, the stored amplitude is the lowest one tried" in part
    assert "at 4 of them the illumination was still rising" in part
    assert "need not be the one that illuminates most" in part
    larger = {"factor": 0.95, "db": pytest.approx(20 * np.log10(0.95 / 0.9)), "admissible": True}
    assert cal["d4_next_larger_amplitude"][0][-1] == larger | {"lowest": True}
    fine = 0.1 / 2**study.AMPLITUDE_HALVINGS
    assert "it is not always that of the largest amplitude" in part
    assert f"an admissible design to {fine:g} of the full amplitude (0.22 to 0.27 dB" in part
    assert rep.BUDGET_TEXT in part and "It is no proof that none exists" in part
    assert f"| s8_nadir_p2_k4 | D2 | {rep.SINDR_REASON} | 1 | 5.00 |" in part
    assert f"| s8_nadir_p2_k4 | D4 | {rep.EVM_REASON} | 1 | 8.00 |" in part
    assert not re.search(r"\{\w+\}", text)


def test_report_shows_the_worst_block_of_a_kept_constant_envelope_design(calibrated):
    # pooled 0.03 dB above the target of -2 dB and 17.2 %; single blocks reach -0.02 dB and 18.1 %
    assert "| -1.97 | 17.2 | 3 | 1 | -2.02 | 18.1 |" in calibrated[1]
    head = "| D4 amplitude | D4 SINDR, worst block [dB] | D4 EVM, worst block [%] |"
    assert head in calibrated[1]


def test_reasons_about_the_bound_do_not_claim_a_search(calibrated):
    assert f'"{rep.UNDECIDED_REASON}"' in Path(study.__file__).read_text()
    part = section(calibrated[1], "Calibration of D2, D3 and D4")
    assert "no design was tried, and nothing is decided" in part
    assert "at a low target" not in calibrated[1]
    assert "`largest excess`" in part and "compared in symbol-rate illumination" in part


def test_report_lists_the_designs_that_need_a_remark(calibrated):
    _, text, summary = calibrated
    cal = summary["calibration"]
    part = section(text, "Calibration of D2, D3 and D4")
    names = [(s["name"], d) for s in (KU_SPEC, MAIN_SPEC) for d in ("D3", "D3@dc0.60")]
    assert cal["d3_taken_from_d2"] == [[*n, "-6.00"] for n in names]
    assert "| s8_nadir_p2_k4 | D3 | -6.00 |" in part
    case, name, at, factor, sindr, evm = cal["d4_not_converged"][0]
    assert (case, name, at, factor) == (KU_SPEC["name"], "D4", "2.00", 0.9)
    assert sindr == pytest.approx([0.05, -0.02]) and evm == [0.17, 0.181]
    assert "| s8_nadir_p2_k4 | D4 | 2.00 | 0.9 | 0.05, -0.02 | 17.0, 18.1 |" in part
    assert [row[:3] for row in cal["outside_window"]] == [
        [s["name"], "D3", "8.00"] for s in (KU_SPEC, MAIN_SPEC)
    ]
    assert "| s8_nadir_p2_k4 | D3 | 8.00 | 0.03 | 17.2 |" in part


def test_records_without_the_newer_keys_are_not_listed():
    p = full_point() | {"D3": calibrate(rec(0.0, -3.6), 0.0)}
    p["D4"] = calibrate(rec(0.0, -1.5), 0.0, evm=0.17, factor=1.0)
    fr = {"x": front({0.0: p})}
    md, summary = [], {}
    rep.report_calibration(fr, None, md, summary)
    cal, text = summary["calibration"], "\n".join(md)
    for key in ("d4_lower_amplitude", "d4_not_converged", "d3_taken_from_d2", "outside_window"):
        assert cal[key] == []
    assert "or the records do not say" in text and "at the full amplitude" in text


def test_loss_per_decibel_uses_only_trials_of_the_stored_design():
    """A D3 taken from D2 keeps the trials of its own search, and a record may have none."""
    fr = calibrated_case(MAIN_SPEC)
    before = rep._window_worth(fr, "D3")
    own = fr["points"][0]["designs"]["D3"]
    own["calibration"]["trials"][0]["gs"] = own["gs"] * lin(9.0)
    assert rep._window_worth(fr, "D3") == before
    for p in fr["points"]:
        if "calibration" in p["designs"]["D3"]:
            p["designs"]["D3"]["calibration"]["trials"] = []
    assert rep._window_worth(fr, "D3")["evm"] is None


def test_resolution_against_the_clipped_design_is_stated_beside_it(calibrated):
    _, text, summary = calibrated
    part = text.partition("### Differences in illumination at equal")[2].partition("###")[0]
    assert "is stated in the section on search health" in part
    note = rep._resolution_note(summary, equal_target=True)
    # from the amplitudes tried (0.9 and 0.95), not from the stored resolution of 0.025
    assert "next larger amplitude tried is up to 0.47 dB" in note and "of all cases" in note
    one = rep._resolution_note(summary, True, cases=("other",))
    assert "next larger" not in one and "of all cases" not in one


def test_records_without_trials_say_nothing_about_the_next_larger_amplitude():
    r = calibrate(rec(0.0, -1.5), 0.0, evm=0.17, factor=0.9)
    assert rep._next_larger(r) is None  # the trials do not carry their amplitude
    trials = r["calibration"]["trials"]
    r["calibration"]["trials"] = [
        t | {"amplitude_factor": f} for t, f in zip(trials * 2, (1.0, 0.8, 0.95, 0.9), strict=True)
    ]
    found = rep._next_larger(r)
    assert (found["factor"], found["admissible"], found["lowest"]) == (0.95, False, False)


def test_every_reason_for_ending_outside_a_window_is_named(calibrated):
    note = rep._resolution_note(calibrated[2], equal_target=True)
    for reason in (
        "does not act on it",
        "ended the search first",
        "the stored one illuminates more",
    ):
        assert reason in note


def test_the_searches_of_d2_and_d2c_are_compared_on_the_stored_points():
    pts = {}
    for g, (clip, diff) in enumerate(((None, -0.5), (None, 0.1), (3.0, 2.0))):
        pts[float(g)] = {"D2": rec(g, -3.0), "D2c": rec(g, -3.0 + diff, clip_db=clip)}
    pts[0.0] |= {"D2@dc0.60": rec(0.0, -4.0), "D2c@dc0.60": rec(0.0, -3.8, clip_db=None)}
    pts[1.0] |= {"D2@dc0.60": NONE, "D2c@dc0.60": rec(1.0, -3.8, clip_db=None)}
    facts = rep.d2c_against_d2({"x": front(pts)})
    assert (facts["free"]["n"], facts["free"]["below"], facts["capped"]["n"]) == (2, 1, 1)
    assert facts["free"]["smallest"] == pytest.approx(-0.5)
    assert facts["free"]["largest"] == pytest.approx(0.1)
    text = rep._d2c_against_d2_text(facts)
    assert (
        "1 of 2 points below D2, difference -0.50 dB (`x`, D2c, target 0.00 dB, "
        "SINDR 0.00 dB against D2) to 0.10 dB (`x`, D2c, target 1.00 dB, "
        "SINDR 0.00 dB against D2), median -0.20 dB;" in text
    )
    assert "all cases of both bands and the limit sweep" in text and "main S-band case" not in text
    main = rep.d2c_against_d2({"x": front(pts), rep.SENSITIVITY_BASE: front({1.0: pts[1.0]})})
    assert "in the main S-band case down to 0.10 dB (`s8_nadir_p2_k4`" in rep._d2c_against_d2_text(
        main
    )
    assert rep._d2c_against_d2_text({}) == ""


def test_the_scatter_of_d3_against_d2_is_taken_from_the_stored_points():
    d2, d3 = rec(0.0, -3.0), rec(0.0, -2.9)
    assert rep._d3_compared({"x": front({0.0: {"D2": d2, "D3": d3}})}) == rep.D3_COMPARED
    capped = {"D2@dc0.45": rec(0.0, -3.0), "D3@dc0.45": rec(0.0, -3.075)}
    text = rep._d3_compared({"x": front({0.0: {"D2": d2, "D3": d3} | capped})})
    assert "at 1 of 2 pairs of D2 and D3 designs made for the same target" in text
    assert "by up to 0.08 dB (`x`, D3@dc0.45" in text
    assert "without a DC cap at no pair" in text and "same symbols" in text
    assert "not resolved" not in text


def test_the_report_says_where_d2_exceeds_the_aim_of_its_calibration():
    a = calibrate(rec(0.0, -3.0), 0.0)
    b = calibrate(rec(5.0, -3.0), 5.0, aim=-4.0)
    text = rep._above_aim_text(front({0.0: {"D2": a}, 5.0: {"D2": b}}))
    assert "at 1 of 2 points its own symbol-rate SINDR" in text and "by up to 4.0 dB" in text
    assert rep._above_aim_text(front({0.0: {"D2": a}})) == ""


def test_the_band_of_the_test_signal_is_not_offered_as_that_of_the_designs(calibrated):
    part = section(calibrated[1], "Emission rules on the pulse-shaped points")
    assert rep.ONE_SIDED in part and rep.ONE_SIDED_KU in part and rep.ONE_SIDED_S in part
    assert "for D4 in the main Ku-band case separate runs found" in part
    assert "a design can scatter more" not in part and "one block scatters more" not in part
    # the runs behind the numbers belong to two cases; other cases get the general statement only
    d4 = {"points": 1, "short": 0, "largest_shortfall_db": 0.0, "largest_shortfall_at": None}
    d4 |= {"largest_cost_db": 0.0, "not_measured": 0, "evm_above": 0, "not_ranked": 0}
    other = {"y": d4 | {"designs": {"D4": d4 | {"block": None, "band": None, "test_signal": "ce"}}}}
    md = []
    rep.write_emission_readings(other, md)
    text = "\n".join(md)
    assert rep.ONE_SIDED in text and "Separate runs" not in text


def test_the_spread_over_seeds_is_stated_only_with_the_cases_it_was_measured_in(calibrated):
    part = calibrated[1].partition("### Seeds and block sizes")[2].partition("\n## ")[0]
    assert rep.SEED_SPREAD in part and "was not measured" not in part
    md = []
    rep._report_settings({"x": calibrated_case(MAIN_SPEC)}, md)
    assert rep.SEED_SPREAD not in "\n".join(md)


def test_the_counts_of_d2c_say_that_points_under_a_dc_cap_are_in_them():
    def text(*fronts):
        md = []
        rep._report_settings({fr["spec"]["name"]: fr for fr in fronts}, md)
        return "\n".join(md)

    one, ku = calibrated_case(MAIN_SPEC), calibrated_case(KU_SPEC)
    n = {k: sum("D2c" in p["designs"] for p in fr["points"]) for k, fr in (("s", one), ("k", ku))}
    plain = text(one, ku)
    assert "with and without a DC cap" not in plain
    assert plain.count("D2c is searched on one block") == 1  # once, then the groups
    assert f"{n['s'] + n['k']} of {n['s'] + n['k']} points passed on it" in plain
    assert "Points that passed, by group: " in plain and f"Ku band {n['k']} of {n['k']}" in plain
    ku["points"][0]["designs"]["D2c@dc0.60"] = copy.deepcopy(ku["points"][0]["designs"]["D2c"])
    capped = text(one, ku)
    assert "The D2c points are counted here with and without a DC cap" in capped
    assert f"Ku band {n['k'] + 1} of {n['k'] + 1}" in capped
    assert "by group" not in text(one)


def test_the_position_of_the_cell_is_that_of_the_scenario():
    assert rep.cell_text("s8_nadir") == rep.cell_text("k8_vsat") == "nadir cell"
    for key in ("s8_mid", "s16_mid"):
        assert rep.cell_text(key) == f"cell at {scenarios.REFERENCE[key][2]:g}° elevation"
    assert rep.cell_text("s8_mid") == "cell at 50° elevation"


def missing(gamma_db, reason=None, **trials):
    """A record without a design; ``trials``: the SINDR (dB) of its one design."""
    trial = {"ok": True} | {f"sindr_{k}_db": v for k, v in trials.items()}
    out = {"feasible": False, "calibration": {"designs": 1, "seconds": 1.0, "trials": [trial]}}
    return out | ({} if reason is None else {"reason": reason})


def test_a_missing_d4_beside_a_linear_design_is_listed_whatever_its_reason():
    d4 = missing(3.0, model=2.9, measured=2.5)
    pts = {
        3.0: full_point(3.0) | {"D4": d4},
        4.0: full_point(4.0) | {"D4": d4 | {"reason": rep.SINDR_REASON}, "D2": NONE},
        5.0: full_point(5.0) | {"D4": d4 | {"reason": rep.EVM_REASON}},
        6.0: full_point(6.0) | {"D4": d4, "D2": NONE, "D3": NONE},
    }
    fr = {"x": front(pts)}
    found = {e["gamma_db"]: e for e in rep.search_health(fr) if e["design"] == "D4"}
    assert {g: e["kind"] for g, e in found.items()} == dict.fromkeys((3.0, 4.0, 5.0), "d4-missing")
    assert found[3.0]["detail"] == "1 design, 0.50 dB short as measured"
    assert found[5.0]["detail"] == f"1 design, {rep.EVM_REASON}"
    md = []
    rep.report_health(fr, None, md, {})
    assert "D4 has no point at a higher target either" in "\n".join(md)
    fr = {"x": front(pts | {7.0: full_point(7.0)})}
    md = []
    rep.report_health(fr, None, md, {})
    assert "D4 has no point at a higher target either" not in "\n".join(md)


def test_a_point_just_missed_at_symbol_rate_is_called_an_outcome_of_the_calibration():
    def note(model):
        p = {"D1g": bound(3.0, -2.0), "D4": missing(3.0, model=model, measured=2.35)}
        found = rep.search_health({"x": front({3.0: p}, max_min_db={"D4": 3.1})})
        assert [e["kind"] for e in found] == ["max-min"]
        return rep._max_min_note(found)

    text = note(2.9965)
    assert "is a symbol-rate value" in text and "ordinary outcomes of the calibration" in text
    assert "at most 0.004 dB below the target at symbol rate and 0.65 dB below it" in text
    assert note(2.0) == ""  # a design far off its own aim is not explained that way


def test_the_overdrive_cap_is_no_end_of_a_search_range():
    fr = d2c_front((4.0, {"drive": True}, True), (4.0, {"drive": True, "clip": True}, True))
    for p, drive in zip(fr["points"], (9.9, 9.7), strict=True):
        p["designs"]["D2c"]["mean_drive_db"] = drive
    summary, md = {}, []
    rep.report_health({"x": fr}, None, md, summary)
    health = summary["search_health"]
    assert (health["counts"]["edge"], health["d2c_at_overdrive_cap"]) == (1, 2)
    assert [e["detail"] for e in health["list"]] == ["clip"]
    # the lower end of the drive range does limit the search
    fr["points"][0]["designs"]["D2c"]["mean_drive_db"] = -11.8
    assert [e["detail"] for e in rep.search_health({"x": fr})] == ["drive", "clip"]


def test_rejections_by_the_evaluator_are_read_from_its_own_verdict():
    def d3(*verdicts):
        starts = [{"solver_feasible": s, "feasible": f} for s, f in verdicts]
        return missing(0.0, rep.SINDR_REASON, model=-0.5, measured=-0.4) | {"starts": starts}

    # the evaluator accepts what the solver reached; the design falls short after pulse shaping
    c = checks(full_point() | {"D3": d3((True, True), (False, False))})
    assert (c["d3_starts_solved"], c["d3_starts_rejected"], c["d3_evaluator_rejections"]) == (
        1,
        0,
        0,
    )
    assert (c["d3_without_design"], c["d3_short_as_measured"], c["d3_none_made"]) == (1, 1, 0)
    c = checks(full_point() | {"D3": d3((True, False), (True, False))})
    assert (c["d3_starts_rejected"], c["d3_evaluator_rejections"]) == (2, 1)
    c = checks(full_point() | {"D3": d3((True, False), (True, True))})
    assert (c["d3_starts_rejected"], c["d3_evaluator_rejections"]) == (1, 0)


def test_scatter_of_the_reported_block_is_taken_from_the_data(calibrated):
    _, text, summary = calibrated
    e = summary["leakage"]["designs"]["D3"]
    lo, hi = e["evm_scatter"]
    assert hi == pytest.approx(e["evm_reported_largest"] / 0.172 - 1.0) and lo <= hi
    assert "by up to about 6 % of its value" in text


def test_a_target_not_measured_has_its_own_mark_and_is_no_failed_search(calibrated):
    _, text, summary = calibrated
    d = full_point(3.0) | {"D2": {"feasible": False, "reason": rep.SINDR_REASON}}
    assert rep._mark(d, "D2") == rep.NOT_REACHED
    found = rep.search_health({"x": front({3.0: d}, max_min_db={"D2": 5.0})})
    assert found == []  # D3 has a point, but the calibration of D2 decided, not its search
    d["D2"]["reason"] = "no design"
    found = rep.search_health({"x": front({3.0: d}, max_min_db={"D2": 5.0})})
    assert [e["kind"] for e in found] == ["max-min"]
    assert summary["search_health"]["counts_by_group"][rep.LIMITED]["max-min"] == 0
    assert "`EVM` and `SINDR` mark targets for which designs were made" in text


def test_resolution_of_the_calibration_is_stated_where_differences_are_quoted(calibrated):
    _, text, summary = calibrated
    w = summary["calibration"]["window_worth"]["s8_nadir_p2_k4"]["D3"]
    # straight front: 0.1 dB of illumination per bit/s/Hz, times the window of 0.1 dB
    slopes = [
        0.1 * (rate(b) - rate(a)) / (b - a) for a, b in ((-6.0, -2.0), (-2.0, 2.0), (5.0, 8.0))
    ]
    assert w["sindr"][1] == pytest.approx(0.1 * max(slopes), rel=0.05)
    # 0.5 dB of illumination for the step from 0.2 to 0.172
    window = -20 * np.log10(1 - study.EVM_CLOSE)
    assert w["evm"][0] == pytest.approx(0.5 * window / (20 * np.log10(0.2 / 0.172)))
    assert w["scatter"] == pytest.approx(0.07)
    assert text.count("Resolution: the calibration of D2, D3 and D4") >= 3
    assert (
        "are not resolved"
        in text.partition("### Differences in illumination at equal")[2].partition("###")[0]
    )
    equal = rep._resolution_note(summary, equal_target=True)
    assert "for the SINDR window" in equal and "At equal rate" not in equal


def test_files_without_a_calibration_get_no_such_statement(ruled, new_cases):
    for text, summary in (ruled[2:], new_cases[1:]):
        assert summary["calibration"]["cases"] == {}
        assert "Resolution:" not in text and "## Calibration of" not in text
        assert "calibration measurement above" not in text
    assert rep._resolution_note({}, True) == ""


def test_bounds_are_compared_at_the_symbol_rate_sindr_of_a_calibrated_design():
    def low(g, gs, own):
        return calibrate(rec(g, gs, min_sindr_db=own), g)

    lower = full_point(-2.0)
    lower["D1g"], lower["D1c"] = bound(-2.0, -2.0), bound(-2.0, -1.0)
    # 1 dB below its target the design may exceed the bound at the target, not that at -2 dB
    points = {-2.0: lower, 0.0: full_point() | {"D2": low(0.0, -3.0, -1.0)}}
    points[0.0]["D3"] = low(0.0, -2.9, -1.0)
    out = rep.check_points({"x": front(points)})
    assert out["failures"] == 0 and out["bound_at_lower_target"] == 4
    points[0.0]["D3"] = low(0.0, -1.9, -1.0)
    assert rep.check_points({"x": front(points)})["gauss_bound_violations"] == 1
    # without a lower target there is nothing to compare with, and that is counted
    out = rep.check_points({"x": front({0.0: points[0.0]})})
    assert out["bound_without_lower_target"] == 4 and out["gauss_bound_checked"] == 0


def test_d3_below_d2_is_always_a_defect_where_d2_was_a_candidate():
    d2 = calibrate(rec(0.0, -3.7, min_sindr_db=-0.5), 0.0, evm=0.172)
    d3 = calibrate(rec(0.0, -3.8), 0.0, evm=0.172)
    out = checks(full_point() | {"D2": d2, "D3": d3})  # older record under a binding rule
    assert (out["d3_below_d2"], out["d3_below_d2_evm"]) == (0, 1)
    assert (out["d3_checked"], out["d3_checked_evm"]) == (1, 1)
    for new in (d3 | {"taken": "D3"}, NONE | {"taken": None}):
        out = checks(full_point() | {"D2": d2, "D3": new})
        assert (out["d3_below_d2"], out["d3_below_d2_evm"], out["failures"]) == (1, 0, 1)
        assert (out["d3_checked"], out["d3_checked_evm"]) == (1, 0)


def test_the_row_of_older_records_is_left_out_without_any(ruled, calibrated):
    row = "The same in records made without D2 as a candidate of D3"
    assert row not in calibrated[1]  # every D3 there had D2 as a candidate
    block, _, text, summary = ruled
    assert (summary["checks"]["d3_checked_evm"] > 0) == (row in text) == block


def test_a_stored_point_that_misses_its_calibration_fails_the_checks():
    limits = {"emission": {"aclr_min_db": 24.0, "evm_max": RULE}}
    for bad in ({"sindr": -0.02}, {"evm": 0.18}):
        d = full_point() | {"D4": calibrate(rec(0.0, -1.5), 0.0, **bad)}
        out = rep.check_points({"x": front({0.0: d}, limits=limits)})
        assert (out["calibration_checked"], out["calibration_violations"]) == (1, 1)
        assert out["failures"] == 1


def test_test_signals_are_driven_as_far_as_the_drive_caps():
    """A rule on the error-vector magnitude that they miss changes neither drive nor value."""
    amp, rules = pa.Rapp(2.0), waveform.EmissionLimit(aclr_min_db=24.0)
    strict = dataclasses.replace(rules, evm_max=0.05)
    measure = dataclasses.replace(rules, mask_delta_db=3.0)
    free, with_evm = (exp._test_signals(amp, lim, measure) for lim in (rules, strict))
    assert free == with_evm
    assert free["gaussian"]["evm"] > 0.05
    caps = study.drive_limits(amp, strict)
    assert free["gaussian"]["drive_db"] == pytest.approx(exp._db(caps.p_gauss), abs=1e-9)


def test_scripts_keep_the_precoders_of_the_calibrated_designs():
    spec = exp.front_specs(quick=True)[0] | {"aclr": None}
    scn, limits = exp._scenario(spec), exp._limits(spec)
    before = study._evaluated
    records, w = exp._point_with_precoders(scn, spec, -6.0, limits, ("D2", "D3"))
    assert study._evaluated is before
    for name in ("D2", "D3"):
        r = records[name]
        assert r["feasible"]
        ev = exp.evaluate(scn, w[name])
        assert ev.sensing_gain / scn.n**2 == pytest.approx(r["gs"], rel=1e-9)
        sindr, evm = study.calibration_values(scn, w[name], spec["shaped_symbols"], exp.SEED)
        measured = r["calibration"]["sindr_measured_db"]
        assert exp._db(sindr) == pytest.approx(measured, abs=1e-9)
        req = exp._requirements(-6.0, limits, sindr, evm)
        assert req["meets_target"] and req["meets_rule"] is None
        kept = [t for t in r["calibration"]["trials"] if t["sindr_measured_db"] == measured]
        assert req["evm_measured"] == pytest.approx(kept[0]["evm_measured"])


def test_precoders_are_put_back_after_an_error(monkeypatch):
    def broken(*args, **kwargs):
        raise RuntimeError("stop")

    monkeypatch.setattr(study, "point", broken)
    before = study._evaluated
    with pytest.raises(RuntimeError, match="stop"):
        exp._point_with_precoders(None, {}, 0.0, None, ("D2",))
    assert study._evaluated is before


def test_requirements_follow_the_rules_of_the_case(s_band):
    lim = s_band[1]
    with_evm = dataclasses.replace(lim, emission=dataclasses.replace(lim.emission, evm_max=RULE))
    without = dataclasses.replace(lim, emission=dataclasses.replace(lim.emission, evm_max=None))
    req = exp._requirements(3.0, with_evm, lin(2.98), 0.176)
    assert (req["meets_target"], req["meets_rule"], req["rule"]) == (False, False, RULE)
    req = exp._requirements(3.0, without, lin(3.0), 0.5)
    assert (req["meets_target"], req["meets_rule"], req["rule"]) == (True, None, None)


def test_pattern_worker_uses_the_calibrated_designs_and_names_the_missing(monkeypatch):
    spec = {"key": "s8_fixed", "p": 2.0, "users_bw": [[-0.9, 0.0], [0.9, 0.0]], "aclr": None}
    spec |= {"target_bw": [2.7, 0.0], "shaped_symbols": 256}
    w = 0.02 * np.ones((64, 4))
    for w2, w3, missing in (
        (None, w, {"D2": rep.EVM_REASON}),
        (w, None, {"D3": "no design found"}),
        (w, w, {}),
    ):
        records = {"D2": {"reason": rep.EVM_REASON} if w2 is None else {}, "D3": {}}
        given = (records, {"D2": w2, "D3": w3})
        monkeypatch.setattr(exp, "_point_with_precoders", lambda *args, given=given: given)
        out = exp._work_pattern(spec, 4.0, 5)
        assert out["missing"] == missing
        kept = {n for n, x in given[1].items() if x is not None}
        assert {n for n in out["designs"] if not n.startswith("D2 naive")} == kept
        gs = {out["designs"][n]["gs"] for n in kept}
        assert len(gs) == 1  # the precoder that was given, not another design


@pytest.mark.parametrize("calibrated_d4", [True, False])
def test_robustness_worker_passes_on_what_the_calibration_ended_with(monkeypatch, calibrated_d4):
    """Aim, limit on the error-vector magnitude and amplitude of the constant-envelope blocks."""
    spec = {"key": "s8_nadir", "p": 2.0, "n_users": 2}
    blocks, fed = [], []

    def solve(scn, aim, n_symbols, rng, **settings):
        blocks.append((aim, settings["a_out"], settings["evm_max"]))
        ones = np.ones(2)
        info = {"feasible": True, "seconds": 0.0}
        given = {"sensing_gain": 1.0, "sindr": ones, "evm": 0.1 * ones, "info": info}
        given |= {"gain": ones, "evm_gain": ones, "symbols": ones, "y": ones}
        return SimpleNamespace(**given, a_out=settings["a_out"])

    def backoff(scn, aim, *args, **settings):
        fed.append((aim, settings["evm_max"]))
        return (None,)

    def pooled(scn, some):
        return SimpleNamespace(feasible=True, sensing_gain=1.0, sindr=np.ones(2), blocks=some)

    records = {"D2": {"feasible": True, "calibration": {"sindr_aim_db": 0.4}}, "D3": {}}
    records["D2"]["evm"] = {"design_limit": 0.16}
    records["D4"] = {"feasible": False, "amplitude_factor": None}
    if calibrated_d4:
        records["D4"] = {"feasible": True, "calibration": {"sindr_aim_db": 0.3}}
        records["D4"] |= {"evm": {"design_limit": 0.15}, "amplitude_factor": 0.9}
    given = (records, {"D2": None, "D3": None})
    monkeypatch.setattr(exp, "_point_with_precoders", lambda *args: given)
    monkeypatch.setattr(exp, "solve_first_order", lambda *a, **k: SimpleNamespace(w=None))
    monkeypatch.setattr(exp, "solve_constant_envelope", solve)
    monkeypatch.setattr(exp, "best_backoff", backoff)
    monkeypatch.setattr(exp, "pool", pooled)
    monkeypatch.setattr(study, "shaped_blocks", lambda *args: {})
    monkeypatch.setattr(study, "_shaped", lambda *args: {})
    out = exp._work_robustness(spec, 0.0, True)
    full = exp._limits(spec).a_out
    aim, factor, limit = (0.3, 0.9, 0.15) if calibrated_d4 else (0.0, 1.0, None)
    assert len(blocks) == 7  # two lengths, three more blocks to pool, two alphabets
    for got in blocks:
        assert got[:2] == pytest.approx((lin(aim), factor * full)) and got[2] == limit
    settings = out["constant_envelope"]["settings"]
    assert settings["sindr_aim_db"] == pytest.approx(aim)
    assert (settings["amplitude_factor"], settings["evm_limit"]) == (factor, limit)
    assert settings["calibrated"] is calibrated_d4
    assert fed == [(pytest.approx(lin(0.4)), 0.16)]


# ------------------------------------------------------------------ readings against the rules


AMP = pa.Rapp(2.0)
S_RULES = waveform.EmissionLimit(24.0, 3.0, RULE, occupancy=0.954)
KU_RULES = waveform.EmissionLimit(16.0, 3.0, RULE, occupancy=0.983)


@pytest.mark.parametrize(
    ("rules", "kind", "rule", "short"),
    [(S_RULES, "gaussian", "aclr", 1.0), (KU_RULES, "ce", "mask", 0.65)],
)
def test_cost_is_the_output_power_given_up_to_gain_the_shortfall(rules, kind, rule, short):
    signal = emission.Signal(AMP, rules, kind)
    free = dataclasses.replace(rules, evm_max=None)
    assert signal.cap_db == pytest.approx(exp._db(waveform.compliant_drive(AMP, free, kind)))

    def margin(drive_db):
        return waveform.stream_margins(AMP, lin(drive_db), free, kind)[rule]

    low, high = signal.cap_db - 3.0, signal.cap_db
    goal = margin(high) + short
    for _ in range(10):
        mid = (low + high) / 2
        low, high = (mid, high) if margin(mid) >= goal else (low, mid)
    n = waveform.MASK_TEST_SYMBOLS
    power = [
        exp._db(waveform.shaped_output_power(AMP, lin(d), kind, n_symbols=n))
        for d in (signal.cap_db, low)
    ]
    cost = emission.cost_db(signal, rule, short)
    assert cost == pytest.approx(power[0] - power[1], abs=0.005) and cost > 0.05
    assert emission.cost_db(signal, rule, 0.0) == 0.0
    assert emission.cost_db(signal, rule, 500.0) == np.inf


def test_a_reading_is_met_short_or_not_measured():
    signal = emission.Signal(AMP, KU_RULES, "ce")
    cost = emission.cost_db(signal, "mask", 0.65)

    def judge(aclr=16.0, mask=0.0, evm=RULE, **kwargs):
        shaped = {"aclr_db": aclr, "mask_margin_db": mask}
        return emission.judge(shaped, signal, evm, **kwargs)

    # exactly at every rule: met, and nothing is allowed below it
    assert judge() == {"short": {}, "evm_above": False, "not_measured": [], "met": True} | {
        "cost_db": 0.0,
        "ranked": True,
    }
    out = judge(mask=-0.65)
    assert (out["met"], out["ranked"], out["cost_db"]) == (False, True, cost)
    assert out["short"] == {"mask": 0.65}
    # the margin that tells two designs apart decides, on both sides of the cost
    assert not judge(mask=-0.65, tie_db=cost)["ranked"]
    assert judge(mask=-0.65, tie_db=1.001 * cost)["ranked"]
    assert not judge(mask=-6.0)["ranked"]
    assert judge(aclr=15.999)["short"] == {"aclr": pytest.approx(0.001)}
    # two shortfalls: the larger cost counts
    assert judge(aclr=15.9, mask=-0.65)["cost_db"] == cost
    assert judge(aclr=12.0, mask=-0.65)["cost_db"] == emission.cost_db(signal, "aclr", 4.0) > cost
    assert judge(evm=1.0001 * RULE)["evm_above"] and not judge(evm=1.0001 * RULE)["ranked"]
    assert judge(evm=1.02 * RULE, evm_tol_db=0.3)["met"]
    for bad in (None, float("nan"), float("inf")):
        for name in ("aclr", "mask", "evm"):
            out = judge(**{name: bad})
            assert out["not_measured"] == [name] and not out["met"] and not out["ranked"]
            assert out["cost_db"] == 0.0
    # without a rule there is nothing to measure
    none = emission.Signal(AMP, waveform.EmissionLimit(16.0), "ce")
    assert emission.judge({"aclr_db": 16.0}, none)["met"] and emission.judge({}, None)["ranked"]


def test_short_blocks_of_the_test_signal_scatter_around_the_rule():
    signal = emission.Signal(AMP, KU_RULES, "ce")
    short, long = (emission.band(signal, (64, 1, n), tuple(range(8))) for n in (96, 1536))
    assert set(short) == {"aclr", "mask"}
    for values in (*short.values(), *long.values()):
        assert values == sorted(values)
    assert short["mask"][2] - short["mask"][0] > long["mask"][2] - long["mask"][0]
    assert short["mask"][1] < long["mask"][1]  # the smallest margin over the mask reads low
    assert long["mask"][1] == pytest.approx(0.0, abs=0.1)  # at the cap this rule has none left
    # blocks follow each other in one waveform
    joined = emission.band(signal, (64, 4, 384), tuple(range(8)))
    assert joined == long


def test_readings_of_a_case_are_counted_and_printed_alike(new_cases):
    root, text, summary = new_cases
    readings = summary["emission_readings"]
    assert set(readings) == {f"s8_nadir_p2_k4{x}" for x in ("", "_obo3", "_obo7")} | {
        "k8_vsat_p2_k4"
    }
    main, ku = readings["s8_nadir_p2_k4"], readings["k8_vsat_p2_k4"]
    assert (main["points"], main["short"], main["largest_shortfall_db"]) == (20, 0, 0.0)
    # 15 dB against 16 dB, five targets of four designs; the capped copies are not counted
    assert (ku["points"], ku["short"], ku["not_ranked"]) == (20, 20, 0)
    assert ku["largest_shortfall_db"] == pytest.approx(1.0)
    assert ku["largest_shortfall_at"][1] == "aclr"
    costs = {d: e["largest_cost_db"] for d, e in ku["designs"].items()}
    assert ku["largest_cost_db"] == max(costs.values()) == costs["D2"] > costs["D4"] > 0
    assert ku["designs"]["D4"]["test_signal"] == "ce" != ku["designs"]["D2"]["test_signal"]
    d2c = ku["designs"]["D2c"]
    assert d2c["block"] == [64, 1, 1024] and set(d2c["band"]) == {"aclr", "mask"}
    line = "- `k8_vsat_p2_k4`: 20 of 20 stored designs read short of a rule, by up to 1.00 dB"
    assert line in text
    # the function both reports use, on the same file: the same numbers
    fr = read(root / "data" / "front_k8_vsat_p2_k4.json")
    assert json.loads(json.dumps(rep.emission_readings(fr))) == ku
    fr["points"][0]["designs"]["D4"]["shaped"]["mask_margin_db"] = float("nan")
    fr["points"][1]["designs"]["D4"]["shaped"]["aclr_db"] = 1.0
    d4 = rep.emission_readings(fr)["designs"]["D4"]
    assert (d4["not_measured"], d4["not_ranked"], d4["short"]) == (1, 2, 5)
    assert d4["largest_shortfall_at"] == ["D4", "aclr", -2.0]
    assert rep.emission_readings({"spec": {"aclr": None}, "points": fr["points"][:0]}) is None


def test_texts_say_which_requirements_the_checked_designs_meet():
    old = {"a": {"designs": {"D2": {}}}}
    assert "neither the pulse-shaped SINDR nor" in rep.pattern_requirements(old)
    met = {"rule": RULE, "meets_target": True, "meets_rule": True}
    new = {"a": {"designs": {"D2": {"requirements": met}}, "missing": {"D3": rep.EVM_REASON}}}
    text = rep.pattern_requirements(new)
    assert "at most 17.5 %" in text and f"D3 in `a` ({rep.EVM_REASON})" in text
    assert rep._meets(met | {"meets_rule": False}) == "target met, rule missed"
    assert rep._meets(met | {"meets_rule": None}) == "target met"

    assert "drive caps alone" in rep.robustness_requirements({})
    good = {"feasible": True, "calibration": {"sindr_measured_db": 0.03}}
    good |= {"evm": {"calibration_measured": 0.171}}
    settings = {"calibrated": True, "sindr_aim_db": 0.4, "evm_limit": 0.16}
    r = {"evm_rule": RULE, "constant_envelope": {"settings": settings | {"amplitude_factor": 0.9}}}
    r["calibrated"] = {"D2": good, "D3": {"feasible": False, "reason": rep.SINDR_REASON}}
    text = rep.robustness_requirements(r)
    assert "D2 0.03 dB and 17.1 %" in text and f"D3 ({rep.SINDR_REASON})" in text
    assert "0.9 times the amplitude" in text and "are not calibrated again" in text
    settings["calibrated"] = False
    r["constant_envelope"]["settings"]["calibrated"] = False
    assert "not held to the target" in rep.robustness_requirements(r)


def test_a_dash_of_the_sweep_says_what_the_search_did():
    trials = [{"sindr_measured_db": None}, {"sindr_measured_db": 2.5}, {"sindr_measured_db": 2.95}]
    lost = NONE | {"reason": rep.SINDR_REASON, "calibration": {"trials": trials}}
    d = {
        "D1g": NONE | {"infeasible_certified": True},
        "D1c": bound(3.0, -1.0),
        "D2": lost,
        "D4": lost,
    }
    limits = {"emission": {"aclr_min_db": 35.0}}
    data = {"points": {"35_3": {"gamma_db": 3.0, "limits": limits, "designs": d}}}
    text = rep._sweep_dashes_text(data)
    assert (
        "D2 at 35 dB, target 3 dB (no design of D1g, certified; best measured SINDR 2.95 dB)"
        in text
    )
    assert "D4 at" not in text  # its bounds have a design: the mark SINDR stands in the table
    d["D1g"] = bound(3.0, -1.0)
    assert rep._sweep_dashes_text(data) == ""


def test_a_dash_of_the_fronts_says_what_the_search_did(tmp_path):
    fr = stored_case(MAIN_SPEC)
    d = fr["points"][-1]["designs"]
    d["D1g"] = NONE | {"infeasible_certified": True}
    trials = {"trials": [{"sindr_measured_db": 7.25}], "designs": 1, "seconds": 1.0}
    d["D2"] = d["D2@dc0.60"] = NONE | {"reason": rep.SINDR_REASON, "calibration": trials}
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / f"front_{fr['spec']['name']}.json").write_text(json.dumps(fr))
    assert rep.main(["--data", str(tmp_path / "data"), "--out", str(tmp_path)]) == 0
    text = section((tmp_path / "RESULTS.md").read_text(), "Tables of every case")
    for name in ("D2", "D2@dc0.60"):
        assert (
            f"{name} in `s8_nadir_p2_k4`, target 8.00 dB (no design of D1g, certified; best "
            "measured SINDR 7.25 dB)"
        ) in text


def test_the_ku_introduction_names_every_rule(ruled, new_cases):
    _, _, text, _ = ruled
    assert "Rules: RULES, error-vector magnitude at most 17.5 %." in text
    assert "Rules: RULES. The" in new_cases[1]  # no such rule stored


# ------------------------------------------------------------------ the 16QAM limit


def tighter(fr, loss_db=0.5):
    """The same case under the 16QAM limit: every design ``loss_db`` darker, no D2c."""
    fr = copy.deepcopy(fr)
    fr["limits"]["emission"]["evm_max"] = waveform.EVM_16QAM
    for p in fr["points"]:
        p["designs"] = {n: r for n, r in p["designs"].items() if not n.startswith("D2c")}
        for name, r in p["designs"].items():
            if name not in rep.BOUNDS and r["feasible"]:
                r["gs"] *= lin(-loss_db)
                r["shaped"]["gs_matched"] *= lin(-loss_db)
    return fr


def two_limits(root, change=lambda fr: fr):
    main_case, ku = (stored_case(s) for s in (MAIN_SPEC, KU_SPEC))
    for fr in (main_case, ku):
        fr["limits"]["emission"]["evm_max"] = waveform.EVM_QPSK
    for folder, make in (
        ("data", lambda fr: fr),
        ("data_evm16qam", lambda fr: change(tighter(fr))),
    ):
        (root / folder).mkdir()
        for fr in (main_case, ku):
            path = root / folder / f"front_{fr['spec']['name']}.json"
            path.write_text(json.dumps(make(fr)))
    assert rep.main(["--data", str(root / "data"), "--out", str(root)]) == 0
    text = section((root / "RESULTS.md").read_text(), rep.EVM16_TITLE.strip("#\n "))
    return text, read(root / "summary.json")


def test_the_16qam_section_sets_both_limits_side_by_side(tmp_path):
    def last_point_lost(fr):
        fr["points"][-1]["designs"]["D4"] = NONE | {"reason": rep.EVM_REASON}
        return fr

    text, summary = two_limits(tmp_path, last_point_lost)
    assert (tmp_path / "fig_evm16qam.png").exists() and "](fig_evm16qam.png)" in text
    assert list(summary["evm16qam"]) == ["s8_nadir_p2_k4", "k8_vsat_p2_k4"]
    f = summary["evm16qam"]["s8_nadir_p2_k4"]
    assert f["evm_max"] == {"qpsk": 0.175, "16qam": 0.125} and f["same_but_evm"]
    assert "are the same in both sets of files" in text
    assert f["targets"]["D4"]["qpsk"]["with_design"] == 5
    assert f["targets"]["D4"]["16qam"] == {"with_design": 4, "rule_binds": 0, "of": 5}
    assert "| s8_nadir_p2_k4 | D4 | 5 of 5 | 4 of 5 | 0 of 5 | 0 of 4 |" in text
    # the gaps are those of the two fronts, each over its own range, and none involves D2c
    gap = f["gaps"]["D4 - D3, shaped"]
    assert gap["qpsk"] == summary["gaps"]["s8_nadir_p2_k4"]["D4 - D3, shaped"]
    assert gap["16qam"]["to_rate"] == pytest.approx(rate(5.0))
    assert gap["qpsk"]["to_rate"] == pytest.approx(rate(8.0))
    assert "D4 - D3 at DC 0.6, shaped" in f["gaps"]
    assert not any("D2c" in label for label in f["gaps"])
    level = f["levels"]["shaped"]
    assert level["rate"] == pytest.approx(rate(-6.0))
    assert level["D3"]["16qam"] - level["D3"]["qpsk"] == pytest.approx(-0.5)
    assert "none changes its sign" in text and "this holds for all fronts" in text


def test_the_16qam_section_reports_what_does_not_fit(tmp_path):
    def other(fr):
        fr["run"] = {"seed": 2}
        for p in fr["points"]:
            p["designs"]["D3"]["shaped"]["gs_matched"] *= lin(
                2.5
            )  # now above D4 and the main front
        return fr

    text, summary = two_limits(tmp_path, other)
    assert not summary["evm16qam"]["k8_vsat_p2_k4"]["same_but_evm"]
    assert "differ in more than this limit" in text
    assert "change the sign" in text and "D4 - D3, shaped in `s8_nadir_p2_k4`, low" in text
    assert "at equal rate it lies below, at most: D3 in `s8_nadir_p2_k4` by 2.00 dB" in text
    # D4 - D3 without a cap changes its sign
    assert "all keep their sign" not in text


def test_a_sign_change_within_what_the_searches_leave_open_is_called_so():
    def facts(label, x, y, above):
        values = {"low": x, "middle": 1.0, "high": 1.0}, {"low": y, "middle": 1.0, "high": 1.0}
        gaps = {label: dict(zip(rep.EVM16_KEYS, values, strict=True))}
        return {"x": {"gaps": gaps, "above_main": above}}

    label = "D3 - D2 at DC 0.45, shaped"
    above = {"D3@dc0.45": {"db": 0.12, "rate": 0.05, "at_target_db": 0.12}}
    text = rep._evm16_order_text(facts(label, -0.01, 0.25, above))
    assert "all keep their sign" in text and "do not show a different order" in text
    assert "design seeds" not in text
    text = rep._evm16_order_text(facts(label, -0.2, 0.25, above))
    assert "do not show a different order" not in text
    text = rep._evm16_order_text(facts("D4 - D3 per unit DC power, shaped", -0.19, 0.08, {}))
    (lo, hi), (a, b) = rep.D4_SEED_SPREAD_DB, rep.D4_SEED_SPREAD_HIGHER_DB
    assert f"spread over design seeds, {lo:g} to {hi:g} dB at low targets" in text
    assert (
        f"for the design that a front takes, {a:g} to {b:g} dB at their compared targets above "
        "0 dB (from `alphabet/alphabet.json`)" in text
    )
    assert "measured with the QPSK limit only" in text and "not measured at higher" not in text
    text = rep._evm16_order_text(facts("D4 - D3, shaped", -0.19, 0.08, {}))
    assert "all keep their sign" not in text


@pytest.mark.parametrize("case", [*rep.SEED_CASES, "x"])
@pytest.mark.parametrize("where", ["low", "middle", "high"])
def test_a_changed_sign_of_d4_is_read_against_the_spread_of_its_own_level(where, case):
    size = rep.resolved_by_seeds(where, case)
    if where == "low":
        assert size == rep.D4_SEED_SPREAD_DB[0]
    elif case == "x":
        assert size == rep.D4_SEED_SPREAD_HIGHER_DB[1]
    else:
        assert size == max(rep.D4_SEED_SPREAD_AT_DB[case].values())
    for small, open_ in ((size - 0.01, True), (size + 0.01, False)):
        gap = {k: dict.fromkeys(("low", "middle", "high"), 1.0) for k in rep.EVM16_KEYS}
        for k, x in zip(rep.EVM16_KEYS, (small, -1.0), strict=True):
            gap[k][where] = x
        facts = {case: {"gaps": {"D4 - D3, shaped": gap}, "above_main": {}}}
        text = rep._evm16_order_text(facts)
        assert "1 change the sign" in text
        assert ("do not show a different order" in text) is open_


def test_the_spread_of_d4_over_its_seeds_is_that_of_the_stored_check():
    """The constants and what the text says of the order of the seeds, from alphabet.json."""
    path = ROOT / "results/c3/alphabet/alphabet.json"
    if not path.exists():
        pytest.skip("no stored check")
    data, found, values = json.loads(path.read_text()), {}, {}
    for p in data["points"]:
        own = {
            e["seed"]: e["numbers"]["gs_shaped_db"]
            for e in p["d4"]
            if e["symbols"] == "gaussian" and e["admissible"]
        }
        assert len(own) == 3
        values[p["case"], round(p["target_db"], 2)] = own
    differs, below = [], {}
    for (case, target), own in values.items():
        if case == "s8_nadir_p2_k4" and target in rep.D4_SEED_SPREAD_BELOW_DB:
            taken = [
                max(v[s] for (c, g), v in values.items() if c == case and g >= target) for s in own
            ]
            assert sorted(taken) == sorted(own.values())  # a front takes the design made for it
            below[target] = round(max(taken) - min(taken), 2)
        if target > 0:
            # what a front takes for one seed: the brightest design for this target or a higher one
            taken = {
                s: max(v[s] for (c, g), v in values.items() if c == case and g >= target)
                for s in own
            }
            spread, of_own = (round(max(v.values()) - min(v.values()), 2) for v in (taken, own))
            found.setdefault(case, {})[target] = spread
            if of_own != spread:
                differs.append((case, target, of_own))
                assert sum(taken[s] > own[s] for s in own) == 2  # "for two of the three seeds"
    assert found == rep.D4_SEED_SPREAD_AT_DB and differs == [rep.D4_OWN_SPREAD]
    every = [v for e in found.values() for v in e.values()]
    assert rep.D4_SEED_SPREAD_HIGHER_DB == (min(every), max(every))
    assert below == rep.D4_SEED_SPREAD_BELOW_DB
    assert "at -2.79 and -0.29 dB, the spread is 0.19 and 0.17 dB" in rep.SEED_SPREAD
    # the statements of the text on the stored seed and on the order of the seeds
    stored_seed = data["plan"]["seeds"][0]
    assert stored_seed == 20261222
    order = {k: sorted(v, key=v.get) for k, v in values.items()}
    lowest = {g for (_, g), o in order.items() if g > 0 and o[0] == stored_seed}
    assert {g for _, g in order if g > 0} - lowest == {6.61}
    low = {c: o for (c, g), o in order.items() if g < 0}
    assert {g for (c, g), o in order.items() if g > 0 and o != low[c]} == {
        *(6.01, 6.61),
        *(4.44, 10.24),
    }
    assert (
        "at 6.61 dB the stored seed is not the lowest, and at 6.01 and 6.61 dB in the S band and "
        "4.44 and 10.24 dB in the Ku band the order"
    ) in rep.SEED_SPREAD
    # the target named as the one next to the middle rate is the nearest of those checked
    gap = json.loads((ROOT / "results/c3/summary.json").read_text())["gaps"][rep.SEED_CASES[0]]
    g = gap["D4 - D3, shaped"]
    middle = 10 * math.log10(2 ** (0.5 * (g["from_rate"] + g["to_rate"])) - 1)
    targets = [t for c, t in values if c == rep.SEED_CASES[0]]
    assert min(targets, key=lambda t: abs(t - middle)) == rep.MIDDLE_SEED_TARGET_DB


def test_the_rule_binds_at_no_more_targets_than_have_a_design():
    lost = NONE | {"reason": rep.EVM_REASON}
    bound_by = rec(0.0, -2.0) | {"evm": {"binding": True}}
    pts = {-5.0: {"D4": rec(-5.0, -2.0)}, 0.0: {"D4": bound_by}, 5.0: {"D4": lost}}
    f = rep.evm16_facts(front(pts), front(pts))
    want = {"with_design": 2, "rule_binds": 1, "of": 3}
    assert f["targets"]["D4"] == dict.fromkeys(rep.EVM16_KEYS, want)
    path = ROOT / "results/c3/data_evm16qam"
    if not path.is_dir():
        return
    for file in path.glob("front_*.json"):
        both = [json.loads((d / file.name).read_text()) for d in (ROOT / "results/c3/data", path)]
        for entry in rep.evm16_facts(*both)["targets"].values():
            assert all(v["rule_binds"] <= v["with_design"] <= v["of"] for v in entry.values())


def test_a_front_that_is_lower_only_between_its_targets_is_told_apart():
    main = front({g: {"D2": rec(g, y)} for g, y in ((-5.0, -2.0), (5.0, -6.0))})
    other = front({g: {"D2": rec(g, y)} for g, y in ((-5.0, -2.0), (0.0, -2.1), (5.0, -6.0))})
    f = rep.evm16_facts(main, other)
    v = f["above_main"]["D2"]
    assert v["db"] > 0.1 and v["at_target_db"] == pytest.approx(0.0)
    text = rep._evm16_search_text({"x": f})
    assert "(between targets only)" in text and "not the search" in text
    assert "at the same target" not in text
    f["above_main"]["D2"] = {"db": 0.12, "rate": 3.74, "at_target_db": 0.149}
    text = rep._evm16_search_text({"x": f})
    assert (
        "After pulse shaping and at equal rate it lies below, at most: D2 in `x` by 0.12 dB" in text
    )
    assert "at 3.74 bit/s/Hz and by 0.15 dB at the same target." in text
    other["points"][0]["designs"]["D2"] = rec(-5.0, -1.0)
    text = rep._evm16_search_text({"x": rep.evm16_facts(main, other)})
    assert "D2 in `x` by" in text and "between targets only" not in text.lower()


def test_without_the_16qam_files_the_section_says_so(new_cases):
    root, text, summary = new_cases
    assert "evm16qam" not in summary and not (root / "fig_evm16qam.png").exists()
    part = section(text, rep.EVM16_TITLE.strip("#\n "))
    assert "Not available in this run" in part and "data_evm16qam" in part


def test_the_stored_16qam_fronts_differ_in_the_limit_only(stored):
    if not DATA_16QAM.is_dir():
        pytest.skip("no stored results")
    facts = stored[0].summary["evm16qam"]
    assert set(facts) == {"s8_nadir_p2_k4", "k8_vsat_p2_k4"}
    for case, f in facts.items():
        assert f["same_but_evm"] and f["evm_max"] == {"qpsk": 0.175, "16qam": 0.125}
        assert f["gaps"]["D3 - D2"]["qpsk"] == stored[0].summary["gaps"][case]["D3 - D2"]


# ------------------------------------------------------------------ missing readings, sweep, texts


def column(text, head, name):
    """Cells of one column of the table that starts with the header line holding ``head``."""
    lines = text.splitlines()
    i = next(k for k, line in enumerate(lines) if line.startswith("|") and head in line)
    at = [c.strip() for c in lines[i].split("|")].index(name)
    rows = []
    for line in lines[i + 2 :]:
        if not line.startswith("|"):
            break
        rows.append(line.split("|")[at].strip())
    return rows


@pytest.mark.parametrize("empty", ["absent", "none"])
def test_a_design_without_a_leakage_reading_gets_a_dash_in_the_tables(tmp_path, empty):
    fr = stored_case({"key": "s8_nadir", "p": 2.0, "caps": [0.6], "name": "s8_nadir_p2_k4"})
    for name in ("D2", "D3", "D2c", "D4"):
        shaped = fr["points"][1]["designs"][name]["shaped"]
        shaped.pop("aclr_db")
        if empty == "none":
            shaped["aclr_db"] = None
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "front_s8_nadir_p2_k4.json").write_text(json.dumps(fr))
    assert rep.main(["--data", str(tmp_path / "data"), "--out", str(tmp_path)]) == 0
    text = (tmp_path / "RESULTS.md").read_text()
    for name in ("D2", "D3", "D2c", "D4"):
        cells = column(text, "D2 ACLR [dB]", f"{name} ACLR [dB]")
        assert cells == ["24.1", "–", "24.1", "24.1", "24.1"]
    assert "leakage ratio not measured" in "; ".join(
        column(text, "missed on the reporting block", "missed on the reporting block")
    )
    # a reading that is missing is counted as such and is no shortfall
    seen = read(tmp_path / "summary.json")["emission_readings"]["s8_nadir_p2_k4"]
    assert (seen["not_measured"], seen["short"]) == (4, 0)
    facts = rep.d2c_facts(fr)
    assert facts["worst_aclr"] == 24.1
    for p in fr["points"]:
        p["designs"]["D2c"]["shaped"].pop("aclr_db", None)
    assert rep.d2c_facts(fr)["worst_aclr"] is None


def test_the_drive_sweep_leaves_out_a_drive_without_a_leakage_reading():
    rows = [
        {"drive_db": d, "aclr_db": a, "gs_matched": lin(g)}
        for d, a, g in ((0.0, 25.0, -3.0), (1.0, None, 0.0), (2.0, 23.0, -2.0))
    ]
    robust = {"x": {"spec": {"key": "s8_nadir"}, "constant_envelope": {"shaped": rows}}}
    assert rep.leakage_worth(robust) == pytest.approx(0.5)


def test_the_table_of_clipping_points_names_the_same_ends_as_the_section_on_search_health():
    fr = stored_case({"key": "s8_nadir", "p": 2.0, "name": "x"})
    drives = ((9.9, {"drive": True}), (9.8, {"drive": True, "clip": True}))
    drives += ((-11.8, {"drive": True}), (0.0, {}), (0.0, {}))
    for p, (drive, edge) in zip(fr["points"], drives, strict=True):
        p["designs"]["D2c"] |= {"mean_drive_db": drive, "at_edge": edge}
    md = []
    rep._front_tables("x", fr, md)
    text = "\n".join(md)
    ends = column(text, "at an end of its range", "at an end of its range")
    assert ends == ["none", "clip", "drive", "none", "none"]
    assert column(text, "at an end of its range", "mean drive [dB]")[:3] == [
        "9.900 (cap)",
        "9.800 (cap)",
        "-11.800",
    ]
    assert "`(cap)`: the mean drive is at the overdrive cap" in text
    listed = [e for e in rep.search_health({"x": fr}) if e["kind"] == "edge"]
    assert [e["detail"] for e in listed] == [v for v in ends if v != "none"]
    # without such a point there is nothing to explain
    md = []
    rep._front_tables("x", stored_case({"key": "s8_nadir", "p": 2.0, "name": "x"}), md)
    assert "(cap)" not in "\n".join(md)


def test_designs_far_below_the_quality_rule_are_counted_and_named():
    def d4(measured, binding=True, own=0.138, inside=None):
        """``inside``: illumination (relative) of another admissible design inside the window."""
        r = calibrate(rec(0.0, -2.0), 0.0, evm=measured)
        r["evm"] = {"rule": 0.175, "binding": binding, "calibration_measured": measured}
        r["evm"] |= {"design_limit": 0.138, "model_max": own}
        if inside is not None:
            trial = r["calibration"]["trials"][-1]
            r["calibration"]["trials"].append(
                trial | {"evm_measured": 0.172, "gs": inside * r["gs"]}
            )
        return r

    pts = {0.0: d4(0.172), 1.0: d4(0.129, own=0.112), 2.0: d4(0.05, False)}
    pts |= {3.0: d4(0.168, inside=0.9), 4.0: d4(0.169)}
    pts[5.0] = d4(0.1695)
    del pts[5.0]["calibration"]["trials"]
    designs = {g: {"D4": r} for g, r in pts.items()}
    designs[0.0] |= {"D3": d4(0.172), "D4@dc0.6": d4(0.172)}
    facts = rep.rule_distance({"x": front(designs)})
    assert facts["points"] == 7 and facts["by_design"] == {"D2": 0, "D3": 1, "D4": 6}
    # each with the reason that its own trials show
    assert [[*e[:3], e[4]] for e in facts["outside"]] == [
        ["x", "1.00", "D4", "the limit does not act on it"],
        ["x", "3.00", "D4", "a design inside the window illuminates less"],
        ["x", "4.00", "D4", "the search ended first"],
        ["x", "5.00", "D4", None],
    ]
    text = rep._rule_distance_text(facts)
    assert "rule (17.5 %) binds for 7 stored designs (D3 1, D4 6)" in text
    assert "4 of them measure more than 3 % below the rule: `x` D4 at 1.00 dB, 26.3 % (the" in text
    assert "`x` D4 at 5.00 dB, 3.1 %." in text and "D2c, which has a search of its own" in text
    text = rep._rule_distance_text(rep.rule_distance({"x": front({0.0: {"D4": pts[0.0]}})}))
    assert "All of them measure at most 3 % below the rule" in text
    assert rep._rule_distance_text(rep.rule_distance({"x": front({2.0: {"D4": pts[2.0]}})})) == ""


def test_the_window_of_the_quality_rule_is_claimed_only_where_the_limit_acts(calibrated):
    note = rep._resolution_note(calibrated[2], equal_target=True)
    assert "where the limit on the design's own error-vector magnitude acts" in note
    assert "where the rule binds" not in note


def test_the_amplitude_note_states_every_condition_that_ends_the_search():
    note = rep._amplitude_note()
    assert "converges, measures the target or, without converging, measures less than" in note
    assert f"less than {study.SINDR_WINDOW_DB:g} dB below it" in note


def sweep_point(gamma_db, aclr, **readings):
    """A point of the limit sweep; ``readings``: leakage ratio (dB) of each design."""
    designs = {}
    for name, value in readings.items():
        designs[name] = rec(gamma_db, -3.0)
        designs[name]["shaped"] |= {"aclr_db": value, "mask_margin_db": 1.0}
    limits = {"emission": {"aclr_min_db": aclr, "mask_delta_db": None if aclr is None else 3.0}}
    limits["signals"] = {"gaussian": {"drive_db": -0.9}, "ce": {"drive_db": 1.3}}
    return {"gamma_db": gamma_db, "limits": limits, "designs": designs}


def test_short_readings_of_the_limit_sweep_are_counted_apart_from_the_fronts():
    points = {
        "none_3": sweep_point(3.0, None, D2=10.0, D4=9.0),
        "24_3": sweep_point(3.0, 24.0, D2=24.0, D3=23.98, D2c=24.1, D4=23.9),
        "21_3": sweep_point(3.0, 21.0, D2=20.95, D3=21.0, D4=None),
    }
    facts = rep.sweep_readings({"spec": {"key": "s8_nadir", "p": 2.0}, "points": points})
    assert (facts["points"], facts["not_measured"]) == (7, 1)
    assert [e[:3] for e in facts["short"]] == [
        ["D3", 24.0, 3.0],
        ["D4", 24.0, 3.0],
        ["D2", 21.0, 3.0],
    ]
    text = rep._sweep_readings_text(facts)
    assert "3 of the 7 stored designs" in text and "(D2 1, D3 1, D4 1), by up to 0.10 dB" in text
    assert "D4, leakage ratio, limit 24 dB, target 3 dB" in text
    assert "1 lack a value for one of the rules" in text and "count the fronts only" in text
    costs = [e[4] for e in facts["short"]]
    largest = emission.cost_text(max(costs))
    assert largest != emission.cost_text(min(costs))
    assert f"largest cost of removing a shortfall: {largest}; 1 lack" in text
    free = {"spec": {"key": "s8_nadir", "p": 2.0}, "points": {"none_3": points["none_3"]}}
    assert rep._sweep_readings_text(rep.sweep_readings(free)) == ""


def test_the_group_of_the_emission_limit_is_defined_by_its_cases(new_cases):
    text = new_cases[1]
    (line,) = [x for x in text.splitlines() if x.startswith(f"The group `{rep.LIMITED}`")]
    assert "leakage limit of 24 dB" in line and "(5 dB): `s8_nadir_p2_k4`." in line
    assert "Ku-band cases" in line and "groups of their own" in line
