"""The capture script: safety rules, order of the steps, files. The radio is not tested here."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import c3_bench_capture as cap  # noqa: E402
import c3_bench_steps as steps  # noqa: E402
import c3_echo as tool  # noqa: E402

from satisac import bench, pa  # noqa: E402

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
    assert np.max(np.diff(gains)) <= 5.0 + 1e-9 and np.min(np.diff(gains)) >= 0.0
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


# ----------------------------------------------------------------------------- the rise of the gain
class Driven(cap.Simulated):
    """A chain at 57 dB of transmit gain with saturation 16 dB below full scale. The received peak
    of a saturated amplifier lies at ``top_dbfs``; ``front_dbfs`` is where the receiver's own input
    stage gives way."""

    def __init__(self, amp, top_dbfs, front_dbfs=None):
        super().__init__()
        self.amp, self.top = amp, 10.0 ** (top_dbfs / 20.0)
        self.front = None if front_dbfs is None else 10.0 ** (front_dbfs / 20.0)
        self.arriving = []  # peak that reaches the receiver, before its own compression

    def _receive(self, x, frames):
        drive = 10.0 ** ((self.tx_db - 57.0 + 16.0) / 20.0)
        y = np.tile(x, frames) * drive
        if self.amp is not None:
            y = bench.Chain(self.amp).nonlinearity(y)
        y = y * self.top * 10.0 ** ((self.rx_db - 20.0) / 20.0)
        self.arriving.append(cap.seen(y)["peak_dbfs"])
        if self.front is not None:
            y = bench.Chain(pa.Rapp(2.0)).nonlinearity(y / self.front) * self.front
        return y


def step_3_frame():
    e = cap.entry("gaussian", 0, steps.CURVE_SYMBOLS, -15.0, 57.0, 20.0, 4, name="S3")
    return cap.frame_of(e).buffer  # peak 11.8 dB above the saturation


@pytest.mark.parametrize("p", [1.0, 2.0, 6.0])
def test_a_saturated_amplifier_needs_its_peak_8_db_below_full_scale(p):
    """The guard counts the whole step, so it refuses a peak that would stay inside the window of
    Step 1. That is on purpose; 8 to 10 dB below full scale, inside the window of Step 2, passes."""
    x = step_3_frame()
    radio = Driven(pa.Rapp(p), -6.0)
    with pytest.raises(cap.Refused, match="by at least [1-3] dB") as stop:
        cap.go_to(radio, 57.0, 0.0, 20.0, x)
    assert max(radio.arriving) < -6.0  # no overload: the refusal is the price of not guessing
    assert radio.log[-1] == ("gain", 0.0)
    assert "next step 4.75 dB" in str(stop.value)
    for top in (-8.0, -10.0):
        radio = Driven(pa.Rapp(p), top)
        cap.go_to(radio, 57.0, 0.0, 20.0, x)
        assert radio.tx_db == 57.0 and top - 1.0 < radio.arriving[-1] <= top + 0.1


def test_following_the_refusal_ends_near_8_db_below_full_scale():
    """The number in the message belongs to the next step alone; the next try may ask for more."""
    x, rx, tries = step_3_frame(), 20.0, 0
    while True:
        radio = Driven(pa.Rapp(2.0), -4.0)
        try:
            cap.go_to(radio, 57.0, 0.0, rx, x)
            break
        except cap.Refused as err:
            rx -= int(str(err).split("by at least ")[1].split(" dB")[0])
            tries += 1
    assert radio.tx_db == 57.0 and tries <= 3
    assert -9.0 < radio.arriving[-1] < -7.0


def test_a_receiver_that_gives_way_is_not_taken_for_a_saturated_amplifier():
    """Why the guard gives no credit for a peak that rises by less than the step: here the amplifier
    is linear and the receiver limits at -5 dB. Smaller steps near the limit would never stop."""
    x = step_3_frame()
    radio = Driven(None, 0.0, front_dbfs=-5.0)  # the plan would put +11.8 dB on the receiver
    with pytest.raises(cap.Refused, match="lower the receive gain"):
        cap.go_to(radio, 57.0, 0.0, 20.0, x)
    assert max(radio.arriving) < steps.PEAK_DBFS[1] + 1.0
    assert radio.log[-1] == ("gain", 0.0)


@pytest.mark.parametrize("off_db, passes", [(-0.1, True), (0.1, False)])
def test_the_edge_of_the_guard(off_db, passes):
    """A linear chain is let through up to 3 dB below full scale, and no further."""
    x = step_3_frame()
    at_57 = Driven(None, 0.0)
    at_57.set_gains(57.0, 20.0)
    at_57.play(x, 1)
    radio = Driven(None, steps.PEAK_DBFS[1] - at_57.arriving[0] + off_db)
    if passes:
        cap.go_to(radio, 57.0, 0.0, 20.0, x)
        assert radio.arriving[-1] == pytest.approx(steps.PEAK_DBFS[1] + off_db, abs=1e-6)
    else:
        with pytest.raises(cap.Refused):
            cap.go_to(radio, 57.0, 0.0, 20.0, x)
        assert max(radio.arriving) < steps.PEAK_DBFS[1]


# ----------------------------------------------------------------------------- signals of Step 4
SETTINGS = tool.SETTINGS | {"n_symbols": 512}


def test_six_signals_and_one_seed_rule():
    assert list(cap.FAMILIES) == ["gaussian", "ce", "clip-6", "clip-3", "clip+0", "clip+3"]
    assert {k: cap.FAMILIES[k] for k in tool.FAMILIES} == tool.FAMILIES  # those of E6, unchanged
    for family, (kind, _) in tool.FAMILIES.items():
        for record in (0, 9):
            seed = cap.signal_seed(SETTINGS, family, record)
            assert seed == tool.signal_seed(SETTINGS, kind, record)
            one, two = (f(SETTINGS, family, seed) for f in (cap.signal, tool.signal))
            assert np.array_equal(one.x, two.x)
    # the clipped ones are the Gaussian signal of their record, clipped at 20 log10 (peak / rms)
    for record in (0, 9):
        plain = cap.signal(SETTINGS, "gaussian", cap.signal_seed(SETTINGS, "gaussian", record))
        peaks = [plain.papr_db]
        for family, level in (("clip+3", 3.0), ("clip+0", 0.0), ("clip-3", -3.0), ("clip-6", -6.0)):
            wave = cap.signal(SETTINGS, family, cap.signal_seed(SETTINGS, family, record))
            assert np.array_equal(wave.symbols, plain.symbols) and wave.clip_db == level
            peaks.append(wave.papr_db)
        assert np.all(np.diff(peaks) < 0.0)


def four_signals(levels=(-16.0, -15.5), gain=50.0):
    """Two levels each of the clipping levels that only Step 4 uses, and of one signal of E6."""
    return [
        {"family": f, "record": 0, "seed": cap.signal_seed(SETTINGS, f, 0), "n_symbols": 512}
        | {"level_dbfs": v, "tx_gain_db": gain, "rx_gain_db": 20.0, "frames": 5, "repeat": 1}
        for f in ("clip-3", "clip+0", "clip+3", "clip-6")
        for v in levels
    ]


def test_the_added_signals_obey_the_same_rules(tmp_path):
    opened = []
    for plan, setup, why in (
        (four_signals((-3.0,)), alone(), "lower its level"),  # above the peak rule of -1 dB
        (four_signals(gain=80.0), alone(isolation_db=30.0), "rule 15"),
        ([four_signals()[0] | {"family": "clip-1"}], alone(), "unknown family"),
        (four_signals((-16.0, -3.0)), alone(), "plan entry 1: the frame peaks"),  # not the first
    ):
        with pytest.raises(cap.Refused, match=why):
            cap.session(setup, plan, tmp_path, lambda: opened.append(1), yes([]))
    assert not opened and not list(tmp_path.iterdir())


# ----------------------------------------------------------------------------- two noise captures
class Noisy(cap.Simulated):
    """Enough noise for the converter to see, and more of it in every noise capture."""

    def __init__(self):
        super().__init__(bench.Chain(amp=None, path=0.3, rx_noise=1e-3, adc_bits=12))
        self.listened = 0

    def listen(self, n):
        self.listened += 1
        return super().listen(n) * self.listened


def test_noise_is_captured_before_and_after_every_sweep(tmp_path):
    radio, plan = Noisy(), four_signals()
    assert cap.session(alone(), plan, tmp_path, lambda: radio, yes([])) == 8
    log = [k[0] for k in radio.log]
    first = log.index("listen")
    assert log[first:] == ["listen", "play", "play", "listen"] * 4 + ["close"]
    size = cap.frame_of(plan[0]).buffer.size
    assert {k[1] for k in radio.log if k[0] == "listen"} == {5 * size}
    for i, family in enumerate(("clip-3", "clip+0", "clip+3", "clip-6")):
        files = sorted(tmp_path.glob(f"{family}_s00_*.npz"))
        assert len(files) == 2
        for path in files:
            c = np.load(path)
            # the captures are numbered by their noise power: 2 i + 1 and 2 i + 2
            power = [np.mean(np.abs(c[k]) ** 2) for k in ("noise", "noise_end")]
            expected = (1e-3 * np.array([2 * i + 1, 2 * i + 2])) ** 2
            assert np.allclose(power, 2.0 * expected, rtol=0.1)
            times = json.loads(path.with_suffix(".json").read_text())["noise_times_utc"]
            assert len(times) == 2 and times[0] <= times[1]


@pytest.mark.parametrize(
    "field, values", [("rx_gain_db", (10.0, 20.0)), ("tx_gain_db", (40.0, 42.0))]
)
def test_every_capture_is_played_at_the_gains_of_its_entry(tmp_path, field, values):
    """A capture at the earlier gain would carry the later one in its name and its settings."""

    class Gains(cap.Simulated):
        def play(self, x, frames):
            self.log.append(("at", frames, self.tx_db, self.rx_db))
            return super().play(x, frames)

        def listen(self, n):
            self.log.append(("quiet at", self.tx_db, self.rx_db))
            return super().listen(n)

    base = cap.entry("gaussian", 0, 512, -16.0, 40.0, 20.0, 4)
    plan = [base | {field: v} for v in values]
    radio = Gains()
    assert cap.session(alone(), plan, tmp_path, lambda: radio, yes([])) == 2
    want = [(e["tx_gain_db"], e["rx_gain_db"]) for e in plan]
    # captures have four frames, the looks at the peak while the gain rises have one
    assert [k[2:] for k in radio.log if k[0] == "at" and k[1] == 4] == want
    assert [k[1:] for k in radio.log if k[0] == "quiet at"] == [w for w in want for _ in range(2)]


def test_what_ends_a_sweep(tmp_path):
    plan = four_signals()
    assert [len(v) for v in cap.sweeps_of(plan)] == [2, 2, 2, 2]
    keys = ("family", "record", "seed", "n_symbols", "tx_gain_db", "rx_gain_db")
    others = ("clip+0", 1, [1], 256, 51.0, 21.0)
    for key, other in zip(keys, others, strict=True):
        assert len(cap.sweeps_of([plan[0], plan[0] | {key: other}])) == 2
    for key, other in (("level_dbfs", -17.0), ("repeat", 2), ("frames", 6)):
        assert len(cap.sweeps_of([plan[0], plan[0] | {key: other}])) == 1
    with pytest.raises(StopIteration):  # an empty plan never gets here: checked_plan
        next(iter(cap.sweeps_of([])))


def test_a_sweep_that_does_not_end_leaves_no_file(tmp_path, capsys):
    class Keeps(Noisy):
        """The transmitter is still on during the noise capture number ``at``."""

        at = 4

        def play(self, x, frames):
            self.last = x
            return super().play(x, frames)

        def listen(self, n):
            self.listened += 1
            if self.listened == self.at:
                return self._receive(self.last, n // self.last.size)
            return self._receive(np.zeros(n, dtype=complex), 1)

    with pytest.raises(ValueError, match="the transmitter was on"):
        cap.session(alone(), four_signals(), tmp_path, Keeps, yes([]))
    # the first sweep is whole; the second has both levels but no noise capture at its end
    assert {p.name.split("_")[0] for p in tmp_path.iterdir()} == {"clip-3"}
    assert len(list(tmp_path.glob("*.npz"))) == 2
    assert "clip+0, record 0: sweep not stored" in capsys.readouterr().out


def test_a_level_that_overloads_the_receiver_stops_the_sweep(tmp_path):
    """The gain was raised at the lowest level; the receiver is watched at every later one too."""
    radio = cap.Simulated()
    plan = [cap.entry("ce", 0, 512, v, 50.0, 37.0, 4) for v in (-16.0, -6.0)]
    with pytest.raises(cap.Refused, match="the receiver is overloaded"):
        cap.session(alone(), plan, tmp_path, lambda: radio, yes([]))
    assert radio.log[-1] == ("close",) and not list(tmp_path.iterdir())


def test_lost_samples_in_the_last_noise_capture_are_captured_again(tmp_path):
    class Drops(Noisy):
        def listen(self, n):
            self.listened += 1
            if self.listened in (2, 3):
                raise cap.StreamFault("overflow")
            return self._receive(np.zeros(n, dtype=complex), 1)

    radio = Drops()
    assert cap.session(alone(), four_signals()[:2], tmp_path, lambda: radio, yes([])) == 2
    assert radio.listened == 4


def test_the_files_still_serve_step_1_and_e6(tmp_path):
    """Both read ``noise``, the capture at the start; neither is disturbed by the added field."""
    cap.session(alone(), plan_of(repeat=2), tmp_path, Noisy, yes([]))
    settings = tool.SETTINGS | {"n_symbols": 512}
    rows = steps.measure_all(tmp_path, steps.STEP1_FIELDS, settings, steps.measure_radio)
    assert len(rows) == 2
    cap.session(alone(), four_signals(), tmp_path / "six", Noisy, yes([]))
    got = tool.load_captures(tmp_path / "six")
    assert list(got) == [("clip-6", 0)]  # E6 passes over the signals that it does not use
    c = got["clip-6", 0][0]
    assert all(k in c for k in tool.FIELDS) and not np.array_equal(c["noise"], c["noise_end"])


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
