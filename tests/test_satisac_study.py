"""The operating-point driver: record contents and the order of the designs."""

import dataclasses
import json
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.linalg import sqrtm

from satisac import pa, study, symbols, waveform
from satisac.array import UPA
from satisac.designs.common import DesignResult
from satisac.designs.constant_envelope import saturated_amplitude, solve_blocks
from satisac.designs.firstorder import solve_first_order
from satisac.evaluate import evaluate
from satisac.scenario import Scenario


def _scenario():
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = np.array([[0.0, 0.0], [1.3 * bw, 0.0]])
    return Scenario(
        arr, users, np.full(2, 100.0 / arr.n**2), np.array([[0.5 * bw, -bw]]), pa.Rapp(2.0), 2
    )


LIMITS = study.DriveLimits("test", 0.7, 0.88, 0.7806)


def test_drive_limits_follow_the_leakage_limit():
    amp = pa.Rapp(2.0)
    strict = study.drive_limits(amp, 30.0)
    ref = study.drive_limits(amp, 24.0)
    free = study.drive_limits(amp, None)
    assert strict.p_gauss < ref.p_gauss < free.p_gauss == 10.0
    assert strict.a_out < ref.a_out < free.a_out < 1.0
    for lim in (strict, ref, free):
        assert lim.p_out_max == pytest.approx(
            max(float(pa.output_power(amp, np.asarray(lim.p_gauss))), lim.a_out**2)
        )
        assert lim.p_out_max <= 1.0


def test_drive_limits_name_the_rule_that_binds():
    """S band (24 dB): leakage ratio for both signals. Ku band (16 dB): leakage ratio and mask."""
    amp = pa.Rapp(2.0)
    s_band = study.drive_limits(amp, waveform.EmissionLimit(24.0, 3.0))
    assert s_band is study.drive_limits(amp, waveform.EmissionLimit(24.0, 3.0))  # cached
    assert (s_band.binding_gauss, s_band.binding_ce) == ("aclr", "aclr")
    assert s_band.label == "ACLR >= 24 dB, mask (3 dB)"
    # the mask does not move the 24 dB drives (the streams differ in length, hence the tolerance)
    plain = study.drive_limits(amp, 24.0)
    assert plain.emission == waveform.EmissionLimit(24.0) and plain.binding_gauss == "aclr"
    assert s_band.p_gauss == pytest.approx(plain.p_gauss, rel=0.02)
    assert s_band.a_out == pytest.approx(plain.a_out, rel=0.005)
    # 16 dB: the leakage ratio lets a Gaussian signal far into saturation; the constant-envelope
    # signal is stopped by the mask shortly before the overdrive cap
    ku = study.drive_limits(amp, waveform.EmissionLimit(16.0, 3.0))
    assert (ku.binding_gauss, ku.binding_ce) == ("aclr", "mask")
    assert ku.p_gauss > 6.0 and ku.a_out**2 > 0.98
    assert ku.evm_gauss > 0.3 > ku.evm_ce
    # the modulation-quality rule is kept with the limits but has no say in the caps
    for rule in (waveform.EVM_QPSK, 0.01):
        with_evm = waveform.EmissionLimit(16.0, 3.0, rule)
        ku_evm = study.drive_limits(amp, with_evm)
        assert ku_evm.emission == with_evm
        assert dataclasses.replace(ku_evm, emission=ku.emission) == ku
        assert "EVM" not in ku_evm.label
    alone = study.drive_limits(amp, waveform.EmissionLimit(evm_max=0.1))
    assert alone.p_gauss == 10.0 and alone.binding_gauss == "drive cap"
    assert alone.label == "drive <= 10 dB" and alone.emission.evm_max == 0.1
    # no rule: both signals at the overdrive cap
    free = study.drive_limits(amp, None)
    assert (free.binding_gauss, free.binding_ce, free.emission) == ("drive cap", "drive cap", None)
    assert free.label == "drive <= 10 dB"


def test_clip_and_filter_baseline_under_mask_and_modulation_quality():
    """The waveform-level baseline meets every rule it is given, and a rule costs illumination."""
    scn = _scenario()
    gamma = 10 ** (3.0 / 10)
    # the shapes are designed for the output power the spectral rules permit; the tighter rule
    # is met some decibels below that drive, which takes a shape with that much more margin
    margins = (0.0, 2.0, 4.0, 8.0)
    kwargs = {"margins_db": margins, "clip_grid_db": (0.0,), "n_symbols": 512, "seed": 3}
    loose = waveform.EmissionLimit(16.0, 3.0)
    tight = waveform.EmissionLimit(16.0, 3.0, 0.12)
    a = study.linear_cfr(scn, gamma, loose, **kwargs)["D2c"]
    b = study.linear_cfr(scn, gamma, tight, **kwargs)["D2c"]
    for rec in (a, b):
        assert rec["feasible"] and rec["validated"]
        assert rec["shaped"]["aclr_db"] >= 16.0 and rec["shaped"]["mask_margin_db"] >= 0.0
        assert rec["selection"]["mask_margin_db"] >= 0.0
    assert b["shaped"]["evm_max"] <= 0.12 < a["shaped"]["evm_max"]
    assert b["shaped"]["gs_matched"] < a["shaped"]["gs_matched"]
    assert b["mean_drive_db"] < a["mean_drive_db"]


def test_shaped_records_carry_the_error_vector_magnitude_and_the_mask_margin():
    scn = _scenario()
    w = solve_first_order(scn, 10**0.3, "per_element", p_elem=0.3).w
    plain = study.shaped_linear(scn, w, 512, 1)
    limit = waveform.EmissionLimit(24.0, 3.0)
    full = study.shaped_linear(scn, w, 512, 1, limit)
    assert "mask_margin_db" not in plain and plain["evm_max"] > 0.0
    assert full["mask_margin_db"] > 0.0 and full["evm_max"] == plain["evm_max"]
    assert full["aclr_db"] == plain["aclr_db"]  # occupancy 1: the same filters


def test_interference_between_the_streams_is_no_error_of_a_linear_design():
    """The error-vector magnitude of a linear design is fitted on all its streams."""
    scn = _scenario()
    n_symbols, seed = 2048, 1
    mix = np.eye(scn.k) + 0.5 * np.eye(scn.k, k=1)  # user 0 receives half the amplitude of 1
    w = np.linalg.pinv(scn.hh) @ mix
    w = 0.05 * w / np.sqrt(np.mean(np.sum(np.abs(w) ** 2, axis=1)))  # 26 dB below saturation
    s = symbols.draw("gaussian", (scn.k, n_symbols), np.random.default_rng(seed))
    # Fitted on its own symbols alone, the error of user 0 would be the other stream, a ratio of
    # 0.5 up to the sample scatter 1 / sqrt(n_symbols) of the powers. Fitted on all streams, the
    # amplifier remains: Rapp s = 2 loses about (p / p_sat)^2 / 4 of the amplitude, i.e.
    # 2e-6 at the mean drive, and the truncated pulse leaves 0.06 %.
    own = waveform.evaluate_block(scn, w @ s, s).evm.max()
    assert own == pytest.approx(0.5, abs=3 / np.sqrt(n_symbols))
    assert study.shaped_linear(scn, w, n_symbols, seed)["evm_max"] < 0.01


def test_shaped_output_powers_at_the_compliant_drives():
    """What a measurement at the leakage limit shows, next to the symbol-rate design values."""
    amp = pa.Rapp(2.0)
    lim = study.drive_limits(amp, 24.0)
    taps = waveform.rrc_taps(8, 12, 0.25)
    rng = np.random.default_rng(77)  # other symbols than the search of the drives used
    gauss = symbols.draw("gaussian", (1, 16384), rng)
    phases = np.exp(2j * np.pi * rng.random((1, 16384)))
    p_ce = waveform.compliant_drive(amp, 24.0, "ce")
    for s, drive, value in (
        (gauss, lim.p_gauss, lim.p_out_gauss_shaped),
        (phases, p_ce, lim.p_out_ce_shaped),
    ):
        y = pa.amplify(amp, np.sqrt(drive) * waveform.shape(s, 8, taps))
        assert np.mean(np.abs(y) ** 2) == pytest.approx(value, rel=0.015)
        assert waveform.aclr_db(y, 8, 0.25) == pytest.approx(24.0, abs=0.3)
    # the shaped constant-envelope signal radiates less than a constant envelope would
    assert lim.a_out == pytest.approx(saturated_amplitude(amp, p_ce))
    assert lim.p_out_ce_shaped < 0.93 * lim.a_out**2
    ratio = 10 * np.log10(lim.p_out_ce_shaped / lim.p_out_gauss_shaped)
    symbol_rate = 10 * np.log10(lim.a_out**2 / float(pa.output_power(amp, lim.p_gauss)))
    assert ratio == pytest.approx(2.0, abs=0.05)
    assert symbol_rate == pytest.approx(2.37, abs=0.02)


def test_drive_limits_need_a_saturating_amplifier_and_take_the_largest_output():
    for amp in (pa.Linear(), pa.Polynomial3()):
        with pytest.raises(ValueError, match="no saturation power"):
            study.drive_limits(amp, None)
    # an amplifier whose output falls again at high drive has its largest output below the cap
    amp = pa.Polynomial3()
    drives = np.linspace(0.01, 10.0, 4000)
    inside = drives[:1200]
    peak = pa.output_power(amp, inside).max()
    assert peak > 1.05 * pa.output_power(amp, 2.6)
    p_cap = 2.6
    expected = pa.output_power(amp, drives[drives <= p_cap]).max()
    assert study.largest_gaussian_output(amp, p_cap) == pytest.approx(float(expected), rel=1e-3)


def test_point_orders_the_designs_and_is_serialisable():
    scn = _scenario()
    out = study.point(
        scn,
        3.0,
        LIMITS,
        backoff_points=5,
        margin_grid_db=(0.0, 2.0),
        dc_caps=(0.5,),
        ce_blocks=2,
        ce_symbols=64,
        shaped_symbols=512,
    )
    json.dumps(out)  # plain numbers only
    d = out["designs"]
    names = {"D0", "D1", "D1c", "D1g", "D2", "D3", "D4"}
    names |= {"D2@dc0.50", "D3@dc0.50", "D4@dc0.50"}
    assert set(d) == names
    assert all(d[name]["feasible"] for name in ("D0", "D1", "D1c", "D2", "D3", "D4"))
    tol = 1 + 1e-6
    assert d["D1c"]["gs"] <= d["D1"]["gs"] * tol <= d["D0"]["gs"] * tol**2
    assert d["D1"]["gs"] <= d["D1"]["gs_dual_bound"] * tol
    assert abs(d["D1"]["certificate_gap_db"]) < 1e-3
    assert abs(d["D1c"]["certificate_gap_db"]) < 1e-3
    for name in ("D2", "D3", "D4"):
        assert d[name]["gs"] <= d["D1c"]["gs"] * tol  # upper bound that respects the limits
        # the target holds for the measured value; the design itself holds its own aim
        cal = d[name]["calibration"]
        assert cal["sindr_measured_db"] >= 3.0 - 0.01
        assert d[name]["min_sindr_db"] >= cal["sindr_aim_db"] - 0.01
        shaped = d[name]["shaped"]
        assert set(shaped) >= {"min_sindr_db", "gs", "gs_matched", "aclr_db", "dc_load"}
        assert abs(shaped["min_sindr_db"] - d[name]["min_sindr_db"]) < 1.5
    assert d["D3"]["gs"] >= d["D2"]["gs"] * (1 - 1e-3)  # D3 starts from D2
    assert d["D2"]["mean_drive_db"] <= 10 * np.log10(0.7) + 1e-6
    # capped points respect the cap and cannot beat the uncapped ones
    for name in ("D2", "D3", "D4"):
        capped = d[name + "@dc0.50"]
        if capped["feasible"]:
            assert capped["dc_load"] <= 0.5 * (1 + 3e-3)
            assert capped["gs"] <= d[name]["gs"] * (1 + 1e-3)
    assert d["D4@dc0.50"]["dc_load"] == 0.5
    assert d["D4"]["dc_load"] == 0.88


def test_infeasible_target_skips_the_bounded_designs(monkeypatch):
    args = (_scenario(), 40.0, LIMITS)
    out = study.point(*args, backoff_points=2, ce_symbols=32)
    assert not out["designs"]["D1"]["feasible"]
    assert out["designs"]["D3"] == {"feasible": False, "reason": "upper bound infeasible"}
    # a failed solve without a proof is not reported as infeasibility
    monkeypatch.setattr(study, "_certified_infeasible", lambda *a: False)
    out = study.point(*args, backoff_points=2, ce_symbols=32)
    reason = "upper bound not solved (undecided)"
    assert out["designs"]["D3"] == {"feasible": False, "reason": reason}


def test_the_certificate_of_the_failed_bound_decides_the_reason(monkeypatch):
    """D1 is feasible and D1c fails: the record of D1c counts."""
    ideal = study._ideal
    for proven, reason in (
        (True, "upper bound infeasible"),
        (False, "upper bound not solved (undecided)"),
    ):

        def failing(scn, gamma, hardware, p_elem=1.0, proven=proven):
            if p_elem < 1.0:
                return {"feasible": False, "infeasible_certified": proven}, None
            return ideal(scn, gamma, hardware, p_elem)

        monkeypatch.setattr(study, "_ideal", failing)
        d = study.point(_scenario(), 3.0, LIMITS, designs=("D2",))["designs"]
        assert d["D1"]["feasible"] and d["D2"] == {"feasible": False, "reason": reason}


def test_max_min_is_ordered_by_the_bounds():
    mm = study.max_min(_scenario(), LIMITS, backoff_points=4, ce_blocks=2, ce_symbols=64)
    assert mm["D0"] >= mm["D1"] - 1e-3 >= mm["D1c"] - 2e-3
    for name in ("D2", "D3", "D4"):
        assert mm[name] <= mm["D1c"] + 1e-3
    assert mm["D3"] >= mm["D2"] - 0.05
    # D1g bounds the Gaussian designs and is the largest target at which its bound is feasible
    assert mm["D1c"] >= mm["D1g"] - 1e-3
    for name in ("D2", "D3"):
        assert mm[name] <= mm["D1g"] + 1e-3
    assert mm["D1g"] < mm["D1c"] - 0.1
    scn = _scenario()
    p_out = float(pa.output_power(scn.amp, np.asarray(LIMITS.p_gauss)))
    below, _ = study._ideal(scn, 10 ** ((mm["D1g"] - 0.02) / 10), "per_element", p_out)
    above, _ = study._ideal(scn, 10 ** ((mm["D1g"] + 0.02) / 10), "per_element", p_out)
    assert below["feasible"] and "infeasible_certified" not in below
    assert not above["feasible"] and above["infeasible_certified"] is True


def test_max_min_value_of_the_amplifier_aware_design_respects_the_drive_cap(monkeypatch):
    scn = _scenario()
    solve = solve_first_order
    seen = []

    def beyond_the_cap(*args, **kwargs):
        res = solve(*args, **kwargs)
        if args[2] != "amplifier":
            return res
        w = res.w.copy()
        w[3] *= np.sqrt(2.0 * LIMITS.p_gauss / np.sum(np.abs(w[3]) ** 2))
        seen.append(w)
        return dataclasses.replace(res, w=w)

    monkeypatch.setattr(study, "solve_first_order", beyond_the_cap)
    mm = study.max_min(scn, LIMITS, backoff_points=2, ce_blocks=1, ce_symbols=32)
    w = seen[0].copy()
    w[3] /= np.sqrt(2.0)
    assert evaluate(scn, w).p_in.max() <= LIMITS.p_gauss * (1 + 1e-3)
    assert mm["D3"] == pytest.approx(_db(evaluate(scn, w).sindr.min()), abs=0.01)
    assert abs(mm["D3"] - _db(evaluate(scn, seen[0]).sindr.min())) > 0.02


@pytest.mark.parametrize("hardware", ["per_element", "total"])
def test_infeasibility_is_certified_only_where_it_holds(hardware):
    scn = _scenario()
    best = solve_first_order(scn, None, hardware, p_elem=0.5)
    for shift_db, infeasible in ((-0.5, False), (-0.02, False), (0.02, True), (4.0, True)):
        gamma = best.value * 10 ** (shift_db / 10)
        res = solve_first_order(scn, gamma, hardware, p_elem=0.5)
        assert res.feasible is not infeasible
        if infeasible:
            assert study._infeasibility_ray(scn, best.w, gamma, hardware, 0.5) < 0
        else:  # a proof for a feasible target would be wrong, whatever the precoder
            for w in (res.w, best.w, np.roll(best.w, 1, axis=0)):
                assert study._infeasibility_ray(scn, w, gamma, hardware, 0.5) > 0
        assert study._certified_infeasible(scn, res.w, gamma, hardware, 0.5) is infeasible


def test_amplifier_aware_design_beyond_the_drive_cap_is_rejected(monkeypatch):
    scn = _scenario()
    gamma = 10 ** (3.0 / 10)
    w = solve_first_order(scn, None, "per_element", p_elem=1.0).w  # far above the target
    row_power = np.sum(np.abs(w) ** 2, axis=1, keepdims=True)
    inside = w * np.sqrt(LIMITS.p_gauss / row_power)
    outside = inside.copy()
    outside[3] *= np.sqrt(1.02)  # one element 2 % above the cap; meets the SINDR target

    def run(precoder):
        monkeypatch.setattr(
            study,
            "solve_first_order",
            lambda *a, **k: DesignResult("D3", precoder, True, 1.0, {}),
        )
        return study._amplifier_aware(scn, gamma, [("x", precoder)], LIMITS, 512, 0)

    good, w_good = run(inside)
    assert good["feasible"] and w_good is inside
    bad, w_bad = run(outside)
    assert not bad["feasible"] and w_bad is None
    assert bad["starts"][0]["solver_feasible"] and not bad["starts"][0]["feasible"]


def test_shaped_records_hold_what_the_waveform_evaluation_measures():
    """The amplifier drive of the constant-envelope blocks and the meaning of every key."""
    scn = _scenario()
    a_out = 0.88
    pooled = solve_blocks(scn, 2.0, 2, 128, np.random.default_rng(1), a_out=a_out)
    rec = study.shaped_blocks(scn, pooled)
    # drive of a constant envelope whose Rapp (s = 2) output amplitude is a_out, in closed form
    r_in = a_out / (1 - a_out**4) ** 0.25
    y = np.concatenate([b.y for b in pooled.blocks], axis=1)
    sym = np.concatenate([b.symbols for b in pooled.blocks], axis=1)
    x_t = waveform.shape(r_in * y / a_out, 8, waveform.rrc_taps(8, 12, 0.25))
    y_t = x_t / (1 + np.abs(x_t) ** 4) ** 0.25
    field = scn.a_target.conj() @ y_t
    assert rec["gs"] == pytest.approx(np.mean(np.abs(field) ** 2) / scn.n**2, rel=1e-9)
    in_band = waveform.matched_samples(field, 8, waveform.rrc_taps(8, 12, 0.25))
    assert rec["gs_matched"] == pytest.approx(np.mean(np.abs(in_band) ** 2) / scn.n**2, rel=1e-9)
    assert rec["gs_matched"] < 0.995 * rec["gs"]
    assert rec["dc_load"] == pytest.approx(np.mean(np.abs(y_t)), rel=1e-9)
    assert rec["obo_db"] == pytest.approx(-10 * np.log10(np.mean(np.abs(y_t) ** 2)), abs=1e-9)
    assert rec["max_element_drive_db"] == pytest.approx(
        10 * np.log10(np.mean(np.abs(x_t) ** 2, axis=1).max()), abs=1e-9
    )
    assert np.mean(np.abs(x_t) ** 2) == pytest.approx(r_in**2, rel=0.02)
    assert rec["dc_load"] < a_out
    assert rec["min_sindr_db"] == pytest.approx(
        10 * np.log10(waveform.evaluate_waveform(scn, x_t, sym).sindr.min()), abs=1e-9
    )


def test_bound_for_the_gaussian_designs_holds_and_is_tighter():
    scn = _scenario()
    out = study.point(scn, 3.0, LIMITS, designs=("D2", "D3"), dc_caps=(0.55,))
    d = out["designs"]
    assert d["D1"]["gs"] >= d["D1c"]["gs"] >= d["D1g"]["gs"]
    assert d["D1g"]["gs"] < 0.8 * d["D1c"]["gs"]  # the Gaussian drive cap costs about 2 dB here
    assert abs(d["D1g"]["certificate_gap_db"]) < 1e-3
    for name in ("D2", "D3", "D2@dc0.55", "D3@dc0.55"):
        assert d[name]["feasible"]
        assert d[name]["gs"] <= d["D1g"]["gs"] * (1 + 1e-3)
    # the baseline is close to its bound and the amplifier-aware design cannot be far above it
    assert d["D2"]["gs"] > 0.9 * d["D1g"]["gs"]
    assert d["D3"]["gs"] >= d["D2"]["gs"] * (1 - 1e-3)
    # the bound itself: at the output power a Gaussian signal has at the drive cap (Monte Carlo)
    rng = np.random.default_rng(5)
    z = np.sqrt(LIMITS.p_gauss / 2) * (
        rng.standard_normal(2_000_000) + 1j * rng.standard_normal(2_000_000)
    )
    p_mc = np.mean((np.abs(z) / (1 + np.abs(z) ** 4) ** 0.25) ** 2)
    direct = solve_first_order(scn, 10 ** (3.0 / 10), "per_element", p_elem=p_mc)
    assert d["D1g"]["gs"] == pytest.approx(direct.value / scn.n**2, rel=5e-3)
    # both designs end inside the acceptance tolerance below their aim, so that the tolerance
    # favours neither of them (the baseline search stops there, the aware design aims there)
    tolerance_db = -10 * np.log10(1 - study.SINDR_SLACK)
    for name in ("D2", "D3", "D2@dc0.55", "D3@dc0.55"):
        aim_db = d[name]["calibration"]["sindr_aim_db"]
        assert -tolerance_db <= d[name]["min_sindr_db"] - aim_db <= -0.5 * tolerance_db
    # under the DC cap both use the cap; the baseline is not left behind by its grid
    assert d["D2@dc0.55"]["dc_load"] > 0.55 * (1 - 5e-3)
    assert d["D3@dc0.55"]["gs"] < d["D2@dc0.55"]["gs"] * 1.06


def _cfr_blocks(scn, n_symbols, seed):
    """The search block and the validation block of ``study.linear_cfr``."""
    blocks = []
    for sd in (seed, [seed, 20261222]):
        shape = (scn.k + scn.n_sense, n_symbols)
        s = symbols.draw("gaussian", shape, np.random.default_rng(sd))
        blocks.append(np.linalg.solve(sqrtm(s @ s.conj().T / n_symbols), s))
    return blocks


def _cfr_unit(w, clip_db, block):
    """Clipped and filtered element signals with unit mean power over the whole array."""
    x = waveform.shape(w @ block, 8, waveform.rrc_taps(8, 12, 0.25))
    if clip_db is not None:
        x = waveform.clip_and_filter(x, 8, 0.25, clip_db)
    return x / np.sqrt(np.mean(np.abs(x) ** 2))


def _db(x):
    return 10 * np.log10(x)


def test_clip_and_filter_baseline_meets_its_constraints_and_beats_plain_back_off():
    scn = _scenario()
    gamma = 10 ** (3.0 / 10)
    kwargs = {"margins_db": (0.0, 1.0, 2.0, 4.0), "n_symbols": 512, "seed": 3, "refine_top": 2}
    plain = study.linear_cfr(scn, gamma, 24.0, clip_grid_db=(), **kwargs)["D2c"]
    out = study.linear_cfr(scn, gamma, 24.0, dc_caps=(0.6,), clip_grid_db=(0.0, 3.0), **kwargs)
    best, capped = out["D2c"], out["D2c@dc0.60"]
    json.dumps(out)
    for rec in (plain, best, capped):
        assert rec["feasible"] and rec["waveform_only"] and "gs" not in rec
        assert rec["validated"] is True and 1 <= rec["candidates_checked"] <= 10
        sel, sh = rec["selection"], rec["shaped"]
        assert sh != sel  # the reported values come from another block ...
        for values in (sel, sh):  # ... and both blocks meet the constraints
            assert values["min_sindr_db"] >= 3.0 + _db(1 - study.SINDR_SLACK)
            assert values["aclr_db"] >= 24.0
        assert abs(sh["min_sindr_db"] - sel["min_sindr_db"]) < 0.5
        assert abs(_db(sh["gs_matched"] / sel["gs_matched"])) < 0.3
        assert sel["gs_matched"] <= rec["search_best_gs_matched"]
        assert _db(sel["gs_matched"] / rec["search_best_gs_matched"]) > -0.4
    assert plain["clip_db"] is None and best["clip_db"] is not None
    # clipping lets the amplifiers be driven harder at the same leakage limit
    assert best["mean_drive_db"] > plain["mean_drive_db"] + 0.5
    assert best["shaped"]["gs_matched"] > 1.1 * plain["shaped"]["gs_matched"]
    assert best["shaped"]["input_papr_db"] < plain["shaped"]["input_papr_db"] - 2.0
    # the DC cap binds on the mean envelope (not on the root of the mean power)
    for values in (capped["selection"], capped["shaped"]):
        assert 0.6 * (1 - 0.015) <= values["dc_load"] <= 0.6 * (1 + 1e-9)
        assert values["dc_load_rms"] > 0.6 * 1.02
    assert best["selection"]["dc_load"] > 0.65
    assert capped["shaped"]["gs_matched"] < best["shaped"]["gs_matched"]
    # nothing above the per-element bound at saturation power
    bound = study.point(scn, 3.0, LIMITS, designs=("D1",))["designs"]["D1"]["gs"]
    assert best["shaped"]["gs_matched"] <= bound


def test_clip_and_filter_search_tells_why_it_found_nothing():
    scn = _scenario()
    kwargs = {"clip_grid_db": (0.0,), "n_symbols": 256}
    none = study.linear_cfr(scn, 1e4, 24.0, dc_caps=(0.5,), **kwargs)
    for rec in none.values():
        assert not rec["feasible"] and rec["reason"] == "ideal shape design infeasible"
        assert rec["tried"] == 0 and rec["seconds"] > 0
    # designs exist, but with a margin of zero no signal reaches the target after the distortion
    none = study.linear_cfr(scn, 10**1.2, 10.0, margins_db=(0.0,), p_design=1.0, **kwargs)["D2c"]
    assert not none["feasible"] and none["reason"] == "no admissible point"


def test_clip_and_filter_without_emission_limit_respects_the_overdrive_cap():
    scn = _scenario()
    out = study.linear_cfr(scn, 10**0.3, None, dc_caps=(), clip_grid_db=(0.0, 4.0), n_symbols=512)
    rec = out["D2c"]
    assert rec["feasible"] is True and rec["validated"] is True
    assert 9.0 < rec["mean_drive_db"] <= 10.0
    for values in (rec["selection"], rec["shaped"]):  # every element, not only the array mean
        assert rec["mean_drive_db"] - 1e-6 <= values["max_element_drive_db"] <= 10.0 + 1e-6
        assert values["min_sindr_db"] >= 3.0 - 0.01
    assert rec["at_edge"]["drive"] is True
    assert rec["shaped"]["aclr_db"] < 20.0  # there is no limit on the leakage here


@pytest.mark.parametrize("case", ["emission limit", "distortion limit"])
def test_clip_and_filter_search_against_brute_force(case):
    """All margins, clip levels and drives (0.125 dB steps) of a small grid, both blocks.

    In the second case there is no emission limit and a high target: the distortion keeps the
    best drive far below the drive cap, and margin and drive have to be traded against each other.
    """
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = np.array([[0.0, 0.0], [1.1 * bw, 0.0], [0.0, 1.2 * bw]])
    gains = np.array([9.0, 4.0, 5.0])  # the weakest user is not the first one
    limited = case == "emission limit"
    if not limited:
        gains = 20.0 * gains
    scn = Scenario(arr, users, gains, np.array([[0.5 * bw, -bw]]), pa.Rapp(2.0), 2)
    n_symbols, seed, p = 256, 2, 0.6
    margins = (0.0, 1.0, 2.0, 3.0, 5.0) if limited else (0.0, 5.0, 7.0, 9.0, 11.0)
    gamma, limit = (10**0.5, 24.0) if limited else (10**1.0, None)
    clips, caps = ((-3.0, 2.0), (0.6, 0.45)) if limited else ((4.0,), ())
    out = study.linear_cfr(
        scn,
        gamma,
        limit,
        dc_caps=caps,
        margins_db=margins,
        clip_grid_db=clips,
        p_design=p,
        n_symbols=n_symbols,
        seed=seed,
        refine_top=3,
        margin_refine=0,
    )
    blocks = _cfr_blocks(scn, n_symbols, seed)
    rows = []  # (margin, clip, drive, [min SINDR, ACLR, DC load, G_s] on each block)
    shapes = {}
    for margin in margins:
        res = solve_first_order(scn, gamma * 10 ** (margin / 10), "per_element", p_elem=p)
        if not res.feasible:
            continue
        shapes[margin] = res.w
        for clip in (None, *clips):
            units = [_cfr_unit(res.w, clip, b) for b in blocks]
            for drive in np.arange(-8.0, 3.51 if limited else 9.6, 0.125):
                values = []
                for unit, b in zip(units, blocks, strict=True):
                    wf = waveform.evaluate_waveform(scn, unit * 10 ** (drive / 20), b[:3])
                    values.append(
                        (wf.sindr.min(), wf.aclr_db, wf.envelope.mean(), wf.illum_matched[0] / 256)
                    )
                rows.append((margin, clip, drive, values))

    def meets(v, cap):
        ok = v[0] >= gamma * (1 - 2e-3) and (limit is None or v[1] >= limit)
        return ok and (cap is None or v[2] <= cap)

    found = set()
    for cap in (None, *caps):
        rec = out["D2c" if cap is None else f"D2c@dc{cap:.2f}"]
        first = [r for r in rows if meets(r[3][0], cap)]
        both = [r for r in first if meets(r[3][1], cap)]
        assert rec["feasible"] and rec["validated"] and both
        # the search block: at least as good as the grid, and better only by its finer drive
        gain = _db(rec["search_best_gs_matched"] / max(r[3][0][3] for r in first))
        assert -0.01 <= gain <= 0.12
        # the validated point: no worse than the best grid point that passes both blocks
        assert _db(rec["shaped"]["gs_matched"] / max(r[3][1][3] for r in both)) > -0.1
        # the record describes the signal it was measured on; its margin can lie between those of
        # the grid (points with more reserve are measured as well)
        margin = rec["design_margin_db"]
        if margin not in shapes:
            aim = gamma * 10 ** (margin / 10)
            shapes[margin] = solve_first_order(scn, aim, "per_element", p_elem=p).w
        for name, b in zip(("selection", "shaped"), blocks, strict=True):
            unit = _cfr_unit(shapes[margin], rec["clip_db"], b)
            wf = waveform.evaluate_waveform(scn, unit * 10 ** (rec["mean_drive_db"] / 20), b[:3])
            assert rec[name]["gs_matched"] == pytest.approx(wf.illum_matched[0] / 256, rel=1e-3)
            assert rec[name]["min_sindr_db"] == pytest.approx(_db(wf.sindr.min()), abs=0.01)
            assert rec[name]["aclr_db"] == pytest.approx(wf.aclr_db, abs=0.01)
            assert rec[name]["dc_load"] == pytest.approx(np.mean(wf.envelope), rel=1e-3)
        found.add(rec["design_margin_db"])
    if limited:
        assert len(found) > 1  # the best margin depends on the region
    else:
        assert out["D2c"]["mean_drive_db"] < 8.0 and not out["D2c"]["at_edge"]["drive"]


def test_clip_and_filter_reports_an_unvalidated_point_as_such():
    """With one candidate only, the best point of the search block is reported whatever it does."""
    scn = _scenario()
    kwargs = {"margins_db": (0.0, 2.0, 4.0, 6.0), "clip_grid_db": (0.0,), "n_symbols": 512}
    seen = set()
    for seed in range(6):
        rec = study.linear_cfr(scn, 10**0.3, 24.0, seed=seed, max_candidates=1, **kwargs)["D2c"]
        sh = rec["shaped"]
        passes = bool(
            sh["min_sindr_db"] >= 3.0 + _db(1 - study.SINDR_SLACK) and sh["aclr_db"] >= 24.0
        )
        assert rec["feasible"] and rec["validated"] is passes
        assert rec["selection"]["gs_matched"] == rec["search_best_gs_matched"]
        if not passes:
            more = study.linear_cfr(scn, 10**0.3, 24.0, seed=seed, **kwargs)["D2c"]
            assert more["validated"] and 1 < more["candidates_checked"] <= 10
            assert more["selection"]["gs_matched"] < more["search_best_gs_matched"]
        seen.add(passes)
        if len(seen) == 2:
            break
    assert False in seen


def test_clip_and_filter_choice_depends_on_the_in_band_illumination_only(monkeypatch):
    """The total illumination is recorded but must not influence the search or the ranking."""
    scn = _scenario()
    args = (scn, 10**0.3, 24.0)
    kwargs = {"margins_db": (2.0, 4.0), "clip_grid_db": (0.0,), "n_symbols": 256}
    expected = study.linear_cfr(*args, **kwargs)["D2c"]
    measure = waveform.evaluate_waveform

    def reversed_total(*a, **k):
        wf = measure(*a, **k)
        return dataclasses.replace(wf, illum_total=1.0 / wf.illum_total)

    monkeypatch.setattr(waveform, "evaluate_waveform", reversed_total)
    rec = study.linear_cfr(*args, **kwargs)["D2c"]
    for key in ("design_margin_db", "clip_db", "mean_drive_db", "search_best_gs_matched"):
        assert rec[key] == expected[key]
    assert rec["shaped"]["gs_matched"] == expected["shaped"]["gs_matched"]
    assert rec["shaped"]["gs"] != expected["shaped"]["gs"]


def test_clip_and_filter_marks_values_at_the_edge_of_the_search_range():
    scn = _scenario()
    kwargs = {"n_symbols": 256, "margin_refine": 0}
    rec = study.linear_cfr(scn, 10**0.3, 24.0, margins_db=(4.0,), clip_grid_db=(0.0,), **kwargs)
    assert rec["D2c"]["at_edge"] == {"margin": True, "clip": True, "drive": False}
    rec = study.linear_cfr(
        scn, 10**0.3, 24.0, margins_db=(0.0, 4.0, 12.0), clip_grid_db=(-12.0, 0.0), **kwargs
    )
    assert rec["D2c"]["at_edge"]["margin"] is (rec["D2c"]["design_margin_db"] in (0.0, 12.0))
    assert rec["D2c"]["at_edge"]["clip"] is (rec["D2c"]["clip_db"] == -12.0)


def test_clip_and_filter_baseline_does_not_fall_below_plain_back_off():
    """D2c contains "no clipping", so it must reach the shaped D2 of the same target."""
    scn = _scenario()
    gamma_db = 5.0
    limits = study.drive_limits(scn.amp, 24.0)
    caps = (0.6, 0.45)
    d2 = study.point(
        scn,
        gamma_db,
        limits,
        backoff_points=8,
        margin_grid_db=(0.0, 1.0, 3.0),
        dc_caps=caps,
        designs=("D2",),
    )["designs"]
    d2c = study.linear_cfr(scn, 10 ** (gamma_db / 10), 24.0, dc_caps=caps)
    for tag in ("", "@dc0.60", "@dc0.45"):
        assert d2["D2" + tag]["feasible"] and d2c["D2c" + tag]["feasible"]
        gain = _db(
            d2c["D2c" + tag]["shaped"]["gs_matched"] / d2["D2" + tag]["shaped"]["gs_matched"]
        )
        assert gain > -0.15
        assert d2c["D2c" + tag]["validated"]
    assert _db(d2c["D2c"]["shaped"]["gs_matched"] / d2["D2"]["shaped"]["gs_matched"]) > 0.5


def _three_user_scenario(snr_db):
    """``snr_db`` is the signal-to-noise ratio of the best user with the full array on it."""
    arr = UPA(4, 4)
    bw = arr.beamwidth_u()[0]
    users = bw * np.array([[0.1, 0.0], [1.2, 0.2], [-0.3, 1.15]])
    gains = 10 ** (snr_db / 10) / arr.n**2 * np.array([1.0, 0.7, 0.85])
    return Scenario(arr, users, gains, bw * np.array([[0.6, -0.9]]), pa.Rapp(2.0), 1)


@pytest.mark.parametrize("gamma_db", [1.0, 1.8])
def test_clip_and_filter_baseline_reaches_plain_back_off_near_the_largest_target(gamma_db):
    """Close to the largest target under a DC cap a small SINDR reserve costs much illumination.

    The acceptance on two short blocks must therefore not ask for more than the target. D2 is
    measured on a long block, so that its value carries no block noise.
    """
    scn = _three_user_scenario(15.0)
    d2 = study.point(
        scn,
        gamma_db,
        study.drive_limits(scn.amp, 24.0),
        backoff_points=5,
        margin_grid_db=(0.0, 1.0, 2.0),
        dc_caps=(0.45,),
        designs=("D2",),
        shaped_symbols=65536,
    )["designs"]["D2@dc0.45"]
    assert d2["feasible"]
    for seed in (0, 1):
        rec = study.linear_cfr(
            scn, 10 ** (gamma_db / 10), 24.0, dc_caps=(0.45,), clip_grid_db=(), seed=seed
        )["D2c@dc0.45"]
        assert rec["feasible"] and rec["validated"]
        gain = _db(rec["shaped"]["gs_matched"] / d2["shaped"]["gs_matched"])
        assert -0.15 < gain < 0.15


def test_normalised_blocks_have_exact_second_moments_and_gaussian_fourth_ones():
    s = study._normalised_block(4, 65536, np.random.default_rng(1))
    np.testing.assert_allclose(s @ s.conj().T / 65536, np.eye(4), atol=1e-12)
    np.testing.assert_allclose(np.mean(np.abs(s) ** 4, axis=1), 2.0, rtol=0.05)
    np.testing.assert_allclose(np.mean(s * s, axis=1), 0.0, atol=0.02)  # circular


def test_clip_and_filter_designs_the_shape_for_the_output_power_of_use():
    scn = _three_user_scenario(15.0)
    # near saturation: the shape is designed for the saturation power, and that pays
    kwargs = {"clip_grid_db": (4.0, 2.0, 0.0)}
    rec = study.linear_cfr(scn, 10**0.5, None, **kwargs)["D2c"]
    half = study.linear_cfr(scn, 10**0.5, None, p_design=0.5, **kwargs)["D2c"]
    assert rec["feasible"] and rec["validated"] and rec["design_power"] > 0.9
    assert half["design_power"] == 0.5
    assert _db(rec["shaped"]["gs_matched"] / half["shaped"]["gs_matched"]) > 0.1
    # a target that ideal amplifiers of half the saturation power cannot reach
    rec = study.linear_cfr(scn, 10**0.66, None, clip_grid_db=())["D2c"]
    half = study.linear_cfr(scn, 10**0.66, None, clip_grid_db=(), p_design=0.5)["D2c"]
    assert rec["feasible"] and half["reason"] == "ideal shape design infeasible"
    # under a DC cap the design power follows the lower output power, rounded up to 1 dB
    out = study.linear_cfr(scn, 10**0.1, 24.0, dc_caps=(0.6, 0.45), clip_grid_db=())
    powers = []
    for name in ("D2c@dc0.60", "D2c@dc0.45"):
        rec = out[name]
        used_db = -rec["shaped"]["obo_db"]
        assert used_db - 0.1 <= _db(rec["design_power"]) <= used_db + 1.1
        powers.append(rec["design_power"])
    assert powers[1] < powers[0] < 0.6


def test_clip_and_filter_measures_no_point_below_the_drive_range(monkeypatch):
    scn = _three_user_scenario(25.0)
    drives = []
    measure = waveform.evaluate_waveform

    def recorded(scn_, x_t, *args, **kwargs):
        drives.append(_db(np.mean(np.abs(x_t) ** 2)))
        return measure(scn_, x_t, *args, **kwargs)

    monkeypatch.setattr(waveform, "evaluate_waveform", recorded)
    kwargs = {"clip_grid_db": (), "n_symbols": 256, "margins_db": (0.0, 2.0, 4.0)}
    rec = study.linear_cfr(
        scn, 10**0.2, 24.0, dc_caps=(0.61,), drive_range_db=(-2.4, 10.0), **kwargs
    )["D2c@dc0.61"]
    assert rec["feasible"]
    assert -2.4 - 1e-9 <= min(drives) < -2.0  # the lower end is active here


# ---- calibration on the measured SINDR and error-vector magnitude


class _Law:
    """Designs from a response law instead of a solver; levels in dB relative to the target of one.

    ``evm(x)`` is the measured value of a design whose own one is ``x``; the measured SINDR lies
    ``offset`` dB above the aim. No design exists for a limit below ``lowest`` or an aim above
    ``highest``. ``scatter`` is the relative standard deviation of the measured error-vector
    magnitude from design to design. A lower limit and a higher aim cost illumination.
    """

    def __init__(self, evm, offset=-0.5, free=0.4, lowest=0.0, highest=9.0, scatter=0.0, seed=0):
        self.evm, self.offset, self.free = evm, offset, free
        self.lowest, self.highest, self.scatter = lowest, highest, scatter
        self.rng = np.random.default_rng(seed)
        self.asked = []

    def __call__(self, aim, limit):
        aim_db = _db(aim)
        self.asked.append((aim_db, limit))
        own = self.free if limit is None else min(limit, self.free)
        if own < self.lowest or aim_db > self.highest:
            return None
        return {
            "ok": True,
            "sindr_model": aim,
            "sindr": aim * 10 ** (self.offset / 10),
            "evm_model": own,
            "evm": self.evm(own) * (1 + self.scatter * self.rng.standard_normal()),
            "gs": 10 ** (-0.005 * aim_db) * own**0.05,
            "made": len(self.asked) - 1,
        }

    def run(self, rule=0.175, **kwargs):
        return study._Calibration(1.0, rule, self, **kwargs).run()


def _floor(x):  # a part of the measured value that does not fall with the limit (DEC-38)
    return np.sqrt(0.0206 + 0.47 * x**2)


LAWS = {
    "floor": {"evm": _floor, "offset": -0.7},
    "floor, far away": {"evm": _floor, "offset": -0.7, "free": 1.3},
    "floor, few limits": {"evm": _floor, "offset": -0.7, "lowest": 0.125},
    "steep": {"evm": lambda x: np.sqrt(0.011 + x**2), "offset": -0.52, "free": 1.36},
    "proportional": {"evm": lambda x: 0.8 * x, "offset": 1.2, "free": 0.6},
    "offset up": {"evm": lambda x: 0.05 + 0.6 * x, "offset": 0.4},
    "offset down": {"evm": lambda x: 1.3 * x - 0.08, "offset": 0.0},
    "concave": {"evm": lambda x: 0.4 * np.sqrt(x), "offset": 0.1},
    "rule does not bind": {"evm": lambda x: 0.4 * x, "offset": -0.6},
}
OUT_OF_REACH = {
    "too high a floor": {"evm": lambda x: np.sqrt(0.045 + 0.8 * x**2)},
    "no such limit": {"evm": _floor, "lowest": 0.17},
    "no such aim": {"evm": lambda x: 0.4 * x, "highest": 0.2},
}


def _check(found, rule):
    """What holds for every calibration, whatever the response."""
    trials = found.trials
    for t in trials:
        meets = t["ok"] and t["excess_db"] >= _db(1 - study.SINDR_SLACK) and t["evm"] <= rule
        assert t["admissible"] == meets
    good = [t for t in trials if t["admissible"]]
    assert (found.kept is not None) == bool(good)
    if good:
        kept = trials[found.shown]
        assert kept["admissible"] and kept["gs"] == max(t["gs"] for t in good)
        assert found.kept is found.made[found.shown]
        assert found.kept["evm"] <= rule and _db(found.kept["sindr"]) >= -0.0088
    assert len(trials) <= study.CAL_DESIGNS + study.CAL_PROBES


@pytest.mark.parametrize("name", LAWS)
def test_calibration_ends_with_an_admissible_design_if_one_exists(name):
    rule = 0.175
    exact = _Law(**LAWS[name])
    found = exact.run()
    _check(found, rule)
    kept = found.trials[found.shown]
    odd = name in ("offset up", "offset down", "concave")  # laws far from the assumed one
    assert len(exact.asked) <= (5 if odd else 4) and kept["excess_db"] <= study.SINDR_WINDOW_DB
    assert kept["limit"] is None or kept["evm"] >= (1 - study.EVM_CLOSE) * rule
    for scatter, share in ((0.02, 0.99), (0.03, 0.95)):
        runs = [_Law(**LAWS[name], scatter=scatter, seed=k).run() for k in range(200)]
        for found in runs:
            _check(found, rule)
        assert np.mean([r.kept is not None for r in runs]) >= share
        assert np.mean([len(r.trials) for r in runs]) <= 6.5


@pytest.mark.parametrize("name", OUT_OF_REACH)
def test_calibration_never_returns_a_design_that_is_not_admissible(name):
    for seed in range(100):
        found = _Law(**OUT_OF_REACH[name], scatter=0.03 * (seed > 0), seed=seed).run()
        _check(found, 0.175)
        assert found.kept is None or name == "no such limit"  # there only by a lucky measurement
        assert len(found.trials) < study.CAL_DESIGNS  # given up before the budget is spent


def test_calibration_passes_the_plateau_of_the_stored_case():
    """DEC-38, Ku band at 7.44 dB: measured values of designs with the same aim and amplitude.

    The limits 0.170, 0.157 and 0.151 alone, which an earlier calibration tried, all measure above
    the rule; 0.12 meets it.
    """
    limits = [0.10, 0.11, 0.12, 0.125, 0.135, 0.145, 0.1511, 0.1574, 0.1702, 0.3978]
    seen = [0.1591, 0.1656, 0.1726, 0.1762, 0.1797, 0.1784, 0.1778, 0.1770, 0.1851, 0.4049]
    law = _Law(lambda x: np.interp(x, limits, seen), offset=-0.7, free=0.3978)
    found = law.run()
    _check(found, 0.175)
    assert found.kept is not None and 0.115 < found.kept["evm_model"] < 0.1235
    # the same from the first of those three limits on: steps that change little become larger
    found = law.run()
    found = study._Calibration(1.0, 0.175, law).run(0.74, 0.1702)
    _check(found, 0.175)
    assert found.kept is not None and len(found.trials) <= 6
    asked = [t["limit"] for t in found.trials]
    assert all(b < a for a, b in zip(asked, asked[1:], strict=False))


def test_calibration_without_a_rule_lands_in_the_window_of_the_target():
    for offset in (-0.8, -0.05, 0.05, 0.3, 1.9):
        law = _Law(lambda x: 5.0, offset=offset)
        found = law.run(rule=None)
        assert found.kept is not None and all(limit is None for _, limit in law.asked)
        assert -0.0088 <= found.trials[found.shown]["excess_db"] <= study.SINDR_WINDOW_DB
        assert len(law.asked) == (1 if offset == 0.05 else 2)
        assert law.asked[0][0] == 0.0  # starts at the target


def test_calibration_tries_between_a_failure_and_the_last_design():
    # limit: the first one leaves no design, a higher one does and meets the rule
    law = _Law(lambda x: 1.05 * x, offset=0.0, lowest=0.15)
    found = law.run()
    _check(found, 0.175)
    asked = [limit for _, limit in law.asked]
    assert asked[0] is None and asked[1] < 0.15 < asked[2] < 0.4
    assert found.kept is not None and 0.15 <= found.kept["evm_model"] <= 0.175 / 1.05
    # aim: the first step up is too far, half of it is not
    steps = iter((-0.5, 0.05))  # measured SINDR of the designs that can be made
    asked = []

    def design(aim, limit):
        asked.append(_db(aim))
        if _db(aim) > 0.4:
            return None
        got = {"ok": True, "sindr_model": aim, "evm_model": 0.1, "evm": 0.1, "gs": 1.0}
        return got | {"sindr": 10 ** (next(steps) / 10)}

    found = study._Calibration(1.0, None, design).run()
    assert found.kept is not None
    assert asked == pytest.approx([0.0, 0.54, 0.27])


def test_calibration_tells_a_missing_aim_from_a_missing_limit():
    """The aim that reaches the target cannot be made: a design without a limit shows it."""
    law = _Law(lambda x: 0.8 * x, offset=-0.7, highest=0.5)
    found = law.run()
    assert found.kept is None and not any(found.on_target(t) for t in found.trials)
    (a1, l1), (a2, l2) = law.asked[1:3]
    assert l1 is not None and l2 is None and a1 == a2 > 0.5
    # with the aim within reach the limit was the cause
    law = _Law(lambda x: 1.05 * x, offset=-0.7, lowest=0.15)
    found = law.run()
    assert found.kept is not None and law.asked[2][1] is None
    assert found.trials[2]["ok"] and found.on_target(found.trials[2])


def test_calibration_looks_below_a_target_that_leaves_no_design():
    """D2 and D3 measure more than their own SINDR: a target above their own range can be met."""
    law = _Law(lambda x: 0.4 * x, offset=0.8, highest=-0.3)
    found = law.run()
    assert found.kept is not None and [a for a, _ in law.asked[:2]] == pytest.approx([0.0, -0.5])
    assert found.trials[found.shown]["excess_db"] <= study.SINDR_WINDOW_DB
    law = _Law(lambda x: 0.4 * x, offset=0.8, highest=-1.5)  # not that far below
    found = law.run()
    assert found.kept is None and [a for a, _ in law.asked] == pytest.approx([0.0, -0.5, -1.0])
    # a design that left values measures less than its own SINDR: nothing to be found below
    got = {"ok": False, "sindr_model": 0.9, "sindr": 0.8, "evm_model": 0.1, "evm": 0.1, "gs": 1.0}
    assert len(study._Calibration(1.0, None, lambda aim, limit: got).run().trials) == 1


def test_calibration_budget_and_polishing():
    counts = []
    for seed in range(200):
        law = _Law(lambda x: 0.8 * x, scatter=0.2, seed=seed)
        found = law.run()
        _check(found, 0.175)
        first = next((i for i, t in enumerate(found.trials) if t["admissible"]), None)
        if first is not None:
            assert len(found.trials) <= first + 1 + study.CAL_POLISH
        counts.append(len(found.trials))
    assert max(counts) <= study.CAL_DESIGNS
    # an aim that changes nothing: the budget ends it
    stuck = {"ok": True, "sindr_model": 1.0, "sindr": 0.8, "evm_model": 0.1, "evm": 0.1, "gs": 1.0}
    found = study._Calibration(1.0, None, lambda aim, limit: stuck, budget=4).run()
    assert found.kept is None and len(found.trials) == 4


def test_calibration_keeps_the_largest_illumination():
    """Two designs are admissible but far below the rule; the first of them illuminates more."""
    measured = iter((0.24, 0.10, 0.09, 0.13, 0.13))
    gains = iter((1.0, 0.8, 0.5, 0.9, 0.9))

    def design(aim, limit):
        got = {"ok": True, "sindr_model": aim, "sindr": 1.01, "evm": next(measured)}
        return got | {"evm_model": limit or 0.3, "gs": next(gains)}

    found = study._Calibration(1.0, 0.12, design).run()
    assert found.shown == 1 and found.kept["gs"] == 0.8 and found.kept["evm"] == 0.10
    assert [t["admissible"] for t in found.trials] == [False, True, True, False, False]


def test_calibration_accepts_up_to_the_rule_and_the_tolerance_of_the_target_only():
    base = {"ok": True, "sindr_model": 1.0, "evm_model": 0.3, "gs": 1.0}
    slack = study.SINDR_SLACK
    for evm, sindr, ok, admissible in (
        (0.12, 1.0, True, True),
        (0.12 * 1.0005, 1.0, True, False),
        (0.12, 1 - 0.99 * slack, True, True),
        (0.12, 1 - 1.05 * slack, True, False),
        (0.10, 1.0, False, False),
    ):
        got = base | {"evm": evm, "sindr": sindr, "ok": ok}
        found = study._Calibration(1.0, 0.12, lambda aim, limit, got=got: got, budget=1)
        found.probe = False
        found.run()
        assert (found.kept is not None) is admissible is found.trials[0]["admissible"]


def test_limit_steps_from_two_and_three_designs():
    """Steps recomputed by hand; ``rule`` 0.2, so that the square aimed at is 0.197**2."""
    aim2 = (0.985 * 0.2) ** 2

    def step(*points):  # (limit, measured), all at the SINDR target
        cal = study._Calibration(1.0, 0.2, None)
        cal.trials = [
            _trial(True, 0.02, seen, limit=limit)
            | {"model": 0.4 if limit is None else limit, "admissible": seen <= 0.2}
            for limit, seen in points
        ]
        return cal.next_limit(cal.trials[-1])[0]

    # no other design: proportional law, but at most the slope 0.8
    assert step((0.15, 0.185)) == pytest.approx(np.sqrt(0.0225 + (aim2 - 0.185**2) / 0.8))
    assert step((0.10, 0.15)) == pytest.approx(0.14)  # at most 1.4 times the last limit
    assert step((0.22, 0.21)) == pytest.approx(np.sqrt(0.0484 + (aim2 - 0.0441) / 0.8))
    assert step((0.30, 0.21)) == pytest.approx(np.sqrt(0.09 + (aim2 - 0.0441) / 0.49))
    # the slope of two designs above the rule, here 0.5
    for square, expected in (
        (0.045, np.sqrt(0.04 + (aim2 - 0.045) / 0.5)),
        (0.0405, 0.92 * 0.2),  # the second one in a row: at least 8 % down
        (0.065, 0.12),  # not below 0.6 of the last limit
    ):
        points = (0.3, np.sqrt(square + 0.5 * (0.3**2 - 0.2**2))), (0.2, np.sqrt(square))
        assert step(*points) == pytest.approx(expected)
    # slopes outside 0.3 to 1.25 are not believed: a plateau and a jump
    for before in (0.2302, 0.32):
        slope = min((0.23 / 0.21) ** 2, 0.8)
        expected = np.sqrt(0.21**2 + (aim2 - 0.23**2) / slope)
        assert step((0.25, before), (0.21, 0.23)) == pytest.approx(expected)
    # between two designs on both sides of the rule, in squares; the first one does not matter
    expected = np.sqrt(0.01 + (aim2 - 0.0225) / (0.0484 - 0.0225) * (0.0225 - 0.01))
    assert step((0.10, 0.15), (0.15, 0.22)) == pytest.approx(expected)
    assert step((0.3, 0.4), (0.10, 0.15), (0.15, 0.22)) == pytest.approx(expected)


def test_windows_count_only_where_their_knob_acts():
    # the design exceeds its own aim: a lower aim would change nothing
    got = {"ok": True, "sindr_model": 1.3, "sindr": 1.3, "evm_model": 0.1, "evm": 0.1, "gs": 1.0}
    found = study._Calibration(1.0, 0.12, lambda aim, limit: got).run()
    assert found.kept is got and len(found.trials) == 1
    # it is at its aim: the aim is lowered
    law = _Law(lambda x: 0.1, offset=1.0)
    assert law.run(rule=0.12).kept["made"] == 1
    # a limit the design does not reach cannot be raised to any effect
    found = study._Calibration(1.0, 0.12, lambda aim, limit: got | {"sindr": 1.0}).run(0.0, 0.2)
    assert len(found.trials) == 1


def _trial(ok, excess_db, evm, gs=0.5, limit=0.1):
    return {
        "aim_db": 0.1,
        "limit": limit,
        "ok": ok,
        "admissible": False,
        "model_db": 0.1,
        "excess_db": excess_db,
        "model": 0.1,
        "evm": evm,
        "gs": gs,
        "seconds": 1.0,
    }


def test_infeasible_records_show_designs_that_meet_the_most_and_tell_the_reason():
    def record(trials):
        shown = study._closest(trials)
        return study._calibration_records(2.0, 0.12, trials, shown, False, 3.0)

    not_made = _trial(False, None, None) | {"model_db": None, "model": None, "gs": None}
    missed_solver = _trial(False, 0.0, 0.11)  # below the rule, but not a design that counts
    off_target = _trial(True, -0.3, 0.115)
    above = _trial(True, 0.02, 0.14)
    higher = _trial(True, 0.05, 0.13)
    rec = record([not_made, missed_solver, off_target, above, higher])
    assert rec["reason"] == "error-vector magnitude rule"
    assert rec["evm"]["calibration_measured"] == 0.13 and rec["evm"]["binding"]
    assert rec["calibration"]["sindr_measured_db"] == pytest.approx(_db(2.0) + 0.05)
    assert [t["ok"] for t in rec["evm"]["trials"]] == [False, False, True, True, True]
    assert rec["calibration"]["designs"] == 5 and rec["calibration"]["seconds"] == 3.0
    rec = record([not_made, missed_solver, off_target, _trial(True, -0.5, 0.2)])
    assert rec["reason"] == "SINDR target after pulse shaping"
    assert rec["evm"]["calibration_measured"] == 0.115
    for trials in ([not_made], [not_made, missed_solver]):
        rec = record(trials)
        assert "reason" not in rec and not rec["evm"]["binding"]
        assert rec["evm"]["calibration_measured"] is None
        assert rec["calibration"]["sindr_measured_db"] is None
    json.dumps(rec)


POINT = {
    "backoff_points": 6,
    "margin_grid_db": (0.0, 2.0),
    "ce_blocks": 2,
    "ce_symbols": 64,
    "shaped_symbols": 512,
}


def _with_rule(evm_max):
    return dataclasses.replace(LIMITS, emission=waveform.EmissionLimit(evm_max=evm_max))


CALIBRATION_KEYS = {
    "sindr_target_db",
    "sindr_aim_db",
    "sindr_measured_db",
    "designs",
    "seconds",
    "trials",
}


def _recorded_designs(monkeypatch):
    """Precoders of the D2 and D3 records and blocks of the D4 records, in their order."""
    linear, blocks = [], []
    record, shaped = study._evaluated, study.shaped_blocks

    def keep(scn_, ev, w, *args, **kwargs):
        linear.append(w)
        return record(scn_, ev, w, *args, **kwargs)

    def keep_blocks(scn_, pooled, *args):
        blocks.append(pooled)
        return shaped(scn_, pooled, *args)

    monkeypatch.setattr(study, "_evaluated", keep)
    monkeypatch.setattr(study, "shaped_blocks", keep_blocks)
    return linear, blocks


def test_designs_meet_target_and_rule_as_measured(monkeypatch):
    """D2, D3 and D4 at one target, free and under a DC cap; measurements recomputed here."""
    scn, rule, seed, cap = _scenario(), 0.15, 7, 0.55
    linear, blocks = _recorded_designs(monkeypatch)
    searches, search = [], study.best_backoff

    def spy(scn_, aim, *args, **kwargs):
        searches.append((aim, kwargs))
        return search(scn_, aim, *args, **kwargs)

    monkeypatch.setattr(study, "best_backoff", spy)
    out = study.point(scn, 0.0, _with_rule(rule), dc_caps=(cap,), seed=seed, **POINT)["designs"]
    json.dumps(out)
    names = ["D2", "D3", "D2@dc0.55", "D3@dc0.55"]  # in the order in which they are recorded
    assert len(linear) == len(names) and len(blocks) == 2
    for name in (*names, "D4", "D4@dc0.55"):
        rec, evm, cal = out[name], out[name]["evm"], out[name]["calibration"]
        assert rec["feasible"] and "reason" not in rec and evm["rule"] == rule
        assert set(cal) == CALIBRATION_KEYS and cal["sindr_target_db"] == 0.0
        assert set(evm) == {
            "rule",
            "binding",
            "design_limit",
            "model_max",
            "calibration_measured",
            "trials",
        }
        assert cal["designs"] == len(cal["trials"]) == len(evm["trials"])
        assert cal["seconds"] == pytest.approx(sum(t["seconds"] for t in cal["trials"]), rel=0.05)
        assert rec["seconds"] >= cal["seconds"]
        assert cal["trials"][0]["sindr_aim_db"] == 0.0 and cal["trials"][0]["evm_limit"] is None
        good = [t for t in cal["trials"] if t["admissible"]]
        kept = max(good, key=lambda t: t["gs"])
        assert rec["gs"] == pytest.approx(kept["gs"], rel=1e-12)
        assert cal["sindr_measured_db"] == kept["sindr_measured_db"]
        assert -0.0088 <= cal["sindr_measured_db"]
        assert (1 - study.EVM_CLOSE) * rule <= evm["calibration_measured"] <= rule
        assert evm["binding"] == (evm["design_limit"] is not None)
        if evm["binding"]:
            assert evm["model_max"] <= evm["design_limit"] * (1 + 2e-3)
            assert rec["gs"] < cal["trials"][0]["gs"]
        assert rec["dc_load"] <= (cap if "@" in name else 1.0) * (1 + study.SINDR_SLACK)
    for name in ("D2", "D3", "D4", "D3@dc0.55", "D4@dc0.55"):
        assert out[name]["evm"]["binding"]
    assert not out["D2@dc0.55"]["evm"]["binding"]  # every cap is calibrated on its own
    assert searches[0][1].get("evm_max") is None  # the one for all caps
    assert all(k["evm_max"] is not None and k["dc_cap"] is None for _, k in searches[1:])
    # the calibration block of D2 and D3 is not the block of the report
    for w, name in zip(linear, names, strict=True):
        rng = np.random.default_rng([seed, 20261223])
        long_block = symbols.draw("gaussian", (w.shape[1], 4096), rng)
        long_block = np.linalg.solve(sqrtm(long_block @ long_block.conj().T / 4096), long_block)
        block = symbols.draw("gaussian", (w.shape[1], 512), np.random.default_rng(seed))
        rec, cal, evm = out[name], out[name]["calibration"], out[name]["evm"]
        for s, sindr_db, value in (
            (long_block, cal["sindr_measured_db"], evm["calibration_measured"]),
            (block, rec["shaped"]["min_sindr_db"], rec["shaped"]["evm_max"]),
        ):
            wf = waveform.evaluate_block(scn, w @ s, s[: scn.k], streams=s)
            assert value == pytest.approx(wf.evm.max(), rel=1e-9)
            assert sindr_db == pytest.approx(_db(wf.sindr.min()), abs=1e-8)
        ev = evaluate(scn, w)
        assert evm["model_max"] == pytest.approx(float(ev.evm.max()), rel=1e-9)
        assert rec["min_sindr_db"] == pytest.approx(_db(ev.sindr.min()), abs=1e-9)
    # D4 is measured on the blocks it consists of, at the full amplitude
    for pooled, name in zip(blocks, ("D4", "D4@dc0.55"), strict=True):
        rec = out[name]
        assert rec["evm"]["calibration_measured"] == rec["shaped"]["evm_max"]
        assert rec["calibration"]["sindr_measured_db"] == pytest.approx(
            rec["shaped"]["min_sindr_db"], abs=1e-12
        )
        assert rec["evm"]["model_max"] == pooled.evm.max() > pooled.evm.min()
        assert rec["amplitude_factor"] == 1.0
        assert rec["dc_load"] == (0.88 if name == "D4" else 0.55)


def test_backoff_design_under_rule_and_cap_is_searched_with_both(monkeypatch):
    scn, cap = _scenario(), 0.55
    seen, search = [], study.best_backoff

    def spy(*args, **kwargs):
        seen.append(kwargs)
        return search(*args, **kwargs)

    monkeypatch.setattr(study, "best_backoff", spy)
    out = study.point(scn, 0.0, _with_rule(0.13), designs=("D2",), dc_caps=(cap,), **POINT)
    free, capped = out["designs"]["D2"], out["designs"]["D2@dc0.55"]
    assert free["feasible"] and capped["feasible"]
    assert free["evm"]["binding"] and capped["evm"]["binding"]
    assert capped["dc_load"] <= cap * (1 + 1e-9)
    n = capped["calibration"]["designs"] - 1  # the first one comes from the common search
    assert n > 0 and all(k["dc_cap"] == cap and k["only_dc_cap"] for k in seen[-n:])
    assert not any(k.get("only_dc_cap") for k in seen[:-n])


def test_rule_that_does_not_bind_changes_no_design():
    scn = _scenario()
    free = study.point(scn, 3.0, LIMITS, **POINT)["designs"]
    out = study.point(scn, 3.0, _with_rule(0.9), **POINT)["designs"]
    for name in ("D2", "D3", "D4"):
        assert "evm" not in free[name]
        evm = out[name].pop("evm")
        assert not evm["binding"] and evm["design_limit"] is None
        for key in free[name].keys() - {"seconds", "sensing", "calibration"}:
            assert out[name][key] == free[name][key]
        for key in ("sindr_aim_db", "sindr_measured_db", "designs"):
            assert out[name]["calibration"][key] == free[name]["calibration"][key]
        measured = free[name]["calibration"]["sindr_measured_db"]
        assert 3.0 - 0.0088 <= measured <= 3.0 + study.SINDR_WINDOW_DB


def test_reasons_of_infeasible_records():
    scn = _scenario()
    # at this target the constant envelope reaches the target in its own model only; the shaped
    # one of D2 and D3 is reached
    top = study.point(scn, 11.2, _with_rule(0.15), **POINT)["designs"]
    assert top["D2"]["feasible"] and top["D3"]["feasible"] and not top["D4"]["feasible"]
    assert top["D4"]["reason"] == "SINDR target after pulse shaping"
    assert not top["D4"]["evm"]["binding"] and top["D4"]["amplitude_factor"] is None
    assert top["D4"]["calibration"]["sindr_measured_db"] < 11.19
    # below the bound but out of reach of all three even without the rule: it has no part in it
    out = study.point(scn, 13.0, _with_rule(0.15), **POINT)["designs"]
    assert out["D1c"]["feasible"]
    for name in ("D2", "D3", "D4"):
        assert not out[name]["feasible"] and "reason" not in out[name]
        assert not out[name]["evm"]["binding"]
        assert out[name]["calibration"]["sindr_measured_db"] is None
        assert "shaped" not in out[name] and out[name]["seconds"] > 0


def test_rule_out_of_reach_is_the_reason():
    scn = _scenario()
    out = study.point(scn, 3.0, _with_rule(1e-3), designs=("D2", "D3"), **POINT)["designs"]
    # the pulse shaping of the constant-envelope blocks alone gives more than 2 %
    w = solve_first_order(scn, 10**0.3, "per_element").w
    limit = _with_rule(0.02).emission
    d4, _ = study._constant_envelope(scn, 10**0.3, 0.88, w, 1, 32, 0, limit)
    assert {t["amplitude_factor"] for t in d4["calibration"]["trials"]} == {1.0, 0.9, 0.8}
    for rec in (out["D2"], out["D3"], d4):
        assert not rec["feasible"] and rec["reason"] == "error-vector magnitude rule"
        assert rec["evm"]["binding"] and not any(t["admissible"] for t in rec["evm"]["trials"])
        assert "shaped" not in rec and rec["seconds"] > 0


class _Blocks:
    """Stand-in for the solver of D4: the measured error grows with the amplitude."""

    def __init__(self, monkeypatch, evm, feasible=lambda a, limit: True):
        self.calls = []

        def solve(scn, aim, n_blocks, n_symbols, rng, start=None, a_out=None, evm_max=None, **_):
            own = np.array([0.5, 0.4]) if evm_max is None else np.array([evm_max, 0.9 * evm_max])
            pooled = SimpleNamespace(
                sindr=np.array([1.5, 1.0]) * aim,
                evm=own,
                a_out=a_out,
                sensing_gain=a_out**2 * scn.n**2 * (0.9 if evm_max is None else 0.5 + evm_max),
                feasible=feasible(a_out, evm_max),
                min_rate=1.0,
                blocks=[SimpleNamespace(info={"violation": 0.0}, sindr=np.array([1.0]))],
                limit=evm_max,
            )
            self.calls.append((a_out, evm_max, start))
            self.last = pooled
            return pooled

        def measure(scn, *args, **kwargs):
            top = self.last
            return SimpleNamespace(sindr=0.9 * top.sindr, evm=np.array([0.0, evm(top)]))

        monkeypatch.setattr(study, "solve_blocks", solve)
        monkeypatch.setattr(study, "_block_drive", lambda *a: ())
        monkeypatch.setattr(study, "shaped_blocks", lambda *a: {})
        monkeypatch.setattr(study.waveform, "evaluate_block", measure)


def test_constant_envelope_lowers_its_amplitude_if_the_rule_asks_for_it(monkeypatch):
    def evm(top):  # an error that no limit removes, above the rule at the full amplitude only
        return np.hypot(1.7 * max(top.a_out - 0.8, 0.0), top.evm.max())

    scn, emission = _scenario(), waveform.EmissionLimit(evm_max=0.15)
    for a_out, factor in ((0.85, 1.0), (0.95, 0.9), (1.0, 0.8)):
        # at 0.85, 0.855 and 0.8 the floor is at most 0.093; at 0.95 and 1.0, 0.9 it is above 0.15
        solver = _Blocks(monkeypatch, evm)
        rec, last = study._constant_envelope(scn, 1.0, a_out, None, 1, 32, 0, emission)
        assert rec["feasible"] and rec["amplitude_factor"] == factor
        assert rec["dc_load"] == pytest.approx(factor * a_out)
        assert rec["obo_db"] == pytest.approx(-20 * np.log10(factor * a_out))
        trials = rec["calibration"]["trials"]
        assert [t["amplitude_factor"] * a_out for t in trials] == [c[0] for c in solver.calls]
        kept = max((t for t in trials if t["admissible"]), key=lambda t: t["gs"])
        assert kept["amplitude_factor"] == factor and kept["gs"] == pytest.approx(rec["gs"])
        assert rec["evm"]["calibration_measured"] == kept["evm_measured"] <= 0.15
        assert rec["evm"]["binding"] and rec["evm"]["rule"] == 0.15
        assert kept["evm_model"] == kept["evm_limit"]  # the value of the worst user
        # only the first design is made without a limit: the lower amplitudes go on from above
        assert [c[1] is None for c in solver.calls] == [True] + [False] * (len(trials) - 1)
        assert solver.calls[1][2] is None  # the first one with a limit starts from w_init
        for before, call in zip(solver.calls[1:], solver.calls[2:], strict=False):
            assert call[2].limit == before[1]
        assert last.limit is not None


def test_constant_envelope_keeps_its_amplitude_if_less_power_cannot_help(monkeypatch):
    # the solver does not even reach the target of the symbol-rate model
    solver = _Blocks(monkeypatch, lambda top: 0.1, feasible=lambda a, limit: False)
    emission = waveform.EmissionLimit(evm_max=0.15)
    rec, last = study._constant_envelope(_scenario(), 1.0, 0.9, None, 1, 32, 0, emission)
    assert not rec["feasible"] and "reason" not in rec and last is None
    assert len(solver.calls) == 1 and rec["calibration"]["designs"] == 1
    # without a rule there is one calibration at the full amplitude, and no "evm" entry
    solver = _Blocks(monkeypatch, lambda top: 0.9)
    rec, _ = study._constant_envelope(_scenario(), 1.0, 0.9, None, 1, 32, 0, None)
    assert rec["feasible"] and rec["amplitude_factor"] == 1.0 and "evm" not in rec
    assert [c[0] for c in solver.calls] == [0.9, 0.9] and solver.calls[1][2] is not None


def test_amplifier_aware_calibration_keeps_its_best_design_and_starts_from_the_known_ones(
    monkeypatch,
):
    """The kept D3 is not the last one made; the record belongs to it."""
    scn = _scenario()
    w = solve_first_order(scn, 1.0, "amplifier", p_drive_max=LIMITS.p_gauss).w
    scales = iter((1.0, 0.9, 0.8, 0.85, 0.86, 0.87))
    measured = iter(((1.0, 0.30), (1.01, 0.12), (1.01, 0.10), (1.01, 0.16), (1.01, 0.16)))
    begins, made = [], []

    def best(scn_, aim, starts, limits, cap, evm_max):
        begins.append(starts)
        made.append(next(scales) * w)
        ev = evaluate(scn_, made[-1])
        return (DesignResult("D3", made[-1], True, 1.0, {}), ev, "x"), [{"n": len(made)}]

    calibrate = study.calibration_values
    monkeypatch.setattr(study, "_best_amplifier_aware", best)
    monkeypatch.setattr(
        study,
        "calibration_values",
        lambda scn_, w_, *a: next(measured) if begins else calibrate(scn_, w_, *a),
    )
    out = study.point(scn, 0.0, _with_rule(0.15), designs=("D3",), **POINT)["designs"]
    rec = out["D3"]
    assert [t["admissible"] for t in rec["evm"]["trials"]][:3] == [False, True, True]
    assert rec["evm"]["calibration_measured"] == 0.12 and rec["starts"] == [{"n": 2}]
    assert rec["gs"] == pytest.approx(evaluate(scn, 0.9 * w).sensing_gain / scn.n**2, rel=1e-12)
    assert [label for label, _ in begins[0]] == ["D2", "D1c", "D1c x 0.7"]
    for k, starts in enumerate(begins[1:]):
        assert [label for label, _ in starts] == ["D3", "D2", "D1c", "D1c x 0.7"]
        assert starts[0][1] is made[k]


def test_amplifier_aware_result_beyond_the_design_limit_is_rejected(monkeypatch):
    scn = _scenario()
    w = solve_first_order(scn, 10**0.3, "amplifier", p_drive_max=LIMITS.p_gauss).w
    evm = float(evaluate(scn, w).evm.max())
    monkeypatch.setattr(
        study, "solve_first_order", lambda *a, **k: DesignResult("D3", w, True, 1.0, {})
    )
    for factor, accepted in ((1.0005, True), (1.003, False)):
        best, _ = study._best_amplifier_aware(scn, 1.0, [("x", w)], LIMITS, evm_max=evm / factor)
        assert (best is not None) is accepted
