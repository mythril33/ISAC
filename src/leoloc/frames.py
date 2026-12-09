"""WGS84 geodetic to ECEF conversion and the local east-north-up basis."""

import numpy as np

from .constants import E2_EARTH, R_EARTH


def geodetic_to_ecef(lat_deg: float, lon_deg: float, h_m: float) -> np.ndarray:
    """ECEF position [m] of a point given by WGS84 geodetic latitude, longitude and height."""
    lat, lon = np.radians(lat_deg), np.radians(lon_deg)
    n = R_EARTH / np.sqrt(1.0 - E2_EARTH * np.sin(lat) ** 2)
    return np.array(
        [
            (n + h_m) * np.cos(lat) * np.cos(lon),
            (n + h_m) * np.cos(lat) * np.sin(lon),
            (n * (1.0 - E2_EARTH) + h_m) * np.sin(lat),
        ]
    )


def enu_basis(lat_deg: float, lon_deg: float) -> np.ndarray:
    """Rows are the unit vectors east, north and up (ellipsoid normal) in ECEF.

    The matrix rotates an ECEF vector into local east-north-up components.
    """
    lat, lon = np.radians(lat_deg), np.radians(lon_deg)
    east = np.array([-np.sin(lon), np.cos(lon), 0.0])
    north = np.array([-np.sin(lat) * np.cos(lon), -np.sin(lat) * np.sin(lon), np.cos(lat)])
    up = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    return np.vstack([east, north, up])


def elevation_deg(los: np.ndarray, up: np.ndarray) -> np.ndarray:
    """Elevation [deg] of unit line-of-sight vectors ``los`` (..., 3) above the local horizon."""
    return np.degrees(np.arcsin(np.clip(los @ up, -1.0, 1.0)))
