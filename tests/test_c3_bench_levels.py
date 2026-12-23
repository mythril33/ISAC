"""Level plan arithmetic of the bench measurement (scripts/c3_bench_levels.py)."""

import importlib.util
import re
import shlex
from pathlib import Path

import numpy as np
import pytest

from satisac import pa, scenarios, waveform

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
    assert plan.radio_peak_out_dbm == pytest.approx(7.1, abs=0.05)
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
    quiet = levels.level_plan(41.0, 16.5, pad_db=10.0, amp_max_input_dbm=13.0)
    assert quiet.warnings == ()
    assert quiet.sat_in_dbm == pytest.approx(16.5 - 41.0 + 1.0 + 1.165, abs=0.01)
    # a small pad lets a wrong gain setting reach the amplifier's limit
    risky = levels.level_plan(41.0, 17.0, pad_db=0.0, amp_max_input_dbm=5.0)
    assert any("wrong gain setting" in w for w in risky.warnings)
    # the damage check uses the most the radio can put out, not what it delivers cleanly; without
    # an argument that is the port rating of a B210
    default = levels.level_plan(27.9, 8.0, pad_db=10.0, amp_max_input_dbm=5.0)
    assert any("+10.0 dBm into the amplifier" in w for w in default.warnings)
    pluto = levels.level_plan(
        27.9, 8.0, pad_db=10.0, amp_max_input_dbm=5.0, radio_worst_out_dbm=10.4
    )
    assert not any("wrong gain setting" in w for w in pluto.warnings)
    # an unknown maximum input is said, not passed over
    silent = levels.level_plan(27.9, 8.0, pad_db=0.0)
    assert any("NOT checked" in w for w in silent.warnings)
    assert silent.port_cap_dbm is None and "unknown" in levels.describe("x", silent)
    # an amplifier that needs more than the radio has
    hard = levels.level_plan(15.0, 19.0, pad_db=6.0)
    assert any("cannot deliver the peaks" in w for w in hard.warnings)
    # the first attenuator takes twice the saturation power
    assert quiet.first_attenuator_w == pytest.approx(2 * 10 ** ((quiet.sat_out_dbm - 30) / 10))
    text = levels.describe("x", quiet)
    assert "no warnings" in text and "attenuation after the amplifier" in text


def test_default_drive_of_the_gaussian_sweep_is_the_permitted_one_of_the_main_case():
    limit = waveform.EmissionLimit(24.0, occupancy=scenarios.S8.occupancy)
    drive_db = 10 * np.log10(waveform.compliant_drive(pa.Rapp(2.0), limit, "gaussian"))
    planned = levels.level_plan(20.0, 3.0, sweep_above_db=0.0, papr_db=0.0)
    assert planned.sweep_peak_in_dbm - planned.sat_in_dbm == pytest.approx(drive_db, abs=0.05)


def test_highest_drive_is_the_larger_of_probe_and_sweep():
    plan = levels.level_plan(27.89, 8.01)
    assert plan.probe_peak_in_dbm == pytest.approx(plan.sat_in_dbm + 11.8)
    assert plan.sweep_peak_in_dbm == pytest.approx(plan.sat_in_dbm - 0.9 + 2.0 + 10.8)
    assert plan.peak_in_dbm == plan.sweep_peak_in_dbm  # by 0.1 dB
    assert levels.level_plan(27.89, 8.01, sweep_above_db=1.0).peak_in_dbm == plan.probe_peak_in_dbm
    high = levels.level_plan(27.89, 8.01, sweep_above_db=4.0)
    assert high.peak_in_dbm == high.sweep_peak_in_dbm == pytest.approx(plan.sat_in_dbm + 13.9)
    assert high.radio_peak_out_dbm == pytest.approx(plan.radio_peak_out_dbm + 2.0)


def test_attenuation_has_a_floor_and_the_fitted_one_is_checked():
    # a small output would need little attenuation, but the loopback rule asks for 30 dB
    assert levels.level_plan(20.0, -45.0).attenuation_db == 30.0
    # ZKL-1R5+ behind the 30 dB attenuator alone: -9.0 dBm nominal, above the -15 dBm limit
    few = levels.level_plan(40.1, 18.8, amp_max_input_dbm=13.0, fitted_attenuation_db=30.0)
    assert few.rx_peak_dbm == pytest.approx(-9.0, abs=0.05)
    assert any("RECEIVER DAMAGE: up to -7.5 dBm" in w and "50 dB" in w for w in few.warnings)
    # the tolerance counts: nominally 0.9 dB below the limit is not safe
    edge = levels.level_plan(40.1, 18.8, amp_max_input_dbm=13.0, fitted_attenuation_db=36.9)
    assert edge.rx_peak_dbm < -15.0 and any("RECEIVER DAMAGE" in w for w in edge.warnings)
    near = levels.level_plan(40.1, 18.8, amp_max_input_dbm=13.0, fitted_attenuation_db=40.0)
    assert any("less than 6 dB" in w for w in near.warnings)
    enough = levels.level_plan(40.1, 18.8, amp_max_input_dbm=13.0, fitted_attenuation_db=50.0)
    assert not any("receiver" in w.lower() for w in enough.warnings)
    low = levels.level_plan(20.0, -20.0, amp_max_input_dbm=13.0, fitted_attenuation_db=20.0)
    assert any("below the 30 dB minimum" in w for w in low.warnings)


def test_transmit_cap_and_step_1_level():
    plan = levels.level_plan(27.89, 8.01, pad_db=10.0, amp_max_input_dbm=5.0)
    assert plan.port_cap_dbm == pytest.approx(12.0)
    assert plan.radio_full_scale_dbm < plan.port_cap_dbm
    # a B210 needs 40 dB in Step 1, a Pluto 30 dB
    assert plan.step1_attenuation_db == 40.0
    assert plan.step1_rx_worst_dbm == pytest.approx(-18.5)
    pluto = levels.level_plan(27.89, 8.01, amp_max_input_dbm=5.0, radio_worst_out_dbm=10.4)
    assert pluto.step1_attenuation_db == 30.0
    assert pluto.step1_rx_worst_dbm == pytest.approx(-18.1)
    # a planned setting above the cap is reported
    hot = levels.level_plan(23.5, 7.4, pad_db=10.0, amp_max_input_dbm=5.0)
    assert any("exceeds the cap" in w for w in hot.warnings)


def test_command_line_defaults_to_the_worst_radio(capsys, monkeypatch):
    argv = ["x", "--gain", "27.89", "--p1db", "8.01", "--max-input", "5"]
    monkeypatch.setattr("sys.argv", argv)
    assert levels.main() == 0
    text = capsys.readouterr().out
    assert "wrong gain setting could put +10.0 dBm" in text and "at least 40 dB / -18.5" in text
    monkeypatch.setattr("sys.argv", argv + ["--fitted-attenuation", "20"])
    levels.main()
    assert "RECEIVER DAMAGE" in capsys.readouterr().out


def test_attenuation_rule_of_the_plan_with_its_half_db():
    # plan Section 5, rule 4: saturation output + 24.5 dB, rounded up to steps of 10 dB
    just = levels.level_plan(24.0, 13.2)  # saturation output +15.36 dBm
    assert just.sat_out_dbm + 24.5 < 40.0 < just.sat_out_dbm + 25.0
    assert just.attenuation_db == 40.0
    assert levels.level_plan(24.0, 13.4).attenuation_db == 50.0


def _parts_list_runs():
    """Commands of appendix A of the parts list and the outputs printed there."""
    text = (Path(__file__).resolve().parents[1] / "docs/c3/PARTS_LIST.md").read_text("utf-8")
    commands, outputs = re.findall(r"```text\n(.*?)```", text.split("## Ek A")[1], re.S)
    commands = [line.split(".", 1)[1] for line in commands.splitlines() if line.strip()]
    outputs = [re.sub(r"^\d+\. ", "", block) for block in outputs.strip().split("\n\n")]
    return text, list(zip(commands, outputs, strict=True))


def _run(command, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["x", *shlex.split(command)])
    assert levels.main() == 0
    return " ".join(capsys.readouterr().out.split())  # the document wraps long lines


def test_parts_list_prints_what_the_calculator_says(capsys, monkeypatch):
    text, runs = _parts_list_runs()
    assert len(runs) == 15
    for command, printed in runs:
        assert _run(command, monkeypatch, capsys) == " ".join(printed.split()), command
    # the planned peak drive of the four class-AB boards in the table of Section 4
    for name, peak in (("ADL5605", 22.0), ("ADL5606", 20.6), ("QPA9119", 24.3), ("TQP9111", 16.8)):
        command = next(c for c, _ in runs if name in c)
        assert f"radio port, peak +{peak} dBm" in _run(command, monkeypatch, capsys)
        row = next(line for line in text.splitlines() if line.startswith(f"| {name}"))
        assert row.split("|")[5].strip().startswith(f"+{peak} dBm".replace(".", ","))
