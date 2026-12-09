"""Shared scenario: geometry of the earlier simulation (Walker 72x22, 550 km, 53 deg; Ankara)."""

import numpy as np
import pytest

from leoloc.frames import enu_basis, geodetic_to_ecef
from leoloc.orbits import WalkerDelta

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
