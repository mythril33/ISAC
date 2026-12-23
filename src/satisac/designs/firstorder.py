"""First-order designs: augmented Lagrangian over the precoder with automatic differentiation.

One solver covers three hardware models:

- ``hardware="total"``: linear amplifiers, total power ``tr(W W^H) <= n * p_elem`` (design D0);
- ``hardware="per_element"``: linear amplifiers, ``[W W^H]_nn <= p_elem`` (design D1);
- ``hardware="amplifier"``: the scenario's amplifier model in the loop (design D3). No output
  power constraint is needed, because the amplifier itself limits the output of each element.
  The input drive of each element is limited to ``p_drive_max`` (default 10 dB above the
  saturation input power): beyond that the output no longer changes, real amplifiers must not be
  overdriven, and the series used for the statistics has been checked only up to that level.

and two problem forms:

- sensing form (``gamma`` given): maximise the smallest illumination subject to
  ``SINDR_k >= gamma_k``;
- rate form (``gamma=None``): maximise the smallest SINDR, optionally subject to a minimum
  illumination ``sensing_min``.

With the amplifier in the loop both forms can also limit the error-vector magnitude of every
user, ``sqrt(distortion_k / signal_k)`` as in :attr:`satisac.evaluate.Evaluation.evm`
(``evm_max``).

The problems are non-convex in the precoder ``W`` (N x (K + M)). For linear amplifiers the same
problems are solved to global optimality by :mod:`satisac.designs.sdr`, which is how this solver
is validated. With the amplifier in the loop the result is a stationary point; the convex
per-element design at ``p_elem = p_sat`` is an upper bound (see ``docs/c3/FORMULATION.md``).

Importing this module switches JAX to double precision.
"""

import time
from functools import lru_cache

import jax
import jax.numpy as jnp
import numpy as np
from scipy.optimize import minimize

from .. import pa
from ..scenario import Scenario
from .common import DesignResult, conjugate_beams

jax.config.update("jax_enable_x64", True)

# added to the distortion power (noise power one) so that its logarithm stays finite
DISTORTION_FLOOR = 1e-9


def _model(w, hh, a_t, amp, hardware: str, qmax: int, order: int):
    """SINDR (K,), total and linear illumination (T,), input and output powers (N,) of a
    precoder, and the ratio (K,) of the distortion a user receives to its own signal."""
    r_x = w @ jnp.conj(w).T
    p_in = jnp.real(jnp.diagonal(r_x))
    k = hh.shape[0]
    if hardware == "amplifier":
        r_y, b, c_d = pa.output_covariance(amp, r_x, qmax=qmax, order=order, xp=jnp)
        gains = hh @ (b[:, None] * w)
        dist = jnp.real(jnp.sum((hh @ c_d) * jnp.conj(hh), axis=1))
        r_lin = (b[:, None] * jnp.conj(b)[None, :]) * r_x
    else:
        r_y, r_lin = r_x, r_x
        gains = hh @ w
        dist = jnp.zeros(k)
    power = jnp.real(gains) ** 2 + jnp.imag(gains) ** 2
    signal = jnp.diagonal(power[:, :k])
    sindr = signal / (jnp.sum(power, axis=1) - signal + dist + 1.0)
    illum = jnp.real(jnp.sum(jnp.conj(a_t) * (a_t @ r_y.T), axis=1))
    illum_lin = jnp.real(jnp.sum(jnp.conj(a_t) * (a_t @ r_lin.T), axis=1))
    evm_power = (dist + DISTORTION_FLOOR) / signal
    return sindr, illum, illum_lin, p_in, jnp.real(jnp.diagonal(r_y)), evm_power


@lru_cache(maxsize=64)
def _compiled(
    amp,
    hardware: str,
    form: str,
    sensing_part: str,
    dc: bool,
    qmax: int,
    order: int,
    n: int,
    s: int,
    evm: bool = False,
):
    """Jitted augmented Lagrangian (value and gradient) and constraint function."""

    def constraints(x, hh, a_t, log_gamma, sens_min, p_lim, scale, dc_cap, log_evm_power):
        w = (x[: n * s] + 1j * x[n * s : 2 * n * s]).reshape(n, s)
        tau = x[-1]
        sindr, illum, illum_lin, p_in, p_out, evm_power = _model(
            w, hh, a_t, amp, hardware, qmax, order
        )
        sens = (illum if sensing_part == "total" else illum_lin) / scale
        comm = jnp.log(sindr)
        if form == "sensing":
            g = [tau - sens, log_gamma - comm]
        else:
            g = [sens_min / scale - sens, tau - comm]
        if hardware in ("per_element", "amplifier"):
            g.append(p_in / p_lim - 1.0)
        elif hardware == "total":
            g.append(jnp.atleast_1d(jnp.sum(p_in) / (n * p_lim) - 1.0))
        if dc:  # class-B law: DC power of an element follows its mean output envelope
            if hardware == "amplifier":
                load = jnp.mean(pa.mean_envelope(amp, p_in + 1e-12, order, jnp))
            else:
                load = jnp.mean(jnp.sqrt(p_out + 1e-12))
            g.append(jnp.atleast_1d(load / dc_cap - 1.0))
        if evm:  # in the logarithm of a power ratio, as the SINDR rows
            g.append(jnp.log(evm_power) - log_evm_power)
        return jnp.concatenate(g)

    def lagrangian(x, lam, rho, *data):
        g = constraints(x, *data)
        shifted = jnp.maximum(0.0, lam + rho * g)
        return -x[-1] + jnp.sum(shifted**2 - lam**2) / (2.0 * rho)

    return jax.jit(jax.value_and_grad(lagrangian)), jax.jit(constraints)


def solve_first_order(
    scn: Scenario,
    gamma=None,
    hardware: str = "amplifier",
    p_elem: float = 1.0,
    sensing_min: float = 0.0,
    sensing_part: str = "total",
    p_drive_max: float = 10.0,
    dc_cap: float | None = None,
    evm_max: float | None = None,
    w0: np.ndarray | None = None,
    n_sense: int | None = None,
    tol: float = 1e-5,
    value_tol: float = 1e-6,
    outer_iters: int = 40,
    inner_iters: int = 400,
    rho0: float = 10.0,
    qmax: int = 16,
    order: int = 96,
    name: str | None = None,
) -> DesignResult:
    """Augmented-Lagrangian design; see the module docstring.

    ``tol`` is the largest constraint violation accepted: SINDR targets are met within a factor
    ``exp(tol)`` and power limits within a relative ``tol``. ``dc_cap`` (optional) limits the mean
    over the elements of the mean output envelope ``E|y_n|``, which is the DC power of the array
    relative to all elements at saturation under the class-B law. ``evm_max`` (optional, only with
    ``hardware="amplifier"``) limits the error-vector magnitude of every user at symbol rate, a
    ratio; it is met within a factor ``exp(tol / 2)``.
    """
    if hardware not in ("amplifier", "per_element", "total"):
        raise ValueError("hardware must be 'amplifier', 'per_element' or 'total'")
    if sensing_part not in ("total", "linear"):
        raise ValueError("sensing_part must be 'total' or 'linear'")
    if evm_max is not None:
        if hardware != "amplifier":
            raise ValueError("evm_max needs hardware='amplifier': ideal amplifiers do not distort")
        if not evm_max > 0.0:
            raise ValueError("evm_max must be positive")
    form = "rate" if gamma is None else "sensing"
    if w0 is None:
        m = scn.n_sense if n_sense is None else n_sense
        start_power = 0.5 * p_elem if hardware != "amplifier" else 0.25
        w0 = conjugate_beams(scn, start_power)[:, : scn.k + m]
        if w0.shape[1] < scn.k + m:  # more sensing streams than conjugate beams: small random fill
            rng = np.random.default_rng(scn.n * 1000 + m)
            extra = rng.standard_normal((scn.n, scn.k + m - w0.shape[1], 2)) @ [1.0, 1j]
            w0 = np.concatenate([w0, 1e-2 * np.sqrt(start_power) * extra], axis=1)
    w0 = np.asarray(w0, dtype=complex)
    n, s = w0.shape
    if n != scn.n or s < scn.k:
        raise ValueError(f"w0 must have shape ({scn.n}, >= {scn.k})")
    scale = float(scn.n**2 * (p_elem if hardware != "amplifier" else 1.0))
    log_gamma = (
        jnp.zeros(scn.k)
        if gamma is None
        else jnp.log(jnp.broadcast_to(jnp.asarray(gamma, dtype=float), (scn.k,)))
    )
    p_lim = float(p_drive_max if hardware == "amplifier" else p_elem)
    data = (
        jnp.asarray(scn.hh),
        jnp.asarray(scn.a_target),
        log_gamma,
        float(sensing_min),
        p_lim,
        scale,
        float(1.0 if dc_cap is None else dc_cap),
        float(0.0 if evm_max is None else 2.0 * np.log(evm_max)),
    )
    value_and_grad, constraints = _compiled(
        scn.amp,
        hardware,
        form,
        sensing_part,
        dc_cap is not None,
        qmax,
        order,
        n,
        s,
        evm_max is not None,
    )

    def fun(x, lam, rho):
        v, g = value_and_grad(jnp.asarray(x), lam, rho, *data)
        return float(v), np.asarray(g, dtype=float)

    # start the epigraph variable at the value the starting point achieves
    x = np.concatenate([w0.real.ravel(), w0.imag.ravel(), [0.0]])
    g0 = np.asarray(constraints(jnp.asarray(x), *data))
    # (with tau = 0 the tau-dependent rows of g are minus the achieved values)
    rows = slice(0, scn.t) if form == "sensing" else slice(scn.t, scn.t + scn.k)
    x[-1] = -np.max(g0[rows])
    lam = jnp.zeros(g0.size)
    rho = rho0
    start = time.perf_counter()
    violation = np.inf
    history = []
    n_eval = 0
    n_outer = 0
    for _ in range(outer_iters):
        n_outer += 1
        res = minimize(
            fun,
            x,
            args=(lam, rho),
            jac=True,
            method="L-BFGS-B",
            options={"maxiter": inner_iters, "maxcor": 30, "ftol": 1e-14, "gtol": 1e-9},
        )
        x = res.x
        n_eval += res.nfev
        g = np.asarray(constraints(jnp.asarray(x), *data))
        new_violation = float(np.max(np.maximum(g, 0.0)))
        lam = jnp.maximum(0.0, lam + rho * jnp.asarray(g))
        history.append((float(x[-1]), new_violation, rho))
        converged = (
            new_violation <= tol
            and len(history) > 1
            and abs(history[-1][0] - history[-2][0]) <= value_tol * (1.0 + abs(history[-1][0]))
        )
        if converged:
            violation = new_violation
            break
        if new_violation > 0.25 * violation and new_violation > tol:
            rho = min(rho * 5.0, 1e7)
        violation = new_violation
    w = (x[: n * s] + 1j * x[n * s : 2 * n * s]).reshape(n, s)
    tau = float(x[-1])
    value = tau * scale if form == "sensing" else float(np.exp(tau))
    info = {
        "hardware": hardware,
        "form": form,
        "sensing_part": sensing_part,
        "violation": violation,
        "tolerance": tol,
        "outer_iterations": n_outer,
        "evaluations": n_eval,
        "seconds": time.perf_counter() - start,
        "rho": rho,
        "p_elem": p_elem,
        "p_drive_max": p_drive_max,
        "dc_cap": dc_cap,
        "evm_max": evm_max,
    }
    label = name or {"amplifier": "D3", "per_element": "D1-fo", "total": "D0-fo"}[hardware]
    return DesignResult(label, w, violation <= 10 * tol, value, info)
