import numpy as np

from leoloc.constants import F_EARTH, R_EARTH
from leoloc.frames import elevation_deg, enu_basis, geodetic_to_ecef


def test_geodetic_to_ecef_reference_points():
    np.testing.assert_allclose(geodetic_to_ecef(0.0, 0.0, 0.0), [R_EARTH, 0.0, 0.0], atol=1e-6)
    np.testing.assert_allclose(geodetic_to_ecef(0.0, 90.0, 0.0), [0.0, R_EARTH, 0.0], atol=1e-6)
    np.testing.assert_allclose(
        geodetic_to_ecef(90.0, 0.0, 0.0), [0.0, 0.0, R_EARTH * (1.0 - F_EARTH)], atol=1e-6
    )


def test_enu_basis_is_orthonormal_and_right_handed():
    e, n, u = enu_basis(39.93, 32.85)
    np.testing.assert_allclose(np.vstack([e, n, u]) @ np.vstack([e, n, u]).T, np.eye(3), atol=1e-15)
    np.testing.assert_allclose(np.cross(e, n), u, atol=1e-15)


def test_up_is_the_ellipsoid_normal():
    # Raising the height moves the point along the local up direction.
    lat, lon = 39.93, 32.85
    step = geodetic_to_ecef(lat, lon, 1001.0) - geodetic_to_ecef(lat, lon, 1000.0)
    np.testing.assert_allclose(step, enu_basis(lat, lon)[2], atol=1e-9)


def test_elevation_of_zenith_and_horizon():
    e, n, u = enu_basis(10.0, 20.0)
    np.testing.assert_allclose(elevation_deg(np.vstack([u, e, n]), u), [90.0, 0.0, 0.0], atol=1e-12)
