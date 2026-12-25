"""Gate G1 of DEC-51: layouts, verdict rule, linear design, and the text made from the json."""

import copy
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from satisac import study
from satisac.designs.firstorder import solve_first_order

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "c3_gate_baselines.py"
STORED = ROOT / "results" / "c3" / "gate"


def _module():
    spec = importlib.util.spec_from_file_location("c3_gate_baselines", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["c3_gate_baselines"] = module
    spec.loader.exec_module(module)
    return module


gate = _module()


@pytest.fixture(scope="module")
def stored():
    if not (STORED / "g1.json").exists():
        pytest.skip("the gate has not been computed")
    return json.loads((STORED / "g1.json").read_text())


# --- layouts


def test_drawing_follows_the_rule_of_the_docstring():
    layouts = gate.drawn_layouts()
    assert layouts.shape == (4, 4, 2)
    assert np.all(np.linalg.norm(layouts, axis=2) <= 1.5)
    assert min(gate.least_distance(at) for at in layouts) >= 1.2
    np.testing.assert_array_equal(layouts, gate.drawn_layouts())
    text = " ".join(gate.__doc__.split())
    for part in ("20261225", "1.5 half-power beamwidths", "at least 1.2 beamwidths apart"):
        assert part in text
    # the accepted draws, made again step by step
    rng, found = np.random.default_rng(20261225), []
    while len(found) < 4:
        r, phi = 1.5 * np.sqrt(rng.random(4)), 2.0 * np.pi * rng.random(4)
        z = r * np.exp(1j * phi)
        if min(abs(z[i] - z[j]) for i in range(4) for j in range(i)) >= 1.2:
            found.append(z)
    np.testing.assert_allclose(layouts @ [1.0, 1.0j], found, rtol=1e-12)


def test_drawn_layouts_change_the_users_only():
    spec = gate.case()["spec"]
    base = gate.scenario(spec, "stored")
    at = gate.offsets(base)
    np.testing.assert_allclose(at["sensing_bw"], (0.75, -0.9), atol=1e-12)
    np.testing.assert_allclose(
        np.linalg.norm(at["users_bw"], axis=1), (0, 1.5, 1.5, 1.5), atol=1e-9
    )
    for name, users in zip(gate.LAYOUTS[1:], gate.drawn_layouts(), strict=True):
        scn = gate.scenario(spec, name)
        np.testing.assert_allclose(gate.offsets(scn)["users_bw"], users, atol=1e-12)
        np.testing.assert_array_equal(scn.target_u, base.target_u)
        assert (scn.array, scn.amp, scn.n_sense, scn.k) == (base.array, base.amp, base.n_sense, 4)
        assert np.all(np.abs(10 * np.log10(scn.user_gain / base.user_gain.mean())) < 1.0)


# --- verdict


def _diffs(*values):
    sides = {"D3": (None, "D3"), "baseline": (None, "baseline"), "none": (None, "none")}
    rows = [sides[v] if isinstance(v, str) else (v, None) for v in values]
    return [{"db": db, "only": only} for db, only in rows]


@pytest.mark.parametrize(
    ("values", "median", "state"),
    [
        ((0.4, 0.5, 0.6, 0.1, 0.9), 0.5, "holds"),
        ((0.4, 0.49, 0.6, 0.1, 0.9), 0.49, "fails"),
        ((0.4, 0.6, "none", "none", "none"), 0.5, "undecided"),
        ((0.4, 0.7, 0.8, "none", "none"), 0.7, "holds"),
        ((0.4, 0.45, 0.7, "D3", "D3"), 0.7, "holds"),
        ((0.4, 0.45, 0.7, "baseline", "baseline"), 0.4, "fails"),
        ((0.4, 0.45, "D3", "D3", "D3"), None, "holds"),
        ((0.9, 0.9, "baseline", "baseline", "baseline"), None, "fails"),
    ],
)
def test_verdict_at_one_target(values, median, state):
    m = gate.median_of(_diffs(*values))
    assert m["median_db"] == pytest.approx(median) if median is not None else m["beyond"]
    assert m["missing"] == values.count("none")
    assert gate.verdict({"2.437": m})["targets"]["2.437"] == state


def test_gate_needs_every_target():
    good, bad = (gate.median_of(_diffs(*[x] * 5)) for x in (0.8, 0.2))
    few = gate.median_of(_diffs(0.8, "none", "none", "none", "none"))
    assert gate.verdict({"a": good, "b": good, "c": good})["gate"] == "holds"
    assert gate.verdict({"a": good, "b": bad, "c": good})["gate"] == "fails"
    assert gate.verdict({"a": good, "b": few, "c": good})["gate"] == "undecided"
    assert gate.verdict({"a": bad, "b": few, "c": good})["gate"] == "fails"


# --- linear design and search


def test_linear_design_agrees_with_that_of_the_study():
    spec = gate.case()["spec"]
    scn = gate.scenario(spec, "stored")
    gamma, power = 10.0**0.4437, 0.45
    known = solve_first_order(scn, gamma, "per_element", p_elem=power).value
    linear = gate.Linear(scn)
    knobs = np.full(64, np.log(power)), np.full(4, np.log(gamma)), np.full(4, gate.NO_FLOOR)
    w, _, violation = linear.solve(*knobs, gate.conjugate_beams(scn, 0.2))
    assert violation < 1e-4
    assert np.sum(np.abs(scn.a_target.conj() @ w) ** 2) == pytest.approx(known, rel=1e-4)
    # a floor on the received power of a user and lower limits on some elements are held
    levels, floors = knobs[0].copy(), knobs[2].copy()
    levels[:8] -= 1.0
    levels[-8:] -= 1.0
    floors[1] = np.log(5.0)
    w, _, violation = linear.solve(levels, knobs[1], floors, w)
    assert violation < 1e-4
    assert abs(scn.hh[1] @ w[:, 1]) ** 2 == pytest.approx(5.0, rel=1e-3)
    assert np.all(np.sum(np.abs(w) ** 2, axis=1) <= np.exp(levels) * (1 + 1e-4))


def test_gradient_of_the_linear_design():
    linear = gate.Linear(gate.scenario(gate.case()["spec"], "stored"))
    rng = np.random.default_rng(1)
    for white in (None, 0.01 * rng.random(4)):
        data = (linear.rows, rng.random(4), rng.random(4), white, 0.5 + rng.random(32))
        x, d = 0.3 * rng.standard_normal((2, 64 * linear.s + 1))
        lam = rng.random(41)
        up, down = (linear._lagrangian(x + s * d, lam, 3.0, *data)[0] for s in (1e-6, -1e-6))
        slope = linear._lagrangian(x, lam, 3.0, *data)[1] @ d
        assert (up - down) / 2e-6 == pytest.approx(slope, rel=1e-6)


def test_white_distortion_is_that_of_one_element_and_reaches_the_users():
    spec = gate.case()["spec"]
    scn, limits = gate.scenario(spec, "stored"), gate.exp._limits(spec)
    linear, bench = gate.Linear(scn), gate.Bench(scn, limits, 2.0, 0.2)
    useful = gate.linear_part_power(scn.amp, np.array(0.5))
    ratio = gate.pa.output_power(scn.amp, np.array(0.5)) / useful - 1.0
    white = bench.white(linear, np.full(64, np.log(useful)), np.log(2.0))
    np.testing.assert_allclose(white, 2.0 * ratio * scn.user_gain, rtol=1e-3)
    # the design adds it to the noise and keeps the signal above it by the floor
    knobs = np.full(64, np.log(useful)), np.full(4, np.log(2.0)), np.full(4, np.log(30.0))
    w, _, violation = linear.solve(*knobs, gate.conjugate_beams(scn, 0.2), white=white)
    assert violation < 1e-4
    power, total = np.abs(scn.hh @ w) ** 2, np.sum(np.abs(w) ** 2)
    signal = np.diag(power[:, :4])
    assert np.all(signal >= 30.0 * white * total * (1 - 1e-3))
    noise = power.sum(axis=1) - signal + white * total + 1.0
    assert np.all(signal >= 2.0 * noise * (1 - 1e-3))


@pytest.mark.parametrize("mode", gate.VARIANTS)
def test_search_does_not_fall_below_its_start(mode):
    spec = gate.case()["spec"]
    scn, limits = gate.scenario(spec, "stored"), gate.exp._limits(spec)
    linear, bench = gate.Linear(scn), gate.Bench(scn, limits, 10.0**0.4437, 0.2074)
    knobs = np.full(64, np.log(0.42)), np.full(4, np.log(3.2)), np.full(4, gate.NO_FLOOR)
    start = linear.solve(*knobs, gate.conjugate_beams(scn, 0.2))[0]
    seen = gate.climb(linear, bench, start, mode, steps=2)
    assert seen.merit >= bench(start).merit - 1e-3
    assert np.all(seen.ev.p_in <= limits.p_gauss * (1 + 1e-9))


# --- check without the symmetry


def test_design_with_levels_of_their_own():
    scn = gate.scenario(gate.case()["spec"], "random_1")
    paired, free = gate.Linear(scn), gate.Unpaired(scn)
    rng = np.random.default_rng(2)
    data = (free.rows, rng.random(4), rng.random(4), None, np.ones(64))
    x, d = 0.3 * rng.standard_normal((2, 128 * free.s + 1))
    lam = rng.random(73)
    up, down = (free._lagrangian(x + s * d, lam, 3.0, *data)[0] for s in (1e-6, -1e-6))
    slope = free._lagrangian(x, lam, 3.0, *data)[1] @ d
    assert (up - down) / 2e-6 == pytest.approx(slope, rel=1e-6)

    def light(w):
        return np.sum(np.abs(scn.a_target.conj() @ w) ** 2)

    # the same optimum for symmetric levels, from a start that is not symmetric
    level = np.log(0.4) + 0.2 * np.abs(np.linspace(-1.0, 1.0, 64))
    users = np.full(4, np.log(2.0)), np.full(4, gate.NO_FLOOR)
    begin = gate.conjugate_beams(scn, 0.2)
    other = begin * np.exp(0.5 * rng.standard_normal((64, 1)))
    (w, _, _), (v, _, violation) = (
        paired.solve(level, *users, begin),
        free.solve(level, *users, other),
    )
    assert violation < 1e-4
    assert light(v) == pytest.approx(light(w), rel=1e-3)
    # levels that differ between opposite elements are held
    level = level + 0.5 * rng.standard_normal(64)
    v, _, violation = free.solve(level, *users, other)
    power = np.abs(scn.hh @ v) ** 2
    signal = np.diag(power[:, :4])
    assert violation < 1e-4
    assert np.all(np.sum(np.abs(v) ** 2, axis=1) <= np.exp(level) * (1 + 1e-4))
    assert np.all(signal >= 2.0 * (power.sum(axis=1) - signal + 1.0) * (1 - 1e-4))


def test_symmetry_is_given_up_inside_the_context_only():
    spec = gate.case()["spec"]
    scn, limits = gate.scenario(spec, "stored"), gate.exp._limits(spec)
    linear, bench = gate.Unpaired(scn), gate.Bench(scn, limits, 2.0, 0.2)
    before = gate.natural_knobs, gate.directions
    w = gate.conjugate_beams(scn, 0.2) * np.linspace(0.5, 1.0, 64)[:, None]
    with gate.levels_unpaired():
        knobs = gate.natural_knobs(linear, bench, w, "both", 0.0)
        free, _ = gate.directions(linear, "both")
    np.testing.assert_allclose(knobs[:64], np.log(np.sum(np.abs(w) ** 2, axis=1)))
    assert free.shape[0] == 64
    assert (gate.natural_knobs, gate.directions) == before
    assert gate.unevenness_db(w) == pytest.approx(20.0 * np.log10(2.0))


# --- stored result and text


def test_text_follows_from_the_json(stored):
    assert gate.render(stored) == (STORED / "G1.md").read_text()
    other = copy.deepcopy(stored)
    for p in other["points"]:
        for name in ("D3", "D3@dc0.60"):
            if p["designs"][name]["feasible"]:
                p["designs"][name]["gs_db"] -= 3.0
        p["compared"] = gate.compared(p)
    for t in other["medians"]["illumination"]:
        here = [p["compared"]["illumination"] for p in other["points"]]
        here = [c for c, p in zip(here, other["points"], strict=True) if f"{p['target_db']:g}" == t]
        other["medians"]["illumination"][t] = gate.median_of(here)
    other["verdict"] = gate.verdict(other["medians"]["illumination"])
    assert other["verdict"]["gate"] == "fails"
    assert "**The gate fails.**" in gate.render(other)


def test_stored_result_is_complete_and_consistent(stored):
    assert stored["complete"]
    assert len(stored["points"]) == 15
    assert stored["control"]["largest_deviation_db"] <= 0.05
    for name in gate.LAYOUTS:
        seen = gate.offsets(gate.scenario(gate.case()["spec"], name))["users_bw"]
        np.testing.assert_allclose(stored["layouts"][name]["users_bw"], seen, atol=1e-9)
    for p in stored["points"]:
        assert p["compared"] == gate.compared(p)
    for key, by_target in stored["medians"].items():
        for t, m in by_target.items():
            here = [p for p in stored["points"] if f"{p['target_db']:g}" == t]
            assert m == gate.median_of([p["compared"][key] for p in here])
    assert stored["verdict"] == gate.verdict(stored["medians"]["illumination"])


def test_stored_further_search_is_that_of_the_kept_designs(stored):
    rows = stored["further"]["points"]
    assert len(rows) == 15
    for r, p in zip(rows, stored["points"], strict=True):
        assert (r["layout"], r["target_db"]) == (p["layout"], p["target_db"])
        assert r["kept_db"] == pytest.approx(p["designs"]["both"]["gs_db"], abs=1e-6)
        assert ("unpaired" in r) == (r["d3_uneven_db"] > gate.UNEVEN_DB)
        assert set(r["paired"]) == set(gate.PAIRED_STARTS)
        assert set(r.get("unpaired", gate.UNPAIRED_STARTS)) == set(gate.UNPAIRED_STARTS)
        assert "qpsk" in p


def test_stored_designs_are_admissible_and_the_baseline_is_not_below_d2(stored):
    rule, floor = stored["rule"], 10.0 * np.log10(1.0 - study.SINDR_SLACK)
    for p in stored["points"]:
        designs = p["designs"]
        for name, d in designs.items():
            if not d["feasible"]:
                continue
            assert d["evm"] <= rule["evm_rule"]
            assert d["sindr_excess_db"] >= floor - 1e-9
            if "@" in name:
                assert d["dc_load"] <= rule["dc_cap"] * (1.0 + study.SINDR_SLACK)
        best = p["compared"]["illumination"]["best"]
        if designs["D2"]["feasible"]:
            assert designs[best]["gs_db"] >= designs["D2"]["gs_db"]
