import numpy as np
import pytest

from leoloc.orbits import WalkerDelta, along_track_partials, inertial_velocity, propagate_ecef


def test_inertial_speed_and_radius_are_constant(walker):
    pos, vel = propagate_ecef(walker, np.array([0.0, 100.0, 200.0]))
    speed = np.linalg.norm(inertial_velocity(pos, vel), axis=-1)
    np.testing.assert_allclose(speed, walker.speed_m_s, rtol=1e-12)
    np.testing.assert_allclose(np.linalg.norm(pos, axis=-1), walker.semi_major_axis_m, atol=1e-6)


def test_ecef_velocity_matches_finite_difference(walker):
    t, h = np.array([0.0, 100.0, 200.0]), 1e-3
    _, vel = propagate_ecef(walker, t)
    plus, _ = propagate_ecef(walker, t + h)
    minus, _ = propagate_ecef(walker, t - h)
    assert np.abs((plus - minus) / (2 * h) - vel).max() < 1e-5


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


def test_along_track_partials_match_finite_difference(walker):
    t, sats, eps = np.array([0.0, 37.0, 250.0]), np.array([0, 700, 1563]), 1.0
    dpos, dvel = along_track_partials(walker, t, sats=sats)
    shift = np.full(sats.size, eps)
    p_plus, v_plus = propagate_ecef(walker, t, sats=sats, along_track_m=shift)
    p_minus, v_minus = propagate_ecef(walker, t, sats=sats, along_track_m=-shift)
    np.testing.assert_allclose((p_plus - p_minus) / (2 * eps), dpos, atol=1e-9)
    np.testing.assert_allclose((v_plus - v_minus) / (2 * eps), dvel, atol=1e-9)
    np.testing.assert_allclose(np.linalg.norm(dpos, axis=-1), 1.0, rtol=1e-12)


@pytest.mark.parametrize("bad", [dict(phasing=72), dict(n_planes=0), dict(altitude_m=-1.0)])
def test_walker_rejects_invalid_parameters(bad):
    args = dict(n_planes=72, sats_per_plane=22, phasing=1, altitude_m=550e3, inclination_deg=53.0)
    with pytest.raises(ValueError):
        WalkerDelta(**(args | bad))
