"""Published amplifier curves and the sensitivity report built on them (DEC-58)."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from satisac import pa
from satisac.post.pa_curves import FR3_CURVES, MeasuredCurve

ROOT = Path(__file__).resolve().parents[1]
GAN = FR3_CURVES["GaN PA, 8 GHz, 100 MHz"]


@pytest.fixture(scope="module")
def script():
    path = ROOT / "scripts" / "c3_pa_sensitivity.py"
    spec = importlib.util.spec_from_file_location("c3_pa_sensitivity", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def output(amp, r):
    return np.abs(amp.complex_gain(np.asarray(r) ** 2)) * r


@pytest.mark.parametrize("name", FR3_CURVES)
@pytest.mark.parametrize("headroom", [0.0, 2.0, 4.0])
def test_normalisation_and_saturation(name, headroom):
    amp = MeasuredCurve(FR3_CURVES[name], headroom)
    assert abs(amp.complex_gain(1e-12)) == pytest.approx(1.0, abs=1e-6)
    r = np.logspace(-3, 3, 20001)
    out = output(amp, r)
    assert np.all(np.diff(out) >= -1e-12)
    assert out[-1] == pytest.approx(1.0, abs=2e-3)
    # the output at the end of the measured range lies the headroom below saturation
    end = 20 * np.log10(output(amp, np.array([amp.r_measured]))[0])
    assert end == pytest.approx(-headroom, abs=0.35 if headroom else 1e-9)


def test_polynomial_is_followed_inside_the_range():
    c = np.asarray(GAN)
    amp = MeasuredCurve(GAN, 3.9)
    x = 0.7  # scale of the polynomial
    y = sum(a * x * abs(x) ** (2 * k) for k, a in enumerate(c))
    r = x * abs(c[0]) / amp.out_sat
    got = r * amp.complex_gain(r**2) * amp.out_sat
    assert got == pytest.approx(y * abs(c[0]) / c[0], rel=1e-12)


@pytest.mark.parametrize("splice", [0.8, 0.9, 0.95])
@pytest.mark.parametrize("headroom", [1.0, 2.0, 3.9])
def test_continuation_matches_value_and_slope(headroom, splice):
    amp = MeasuredCurve(GAN, headroom, splice)
    r0 = splice * amp.r_measured
    h = 1e-5
    left, mid, right = output(amp, r0 * np.array([1 - h, 1 - 1e-12, 1 + h]))
    assert right / left - 1 == pytest.approx(2 * (right / mid - 1), rel=1e-3)
    assert left < mid < right
    gains = np.angle(amp.complex_gain((r0 * np.array([1 - 1e-9, 1.5, 50.0])) ** 2))
    assert np.ptp(gains) < 1e-6  # the phase is held


def test_a_rapp_curve_is_continued_by_itself():
    """Fed with the series of a Rapp law and its true headroom, the class returns that law."""
    s, top = 1.0, 0.6  # input range up to 0.6 of the saturation drive
    # (1 + v)**(-1/2) with v = (top x)**2, binomial series
    coeffs, term = [], 1.0
    for k in range(60):
        coeffs.append(complex(term))
        term *= -(0.5 + k) / (k + 1) * top**2
    law = pa.Rapp(s)
    room = -20 * np.log10(output(law, np.array([top]))[0])
    amp = MeasuredCurve(tuple(coeffs), room)
    r = np.logspace(-2, 1.5, 300)
    assert np.allclose(output(amp, r), output(law, r), rtol=1e-6)
    assert amp.continuation[0] == pytest.approx(s, rel=1e-6)


def test_phase_can_be_dropped():
    r2 = np.linspace(0.01, 4.0, 50)
    on, off = (MeasuredCurve(GAN, 2.0, phase=p).complex_gain(r2) for p in (True, False))
    assert np.allclose(np.abs(on), np.abs(off))
    assert np.max(np.abs(np.angle(off))) == 0.0
    assert np.rad2deg(np.max(np.angle(on))) == pytest.approx(16.4, abs=0.3)


def test_refusals():
    with pytest.raises(ValueError, match="negative"):
        MeasuredCurve(GAN, -1.0)
    with pytest.raises(ValueError, match="splice"):
        MeasuredCurve(GAN, 1.0, 1.2)
    with pytest.raises(ValueError, match="rise"):
        MeasuredCurve((1.0 + 0j, -1.0 + 0j))
    with pytest.raises(ValueError, match="gain must fall"):
        MeasuredCurve((1.0 + 0j, 0.1 + 0j), 2.0)


def test_paper_values(script):
    """Points the paper states in its text and that the coefficients must reproduce."""
    r1, _ = script.p1db(GAN)
    amp = MeasuredCurve(GAN)
    phase = np.degrees(np.angle(amp.polynomial(r1) / GAN[0]))
    assert phase == pytest.approx(5.2, abs=0.3)
    assert script.headrooms()["end"] == pytest.approx(32.5, abs=0.1)


def test_stored_report_is_current(script):
    data = json.loads((script.OUT / "data" / "pa_sensitivity.json").read_text(encoding="utf-8"))
    text = (script.OUT / "PA_SENSITIVITY.md").read_text(encoding="utf-8")
    assert text == script.report(data)
    for rule, stored in (("S", 1.84), ("Ku", 0.26)):
        assert script.stored_ratio(rule) == pytest.approx(stored, abs=0.005)


def test_one_stored_row_is_reproduced(script):
    data = json.loads((script.OUT / "data" / "pa_sensitivity.json").read_text(encoding="utf-8"))
    name = f"gan|{script.headrooms()['sat']}|0.9|1"
    old = next(r for r in data["rows"] if (r["model"], r["rule"]) == (name, "30"))
    assert script.row((name, "30"))["ratio_db"] == pytest.approx(old["ratio_db"], abs=1e-6)
