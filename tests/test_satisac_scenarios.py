"""Reference scenarios against the 3GPP link budget and the derived payload powers."""

import numpy as np
import pytest

from satisac import link, pa, scenarios


def test_payload_powers_follow_from_the_3gpp_eirp():
    # hand calculation: EIRP = 28 dBW/MHz * 30 MHz = 42.77 dBW; / (64^2 * pi) = 1.471 W per element
    assert scenarios.S8.eirp_w == pytest.approx(10**4.2771, rel=1e-3)
    assert scenarios.S8.reference_element_power_w == pytest.approx(1.471, rel=2e-3)
    assert scenarios.S8.p_sat_w == pytest.approx(4.65, rel=3e-3)
    assert scenarios.S16.reference_element_power_w * 256 == pytest.approx(93.7, rel=3e-3)
    assert scenarios.S16.p_sat_w == pytest.approx(1.157, rel=3e-3)


def test_handheld_noise_temperature():
    assert scenarios.HANDHELD.t_sys_k == pytest.approx(1453.4, rel=1e-4)


@pytest.mark.parametrize(("payload", "cnr_db"), [(scenarios.S16, 6.6), (scenarios.S8, 0.6)])
def test_3gpp_beam_centre_cnr_is_reproduced(payload, cnr_db):
    """TR 38.821 Table 6.1.3.3-1: handheld, 30 degrees elevation, EIRP of the parameter set."""
    d = link.slant_range(payload.altitude_m, link.nadir_angle(scenarios.cell_centre(payload, 30.0)))
    assert d == pytest.approx(1075.1e3, rel=1e-4)
    term = scenarios.HANDHELD_MARGINS
    cnr = (
        payload.eirp_w
        * link.path_gain(d, payload.wavelength)
        / (link.undb(term.margins_db) * link.noise_power(term.t_sys_k, payload.bandwidth_hz))
    )
    assert link.db(cnr) == pytest.approx(cnr_db, abs=0.06)


def test_scenario_gain_is_the_reference_beam_plus_back_off_path_and_scan_terms():
    """Cell centre: N^2 g = 3GPP CNR (30 deg) + back-off + shorter path + element scan loss."""
    scn = scenarios.build("s16_mid", pa.Rapp(2.0), n_users=1)
    theta = link.nadir_angle(scn.user_u[0])
    d = link.slant_range(600e3, theta)
    assert np.rad2deg(link.elevation(600e3, theta)) == pytest.approx(50.0, abs=1e-6)
    expected_db = 6.61 + 5.0 + 20 * np.log10(1075.1e3 / d) + link.db(np.cos(theta))
    assert link.db(scn.n**2 * scn.user_gain[0]) == pytest.approx(expected_db, abs=0.06)
    assert scn.meta["full_beam_snr_db"] == pytest.approx(expected_db, abs=0.06)


def test_directions_below_the_minimum_elevation_are_rejected():
    with pytest.raises(ValueError, match="elevation"):
        scenarios.build("s8_mid", pa.Rapp(2.0), n_users=7, spacing_bw=2.5)


def test_layout_spacing_and_target():
    scn = scenarios.build("s8_nadir", pa.Rapp(2.0), n_users=7, spacing_bw=1.5)
    bw = scn.meta["beamwidth_u"]
    d = np.linalg.norm(scn.user_u[:, None, :] - scn.user_u[None, :, :], axis=2)
    assert d[np.triu_indices(7, 1)].min() == pytest.approx(1.5 * bw, rel=1e-9)
    assert scn.t == 1 and scn.k == 7
    with pytest.raises(ValueError):
        scenarios.layout(np.zeros(2), 0.1, 14)
