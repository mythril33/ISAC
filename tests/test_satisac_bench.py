"""Bench measurement chain: every analysis step against a simulated chain with known truth."""

import numpy as np
import pytest

from satisac import bench, pa, study, waveform
from satisac.array import UPA
from satisac.scenario import Scenario


def _rng(seed=0):
    return np.random.default_rng(seed)


def _papr_db(x):
    return 10 * np.log10(np.max(np.abs(x) ** 2) / np.mean(np.abs(x) ** 2))


def test_probe_waves_have_unit_power_and_the_expected_envelope_order():
    gauss = bench.probe_wave("gaussian", 2048, _rng(1))
    ce = bench.probe_wave("ce", 2048, _rng(1))
    clipped = bench.probe_wave("gaussian", 2048, _rng(1), clip_db=-6.0)
    for w in (gauss, ce, clipped):
        assert np.mean(np.abs(w.x) ** 2) == pytest.approx(1.0, rel=1e-12)
        assert w.x.size == 2048 * 8
        assert w.papr_db == pytest.approx(_papr_db(w.x))
    # a shaped constant-envelope sequence is no longer constant, but far below a Gaussian signal;
    # hard clipping and filtering brings the Gaussian signal below it
    assert 1.0 < ce.papr_db < 5.0 < gauss.papr_db
    assert clipped.papr_db < ce.papr_db
    np.testing.assert_allclose(np.abs(ce.symbols), 1.0)


def test_chain_refuses_a_waveform_beyond_full_scale():
    with pytest.raises(ValueError, match="full scale"):
        bench.Chain().run(np.full(64, 1.01 + 0j), _rng())


def test_align_recovers_delay_frequency_offset_and_gain_of_a_linear_chain():
    wave = bench.probe_wave("gaussian", 512, _rng(2))
    x = 0.02 * wave.x  # far below saturation
    n = x.size
    chain = bench.Chain(pa.Linear(), path=0.4 * np.exp(-2.1j), delay=0.37, cfo=0.11 / n)
    capture = chain.run(x, _rng(3), periods=3, random_start=False)
    got = bench.align(capture, x)
    assert got.periods == 3
    assert got.cfo == pytest.approx(0.11 / n, rel=1e-6)
    assert got.delay == pytest.approx(0.37, abs=1e-5)
    assert abs(got.gain) == pytest.approx(0.4 / chain.x_sat, rel=1e-6)
    np.testing.assert_allclose(got.y, got.gain * x, atol=1e-6 * abs(got.gain) * np.abs(x).max())


def test_align_finds_a_random_whole_sample_start():
    wave = bench.probe_wave("ce", 256, _rng(4))
    x = 0.01 * wave.x
    chain = bench.Chain(pa.Linear(), path=1.0 + 0j, delay=-0.25)
    got = bench.align(chain.run(x, _rng(5), periods=2), x)
    np.testing.assert_allclose(got.y, got.gain * x, atol=1e-6 * abs(got.gain) * np.abs(x).max())
    assert (got.delay + 0.25) % 1.0 == pytest.approx(0.5, abs=0.5 + 1e-9)  # any whole-sample start
    assert got.delay - round(got.delay) == pytest.approx(-0.25, abs=1e-5)


def test_gain_of_an_aligned_capture_is_the_bussgang_gain_of_the_amplifier():
    amp = pa.Rapp(2.0)
    wave = bench.probe_wave("gaussian", 8192, _rng(6))
    chain = bench.Chain(amp, x_sat=0.2, path=0.5 * np.exp(0.7j))
    for drive_db in (-10.0, -1.5):
        x = chain.x_sat * 10 ** (drive_db / 20) * wave.x
        got = bench.align(chain.run(x, _rng(7)), x)
        u = 10 ** (drive_db / 20) * wave.x
        exact = np.vdot(u, pa.amplify(amp, u)) / np.vdot(u, u)
        assert abs(got.gain) == pytest.approx(abs(exact) * 0.5 / 0.2, rel=1e-6)
        # a shaped signal is Gaussian sample by sample, but its variance changes over the symbol
        # period, so the gain of a stationary Gaussian signal of the same mean power is only close
        stationary = float(pa.bussgang_gain(amp, np.asarray(10 ** (drive_db / 10))))
        assert abs(exact) == pytest.approx(stationary, rel=0.02)
        assert np.angle(got.gain) == pytest.approx(0.7, abs=2e-3)


def test_metrics_use_the_leakage_definition_of_the_waveform_module():
    amp = pa.Rapp(2.0)
    wave = bench.probe_wave("gaussian", 2048, _rng(8))
    chain = bench.Chain(amp, x_sat=0.2, path=1.0 + 0j)
    x = chain.x_sat * wave.x  # mean drive at saturation
    m = bench.metrics(chain.run(x, _rng(9), periods=1), wave)
    y = pa.amplify(amp, wave.x[None, :])
    assert m["aclr_db"] == pytest.approx(waveform.aclr_db(y, wave.sps, wave.rolloff), abs=1e-9)
    assert m["p_out"] == pytest.approx(np.mean(np.abs(y) ** 2), rel=1e-12)
    assert m["aclr_db"] == pytest.approx(min(m["aclr_lower_db"], m["aclr_upper_db"]))


def test_channel_powers_on_a_spectrum_with_known_content():
    # 8 samples per symbol, roll-off 0.25: channel |f| <= 0.625, adjacent 0.625 < |f| <= 1.875
    n = 800
    f = np.fft.fftfreq(n, d=1 / 8)
    psd = np.zeros(n)
    psd[np.argmin(np.abs(f - 0.3))] = 5.0
    psd[np.argmin(np.abs(f - 1.0))] = 0.5
    psd[np.argmin(np.abs(f + 1.5))] = 0.05
    psd[np.argmin(np.abs(f - 3.0))] = 9.0  # beyond the adjacent channels: ignored
    assert bench.channel_powers(psd, 8, 0.25) == pytest.approx((5.0, 0.05, 0.5))
    with pytest.raises(ValueError, match="sps too small"):
        bench.channel_powers(psd, 3, 0.25)


def test_receiver_noise_lowers_the_leakage_ratio_and_the_floor_subtraction_restores_it():
    amp = pa.Rapp(2.0)
    wave = bench.probe_wave("gaussian", 4096, _rng(10))
    clean = bench.Chain(amp, x_sat=0.2, path=1.0 + 0j)
    noisy = bench.Chain(amp, x_sat=0.2, path=1.0 + 0j, rx_noise=0.08)
    x = clean.x_sat * 10 ** (-3 / 20) * wave.x
    truth = bench.metrics(clean.run(x, _rng(11), periods=1), wave)
    capture = noisy.run(x, _rng(11), periods=8)
    floor = noisy.run(x, _rng(12), periods=8, transmit=False)
    raw = bench.metrics(capture, wave)
    fixed = bench.metrics(capture, wave, floor)
    assert raw["aclr_db"] < truth["aclr_db"] - 1.0
    assert fixed["aclr_db"] == pytest.approx(truth["aclr_db"], abs=0.25)
    assert fixed["p_out"] == pytest.approx(truth["p_out"], rel=0.01)


def test_in_band_quality_of_an_ideal_chain_is_limited_by_the_noise_alone():
    wave = bench.probe_wave("qpsk", 1024, _rng(13))
    x = 0.01 * wave.x
    chain = bench.Chain(pa.Linear(), x_sat=1.0, path=1.0 + 0j, rx_noise=0.001)
    q = bench.in_band(bench.align(chain.run(x, _rng(14), periods=1), x).y, wave)
    # 20 dB per sample; the matched filter collects the 8 samples of a symbol
    assert q["sdr_db"] == pytest.approx(20.0 + 10 * np.log10(wave.sps), abs=0.5)


@pytest.mark.parametrize("p, am_pm", [(2.0, 0.0), (1.2, 12.0), (3.0, -8.0)])
def test_characteristic_is_recovered_from_a_noisy_delayed_capture(p, am_pm):
    chain = bench.Chain(
        pa.Rapp(p),
        am_pm_deg=am_pm,
        x_sat=0.22,
        path=0.3 * np.exp(2.0j),
        delay=0.4,
        cfo=2e-7,
        rx_noise=1e-3,
        adc_bits=12,
    )
    wave = bench.probe_wave("gaussian", 8192, _rng(15))
    x = 10 ** (-12 / 20) * wave.x  # mean 1 dB above saturation, peaks about 10 dB higher
    aligned = bench.align(chain.run(x, _rng(16), periods=4), x)
    fit = bench.fit_characteristic(*bench.gain_curve(x, aligned.y))
    assert fit.p == pytest.approx(p, rel=0.03)
    assert fit.x_sat == pytest.approx(0.22, rel=0.01)
    assert abs(fit.gain) == pytest.approx(0.3 / 0.22, rel=0.01)
    assert fit.am_pm_deg == pytest.approx(am_pm, abs=0.7)
    assert fit.a_sat == pytest.approx(0.3, rel=0.01)
    assert fit.max_drive_db > 6.0
    assert fit.rms_db < 0.05 and fit.rms_deg < 0.5
    assert fit.amp == pa.Rapp(fit.p)
    assert fit.chain().x_sat == fit.x_sat


def test_characteristic_reports_that_the_data_do_not_reach_compression():
    chain = bench.Chain(pa.Rapp(2.0), x_sat=0.5, path=1.0 + 0j)
    wave = bench.probe_wave("gaussian", 2048, _rng(17))
    x = 0.01 * wave.x
    fit = bench.fit_characteristic(*bench.gain_curve(x, bench.align(chain.run(x, _rng(18)), x).y))
    assert fit.max_drive_db < -10.0  # the caller must not trust x_sat and p of such a fit
    assert abs(fit.gain) == pytest.approx(2.0, rel=1e-3)


def test_permitted_interpolates_the_last_compliant_crossing():
    level = [-10.0, -8.0, -6.0, -4.0]
    aclr = [40.0, 30.0, 20.0, 10.0]
    p_out = [-12.0, -10.2, -8.6, -7.4]
    got = bench.permitted(level, aclr, p_out, 24.0)
    assert got == pytest.approx({"level_db": -6.8, "p_out_db": -9.24, "censored": False})
    assert bench.permitted(level, aclr, p_out, 50.0) is None
    assert bench.permitted(level, aclr, p_out, 5.0) == {
        "level_db": -4.0,
        "p_out_db": -7.4,
        "censored": True,
    }
    with pytest.raises(ValueError, match="increase"):
        bench.permitted([0.0, 0.0], [30.0, 20.0], [0.0, 0.0], 24.0)


def test_permitted_powers_from_a_simulated_sweep_reproduce_the_drive_limits_of_the_study():
    amp = pa.Rapp(2.0)
    limits = study.drive_limits(amp, 24.0)
    # saturation at -20 dB full scale leaves room for the peaks of the Gaussian probe
    chain = bench.Chain(amp, x_sat=0.1, path=0.3 + 0j)
    levels = np.arange(-26.0, -16.99, 0.5)
    out = {}
    for kind in ("gaussian", "ce"):
        wave = bench.probe_wave(kind, 8192, _rng(19))
        rows = bench.sweep(chain, wave, levels, _rng(20), periods=1)
        assert [r["level_dbfs"] for r in rows] == list(levels)
        out[kind] = bench.permitted_from_sweep(rows, 24.0)
        assert not out[kind]["censored"]
    sat_db = 20 * np.log10(0.1)
    # the Gaussian probe is the signal of the study's drive limit: same drive, other symbols
    assert out["gaussian"]["level_db"] - sat_db == pytest.approx(
        10 * np.log10(limits.p_gauss), abs=0.25
    )
    # truth at waveform level: mean output power of each shaped probe at its compliant drive
    truth = {}
    for kind in ("gaussian", "ce"):
        drive = waveform.compliant_drive(amp, 24.0, kind)
        u = np.sqrt(drive) * bench.probe_wave(kind, 8192, _rng(31)).x
        truth[kind] = 10 * np.log10(np.mean(np.abs(pa.amplify(amp, u)) ** 2))
    ratio = out["ce"]["p_out_db"] - out["gaussian"]["p_out_db"]
    assert ratio == pytest.approx(truth["ce"] - truth["gaussian"], abs=0.2)
    # output powers are in capture units: saturation is |path|^2
    assert out["ce"]["p_out_db"] - 20 * np.log10(0.3) == pytest.approx(truth["ce"], abs=0.15)
    # the shaped constant-envelope signal radiates less than the symbol-level amplitude of the
    # study's design model (its envelope dips between the symbols), so the ratio measured on a
    # bench is the waveform-level one, not ``a_out**2 / P_g``
    assert truth["ce"] < 20 * np.log10(limits.a_out) - 0.2


def test_sweep_can_subtract_the_noise_floor():
    chain = bench.Chain(pa.Rapp(2.0), x_sat=0.25, path=0.3 + 0j, rx_noise=0.01)
    wave = bench.probe_wave("ce", 2048, _rng(21))
    raw = bench.sweep(chain, wave, [-20.0], _rng(22), periods=4)[0]
    fixed = bench.sweep(chain, wave, [-20.0], _rng(22), periods=4, subtract_noise=True)[0]
    assert fixed["aclr_db"] > raw["aclr_db"] + 3.0
    assert fixed["p_out_db"] < raw["p_out_db"]


def test_frame_and_unframe_return_the_payload_of_a_linear_chain():
    rng = _rng(23)
    payload = 0.02 * bench.probe_wave("gaussian", 256, rng).x
    pilot = 0.01 * bench.probe_wave("ce", 64, rng).x
    fr = bench.frame(payload, pilot, 96)
    assert fr.buffer.size == pilot.size + payload.size + 2 * 96
    np.testing.assert_array_equal(fr.buffer[fr.pilot], pilot)
    np.testing.assert_array_equal(fr.buffer[fr.payload], payload)
    np.testing.assert_array_equal(
        fr.buffer[fr.payload.start - 96 : fr.payload.start], payload[-96:]
    )
    chain = bench.Chain(pa.Linear(), path=0.2 * np.exp(1j), delay=0.3, phase_jitter_deg=40.0)
    got, gain = bench.unframe(chain.run(fr.buffer, rng), fr)
    np.testing.assert_allclose(got, payload, atol=1e-6 * np.abs(payload).max())
    assert abs(gain) == pytest.approx(0.2 / chain.x_sat, rel=1e-6)
    with pytest.raises(ValueError, match="guard"):
        bench.frame(payload, pilot, 0)


def _small_scenario(amp):
    arr = UPA(3, 3)
    bw = arr.beamwidth_u()[0]
    users = np.array([[0.0, 0.0], [0.9 * bw, 0.4 * bw]])
    target = np.array([[-0.7 * bw, 0.8 * bw]])
    return Scenario(arr, users, np.full(2, 30.0 / arr.n**2), target, amp, n_sense=1)


def _element_waves(scn, rng, n_symbols=512, drive=0.7):
    taps = waveform.rrc_taps(8, 12, 0.25)
    sym = rng.standard_normal((scn.k, n_symbols)) + 1j * rng.standard_normal((scn.k, n_symbols))
    sym = sym / np.sqrt(2)
    w = np.conj(scn.hh.T) + 0.5 * scn.a_target[0][:, None]
    w = w * np.sqrt(drive / np.mean(np.sum(np.abs(w) ** 2, axis=1)))
    return waveform.shape(w @ sym, 8, taps), sym


def test_evaluate_output_matches_the_waveform_evaluation_for_simulated_outputs():
    amp = pa.Rapp(2.0)
    scn = _small_scenario(amp)
    x_t, sym = _element_waves(scn, _rng(24))
    ref = waveform.evaluate_waveform(scn, x_t, sym)
    got = bench.evaluate_output(scn, x_t, pa.amplify(amp, x_t), sym)
    for name in ("sindr", "illum_total", "illum_matched", "p_in", "p_out", "envelope"):
        np.testing.assert_allclose(getattr(got, name), getattr(ref, name), rtol=1e-12)
    assert got.aclr_db == pytest.approx(ref.aclr_db, abs=1e-12)
    assert got.input_papr_db == pytest.approx(ref.input_papr_db, abs=1e-12)


def test_sequential_captures_on_one_chain_reproduce_the_outputs_of_the_array():
    amp = pa.Rapp(2.0)
    scn = _small_scenario(amp)
    x_t, sym = _element_waves(scn, _rng(25))
    truth = pa.amplify(amp, x_t)
    chain = bench.Chain(
        amp,
        x_sat=0.1,
        path=0.4 * np.exp(-1.3j),
        delay=0.21,
        phase_jitter_deg=60.0,
        gain_jitter_db=0.5,
    )
    got = bench.sequential_array(chain, x_t, 0.1, _rng(26))
    assert got.shape == truth.shape
    # the pilot sits 20 dB below saturation, where a Rapp amplifier with s = 2 is linear to 1e-4
    err = np.sqrt(np.mean(np.abs(got - truth) ** 2) / np.mean(np.abs(truth) ** 2))
    assert err < 1e-3
    ref = bench.evaluate_output(scn, x_t, truth, sym)
    meas = bench.evaluate_output(scn, x_t, got, sym)
    np.testing.assert_allclose(meas.sindr, ref.sindr, rtol=5e-3)
    np.testing.assert_allclose(meas.illum_total, ref.illum_total, rtol=5e-3)


def test_sequential_captures_keep_the_phase_shift_of_the_amplifier():
    amp = pa.Rapp(2.0)
    scn = _small_scenario(amp)
    x_t, _ = _element_waves(scn, _rng(27), n_symbols=256)
    chain = bench.Chain(amp, am_pm_deg=20.0, x_sat=0.1, path=0.4 + 0j, phase_jitter_deg=60.0)
    got = bench.sequential_array(chain, x_t, 0.1, _rng(28))
    truth = chain.nonlinearity(x_t)
    err = np.sqrt(np.mean(np.abs(got - truth) ** 2) / np.mean(np.abs(truth) ** 2))
    # the pilot itself is turned by 20 deg * 0.01 / 1.01 = 0.2 deg = 3.5e-3 rad: a common phase
    # error of the method, which a weaker pilot removes
    assert 2e-3 < err < 6e-3
    weak = bench.sequential_array(chain, x_t, 0.1, _rng(28), pilot_db=-30.0)
    assert np.sqrt(np.mean(np.abs(weak - truth) ** 2) / np.mean(np.abs(truth) ** 2)) < 1e-3
    # and it differs from the amplitude-only model by the phase shift
    plain = pa.amplify(amp, x_t)
    assert np.sqrt(np.mean(np.abs(got - plain) ** 2) / np.mean(np.abs(plain) ** 2)) > 0.02


def test_predict_agrees_with_the_compliant_drive_of_the_waveform_module():
    amp = pa.Rapp(2.0)
    for kind in ("gaussian", "ce"):
        wave = bench.probe_wave(kind, 16384, _rng(0))
        got = bench.predict(bench.Chain(amp), wave, 24.0)
        # same symbols as waveform.compliant_drive (seed 0), up to the unit-power scaling
        assert got["drive_db"] == pytest.approx(
            10 * np.log10(waveform.compliant_drive(amp, 24.0, kind)), abs=0.02
        )
        assert not got["censored"]
        u = 10 ** (got["drive_db"] / 20) * wave.x
        assert got["p_out_db"] == pytest.approx(
            10 * np.log10(np.mean(np.abs(pa.amplify(amp, u)) ** 2)), abs=1e-9
        )
    assert bench.predict(bench.Chain(amp), wave, 200.0) is None
    assert bench.predict(bench.Chain(pa.Linear()), wave, 24.0)["censored"]


def test_predict_from_a_fitted_characteristic_matches_a_sweep_of_the_same_chain():
    chain = bench.Chain(pa.Rapp(1.5), am_pm_deg=10.0, x_sat=0.08, path=0.6 * np.exp(0.4j))
    probe = bench.probe_wave("gaussian", 8192, _rng(40))
    x = 0.08 * 10 ** (1 / 20) * probe.x
    fit = bench.fit_characteristic(*bench.gain_curve(x, bench.align(chain.run(x, _rng(41)), x).y))
    wave = bench.probe_wave("ce", 8192, _rng(42))
    predicted = bench.predict(fit.chain(), wave, 24.0)
    rows = bench.sweep(chain, wave, np.arange(-30.0, -14.9, 0.5), _rng(43), periods=1)
    measured = bench.permitted_from_sweep(rows, 24.0)
    assert not measured["censored"]
    assert predicted["drive_db"] + 20 * np.log10(fit.x_sat) == pytest.approx(
        measured["level_db"], abs=0.2
    )
    assert predicted["p_out_db"] + 20 * np.log10(fit.a_sat) == pytest.approx(
        measured["p_out_db"], abs=0.1
    )


def test_receiver_imperfections_of_the_simulated_chain_have_the_stated_size():
    wave = bench.probe_wave("gaussian", 2048, _rng(44))
    x = 0.05 * wave.x
    base = dict(amp=pa.Linear(), x_sat=1.0, path=1.0 + 0j)
    clean = bench.Chain(**base).run(x, _rng(45), periods=4, random_start=False)
    # phase noise: root-mean-square phase of the capture against the clean one
    noisy = bench.Chain(**base, phase_noise_deg=2.0).run(x, _rng(45), periods=4, random_start=False)
    big = np.abs(clean) > 0.02
    phase = np.angle(noisy[big] * np.conj(clean[big]))
    assert np.rad2deg(np.sqrt(np.mean(phase**2))) == pytest.approx(2.0, rel=0.25)
    # image and offset
    img = bench.Chain(**base, image_db=30.0, dc_offset=0.01 + 0.02j).run(
        x, _rng(45), periods=4, random_start=False
    )
    np.testing.assert_allclose(img, clean + 10 ** (-1.5) * np.conj(clean) + 0.01 + 0.02j)
    # converter: 8 bits at this level leave a quantisation floor near the textbook value
    coarse = bench.Chain(**base, adc_bits=8).run(x, _rng(45), periods=4, random_start=False)
    err = np.mean(np.abs(coarse - clean) ** 2)
    assert err == pytest.approx(2 * (2.0**-7) ** 2 / 12, rel=0.1)
    # the transmit converter quantises the buffer in the same way
    sent = bench.Chain(**base, dac_bits=8).run(x, _rng(45), periods=4, random_start=False)
    assert np.mean(np.abs(sent - clean) ** 2) == pytest.approx(2 * (2.0**-7) ** 2 / 12, rel=0.1)
    # transmitter off: only the receiver contributions remain
    off = bench.Chain(**base, rx_noise=0.01).run(x, _rng(46), periods=4, transmit=False)
    assert off.size == clean.size
    assert np.mean(np.abs(off) ** 2) == pytest.approx(1e-4, rel=0.1)


def test_transmitter_compression_and_noise_enter_before_the_amplifier():
    wave = bench.probe_wave("gaussian", 4096, _rng(47))
    x = 0.1 * wave.x
    base = dict(amp=pa.Linear(), x_sat=1.0, path=1.0 + 0j)
    ideal = bench.metrics(bench.Chain(**base).run(x, _rng(48), periods=1), wave)["aclr_db"]
    bent = bench.metrics(bench.Chain(**base, tx_c3=2.0).run(x, _rng(48), periods=1), wave)
    # the probe itself leaks at about -52 dB: its pulse is cut after 12 symbols
    assert 50.0 < ideal < 55.0
    assert bent["aclr_db"] == pytest.approx(40.5, abs=1.0)
    # the compression saturates: a full-scale sample comes out at 1 / sqrt(1 + 2 c3), not folded
    one = bench.Chain(**base, tx_c3=50.0).run(np.ones(64, complex), _rng(48), periods=1)
    assert np.abs(one).max() == pytest.approx(1 / np.sqrt(101.0), rel=1e-9)
    hiss = bench.metrics(bench.Chain(**base, tx_noise_db=-30.0).run(x, _rng(48), periods=4), wave)
    # white noise 30 dB below the signal over the sampled band: the adjacent channel holds the
    # share (1 + rolloff) / sps of it
    assert hiss["aclr_db"] == pytest.approx(30.0 - 10 * np.log10(1.25 / 8), abs=0.5)


def test_compression_point_of_a_rapp_amplifier_without_a_fit():
    chain = bench.Chain(pa.Rapp(2.0), x_sat=0.1, path=0.5 + 0j)
    wave = bench.probe_wave("gaussian", 8192, _rng(50))
    x = 0.1 * wave.x
    curve = bench.gain_curve(x, bench.align(chain.run(x, _rng(51)), x).y, n_bins=96)
    got = bench.compression_point(curve[0], curve[1])
    # 1 dB compression of Rapp s = 2: (1 + r^4)^(-1/4) = 10^(-1/20), r = 0.8745 of saturation
    assert got["r_in"] == pytest.approx(0.8745 * 0.1, rel=0.01)
    assert got["r_out"] == pytest.approx(0.8745 * 10 ** (-1 / 20) * 0.5, rel=0.01)
    assert got["gain"] == pytest.approx(5.0, rel=2e-3)
    low = 0.01 * wave.x
    curve = bench.gain_curve(low, bench.align(chain.run(low, _rng(52)), low).y)
    assert bench.compression_point(curve[0], curve[1]) is None


def test_sweep_with_a_pilot_is_free_of_gain_drift_and_referred_to_the_input():
    amp = pa.Rapp(2.0)
    wave = bench.probe_wave("ce", 2048, _rng(53))
    levels = np.arange(-24.0, -16.9, 1.0)
    steady = bench.Chain(amp, x_sat=0.1, path=0.3 + 0j)
    drifting = bench.Chain(
        amp, x_sat=0.1, path=0.3 + 0j, gain_jitter_db=1.0, phase_jitter_deg=90.0, delay=0.2
    )
    plain = bench.sweep(drifting, wave, levels, _rng(54), periods=1)
    ref = bench.sweep(steady, wave, levels, _rng(54), periods=1, pilot_dbfs=-45.0)
    got = bench.sweep(drifting, wave, levels, _rng(54), periods=1, pilot_dbfs=-45.0)
    truth = [
        10 * np.log10(np.mean(np.abs(0.1 * pa.amplify(amp, 10 ** (lv / 20) * wave.x / 0.1)) ** 2))
        for lv in levels
    ]
    # referred to the input: the output power of an amplifier with unit small-signal gain
    np.testing.assert_allclose([r["p_out_db"] for r in got], truth, atol=0.01)
    np.testing.assert_allclose([r["p_out_db"] for r in ref], truth, atol=0.01)
    np.testing.assert_allclose([r["aclr_db"] for r in got], [r["aclr_db"] for r in ref], atol=0.05)
    # the drift is visible in the pilot gain, and in the raw powers of a sweep without pilot
    drift = np.array([r["pilot_gain_db"] for r in got]) - 20 * np.log10(3.0)
    assert 0.3 < np.std(drift) < 3.0
    raw = np.array([r["p_out_db"] for r in plain]) - 20 * np.log10(3.0) - np.array(truth)
    assert np.std(raw) > 0.3
    # leakage and in-band quality do not depend on the framing
    alone = bench.sweep(steady, wave, levels, _rng(54), periods=1)
    np.testing.assert_allclose(
        [r["aclr_db"] for r in ref], [r["aclr_db"] for r in alone], atol=0.05
    )
    np.testing.assert_allclose([r["sdr_db"] for r in ref], [r["sdr_db"] for r in alone], atol=0.1)


def test_measure_frame_subtracts_the_noise_floor():
    amp = pa.Rapp(2.0)
    wave = bench.probe_wave("gaussian", 4096, _rng(55))
    clean = bench.Chain(amp, x_sat=0.1, path=0.3 + 0j)
    # noise 20 dB below the saturation output; four periods are averaged coherently
    noisy = bench.Chain(amp, x_sat=0.1, path=0.3 + 0j, rx_noise=0.03)
    kw = dict(periods=4, pilot_dbfs=-40.0)
    truth = bench.sweep(clean, wave, [-23.0], _rng(56), **kw)[0]
    raw = bench.sweep(noisy, wave, [-23.0], _rng(56), **kw)[0]
    fixed = bench.sweep(noisy, wave, [-23.0], _rng(56), subtract_noise=True, **kw)[0]
    assert raw["aclr_db"] < truth["aclr_db"] - 0.5
    assert fixed["aclr_db"] == pytest.approx(truth["aclr_db"], abs=0.3)


def test_leak_from_transmitter_to_receiver_bends_the_measured_gain_curve():
    wave = bench.probe_wave("gaussian", 4096, _rng(60))
    x = 0.1 * wave.x
    linear = bench.Chain(pa.Linear(), x_sat=0.1, path=0.5 + 0j, leak=0.1j)
    got = bench.align(linear.run(x, _rng(61)), x)
    assert got.gain == pytest.approx(5.0 * (1 + 0.1j), rel=1e-6)
    # with a compressing amplifier the leak does not compress: at high drive the measured gain
    # no longer falls as the amplifier alone would
    amp = pa.Rapp(2.0)
    curves = {}
    for leak in (0.0, 0.1):
        chain = bench.Chain(amp, x_sat=0.1, path=0.5 + 0j, leak=leak)
        r, g, _ = bench.gain_curve(x, bench.align(chain.run(x, _rng(62)), x).y)
        curves[leak] = (r, np.abs(g))
    r, g0 = curves[0.0]
    assert np.all(curves[0.1][1] - g0 == pytest.approx(0.5, rel=0.02))


def test_sweep_frame_puts_pilot_and_probe_at_the_requested_levels():
    wave = bench.probe_wave("gaussian", 1024, _rng(63))
    fr = bench.sweep_frame(wave, -20.0, -40.0, guard=128, pilot_symbols=64)
    power = lambda v: 10 * np.log10(np.mean(np.abs(v) ** 2))  # noqa: E731
    assert power(fr.buffer[fr.payload]) == pytest.approx(-20.0, abs=1e-9)
    assert power(fr.buffer[fr.pilot]) == pytest.approx(-40.0, abs=1e-9)
    assert fr.buffer[fr.pilot].size == 64 * 8 and fr.buffer.size == (64 + 1024) * 8 + 2 * 128
    # the pilot does not depend on the probe: every level of every sweep carries the same one
    other = bench.sweep_frame(bench.probe_wave("ce", 512, _rng(64)), -10.0, -40.0, 128, 64)
    np.testing.assert_array_equal(other.buffer[other.pilot], fr.buffer[fr.pilot])


def test_measure_frame_reports_the_worse_side_of_an_asymmetric_spectrum():
    # an echo after the amplifier tilts the spectrum, so the two adjacent channels differ
    chain = bench.Chain(pa.Rapp(2.0), x_sat=0.1, path=0.3 + 0j, post_taps=(1.0, 0.5j))
    wave = bench.probe_wave("gaussian", 4096, _rng(65))
    row = bench.sweep(chain, wave, [-21.0], _rng(66), periods=1, pilot_dbfs=-40.0)[0]
    assert abs(row["aclr_lower_db"] - row["aclr_upper_db"]) > 1.0
    assert row["aclr_db"] == pytest.approx(min(row["aclr_lower_db"], row["aclr_upper_db"]))


def test_measured_curve_as_a_model_predicts_the_sweep_without_a_fitted_law():
    # an amplifier that is not a Rapp law: soft limiter with a phase shift
    chain = bench.Chain(pa.SoftLimiter(), am_pm_deg=15.0, x_sat=0.1, path=0.5 * np.exp(1j))
    probe = bench.probe_wave("gaussian", 8192, _rng(70))
    x = 0.1 * 10 ** (1 / 20) * probe.x
    r, g, count = bench.gain_curve(x, bench.align(chain.run(x, _rng(71)), x).y, n_bins=96)
    model = bench.table_chain(r, g, count)
    assert model.amp.r_max == pytest.approx(r.max())
    # the table reproduces the chain inside the measured range
    assert r.max() > 0.2
    u = np.array([0.02, 0.09, 0.15, 0.2]) * np.exp(0.3j)
    np.testing.assert_allclose(
        model.nonlinearity(u), 0.5 * np.exp(1j) * chain.nonlinearity(u / 0.1), rtol=0.02
    )
    # below a tenth of the largest amplitude the pooled small-signal gain is used
    g0 = bench.small_signal_gain(r, g, count)
    assert model.amp.complex_gain(np.array([1e-12]))[0] == pytest.approx(g0)
    # path gain over x_sat; the phase already turns a little inside the pooled range
    assert abs(g0) == pytest.approx(5.0, rel=2e-3)
    assert np.degrees(np.angle(g0 * np.exp(-1j))) == pytest.approx(0.5, abs=0.5)
    assert model.amp.r[0] == pytest.approx(0.1 * r.max())
    # beyond the last point the output amplitude stays where it was
    assert model.amp.complex_gain(np.array([4.0]))[0] == pytest.approx(g[-1] * r.max() / 2.0)
    wave = bench.probe_wave("ce", 8192, _rng(72))
    hi = 20 * np.log10(model.amp.r_max) - wave.papr_db
    predicted = bench.predict(model, wave, 24.0, lo_db=hi - 30.0, hi_db=hi)
    assert not predicted["censored"]
    rows = bench.sweep(
        chain, wave, np.arange(-26.0, -15.9, 0.5), _rng(73), periods=1, pilot_dbfs=-45.0
    )
    measured = bench.permitted_from_sweep(rows, 24.0)
    assert predicted["drive_db"] == pytest.approx(measured["level_db"], abs=0.15)
    # predicted output is in capture units; the sweep refers it to the input with the pilot gain
    small = 20 * np.log10(abs(g0))
    assert predicted["p_out_db"] - small == pytest.approx(measured["p_out_db"], abs=0.1)


def test_small_signal_gain_pools_noisy_bins_without_bias():
    # noisy bins of equal count: the complex average finds the gain, the mean magnitude does not
    rng = _rng(80)
    r = np.linspace(0.001, 1.0, 400)
    truth = 0.7 * np.exp(0.4j)
    g = truth + 2.0 * (rng.standard_normal(400) + 1j * rng.standard_normal(400)) * (r < 0.1)
    assert abs(bench.small_signal_gain(r, g) - truth) < 0.5
    assert np.mean(np.abs(g[r <= 0.1])) > 2.0
    # counts weigh the bins: a bin with all the samples decides
    count = np.where(np.arange(400) == 30, 1e9, 1.0)
    assert bench.small_signal_gain(r, g, count) == pytest.approx(g[30], rel=1e-4)
    with pytest.raises(ValueError):
        bench.small_signal_gain(np.array([1.0]), np.array([1.0 + 0j]), low=0.0)


def test_compression_point_ignores_a_noisy_bin_at_small_amplitude():
    r = np.linspace(0.01, 1.0, 100)
    gain = (3.0 / (1.0 + r**4) ** 0.25).astype(complex)  # Rapp s = 2, saturation amplitude 1
    clean = bench.compression_point(r, gain)
    gain[0] = 1.0  # the lowest bin is far off, as with few samples or with memory
    noisy = bench.compression_point(r, gain)
    assert noisy is not None
    assert noisy["r_in"] == pytest.approx(clean["r_in"], rel=0.01)
    assert clean["r_in"] == pytest.approx(10 ** (-1.16 / 20), rel=0.01)
