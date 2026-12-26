"""Echo part of the bench measurement (E6): records, levels, numerical echo, criteria, script.

The numbers in the names of the sections are those of the eight test ideas in
docs/c3/EXPERIMENT_PLAN.md, Appendix C.
"""

import copy
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from satisac import bench, detect, pa, waveform
from satisac.array import UPA
from satisac.link import db, undb
from satisac.post import detection, echo
from satisac.scenario import Scenario

ROOT = Path(__file__).resolve().parents[1]
SPS, ROLLOFF = 8, 0.25
N = 1024  # symbols of a probe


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


def probe(kind="gaussian", seed=1, clip_db=None):
    return bench.probe_wave(kind, N, np.random.default_rng(seed), clip_db=clip_db)


def compressed(wave, drive_db=1.0):
    """Output of a memoryless amplifier and the references of a receiver, model included."""
    x = 10.0 ** (drive_db / 20.0) * wave.x
    chain = bench.Chain(pa.Rapp(2.0), am_pm_deg=10.0)
    near = bench.Chain(pa.Rapp(1.7), am_pm_deg=5.0)
    return chain.nonlinearity(x), {"ideal": x, "model": near.nonlinearity(x)}


def cell(gamma=(13.0, 11.0, 6.0), eta=-0.1, share=-20.0, records=4, spread=0.0):
    """Table entry of one family and reference; the records scatter by ``spread`` around it."""
    e = spread * np.linspace(-1.0, 1.0, records)
    return {
        "gamma_db": [[g + d for g in gamma] for d in e],
        "eta_db": [eta + d for d in e],
        "unexplained_db": [share] * records,
    }


def tables():
    """A prediction with plausible numbers and a measurement equal to it."""
    refs = {
        "ideal": cell(),
        "data": cell(),
        "model": cell((13.1, 13.1, 13.1), 0.0, -30.0),
        "recorded": cell((13.1, 13.1, 13.1), 0.0, -40.0),
    }
    table = {f: copy.deepcopy(refs) for f in ("gaussian", "ce", "clip-6")}
    return table, copy.deepcopy(table)


def shift(table, family, reference, quantity, by):
    values = np.asarray(table[family][reference][quantity], dtype=float) + np.asarray(by)
    table[family][reference][quantity] = values.tolist()


def verdicts(result):
    return tuple(result[k]["verdict"] for k in ("E6a", "E6b", "E6c", "chain"))


# ---- 1 to 3: records and levels


def test_a_linear_amplifier_leaves_only_the_matched_value():
    wave = probe()
    q = 0.7 * np.exp(0.4j) * wave.x
    record = echo.chain_record(q, {"ideal": wave.x, "recorded": q}, wave)
    power = np.mean(np.abs(detect.in_channel(q, SPS, ROLLOFF)) ** 2)
    levels = echo.Levels(0.02, (0.0, 15.0, 150.0))
    for values in echo.cell_values(record, levels).values():
        assert values["gamma_db"] == pytest.approx([db(0.02 * N * power)] * 3, abs=1e-9)
        assert values["eta_db"] == pytest.approx(0.0, abs=1e-12)
        assert (values["unexplained_db"], values["critical_db"]) == (-120.0, 120.0)


def test_the_levels_are_anchored_at_the_gaussian_family():
    power = 0.02
    levels = echo.Levels.anchored(power, N)
    assert db(levels.a_e * N * power) == pytest.approx(13.0)
    assert levels.a_d[0] == 0.0
    assert db(np.array(levels.a_d[1:]) * power) == pytest.approx([12.0, 22.0])


def test_the_record_agrees_with_the_split_and_with_the_sensing_record():
    wave = probe()
    q, refs = compressed(wave)
    record = echo.chain_record(q, refs, wave)["directions"][0]
    q_in = detect.in_channel(q, SPS, ROLLOFF)
    assert sum(record["spectrum"]) == pytest.approx(record["i_ch"])
    assert record["i_ch"] == pytest.approx(np.mean(np.abs(q_in) ** 2))
    for name, p in refs.items():
        part = detect.split(q_in, detect.in_channel(p, SPS, ROLLOFF), SPS)
        got = record["references"][name]
        assert got["eta"] == pytest.approx(part.eta, abs=1e-12)
        assert got["xi"] == pytest.approx(part.xi, rel=1e-9)
        assert sum(got["explained"]) == pytest.approx(part.eta * record["i_ch"])
        assert sum(got["unexplained"]) == pytest.approx((1 - part.eta) * record["i_ch"])

    # an array of one element, towards broadside, is the same chain
    amp = pa.Rapp(2.0)
    scn = Scenario(UPA(1, 1), np.zeros((1, 2)), np.ones(1), np.zeros((1, 2)), amp)
    x = wave.x[None, :]
    y = pa.amplify(amp, x)
    taps = waveform.rrc_taps(SPS, wave.span, ROLLOFF)
    stored = detect.sensing_record(scn, x, y, waveform.shape(wave.symbols[None, :], SPS, taps))
    alone = echo.chain_record(y[0], {"R1x": x[0]}, wave)
    assert alone["bin_edges"] == stored["bin_edges"]
    assert alone["n_symbols"] == stored["n_symbols"]
    one, two = alone["directions"][0], stored["directions"][0]
    assert one["spectrum"] == pytest.approx(two["spectrum"])
    for key, value in one["references"]["R1x"].items():
        assert value == pytest.approx(two["references"]["R1x"][key])


def test_power_counts_without_and_not_with_a_strong_direct_path():
    wave = probe()
    q, refs = compressed(wave)
    # 1e6: the residual of the direct path is far above the noise
    levels = echo.Levels(1e-3, (0.0, 1e3, 1e6))
    before = echo.cell_values(echo.chain_record(q, refs, wave), levels)["ideal"]["gamma_db"]
    louder = 10.0 ** (1.0 / 20.0) * q
    after = echo.cell_values(echo.chain_record(louder, refs, wave), levels)["ideal"]["gamma_db"]
    assert after[0] - before[0] == pytest.approx(1.0, abs=2e-3)
    assert after[2] - before[2] == pytest.approx(0.0, abs=2e-3)


# ---- 4: noisy reference


@pytest.mark.parametrize("rho", [3.0, 30.0])
def test_a_noisy_recorded_reference_loses_one_plus_one_over_rho(rho):
    wave = probe("ce")
    q = wave.x
    rng = np.random.default_rng(2)
    values = []
    for _ in range(20):
        noise = (rng.standard_normal(q.size) + 1j * rng.standard_normal(q.size)) / np.sqrt(2)
        noise = detect.in_channel(noise, SPS, ROLLOFF)
        noise *= np.sqrt(np.mean(np.abs(q) ** 2) / rho * SPS / (1 + ROLLOFF))
        record = echo.chain_record(q, {"recorded": q + noise}, wave)
        values.append(record["directions"][0]["references"]["recorded"]["eta"])
    # eta of one block scatters by about sqrt(2 / (rho n)) / (1 + 1 / rho), n = 1280 lines
    assert 1.0 / np.mean(values) == pytest.approx(1.0 + 1.0 / rho, rel=0.01)


# ---- 5: numerical echo


def test_the_numerical_echo_agrees_with_the_formula():
    """Every family and reference, all direct paths and echo levels of the plan. The scatter of a
    ratio Gamma found with M draws is 8.7 / sqrt(2 M Gamma) dB: 0.07 dB at 7 dB with 1600 draws."""
    draws, results = 1600, {}
    for i, (family, (kind, clip)) in enumerate(tool.FAMILIES.items()):
        wave = probe(kind, 3, clip)
        q, refs = compressed(wave, 0.0)
        noise = np.random.default_rng(4).standard_normal((2, q.size))
        refs["recorded"] = q + 0.02 * (noise[0] + 1j * noise[1])
        if clip is not None:
            refs["data"] = probe(kind, 3).x
        power = echo.chain_record(q, refs, wave)["directions"][0]["i_ch"]
        levels = echo.Levels.anchored(power, N)
        rng = np.random.default_rng([5, i])
        results[family] = [echo.trial_against_formula(q, refs, wave, levels, draws, rng)]
    for refs in results.values():
        for name, got in refs[0].items():
            formula, trial = got["formula_db"], got["trial_db"]
            assert formula.shape == (3, 5)
            ok = formula >= echo.E6_TRIAL_MIN_DB
            scatter = 10.0 / np.log(10.0) * np.sqrt(2.0 / (draws * undb(formula)))
            # four standard deviations, and what binned spectra of one short block leave
            assert np.all(np.abs(trial - formula)[ok] <= 4.0 * scatter[ok] + 0.1), name
            # the ratio follows the echo one to one, up to what the echo itself leaves unexplained
            assert np.diff(formula[0]) == pytest.approx([3.0] * 4, abs=0.05)
    check = echo.trial_check(results)
    assert check["passed"] == (abs(check["difference_db"]) <= echo.E6_TRIAL_DB)
    assert {"gaussian", "ce", "clip-6"} >= {check["where"][0]}


def test_an_echo_added_sample_by_sample_gives_the_same_ratio():
    """The receiver written out in time: white noise with the power of one symbol rate per symbol,
    a delayed copy, least-squares cancellation, correlation. 400 draws scatter by 0.1 dB at 9 dB."""
    wave, draws = probe("ce", 3), 400
    q, refs = compressed(wave)
    p = detect.in_channel(refs["ideal"], SPS, ROLLOFF)
    p = p / np.linalg.norm(p)
    power = echo.chain_record(q, refs, wave)["directions"][0]["i_ch"]
    levels = echo.Levels.anchored(power, N)
    rng = np.random.default_rng(10)
    delays, n = echo.echo_delays(wave, draws, rng), q.size
    far = slice(16 * SPS, n - 16 * SPS)
    output, floor = 0.0, 0.0
    for tau in delays:
        noise = (rng.standard_normal(n) + 1j * rng.standard_normal(n)) * np.sqrt(SPS / 2)
        direct = np.sqrt(levels.a_d[2]) * q + noise
        for echo_level in (levels.a_e, 0.0):
            r = detect.in_channel(direct + np.sqrt(echo_level) * np.roll(q, tau), SPS, ROLLOFF)
            r = r - np.vdot(p, r) * p
            if echo_level:
                output += np.vdot(np.roll(p, tau), r) / draws
            else:
                every_delay = np.fft.ifft(np.fft.fft(r) * np.fft.fft(p).conj())
                floor += np.mean(np.abs(every_delay[far]) ** 2) / draws
    ratio = db(np.abs(output) ** 2 / floor)
    record = echo.chain_record(q, refs, wave)
    assert ratio == pytest.approx(echo.cell_values(record, levels)["ideal"]["gamma_db"][2], abs=0.5)
    args = (q, refs, wave, levels.a_e, levels.a_d[2], delays, rng)
    assert ratio == pytest.approx(db(echo.echo_trial(*args)["ideal"]), abs=0.5)


def test_a_carrier_leak_shifts_the_numerical_echo_by_a_known_amount():
    """The leak correlates with the reference equally at every delay: an offset, not scatter."""
    wave, draws = probe("ce", 3), 1600
    q, refs = compressed(wave, 0.0)
    q = q + 0.02 * np.sqrt(np.mean(np.abs(q) ** 2)) * np.exp(1j * np.arange(4)[:, None] * np.pi / 2)
    p = detect._lines(refs["ideal"], SPS, ROLLOFF)
    p = p / np.linalg.norm(p)
    shifts = []
    for leaky in q:
        power = echo.chain_record(leaky, refs, wave)["directions"][0]["i_ch"]
        levels = echo.Levels.anchored(power, N)
        a_e = levels.a_e * undb(-6.0)
        rng = np.random.default_rng(12)
        delays = echo.echo_delays(wave, draws, rng)
        found = echo.echo_trial(leaky, refs, wave, a_e, levels.a_d[2], delays, rng)["ideal"]
        line = detect._lines(leaky, SPS, ROLLOFF)
        left = (line - np.vdot(p, line) * p) * p.conj()
        zero = left[0]  # the first line is the one at zero frequency
        gain = np.sqrt(a_e) * np.vdot(p, line)
        shift = 2 * db(np.abs(1.0 + np.sqrt(levels.a_d[2]) * zero / gain))
        shifts.append((db(found), shift))
    found, shift = np.array(shifts).T
    assert np.ptp(shift) > 0.3
    assert found - found.mean() == pytest.approx(shift - shift.mean(), abs=0.15)


def test_the_numerical_echo_notices_a_wrong_formula():
    wave = probe("ce", 3)
    q, refs = compressed(wave)
    power = echo.chain_record(q, refs, wave)["directions"][0]["i_ch"]
    levels = echo.Levels.anchored(power, N)
    got = echo.trial_against_formula(q, refs, wave, levels, 400, np.random.default_rng(6))
    assert echo.trial_check({"ce": [got]})["cells"] > 0
    for row in got.values():
        row["formula_db"] = row["formula_db"] + 0.6
    assert not echo.trial_check({"ce": [got]})["passed"]


def test_the_software_check_judges_the_mean_over_the_records():
    """One record may miss the formula by far: the carrier leak has another sign in each record."""

    def rows(*misses):
        formula = np.full((3, 5), 10.0)
        return [{"model": {"formula_db": formula, "trial_db": formula + d}} for d in misses]

    check = echo.trial_check({"ce": rows(1.0, -0.9)})
    assert check["passed"] and check["difference_db"] == pytest.approx(0.05)
    assert not echo.trial_check({"ce": rows(1.0, -0.5)})["passed"]
    check = echo.trial_check({"ce": rows(0.0, 0.0), "gaussian": rows(-0.25, -0.17)})
    assert not check["passed"] and check["where"][0] == "gaussian"


def test_echo_delays_keep_their_distance():
    wave = probe()
    delays = echo.echo_delays(wave, 2000, np.random.default_rng(7))
    guard = echo.GUARD_SYMBOLS * SPS
    assert delays.min() >= guard and delays.max() <= wave.x.size - guard
    q, refs = compressed(wave)
    for bad in (guard - 1, wave.x.size - guard + 1, 0):
        with pytest.raises(ValueError, match="too close"):
            echo.echo_trial(q, refs, wave, 1.0, 0.0, np.array([bad]), np.random.default_rng(0))


# ---- 6: two parts of one capture


def test_the_two_parts_of_a_capture_share_no_frame():
    wave = probe()
    fr = bench.sweep_frame(wave, -16.0, -36.0)
    n = fr.buffer.size
    chain = bench.Chain(pa.Rapp(2.0), rx_noise=1e-3)
    capture = chain.run(fr.buffer, np.random.default_rng(8), 5)
    reference, q = echo.split_capture(capture, fr)
    assert reference.shape == q.shape == wave.x.shape
    late, early = capture.copy(), capture.copy()
    late[2 * n :] *= 1.0 + 1e-3 * np.exp(1j * np.arange(3 * n))
    early[: 2 * n] *= 1.0 + 1e-3 * np.exp(1j * np.arange(2 * n))
    assert np.array_equal(echo.split_capture(late, fr)[0], reference)
    assert not np.array_equal(echo.split_capture(late, fr)[1], q)
    assert np.array_equal(echo.split_capture(early, fr)[1], q)
    assert not np.array_equal(echo.split_capture(early, fr)[0], reference)
    # noise of the two parts is independent: their difference has the sum of the two powers
    clean = bench.unframe(bench.Chain(pa.Rapp(2.0)).run(fr.buffer, np.random.default_rng(8), 2), fr)
    n_r, n_q = (np.sum(np.abs(v - clean[0]) ** 2) for v in (reference, q))
    assert np.sum(np.abs(reference - q) ** 2) == pytest.approx(n_r + n_q, rel=0.1)
    with pytest.raises(bench.CaptureError, match="3 frames cannot be split"):
        echo.split_capture(capture[: 4 * n - 1], fr)
    with pytest.raises(bench.CaptureError):
        echo.split_capture(capture, fr, n_reference=1)


# ---- 7: criteria


def test_thresholds_are_those_of_the_plan():
    """docs/c3/EXPERIMENT_PLAN.md, Section 2, E6. They are not changed for a result that misses."""
    got = (echo.E6A_GAMMA_DB, echo.E6A_ETA_DB, echo.E6B_DB, echo.E6C_DB, echo.E6_CHAIN_DB)
    assert got == (0.3, 0.1, 0.5, 0.5, 0.2)
    assert (echo.E6_RADIO_MARGIN_DB, echo.E6_TRIAL_DB, echo.E6_TRIAL_MIN_DB) == (10.0, 0.2, 7.0)
    assert (echo.ECHO_DB, echo.DIRECT_DB, echo.E6_LEAD_DB) == (13.0, (None, 12.0, 22.0), 0.5)
    text = (ROOT / "docs" / "c3" / "EXPERIMENT_PLAN.md").read_text(encoding="utf-8")
    table = text[text.index("| Hüküm | Koşul | Eşiğin dayanağı |") :].split("\n\n")[0]
    for row, limits in (("**E6a**", "0,3 0,1"), ("**E6b**", "0,5"), ("**E6c**", "0,5")):
        line = next(x for x in table.splitlines() if row in x)
        assert all(f"**{v} dB**" in line for v in limits.split())
    assert "**0,2 dB**" in next(x for x in table.splitlines() if "Zincir denetimi" in x)


def test_equal_tables_pass():
    predicted, measured = tables()
    result = echo.echo_verdict(predicted, measured, -40.0)
    assert verdicts(result) == ("passed",) * 4


@pytest.mark.parametrize("sign", [1.0, -1.0])
@pytest.mark.parametrize(
    "reference, quantity, column, limit, part",
    [
        ("model", "gamma_db", 0, 0.3, "E6a"),
        ("recorded", "eta_db", None, 0.1, "E6a"),
        ("ideal", "gamma_db", 1, 0.5, "E6b"),
        ("data", "gamma_db", 2, 0.5, "E6b"),
        ("model", "gamma_db", 2, 0.5, "E6c"),
    ],
)
def test_each_criterion_on_both_sides_of_its_threshold(
    sign, reference, quantity, column, limit, part
):
    for size, expected in ((limit - 0.01, "passed"), (limit + 0.01, "failed")):
        predicted, measured = tables()
        by = sign * size if column is None else sign * size * np.eye(3)[column]
        shift(measured, "clip-6", reference, quantity, by)
        result = echo.echo_verdict(predicted, measured, -45.0)
        assert result[part]["verdict"] == expected
        others = {"E6a", "E6b", "E6c"} - {part}
        assert all(result[k]["verdict"] == "passed" for k in others)
        where = result[part]["eta" if quantity == "eta_db" else "gamma"]
        assert (where["family"], where["reference"]) == ("clip-6", reference)
        assert where["mean_db"] == pytest.approx(-sign * size)


def test_the_statistic_is_the_mean_over_the_records():
    predicted, measured = tables()
    measured["ce"]["ideal"] = cell(spread=2.0)
    result = echo.echo_verdict(predicted, measured, -40.0)
    assert verdicts(result) == ("passed",) * 4
    with pytest.raises(ValueError, match="same families"):
        echo.echo_verdict({k: predicted[k] for k in ("ce", "gaussian")}, measured, -40.0)
    measured["ce"]["ideal"]["gamma_db"][0][1] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        echo.echo_verdict(predicted, measured, -40.0)


def test_chain_check_counts_losses_only():
    for loss, expected in ((0.19, "passed"), (0.21, "failed"), (-0.4, "passed")):
        predicted, measured = tables()
        shift(measured, "ce", "recorded", "gamma_db", (0.0, 0.0, -loss))
        assert echo.echo_verdict(predicted, measured, -40.0)["chain"]["verdict"] == expected
    # a gain in one family does not hide a loss in another
    shift(measured, "gaussian", "recorded", "gamma_db", (0.0, 0.0, -0.3))
    assert echo.echo_verdict(predicted, measured, -40.0)["chain"]["verdict"] == "failed"


def test_without_a_clean_radio_there_is_no_verdict_on_e6b():
    # the constant envelope is predicted at -20 dB, so the radio must reach -30 dB
    for radio, expected in ((-30.01, "passed"), (-29.99, "no verdict"), (None, "no verdict")):
        predicted, measured = tables()
        assert echo.echo_verdict(predicted, measured, radio)["E6b"]["verdict"] == expected
        shift(measured, "ce", "ideal", "gamma_db", (0.0, 1.0, 0.0))
        got = echo.echo_verdict(predicted, measured, radio)["E6b"]["verdict"]
        assert got == ("failed" if expected == "passed" else expected)


def test_e6c_blames_the_amplifier_only_if_radio_and_chain_are_clean():
    def judged(radio, chain_loss=0.0, share=-28.0):
        predicted, measured = tables()
        shift(measured, "ce", "model", "gamma_db", (0.0, 0.0, -2.0))
        measured["ce"]["model"]["unexplained_db"] = [share] * 4
        shift(measured, "ce", "recorded", "gamma_db", (0.0, 0.0, -chain_loss))
        return echo.echo_verdict(predicted, measured, radio)["E6c"]

    assert judged(-40.0)["verdict"] == "failed"
    assert judged(-38.01)["verdict"] == "failed"
    assert judged(-37.99)["verdict"] == "undetermined"
    assert judged(None)["verdict"] == "undetermined"
    assert judged(-40.0, chain_loss=0.3)["verdict"] == "undetermined"
    assert judged(-40.0, share=-30.0 + 1e-6)["radio_needed_db"] == pytest.approx(-40.0)


def test_each_radio_condition_reads_its_own_share():
    """E6b: the share predicted for the constant envelope. E6c: the measured share of the model in
    the family with the largest difference."""
    predicted, measured = tables()
    predicted["ce"]["ideal"]["unexplained_db"] = [-20.0] * 4
    measured["ce"]["ideal"]["unexplained_db"] = [-27.0] * 4
    predicted["gaussian"]["ideal"]["unexplained_db"] = [-14.0] * 4
    result = echo.echo_verdict(predicted, measured, -31.0)["E6b"]
    assert (result["verdict"], result["radio_needed_db"]) == ("passed", pytest.approx(-30.0))

    predicted, measured = tables()
    shift(measured, "gaussian", "model", "gamma_db", (0.0, 0.0, -2.0))
    shift(measured, "ce", "model", "gamma_db", (0.0, 0.0, -1.0))
    for family, share in (("gaussian", -25.0), ("ce", -33.0), ("clip-6", -20.0)):
        measured[family]["model"]["unexplained_db"] = [share] * 4
    for radio, expected in ((-35.1, "failed"), (-34.9, "undetermined")):
        result = echo.echo_verdict(predicted, measured, radio)["E6c"]
        assert (result["verdict"], result["gamma"]["family"]) == (expected, "gaussian")
        assert result["radio_needed_db"] == pytest.approx(-35.0)


@pytest.mark.parametrize(
    "reference, column, failing",
    [
        ("data", 0, "E6a"),
        ("ideal", 0, "E6a"),
        ("model", 1, None),  # 12 dB with the model reference is reported, not judged
        ("recorded", 1, None),
    ],
)
def test_which_cells_a_criterion_covers(reference, column, failing):
    predicted, measured = tables()
    shift(measured, "clip-6", reference, "gamma_db", 2.0 * np.eye(3)[column])
    result = echo.echo_verdict(predicted, measured, -45.0)
    failed = {k for k in ("E6a", "E6b", "E6c") if result[k]["verdict"] != "passed"}
    assert failed == ({failing} if failing else set())


def test_opposite_errors_of_power_and_coherence_do_not_pass():
    predicted, measured = tables()
    for family in measured:
        for name in echo.REFERENCES:
            shift(measured, family, name, "eta_db", -0.15)  # and 0.15 dB more power
    result = echo.echo_verdict(predicted, measured, -40.0)
    assert result["E6a"]["verdict"] == "failed"
    assert result["E6a"]["gamma"]["mean_db"] == pytest.approx(0.0)


def test_a_failed_software_check_withholds_every_verdict():
    predicted, measured = tables()
    result = echo.echo_verdict(predicted, measured, -40.0, {"passed": False})
    assert verdicts(result) == ("no verdict",) * 4
    result = echo.echo_verdict(predicted, measured, -40.0, {"passed": True})
    assert verdicts(result) == ("passed",) * 4


def test_a_lead_needs_half_a_decibel_after_two_standard_errors():
    def lead(by, spread, radio=-40.0, direct=22.0):
        predicted, measured = tables()
        for t in (predicted, measured):
            t["ce"]["ideal"] = cell(tuple(np.array((13.0, 11.0, 6.0)) + by), spread=spread)
        rows = echo.family_leads(measured, echo.echo_verdict(predicted, measured, radio))
        return next(
            r
            for r in rows
            if (r["one"], r["two"], r["reference"], r["direct_db"])
            == ("ce", "gaussian", "ideal", direct)
        )

    assert lead(0.6, 0.0)["may_be_stated"]
    assert lead(-0.6, 0.0)["may_be_stated"]
    assert not lead(0.4, 0.0)["may_be_stated"]
    se = lead(0.6, 0.12)["se_db"]
    assert se == pytest.approx(0.12 * np.std([-1, -1 / 3, 1 / 3, 1], ddof=1) / 2)
    assert 0.6 - 2 * se < 0.5 and not lead(0.6, 0.12)["may_be_stated"]
    assert lead(0.6, 0.0, radio=-20.0)["clear"]
    assert not lead(0.6, 0.0, radio=-20.0)["may_be_stated"]  # E6b has no verdict
    assert lead(0.6, 0.0, radio=-20.0, direct=None)["may_be_stated"]  # E6a covers it


def test_a_lead_needs_the_verdict_that_covers_its_cell():
    _, measured = tables()
    for name in echo.REFERENCES:
        shift(measured, "ce", name, "gamma_db", 2.0)
    parts = ("E6a", "E6b", "E6c", "chain")

    def stated(*not_passed):
        verdict = {k: {"verdict": "failed" if k in not_passed else "passed"} for k in parts}
        rows = echo.family_leads(measured, verdict)
        rows = [r for r in rows if (r["one"], r["two"]) == ("ce", "gaussian")]
        assert all(r["clear"] for r in rows) and len(rows) == 12
        without = {r["reference"] for r in rows if r["direct_db"] is None and r["may_be_stated"]}
        # with a direct path the two levels are treated alike
        with_path = [
            {r["reference"] for r in rows if r["direct_db"] == d and r["may_be_stated"]}
            for d in (12.0, 22.0)
        ]
        assert with_path[0] == with_path[1]
        return without, with_path[0]

    every = set(echo.REFERENCES)
    assert stated() == (every, every)
    assert stated("E6a") == (set(), {"ideal", "data", "model"})
    assert stated("E6b") == (every, {"model", "recorded"})
    assert stated("E6c") == (every, {"ideal", "data", "recorded"})
    assert stated("chain") == (every, {"ideal", "data", "model"})


# ---- 8: from the curve and the captures to the verdicts


SMALL = tool.SETTINGS | {
    "pilot_dbfs": dry.PILOT_DBFS,
    "n_symbols": N,
    "n_records": 2,
    "n_repeat": 0,
}


@pytest.fixture(scope="module")
def radios():
    return run.radio_section(SMALL, 5)


def test_a_memoryless_chain_passes(radios):
    row = run.run_case("s2", radios, SMALL, 5, 0)
    assert verdicts(row["verdicts"]["typical"]) == ("passed",) * 4
    ideal = {f: np.mean(row["predicted"][f]["ideal"]["gamma_db"], axis=0) for f in tool.FAMILIES}
    # without direct path the matched value of the Gaussian family is 13 dB by construction
    assert np.mean(row["predicted"]["gaussian"]["recorded"]["gamma_db"]) == pytest.approx(
        13.0, abs=0.01
    )
    assert ideal["gaussian"][0] < ideal["ce"][0] < ideal["clip-6"][0] + 0.1


def test_an_echo_before_the_amplifier_is_found_and_attributed(radios):
    """The same captures; the verdict depends on whether Step 1 has seen the echo."""
    row = run.run_case("pre0.2", radios, SMALL, 5, 0)
    seen, unseen = row["verdicts"]["echo0.2"], row["verdicts"]["typical"]
    assert verdicts(seen) == ("failed", "no verdict", "undetermined", "passed")
    assert verdicts(unseen) == ("failed", "failed", "failed", "passed")
    # 0.2 of the signal one symbol later explains 4 % less: about -14 dB, less the band edges
    assert seen["radio_alone_db"] == pytest.approx(-15.5, abs=0.5)
    assert unseen["radio_alone_db"] < -38.0


def test_the_radio_alone_is_read_at_the_chosen_setting():
    def row(gain, level, share):
        return {"tx_gain_db": gain, "level_dbfs": level, "unexplained_db": share}

    rows = [row(60.0, -14.0, -36.0), row(60.0, -15.0, -38.0)]
    rows += [row(62.0, -14.0, -30.0), row(62.0, -15.0, -34.0)]

    def share(gain, level, extra=()):
        return tool.radio_share({"tx_gain_db": gain, "rows": rows + list(extra)}, level)

    assert share(60.0, -14.25) == pytest.approx(-36.5)
    # Step 2 sets the gain finely: a gain between two rows lies inside the table
    assert share(61.0, -14.5) == pytest.approx((-37.0 - 32.0) / 2)
    assert share(60.5, -14.25) == pytest.approx(0.75 * -36.5 + 0.25 * -31.0)
    for gain, level in ((60.0, -13.8), (61.0, -15.2), (58.0, -14.5), (62.2, -14.5)):
        assert share(gain, level) is None
        # a capture repeated at this setting counts, also if its level was written down rounded
        repeated = [row(gain, level + 0.04, -35.5)]
        assert share(gain, level, repeated) == pytest.approx(-35.5, abs=0.1)
    assert share(60.0, -13.8, [row(60.0, -13.65, -35.5)]) == pytest.approx(-36 + 0.5 * 0.2 / 0.35)
    assert share(58.0, -14.5, [row(58.0, -14.3, -35.5)]) is None
    assert tool.radio_share({"tx_gain_db": 60.0, "rows": []}, -14.5) is None


def test_radio_alone_refuses_an_overloaded_receiver():
    wave = probe("ce")
    fr = bench.sweep_frame(wave, -14.0, -36.0)
    chain = bench.Chain(run.Linear(), x_sat=1.0, path=1.0)
    capture = chain.run(fr.buffer, np.random.default_rng(0), 5)
    assert tool.radio_alone_db(capture, fr, wave, 1.0) < -100.0
    with pytest.raises(bench.CaptureError, match="overload"):
        tool.radio_alone_db(capture, fr, wave, 0.2)
    # read from frames 3 to 5, as the shares of E6 are
    n = fr.buffer.size
    tone = 1.0 + 1e-3 * np.exp(0.2j * np.arange(capture.size))
    early = np.where(np.arange(capture.size) < 2 * n, tone, 1.0)
    late = np.where(np.arange(capture.size) < 2 * n, 1.0, tone)
    assert tool.radio_alone_db(capture * early, fr, wave, 1.0) < -100.0
    assert tool.radio_alone_db(capture * late, fr, wave, 1.0) > -80.0


@pytest.fixture(scope="module")
def files(tmp_path_factory, radios):
    """Files of a small simulated session: curve, radio table, prediction and captures."""
    root = tmp_path_factory.mktemp("echo")
    chain = bench.Chain(**dry.typical(amp=pa.Rapp(2.0)))
    long = bench.probe_wave("gaussian", 4 * N, np.random.default_rng(9))
    r, gain, count = dry.characterise(chain, long, "test-echo", 4)
    np.savez(root / "curve.npz", r=r, gain=gain, count=count)
    (root / "radio.json").write_text(json.dumps(radios["typical"]["table"]))
    assert tool.main(_predict(root)) == 0
    prediction = json.loads((root / "prediction.json").read_text())
    for folder in ("captures", "repeat"):
        (root / folder).mkdir()
    for (family, i), taken in run.captures_of("s2", prediction, 5).items():
        folder = root / ("captures" if i < 2 else "repeat")
        for j, c in enumerate(taken[2:5]):
            np.savez(folder / f"{family}_{i}_{j}.npz", family=family, record=i, **c)
    return root


def _predict(root, name="prediction.json"):
    out = ["predict", "--curve", str(root / "curve.npz"), "--radio", str(root / "radio.json")]
    out += ["--out", str(root / name), "--records", "2", "--repeat", "1"]
    out += ["--symbols", str(N)]
    return [*out, "--pilot-dbfs", repr(float(dry.PILOT_DBFS))]


def _judge(root, captures=None, out="judged"):
    return ["judge", "--prediction", str(root / "prediction.json"), "--draws", "0"] + [
        *("--captures", str(captures or root / "captures")),
        *("--out", str(root / out)),
    ]


def test_the_prediction_is_written_once(files, capsys):
    before = (files / "prediction.json").read_bytes()
    with pytest.raises(SystemExit):
        tool.main(_predict(files))
    assert "written once" in capsys.readouterr().err
    assert (files / "prediction.json").read_bytes() == before
    got = json.loads(before)
    assert set(got["code"]) == {"commit", "modified", "sources"}
    # two signals of the first run and one of the repetition
    assert len(got["signals"]["ce"]) == 3 and got["settings"]["n_symbols"] == N
    # the clipped family carries the symbols of the Gaussian one
    seeds = {f: [s["seed"] for s in rows] for f, rows in got["signals"].items()}
    assert seeds["clip-6"] == seeds["gaussian"] != seeds["ce"]
    # the radio alone is read at the level of the constant envelope, first run
    level = {f: [s["level_dbfs"] for s in rows] for f, rows in got["signals"].items()}
    assert got["radio_alone"]["level_dbfs"] == pytest.approx(np.mean(level["ce"][:2]), abs=1e-9)
    assert np.mean(level["ce"]) - np.mean(level["gaussian"]) > 1.0
    assert got["radio_alone"]["unexplained_db"] < -38.0


def test_a_repetition_does_not_move_the_levels(files):
    got = json.loads((files / "prediction.json").read_text())
    alone = tool.make_prediction(
        tool.curve_of(got), got["radio_alone"]["table"], got["settings"] | {"n_repeat": 0}
    )
    assert alone["levels"] == got["levels"]
    assert alone["radio_alone"] == got["radio_alone"]
    assert alone["cells"] == tool.first_records(got["cells"], 2)
    assert got["cells"]["ce"]["ideal"]["eta_db"][2] != got["cells"]["ce"]["ideal"]["eta_db"][1]


def test_predict_writes_nothing_without_the_share_of_the_radio(files, tmp_path, capsys):
    table = json.loads((files / "radio.json").read_text())
    (tmp_path / "radio.json").write_text(json.dumps(table | {"tx_gain_db": 7.25}))
    args = _predict(files, "no_radio.json")
    args[args.index("--radio") + 1] = str(tmp_path / "radio.json")
    assert tool.main(args) == 2
    text = capsys.readouterr().out
    level = json.loads((files / "prediction.json").read_text())["radio_alone"]["level_dbfs"]
    assert "7.25 dB" in text and f"{level:.2f} dB" in text and "wrote nothing" in text
    assert not (files / "no_radio.json").exists()
    assert tool.main([*args, "--accept-missing-radio"]) == 0
    got = json.loads((files / "no_radio.json").read_text())
    assert got["radio_alone"]["unexplained_db"] is None


def test_judge_reads_the_files_and_reports(files):
    assert tool.main(_judge(files)) == 0
    result = json.loads((files / "judged" / "echo.json").read_text())
    assert verdicts(result["verdict"]) == ("passed",) * 4
    text = (files / "judged" / "ECHO.md").read_text(encoding="utf-8")
    assert text.count("| geçti |") == 4 and "kaynaklar aynı" in text
    assert "Aile başına 2 kayıt." in text
    # the mean and the standard error over the records stand next to the prediction
    values = np.array(result["cells"]["ce"]["ideal"]["gamma_db"])[:, 2]
    mean, se = values.mean(), abs(values[1] - values[0]) / 2
    row = next(x for x in text.splitlines() if x.startswith("| Sabit zarf | İ |"))
    assert f"/ {tool.number(mean)} ± {tool.number(se)} |" in row


def test_a_result_without_the_software_check_is_provisional(files, capsys):
    """The plan gives no verdict without 400 draws per record."""
    prediction = json.loads((files / "prediction.json").read_text())
    assert tool.main(_judge(files, out="none")) == 0
    assert "provisional" in capsys.readouterr().out
    result = json.loads((files / "none" / "echo.json").read_text())
    assert result["provisional"] and "Geçici sonuç" in tool.report(prediction, result)
    result["provisional"] = False
    assert "Geçici sonuç" not in tool.report(prediction, result)


@pytest.mark.parametrize("limit, expected", [(0.0, "no verdict"), (100.0, "passed")])
def test_judge_hands_the_software_check_to_the_verdicts(files, monkeypatch, limit, expected):
    monkeypatch.setattr(echo, "E6_TRIAL_DB", limit)
    prediction = json.loads((files / "prediction.json").read_text())
    result = tool.judge(prediction, tool.load_captures(files / "captures"), 5)
    assert verdicts(result["verdict"]) == (expected,) * 4
    assert result["verdict"]["trial"]["draws"] == 5 and result["provisional"]
    monkeypatch.setattr(tool, "TRIAL_DRAWS", 5)
    assert not tool.judge(prediction, tool.load_captures(files / "captures"), 5)["provisional"]


def test_judge_takes_the_first_run_or_both(files):
    prediction = json.loads((files / "prediction.json").read_text())
    first = tool.load_captures(files / "captures")
    both = first | tool.load_captures(files / "repeat")
    one, two = tool.judge(prediction, first, 0), tool.judge(prediction, both, 0)
    assert (one["records"], two["records"]) == (2, 3)
    assert tool.first_records(two["cells"], 2) == one["cells"]
    assert verdicts(two["verdict"]) == ("passed",) * 4
    assert "yinelenen süpürme birlikte" in tool.report(prediction, two)
    del both["ce", 2]  # a repetition is complete or not used
    with pytest.raises(tool.Mismatch, match="without a capture"):
        tool.judge(prediction, both, 0)


def test_the_measured_cells_are_those_of_the_two_captures_around_the_limit(files):
    """Everything by hand: two levels, frames 1-2 against 3-5, straight line in dB."""
    prediction = json.loads((files / "prediction.json").read_text())
    captures = tool.load_captures(files / "captures")
    levels = echo.Levels(prediction["levels"]["a_e"], tuple(prediction["levels"]["a_d"]))
    pilot = prediction["settings"]["pilot_dbfs"]
    for family in ("gaussian", "clip-6"):
        got = tool.measure_signal(prediction, family, 0, captures[family, 0], 0)
        level = got["sweep"]["level_db"]
        kind, clip = tool.FAMILIES[family]
        seed = prediction["signals"][family][0]["seed"]
        occupancy = prediction["settings"]["occupancy"]
        wave, plain = (
            bench.probe_wave(kind, N, np.random.default_rng(seed), clip_db=c, occupancy=occupancy)
            for c in (clip, None)
        )
        at, rows = [], []
        for c in sorted(captures[family, 0], key=lambda c: float(c["level_dbfs"])):
            if abs(float(c["level_dbfs"]) - level) < 0.5:
                fr = bench.sweep_frame(wave, float(c["level_dbfs"]), pilot)
                reference, q = echo.split_capture(c["capture"], fr)
                refs = {"ideal": wave.x, "data": plain.x, "recorded": reference}
                rows.append(echo.cell_values(echo.chain_record(q, refs, wave), levels))
                at.append(float(c["level_dbfs"]))
        assert len(at) == 2 and at[0] < level < at[1]
        t = (level - at[0]) / (at[1] - at[0])
        for name in rows[0]:
            for quantity in ("gamma_db", "eta_db", "unexplained_db"):
                one, two = (np.array(r[name][quantity]) for r in rows)
                expected = (1.0 - t) * one + t * two
                assert got["cells"][name][quantity] == pytest.approx(expected, abs=1e-9)
        # the recorded reference has its own noise; the data alone do not know the clipping
        assert -60.0 < got["cells"]["recorded"]["unexplained_db"] < -30.0
        lost = got["cells"]["ideal"]["gamma_db"][2] - got["cells"]["data"]["gamma_db"][2]
        assert lost > 10.0 if clip is not None else lost == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("change", ["seed", "signal", "level", "missing", "generator"])
def test_judge_stops_when_the_captures_are_not_those_of_the_prediction(
    files, tmp_path, capsys, change
):
    prediction = json.loads((files / "prediction.json").read_text())
    captures = tool.load_captures(files / "captures")
    first = [dict(c) for c in captures["ce", 0]]
    if change == "seed":
        first[0]["seed"] = np.array(prediction["signals"]["ce"][1]["seed"])
    elif change == "signal":  # right label, other signal
        first[0]["buffer"] = captures["ce", 1][0]["buffer"]
    elif change == "level":
        first[0]["level_dbfs"] = first[0]["level_dbfs"] + 0.1
    elif change == "generator":  # the seed gives another signal than when it was predicted
        prediction["signals"]["ce"][0]["fingerprint"][2] += 1e-3
    captures["ce", 0] = first
    if change == "missing":
        del captures["ce", 0]
    with pytest.raises(tool.Mismatch):
        tool.judge(prediction, captures, 0)
    if change == "missing":  # at the command line: stops, writes nothing
        assert tool.main(_judge(files, tmp_path, "stopped")) == 2
        assert "stopped" in capsys.readouterr().out
        assert not (files / "stopped").exists()


def test_the_played_frame_may_be_stored_as_the_converter_rounds_it(files):
    settings = json.loads((files / "prediction.json").read_text())["settings"]
    for family, level in (("gaussian", -18.5), ("ce", -14.4), ("clip-6", -14.2)):
        wave = tool.signal(settings, family, [1, 2, 3])
        played = bench.sweep_frame(wave, level, settings["pilot_dbfs"])
        for bits in (12, 16):
            c = {"level_dbfs": level, "buffer": bench._quantise(played.buffer, bits)}
            assert np.array_equal(tool._frame(settings, wave, c).buffer, played.buffer)
        louder = bench.sweep_frame(wave, level + 0.1, settings["pilot_dbfs"]).buffer
        with pytest.raises(tool.Mismatch):
            tool._frame(settings, wave, {"level_dbfs": level, "buffer": louder})


def test_an_overloaded_receiver_stops_the_judgement(files):
    prediction = json.loads((files / "prediction.json").read_text())
    captures = tool.load_captures(files / "captures")
    captures["ce", 1] = [dict(c) for c in captures["ce", 1]]
    peak = bench.check_overload(captures["ce", 1][0]["capture"])["peak_dbfs"]
    captures["ce", 1][0]["full_scale"] = 10.0 ** ((peak - 0.5) / 20.0)
    with pytest.raises(bench.CaptureError, match="overload"):
        tool.judge(prediction, captures, 0)


def test_samples_that_are_no_numbers_and_a_noise_capture_with_signal_stop_the_judgement(files):
    prediction = json.loads((files / "prediction.json").read_text())
    taken = [dict(c) for c in tool.load_captures(files / "captures")["ce", 1]]

    def judged(**changed):
        return tool.measure_signal(prediction, "ce", 1, [taken[0] | changed, *taken[1:]], 0)

    assert judged()["cells"]
    for name in ("capture", "noise"):
        damaged = taken[0][name].copy()
        damaged[100] = np.nan
        with pytest.raises(bench.CaptureError, match=f"the {name} holds samples that are not"):
            judged(**{name: damaged})
    with pytest.raises(bench.CaptureError, match="the transmitter was on"):
        judged(noise=taken[0]["capture"])
    settings = prediction["settings"]
    wave = tool.signal(settings, "ce", taken[0]["seed"])
    damaged = taken[0]["capture"].copy()
    damaged[-5] = np.inf
    with pytest.raises(bench.CaptureError, match="not finite"):
        tool.radio_alone_db(damaged, tool._frame(settings, wave, taken[0]), wave, 1.0)


def test_the_two_captures_around_the_limit_must_be_neighbours(files):
    prediction = json.loads((files / "prediction.json").read_text())
    taken = tool.load_captures(files / "captures")["ce", 0]
    taken = sorted(taken, key=lambda c: float(c["level_dbfs"]))
    with pytest.raises(ValueError, match="1.00 dB apart"):
        tool.measure_signal(prediction, "ce", 0, [taken[0], taken[2]], 0)


def test_a_capture_file_with_a_missing_field_is_named(files, tmp_path, capsys):
    source = next((files / "captures").glob("ce_0_*.npz"))
    with np.load(source) as c:
        np.savez(tmp_path / "damaged.npz", **{k: c[k] for k in c.files if k != "full_scale"})
    assert tool.main(_judge(files, tmp_path, "damaged")) == 2
    assert "stopped: damaged.npz: no field full_scale" in capsys.readouterr().out


def test_captures_that_do_not_enclose_the_limit_are_refused(files):
    prediction = json.loads((files / "prediction.json").read_text())
    captures = tool.load_captures(files / "captures")
    low = sorted(captures["ce", 0], key=lambda c: float(c["level_dbfs"]))[:2]
    with pytest.raises(ValueError, match="do not enclose"):
        tool.measure_signal(prediction, "ce", 0, low, 0)


def test_a_curve_that_is_no_rapp_law_is_used_as_it_is():
    r = np.linspace(0.005, 0.6, 60)
    gain = dry.Expanding(3.0, 2.0, 0.15).complex_gain((r / 0.16) ** 2)
    curve = r, gain.astype(complex), np.full(60, 500)
    model = tool.model_of_curve(curve)
    assert model["used"] == "curve"
    x = 0.1 * probe().x
    expected = bench.table_chain(*curve).nonlinearity(x)
    assert tool.amplify(model, curve, x) == pytest.approx(expected)


# ---- the generated report


def test_the_stored_dry_run_gives_the_verdicts_of_the_plan():
    folder = ROOT / "results" / "c3" / "echo"
    data = json.loads((folder / "echo_dryrun.json").read_text(encoding="utf-8"))
    assert not data["quick"] and list(data["cases"]) == list(run.CASES)
    text, failures = run.report(data)
    assert failures == []
    assert text == (folder / "ECHO_DRYRUN.md").read_text(encoding="utf-8")
    trial = data["cases"]["s2"]["verdicts"]["typical"]["trial"]
    assert trial["passed"] and trial["draws"] == tool.TRIAL_DRAWS
    changed = copy.deepcopy(data)
    changed["cases"]["s2"]["verdicts"]["typical"]["E6a"]["verdict"] = "failed"
    assert len(run.report(changed)[1]) == 1


def test_detection_ratio_is_the_one_of_the_detection_module():
    """The levels refer to a symbol rate of one: the block of n symbols lasts n seconds."""
    wave = probe()
    q, refs = compressed(wave)
    record = echo.chain_record(q, refs, wave)
    levels = echo.Levels.anchored(record["directions"][0]["i_ch"], N)
    got = echo.cell_values(record, levels)["model"]["gamma_db"]
    rate = 2.5e6
    for a_d, value in zip(levels.a_d, got, strict=True):
        terms = detection.LinkTerms(levels.a_e * rate, a_d, 0.0, rate)
        assert value == pytest.approx(
            db(detection.gamma(record, 0, "model", "model", terms, N / rate))
        )
