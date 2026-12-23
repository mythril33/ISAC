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
        'good = [i for i, t in enumerate(trials) if t["ok"]]',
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
    (
        "sc-01 user noise over the channel bandwidth, not the symbol rate",
        SC,
        "        payload.symbol_rate_hz,\n",
        "        payload.bandwidth_hz,\n",
        T("scenarios"),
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
