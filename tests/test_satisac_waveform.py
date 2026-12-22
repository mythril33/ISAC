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


def _wave_with_spectrum(density, sps=8, n=8192, seed=5):
    """A waveform whose periodogram is exactly ``density(f)`` (f in symbol rates), random phases."""
    f = np.fft.fftfreq(n, 1.0 / sps)
    phases = np.exp(2j * np.pi * np.random.default_rng(seed).random(n))
    return np.fft.ifft(np.sqrt(density(f)) * phases)[None, :]


def test_leakage_ratio_with_a_guard_between_the_channels():
    """occupancy < 1: the adjacent filters keep their width and move one channel spacing away."""
    sps, rolloff = 8, 0.25  # occupied band 1.25, edge at 0.625
    n = 800
    t = np.arange(n) / sps

    def tone(f, power):
        return np.sqrt(power) * np.exp(2j * np.pi * f * t)

    # occupancy 0.8: spacing 1.5625, upper adjacent filter from 0.9375 to 2.1875
    wave = tone(0.1, 1.0) + tone(0.8, 1.0) + tone(1.0, 1e-2) + tone(2.1, 1e-2) + tone(2.3, 1.0)
    assert waveform.aclr_db(wave, sps, rolloff, 0.8) == pytest.approx(
        10 * np.log10(1 / 2e-2), abs=1e-6
    )
    # with touching channels (0.625 to 1.875) the tone in the guard counts and the one at 2.1 not
    assert waveform.aclr_db(wave, sps, rolloff) == pytest.approx(10 * np.log10(1 / 1.01), abs=1e-6)
    with pytest.raises(ValueError):
        waveform.aclr_db(wave, sps, rolloff, 0.0)
    with pytest.raises(ValueError):
        waveform.aclr_db(wave, sps, rolloff, 0.3)  # the adjacent channel no longer fits


def test_the_leakage_rule_is_measured_with_the_occupancy_of_its_limit():
    """Rule margins and the evaluation of given outputs use the filters of the limit."""
    sps, rolloff, n_symbols = 8, 0.25, 100
    t = np.arange(n_symbols * sps) / sps

    def tone(f, power):
        return np.sqrt(power) * np.exp(2j * np.pi * f * t)

    # occupied band 1.25, edge at 0.625: with touching channels the tone at 0.8 leaks (ratio
    # 20 dB); at occupancy 0.8 it lies in the guard (0.625 to 0.9375) and only the tone at 2.1
    # leaks, inside the filter from 0.9375 to 2.1875 (ratio 40 dB)
    wave = (tone(0.1, 1.0) + tone(0.8, 1e-2) + tone(2.1, 1e-4))[None, :]
    one = Scenario(UPA(1, 1), np.zeros((1, 2)), np.ones(1), np.zeros((1, 2)), pa.Rapp(2.0), 0)
    s = symbols.draw("gaussian", (1, n_symbols), np.random.default_rng(3))
    for occupancy, ratio_db in ((1.0, 20.0), (0.8, 40.0)):
        limit = waveform.EmissionLimit(15.0, occupancy=occupancy)
        margins = waveform.spectral_margins(wave, sps, rolloff, limit)
        assert margins == {"aclr": pytest.approx(ratio_db - 15.0, abs=1e-6)}
        wf = waveform.evaluate_outputs(one, wave, wave, s, emission=limit)
        assert wf.aclr_db == pytest.approx(ratio_db, abs=1e-6)


@pytest.mark.parametrize("occupancy", [1.0, 0.9])
def test_mask_margin_of_a_flat_pedestal(occupancy):
    """Flat channel, flat floor 40 dB below: the smallest margin is at the far end of the mask."""
    bw = 1.25 / occupancy

    def density(f):
        return np.where(np.abs(f) <= bw / 2, 1.0, 1e-4)

    wave = _wave_with_spectrum(density)
    margin, at = waveform.mask_margin_db(wave, 8, 0.25, 3.0, occupancy)
    # rated power = channel power + floor over the rest of the band, as a density over the channel
    reference = 1.0 + 1e-4 * (8.0 - bw) / bw
    centre = 1.99  # last window of the default resolution, in channel bandwidths
    expected = -(3.0 + 40 * np.log10(2 * centre + 1)) - 10 * np.log10(1e-4 / reference)
    assert margin == pytest.approx(expected, abs=0.02)
    assert abs(at) == pytest.approx(centre, abs=1e-9)
    # GEO class: 3 dB more room everywhere
    assert waveform.mask_margin_db(wave, 8, 0.25, 0.0, occupancy)[0] == pytest.approx(
        expected + 3.0, abs=0.02
    )


def test_a_spectrum_on_the_mask_has_no_margin_and_the_leakage_ratio_of_the_mask():
    """Density exactly on the LEO mask: margin 0 (plus the share of the rated power out of band)."""
    bw = 1.25

    def density(f):
        off = (np.abs(f) - bw / 2) / bw
        skirt = 10**-0.3 * (2 * np.clip(off, 0.0, None) + 1) ** -4.0
        return np.where(off <= 0, 1.0, np.where(off < 2.0, skirt, 0.0))

    wave = _wave_with_spectrum(density, n=1 << 16)
    skirt_power = 10**-0.3 * (1 - 5.0**-3) / 6  # integral of the skirt over both channel widths
    share_db = 10 * np.log10(1 + 2 * skirt_power)  # rated power over channel power
    margin, _ = waveform.mask_margin_db(wave, 8, 0.25, 3.0, resolution=0.005)
    assert margin == pytest.approx(share_db, abs=0.03)
    # only the upper side filled to the mask: the lower side has room, the result is unchanged
    one_sided = _wave_with_spectrum(lambda f: np.where(f < -bw / 2, 0.0, density(f)), n=1 << 16)
    margin, at = waveform.mask_margin_db(one_sided, 8, 0.25, 3.0, resolution=0.005)
    assert margin == pytest.approx(10 * np.log10(1 + skirt_power), abs=0.03)
    assert at > 0
    # leakage ratio of the mask itself: 1 / (10^-0.3 * (1 - 3^-3) / 6) = 10.95 dB
    assert waveform.aclr_db(wave, 8, 0.25) == pytest.approx(
        -10 * np.log10(10**-0.3 * (1 - 3.0**-3) / 6), abs=0.02
    )
    with pytest.raises(ValueError):
        waveform.mask_margin_db(wave, 6, 0.25, 3.0)  # two channel widths beyond the edge do not fit
    with pytest.raises(ValueError):
        waveform.mask_margin_db(wave[:, :64], 8, 0.25, 3.0, resolution=0.001)


def test_rows_add_in_power_for_the_mask():
    def density(f):
        return np.where(np.abs(f) <= 0.625, 1.0, 1e-3)

    one = _wave_with_spectrum(density, seed=1)
    clean = _wave_with_spectrum(lambda f: np.where(np.abs(f) <= 0.625, 1.0, 0.0), seed=2)
    alone = waveform.mask_margin_db(one, 8, 0.25, 3.0)[0]
    both = waveform.mask_margin_db(np.vstack([one, clean]), 8, 0.25, 3.0)[0]
    # the second element doubles the channel power and adds nothing out of band
    reference = 1.0 + 1e-3 * 6.75 / 1.25
    # (to 1e-4 dB: the bins on the channel edges make the ratio of the two bandwidths inexact)
    assert both - alone == pytest.approx(10 * np.log10((2.0 + 1e-3 * 5.4) / reference), abs=1e-4)


def test_error_vector_magnitude_of_a_stream():
    rng = np.random.default_rng(12)
    taps = waveform.rrc_taps(8, 12, 0.25)
    s = symbols.draw("gaussian", 4096, rng)
    x = waveform.shape(s[None, :], 8, taps)
    # an ideal chain: only the intersymbol interference of the truncated pulse is left
    assert waveform.stream_evm((0.3 - 0.4j) * x, s, 8, taps) < 1e-3
    # an added stream of independent symbols with 1 % of the power: 10 % error
    e = 0.1 * symbols.draw("gaussian", 4096, rng)
    evm = waveform.stream_evm(x + waveform.shape(e[None, :], 8, taps), s, 8, taps)
    assert evm == pytest.approx(0.1, rel=0.03)
    # an amplifier: grows with the drive and stays below the element-level value of the Bussgang
    # decomposition, because the matched filter removes the distortion that falls out of band
    amp = pa.Rapp(2.0)
    values = []
    for drive_db in (-9.0, -3.0, 3.0):
        p = 10 ** (drive_db / 10)
        gain = pa.bussgang_gain(amp, p)
        sdr = abs(gain) ** 2 * p / (float(pa.output_power(amp, p)) - abs(gain) ** 2 * p)
        values.append(waveform.stream_evm(pa.amplify(amp, np.sqrt(p) * x), s, 8, taps))
        assert 0.6 / np.sqrt(sdr) < values[-1] < 1.0 / np.sqrt(sdr)
    assert values[0] < values[1] < values[2]


def test_emission_limit_record():
    limit = waveform.EmissionLimit(24.0, 3.0, 0.175)
    assert limit.rules == ("aclr", "mask", "evm")
    assert limit.label == "ACLR >= 24 dB, mask (3 dB), EVM <= 17.5 %"
    assert waveform.as_limit(None) is None
    assert waveform.as_limit(waveform.EmissionLimit()) is None  # no rule set
    assert waveform.as_limit(24) == waveform.EmissionLimit(24.0)
    assert waveform.as_limit(limit) is limit
    for bad in ({"occupancy": 0.0}, {"occupancy": 1.2}, {"resolution": 0.0}, {"evm_max": 0.0}):
        with pytest.raises(ValueError):
            waveform.EmissionLimit(24.0, **bad)
    assert waveform.binding_rule({"aclr": 0.0, "mask": 2.0, "evm_value": 0.3}, False) == "aclr"
    assert waveform.binding_rule({"aclr": 1.0, "mask": 0.02, "evm": 4.0}, False) == "mask"
    assert waveform.binding_rule({"aclr": 1.0, "evm_value": 0.3}, True) == "drive cap"
    assert waveform.binding_rule({"evm_value": 0.3}, True) == "drive cap"
    assert waveform.binding_rule({"aclr": 1.0}, False) == "none"


def test_compliant_drive_under_the_three_rules():
    """Which rule stops which test signal (Rapp, s = 2; short streams, so loose tolerances)."""
    amp = pa.Rapp(2.0)
    kw = {"n_symbols": 16384}
    # a number and a record with the leakage ratio alone are the same limit
    p24 = waveform.compliant_drive(amp, 24.0, **kw)
    assert waveform.compliant_drive(amp, waveform.EmissionLimit(24.0), **kw) == p24
    assert waveform.compliant_drive(amp, None) == pytest.approx(10.0)
    # 24 dB: the mask has room, the leakage ratio decides for both signals
    s_band = waveform.EmissionLimit(24.0, 3.0)
    for kind in ("gaussian", "ce"):
        drive = waveform.compliant_drive(amp, s_band, kind, **kw)
        assert drive == waveform.compliant_drive(amp, 24.0, kind, **kw)
        margins = waveform.stream_margins(amp, drive, s_band, kind, **kw)
        assert margins["aclr"] == pytest.approx(0.0, abs=0.01) and margins["mask"] > 5.0
        assert waveform.binding_rule(margins, False) == "aclr"
    # 16 dB: the Gaussian signal is stopped by the leakage ratio far in saturation, the
    # constant-envelope signal by the mask
    ku = waveform.EmissionLimit(16.0, 3.0)
    p_g, p_c = (waveform.compliant_drive(amp, ku, kind, **kw) for kind in ("gaussian", "ce"))
    m_g = waveform.stream_margins(amp, p_g, ku, "gaussian", **kw)
    m_c = waveform.stream_margins(amp, p_c, ku, "ce", **kw)
    assert 10 * np.log10(p_g) == pytest.approx(9.0, abs=0.3)
    assert waveform.binding_rule(m_g, False) == "aclr" and m_g["mask"] > 1.5
    assert 7.0 < 10 * np.log10(p_c) < 10.0
    assert waveform.binding_rule(m_c, False) == "mask" and m_c["aclr"] > 1.0
    # with the modulation-quality rule the Gaussian signal stops more than 8 dB earlier, at the
    # limit itself; the constant-envelope signal keeps its drive
    ku_evm = waveform.EmissionLimit(16.0, 3.0, waveform.EVM_QPSK)
    p_ge = waveform.compliant_drive(amp, ku_evm, "gaussian", **kw)
    m_ge = waveform.stream_margins(amp, p_ge, ku_evm, "gaussian", **kw)
    assert 10 * np.log10(p_g / p_ge) > 8.0
    assert m_ge["evm_value"] == pytest.approx(0.175, rel=1e-3) and m_ge["evm"] == pytest.approx(
        0, abs=0.01
    )
    assert waveform.binding_rule(m_ge, False) == "evm"
    assert waveform.compliant_drive(amp, ku_evm, "ce", **kw) == p_c
    assert m_c["evm_value"] < 0.175
    # at 24 dB the Gaussian signal already meets the QPSK limit; the 16QAM limit is tighter
    at_24 = waveform.stream_margins(amp, p24, waveform.EmissionLimit(24.0, evm_max=0.175), **kw)
    assert 0.0 < at_24["evm"] < 2.5
    tight = waveform.EmissionLimit(24.0, 3.0, waveform.EVM_16QAM)
    assert waveform.compliant_drive(amp, tight, **kw) < p24
    with pytest.raises(ValueError):
        waveform.compliant_drive(amp, waveform.EmissionLimit(evm_max=1e-9))


def test_waveform_evaluation_reports_error_vector_magnitude_and_mask_margin():
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = np.array([[0.0, 0.0], [1.4 * bw, 0.0]])
    scn = Scenario(arr, users, np.full(2, 0.5), np.array([[0.4 * bw, -bw]]), pa.Rapp(2.0))
    rng = np.random.default_rng(8)
    s = symbols.draw("gaussian", (2, 2048), rng)
    w = np.linalg.pinv(scn.hh)  # zero forcing: no interference between the users
    w = w / np.sqrt(np.mean(np.sum(np.abs(w) ** 2, axis=1)))
    limit = waveform.EmissionLimit(24.0, 3.0, 0.175)
    low = waveform.evaluate_block(scn, 0.05 * w @ s, s, emission=limit)
    high = waveform.evaluate_block(scn, 1.5 * w @ s, s, emission=limit)
    plain = waveform.evaluate_block(scn, 1.5 * w @ s, s)
    assert plain.mask_margin_db is None and plain.aclr_db == high.aclr_db
    with pytest.raises(ValueError):
        plain.margins(limit)
    assert plain.complies(None) and plain.complies(waveform.EmissionLimit(10.0))
    assert np.all(low.evm < 0.01) and np.all(high.evm > 0.1)
    # without ``streams``: SINDR = S / (E + 1) and EVM^2 = E / S, i.e. 1 / SINDR - EVM^2 = 1 / S > 0
    assert np.all(1.0 / high.sindr > high.evm**2)
    # interference a precoder leaves between its streams is no transmitter error: with all
    # streams given, a precoder that does not separate the users has the same error-vector
    # magnitude at a low drive as one that does, and without them it shows the interference
    mixed = np.linalg.pinv(scn.hh) @ np.array([[1.0, 0.5], [0.0, 1.0]])
    mixed = mixed / np.sqrt(np.mean(np.sum(np.abs(mixed) ** 2, axis=1)))
    own = waveform.evaluate_block(scn, 0.05 * mixed @ s, s)
    fitted = waveform.evaluate_block(scn, 0.05 * mixed @ s, s, streams=s)
    assert own.evm[0] == pytest.approx(0.5, rel=0.05) and np.all(fitted.evm < 0.01)
    assert np.array_equal(own.sindr, fitted.sindr)
    # one stream on one element: the same number as the single-stream measure
    one = Scenario(UPA(1, 1), np.zeros((1, 2)), np.ones(1), np.zeros((1, 2)), pa.Rapp(2.0), 0)
    wf = waveform.evaluate_block(one, 1.2 * s[:1], s[:1])
    taps = waveform.rrc_taps(8, 12, 0.25)
    y = pa.amplify(pa.Rapp(2.0), 1.2 * waveform.shape(s[:1], 8, taps))
    assert wf.evm[0] == pytest.approx(waveform.stream_evm(y, s[0], 8, taps), rel=1e-9)
    assert low.complies(limit) and not high.complies(limit)
    assert set(high.margins(limit)) == {"aclr", "mask", "evm"}
    assert high.margins(limit)["evm"] == pytest.approx(20 * np.log10(0.175 / high.evm.max()))
    assert low.mask_margin_db > high.mask_margin_db
