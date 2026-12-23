"""The stored part of the detection model: filter, split, references and the sensing record.

The step numbers are those of the verification ladder in docs/c3/DETECTION_MODEL.md, Section 8.
Simulated values are compared with closed forms within ``SIGMAS`` standard errors; the standard
error is taken from the scatter over independent batches of the same run.
"""

import dataclasses
import json

import numpy as np
import pytest

from satisac import bench, detect, pa, study, symbols, waveform
from satisac.array import UPA
from satisac.designs.constant_envelope import drive_for_amplitude, solve_blocks
from satisac.designs.firstorder import solve_first_order
from satisac.evaluate import evaluate
from satisac.scenario import Scenario

SPS, SPAN, ROLLOFF = 8, 12, 0.25
TAPS = waveform.rrc_taps(SPS, SPAN, ROLLOFF)
SIGMAS = 5.0  # with some twenty batches (Student's t) a chance failure is rarer than 1 in 10^4
NAMES = ["R1u", "R1s", "R1x", "R2", "R2a_0.0dB", "R2a_0.5dB", "R2a_1.0dB"]


def _scenario(amp=None, n_sense=2):
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = np.array([[0.0, 0.0], [1.3 * bw, 0.0]])
    targets = np.array([[0.5 * bw, -bw], [-bw, 0.4 * bw]])
    amp = pa.Rapp(2.0) if amp is None else amp
    return Scenario(arr, users, np.full(2, 100.0 / arr.n**2), targets, amp, n_sense)


def _streams(n, length, seed):
    return symbols.draw("gaussian", (n, length), np.random.default_rng(seed))


def _precoder(scn, power=0.5, seed=5):
    """A precoder that spreads its power over all streams, unlike an optimised one."""
    w = _streams(scn.n, scn.n_streams, seed)
    return w * np.sqrt(power / np.sum(np.abs(w) ** 2, axis=1, keepdims=True))


def _agrees(batches, expected):
    """Mean of the batches (first axis) within SIGMAS standard errors of the expected value."""
    batches = np.asarray(batches)
    error = np.std(batches, axis=0, ddof=1) / np.sqrt(len(batches))
    return np.all(np.abs(np.mean(batches, axis=0) - expected) <= SIGMAS * error)


# ---- filter and split


def test_the_channel_filter_is_that_of_the_clipping_baseline():
    x = _streams(3, 1024, 0)  # white over the whole sampled band
    got = detect.in_channel(x, SPS, ROLLOFF)
    # one round of clipping and filtering that clips nothing (level 60 dB above the mean)
    np.testing.assert_allclose(got, waveform.clip_and_filter(x, SPS, ROLLOFF, 60.0, 1), atol=1e-12)
    np.testing.assert_allclose(detect.in_channel(got, SPS, ROLLOFF), got, atol=1e-12)
    # a tone on the band edge (0.625 symbol rates) passes, the next spectral line does not
    t = np.arange(1024) / SPS
    for f, passes in ((0.625, 1.0), (0.625 + SPS / 1024, 0.0)):
        for sign in (1, -1):
            tone = np.exp(2j * np.pi * sign * f * t)
            np.testing.assert_allclose(
                detect.in_channel(tone, SPS, ROLLOFF), passes * tone, atol=1e-10
            )


def test_split_is_the_orthogonal_projection():
    q, p = _streams(2, 512, 1)
    q = q + (0.4 - 0.7j) * p
    part = detect.split(q, p, SPS)
    e = q - part.kappa * p
    assert abs(np.vdot(p, e)) < 1e-12 * np.linalg.norm(p) * np.linalg.norm(q)
    coherence = abs(np.vdot(p, q)) ** 2 / (np.vdot(p, p).real * np.vdot(q, q).real)
    assert part.eta == pytest.approx(coherence, rel=1e-12)
    # neither value depends on the level or the phase of the reference
    other = detect.split(q, (3.0 - 2.0j) * p, SPS)
    assert (other.eta, other.xi) == pytest.approx((part.eta, part.xi), rel=1e-12)
    # xi from its meaning in the time domain: mean correlator output over all circular delays
    lags = [abs(np.vdot(np.roll(p, m), e)) ** 2 for m in range(p.size)]
    mean = np.mean(lags) / (np.vdot(p, p).real * np.vdot(e, e).real)
    assert part.xi == pytest.approx(mean * p.size / SPS, rel=1e-10)
    perfect = detect.split(2j * p, p, SPS)
    assert perfect.eta == pytest.approx(1.0, abs=1e-14) and perfect.xi == 0.0
    with pytest.raises(ValueError):
        detect.split(q, np.zeros_like(q), SPS)


@pytest.mark.parametrize("width", [1.0, 1.25, 0.5])
def test_overlap_of_flat_spectra(width):
    """Both spectra flat over ``width`` symbol rates: xi = 1 / width; no common band: xi = 0."""
    length = 256
    lines = np.zeros(length * SPS, dtype=complex)
    n = int(width * length)
    band = np.arange(-n // 2, n // 2)
    lines[band] = np.exp(2j * np.pi * np.random.default_rng(2).random(n))
    signs = np.zeros(length * SPS)
    signs[band] = np.where(band % 2 == 0, 1.0, -1.0)  # orthogonal to p, the same flat spectrum
    p, e = np.fft.ifft(lines), np.fft.ifft(0.3 * lines * signs)
    part = detect.split(p + e, p, SPS)
    assert part.xi == pytest.approx(1.0 / width, rel=1e-9)
    assert part.eta == pytest.approx(1.0 / 1.09, rel=1e-12)
    apart = np.fft.ifft(np.roll(lines, 2 * n))
    assert detect.split(p + apart, p, SPS).xi == pytest.approx(0.0, abs=1e-12)


def test_overlap_of_two_pulse_shaped_streams():
    """Independent streams with the same pulse: xi is the integral of the squared raised cosine.

    ``1 - rolloff / 4`` in units of the symbol rate.
    """
    xi = []
    for seed in range(20):
        p, e = waveform.shape(_streams(2, 1024, [3, seed]), SPS, TAPS)
        xi.append(detect.split(p + e, p, SPS).xi)
    assert _agrees(xi, 1.0 - ROLLOFF / 4)


# ---- steps 3 to 5: one element, Gaussian signal, one sample per symbol


def _simulated_eta(amp, power, batches=20, length=20_000):
    out = []
    for seed in range(batches):
        x = np.sqrt(power) * _streams(1, length, [4, seed])[0]
        out.append(detect.split(pa.amplify(amp, x), x, 1).eta)
    return out


@pytest.mark.parametrize("power", [0.3, 0.8, 5.0])
def test_one_element_coherence_is_the_bussgang_value(power):
    """Step 3."""
    amp = pa.Rapp(2.0)
    expected = abs(pa.bussgang_gain(amp, power)) ** 2 * power / pa.output_power(amp, power)
    assert _agrees(_simulated_eta(amp, power), expected)


def test_hard_limiter_coherence_is_a_quarter_of_pi():
    """Step 4, by closed form (the quadrature of satisac.pa is inaccurate at the kink).

    A hard limiter keeps the phase only: eta = (E|x|)^2 / E|x|^2 = pi / 4. The soft limiter
    ``min(|x|, 1)`` driven 80 dB above its saturation is one: it leaves an envelope below one with
    a probability of 1e-8, once in 250 expected runs of this test.
    """
    assert _agrees(_simulated_eta(pa.SoftLimiter(), 1e8), np.pi / 4)


def test_third_order_polynomial_coherence():
    """Step 5: gain b1 + 2 b3 p and distortion power 2 |b3|^2 p^3."""
    amp, p = pa.Polynomial3(1.0, -0.12 + 0.05j), 0.9
    linear = abs(amp.b1 + 2 * amp.b3 * p) ** 2 * p
    distortion = 2 * abs(amp.b3) ** 2 * p**3
    assert _agrees(_simulated_eta(amp, p), linear / (linear + distortion))


# ---- step 6: the array at one sample per symbol


def test_symbol_rate_array_against_the_stored_illumination():
    """Coherence with all streams = linear over total illumination, for D2, D3 and a mixed one."""
    scn = _scenario()
    ideal = solve_first_order(scn, 2.0, "per_element", p_elem=0.5).w
    aware = solve_first_order(scn, 2.0, "amplifier", w0=ideal, p_drive_max=0.7).w
    for w in (ideal, aware, _precoder(scn)):
        ev = evaluate(scn, w)
        got = {"R1s": [], "R1u": [], "illum": []}
        for seed in range(20):
            s = _streams(w.shape[1], 5000, [6, seed])
            x = w @ s
            f = scn.a_target.conj() @ pa.amplify(scn.amp, x)
            rec = detect.sensing_record(scn, x, f, s[: scn.k], s, sps=1, rolloff=0.0)
            for name in ("R1u", "R1s"):
                got[name].append([d["references"][name]["eta"] for d in rec["directions"]])
            got["illum"].append([d["i_ch"] for d in rec["directions"]])
        beams = np.abs(scn.a_target.conj() @ (ev.b[:, None] * w)) ** 2  # (T, streams)
        assert _agrees(got["illum"], ev.illum_total)
        assert _agrees(got["R1s"], ev.illum_linear / ev.illum_total)
        assert _agrees(got["R1u"], beams[:, : scn.k].sum(axis=1) / ev.illum_total)


# ---- the record


def _record(scn, w, length=512, seed=7, **kwargs):
    s = _streams(w.shape[1], length, seed)
    wf = waveform.evaluate_block(scn, w @ s, s[: scn.k], streams=s, sensing=True, **kwargs)
    return wf, wf.sensing


def test_linear_amplifier_leaves_nothing_unexplained():
    """Step 1: eta = 1 for R1s, R1x and R2; R1u misses what the sensing streams carry."""
    scn = _scenario(pa.Linear())
    w = _precoder(scn)
    _, rec = _record(scn, w)
    for d in rec["directions"]:
        for name in ("R1s", "R1x", "R2"):
            ref = d["references"][name]
            assert ref["eta"] == pytest.approx(1.0, abs=1e-12) and ref["xi"] == 0.0
            assert sum(ref["unexplained"]) < 1e-12 * d["i_ch"]
        assert d["references"]["R1u"]["eta"] < 1.0 - 1e-3  # random precoder, 2 sensing streams
    # without sensing streams the user symbols are all there is to know
    alone = dataclasses.replace(scn, n_sense=0)
    _, rec = _record(alone, w[:, : scn.k])
    for d in rec["directions"]:
        assert d["references"]["R1u"]["eta"] == pytest.approx(1.0, abs=1e-12)


def test_record_format_and_power_bookkeeping():
    scn = _scenario()
    wf, rec = _record(scn, _precoder(scn, 0.8))
    assert json.loads(json.dumps(rec)) == rec
    assert set(rec) == {"bin_edges", "n_symbols", "alternative_smoothness", "directions"}
    edges = np.array(rec["bin_edges"])
    np.testing.assert_allclose(edges, np.linspace(-0.625, 0.625, detect.N_BINS + 1), atol=1e-15)
    assert rec["n_symbols"] == 512 and rec["alternative_smoothness"] == 3.0
    assert [d["illum_total"] for d in rec["directions"]] == wf.illum_total.tolist()
    for d in rec["directions"]:
        assert set(d) == {"illum_total", "i_ch", "spectrum", "references"}
        assert d["i_ch"] < d["illum_total"]  # step 13; the distortion also falls outside
        assert sum(d["spectrum"]) == pytest.approx(d["i_ch"], rel=1e-12)
        assert list(d["references"]) == NAMES
        for ref in d["references"].values():
            assert len(ref["explained"]) == len(ref["unexplained"]) == detect.N_BINS
            assert min(ref["explained"] + ref["unexplained"]) >= 0.0
            assert sum(ref["explained"]) == pytest.approx(ref["eta"] * d["i_ch"], rel=1e-9)
            rest = (1.0 - ref["eta"]) * d["i_ch"]
            assert sum(ref["unexplained"]) == pytest.approx(rest, abs=1e-12 * d["i_ch"])


def test_record_against_the_time_domain_definitions():
    """Every reference formed here from the text of the specification, for the second direction."""
    scn = _scenario()
    w, s = _precoder(scn, 0.8), _streams(scn.n_streams, 256, 8)
    x = waveform.shape(w @ s, SPS, TAPS)
    d = waveform.evaluate_waveform(scn, x, s[:2], streams=s, sensing=True).sensing["directions"][1]
    beam = scn.a_target[1].conj()

    def output(smoothness, err_db):
        z = 10 ** (err_db / 20) * x
        return beam @ (z / (1 + np.abs(z) ** (2 * smoothness)) ** (0.5 / smoothness))

    def fitted(q, streams):
        basis = detect.in_channel(waveform.shape(streams, SPS, TAPS), SPS, ROLLOFF)
        gains = np.linalg.solve(basis.conj() @ basis.T, basis.conj() @ q)
        return gains @ basis

    q = detect.in_channel(output(2, 0.0), SPS, ROLLOFF)
    assert d["i_ch"] == pytest.approx(np.mean(np.abs(q) ** 2), rel=1e-12)
    refs = {"R1u": fitted(q, s[:2]), "R1s": fitted(q, s), "R1x": beam @ x}
    refs |= {f"R2a_{err:.1f}dB": output(3, err) for err in (0.0, 0.5, 1.0)}
    for name, p in refs.items():
        part = detect.split(q, detect.in_channel(p, SPS, ROLLOFF), SPS)
        assert d["references"][name]["eta"] == pytest.approx(part.eta, rel=1e-10)
        assert d["references"][name]["xi"] == pytest.approx(part.xi, rel=1e-6)


def test_bins_hold_the_frequencies_between_their_edges():
    """Tones inside chosen bins, on both band edges and outside the band."""
    scn = _scenario(pa.Linear())
    length = 512
    t = np.arange(length * SPS) / SPS
    # frequency: bin; a bin is 16 lines wide and starts at the line 16 i - 320. The inner tones are
    # in the lower quarter and in the upper half of a bin and on an edge between two bins.
    lines = {-0.625: 0, -300 / 512: 1, -292 / 512: 1, 5 / 512: 20, 12 / 512: 20, 0.03125: 21}
    lines |= {0.625: 39, 1.0: None}
    x = np.zeros((scn.n, t.size), dtype=complex)
    expected = np.zeros(detect.N_BINS)
    for level, (f, i) in enumerate(lines.items(), start=1):
        x += level * np.exp(2j * np.pi * f * t) * scn.a_target[0][:, None] / scn.n
        if i is not None:
            expected[i] += level**2
    d = detect.sensing_record(scn, x, scn.a_target.conj() @ x, x[:1])["directions"][0]
    np.testing.assert_allclose(d["spectrum"], expected, atol=1e-9)
    assert d["illum_total"] - d["i_ch"] == pytest.approx(64.0)


@pytest.mark.parametrize("length", [96, 512, 768, 2048])
def test_lines_on_a_bin_edge_belong_to_the_upper_bin(length):
    """An impulse has the same power in every line: the spectrum counts the lines of the bins."""
    scn = _scenario(pa.Linear())
    x = np.zeros((scn.n, length * SPS), dtype=complex)
    x[:, 0] = length * SPS / scn.n * scn.a_target[0]
    d = detect.sensing_record(scn, x, scn.a_target.conj() @ x, x[:1])["directions"][0]
    expected = np.full(detect.N_BINS, length / 32)  # 1.25 length lines and one more
    expected[-1] += 1
    np.testing.assert_allclose(d["spectrum"], expected, rtol=1e-12)


def test_amplifier_model_as_reference():
    """R2 is exact with the true model, and not with a wrong one (1e-6 is far above rounding)."""
    for amp, other in ((pa.Rapp(2.0), 3.0), (pa.Rapp(3.0), 2.0), (pa.SoftLimiter(), 2.0)):
        scn = _scenario(amp)
        _, rec = _record(scn, _precoder(scn, 1.0))
        assert rec["alternative_smoothness"] == other
        for d in rec["directions"]:
            refs = d["references"]
            assert refs["R2"]["eta"] == pytest.approx(1.0, abs=1e-12) and refs["R2"]["xi"] == 0.0
            assert all(refs[name]["eta"] < 1.0 - 1e-6 for name in NAMES if name != "R2")


def test_measured_outputs_keep_the_model_of_the_scenario_as_reference():
    """The bench path: outputs that are not those of the model are not explained by it."""
    scn = _scenario()
    s = _streams(scn.n_streams, 256, 9)
    x = waveform.shape(_precoder(scn, 0.8) @ s, SPS, TAPS)
    same = bench.evaluate_output(scn, x, pa.amplify(scn.amp, x), s[:2], streams=s, sensing=True)
    direct = waveform.evaluate_waveform(scn, x, s[:2], streams=s, sensing=True)
    assert same.sensing == direct.sensing
    # a device with s = 3 and exact drive is what the alternative model describes
    y = pa.amplify(pa.Rapp(3.0), x)
    other = bench.evaluate_output(scn, x, y, s[:2], streams=s, sensing=True).sensing
    for d in other["directions"]:
        assert d["references"]["R2"]["eta"] < 1.0 - 1e-6
        assert d["references"]["R2a_0.0dB"]["eta"] == pytest.approx(1.0, abs=1e-12)


def test_asking_for_the_record_changes_no_other_result():
    """Step 13, bit for bit."""
    scn = _scenario()
    s = _streams(scn.n_streams, 512, 10)
    x = _precoder(scn, 0.6) @ s
    limit = waveform.EmissionLimit(24.0, 3.0)
    for streams in (None, s):
        plain = waveform.evaluate_block(scn, x, s[:2], emission=limit, streams=streams)
        full = waveform.evaluate_block(scn, x, s[:2], emission=limit, streams=streams, sensing=True)
        assert plain.sensing is None and full.sensing is not None
        for f in dataclasses.fields(plain):
            if f.name != "sensing":
                np.testing.assert_array_equal(getattr(plain, f.name), getattr(full, f.name))
        a, b = study._shaped_record(scn, plain), study._shaped_record(scn, full)
        assert b.pop("sensing") is full.sensing
        assert a == b


# ---- the designs of the study


def test_records_of_the_linear_precoders():
    """D2 and D3: users' and sensing streams are told apart."""
    scn = _scenario()
    w = _precoder(scn, 0.5)
    rec = study.shaped_linear(scn, w, 512, 1)
    for t, d in enumerate(rec["sensing"]["directions"]):
        refs = d["references"]
        assert refs["R1s"]["eta"] > refs["R1u"]["eta"]
        # what the sensing streams carry towards the target, out of the power of all streams;
        # at least half of it is missing from R1u (512 symbols fit two gains to within 1 %)
        beams = np.abs(scn.a_target[t].conj() @ w) ** 2
        share = beams[scn.k :].sum() / beams.sum()
        assert refs["R1s"]["eta"] - refs["R1u"]["eta"] > 0.5 * share
    smallest = min(d["illum_total"] for d in rec["sensing"]["directions"])
    assert rec["gs"] == pytest.approx(smallest / scn.n**2, rel=1e-12)


def test_clipped_design_takes_its_record_from_the_validation_block(monkeypatch):
    scn = _scenario()
    seen = []
    measure = waveform.evaluate_waveform

    def recorded(scn_, x_t, sym, *args, **kwargs):
        if kwargs.get("sensing"):
            seen.append((sym, kwargs["streams"]))
        return measure(scn_, x_t, sym, *args, **kwargs)

    monkeypatch.setattr(waveform, "evaluate_waveform", recorded)
    kwargs = {"margins_db": (2.0, 4.0), "clip_grid_db": (0.0,), "n_symbols": 256, "seed": 3}
    out = study.linear_cfr(scn, 10**0.3, 24.0, dc_caps=(0.6,), **kwargs)
    fresh = study._normalised_block(scn.n_streams, 256, np.random.default_rng([3, 20261222]))
    assert len(seen) == 2  # one evaluation per reported point, none during the search
    for sym, streams in seen:
        np.testing.assert_array_equal(streams, fresh)
        np.testing.assert_array_equal(sym, fresh[: scn.k])
    for rec in out.values():
        assert "sensing" not in rec["selection"]
        illum = min(d["illum_total"] for d in rec["shaped"]["sensing"]["directions"]) / scn.n**2
        assert illum == pytest.approx(rec["shaped"]["gs"], rel=1e-12)
        assert illum != pytest.approx(rec["selection"]["gs"], rel=1e-6)


def test_constant_envelope_design_is_explained_by_its_inputs_not_by_its_symbols():
    """R1x leaves about the distortion of one amplifier, R1u much more.

    One amplifier with the same kind of signal leaves the share ``d``. Towards the target the
    distortion of the N elements adds at best as the signal does (share ``d``) and at worst in
    power (share ``d / N``), so R1x must leave a share between the two. What R1u leaves beyond
    that is the symbol-level design; it must exceed ``d`` by more than the scatter over four runs.
    """
    scn, a_out = _scenario(), 0.9
    runs = {"R1u": [], "R1x": []}
    for seed in range(4):
        pooled = solve_blocks(scn, 2.0, 2, 128, np.random.default_rng(seed), a_out=a_out)
        rec = study.shaped_blocks(scn, pooled)["sensing"]
        for d in rec["directions"]:
            assert d["references"]["R1s"] == d["references"]["R1u"]  # there are no other streams
        for name, values in runs.items():
            values.append([1 - d["references"][name]["eta"] for d in rec["directions"]])
    phases = np.exp(2j * np.pi * np.random.default_rng(11).random((1, 16384)))
    x = drive_for_amplitude(scn.amp, a_out) * waveform.shape(phases, SPS, TAPS)
    q, p = (detect.in_channel(v, SPS, ROLLOFF)[0] for v in (pa.amplify(scn.amp, x), x))
    single = 1 - detect.split(q, p, SPS).eta
    mean = {name: np.mean(values, axis=0) for name, values in runs.items()}
    error = {name: np.std(values, axis=0, ddof=1) / 2 for name, values in runs.items()}
    assert np.all(mean["R1x"] > single / scn.n)
    assert np.all(mean["R1x"] < single + SIGMAS * error["R1x"])
    assert np.all(mean["R1u"] > single + SIGMAS * error["R1u"])
