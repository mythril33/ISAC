"""Steps 1 and 3 of the bench measurement: conditions, table of the radio alone, one curve.

Every capture here is simulated with ``bench.Chain``; no hardware was involved.
"""

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from satisac import bench, pa

ROOT = Path(__file__).resolve().parents[1]


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


tool = _module("c3_echo")
dry = _module("c3_bench_dryrun")
run = _module("c3_echo_dryrun")
steps = _module("c3_bench_steps")

TOP_GAIN = 60.0
GAINS = TOP_GAIN - 2.0 * np.arange(6)
CHOSEN = 57.3  # between two gains of the table, as after the fine setting of Step 2
RX_CE, RX_GAUSS = -6.0, -8.0  # receiver gain below that of the captures with amplifier, dB
SHORT = 1024  # symbols where the length does not matter
CURVE_LEVEL = 20.0 * np.log10(dry.X_SAT) + 1.0


def radio(tx_gain_db, rx_db, **over):
    """Typical radio without amplifier. The transmit gain acts behind its converter: it scales the
    path and the drive of the compression in its output stage."""
    g, rx = 10.0 ** ((tx_gain_db - TOP_GAIN) / 20.0), 10.0 ** (rx_db / 20.0)
    base = dry.typical(amp=run.Linear()) | over
    base["tx_c3"] *= g**2
    base["path"] *= g * rx
    base |= {k: base[k] * rx for k in ("rx_noise", "dc_offset")}
    return bench.Chain(**base)


def fields(chain, family, seed, level, gain, symbols, periods=5, record=0, rng=None):
    """A capture as the bench would store it."""
    settings = tool.SETTINGS | {"n_symbols": symbols}
    fr = bench.sweep_frame(tool.signal(settings, family, seed), level, settings["pilot_dbfs"])
    rng = rng or np.random.default_rng([*seed, record, abs(int(100 * level)), int(10 * gain)])
    return {
        "capture": chain.run(fr.buffer, rng, periods),
        "noise": chain.run(fr.buffer, rng, 2, transmit=False),
        "buffer": bench._quantise(fr.buffer, 12),  # as the converter rounds it
        "family": family,
        "record": record,
        "seed": seed,
        "level_dbfs": level,
        "full_scale": 1.0,
        "tx_gain_db": gain,
    }


def store(folder, name, capture):
    folder.mkdir(parents=True, exist_ok=True)
    np.savez(folder / f"{name}.npz", **capture)


def command(name, folder, out, *extra, symbols=None):
    args = [name, "--captures", str(folder), "--out", str(out), *extra]
    return steps.main(args + ([] if symbols is None else ["--symbols", str(symbols)]))


def amplifier(**kw):
    return bench.Chain(**dry.typical(**({"amp": pa.Rapp(2.0)} | kw)))


def curve_folder(folder, chain, symbols, records=range(8), gain=CHOSEN, periods=4):
    for i in records:
        c = fields(chain, "gaussian", [31, i], CURVE_LEVEL, gain, symbols, periods, i)
        del c["noise"]  # not needed in Step 3
        store(folder, f"gauss_{i}", c)
    return folder


@pytest.fixture(scope="module")
def session(tmp_path_factory):
    """Steps 1 and 3 with signals as long as the plan has them, from raw captures to both inputs."""
    root = tmp_path_factory.mktemp("steps")
    n = tool.SETTINGS["n_symbols"]
    for g in GAINS:
        for level in steps.TABLE_LEVELS_DBFS:
            c = fields(radio(g, RX_CE), "ce", [21, 0], float(level), g, n)
            store(root / "step1", f"ce_{g:.0f}_{level:.0f}", c)
        for level in (-20.0, -18.0):
            c = fields(radio(g, RX_GAUSS), "gaussian", [22, 0], level, g, n)
            store(root / "step1", f"gauss_{g:.0f}_{level:.0f}", c)
    for i in range(10):
        c = fields(radio(56.0, RX_CE), "ce", [23, 0], -14.5, 56.0, n, record=i)
        store(root / "step1", f"repeat_{i}", c)
    curve_folder(root / "step3", amplifier(), steps.CURVE_SYMBOLS)
    codes = [
        command("radio", root / "step1", root / "radio", "--tx-gain-db", str(CHOSEN)),
        command("curve", root / "step3", root / "curve"),
    ]
    return root, codes


def result_of(root, name):
    return json.loads((root / name).read_text(encoding="utf-8"))


# ---- both steps, and what c3_echo.py makes of their files


def test_predict_accepts_both_outputs(session, tmp_path):
    root, codes = session
    assert codes == [0, 0]
    args = ["predict", "--curve", str(root / "curve" / "curve.npz")]
    args += ["--radio", str(root / "radio" / "radio.json"), "--out", str(tmp_path / "p.json")]
    assert tool.main([*args, "--records", "2", "--repeat", "0", "--symbols", str(SHORT)]) == 0
    got = result_of(tmp_path, "p.json")
    with np.load(root / "curve" / "curve.npz") as c:
        assert sorted(c.files) == ["count", "gain", "r", "tx_gain_db"]
        assert got["curve"]["r"] == c["r"].tolist()
    assert got["model"]["used"] == "fit" and got["model"]["p"] == pytest.approx(2.0, rel=0.05)
    # read between the gains 56 and 58 dB, at the level of the constant envelope
    alone = got["radio_alone"]
    assert alone["tx_gain_db"] == CHOSEN
    table = {
        (r["tx_gain_db"], r["level_dbfs"]): r["unexplained_db"]
        for r in result_of(root, "radio/radio.json")["rows"]
    }
    low = int(np.floor(alone["level_dbfs"]))
    near = [table[g, x] for g in (56.0, 58.0) for x in (float(low), float(low + 1))]
    assert min(near) <= alone["unexplained_db"] <= max(near)
    # as the dry run has it for this radio
    assert alone["unexplained_db"] == pytest.approx(-39.7, abs=1.0)


def test_predict_stops_if_curve_and_table_have_different_gains(session, tmp_path, capsys):
    root, _ = session
    table = result_of(root, "radio/radio.json")
    for off, stops in ((2.0, True), (0.2, True), (0.05, False)):
        radio = tmp_path / f"radio{off}.json"
        radio.write_text(json.dumps(table | {"tx_gain_db": CHOSEN + off}))
        args = ["predict", "--curve", str(root / "curve" / "curve.npz"), "--radio", str(radio)]
        args += ["--out", str(tmp_path / f"p{off}.json"), "--records", "2", "--repeat", "0"]
        code = tool.main([*args, "--symbols", str(SHORT)])
        assert (code == 2) == stops and (tmp_path / f"p{off}.json").exists() != stops
        assert ("the curve was measured at" in capsys.readouterr().out) == stops


def test_the_table_of_the_radio_holds_every_planned_point(session):
    root, _ = session
    table = result_of(root, "radio/radio.json")
    assert set(table) == {"tx_gain_db", "rows"}
    assert all(set(r) == {"tx_gain_db", "level_dbfs", "unexplained_db"} for r in table["rows"])
    points = {(r["tx_gain_db"], r["level_dbfs"]) for r in table["rows"]}
    grid = {(float(g), float(x)) for g in GAINS for x in steps.TABLE_LEVELS_DBFS}
    # the ten repeated captures at another level are one more row
    assert points == grid | {(56.0, -14.5)} and len(table["rows"]) == 43
    # one point by hand
    with np.load(root / "step1" / "ce_54_-13.npz") as c:
        wave = tool.signal(tool.SETTINGS, "ce", c["seed"])
        fr = bench.sweep_frame(wave, -13.0, tool.SETTINGS["pilot_dbfs"])
        expected = tool.radio_alone_db(c["capture"], fr, wave, 1.0)
        sdr = bench.measure_frame(c["capture"], fr, wave, full_scale=1.0)["sdr_db"]
    rows = result_of(root, "radio/step1.json")["table"]["rows"]
    row = next(r for r in rows if (r["tx_gain_db"], r["level_dbfs"]) == (54.0, -13.0))
    assert row["unexplained_db"] == pytest.approx(expected, abs=1e-9)
    assert row["sdr_db"] == pytest.approx(sdr, abs=1e-9)


def test_the_reports_name_values_and_verdicts(session):
    root, _ = session
    result = result_of(root, "radio/step1.json")
    text = (root / "radio" / "STEP1.md").read_text(encoding="utf-8")
    assert result["met"] and not result["provisional"]
    assert text.count("| geçti |") == 5 and "`radio.json` yazıldı" in text
    assert "hüküm verilmeyen koşullar" in text and "Geçici" not in text
    # judged at the two measured gains around the chosen one
    assert result["leakage"]["judged_at_gains_db"] == [56.0, 58.0]
    repeat = result["repeatability"]["groups"]
    assert [g["captures"] for g in repeat] == [10]
    # the gain of the simulated radio moves by 0.2 dB rms; the pilot takes it out
    assert repeat[0]["pilot_gain_range_db"] > 5 * repeat[0]["range_db"]
    # the curve of the radio itself is kept, once per gain
    kept = [r for r in result["captures"] if "curve" in r]
    assert sorted(r["tx_gain_db"] for r in kept) == sorted(GAINS)
    assert {r["level_dbfs"] for r in kept} == {-18.0}

    result = result_of(root, "curve/step3.json")
    text = (root / "curve" / "STEP3.md").read_text(encoding="utf-8")
    assert result["s"]["verdict"] == "passed" and "Sonuç: **geçti**" in text
    assert result["pooled"]["drive_db"] == pytest.approx(1.0, abs=0.2)
    assert result["tx_gain_db"] == CHOSEN and len(result["signals"]) == 8
    # input 1 dB compression point of the Rapp law, s = 2
    expected = 20 * np.log10(dry.X_SAT) + 5.0 * np.log10(10.0**0.2 - 1.0)
    assert result["pooled"]["p1db_dbfs"] == pytest.approx(expected, abs=dry.TOL_P1DB_DB)


@pytest.mark.parametrize("name", ["radio", "curve"])
def test_an_existing_output_is_never_replaced(session, tmp_path, name, capsys):
    root, _ = session
    for file in steps.OUTPUTS[name]:
        out = tmp_path / file
        out.mkdir()
        (out / file).write_text("kept")
        with pytest.raises(SystemExit) as stop:
            command(name, root / ("step1" if name == "radio" else "step3"), out)
        assert stop.value.code == 2 and "nothing is replaced" in capsys.readouterr().err
        assert [p.name for p in out.iterdir()] == [file]
        assert (out / file).read_text() == "kept"
    with pytest.raises(FileExistsError):  # also if it appears while the captures are read
        steps.write_new(out, {file: b"new"})


# ---- refused captures


def damage(kind, good, chain):
    """A copy of a capture with one thing wrong, and a word of the reason."""
    c = dict(good)
    n = c["buffer"].size
    x = c["capture"]
    if kind == "lost sample":
        at = int(1.4 * n)
        c["capture"] = np.concatenate([x[:at], x[at + 1 :]])[: (x.size // n - 1) * n]
        return c, "samples were lost|fewer than"
    if kind == "carrier offset":
        c["capture"] = x * np.exp(2j * np.pi * 1.6 / n * np.arange(x.size))
        return c, "does not resemble"
    if kind == "overload":
        c["full_scale"] = 0.98 * np.max(np.abs([x.real, x.imag]))
        return c, "overload"
    if kind == "no full scale":
        del c["full_scale"]
        return c, "no field full_scale"
    if kind == "full scale zero":
        c["full_scale"] = 0.0
        return c, "must be positive"
    if kind == "full scale not a number":
        c["full_scale"] = np.nan
        return c, "full_scale is not a number"
    if kind == "sample not a number":
        c["capture"] = x.copy()
        c["capture"][n // 2] = np.nan
        return c, "finite samples"
    if kind == "wrong seed":
        c["seed"] = [99, 1]
        return c, "not the signal"
    if kind == "wrong level":
        c["level_dbfs"] = c["level_dbfs"] + 0.1
        return c, "not the signal"
    if kind == "other signal received":
        other = np.random.default_rng(5).permutation(c["buffer"])
        c["capture"] = chain.run(other, np.random.default_rng(6), x.size // n)
        return c, "does not resemble"
    raise ValueError(kind)


DAMAGES = ["lost sample", "carrier offset", "overload", "no full scale", "full scale zero"]
DAMAGES += ["full scale not a number", "sample not a number", "wrong seed", "wrong level"]
DAMAGES += ["other signal received"]


@pytest.mark.parametrize("kind", DAMAGES)
@pytest.mark.parametrize("name", ["radio", "curve"])
def test_a_wrong_or_damaged_capture_stops_the_step(tmp_path, capsys, name, kind):
    chain = radio(TOP_GAIN, RX_CE) if name == "radio" else amplifier()
    family, level = ("ce", -14.0) if name == "radio" else ("gaussian", CURVE_LEVEL)
    good = [fields(chain, family, [41, i], level, 60.0, SHORT, 5, i) for i in range(2)]
    bad, reason = damage(kind, good[1], chain)
    store(tmp_path / "in", "good", good[0])
    store(tmp_path / "in", "bad", bad)
    assert command(name, tmp_path / "in", tmp_path / "out", symbols=SHORT) == 2
    text = capsys.readouterr().out
    assert "1 of 2 captures refused" in text and "bad.npz: " in text and "good.npz" not in text
    assert any(part in text for part in reason.split("|"))
    assert not (tmp_path / "out").exists()


def test_other_files_that_are_refused(tmp_path, capsys):
    good = fields(radio(60.0, RX_CE), "ce", [42, 0], -14.0, 60.0, SHORT)
    store(tmp_path / "in", "a_good", good)
    store(tmp_path / "in", "b_copy", good | {"record": 1})
    on = {"capture": good["capture"] * 0.7, "noise": good["capture"] * 0.7}
    store(tmp_path / "in", "c_transmitter_on", good | on)
    store(tmp_path / "in", "d_family", good | {"family": "qpsk", "capture": good["capture"] * 0.9})
    short = {"capture": good["capture"] * 0.8, "noise": good["noise"][: good["buffer"].size]}
    store(tmp_path / "in", "e_one_noise_frame", good | short)
    (tmp_path / "in" / "f_cut.npz").write_bytes((tmp_path / "in" / "a_good.npz").read_bytes()[:999])
    (tmp_path / "in" / "g_text.npz").write_text("no archive")
    assert command("radio", tmp_path / "in", tmp_path / "out", symbols=SHORT) == 2
    text = capsys.readouterr().out
    assert "6 of 7 captures refused" in text and "a_good.npz: " not in text
    for part in (
        "b_copy.npz: the same samples as a_good.npz",
        "c_transmitter_on.npz: the noise capture holds the signal",
        "d_family.npz: unknown family 'qpsk'",
        "e_one_noise_frame.npz: the noise capture needs at least two periods",
        "f_cut.npz: unreadable",
        "g_text.npz: unreadable",
    ):
        assert part in text
    (tmp_path / "empty").mkdir()
    assert command("radio", tmp_path / "empty", tmp_path / "out") == 2
    assert "no captures" in capsys.readouterr().out


@pytest.mark.parametrize(
    "change, reason",
    [
        ("seven", "7 captures; the plan has 8 signals"),
        ("same signal", "two captures hold the same signal"),
        ("tx gain", "tx_gain_db differs"),
        ("level", "level_dbfs differs"),
        ("family", "measured with Gaussian signals"),
        ("three frames", "fewer than 4 frames"),
    ],
)
def test_the_curve_needs_eight_signals_at_one_setting(tmp_path, capsys, change, reason):
    chain = amplifier()
    curve_folder(tmp_path / "in", chain, SHORT, range(7))
    seed, level, gain, family, periods = [31, 7], CURVE_LEVEL, CHOSEN, "gaussian", 4
    if change == "same signal":
        seed = [31, 3]
    elif change == "tx gain":
        gain += 0.25
    elif change == "level":
        level -= 0.5
    elif change == "family":
        family = "ce"
    elif change == "three frames":
        periods = 3
    if change != "seven":
        c = fields(chain, family, seed, level, gain, SHORT, periods, 7)
        store(tmp_path / "in", "gauss_7", c)
    assert command("curve", tmp_path / "in", tmp_path / "out", symbols=SHORT) == 2
    assert reason in capsys.readouterr().out
    assert not (tmp_path / "out").exists()


# ---- Step 1: conditions and table


def leak_rows(aclr, gains=(56.0, 58.0, 60.0), clamped=False):
    keep = {"family": "gaussian", "level_dbfs": -18.0, "floor_clamped": clamped}
    return [keep | {"tx_gain_db": g, "aclr_db": a} for g, a in zip(gains, aclr, strict=True)]


def leak_verdicts(rows, gain):
    return [v["verdict"] for v in steps.judge_leakage(rows, gain)["verdicts"].values()]


def test_the_leakage_ratio_is_judged_at_the_gain_that_is_used():
    rows = leak_rows((40.0, 39.9, 33.9))
    assert leak_verdicts(rows, 56.0) == ["passed", "passed"]
    assert leak_verdicts(rows, 57.0) == ["passed", "failed"]
    assert leak_verdicts(rows, 58.5) == ["failed", "failed"]
    assert leak_verdicts(rows, None) == ["failed", "failed"]
    assert leak_verdicts(leak_rows((34.0, 34.0, 34.0)), None) == ["passed", "failed"]
    # a gain outside the measured ones, no Gaussian capture, a ratio below the noise floor
    assert leak_verdicts(rows, 60.5) == ["no verdict"] * 2
    assert leak_verdicts([], None) == ["no verdict"] * 2
    assert leak_verdicts(leak_rows((60.0,) * 3, clamped=True), 56.0) == ["no verdict"] * 2
    # the worst level of a gain counts
    assert leak_verdicts([*rows, *leak_rows((30.0,), (56.0,))], 56.0) == ["failed", "failed"]


def test_a_radio_that_leaks_too_much_fails(tmp_path, capsys):
    """The radio whose leakage ratio is 28 dB at a mean level equal to the saturation drive."""
    chain = radio(TOP_GAIN, -10.0, tx_c3=dry.radio_c3(28.0))
    level = 20.0 * np.log10(dry.X_SAT)
    store(tmp_path / "in", "g", fields(chain, "gaussian", [51, 0], level, 60.0, SHORT))
    assert command("radio", tmp_path / "in", tmp_path / "out", symbols=SHORT) == 1
    result = result_of(tmp_path, "out/step1.json")
    assert result["leakage"]["aclr_db"] == pytest.approx(28.0, abs=0.7)
    assert result["leakage"]["verdicts"]["24"]["verdict"] == "failed" and not result["met"]
    assert result["repeatability"]["verdict"] == "no verdict" and result["provisional"]
    text = (tmp_path / "out" / "STEP1.md").read_text(encoding="utf-8")
    assert "kaldı" in text and "ölçülmedi" in text and "Geçici sonuç" in text
    assert "leakage of the radio, 24 dB limit: failed" in capsys.readouterr().out


def test_every_condition_counts_for_the_step(session):
    """The measured rows of the session with one value moved past its threshold."""
    rows = result_of(session[0], "radio/step1.json")["captures"]
    assert steps.radio_step(rows, CHOSEN)["met"]

    def met(change, *names):
        return steps.radio_step(
            [r | change if r["file"].startswith(names) else r for r in rows], CHOSEN
        )["met"]

    assert not met({"aclr_db": 33.0}, "gauss_56_-18")
    assert met({"aclr_db": 33.0}, "gauss_60_-18")  # a gain that is not used
    assert met({"aclr_db": 39.0}, "gauss_56_-18")  # only makes the rows at 30 dB descriptive
    assert not met({"peak_dbfs": -2.0}, "ce_54_-13")
    assert not met({"p_out_db": 0.0}, "repeat_3")
    assert not met({"level_dbfs": -14.6}, "repeat_3")  # nine captures are left


def test_short_signals_do_not_pass_a_step(tmp_path, capsys):
    curve_folder(tmp_path / "in", amplifier(), SHORT)
    assert command("curve", tmp_path / "in", tmp_path / "out", symbols=SHORT) == 1
    result = result_of(tmp_path, "out/step3.json")
    assert result["met"] and result["provisional"]
    assert "provisional" in capsys.readouterr().out
    assert "Geçici sonuç" in (tmp_path / "out" / "STEP3.md").read_text(encoding="utf-8")


def test_the_noise_floor_is_read_against_the_planned_saturation_level(tmp_path):
    chain = radio(TOP_GAIN, RX_CE, rx_noise=abs(dry.PATH) * 10 ** (-40 / 20), dc_offset=0.0)
    store(tmp_path / "in", "a", fields(chain, "ce", [52, 0], -14.0, 60.0, SHORT))
    assert command("radio", tmp_path / "in", tmp_path / "out", symbols=SHORT) == 1
    # the simulated saturation level is 0.08 dB above the planned one
    assert result_of(tmp_path, "out/step1.json")["floor_db"] == pytest.approx(-40.0, abs=0.3)


@pytest.mark.parametrize(
    "peaks, verdict",
    [((-20.0, -3.0), "passed"), ((-20.1, -5.0), "failed"), ((-10.0, -2.9), "failed")],
)
def test_the_peak_at_the_receiver(peaks, verdict):
    rows = [{"file": f"{p}", "peak_dbfs": p} for p in peaks]
    assert steps.judge_peak(rows)["verdict"] == verdict


def repeat_rows(power, level=-14.0):
    keep = {"family": "ce", "seed": [1], "level_dbfs": level, "tx_gain_db": 60.0}
    return [keep | {"p_out_db": float(p), "pilot_gain_db": 0.0} for p in power]


def test_repeatability_needs_ten_captures_of_one_signal():
    # range and standard deviation of the ten values: 0.03 / 0.01, 0.09 / 0.03 and 0.18 / 0.06
    ramp = np.arange(10) / 9.0
    for spread, verdict in ((0.03, "passed"), (0.09, "undetermined"), (0.18, "failed")):
        got = steps.judge_repeatability(repeat_rows(spread * ramp))
        assert got["verdict"] == verdict
        assert got["groups"][0]["range_db"] == pytest.approx(spread)
    assert steps.judge_repeatability(repeat_rows(ramp[:9]))["verdict"] == "no verdict"
    mixed = repeat_rows(ramp[:5]) + repeat_rows(ramp[5:], level=-15.0)
    assert steps.judge_repeatability(mixed)["verdict"] == "no verdict"
    two = repeat_rows(0.03 * ramp) + repeat_rows(0.18 * ramp, level=-15.0)
    assert steps.judge_repeatability(two)["verdict"] == "failed"


def share_rows(points, share=-38.0):
    return [
        {"family": "ce", "tx_gain_db": g, "level_dbfs": x, "unexplained_db": share, "sdr_db": 38.0}
        for g, x in points
    ]


def test_an_incomplete_table_is_not_handed_on():
    grid = [(float(g), float(x)) for g in GAINS for x in steps.TABLE_LEVELS_DBFS]

    def result(points, gain=57.0):
        return {"tx_gain_db": gain, "table": steps.share_table(share_rows(points))}

    assert len(steps.radio_json(result(grid))["rows"]) == 42
    assert steps.radio_json(result(grid, None)) is None
    hole = result([p for p in grid if p != (54.0, -13.0)])
    assert steps.radio_json(hole) is None
    assert hole["table"]["incomplete_gains"] == [{"tx_gain_db": 54.0, "levels_dbfs": [-13.0]}]
    assert any("54,00 dB kazançta eksik: −13,0 dB" in x for x in steps.table_gaps(hole))
    assert steps.radio_json(result([p for p in grid if p[0] != 50.0])) is None
    # six complete gains, but one step of 4 dB between them
    assert steps.radio_json(result([(48.0 if g == 50.0 else g, x) for g, x in grid])) is None
    assert steps.radio_json(result([])) is None


def test_a_repeated_capture_outside_the_table_becomes_a_row():
    """What ``predict`` asks for when the chosen setting lies outside the table."""
    grid = [(float(g), float(x)) for g in GAINS for x in steps.TABLE_LEVELS_DBFS]
    rows = share_rows(grid)
    asked = 61.25, -14.37
    before = steps.radio_json({"tx_gain_db": asked[0], "table": steps.share_table(rows)})
    assert tool.radio_share(before, asked[1]) is None
    rows += share_rows([asked], -35.0)
    after = steps.radio_json({"tx_gain_db": asked[0], "table": steps.share_table(rows)})
    assert tool.radio_share(after, asked[1]) == pytest.approx(-35.0)
    # two captures of one setting: one row, the mean of the shares as powers
    twice = steps.share_table(share_rows([asked], -30.0) + share_rows([asked], -40.0))["rows"]
    assert [r["captures"] for r in twice] == [2]
    assert twice[0]["unexplained_db"] == pytest.approx(10 * np.log10((1e-3 + 1e-4) / 2))


# ---- Step 3: criterion and pooled curve


def test_the_criterion_on_s():
    """Both readings of "within 5 %": band around all values, and distance from the mean."""
    s = np.linspace(-0.5, 0.5, 8)
    for band, verdict in ((0.049, "passed"), (0.06, "undetermined"), (0.099, "undetermined")):
        assert steps.judge_s(2.0 * (1.0 + band * s))["verdict"] == verdict
    assert steps.judge_s(2.0 * (1.0 + 0.11 * s))["verdict"] == "failed"
    # one value off by 5.5 % and by 7 % of the others
    assert steps.judge_s([2.0] * 7 + [2.0 * 1.055])["verdict"] == "undetermined"
    assert steps.judge_s([2.0] * 7 + [2.0 * 1.07])["verdict"] == "failed"


def test_signals_that_do_not_agree_fail_the_step(tmp_path, capsys):
    """Half of the signals played through a softer amplifier."""
    curve_folder(tmp_path / "in", amplifier(), SHORT, range(4))
    curve_folder(tmp_path / "in", amplifier(amp=pa.Rapp(1.6)), SHORT, range(4, 8))
    assert command("curve", tmp_path / "in", tmp_path / "out", symbols=SHORT) == 1
    result = result_of(tmp_path, "out/step3.json")
    assert result["s"]["verdict"] == "failed" and result["s"]["largest"] > 0.05
    assert min(r["difference_db"] for r in result["signals"]) > 0.1
    assert "within 5 %: failed" in capsys.readouterr().out
    assert "Sonuç: **kaldı**" in (tmp_path / "out" / "STEP3.md").read_text(encoding="utf-8")


def test_an_amplifier_that_is_no_rapp_law_is_marked(tmp_path):
    """The fit is refused (Section 10 of the plan); the curve is written all the same."""
    chain = amplifier(amp=dry.Expanding(3.0, 2.0, 0.5))
    curve_folder(tmp_path / "in", chain, SHORT)
    command("curve", tmp_path / "in", tmp_path / "out", symbols=SHORT)
    assert not result_of(tmp_path, "out/step3.json")["pooled"]["adequate"]
    assert (tmp_path / "out" / "STEP3.md").read_text(encoding="utf-8").count("(uymadı)") == 9
    with np.load(tmp_path / "out" / "curve.npz") as c:
        assert tool.model_of_curve((c["r"], c["gain"], c["count"]))["used"] == "curve"


def test_a_bin_of_the_pooled_curve_is_the_gain_over_all_samples():
    rng = np.random.default_rng(3)
    x = [rng.standard_normal(4000) + 1j * rng.standard_normal(4000) for _ in range(3)]
    gains = 1.0, 1.1, 0.9j
    r, gain, count = steps.pool([(v, g * v) for v, g in zip(x, gains, strict=True)])
    everything = np.concatenate(x)
    out = np.concatenate([g * v for v, g in zip(x, gains, strict=True)])
    edges = np.linspace(0.0, np.abs(everything).max(), steps.CURVE_BINS + 1)
    for i in (5, 20, 40):
        b = int(np.searchsorted(edges, r[i])) - 1
        inside = (np.abs(everything) >= edges[b]) & (np.abs(everything) < edges[b + 1])
        assert count[i] == inside.sum()
        ls = np.linalg.lstsq(everything[inside, None], out[inside], rcond=None)[0][0]
        assert gain[i] == pytest.approx(ls)


class Truth:
    """The simulated chain without noise, in units of the gain that its pilot sees."""

    def __init__(self, chain):
        self.chain, self.pilot = chain, 1.0
        x = (
            10.0 ** (tool.SETTINGS["pilot_dbfs"] / 20.0)
            * bench.probe_wave("ce", 256, np.random.default_rng(1)).x
        )
        self.pilot = np.vdot(x, self.nonlinearity(x)) / np.vdot(x, x)

    def nonlinearity(self, x):
        c = self.chain
        x = x / np.sqrt(1.0 + 2.0 * c.tx_c3 * np.abs(x) ** 2)
        return c.nonlinearity(x / c.x_sat) * c.x_sat / self.pilot


@pytest.mark.parametrize(
    "kw", [dict(amp=pa.Rapp(1.2), am_pm_deg=10.0), dict(amp=pa.Rapp(2.0)), dict(amp=pa.Rapp(5.0))]
)
def test_the_pooled_curve_is_closer_to_the_amplifier_than_a_single_one(tmp_path, kw):
    chain = amplifier(**kw)
    truth = Truth(chain)
    curve_folder(tmp_path / "in", chain, steps.CURVE_SYMBOLS)
    assert command("curve", tmp_path / "in", tmp_path / "out") == 0
    with np.load(tmp_path / "out" / "curve.npz") as c:
        pooled = c["r"], c["gain"], c["count"]
    singles = []
    settings = tool.SETTINGS | {"n_symbols": steps.CURVE_SYMBOLS}
    for path in sorted((tmp_path / "in").glob("*.npz")):
        with np.load(path) as c:
            fr = bench.sweep_frame(
                tool.signal(settings, "gaussian", c["seed"]), CURVE_LEVEL, settings["pilot_dbfs"]
            )
            singles.append(bench.frame_curve(c["capture"], fr, full_scale=1.0))

    def errors(curve):  # rms over the bins above the pilot level: dB, degrees
        r, gain, _ = curve
        on = r >= 0.1 * dry.X_SAT
        ratio = gain[on] / (truth.nonlinearity(r[on] + 0j) / r[on])
        parts = 20.0 * np.log10(np.abs(ratio)), np.rad2deg(np.angle(ratio))
        return [float(np.sqrt(np.mean(v**2))) for v in parts]

    def power_error(curve, wave):  # permitted output power at 24 dB, dB
        limit = tool.SETTINGS["limit_db"]
        got, true = (
            bench.predict(c, wave, limit, -30.0, -10.0)["p_out_db"]
            for c in (bench.table_chain(*curve), truth)
        )
        return got - true

    one, eight = np.array([errors(c) for c in singles]), errors(pooled)
    typical = np.sqrt(np.mean(one**2, axis=0))
    assert np.all(eight < 0.75 * typical)  # better than a single signal in both
    assert eight[0] < 0.02 and eight[1] < 0.2
    # it reaches larger amplitudes than any of the eight
    assert pooled[0][-1] > max(c[0][-1] for c in singles)
    wave = tool.signal(tool.SETTINGS | {"n_symbols": SHORT}, "ce", [61, 0])
    single = np.sqrt(np.mean([power_error(c, wave) ** 2 for c in singles]))
    assert abs(power_error(pooled, wave)) <= max(single, 0.01)


# ---- thresholds


def test_thresholds_are_those_of_the_plan():
    plan = (ROOT / "docs" / "c3" / "EXPERIMENT_PLAN.md").read_text(encoding="utf-8")
    first = plan[plan.index("### Adım 1.") : plan.index("### Adım 2.")]
    third = plan[plan.index("### Adım 3.") : plan.index("### Adım 4.")]

    def row(start):
        return next(x for x in first.splitlines() if x.startswith(f"| {start}")).split("|")[2]

    assert steps.RADIO_ACLR_DB == {24.0: 34.0, 30.0: 40.0}
    assert "24 dB sınırı için | en az 34 dB" in first
    assert "en az 40 dB; tutmazsa 30 dB satırları betimleyici olur" in row("Aynısı, 30 dB")
    assert "en az 0,995" in row("Süreklilik") and "en çok yarım örnek" in row("Süreklilik")
    assert (bench.MIN_CONTINUITY, bench.MAX_DRIFT) == (0.995, 0.5)
    assert "3–20 dB altında" in row("Alıcıdaki tepe") and steps.PEAK_DBFS == (-20.0, -3.0)
    assert "< 0,05 dB" in row("Tekrarlanabilirlik") and steps.MAX_POWER_SPREAD_DB == 0.05
    assert "| Tekrarlanabilirlik: aynı kayıt 10 kez" in first and steps.N_REPEAT == 10
    assert "6 verici kazancı × 7 sayısal seviye" in first and steps.TABLE_GAINS == 6
    assert "aşağı 2 dB adımla 6 değer" in plan and steps.TABLE_GAIN_STEP_DB == 2.0
    assert "17 ile 11 dB" in plan and steps.TABLE_LEVELS_DBFS.tolist() == list(range(-17, -10))
    assert "8192 sembol, 4 tekrar, 8 ayrı sinyal" in third
    planned = steps.CURVE_SYMBOLS, steps.CURVE_FRAMES, steps.CURVE_SIGNALS
    assert planned == (8192, 4, 8)
    assert "s değerleri %5 içinde tutarlı" in third and steps.MAX_S_SPREAD == 0.05
    assert "doyumun 1 dB üstünde" in third and steps.CURVE_DRIVE_DB == 1.0
