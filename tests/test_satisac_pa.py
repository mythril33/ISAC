import numpy as np
import pytest
from scipy.special import erfc

from satisac import pa


def _random_precoder(rng, n, m, scale):
    w = rng.standard_normal((n, m)) + 1j * rng.standard_normal((n, m))
    return scale * w / np.sqrt(np.mean(np.sum(np.abs(w) ** 2, axis=1)))


def test_rapp_is_linear_at_small_signal_and_saturates():
    amp = pa.Rapp(p=2.0, gain=3.0, a_sat=2.0)
    small = pa.amplify(amp, np.array([1e-4 + 1e-4j]))
    np.testing.assert_allclose(small, 3.0 * (1e-4 + 1e-4j), rtol=1e-9)
    large = pa.amplify(amp, np.array([1e6 * np.exp(0.3j)]))
    np.testing.assert_allclose(large, 2.0 * np.exp(0.3j), rtol=1e-9)
    assert amp.p_sat == 4.0
    # 1 dB compression: output 1 dB below linear where (gain r / a_sat)**(2p) = 10**(p/10) - 1
    r = (10 ** (0.1 * 2.0) - 1) ** (1 / 4.0) * 2.0 / 3.0
    assert abs(pa.amplify(amp, np.array([r + 0j]))[0]) == pytest.approx(3.0 * r * 10 ** (-1 / 20))


def test_rapp_tends_to_the_soft_limiter():
    x = np.array([0.3, 0.9, 1.1, 4.0]) * np.exp(1j)
    np.testing.assert_allclose(
        pa.amplify(pa.Rapp(p=400.0), x), pa.amplify(pa.SoftLimiter(), x), rtol=2e-3
    )


def test_laguerre_functions_are_orthonormal_under_the_quadrature():
    # alpha_q of the function f(x) = psi_j(x) must be delta_qj: checks nodes, weights, recurrence.
    t, w = pa._nodes(64)
    lag = pa._laguerre1(6, t)
    gram = (lag * w) @ lag.T / np.sqrt(np.outer(np.arange(7) + 1.0, np.arange(7) + 1.0))
    np.testing.assert_allclose(gram, np.eye(7), atol=1e-12)


def test_third_order_polynomial_matches_its_closed_forms():
    rng = np.random.default_rng(11)
    amp = pa.Polynomial3(1.0, -0.05 + 0.02j)
    w = _random_precoder(rng, 6, 3, 0.8)
    r_x = w @ w.conj().T
    r_y, b, c_d = pa.output_covariance(amp, r_x, qmax=5, tail="none")
    p = np.real(np.diag(r_x))
    np.testing.assert_allclose(b, amp.b1 + 2 * amp.b3 * p, atol=1e-13)
    np.testing.assert_allclose(c_d, 2 * abs(amp.b3) ** 2 * r_x * np.abs(r_x) ** 2, atol=1e-13)
    # E|y|^2 = |b1|^2 p + 4 Re(b1 conj(b3)) p^2 + 6 |b3|^2 p^3
    exact = (
        abs(amp.b1) ** 2 * p
        + 4 * np.real(amp.b1 * np.conj(amp.b3)) * p**2
        + 6 * abs(amp.b3) ** 2 * p**3
    )
    np.testing.assert_allclose(np.real(np.diag(r_y)), exact, rtol=1e-12)
    np.testing.assert_allclose(pa.output_power(amp, p), exact, rtol=1e-12)


def test_soft_limiter_closed_forms():
    amp = pa.SoftLimiter()
    p = np.array([0.1, 0.5, 1.0, 4.0])
    b_exact = 1 - np.exp(-1 / p) + 0.5 * np.sqrt(np.pi / p) * erfc(1 / np.sqrt(p))
    out_exact = p * (1 - np.exp(-1 / p))
    # The clipper has a kink, so Gauss-Laguerre converges slowly: per-cent accuracy only.
    np.testing.assert_allclose(pa.bussgang_gain(amp, p, order=200), b_exact, rtol=5e-3)
    np.testing.assert_allclose(pa.output_power(amp, p, order=200), out_exact, rtol=5e-3)


def test_linear_amplifier_has_no_distortion():
    rng = np.random.default_rng(5)
    w = _random_precoder(rng, 5, 2, 1.3)
    r_x = w @ w.conj().T
    r_y, b, c_d = pa.output_covariance(pa.Linear(gain=2.0), r_x)
    np.testing.assert_allclose(b, 2.0)
    np.testing.assert_allclose(c_d, 0.0, atol=1e-12)
    np.testing.assert_allclose(r_y, 4.0 * r_x, rtol=1e-12)


@pytest.mark.parametrize("ibo_db", [-10.0, 0.0, 3.0, 8.0])  # -10: drive 10 dB above saturation
def test_rapp_output_covariance_matches_monte_carlo(ibo_db):
    rng = np.random.default_rng([20261222, int(abs(ibo_db))])
    amp = pa.Rapp(p=2.0)
    w = _random_precoder(rng, 6, 3, 10 ** (-ibo_db / 20))
    r_x = w @ w.conj().T
    mc, b_mc = pa.simulate_output_covariance(amp, w, 300_000, rng)
    r_y, b, c_d = pa.output_covariance(amp, r_x, qmax=16)
    assert np.linalg.norm(r_y - mc) / np.linalg.norm(mc) < 6e-3
    np.testing.assert_allclose(b, b_mc, atol=4e-3)
    # the distortion covariance is positive semidefinite and r_y carries the exact output powers
    assert np.linalg.eigvalsh(c_d).min() > -1e-12
    np.testing.assert_allclose(
        np.real(np.diag(r_y)), pa.output_power(amp, np.real(np.diag(r_x))), rtol=1e-12
    )


def test_series_truncation_error_decreases_and_tail_keeps_the_trace():
    rng = np.random.default_rng(8)
    amp = pa.Rapp(p=2.0)
    w = _random_precoder(rng, 5, 2, 1.0)  # 0 dB input back-off
    r_x = w @ w.conj().T
    exact = np.sum(pa.output_power(amp, np.real(np.diag(r_x))))
    missing = []
    for q in (2, 6, 18):
        r_none = pa.output_covariance(amp, r_x, qmax=q, tail="none")[0]
        r_diag = pa.output_covariance(amp, r_x, qmax=q, tail="diagonal")[0]
        missing.append(1 - np.real(np.trace(r_none)) / exact)
        assert np.real(np.trace(r_diag)) == pytest.approx(exact, rel=1e-12)
    assert missing[0] > missing[1] > missing[2] >= 0
    assert missing[2] < 1e-5
    with pytest.raises(ValueError):
        pa.output_covariance(amp, r_x, tail="other")


def test_fully_correlated_inputs_give_a_fully_coherent_output():
    # One stream: every element sees the same envelope, so the output is rank one and the beam
    # gain equals n times the per-element output power.
    amp = pa.Rapp(p=3.0)
    n = 8
    w = np.exp(1j * np.linspace(0, 5, n))[:, None] * 0.9
    r_y, _, _ = pa.output_covariance(amp, w @ w.conj().T, qmax=40)
    a = w[:, 0] / np.linalg.norm(w)
    assert np.real(a.conj() @ r_y @ a) == pytest.approx(n * pa.output_power(amp, 0.81), rel=2e-4)


def test_unused_elements_do_not_break_the_covariance():
    amp = pa.Rapp()
    w = np.array([[0.5], [0.0], [0.3j]])
    r_y, b, c_d = pa.output_covariance(amp, w @ w.conj().T)
    assert np.all(np.isfinite(r_y)) and np.all(np.isfinite(b))
    assert abs(r_y[1, 1]) < 1e-20


def test_output_covariance_is_differentiable_with_jax():
    jax = pytest.importorskip("jax")
    jax.config.update("jax_enable_x64", True)
    jnp = jax.numpy
    amp = pa.Rapp(p=2.0)
    rng = np.random.default_rng(2)
    w0 = _random_precoder(rng, 4, 2, 0.9)
    a = np.exp(1j * rng.uniform(0, 6, 4))

    def gain(wr, wi, xp):
        w = wr + 1j * wi
        r_y = pa.output_covariance(amp, w @ xp.conj(w).T, qmax=8, xp=xp)[0]
        return xp.real(xp.conj(a) @ r_y @ a)

    g_r = jax.grad(lambda wr: gain(wr, jnp.asarray(w0.imag), jnp))(jnp.asarray(w0.real))
    eps = 1e-6
    d = np.zeros_like(w0.real)
    d[1, 0] = eps
    num = (gain(w0.real + d, w0.imag, np) - gain(w0.real - d, w0.imag, np)) / (2 * eps)
    assert float(g_r[1, 0]) == pytest.approx(num, rel=1e-5)
    assert float(gain(jnp.asarray(w0.real), jnp.asarray(w0.imag), jnp)) == pytest.approx(
        gain(w0.real, w0.imag, np), rel=1e-12
    )


def test_mean_envelope_matches_closed_form_and_monte_carlo():
    p = np.array([0.1, 1.0, 10.0])
    np.testing.assert_allclose(pa.mean_envelope(pa.Linear(), p), np.sqrt(np.pi * p) / 2, rtol=1e-12)
    rng = np.random.default_rng(20261223)
    amp = pa.Rapp(2.0)
    z = (rng.standard_normal(400_000) + 1j * rng.standard_normal(400_000)) / np.sqrt(2)
    for value in p:
        mc = np.mean(np.abs(pa.amplify(amp, np.sqrt(value) * z)))
        assert float(pa.mean_envelope(amp, np.asarray(value))) == pytest.approx(mc, rel=3e-3)
    # Jensen: the mean envelope is below the root of the mean power
    assert np.all(pa.mean_envelope(amp, p) < np.sqrt(pa.output_power(amp, p)))


def test_hard_limiter_cross_correlation_matches_its_closed_form():
    """All orders of the series at once: a heavily overdriven limiter is a hard limiter, whose
    output cross-correlation for circular Gaussian inputs is (pi/4) rho 2F1(1/2, 1/2; 2; |rho|^2).

    The terms with q >= 2 carry |rho|^(2q); at |rho| = 0.9 they add 0.04 to a value of 0.82, so a
    wrong exponent is far outside the tolerance (which is set by the quadrature at this drive).
    """
    from scipy.special import hyp2f1

    amp = pa.SoftLimiter()
    for rho in (0.3, 0.7 * np.exp(0.9j), 0.9 * np.exp(-2.0j)):
        r_x = 300.0 * np.array([[1.0, rho], [np.conj(rho), 1.0]])
        r_y, _, _ = pa.output_covariance(amp, r_x, qmax=40, order=96, tail="none")
        exact = np.pi / 4 * rho * hyp2f1(0.5, 0.5, 2.0, abs(rho) ** 2)
        assert abs(r_y[0, 1] - exact) < 2.5e-3
        first_two = np.pi / 4 * rho * (1.0 + abs(rho) ** 2 / 8)
        if abs(rho) > 0.8:
            assert abs(exact - first_two) > 0.03  # the higher orders matter in this case


def test_quadrature_order_that_overflows_is_refused():
    with pytest.raises(ValueError, match="too large"), np.errstate(all="ignore"):
        pa.output_power(pa.Rapp(2.0), np.array([0.5]), order=400)
    assert np.isfinite(pa.output_power(pa.Rapp(2.0), np.array([0.5]), order=250)).all()
    # the rule of the mean envelope (DC load) has its own nodes and its own guard
    with pytest.raises(ValueError, match="too large"), np.errstate(all="ignore"):
        pa.mean_envelope(pa.Rapp(2.0), np.array([0.5]), order=400)
    assert pa.mean_envelope(pa.Rapp(2.0), np.array([0.5]), order=250) == pytest.approx(
        pa.mean_envelope(pa.Rapp(2.0), np.array([0.5])), rel=1e-6
    )
