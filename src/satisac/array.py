"""Uniform planar array: element positions, steering vectors and their derivatives.

Directions are direction cosines ``u = (ux, uy)`` in the array frame: the array lies in the
x-y plane and its boresight is +z, so ``uz = sqrt(1 - ux**2 - uy**2)`` and ``|u| <= 1``.
Lengths are in wavelengths. Steering vectors have unit-modulus entries; the element gain is
kept separate (see :func:`element_gain`) and enters the channel gain, not the steering vector.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class UPA:
    """Uniform planar array with ``nx * ny`` elements and spacing in wavelengths."""

    nx: int
    ny: int
    dx: float = 0.5
    dy: float = 0.5

    def __post_init__(self) -> None:
        if self.nx < 1 or self.ny < 1:
            raise ValueError("nx and ny must be at least 1")
        if not (self.dx > 0 and self.dy > 0):
            raise ValueError("element spacing must be positive")

    @property
    def n(self) -> int:
        return self.nx * self.ny

    def positions(self) -> np.ndarray:
        """Element positions in wavelengths, shape (n, 2), centred on the array centre.

        Element index ``i = ix * ny + iy``.
        """
        x = (np.arange(self.nx) - (self.nx - 1) / 2) * self.dx
        y = (np.arange(self.ny) - (self.ny - 1) / 2) * self.dy
        gx, gy = np.meshgrid(x, y, indexing="ij")
        return np.stack([gx.ravel(), gy.ravel()], axis=-1)

    def steering(self, u: np.ndarray) -> np.ndarray:
        """Steering vectors ``a(u)``, shape ``u.shape[:-1] + (n,)``.

        ``a_i(u) = exp(j 2 pi (x_i ux + y_i uy))``. With the convention ``r = h^H y`` and
        ``h = sqrt(beta) a(u)``, transmitting ``y = a(u) / sqrt(n)`` adds coherently at ``u``.
        """
        u = np.asarray(u, dtype=float)
        if u.shape[-1] != 2:
            raise ValueError("u must have a last axis of length 2")
        phase = 2.0 * np.pi * (u @ self.positions().T)
        return np.exp(1j * phase)

    def steering_derivatives(self, u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Partial derivatives of :meth:`steering` with respect to ``ux`` and ``uy``."""
        a = self.steering(u)
        pos = self.positions()
        return 1j * 2.0 * np.pi * pos[:, 0] * a, 1j * 2.0 * np.pi * pos[:, 1] * a

    def beamwidth_u(self) -> tuple[float, float]:
        """Half-power beamwidth of the uniformly weighted array in direction cosines.

        Uses the uniform-linear-array value ``0.886 / (n d)`` per axis (broadside, large n).
        """
        return 0.886 / (self.nx * self.dx), 0.886 / (self.ny * self.dy)


def element_gain(u: np.ndarray, peak_gain: float = np.pi, exponent: float = 1.0) -> np.ndarray:
    """Element power gain ``peak_gain * cos(theta)**exponent`` (linear), zero behind the array.

    The default, ``pi * cos(theta)``, is the gain of an element occupying half a wavelength
    squared in a large array (aperture ``A = lambda**2 / 4`` gives ``4 pi A / lambda**2 = pi``),
    with the projected-aperture roll-off.
    """
    u = np.asarray(u, dtype=float)
    s2 = np.sum(u**2, axis=-1)
    cos_theta = np.sqrt(np.clip(1.0 - s2, 0.0, None))
    return np.where(s2 <= 1.0, peak_gain * cos_theta**exponent, 0.0)
