"""The alphabet check of candidate C3: quick run, stored result and the text made from it."""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from satisac import study

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "c3_alphabet_check.py"
STORED = ROOT / "results" / "c3" / "alphabet"


def _module():
    spec = importlib.util.spec_from_file_location("c3_alphabet_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["c3_alphabet_check"] = module
    spec.loader.exec_module(module)
    return module


check = _module()


@pytest.fixture(scope="module")
def quick(tmp_path_factory):
    out = tmp_path_factory.mktemp("alphabet")
    env = os.environ | {"PYTHONPATH": str(ROOT / "src"), "OMP_NUM_THREADS": "1"}
    command = [sys.executable, str(SCRIPT), "--quick", "--workers", "1", "--out", str(out)]
    subprocess.run(command, check=True, env=env, cwd=ROOT, capture_output=True)
    return json.loads((out / "alphabet.json").read_text()), (out / "ALPHABET.md").read_text()


def test_quick_run_has_one_point_with_both_alphabets(quick):
    data, _ = quick
    (point,) = data["points"]
    assert (point["case"], round(point["target_db"], 2)) == ("s8_nadir_p2_k4", 1.71)
    assert [(e["symbols"], e["seed"]) for e in point["d4"]] == [
        ("gaussian", check.SEEDS[0]),
        ("qpsk", check.SEEDS[0]),
    ]
    assert set(point["linear"]["D2"]) == {"gaussian", "qpsk"}
    for e in point["d4"]:
        assert e["admissible"]
        x = e["numbers"]
        assert x["sindr_db"] >= point["target_db"] - 0.01
        assert x["evm"] <= point["rules"]["evm_max"]
        assert set(x["ratio_db"]) == {name for name, *_ in check.RECEIVERS}


def test_quick_control_agrees_with_the_stored_record(quick):
    data, text = quick
    stored = json.loads((ROOT / "results/c3/data/front_s8_nadir_p2_k4.json").read_text())
    record = next(p for p in stored["points"] if abs(p["gamma_db"] - 1.713) < 0.01)
    for design, numbers in (
        ("D4", data["points"][0]["d4"][0]["numbers"]),
        ("D2", data["points"][0]["linear"]["D2"]["gaussian"]["seeds"][0]["unchanged"]),
    ):
        want = 10.0 * np.log10(record["designs"][design]["shaped"]["gs_matched"])
        assert numbers["gs_matched_db"] == pytest.approx(want, abs=check.QUICK_TOL_DB)
    assert data["plan"]["tolerance_db"] == check.QUICK_TOL_DB
    assert check.control_held(data)
    assert "with Gaussian symbols reproduces the stored" in text
    data["points"][0]["control"]["D4"]["illumination_db"] = 0.6
    assert not check.control_held(data)


def test_block_solver_changes_the_symbols_and_is_put_back():
    original = study.solve_blocks
    spec = {"key": "s8_nadir", "p": 2.0}
    scn = check.exp._scenario(spec)
    with pytest.raises(RuntimeError), check.block_solver("qpsk", False):
        blocks = study.solve_blocks(scn, 0.1, 1, 24, np.random.default_rng(0), outer_iters=1)
        assert np.allclose(np.abs(blocks.blocks[0].symbols.real), np.sqrt(0.5))
        assert np.allclose(np.abs(blocks.blocks[0].symbols.imag), np.sqrt(0.5))
        raise RuntimeError
    assert study.solve_blocks is original


def test_counts_of_a_spread():
    s = check._spread([-0.6, -0.4, 0.1, 0.5, 2.0])
    assert (s["n"], s["positive"], s["told_apart"], s["behind"]) == (5, 3, 2, 1)
    assert (s["min"], s["median"], s["max"]) == (-0.6, 0.1, 2.0)


def test_verdict_goes_target_by_target():
    def point(target, gaussian, best):
        pairs = [(p, v) for p, vs in (("gaussian", gaussian), (check.BEST, best)) for v in vs]
        rows = [{"pair": p, "lead_db": {"data_0": v}} for p, v in pairs]
        return {"target_db": target, "pairs": rows}

    points = [
        point(-9.0, [0.8, 0.9], [0.2, 0.4]),
        point(1.0, [2.0, 3.0], [-0.6, -0.4]),
        point(2.0, [2.0, 3.0], [0.6, 0.4]),
        point(3.0, [2.0, 3.0], [0.6, 0.7]),
        point(6.0, [-1.0, 0.1], [-0.7, -0.6]),
    ]
    text = check._verdict(points, "data_0", "D3")
    assert "at -9.00 dB the lead of D3 falls below the margin" in text
    assert "at 1.00 dB D3 loses its lead" in text
    assert "at 2.00 dB D3 stays ahead with QPSK for some seeds only" in text
    assert "at 3.00 dB D3 stays ahead with QPSK (" in text
    assert "at 6.00 dB D3 has no lead with Gaussian symbols that could be lost" in text


def test_end_of_the_drive_search_is_not_a_rule():
    low, high = check.OFFSET_RANGE_DB
    step = (high - low) / 2**check.OFFSET_STEPS

    def reason(offset):
        got = {"drive": {"offset_db": offset, "stopped_by": "aclr"}, "seeds": []}
        return check._linear_entry({}, 0.0, "D2", got)["drive"]["stopped_by"]

    assert reason(high - step) == "range"
    assert reason(high - 2 * step) == "aclr"


KU_SPEC = json.loads((ROOT / "results/c3/data/front_k8_vsat_p2_k4.json").read_text())["spec"]


def _recalibrated(trials, measured):
    job = {"what": "recalibrated", "args": [KU_SPEC, 7.0, ["D3"], [1]]}
    last = {"trials": trials, "sindr_measured_db": measured, "sindr_aim_db": 7.0}
    result = {"made": {"D3": {"feasible": True, "calibration": last}}}
    return {"x/recalibrated": job}, {"x/recalibrated": result}


def _trial(limit, evm, admissible):
    return {"evm_limit": limit, "evm_measured": evm, "admissible": admissible}


def test_further_search_starts_from_an_admissible_limit_or_from_the_largest_that_keeps_the_rule():
    free, over = _trial(None, 0.145, True), _trial(0.37, 0.185, False)
    tight = _trial(0.28, 0.133, False)  # keeps the rule, misses the target
    jobs = check.third_jobs(*_recalibrated([free, tight, over], 8.8))
    assert jobs["x/on target"]["args"][4] == [0.28, 0.37]
    both = [_trial(0.30, 0.16, True), tight, over]
    assert check.third_jobs(*_recalibrated(both, 8.8))["x/on target"]["args"][4] == [0.30, 0.37]
    # close to the target, nothing admissible, or no limit that breaks the rule: no search
    assert not check.third_jobs(*_recalibrated([free, tight, over], 7.05))
    assert not check.third_jobs(*_recalibrated([tight, over], 8.8))
    assert not check.third_jobs(*_recalibrated([free, tight], 8.8))


def test_left_out_targets_are_listed_with_the_designs_that_exist():
    kinds = {"gaussian": (True, False), "qpsk": (True, True)}
    results = {
        f"c/7.013/{kind}/{seed}": {"record": {"feasible": ok}}
        for kind, oks in kinds.items()
        for seed, ok in zip((1, 2), oks, strict=True)
    }
    made = {"D2": {"feasible": False}, "D3": {"feasible": True}}
    results["c/7.013/recalibrated"] = {"made": made}
    stored = {"D2": {"feasible": False}, "D3": {"feasible": False}, "D4": {"feasible": True}}
    got = check._left_out("c", 7.013, stored, results, {"seeds": [1, 2]})
    assert got["d4"] == {"gaussian": 1, "qpsk": 2}
    assert got["again"] == {"D2": False, "D3": True}
    got["case"] = "s8_nadir_p2_k4"
    text = "\n".join(check._text_left_out({"left_out": [got]}))
    assert "| S band | 7.01 | no | no | yes | 1 of 2 | 2 of 2 | no | yes |" in text
    assert check._text_left_out({"left_out": []}) == []


def test_stored_result_is_complete_and_the_text_follows_from_it():
    data = json.loads((STORED / "alphabet.json").read_text())
    assert not data["plan"]["quick"]
    assert {c: len(t) for c, t in data["plan"]["targets_db"].items()} == dict.fromkeys(
        check.CASES, 12
    )
    for case, targets in data["plan"]["targets_db"].items():  # each compared or listed, once
        seen = [p["target_db"] for p in data["points"] if p["case"] == case]
        out = [x for x in data["left_out"] if x["case"] == case]
        assert sorted([*seen, *(x["target_db"] for x in out)]) == sorted(targets)
        assert all(not all(x["stored"].values()) for x in out)
    assert any(abs(t - 1.713) < 0.01 for t in data["plan"]["targets_db"]["s8_nadir_p2_k4"])
    assert len(data["plan"]["seeds"]) >= 3
    assert check.control_held(data)
    assert set(data["code"]["stored_package"].values()) == {data["code"]["package"]}
    text = check.render(data)
    assert (STORED / "ALPHABET.md").read_text() == text
    (correlation,) = {f"{p['beam_correlation']:.2f}" for p in data["points"]}  # rounded once
    assert f"(beam correlation {correlation})" in text
    tolerance = data["target_tolerance_db"]
    for p in data["points"]:
        for kinds in p["linear"].values():
            for got in kinds.values():
                drive = got["drive"]
                if drive["stopped_by"] == "range":
                    first = got["seeds"][0]["largest_drive"]
                    assert first["admissible"]
                    assert first["long_block"]["aclr_db"] > p["rules"]["aclr_min_db"]
        for r in (r for r in p["pairs"] if r["pair"] in ("qpsk", check.BEST, check.BEST_RANKED)):
            if r["ranked"] is None:  # no variant of D3 that the detection report would rank
                assert r["pair"] == check.BEST_RANKED
                kinds = [k for k in p["linear"]["D3"] if k != "gaussian"]
                drives = ("unchanged", "largest_drive")
                assert not any(check._rankable(p, "D3", k, d) for k in kinds for d in drives)
                continue
            kind, drive = r.get("variant", {}).get("data_0", ("qpsk", "unchanged"))
            x = p["linear"]["D3"][kind]["seeds"][0][drive]
            near = abs(x["sindr_db"] - p["target_db"]) <= tolerance
            assert r["ranked"]["data_0"] == (near and x["admissible"])
            assert near or r["pair"] != check.BEST_RANKED
    for case, pairs in data["summary"].items():
        leads = []
        for p in (p for p in data["points"] if p["case"] == case):
            for e in p["d4"]:
                if e["symbols"] != "qpsk" or not e["admissible"]:
                    continue
                rows = p["linear"]["D3"]["qpsk"]["seeds"]
                d3 = next(r["unchanged"] for r in rows if r["seed"] == e["seed"])
                leads.append(d3["ratio_db"]["data_0"] - e["numbers"]["ratio_db"]["data_0"])
        seen = pairs["qpsk"]["lead_db"]["data_0"]
        assert seen["n"] == len(leads)
        assert seen["told_apart"] == sum(x >= 0.5 for x in leads)
        assert seen["behind"] == sum(x <= -0.5 for x in leads)
        assert (seen["min"], seen["max"]) == pytest.approx((min(leads), max(leads)))
