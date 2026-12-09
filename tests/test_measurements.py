import numpy as np
import pytest

from leoloc.fisher import predict
from leoloc.frames import elevation_deg
from leoloc.measurements import Clock, ClockModel, geometry, simulate
from leoloc.orbits import propagate_ecef

from .conftest import CARRIER_HZ


def test_range_rate_matches_derivative_of_range(walker, user_pos):
    t, h, sats = np.array([10.0, 200.0, 333.9]), 1e-3, np.array([1563, 1500, 20])
    pos, vel = propagate_ecef(walker, t, sats=sats)
    _, _, rate = geometry(pos, vel, user_pos)
    r_plus, _, _ = geometry(*propagate_ecef(walker, t + h, sats=sats), user_pos)
    r_minus, _, _ = geometry(*propagate_ecef(walker, t - h, sats=sats), user_pos)
    np.testing.assert_allclose((r_plus - r_minus) / (2 * h), rate, atol=1e-5)


def test_doppler_is_zero_at_closest_approach(walker, user_pos):
    t = np.arange(300.0, 370.0, 0.01)
    pos, vel = propagate_ecef(walker, t, sats=np.array([1563]))
    rng, _, rate = geometry(pos[:, 0], vel[:, 0], user_pos)
    i = int(np.argmin(rng))
    assert 0 < i < t.size - 1
    assert rate[i - 1] < 0.0 < rate[i + 1]  # approaching, then receding
    accel = np.abs(np.gradient(rate, t)[i])
    assert abs(rate[i]) <= accel * 0.01


def test_translation_gauge_leaves_measurements_unchanged(walker, user_pos):
    pos, vel = propagate_ecef(walker, np.array([0.0, 60.0]), sats=np.arange(40))
    shift = np.array([1234.5, -987.0, 456.25])
    before = geometry(pos, vel, user_pos)
    after = geometry(pos + shift, vel, user_pos + shift)
    for b, a in zip(before, after, strict=True):
        np.testing.assert_allclose(a, b, rtol=1e-12, atol=1e-9)


def test_clock_models():
    t = np.array([0.0, 10.0, 100.0])
    consistent = Clock(bias_m=300.0, drift_m_s=0.5, model=ClockModel.CONSISTENT)
    legacy = Clock(bias_m=300.0, drift_m_s=0.5, model=ClockModel.LEGACY)
    np.testing.assert_allclose(consistent.bias_at(t), [300.0, 305.0, 350.0])
    np.testing.assert_allclose(legacy.bias_at(t), 300.0)


@pytest.mark.parametrize("model", list(ClockModel))
def test_noise_free_simulation_equals_prediction_at_truth(walker, user_pos, basis, model):
    clock = Clock(bias_m=300.0, drift_m_s=0.5, model=model)
    obs = simulate(
        walker, user_pos, basis[2], np.arange(0.0, 20.0), carrier_hz=CARRIER_HZ, clock=clock
    )
    x = np.r_[user_pos, clock.drift_m_s, clock.bias_m]
    z = np.concatenate([obs.z_rr, obs.z_pr])
    np.testing.assert_allclose(predict(obs, x, use_pr=True, clock_model=model), z, atol=1e-7)


def test_simulated_noise_has_the_requested_spread(walker, user_pos, basis):
    t = np.arange(0.0, 300.0)
    clean = simulate(walker, user_pos, basis[2], t, carrier_hz=CARRIER_HZ)
    noisy = simulate(
        walker, user_pos, basis[2], t, carrier_hz=CARRIER_HZ, rng=np.random.default_rng(7)
    )
    assert noisy.n == clean.n > 5000
    assert np.std(noisy.z_rr - clean.z_rr) == pytest.approx(clean.sigma_rr, rel=0.05)
    assert np.std(noisy.z_pr - clean.z_pr) == pytest.approx(clean.sigma_pr, rel=0.05)


def test_only_satellites_above_the_mask_are_observed(walker, user_pos, basis):
    obs = simulate(
        walker, user_pos, basis[2], np.arange(0.0, 30.0), carrier_hz=CARRIER_HZ, mask_deg=20.0
    )
    _, los, _ = geometry(obs.sat_pos, obs.sat_vel, user_pos)
    assert elevation_deg(los, basis[2]).min() > 20.0
