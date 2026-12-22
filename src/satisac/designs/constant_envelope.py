"""Constant-envelope symbol-level transmission (design D4).

Every element radiates a constant amplitude ``a_out`` and only its phase changes from symbol to
symbol: ``y_n[l] = a_out exp(j theta_n[l])``. A constant-envelope input passes a memoryless
amplifier without distortion, so the amplifiers can be driven into saturation and ``a_out`` can be
(almost) the saturation amplitude. The price is that the transmit vector is no longer a linear
function of the data: the phases of a whole block of ``L`` symbol vectors are chosen knowing all
user symbols of the block.

Performance is measured the same way as for the other designs. The received signal of user ``k``
is regressed on its own symbols over the block, ``r_k = c_k s_k + e_k`` with ``e_k`` uncorrelated
with ``s_k``, and ``SINDR_k = |c_k|**2 E|s_k|**2 / (E|e_k|**2 + 1)``. With Gaussian symbols
``log2(1 + SINDR_k)`` is an achievable rate. The block is designed for exactly this measure:

- sensing form (``gamma`` given): maximise the smallest block-average illumination
  ``mean_l |a_t^H y[l]|**2`` subject to ``SINDR_k >= gamma_k``;
- rate form (``gamma=None``): maximise the smallest SINDR, optionally subject to a minimum
  illumination ``sensing_min``.

Both are solved by an augmented Lagrangian over the ``N * L`` phases (non-convex; the result is a
stationary point). The per-element design for linear amplifiers with ``p_elem = a_out**2`` is an
upper bound (see :meth:`ConstantEnvelopeResult.equivalent_linear`).

Limitations: symbol-rate model without pulse shaping (the envelope is constant at the symbol
instants only), no control of the spectrum of the phase sequence, and Gaussian user symbols.

Importing this module switches JAX to double precision.
"""

import time
from dataclasses import dataclass
from functools import lru_cache

import jax
import jax.numpy as jnp
import numpy as np
from scipy.optimize import minimize

from .. import pa
from .. import symbols as symbol_streams
from ..scenario import Scenario

jax.config.update("jax_enable_x64", True)


@dataclass(frozen=True)
class ConstantEnvelopeResult:
    """Outcome of a constant-envelope block; powers in units of the saturation power."""

    sindr: np.ndarray  # (K,)
    rate: np.ndarray  # (K,)
    illum_total: np.ndarray  # (T,)
    a_out: float  # output amplitude of every element
    gain: np.ndarray  # (K,) complex regression gains c_k
    y: np.ndarray  # (N, L) radiated block
    symbols: np.ndarray  # (K, L)
    info: dict

    @property
    def min_rate(self) -> float:
        return float(np.min(self.rate))

    @property
    def sensing_gain(self) -> float:
        return float(np.min(self.illum_total))

    def equivalent_linear(self) -> tuple[np.ndarray, np.ndarray]:
        """``(g, c_e)`` with block covariance ``y y^H / L = g g^H + c_e`` exactly.

        ``g`` is the least-squares regression of the block on the user symbols, times the
        square root of their sample covariance, and ``c_e`` is the covariance of the residual.
        The linear-amplifier precoder ``[g, c_e**0.5]`` has the same per-element powers and the
        same illumination as this block, and the same SINDR when the user symbols are exactly
        uncorrelated over the block; this is how the upper bound by the per-element design
        applies to constant-envelope transmission.
        """
        n_sym = self.y.shape[1]
        cov = self.symbols @ self.symbols.conj().T / n_sym
        coef = np.linalg.solve(cov.T, (self.y @ self.symbols.conj().T / n_sym).T).T
        e = self.y - coef @ self.symbols
        vals, vecs = np.linalg.eigh(cov)
        return coef @ (vecs * np.sqrt(vals)) @ vecs.conj().T, e @ e.conj().T / n_sym


def _block_metrics(theta, hh, a_t, symbols, a_out):
    """Block SINDR (K,) and block-average illumination (T,) of a phase block (N, L)."""
    y = a_out * jnp.exp(1j * theta)
    r = hh @ y  # (K, L)
    sym_energy = jnp.sum(jnp.real(symbols) ** 2 + jnp.imag(symbols) ** 2, axis=1)
    cross = jnp.sum(r * jnp.conj(symbols), axis=1)
    rx_energy = jnp.sum(jnp.real(r) ** 2 + jnp.imag(r) ** 2, axis=1)
    signal = (jnp.real(cross) ** 2 + jnp.imag(cross) ** 2) / sym_energy  # |c|^2 * sum |s|^2
    n_sym = theta.shape[1]
    sindr = signal / (rx_energy - signal + n_sym)
    f = jnp.conj(a_t) @ y
    illum = jnp.sum(jnp.real(f) ** 2 + jnp.imag(f) ** 2, axis=1) / n_sym
    return sindr, illum


@lru_cache(maxsize=8)
def _compiled(form: str):
    def constraints(x, tau, hh, a_t, symbols, a_out, log_gamma, sens_min, scale):
        sindr, illum = _block_metrics(x, hh, a_t, symbols, a_out)
        if form == "sensing":
            return jnp.concatenate([tau - illum / scale, log_gamma - jnp.log(sindr)])
        return jnp.concatenate([sens_min / scale - illum / scale, tau - jnp.log(sindr)])

    def lagrangian(z, lam, rho, shape, *data):
        g = constraints(z[:-1].reshape(shape), z[-1], *data)
        shifted = jnp.maximum(0.0, lam + rho * g)
        return -z[-1] + jnp.sum(shifted**2 - lam**2) / (2.0 * rho)

    return jax.jit(jax.value_and_grad(lagrangian), static_argnums=3), jax.jit(constraints)


def saturated_amplitude(amp, p_drive: float = 10.0) -> float:
    """Output amplitude of a constant-envelope input of power ``p_drive`` (10 dB overdrive)."""
    return float(np.sqrt(p_drive) * np.abs(amp.complex_gain(np.asarray(p_drive))))


def solve_constant_envelope(
    scn: Scenario,
    gamma=None,
    n_symbols: int = 1024,
    rng: np.random.Generator | None = None,
    a_out: float | None = None,
    w_init: np.ndarray | None = None,
    orthogonal: bool = True,
    kind: str = "gaussian",
    sensing_min: float = 0.0,
    tol: float = 1e-5,
    value_tol: float = 1e-5,
    outer_iters: int = 30,
    inner_iters: int = 200,
    rho0: float = 10.0,
) -> ConstantEnvelopeResult:
    """Design a constant-envelope block of ``n_symbols`` symbol vectors; see the module docstring.

    ``w_init`` (N x S, S >= K) is a linear precoder whose output phases start the search (the
    user symbols of the block are the first K of its input streams). Without it the search
    starts from the phases of the conjugate beams towards the users.

    With ``orthogonal`` the Gaussian symbol streams of the block are orthogonalised, so that
    the streams are exactly uncorrelated over the block; the block identities (equivalent linear
    model, upper bound by the per-element design) then hold exactly instead of up to a term of
    order streams / n_symbols. ``kind`` selects the symbol alphabet (see ``satisac.symbols``);
    orthogonalisation changes the alphabet, so switch it off for finite alphabets.
    """
    rng = np.random.default_rng(0) if rng is None else rng
    if a_out is None:
        a_out = saturated_amplitude(scn.amp)
    form = "rate" if gamma is None else "sensing"
    if w_init is None:
        w_init = scn.array.steering(scn.user_u).T
    n_streams = w_init.shape[1]
    s_all = symbol_streams.draw(kind, (n_streams, n_symbols), rng)
    if (
        orthogonal
    ):  # rows exactly orthogonal with energy n_symbols each (needs n_symbols >= streams)
        q, _ = np.linalg.qr(s_all.conj().T)
        s_all = np.sqrt(n_symbols) * q.conj().T
    symbols = s_all[: scn.k]
    theta = np.angle(w_init @ s_all)
    shape = theta.shape
    scale = float((scn.n * a_out) ** 2)
    log_gamma = (
        jnp.zeros(scn.k)
        if gamma is None
        else jnp.log(jnp.broadcast_to(jnp.asarray(gamma, dtype=float), (scn.k,)))
    )
    data = (
        jnp.asarray(scn.hh),
        jnp.asarray(scn.a_target),
        jnp.asarray(symbols),
        float(a_out),
        log_gamma,
        float(sensing_min),
        scale,
    )
    value_and_grad, constraints = _compiled(form)

    def fun(z, lam, rho):
        v, g = value_and_grad(jnp.asarray(z), lam, rho, shape, *data)
        return float(v), np.asarray(g, dtype=float)

    g0 = np.asarray(constraints(jnp.asarray(theta), 0.0, *data))
    rows = slice(0, scn.t) if form == "sensing" else slice(scn.t, scn.t + scn.k)
    z = np.concatenate([theta.ravel(), [-np.max(g0[rows])]])
    lam = jnp.zeros(g0.size)
    rho = rho0
    violation = np.inf
    previous_tau = np.inf
    n_eval = 0
    start = time.perf_counter()
    n_outer = 0
    for _ in range(outer_iters):
        n_outer += 1
        res = minimize(
            fun,
            z,
            args=(lam, rho),
            jac=True,
            method="L-BFGS-B",
            options={"maxiter": inner_iters, "maxcor": 20, "ftol": 1e-13, "gtol": 1e-9},
        )
        z = res.x
        n_eval += res.nfev
        g = np.asarray(constraints(jnp.asarray(z[:-1].reshape(shape)), z[-1], *data))
        new_violation = float(np.max(np.maximum(g, 0.0)))
        lam = jnp.maximum(0.0, lam + rho * jnp.asarray(g))
        done = new_violation <= tol and abs(z[-1] - previous_tau) <= value_tol * (1.0 + abs(z[-1]))
        previous_tau = z[-1]
        if done:
            violation = new_violation
            break
        if new_violation > 0.25 * violation and new_violation > tol:
            rho = min(rho * 5.0, 1e7)
        violation = new_violation

    y = a_out * np.exp(1j * z[:-1].reshape(shape))
    r = scn.hh @ y
    gain = np.sum(r * symbols.conj(), axis=1) / np.sum(np.abs(symbols) ** 2, axis=1)
    resid = r - gain[:, None] * symbols
    signal = np.abs(gain) ** 2 * np.mean(np.abs(symbols) ** 2, axis=1)
    sindr = signal / (np.mean(np.abs(resid) ** 2, axis=1) + 1.0)
    illum = np.mean(np.abs(scn.a_target.conj() @ y) ** 2, axis=1)
    info = {
        "form": form,
        "n_symbols": n_symbols,
        "violation": violation,
        "tolerance": tol,
        "feasible": violation <= 10 * tol,
        "outer_iterations": n_outer,
        "evaluations": n_eval,
        "seconds": time.perf_counter() - start,
    }
    return ConstantEnvelopeResult(
        sindr, np.log2(1.0 + sindr), illum, float(a_out), gain, y, symbols, info
    )


def drive_for_amplitude(amp, a_out: float) -> float:
    """Input amplitude that gives the output amplitude ``a_out`` (bisection; monotone AM/AM)."""
    lo, hi = 0.0, 1e3
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid * np.abs(amp.complex_gain(np.asarray(mid**2))) < a_out:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def check_through_amplifier(scn: Scenario, result: ConstantEnvelopeResult) -> float:
    """Largest deviation between the block and what the amplifier radiates for the matching drive.

    Confirms that a constant-envelope input reproduces ``result.y`` exactly (no distortion).
    """
    r_in = drive_for_amplitude(scn.amp, result.a_out)
    x = r_in * result.y / result.a_out
    return float(np.max(np.abs(pa.amplify(scn.amp, x) - result.y)))
