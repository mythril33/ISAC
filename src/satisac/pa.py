"""Memoryless power amplifier models and their second-order statistics for Gaussian inputs.

An amplifier maps a complex input ``x`` to ``y = x * G(|x|**2)``. The complex gain ``G``
carries both curves of the usual description ``y = g(r) exp(j (theta + phi(r)))``:
``|G| = g(r) / r`` (AM/AM) and ``arg G = phi(r)`` (AM/PM).

For jointly circular complex Gaussian inputs ``(x_m, x_n)`` with variances ``p_m, p_n`` and
correlation coefficient ``rho = E[x_m conj(x_n)] / sqrt(p_m p_n)`` the output correlation is

    E[y_m conj(y_n)] = sum_{q >= 0} alpha_q(p_m) conj(alpha_q(p_n)) rho |rho|**(2 q),

    alpha_q(p) = sqrt(p / (q + 1)) * int_0^inf t exp(-t) G(p t) L_q^(1)(t) dt,

where ``L_q^(1)`` is the generalised Laguerre polynomial. The ``q = 0`` term is the Bussgang
(linear) part, ``alpha_0(p) = b(p) sqrt(p)`` with ``b(p) = E[y conj(x)] / p``; the terms
``q >= 1`` are the distortion, which is uncorrelated with the input.

Functions take ``xp`` (``numpy`` or ``jax.numpy``), so the same code is differentiable.
"""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from scipy.special import roots_genlaguerre

_TINY = 1e-30


@dataclass(frozen=True)
class Rapp:
    """Rapp solid-state amplifier model: smooth saturation, no AM/PM.

    ``g(r) = gain * r / (1 + (gain * r / a_sat)**(2 p))**(1 / (2 p))``. The saturation output
    power is ``a_sat**2``. ``p`` is the smoothness; ``p -> inf`` gives the soft limiter.
    """

    p: float = 2.0
    gain: float = 1.0
    a_sat: float = 1.0

    def complex_gain(self, r2, xp=np):
        # Two branches so that neither v**p nor v**-p overflows, for any input level.
        v = self.gain**2 * r2 / self.a_sat**2
        e = 1.0 / (2.0 * self.p)
        low = (1.0 + xp.minimum(v, 1.0) ** self.p) ** -e
        v_hi = xp.maximum(v, 1.0)
        high = (1.0 + v_hi**-self.p) ** -e / xp.sqrt(v_hi)
        return self.gain * xp.where(v <= 1.0, low, high)

    @property
    def p_sat(self) -> float:
        return self.a_sat**2


@dataclass(frozen=True)
class SoftLimiter:
    """Ideal clipper: linear up to the output amplitude ``a_sat`` and constant beyond."""

    gain: float = 1.0
    a_sat: float = 1.0

    def complex_gain(self, r2, xp=np):
        return xp.minimum(self.gain, self.a_sat / xp.sqrt(xp.maximum(r2, _TINY)))

    @property
    def p_sat(self) -> float:
        return self.a_sat**2


@dataclass(frozen=True)
class Polynomial3:
    """Third-order model ``y = x (b1 + b3 |x|**2)`` with complex coefficients.

    It has closed forms (``b = b1 + 2 b3 p`` and ``C_d = 2 |b3|**2 R o |R|**2``) and is used
    to check the general machinery. It does not saturate.
    """

    b1: complex = 1.0
    b3: complex = -0.1

    def complex_gain(self, r2, xp=np):
        return self.b1 + self.b3 * r2

    @property
    def p_sat(self) -> float:
        return float("inf")


@dataclass(frozen=True)
class Linear:
    """Ideal amplifier ``y = gain * x``."""

    gain: float = 1.0

    def complex_gain(self, r2, xp=np):
        return self.gain + 0.0 * r2

    @property
    def p_sat(self) -> float:
        return float("inf")


def amplify(amp, x, xp=np):
    """Pass complex samples through the amplifier."""
    return x * amp.complex_gain(xp.real(x) ** 2 + xp.imag(x) ** 2, xp)


@lru_cache(maxsize=8)
def _nodes(order: int) -> tuple[np.ndarray, np.ndarray]:
    """Gauss-Laguerre nodes and weights for the weight ``t exp(-t)`` on ``[0, inf)``."""
    t, w = roots_genlaguerre(order, 1.0)
    if not (np.all(np.isfinite(t)) and np.all(np.isfinite(w))):
        raise ValueError(
            f"quadrature order {order} is too large (the weights overflow); use <= 250"
        )
    return t, w


def _laguerre1(qmax: int, t: np.ndarray) -> np.ndarray:
    """``L_q^(1)(t)`` for ``q = 0..qmax``, shape ``(qmax + 1, t.size)`` (three-term recurrence)."""
    out = [np.ones_like(t)]
    if qmax >= 1:
        out.append(2.0 - t)
    for q in range(1, qmax):
        out.append(((2 * q + 2 - t) * out[q] - (q + 1) * out[q - 1]) / (q + 1))
    return np.stack(out)


@lru_cache(maxsize=32)
def _projection(qmax: int, order: int) -> np.ndarray:
    """Matrix ``M[q, i] = w_i L_q^(1)(t_i) / sqrt(q + 1)``, so that ``alpha = sqrt(p) M G(p t)``."""
    t, w = _nodes(order)
    return _laguerre1(qmax, t) * w / np.sqrt(np.arange(qmax + 1) + 1.0)[:, None]


def laguerre_coefficients(amp, p, qmax: int = 12, order: int = 96, xp=np):
    """Coefficients ``alpha_q(p)`` for input powers ``p``; shape ``(qmax + 1,) + p.shape``."""
    t, _ = _nodes(order)
    p = xp.asarray(p)
    gains = amp.complex_gain(p[..., None] * t, xp) * xp.sqrt(p[..., None])
    return xp.tensordot(xp.asarray(_projection(qmax, order)), gains, axes=([1], [-1]))


def output_power(amp, p, order: int = 96, xp=np):
    """Mean output power ``E|y|**2`` for a Gaussian input of power ``p`` (no series truncation)."""
    t, w = _nodes(order)
    p = xp.asarray(p)
    gains = amp.complex_gain(p[..., None] * t, xp)
    return xp.sum(w * (xp.real(gains) ** 2 + xp.imag(gains) ** 2), axis=-1) * p


@lru_cache(maxsize=8)
def _nodes_half(order: int) -> tuple[np.ndarray, np.ndarray]:
    """Gauss-Laguerre nodes and weights for the weight ``sqrt(t) exp(-t)`` on ``[0, inf)``."""
    t, w = roots_genlaguerre(order, 0.5)
    if not (np.all(np.isfinite(t)) and np.all(np.isfinite(w))):
        raise ValueError(
            f"quadrature order {order} is too large (the weights overflow); use <= 250"
        )
    return t, w


def mean_envelope(amp, p, order: int = 96, xp=np):
    """Mean output amplitude ``E|y|`` for a Gaussian input of power ``p``.

    ``|x|**2 = p t`` with ``t`` exponential, so ``E|y| = sqrt(p) int sqrt(t) |G(p t)| exp(-t) dt``.
    A class-B stage draws supply current in proportion to the output envelope, so this is the
    quantity its mean DC power follows.
    """
    t, w = _nodes_half(order)
    p = xp.asarray(p)
    gains = amp.complex_gain(p[..., None] * t, xp)
    mag = xp.sqrt(xp.real(gains) ** 2 + xp.imag(gains) ** 2 + _TINY)
    return xp.sum(w * mag, axis=-1) * xp.sqrt(p)


def bussgang_gain(amp, p, order: int = 96, xp=np):
    """Bussgang gain ``b(p) = E[y conj(x)] / p`` for a Gaussian input of power ``p``."""
    return laguerre_coefficients(amp, p, 0, order, xp)[0] / xp.sqrt(xp.asarray(p))


def output_covariance(amp, r_x, qmax: int = 12, order: int = 96, xp=np, tail: str = "diagonal"):
    """Covariance of the amplifier outputs for a Gaussian input with covariance ``r_x``.

    Returns ``(r_y, b, c_d)`` with ``r_y = diag(b) r_x diag(b)^H + c_d``.

    The series is truncated at ``qmax``. ``tail`` says what to do with the output power the
    truncation misses, which is known exactly per element from :func:`output_power`:

    - ``"diagonal"``: add it to the diagonal of ``c_d``. The per-element output power is then
      exact; the missing terms are treated as spatially white, so the beamformed part of the
      distortion is slightly underestimated (by at most the missing power times the array gain);
    - ``"none"``: leave it out (the trace of ``r_y`` is then slightly low).
    """
    p = xp.maximum(xp.real(xp.diagonal(r_x)), _TINY)
    sqrt_p = xp.sqrt(p)
    rho = r_x / (sqrt_p[:, None] * sqrt_p[None, :])
    alpha = laguerre_coefficients(amp, p, qmax, order, xp)  # (qmax + 1, n)
    b = alpha[0] / sqrt_p
    abs2 = xp.real(rho) ** 2 + xp.imag(rho) ** 2
    c_d = xp.zeros_like(r_x)
    power = abs2
    for q in range(1, qmax + 1):
        c_d = c_d + (alpha[q][:, None] * xp.conj(alpha[q])[None, :]) * rho * power
        power = power * abs2
    if tail == "diagonal":
        captured = xp.sum(xp.real(alpha) ** 2 + xp.imag(alpha) ** 2, axis=0)
        missing = xp.maximum(output_power(amp, p, order, xp) - captured, 0.0)
        c_d = c_d + xp.diag(missing).astype(c_d.dtype)
    elif tail != "none":
        raise ValueError("tail must be 'diagonal' or 'none'")
    r_lin = (b[:, None] * xp.conj(b)[None, :]) * r_x
    return r_lin + c_d, b, c_d


def simulate_output_covariance(
    amp, w, n_samples: int, rng: np.random.Generator, chunk: int = 20000
):
    """Monte Carlo estimate of ``(r_y, b)`` for ``x = w s`` with ``s ~ CN(0, I)``.

    ``b`` is estimated per element as ``E[y conj(x)] / E|x|**2``.
    """
    n, m = w.shape
    r_y = np.zeros((n, n), dtype=complex)
    yx = np.zeros(n, dtype=complex)
    xx = np.zeros(n)
    done = 0
    while done < n_samples:
        k = min(chunk, n_samples - done)
        s = (rng.standard_normal((m, k)) + 1j * rng.standard_normal((m, k))) / np.sqrt(2.0)
        x = w @ s
        y = amplify(amp, x)
        r_y += y @ y.conj().T
        yx += np.sum(y * x.conj(), axis=1)
        xx += np.sum(np.abs(x) ** 2, axis=1)
        done += k
    return r_y / n_samples, yx / xx
