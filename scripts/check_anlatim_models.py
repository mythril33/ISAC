"""Compare the browser models of the interactive page with the Python code they follow.

Usage (needs Node.js):  uv run python scripts/check_anlatim_models.py

The page (docs/anlatim/calisma_anlatimi.html) computes a few things in the browser. This script
runs those JavaScript functions (docs/anlatim/src/models.js) on inputs made here and compares
them with satisac, and compares the H4 trial with the stored output of its Python script.
Exit code 1 if any comparison misses its tolerance.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import roots_genlaguerre

from satisac import array, detect, pa, scenarios, waveform
from satisac.post import detection

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "docs" / "anlatim" / "src" / "models.js"
H4_OUTPUT = ROOT / "docs" / "danisman" / "h4_mekanizma_ciktisi.txt"

HARNESS = """
const M = require(process.argv[2]);
const d = JSON.parse(require('fs').readFileSync(process.argv[3], 'utf8'));
const out = {};
const sym = (s) => ({ re: Float64Array.from(s.re), im: Float64Array.from(s.im) });

out.taps = Array.from(M.rrcTaps(8, 12, 0.25));

out.streams = d.streams.map((c) => {
  const s = sym(c.symbols);
  const st = { sym: s, x: M.shape(s, 8, 12, 0.25), sps: 8, span: 12, beta: 0.25 };
  const limit = { aclr: c.aclr, mask: c.mask, evm: c.evm, occupancy: c.occupancy };
  const m = M.measure(st, c.drive_db, c.smooth === null ? Infinity : c.smooth, limit);
  const cd = M.compliantDrive(st, c.smooth === null ? Infinity : c.smooth, limit);
  return { aclr: m.aclr, mask: m.mask ? m.mask.margin : null, evm: m.evm.value,
           outDb: m.outDb, dc: m.dcLoad, papr: m.paprDb, drive: cd.driveDb };
});

{
  const s = sym(d.clip.symbols);
  const x = M.shape(s, 8, 12, 0.25);
  const y = M.clipAndFilter(x, 8, 0.25, d.clip.clip_db);
  out.clip = { re: Array.from(y.re.slice(0, 64)), im: Array.from(y.im.slice(0, 64)) };
}

out.memoryless = d.memoryless.map((c) => ({
  gauss: M.gaussOutputPower(c.p, c.smooth === null ? Infinity : c.smooth),
  ce: M.ceOutputPower(c.p, c.smooth === null ? Infinity : c.smooth),
}));

{
  const Rx = { n: d.cov.n, re: Float64Array.from(d.cov.re), im: Float64Array.from(d.cov.im) };
  const c = M.outputCovariance(Rx, 2, d.quad, 12);
  const re = [], im = [];
  for (let k = 0; k < Rx.n * Rx.n; k++) { re.push(c.lin.re[k] + c.dist.re[k]); im.push(c.lin.im[k] + c.dist.im[k]); }
  out.cov = { re, im };
  out.pattern = Array.from(M.pattern(c.dist, 4, 4, d.grid));
}

{
  const pos = M.positions(8, 8);
  const W = M.precoder(pos, d.zf.users, null, 'zf', 0, 1);
  out.zf = W.map((w) => ({ re: Array.from(w.re), im: Array.from(w.im) }));
}

out.h4 = d.h4.map((o) => M.h4Run(o, 2000, 5).rms);

out.link = d.links.map((c) => M.linkTerms(c));
out.pd = d.pd.map((c) => [M.pdSteady(c.gamma, c.pfa), M.pdSwerling1(c.gamma, c.pfa)]);
out.required = [M.requiredGamma(0.9, 1e-6, true), M.requiredGamma(0.9, 1e-6, false)];

{
  const c = d.coherence;
  const y = { re: Float64Array.from(c.y.re), im: Float64Array.from(c.y.im) };
  const p = { re: Float64Array.from(c.p.re), im: Float64Array.from(c.p.im) };
  out.coherence = M.coherence(y, p, 8, 0.25);
}
process.stdout.write(JSON.stringify(out));
"""


def cplx(a):
    return {"re": np.real(a).ravel().tolist(), "im": np.imag(a).ravel().tolist()}


def stored_h4():
    """RMS rows of the Python H4 script, per mask: {mask: [[5 values] per case]}."""
    text = H4_OUTPUT.read_text(encoding="utf-8")
    out, mask = {}, None
    for line in text.splitlines():
        head = re.match(r"Yükseklik maskesi (\d+)", line)
        if head:
            mask = int(head.group(1))
            out[mask] = []
        elif mask and re.match(r"^[1-4] ", line):
            out[mask].append([float(v) for v in line.split()[-5:]])
    return out


def _output_powers(case):
    """Output power of a Gaussian and of a constant-envelope input, by adaptive integration.

    The package integrates the Gaussian one with a fixed Gauss-Laguerre rule, which is off by up
    to 0.3 % for the soft limiter (its characteristic has a kink).
    """
    amp = pa.SoftLimiter() if case["smooth"] is None else pa.Rapp(case["smooth"])
    p = case["p"]

    def power(x):
        return x * float(np.abs(amp.complex_gain(np.asarray(x)))) ** 2

    gauss = quad(lambda t: np.exp(-t) * power(p * t), 0.0, 60.0, limit=500, points=[1.0 / p])[0]
    return {"gauss": gauss, "ce": power(p)}


def build_inputs():
    rng = np.random.default_rng(7)
    streams, expected = [], []
    cases = [
        ("gaussian", 2.0, scenarios.emission_limit("s8_nadir"), -0.91, 65536),
        ("ce", 2.0, scenarios.emission_limit("s8_nadir"), 0.5, 65536),
        ("gaussian", 2.0, waveform.EmissionLimit(16.0, 3.0, 0.175, 98.28 / 100), 2.0, 16384),
        ("ce", None, waveform.EmissionLimit(24.0), -1.0, 16384),
    ]
    for kind, smooth, limit, drive_db, n in cases:
        amp = pa.SoftLimiter() if smooth is None else pa.Rapp(smooth)
        symbols = waveform._test_symbols(kind, n, 0)
        taps = waveform.rrc_taps(8, 12, 0.25)
        x = waveform.shape(symbols[None, :], 8, taps)
        y = pa.amplify(amp, np.sqrt(10 ** (drive_db / 10)) * x)
        mask = None
        if limit.mask_delta_db is not None:
            mask = waveform.mask_margin_db(
                y, 8, 0.25, limit.mask_delta_db, limit.occupancy, limit.resolution
            )[0]
        p_in = np.abs(x) ** 2
        drive = waveform.compliant_drive(amp, limit, kind, n_symbols=n)
        streams.append(
            {
                "symbols": cplx(symbols),
                "smooth": smooth,
                "aclr": limit.aclr_min_db,
                "mask": limit.mask_delta_db,
                "evm": limit.evm_max,
                "occupancy": limit.occupancy,
                "drive_db": drive_db,
            }
        )
        expected.append(
            {
                "aclr": waveform.aclr_db(y, 8, 0.25, limit.occupancy),
                "mask": mask,
                "evm": waveform.stream_evm(y, symbols, 8, taps),
                "outDb": 10 * np.log10(np.mean(np.abs(y) ** 2)),
                "dc": np.mean(np.abs(y)),
                "papr": 10 * np.log10(p_in.max() / p_in.mean()),
                "drive": 10 * np.log10(drive),
            }
        )

    s = waveform._test_symbols("gaussian", 2048, 3)
    x = waveform.shape(s[None, :], 8, waveform.rrc_taps(8, 12, 0.25))
    clip = {"symbols": cplx(s), "clip_db": -3.0}
    clip_expected = waveform.clip_and_filter(x, 8, 0.25, -3.0)[0, :64]

    memoryless = [{"p": p, "smooth": s} for p in (0.1, 0.8, 3.0) for s in (1.0, 2.0, 5.0, None)]

    arr4 = array.UPA(4, 4)
    w = (rng.standard_normal((16, 3)) + 1j * rng.standard_normal((16, 3))) * 0.3
    r_x = w @ w.conj().T
    t, wq = roots_genlaguerre(96, 1.0)
    r_y, b, c_d = pa.output_covariance(pa.Rapp(2.0), r_x, qmax=12)
    grid = np.linspace(-1, 1, 11)
    a = arr4.steering(np.stack(np.meshgrid(grid, grid, indexing="ij"), axis=-1)).reshape(-1, 16)
    dist_pattern = np.real(np.einsum("gm,mn,gn->g", a.conj(), c_d, a))

    zf_users = [[0.08, 0.0], [-0.25, 0.0], [0.246, -0.288], [0.246, 0.288]]
    a8 = array.UPA(8, 8).steering(np.array(zf_users))
    h = a8.conj()
    w_zf = h.conj().T @ np.linalg.inv(h @ h.conj().T)
    w_zf *= np.sqrt(64 / 4) / np.linalg.norm(w_zf, axis=0)

    links = []
    payload = scenarios.S8
    for u, r_r, gd, gref in [
        ([0.245779, -0.19935], 1000.0, 0.0, None),
        ([0.0, 0.0], 5000.0, -10.0, 10.0),
    ]:
        rec = detection.SensingReceiver("x", 24.3, 3.0, 290.0, gd, gref, 5.0)
        terms = detection.link_terms(payload, rec, u, r_r, 0.05)
        links.append(
            (
                {
                    "carrierHz": payload.carrier_hz,
                    "altitudeM": payload.altitude_m,
                    "pSatW": payload.p_sat_w,
                    "symbolRateHz": payload.symbol_rate_hz,
                    "u": u,
                    "grDbi": 24.3,
                    "gdDbi": gd,
                    "grefDbi": gref,
                    "nfDb": 3.0,
                    "antennaK": 290.0,
                    "lossesDb": 5.0,
                    "rangeRxM": r_r,
                    "rcsM2": 0.05,
                },
                {"aE": terms.a_e, "aD": terms.a_d, "aRef": terms.a_ref},
            )
        )

    pd_cases = [
        {"gamma": g, "pfa": p} for g in (0.0, 1.0, 8.0, 20.8, 60.0, 300.0) for p in (1e-6, 1e-3)
    ]

    s = waveform._test_symbols("gaussian", 8192, 4)
    x = waveform.shape(s[None, :], 8, waveform.rrc_taps(8, 12, 0.25))
    y = pa.amplify(pa.Rapp(2.0), 1.2 * x)[0]
    split = detect.split(detect.in_channel(y, 8, 0.25), detect.in_channel(x[0], 8, 0.25), 8)
    lines = detect._lines(y[None, :], 8, 0.25)[0]
    p_lines = detect._lines(x, 8, 0.25)[0]
    kappa = np.vdot(p_lines, lines) / np.vdot(p_lines, p_lines)
    err = lines - kappa * p_lines
    bins = detect._bins(x.shape[-1], 8, 0.25, 40)
    explained = np.bincount(bins, np.abs(kappa * p_lines) ** 2, 40)
    left = np.bincount(bins, np.abs(err) ** 2, 40)
    i_ch = np.sum(np.abs(lines) ** 2)
    overlap = np.sum(explained / explained.sum() * left / i_ch) / (1.25 / 40)

    inputs = {
        "streams": streams,
        "clip": clip,
        "memoryless": memoryless,
        "cov": {"n": 16, **cplx(r_x)},
        "quad": {"t": t.tolist(), "w": wq.tolist()},
        "grid": grid.tolist(),
        "zf": {"users": zf_users},
        "h4": [
            {"mode": m, "err": 100, "K": 18, "H": 550e3, "maskDeg": mask}
            for mask in (20, 10)
            for m in range(4)
        ],
        "links": [c for c, _ in links],
        "pd": pd_cases,
        "coherence": {"y": cplx(y), "p": cplx(x[0])},
    }
    reference = {
        "streams": expected,
        "clip": clip_expected,
        "memoryless": [_output_powers(c) for c in memoryless],
        "cov": r_y,
        "pattern": dist_pattern,
        "zf": w_zf,
        "h4": stored_h4(),
        "links": [e for _, e in links],
        "pd": [
            [
                float(detection.pd_swerling0(c["gamma"], c["pfa"])),
                float(detection.pd_swerling1(c["gamma"], c["pfa"])),
            ]
            for c in pd_cases
        ],
        "required": [
            detection.required_gamma(0.9, 1e-6),
            detection.required_gamma(0.9, 1e-6, "swerling1"),
        ],
        "coherence": {"eta": split.eta, "leftover": overlap},
    }
    return inputs, reference


def main():
    inputs, ref = build_inputs()
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "inputs.json"
        harness = Path(tmp) / "harness.js"
        data.write_text(json.dumps(inputs))
        harness.write_text(HARNESS)
        run = subprocess.run(
            ["node", str(harness), str(MODELS), str(data)], capture_output=True, text=True
        )
    if run.returncode != 0:
        print(run.stderr)
        sys.exit(1)
    got = json.loads(run.stdout)
    rows = []

    def check(name, error, tol):
        rows.append((name, float(error), tol, float(error) <= tol))

    check("rrc taps", np.max(np.abs(np.array(got["taps"]) - waveform.rrc_taps(8, 12, 0.25))), 1e-12)
    units = {
        "aclr": 1e-8,
        "mask": 1e-8,
        "evm": 1e-9,
        "outDb": 1e-9,
        "dc": 1e-9,
        "papr": 1e-9,
        "drive": 2e-5,
    }
    for i, (g, e) in enumerate(zip(got["streams"], ref["streams"], strict=True)):
        for key, tol in units.items():
            if e[key] is not None:
                check(f"stream {i + 1}: {key}", abs(g[key] - e[key]), tol)
    clip = np.array(got["clip"]["re"]) + 1j * np.array(got["clip"]["im"])
    check("clip and filter", np.max(np.abs(clip - ref["clip"])), 1e-10)
    for key in ("gauss", "ce"):
        err = max(
            abs(g[key] - e[key]) / e[key]
            for g, e in zip(got["memoryless"], ref["memoryless"], strict=True)
        )
        check(f"memoryless output power ({key}), relative", err, 2e-4)
    r_y = (np.array(got["cov"]["re"]) + 1j * np.array(got["cov"]["im"])).reshape(16, 16)
    check(
        "output covariance, relative",
        np.max(np.abs(r_y - ref["cov"])) / np.max(np.abs(ref["cov"])),
        1e-9,
    )
    check(
        "distortion pattern, relative",
        np.max(np.abs(np.array(got["pattern"]) - ref["pattern"])) / np.max(ref["pattern"]),
        1e-9,
    )
    w_zf = np.stack([np.array(w["re"]) + 1j * np.array(w["im"]) for w in got["zf"]], axis=1)
    check("zero-forcing precoder", np.max(np.abs(w_zf - ref["zf"])), 1e-9)
    # H4: another random generator, so the RMS values agree within Monte Carlo scatter only
    for i, (mask, mode) in enumerate((m, k) for m in (20, 10) for k in range(4)):
        g = np.array(got["h4"][i])
        e = np.array(ref["h4"][mask][mode])
        err = np.max(np.abs(g - e))
        check(f"H4 mask {mask}, case {mode + 1} [m]", err, 0.06 * max(e.max(), 1.0))
    for i, (g, e) in enumerate(zip(got["link"], ref["links"], strict=True)):
        err = max(abs(g[k] - e[k]) / e[k] if e[k] else abs(g[k]) for k in e)
        check(f"link terms {i + 1}, relative", err, 1e-9)
    check("detection probability", np.max(np.abs(np.array(got["pd"]) - np.array(ref["pd"]))), 1e-9)
    check(
        "required Gamma",
        np.max(np.abs(np.array(got["required"]) - np.array(ref["required"]))),
        1e-6,
    )
    check("coherence eta", abs(got["coherence"]["eta"] - ref["coherence"]["eta"]), 1e-10)
    left = (1 - got["coherence"]["eta"]) * got["coherence"]["xi"]
    check(
        "leftover overlap, relative",
        abs(left - ref["coherence"]["leftover"]) / ref["coherence"]["leftover"],
        1e-8,
    )

    width = max(len(r[0]) for r in rows)
    for name, error, tol, ok in rows:
        print(
            f"{'ok  ' if ok else 'FAIL'}  {name:{width}s}  error {error:9.2e}  tolerance {tol:.0e}"
        )
    failed = sum(not r[3] for r in rows)
    print(f"{len(rows) - failed} of {len(rows)} comparisons passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
