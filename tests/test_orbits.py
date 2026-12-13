import math

import numpy as np
import pytest

from leoloc.constants import OMEGA_EARTH
from leoloc.orbits import WalkerDelta, along_track_partials, inertial_velocity, propagate_ecef

# Non-default Earth rotation parameters: every function that takes them is tested with these too.
ROTATIONS = [{}, {"theta0_rad": 1.0, "omega_rad_s": 6.5e-5}]


def test_inertial_speed_and_radius_are_constant(walker):
    pos, vel = propagate_ecef(walker, np.array([0.0, 100.0, 200.0]))
    speed = np.linalg.norm(inertial_velocity(pos, vel), axis=-1)
    np.testing.assert_allclose(speed, walker.speed_m_s, rtol=1e-12)
    np.testing.assert_allclose(np.linalg.norm(pos, axis=-1), walker.semi_major_axis_m, atol=1e-6)


@pytest.mark.parametrize("rotation", ROTATIONS)
def test_ecef_velocity_matches_finite_difference(walker, rotation):
    t, h = np.array([0.0, 100.0, 200.0]), 1e-3
    _, vel = propagate_ecef(walker, t, **rotation)
    plus, _ = propagate_ecef(walker, t + h, **rotation)
    minus, _ = propagate_ecef(walker, t - h, **rotation)
    assert np.abs((plus - minus) / (2 * h) - vel).max() < 1e-5


def test_inertial_speed_is_constant_for_another_rotation_rate(walker):
    omega = 6.5e-5
    pos, vel = propagate_ecef(walker, np.array([0.0, 100.0, 200.0]), omega_rad_s=omega)
    speed = np.linalg.norm(inertial_velocity(pos, vel, omega), axis=-1)
    np.testing.assert_allclose(speed, walker.speed_m_s, rtol=1e-12)
    assert np.abs(np.linalg.norm(inertial_velocity(pos, vel), axis=-1) - walker.speed_m_s).max() > 1


def test_earth_rotates_eastward_and_the_orbit_is_prograde(walker):
    # Satellite 0 starts at its ascending node on the x axis. Its speed relative to the rotating
    # Earth follows from the velocity triangle; a reversed rotation or a retrograde orbit would
    # give 7899.44 m/s instead of 7292.22 m/s.
    pos, vel = propagate_ecef(walker, np.array([0.0]), sats=np.array([0]))
    v, a = walker.speed_m_s, walker.semi_major_axis_m
    cos_i = math.cos(math.radians(walker.inclination_deg))
    expected = math.sqrt(v**2 + (OMEGA_EARTH * a) ** 2 - 2.0 * v * OMEGA_EARTH * a * cos_i)
    np.testing.assert_allclose(pos[0, 0], [a, 0.0, 0.0], atol=1e-6)
    assert np.linalg.norm(vel[0, 0]) == pytest.approx(expected, rel=1e-12)
    assert vel[0, 0, 2] > 0.0  # northbound at the ascending node
    # One period later it is at the node again, and the node has moved west by omega * T.
    period = 2.0 * math.pi / walker.mean_motion_rad_s
    later, _ = propagate_ecef(walker, np.array([period]), sats=np.array([0]))
    assert abs(later[0, 0, 2]) < 1e-6
    assert math.atan2(later[0, 0, 1], later[0, 0, 0]) == pytest.approx(
        -OMEGA_EARTH * period, abs=1e-12
    )


def test_highest_latitude_equals_inclination(walker):
    pos, _ = propagate_ecef(walker, np.arange(0.0, 6000.0, 5.0))
    lat = np.degrees(np.arcsin(np.abs(pos[..., 2]).max() / walker.semi_major_axis_m))
    assert abs(lat - walker.inclination_deg) < 0.05


def test_plane_major_index_and_walker_phasing(walker):
    raan, u0 = walker.elements()
    s_count, t_count = walker.sats_per_plane, walker.n_sats
    k = 5 * s_count + 3  # plane 5, slot 3
    assert raan[k] == pytest.approx(2 * np.pi * 5 / walker.n_planes)
    assert u0[k] == pytest.approx(
        2 * np.pi * 3 / s_count + 2 * np.pi * walker.phasing * 5 / t_count
    )
    # Neighbouring planes differ in phase by 2 pi F / T.
    assert u0[s_count] - u0[0] == pytest.approx(2 * np.pi * walker.phasing / t_count)


@pytest.mark.parametrize("rotation", ROTATIONS)
def test_along_track_partials_match_finite_difference(walker, rotation):
    # A 100 m step keeps both error sources far below the tolerance: truncation is
    # eps^2 / (6 a^2) = 3.5e-11 and rounding of the 6.9e6 m coordinates is 4.7e-12.
    t, sats, eps = np.array([0.0, 37.0, 250.0]), np.array([0, 700, 1563]), 100.0
    dpos, dvel = along_track_partials(walker, t, sats=sats, **rotation)
    shift = np.full(sats.size, eps)
    p_plus, v_plus = propagate_ecef(walker, t, sats=sats, along_track_m=shift, **rotation)
    p_minus, v_minus = propagate_ecef(walker, t, sats=sats, along_track_m=-shift, **rotation)
    np.testing.assert_allclose((p_plus - p_minus) / (2 * eps), dpos, atol=1e-9)
    np.testing.assert_allclose((v_plus - v_minus) / (2 * eps), dvel, atol=1e-9)
    np.testing.assert_allclose(np.linalg.norm(dpos, axis=-1), 1.0, rtol=1e-12)


@pytest.mark.parametrize("bad", [dict(phasing=72), dict(n_planes=0), dict(altitude_m=-1.0)])
def test_walker_rejects_invalid_parameters(bad):
    args = dict(n_planes=72, sats_per_plane=22, phasing=1, altitude_m=550e3, inclination_deg=53.0)
    with pytest.raises(ValueError):
        WalkerDelta(**(args | bad))
