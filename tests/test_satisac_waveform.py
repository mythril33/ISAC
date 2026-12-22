"""Symbol alphabets and the pulse-shaped waveform chain."""

import numpy as np
import pytest

from satisac import pa, symbols, waveform
from satisac.array import UPA
from satisac.evaluate import evaluate, evaluate_monte_carlo
from satisac.scenario import Scenario


def _scenario(amp):
    arr = UPA(4, 4)
    users = np.array([[0.0, 0.0], [0.3, 0.1]])
    return Scenario(arr, users, np.full(2, 0.2), np.array([[-0.2, 0.25]]), amp, n_sense=1)


@pytest.mark.parametrize("kind", symbols.KINDS)
def test_symbols_have_unit_power_and_zero_mean(kind):
    s = symbols.draw(kind, (2, 200_000), np.random.default_rng(0))
    assert s.shape == (2, 200_000)
    assert np.mean(np.abs(s) ** 2) == pytest.approx(1.0, abs=0.01)
    assert abs(np.mean(s)) < 0.01
    assert abs(np.mean(s**2)) < 0.01  # circular second moment


def test_apsk_alphabet_structure():
    s = symbols.draw("16apsk", 50_000, np.random.default_rng(1))
    radii = np.unique(np.round(np.abs(s), 9))
    assert len(radii) == 2
    assert radii[1] / radii[0] == pytest.approx(2.85)
    assert len(np.unique(np.round(s, 9))) == 16
    with pytest.raises(ValueError):
        symbols.draw("8psk", 4, np.random.default_rng(0))


def test_rrc_pulse_is_a_unit_energy_nyquist_root():
    sps, span = 8, 16
    g = waveform.rrc_taps(sps, span, 0.25)
    assert np.sum(g**2) == pytest.approx(1.0)
    np.testing.assert_allclose(g, g[::-1], atol=1e-15)
    rc = np.convolve(g, g)[len(g) - 1 :: sps]  # raised cosine at the symbol instants
    assert rc[0] == pytest.approx(1.0)
    assert np.max(np.abs(rc[1:])) < 2e-4
    # the singular point t = 1 / (4 rolloff) continues the general formula
    g2 = waveform.rrc_taps(1000, 2, 0.25)
    i = len(g2) // 2 + 1000
    assert g2[i] == pytest.approx(0.5 * (g2[i - 1] + g2[i + 1]), rel=1e-4)


def test_shaping_keeps_power_and_an_ideal_chain_returns_the_symbols():
    rng = np.random.default_rng(2)
    block = symbols.draw("gaussian", (3, 512), rng) * np.array([[1.0], [0.5], [2.0]])
    taps = waveform.rrc_taps(8, 16, 0.25)
    wave = waveform.shape(block, 8, taps)
    np.testing.assert_allclose(
        np.mean(np.abs(wave) ** 2, axis=1), np.mean(np.abs(block) ** 2, axis=1), rtol=1e-3
    )
    np.testing.assert_allclose(waveform.matched_samples(wave, 8, taps), block, atol=2e-3)


def test_linear_amplifier_waveform_metrics_equal_the_symbol_rate_model():
    scn = _scenario(pa.Linear())
    rng = np.random.default_rng(3)
    w = (rng.standard_normal((16, 3)) + 1j * rng.standard_normal((16, 3))) * 0.3
    s = symbols.draw("gaussian", (3, 4096), rng)
    wf = waveform.evaluate_block(scn, w @ s, s[:2], sps=8, span=16)
    # reference: the same block at one sample per symbol
    r = scn.hh @ (w @ s)
    for k in range(2):
        c = np.vdot(s[k], r[k]) / np.vdot(s[k], s[k]).real
        ref = abs(c) ** 2 * np.mean(abs(s[k]) ** 2) / (np.mean(abs(r[k] - c * s[k]) ** 2) + 1.0)
        assert wf.sindr[k] == pytest.approx(ref, rel=2e-3)
    illum = np.mean(np.abs(scn.a_target.conj() @ (w @ s)) ** 2, axis=1)
    np.testing.assert_allclose(wf.illum_total, illum, rtol=2e-3)
    np.testing.assert_allclose(wf.illum_matched, illum, rtol=2e-3)
    assert wf.dc_load_rms == pytest.approx(np.mean(np.sqrt(wf.p_out)))
    assert wf.dc_load < wf.dc_load_rms  # mean envelope is below the root mean square
    assert wf.aclr_db > 40.0  # a linear amplifier leaks only the filter truncation


def test_pulse_shaping_breaks_the_constant_envelope():
    """A constant-envelope symbol block is distorted once it is shaped; unshaped it is not."""
    scn = _scenario(pa.Rapp(2.0))
    rng = np.random.default_rng(4)
    phases = np.exp(1j * rng.uniform(0, 2 * np.pi, (16, 1024)))
    s = symbols.draw("qpsk", (2, 1024), rng)
    wf = waveform.evaluate_block(scn, phases, s)
    assert wf.input_papr_db > 2.0
    # at one sample per symbol the amplifier only scales the block
    y = pa.amplify(scn.amp, phases)
    np.testing.assert_allclose(np.abs(y), np.abs(y[0, 0]), rtol=1e-12)
    with pytest.raises(ValueError):
        waveform.evaluate_block(scn, phases, s, sps=1)


def test_out_of_band_distortion_makes_the_symbol_rate_model_conservative():
    """Gaussian streams at saturation: the matched filter removes part of the distortion."""
    scn = _scenario(pa.Rapp(2.0))
    rng = np.random.default_rng(5)
    w = scn.array.steering(scn.user_u).T * 0.7  # two beams, per-element drive about 1
    s = symbols.draw("gaussian", (2, 8192), rng)
    wf = waveform.evaluate_block(scn, w @ s, s)
    ev = evaluate(scn, w)
    assert np.all(wf.sindr >= ev.sindr * 0.98)
    assert np.all(wf.illum_matched <= wf.illum_total * (1 + 1e-9))
    np.testing.assert_allclose(wf.p_in, ev.p_in, rtol=0.1)
    # the matched filter removes a visible part of the illumination near saturation; its output
    # is recomputed here as a plain correlation with the pulse at every symbol instant
    assert np.all(wf.illum_matched < 0.99 * wf.illum_total)
    taps = waveform.rrc_taps(8, 12, 0.25)
    x_t = waveform.shape(w @ s, 8, taps)
    y_t = x_t / (1.0 + np.abs(x_t) ** 4) ** 0.25
    f_t = (scn.a_target.conj() @ y_t)[0]
    offsets = np.arange(-96, 97)
    instants = 8 * np.arange(8192)[:, None]
    correlated = f_t[(instants + offsets) % f_t.size] @ taps / np.sqrt(8)
    assert wf.illum_matched[0] == pytest.approx(np.mean(np.abs(correlated) ** 2), rel=1e-9)
    assert wf.illum_total[0] == pytest.approx(np.mean(np.abs(f_t) ** 2), rel=1e-9)


def test_output_power_and_peak_ratio_of_a_driven_array():
    """``p_out`` against the Gaussian quadrature, ``input_papr_db`` on rows of known peaks."""
    amp = pa.Rapp(2.0)
    scn = _scenario(amp)
    rng = np.random.default_rng(8)
    drive = np.linspace(0.2, 5.0, 16)
    s = symbols.draw("gaussian", (16, 8192), rng)
    wf = waveform.evaluate_block(scn, np.sqrt(drive)[:, None] * s, s[:2])
    np.testing.assert_allclose(wf.p_out, pa.output_power(amp, wf.p_in), rtol=0.03)
    np.testing.assert_allclose(wf.envelope, pa.mean_envelope(amp, wf.p_in), rtol=0.03)
    assert np.all(wf.p_out[8:] < 0.5 * wf.p_in[8:])  # far from linear: input and output differ
    # constant rows have a ratio of 0 dB; one sample of amplitude 3 in one row sets the largest
    x_t = np.full((16, 256 * 8), 0.7, dtype=complex)
    x_t[5, 100] = 3.0
    peak = 9.0 / ((0.49 * 2047 + 9.0) / 2048)
    wf = waveform.evaluate_waveform(scn, x_t, s[:2, :256])
    assert wf.input_papr_db == pytest.approx(10 * np.log10(peak), abs=1e-9)


def test_two_qpsk_streams_deviate_by_less_than_one_decibel_from_the_gaussian_model():
    scn = _scenario(pa.Rapp(2.0))
    w = scn.array.steering(scn.user_u).T * 0.7
    ev = evaluate(scn, w)
    mc = evaluate_monte_carlo(scn, w, 200_000, np.random.default_rng(6), kind="gaussian")
    np.testing.assert_allclose(mc.sindr, ev.sindr, rtol=0.03)
    qpsk = evaluate_monte_carlo(scn, w, 200_000, np.random.default_rng(6), kind="qpsk")
    # two QPSK streams are far from Gaussian at the elements: the model is only approximate
    deviation = np.abs(10 * np.log10(qpsk.sindr / ev.sindr))  # 0.68 dB for both users
    assert np.all(deviation < 1.0) and np.all(deviation > 0.3)


def test_leakage_ratio_falls_with_the_drive_and_the_compliant_drive_meets_the_limit():
    amp = pa.Rapp(2.0)
    rng = np.random.default_rng(6)
    taps = waveform.rrc_taps(8, 12, 0.25)
    x = waveform.shape(symbols.draw("gaussian", (1, 8192), rng), 8, taps)
    ratios = [waveform.aclr_db(pa.amplify(amp, 10 ** (d / 20) * x), 8, 0.25) for d in (-9, -3, 3)]
    assert ratios[0] > ratios[1] > ratios[2]
    with pytest.raises(ValueError):
        waveform.aclr_db(x, 3, 0.25)  # too few samples per symbol for the adjacent channels
    p_gauss = waveform.compliant_drive(amp, 24.0, "gaussian", n_symbols=8192)
    p_ce = waveform.compliant_drive(amp, 24.0, "ce", n_symbols=8192)
    assert p_ce > p_gauss  # a low-PAPR signal may be driven harder
    for kind, p in (("gaussian", p_gauss), ("ce", p_ce)):
        r = np.random.default_rng(0)
        s = np.exp(2j * np.pi * r.random(8192)) if kind == "ce" else symbols.draw(kind, 8192, r)
        y = pa.amplify(amp, np.sqrt(p) * waveform.shape(s[None, :], 8, taps))
        assert waveform.aclr_db(y, 8, 0.25) == pytest.approx(24.0, abs=0.01)
    # a limit that is never reached returns the upper end of the search
    assert waveform.compliant_drive(pa.Linear(), 24.0, hi_db=10.0) == pytest.approx(10.0)


def test_leakage_ratio_definition_on_a_signal_with_known_spectrum():
    """Tones of known power in the channel, in each adjacent channel and beyond them."""
    sps, rolloff, n = 8, 0.25, 800  # bin spacing 0.01 symbol rates; channel edge at 0.625
    t = np.arange(n) / sps

    def tone(f, power):
        return np.sqrt(power) * np.exp(2j * np.pi * f * t)

    # 1 in the channel, 1e-2 in the upper and 1e-3 in the lower adjacent channel, 0.1 beyond both
    wave = tone(0.1, 1.0) + tone(0.9, 1e-2) + tone(-1.2, 1e-3) + tone(2.5, 0.1) + tone(-3.0, 0.1)
    assert waveform.aclr_db(wave, sps, rolloff) == pytest.approx(20.0, abs=1e-6)
    # the worse side decides, whichever it is
    assert waveform.aclr_db(np.conj(wave), sps, rolloff) == pytest.approx(20.0, abs=1e-6)
    # rows add in power: a second element that radiates only in the channel raises the ratio
    both = np.stack([wave, tone(-0.3, 1.0)])
    assert waveform.aclr_db(both, sps, rolloff) == pytest.approx(20.0 + 10 * np.log10(2), abs=1e-6)
    # edges: a tone just inside the channel counts as wanted, just outside as leakage
    edge = tone(0.1, 1.0) + tone(0.62, 1.0) + tone(0.63, 1e-2) + tone(1.87, 1e-2) + tone(1.88, 1.0)
    assert waveform.aclr_db(edge, sps, rolloff) == pytest.approx(10 * np.log10(2 / 2e-2), abs=1e-6)
    with pytest.raises(ValueError):
        waveform.aclr_db(wave[::4], 2, rolloff)


def test_clipping_below_the_rms_level_against_an_independent_loop():
    """Clip levels below 0 dB, relative to the original (not the current) rms amplitude."""
    sps, rolloff = 8, 0.25
    rng = np.random.default_rng(12)
    s = symbols.draw("gaussian", (2, 512), rng) * np.array([[1.0], [0.4]])
    x = waveform.shape(s, sps, waveform.rrc_taps(sps, 12, rolloff))
    n = x.shape[1]
    # projection on the occupied band, written as a sum over its bins (0.625 symbol rates)
    k_max = int(np.floor(0.625 * n / sps))
    basis = np.exp(2j * np.pi * np.outer(np.arange(-k_max, k_max + 1), np.arange(n)) / n)

    def reference(row, clip_db):
        level = np.sqrt(np.mean(np.abs(row) ** 2)) * 10 ** (clip_db / 20)
        for _ in range(8):
            row = np.minimum(np.abs(row), level) * np.exp(1j * np.angle(row))
            row = (basis.conj() @ row) @ basis / n
        return row

    def papr_db(w):
        return 10 * np.log10(np.max(np.abs(w) ** 2, axis=1) / np.mean(np.abs(w) ** 2, axis=1))

    y = waveform.clip_and_filter(x, sps, rolloff, clip_db=-6.0)
    np.testing.assert_allclose(y, np.stack([reference(r, -6.0) for r in x]), atol=1e-10)
    peaks = [papr_db(waveform.clip_and_filter(x, sps, rolloff, c)) for c in (-6.0, -3.0, 0.0)]
    assert np.all(peaks[0] < peaks[1] - 0.1) and np.all(peaks[1] < peaks[2] - 0.1)


def test_clipping_and_filtering_lowers_the_peak_and_stays_in_the_channel():
    sps, rolloff = 8, 0.25
    rng = np.random.default_rng(11)
    s = symbols.draw("gaussian", (3, 2048), rng) * np.array([[1.0], [0.3], [2.0]])
    x = waveform.shape(s, sps, waveform.rrc_taps(sps, 12, rolloff))
    rms = np.sqrt(np.mean(np.abs(x) ** 2, axis=1))

    def papr_db(w):
        return 10 * np.log10(np.max(np.abs(w) ** 2, axis=1) / np.mean(np.abs(w) ** 2, axis=1))

    y = waveform.clip_and_filter(x, sps, rolloff, clip_db=3.0)
    # each row is clipped relative to its own level, so the result scales with the row
    np.testing.assert_allclose(
        waveform.clip_and_filter(2.5 * x[:1], sps, rolloff, 3.0), 2.5 * y[:1], rtol=1e-10
    )
    assert np.all(papr_db(x) > 8.0) and np.all(papr_db(y) < 5.0)
    assert np.all(np.abs(y).max(axis=1) < 1.25 * rms * 10 ** (3.0 / 20))  # small regrowth only
    # nothing outside the occupied band, so a linear amplifier would add no leakage
    f = np.fft.fftfreq(x.shape[1], d=1.0 / sps)
    spectrum = np.abs(np.fft.fft(y, axis=1)) ** 2
    assert spectrum[:, np.abs(f) > (1 + rolloff) / 2].sum() < 1e-20 * spectrum.sum()
    # a level far above every peak removes only what the truncated pulse leaks out of the band
    z = waveform.clip_and_filter(x, sps, rolloff, clip_db=30.0)
    assert np.linalg.norm(z - x) < 1e-2 * np.linalg.norm(x)
    # after the same amplifier the clipped signal leaks less at equal mean drive
    amp = pa.Rapp(2.0)
    plain = waveform.aclr_db(pa.amplify(amp, x[:1] / rms[0]), sps, rolloff)
    clipped = y[:1] / np.sqrt(np.mean(np.abs(y[:1]) ** 2))
    assert waveform.aclr_db(pa.amplify(amp, clipped), sps, rolloff) > plain + 1.0
