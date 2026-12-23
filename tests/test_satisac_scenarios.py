"""Reference scenarios against the 3GPP link budget and the derived payload powers."""

import dataclasses

import numpy as np
import pytest

from satisac import link, pa, scenarios


def test_payload_powers_follow_from_the_3gpp_eirp():
    # hand calculation: EIRP = 28 dBW/MHz * 20 MHz = 41.01 dBW; / (64^2 * pi) = 0.9807 W per element
    assert scenarios.S8.eirp_w == pytest.approx(10**4.10103, rel=1e-4)
    assert scenarios.S8.reference_element_power_w == pytest.approx(0.98066, rel=1e-4)
    assert scenarios.S8.p_sat_w == pytest.approx(3.1011, rel=1e-4)
    # Set-1: 34 dBW/MHz * 20 MHz = 47.01 dBW; / (256^2 * pi) = 0.24401 W, 62.47 W over the array
    assert scenarios.S16.reference_element_power_w * 256 == pytest.approx(62.47, rel=1e-3)
    assert scenarios.S16.p_sat_w == pytest.approx(0.7716, rel=1e-3)


def test_the_carrier_width_changes_powers_in_watts_and_no_signal_to_noise_ratio():
    """A fixed EIRP density and thermal noise both grow with the bandwidth, at equal occupancy."""
    wide = dataclasses.replace(scenarios.S8, bandwidth_hz=30.0e6, occupied_hz=1.5 * 19.08e6)
    assert wide.p_sat_w == pytest.approx(1.5 * scenarios.S8.p_sat_w, rel=1e-12)
    u = scenarios.layout(scenarios.cell_centre(scenarios.S8, 85.0), 0.3, 4)
    ref = scenarios.user_gain(scenarios.S8, scenarios.HANDHELD, u)
    assert scenarios.user_gain(wide, scenarios.HANDHELD, u) == pytest.approx(ref, rel=1e-12)
    # the same power in a narrower occupied band: more energy per symbol
    narrow = dataclasses.replace(scenarios.S8, occupied_hz=0.5 * 19.08e6)
    assert scenarios.user_gain(narrow, scenarios.HANDHELD, u) == pytest.approx(2 * ref, rel=1e-12)
    with pytest.raises(ValueError):
        dataclasses.replace(scenarios.S8, occupied_hz=21.0e6)


def test_symbol_rate_and_occupancy_of_the_two_carriers():
    """TS 38.108 Table 5.3.2-1: 106 x 180 kHz in 20 MHz, 273 x 360 kHz in 100 MHz."""
    assert scenarios.S8.occupied_hz == pytest.approx(106 * 180e3)
    assert scenarios.K8.occupied_hz == pytest.approx(273 * 360e3)
    assert scenarios.S8.occupancy == pytest.approx(0.954) and scenarios.K8.occupancy == 0.9828
    assert scenarios.S8.symbol_rate_hz == pytest.approx(15.264e6)
    assert scenarios.K8.symbol_rate_hz == pytest.approx(78.624e6)


@pytest.mark.parametrize("obo_db", [3.0, 7.0])
def test_reference_back_off_scales_the_saturation_power_only(obo_db):
    ref = scenarios.build("s8_nadir", pa.Rapp(2.0))
    scn = scenarios.build("s8_nadir", pa.Rapp(2.0), reference_obo_db=obo_db)
    shift = 10 ** ((obo_db - 5.0) / 10)
    assert scn.meta["payload"].p_sat_w == pytest.approx(shift * scenarios.S8.p_sat_w, rel=1e-12)
    assert scn.meta["payload"].eirp_w == scenarios.S8.eirp_w
    assert scn.user_gain == pytest.approx(shift * ref.user_gain, rel=1e-12)
    assert np.array_equal(scn.user_u, ref.user_u)
    assert scn.meta["full_beam_snr_db"] == pytest.approx(
        ref.meta["full_beam_snr_db"] + obo_db - 5.0, abs=1e-9
    )


def test_ku_band_case_against_a_hand_link_budget():
    """TR 38.863 Tables 6c.2.2.1-2 and 6c.2.2.2-1: 7 dBW/MHz, 11 GHz, 34.3 dBi dish, NF 2.5 dB."""
    # EIRP = 7 dBW/MHz * 100 MHz = 27 dBW = 501.2 W; / (64^2 * pi) = 38.95 mW; x 10^0.5 = 123.2 mW
    assert scenarios.K8.eirp_w == pytest.approx(501.19, rel=1e-4)
    assert scenarios.K8.reference_element_power_w == pytest.approx(0.038948, rel=1e-4)
    assert scenarios.K8.p_sat_w == pytest.approx(0.12317, rel=1e-4)
    # noise temperature 150 K + 290 K * (10^0.25 - 1) = 375.7 K
    assert scenarios.VSAT.t_sys_k == pytest.approx(375.70, rel=1e-4)
    scn = scenarios.build("k8_vsat", pa.Rapp(2.0), n_users=1)
    # one user at the cell centre, 85 degrees elevation: slant range 602.2 km, nadir angle 4.57 deg.
    # 27 dBW + 5 dB (saturated elements) - 20 log10(4 pi d / lambda) + 34.3 dBi - 10 log10(k T Rs)
    # - element scan loss 10 log10(cos 4.57 deg), with the noise over the symbol rate 78.624 MHz
    d, wavelength = 602.2e3, 299792458.0 / 11.0e9
    fspl = 20 * np.log10(4 * np.pi * d / wavelength)
    noise_dbw = 10 * np.log10(1.380649e-23 * 375.70 * 78.624e6)
    hand = 27.0 + 5.0 - fspl + 34.3 - noise_dbw + 10 * np.log10(np.cos(np.deg2rad(4.57)))
    assert scn.meta["full_beam_snr_db"] == pytest.approx(hand, abs=0.02)
    assert hand == pytest.approx(21.31, abs=0.02)


def test_emission_rules_follow_the_band():
    s_band, ku = scenarios.emission_limit("s8_nadir"), scenarios.emission_limit("k8_vsat")
    assert (s_band.aclr_min_db, s_band.mask_delta_db, s_band.evm_max) == (24.0, 3.0, None)
    assert (ku.aclr_min_db, ku.mask_delta_db) == (16.0, 3.0)
    assert s_band.occupancy == pytest.approx(0.954) and ku.occupancy == 0.9828
    assert scenarios.emission_limit("s16_mid", mask=False).rules == ("aclr",)
    assert scenarios.emission_limit("k8_vsat", evm_max=0.175).rules == ("aclr", "mask", "evm")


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
    """Cell centre: N^2 g = 3GPP CNR (30 deg) + back-off + shorter path + element scan loss,
    plus the ratio of the channel bandwidth (the noise band of the 3GPP CNR) to the symbol rate."""
    scn = scenarios.build("s16_mid", pa.Rapp(2.0), n_users=1)
    theta = link.nadir_angle(scn.user_u[0])
    d = link.slant_range(600e3, theta)
    assert np.rad2deg(link.elevation(600e3, theta)) == pytest.approx(50.0, abs=1e-6)
    per_symbol_db = 10 * np.log10(20.0e6 / 15.264e6)  # 1.17 dB
    expected_db = 6.61 + 5.0 + 20 * np.log10(1075.1e3 / d) + link.db(np.cos(theta)) + per_symbol_db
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
