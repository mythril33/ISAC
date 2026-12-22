import numpy as np
import pytest

from satisac.array import UPA, element_gain


def test_positions_are_centred_and_ordered():
    arr = UPA(3, 2, dx=0.5, dy=0.7)
    pos = arr.positions()
    assert pos.shape == (6, 2)
    np.testing.assert_allclose(pos.mean(axis=0), 0.0, atol=1e-15)
    np.testing.assert_allclose(pos[0], [-0.5, -0.35])
    np.testing.assert_allclose(pos[1], [-0.5, 0.35])  # index = ix * ny + iy
    np.testing.assert_allclose(pos[2], [0.0, -0.35])


def test_steering_is_unit_modulus_and_matches_definition():
    arr = UPA(4, 3)
    u = np.array([0.2, -0.1])
    a = arr.steering(u)
    np.testing.assert_allclose(np.abs(a), 1.0)
    pos = arr.positions()
    np.testing.assert_allclose(a, np.exp(2j * np.pi * pos @ u))
    assert arr.steering(np.zeros((5, 7, 2))).shape == (5, 7, 12)
    np.testing.assert_allclose(arr.steering(np.zeros(2)), 1.0)


def test_conjugate_beamforming_adds_coherently_at_the_steered_direction():
    arr = UPA(6, 6)
    u0 = np.array([0.15, 0.05])
    y = arr.steering(u0) / np.sqrt(arr.n)  # unit total power
    field = arr.steering(u0).conj() @ y  # a(u0)^H y
    assert abs(field) ** 2 == pytest.approx(arr.n)
    off = (
        arr.steering(u0 + np.array([1.0 / (6 * 0.5), 0.0])).conj() @ y
    )  # first null of a 6-element row
    assert abs(off) ** 2 < 1e-20


def test_steering_derivatives_match_finite_differences():
    arr = UPA(4, 5, dx=0.5, dy=0.6)
    u = np.array([0.12, -0.3])
    dax, day = arr.steering_derivatives(u)
    eps = 1e-6
    num_x = (arr.steering(u + [eps, 0]) - arr.steering(u - [eps, 0])) / (2 * eps)
    num_y = (arr.steering(u + [0, eps]) - arr.steering(u - [0, eps])) / (2 * eps)
    np.testing.assert_allclose(dax, num_x, rtol=1e-7, atol=1e-7)
    np.testing.assert_allclose(day, num_y, rtol=1e-7, atol=1e-7)


def test_beamwidth_is_the_half_power_width_of_a_uniform_array():
    arr = UPA(16, 1)
    bw = arr.beamwidth_u()[0]
    y = np.ones(arr.n) / np.sqrt(arr.n)
    half = abs(arr.steering(np.array([bw / 2, 0.0])).conj() @ y) ** 2
    assert half / arr.n == pytest.approx(0.5, abs=0.005)


def test_element_gain_integrates_to_four_pi_over_the_front_hemisphere():
    # Gain pi*cos(theta) over the half space: integral of G dOmega = pi * pi = pi**2 < 4*pi,
    # i.e. the element radiates pi/4 of what an isotropic radiator of gain 1 would: a consistency
    # check of the formula, not of any efficiency claim.
    theta = np.linspace(0, np.pi / 2, 20001)
    u = np.stack([np.sin(theta), np.zeros_like(theta)], axis=-1)
    g = element_gain(u)
    integral = 2 * np.pi * np.trapezoid(g * np.sin(theta), theta)
    assert integral == pytest.approx(np.pi**2, rel=1e-6)
    assert element_gain(np.array([0.0, 0.0])) == pytest.approx(np.pi)
    assert element_gain(np.array([0.9, 0.9])) == 0.0


def test_invalid_arguments_are_rejected():
    with pytest.raises(ValueError):
        UPA(0, 4)
    with pytest.raises(ValueError):
        UPA(2, 2, dx=0.0)
    with pytest.raises(ValueError):
        UPA(2, 2).steering(np.zeros(3))
