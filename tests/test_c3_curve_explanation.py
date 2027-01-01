"""The evaluation behind the explanation in the paper (``c3_curve_explanation.py``)."""

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import c3_curve_explanation as script  # noqa: E402

from satisac import pa  # noqa: E402

curves = script.curves


@pytest.fixture(scope="module")
def data():
    return json.loads(script.OUT.read_text())


@pytest.mark.parametrize("name", ["rapp2", "rapp1", "gan3.9"])
def test_the_distortion_ratio_is_that_of_simulated_samples(name):
    """Two elements with unequal drive: regression of sampled outputs on their inputs."""
    amp, rng = curves.CURVES[name], np.random.default_rng(5)
    w = np.array([[0.5, 0.3j], [1.1, -0.9]])
    s = (rng.standard_normal((2, 400_000)) + 1j * rng.standard_normal((2, 400_000))) / math.sqrt(2)
    linear = total = 0.0
    for x in w @ s:
        y = pa.amplify(amp, x)
        g = np.vdot(x, y) / np.vdot(x, x)
        linear += abs(g) ** 2 * np.mean(np.abs(x) ** 2)
        total += np.mean(np.abs(y) ** 2)
    expected = 10 * math.log10((total - linear) / linear)
    assert script.distortion_db(amp, w) == pytest.approx(expected, abs=0.05)


@pytest.mark.parametrize("name", ["rapp2", "rapp1", "gan3.9"])
def test_the_evenly_driven_array_has_the_asked_ratio(name):
    amp = curves.CURVES[name]
    for drive_db in (-3.0, 2.0, 6.0):
        p = np.full(4, 10 ** (drive_db / 10))
        ratio = script.distortion_db(amp, np.sqrt(p)[:, None])
        output = 10 * math.log10(pa.output_power(amp, p)[0])
        assert script.even_output_db(amp, ratio) == pytest.approx(output, abs=1e-3)


def test_the_stored_file_holds_every_point_once_and_the_loss_follows_from_it(data):
    keys = [(p["curve"], p["case"], p["layout"], p["target_db"]) for p in data["points"]]
    assert keys == script.jobs() and len(set(keys)) == len(keys) == 61
    again = json.loads(json.dumps(data["points"]))
    for p in again:
        for n in ("D2", "D3"):
            del p[n]["even_loss_db"]
    script.add_even_loss(again)
    for p, q in zip(again, data["points"], strict=True):
        for n in ("D2", "D3"):
            assert p[n]["even_loss_db"] == pytest.approx(q[n]["even_loss_db"], abs=1e-3)
            assert ("wrong" in q[n]) is (q["case"] == "Ku" and q["curve"] in script.WRONG)


def test_the_redesigns_take_the_targets_where_d2_stays_below_the_cap(data, monkeypatch):
    asked = []

    def fake(task, work, state):
        asked.append(task)
        return {n: {"feasible": True, "gs_db": 0.0, "dc_load": task[1]} for n in ("D2", "D3")}

    monkeypatch.setattr(curves, "equal_load", fake)
    rows = script.lowest(Path("unused"))
    front = {
        p["gamma_db"]: p["designs"] for p in json.loads(script.gate.FRONT.read_text())["points"]
    }
    below = [
        t
        for t, d in front.items()
        if (d.get("D2@dc0.60") or {}).get("feasible") and d["D2@dc0.60"]["dc_load"] < 0.5994
    ]
    assert [job for job, _ in asked] == [("rapp2", "Ku", "stored", t) for t in below]
    assert [load for _, load in asked] == [front[t]["D2@dc0.60"]["dc_load"] for t in below]
    assert [e["target_db"] for e in data["lowest"]] == pytest.approx(below)
    for row, kept in zip(rows, data["lowest"], strict=True):
        assert row["stored_d2_gs_db"] == pytest.approx(kept["stored_d2_gs_db"], abs=1e-3)
        assert row["load"] == pytest.approx(kept["load"], abs=1e-3)
