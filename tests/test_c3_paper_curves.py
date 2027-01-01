"""Paper of C3: DC cost of the Ku-band gain, gate G1, softer amplifier curves, explanation."""

import copy
import importlib.util
import json
import math
import re
import statistics
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "c3"


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


paper = _module("c3_paper")
curves = paper.curves
TARGETS = (2.437, 4.437, 5.937)
CAP = "@dc0.60"


@pytest.fixture(scope="module")
def stored():
    for name in ("summary.json", "gate/g1.json", "data/curve_designs.json"):
        if not (RESULTS / name).exists():
            pytest.skip("no stored results")
    r = paper.Results(RESULTS)
    return r, paper.drive_limit_values(r)


def raw_points(curve):
    """The five layouts per target, read from the files without the code under test."""
    if curve == "rapp2":
        points = json.loads((RESULTS / "gate/g1.json").read_text())["points"]
    else:
        points = json.loads((RESULTS / "data/curve_designs.json").read_text())["points"]
        points = [p for p in points if (p["curve"], p["case"]) == (curve, "Ku")]
    return [[p for p in points if p["target_db"] == t and p["layout"] != ""] for t in TARGETS]


def listed(v):
    v = [f"{x:.2f}".replace("-0.00", "0.00") for x in v]
    return ", ".join(v[:-1]) + " and " + v[-1]


def gain(p, tag=""):
    return p["designs"]["D3" + tag]["gs_db"] - p["designs"]["D2" + tag]["gs_db"]


def section(r, name):
    return "\n".join(getattr(paper, name)(r))


def section_text(name, r, lim):
    return " ".join(paper.section_file(name, paper.model_numbers(lim, r)).split())


# ------------------------------------------------------------------------- the gain and its DC cost


def test_the_medians_of_the_gate_are_those_of_the_file(stored):
    r, lim = stored
    rows = raw_points("rapp2")
    assert [len(row) for row in rows] == [5, 5, 5]
    best = [statistics.median(p["compared"]["illumination"]["db"] for p in row) for row in rows]
    flat = [p for row in rows for p in row]
    extra = [
        p["designs"]["D3"]["dc_load"]
        / p["designs"][p["compared"]["illumination"]["best"]]["dc_load"]
        - 1.0
        for p in flat
    ]
    cost = f"{100 * min(extra):.0f} to {100 * max(extra):.0f} % more DC power"
    assert cost == "23 to 46 % more DC power" and listed(best) == "1.50, 1.32 and 1.14"
    for text in (
        paper.abstract(r, lim),
        paper.discussion(r, lim),
        paper.conclusion(r, lim),
        section(r, "_gate_section"),
    ):
        assert listed(best) in text and cost in text
    gate = section(r, "_gate_section")
    assert listed(statistics.median(gain(p, CAP) for p in row) for row in rows) in gate
    per_dc = [statistics.median(p["compared"]["per_dc"]["db"] for p in row) for row in rows]
    assert f"the medians are {listed(per_dc)} dB, and" in gate
    single = [p["compared"]["illumination"]["db"] for p in flat]
    assert f"values from {min(single):.2f} to {max(single):.2f} dB" in gate


def test_no_text_gives_the_ku_gain_without_its_cost(stored):
    r, lim = stored
    for text in (paper.abstract(r, lim), paper.discussion(r, lim), paper.conclusion(r, lim)):
        at = text.index("In Ku band, with given amplifiers and no limit on the DC power")
        part = text[at : at + 1100]
        assert "more DC power" in part and "draws only 0.58" in part
        assert paper.IN_SHORT in part and "0.02, 0.00 and 0.00 dB" in part
        if text == paper.discussion(r, lim):
            assert "With the DC load held to at most 0.60" in part
            assert "it is at most 0.03 dB" in part
        else:  # the short form: what the cap leaves, and what is left at the load of the baseline
            assert "the cap leaves 0.43 dB, but D2 draws only 0.58; at that load 0.2 dB" in part


def test_the_dc_rows_are_those_of_the_front(stored):
    r, _ = stored
    front = json.loads((RESULTS / "data/front_k8_vsat_p2_k4.json").read_text())["points"]
    rows = {e["target"]: e for e in paper.dc_rows(r, paper.KU[0])}
    text = section(r, "_ku_cost_section")
    n = 0
    for p in front:
        d = p["designs"]
        if not (d["D2"].get("feasible") and d["D3"].get("feasible")):
            continue
        n += 1
        e = rows[p["gamma_db"]]
        assert e["gain"] == pytest.approx(10 * math.log10(d["D3"]["gs"] / d["D2"]["gs"]))
        a, b = d["D2"]["dc_load"], d["D3"]["dc_load"]
        assert f"| {paper.f(e['gain'], 2, True)} | {a:.2f} / {b:.2f} |" in text
        assert e["per_dc"] == pytest.approx(e["gain"] - 10 * math.log10(b / a))
    assert n == len(rows) == text.count("\n| ") - 1  # the head of the table


def test_the_wording_on_the_lowest_rate_follows_the_load_of_d2(stored):
    r, _ = copy.deepcopy(stored)
    text = paper.dc_cost_text(r)
    assert " D3 − D2 is 0.43 dB at the lowest common rate, where D2 draws only 0.58" in text
    assert "From 2.4 to 9.4 dB it is at most 0.03 dB." in text
    r.explanation = None
    assert "redesign" not in paper.dc_cost_text(r)
    r.explanation = {
        "lowest": [
            {"target_db": -9.563, "stored_d2_gs_db": -4.0, "D3": {"feasible": True, "gs_db": -3.7}}
        ]
    }
    assert "draws only 0.58; at D2's own load it is 0.3 dB (one redesign)" in paper.dc_cost_text(r)
    for p in r.front[paper.KU[0]]["points"]:
        if (d := p["designs"].get("D2@dc0.60") or {}).get("feasible"):
            d["dc_load"] = 0.6
    text = paper.dc_cost_text(r)
    assert "draws only" not in text and "redesign" not in text and "From" not in text
    assert "not differences at equal consumption" not in section(r, "_ku_cost_section")


def test_the_cost_in_s_band_is_given_apart(stored):
    r, lim = stored
    front = json.loads((RESULTS / "data/front_s8_nadir_p2_k4.json").read_text())["points"]
    rows = [
        p["designs"] for t in curves.TARGETS_DB["S"] for p in front if abs(p["gamma_db"] - t) < 1e-3
    ]

    def over(tag):
        return [10 * math.log10(d["D3" + tag]["gs"] / d["D2" + tag]["gs"]) for d in rows]

    text = paper.s_dc_text(r)
    assert f"D3 − D2 is {listed(over(''))} dB" in text and f"and {listed(over(CAP))} dB" in text
    extra = max(d["D3"]["dc_load"] / d["D2"]["dc_load"] - 1 for d in rows)
    assert f"draws up to {100 * extra:.0f} % more DC power" in text
    assert text in paper.discussion(r, lim) and text in paper.conclusion(r, lim)
    short = paper.abstract(r, lim)
    for v in (over(""), over(CAP)):
        assert f"{v[1]:.2f} and {v[2]:.2f} dB" in short


def test_the_s_band_gain_says_where_d2_exceeds_its_target(stored):
    """There D3 - D2 is a difference at equal target and not at equal SINDR."""
    r, lim = stored
    points = json.loads((RESULTS / "data/front_s8_nadir_p2_k4.json").read_text())["points"]
    over = {}
    for t in curves.TARGETS_DB["S"]:
        d = next(p for p in points if abs(p["gamma_db"] - t) < 1e-3)["designs"]
        over[t] = [d["D2" + tag]["calibration"]["sindr_measured_db"] - t for tag in ("", CAP)]
    far = [v for v in over.values() if max(v) > paper.OVER_DB]
    assert len(far) == 2
    free, held = (" and ".join(f"{v[i]:.1f}" for v in far) for i in (0, 1))
    words = f"not differences at equal SINDR: D2 exceeds its target by {free} dB, "
    words += f"under the cap by {held} dB."
    assert words in paper.discussion(r, lim) and words in paper.conclusion(r, lim)
    assert words in section(r, "_curves_section")
    usable = " and ".join(f"{over[t][0]:.1f}" for t in paper.S_USABLE)
    assert f"gain over D2 is 0.64 and 0.20 dB at −2.8 and 1.7 dB (D2 {usable} dB above target)" in (
        paper.abstract(r, lim)
    )


def test_the_introduction_says_what_the_cap_leaves(stored):
    r, lim = stored
    words = "most of the gain is gone when the DC load is held to at most 0.60"
    assert words in section_text("sections_intro.md", r, lim)
    for e in paper.dc_rows(r, paper.KU[0]):
        if e["capped"] is not None and e["gain"] > 0.1:
            assert e["capped"] < 0.5 * e["gain"]


def test_the_abstract_is_short(stored):
    r, lim = stored
    text = paper.abstract(r, lim)
    assert len(text.split()) <= 290
    assert text.index("2.4, 4.4 and 5.9 dB") < text.index("lowest common rate")


# ------------------------------------------------------------------------------------ softer curves


@pytest.mark.parametrize("curve", ["rapp2", "rapp1", "gan3.9"])
def test_the_table_of_the_curves_repeats_the_report(stored, curve):
    r, _ = stored
    data = json.loads((RESULTS / "data/curve_designs.json").read_text())
    known = curves.summary(data)["ku"][curve]
    text, rows = section(r, "_curves_section"), raw_points(curve)
    row = next(
        x for x in text.split("\n") if x.startswith(f"| Ku, 5 layouts | {paper.CURVE_TEXT[curve]}")
    )
    for key, name in (("d2", "d2"), ("best", "best"), ("capped", "capped")):
        v = [known[name][t]["median_db"] for t in TARGETS]
        assert " / ".join(paper.f(x) for x in v) in row, key
    assert [statistics.median(gain(p) for p in x) for x in rows] == pytest.approx(
        [known["d2"][t]["median_db"] for t in TARGETS]
    )
    extra = [
        p["designs"]["D3"]["dc_load"] / p["designs"]["D2"]["dc_load"] - 1 for x in rows for p in x
    ]
    assert f"| {100 * min(extra):.0f} to {100 * max(extra):.0f} % |" in row
    below = sum(
        p["designs"]["D3" + CAP]["dc_load"] > 1.001 * p["designs"]["D2" + CAP]["dc_load"]
        for x in rows
        for p in x
    )
    if curve != "rapp2":
        assert f"{below} of 15 points ({paper.CURVE_TEXT[curve]})" in text
    beyond = [p["designs"]["D3"].get("beyond") for x in rows for p in x]
    if curve == "gan3.9":
        assert f"{100 * min(beyond):.0f} to {100 * max(beyond):.0f} % of the input samples" in text


def test_the_s_band_rows_and_their_statement(stored):
    r, _ = stored
    data = json.loads((RESULTS / "data/curve_designs.json").read_text())
    known = curves.summary(data)["s"]
    text = section(r, "_curves_section")
    main = [known["rapp2", t]["d2"]["db"] for t in curves.TARGETS_DB["S"]]
    moved = 0.0
    for c in curves.CURVES:
        v = [known[c, t]["d2"]["db"] for t in curves.TARGETS_DB["S"]]
        moved = max(moved, *(abs(a - b) for a, b in zip(v, main, strict=True)))
        assert (
            f"| S, 1 layout | {paper.CURVE_TEXT[c]} | {' / '.join(paper.f(x) for x in v)} |" in text
        )
    assert f"changes by at most {paper.at_most(moved)} dB between the curves" in text
    assert moved < 0.2 and "no trend is seen" in text and "no verdict" in text
    points = [p for p in data["points"] if p["case"] == "S" and p["curve"] != "rapp2"]
    loads = [[p["designs"][n]["dc_load"] for n in ("D2", "D3")] for p in points]
    assert max(abs(b / a - 1) for a, b in loads) < 0.005
    assert "values at equal DC power as well" in text


def test_the_sentence_on_the_curves_follows_the_verdict(stored):
    r, lim = copy.deepcopy(stored)
    soft = [paper.ku_medians(r, c) for c in paper.SOFT]
    least = min(min(m["best"]) for m in soft)
    words = (
        f"this median gain without a DC limit is at least {math.floor(100 * least) / 100:.2f} dB."
    )
    parts = (paper.abstract, paper.discussion, paper.conclusion)
    assert words in paper.discussion(r, lim)
    for part in (paper.abstract, paper.conclusion):
        assert words[:-1] + "; at equal DC load" in part(r, lim)
    words = words[:-1]
    assert "it is met on both" in section(r, "_curves_section")
    for p in r.curves["points"]:
        if p["curve"] == "gan3.9" and p["case"] == "Ku" and p["target_db"] == TARGETS[2]:
            p["compared"]["illumination"]["db"] = 0.4
    assert not any(words in part(r, lim) for part in parts)
    assert all("so the statement holds for the main curve only" in part(r, lim) for part in parts)
    text = section(r, "_curves_section")
    assert "is not met on both curves" in text and "it is met on both" not in text
    for p in r.gate["points"]:
        p["compared"]["illumination"]["db"] = 0.3
    assert "It is not met: the medians are 0.30" in section(r, "_gate_section")


def at_the_load_of_d2(data, gate):
    """D3 - D2 by curve and target over the layouts, from the files without the code under test."""
    again = {(e["curve"], e["layout"], e["target_db"]): e for e in data["equal_load"]}
    out = {}
    for curve in ("rapp2", "rapp1", "gan3.9"):
        points = gate["points"] if curve == "rapp2" else data["points"]
        for p in points:
            if p.get("curve", "rapp2") != curve or p.get("case", "Ku") != "Ku":
                continue
            e = again.get((curve, p["layout"], p["target_db"]))
            d2, d3 = p["designs"]["D2" + CAP], (e or {"D3": p["designs"]["D3" + CAP]})["D3"]
            assert d3["feasible"] and d3["dc_load"] <= 1.001 * d2["dc_load"]
            out.setdefault((curve, p["target_db"]), []).append(d3["gs_db"] - d2["gs_db"])
    return out


def test_the_values_at_the_load_of_d2_are_given_with_their_spread(stored):
    r, lim = stored
    data = json.loads((RESULTS / "data/curve_designs.json").read_text())
    known = at_the_load_of_d2(data, json.loads((RESULTS / "gate/g1.json").read_text()))
    assert len(known) == 9 and all(len(v) == 5 for v in known.values())
    text = section(r, "_curves_section")
    for curve in ("rapp2", *paper.SOFT):
        v = [known[curve, t] for t in TARGETS]
        row = next(x for x in text.split("\n") if x.startswith(f"| {paper.CURVE_TEXT[curve]} |"))
        for x in v:
            assert f"| {paper.f(statistics.median(x))} ({paper.values((min(x), max(x)))}) |" in row
        medians = listed(statistics.median(x) for x in v)
        least, most = min(map(min, v)), max(map(max, v))
        part = paper.discussion(r, lim)
        assert f"{medians} dB" in part
        assert f"{paper.f(least)} to {paper.f(most)} dB" in part
        if curve == "rapp2":
            for short in (paper.abstract(r, lim), paper.conclusion(r, lim)):
                assert f"{medians} dB remain (largest layout {paper.f(most)} dB)" in short
            intro = section_text("sections_intro.md", r, lim)
            assert f"(medians over five arrangements of the users: {medians} dB)" in intro
            words = "nothing is left with the main amplifier curve at SINDR targets of 2.4, 4.4 and"
            assert most < 0.5 and words in intro
            assert "at the lowest common rate 0.2 dB is left, for one arrangement" in intro
    gain = {(c, t): statistics.median(v) for (c, t), v in known.items()}
    both = [x for (c, _), v in known.items() if c != "rapp2" for x in v]
    for short in (paper.abstract(r, lim), paper.conclusion(r, lim)):
        for curve, words in (("rapp1", "with one"), ("gan3.9", "with the other (")):
            v = [gain[curve, t] for t in TARGETS]
            assert f"{min(v):.2f} to {max(v):.2f} dB {words}" in short
        assert f"(single layouts {paper.f(min(both))} to {paper.f(max(both))} dB)" in short


def over_the_target(data, gate):
    """(excess of D2, excess of D3, D3 - D2 at the DC load of D2) by curve, from the files alone."""
    again = {(e["curve"], e["layout"], e["target_db"]): e["D3"] for e in data["equal_load"]}
    out = {c: [] for c in ("rapp2", "rapp1", "gan3.9")}
    soft = [p for p in data["points"] if p["case"] == "Ku" and p["curve"] in ("rapp1", "gan3.9")]
    for p in [p | {"curve": "rapp2"} for p in gate["points"]] + soft:
        d2 = p["designs"]["D2" + CAP]
        d3 = again.get((p["curve"], p["layout"], p["target_db"]), p["designs"]["D3" + CAP])
        v = (d2["sindr_excess_db"], d3["sindr_excess_db"], d3["gs_db"] - d2["gs_db"])
        out[p["curve"]].append((p["target_db"], *v, d2["evm"]))
    return out


def test_what_is_left_at_equal_load_is_tied_to_the_overshoot_of_d2(stored):
    """An equal target is not equal SINDR: the large values stand where D2 exceeds it."""
    r, lim = stored
    data = json.loads((RESULTS / "data/curve_designs.json").read_text())
    points = over_the_target(data, json.loads((RESULTS / "gate/g1.json").read_text()))
    assert all(len(v) == 15 for v in points.values())
    soft = points["rapp1"] + points["gan3.9"]
    over, rest = [x for x in soft if x[1] > 1.0], [x for x in soft if x[1] <= 1.0]
    gains = [[x[3] for x in v] for v in (over, rest)]
    assert (len(over), len(rest)) == (12, 18)
    assert min(x[4] for x in over) > 0.97 * 0.175  # the rule acts on D2 at all of them
    words = (
        "at 12 of the 30 points on the two softer curves D2, which the error-vector magnitude "
        "rule stops, exceeds its target by more than 1 dB (by up to "
        f"{max(x[1] for x in over):.2f} dB), and there D3 − D2 is "
        f"{min(gains[0]):.2f} to {max(gains[0]):.2f} dB. At the other 18 points it is "
        f"{paper.f(min(gains[1]))} to {max(gains[1]):.2f} dB."
    )
    assert "3.85 dB), and there D3 − D2 is 0.22 to 0.94 dB." in words
    assert "it is −0.01 to 0.24 dB" in words
    text = section(r, "_curves_section")
    assert words in text and words in paper.discussion(r, lim)
    assert "no gains at equal rate" in text and "no gains at equal rate" in paper.discussion(r, lim)
    brief = "; above 0.24 dB only where D2 exceeds its target by over 1 dB."
    assert brief in paper.abstract(r, lim) and brief in paper.conclusion(r, lim)
    assert "at equal target signal-to-interference" in paper.abstract(r, lim)
    everywhere = paper.at_most(max(x[2] for v in points.values() for x in v))
    main = paper.at_most(max(x[1] for x in points["rapp2"]))
    assert f"D3 exceeds its target by at most {everywhere} dB, and with the main curve D2" in text
    assert f"with the main curve D2 by at most {main} dB" in text
    for c, v in points.items():  # last column of the second table
        row = next(x for x in text.split("\n") if x.startswith(f"| {paper.CURVE_TEXT[c]} |"))
        top = [max(x[1] for x in v if x[0] == t) for t in TARGETS]
        assert row.endswith(f"| {' / '.join(f'{x:.2f}' for x in top)} |")


def test_the_overshoot_is_named_only_while_the_numbers_show_it(stored):
    r, lim = copy.deepcopy(stored)
    assert paper.overshoot_text(r) and paper.overshoot_text(r, brief=True)
    for p in r.curves["points"]:
        p["designs"]["D2" + CAP]["sindr_excess_db"] = 0.03
    assert paper.overshoot_text(r) == paper.overshoot_text(r, brief=True) == ""
    assert "exceeds its target by over" not in paper.abstract(r, lim)


def test_the_overshoot_in_s_band_and_at_the_lowest_ku_targets_is_given(stored):
    r, _ = stored
    data = json.loads((RESULTS / "data/curve_designs.json").read_text())["points"]
    text, found = section(r, "_curves_section"), []
    for t in curves.TARGETS_DB["S"]:
        v = [
            p["designs"]["D2"]["sindr_excess_db"]
            for p in data
            if (p["case"], p["target_db"]) == ("S", t)
        ]
        assert len(v) == 4
        if min(v) > 1.0:
            found.append(f"{min(v):.1f} to {max(v):.1f} dB at the target {paper.f(t, 1)} dB")
    assert len(found) == 2
    assert f"without a DC limit D2 exceeds its target by {' and '.join(found)}" in text
    low = json.loads((RESULTS / "data/curve_explanation.json").read_text())["lowest"]
    v = [e["D2"]["sindr_excess_db"] for e in low]
    assert v[0] > 1.0 and v[1] > 1.0 and v[2] < 1.0
    words = f"D2 exceeds the target by {v[0]:.1f} and {v[1]:.1f} dB at −9.6 and −4.6 dB"
    assert words in section(r, "_ku_cost_section")


def test_the_conclusion_is_short_and_points_to_the_sections(stored):
    r, lim = stored
    text = paper.conclusion(r, lim)
    s_band, ku_band, envelope = text.strip().split("\n\n")[1:]
    assert "main S-band case" in s_band and "Ku band" not in s_band
    assert ku_band.startswith("In Ku band, with given amplifiers and no limit on the DC power")
    for name in ("Second case: Ku band", "Sensitivity to the amplifier curve"):
        assert f"“{name}”" in ku_band and f"## {name}" in "\n".join(
            [*paper._ku_text(r), *paper._curves_section(r)]
        )
    assert envelope.startswith("In the main S-band case constant-envelope transmission")
    assert len(text.split()) < 640
    gap = r.gap(paper.KU[0], "D4 - D3, shaped")
    low, middle = (paper.f(gap[k], 2, True) for k in ("low", "middle"))
    assert f"(D4 − D3) is {low} dB at the lowest common rate and {middle} dB in the" in envelope


def test_the_abstract_names_both_meanings_of_equal_dc_power(stored):
    """Neither fixed nor resized amplifiers are the main meaning, so both stand side by side."""
    r, lim = stored
    label = ("D4 - D3 per unit DC power, shaped", "D4 - D3 resized, noise-limited, shaped")
    a, b = sorted(r.gap(paper.MAIN, x)["middle"] for x in label)
    words = (
        f"under the DC cap (resized amplifiers: {paper.f(a, 2, True)} and {paper.f(b, 2, True)} dB)"
    )
    assert words in paper.abstract(r, lim)
    assert (
        f"two estimates give {paper.f(a, 2, True)} and {paper.f(b, 2, True)} dB"
        in paper.conclusion(r, lim)
    )


def test_the_capped_candidates_of_the_best_baseline_are_named(stored):
    r, _ = stored
    n = sum("@" in p["compared"]["illumination"]["best"] for x in raw_points("rapp2") for p in x)
    assert n == 2 and f"also valid without it ({n} of 15 points here)" in section(
        r, "_gate_section"
    )


def test_no_gain_at_equal_load_with_the_main_curve(stored):
    """The short form of the result stands only while the numbers carry it."""
    r, lim = copy.deepcopy(stored)
    parts = (paper.abstract, paper.discussion, paper.conclusion)
    assert paper.IN_SHORT == (
        "given amplifiers and no DC limit: gain; at equal DC load with the main curve: none"
    )
    assert all(part(r, lim).count(paper.IN_SHORT) == 1 for part in parts)
    change = paper.redesign_change(r)
    assert change == pytest.approx(curves.redesign_spread(r.curves)) and change < 0.07
    for p in r.gate["points"]:
        p["designs"]["D3" + CAP]["gs_db"] += 0.2
    assert not any(paper.IN_SHORT in part(r, lim) for part in parts)


def test_the_gan_fit_at_equal_load_never_stands_without_its_reservation(stored):
    r, lim = stored
    for short in (paper.abstract(r, lim), paper.conclusion(r, lim)):
        assert "the other (single" in short
        assert "dB), which is assumed above its measured range" in short
    data = json.loads((RESULTS / "data/curve_designs.json").read_text())["points"]
    v = [
        100 * p["designs"]["D3" + CAP]["beyond"]
        for p in data
        if (p["curve"], p["case"]) == ("gan3.9", "Ku")
    ]
    note = f"Under the cap {min(v):.0f} to {max(v):.0f} % of the input samples of D3 lie above"
    lower = sum(e["curve"] == "gan3.9" for e in r.curves["equal_load"])
    assert lower == 6 and not any("beyond" in e["D3"] for e in r.curves["equal_load"])
    for text in (paper.discussion(r, lim), section(r, "_curves_section")):
        assert f"for the {lower} designs of D3 made again at a lower load it was not stored" in text
        at = text.index("with the GaN fit. ") + len("with the GaN fit. ")
        assert text[at:].startswith(note)
        assert "where the curve is assumed, so its values are no finding" in text[at : at + 250]


def test_without_the_runs_at_equal_load_nothing_is_said_about_them(stored):
    r, lim = copy.deepcopy(stored)
    r.curves = {k: v for k, v in r.curves.items() if k != "equal_load"}
    text = section(r, "_curves_section")
    assert "DC load of both" not in text and "These are not values at equal DC power" in text
    for part in (paper.abstract, paper.discussion, paper.conclusion):
        assert paper.IN_SHORT not in part(r, lim) and "equal DC load" not in part(r, lim)
        assert "With the DC load held to at most 0.60" in part(r, lim)
        assert "exceeds its target by over" not in part(r, lim)


def test_without_the_files_the_texts_fall_back(stored):
    r, lim = copy.deepcopy(stored)
    r.curves = r.explanation = None
    assert paper._curves_section(r) == [] and paper.soft_curves_text(r) == ""
    assert "one memoryless amplifier model" in paper.conclusion(r, lim)
    assert "memory or phase distortion was not studied" in paper.discussion(r, lim)
    r.gate = None
    assert paper._gate_section(r) == [] and paper.ku_summary_text(r) == ""
    assert paper.linear_gain_text(r) in paper.abstract(r, lim)
    assert "equal consumed power" not in paper.discussion(r, lim)


# ------------------------------------------------------------------- the explanation and the limits


@pytest.fixture(scope="module")
def evaluated():
    path = RESULTS / "data/curve_explanation.json"
    if not path.exists():
        pytest.skip("no stored explanation")
    return json.loads(path.read_text())


def ku(evaluated, curve):
    return [p for p in evaluated["points"] if (p["curve"], p["case"]) == (curve, "Ku")]


def test_the_explanation_rests_on_the_stored_designs(stored, evaluated):
    """The evaluated precoders are those of the gate and of the runs on softer curves."""
    r, _ = stored
    at = paper.ku_points(r)
    assert evaluated["made_after_the_results"] is True
    assert len(evaluated["points"]) == 3 * 15 + 4 * 4
    for p in evaluated["points"]:
        d = at[p["curve"], p["case"], p["layout"], p["target_db"]]["designs"]
        for n in ("D2", "D3"):
            assert p[n]["gs_db"] == pytest.approx(d[n]["gs_db"], abs=2e-3)


def test_the_explanation_gives_its_numbers_and_says_when_it_was_made(stored, evaluated):
    r, _ = copy.deepcopy(stored)
    text = section(r, "_curves_section")
    assert text.count("*An explanation, made after the results were seen.*") == 1
    main = {(p["layout"], p["target_db"]): p for p in ku(evaluated, "rapp2")}
    soft = ku(evaluated, "rapp1")
    loss = {
        n: [main[p["layout"], p["target_db"]][n]["gs_db"] - p[n]["gs_db"] for p in soft]
        for n in ("D2", "D3")
    }
    a, b = (statistics.median(loss[n]) for n in ("D2", "D3"))
    assert f"costs D2 {a:.1f} dB of illumination and D3 {b:.1f} dB (medians)" in text
    miss = max(abs(p["D2"]["even_loss_db"] - x) for p, x in zip(soft, loss["D2"], strict=True))
    assert f"predicts the loss of D2 within {paper.at_most(miss)} dB" in text and miss < 0.15
    every = [p for c in ("rapp2", *paper.SOFT) for p in ku(evaluated, c)]
    top = max(p["no_evm_db"] for p in every)
    assert f"is at most {paper.at_most(top)} dB at these targets" in text and top < 0.5
    for n, words in (("D2", "the radiated distortion of D2 lies"), ("D3", "while D3 works at")):
        v = [p[n]["distortion_db"] for p in every]
        assert f"{words} {paper.f(min(v), 0)} to {paper.f(max(v), 0)} dB" in text
    gan = ku(evaluated, "gan3.9")  # the curve for which the same estimate is worse
    lost = {
        n: [main[p["layout"], p["target_db"]][n]["gs_db"] - p[n]["gs_db"] for p in gan]
        for n in ("D2", "D3")
    }
    worse = max(abs(p["D2"]["even_loss_db"] - x) for p, x in zip(gan, lost["D2"], strict=True))
    even = {n: statistics.median(p[n]["even_loss_db"] for p in gan) for n in ("D2", "D3")}
    found = {n: statistics.median(lost[n]) for n in ("D2", "D3")}
    assert worse > 3 * miss
    assert (
        f"misses the loss of D2 by up to {worse:.2f} dB (medians {even['D2']:.1f} dB "
        f"estimated, {found['D2']:.1f} dB found) and gives {even['D3']:.1f} of the "
        f"{found['D3']:.1f} dB of D3"
    ) in text
    assert "does not carry over to S band" in text
    for words in ("only because of", "D3 reduces distortion", "loses radiated power"):
        assert words not in text
    r.explanation = None
    assert "An explanation" not in section(r, "_curves_section")


def test_the_redesign_at_the_lowest_rate_keeps_the_rules(stored, evaluated):
    r, _ = stored
    low = evaluated["lowest"][0]
    assert low["target_db"] == pytest.approx(-9.563)
    for n in ("D2", "D3"):
        assert low[n]["feasible"] and low[n]["evm"] <= 0.175 and low[n]["sindr_excess_db"] >= 0
        assert low[n]["dc_load"] == pytest.approx(low["load"], rel=1e-3)
    value = low["D3"]["gs_db"] - low["stored_d2_gs_db"]
    assert f"at D2's own load it is {value:.1f} dB (one redesign)" in paper.dc_cost_text(r)


def test_the_limitations_give_the_input_power_that_is_not_counted(stored, evaluated):
    r, lim = stored
    text = section_text("sections_limits.md", r, lim)
    rows = [[p for p in ku(evaluated, "rapp2") if p["target_db"] == t] for t in TARGETS]
    more = [[p["D3"]["mean_drive_db"] - p["D2"]["mean_drive_db"] for p in row] for row in rows]
    flat = [x for row in more for x in row]
    medians = [f"{statistics.median(row):.1f}" for row in more]
    assert f"is {min(flat):.1f} to {max(flat):.1f} dB higher" in text
    assert f"(medians {medians[0]}, {medians[1]} and {medians[2]} dB)" in text

    at = paper.ku_points(r)

    def total(d, p):  # final stage of class B; driver with 20 dB of gain behind it and 40 %
        return 4 / math.pi * d["dc_load"] + 10 ** (p["mean_drive_db"] / 10) / 100 / 0.4

    final, both = [], []
    for row in rows:
        v = []
        for p in row:
            d = at["rapp2", "Ku", p["layout"], p["target_db"]]["designs"]
            g = d["D3"]["gs_db"] - d["D2"]["gs_db"]
            ratio = d["D3"]["dc_load"] / d["D2"]["dc_load"]
            full = total(d["D3"], p["D3"]) / total(d["D2"], p["D2"])
            v.append((g - 10 * math.log10(ratio), g - 10 * math.log10(full)))
        final.append(paper.f(statistics.median(x for x, _ in v), 2, True))
        both.append(paper.f(statistics.median(x for _, x in v), 2, True))
    words = f"{', '.join(final[:2])} and {final[2]} dB, into {', '.join(both[:2])} and {both[2]} dB"
    assert words in text and "assumed values" in text


def test_the_limitations_give_the_effect_of_a_wrong_curve(stored, evaluated):
    r, lim = stored
    text = section_text("sections_limits.md", r, lim)

    def change(curve, n):
        v = [100 * (p[n]["wrong"]["evm"] / p[n]["evm"] - 1) for p in ku(evaluated, curve)]
        return min(v), max(v)

    def short(curve):
        return [
            p[n]["wrong"]["sindr_db"] - p["target_db"]
            for p in ku(evaluated, curve)
            for n in ("D2", "D3")
        ]

    miss = short("rapp2")
    assert (
        f"both designs end {-max(miss):.1f} to {-min(miss):.1f} dB below their SINDR target" in text
    )
    a, b = change("rapp2", "D2"), change("rapp2", "D3")
    assert f"of D2 rises by {a[0]:.0f} to {a[1]:.0f} % of its value" in text
    assert f"that of D3 falls by {-b[1]:.0f} to {-b[0]:.0f} %" in text
    assert min(short("rapp1")) > 0 and "both keep the target" in text
    a, b = change("rapp1", "D2"), change("rapp1", "D3")
    assert f"of D3 rises by {b[0]:.0f} to {b[1]:.0f} %" in text
    assert f"of D2 changes by {paper.f(a[0], 0)} to {paper.f(a[1], 0, True)} %" in text

    at = paper.ku_points(r)

    def reached(curve, n):  # calibrated value times the ratio at symbol rate, in per cent
        return [
            100
            * at[curve, "Ku", p["layout"], p["target_db"]]["designs"][n]["evm"]
            * p[n]["wrong"]["evm"]
            / p[n]["evm"]
            for p in ku(evaluated, curve)
        ]

    v = reached("rapp1", "D3")
    assert min(v) > 17.5 and f"give {min(v):.1f} to {max(v):.1f} % at all 15 points for D3" in text
    v = reached("rapp1", "D2")
    above = sum(x > 17.5 for x in v)
    assert f"up to {max(v):.1f} % and above the limit at {above} points for D2 made and" in text
    v = reached("rapp2", "D2")
    above = sum(x > 17.5 for x in v)
    assert f"up to {max(v):.1f} % and above the limit at {above} of 15 points for D2 made" in text
    assert max(reached("rapp2", "D3")) < 17.5 and "only D3 made for $s = 2$ stays within" in text

    def moved(curve, n):
        v = [abs(p[n]["wrong"]["gs_db"] - p[n]["gs_db"]) for p in ku(evaluated, curve)]
        return paper.values((min(v), max(v)), 1)

    assert all(
        (p[n]["wrong"]["gs_db"] < p[n]["gs_db"]) is (c == "rapp2")
        for c in ("rapp2", "rapp1")
        for p in ku(evaluated, c)
        for n in ("D2", "D3")
    )
    a, b = moved("rapp2", "D2"), moved("rapp2", "D3")
    assert f"it falls by {a} dB for D2 and by {b} dB for D3" in text
    a, b = moved("rapp1", "D2"), moved("rapp1", "D3")
    assert f"it rises by {a} dB and {b} dB" in text
    assert "were not measured on pulse-shaped signals" in text
    assert "made after the results were seen" in text


def test_the_limitations_give_the_measured_range(stored):
    r, lim = stored
    text = section_text("sections_limits.md", r, lim)
    beyond = [p["designs"]["D3"]["beyond"] for row in raw_points("gan3.9") for p in row]
    s = [
        p["designs"]["D3"]["beyond"]
        for p in r.curves["points"]
        if (p["curve"], p["case"]) == ("gan3.9", "S")
    ]
    assert f"{min(s):.2f}" == f"{max(s):.2f}"
    words = f"{100 * min(beyond):.0f} to {100 * max(beyond):.0f} % of the input samples of D3 in Ku"
    assert f"{words} band and {100 * s[0]:.0f} % in S band" in text
    report = (RESULTS / "PA_SENSITIVITY.md").read_text()
    row = next(x for x in report.split("\n") if x.startswith("| S, 24 dB ve maske"))
    for turkish, english in (
        ("1,84 dB", "1.84 dB with $s = 2$"),
        ("2,14 – 2,22 dB", "2.14 to 2.22 dB"),
        ("%24–40 / %74–86", "24 to 40 % of the Gaussian and 74 to 86 % of the constant-envelope"),
    ):
        assert turkish in row and english in text


# ------------------------------------------------------------------------ definitions and citations


def test_distortion_unaware_is_defined_once(stored):
    r, lim = stored
    names = ("intro", "model", "designs", "limits")
    texts = {n: section_text(f"sections_{n}.md", r, lim) for n in names}
    assert [n for n, t in texts.items() if "*distortion-unaware*" in t] == ["designs"]
    words = "D2 knows the curve of one element and compensates its gain and phase"
    assert texts["designs"].count(words) == 1


def test_works_on_equal_consumed_power_are_described_as_they_are(stored):
    r, lim = stored
    text = paper.EQUAL_POWER_TEXT
    assert text in paper.discussion(r, lim)
    for words in (
        "only rescaled",
        "8 to 100 % of the instances",
        "resized for each precoder",
        "We did not reproduce these settings",
    ):
        assert words in text
    related = " ".join((paper.HERE / "sections_related.md").read_text().split())
    for t in (text, related):
        assert "fixed power" not in t and "fixed back-off" not in t
    assert "@liu2025sigmadelta (read in part, as a preprint)" in related
    bib = (paper.HERE / "refs.bib").read_text()
    for key in re.findall(r"@([a-z]+20\d\d[a-z]*)", text + related):
        entry = re.search(r"@\w+\{" + key + r",.*?\n\}", bib, re.S)
        assert entry, key
        assert "doi" in entry[0] or "eprint" in entry[0]
