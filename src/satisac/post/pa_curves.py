"""Published amplifier curves used as amplifier models, for a sensitivity check only.

The curves are memoryless polynomials ``y = x (c_0 + c_1 |x|**2 + c_2 |x|**4 + ...)`` fitted by
their authors to measurements. They hold for ``|x| <= 1``, the largest input amplitude of the
measurement, and say nothing about larger inputs. A pulse-shaped signal at the drive the
emission rules permit does reach larger inputs, so a continuation has to be assumed;
:class:`MeasuredCurve` makes it explicit through one parameter, the headroom.

The stored main results do not use anything from here.
"""

from dataclasses import dataclass
from functools import cached_property

import numpy as np

# Table III of "Comparative Analysis and Behavioral Modelling of Power Amplifiers in FR3",
# arXiv 2610.19889v1 (2026); coefficients a_1, a_3, a_5, ... of its equation (1).
FR3_CURVES = {
    "GaN PA, 8 GHz, 100 MHz": (
        0.433677 - 0.0861185j,
        -0.611734 + 0.697125j,
        1.65269 - 2.22394j,
        -2.85069 + 3.95772j,
        2.55906 - 3.56465j,
        -0.906097 + 1.25627j,
    ),
    "TLPA, 7.225 GHz, 200 MHz": (
        0.991353 + 0.00156095j,
        -0.377013 - 0.0043936j,
        0.191939 - 0.00142087j,
    ),
    "TLPA, 15 GHz, 100 MHz": (0.461264 + 0.0013169j, -0.0766644 - 0.00409608j),
    "TLPA, 15 GHz, 200 MHz": (0.518208 + 0.00144462j, -0.111147 - 0.00481689j),
}


@dataclass(frozen=True)
class MeasuredCurve:
    """A polynomial amplifier curve with an explicit continuation beyond its measured range.

    ``coeffs``: complex coefficients ``c_0, c_1, ...`` of ``y = x sum_k c_k |x|**(2 k)``, valid
    for ``|x| <= 1``.
    ``headroom_db``: saturation output power above the output power at ``|x| = 1``. With 0 the
    output at ``|x| = 1`` is held for every larger input (a hard stop). With a positive value the
    polynomial is used up to ``splice`` and continued by the Rapp law that has the same output
    and the same slope there and saturates at the given level.
    ``phase``: with False the phase shift is dropped. Beyond the polynomial the phase is held.

    The input is scaled so that the small-signal gain and the saturation output are both 1, the
    convention of :class:`satisac.pa.Rapp`: a drive of 0 dB is the drive at which a linear
    amplifier would reach saturation.
    """

    coeffs: tuple
    headroom_db: float = 0.0
    splice: float = 0.9
    phase: bool = True

    def __post_init__(self):
        if self.headroom_db < 0.0:
            raise ValueError("headroom_db must not be negative")
        if not 0.0 < self.splice <= 1.0:
            raise ValueError("splice must lie in (0, 1]")
        r = np.linspace(0.0, self.end, 2001)[1:]
        if np.any(np.diff(np.abs(self.polynomial(r)) * r) <= 0.0):
            raise ValueError("the output must rise with the input over the part that is used")
        if self.headroom_db > 0.0 and not 0.0 < self._slope < 1.0:
            raise ValueError("no Rapp law continues this curve: the gain must fall at the splice")

    @property
    def end(self) -> float:
        """Input amplitude (scale of the polynomial) up to which the polynomial is used."""
        return 1.0 if self.headroom_db == 0.0 else self.splice

    def polynomial(self, r) -> np.ndarray:
        """Complex gain of the polynomial at input amplitude ``r`` (its own scale)."""
        return np.polynomial.polynomial.polyval(np.asarray(r, dtype=float) ** 2, self.coeffs)

    @cached_property
    def out_sat(self) -> float:
        """Saturation output amplitude on the scale of the polynomial."""
        return float(abs(self.polynomial(1.0)) * 10.0 ** (self.headroom_db / 20.0))

    @cached_property
    def _slope(self) -> float:
        """``-d ln|G| / d ln r`` at the splice: 0 for a linear amplifier, 1 in saturation."""
        c = np.asarray(self.coeffs)
        r2 = self.end**2
        g = self.polynomial(self.end)
        dg = np.sum(2.0 * np.arange(c.size) * c * r2 ** np.arange(c.size))  # r dG/dr
        return float(-np.real(dg * np.conj(g)) / abs(g) ** 2)

    @cached_property
    def continuation(self) -> tuple[float, float]:
        """Smoothness and small-signal gain of the Rapp law that continues the curve.

        For ``|G| = g / (1 + v)**(1 / (2 s))`` with ``v = (g r / out_sat)**(2 s)`` the slope is
        ``k = v / (1 + v)`` and the output is ``out_sat * k**(1 / (2 s))``; both are known at the
        splice, which gives ``s`` and then ``g``.
        """
        k = self._slope
        out = abs(self.polynomial(self.end)) * self.end / self.out_sat
        s = float(np.log(k) / (2.0 * np.log(out)))
        g = float(self.out_sat * (k / (1.0 - k)) ** (1.0 / (2.0 * s)) / self.end)
        return s, g

    @property
    def r_measured(self) -> float:
        """Normalised input amplitude at which the measured range ends."""
        return abs(self.coeffs[0]) / self.out_sat

    # normalised by construction, see the docstring
    p_sat = 1.0
    a_sat = 1.0
    gain = 1.0

    def complex_gain(self, r2, xp=np):
        c = self.coeffs
        u = (
            xp.asarray(r2) * (self.out_sat / abs(c[0])) ** 2
        )  # squared input, scale of the polynomial
        inside, outside = xp.minimum(u, self.end**2), xp.maximum(u, self.end**2)
        g = c[-1] / c[0]
        for a in c[-2::-1]:
            g = g * inside + a / c[0]
        mag = xp.sqrt(xp.real(g) ** 2 + xp.imag(g) ** 2)
        if self.headroom_db == 0.0:
            beyond = self.out_sat / xp.sqrt(outside)
        else:
            s, small = self.continuation
            x = 0.5 * xp.log(outside) + np.log(small / self.out_sat)
            beyond = small * xp.exp(-xp.logaddexp(0.0, 2.0 * s * x) / (2.0 * s))
        out = xp.where(u > self.end**2, beyond / abs(c[0]), mag)
        return out * (g / mag) if self.phase else out + 0.0j
