"""One evaluator for every design: analytical (Bussgang series) and time-domain Monte Carlo."""

from dataclasses import dataclass

import numpy as np

from . import metrics, pa, symbols
from .scenario import Scenario


@dataclass(frozen=True)
class Evaluation:
    """Performance of a linear precoder ``w`` (N x (K + M), any M >= 0) in a scenario.

    All powers are in units of the per-element saturation power; user noise power is one.
    """

    sindr: np.ndarray  # (K,)
    rate: np.ndarray  # (K,) bit/s/Hz
    signal: np.ndarray  # (K,)
    interference: np.ndarray  # (K,)
    distortion: np.ndarray  # (K,) distortion power received by each user
    illum_total: np.ndarray  # (T,) a^H R_y a
    illum_linear: np.ndarray  # (T,) a^H B R_x B^H a
    illum_distortion: np.ndarray  # (T,) a^H C_d a
    p_in: np.ndarray  # (N,) input power per element
    p_out: np.ndarray  # (N,) output power per element
    envelope: np.ndarray  # (N,) mean output amplitude per element
    b: np.ndarray  # (N,) Bussgang gains
    radiated: float  # tr(R_y)
    radiated_distortion: float  # tr(C_d)
    r_y: np.ndarray  # (N, N)
    c_d: np.ndarray  # (N, N)

    @property
    def min_rate(self) -> float:
        return float(np.min(self.rate))

    @property
    def sum_rate(self) -> float:
        return float(np.sum(self.rate))

    @property
    def evm(self) -> np.ndarray:
        """Error-vector magnitude of every user at symbol rate (ratio), shape (K,).

        Root of the distortion power over the power of the user's own symbols. Interference
        between the streams and receiver noise are not counted. The value measured after pulse
        shaping (:func:`satisac.waveform.evaluate_waveform`) is lower, because part of the
        distortion falls outside the matched filter.
        """
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.sqrt(np.maximum(self.distortion, 0.0) / self.signal)

    @property
    def sensing_gain(self) -> float:
        """Smallest illumination over the sensing directions, distortion included."""
        return float(np.min(self.illum_total))

    @property
    def sensing_gain_linear(self) -> float:
        """Smallest illumination over the sensing directions, linear part only."""
        return float(np.min(self.illum_linear))

    @property
    def dc_load(self) -> float:
        """DC power relative to all elements at saturation: mean output envelope (class-B law)."""
        return float(np.mean(self.envelope))

    @property
    def dc_load_rms(self) -> float:
        """The same under the mean-power law ``sqrt(P_sat P_out)`` (part of the literature)."""
        return float(np.mean(np.sqrt(self.p_out)))

    @property
    def ibo_db(self) -> np.ndarray:
        """Input back-off per element in dB (relative to the saturation input power)."""
        return -10.0 * np.log10(self.p_in)

    @property
    def obo_db(self) -> np.ndarray:
        """Output back-off per element in dB."""
        return -10.0 * np.log10(self.p_out)


def evaluate(scn: Scenario, w: np.ndarray, qmax: int = 16, order: int = 96) -> Evaluation:
    """Analytical evaluation with Gaussian streams (see :mod:`satisac.pa`)."""
    w = np.asarray(w, dtype=complex)
    if w.ndim != 2 or w.shape[0] != scn.n or w.shape[1] < scn.k:
        raise ValueError(f"w must have shape ({scn.n}, >= {scn.k}), got {w.shape}")
    r_x = w @ w.conj().T
    r_y, b, c_d = pa.output_covariance(scn.amp, r_x, qmax=qmax, order=order)
    s, sig, interf, dist = metrics.sindr(scn.hh, w, b, c_d)
    r_lin = (b[:, None] * b.conj()[None, :]) * r_x
    a = scn.a_target
    return Evaluation(
        sindr=s,
        rate=metrics.rate(s),
        signal=sig,
        interference=interf,
        distortion=dist,
        illum_total=metrics.quadratic_form(a, r_y),
        illum_linear=metrics.quadratic_form(a, r_lin),
        illum_distortion=metrics.quadratic_form(a, c_d),
        p_in=np.real(np.diag(r_x)).copy(),
        p_out=np.real(np.diag(r_y)).copy(),
        envelope=pa.mean_envelope(scn.amp, np.real(np.diag(r_x)), order=order),
        b=b,
        radiated=float(np.real(np.trace(r_y))),
        radiated_distortion=float(np.real(np.trace(c_d))),
        r_y=r_y,
        c_d=c_d,
    )


@dataclass(frozen=True)
class MonteCarloEvaluation:
    """Time-domain estimates of the same quantities, from simulated symbols."""

    sindr: np.ndarray  # (K,)
    illum_total: np.ndarray  # (T,)
    p_out: np.ndarray  # (N,)
    n_symbols: int


def evaluate_monte_carlo(
    scn: Scenario,
    w: np.ndarray,
    n_symbols: int,
    rng: np.random.Generator,
    chunk: int = 20000,
    kind: str = "gaussian",
) -> MonteCarloEvaluation:
    """Send symbols of the given ``kind`` through the precoder, the amplifiers and the channel.

    The effective gain of user ``k`` is estimated by correlating its noise-free received signal
    with its own symbols; everything else in the received signal (interference and distortion)
    counts as disturbance, and the unit noise power is added analytically.
    """
    w = np.asarray(w, dtype=complex)
    k_users, n = scn.k, scn.n
    cross = np.zeros(k_users, dtype=complex)
    rx_power = np.zeros(k_users)
    sym_power = np.zeros(k_users)
    illum = np.zeros(scn.t)
    p_out = np.zeros(n)
    done = 0
    while done < n_symbols:
        m = min(chunk, n_symbols - done)
        s = symbols.draw(kind, (w.shape[1], m), rng)
        y = pa.amplify(scn.amp, w @ s)
        r = scn.hh @ y
        cross += np.sum(r * s[:k_users].conj(), axis=1)
        rx_power += np.sum(np.abs(r) ** 2, axis=1)
        sym_power += np.sum(np.abs(s[:k_users]) ** 2, axis=1)
        illum += np.sum(np.abs(scn.a_target.conj() @ y) ** 2, axis=1)
        p_out += np.sum(np.abs(y) ** 2, axis=1)
        done += m
    gain = cross / sym_power
    signal = np.abs(gain) ** 2 * sym_power / n_symbols
    disturbance = rx_power / n_symbols - signal
    return MonteCarloEvaluation(
        sindr=signal / (disturbance + 1.0),
        illum_total=illum / n_symbols,
        p_out=p_out / n_symbols,
        n_symbols=n_symbols,
    )
