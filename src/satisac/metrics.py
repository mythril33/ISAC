"""Communication and sensing metrics.

Conventions. The transmit array radiates ``y`` (one complex sample per element). User ``k``
receives ``r_k = h_k^H y + n_k`` and the field at a direction ``u`` is proportional to
``a(u)^H y``. Channel matrices are stored with one row per user, ``hh[k] = h_k^H``.

Functions that take ``xp`` work with ``numpy`` and with ``jax.numpy``.
"""

import numpy as np


def sindr(hh, w, b, c_d, noise=1.0, xp=np):
    """Signal-to-interference-noise-and-distortion ratios of the users.

    ``hh``: (K, N) rows ``h_k^H``; ``w``: (N, K + M) precoder whose first K columns carry the
    user streams; ``b``: (N,) Bussgang gains; ``c_d``: (N, N) distortion covariance.

    Returns ``(sindr, signal, interference, distortion)``, each of shape (K,). The distortion is
    treated as noise uncorrelated with every stream.
    """
    k = hh.shape[0]
    gains = hh @ (b[:, None] * w)  # (K, K + M)
    power = xp.real(gains) ** 2 + xp.imag(gains) ** 2
    signal = xp.diagonal(power[:, :k])
    interference = xp.sum(power, axis=1) - signal
    distortion = xp.real(xp.sum((hh @ c_d) * xp.conj(hh), axis=1))
    return signal / (interference + distortion + noise), signal, interference, distortion


def rate(sindr_values, xp=np):
    """Achievable rate in bit/s/Hz with Gaussian signalling and distortion treated as noise."""
    return xp.log2(1.0 + sindr_values)


def quadratic_form(a, r, xp=np):
    """``a_t^H R a_t`` for each row ``a_t`` of ``a`` (shape (T, N)); real, shape (T,)."""
    return xp.real(xp.sum(xp.conj(a) * (a @ r.T), axis=1))


def radiation_pattern(array, r, u_grid):
    """Radiated power density ``a(u)^H R a(u)`` on a grid of directions (numpy)."""
    a = array.steering(u_grid).reshape(-1, array.n)
    return quadratic_form(a, r).reshape(np.asarray(u_grid).shape[:-1])


def monostatic_fim(array, u, r, alpha: complex, snr_scale: float = 1.0) -> np.ndarray:
    """Fisher information for ``(ux, uy, Re alpha, Im alpha)`` of a monostatic point target.

    Model: the same array transmits and receives. With transmit samples ``y_l`` (sample
    covariance ``R = (1/L) sum_l y_l y_l^H``) the received snapshots are

        z_l = alpha conj(a(u)) a(u)^H y_l + n_l,   n_l ~ CN(0, sigma**2 I),

    where ``conj(a)`` is the receive steering vector that reciprocity gives for the convention
    ``field ~ a^H y``. ``snr_scale = L / sigma**2``. Only ``a^H R a``, ``a^H R da`` and
    ``da^H R da`` enter, through ``tr(A_i R A_j^H)`` with ``A = conj(a) a^H``.
    """
    a = array.steering(np.asarray(u, dtype=float))
    dax, day = array.steering_derivatives(np.asarray(u, dtype=float))
    c = a.conj()
    mats = [np.outer(c, a.conj())]  # A = conj(a) a^H
    for da in (dax, day):
        mats.append(np.outer(da.conj(), a.conj()) + np.outer(c, da.conj()))
    # Derivatives of the mean with respect to (ux, uy, Re alpha, Im alpha), up to the factor y_l.
    d_mats = [alpha * mats[1], alpha * mats[2], mats[0], 1j * mats[0]]
    fim = np.empty((4, 4))
    for i in range(4):
        for j in range(4):
            fim[i, j] = 2.0 * snr_scale * np.real(np.trace(d_mats[i] @ r @ d_mats[j].conj().T))
    return fim


def angle_crb(array, u, r, alpha: complex, snr_scale: float = 1.0) -> np.ndarray:
    """Cramér-Rao bound (2 x 2) for the direction cosines, target amplitude unknown."""
    fim = monostatic_fim(array, u, r, alpha, snr_scale)
    schur = fim[:2, :2] - fim[:2, 2:] @ np.linalg.solve(fim[2:, 2:], fim[2:, :2])
    return np.linalg.inv(schur)
