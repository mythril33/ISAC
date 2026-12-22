"""Level plan arithmetic of the bench measurement (scripts/c3_bench_levels.py)."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

from satisac import pa

_SPEC = importlib.util.spec_from_file_location(
    "c3_bench_levels", Path(__file__).resolve().parents[1] / "scripts" / "c3_bench_levels.py"
)
levels = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(levels)


@pytest.mark.parametrize("s", [1.0, 2.0, 3.0])
def test_compression_point_of_the_rapp_law_matches_the_amplifier_model(s):
    back = levels.compression_below_saturation_db(s)
    r = 10 ** (-back / 20)
    gain = abs(pa.Rapp(s).complex_gain(np.array([r**2]))[0])
    assert 20 * np.log10(gain) == pytest.approx(-1.0, abs=1e-9)


def test_level_plan_of_the_example_in_the_experiment_plan():
    # docs/c3/EXPERIMENT_PLAN.md, 4.4: gain 20 dB, output compression +3 dBm, pad 10 dB
    plan = levels.level_plan(20.0, 3.0, pad_db=10.0)
    assert plan.sat_out_dbm == pytest.approx(5.2, abs=0.05)
    assert plan.sat_in_dbm == pytest.approx(-14.8, abs=0.05)
    assert plan.probe_peak_in_dbm == pytest.approx(-3.0, abs=0.05)
    assert plan.radio_peak_out_dbm == pytest.approx(7.0, abs=0.05)
    assert plan.attenuation_db == 30.0  # 10 dB steps; half a dB over the -25 dBm target is accepted
    assert plan.rx_peak_dbm == pytest.approx(-24.8, abs=0.05)
    assert levels.level_plan(20.0, 4.0).attenuation_db == 40.0  # one dB more needs the next step
    assert plan.radio_full_scale_dbm == pytest.approx(11.2, abs=0.05)
    assert any("less than 10 dB below its maximum" in w for w in plan.warnings)
    # leak 30 dB below the wanted signal: isolation = 30 + pad + attenuation - gain
    assert plan.isolation_needed_db == pytest.approx(30.0 + 10.0 + 30.0 - 20.0)
    stricter = levels.level_plan(20.0, 3.0, leak_margin_db=40.0, pad_db=6.0)
    assert stricter.isolation_needed_db == pytest.approx(40.0 + 6.0 + 30.0 - 20.0)


def test_warnings_follow_the_limits():
    quiet = levels.level_plan(41.0, 17.0, pad_db=10.0, amp_max_input_dbm=13.0)
    assert quiet.warnings == ()
    assert quiet.sat_in_dbm == pytest.approx(17.0 - 41.0 + 1.0 + 1.165, abs=0.01)
    # a small pad lets a wrong gain setting reach the amplifier's limit
    risky = levels.level_plan(41.0, 17.0, pad_db=0.0, amp_max_input_dbm=5.0)
    assert any("wrong gain setting" in w for w in risky.warnings)
    # the damage check uses the most the radio can put out, not what it delivers cleanly
    capped = levels.level_plan(27.9, 8.0, pad_db=10.0, amp_max_input_dbm=5.0)
    assert not any("wrong gain setting" in w for w in capped.warnings)
    worst = levels.level_plan(
        27.9, 8.0, pad_db=10.0, amp_max_input_dbm=5.0, radio_worst_out_dbm=20.0
    )
    assert any("+10.0 dBm into the amplifier" in w for w in worst.warnings)
    # an amplifier that needs more than the radio has
    hard = levels.level_plan(15.0, 19.0, pad_db=6.0)
    assert any("cannot deliver the peaks" in w for w in hard.warnings)
    # the first attenuator takes twice the saturation power
    assert quiet.first_attenuator_w == pytest.approx(2 * 10 ** ((quiet.sat_out_dbm - 30) / 10))
    text = levels.describe("x", quiet)
    assert "no warnings" in text and "attenuation after the amplifier" in text
