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
    # end of the plotted curve (section III-B): 9.7 dB above P1dB, -3.5 dB, +16.1 degrees. The
    # coefficients give these near 0.89 of the range, not at its end (see the report)
    at = 0.891
    g = amp.polynomial(at) / GAN[0]
    assert 20 * np.log10(at / r1) == pytest.approx(9.7, abs=0.05)
    assert 20 * np.log10(abs(g)) == pytest.approx(-3.5, abs=0.05)
    assert np.degrees(np.angle(g)) == pytest.approx(16.1, abs=0.3)


def test_stored_report_is_current(script):
    data = json.loads((script.OUT / "data" / "pa_sensitivity.json").read_text(encoding="utf-8"))
    text = (script.OUT / "PA_SENSITIVITY.md").read_text(encoding="utf-8")
    assert text == script.report(data)
    for rule, stored in (("S", 1.84), ("Ku", 0.26)):
        assert script.stored_ratio(rule) == pytest.approx(stored, abs=0.005)


def stored(script):
    return json.loads((script.OUT / "data" / "pa_sensitivity.json").read_text(encoding="utf-8"))


def test_stored_rows_belong_to_these_curves_and_functions(script):
    assert stored(script)["sources"] == script.sources()


@pytest.mark.parametrize(
    ("model", "rule"),
    [("gan|3.9|0.9|1", "30"), ("gan|2.0|0.9|1", "S"), ("TLPA, 15 GHz, 100 MHz|2.0", "Ku")],
)
def test_stored_rows_are_reproduced(script, model, rule):
    old = next(e for e in stored(script)["rows"] if (e["model"], e["rule"]) == (model, rule))
    new = script.row((model, rule))
    assert new["ratio_db"] == pytest.approx(old["ratio_db"], abs=1e-6)
    for kind in ("gaussian", "ce"):
        assert new[kind]["binding"] == old[kind]["binding"]
        for key in ("drive_db", "out_db", "beyond"):
            assert new[kind][key] == pytest.approx(old[kind][key], abs=1e-6)


def test_share_beyond_counts_input_amplitudes_above_the_measured_range(script, monkeypatch):
    amp = MeasuredCurve(GAN, 3.9)
    edge = amp.r_measured
    x = np.array([0.94, 0.99, 1.01, 3.0]) * edge / np.sqrt(2.0)
    monkeypatch.setattr(script.waveform, "_test_stream", lambda *a: x)
    monkeypatch.setattr(script.waveform, "_stream_length", lambda *a: 4)
    assert script.share_beyond(amp, 2.0, "gaussian", None) == 0.5
    assert script.share_beyond(pa.Rapp(2.0), 2.0, "gaussian", None) is None


def test_curve_ends_of_the_other_amplifier():
    """Table III, second amplifier: compression at the end of the range, from the paper's table."""
    ends = {
        "TLPA, 7.225 GHz, 200 MHz": (0.991353, 0.991353 - 0.377013 + 0.191939),
        "TLPA, 15 GHz, 100 MHz": (0.461264, 0.461264 - 0.0766644),
        "TLPA, 15 GHz, 200 MHz": (0.518208, 0.518208 - 0.111147),
    }
    for name, (first, last) in ends.items():
        g = MeasuredCurve(FR3_CURVES[name]).polynomial(np.array([0.0, 1.0]))
        assert g.real == pytest.approx([first, last], abs=1e-6)


@pytest.mark.parametrize("headroom", [0.0, 3.9])
def test_numpy_and_jax_agree_and_the_gradient_is_finite(headroom):
    import jax
    import jax.numpy as jnp

    from satisac.designs import firstorder  # noqa: F401  (double precision)

    amp = MeasuredCurve(GAN, headroom)
    r2 = np.concatenate([[0.0], np.logspace(-6, 3, 200)])
    assert np.allclose(np.asarray(amp.complex_gain(jnp.asarray(r2), jnp)), amp.complex_gain(r2))
    slope = jax.vmap(jax.grad(lambda t: jnp.abs(amp.complex_gain(t, jnp)) ** 2))(jnp.asarray(r2))
    assert np.all(np.isfinite(slope))
