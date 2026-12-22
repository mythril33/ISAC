"""Symbol streams with unit average power."""

import numpy as np

_QAM16 = np.array([-3.0, -1.0, 1.0, 3.0]) / np.sqrt(10.0)
# DVB-S2 4+12 APSK with ring ratio 2.85 (the value used with code rate 3/4), unit average power
_R1 = 1.0 / np.sqrt((4 + 12 * 2.85**2) / 16)
_APSK16 = np.concatenate(
    [
        _R1 * np.exp(1j * (np.pi / 4 + np.pi / 2 * np.arange(4))),
        2.85 * _R1 * np.exp(1j * (np.pi / 12 + np.pi / 6 * np.arange(12))),
    ]
)
KINDS = ("gaussian", "qpsk", "16qam", "16apsk")


def draw(kind: str, shape, rng: np.random.Generator) -> np.ndarray:
    """Independent symbols of the given kind, complex, ``E|s|^2 = 1``."""
    if kind == "gaussian":
        return (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2.0)
    if kind == "qpsk":
        bits = rng.integers(0, 2, size=(2, *np.atleast_1d(shape)))
        return ((2 * bits[0] - 1) + 1j * (2 * bits[1] - 1)) / np.sqrt(2.0)
    if kind == "16qam":
        idx = rng.integers(0, 4, size=(2, *np.atleast_1d(shape)))
        return _QAM16[idx[0]] + 1j * _QAM16[idx[1]]
    if kind == "16apsk":
        return _APSK16[rng.integers(0, 16, size=shape)]
    raise ValueError(f"unknown symbol kind '{kind}'; choose from {KINDS}")
