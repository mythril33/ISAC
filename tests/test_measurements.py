from dataclasses import replace

import numpy as np
import pytest

from leoloc.fisher import along_track_design, predict, true_state
from leoloc.frames import elevation_deg
from leoloc.measurements import (
    Clock,
    ClockModel,
    MaskOn,
    add_noise,
    candidate_sats,
    geometry,
    simulate,
    visible,
)
from leoloc.orbits import propagate_ecef
from leoloc.rng import stream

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
    # bias_m is the bias at t0_s.
    later = Clock(bias_m=300.0, drift_m_s=0.5, t0_s=100.0)
    np.testing.assert_allclose(later.bias_at(t), [250.0, 255.0, 300.0])


@pytest.mark.parametrize("model", list(ClockModel))
@pytest.mark.parametrize("t0_s", [0.0, 100.0])
def test_noise_free_simulation_equals_prediction_at_truth(walker, user_pos, basis, model, t0_s):
    clock = Clock(bias_m=300.0, drift_m_s=0.5, t0_s=t0_s, model=model)
    obs = simulate(
        walker, user_pos, basis[2], t0_s + np.arange(0.0, 20.0), carrier_hz=CARRIER_HZ, clock=clock
    )
    x = np.r_[user_pos, clock.drift_m_s, clock.bias_m]
    z = np.concatenate([obs.z_rr, obs.z_pr])
    predicted = predict(obs, x, use_pr=True, clock_model=model, t0_s=t0_s)
    np.testing.assert_allclose(predicted, z, atol=1e-7)


@pytest.mark.parametrize(("sigma_fd_hz", "sigma_pr_m"), [(1.0, 3.0), (25.0, 0.4)])
def test_simulated_noise_has_the_requested_statistics(
    walker, user_pos, basis, sigma_fd_hz, sigma_pr_m
):
    t = np.arange(0.0, 300.0)
    kwargs = dict(carrier_hz=CARRIER_HZ, sigma_fd_hz=sigma_fd_hz, sigma_pr_m=sigma_pr_m)
    clean = simulate(walker, user_pos, basis[2], t, **kwargs)
    noisy = simulate(walker, user_pos, basis[2], t, rng=np.random.default_rng(7), **kwargs)
    n = clean.n
    assert noisy.n == n > 5000
    assert clean.sigma_rr == pytest.approx(299792458.0 / CARRIER_HZ * sigma_fd_hz)
    assert clean.sigma_pr == sigma_pr_m
    noise_rr, noise_pr = noisy.z_rr - clean.z_rr, noisy.z_pr - clean.z_pr
    assert np.std(noise_rr) == pytest.approx(clean.sigma_rr, rel=0.05)
    assert np.std(noise_pr) == pytest.approx(clean.sigma_pr, rel=0.05)
    assert abs(noise_rr.mean()) < 5.0 * clean.sigma_rr / np.sqrt(n)
    assert abs(noise_pr.mean()) < 5.0 * clean.sigma_pr / np.sqrt(n)
    assert abs(np.corrcoef(noise_rr, noise_pr)[0, 1]) < 5.0 / np.sqrt(n)


@pytest.mark.parametrize("mask_deg", [20.0, 35.0])
def test_exactly_the_pairs_above_the_mask_are_observed(walker, user_pos, basis, mask_deg):
    t = np.arange(0.0, 30.0)
    obs = simulate(walker, user_pos, basis[2], t, carrier_hz=CARRIER_HZ, mask_deg=mask_deg)
    pos, _ = propagate_ecef(walker, t)
    diff = pos - user_pos
    elevation = elevation_deg(diff / np.linalg.norm(diff, axis=-1)[..., None], basis[2])
    above = elevation > mask_deg
    assert obs.n == int(above.sum()) > 0
    np.testing.assert_array_equal(obs.t, t[np.nonzero(above)[0]])
    np.testing.assert_array_equal(obs.sat, np.nonzero(above)[1])


def test_observations_carry_the_believed_orbit_and_measurements_the_true_one(
    walker, user_pos, basis
):
    # The ephemeris-error experiments rest on this split: the receiver is given the broadcast
    # (believed) satellite states, while the measurements come from the displaced (true) orbit.
    t = np.arange(0.0, 30.0)
    clock = Clock()
    kwargs = dict(carrier_hz=CARRIER_HZ, clock=clock)
    plain = simulate(walker, user_pos, basis[2], t, **kwargs)
    eta = np.random.default_rng(4).normal(0.0, 10.0, walker.n_sats)
    shifted = simulate(walker, user_pos, basis[2], t, along_track_m=eta, **kwargs)
    assert shifted.n == plain.n
    np.testing.assert_array_equal(shifted.sat, plain.sat)
    # Believed states: exactly the undisplaced orbit.
    np.testing.assert_array_equal(shifted.sat_pos, plain.sat_pos)
    np.testing.assert_array_equal(shifted.sat_vel, plain.sat_vel)
    # Measurements: displaced by D eta to first order (and not at all if the split were lost).
    x = true_state(user_pos, clock, use_pr=True, t0_s=0.0)
    residual = np.concatenate([shifted.z_rr, shifted.z_pr]) - predict(
        shifted, x, use_pr=True, t0_s=0.0
    )
    design, sats = along_track_design(shifted, walker, user_pos, use_pr=True)
    expected = design @ eta[sats]
    assert np.abs(expected[shifted.n :]).max() > 5.0
    np.testing.assert_allclose(residual, expected, atol=1e-3 * np.abs(expected).max())


FIELDS = ("t", "sat", "sat_pos", "sat_vel", "z_rr", "z_pr", "sigma_rr", "sigma_pr", "elevation")


def assert_same_observations(a, b):
    for name in FIELDS:
        assert np.array_equal(getattr(a, name), getattr(b, name)), name


def test_the_mask_is_strict():
    user, up = np.array([6.4e6, 0.0, 0.0]), np.array([1.0, 0.0, 0.0])
    overhead = np.array([[[7.0e6, 0.0, 0.0]]])  # elevation is exactly 90 degrees
    assert visible(overhead, user, up, 90.0)[0].size == 0
    assert visible(overhead, user, up, np.nextafter(90.0, 0.0))[0].size == 1


def test_simulate_applies_the_same_strict_mask(walker, user_pos, basis):
    t = np.arange(0.0, 10.0)
    obs = simulate(walker, user_pos, basis[2], t, carrier_hz=CARRIER_HZ)
    lowest = float(obs.elevation.min())
    assert int(np.sum(obs.elevation == lowest)) == 1
    # A mask exactly at the lowest elevation drops that pair and no other.
    fewer = simulate(walker, user_pos, basis[2], t, carrier_hz=CARRIER_HZ, mask_deg=lowest)
    assert fewer.n == obs.n - 1
    assert fewer.elevation.min() > lowest


def pairs(obs):
    return set(zip(obs.t.tolist(), obs.sat.tolist(), strict=True))


def test_the_mask_follows_the_believed_orbit_unless_asked_otherwise(walker, user_pos, basis):
    t = np.arange(0.0, 60.0)
    kw = {"carrier_hz": CARRIER_HZ, "mask_deg": 20.0}
    clean = simulate(walker, user_pos, basis[2], t, **kw)
    # The observed pair closest to the mask, and a shift that takes it below the mask.
    diff = clean.sat_pos - user_pos
    el = elevation_deg(diff / np.linalg.norm(diff, axis=1)[:, None], basis[2])
    i = int(np.argmin(el))
    k, epoch = int(clean.sat[i]), float(clean.t[i])
    for shift_m in (50e3, -50e3):
        shift = np.zeros(walker.n_sats)
        shift[k] = shift_m
        pos, _ = propagate_ecef(
            walker, np.array([epoch]), sats=np.array([k]), along_track_m=[shift_m]
        )
        d = pos[0, 0] - user_pos
        if elevation_deg(d / np.linalg.norm(d), basis[2]) < 20.0:
            break
    else:
        pytest.fail("no shift moved the pair below the mask")

    believed = simulate(walker, user_pos, basis[2], t, along_track_m=shift, **kw)
    assert believed.n == clean.n
    assert pairs(believed) == pairs(clean)
    np.testing.assert_array_equal(believed.sat_pos, clean.sat_pos)

    true = simulate(walker, user_pos, basis[2], t, along_track_m=shift, mask_on=MaskOn.TRUE, **kw)
    assert (epoch, k) in pairs(believed)
    assert (epoch, k) not in pairs(true)
    # The true-geometry set is the one computed directly from the displaced orbits.
    true_pos, _ = propagate_ecef(walker, t, along_track_m=shift)
    ti, ki = visible(true_pos, user_pos, basis[2], 20.0)
    assert pairs(true) == set(zip(t[ti].tolist(), ki.tolist(), strict=True))
    # Either way the measurement of a pair comes from the true orbit.
    j = int(np.flatnonzero((believed.t == epoch) & (believed.sat == k))[0])
    truth = np.linalg.norm(pos[0, 0] - user_pos) + Clock().bias_at(epoch)
    assert believed.z_pr[j] == pytest.approx(truth, abs=1e-6)
    assert abs(believed.z_pr[j] - clean.z_pr[j]) > 1e3


def test_without_an_orbit_error_both_mask_options_agree(walker, user_pos, basis):
    # A shift of zero goes through the displaced-orbit code and must change nothing.
    t = np.arange(0.0, 60.0)
    kw = {"carrier_hz": CARRIER_HZ, "along_track_m": np.zeros(walker.n_sats)}
    a = simulate(walker, user_pos, basis[2], t, **kw)
    b = simulate(walker, user_pos, basis[2], t, mask_on=MaskOn.TRUE, **kw)
    assert_same_observations(a, b)
    assert_same_observations(a, simulate(walker, user_pos, basis[2], t, carrier_hz=CARRIER_HZ))


def test_add_noise_gives_the_same_draws_as_simulate(walker, user_pos, basis):
    t = np.arange(0.0, 10.0)
    kw = {"carrier_hz": CARRIER_HZ, "sigma_fd_hz": 2.0, "sigma_pr_m": 0.7}
    noisy = simulate(walker, user_pos, basis[2], t, rng=stream(5, "noise"), **kw)
    clean = simulate(walker, user_pos, basis[2], t, **kw)
    assert_same_observations(add_noise(clean, stream(5, "noise")), noisy)
    # Range-rate noise is drawn first, then pseudorange noise; the legacy streams rely on it.
    rng = stream(5, "noise")
    e_rr = rng.normal(0.0, clean.sigma_rr, clean.n)
    e_pr = rng.normal(0.0, clean.sigma_pr, clean.n)
    np.testing.assert_array_equal(noisy.z_rr, clean.z_rr + e_rr)
    np.testing.assert_array_equal(noisy.z_pr, clean.z_pr + e_pr)
    np.testing.assert_array_equal(clean.z_rr, simulate(walker, user_pos, basis[2], t, **kw).z_rr)


@pytest.mark.parametrize("window_s", [10.0, 300.0])
@pytest.mark.parametrize("mask_on", list(MaskOn))
def test_candidate_satellites_give_the_same_observations(
    walker, user_pos, basis, window_s, mask_on
):
    t = np.arange(0.0, window_s)
    shift = stream(11, "candidates").normal(0.0, 100.0, walker.n_sats)
    kw = {"carrier_hz": CARRIER_HZ, "mask_deg": 20.0, "along_track_m": shift, "mask_on": mask_on}
    sats = candidate_sats(walker, user_pos, basis[2], t, mask_deg=20.0)
    full = simulate(walker, user_pos, basis[2], t, **kw)
    assert_same_observations(simulate(walker, user_pos, basis[2], t, sats=sats, **kw), full)
    assert set(full.sat.tolist()) <= set(sats.tolist())
    assert sats.size < walker.n_sats / 10
    assert np.all(np.diff(sats) > 0)


def test_candidates_are_sampled_inside_the_window(walker, user_pos, basis):
    # In this window one satellite is above the mask only in the middle: it is below the lowered
    # mask at both ends. Sampling the ends alone misses it; the default sampling does not.
    t = 300.0 + np.arange(0.0, 300.0)
    full = set(simulate(walker, user_pos, basis[2], t, carrier_hz=CARRIER_HZ).sat.tolist())
    ends = candidate_sats(walker, user_pos, basis[2], t, mask_deg=20.0, step_s=1e9)
    assert len(full - set(ends.tolist())) == 1
    sats = candidate_sats(walker, user_pos, basis[2], t, mask_deg=20.0)
    assert full <= set(sats.tolist())


def test_candidate_margin_must_cover_the_sampling_step(walker, user_pos, basis):
    # With no margin and one sample, a satellite that rises during the window is missed.
    t = np.arange(0.0, 300.0)
    full = simulate(walker, user_pos, basis[2], t, carrier_hz=CARRIER_HZ)
    few = candidate_sats(
        walker, user_pos, basis[2], t[:1], mask_deg=20.0, margin_deg=0.0, step_s=1e9
    )
    assert not set(full.sat.tolist()) <= set(few.tolist())


def test_candidate_margin_lowers_the_mask(walker, user_pos, basis):
    t = np.arange(0.0, 60.0)
    args = (walker, user_pos, basis[2], t)
    wide = candidate_sats(*args, mask_deg=20.0, margin_deg=5.0)
    np.testing.assert_array_equal(wide, candidate_sats(*args, mask_deg=15.0, margin_deg=0.0))
    np.testing.assert_array_equal(wide, candidate_sats(*args, mask_deg=20.0))
    tight = candidate_sats(*args, mask_deg=20.0, margin_deg=0.0)
    assert set(tight.tolist()) < set(wide.tolist())


# --- per-pair noise, elevation and selection (issue #14, part 14a) ------------------------------


@pytest.mark.parametrize("mask_on", list(MaskOn))
def test_observations_carry_the_elevation_the_mask_used(walker, user_pos, basis, mask_on):
    # Orbit errors of 20 km, so that the believed and the true elevation differ visibly.
    t = np.arange(0.0, 30.0)
    shift = stream(13, "elevation").normal(0.0, 20e3, walker.n_sats)
    kw = {"carrier_hz": CARRIER_HZ, "along_track_m": shift, "mask_on": mask_on}
    obs = simulate(walker, user_pos, basis[2], t, **kw)
    true_pos = propagate_ecef(walker, t, along_track_m=shift)[0][obs.t.astype(int), obs.sat]

    def by_hand(pos):
        diff = pos - user_pos
        return np.degrees(np.arcsin(diff @ basis[2] / np.linalg.norm(diff, axis=1)))

    used, other = by_hand(obs.sat_pos), by_hand(true_pos)
    if mask_on is MaskOn.TRUE:
        used, other = other, used
    np.testing.assert_allclose(obs.elevation, used, atol=1e-9)
    assert obs.elevation.min() > 20.0
    assert np.abs(used - other).max() > 0.1  # the two geometries are told apart


def test_select_keeps_the_chosen_pairs_in_order(walker, user_pos, basis):
    obs = simulate(
        walker, user_pos, basis[2], np.arange(0.0, 10.0), carrier_hz=CARRIER_HZ, rng=stream(1, "x")
    )
    keep = obs.elevation > 40.0
    assert 0 < keep.sum() < obs.n
    part = obs.select(keep)
    assert part.n == keep.sum()
    for name in ("t", "sat", "sat_pos", "sat_vel", "z_rr", "z_pr", "elevation"):
        np.testing.assert_array_equal(getattr(part, name), getattr(obs, name)[keep], err_msg=name)
    assert (part.sigma_rr, part.sigma_pr) == (obs.sigma_rr, obs.sigma_pr)
    # Per-pair standard deviations are cut with the pairs.
    s_rr, s_pr = np.linspace(0.01, 0.05, obs.n), np.linspace(1.0, 5.0, obs.n)
    cut = replace(obs, sigma_rr=s_rr, sigma_pr=s_pr).select(keep)
    np.testing.assert_array_equal(cut.sigma_rr, s_rr[keep])
    np.testing.assert_array_equal(cut.sigma_pr, s_pr[keep])
    assert_same_observations(obs.select(np.ones(obs.n, dtype=bool)), obs)
    with pytest.raises(ValueError, match="boolean"):
        obs.select(keep[:-1])
    with pytest.raises(ValueError, match="boolean"):
        obs.select(keep.astype(int))


def test_per_pair_values_must_have_one_entry_per_pair(walker, user_pos, basis):
    obs = simulate(walker, user_pos, basis[2], np.arange(0.0, 5.0), carrier_hz=CARRIER_HZ)
    with pytest.raises(ValueError, match="sigma_rr"):
        replace(obs, sigma_rr=np.ones(obs.n + 1))
    with pytest.raises(ValueError, match="sigma_pr"):
        replace(obs, sigma_pr=np.ones((obs.n, 1)))
    with pytest.raises(ValueError, match="elevation"):
        replace(obs, elevation=obs.elevation[:-1])
    with pytest.raises(ValueError, match="sigma_rr"):
        replace(obs, sigma_rr=np.ones(1))  # one value is not broadcast over the pairs
    for bad in (0.0, -1.0, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="finite and positive"):
            replace(obs, sigma_pr=bad)
        values = np.ones(obs.n)
        values[3] = bad
        with pytest.raises(ValueError, match="finite and positive"):
            replace(obs, sigma_rr=values)


def test_per_pair_values_are_a_private_read_only_copy(walker, user_pos, basis):
    obs = simulate(walker, user_pos, basis[2], np.arange(0.0, 5.0), carrier_hz=CARRIER_HZ)
    values = np.full(obs.n, 2.0)
    per_pair = replace(obs, sigma_pr=values)
    values *= 10.0  # the caller's array changes; the observations must not
    np.testing.assert_array_equal(per_pair.sigma_pr, np.full(obs.n, 2.0))
    with pytest.raises(ValueError, match="read-only"):
        per_pair.sigma_pr[0] = 5.0
    noisy = add_noise(per_pair, stream(3, "noise"))
    np.testing.assert_array_equal(noisy.sigma_pr, per_pair.sigma_pr)


def test_an_empty_selection_is_an_empty_window(walker, user_pos, basis):
    obs = simulate(walker, user_pos, basis[2], np.arange(0.0, 5.0), carrier_hz=CARRIER_HZ)
    per_pair = replace(obs, sigma_rr=np.full(obs.n, 0.1))
    none = per_pair.select(np.zeros(obs.n, dtype=bool))
    assert none.n == 0
    assert none.sat_pos.shape == (0, 3) and none.sigma_rr.shape == (0,)
    assert add_noise(none, stream(3, "noise")).n == 0


def test_noise_follows_the_standard_deviation_of_each_pair(walker, user_pos, basis):
    clean = simulate(walker, user_pos, basis[2], np.arange(0.0, 120.0), carrier_hz=CARRIER_HZ)
    loud = clean.elevation < np.median(clean.elevation)
    sigma_rr, sigma_pr = np.where(loud, 0.5, 0.05), np.where(loud, 30.0, 3.0)
    noisy = add_noise(replace(clean, sigma_rr=sigma_rr, sigma_pr=sigma_pr), stream(7, "noise"))
    for error, sigma in ((noisy.z_rr - clean.z_rr, sigma_rr), (noisy.z_pr - clean.z_pr, sigma_pr)):
        for group in (loud, ~loud):
            n = int(group.sum())
            assert n > 500
            # Five standard errors of a sample standard deviation.
            assert np.std(error[group] / sigma[group]) == pytest.approx(1.0, abs=5 / np.sqrt(2 * n))
        assert np.std(error[loud]) > 5 * np.std(error[~loud])
    # One value per pair, all equal, is the scalar case.
    same = replace(
        clean,
        sigma_rr=np.full(clean.n, clean.sigma_rr),
        sigma_pr=np.full(clean.n, clean.sigma_pr),
    )
    a, b = add_noise(same, stream(7, "noise")), add_noise(clean, stream(7, "noise"))
    np.testing.assert_allclose(a.z_rr, b.z_rr, rtol=1e-15, atol=0)
    np.testing.assert_allclose(a.z_pr, b.z_pr, rtol=1e-15, atol=0)
    # One of the two per pair, the other a single number: each keeps its own values.
    mixed = add_noise(replace(clean, sigma_pr=sigma_pr), stream(7, "noise"))
    np.testing.assert_allclose(mixed.z_rr, b.z_rr, rtol=1e-15, atol=0)
    assert np.std((mixed.z_pr - clean.z_pr)[loud]) > 5 * np.std((mixed.z_pr - clean.z_pr)[~loud])
    mixed = add_noise(replace(clean, sigma_rr=sigma_rr), stream(7, "noise"))
    assert np.std((mixed.z_rr - clean.z_rr)[loud]) > 5 * np.std((mixed.z_rr - clean.z_rr)[~loud])
    assert np.std(mixed.z_pr - clean.z_pr) == pytest.approx(clean.sigma_pr, rel=0.1)
