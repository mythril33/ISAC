"""Mutation trial for ``src/satisac``: do the tests notice deliberate errors?

One error at a time is applied to a temporary COPY of the package and the tests named for it
are run against that copy. A mutation that no test notices ("SURVIVED") points to a gap in the
tests, not to an error in the code. The repository itself is never modified.

    uv run python scripts/c3_mutation_trial.py            # all mutations (some hours)
    uv run python scripts/c3_mutation_trial.py pa-05,wf-01  # selected ones
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
P = "src/satisac/pa.py"
M = "src/satisac/metrics.py"
BN = "src/satisac/bench.py"
B = "src/satisac/designs/backoff.py"
C = "src/satisac/designs/constant_envelope.py"
W = "src/satisac/waveform.py"
S = "src/satisac/study.py"
E = "src/satisac/evaluate.py"
F = "src/satisac/designs/firstorder.py"
SC = "src/satisac/scenarios.py"
FR = "src/satisac/post/fronts.py"


def T(*names):
    return [f"tests/test_satisac_{x}.py" for x in names]


# (name, file, text to replace, replacement, tests to run)
MUT = [
    (
        "pa-01 series normalisation",
        P,
        "/ np.sqrt(np.arange(qmax + 1) + 1.0)",
        "/ np.sqrt(np.arange(qmax + 1) + 2.0)",
        T("pa"),
    ),
    (
        "pa-02 distortion term conjugated",
        P,
        "xp.conj(alpha[q])[None, :]) * rho * power",
        "xp.conj(alpha[q])[None, :]) * xp.conj(rho) * power",
        T("pa", "evaluate"),
    ),
    (
        "pa-03 tail power dropped",
        P,
        "missing = xp.maximum(output_power(amp, p, order, xp) - captured, 0.0)",
        "missing = 0.0 * captured",
        T("pa"),
    ),
    (
        "pa-04 envelope quadrature weight",
        P,
        "roots_genlaguerre(order, 0.5)",
        "roots_genlaguerre(order, 0.0)",
        T("pa"),
    ),
    (
        "pa-05 wrong power of |rho|",
        P,
        "        power = power * abs2\n",
        "        power = power * xp.sqrt(abs2)\n",
        T("pa", "evaluate"),
    ),
    (
        "me-01 sensing streams not counted as interference",
        M,
        "interference = xp.sum(power, axis=1) - signal",
        "interference = xp.sum(power[:, :k], axis=1) - signal",
        T("evaluate", "designs"),
    ),
    (
        "me-02 distortion at the users halved",
        M,
        "distortion = xp.real(xp.sum((hh @ c_d) * xp.conj(hh), axis=1))",
        "distortion = 0.5 * xp.real(xp.sum((hh @ c_d) * xp.conj(hh), axis=1))",
        T("evaluate", "waveform"),
    ),
    (
        "bo-01 drive bisection inverted",
        B,
        "linear_part_power(amp, np.maximum(mid, 1e-30), order) < target",
        "linear_part_power(amp, np.maximum(mid, 1e-30), order) > target",
        T("designs"),
    ),
    (
        "bo-02 drive compensation uses total output power",
        B,
        "    return p * np.abs(pa.bussgang_gain(amp, p, order=order)) ** 2",
        "    return pa.output_power(amp, p, order)",
        T("designs"),
    ),
    (
        "bo-03 target check loosened",
        B,
        "np.all(ev.sindr >= self.gamma * (1 - self.rel_tol))",
        "np.all(ev.sindr >= self.gamma * 0.5)",
        T("backoff_search", "designs", "study"),
    ),
    (
        "bo-04 unreachable rows reported as reachable",
        B,
        "bool(np.all(target <= top * (1 + REACH_TOL)))",
        "True",
        T("designs", "study"),
    ),
    (
        "ce-01 noise left out of the block error",
        C,
        "rx_energy = clean_energy + n_sym\n",
        "rx_energy = clean_energy\n",
        T("designs"),
    ),
    (
        "ce-02 pooled residual without noise",
        C,
        "(np.mean(np.abs(resid) ** 2, axis=1) + 1.0)",
        "(np.mean(np.abs(resid) ** 2, axis=1))",
        T("designs", "study"),
    ),
    (
        "ce-03 later blocks choose their own scaling",
        C,
        "scn, gamma, n_symbols, rng, gain=first.gain, start=begin, **kwargs",
        "scn, gamma, n_symbols, rng, start=begin, **kwargs",
        T("designs"),
    ),
    (
        "ce-04 cross term sign in the block error",
        C,
        "sym_energy - 2.0 * scaling * cross",
        "sym_energy + 2.0 * scaling * cross",
        T("designs"),
    ),
    (
        "wf-01 leakage ratio uses the better side",
        W,
        "inside / max(upper, lower, 1e-300)",
        "inside / max(min(upper, lower), 1e-300)",
        T("waveform", "study"),
    ),
    (
        "wf-02 adjacent channel twice as wide",
        W,
        "(f > spacing - width / 2) & (f <= spacing + width / 2)",
        "(f > spacing - width / 2) & (f <= spacing + 1.5 * width)",
        T("waveform", "study"),
    ),
    (
        "wf-03 compliant drive returns the violating side",
        W,
        "    return float(10.0 ** (lo / 10.0))",
        "    return float(10.0 ** ((hi + 1.0) / 10.0))",
        T("waveform", "study"),
    ),
    (
        "st-01 D1c bound uses the Gaussian power only",
        S,
        "max(p_out, a_out**2))",
        "p_out)",
        T("study"),
    ),
    (
        "ev-01 DC load is the mean power",
        E,
        "return float(np.mean(self.envelope))",
        "return float(np.mean(self.p_out))",
        T("evaluate", "designs"),
    ),
    (
        "fo-01 DC cap constraint uses the mean power law",
        F,
        "jnp.mean(pa.mean_envelope(amp, p_in + 1e-12, order, jnp))",
        "jnp.mean(jnp.sqrt(pa.output_power(amp, p_in + 1e-12, order, jnp)))",
        T("designs"),
    ),
    # ---- code added with DEC-27
    (
        "wf-04 clip level 3 dB too high",
        W,
        "level = rms * 10.0 ** (clip_db / 20.0)",
        "level = rms * 10.0 ** ((clip_db + 3.0) / 20.0)",
        T("waveform"),
    ),
    (
        "wf-05 clip filter twice as wide as the channel",
        W,
        "keep = np.abs(f) <= (1.0 + rolloff) / 2",
        "keep = np.abs(f) <= (1.0 + rolloff)",
        T("waveform"),
    ),
    (
        "wf-06 clip level taken from the whole array, not per row",
        W,
        "rms = np.sqrt(np.mean(np.abs(x) ** 2, axis=-1, keepdims=True))",
        "rms = np.sqrt(np.mean(np.abs(x) ** 2))",
        T("waveform"),
    ),
    (
        "st-02 D2c reported from the search block",
        S,
        "shaped = _shaped_record(scn, wf_fresh)",
        "shaped = _shaped_record(scn, wf)",
        T("study"),
    ),
    (
        "st-03 D2c ignores the leakage limit",
        S,
        "        ok = ok and wf.complies(limit)\n",
        "",
        T("study"),
    ),
    (
        "st-04 D2c DC cap not applied",
        S,
        "return ok and (cap is None or wf.dc_load <= cap * (1 + 1e-9))",
        "return ok",
        T("study"),
    ),
    (
        "st-05 D1g computed at the compliant power of the constant envelope",
        S,
        'rec["D1g"], _ = _ideal(scn, gamma, "per_element", p_gauss_out)',
        'rec["D1g"], _ = _ideal(scn, gamma, "per_element", limits.p_out_max)',
        T("study"),
    ),
    (
        "bo-06 DC-cap correction keeps the violating side",
        B,
        "            if load <= cap:\n                hi = upper = b",
        "            if load > cap:\n                hi = upper = b",
        T("backoff_search", "designs"),
    ),
    (
        "bo-07 no back-off refinement",
        B,
        "    for _ in range(backoff_refine):",
        "    for _ in range(0):",
        T("designs"),
    ),
    (
        "bo-05 margin bracket ends at a missing design",
        B,
        '(r for r in rows if r["meets_target"]), key=lambda r: r["margin_db"], default=None',
        '(r for r in rows if not r["meets_target"]), key=lambda r: r["margin_db"], default=None',
        T("backoff_search", "designs"),
    ),
    (
        "pa-06 quadrature guard removed",
        P,
        "t, w = roots_genlaguerre(order, 1.0)\n    if not (np.all(np.isfinite(t)) and np.all(np.isfinite(w))):",
        "t, w = roots_genlaguerre(order, 1.0)\n    if False:",
        T("pa"),
    ),
    (
        "bn-01 frequency offset removed with the wrong sign",
        BN,
        "c = c * np.exp(-2j * np.pi * f0 * np.arange(c.size))",
        "c = c * np.exp(2j * np.pi * f0 * np.arange(c.size))",
        T("bench"),
    ),
    (
        "bn-02 delay removed with the wrong sign",
        BN,
        "y = np.fft.ifft(spec * np.exp(2j * np.pi * f * delay))",
        "y = np.fft.ifft(spec * np.exp(-2j * np.pi * f * delay))",
        T("bench"),
    ),
    (
        "bn-03 upper adjacent channel too narrow",
        BN,
        "upper = psd[(f > width / 2) & (f <= 1.5 * width)].sum()",
        "upper = psd[(f > width / 2) & (f <= 1.0 * width)].sum()",
        T("bench"),
    ),
    (
        "bn-04 in-band ratio without the gain",
        BN,
        "sdr = np.abs(gain) ** 2 * np.mean(np.abs(s) ** 2) / np.mean(np.abs(resid) ** 2)",
        "sdr = np.mean(np.abs(s) ** 2) / np.mean(np.abs(resid) ** 2)",
        T("bench"),
    ),
    (
        "bn-05 bin gain normalised by amplitude instead of energy",
        BN,
        "energy = np.bincount(idx, weights=r**2, minlength=n_bins)",
        "energy = np.bincount(idx, weights=r, minlength=n_bins)",
        T("bench"),
    ),
    (
        "bn-06 compression point output without the drop",
        BN,
        '"r_out": r_in * g0 * 10.0 ** (-drop_db / 20.0)',
        '"r_out": r_in * g0',
        T("bench"),
    ),
    (
        "bn-07 phase law of the fit without saturation",
        BN,
        "basis = np.column_stack([np.ones_like(v), v / (1.0 + v)])",
        "basis = np.column_stack([np.ones_like(v), v])",
        T("bench"),
    ),
    (
        "bn-08 guard prefix taken from the wrong end",
        BN,
        "buffer = np.concatenate([pilot, payload[-guard:], payload, payload[:guard]])",
        "buffer = np.concatenate([pilot, payload[:guard], payload, payload[:guard]])",
        T("bench"),
    ),
    (
        "bn-09 pilot delay refinement with the wrong sign",
        BN,
        "y = np.fft.ifft(np.fft.fft(aligned.y) * np.exp(2j * np.pi * f * fine.x))",
        "y = np.fft.ifft(np.fft.fft(aligned.y) * np.exp(-2j * np.pi * f * fine.x))",
        T("bench"),
    ),
    (
        "bn-10 payload not referred to the pilot gain",
        BN,
        "return y[fr.payload] / gain, gain",
        "return y[fr.payload], gain",
        T("bench"),
    ),
    (
        "bn-11 sweep interpolation from the wrong end",
        BN,
        "t = (aclr[i] - limit_db) / (aclr[i] - aclr[i + 1])",
        "t = (limit_db - aclr[i + 1]) / (aclr[i] - aclr[i + 1])",
        T("bench"),
    ),
    (
        "bn-12 pilot level in power instead of amplitude",
        BN,
        "10.0 ** (pilot_dbfs / 20.0) * pilot.x",
        "10.0 ** (pilot_dbfs / 10.0) * pilot.x",
        T("bench"),
    ),
    (
        "bn-13 noise floor of a frame not referred to the pilot gain",
        BN,
        "c = c[fr.payload] / gain",
        "c = c[fr.payload]",
        T("bench"),
    ),
    (
        "bn-14 emulated element not scaled back",
        BN,
        "out[i] = payload / x_sat",
        "out[i] = payload",
        T("bench"),
    ),
    (
        "bn-15 receiver noise left out of the evaluation of given outputs",
        W,
        "sindr = signal / (np.mean(np.abs(resid) ** 2, axis=1) + 1.0)",
        "sindr = signal / np.mean(np.abs(resid) ** 2, axis=1)",
        T("bench", "waveform"),
    ),
    (
        "bn-16 frame leakage ratio from the better side",
        BN,
        """        "p_out_db": _db(total),
        "aclr_db": _db(inside / max(lower, upper)),""",
        """        "p_out_db": _db(total),
        "aclr_db": _db(inside / min(lower, upper)),""",
        T("bench"),
    ),
    # ---- emission rules and bandwidth convention (DEC-34, DEC-35)
    (
        "wf-07 mask falls with half its slope",
        W,
        "limit_db = -(delta_db + 40.0 * np.log10(2.0 * centres + 1.0))",
        "limit_db = -(delta_db + 20.0 * np.log10(2.0 * centres + 1.0))",
        T("waveform"),
    ),
    (
        "wf-08 mask reference spread over the occupied band, not the channel",
        W,
        "reference = total[-1] / (bw / df)",
        "reference = total[-1] / ((1.0 + rolloff) / df)",
        T("waveform"),
    ),
    (
        "wf-09 occupancy ignored in the leakage ratio",
        W,
        "    spacing = width / occupancy\n",
        "    spacing = width\n",
        T("waveform"),
    ),
    (
        "wf-10 leakage ratio of an evaluation without the occupancy of its rules",
        W,
        "aclr_db=aclr_db(y_t, sps, rolloff, occupancy)",
        "aclr_db=aclr_db(y_t, sps, rolloff)",
        T("waveform", "study"),
    ),
    (
        "wf-11 leakage margin of the test streams without the occupancy",
        W,
        "aclr_db(wave, sps, rolloff, limit.occupancy) - limit.aclr_min_db",
        "aclr_db(wave, sps, rolloff) - limit.aclr_min_db",
        T("waveform", "study"),
    ),
    (
        "wf-12 error vector fitted on the user's own symbols, not on all streams",
        W,
        "unexplained = r - fit.T @ streams",
        "unexplained = resid",
        T("waveform"),
    ),
    (
        "wf-13 binding rule is the one with the largest margin",
        W,
        "name = min(rules, key=rules.get)",
        "name = max(rules, key=rules.get)",
        T("waveform"),
    ),
    (
        "st-06 streams not handed to the evaluation of a linear design",
        S,
        "return _shaped(scn, w @ s, s[: scn.k], emission, s)",
        "return _shaped(scn, w @ s, s[: scn.k], emission)",
        T("study"),
    ),
    # ---- rule on the error-vector magnitude enforced in D2, D3 and D4 (DEC-37)
    (
        "ev-02 interference counted in the error-vector magnitude",
        E,
        "np.sqrt(np.maximum(self.distortion, 0.0) / self.signal)",
        "np.sqrt((self.distortion + self.interference) / self.signal)",
        T("evaluate"),
    ),
    (
        "bo-08 limit on the error-vector magnitude not applied to a candidate",
        B,
        'row["within_evm"] = evm <= self.evm_max',
        'row["within_evm"] = evm <= 1.1 * self.evm_max',
        T("backoff_search"),
    ),
    (
        "bo-09 back-off given up because the largest margin misses the limit",
        B,
        'row["excess_db"] < -EVM_NEAR_DB',
        'row["excess_db"] < -NEAR_DB',
        T("backoff_search"),
    ),
    (
        "bo-10 designs remembered without their margin",
        B,
        'key = ("design", backoff_db, margin_db)',
        'key = ("design", backoff_db)',
        T("backoff_search"),
    ),
    (
        "fo-02 limit on the error-vector magnitude taken as a power ratio",
        F,
        "2.0 * np.log(evm_max)",
        "np.log(evm_max)",
        T("designs"),
    ),
    (
        "fo-03 distortion compared with signal plus noise",
        F,
        "evm_power = (dist + DISTORTION_FLOOR) / signal",
        "evm_power = (dist + DISTORTION_FLOOR) / (signal + 1.0)",
        T("designs"),
    ),
    (
        "ce-05 receiver noise counted in the residual of a later block",
        C,
        "evm_scaling**2 * clean_energy",
        "evm_scaling**2 * rx_energy",
        T("designs"),
    ),
    (
        "ce-06 residual of later blocks with the scaling for the noisy receiver",
        C,
        '{"evm_gain": first.evm_gain}',
        '{"evm_gain": first.gain}',
        T("designs"),
    ),
    (
        "ce-07 limit on the residual relative to the whole block, not to its signal",
        C,
        "float(-np.log1p(evm_max**-2.0))",
        "float(2.0 * np.log(evm_max))",
        T("designs"),
    ),
    (
        "st-07 error-vector magnitude limits the drive of the elements",
        S,
        "waveform.as_limit(replace(limit, evm_max=None))",
        "waveform.as_limit(replace(limit))",
        T("study"),
    ),
    (
        "st-11 aware design accepted beyond its limit on the error-vector magnitude",
        S,
        "ev.evm.max() <= evm_max * (1 + EVM_SLACK)",
        "ev.evm.max() <= evm_max * (1 + 0.1)",
        T("study"),
    ),
    (
        "bo-11 no finer search of the margins under the limit",
        B,
        "if best >= -EVM_GIVE_UP_DB:",
        "if best >= 99.0:",
        T("backoff_search"),
    ),
    (
        "bo-12 limit that no design misses still changes the search",
        B,
        "        if self._within_evm(backoff_db):\n",
        "        if False:\n",
        T("backoff_search"),
    ),
    (
        "ce-08 multipliers of the earlier design not used",
        C,
        "lam[: known.size] = known",
        "lam[: known.size] = 0.0",
        T("designs"),
    ),
    (
        "ce-09 phases of the earlier design not used",
        C,
        "w_init @ s_all if start is None else start.y",
        "w_init @ s_all",
        T("designs"),
    ),
    (
        "ce-10 few inner steps for a limit without known multipliers",
        C,
        "200 if evm_max is None or settled else 1000",
        "200",
        T("designs"),
    ),
    (
        "st-08 calibration on the block of the report",
        S,
        "rng = np.random.default_rng([seed, EVM_STREAM])",
        "rng = np.random.default_rng(seed)",
        T("study"),
    ),
    (
        "st-09 design kept although it measures above the rule",
        S,
        't["evm"] > self.rule\n',
        't["evm"] > 1.0004 * self.rule\n',
        T("study"),
    ),
    (
        "st-10 last admissible design kept, not the one with the largest illumination",
        S,
        'self.shown = max(found, key=lambda i: self.trials[i]["gs"])',
        "self.shown = max(found)",
        T("study"),
    ),
    (
        "st-12 slope of two designs not used in the calibration",
        S,
        "slope = seen if 0.3 <= seen <= self.TOP_SLOPE else slope",
        "slope = slope",
        T("study"),
    ),
    (
        "st-13 design kept although it measures below the SINDR target",
        S,
        'return t["ok"] and t["excess_db"] >= _db(1.0 - SINDR_SLACK)',
        'return t["ok"] and t["excess_db"] >= _db(1.0 - 1.2 * SINDR_SLACK)',
        T("study"),
    ),
    (
        "st-14 design kept although it misses another requirement",
        S,
        'return t["ok"] and t["excess_db"] >=',
        'return t["excess_db"] >=',
        T("study"),
    ),
    (
        "st-15 aim of the calibration not lowered",
        S,
        ' or t["excess_db"] > SINDR_WINDOW_DB',
        "",
        T("study"),
    ),
    (
        "st-16 no step back after a limit without a design",
        S,
        'if top > t["limit"] * self.CLOSED:',
        "if False:",
        T("study"),
    ),
    (
        "st-17 rule blamed for a missed SINDR target",
        S,
        "EVM_REASON if on_target else SINDR_REASON",
        "EVM_REASON",
        T("study"),
    ),
    (
        "st-18 reason given without any design",
        S,
        "if not kept and good:",
        "if not kept:",
        T("study"),
    ),
    (
        "st-19 values of a design that misses other requirements shown",
        S,
        "good = [i for i, t in enumerate(trials) if _Calibration.counts(t)]",
        'good = [i for i, t in enumerate(trials) if t["evm"] is not None]',
        T("study"),
    ),
    (
        "st-20 calibration goes on after the first admissible design without end",
        S,
        " and good <= CAL_POLISH",
        "",
        T("study"),
    ),
    (
        "st-21 amplitude of the constant envelope not lowered",
        S,
        "AMPLITUDE_FACTORS = (1.0, 0.9, 0.8)",
        "AMPLITUDE_FACTORS = (1.0,)",
        T("study"),
    ),
    (
        "st-22 constant-envelope designs always start afresh",
        S,
        "            latest[kind] = pooled\n",
        "            pass\n",
        T("study"),
    ),
    (
        "st-23 constant envelope judged by its best user",
        S,
        '"evm_model": pooled.evm.max()',
        '"evm_model": pooled.evm.min()',
        T("study"),
    ),
    (
        "st-24 targets below that of the design itself not tried",
        S,
        "return self.lower_start(t)",
        "return None",
        T("study"),
    ),
    # ---- measured admissibility, amplitudes in between, candidates and search rules (DEC-39)
    (
        "st-25 calibrated aim not handed to the amplifier-aware design",
        S,
        "_best_amplifier_aware(scn, aim, begin, limits, cap, evm_max)",
        "_best_amplifier_aware(scn, gamma, begin, limits, cap, evm_max)",
        T("study"),
    ),
    (
        "st-26 next amplitude starts with the target as its aim",
        S,
        'return self.next_aim(t)[0], t["limit"]',
        'return 0.0, t["limit"]',
        T("study"),
    ),
    (
        "st-27 next amplitude goes on from the last design, limited or not",
        S,
        "([t for t in good if self.limited(t)] or good)[-1]",
        "good[-1]",
        T("study"),
    ),
    (
        "st-28 blocks that did not converge used as a start",
        S,
        "        if pooled.feasible:\n            latest[kind]",
        "        if True:\n            latest[kind]",
        T("study"),
    ),
    (
        "st-29 blocks of the design without a cap not used under a cap",
        S,
        '"limited": start}',
        '"limited": None}',
        T("study"),
    ),
    (
        "st-30 starting blocks depend on the list of caps",
        S,
        "            if cap is None:\n                blocks_free = blocks\n",
        "            blocks_free = blocks\n",
        T("study"),
    ),
    (
        "st-31 calibration given up although a lower limit can help",
        S,
        "self.TOP_SLOPE * run > self.rule**2",
        "0.5 * run > self.rule**2",
        T("study"),
    ),
    (
        "st-32 aims tried that cannot reach the target",
        S,
        'return room < self.CLOSED_DB or 1.25 * room < _db(1.0 - SINDR_SLACK) - t["excess_db"]',
        "return room < self.CLOSED_DB",
        T("study"),
    ),
    (
        "st-33 no step to the middle below a failed aim",
        S,
        "if aim > base + 0.75 * room:",
        "if False:",
        T("study"),
    ),
    (
        "st-34 limits divided further than the scatter allows",
        S,
        "if hi / lo < self.CLOSED:",
        "if False:",
        T("study"),
    ),
    (
        "st-35 designs at any SINDR compared in their second value",
        S,
        "<= self.SAME_DB]\n",
        "<= 99.0]\n",
        T("study"),
    ),
    (
        "st-36 no design made to find the reason of a failure",
        S,
        "        if self.probe:\n            self.look",
        "        if False:\n            self.look",
        T("study"),
    ),
    (
        "st-37 one design only to find the reason of a failure",
        S,
        "CAL_PROBES = 2",
        "CAL_PROBES = 1",
        T("study"),
    ),
    (
        "st-38 lucky measurement below the rule taken as a bound",
        S,
        "if self.at(t) <= self.at(under):",
        "if False:",
        T("study"),
    ),
    (
        "st-39 limits far above the rule tried without end",
        S,
        'if t["limit"] >= self.TOP_LIMIT * self.rule:\n                return None',
        "if False:\n                return None",
        T("study"),
    ),
    (
        "st-40 search goes on after a failure although it has a design",
        S,
        'if any(o["admissible"] for o in good):\n            return None',
        "if False:\n            return None",
        T("study"),
    ),
    (
        "st-41 interpolated limit far above the rule",
        S,
        "(min(hi, top) if lo < top else hi) ** 2",
        "hi**2",
        T("study"),
    ),
    (
        "st-42 interpolated limit next to an end of the range",
        S,
        "lo**2 + 0.1 * span",
        "lo**2",
        T("study"),
    ),
    (
        "st-43 designs remembered irrespective of their aim",
        S,
        "memo=memos.setdefault(aim, {})",
        "memo=memos.setdefault(0, {})",
        T("study"),
    ),
    (
        "st-44 starts of the first design recorded for a failed point",
        S,
        '"starts": tries[-1]',
        '"starts": tries[0]',
        T("study"),
    ),
    (
        "st-45 rule called binding because of an earlier design",
        S,
        '"binding": best["evm_limit"] is not None',
        '"binding": any(t["evm"] > rule for t in good)',
        T("study"),
    ),
    (
        "st-46 capped design started from the last design without a cap",
        S,
        "free = made[0][0].w if made else None",
        "free = made[-1][0].w if made else None",
        T("study"),
    ),
    (
        "st-47 slope of two designs ignored for the aim",
        S,
        "slope = slope if 0.5 <= slope <= 1.5 else 1.0",
        "slope = 1.0",
        T("study"),
    ),
    (
        "st-48 aims that failed under another limit counted",
        S,
        'for f in lost if f["limit"] == t["limit"]]',
        "for f in lost]",
        T("study"),
    ),
    (
        "st-49 larger budget of designs",
        S,
        "CAL_DESIGNS = 10",
        "CAL_DESIGNS = 14",
        T("study"),
    ),
    (
        "st-50 constant envelope discarded because the solver did not converge",
        S,
        'trial["admissible"] = self.on_target(trial)',
        'trial["admissible"] = trial["converged"] and self.on_target(trial)',
        T("study"),
    ),
    (
        "st-51 values of a design off the target used although it did not converge",
        S,
        'return t["ok"] and (t["converged"] or cls.on_target(t) or cls.near_miss(t))',
        'return t["ok"]',
        T("study"),
    ),
    (
        "st-53 range between two amplitudes not halved",
        S,
        "AMPLITUDE_HALVINGS = 2",
        "AMPLITUDE_HALVINGS = 0",
        T("study"),
    ),
    (
        "st-54 full budget at the amplitudes in between",
        S,
        "budget=HALVING_DESIGNS, probe=False",
        "probe=False",
        T("study"),
    ),
    (
        "st-55 failed amplitude in between forgotten",
        S,
        "                above = middle\n",
        "                pass\n",
        T("study"),
    ),
    (
        "st-81 the larger amplitude is reported whatever it illuminates",
        S,
        'if tried.kept["pooled"].sensing_gain >= search.kept["pooled"].sensing_gain:',
        "if True:",
        T("study"),
    ),
    (
        "st-56 amplitudes in between go on from the last design, not the kept one",
        S,
        "        if self.kept is not None:\n            t = self",
        "        if False:\n            t = self",
        T("study"),
    ),
    (
        "st-57 back-off design never taken for the amplifier-aware one",
        S,
        'if d2 is not None and (kept is None or d2["gs"] > kept["gs"]):',
        "if False:",
        T("study"),
    ),
    (
        "st-58 back-off design taken only if there is no other",
        S,
        '(kept is None or d2["gs"] > kept["gs"])',
        "(kept is None)",
        T("study"),
    ),
    (
        "st-59 designs outside the calibration windows not flagged",
        S,
        'trial["admissible"] and not (self.high(trial) or self.low(trial))',
        'trial["admissible"]',
        T("study"),
    ),
    (
        "st-60 values of a design on the target not used if it did not converge",
        S,
        'return t["ok"] and (t["converged"] or cls.on_target(t) or cls.near_miss(t))',
        'return t["ok"] and t["converged"]',
        T("study"),
    ),
    (
        "st-61 convergence of the kept constant envelope not told",
        S,
        '"converged": bool(pooled.feasible)',
        '"converged": True',
        T("study"),
    ),
    (
        "st-52 all blocks measured together in place of each",
        S,
        "slice(i, i + 1)",
        "slice(None)",
        T("study"),
    ),
    (
        "ce-11 multipliers of the other form used",
        C,
        'if start is not None and start.info["form"] == form:',
        "if start is not None:",
        T("designs"),
    ),
    (
        "ce-12 number of blocks of the start not checked",
        C,
        "if start is not None and len(start.blocks) != n_blocks:",
        "if False:",
        T("designs"),
    ),
    (
        "sc-01 user noise over the channel bandwidth, not the symbol rate",
        SC,
        "        payload.symbol_rate_hz,\n",
        "        payload.bandwidth_hz,\n",
        T("scenarios"),
    ),
    # ---- near misses, missed limits and designs that did not converge (DEC-40)
    (
        "st-62 near misses of the target counted as not made",
        S,
        " or cls.near_miss(t))",
        ")",
        T("study"),
    ),
    (
        "st-63 near misses twice as far from the target",
        S,
        "> -SINDR_WINDOW_DB",
        "> -2 * SINDR_WINDOW_DB",
        T("study"),
    ),
    (
        "st-64 aim after a near miss set from the value reached",
        S,
        'base = max(t["model_db"], t["aim_db"]) if self.near_miss(t) else t["model_db"]',
        'base = t["model_db"]',
        T("study"),
    ),
    (
        "st-65 own value of a design that missed its limit used as the next limit",
        S,
        'return own * t["limit"] / t["model"] if self.missed(t) else own',
        "return own",
        T("study"),
    ),
    (
        "st-66 small steps after a missed limit above the rule",
        S,
        "            new = min(new, top)\n",
        "            pass\n",
        T("study"),
    ),
    (
        "st-67 small steps after a missed limit between two designs",
        S,
        "            if self.missed(t) and self.above(t):\n",
        "            if False:\n",
        T("study"),
    ),
    (
        "st-68 step after a missed limit below one known to meet the rule",
        S,
        'max(self.STEP * t["limit"], self.as_limit(np.sqrt(least), t))',
        'self.STEP * t["limit"]',
        T("study"),
    ),
    (
        "st-69 limit raised after a lost design above the rule",
        S,
        "if self.above(t) and all(self.above(o) for o in good):",
        "if False:",
        T("study"),
    ),
    (
        "st-70 search ended by a lost design above the rule although one below is known",
        S,
        "if self.above(t) and all(self.above(o) for o in good):",
        "if self.above(t):",
        T("study"),
    ),
    (
        "st-71 limit in place of the own value of a design that missed it",
        S,
        'return t["limit"] if self.limited(t) and t["converged"] else t["model"]',
        'return t["limit"] if self.limited(t) else t["model"]',
        T("study"),
    ),
    (
        "st-72 only converged designs compared in their second value",
        S,
        "good = [o for o in self.trials if self.counts(o)]\n        return [o",
        'good = [o for o in self.trials if o["converged"]]\n        return [o',
        T("study"),
    ),
    (
        "st-73 reason sought although a design measures on the target",
        S,
        "good = [t for t in self.trials if self.counts(t)]\n        if self.rule",
        'good = [t for t in self.trials if t["converged"]]\n        if self.rule',
        T("study"),
    ),
    (
        "st-74 designs that count as not made taken for designs after a failure",
        S,
        "good = [o for o in self.trials if self.counts(o)]\n        if any",
        'good = [o for o in self.trials if o["ok"]]\n        if any',
        T("study"),
    ),
    (
        "st-75 window of the last design recorded for the kept one",
        S,
        'kept and trials[shown]["in_window"]',
        'kept and trials[-1]["in_window"]',
        T("study"),
    ),
    (
        "st-76 back-off design no candidate under a cap",
        S,
        "aware_calibrated(cap, starts, kept, entries)",
        "aware_calibrated(\n                cap, starts, kept if cap is None else None, entries\n            )",
        T("study"),
    ),
    (
        "st-77 back-off design without a cap a candidate under a cap",
        S,
        '            rec["D3" + tag], w3 = aware_calibrated(cap, starts, kept, entries)\n',
        '            if cap is None:\n                uncapped = kept, entries\n            rec["D3" + tag], w3 = aware_calibrated(cap, starts, *uncapped)\n',
        T("study"),
    ),
    (
        "ce-13 more starting blocks than blocks accepted",
        C,
        "len(start.blocks) != n_blocks",
        "len(start.blocks) < n_blocks",
        T("designs"),
    ),
    (
        "st-78 multipliers of a design that did not converge used",
        S,
        "first = rough[1].phases()",
        "first = rough[1]",
        T("study"),
    ),
    (
        "st-79 start from the last design instead of the best one",
        S,
        "if rough is None or violation <= rough[0]:",
        "if True:",
        T("study"),
    ),
    (
        "st-80 limited designs start afresh until one has converged",
        S,
        'if first is None and kind == "limited" and rough is not None:',
        "if False:",
        T("study"),
    ),
    (
        "ce-14 multipliers kept where the phases alone are asked for",
        C,
        'bare = {"multipliers": np.zeros(0)}',
        "bare = {}",
        T("designs"),
    ),
    (
        "fr-01 a front takes designs made for lower targets",
        FR,
        "key=lambda i: targets[i], reverse=True)",
        "key=lambda i: targets[i], reverse=False)",
        T("post_fronts"),
    ),
    (
        "fr-02 an equal design above replaces the own one",
        FR,
        "values[i] >= values[best]",
        "values[i] > values[best]",
        T("post_fronts"),
    ),
    (
        "fr-03 a design that misses is read lower than computed",
        FR,
        "(admissible[i] or values[best] > values[i])",
        "True",
        T("post_fronts"),
    ),
    (
        "fr-04 a design that is not admissible is taken by other targets",
        FR,
        "if admissible[i] and (best is None",
        "if (best is None",
        T("post_fronts"),
    ),
]


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    only = argv[0].split(",") if argv else None
    env = dict(
        os.environ,
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1",
    )
    caught = total = 0
    for name, rel, old, new, tests in MUT:
        if only and name.split()[0] not in only:
            continue
        total += 1
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            skip = shutil.ignore_patterns("__pycache__")
            shutil.copytree(REPO / "src", work / "src", ignore=skip)
            shutil.copytree(REPO / "tests", work / "tests", ignore=skip)
            shutil.copy(REPO / "pyproject.toml", work / "pyproject.toml")
            text = (work / rel).read_text()
            if text.count(old) != 1:
                print(f"NOT APPLIED  {name} ({text.count(old)} matches; update this script)")
                continue
            (work / rel).write_text(text.replace(old, new))
            e = dict(env, PYTHONPATH=str(work / "src"))
            where = subprocess.run(
                [sys.executable, "-c", "import satisac; print(satisac.__file__)"],
                cwd=work,
                env=e,
                capture_output=True,
                text=True,
                check=True,
            )
            if str(work) not in where.stdout:
                raise RuntimeError("the tests would not import the mutated copy")
            t0 = time.time()
            run = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *tests],
                cwd=work,
                env=e,
                capture_output=True,
                text=True,
            )
            failed = [ln for ln in run.stdout.splitlines() if ln.startswith(("FAILED", "ERROR"))]
            status = "CAUGHT  " if run.returncode != 0 else "SURVIVED"
            caught += run.returncode != 0
            by = failed[0].split("::")[-1] if failed else ""
            print(f"{status}  {name}  [{time.time() - t0:.0f} s]  {by}", flush=True)
    print(f"caught {caught} of {total}")
    return 0 if caught == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
