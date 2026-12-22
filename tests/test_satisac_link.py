import numpy as np
import pytest

from satisac import link


def test_nadir_geometry():
    h = 600e3
    assert link.slant_range(h, 0.0) == pytest.approx(h)
    assert link.elevation(h, 0.0) == pytest.approx(np.pi / 2)
    assert link.ground_distance(h, 0.0) == pytest.approx(0.0, abs=1e-6)
    # horizon: elevation 0 at the largest nadir angle
    th = link.max_nadir_angle(h)
    assert link.elevation(h, th) == pytest.approx(0.0, abs=1e-6)
    assert link.slant_range(h, th) == pytest.approx(np.sqrt(h**2 + 2 * h * link.R_EARTH), rel=1e-6)
    with pytest.raises(ValueError):
        link.slant_range(h, th + 0.01)


def test_slant_range_matches_the_elevation_formula():
    h = 600e3
    e = np.radians(30.0)
    theta = link.max_nadir_angle(h, e)
    d_ref = np.sqrt(
        (link.R_EARTH * np.sin(e)) ** 2 + h**2 + 2 * h * link.R_EARTH
    ) - link.R_EARTH * np.sin(e)
    assert link.slant_range(h, theta) == pytest.approx(d_ref, rel=1e-12)
    assert link.elevation(h, theta) == pytest.approx(e, rel=1e-9)
    assert d_ref == pytest.approx(1075.0e3, rel=2e-3)  # 600 km at 30 degrees elevation


def test_ground_distance_round_trip_and_direction():
    h = 600e3
    theta = np.radians([1.0, 10.0, 40.0])
    s = link.ground_distance(h, theta)
    np.testing.assert_allclose(link.nadir_angle_from_ground_distance(h, s), theta, rtol=1e-10)
    u = link.direction_from_ground_offset(h, 3 * s[1] / 5, 4 * s[1] / 5)
    assert np.hypot(*u) == pytest.approx(np.sin(theta[1]))
    assert u[1] / u[0] == pytest.approx(4 / 3)
    np.testing.assert_allclose(link.direction_from_ground_offset(h, 0.0, 0.0), 0.0)
    assert link.nadir_angle(u) == pytest.approx(theta[1])


def test_link_budget_against_a_hand_calculation():
    # 2 GHz, 1000 km: free-space loss 20 log10(4 pi d / lambda) = 158.46 dB
    lam = link.C_LIGHT / 2e9
    assert -link.db(link.path_gain(1e6, lam)) == pytest.approx(158.46, abs=0.01)
    # k T B for 290 K and 1 MHz: -113.98 dBm
    assert link.db(link.noise_power(290.0, 1e6)) + 30 == pytest.approx(-113.98, abs=0.01)
    snr = link.element_snr(1.0, np.pi, 1e6, lam, 1.0, 290.0, 1e6, extra_loss=2.0)
    assert link.db(snr) == pytest.approx(0 + 4.97 - 158.46 - 3.01 + 143.98, abs=0.02)
    np.testing.assert_allclose(link.undb(link.db(3.7)), 3.7)


def test_echo_snr_scales_as_the_radar_equation():
    lam = 0.15
    base = link.echo_element_snr(2.0, 3.0, 8e5, lam, 100.0, 500.0, 0.1)
    expected = (
        2.0 * 9.0 * lam**2 * 100.0 * 0.1 / ((4 * np.pi) ** 3 * 8e5**4 * link.K_BOLTZMANN * 500.0)
    )
    assert base == pytest.approx(expected, rel=1e-12)
    assert link.echo_element_snr(2.0, 3.0, 16e5, lam, 100.0, 500.0, 0.1) == pytest.approx(base / 16)
