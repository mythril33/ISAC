"""The capture script: safety rules, order of the steps, files. The radio is not tested here."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import c3_bench_capture as cap  # noqa: E402
import c3_bench_steps as steps  # noqa: E402

FREQ, RATE = 450e6, 20e6


def power(offset=-70.0, top=80, step=5, **other):
    table = [[float(g), g + offset] for g in range(0, top + 1, step)]
    return {"freq_hz": FREQ, "rate_hz": RATE, "table": table} | other


def alone(**other):
    base = {"freq_hz": FREQ, "rate_hz": RATE, "path": "cable", "attenuation_db": 40.0}
    base |= {"isolation_db": 60.0, "port_power": power(), "amplifier": None}
    return base | other


def driven(amp=(), **other):
    # the small amplifier of the plan: saturation about +11.2 dBm, takes +5 dBm
    a = {"model": "example", "pad_db": 10.0, "max_input_dbm": 5.0, "saturation_dbm": 11.2}
    a |= {"port_cap_dbm": 12.0, "supply_v": 15.0, "supply_a": 0.06}
    return alone(amplifier=a | dict(amp)) | other


def rules(setup, gain):
    return " | ".join(cap.broken_rules(cap.checked_setup(setup), gain))


def yes(asked):
    return lambda text: asked.append(text)


# ----------------------------------------------------------------------------- rules
def test_the_planned_settings_break_no_rule():
    assert rules(alone(), 80.0) == ""
    assert rules(driven(), 80.0) == ""


@pytest.mark.parametrize(
    "setup, gain, rule",
    [
        (alone(attenuation_db=30.0), 0.0, "rule 3"),
        (alone(isolation_db=None), 55.0, "rule 15"),  # -15 dBm at the port, at most -20
        (alone(isolation_db=None, port_power=None), 41.0, "rule 15"),
        (alone(isolation_db=None, port_power=power(top=35)), 38.0, "rule 15"),
        (alone(isolation_db=30.0), 80.0, "rule 15"),  # +10 dBm, at most +5
        (alone(isolation_db=60.0, port_power=power(-60.0)), 80.0, "at the receiver"),
        (alone(isolation_db=60.0, port_power=None), 10.0, "at the receiver"),
        (driven(attenuation_db=30.0), 0.0, "rule 4"),
        (driven({"pad_db": 6.0}), 0.0, "without a new cap"),
        (driven({"pad_db": 6.0, "port_cap_dbm": 8.0}), 80.0, "rule 9"),
        (driven(), 81.0, "above the highest measured"),
        (driven(port_power=None), 0.0, "port power not measured"),
        (driven(path="terminated"), 0.0, "rule 8"),
        (alone(), 90.0, "outside"),
    ],
)
def test_each_rule_stops_what_it_is_for(setup, gain, rule):
    assert rule in rules(setup, gain)


def test_limits_themselves_are_allowed():
    assert rules(alone(isolation_db=None), 50.0) == ""  # -20 dBm
    assert rules(alone(isolation_db=None, port_power=None), 40.0) == ""
    assert rules(driven({"pad_db": 16.0, "port_cap_dbm": 18.0}, port_power=None), 60.0) == ""
    assert rules(alone(path="terminated", attenuation_db=0.0, isolation_db=None), 50.0) == ""


def test_the_port_power_is_never_read_low():
    table = np.array([[0.0, -60.0], [10.0, -48.0], [20.0, -49.0]])
    assert cap.port_dbm(table, 3.0) == -48.0  # the next measured gain above
    assert cap.port_dbm(table, 20.0) == -48.0  # not less than at a lower gain
    assert cap.port_dbm(table, 21.0) == cap.port_dbm(None, 0.0) == 20.0


@pytest.mark.parametrize(
    "change, text",
    [
        ({"port_power": power(rate_hz=30e6)}, "another rate_hz"),
        ({"port_power": power(freq_hz=2e9)}, "another freq_hz"),
        ({"attenuation_db": None}, "a number is needed"),
        ({"attenuation_db": float("nan")}, "a number is needed"),
        ({"isolation_db": "60"}, "a number is needed"),
        ({"path": "antenna"}, "path must be"),
        ({"isolaton_db": 60.0}, "unknown"),
    ],
)
def test_a_setup_that_is_not_complete_is_refused(change, text):
    with pytest.raises(cap.Refused, match=text):
        cap.checked_setup(alone(**change))


def test_a_missing_field_is_not_a_switched_off_rule():
    setup = alone()
    del setup["isolation_db"]
    with pytest.raises(cap.Refused, match="missing"):
        cap.checked_setup(setup)
    with pytest.raises(cap.Refused, match="a number is needed"):
        cap.checked_setup(driven({"max_input_dbm": None}))


# ----------------------------------------------------------------------------- session
def plan_of(gains=(50.0,), level=-16.0, repeat=1):
    return [cap.entry("gaussian", 0, 512, level, g, 20.0, 4, repeat) for g in gains]


def test_nothing_is_opened_or_asked_if_a_rule_is_broken(tmp_path):
    opened, asked = [], []
    plan = plan_of([20.0, 80.0])
    with pytest.raises(cap.Refused, match="rule 15"):
        cap.session(alone(isolation_db=30.0), plan, tmp_path, lambda: opened.append(1), yes(asked))
    with pytest.raises(cap.Refused, match="lower its level"):
        cap.session(alone(), plan_of(level=-6.0), tmp_path, lambda: opened.append(1), yes(asked))
    assert not opened and not asked and not list(tmp_path.iterdir())


def test_order_disconnect_tune_connect_then_rise_in_small_steps(tmp_path):
    radio, order = cap.Simulated(), []

    def ask(text):
        order.append((text, list(radio.log)))

    assert cap.session(driven(), plan_of([62.0, 50.0]), tmp_path, lambda: radio, ask) == 2
    assert "söküldü" in order[0][0] and order[0][1] == []  # before the radio is tuned
    assert "15 V" in order[1][0]
    assert order[1][1] == [("tune", FREQ, RATE), ("gain", 0.0)]  # lowest gain when connected
    assert [k[0] for k in radio.log].count("tune") == 1
    gains = [0.0] + [k[1] for k in radio.log if k[0] == "gain"]
    assert np.max(np.diff(gains)) <= 5.0 + 1e-9
    assert gains[-1] == 62.0 and radio.log[-1] == ("close",)


def test_a_no_from_the_operator_stops_before_the_first_sample(tmp_path):
    radio = cap.Simulated()

    def no(text):
        raise cap.Refused("stopped by the operator")

    with pytest.raises(cap.Refused):
        cap.session(alone(), plan_of(), tmp_path, lambda: radio, no)
    assert not [k for k in radio.log if k[0] in ("play", "listen")]
    assert radio.log[-1] == ("close",)


def test_the_rise_stops_before_the_receiver_overloads(tmp_path):
    peaks = []

    class Watched(cap.Simulated):
        def play(self, x, frames):
            y = super().play(x, frames)
            peaks.append(cap.seen(y)["peak_dbfs"])
            return y

    radio = Watched()
    plan = [cap.entry("gaussian", 0, 512, -12.0, 80.0, 20.0, 4)]
    with pytest.raises(cap.Refused, match="lower the receive gain"):
        cap.session(alone(), plan, tmp_path, lambda: radio, yes([]))
    assert max(k[1] for k in radio.log if k[0] == "gain") < 80.0
    assert -10.0 < max(peaks) < steps.PEAK_DBFS[1]  # the step that would pass the limit is not made
    assert not list(tmp_path.iterdir())


class Loses(cap.Simulated):
    """Loses samples in the first ``n`` captures of whole records."""

    def __init__(self, n):
        super().__init__()
        self.n = n

    def play(self, x, frames):
        if frames > 1 and self.n > 0:
            self.n -= 1
            raise cap.StreamFault("overflow")
        return super().play(x, frames)


def test_a_capture_with_lost_samples_is_repeated_and_not_for_ever(tmp_path):
    assert cap.session(alone(), plan_of(), tmp_path / "a", lambda: Loses(2), yes([])) == 1
    with pytest.raises(cap.Refused, match="lost 3 times"):
        cap.session(alone(), plan_of(), tmp_path / "b", lambda: Loses(3), yes([]))
    assert not list((tmp_path / "b").iterdir())


def test_a_slip_that_the_driver_does_not_report_is_refused(tmp_path):
    class Slips(cap.Simulated):
        def play(self, x, frames):
            y = super().play(x, frames)
            return np.concatenate([y[:9000], y[9001:], y[-1:]]) if frames > 1 else y

    with pytest.raises(ValueError):
        cap.session(alone(), plan_of(), tmp_path, Slips, yes([]))
    assert not list(tmp_path.iterdir())


def test_files_are_those_the_analysis_reads_and_are_never_replaced(tmp_path):
    n = cap.session(alone(), plan_of(repeat=2), tmp_path, cap.Simulated, yes([]))
    files = sorted(tmp_path.glob("*.npz"))
    assert n == len(files) == 2
    settings = steps.tool.SETTINGS | {"n_symbols": 512}
    rows = steps.measure_all(tmp_path, steps.STEP1_FIELDS, settings, steps.measure_radio)
    assert [r["tx_gain_db"] for r in rows] == [50.0, 50.0]
    assert np.load(files[0])["simulated"]
    meta = json.loads(files[0].with_suffix(".json").read_text())
    assert meta["simulated"] and meta["setup"]["attenuation_db"] == 40.0
    assert not [k for k in json.dumps(meta).lower().split('"') if "serial" in k]
    before = files[0].read_bytes()
    with pytest.raises(cap.Refused, match="exist already"):
        cap.session(alone(), plan_of(repeat=2), tmp_path, cap.Simulated, yes([]))
    assert files[0].read_bytes() == before


# ----------------------------------------------------------------------------- plans
def test_plans_are_those_of_the_steps():
    table = cap.make_plan("table", range(50, 62, 2), 20.0)
    assert len(table) == 42 and {e["family"] for e in table} == {"ce"}
    curve = cap.make_plan("curve", [60.0], 20.0, [-15.0], 4)
    assert len({tuple(e["seed"]) for e in curve}) == steps.CURVE_SIGNALS
    assert {e["n_symbols"] for e in curve} == {steps.CURVE_SYMBOLS}
    assert cap.make_plan("repeat", [60.0], 20.0, [-16.0])[0]["repeat"] == steps.N_REPEAT
    for bad in (
        ("table", [50.0], ()),
        ("table", range(50, 56), ()),
        ("curve", [1.0, 2.0], [-15.0]),
    ):
        with pytest.raises(cap.Refused):
            cap.make_plan(bad[0], bad[1], 20.0, bad[2])


# ----------------------------------------------------------------------------- port power
GAINS = [*range(0, 90, 5), 89.75]


def test_power_meter_sweep_stops_at_the_limit_of_rule_15():
    radio = cap.Simulated()
    got = cap.port_power(
        alone(isolation_db=None, port_power=None),
        GAINS,
        lambda: radio,
        ask=yes([]),
        read=lambda g: g - 70.0 - 40.0,  # behind 40 dB
    )
    # -25 dBm at 45 dB; the step to 50 dB could reach -19 dBm
    assert got["table"][-1] == [45.0, -25.0]
    assert max(k[1] for k in radio.log if k[0] == "hold") == 45.0
    cap.checked_setup(alone(port_power=got))


def test_sweep_without_a_meter_counts_its_top_as_the_rating_of_the_port():
    setup = alone(port_power=None, attenuation_db=40.0)
    got = cap.port_power(setup, GAINS, cap.Simulated, relative=True, rx_gain=-15.0, ask=yes([]))
    table = np.array(got["table"])
    assert table[-1].tolist() == [89.75, 20.0]
    assert table[0, 0] == 50.0  # weaker readings are too coarse and are left out
    np.testing.assert_allclose(table[:, 1], table[:, 0] - 69.75, atol=0.05)
    assert cap.port_dbm(table, 0.0) == table[0, 1]


@pytest.mark.parametrize(
    "setup, gains, relative, text",
    [
        (alone(isolation_db=40.0), GAINS, True, "45 dB of isolation"),
        (alone(isolation_db=None), GAINS, True, "45 dB of isolation"),
        (alone(), GAINS[:-1], True, "must reach"),
        (alone(), [0, 10], False, "at most 5 dB"),
        (alone(), [10], False, "at most 5 dB"),
        (alone(attenuation_db=30.0), GAINS, False, "rule 3"),
        (driven(), GAINS, False, "without the amplifier"),
    ],
)
def test_port_power_is_not_measured_against_the_rules(setup, gains, relative, text):
    with pytest.raises(cap.Refused, match=text):
        cap.port_power(setup, gains, lambda: pytest.fail("opened"), relative, ask=yes([]))


# ----------------------------------------------------------------------------- command line
def test_command_line_from_the_empty_template_to_simulated_files(tmp_path, monkeypatch, capsys):
    setup, plan = tmp_path / "setup.json", tmp_path / "plan.json"
    assert cap.main(["template", "--out", str(setup)]) == 0
    args = ["plan", "repeat", "--out", str(plan), "--tx-gains", "40", "--rx-gain", "30"]
    assert cap.main([*args, "--levels", "-16"]) == 0
    both = ["--setup", str(setup), "--plan", str(plan)]
    assert cap.main(["check", *both]) == 2  # the attenuation is still empty
    assert "attenuation_db" in capsys.readouterr().out
    setup.write_text(json.dumps(alone()))
    assert cap.main(["check", *both]) == 0
    monkeypatch.setattr("builtins.input", lambda text: "evet")
    assert cap.main(["run", *both, "--out", str(tmp_path / "d"), "--simulate"]) == 0
    assert len(list((tmp_path / "d").glob("*.npz"))) == 10
    monkeypatch.setattr("builtins.input", lambda text: "e")
    assert cap.main(["run", *both, "--out", str(tmp_path / "e"), "--simulate"]) == 2
