"""D2 and D3 on softer amplifier curves: how the run is set up and how it is read (DEC-59)."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def script():
    path = ROOT / "scripts" / "c3_curve_designs.py"
    spec = importlib.util.spec_from_file_location("c3_curve_designs", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_points_are_those_of_the_decision(script):
    jobs = script.jobs()
    assert len(jobs) == len(set(jobs)) == 1 + 16 + 9 + 24
    for curve in ("rapp1", "gan3.9"):
        ku = {(j[2], j[3]) for j in jobs if j[:2] == (curve, "Ku")}
        assert ku == {(la, t) for la in script.gate.LAYOUTS for t in script.gate.TARGETS_DB}
    assert script.gate.GATE_DB == 0.5


def test_configure_changes_the_amplifier_only(script, monkeypatch):
    gate, exp = script.gate, script.exp
    for owner, name in ((exp, "_amp"), (gate, "case"), (gate, "_job_seed")):
        monkeypatch.setattr(owner, name, getattr(owner, name))
    before = gate.scenario(gate.case()["spec"], "random_1")
    seed = gate._job_seed("random_1", 4.437)
    spec = script.configure("gan3.9", "Ku")
    after = gate.scenario(spec, "random_1")
    assert after.amp == script.CURVES["gan3.9"] != before.amp
    assert (after.user_u == before.user_u).all() and (after.user_gain == before.user_gain).all()
    assert (after.target_u == before.target_u).all()
    assert gate._job_seed("random_1", 4.437) == seed


def test_the_stored_report_is_current(script):
    path = script.OUT / "data" / "curve_designs.json"
    if not path.exists():
        pytest.skip("not run yet")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["stage"] != "capped":
        pytest.skip("run not finished")
    assert data["code"]["pa_curves"] == script.pa_curves_hash()
    assert data["code"]["package"] == script.exp._code_hash()
    text = (script.OUT / "CURVE_DESIGNS.md").read_text(encoding="utf-8")
    assert text == script.render(data)
    found = script.controls(data)
    assert found["stored"] <= 0.05 and found["mc"] <= 0.1


def test_equal_load_rows_hold_the_load_of_the_baseline(script):
    data = json.loads((script.OUT / "data" / "curve_designs.json").read_text(encoding="utf-8"))
    wanted = {(j[0], j[2], j[3]): load for j, load in script.unequal_loads(data)}
    rows = {(e["curve"], e["layout"], e["target_db"]): e for e in data["equal_load"]}
    assert rows.keys() == wanted.keys()
    for key, e in rows.items():
        assert e["load"] == wanted[key]
        assert e["D3"]["feasible"] and e["D2"]["feasible"]
        # the designs are accepted up to the slack of the study
        slack = script.exp.study.SINDR_SLACK
        assert wanted[key] * 0.995 < e["D3"]["dc_load"] <= wanted[key] * (1 + slack)
    assert script.redesign_spread(data) < 0.1
