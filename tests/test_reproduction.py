"""Fast regression checks against the audit numbers (full report: scripts/repro_audit_n0.py)."""

import numpy as np
import pytest

from leoloc import legacy
from leoloc.fisher import position_rms_bound
from leoloc.measurements import geometry
from leoloc.orbits import propagate_ecef


def test_p2_closest_satellite_and_time():
    t = np.arange(0.0, 600.0, 1.0)
    pos, _ = propagate_ecef(legacy.WALKER, t)
    rng = np.linalg.norm(pos - legacy.user_pos(), axis=-1)
    assert int(np.argmin(rng.min(axis=0))) == 1563
    fine = np.arange(0.0, 600.0, 0.1)
    p, v = propagate_ecef(legacy.WALKER, fine, sats=np.array([1563]))
    r, _, rate = geometry(p[:, 0], v[:, 0], legacy.user_pos())
    i = int(np.argmin(r))
    assert fine[i] == pytest.approx(333.9)
    assert r[i] / 1e3 == pytest.approx(558.4254327150205, abs=1e-6)
    assert rate[i] == pytest.approx(1.9899211404781454, abs=1e-6)


@pytest.mark.parametrize(("window", "k", "n"), [(10, 18, 174), (60, 21, 1041), (300, 38, 5354)])
def test_p9_visible_satellites_and_measurements(window, k, n):
    obs = legacy.observations(window)
    assert (obs.satellites().size, obs.n) == (k, n)


@pytest.mark.parametrize(
    ("altitude_aid", "target"),
    [
        (False, [0.47971991852556417, 0.25462352167233976, 0.4366859470040012]),
        (True, [0.4797192992534783, 0.25462133285121746, 0.43627002884316135]),
    ],
)
def test_p4_position_sigmas_doppler_30s(altitude_aid, target):
    # The audit log gives these to 16 digits. The aided row is the only target that fixes the
    # altitude aid (its row and its sigma): without the aid the up component is 0.43669.
    cov = np.linalg.inv(legacy.fim(30, use_pr=False, altitude_aid=altitude_aid))
    sig = [float(np.sqrt(e @ cov[:3, :3] @ e)) for e in legacy.basis()]
    np.testing.assert_allclose(sig, target, rtol=1e-9)


@pytest.mark.parametrize(
    ("use_pr", "window", "target"),
    [(False, 10, "1.171"), (False, 60, "0.487"), (True, 10, "0.793"), (True, 60, "0.325")],
)
def test_p5_crb_with_altitude_aid(use_pr, window, target):
    # To the printed digits: without the aid the 10 s rows read 1.172 and 0.794.
    cov = np.linalg.inv(legacy.fim(window, use_pr=use_pr, altitude_aid=True))
    assert f"{position_rms_bound(cov):.3f}" == target


@pytest.mark.parametrize(
    ("sigma_fd_hz", "carrier_hz", "target"),
    [
        (1.0, legacy.CARRIER_HZ, "0.49"),
        (10.0, legacy.CARRIER_HZ, "4.79"),
        (100.0, legacy.CARRIER_HZ, "38.87"),
        (1000.0, legacy.CARRIER_HZ, "376.91"),
        (1.0, 2e9, "2.74"),
    ],
)
def test_p6b_p6c_crb_with_altitude_aid(sigma_fd_hz, carrier_hz, target):
    # Doppler only, 60 s. At 100 Hz and above the altitude aid carries real information: without
    # it the bounds are 48.73 m and 487.28 m.
    obs = legacy.observations(60, sigma_fd_hz=sigma_fd_hz, carrier_hz=carrier_hz)
    h, w = legacy.design(obs, use_pr=False, altitude_aid=True)
    crb = position_rms_bound(np.linalg.inv(h.T @ (w[:, None] * h)))
    assert f"{crb:.2f}" == target
