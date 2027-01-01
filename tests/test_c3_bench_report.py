"""Steps 4 and 5 of the bench measurement: capture list, refusals, and the rows of E1, E2 and E3.

Every capture here is simulated with ``bench.Chain``; no hardware was involved.
"""

import copy
import json
import os
import re
import shutil
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from satisac import bench, pa

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import c3_bench_capture as cap  # noqa: E402
import c3_bench_dryrun as dry  # noqa: E402
import c3_bench_report as rep  # noqa: E402
import c3_bench_steps as steps  # noqa: E402
import c3_echo as tool  # noqa: E402
import c3_echo_dryrun as run  # noqa: E402

SHORT = 256  # symbols of a sweep signal; the plan has 4096
FREQ, RATE, GAIN, RX = 450e6, 20e6, 57.0, 20.0
SETTINGS = tool.SETTINGS | {"n_symbols": SHORT}
CLIPS = ("clip-3", "clip+0", "clip+3")  # signals of Step 4 that the prediction file does not hold
SAT_DBFS = 20.0 * np.log10(dry.X_SAT)


# ----------------------------------------------------------------------------- the bench, simulated
def setup(amplifier=True):
    table = [[float(g), g - 70.0] for g in range(0, 81, 5)]
    amp = {"model": "example", "pad_db": 10.0, "max_input_dbm": 5.0, "saturation_dbm": 11.2}
    amp |= {"port_cap_dbm": 12.0, "supply_v": 15.0, "supply_a": 0.06}
    return {
        "freq_hz": FREQ,
        "rate_hz": RATE,
        "path": "cable",
        "attenuation_db": 40.0,
        "isolation_db": 60.0,
        "port_power": {"freq_hz": FREQ, "rate_hz": RATE, "table": table},
        "amplifier": amp if amplifier else None,
    }


class Radio(cap.Simulated):
    """The simulated radio of the capture script, with the chain of the dry run behind it."""

    def play(self, x, frames):
        drive = 10.0 ** ((self.tx_db - GAIN) / 20.0)
        chain = replace(self.chain, x_sat=self.chain.x_sat / drive)
        return chain.run(x, self.rng, frames).astype(np.complex64)

    def listen(self, n):
        return self.chain.run(np.zeros(n), self.rng, 1, transmit=False).astype(np.complex64)


def play(plan, folder, chain, amplifier=True):
    """The plan through the session of the capture script, as at the bench."""
    with pytest.MonkeyPatch.context() as patch:  # compression takes more time than all the rest
        patch.setattr(np, "savez_compressed", np.savez)
        radio = Radio(chain)
        cap.session(setup(amplifier), plan, folder, lambda: radio, lambda text: None)


def amplifier(**kw):
    """Amplifier and a typical radio; received peaks lie about 9 dB below full scale. The radio
    alone leaks at 50 dB, not 45 dB: it then keeps 40 dB up to the highest level that is read."""
    base = {"amp": pa.Rapp(2.0), "path": 0.7 * dry.PATH, "tx_c3": dry.radio_c3(50.0)}
    return bench.Chain(**dry.typical(**(base | kw)))


def command(root, out, *extra, folder=None, radio=None):
    args = ["report", "--captures", folder or root / "adim4", "--out", out, "--symbols", SHORT]
    args += ["--curve", root / "curve" / "curve.npz"]
    args += ["--radio", radio or root / "radio" / "step1.json", *extra]
    return rep.main([str(a) for a in args])


def refusals(text):
    """The lines under "stopped: ... nothing is evaluated"."""
    assert "nothing is evaluated" in text
    return [line.strip() for line in text.splitlines() if line.startswith("  ")]


@pytest.fixture(scope="module")
def session(tmp_path_factory):
    """Steps 1, 3 and 4 in the order of the plan, every file written by the script it belongs to."""
    root = tmp_path_factory.mktemp("report")
    # Step 1: the radio alone, 34 dB for the 24 dB limit and 40 dB for the 30 dB limit, up to the
    # highest level that a value of Step 4 is read from
    alone = amplifier(amp=run.Linear(), path=dry.PATH / 3.0)
    plan = cap.make_plan("leakage", [GAIN], RX, [-22.0, -18.0, -12.0])
    play(plan, root / "adim1", alone, amplifier=False)
    args = ["radio", "--captures", root / "adim1", "--out", root / "radio", "--tx-gain-db", GAIN]
    assert steps.main([str(a) for a in args]) == 1  # table and repetitions are not measured here
    # Step 3: the curve
    play(cap.make_plan("curve", [GAIN], RX, [SAT_DBFS + 1.0]), root / "adim3", amplifier())
    args = ["curve", "--captures", root / "adim3", "--out", root / "curve"]
    assert steps.main([str(a) for a in args]) == 0
    # before Step 4: the prediction file of E6, then the list of captures from it
    table = {"tx_gain_db": GAIN, "rows": [{"tx_gain_db": GAIN, "level_dbfs": -14.5}]}
    table["rows"][0]["unexplained_db"] = -39.7
    (root / "radio.json").write_text(json.dumps(table), encoding="utf-8")
    curve = ["--curve", root / "curve" / "curve.npz"]
    args = ["predict", *curve, "--radio", root / "radio.json", "--out", root / "prediction.json"]
    args += ["--symbols", SHORT, "--accept-missing-radio"]
    assert tool.main([str(a) for a in args]) == 0
    args = ["plan", *curve, "--prediction", root / "prediction.json", "--rx-gain", RX]
    args += ["--symbols", SHORT, "--out", root / "plan.json"]
    assert rep.main([str(a) for a in args]) == 0
    # Step 4
    plan = json.loads((root / "plan.json").read_text(encoding="utf-8"))
    play(cap.checked_plan(plan), root / "adim4", amplifier())
    return root


def result_of(folder):
    return json.loads((folder / "sweep.json").read_text(encoding="utf-8"))


def text_of(folder):
    """The report without its line breaks."""
    return " ".join((folder / "SWEEP.md").read_text(encoding="utf-8").split())


def plan_of(root, name="plan.json"):
    return json.loads((root / name).read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------- from plan to verdict
def test_the_plan_holds_the_sweeps_of_step_4(session):
    plan, prediction = plan_of(session), plan_of(session, "prediction.json")
    curve, gain = rep.read_curve(session / "curve" / "curve.npz")
    assert gain == GAIN and {(e["tx_gain_db"], e["rx_gain_db"]) for e in plan} == {(GAIN, RX)}
    assert {(e["frames"], e["repeat"], e["n_symbols"]) for e in plan} == {(5, 1, SHORT)}
    keys = {(e["family"], e["record"]) for e in plan}
    assert keys == {(f, r) for f in ("gaussian", "ce", "clip-6", *CLIPS) for r in range(8)}
    # the prediction file does not hold these: the same symbols as the Gaussian signal of the record
    for e in plan:
        if e["family"] in CLIPS:
            assert e["seed"] == prediction["signals"]["gaussian"][e["record"]]["seed"]
    for family, record in (("gaussian", 0), ("clip-6", 7)):
        sweep = [e for e in plan if (e["family"], e["record"]) == (family, record)]
        level = np.array([e["level_dbfs"] for e in sweep])
        known = prediction["signals"][family][record]
        assert all(e["seed"] == known["seed"] for e in sweep)
        assert np.allclose(np.diff(level), 0.5)
        # the 24 dB level is that of the prediction file, the 30 dB level is found here again
        wave = tool.signal(SETTINGS, family, known["seed"])
        low = tool.permitted_drive(curve, wave, 30.0)["drive_db"]
        assert level[0] == pytest.approx(low - 2.0, abs=1e-6)
        assert 2.0 <= level[-1] - known["level_dbfs"] < 2.5
    cap.refuse_unsafe(setup(), plan)  # no rule of the bench is broken


def without_clips(session, folder):
    """The captures of the three signals of E6 alone."""
    shutil.copytree(session / "adim4", folder, copy_function=os.link)
    for path in folder.iterdir():
        if path.name.startswith(CLIPS):
            path.unlink()
    return folder


def test_six_signals_from_the_plan_to_the_report(session, tmp_path):
    out = tmp_path / "out"
    assert command(session, out, "--prediction", session / "prediction.json") == 1  # short signals
    got = result_of(out)
    assert got["bench"]["captures"] == len(plan_of(session)) and got["bench"]["sweeps"] == 48
    three, six = got["E3"]["readings"]
    assert six["families"] == "six" and six["verdict"] == "passed" and not six["missing"]
    assert three["verdict"] == "passed" and got["E3"]["verdict"] == "passed"
    assert got["met"] and got["provisional"] and got["E1"]["question_1"]
    clips = [t for t in got["table"] if t["family"] in CLIPS]
    assert len(clips) == 6 and all(abs(t["difference_db"]) < 0.1 for t in clips)
    # the looser the clipping, the less power at the limit
    power = [t["measured_p_out_db"] for t in clips if t["limit_db"] == "24"]
    assert power == sorted(power, reverse=True)
    # every sweep has two noise captures; the simulated noise does not change
    noise = got["noise"]
    assert noise["captures_per_sweep"] == 2 and noise["sweeps_compared"] == 48
    assert abs(noise["largest_noise_change"]["db"]) < 0.5 and not noise["changed"]
    assert 0.0 < abs(noise["largest_power_change"]["db"]) < 0.02
    text = text_of(out)
    for part in (
        "E3: **geçti**",
        "40 MS/s",
        "(48 / 48 süpürme)",
        "Hiçbir satırın sonucu değişmiyor",
    ):
        assert part in text
    assert "tek gürültü" not in text and "Kaydı olmayan sinyaller" not in text


def test_a_run_that_passes(session, tmp_path):
    out, folder = tmp_path / "out", without_clips(session, tmp_path / "in")
    for path in folder.glob("gaussian_s03_*.npz"):
        rewrite(path, noise_end=None)  # a sweep without the second noise capture is named
    extra = ["--prediction", session / "prediction.json"]
    # the three other clipping levels are named, not passed over
    assert (
        command(session, out, "--without-other-clips", *extra, folder=folder) == 1
    )  # short signals
    got = result_of(out)
    assert got["judged"] == ["E1", "E2", "E3"] and got["tested_limits_db"] == ["24", "30"]
    e1, e2, e3 = got["E1"], got["E2"], got["E3"]
    assert e1["advantage"] == "supported" and e1["agrees"] and e1["question_1"]
    assert abs(e1["minus_predicted_db"]) < 0.05 and "first_run" not in e1
    assert abs(e1["at_30_db"]["minus_predicted_db"]) < 0.1
    assert e2["a"] == e2["b"] == "passed" and 14.0 < e2["readings"]["first"]["b"]["mean_db"] < 17.0
    three, six = e3["readings"]
    assert three["families"] == "three" and three["verdict"] == "passed"
    assert three["largest_db"] < 0.05 and not three["missing"]
    assert six["verdict"] == "no verdict" and len(six["missing"]) == 6
    assert e3["verdict"] == "undetermined" and not got["met"]  # the two readings differ
    assert got["provisional"] and got["bench"]["simulated"]
    assert got["bench"]["channel_hz"] == pytest.approx(3.2757e6, rel=1e-3)  # Section 3: 3.28 MHz
    three_signals = [e for e in plan_of(session) if e["family"] not in CLIPS]
    assert got["bench"]["captures"] == len(three_signals) and got["bench"]["sweeps"] == 24
    assert got["noise"]["captures_per_sweep"] == 1 and got["noise"]["sweeps_compared"] == 23
    text = text_of(out)
    for part in ("Benzetilmiş kayıt", "Geçici sonuç", "evet", "E3: **belirsiz**", "tek gürültü"):
        assert part in text
    assert "öngörü dosyası verilmedi" not in text and str(tmp_path) not in text
    # "geçti" for three families, "hüküm yok" for six: the rule gives two different rates
    assert "öneriye göre: E3'ün okuması seçilmeden belli değil" in text
    peak = got["received_peak"]
    assert -15.0 < peak["lowest_dbfs"] < peak["highest_dbfs"] < -5.0 and not peak["outside"]
    assert "Alıcıdaki tepe seviye" in text and "penceresinin" not in text
    before = (out / "sweep.json").read_bytes()
    with pytest.raises(SystemExit) as stop:
        command(session, out, "--without-other-clips")
    assert stop.value.code == 2 and (out / "sweep.json").read_bytes() == before


def test_a_ratio_that_lies_off(session, tmp_path):
    """An echo of 0.2 one symbol before the amplifier, as in the dry run: the curve still reads the
    static law, the sweeps do not follow it."""
    plan = [e for e in plan_of(session) if e["family"] not in CLIPS]
    play(plan, tmp_path / "in", amplifier(pre_taps=dry.ECHO))
    out = tmp_path / "out"
    extra = ["--without-other-clips", "--prediction", session / "prediction.json"]
    assert command(session, out, *extra, folder=tmp_path / "in") == 1
    got = result_of(out)
    e1 = got["E1"]
    assert e1["minus_predicted_db"] < -0.3 and not e1["agrees"] and not e1["question_1"]
    assert got["E2"]["b"] == "failed" and got["E3"]["readings"][0]["verdict"] == "failed"
    assert got["E3"]["readings"][0]["largest_db"] > 0.5
    text = text_of(out)
    assert "önce zincirdeki yankı" in text and "birinci sorunun yanıtı:** evet" not in text
    # "kaldı" and "hüküm yok" differ, but both lead to the same extra rate
    assert got["E3"]["verdict"] == "undetermined" and "öneriye göre: 5 MS/s." in text


# ----------------------------------------------------------------------------- refused files
def rewrite(path, meta=None, **change):
    """Another file in the place of a linked one; a value ``None`` takes the field away."""
    with np.load(path) as c:
        fields = {k: c[k] for k in c.files} | change
    side = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    path.unlink()
    np.savez(path, **{k: v for k, v in fields.items() if v is not None})
    if meta is not None:
        meta(side)
        path.with_suffix(".json").unlink()
        path.with_suffix(".json").write_text(json.dumps(side), encoding="utf-8")


def test_every_refusal_is_named_and_nothing_is_written(session, tmp_path, capsys):
    folder = without_clips(session, tmp_path / "in")

    def files(family, record):
        got = [p for p in folder.glob(f"{family}_s{record:02d}_*.npz")]
        return sorted(got, key=lambda p: float(re.search("seviye(-[0-9.]+)_tx", p.name)[1]))

    def capture(path):
        with np.load(path) as c:
            return c["capture"]

    expected = []

    def expect(path, text):
        expected.append((f"{path.name}: " if path is not None else "") + text)

    bad = files("gaussian", 0)[5]
    rewrite(bad, full_scale=0.9 * np.max(np.abs(capture(bad).real)))
    expect(bad, "receiver overload")
    bad = files("gaussian", 1)[5]
    rewrite(bad, capture=np.append(np.delete(capture(bad), 9000), 0.0))
    expect(bad, "successive periods differ")
    bad = files("gaussian", 2)[5]
    rewrite(bad, noise=None)
    expect(bad, "no field noise")
    expect(None, "gaussian, record 2: unfinished sweep: no capture between")  # the gap it leaves
    bad = files("gaussian", 3)[5]
    rewrite(bad, noise=capture(bad))
    expect(bad, "the noise capture holds the signal")
    bad = files("gaussian", 4)[5]
    bad.with_suffix(".json").unlink()
    expect(bad, "no .json with the settings")
    bad = files("gaussian", 5)[5]
    rewrite(bad, capture=capture(bad)[: capture(bad).size * 4 // 5])
    expect(bad, "fewer than 5 frames")
    bad = files("gaussian", 6)[5]
    rewrite(bad, seed=[1, 2, 3])
    expect(bad, "another seed than the first capture")
    one, two = sorted(files("gaussian", 7)[4:6])  # read in the order of the names
    rewrite(two, capture=capture(one))
    expect(two, f"the same samples as {one.name}")
    bad = files("ce", 0)[5]
    rewrite(bad, meta=lambda m: m["setup"].update(amplifier=None))
    expect(bad, "recorded without the amplifier")
    bad = files("ce", 1)[5]
    rewrite(bad, family="qpsk")
    expect(bad, "unknown family 'qpsk'")
    expect(None, "ce, record 1: unfinished sweep: no capture between")
    files("ce", 2)[5].unlink()
    expect(None, "ce, record 2: unfinished sweep: no capture between")
    for path in files("ce", 3)[-2:]:
        path.unlink()
    expect(None, "ce, record 3: unfinished sweep: ends at")
    files("ce", 4)[0].unlink()
    expect(None, "ce, record 4: unfinished sweep: starts at")
    for path in files("ce", 7):
        path.unlink()
    expect(None, "ce: no captures of the records [7]")
    rewrite(files("clip-6", 0)[5], meta=lambda m: m["entry"].update(rx_gain_db=RX + 1.0))
    expect(None, "rx_gain_db differs between the captures: [20.0, 21.0]")
    rewrite(files("clip-6", 1)[5], tx_gain_db=GAIN + 0.5)
    expect(None, "tx_gain_db differs between the captures")
    bad = files("clip-6", 3)[5]
    rewrite(bad, noise_end=capture(bad))
    expect(bad, "the noise capture holds the signal")
    bad = files("clip-6", 4)[5]
    with np.load(bad) as c:
        end = c["noise_end"]
    end[7] = np.nan
    rewrite(bad, noise_end=end)
    expect(bad, "noise_end is not a row of finite samples")
    expect(None, "clip-6, record 4: unfinished sweep: no capture between")
    # a good capture, but not of the signal that the seed rule gives
    wave = rep.signal(SETTINGS, "clip+3", [7, 7])
    fr = bench.sweep_frame(wave, -18.0, SETTINGS["pilot_dbfs"])
    chain, rng = amplifier(), np.random.default_rng(3)
    like = files("clip-6", 2)[5]
    good = folder / "clip+3_s00_seviye-18.npz"
    fields = {"capture": chain.run(fr.buffer, rng, 5), "buffer": fr.buffer, "family": "clip+3"}
    fields |= {"noise": chain.run(fr.buffer, rng, 2, transmit=False), "seed": [7, 7]}
    fields |= {"record": 0, "level_dbfs": -18.0, "full_scale": 1.0, "tx_gain_db": GAIN}
    np.savez(good, **fields)
    shutil.copy(like.with_suffix(".json"), good.with_suffix(".json"))
    expect(None, "clip+3, record 0: not the seed of the rule of the sweeps")
    expect(None, "clip+3: no captures of the records [1, 2, 3, 4, 5, 6, 7]")
    expect(None, "clip+3, record 0: unfinished sweep: starts at")
    expect(None, "clip+3, record 0: unfinished sweep: ends at")
    expect(None, "--prediction is missing")

    assert command(session, tmp_path / "out", "--without-other-clips", folder=folder) == 2
    lines = refusals(capsys.readouterr().out)
    for text in expected:
        assert [text in line for line in lines].count(True) == 1, text
    assert len(lines) == len(expected)
    assert not (tmp_path / "out").exists()


# ----------------------------------------------------------------------------- refused sweeps
def drawn(at, levels, family):
    """Rows of a sweep whose leakage falls linearly through the two predicted levels."""
    low, high = at["30"], at["24"]
    rows = []
    for level in levels:
        t = (level - low["drive_db"]) / (high["drive_db"] - low["drive_db"])
        row = {"level_dbfs": float(level), "aclr_db": 30.0 - 6.0 * t}
        row["sdr_db"] = 23.0 if family == "ce" else 8.0
        row |= {"p_out_db": low["p_out_db"] + t * (high["p_out_db"] - low["p_out_db"])}
        row |= {"pilot_gain_db": -9.0, "floor_clamped": False, "peak_dbfs": -9.0}
        rows.append(row)
    return rows


@pytest.fixture(scope="module")
def planned(session):
    """The sweeps of the plan with rows drawn from the curve itself: leakage falls linearly through
    the two predicted levels. No capture is read, so the rows can be changed by hand."""
    curve, _ = rep.read_curve(session / "curve" / "curve.npz")
    out = {}
    for family in rep.FAMILIES:
        for record in range(8):
            seed = tool.signal_seed(SETTINGS, rep.FAMILIES[family][0], record)
            wave = rep.signal(SETTINGS, family, seed)
            at = rep.predicted(curve, wave)
            rows = drawn(at, rep.planned_levels(at, wave), family)
            out[family, record] = {"seed": seed, "wave": wave, "rows": rows, "refused": False}
            out[family, record]["noise"] = {b"start", b"end"}
            out[family, record]["at"] = at
    return out


COMMON = {"rate_hz": RATE, "freq_hz": FREQ, "rx_gain_db": RX, "radio": "example", "pad_db": 10.0}
COMMON |= {"simulated": False, "amplifier": "example", "supply_v": 15.0, "tx_gain_db": GAIN}


@pytest.fixture
def given(session, planned, tmp_path, monkeypatch, capsys):
    """Runs the command on ``planned`` after ``change(sweeps, common)``."""
    known_file = ("--prediction", session / "prediction.json")

    def call(change=lambda sweeps, common: None, *extra, radio=None, prediction=known_file):
        sweeps, common = copy.deepcopy(planned), dict(COMMON)
        known = {complex(s["wave"].x[0]): s.pop("at") for s in sweeps.values()}
        monkeypatch.setattr(rep, "predicted", lambda curve, wave: known[complex(wave.x[0])])
        change(sweeps, common)
        monkeypatch.setattr(rep, "read_sweeps", lambda folder, settings: (sweeps, common, []))
        out = tmp_path / f"out{len(list(tmp_path.iterdir()))}"
        code = command(session, out, *prediction, *extra, radio=radio)
        return code, out, capsys.readouterr().out

    return call


def test_all_six_signals_give_one_reading_of_e3(given, monkeypatch):
    code, out, text = given()
    got = result_of(out)
    assert got["met"] and got["E3"]["verdict"] == "passed"
    assert code == 1 and "provisional" in text  # only because the signals are short
    with monkeypatch.context() as patch:
        patch.setitem(tool.SETTINGS, "n_symbols", SHORT)
        code, _, text = given()
    assert code == 0 and "provisional" not in text
    assert got["E3"]["readings"][1]["missing"] == []
    # linear rows: nothing but the interpolation is left
    assert all(abs(row["difference_db"]) < 1e-9 for row in got["table"])
    assert "40 MS/s" in text_of(out)


def drop(family, *records):
    def change(sweeps, common):
        for r in records:
            del sweeps[family, r]

    return change


def shift(family, record, by_db):
    """Moves the leakage curve of one sweep; its levels stay."""

    def change(sweeps, common):
        for row in sweeps[family, record]["rows"]:
            row["aclr_db"] += by_db

    return change


def clamp(sweeps, common):
    sweeps["ce", 3]["rows"][4]["floor_clamped"] = True  # next to the 30 dB crossing


def clamp_24(sweeps, common):
    rows = sweeps["ce", 3]["rows"]
    next(row for row in rows if row["aclr_db"] < 24.0)["floor_clamped"] = True


def clamp_far(sweeps, common):
    sweeps["ce", 3]["rows"][0]["floor_clamped"] = True


def double(sweeps, common):
    rows = sweeps["ce", 3]["rows"]
    rows.insert(3, rows[3] | {"p_out_db": rows[3]["p_out_db"] + 0.1})


def same_signal(sweeps, common):
    sweeps["ce", 3]["seed"] = sweeps["ce", 2]["seed"]


def extra_record(sweeps, common):
    sweeps["ce", 17] = copy.deepcopy(sweeps["ce", 0])
    sweeps["ce", 17]["seed"] = [1]


@pytest.mark.parametrize(
    "change, reasons",
    [
        (drop("gaussian", 2, 5), ["gaussian: no captures of the records [2, 5]"]),
        (
            drop("clip-3", *range(8)),
            ["clip-3: no captures of the records [0, 1, 2, 3, 4, 5, 6, 7]"],
        ),
        (drop("clip+0", 1), ["clip+0: no captures of the records [1]"]),
        # 2 dB of margin at 6 dB of leakage per 1.5 to 2.4 dB of level
        (
            shift("ce", 0, 12.0),
            [
                "ce, record 0: still meets the 24 dB limit at its highest level",
                "ce, record 0: still meets the 30 dB limit at its highest level",
            ],
        ),
        (shift("ce", 0, 9.0), ["ce, record 0: still meets the 24 dB limit at its highest level"]),
        (
            shift("gaussian", 7, -14.0),
            [
                "gaussian, record 7: misses the 24 dB limit already at its lowest level",
                "gaussian, record 7: misses the 30 dB limit already at its lowest level",
            ],
        ),
        (clamp_24, ["ce, record 3: the noise floor covers an adjacent channel at the 24 dB limit"]),
        (double, ["ce, record 3: two captures at the same level"]),
        (
            same_signal,
            [
                "ce: records 2 and 3 hold the same signal",
                "ce, record 3: not the signal of the prediction file",
            ],
        ),
        (lambda s, c: c.update(rate_hz=25e6), ["2.5e+07 samples/s is not a sampling rate"]),
        (
            lambda s, c: c.update(tx_gain_db=GAIN + 0.2),
            ["the curve was measured at a transmit gain of 57.0 dB", "Step 1 was judged at"],
        ),
    ],
)
def test_sweeps_that_cannot_be_used(given, change, reasons):
    code, out, text = given(change)
    lines = refusals(text)
    assert code == 2 and not out.exists()
    assert len(lines) == len(reasons)
    assert all(r in line for r, line in zip(reasons, lines, strict=True))


def test_records_of_a_second_run_must_be_whole(given):
    code, _, text = given(extra_record)
    lines = refusals(text)
    assert code == 2 and len(lines) == 4  # the unwhole second run of all three, and record 17
    assert "ce: records [17] are not in the plan" in text
    assert "gaussian: no captures of the records [8, 9, 10, 11, 12, 13, 14, 15]" in text


def test_a_clamped_level_away_from_the_limits_is_kept(given):
    assert given(clamp_far)[0] == 1


def test_several_crossings_take_the_lowest_and_are_marked(given):
    """Section 3: the lowest crossing counts, the number of crossings is reported."""
    base = result_of(given()[1])

    def bump(sweeps, common):
        sweeps["ce", 0]["rows"][-1]["aclr_db"] = 25.0  # complies again at the highest level

    code, out, _ = given(bump)
    got = result_of(out)
    assert got["E1"]["mean_db"] == base["E1"]["mean_db"]
    row = next(t for t in got["table"] if (t["family"], t["limit_db"]) == ("ce", "24"))
    assert row["measured_several_crossings"] == 1 and row["predicted_several_crossings"] == 0
    assert "**birden çok** (1 / 0)" in text_of(out)


def test_another_rate_judges_e3_only(given):
    code, out, text = given(lambda s, c: c.update(rate_hz=40e6))
    got = result_of(out)
    assert got["judged"] == ["E3"] and got["met"] and "E1a" not in text
    assert got["bench"]["channel_hz"] == pytest.approx(6.55e6, rel=1e-3)
    text = text_of(out)
    assert "Ek hızda yalnızca E3'e" in text and "destekleniyor" not in text
    assert "24 dB sınırında oran" in text and "| E2" not in text


def test_the_signals_and_the_curve_of_the_prediction_file(session, given, tmp_path):
    prediction = plan_of(session, "prediction.json")
    prediction["signals"]["ce"][4]["seed"] = [9, 9, 9]
    prediction["curve"]["gain"][20][0] *= 1.001
    path = tmp_path / "other.json"
    path.write_text(json.dumps(prediction), encoding="utf-8")
    code, _, text = given(prediction=("--prediction", path))
    assert code == 2 and refusals(text) == [
        "the curve is not the one of the prediction file",
        "ce, record 4: not the signal of the prediction file",
    ]


def test_the_main_rate_needs_the_prediction_file(given):
    """Only that file shows that the curve belongs to the amplifier of the sweeps."""
    code, out, text = given(prediction=())
    lines = refusals(text)
    assert code == 2 and not out.exists() and len(lines) == 1 and "--prediction is missing" in text
    code, out, _ = given(lambda s, c: c.update(rate_hz=40e6), prediction=())  # E6 has no other rate
    text = text_of(out)
    assert "E6'nın öngörü dosyası verilmedi (ek hız)" in text
    assert "Eğri (curve.npz) ve Adım 1'in dosyası (step1.json) örnekleme hızını taşımaz" in text


# ----------------------------------------------------------------------------- one limit alone
@pytest.mark.parametrize(
    "change, family, reason, words",
    [
        (clamp, "ce", "the noise floor covers", "gürültü tabanı bu sınırda"),
        (shift("gaussian", 7, -7.0), "gaussian", "2 dB downwards", "2 dB aşağı uzatılıp"),
    ],
)
def test_no_value_at_30_db_leaves_e1_and_e2(
    session, given, tmp_path, change, family, reason, words
):
    base = result_of(given()[1])
    code, out, text = given(change)
    got = result_of(out)
    assert code == 1 and not got["met"] and "no value: " + family in text and reason in text
    first = base["E2"]["readings"]["first"], got["E2"]["readings"]["first"]
    if family == "ce":  # its rows are the same: every number at 24 dB is that of the whole run
        assert got["E1"]["mean_db"] == base["E1"]["mean_db"] and first[0] == first[1]
    assert got["E1"]["question_1"] is not None and got["E2"]["b"] == "passed"
    # the 30 dB limit is tested here: a row without a value leaves E3 without a verdict
    assert got["tested_limits_db"] == ["24", "30"]
    assert [r["verdict"] for r in got["E3"]["readings"]] == ["no verdict"] * 2
    assert all(r["missing"] == [f"{family}@30"] for r in got["E3"]["readings"])
    assert got["E1"]["at_30_db"]["mean_db"] is None
    row = next(t for t in got["table"] if (t["family"], t["limit_db"]) == (family, "30"))
    assert row["measured_p_out_db"] is row["difference_db"] is None
    assert row["predicted_p_out_db"] is not None
    text = text_of(out)
    assert words in text and "E3'e hüküm verilmez" in text and "30 dB sınırında oran: –" in text
    assert "öneriye göre: 5 MS/s. Okunamayan süpürme yinelenirse" in text

    # the same rows, with a radio that leaves the 30 dB rows descriptive: E3 rests on 24 dB
    step1 = json.loads((session / "radio" / "step1.json").read_text(encoding="utf-8"))
    step1["leakage"]["verdicts"]["30"]["verdict"], step1["leakage"]["aclr_db"] = "failed", 36.0
    path = tmp_path / "step1.json"
    path.write_text(json.dumps(step1), encoding="utf-8")
    code, out, _ = given(change, radio=path)
    got, text = result_of(out), text_of(out)
    assert all(not r["missing"] and "@24" in r["where"] for r in got["E3"]["readings"])
    if family == "ce":
        assert got["met"] and got["E3"]["verdict"] == "passed"
    assert "Satır betimleyicidir, hükümleri etkilemez" in text and "yinelenirse hız" not in text


def test_a_missing_value_of_the_second_run_leaves_the_first_reading():
    rows = by_hand((1.2, 1.7), 16, gauss_30=0.05)
    rows["ce", 12]["measured"]["30"] = None
    got = rep.judge(rows, ["24", "30"])
    missing = {(r["run"], r["families"]): r["missing"] for r in got["E3"]["readings"]}
    assert missing["first", "three"] == [] and missing["both", "three"] == ["ce@30"]


def test_a_refusal_at_24_db_names_the_other_limit_too(given):
    def change(sweeps, common):
        clamp(sweeps, common)
        del sweeps["gaussian", 2]

    code, out, text = given(change)
    lines = refusals(text)
    assert code == 2 and not out.exists() and len(lines) == 2
    assert "at the 30 dB limit (alone, this would not stop the report)" in lines[1]


# ----------------------------------------------------------------------------- the received peak
@pytest.mark.parametrize("peak, count", [(-20.1, 1), (-2.9, 1), (-19.9, 0), (-3.1, 0)])
def test_a_received_peak_outside_the_window_is_named(given, peak, count):
    def change(sweeps, common):
        sweeps["clip-3", 5]["rows"][2]["peak_dbfs"] = peak

    _, out, text = given(change)
    got = result_of(out)
    assert got["met"] and len(got["received_peak"]["outside"]) == count  # no criterion
    assert {peak, -9.0} == {got["received_peak"][k] for k in ("lowest_dbfs", "highest_dbfs")}
    assert ("captures peak outside -20 to -3 dB" in text) == bool(count)
    text = text_of(out)
    assert ("**1 kayıtta tepe, Adım 1'in −20 … −3 dB'lik penceresinin dışında" in text) == count
    assert tool.number(peak, 1) in text


# ----------------------------------------------------------------------------- the radio alone
def test_step_1_has_to_reach_every_level_that_is_read(session, given, tmp_path):
    got = result_of(given()[1])
    top = {}
    for s in got["signals"]:
        for m in s["measured"].values():
            level = m["level_db"] - 1e-9  # of a crossing at a capture, that capture
            above = min(r["level_dbfs"] for r in s["rows"] if r["level_dbfs"] >= level)
            assert m["upper_dbfs"] == above
            top[s["family"]] = max(top.get(s["family"], -99.0), above)
    need = max(top.values())
    assert got["radio_alone"]["highest_read_dbfs"] == need
    # not the Gaussian signal, and not the top of the sweeps
    assert need > top["gaussian"] + 1.0
    assert need < max(r["level_dbfs"] for s in got["signals"] for r in s["rows"]) - 1.0
    path = tmp_path / "step1.json"
    for highest, code in ((top["gaussian"] + 0.5, 2), (need - 0.1, 2), (need, 1)):
        step1 = json.loads((session / "radio" / "step1.json").read_text(encoding="utf-8"))
        step1["leakage"]["by_gain"][0]["levels_dbfs"] = [-22.0, highest]
        path.write_text(json.dumps(step1), encoding="utf-8")
        got_code, out, text = given(radio=path)
        assert got_code == code
        if code == 2:
            assert len(refusals(text)) == 1 and f"are read up to {need:.2f} dB" in text
    assert f"okunan en yüksek seviye {tool.number(need)} dB" in text_of(out)


def test_step_1_has_to_reach_the_levels_of_the_second_noise_capture_too(given):
    """With the noise of the end a limit can be met up to a higher level, and a verdict uses it."""
    base = result_of(given()[1])["radio_alone"]["highest_read_dbfs"]

    def change(sweeps, common):
        second_noise(sweeps, *sweeps, aclr_db=lambda row: row["aclr_db"] + 1.0)

    got = result_of(given(change)[1])
    assert got["radio_alone"]["highest_read_dbfs"] > base
    read = [
        m["24"]["upper_dbfs"] for s in got["signals"] for m in (s["measured"], s["measured_end"])
    ]
    assert got["radio_alone"]["highest_read_dbfs"] == max(read)


def test_a_level_read_only_with_the_second_noise_capture_is_named_as_such(session, given, tmp_path):
    """Step 1 reaches every level read with the noise at the start; that at the end passes it."""
    need = result_of(given()[1])["radio_alone"]["highest_read_dbfs"]
    step1 = json.loads((session / "radio" / "step1.json").read_text(encoding="utf-8"))
    path = tmp_path / "step1.json"

    def refusal(highest, *changed):
        def change(sweeps, common):
            raised = {"aclr_db": lambda row: row["aclr_db"] + 2.0, "change_db": lambda row: -12.0}
            second_noise(sweeps, *changed, **raised)

        step1["leakage"]["by_gain"][0]["levels_dbfs"] = [-22.0, highest]
        path.write_text(json.dumps(step1), encoding="utf-8")
        code, out, text = given(change, radio=path)
        if code == 1:
            return ""
        assert code == 2 and not out.exists() and len(refusals(text)) == 1
        return refusals(text)[0]

    assert refusal(need) == ""
    # the two sweeps of the signal that is read highest
    top = ("clip-6", 2), ("clip-6", 5)
    line = refusal(need, *top)
    assert "Step 1 measured the leakage of the radio up to" in line
    assert "only with the noise capture at the end of the sweep" in line
    assert (
        "(clip-6, record 2; clip-6, record 5; the noise power changed by up to -12.00 dB)" in line
    )
    assert "repeat these sweeps first" in line
    # if the noise at the start reads too high a level as well, Step 1 is what is missing
    line = refusal(need - 0.1, *top)
    assert "noise capture" not in line and "evaluate Step 1 again" in line


@pytest.mark.parametrize(
    "kind, code, tested",
    [
        ("30 failed", 1, ["24"]),
        ("30 no verdict", 1, ["24"]),
        ("24 failed", 2, "does not meet the condition of the 24 dB limit"),
        ("low levels only", 2, "Step 1 measured the leakage of the radio up to -16.0 dB"),
        ("no gain", 2, "Step 1 was judged at a transmit gain of None"),
        ("not a report", 2, "the file of Step 1 has no 'leakage'"),
    ],
)
def test_the_radio_decides_which_limits_are_tested(session, given, tmp_path, kind, code, tested):
    step1 = json.loads((session / "radio" / "step1.json").read_text(encoding="utf-8"))
    leak = step1["leakage"]
    if kind == "30 failed":
        leak["verdicts"]["30"]["verdict"], leak["aclr_db"] = "failed", 36.0
    elif kind == "30 no verdict":
        leak["verdicts"]["30"]["verdict"] = "no verdict"
    elif kind == "24 failed":
        leak["verdicts"]["24"]["verdict"], leak["aclr_db"] = "failed", 33.9
    elif kind == "low levels only":
        leak["by_gain"][0]["levels_dbfs"] = [-22.0, -16.0]
    elif kind == "no gain":
        step1["tx_gain_db"] = None
    else:
        del step1["leakage"]
    path = tmp_path / "step1.json"
    path.write_text(json.dumps(step1), encoding="utf-8")

    def off_at_30(sweeps, common):
        for (family, _), sweep in sweeps.items():
            if family == "gaussian":
                for row in sweep["rows"]:  # half a decibel off, but at the 30 dB limit only
                    row["p_out_db"] += 0.5 * (row["aclr_db"] > 27.0)

    got_code, out, text = given(off_at_30, radio=path)
    assert got_code == code
    if code == 2:
        assert tested in text and not out.exists()
        return
    got = result_of(out)
    assert got["tested_limits_db"] == tested and got["E3"]["verdict"] == "passed"
    assert {r["where"].split("@")[1] for r in got["E3"]["readings"]} == {"24"}
    assert got["E1"]["at_30_db"]["minus_predicted_db"] is None
    text = text_of(out)
    assert "yalnızca 24 dB. 30 dB satırları betimleyicidir" in text
    # the same rows, with a radio that allows the 30 dB limit
    assert result_of(given(off_at_30)[1])["E3"]["verdict"] == "failed"


# ----------------------------------------------------------------------------- arithmetic by hand
def test_interpolation_by_hand():
    rows = [
        {"level_dbfs": -20.0, "aclr_db": 32.0, "p_out_db": -21.0, "sdr_db": 18.0},
        {"level_dbfs": -19.5, "aclr_db": 28.0, "p_out_db": -20.6, "sdr_db": 16.0},
        {"level_dbfs": -19.0, "aclr_db": 25.0, "p_out_db": -20.0, "sdr_db": 15.0},
        {"level_dbfs": -18.5, "aclr_db": 21.0, "p_out_db": -19.6, "sdr_db": 13.0},
    ]
    rows = [r | {"floor_clamped": False} for r in rows]
    got = rep.permitted(rows, "24")  # a quarter of the way from the third to the fourth row
    assert got["level_db"] == pytest.approx(-18.875) and got["p_out_db"] == pytest.approx(-19.9)
    assert got["sdr_db"] == pytest.approx(14.5) and got["n_crossings"] == 1
    assert got["upper_dbfs"] == -18.5
    got = rep.permitted(rows, "30")  # half way from the first to the second
    assert got["p_out_db"] == pytest.approx(-20.8) and got["sdr_db"] == pytest.approx(17.0)
    assert got["upper_dbfs"] == -19.5


def by_hand(ce=(1.7, 1.9), n=8, families=rep.ACCEPTANCE, gauss_30=0.25):
    """Powers at the limits [dB]. The constant envelope alternates between the values of ``ce``;
    clipping lies 0.3 dB above it."""
    out = {}
    for r in range(n):
        p = ce[r % len(ce)]
        measured = {"gaussian": 0.0, "ce": p, "clip-6": p + 0.3}
        guess = {"gaussian": 0.05, "ce": 1.75, "clip-6": 1.95}
        sdr = {"gaussian": 15.0, "ce": 23.0, "clip-6": 8.0}
        for f in families:
            at = {
                side: {
                    limit: {"p_out_db": table.get(f, 1.0), "sdr_db": sdr.get(f, 9.0)}
                    | {"n_crossings": 1}
                    for limit in ("24", "30")
                }
                for side, table in (("measured", measured), ("predicted", guess))
            }
            if f == "gaussian":
                at["predicted"]["30"]["p_out_db"] = gauss_30
            out[f, r] = at
    return out


def test_the_criteria_by_hand():
    got = rep.judge(by_hand(), ["24", "30"])
    e1 = got["E1"]
    # mean 1.8; standard deviation 0.1 sqrt(8/7) over sqrt(8) records: 0.1 / sqrt(7)
    assert e1["mean_db"] == pytest.approx(1.8) and e1["se_db"] == pytest.approx(0.0377964, abs=1e-6)
    assert e1["advantage"] == "supported"  # 1.8 - 0.0756 = 1.724, at least 1.5
    # predicted 1.75 - 0.05 = 1.70
    assert e1["predicted_db"] == pytest.approx(1.7) and e1["minus_predicted_db"] == pytest.approx(
        0.1
    )
    # at 30 dB: measured 1.8, predicted 1.75 - 0.25 = 1.5
    assert e1["at_30_db"]["minus_predicted_db"] == pytest.approx(0.3)
    a, b = (got["E2"]["readings"]["first"][k] for k in "ab")
    # clipped minus constant envelope: measured 0.3 in every pair, predicted 1.95 - 1.75
    assert a["mean_db"] == pytest.approx(0.3) and a["minus_predicted_db"] == pytest.approx(0.1)
    assert a["agrees"] and a["at_least_ce"] and b["mean_db"] == pytest.approx(15.0) and b["passed"]
    # prediction minus measurement: +0.05, -0.05, 1.95 - 2.1 = -0.15 at 24 dB; Gaussian +0.25 at 30
    three, six = got["E3"]["readings"]
    assert three["largest_db"] == pytest.approx(0.25) and three["where"] == "gaussian@30"
    assert three["verdict"] == "failed" and six["verdict"] == "no verdict"
    at_24 = rep.judge(by_hand(), ["24"])["E3"]["readings"][0]
    assert at_24["largest_db"] == pytest.approx(0.15) and at_24["where"] == "clip-6@24"
    assert at_24["verdict"] == "passed"
    row = next(t for t in got["table"] if (t["family"], t["limit_db"]) == ("clip-6", "24"))
    assert row["difference_db"] == pytest.approx(-0.15) and row["records"] == 8
    assert row["se_db"] == pytest.approx(0.0377964, abs=1e-6)


def test_both_readings_of_e3_must_agree():
    six = by_hand(families=tuple(rep.FAMILIES))
    got = rep.judge(six, ["24"])["E3"]
    assert [r["verdict"] for r in got["readings"]] == ["passed", "passed"]
    assert got["verdict"] == "passed"
    for r in range(8):
        six["clip+3", r]["predicted"]["24"]["p_out_db"] += 0.21
    got = rep.judge(six, ["24"])["E3"]
    assert [r["verdict"] for r in got["readings"]] == ["passed", "failed"]
    assert got["verdict"] == "undetermined" and got["readings"][1]["where"] == "clip+3@24"


def test_the_extra_rate_follows_from_every_reading():
    """Section 0.1: 40 MS/s if E3 holds, 5 MS/s if it does not hold or has no verdict."""
    fast, slow = "40 MS/s (açılmazsa 30 MS/s)", "5 MS/s"
    assert rep.extra_rate_text(["passed", "passed"]) == fast
    assert rep.extra_rate_text(["failed", "failed"]) == slow
    assert rep.extra_rate_text(["failed", "no verdict"]) == slow
    assert "seçilmeden belli değil" in rep.extra_rate_text(["passed", "no verdict"])
    assert "seçilmeden belli değil" in rep.extra_rate_text(["failed", "passed"])


def test_the_noise_capture_is_subtracted():
    wave, rng = rep.signal(SETTINGS, "ce", [5, 5]), np.random.default_rng(8)
    fr = bench.sweep_frame(wave, SAT_DBFS - 6.0, SETTINGS["pilot_dbfs"])
    quiet, noisy = amplifier(), amplifier(rx_noise=0.03 * abs(dry.PATH))
    found = []
    for chain in (quiet, noisy):
        c = {"capture": chain.run(fr.buffer, rng, 5), "buffer": fr.buffer, "full_scale": 1.0}
        c |= {"noise": chain.run(fr.buffer, rng, 5, transmit=False), "level_dbfs": SAT_DBFS - 6.0}
        found.append(rep.measure_capture(c, wave, SETTINGS)["aclr_db"])
    left_in = bench.measure_frame(c["capture"], fr, wave)["aclr_db"]
    # 42.4 dB with little noise; 44.6 dB with the floor taken off, 35.1 dB with it left in
    assert abs(found[1] - found[0]) < 3.0 and left_in < min(found) - 5.0


def test_the_one_repetition():
    first = (1.2, 1.7)  # mean 1.45, standard error 0.094: from 1.26 to 1.64, across 1.5
    got = rep.judge(by_hand(first), ["24"])
    assert got["E1"]["advantage"] == "repeat" and not got["met"]
    assert "plan --second-run" in rep.question_text(got["E1"])
    both = by_hand(first, 16)
    for r in range(8, 16):  # the second eight lie at 1.7 and 2.2
        for family in ("ce", "clip-6"):
            both[family, r]["measured"]["24"]["p_out_db"] += 0.5
    got = rep.judge(both, ["24"])
    e1 = got["E1"]
    # 1.2, 1.7, 1.7, 2.2 in equal parts: mean 1.7, sum of squares 16 * 0.125 = 2 over 15 * 16
    assert e1["mean_db"] == pytest.approx(1.7) and e1["se_db"] == pytest.approx(0.0912871, abs=1e-6)
    assert e1["advantage"] == "supported" and e1["first_run"]["advantage"] == "repeat"
    # E2 and E3 are given for the first eight and for all; ce@24: 1.75 - 1.45 and 1.75 - 1.7
    assert list(got["E2"]["readings"]) == ["first", "both"]
    three = {r["run"]: r for r in got["E3"]["readings"] if r["families"] == "three"}
    assert three["first"]["largest_db"] == pytest.approx(0.3)
    assert three["both"]["largest_db"] == pytest.approx(0.05)
    assert (three["first"]["verdict"], three["both"]["verdict"]) == ("failed", "passed")
    assert got["E3"]["verdict"] == "undetermined"
    # still across a threshold after both runs: final
    got = rep.judge(by_hand(first, 16), ["24"])["E1"]
    assert got["advantage"] == "undecided" and "üçüncü koşu yapılmaz" in rep.question_text(got)
    # a repetition that E1a did not ask for is not pooled
    with pytest.raises(rep.Refused, match="already give 'supported'"):
        rep.judge(by_hand(n=16), ["24"])
    with pytest.raises(rep.Refused, match="only E1a at the main rate"):
        rep.judge(by_hand(first, 16), ["24"], main_rate=False)


def test_answers_to_the_first_question():
    answer = {}
    for ce in (1.75, 2.2, 1.45, 1.2):
        got = rep.judge(by_hand((ce - 0.01, ce + 0.01)), ["24"])["E1"]
        answer[ce] = got["advantage"], got["agrees"], rep.question_text(got)
    assert answer[1.75] == ("supported", True, "evet")
    assert (
        answer[2.2][:2] == ("supported", False) and "modelin dediği kadar değil" in answer[2.2][2]
    )
    assert answer[1.45][:2] == ("partial", True) and "üstünlük küçük" in answer[1.45][2]
    assert answer[1.2][:2] == ("partial", False) and answer[1.2][2].startswith("hayır")


# ----------------------------------------------------------------------------- the plan command
def test_what_the_plan_command_refuses(session, tmp_path, capsys):
    curve = session / "curve" / "curve.npz"

    def plan(*extra, curve=curve, out="p.json"):
        args = ["plan", "--curve", curve, "--rx-gain", RX, "--out", tmp_path / out, *extra]
        code = rep.main([str(a) for a in args])
        return code, capsys.readouterr().out

    short = ["--symbols", SHORT]
    known = ["--prediction", session / "prediction.json"]
    with pytest.raises(SystemExit):  # Step 4 does not start without the prediction file
        plan(*short)
    with pytest.raises(SystemExit):
        plan("--extra-rate", "--second-run", *short)
    code, text = plan(*known)
    assert code == 2 and "n_symbols of the prediction file is 256" in text
    code, text = plan("--prediction", session / "radio" / "step1.json")
    assert code == 2 and "not one of c3_echo.py" in text
    code, text = plan(*known, curve=tmp_path / "none.npz")
    assert code == 2 and "none.npz: unreadable" in text
    with np.load(curve) as c:
        fields = {k: c[k] for k in c.files}
    np.savez(tmp_path / "other.npz", **fields | {"gain": fields["gain"] * 1.001})
    code, text = plan(*known, *short, curve=tmp_path / "other.npz")
    assert code == 2 and "not the one of the prediction file" in text
    del fields["tx_gain_db"]
    np.savez(tmp_path / "bare.npz", **fields)
    code, text = plan(*known, *short, curve=tmp_path / "bare.npz")
    assert code == 2 and "no field tx_gain_db" in text
    assert not (tmp_path / "p.json").exists()

    assert plan(*known, *short, "--second-run")[0] == 0
    entries = plan_of(tmp_path, "p.json")
    prediction = plan_of(session, "prediction.json")
    assert {e["record"] for e in entries} == set(range(8, 16))
    assert all(
        e["seed"] == prediction["signals"][e["family"]][e["record"]]["seed"] for e in entries
    )
    code, _ = plan(*known, *short)  # exists: nothing is replaced
    assert code == 2 and plan_of(tmp_path, "p.json") == entries
    code, text = plan("--extra-rate", *short, out="extra.json")
    assert code == 0
    extra = {(e["family"], e["record"]) for e in plan_of(tmp_path, "extra.json")}
    assert extra == {(f, r) for f in rep.FAMILIES for r in range(8)}


def test_the_list_of_an_extended_sweep(session, tmp_path, capsys, monkeypatch):
    """Step 4: a sweep that misses a limit is extended by 2 dB in that direction and repeated."""
    curve = session / "curve" / "curve.npz"
    base = {}
    for e in plan_of(session):
        base.setdefault((e["family"], e["record"]), []).append(e)

    def plan(*extra):
        out = tmp_path / f"p{len(list(tmp_path.iterdir()))}.json"
        args = ["plan", "--curve", curve, "--rx-gain", RX, "--out", out, "--symbols", SHORT]
        args += ["--prediction", session / "prediction.json", *extra]
        code = rep.main([str(a) for a in args])
        got = {}
        for e in plan_of(tmp_path, out.name) if out.exists() else []:
            got.setdefault((e["family"], e["record"]), []).append(e)
        return code, got, capsys.readouterr().out

    def levels(entries):
        return [e["level_dbfs"] for e in entries]

    code, got, text = plan("--only", "ce:3", "--only", "clip-6:0", "--extend-down", 2)
    assert code == 0 and list(got) == [("clip-6", 0), ("ce", 3)] and "out of the folder" in text
    for key, entries in got.items():
        old = levels(base[key])
        assert np.allclose(levels(entries), [old[0] - 2.0 + 0.5 * k for k in range(4)] + old)
        assert entries[0]["seed"] == base[key][0]["seed"]
    code, got, _ = plan("--only", "ce:3", "--extend-up", 2)
    old = levels(base["ce", 3])
    assert np.allclose(levels(got["ce", 3]), old + [old[-1] + 0.5 * k for k in range(1, 5)])
    # without --only every sweep of the list; the peak rule cuts the Gaussian ones
    code, got, _ = plan("--extend-up", 8)
    assert set(got) == set(base)
    cut = 0
    for (family, _), entries in got.items():
        wave = rep.signal(SETTINGS, family, entries[0]["seed"])
        assert levels(entries)[-1] + wave.papr_db < bench.MAX_PEAK_DBFS
        if family == "gaussian":
            cut += len(entries) < len(base[family, entries[0]["record"]]) + 16
    assert cut == 8
    # the sweep alone, as it was; and one of the second run
    assert plan("--only", "ce:3")[1] == {("ce", 3): base["ce", 3]}
    assert list(plan("--second-run", "--only", "ce:9")[1]) == [("ce", 9)]
    assert plan("--only", "clip+3:0")[1] == {("clip+3", 0): base["clip+3", 0]}
    # the repetition is that of the three signals of the prediction file
    for name, more, reason in (
        ("ce:9", [], "belong to --second-run"),
        ("clip+3:9", ["--second-run"], "the second run has no clip+3"),
    ):
        code, got, text = plan("--only", name, *more)
        assert code == 2 and not got and reason in text
    for wrong in (["--only", "qpsk:1"], ["--only", "ce"], ["--extend-down=-1"]):
        with pytest.raises(SystemExit):
            plan(*wrong)
    # a sweep that the peak rule already cuts gains nothing from an extension upwards
    wave = tool.signal(SETTINGS, "ce", base["ce", 3][0]["seed"])
    monkeypatch.setattr(bench, "MAX_PEAK_DBFS", old[-2] + wave.papr_db + 0.1)
    code, got, text = plan("--only", "ce:3", "--extend-up", 2)
    assert code == 2 and not got and "cannot be extended upwards" in text


def test_the_report_takes_an_extended_sweep(given, planned):
    """A sweep that starts below the 30 dB limit is read once its window is extended by 2 dB."""

    def sweep_from(down):
        def change(sweeps, common):
            at, sweep = planned["gaussian", 7]["at"], sweeps["gaussian", 7]
            sweep["rows"] = drawn(at, rep.planned_levels(at, sweep["wave"], down), "gaussian")
            shift("gaussian", 7, -4.0)(sweeps, common)

        got = result_of(given(change)[1])
        return [s["not_read"] for s in got["signals"] if s["not_read"]]

    assert sweep_from(0.0) == [{"30": "low"}] and sweep_from(2.0) == []


def test_signals_and_seeds_have_one_source():
    """The report takes them from the capture script, so the two cannot drift apart."""
    assert rep.FAMILIES is cap.FAMILIES and rep.signal is cap.signal
    assert set(rep.ACCEPTANCE) == set(tool.FAMILIES)  # E6 and the acceptance rows: unchanged


# ----------------------------------------------------------------------------- two noise captures
def second_noise(sweeps, *keys, **fields):
    """A second noise capture 0.3 dB stronger, which changes nothing unless ``fields`` says so;
    ``fields`` holds functions of a row, for the sweeps ``keys``."""
    for key, sweep in sweeps.items():
        for row in sweep["rows"]:
            row["noise_end"] = {k: row[k] for k in rep.NOISE_FIELDS} | {"change_db": 0.3}
            if key in keys:
                row["noise_end"] |= {k: f(row) for k, f in fields.items()}


def test_a_second_noise_capture_that_changes_nothing(given):
    base = result_of(given()[1])
    code, out, text = given(lambda s, c: second_noise(s))
    got = result_of(out)
    assert code == 1 and got["met"] and "another verdict" not in text
    assert got["E1"] == base["E1"] and got["noise"]["end"]["E1"] == base["E1"]
    assert got["noise"]["largest_noise_change"]["db"] == 0.3
    assert got["noise"]["largest_power_change"]["db"] == 0.0
    assert base["noise"]["sweeps_compared"] == 0 and got["noise"]["sweeps_compared"] == 48
    assert "Gürültü kayıtları" in text_of(out) and "**belirsiz**" not in text_of(out)


def test_a_verdict_that_hangs_on_the_noise_capture_is_not_given(given):
    """No threshold for the change: what counts is whether a row comes out the same."""
    ce = [("ce", r) for r in range(8)]

    def shifted(by):
        return given(lambda s, c: second_noise(s, *ce, p_out_db=lambda row: row["p_out_db"] + by))

    base = result_of(given()[1])
    _, out, _ = shifted(-0.1)  # every verdict stays
    got, text = result_of(out), text_of(out)
    assert got["met"] and not got["noise"]["changed"]
    assert got["noise"]["largest_power_change"]["db"] == pytest.approx(-0.1)
    assert "en büyük değişim: −0,10 dB (Sabit zarf, kayıt" in text and "eşik yoktur" in text

    code, out, console = shifted(0.4)  # E1b (0.3 dB), E2a and E3 (0.2 dB) do not stay
    got, text = result_of(out), text_of(out)
    assert code == 1 and not got["met"]
    # the numbers and the verdicts of the first capture are kept as they are
    assert got["E1"] == base["E1"] and got["E1"]["agrees"] and got["E3"]["verdict"] == "passed"
    assert [name.split(",")[0] for name in got["noise"]["changed"]] == [
        "E1b",
        "E2a",
        "“Kırpma en az sabit zarf kadar güç verir” cümlesi",
        "E3",
        "E3",
    ]
    assert "**belirsiz** (gürültü kaydı başta: geçti; sonda: kaldı)" in text
    assert "yanıtı:** belirsiz; gürültü kaydı başta: “evet”" in text and "E3: **belirsiz**" in text
    assert "hız belli değil" in text and "5 rows give another verdict" in console


def test_a_floor_that_rises_during_a_sweep(given):
    def covered(limit):
        def change(sweeps, common):
            rows = sweeps["ce", 3]["rows"]  # the 30 dB limit lies at the fifth level
            row = rows[4] if limit == 30.0 else next(r for r in rows if r["aclr_db"] < limit)
            second_noise(sweeps, ("ce", 3), floor_clamped=lambda r: r is row)

        return change

    # at 24 dB the value is needed with both noise captures
    code, out, text = given(covered(24.0))
    lines = refusals(text)
    assert code == 2 and not out.exists() and len(lines) == 1
    assert (
        "covers an adjacent channel at the 24 dB limit (with the noise capture at the" in lines[0]
    )
    # at 30 dB the row has a value with the first capture only: E3 has no verdict
    code, out, _ = given(covered(30.0))
    got, text = result_of(out), text_of(out)
    assert code == 1 and not got["met"] and got["E3"]["verdict"] == "passed"
    assert (
        got["noise"]["end"]["E3"]["verdict"] == "no verdict" and len(got["noise"]["changed"]) == 2
    )
    assert "E3: **belirsiz**" in text
    assert "kayıt 3, 30 dB sınırı sondaki gürültü kaydıyla okunamadı: gürültü tabanı" in text


def test_the_repetition_is_decided_with_the_first_noise_capture():
    both = by_hand((1.2, 1.7), 16)  # 'repeat' after eight
    for (family, _), sweep in both.items():
        end = copy.deepcopy(sweep["measured"])
        end["24"]["p_out_db"] += 0.5 * (family != "gaussian")  # 'supported' at once
        sweep |= {"measured_end": end, "rows": [], "noise": {b"1", b"2"}}
    got = rep.judge_both(both, ["24"])
    assert got["E1"]["first_run"]["advantage"] == "repeat"
    assert got["noise"]["end"]["E1"]["first_run"]["advantage"] == "supported"
    assert "E1a, oran" in got["noise"]["changed"] and not got["met"]


@pytest.mark.parametrize("start, end", [("supported", "repeat"), ("repeat", "supported")])
def test_only_the_first_noise_capture_orders_the_repetition(given, start, end):
    """A second run that the noise at the end alone asks for would be refused by this report."""

    def change(sweeps, common):
        second_noise(sweeps)
        for r in range(8):
            for row in sweeps["ce", r]["rows"]:
                low = row["p_out_db"] - 0.5 * (r % 2)  # the interval then holds 1.5 dB
                if end == "repeat":
                    row["noise_end"]["p_out_db"] = low
                else:
                    row["p_out_db"] = low

    _, out, _ = given(change)
    got, text = result_of(out), text_of(out)
    assert got["E1"]["advantage"] == start and got["noise"]["end"]["E1"]["advantage"] == end
    assert "yanıtı:** belirsiz; gürültü kaydı başta:" in text
    assert ("--second-run" in text) == (start == "repeat")
    done = "yapılır" if start == "repeat" else "yapılmaz"
    assert f"yalnızca baştaki gürültü kaydı karar verir; burada tekrar {done}." in text


def test_the_second_noise_capture_is_subtracted_in_its_turn():
    """Two captures with noise 6 dB apart: each reading takes off the floor that it is given."""
    wave, rng = rep.signal(SETTINGS, "clip+0", [5, 5]), np.random.default_rng(8)
    fr = bench.sweep_frame(wave, SAT_DBFS - 6.0, SETTINGS["pilot_dbfs"])
    noise = {k: 0.01 * k * abs(dry.PATH) for k in (1, 2)}
    c = {"buffer": fr.buffer, "full_scale": 1.0, "level_dbfs": SAT_DBFS - 6.0}
    c["capture"] = amplifier(rx_noise=noise[1]).run(fr.buffer, rng, 5)
    for name, k in (("noise", 1), ("noise_end", 2)):
        c[name] = amplifier(rx_noise=noise[k]).run(fr.buffer, rng, 5, transmit=False)
    row = rep.measure_capture(c, wave, SETTINGS)
    assert 5.0 < row["noise_end"]["change_db"] < 6.0  # the offset of the receiver stays the same
    swapped = rep.measure_capture(c | {"noise": c["noise_end"]}, wave, SETTINGS)
    assert {k: row["noise_end"][k] for k in rep.NOISE_FIELDS} == {
        k: swapped[k] for k in rep.NOISE_FIELDS
    }
    assert row["noise_end"]["p_out_db"] < row["p_out_db"]
    del c["noise_end"]
    assert rep.measure_capture(c, wave, SETTINGS)["noise_end"] is None


def test_e6_reads_the_same_folder(session, tmp_path):
    """``c3_echo.py judge`` passes over the three added signals and reads the noise of the start."""
    prediction = plan_of(session, "prediction.json")
    got = tool.load_captures(session / "adim4")
    assert got.keys() == {(f, r) for f in tool.FAMILIES for r in range(8)}
    one = tool.measure_signal(prediction, "clip-6", 2, got["clip-6", 2], 0)
    curve, _ = rep.read_curve(session / "curve" / "curve.npz")
    for path in (session / "adim4").glob("clip-6_s02_*"):
        os.link(path, tmp_path / path.name)
    sweeps, _, bad = rep.read_sweeps(tmp_path, SETTINGS)
    assert not bad and rep.evaluate(sweeps, curve) == ([], [])
    mine = sweeps["clip-6", 2]["measured"]["24"]
    assert one["sweep"]["level_db"] == pytest.approx(mine["level_db"], abs=1e-9)


def test_thresholds_are_those_of_the_plan():
    text = (ROOT / "docs" / "c3" / "EXPERIMENT_PLAN.md").read_text(encoding="utf-8")
    e1, e2, e3 = (text.split(f"### {k}. ")[1].split("\n### ")[0] for k in ("E1", "E2", "E3"))
    assert "R̄ − 2·SE ≥ 1,5 dB" in e1 and bench.E1_SUPPORTED_DB == 1.5
    assert "R̄ + 2·SE < 1,0 dB" in e1 and bench.E1_REFUTED_DB == 1.0
    assert "≤ 0,3 dB" in e1 and bench.E1_MODEL_DB == 0.3
    assert "±0,2 dB" in e2 and bench.E2_MODEL_DB == 0.2
    assert "en az 10 dB düşük" in e2 and bench.E2_SDR_DB == 10.0
    assert "≤ 0,2 dB" in e3 and bench.E3_MODEL_DB == 0.2
    assert steps.RADIO_ACLR_DB == {24.0: 34.0, 30.0: 40.0}
