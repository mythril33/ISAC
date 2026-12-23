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

*Error-vector magnitude.* Both forms can also limit the error-vector magnitude of every user
(``evm_max``). It is taken from the received block without noise: a real, positive scaling ``v_k``
gives the noise-free error ``MSE0_k = mean |v_k r_k - s_k|**2 / mean |s_k|**2``, and the
constrained quantity is ``EVM_k = (1 / MSE0_k - 1)**-0.5``, the counterpart of
``SINDR_k = 1 / MSE_k - 1`` for a receiver without noise. With the best real scaling of the block,
``v_k = Re<s_k, r_k> / |r_k|**2``, it is the root of the residual power over the power of the
part of ``r_k`` that is a real multiple of ``s_k``. The transmit vector is no linear function of
the symbols, so the residual holds the interference between the users as well as every other
deviation; for the linear designs the error-vector magnitude counts the distortion alone. As for
the SINDR, the first block of a design chooses ``v_k`` and the others keep it, so that the value
of the pooled blocks is at most the largest value of a block.

Limitations: symbol-rate model without pulse shaping (the envelope is constant at the symbol
instants only), no control of the spectrum of the phase sequence, and Gaussian user symbols.

Importing this module switches JAX to double precision.
"""

import time
from dataclasses import dataclass, replace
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
    gain: np.ndarray  # (K,) real receiver scalings u_k
    y: np.ndarray  # (N, L) radiated block
    symbols: np.ndarray  # (K, L)
    info: dict
    evm: np.ndarray | None = None  # (K,) error-vector magnitude without noise (ratio)
    evm_gain: np.ndarray | None = None  # (K,) real scalings v_k behind ``evm``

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


def _block_metrics(theta, hh, a_t, symbols, a_out, scaling, evm_scaling, fixed):
    """Block rate (K,) in nats, block-average illumination (T,) and noise-free error (K,) of a
    phase block (N, L).

    The receiver of user k forms ``u_k r_k`` with a real, positive scaling ``u_k`` and the rate
    is ``-log(MSE_k)``, ``MSE_k`` being the mean squared error of that estimate relative to the
    symbol power (noise included). This is an achievable rate for Gaussian symbols for any
    scaling. With ``fixed`` the scaling is given (the same for every block of a design);
    otherwise it is the best real scaling of this block, for which ``MSE = 1 / (1 + SINDR)``.
    A received component in quadrature with the wanted symbols counts as interference, so the
    receiver needs no per-block phase or amplitude reference.

    The noise-free error is the same mean squared error without the noise, with the scaling
    ``evm_scaling`` (``fixed``) or the best real scaling of the block for a receiver without
    noise; see the module docstring.
    """
    y = a_out * jnp.exp(1j * theta)
    r = hh @ y  # (K, L)
    n_sym = theta.shape[1]
    sym_energy = jnp.sum(jnp.real(symbols) ** 2 + jnp.imag(symbols) ** 2, axis=1)
    cross = jnp.real(jnp.sum(r * jnp.conj(symbols), axis=1))
    clean_energy = jnp.sum(jnp.real(r) ** 2 + jnp.imag(r) ** 2, axis=1)
    rx_energy = clean_energy + n_sym
    if fixed:
        mse = (sym_energy - 2.0 * scaling * cross + scaling**2 * rx_energy) / sym_energy
        mse0 = sym_energy - 2.0 * evm_scaling * cross + evm_scaling**2 * clean_energy
        mse0 = mse0 / sym_energy
    else:
        mse = 1.0 - jnp.maximum(cross, 0.0) ** 2 / (sym_energy * rx_energy)
        mse0 = 1.0 - jnp.maximum(cross, 0.0) ** 2 / (sym_energy * clean_energy)
    f = jnp.conj(a_t) @ y
    illum = jnp.sum(jnp.real(f) ** 2 + jnp.imag(f) ** 2, axis=1) / n_sym
    return -jnp.log(mse), illum, mse0


@lru_cache(maxsize=8)
def _compiled(form: str, fixed: bool, evm: bool = False):
    def constraints(
        x,
        tau,
        hh,
        a_t,
        symbols,
        a_out,
        scaling,
        rate_min,
        sens_min,
        scale,
        evm_scaling,
        log_mse0_max,
    ):
        rate, illum, mse0 = _block_metrics(x, hh, a_t, symbols, a_out, scaling, evm_scaling, fixed)
        if form == "sensing":
            g = [tau - illum / scale, rate_min - rate]
        else:
            g = [sens_min / scale - illum / scale, tau - rate]
        if evm:  # in nats, as the rate rows
            g.append(jnp.log(mse0) - log_mse0_max)
        return jnp.concatenate(g)

    def lagrangian(z, lam, rho, shape, *data):
        g = constraints(z[:-1].reshape(shape), z[-1], *data)
        shifted = jnp.maximum(0.0, lam + rho * g)
        return -z[-1] + jnp.sum(shifted**2 - lam**2) / (2.0 * rho)

    return jax.jit(jax.value_and_grad(lagrangian), static_argnums=3), jax.jit(constraints)


def saturated_amplitude(amp, p_drive: float = 10.0) -> float:
    """Output amplitude of a constant-envelope input of power ``p_drive`` (default 10 dB overdrive).

    The envelope is taken as constant, as at one sample per symbol. A pulse-shaped signal of the
    same mean drive fluctuates and radiates less than the square of this amplitude (see
    :func:`satisac.waveform.shaped_output_power`).
    """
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
    gain: np.ndarray | None = None,
    sensing_min: float = 0.0,
    evm_max: float | None = None,
    evm_gain: np.ndarray | None = None,
    tol: float = 1e-5,
    value_tol: float = 1e-5,
    outer_iters: int = 30,
    inner_iters: int | None = None,
    rho0: float = 10.0,
    start: ConstantEnvelopeResult | None = None,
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

    The receiver of each user scales its samples by a real, positive number (see
    ``_block_metrics``). With ``gain`` this scaling is fixed to the given values (use those of a
    first block for all later blocks of the same design, see :func:`solve_blocks`); without it
    the best real scaling of the block is used. The reported SINDR is ``1 / MSE - 1``.

    ``evm_max`` (a ratio) limits the noise-free error-vector magnitude of every user defined in
    the module docstring. Together with ``gain`` it needs ``evm_gain``, the ``evm_gain`` of the
    block that ``gain`` comes from. The result reports the value (``evm``) with or without the
    limit; without ``evm_gain`` it is that of the best real scaling of the block.

    ``inner_iters`` is the largest number of steps of the inner solver between two updates of the
    multipliers: 200 by default, and 1000 with ``evm_max``, where 200 steps leave the multipliers
    unsettled (64 elements, 256 symbols: 0.004 dB less illumination in twice the time) unless
    they come from ``start``.

    ``start`` is an earlier result for the same symbols (same ``w_init``, ``kind``, size and state
    of ``rng``), made for another target, limit or amplitude. The search then begins at its phases
    and with its multipliers instead of those of ``w_init``.
    """
    if inner_iters is None:
        settled = start is not None and start.info["multipliers"].size > scn.t + scn.k
        inner_iters = 200 if evm_max is None or settled else 1000
    if evm_max is not None:
        if not evm_max > 0.0:
            raise ValueError("evm_max must be positive")
        if (gain is None) != (evm_gain is None):
            raise ValueError("with evm_max, gain and evm_gain must be given together")
    rng = np.random.default_rng(0) if rng is None else rng
    if a_out is None:
        a_out = saturated_amplitude(scn.amp)
    form = "rate" if gamma is None else "sensing"
    if w_init is None:
        w_init = scn.array.steering(scn.user_u).T
    n_streams = w_init.shape[1]
    s_all = symbol_streams.draw(kind, (n_streams, n_symbols), rng)
    if orthogonal:  # rows exactly orthogonal with energy n_symbols each
        if n_symbols < n_streams:
            raise ValueError(
                f"orthogonal symbol rows need n_symbols >= streams ({n_symbols} < {n_streams})"
            )
        q, _ = np.linalg.qr(s_all.conj().T)
        s_all = np.sqrt(n_symbols) * q.conj().T
    symbols = s_all[: scn.k]
    theta = np.angle(w_init @ s_all if start is None else start.y)
    if start is not None and not (
        start.symbols.shape == symbols.shape and np.allclose(start.symbols, symbols)
    ):
        raise ValueError("start must be a design for the same symbols")
    shape = theta.shape
    scale = float((scn.n * a_out) ** 2)
    rate_min = (
        jnp.zeros(scn.k)
        if gamma is None
        else jnp.log1p(jnp.broadcast_to(jnp.asarray(gamma, dtype=float), (scn.k,)))
    )
    data = (
        jnp.asarray(scn.hh),
        jnp.asarray(scn.a_target),
        jnp.asarray(symbols),
        float(a_out),
        jnp.zeros(scn.k) if gain is None else jnp.asarray(gain, dtype=float),
        rate_min,
        float(sensing_min),
        scale,
        jnp.zeros(scn.k) if evm_gain is None else jnp.asarray(evm_gain, dtype=float),
        0.0 if evm_max is None else float(-np.log1p(evm_max**-2.0)),
    )
    value_and_grad, constraints = _compiled(form, gain is not None, evm_max is not None)

    def fun(z, lam, rho):
        v, g = value_and_grad(jnp.asarray(z), lam, rho, shape, *data)
        return float(v), np.asarray(g, dtype=float)

    g0 = np.asarray(constraints(jnp.asarray(theta), 0.0, *data))
    rows = slice(0, scn.t) if form == "sensing" else slice(scn.t, scn.t + scn.k)
    z = np.concatenate([theta.ravel(), [-np.max(g0[rows])]])
    lam, rho = np.zeros(g0.size), rho0
    if start is not None and start.info["form"] == form:
        known = start.info["multipliers"][: g0.size]  # the rows of evm_max come last
        lam[: known.size] = known
    lam = jnp.asarray(lam)
    violation = np.inf
    previous_tau = np.inf
    n_eval = 0
    begin = time.perf_counter()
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
    energy = np.sum(np.abs(symbols) ** 2, axis=1)
    cross = np.real(np.sum(r * symbols.conj(), axis=1))
    clean_energy = np.sum(np.abs(r) ** 2, axis=1)
    rx_energy = clean_energy + n_symbols
    if gain is None:
        gain_used = np.maximum(cross, 0.0) / rx_energy
    else:
        gain_used = np.broadcast_to(np.asarray(gain, dtype=float), (scn.k,)).copy()
    mse = (energy - 2.0 * gain_used * cross + gain_used**2 * rx_energy) / energy
    sindr = 1.0 / mse - 1.0
    if evm_gain is None:
        v = np.maximum(cross, 0.0) / clean_energy
    else:
        v = np.broadcast_to(np.asarray(evm_gain, dtype=float), (scn.k,)).copy()
    mse0 = (energy - 2.0 * v * cross + v**2 * clean_energy) / energy
    illum = np.mean(np.abs(scn.a_target.conj() @ y) ** 2, axis=1)
    info = {
        "form": form,
        "n_symbols": n_symbols,
        "violation": violation,
        "tolerance": tol,
        "feasible": violation <= 10 * tol,
        "outer_iterations": n_outer,
        "evaluations": n_eval,
        "multipliers": np.asarray(lam),
        "seconds": time.perf_counter() - begin,
    }
    return ConstantEnvelopeResult(
        sindr,
        np.log2(1.0 + sindr),
        illum,
        float(a_out),
        gain_used,
        y,
        symbols,
        info,
        _evm(mse0),
        v,
    )


def _evm(mse0) -> np.ndarray:
    """Error-vector magnitude that belongs to a noise-free error: ``(1 / MSE0 - 1)**-0.5``.

    Infinite where nothing of the block is explained by the symbols (``MSE0 >= 1``).
    """
    mse0 = np.maximum(mse0, 0.0)
    return np.sqrt(np.divide(mse0, 1.0 - mse0, out=np.full_like(mse0, np.inf), where=mse0 < 1.0))


@dataclass(frozen=True)
class PooledBlocks:
    """Several independently designed blocks of one constant-envelope design, evaluated jointly."""

    sindr: np.ndarray  # (K,) from one regression over all blocks (one complex gain per user)
    rate: np.ndarray  # (K,)
    illum_total: np.ndarray  # (T,) average over all blocks
    a_out: float
    gain: np.ndarray  # (K,) receiver scalings shared by the blocks
    blocks: tuple
    feasible: bool
    evm: np.ndarray | None = None  # (K,) noise-free residual of that regression over its signal

    @property
    def sensing_gain(self) -> float:
        return float(np.min(self.illum_total))

    @property
    def min_rate(self) -> float:
        return float(np.min(self.rate))

    def phases(self) -> "PooledBlocks":
        """The same blocks without their multipliers: as a ``start`` they give the phases only."""
        bare = {"multipliers": np.zeros(0)}
        return replace(self, blocks=tuple(replace(b, info=b.info | bare) for b in self.blocks))


def pool(scn: Scenario, blocks) -> PooledBlocks:
    """Joint evaluation of several blocks: one least-squares gain per user over all of them."""
    y = np.concatenate([b.y for b in blocks], axis=1)
    sym = np.concatenate([b.symbols for b in blocks], axis=1)
    r = scn.hh @ y
    c = np.sum(r * sym.conj(), axis=1) / np.sum(np.abs(sym) ** 2, axis=1)
    resid = r - c[:, None] * sym
    signal = np.abs(c) ** 2 * np.mean(np.abs(sym) ** 2, axis=1)
    sindr = signal / (np.mean(np.abs(resid) ** 2, axis=1) + 1.0)
    illum = np.mean(np.abs(scn.a_target.conj() @ y) ** 2, axis=1)
    return PooledBlocks(
        sindr,
        np.log2(1.0 + sindr),
        illum,
        blocks[0].a_out,
        np.asarray(blocks[0].gain),
        tuple(blocks),
        all(b.info["feasible"] for b in blocks),
        np.sqrt(np.mean(np.abs(resid) ** 2, axis=1) / signal),
    )


def solve_blocks(
    scn: Scenario,
    gamma=None,
    n_blocks: int = 3,
    n_symbols: int = 256,
    rng: np.random.Generator | None = None,
    start: PooledBlocks | None = None,
    **kwargs,
) -> PooledBlocks:
    """Design ``n_blocks`` independent blocks that share one real receiver scaling per user.

    The first block chooses the scalings; the others are designed with them fixed, so a
    receiver that knows one number per user (not one per block) decodes all of them. The
    result is evaluated by one regression over all blocks; its SINDR is at least the smallest
    block value, because the pooled mean squared error is the average of the block errors. The
    same holds for a limit ``evm_max`` on the error-vector magnitude: the pooled value is at most
    the largest block value.

    ``start`` are the blocks of an earlier design with the same symbols (same ``rng`` state,
    ``w_init`` and sizes); every block then starts from its counterpart there. ValueError if their
    number is not ``n_blocks``.
    """
    if start is not None and len(start.blocks) != n_blocks:
        raise ValueError(f"start has {len(start.blocks)} blocks instead of {n_blocks}")
    rng = np.random.default_rng(0) if rng is None else rng
    starts = [None] * n_blocks if start is None else start.blocks
    first = solve_constant_envelope(scn, gamma, n_symbols, rng, start=starts[0], **kwargs)
    blocks = [first]
    if kwargs.get("evm_max") is not None:
        kwargs = kwargs | {"evm_gain": first.evm_gain}
    for begin in starts[1:]:
        blocks.append(
            solve_constant_envelope(
                scn, gamma, n_symbols, rng, gain=first.gain, start=begin, **kwargs
            )
        )
    return pool(scn, blocks)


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
