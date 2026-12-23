"""The operating-point driver: record contents and the order of the designs."""

import dataclasses
import json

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
        assert d[name]["min_sindr_db"] >= 3.0 - 0.01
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
    # both designs end inside the acceptance tolerance below the target, so that the tolerance
    # favours neither of them (the baseline search stops there, the aware design aims there)
    tolerance_db = -10 * np.log10(1 - study.SINDR_SLACK)
    for name in ("D2", "D3", "D2@dc0.55", "D3@dc0.55"):
        assert -tolerance_db <= d[name]["min_sindr_db"] - 3.0 <= -0.5 * tolerance_db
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


# ---- the rule on the error-vector magnitude


def _synthetic(measured, gs=lambda limit: limit, found=lambda limit: True, model=0.3):
    """A design whose own value sits at its limit; ``measured(limit)`` follows a given law."""
    seen = []

    def design(limit):
        seen.append(limit)
        at = model if limit is None else limit
        if not found(at):
            return None
        return {"ok": True, "model_max": at, "measured": measured(at), "gs": gs(at), "tag": at}

    return design, seen


def test_calibration_keeps_the_free_design_if_the_rule_does_not_bind():
    design, seen = _synthetic(lambda x: 0.5 * x)
    kept, rec = study._meet_evm_rule(0.15, design)  # measures exactly the rule
    assert seen == [None] and kept["tag"] == 0.3
    assert rec == {
        "rule": 0.15,
        "binding": False,
        "design_limit": None,
        "model_max": 0.3,
        "calibration_measured": 0.15,
        "trials": [
            {
                "design_limit": None,
                "model_max": 0.3,
                "measured": 0.15,
                "gs": 0.3,
                "admissible": True,
            }
        ],
    }


def test_calibration_converges_and_never_returns_a_violation():
    # proportional: the first design with a limit ends it, 1 % below the rule
    design, seen = _synthetic(lambda x: 0.8 * x)
    kept, rec = study._meet_evm_rule(0.12, design)
    assert len(seen) == 2 and seen[1] == pytest.approx(0.99 * 0.12 / 0.8)
    assert rec["binding"] and rec["calibration_measured"] == pytest.approx(0.99 * 0.12)
    assert rec["design_limit"] == rec["model_max"] == kept["tag"] == seen[1]
    # an error power that does not depend on the limit: the line through the squares finds it
    design, seen = _synthetic(lambda x: np.sqrt(x**2 + 0.06**2), model=1.3)
    kept, rec = study._meet_evm_rule(0.12, design)
    assert len(seen) == 3 and rec["trials"][1]["measured"] > 0.12
    assert rec["calibration_measured"] == pytest.approx(0.99 * 0.12)
    # other laws need more steps; whatever they are, the kept design meets the rule
    laws = {
        "offset up": lambda x: 0.05 + 0.6 * x,
        "offset down": lambda x: 1.3 * x - 0.08,
        "concave": lambda x: 0.4 * np.sqrt(x),
        "noisy": lambda x: 0.8 * x * (1 + 0.04 * np.sin(5e4 * x)),
    }
    for law in laws.values():
        design, seen = _synthetic(law)
        kept, rec = study._meet_evm_rule(0.12, design)
        assert 2 <= len(seen) <= 4 and len(rec["trials"]) == len(seen)
        good = [t for t in rec["trials"] if t["measured"] <= 0.12]
        assert all(t["admissible"] == (t["measured"] <= 0.12) for t in rec["trials"])
        if kept is None:
            assert not good
        else:
            assert law(kept["tag"]) <= 0.12
            assert kept["gs"] == max(t["gs"] for t in good)  # the largest illumination
            if len(seen) < 4:
                assert rec["calibration_measured"] >= 0.98 * 0.12


def test_calibration_keeps_the_largest_illumination():
    """Two designs measure well below the rule; the first of them illuminates more."""
    measured = iter((0.24, 0.10, 0.09, 0.13))
    gains = iter((1.0, 0.8, 0.5, 0.9))
    kept, rec = study._meet_evm_rule(
        0.12,
        lambda limit: {"ok": True, "model_max": 0.3, "measured": next(measured), "gs": next(gains)},
    )
    assert kept["gs"] == 0.8 and rec["calibration_measured"] == 0.10
    assert [t["admissible"] for t in rec["trials"]] == [False, True, True, False]


def test_calibration_without_an_admissible_design():
    # the measured value never comes below the rule
    design, seen = _synthetic(lambda x: 0.2 + 0.1 * x)
    kept, rec = study._meet_evm_rule(0.12, design)
    assert kept is None and len(seen) == 4 and rec["binding"]
    assert not any(t["admissible"] for t in rec["trials"])
    assert rec["calibration_measured"] == min(t["measured"] for t in rec["trials"])
    # no design under the limit: the calibration stops there
    design, seen = _synthetic(lambda x: 0.8 * x, found=lambda x: x > 0.2)
    kept, rec = study._meet_evm_rule(0.12, design)
    assert kept is None and len(seen) == 2
    assert rec["trials"][1]["measured"] is None and rec["trials"][1]["design_limit"] == seen[1]
    # no design at all: the rule has nothing to do with it
    kept, rec = study._meet_evm_rule(0.12, lambda limit: None)
    assert kept is None and not rec["binding"] and len(rec["trials"]) == 1
    # a design that misses another requirement is kept as it is and not repeated
    miss = {"ok": False, "model_max": 0.3, "measured": 0.25, "gs": 0.1}
    kept, rec = study._meet_evm_rule(0.12, lambda limit: miss)
    assert kept is miss and not rec["binding"] and not rec["trials"][0]["admissible"]


POINT = {
    "backoff_points": 6,
    "margin_grid_db": (0.0, 2.0),
    "ce_blocks": 2,
    "ce_symbols": 64,
    "shaped_symbols": 512,
}


def _with_rule(evm_max):
    return dataclasses.replace(LIMITS, emission=waveform.EmissionLimit(evm_max=evm_max))


def test_designs_meet_the_rule_on_the_error_vector_magnitude(monkeypatch):
    """D2, D3 and D4 at one target, free and under a DC cap; measurements recomputed here."""
    scn, rule, seed = _scenario(), 0.15, 7
    designs = {}
    record = study._evaluated

    def keep(scn_, ev, w, *args, **kwargs):
        designs[len(designs)] = w
        return record(scn_, ev, w, *args, **kwargs)

    monkeypatch.setattr(study, "_evaluated", keep)
    kwargs = POINT | {"dc_caps": (0.55,), "seed": seed}
    free = study.point(scn, 0.0, LIMITS, **kwargs)["designs"]
    assert not any("evm" in rec for rec in free.values())  # no rule, no calibration
    other = study.point(scn, 0.0, _with_rule(None), designs=("D2",), **kwargs)["designs"]
    assert "evm" not in other["D2"]
    designs.clear()
    out = study.point(scn, 0.0, _with_rule(rule), **kwargs)["designs"]
    json.dumps(out)
    names = ["D2", "D3", "D2@dc0.55", "D3@dc0.55"]  # in the order in which they are recorded
    assert len(designs) == len(names)
    for name in (*names, "D4", "D4@dc0.55"):
        rec, evm = out[name], out[name]["evm"]
        assert rec["feasible"] and evm["rule"] == rule
        assert set(evm) == {
            "rule",
            "binding",
            "design_limit",
            "model_max",
            "calibration_measured",
            "trials",
        }
        assert evm["binding"] == (evm["trials"][0]["measured"] > rule)
        assert 1 <= len(evm["trials"]) <= 4 and evm["calibration_measured"] <= rule
        assert evm["trials"][0]["gs"] == pytest.approx(free[name]["gs"], rel=1e-9)
        good = [t for t in evm["trials"] if t["admissible"]]
        assert rec["gs"] == pytest.approx(max(t["gs"] for t in good), rel=1e-12)
        assert rec["min_sindr_db"] >= 0.0 - 0.01
        if evm["binding"]:
            assert rec["gs"] < free[name]["gs"]
            assert evm["model_max"] <= evm["design_limit"] * (1 + 2e-3)
        else:
            assert evm["design_limit"] is None and len(evm["trials"]) == 1
        for bound in ("D1", "D1c"):
            assert out[bound] | {"seconds": 0} == free[bound] | {"seconds": 0}
    for name in ("D2", "D3", "D4"):
        assert out[name]["evm"]["binding"]
    assert not out["D2@dc0.55"]["evm"]["binding"]  # every cap is calibrated on its own
    # the calibration block of D2 and D3 is not the block of the report
    for w, name in zip(designs.values(), names, strict=True):
        rng = np.random.default_rng([seed, 20261223])
        long_block = symbols.draw("gaussian", (w.shape[1], 4096), rng)
        long_block = np.linalg.solve(sqrtm(long_block @ long_block.conj().T / 4096), long_block)
        block = symbols.draw("gaussian", (w.shape[1], 512), np.random.default_rng(seed))
        for s, value in (
            (long_block, out[name]["evm"]["calibration_measured"]),
            (block, out[name]["shaped"]["evm_max"]),
        ):
            measured = waveform.evaluate_block(scn, w @ s, s[: scn.k], streams=s).evm.max()
            assert value == pytest.approx(measured, rel=1e-9)
        assert out[name]["evm"]["model_max"] == pytest.approx(
            float(evaluate(scn, w).evm.max()), rel=1e-9
        )
    # D4 is measured on the blocks it consists of
    for name in ("D4", "D4@dc0.55"):
        assert out[name]["evm"]["calibration_measured"] == out[name]["shaped"]["evm_max"]


def test_rule_that_does_not_bind_changes_no_design():
    scn = _scenario()
    free = study.point(scn, 3.0, LIMITS, **POINT)["designs"]
    out = study.point(scn, 3.0, _with_rule(0.9), **POINT)["designs"]
    for name in ("D2", "D3", "D4"):
        evm = out[name].pop("evm")
        assert not evm["binding"] and len(evm["trials"]) == 1
        for key in free[name].keys() - {"seconds", "sensing"}:
            assert out[name][key] == free[name][key]


def test_rule_out_of_reach_is_the_reason():
    scn = _scenario()
    out = study.point(scn, 3.0, _with_rule(1e-3), designs=("D2", "D3"), **POINT)["designs"]
    limit = _with_rule(0.05).emission
    # the pulse shaping of the constant-envelope blocks alone gives more than 5 % at this drive
    w = solve_first_order(scn, 10**0.3, "per_element").w
    d4 = study._constant_envelope(scn, 10**0.3, 0.88, w, 1, 32, 0, limit)
    for rec in (out["D2"], out["D3"], d4):
        assert not rec["feasible"] and rec["reason"] == "error-vector magnitude rule"
        assert rec["evm"]["binding"] and not any(t["admissible"] for t in rec["evm"]["trials"])
        assert "shaped" not in rec and rec["seconds"] > 0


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
