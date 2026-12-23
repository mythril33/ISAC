import numpy as np
import pytest

from satisac import metrics, pa, symbols
from satisac.array import UPA
from satisac.evaluate import evaluate, evaluate_monte_carlo
from satisac.scenario import Scenario


def _scenario(amp, n_sense=1):
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = np.array([[0.0, 0.0], [2 * bw, 0.0], [0.0, 1.5 * bw]])
    return Scenario(arr, users, np.array([0.05, 0.08, 0.04]), np.array([[bw, bw]]), amp, n_sense)


def _precoder(scn, scale, rng):
    a = scn.array.steering(np.vstack([scn.user_u, scn.target_u])).T
    noise = rng.standard_normal(a.shape) + 1j * rng.standard_normal(a.shape)
    return scale * a / 4 + 0.02 * noise


def test_scenario_channel_convention():
    scn = _scenario(pa.Linear())
    assert (scn.n, scn.k, scn.t, scn.n_streams) == (16, 3, 1, 4)
    # A conjugate beam towards user 0 with unit total power gives SNR n * g_0.
    y = scn.array.steering(scn.user_u[0]) / 4
    assert abs(scn.hh[0] @ y) ** 2 == pytest.approx(16 * 0.05)
    with pytest.raises(ValueError):
        Scenario(scn.array, scn.user_u, np.array([1.0]), scn.target_u, scn.amp)
    with pytest.raises(ValueError):
        Scenario(scn.array, np.array([[0.9, 0.9]]), np.array([1.0]), scn.target_u, scn.amp)
    with pytest.raises(ValueError):
        Scenario(scn.array, scn.user_u, np.array([1.0, -1.0, 1.0]), scn.target_u, scn.amp)


def test_linear_amplifier_reduces_to_the_textbook_sinr():
    rng = np.random.default_rng(1)
    scn = _scenario(pa.Linear())
    w = _precoder(scn, 0.4, rng)
    ev = evaluate(scn, w)
    g = np.abs(scn.hh @ w) ** 2
    sinr = np.diag(g[:, :3]) / (g.sum(axis=1) - np.diag(g[:, :3]) + 1.0)
    np.testing.assert_allclose(ev.sindr, sinr, rtol=1e-12)
    np.testing.assert_allclose(ev.distortion, 0.0, atol=1e-12)
    np.testing.assert_allclose(ev.rate, np.log2(1 + sinr))
    r = w @ w.conj().T
    a = scn.a_target[0]
    assert ev.sensing_gain == pytest.approx(np.real(a.conj() @ r @ a))
    assert ev.radiated == pytest.approx(np.real(np.trace(r)))
    assert ev.min_rate == pytest.approx(ev.rate.min())
    assert ev.sum_rate == pytest.approx(ev.rate.sum())
    with pytest.raises(ValueError):
        evaluate(scn, w[:, :2])


@pytest.mark.parametrize("scale", [0.6, 1.5])
def test_analytical_evaluation_matches_time_domain_simulation(scale):
    rng = np.random.default_rng([7, int(10 * scale)])
    scn = _scenario(pa.Rapp(p=2.0))
    w = _precoder(scn, scale, rng)
    ev = evaluate(scn, w)
    mc = evaluate_monte_carlo(scn, w, 300_000, rng)
    np.testing.assert_allclose(mc.sindr, ev.sindr, rtol=8e-3)
    np.testing.assert_allclose(mc.illum_total, ev.illum_total, rtol=8e-3)
    np.testing.assert_allclose(mc.p_out, ev.p_out, rtol=8e-3)
    # decomposition identities
    np.testing.assert_allclose(ev.illum_total, ev.illum_linear + ev.illum_distortion, rtol=1e-12)
    assert ev.radiated == pytest.approx(ev.p_out.sum())
    assert np.all(ev.p_out < 1.0)  # no element exceeds its saturation power
    assert ev.sensing_gain_linear <= ev.sensing_gain


def test_back_off_definitions():
    scn = _scenario(pa.Rapp(p=2.0), n_sense=0)
    w = np.full((16, 3), 0.1 + 0j)
    ev = evaluate(scn, w)
    np.testing.assert_allclose(ev.p_in, 0.03)
    np.testing.assert_allclose(ev.ibo_db, -10 * np.log10(0.03))
    np.testing.assert_allclose(ev.obo_db, -10 * np.log10(ev.p_out))
    assert np.all(ev.obo_db > ev.ibo_db - 1e-9)  # compression: output back-off is the larger one


def test_monostatic_fim_matches_a_numerical_jacobian():
    rng = np.random.default_rng(4)
    arr = UPA(3, 4)
    n, n_snap = arr.n, 30
    y = (rng.standard_normal((n, n_snap)) + 1j * rng.standard_normal((n, n_snap))) / np.sqrt(2)
    r = y @ y.conj().T / n_snap
    u0, alpha, sigma2 = np.array([0.11, -0.07]), 0.8 - 0.5j, 0.3

    def mean(theta):
        a = arr.steering(theta[:2])
        return ((theta[2] + 1j * theta[3]) * np.outer(a.conj(), a.conj()) @ y).ravel()

    theta0 = np.array([u0[0], u0[1], alpha.real, alpha.imag])
    jac = np.zeros((n * n_snap, 4), dtype=complex)
    for i in range(4):
        e = np.zeros(4)
        e[i] = 1e-6
        jac[:, i] = (mean(theta0 + e) - mean(theta0 - e)) / 2e-6
    fim_num = 2 / sigma2 * np.real(jac.conj().T @ jac)
    fim = metrics.monostatic_fim(arr, u0, r, alpha, n_snap / sigma2)
    np.testing.assert_allclose(fim, fim_num, rtol=1e-7, atol=1e-7 * np.abs(fim_num).max())
    crb = metrics.angle_crb(arr, u0, r, alpha, n_snap / sigma2)
    np.testing.assert_allclose(crb, np.linalg.inv(fim_num)[:2, :2], rtol=1e-6)
    assert np.all(np.linalg.eigvalsh(crb) > 0)


def test_angle_crb_scales_with_illumination_and_snr():
    arr = UPA(4, 4)
    u0 = np.array([0.05, 0.02])
    a = arr.steering(u0)
    r = np.outer(a, a.conj()) / arr.n  # unit-power beam on the target
    crb = metrics.angle_crb(arr, u0, r, 1.0, 100.0)
    np.testing.assert_allclose(metrics.angle_crb(arr, u0, 4 * r, 1.0, 100.0), crb / 4, rtol=1e-9)
    np.testing.assert_allclose(metrics.angle_crb(arr, u0, r, 2.0, 25.0), crb, rtol=1e-9)
    # Isotropic illumination of the same total power gives a looser bound than the beam.
    crb_iso = metrics.angle_crb(arr, u0, np.eye(arr.n) / arr.n, 1.0, 100.0)
    assert np.trace(crb_iso) > np.trace(crb)


def test_radiation_pattern_integrates_to_the_radiated_power_for_half_wavelength_spacing():
    # For d = lambda/2 the visible region is the unit disc in u; the pattern sampled on the
    # full (ux, uy) period [-1, 1)^2 averages to tr(R).
    arr = UPA(4, 4)
    rng = np.random.default_rng(9)
    w = rng.standard_normal((16, 2)) + 1j * rng.standard_normal((16, 2))
    r = w @ w.conj().T
    g = np.arange(-1, 1, 2 / 16)
    grid = np.stack(np.meshgrid(g, g, indexing="ij"), axis=-1)
    pattern = metrics.radiation_pattern(arr, r, grid)
    assert pattern.shape == (16, 16)
    assert pattern.mean() == pytest.approx(np.real(np.trace(r)), rel=1e-10)


def test_scenario_rejects_an_amplifier_that_is_not_normalised():
    arr = UPA(2, 2)
    with pytest.raises(ValueError, match="normalised"):
        Scenario(arr, np.zeros((1, 2)), np.ones(1), np.array([[0.1, 0.0]]), pa.Rapp(2.0, gain=3.0))


def test_dc_load_is_the_mean_output_envelope():
    """Class-B law: the DC load follows E|y|, not the output power and not its square root."""
    amp = pa.Rapp(p=2.0)
    scn = _scenario(amp, n_sense=0)
    w = np.full((16, 3), 1.0 / np.sqrt(3.0) + 0j)  # every element driven at the saturation power
    ev = evaluate(scn, w)
    np.testing.assert_allclose(ev.p_in, 1.0)
    envelope = float(pa.mean_envelope(amp, np.asarray(1.0)))
    assert ev.dc_load == pytest.approx(envelope, rel=1e-9)
    assert ev.dc_load_rms == pytest.approx(float(np.sqrt(ev.p_out[0])), rel=1e-9)
    # Monte Carlo of one element, and the ordering E|y|^2 < E|y| < sqrt(E|y|^2) below saturation
    rng = np.random.default_rng(5)
    x = (rng.standard_normal(400_000) + 1j * rng.standard_normal(400_000)) / np.sqrt(2)
    assert ev.dc_load == pytest.approx(float(np.mean(np.abs(pa.amplify(amp, x)))), abs=2e-3)
    assert ev.p_out[0] + 0.05 < ev.dc_load < ev.dc_load_rms - 0.02


@pytest.mark.parametrize("scale", [0.15, 0.35])
def test_error_vector_magnitude_matches_a_symbol_rate_simulation(scale):
    """Residual of a fit on all streams over the user's own part, from 400 000 symbols."""
    scn = _scenario(pa.Rapp(2.0))
    rng = np.random.default_rng(21)
    w = scale * (rng.standard_normal((scn.n, 4)) + 1j * rng.standard_normal((scn.n, 4)))
    w[:, : scn.k] += scale * scn.hh.conj().T / np.abs(scn.hh).max()
    s = symbols.draw("gaussian", (4, 400_000), rng)
    r = scn.hh @ pa.amplify(scn.amp, w @ s)
    fit = r @ s.conj().T @ np.linalg.inv(s @ s.conj().T)
    error = np.mean(np.abs(r - fit @ s) ** 2, axis=1)
    own = np.abs(np.diagonal(fit)) ** 2
    ev = evaluate(scn, w)
    assert ev.evm.shape == (scn.k,) and ev.evm.max() > 0.01
    np.testing.assert_allclose(ev.evm, np.sqrt(error / own), rtol=0.02)
    # ideal amplifiers leave nothing, however strong the interference between the streams is
    np.testing.assert_allclose(evaluate(_scenario(pa.Linear()), w).evm, 0.0, atol=1e-6)
