"""Scenario: array, users, sensing directions and amplifier, in normalised units.

Normalisation. Powers are measured in units of the per-element saturation output power
(``amp.p_sat == 1`` for saturating models) and the receiver noise power of every user is one.
User ``k`` is then described by a single number ``g_k``, the signal-to-noise ratio it would see
if one element alone radiated its saturation power (:func:`satisac.link.element_snr`), and its
channel is ``h_k = sqrt(g_k) a(u_k)``.
"""

from dataclasses import dataclass, field
from functools import cached_property

import numpy as np

from .array import UPA


@dataclass(frozen=True)
class Scenario:
    """One transmit-design problem instance."""

    array: UPA
    user_u: np.ndarray  # (K, 2) direction cosines of the users
    user_gain: np.ndarray  # (K,) per-element saturation signal-to-noise ratios g_k
    target_u: np.ndarray  # (T, 2) sensing directions
    amp: object  # amplifier model (satisac.pa)
    n_sense: int = 1  # number of dedicated sensing streams M
    name: str = ""
    meta: dict = field(default_factory=dict, compare=False)

    def __post_init__(self) -> None:
        user_u = np.atleast_2d(np.asarray(self.user_u, dtype=float))
        target_u = np.atleast_2d(np.asarray(self.target_u, dtype=float))
        gain = np.atleast_1d(np.asarray(self.user_gain, dtype=float))
        if user_u.shape[1] != 2 or target_u.shape[1] != 2:
            raise ValueError("directions must have shape (., 2)")
        if gain.shape != (user_u.shape[0],):
            raise ValueError("user_gain must have one entry per user")
        if np.any(gain <= 0) or not np.all(np.isfinite(gain)):
            raise ValueError("user_gain must be positive and finite")
        for u in (user_u, target_u):
            if np.any(np.sum(u**2, axis=1) > 1.0):
                raise ValueError("direction cosines must satisfy ux**2 + uy**2 <= 1")
        # every power in the package is in units of the saturation power and every drive in
        # units of the saturation input power: the amplifier must be normalised accordingly
        for attr in ("gain", "a_sat"):
            if getattr(self.amp, attr, 1.0) != 1.0:
                raise ValueError(f"the amplifier must be normalised ({attr} = 1)")
        if self.n_sense < 0:
            raise ValueError("n_sense must be non-negative")
        for arr in (user_u, target_u, gain):
            arr.setflags(write=False)
        object.__setattr__(self, "user_u", user_u)
        object.__setattr__(self, "target_u", target_u)
        object.__setattr__(self, "user_gain", gain)

    @property
    def n(self) -> int:
        return self.array.n

    @property
    def k(self) -> int:
        return self.user_u.shape[0]

    @property
    def t(self) -> int:
        return self.target_u.shape[0]

    @property
    def n_streams(self) -> int:
        return self.k + self.n_sense

    @cached_property
    def hh(self) -> np.ndarray:
        """Channel matrix (K, N) with rows ``h_k^H = sqrt(g_k) a(u_k)^H``."""
        return np.sqrt(self.user_gain)[:, None] * self.array.steering(self.user_u).conj()

    @cached_property
    def a_target(self) -> np.ndarray:
        """Steering vectors of the sensing directions, shape (T, N)."""
        return self.array.steering(self.target_u)
