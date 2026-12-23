"""Detection post-processing: link terms, detection ratio, probabilities, limits.

The step numbers are those of the verification ladder in docs/c3/DETECTION_MODEL.md, Section 8.
Steps 1, 3 to 6 and 13 are in tests/test_satisac_detect.py.
"""

import ast
import dataclasses
import importlib.util
import shutil
import sys
from pathlib import Path

import numpy as np
import pytest

from satisac import detect, link, pa, scenarios, symbols, waveform
from satisac.array import UPA, element_gain
from satisac.designs.constant_envelope import drive_for_amplitude, solve_blocks
from satisac.post import detection as det
from satisac.scenario import Scenario

SPS, SPAN, ROLLOFF = 8, 12, 0.25
TAPS = waveform.rrc_taps(SPS, SPAN, ROLLOFF)
LENGTH = 2048  # symbols of a waveform
PACKAGE = Path(detect.__file__).parent
STORED = ("R1u", "R1s", "R1x", "R2", "R2a_0.0dB", "R2a_0.5dB", "R2a_1.0dB")
SIGMAS = 4.0  # two-sided 6e-5 per comparison, 0.2 % over the 30 comparisons of step 9


def _scenario():
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = np.array([[0.0, 0.0], [1.3 * bw, 0.0]])
    targets = np.array([[0.5 * bw, -bw], [-bw, 0.4 * bw]])
    gains = np.full(2, 100.0 / arr.n**2)
    return Scenario(arr, users, gains, targets, pa.Rapp(2.0), n_sense=2)


def _gaussian(shape, seed):
    return symbols.draw("gaussian", shape, np.random.default_rng(seed))


@pytest.fixture(scope="module")
def waveforms():
    """{name: (sensing record, in-band lines of q and of R1u and R1x for the first direction)}.

    A linear precoder at a drive where the amplifiers distort, the same with clipping, and the
    constant-envelope design.
    """
    scn = _scenario()
    w = _gaussian((scn.n, scn.n_streams), 5)
    w *= np.sqrt(0.7 / np.sum(np.abs(w) ** 2, axis=1, keepdims=True))
    s = _gaussian((scn.n_streams, LENGTH), 6)
    x = waveform.shape(w @ s, SPS, TAPS)
    inputs = {
        "linear": (x, s),
        "clipped": (waveform.clip_and_filter(x, SPS, ROLLOFF, -3.0), s),
    }
    # stopped early: the comparison needs a constant-envelope waveform that carries the symbols, not
    # a converged design
    effort = {"outer_iters": 8, "inner_iters": 50}
    pooled = solve_blocks(scn, 2.0, 8, LENGTH // 8, np.random.default_rng(1), a_out=0.9, **effort)
    y = np.concatenate([b.y for b in pooled.blocks], axis=1)
    sym = np.concatenate([b.symbols for b in pooled.blocks], axis=1)
    level = drive_for_amplitude(scn.amp, 0.9) / 0.9
    inputs["constant envelope"] = (waveform.shape(level * y, SPS, TAPS), sym)
    out = {}
    for name, (x, s) in inputs.items():
        wf = waveform.evaluate_waveform(scn, x, s[: scn.k], streams=s, sensing=True)
        beam = scn.a_target[0].conj()
        rows = np.vstack(
            [beam @ pa.amplify(scn.amp, x), beam @ x, waveform.shape(s[:2], SPS, TAPS)]
        )
        lines = np.fft.fft(rows, axis=-1) / rows.shape[-1]
        lines = lines[:, np.abs(np.fft.fftfreq(rows.shape[-1], 1 / SPS)) <= (1 + ROLLOFF) / 2]
        q, users = lines[0], lines[2:]
        fit = np.linalg.lstsq(users.T, q, rcond=None)[0] @ users
        out[name] = (wf.sensing, {"q": q, "R1u": fit, "R1x": lines[1]})
    return out


def _flat_record(eta, i_ch, width=1.0, n_bins=40):
    """Record of a waveform with flat spectra over ``width`` symbol rates."""
    flat = np.full(n_bins, i_ch / n_bins)
    ref = {"eta": eta, "xi": 1.0 / width}
    ref |= {"explained": (eta * flat).tolist(), "unexplained": ((1 - eta) * flat).tolist()}
    direction = {"i_ch": i_ch, "spectrum": flat.tolist(), "references": {"R1u": ref}}
    edges = (width * (np.arange(n_bins + 1) / n_bins - 0.5)).tolist()
    return {"bin_edges": edges, "directions": [direction]}


# ---- link terms


@pytest.mark.parametrize("key", ["s8_nadir", "k8_vsat"])
def test_link_terms_against_the_link_module(key):
    payload = scenarios.REFERENCE[key][0]
    u = np.array([0.2, -0.25])
    r_t = float(link.slant_range(payload.altitude_m, link.nadir_angle(u)))
    g_e = float(element_gain(u))
    # receiver as far from the target as the satellite, with the gain of one element
    rx = det.SensingReceiver("element", float(link.db(g_e)), 3.0, 290.0, losses_db=2.0)
    echo = link.echo_element_snr(
        payload.p_sat_w, g_e, r_t, payload.wavelength, 0.7, rx.t_sys_k, 1.0, link.undb(2.0)
    )
    terms = det.link_terms(payload, rx, u, r_t, 0.7)
    assert terms.a_e == pytest.approx(float(echo), rel=1e-12)
    assert terms.symbol_rate_hz == payload.symbol_rate_hz and terms.a_ref == 0.0
    # a hundredth of the distance: 40 dB more echo, the same direct path
    near = det.link_terms(payload, rx, u, r_t / 100, 0.7)
    assert near.a_e == pytest.approx(1e4 * terms.a_e, rel=1e-12) and near.a_d == terms.a_d


def test_losses_lower_the_echo_the_direct_path_and_the_recording():
    payload, u = scenarios.S8, np.array([0.2, -0.25])
    r_t = float(link.slant_range(payload.altitude_m, link.nadir_angle(u)))
    rx = dataclasses.replace(det.S_BAND_RECEIVER, direct_gain_dbi=-10.0, reference_gain_dbi=7.0)
    lossy = det.link_terms(payload, dataclasses.replace(rx, losses_db=2.0), u, 5e3)
    for got, gain_dbi in ((lossy.a_d, -10.0), (lossy.a_ref, 7.0)):
        expected = link.element_snr(
            payload.p_sat_w,
            float(element_gain(u)),
            r_t,
            payload.wavelength,
            link.undb(gain_dbi),
            rx.t_sys_k,
            payload.symbol_rate_hz,
            link.undb(2.0),
        )
        assert got == pytest.approx(float(expected), rel=1e-12)
    clear = det.link_terms(payload, rx, u, 5e3)
    for name in ("a_e", "a_d", "a_ref"):
        assert getattr(clear, name) == pytest.approx(10**0.2 * getattr(lossy, name), rel=1e-12)


def test_receiver_constants_follow_from_their_description():
    rx = det.S_BAND_RECEIVER
    # 12 x 12 elements half a wavelength apart: 36 square wavelengths, aperture efficiency 0.6;
    # the specification gives the gain to a tenth of a decibel
    assert rx.gain_dbi == pytest.approx(10 * np.log10(4 * np.pi * 36 * 0.6), abs=0.05)
    assert rx.t_sys_k == pytest.approx(290.0 * 10**0.3, rel=1e-12)  # 3 dB, antenna at 290 K
    assert (rx.direct_gain_dbi, rx.reference_gain_dbi, rx.losses_db) == (0.0, None, 0.0)


def test_direct_path_is_the_signal_of_a_user_terminal():
    """The dish of the Ku band pointed at the satellite: the user gain per symbol of the study."""
    payload, terminal, _ = scenarios.REFERENCE["k8_vsat"]
    u = np.array([0.1, 0.2])
    rx = dataclasses.replace(det.KU_BAND_RECEIVER, direct_gain_dbi=34.3, reference_gain_dbi=24.3)
    terms = det.link_terms(payload, rx, u, 5e3)
    expected = scenarios.user_gain(payload, terminal, u)[0]
    assert rx.t_sys_k == pytest.approx(terminal.t_sys_k)
    assert terms.a_d == pytest.approx(expected, rel=1e-12)
    assert terms.a_ref == pytest.approx(expected / 10, rel=1e-12)


# ---- steps 2, 7, 8 and 11: closed-form limits

TERMS = det.LinkTerms(a_e=3e-3, a_d=0.05, a_ref=0.02, symbol_rate_hz=1.5e7)


def test_matched_receiver_and_the_bound_it_sets(waveforms):
    """Step 2."""
    for rec, _ in waveforms.values():
        for t, d in enumerate(rec["directions"]):
            matched = TERMS.a_e * 0.1 * d["i_ch"]
            assert det.gamma(rec, t, "R3", "R3", TERMS, 0.1, chi=5.0) == pytest.approx(matched)
            assert det.detection_loss_db(rec, t, "R3", "R3", TERMS) == 0.0
            for detector in (*STORED, "R3n"):
                # the exact canceller leaves the loss of coherent gain only (the echo itself is
                # below 3e-3 * 16**2 / 1.5e7 = 5e-8 of the noise per symbol)
                same = det.gamma(rec, t, detector, "R3", TERMS, 0.1)
                eta = det.coherence(rec, t, detector, TERMS.a_ref)
                assert same == pytest.approx(eta * matched, rel=1e-7) and same <= matched
                for canceller in (*STORED, "R3n"):
                    assert det.gamma(rec, t, detector, canceller, TERMS, 0.1) <= same


def test_detection_loss_is_the_distance_to_the_matched_bound(waveforms):
    """With clutter; the echo itself is negligible (5e-8 of the noise per symbol)."""
    for rec, _ in waveforms.values():
        matched = TERMS.a_e * 0.1 * rec["directions"][0]["i_ch"]
        for pair in (("R1u", "R1u"), ("R1x", "R3n"), ("R3n", "R3n")):
            losses = [det.detection_loss_db(rec, 0, *pair, TERMS, chi) for chi in (0.0, 2.0)]
            for loss, chi in zip(losses, (0.0, 2.0), strict=True):
                ratio = det.gamma(rec, 0, *pair, TERMS, 0.1, chi)
                assert loss == pytest.approx(10 * np.log10(matched / ratio), abs=1e-6)
            assert losses[1] > losses[0]


def test_the_smallest_ratio_is_taken_over_the_directions(waveforms):
    rec, _ = waveforms["linear"]
    terms = [TERMS, dataclasses.replace(TERMS, a_e=2.0, a_d=0.5)]
    values = [det.gamma(rec, t, "R1u", "R3n", terms[t], 0.1) for t in (0, 1)]
    assert det.smallest_gamma(rec, "R1u", "R3n", terms, 0.1) == min(values)
    # a sweep over the direct path gives one value per level
    sweep = [dataclasses.replace(term, a_d=np.array([0.0, 0.5])) for term in terms]
    got = det.smallest_gamma(rec, "R1u", "R3n", sweep, 0.1)
    assert got.shape == (2,) and got[1] < got[0]
    with pytest.raises(ValueError):
        det.smallest_gamma(rec, "R1u", "R3n", terms[:1], 0.1)


def test_strong_echo_without_direct_path():
    """Step 7: per symbol, eta S / (1 + (1 - eta) S)."""
    eta, i_ch = 0.8, 50.0
    rec = _flat_record(eta, i_ch)
    for snr in (0.1, 3.0, 1e6):
        terms = det.LinkTerms(snr * 1e7 / i_ch, 0.0, 0.0, 1e7)
        got = det.gamma(rec, 0, "R1u", "R1u", terms, 1e-7)
        assert got == pytest.approx(eta * snr / (1 + (1 - eta) * snr), rel=1e-12)
    assert got == pytest.approx(eta / (1 - eta), rel=1e-5)  # the signal-to-distortion ratio


def test_strong_direct_path_cancels_the_illumination(waveforms):
    """Step 8: more illumination of the same shape changes nothing."""
    chi, t_int = 2.0, 0.01
    strong = dataclasses.replace(TERMS, a_d=1e8)
    for rec, _ in waveforms.values():
        louder = {**rec, "directions": [_scaled(d, 7.0) for d in rec["directions"]]}
        ref = rec["directions"][0]["references"]["R1u"]
        limit = strong.a_e * t_int / (strong.a_d * (1 + chi))
        limit *= ref["eta"] / _floor_per_direct(rec, "R1u")
        for r in (rec, louder):
            assert det.gamma(r, 0, "R1u", "R1u", strong, t_int, chi) == pytest.approx(limit, 1e-6)


def _floor_per_direct(rec, name):
    """``(1 - eta) xi`` of a stored reference in the first direction, from its binned spectra."""
    d = rec["directions"][0]
    p, e = (np.array(d["references"][name][part]) for part in ("explained", "unexplained"))
    width = 1.25 / detect.N_BINS  # symbol rates
    return np.sum(p * e) / p.sum() / d["i_ch"] / width


def _scaled(direction, factor):
    refs = {
        name: ref | {part: [factor * v for v in ref[part]] for part in ("explained", "unexplained")}
        for name, ref in direction["references"].items()
    }
    spectrum = [factor * v for v in direction["spectrum"]]
    return {"i_ch": factor * direction["i_ch"], "spectrum": spectrum, "references": refs}


def test_critical_level_is_where_the_floor_equals_the_noise(waveforms):
    for rec, _ in waveforms.values():
        i_ch = rec["directions"][0]["i_ch"]
        for pair in (("R1u", "R1u"), ("R1s", "R3n"), ("R3n", "R3n")):
            level = det.critical_direct_level(rec, 0, *pair, a_ref=TERMS.a_ref)
            at = dataclasses.replace(TERMS, a_d=level / i_ch / 3.0)  # clutter: twice the direct
            assert det.floor(rec, 0, *pair, at, chi=2.0) == pytest.approx(1.0, rel=1e-12)
        assert det.critical_direct_level(rec, 0, "R1u", "R3") == np.inf


def test_recorded_reference_limits(waveforms):
    """Step 11."""
    for rec, _ in waveforms.values():
        i_ch = rec["directions"][0]["i_ch"]
        for rho in (0.1, 1.0, 20.0):
            # a_ref for the ratio rho in the occupied band, 1.25 symbol rates wide
            quiet = dataclasses.replace(TERMS, a_d=0.0, a_ref=1.25 * rho / i_ch)
            assert det.reference_snr(rec, 0, quiet.a_ref) == pytest.approx(rho)
            loss = det.detection_loss_db(rec, 0, "R3n", "R3n", quiet)
            assert loss == pytest.approx(10 * np.log10(1 + 1 / rho), rel=1e-12)
            if rho == 1.0:
                assert loss == pytest.approx(3.0103, abs=1e-4)
        good = dataclasses.replace(TERMS, a_ref=1e12)
        for detector in ("R3", "R1u"):
            exact = det.gamma(rec, 0, detector, "R3", good, 0.1)
            assert det.gamma(rec, 0, detector, "R3n", good, 0.1) == pytest.approx(exact, rel=1e-6)
        exact = det.gamma(rec, 0, "R3", "R3", good, 0.1)
        assert det.gamma(rec, 0, "R3n", "R3n", good, 0.1) == pytest.approx(exact, rel=1e-6)
        # no reference antenna: nothing is cancelled and nothing can be correlated
        none = dataclasses.replace(TERMS, a_ref=0.0)
        assert det.gamma(rec, 0, "R3n", "R3n", none, 0.1) == 0.0
        assert det.coherence(rec, 0, "R3n", 0.0) == 0.0


def test_overlap_comes_from_the_binned_spectra_for_every_pair(waveforms):
    for rec, _ in waveforms.values():
        d = rec["directions"][0]
        for name in STORED:
            ref = d["references"][name]
            assert det.stored_overlap(rec, 0, name) == ref["xi"]
            if name == "R2":  # exact: nothing is left
                assert ref["xi"] == 0.0 and det.unexplained_overlap(rec, 0, name, name) == 0.0
                assert det.critical_direct_level(rec, 0, name, name) == np.inf
                continue
            got = det.unexplained_overlap(rec, 0, name, name)
            assert got == pytest.approx(_floor_per_direct(rec, name), rel=1e-12)
            # the diagnostic does not enter, nor does the rounding of a stored eta near one
            changed = {**ref, "xi": 9.0, "eta": round(ref["eta"], 4)}
            other = {**d, "references": {**d["references"], name: changed}}
            other = {**rec, "directions": [other]}
            assert det.unexplained_overlap(other, 0, name, name) == got


def test_residual_of_a_recorded_reference_has_the_stated_spectrum():
    """The closed form of the overlap for a non-flat waveform, against the defining sums.

    p = q + w and e = (1 - eta) q - eta w with independent q and w: the spectra add in power.
    """
    rec = _flat_record(0.9, 4.0, width=1.25, n_bins=10)
    q = np.array([0.0, 1.0, 5.0, 6.0, 8.0, 8.0, 6.0, 5.0, 1.0, 0.0]) / 10.0
    rec["directions"][0]["spectrum"] = q.tolist()
    a_ref = 0.6
    w = np.full(10, 0.125 / a_ref)  # noise power in a bin of 1/8 symbol rate, in units of a_ref
    eta = 4.0 / (4.0 + w.sum())
    p, e = q + w, (1 - eta) ** 2 * q + eta**2 * w
    assert e.sum() == pytest.approx((1 - eta) * 4.0)
    expected = np.sum(p * e) / 0.125 / p.sum() / 4.0  # (1 - eta) xi = e.sum() / 4 times xi
    got = det.unexplained_overlap(rec, 0, "R3n", "R3n", a_ref)
    assert got == pytest.approx(expected, rel=1e-12)


# ---- step 9: Monte Carlo of the full receiver

TRIALS = 6000
# The simulated ratio is |mean of the output with echo|^2 / mean |output without echo|^2. Behind
# the correlator thermal noise is complex Gaussian, so its power is exponential with a relative
# standard deviation of one: the noise estimate scatters by 1 / sqrt(TRIALS). The numerator adds
# sqrt(2 / (Gamma TRIALS)). The tolerance is SIGMAS times the root sum square, 0.22 dB for large
# Gamma. That noise-only runs do scatter by this amount is tested on their own below; the value is
# fixed by it and does not use any comparison with the formula.
#
# With a recorded reference the overlap comes from binned spectra. The lines of q in a bin scatter
# like exponential variables around their mean and occur in the reference and in the residual:
# the smoothing over the n lines of a bin leaves a relative error of up to 1/n of the floor.
LINES_PER_BIN = 1.25 * LENGTH / detect.N_BINS


def _tolerance_db(expected, recorded):
    scatter = np.sqrt((1.0 + 2.0 / expected) / TRIALS)
    return 10 * np.log10(1.0 + SIGMAS * scatter + (1.0 / LINES_PER_BIN if recorded else 0.0))


def _receiver_outputs(lines, pairs, a_d, a_ref, echo, trials, seed, batch=250):
    """Outputs without and with echo, {pair: (z0, z1)}, of the receiver for random delays.

    ``lines`` are the spectral lines of the periodic waveform and of the stored references inside
    the occupied band; inner products over lines equal those over time samples (Parseval). Each
    line of each antenna has noise of unit power, so the noise in one symbol rate is ``LENGTH``.
    The tested delay is a random number of samples at least 16 symbols away from the direct path;
    ``echo`` is ``a_e T``. The least-squares canceller and the correlator are applied to the
    received signal; outputs are divided by the norm of the detector reference.
    """
    rng = np.random.default_rng(seed)
    lines = {name: v.astype(np.complex64) for name, v in lines.items()}
    q = lines["q"]
    m = LENGTH * SPS
    freq = np.fft.fftfreq(m, 1 / m).astype(int)
    freq = freq[np.abs(freq) <= (1 + ROLLOFF) / 2 * LENGTH]
    ramp = np.exp(-2j * np.pi * np.arange(m) / m).astype(np.complex64)

    def noise():
        z = rng.standard_normal((batch, 2 * q.size), dtype=np.float32)
        return z.view(np.complex64) / np.float32(np.sqrt(2.0))

    out = {pair: ([], []) for pair in pairs}
    for _ in range(trials // batch):
        delay = rng.integers(16 * SPS, m - 16 * SPS, batch)
        shift = ramp[np.outer(delay, freq) % m]
        without = np.float32(np.sqrt(a_d * LENGTH)) * q + noise()
        received = (without, without + np.float32(np.sqrt(echo)) * shift * q)
        refs = {name: np.broadcast_to(v, shift.shape) for name, v in lines.items()}
        refs["R3"] = refs["q"]
        if any("R3n" in pair for pair in pairs):
            refs["R3n"] = np.float32(np.sqrt(a_ref * LENGTH)) * q + noise()
        for (detector, canceller), store in out.items():
            c, p = refs[canceller], refs[detector]
            for r, z in zip(received, store, strict=True):
                gain = np.sum(c.conj() * r, axis=1) / np.sum(np.abs(c) ** 2, axis=1)
                r = r - gain[:, None] * c
                value = np.sum((shift * p).conj() * r, axis=1)
                z.append(value / np.linalg.norm(p, axis=1))
    return {pair: tuple(np.concatenate(z) for z in store) for pair, store in out.items()}


def test_noise_only_runs_scatter_as_the_tolerance_assumes(waveforms):
    """Noise alone behind the exact canceller: mean power one, relative scatter 1/sqrt(trials)."""
    batches, trials = 40, 250
    _, lines = waveforms["linear"]
    pair = ("R3", "R3")
    z = _receiver_outputs(lines, [pair], 0.0, 0.0, 0.0, batches * trials, 20)[pair][0]
    power = np.mean(np.abs(z.reshape(batches, trials)) ** 2, axis=1)
    scatter = np.std(power, ddof=1) * np.sqrt(trials)
    assert abs(scatter - 1.0) < SIGMAS / np.sqrt(2 * (batches - 1))
    assert abs(np.mean(power) - 1.0) < SIGMAS / np.sqrt(batches * trials)


PAIRS = [("R1u", "R1u"), ("R1x", "R1x"), ("R3n", "R3n"), ("R1u", "R3n"), ("R3", "R3")]


@pytest.mark.parametrize("name", ["linear", "clipped", "constant envelope"])
@pytest.mark.parametrize("direct, recorded", [(10.0, 2.0), (100.0, 30.0)])
def test_full_receiver_against_the_formula(waveforms, name, direct, recorded):
    """Step 9, and the comparison of step 12 with the second-order level.

    ``direct`` and ``recorded`` are the direct-path ratios per symbol in the echo antenna and in
    the reference antenna. The matched receiver has Gamma = 50, 0.02 per symbol, so that the
    unexplained part of the echo itself is negligible.
    """
    rec, lines = waveforms[name]
    i_ch, matched, t_int = rec["directions"][0]["i_ch"], 50.0, 1.0
    # Rs T symbols are far more than the simulated block: the block shows no self-noise of the
    # echo, because the unexplained part is orthogonal to the reference at the exact delay
    terms = det.LinkTerms(matched / i_ch / t_int, direct / i_ch, recorded / i_ch, 1e9)
    out = _receiver_outputs(
        lines, PAIRS, terms.a_d, terms.a_ref, terms.a_e * t_int, TRIALS, [21, int(direct)]
    )
    for (detector, canceller), (z0, z1) in out.items():
        expected = det.gamma(rec, 0, detector, canceller, terms, t_int)
        simulated = np.abs(np.mean(z1)) ** 2 / np.mean(np.abs(z0) ** 2)
        tolerance = _tolerance_db(expected, "R3n" in (detector, canceller))
        difference = 10 * np.log10(simulated / expected)
        assert abs(difference) < tolerance, (detector, canceller, difference, tolerance)
        if detector != "R3":  # the exact waveform is more than data and a recording
            data = "R1x" if detector == "R1x" else "R1u"
            level = det.second_order_level(rec, 0, terms, t_int, data)
            assert simulated < level * 10 ** (tolerance / 10)


def test_strong_direct_path_with_a_residual_correlated_at_short_delays(waveforms):
    """Step 9 at 33 dB of direct path: constant envelope, amplifier inputs as the reference.

    What the inputs leave is correlated with them within a few symbols of zero delay. The stored
    overlap averages over these delays too; the target is at least 16 symbols away. The tolerance
    is that of step 9 with the term for binned spectra.
    """
    rec, lines = waveforms["constant envelope"]
    d, matched, direct = rec["directions"][0], 50.0, 10**3.3
    pair = ("R1x", "R1x")
    terms = det.LinkTerms(matched / d["i_ch"], direct / d["i_ch"], 0.0, 1e9)
    z0, z1 = _receiver_outputs(lines, [pair], terms.a_d, 0.0, terms.a_e, TRIALS, 22)[pair]
    simulated = np.abs(np.mean(z1)) ** 2 / np.mean(np.abs(z0) ** 2)
    binned = det.gamma(rec, 0, *pair, terms, 1.0)
    ref = d["references"]["R1x"]
    stored = matched * ref["eta"] / (1.0 + direct * (1.0 - ref["eta"]) * ref["xi"])
    tolerance = _tolerance_db(binned, True)
    assert abs(10 * np.log10(simulated / binned)) < tolerance
    assert 10 * np.log10(simulated / stored) > tolerance


# ---- step 10: detection probability


def test_probability_without_target_and_required_ratios():
    for pfa in (1e-2, 1e-6):
        assert det.pd_swerling0(0.0, pfa) == pytest.approx(pfa, rel=1e-9)
        assert det.pd_swerling1(0.0, pfa) == pytest.approx(pfa, rel=1e-9)
    # the values of Section 5, given there to a hundredth of a decibel
    assert link.db(det.required_gamma(0.9, 1e-6)) == pytest.approx(13.18, abs=0.0051)
    swerling1 = det.required_gamma(0.9, 1e-6, "swerling1")
    assert link.db(swerling1) == pytest.approx(21.14, abs=0.0051)
    assert swerling1 == pytest.approx(np.log(1e-6) / np.log(0.9) - 1, rel=1e-9)
    with pytest.raises(ValueError):
        det.required_gamma(1e-7, 1e-6)


def test_probability_against_simulated_threshold_crossings():
    n, pfa = 400_000, 1e-3
    noise = _gaussian((n,), 30)
    fading = _gaussian((n,), 31)
    phase = np.exp(2j * np.pi * np.random.default_rng(32).random(n))
    for gamma in (0.0, 2.0, 8.0):
        cases = {det.pd_swerling0: phase, det.pd_swerling1: fading}
        for probability, target in cases.items():
            hits = np.mean(np.abs(np.sqrt(gamma) * target + noise) ** 2 > -np.log(pfa))
            expected = probability(gamma, pfa)
            assert abs(hits - expected) < SIGMAS * np.sqrt(expected * (1 - expected) / n)


# ---- step 12: second-order level


def test_level_of_a_single_antenna_with_flat_spectra():
    """The data term is the known-waveform formula; the rest is what the direct path reveals."""
    eta, i_ch, direct = 0.75, 30.0, 12.0
    rec = _flat_record(eta, i_ch)
    terms = det.LinkTerms(2.0, direct / i_ch, 0.0, 1e12)
    rho = (1 - eta) * direct
    first = det.gamma(rec, 0, "R1u", "R1u", terms, 1.0)
    second = 2.0 * i_ch * (1 - eta) * rho / (1 + rho) ** 2
    level = det.second_order_level(rec, 0, terms, 1.0)
    assert level == pytest.approx(first + second, rel=1e-9)
    # nothing received from the satellite: the explained part of the echo is left
    quiet = dataclasses.replace(terms, a_d=0.0)
    assert det.second_order_level(rec, 0, quiet, 1.0) == pytest.approx(2.0 * eta * i_ch)
    # a perfect recording: the matched bound
    good = dataclasses.replace(terms, a_ref=1e12)
    assert det.second_order_level(rec, 0, good, 1.0) == pytest.approx(2.0 * i_ch, rel=1e-6)


@pytest.mark.parametrize("a_ref, a_d", [(0.0, 0.3), (0.2, 0.0), (0.4, 1.5)])
def test_level_is_the_fisher_information_of_the_echo_amplitude(a_ref, a_d):
    """Discretised two-channel Gaussian model in the time domain, no closed form used.

    z0 = b0 f + w0, z1 = (b1 + alpha D) f + w1 with a known mean f_L, a random part of f with a
    circulant covariance and the circular delay D. The information on the real part of alpha is
    2 Gamma / |alpha|^2, and real and imaginary part are uncoupled.
    """
    n, n_bins, width = 64, 8, 1.25  # samples at the occupied bandwidth, 8 spectral lines per bin
    n_symbols = n / width
    rng = np.random.default_rng(40)
    s_l, s_d = rng.uniform(0.5, 2.0, n_bins), rng.uniform(0.1, 1.0, n_bins)
    ref = {"explained": s_l.tolist(), "unexplained": s_d.tolist()}
    direction = {"i_ch": float(np.sum(s_l + s_d)), "references": {"R1u": ref}}
    edges = (width * (np.arange(n_bins + 1) / n_bins - 0.5)).tolist()
    rec = {"bin_edges": edges, "directions": [direction]}

    per_line = n // n_bins
    k = np.arange(n) - n // 2
    basis = np.exp(2j * np.pi * np.outer(np.arange(n), k) / n) / np.sqrt(n)  # unitary
    known = basis @ (
        np.sqrt(np.repeat(s_l, per_line) / per_line) * np.exp(2j * np.pi * rng.random(n))
    )
    random = (basis * np.repeat(s_d, per_line) / per_line) @ basis.conj().T
    # 12 samples: the terms that rotate with twice the delay cancel within every bin
    delay = np.roll(np.eye(n), 12, axis=0)
    b0, b1 = np.sqrt(a_ref * n_symbols), np.sqrt(a_d * n_symbols)

    def model(alpha):
        h = np.vstack([b0 * np.eye(n), b1 * np.eye(n) + alpha * delay])
        return h @ known, h @ random @ h.conj().T + np.eye(2 * n)

    # mean linear and covariance quadratic in alpha: central differences are exact
    slopes = [
        [(up - down) / 2 for up, down in zip(model(a), model(-a), strict=True)] for a in (1.0, 1j)
    ]
    inverse = np.linalg.inv(model(0.0)[1])
    info = np.array(
        [
            [
                2 * (m1.conj() @ inverse @ m2).real + np.trace(inverse @ c1 @ inverse @ c2).real
                for m2, c2 in slopes
            ]
            for m1, c1 in slopes
        ]
    )
    terms = det.LinkTerms(1.0, a_d, a_ref, 1.0)
    level = det.second_order_level(rec, 0, terms, 1.0)
    np.testing.assert_allclose(info, 2 * level * np.eye(2), atol=1e-9 * level)


def test_level_is_not_below_the_formula_of_any_receiver_it_covers(waveforms):
    """Receivers with the data, a noisy recording, or both, over 60 dB of direct path.

    With binned spectra this is a Cauchy-Schwarz inequality; it holds up to rounding errors.
    """
    slack = 1.0 + 1e-9
    levels = 10.0 ** np.arange(-3.0, 3.1, 0.5)
    for rec, _ in waveforms.values():
        i_ch = rec["directions"][0]["i_ch"]
        terms = det.LinkTerms(1.0, levels[:, None] / i_ch, levels / i_ch, 1e12)
        top = det.second_order_level(rec, 0, terms, 1.0)
        assert top.shape == (levels.size, levels.size)
        for detector in ("R1u", "R3n"):
            for canceller in ("R1u", "R3n"):
                assert np.all(det.gamma(rec, 0, detector, canceller, terms, 1.0) <= slack * top)


# ---- cross section and integration time


def test_smallest_cross_section_solves_the_detection_formula(waveforms):
    rec, _ = waveforms["constant envelope"]
    payload = scenarios.S8
    rx = dataclasses.replace(det.S_BAND_RECEIVER, reference_gain_dbi=0.0, losses_db=5.0)
    directions = ([0.1, -0.2], [0.25, 0.1])
    need = det.required_gamma(0.9, 1e-6)
    for pair in (("R1u", "R1u"), ("R1u", "R3n"), ("R3", "R3")):
        at = [det.link_terms(payload, rx, u, 2e3) for u in directions]
        rcs = det.smallest_cross_section(rec, *pair, at, 0.1, need, chi=1.0)
        at = [det.link_terms(payload, rx, u, 2e3, rcs) for u in directions]
        got = det.smallest_gamma(rec, *pair, at, 0.1, chi=1.0)
        assert got == pytest.approx(need, rel=1e-9)
    # one symbol long: the unexplained part of the echo keeps the ratio below the required one
    at = [det.link_terms(payload, rx, u, 2e3) for u in directions]
    short = 1.0 / payload.symbol_rate_hz
    assert det.smallest_cross_section(rec, "R1u", "R1u", at, short, need) == np.inf


def test_integration_time_limits():
    # design values: 400 m/s, 38 ms and 8 ms over the channel bandwidths of 20 and 100 MHz
    assert round(1e3 * det.range_walk_limit(400.0, 20e6), 1) == 37.5
    assert round(1e3 * det.range_walk_limit(400.0, 100e6), 1) == 7.5
    # residual Doppler rate from the geometry: range differences of two fixed ground points to a
    # satellite passing overhead at the closest distances R and R + b, second derivative in time
    payload, r, b = scenarios.S8, 636e3, 5e3
    v = np.sqrt(det.MU_EARTH / (link.R_EARTH + payload.altitude_m))
    t = np.array([-0.5, 0.0, 0.5])
    diff = np.hypot(r, v * t) - np.hypot(r + b, v * t)
    rate = (diff[0] - 2 * diff[1] + diff[2]) / 0.25 / payload.wavelength
    # second order in b / R (0.8 %) is dropped in the formula, which enters as a square root
    assert det.doppler_rate_limit(payload, r, b) == pytest.approx(rate**-0.5, rel=b / r)


# ---- what the result cache depends on


def _experiments():
    name = "c3_experiments"
    if name not in sys.modules:
        path = Path(__file__).resolve().parents[1] / "scripts" / f"{name}.py"
        spec = importlib.util.spec_from_file_location(name, path)
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


def test_cache_key_skips_the_post_processing_only(tmp_path):
    code_hash = _experiments()._code_hash.__wrapped__  # without the cache of its results
    copy = tmp_path / "satisac"
    shutil.copytree(PACKAGE, copy, ignore=shutil.ignore_patterns("__pycache__"))
    before = code_hash(copy)
    assert before == code_hash()
    for name in ("detection.py", "new.py"):
        with (copy / "post" / name).open("a") as f:
            f.write("# changed\n")
    assert code_hash(copy) == before
    hashed = [p for p in sorted(copy.rglob("*.py")) if p.relative_to(copy).parts[0] != "post"]
    names = {p.relative_to(copy).as_posix() for p in hashed}
    assert {"pa.py", "detect.py", "designs/backoff.py"} <= names and len(names) > 10
    # every source file counts, and so does a new one, even with "post" in its path further down
    for path in (*hashed, copy / "designs" / "post" / "new.py", copy / "post_new.py"):
        path.parent.mkdir(exist_ok=True)
        with path.open("a") as f:
            f.write("# changed\n")
        after = code_hash(copy)
        assert after != before, path
        before = after


def test_the_hashed_part_does_not_import_the_post_processing():
    for path in PACKAGE.rglob("*.py"):
        if path.relative_to(PACKAGE).parts[0] == "post":
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            names = []
            if isinstance(node, ast.ImportFrom):
                names = [node.module or "", *(alias.name for alias in node.names)]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            assert not any("post" in name.split(".") for name in names), path
