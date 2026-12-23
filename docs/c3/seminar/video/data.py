"""Numbers behind the animations, computed with the study's own amplifier and pulse shaping.

Run with the repository's virtual environment:  python data.py OUTPUT.json
The echo search is an illustration (short record, chosen noise level), not a study result.
"""

import json
import sys

import numpy as np

from satisac import bench, pa, waveform

SPS, ROLL = 8, 0.25
amp = pa.Rapp(2.0)


def rnd(a, n=4):
    return [round(float(v), n) for v in a]


def out(u):
    return amp.complex_gain(np.abs(u) ** 2) * u


def spectrum_sweep():
    """Power spectrum and leakage ratio of a Gaussian-like signal at rising drive levels."""
    w = bench.probe_wave("gaussian", 16384, np.random.default_rng(7), sps=SPS, rolloff=ROLL)
    nseg = 1024
    win = np.hanning(nseg)
    f = np.fft.fftshift(np.fft.fftfreq(nseg, d=1.0 / SPS)) / (1 + ROLL)
    keep = np.abs(f) <= 1.6
    rows = []
    for drive in np.linspace(-9.0, 3.0, 49):
        y = out(w.x * 10 ** (drive / 20))
        acc = 0
        for i in range(0, len(y) - nseg, nseg // 2):
            acc = acc + np.abs(np.fft.fft(y[i : i + nseg] * win)) ** 2
        p = np.fft.fftshift(acc)
        p = 10 * np.log10(p / p[np.abs(f) < 0.4].mean())
        rows.append(
            {
                "drive": round(float(drive), 3),
                "aclr": round(float(waveform.aclr_db(y[None, :], SPS, ROLL)), 3),
                "p": rnd(p[keep], 2),
            }
        )
    return {"f": rnd(f[keep], 4), "rows": rows}


def envelopes(n_symbols=60):
    res = {}
    for key, kind, clip in (
        ("gauss", "gaussian", None),
        ("clip", "gaussian", -6.0),
        ("ce", "ce", None),
    ):
        w = bench.probe_wave(
            kind, 4096, np.random.default_rng(3), sps=SPS, rolloff=ROLL, clip_db=clip
        )
        res[key] = {
            "env": rnd(np.abs(w.x[: n_symbols * SPS]), 3),
            "papr": round(float(w.papr_db), 2),
        }
    return res


def echo_search(delay=137, echo_db=-22.0):
    """Correlate a reference with a noisy record holding one weak delayed copy of it."""
    rng = np.random.default_rng(11)
    w = bench.probe_wave("ce", 2048, rng, sps=SPS, rolloff=ROLL)
    tx = out(w.x * 10 ** (1.0 / 20))
    n = len(tx)
    noise = (rng.standard_normal(n) + 1j * rng.standard_normal(n)) / np.sqrt(2)
    gain = 10 ** (echo_db / 20) * np.exp(0.7j)
    record = gain * np.roll(tx, delay) + noise * np.sqrt(np.mean(np.abs(tx) ** 2))
    lags = np.arange(0, 320)
    steps = []
    for length in (128, 256, 512, 1024, 2048, 4096, 8192, 16384):
        length = min(length, n)
        c = np.array([np.abs(np.vdot(np.roll(tx, k)[:length], record[:length])) for k in lags])
        steps.append({"n": int(length), "c": rnd(c / c.max(), 3)})
    return {
        "delay": delay,
        "lags": len(lags),
        "steps": steps,
        "tx": rnd(tx.real[:480], 3),
        "echo": rnd(np.roll(tx, delay).real[:480], 3),
        "record": rnd(record.real[:480], 3),
    }


if __name__ == "__main__":
    r = np.linspace(0, 2.6, 261)
    data = {
        "rapp": {"r": rnd(r, 3), "g": rnd(np.abs(out(r.astype(complex))), 4)},
        "spectrum": spectrum_sweep(),
        "env": envelopes(),
        "echo": echo_search(),
    }
    json.dump(data, open(sys.argv[1], "w"), separators=(",", ":"))
    c = data["echo"]["steps"]
    for s in c:
        arr = np.array(s["c"])
        others = np.delete(arr, range(data["echo"]["delay"] - 4, data["echo"]["delay"] + 5))
        print(
            "echo n",
            s["n"],
            "peak lag",
            int(arr.argmax()),
            "next best",
            round(float(others.max()), 2),
        )
    a = [(x["drive"], x["aclr"]) for x in data["spectrum"]["rows"]]
    print("aclr", a[0], a[30], a[-1], {k: v["papr"] for k, v in data["env"].items()})
