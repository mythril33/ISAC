"""Shared scenario: geometry of the earlier simulation (Walker 72x22, 550 km, 53 deg; Ankara)."""

import os

# One thread per numerical library: the problems are small, and thread pools oversubscribe the
# CPUs of a shared runner. Must be set before numpy and jax are imported.
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault(
    "XLA_FLAGS", "--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
)

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from leoloc.frames import enu_basis, geodetic_to_ecef  # noqa: E402
from leoloc.orbits import WalkerDelta  # noqa: E402

LAT_DEG, LON_DEG, H_M = 39.93, 32.85, 900.0
CARRIER_HZ = 11.325e9


@pytest.fixture(scope="session")
def walker() -> WalkerDelta:
    return WalkerDelta(
        n_planes=72, sats_per_plane=22, phasing=1, altitude_m=550e3, inclination_deg=53.0
    )


@pytest.fixture(scope="session")
def user_pos() -> np.ndarray:
    return geodetic_to_ecef(LAT_DEG, LON_DEG, H_M)


@pytest.fixture(scope="session")
def basis() -> np.ndarray:
    return enu_basis(LAT_DEG, LON_DEG)
