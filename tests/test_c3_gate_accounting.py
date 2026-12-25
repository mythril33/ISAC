"""Gate G2 of candidate C3: the changed error definitions, the rule and the stored result."""

import importlib.util
import json
import sys
from pathlib import Path

import jax.numpy as jnp
import numpy as np
import pytest

from satisac import pa, scenarios, study, waveform
from satisac.array import UPA
from satisac.designs import constant_envelope as ce
from satisac.designs import firstorder
from satisac.evaluate import Evaluation, evaluate
from satisac.scenario import Scenario

ROOT = Path(__file__).resolve().parents[1]
STORED = ROOT / "results" / "c3" / "gate"


def _module(name="c3_gate_accounting"):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


gate = _module()


@pytest.fixture(scope="module")
def scn():
    users = np.array([[0.0, 0.0], [0.35, 0.1]])
    return Scenario(UPA(4, 4), users, np.array([1.0, 1.0]), np.array([[-0.3, 0.3]]), pa.Rapp(p=2.0))


@pytest.fixture(scope="module")
def precoder(scn):
    rng = np.random.default_rng(3)
    w = scn.hh.conj().T @ np.eye(2, 3) + 0.4 * (rng.standard_normal((16, 3, 2)) @ [1, 1j])
    return 0.8 * w / np.sqrt(np.mean(np.sum(np.abs(w) ** 2, axis=1)))


def test_linear_error_holds_the_interference_only_inside_the_context(scn, precoder):
    ev = evaluate(scn, precoder)
    plain = np.sqrt(ev.distortion / ev.signal)
    every = np.sqrt((ev.distortion + ev.interference) / ev.signal)
    before = firstorder._model, vars(Evaluation)["evm"], study.calibration_values
    args = (jnp.asarray(precoder), scn.hh, scn.a_target, scn.amp, "amplifier", 16, 96)
    assert ev.evm == pytest.approx(plain)
    with gate.linear_error_of_own_symbols():
        assert ev.evm == pytest.approx(every)
        assert np.sqrt(firstorder._model(*args)[-1]) == pytest.approx(every, rel=1e-6)
    assert ev.evm == pytest.approx(plain)
    assert np.sqrt(firstorder._model(*args)[-1]) == pytest.approx(plain, rel=1e-4)
    assert before == (firstorder._model, vars(Evaluation)["evm"], study.calibration_values)
    assert np.all(every > 1.2 * plain)  # the two definitions differ in this example


def test_linear_solver_keeps_the_limit_of_the_changed_definition(scn):
    with gate.linear_error_of_own_symbols():
        res = firstorder.solve_first_order(scn, 1.0, evm_max=0.3, n_sense=1)
        assert res.feasible
        ev = evaluate(scn, res.w)
        assert ev.evm.max() <= 0.3 * (1 + 1e-3)
    free = evaluate(scn, firstorder.solve_first_order(scn, 1.0, evm_max=0.3, n_sense=1).w)
    assert np.max(np.sqrt((free.distortion + free.interference) / free.signal)) > 0.3
    assert free.sensing_gain > ev.sensing_gain


def test_calibration_block_is_that_of_the_study(scn, precoder):
    sindr, evm = study.calibration_values(scn, precoder, 256, 5)
    wf = gate._calibration_block(scn, precoder, 256, 5, True)
    assert (sindr, evm) == (wf.sindr.min(), wf.evm.max())
    own_sindr, own_evm = gate._own_calibration_values(scn, precoder, 256, 5)
    assert own_sindr == sindr and own_evm > evm


def test_error_of_streams_is_zero_for_a_linear_map_and_counts_the_rest():
    rng = np.random.default_rng(1)
    s = rng.standard_normal((3, 200)) + 1j * rng.standard_normal((3, 200))
    a = np.eye(3) + 0.3 * rng.standard_normal((3, 3))
    noise = 0.1 * (rng.standard_normal((3, 200)) + 1j * rng.standard_normal((3, 200)))
    fit = gate.stream_fit(np.eye(3), a @ s, s)
    assert fit == pytest.approx(a)
    assert gate.evm_of_streams(a @ s, s, fit) == pytest.approx(np.zeros(3), abs=1e-12)
    r = a @ s + noise
    fit = gate.stream_fit(np.eye(3), r, s)
    rest = r - fit @ s
    expected = np.linalg.norm(rest, axis=1) / np.linalg.norm(np.diag(fit)[:, None] * s, axis=1)
    assert gate.evm_of_streams(r, s, fit) == pytest.approx(expected)


def test_blocks_without_a_limit_are_those_of_the_study(scn):
    kwargs = {"gamma": 0.5, "n_blocks": 2, "n_symbols": 16, "a_out": 0.9}
    study_blocks = ce.solve_blocks(scn, rng=np.random.default_rng(2), **kwargs)
    with gate.d4_error_of_streams():
        mine = gate.solve_blocks_of_streams(scn, rng=np.random.default_rng(2), **kwargs)
    assert np.array_equal(mine.blocks[1].y, study_blocks.blocks[1].y)
    assert np.all(mine.evm <= study_blocks.evm + 1e-12)


def test_blocks_keep_the_limit_on_what_the_streams_do_not_explain(scn, precoder):
    before = ce._block_metrics, ce.symbol_streams
    kwargs = {"gamma": 0.5, "n_blocks": 2, "n_symbols": 24, "a_out": 0.9, "evm_max": 0.15}
    kwargs["w_init"] = precoder
    theirs = ce.solve_blocks(scn, rng=np.random.default_rng(2), **kwargs)
    with gate.d4_error_of_streams():
        mine = gate.solve_blocks_of_streams(scn, rng=np.random.default_rng(2), **kwargs)
    assert before == (ce._block_metrics, ce.symbol_streams)
    symbols = np.concatenate([b.symbols for b in theirs.blocks], axis=1)
    assert mine.blocks[0].symbols == pytest.approx(symbols)
    assert mine.feasible and theirs.feasible
    assert mine.evm.max() == pytest.approx(0.15, rel=1e-3)
    assert mine.sindr.min() >= 0.5 * (1 - 1e-3)
    assert ce.pool(scn, mine.blocks).evm.max() > 0.15  # interference is no error here
    assert mine.sensing_gain > theirs.sensing_gain


def test_d4_context_measures_like_a_linear_design_and_is_undone(scn, precoder):
    before = study.solve_blocks, waveform.evaluate_block
    rng = np.random.default_rng(4)
    s = rng.standard_normal((3, 128)) + 1j * rng.standard_normal((3, 128))
    x = precoder @ s
    plain = waveform.evaluate_block(scn, x, s[:2])
    fitted = waveform.evaluate_block(scn, x, s[:2], streams=s[:2])
    with gate.d4_error_of_streams():
        inside = waveform.evaluate_block(scn, x, s[:2])
        assert study.solve_blocks is gate.solve_blocks_of_streams
    assert np.array_equal(inside.evm, fitted.evm) and np.array_equal(inside.sindr, plain.sindr)
    assert np.all(inside.evm < plain.evm)
    assert before == (study.solve_blocks, waveform.evaluate_block)


def test_drawn_layouts_are_those_of_g1():
    """The first positions, and the function of the script of G1 where that script is there."""
    at = gate.drawn_layouts()
    assert at.shape == (4, 4, 2) and gate.LAYOUTS[0] == "stored" and len(gate.LAYOUTS) == 5
    assert at[0, 0] == pytest.approx([-0.31, 1.33], abs=5e-3)
    assert at[3, 3] == pytest.approx([0.94, 0.88], abs=5e-3)
    assert np.all(np.linalg.norm(at, axis=-1) <= gate.RADIUS_BW)
    assert min(gate.least_distance(a) for a in at) >= gate.MIN_SPACING_BW
    path = ROOT / "scripts" / "c3_gate_baselines.py"
    if path.exists():
        assert np.array_equal(at, _module("c3_gate_baselines").drawn_layouts())


def test_a_layout_moves_the_users_only():
    spec = json.loads((ROOT / f"results/c3/data/front_{gate.KU}.json").read_text())["spec"]
    build = gate.exp._scenario
    plain = build(spec)
    with gate.users_at("stored"):
        assert np.array_equal(gate.exp._scenario(spec).user_u, plain.user_u)
    with gate.users_at("random_2"):
        moved = gate.exp._scenario(spec)
    assert gate.exp._scenario is build
    assert gate.offsets(moved)["users_bw"] == pytest.approx(gate.drawn_layouts()[1])
    assert np.array_equal(moved.target_u, plain.target_u) and moved.amp == plain.amp
    assert gate.offsets(plain)["users_bw"][0] == pytest.approx([0.0, 0.0], abs=1e-12)
    assert np.ptp(plain.user_gain / moved.user_gain) > 0.0  # the gain follows the position


def test_qpsk_blocks_keep_the_alphabet_and_the_limit(scn, precoder):
    kwargs = {"gamma": 0.5, "n_blocks": 2, "n_symbols": 24, "a_out": 0.9, "evm_max": 0.15}
    kwargs["w_init"] = precoder
    before = study.solve_blocks, study._normalised_block, gate.solve_blocks_of_streams
    with gate.qpsk_streams():
        theirs = study.solve_blocks(scn, rng=np.random.default_rng(2), **kwargs)
        drawn = study._normalised_block(3, 50, np.random.default_rng(1))
        with gate.d4_error_of_streams():
            mine = study.solve_blocks(scn, rng=np.random.default_rng(2), **kwargs)
    assert before == (study.solve_blocks, study._normalised_block, gate.solve_blocks_of_streams)
    symbols = np.concatenate([b.symbols for b in theirs.blocks], axis=1)
    assert mine.blocks[0].symbols == pytest.approx(symbols)
    for s in (symbols, drawn):
        assert np.abs(s.real) == pytest.approx(np.sqrt(0.5))
        assert np.abs(s.imag) == pytest.approx(np.sqrt(0.5))
    assert mine.feasible and mine.evm.max() <= 0.15 * (1 + 1e-3)
    assert mine.sensing_gain > theirs.sensing_gain


@pytest.mark.parametrize(
    ("losses", "verdict"),
    [
        ({"A": {"x": [0.6, 0.6, 0.5, 0.1, 0.1]}, "B": {"x": [0.7] * 5}}, "holds"),
        ({"A": {"x": [0.6, 0.6, 0.49, 0.1, 0.1]}, "B": {"x": [0.7] * 5}}, "fails"),
        ({"A": {"x": [0.6] * 5, "y": [0.6, 0.6, None, None, None]}}, "undecided"),
        ({"A": {"x": [0.1, 0.1, 0.1, None, None], "y": [None] * 5}}, "fails"),
        ({"A": {"x": [None] * 5}, "B": {"x": [0.5, 0.6, 0.6, None, None]}}, "holds"),
        ({"A": {"x": [None] * 5}}, "undecided"),
    ],
)
def test_rule(losses, verdict):
    assert gate.decide(losses)["verdict"] == verdict


def test_array_gain_of_one_beam_is_zero_decibel():
    shaped = {"gs": 0.5, "gs_matched": 0.25, "obo_db": 10 * np.log10(2.0)}
    got = gate.readings({"shaped": shaped, "gs": 0.5, "obo_db": 10 * np.log10(2.0)})
    assert got["total"]["array_gain"] == pytest.approx(0.0)
    assert got["in_band"]["array_gain"] == pytest.approx(-10 * np.log10(2.0))


def test_the_plan_covers_the_gate():
    middle = (2.437, 4.437, 5.937)
    rows = gate.points()
    deciding = [(p.layout, p.target) for p in rows if p.part == "gate"]
    assert sorted(deciding) == sorted((x, t) for x in gate.LAYOUTS for t in middle)
    for p in rows:
        if p.part == "gate":
            assert (p.case, p.alphabet, p.seed) == ("k8_vsat_p2_k4", "gaussian", 20261222)
    qpsk = [(p.layout, p.target) for p in rows if p.alphabet == "qpsk"]
    assert sorted(qpsk) == sorted(deciding)
    # five kinds of job; the other case has no D4 with joint blocks
    assert len(gate.plan()) == 5 * (15 + 6 + 15) + 4 * 6
    for case, target in {(p.case, p.target) for p in rows}:
        front = json.loads((ROOT / f"results/c3/data/front_{case}.json").read_text())
        assert any(abs(p["gamma_db"] - target) < 1e-3 for p in front["points"])
        assert front["spec"]["key"] in scenarios.REFERENCE


@pytest.fixture(scope="module")
def stored():
    return json.loads((STORED / "g2.json").read_text())


def test_the_stored_result_is_complete_and_made_with_this_code(stored):
    assert stored["jobs"] == {"planned": len(gate.plan()), "done": len(gate.plan())}
    assert stored["control"]["ok"] and stored["control"]["largest_db"] <= gate.CONTROL_TOL_DB
    assert stored["code"]["package"] == gate.exp._code_hash()
    for name, digest in stored["code"]["computation"].items():
        assert digest == gate.computation(*name.split("/"))


def test_the_stored_verdict_follows_from_the_stored_designs(stored):
    """From the designs alone: the brightest admissible D4 against the D3 of each definition."""
    d4 = {"A": ["D4/own", "D4 joint/own"], "B": ["D4/own", "D4 joint/own", "D4/streams"]}
    medians = {}
    for name, d3 in {"A": "D3/own", "B": "D3/streams"}.items():
        losses = {}
        for p in stored["points"]:
            if p["part"] != "gate":
                continue
            assert p["alphabet"] == "gaussian" and p["seed"] == stored["seeds"][0]
            made = [p["designs"][k] for k in d4[name] if p["designs"][k]["feasible"]]
            pair = (
                p["designs"][d3],
                max(made, key=lambda d: d["readings"]["symbol"]["illumination"]),
            )
            for d in pair:
                assert d["feasible"] and d["sindr_measured_db"] >= p["target_db"] - 0.01
            gain = [d["readings"]["total"] for d in pair]
            gain = [g["illumination"] - g["power"] for g in gain]
            losses.setdefault(p["target_db"], []).append(gain[0] - gain[1])
        assert [len(v) for v in losses.values()] == [len(gate.LAYOUTS)] * 3
        medians[name] = [float(np.median(v)) for v in losses.values()]
        rows = stored["readings"]["total"]["definitions"][name]["targets"].values()
        assert [r["median_db"] for r in rows] == pytest.approx(medians[name])
    holds = all(m >= 0.5 for v in medians.values() for m in v)
    assert stored["verdict"] == ("holds" if holds else "fails")


def test_the_stored_qpsk_designs_are_those_of_the_alphabet_check(stored):
    """At every target that ``results/c3/alphabet`` holds, by then or later."""
    mine = [p for p in stored["points"] if p["part"] == "qpsk"]
    found = gate.qpsk_control(mine)
    assert len(found) >= 3 and stored["qpsk_control"]
    for _, _, here, there in found:
        assert here == pytest.approx(there, abs=0.05)


def test_no_text_claims_a_loss_that_the_layouts_do_not_share(stored):
    losses = [p["compared"]["B"]["total"]["loss"] for p in stored["points"] if p["part"] == "gate"]
    assert len(losses) == 15 and min(losses) < 0 < max(losses)
    text = (STORED / "G2.md").read_text()
    assert "The sign changes with the layout" in text
    assert "departed from DEC-51" in text
    # what DEC-51 asks to be reported is complete, and the text says when it was made
    qpsk = {(p["layout"], p["target_db"]) for p in stored["points"] if p["part"] == "qpsk"}
    gauss = {(p["layout"], p["target_db"]) for p in stored["points"] if p["part"] == "gate"}
    assert qpsk == gauss and len(qpsk) == 15
    assert "**Outstanding:**" not in text and "were computed after the verdict" in text


def test_every_design_keeps_the_rule_in_its_own_definition(stored):
    for p in stored["points"]:
        for key, d in p["designs"].items():
            accounting = "own" if "/own" in key else "streams"
            if d["feasible"]:
                assert d["evm_measured"][accounting] <= stored["evm_rule"] * (1 + 1e-9), key
                assert d["evm_measured"]["streams"] <= d["evm_measured"]["own"]


def test_the_text_is_the_one_made_from_the_stored_numbers(stored):
    assert (STORED / "G2.md").read_text() == gate.render(stored)
