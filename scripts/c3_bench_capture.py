"""Plays the frames of the bench measurement on a USRP B210 and stores the captures.

    python scripts/c3_bench_capture.py template --out bench_data/setup.json
    python scripts/c3_bench_capture.py tone --setup bench_data/setup.json --gains 0 5 10 ... --out FILE
    python scripts/c3_bench_capture.py plan table --out bench_data/plan_table.json --tx-gains 50 52 ...
    python scripts/c3_bench_capture.py check --setup bench_data/setup.json --plan bench_data/plan.json
    python scripts/c3_bench_capture.py run --setup ... --plan ... --out bench_data/adim1

NOT YET RUN ON A RADIO. The safety rules, the files and the order of the steps are tested; the class
``B210`` is written from the source of UHD's Python interface and has never met hardware. The first
run is done without the amplifier, at the lowest gain, with 40 dB in the cable.

Before anything is played, ``check`` applies the rules of ``docs/c3/EXPERIMENT_PLAN.md``, Section 5, to
every entry of the plan; ``run`` does the same and opens the radio only if none is broken. What the
script cannot see (what is really screwed on, the supply, the 50 ohm caps) it asks for; ``run`` goes on
only after ``evet`` (yes). It takes the numbers of the setup file as they are.

Setup file (JSON; ``template`` writes one with every field empty):

    freq_hz, rate_hz       the radio is tuned once per run, with the transmit port disconnected (rule 11)
    path                   "cable" or "terminated" (both ports on 50 ohm, for the leak of the radio)
    attenuation_db         nominal, all of it between the source and the receive port
    isolation_db           transmit to receive port inside the radio, measured in Step 1; null: unknown
    port_power             null, or {"freq_hz", "rate_hz", "table": [[tx_gain_db, dBm], ...]}: power of a
                           full-scale tone at the transmit port (rule 9)
    amplifier              null (Step 1), or {"model", "pad_db", "max_input_dbm", "saturation_dbm",
                           "port_cap_dbm", "supply_v", "supply_a"}. ``port_cap_dbm`` is the cap written in the
                           log; if it is not maximum input + pad - 3 dB, a part has been changed without a
                           new cap and nothing is played

``tone`` finds ``port_power``: it plays a full-scale tone at rising gains and asks for the reading of the
power meter (which sits behind ``attenuation_db``; the receive port on 50 ohm). It stops before a step that
could pass the limit of rule 15. With ``--relative`` the receiver takes the place of the meter, as rule 9
allows with 45 dB of isolation or more: the reading at the highest gain counts as +20 dBm, so the sweep
must reach it. The result is copied into the setup file by hand.

A plan is a list of entries: family, record, seed, n_symbols, level_dbfs, tx_gain_db, rx_gain_db, frames,
repeat. ``plan`` writes the lists of Steps 1 and 3; the choice of the gains stays with the operator.
``c3_bench_report.py plan`` writes those of Steps 4 and 5.

Signals: the three of ``c3_echo.FAMILIES``, unchanged, and the clipping levels -3, 0 and +3 dB, which only
Step 4 uses. Seed rule of the sweeps, for all six (``signal_seed``): ``c3_echo.signal_seed`` with the kind
of the symbols, so a clipped signal is the Gaussian signal of the same record, clipped.
``c3_bench_report.py`` takes the list, the signals and the rule from here.

Noise, transmitter off: once before the first and once after the last capture of every sweep. A sweep is an
uninterrupted run of plan entries with one signal at one setting of the gains. Its captures are
written together when the second noise capture is there; a sweep that stops half way leaves no file.

Files: one ``.npz`` per capture with the fields that ``c3_bench_steps.py`` and ``c3_echo.py`` read
(``noise`` is the capture at the start of the sweep) and ``noise_end``, the one at its end; and one
``.json`` with the settings. No serial number is read or stored, and no file is replaced.
"""

import argparse
import itertools
import json
import math
import threading
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

import c3_bench_levels as levels
import c3_bench_steps as steps
import c3_echo as tool
import numpy as np

from satisac import bench

RX_LIMIT_DBM = -15.0  # B210 receive port, damage
RX_TARGET_DBM = -25.0  # highest level the plan lets reach the receive port
UNKNOWN_ISOLATION_PORT_DBM = -20.0  # rule 15
UNKNOWN_ISOLATION_GAIN_DB = 40.0  # rule 15, without a power meter
SWEEP_ISOLATION_DB = 45.0  # rule 9, sweep without a power meter
GAIN_STEP_DB = 5.0  # rule 15
STEP1_ATTENUATION_DB = 40.0  # rule 3 for a B210
TX_GAIN_RANGE = (0.0, 89.75)
SAME = 0.05  # dB, Hz relative
MIN_FRAMES = 4
NOISE_FRAMES = 5  # Step 4: at least two, better five
TRIES = 3
READING_RANGE_DB = 40.0  # readings of the sweep without a meter, below the highest one
SETUP_FIELDS = ("freq_hz", "rate_hz", "path", "attenuation_db", "isolation_db", "port_power")
SETUP_FIELDS += ("amplifier",)
AMP_FIELDS = ("model", "pad_db", "max_input_dbm", "saturation_dbm", "port_cap_dbm")
AMP_FIELDS += ("supply_v", "supply_a")
ENTRY_FIELDS = ("family", "record", "seed", "n_symbols", "level_dbfs", "tx_gain_db", "rx_gain_db")
ENTRY_FIELDS += ("frames", "repeat")
SWEEP_FIELDS = ("family", "record", "seed", "n_symbols", "tx_gain_db", "rx_gain_db")
# signals of Step 4 that E6 does not use: Gaussian symbols, clipped at this level [dB]
STEP4_CLIPS = {"clip-3": -3.0, "clip+0": 0.0, "clip+3": 3.0}
FAMILIES = tool.FAMILIES | {name: ("gaussian", clip) for name, clip in STEP4_CLIPS.items()}


class Refused(ValueError):
    """A setup, a plan or a capture that may not be used."""


class StreamFault(RuntimeError):
    """Samples were lost while playing or recording; the capture is repeated."""


# ----------------------------------------------------------------------------- safety rules
def _number(where: dict, key: str, name: str) -> float:
    v = where.get(key)
    if isinstance(v, bool) or not isinstance(v, int | float) or not math.isfinite(v):
        raise Refused(f"{name}: a number is needed, not {v!r}")
    return float(v)


def port_table(setup: dict) -> np.ndarray | None:
    """Rows (gain, dBm), sorted; stops if the table is not that of the frequency and rate in use."""
    power = setup["port_power"]
    if power is None:
        return None
    for key in ("freq_hz", "rate_hz"):
        if not math.isclose(_number(power, key, f"port_power.{key}"), setup[key], rel_tol=1e-6):
            raise Refused(f"port_power was measured at another {key}: measure it again")
    table = np.array(sorted(power["table"]), dtype=float)
    if table.ndim != 2 or table.shape[1] != 2 or not np.all(np.isfinite(table)):
        raise Refused("port_power.table must hold pairs of gain and dBm")
    if np.any(np.diff(table[:, 0]) <= 0.0):
        raise Refused("port_power.table holds a gain twice")
    return table


def port_dbm(table: np.ndarray | None, gain: float) -> float:
    """Upper estimate of the power of a full-scale tone at the port.

    The value of the next measured gain at or above ``gain``, and never less than one measured at a
    lower gain. Without a table, or above it, the most a B210 can put out."""
    if table is None or gain > table[-1, 0] + 1e-9:
        return levels.B210_PORT_MAX_DBM
    k = int(np.searchsorted(table[:, 0], gain - 1e-9))
    return float(np.max(table[: k + 1, 1]))


def broken_rules(setup: dict, gain: float) -> list[str]:
    """The rules of Section 5 that a transmit gain breaks with this setup; empty if none."""
    table = port_table(setup)
    amp, isolation = setup["amplifier"], setup["isolation_db"]
    fitted = _number(setup, "attenuation_db", "attenuation_db")
    port = port_dbm(table, gain)
    measured = table is not None and gain <= table[-1, 0] + 1e-9
    out = []
    if not TX_GAIN_RANGE[0] <= gain <= TX_GAIN_RANGE[1]:
        out.append(
            f"transmit gain {gain:g} dB is outside {TX_GAIN_RANGE[0]:g}..{TX_GAIN_RANGE[1]:g}"
        )

    # rule 15: what leaks inside the radio
    if isolation is None:
        if measured and port > UNKNOWN_ISOLATION_PORT_DBM:
            out.append(f"rule 15: isolation unknown, {port:+.1f} dBm at the port, at most -20 dBm")
        if table is not None and not measured:
            out.append(f"rule 15: isolation unknown, gain {gain:g} dB is above the measured ones")
        if table is None and gain > UNKNOWN_ISOLATION_GAIN_DB:
            out.append(
                f"rule 15: isolation and port power unknown, gain {gain:g} dB, at most 40 dB"
            )
    else:
        most = _number(setup, "isolation_db", "isolation_db") + RX_TARGET_DBM
        if port > most:
            out.append(f"rule 15: {port:+.1f} dBm at the port, at most {most:+.1f} dBm")

    if amp is None:
        # rule 3: the cable path with the worst setting of the radio
        if setup["path"] == "cable" and fitted < STEP1_ATTENUATION_DB:
            out.append(f"rule 3: {fitted:g} dB fitted, at least {STEP1_ATTENUATION_DB:g} dB")
        # rule 15, third point: stop at -25 dBm at the receiver
        known = measured or isolation is not None
        if setup["path"] == "cable" and known and port - fitted > RX_TARGET_DBM:
            out.append(f"rule 15: {port - fitted:+.1f} dBm at the receiver, at most -25 dBm")
        return out

    if setup["path"] != "cable":
        out.append("rule 8: an amplifier without its attenuators must not be driven")
    sat, pad, most_in = (
        _number(amp, k, f"amplifier.{k}") for k in ("saturation_dbm", "pad_db", "max_input_dbm")
    )
    needed = max(
        levels.ATTENUATION_MIN_DB,
        10.0 * math.ceil((sat - RX_TARGET_DBM - levels.TARGET_ALLOWANCE_DB) / 10.0),
    )
    if fitted < needed:
        out.append(f"rule 4: {fitted:g} dB fitted after the amplifier, at least {needed:g} dB")
    cap = most_in + pad - levels.INPUT_MARGIN_DB
    logged = _number(amp, "port_cap_dbm", "amplifier.port_cap_dbm")
    if abs(cap - logged) > SAME:
        out.append(
            f"rule 9: the log has a cap of {logged:+.1f} dBm, pad and amplifier give {cap:+.1f} dBm: "
            "a part was changed without a new cap"
        )
    if table is None:
        if port - pad > most_in:  # only a large pad is safe against every setting
            out.append(
                f"rule 9: port power not measured, up to {port - pad:+.1f} dBm into the amplifier, "
                f"which takes {most_in:+.1f} dBm"
            )
    elif not measured:
        out.append(
            f"rule 9: gain {gain:g} dB is above the highest measured one, {table[-1, 0]:g} dB"
        )
    elif port > cap:
        out.append(f"rule 9: {port:+.1f} dBm at the port, cap {cap:+.1f} dBm")
    return out


def read_setup(path: Path) -> dict:
    setup = json.loads(path.read_text(encoding="utf-8"))
    return checked_setup(setup)


def checked_setup(setup: dict) -> dict:
    """Stops at a missing, unknown or empty field; a typing error must not switch a rule off."""
    _same_fields(setup, SETUP_FIELDS, "setup")
    for key in ("freq_hz", "rate_hz", "attenuation_db"):
        _number(setup, key, key)
    if setup["path"] not in ("cable", "terminated"):
        raise Refused('path must be "cable" or "terminated"')
    if setup["isolation_db"] is not None:
        _number(setup, "isolation_db", "isolation_db")
    if setup["port_power"] is not None:
        _same_fields(setup["port_power"], ("freq_hz", "rate_hz", "table"), "port_power")
        port_table(setup)
    if setup["amplifier"] is not None:
        _same_fields(setup["amplifier"], AMP_FIELDS, "amplifier")
        for key in AMP_FIELDS[1:]:
            _number(setup["amplifier"], key, f"amplifier.{key}")
        if not setup["amplifier"]["model"]:
            raise Refused("amplifier.model is empty")
    return setup


def _same_fields(got, want, name: str) -> None:
    if not isinstance(got, dict):
        raise Refused(f"{name} must be an object")
    missing, extra = sorted(set(want) - set(got)), sorted(set(got) - set(want))
    if missing or extra:
        raise Refused(f"{name}: missing {missing or 'nothing'}, unknown {extra or 'nothing'}")


# ----------------------------------------------------------------------------- signals
def signal_seed(settings: dict, family: str, record: int) -> list[int]:
    """Seed of a signal of the sweeps, the one rule for all six: that of ``c3_echo.py`` for the kind
    of the symbols. All clipped families share the symbols of the Gaussian signal of their record."""
    return tool.signal_seed(settings, FAMILIES[family][0], record)


def signal(settings: dict, family: str, seed) -> bench.ProbeWave:
    """``c3_echo.signal`` for all six signals of Step 4."""
    kind, clip = FAMILIES[family]
    rng = np.random.default_rng(list(seed))
    occupancy = settings["occupancy"]
    return bench.probe_wave(kind, settings["n_symbols"], rng, clip_db=clip, occupancy=occupancy)


# ----------------------------------------------------------------------------- plans
def entry(family, record, n_symbols, level, tx_gain, rx_gain, frames, repeat=1, name="S") -> dict:
    seed = tool.signal_seed(tool.SETTINGS, name + "-" + family, record)
    values = (family, record, seed, n_symbols, float(level), float(tx_gain), float(rx_gain))
    return dict(zip(ENTRY_FIELDS, (*values, frames, repeat), strict=True))


def make_plan(kind: str, tx_gains, rx_gain: float, levels_dbfs=(), frames: int = 5) -> list[dict]:
    n1, n3 = tool.SETTINGS["n_symbols"], steps.CURVE_SYMBOLS
    if kind == "table":  # unexplained share of the radio, constant envelope
        if len(tx_gains) != steps.TABLE_GAINS:
            raise Refused(f"the table needs {steps.TABLE_GAINS} transmit gains, 2 dB apart")
        if not np.allclose(np.diff(sorted(tx_gains)), steps.TABLE_GAIN_STEP_DB):
            raise Refused("the transmit gains of the table must be 2 dB apart")
        cells = [(g, v) for g in sorted(tx_gains) for v in steps.TABLE_LEVELS_DBFS]
        return [entry("ce", 0, n1, v, g, rx_gain, frames, name="S1") for g, v in cells]
    if kind == "leakage":  # leakage ratio and gain curve of the radio, Gaussian
        cells = [(g, v) for g in sorted(tx_gains) for v in levels_dbfs]
        if not cells:
            raise Refused("the levels are missing (--levels)")
        return [entry("gaussian", 0, n1, v, g, rx_gain, frames, name="S1") for g, v in cells]
    if len(tx_gains) != 1 or len(levels_dbfs) != 1:
        raise Refused(f"'{kind}' takes one transmit gain and one level")
    g, v = tx_gains[0], levels_dbfs[0]
    if kind == "repeat":
        return [entry("gaussian", 0, n1, v, g, rx_gain, frames, steps.N_REPEAT, name="S1")]
    if kind == "curve":
        records = range(steps.CURVE_SIGNALS)
        return [entry("gaussian", r, n3, v, g, rx_gain, frames, name="S3") for r in records]
    raise Refused(f"unknown plan {kind!r}")


def checked_plan(plan: list[dict]) -> list[dict]:
    if not isinstance(plan, list) or not plan:
        raise Refused("the plan is empty")
    for i, e in enumerate(plan):
        _same_fields(e, ENTRY_FIELDS, f"plan entry {i}")
        if e["family"] not in FAMILIES:
            raise Refused(f"plan entry {i}: unknown family {e['family']!r}")
        for key in ("level_dbfs", "tx_gain_db", "rx_gain_db"):
            _number(e, key, f"plan entry {i}, {key}")
        if e["frames"] < MIN_FRAMES or e["repeat"] < 1:
            raise Refused(f"plan entry {i}: at least {MIN_FRAMES} frames and one repetition")
    return plan


def frame_of(e: dict) -> bench.Frame:
    """The frame of an entry; refuses one that peaks above -1 dB full scale."""
    settings = tool.SETTINGS | {"n_symbols": e["n_symbols"]}
    wave = signal(settings, e["family"], e["seed"])
    return bench.sweep_frame(wave, e["level_dbfs"], settings["pilot_dbfs"])


def sweeps_of(plan: list[dict]) -> list[list[dict]]:
    """The plan cut into sweeps: neighbouring entries with one signal at one setting of the gains."""
    return [list(run) for _, run in itertools.groupby(plan, lambda e: [e[k] for k in SWEEP_FIELDS])]


def refuse_unsafe(setup: dict, plan: list[dict]) -> None:
    """Every rule for every gain of the plan, and every frame, before the radio is opened."""
    bad = []
    for g in sorted({e["tx_gain_db"] for e in plan}):
        bad += [f"transmit gain {g:g} dB: {why}" for why in broken_rules(setup, g)]
    for i, e in enumerate(plan):
        try:
            frame_of(e)
        except ValueError as err:
            bad.append(f"plan entry {i}: {err}")
    if bad:
        raise Refused("nothing is played\n  " + "\n  ".join(bad))


# ----------------------------------------------------------------------------- radios
class Simulated:
    """Stand-in for tests and for trying the order of the steps; its files say ``simulated``."""

    name, simulated = "simulated", True

    def __init__(self, chain: bench.Chain | None = None, seed: int = 0):
        self.chain = chain or bench.Chain(amp=None, path=0.3, rx_noise=2e-5, adc_bits=12)
        self.rng = np.random.default_rng(seed)
        self.log: list[tuple] = []  # what a test looks at

    def tune(self, freq_hz: float, rate_hz: float) -> None:
        self.log.append(("tune", freq_hz, rate_hz))

    def set_gains(self, tx_db: float, rx_db: float) -> None:
        self.tx_db, self.rx_db = tx_db, rx_db
        self.log.append(("gain", tx_db))

    def _receive(self, x: np.ndarray, frames: int) -> np.ndarray:
        gain = 10.0 ** ((self.tx_db + self.rx_db - 70.0) / 20.0)
        y = np.tile(np.roll(x, int(self.rng.integers(x.size))), frames) * self.chain.path * gain
        noise = self.rng.standard_normal((2, y.size)) * self.chain.rx_noise
        y = y + noise[0] + 1j * noise[1]
        step = 2.0 ** (1 - self.chain.adc_bits)
        part = [np.clip(np.round(v / step) * step, -1.0, 1.0 - step) for v in (y.real, y.imag)]
        return (part[0] + 1j * part[1]).astype(np.complex64)

    def listen(self, n: int) -> np.ndarray:
        self.log.append(("listen", n))
        return self._receive(np.zeros(n, dtype=complex), 1)

    def play(self, x: np.ndarray, frames: int) -> np.ndarray:
        self.log.append(("play", self.tx_db))
        return self._receive(x, frames)

    def hold(self, x: np.ndarray, wait):
        self.log.append(("hold", self.tx_db))
        return wait()

    def close(self) -> None:
        self.log.append(("close",))


class B210:
    """One USRP B210: transmits on RF A, TX/RX, and receives on RF B, RX2 (plan, 4.5, layout a)."""

    name, simulated = "USRP B210", False
    SETTLE_S = 0.1

    def __init__(self):
        import uhd  # the driver is needed only where the radio is

        self.uhd = uhd
        self.usrp = uhd.usrp.MultiUSRP("type=b200")
        self.usrp.set_tx_subdev_spec(uhd.usrp.SubdevSpec("A:A"))
        self.usrp.set_rx_subdev_spec(uhd.usrp.SubdevSpec("A:B"))
        self.usrp.set_tx_antenna("TX/RX", 0)
        self.usrp.set_rx_antenna("RX2", 0)
        self.usrp.set_tx_gain(0.0, 0)
        self.usrp.set_rx_agc(False, 0)  # rule 13
        self.tx = self.rx = None

    def tune(self, freq_hz: float, rate_hz: float) -> None:
        u, uhd = self.usrp, self.uhd
        u.set_tx_rate(rate_hz, 0)
        u.set_rx_rate(rate_hz, 0)
        for got in (u.get_tx_rate(0), u.get_rx_rate(0)):
            if not math.isclose(got, rate_hz, rel_tol=1e-6):
                raise Refused(f"the radio runs at {got:g} samples/s, not at {rate_hz:g}")
        u.set_tx_freq(uhd.types.TuneRequest(freq_hz), 0)
        u.set_rx_freq(uhd.types.TuneRequest(freq_hz), 0)
        for got in (u.get_tx_freq(0), u.get_rx_freq(0)):
            if abs(got - freq_hz) > 10.0:
                raise Refused(f"the radio is tuned to {got:g} Hz, not to {freq_hz:g}")
        args = uhd.usrp.StreamArgs("fc32", "sc16")
        args.channels = [0]
        self.tx, self.rx = u.get_tx_stream(args), u.get_rx_stream(args)
        self.rate = rate_hz

    def set_gains(self, tx_db: float, rx_db: float) -> None:
        u = self.usrp
        u.set_tx_gain(tx_db, 0)
        u.set_rx_gain(rx_db, 0)
        if u.get_tx_gain(0) > tx_db + 0.3 or abs(u.get_rx_gain(0) - rx_db) > 0.6:
            u.set_tx_gain(0.0, 0)
            raise Refused(f"the radio set gains {u.get_tx_gain(0):g}/{u.get_rx_gain(0):g} dB")

    def listen(self, n: int) -> np.ndarray:
        uhd = self.uhd
        cmd = uhd.types.StreamCMD(uhd.types.StreamMode.num_done)
        cmd.num_samps, cmd.stream_now = n, True
        out = np.zeros((1, n), dtype=np.complex64)
        meta, got = uhd.types.RXMetadata(), 0
        self.rx.issue_stream_cmd(cmd)
        while got < n:
            k = self.rx.recv(out[:, got:], meta, 1.0 + n / self.rate)
            if meta.error_code != uhd.types.RXMetadataErrorCode.none or k == 0:
                self._flush()
                raise StreamFault(f"receiver: {meta.strerror()}")
            got += k
        return out[0]

    def _flush(self) -> None:
        uhd, meta = self.uhd, self.uhd.types.RXMetadata()
        self.rx.issue_stream_cmd(uhd.types.StreamCMD(uhd.types.StreamMode.stop_cont))
        rest = np.zeros((1, self.rx.get_max_num_samps()), dtype=np.complex64)
        while self.rx.recv(rest, meta, 0.1):
            pass

    @contextmanager
    def _playing(self, x: np.ndarray):
        """Repeats ``x`` without a gap while the body runs; lost samples raise at the end."""
        uhd = self.uhd
        repeat = max(1, math.ceil(0.05 * self.rate / x.size))
        block = np.tile(x, repeat).astype(np.complex64)[None, :]
        stop, faults = threading.Event(), []

        def send():
            meta = uhd.types.TXMetadata()
            meta.start_of_burst, meta.end_of_burst, meta.has_time_spec = True, False, False
            try:
                while not stop.is_set():
                    if self.tx.send(block, meta, 1.0) != block.shape[1]:
                        faults.append("transmitter: a block was not sent whole")
                        break
                    meta.start_of_burst = False
                meta.end_of_burst = True
                self.tx.send(np.zeros((1, 0), dtype=np.complex64), meta, 1.0)
            except Exception as err:  # shown by the main thread, which is waiting
                faults.append(f"transmitter: {err}")

        thread = threading.Thread(target=send, daemon=True)
        thread.start()
        try:
            time.sleep(self.SETTLE_S)
            yield
        finally:
            stop.set()
            thread.join(timeout=10.0)
            if thread.is_alive():
                self.usrp.set_tx_gain(0.0, 0)
                raise Refused("the transmitter does not stop: switch the supply off")
            event, codes = uhd.types.TXAsyncMetadata(), uhd.types.TXMetadataEventCode
            while self.tx.recv_async_msg(event, 0.2):
                if event.event_code != codes.burst_ack:
                    faults.append(f"transmitter: {event.event_code}")
        if faults:
            raise StreamFault("; ".join(sorted(set(faults))))

    def play(self, x: np.ndarray, frames: int) -> np.ndarray:
        """Records ``frames`` periods of ``x`` while it is played."""
        with self._playing(x):
            got = self.listen(frames * x.size)
        return got

    def hold(self, x: np.ndarray, wait):
        """Plays ``x`` until ``wait()`` returns, and returns its result. A gap in the transmission
        would spoil the reading of the meter, so it raises like a lost sample."""
        with self._playing(x):
            got = wait()
        return got

    def close(self) -> None:
        self.usrp.set_tx_gain(0.0, 0)
        self.tx = self.rx = None


# ----------------------------------------------------------------------------- the run
def ramp(start: float, stop: float) -> list[float]:
    """Gains on the way: down at once, up in steps of at most 5 dB (rule 15)."""
    if stop <= start:
        return [stop]
    n = math.ceil((stop - start) / GAIN_STEP_DB - 1e-9)
    return [start + (stop - start) * (k + 1) / n for k in range(n)]


def _steady(radio, call):
    """Repeats a capture that lost samples; nothing is stored from the lost ones."""
    for k in range(TRIES):
        try:
            return call()
        except StreamFault as err:
            print(f"  samples lost, try {k + 1} of {TRIES}: {err}")
            last = err
    raise Refused(f"samples were lost {TRIES} times: {last}")


def seen(capture: np.ndarray) -> dict:
    """Peak and overload of a capture; an all-zero one counts as very weak."""
    return bench.check_overload(np.asarray(capture, dtype=complex))


def go_to(radio, gain: float, now: float, rx_gain: float, x: np.ndarray) -> None:
    """Raises the transmit gain step by step and stops before the receiver overloads.

    The peak is expected to rise by the whole step, also if it has not done so before: the script sees the
    peak alone and cannot tell a saturated amplifier from a receiver whose own input stage gives
    way, and the second is what it has to stop (plan, Section 9)."""
    path = ramp(now, gain)
    for i, g in enumerate(path):
        radio.set_gains(g, rx_gain)
        if len(path) == 1 and g <= now:
            return
        peak = seen(_steady(radio, lambda: radio.play(x, 1)))["peak_dbfs"]
        rise = path[i + 1] - g if i + 1 < len(path) else 0.0
        if peak + rise > steps.PEAK_DBFS[1]:
            radio.set_gains(0.0, rx_gain)
            least = max(1, math.ceil(peak + rise - steps.PEAK_DBFS[1]))
            step = f", next step {rise:.2f} dB" if rise else ""
            raise Refused(
                f"receiver peak {peak:+.1f} dB full scale at transmit gain {g:g} dB{step}: "
                f"lower the receive gain by at least {least} dB"
            )


def file_name(e: dict, k: int) -> str:
    name = f"{e['family']}_s{e['record']:02d}_seviye{e['level_dbfs']:g}_tx{e['tx_gain_db']:g}"
    return name + f"_rx{e['rx_gain_db']:g}" + (f"_t{k:02d}" if e["repeat"] > 1 else "")


def store(folder: Path, name: str, arrays: dict, meta: dict) -> None:
    for suffix in (".npz", ".json"):
        if (folder / (name + suffix)).exists():
            raise Refused(f"{name}{suffix} exists already; nothing is replaced")
    with open(folder / (name + ".npz"), "xb") as f:
        np.savez_compressed(f, **arrays)
    with open(folder / (name + ".json"), "x", encoding="utf-8") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)


def ask_operator(text: str) -> None:
    if input(text + "\n  [evet/hayır] ").strip().lower() != "evet":
        raise Refused("stopped by the operator")


def utc() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def play_sweep(radio, sweep: list[dict]) -> list[tuple[str, dict, dict]]:
    """Name, arrays and settings of every capture of one sweep, between two noise captures.

    Nothing is written here: the files hold both noise captures, and the second comes last."""
    n = NOISE_FRAMES * frame_of(sweep[0]).buffer.size
    times = [utc()]
    noise = _steady(radio, lambda: radio.listen(n))
    done = []
    for e in sweep:
        fr = frame_of(e)
        x = fr.buffer
        for k in range(e["repeat"]):
            got = _steady(radio, lambda x=x, e=e: radio.play(x, e["frames"]))
            bench.align(got, x)  # refuses lost samples and drifting clocks
            tool.check_samples(got, noise, fr)
            level = seen(got)
            if level["clipped_fraction"] > 0.0:
                raise Refused("the receiver is overloaded: lower the receive gain")
            arrays = {
                "capture": got,
                "noise": noise,
                "buffer": x,
                "full_scale": 1.0,
                "simulated": radio.simulated,
            }
            arrays |= {key: e[key] for key in ("family", "record", "seed")}
            arrays |= {key: e[key] for key in ("level_dbfs", "tx_gain_db")}
            meta = {
                "time_utc": utc(),
                "radio": radio.name,
                "simulated": radio.simulated,
                "peak_dbfs": round(level["peak_dbfs"], 2),
                "entry": e,
                "repetition": k,
            }
            done.append((file_name(e, k), arrays, meta))
            print(f"  {file_name(e, k)}  peak {level['peak_dbfs']:+.1f} dB full scale")
    times.append(utc())
    end = _steady(radio, lambda: radio.listen(n))
    tool.check_samples(None, end, fr)  # refuses a capture with the transmitter still on
    both = {"noise_times_utc": times}
    return [(name, arrays | {"noise_end": end}, meta | both) for name, arrays, meta in done]


def session(setup: dict, plan: list[dict], folder: Path, open_radio, ask=ask_operator) -> int:
    """Checks everything, tunes once, then plays the plan in order of rising transmit gain."""
    checked_setup(setup)
    checked_plan(plan)
    refuse_unsafe(setup, plan)
    plan = sorted(plan, key=lambda e: e["tx_gain_db"])
    names = [file_name(e, k) for e in plan for k in range(e["repeat"])]
    if len(set(names)) != len(names):
        raise Refused("two entries of the plan would get the same file name")
    there = [n for n in names if (folder / (n + ".npz")).exists()]
    if there:
        raise Refused(f"{len(there)} of the files exist already, e.g. {there[0]}.npz")
    folder.mkdir(parents=True, exist_ok=True)

    amp = setup["amplifier"]
    if amp is not None:
        ask(
            "Verici kapısı yükselteçten söküldü ve 50 ohm ile kapatıldı mı? "
            "Radyo şimdi açılıp ayarlanacak (kural 11)."
        )
    radio = open_radio()
    count = 0
    try:
        radio.tune(setup["freq_hz"], setup["rate_hz"])
        radio.set_gains(TX_GAIN_RANGE[0], plan[0]["rx_gain_db"])
        ask(_connect_text(setup))
        now, setting = TX_GAIN_RANGE[0], None
        for sweep in sweeps_of(plan):
            tx, rx, x = sweep[0]["tx_gain_db"], sweep[0]["rx_gain_db"], frame_of(sweep[0]).buffer
            if (tx, rx, x.size) != setting:
                go_to(radio, tx, now, rx, x)
                now, setting = tx, (tx, rx, x.size)
            try:
                done = play_sweep(radio, sweep)
            except ValueError:
                print(f"  {sweep[0]['family']}, record {sweep[0]['record']}: sweep not stored")
                raise
            for name, arrays, meta in done:
                store(folder, name, arrays, meta | {"setup": setup})
            count += len(done)
    finally:
        radio.close()
    return count


def tone(n: int = 4096, cycles: int = 256) -> np.ndarray:
    """A full-scale tone a sixteenth of the sampling rate away from the carrier."""
    return np.exp(2j * np.pi * cycles * np.arange(n) / n)


def ask_reading(gain: float) -> float:
    return float(input(f"  Kazanç {gain:g} dB. Güç ölçer ne gösteriyor [dBm]? ").replace(",", "."))


def port_power(setup: dict, gains, open_radio, relative=False, rx_gain=0.0, ask=None, read=None):
    """The table ``port_power`` of the setup file; see the head of this file."""
    ask, read = ask or ask_operator, read or ask_reading
    checked_setup(setup)
    gains, isolation = sorted(float(g) for g in gains), setup["isolation_db"]
    if setup["amplifier"] is not None:
        raise Refused("the power of the port is measured without the amplifier")
    if not gains or gains[0] < TX_GAIN_RANGE[0] or gains[-1] > TX_GAIN_RANGE[1]:
        raise Refused(f"gains must lie in {TX_GAIN_RANGE[0]:g}..{TX_GAIN_RANGE[1]:g} dB")
    if np.any(np.diff([TX_GAIN_RANGE[0], *gains]) > GAIN_STEP_DB + 1e-9):
        raise Refused("rule 15: start at 0 to 5 dB and rise in steps of at most 5 dB")
    if setup["attenuation_db"] < STEP1_ATTENUATION_DB:
        raise Refused(f"rule 3: at least {STEP1_ATTENUATION_DB:g} dB")
    if relative:
        if isolation is None or isolation < SWEEP_ISOLATION_DB:
            raise Refused("rule 9: the sweep without a meter needs 45 dB of isolation")
        if setup["path"] != "cable" or gains[-1] < TX_GAIN_RANGE[1]:
            raise Refused(f"the sweep needs the cable path and must reach {TX_GAIN_RANGE[1]:g} dB")
        ask(_connect_text(setup))
        limit = levels.B210_PORT_MAX_DBM
    else:
        ask(
            f"Verici kapısı {setup['attenuation_db']:g} dB üzerinden güç ölçere bağlı, alıcı kapısı 50 ohm ile "
            "kapalı mı?"
        )
        limit = UNKNOWN_ISOLATION_PORT_DBM if isolation is None else isolation + RX_TARGET_DBM
    x, rows = tone(), []
    radio = open_radio()
    try:
        radio.tune(setup["freq_hz"], setup["rate_hz"])
        for g in gains:
            # the meter allows a step only if the power may rise 1 dB more than the gain
            if not relative and rows and rows[-1][1] + (g - rows[-1][0]) + 1.0 > limit:
                print(f"  stopped before {g:g} dB: the port could pass {limit:+.1f} dBm (rule 15)")
                break
            radio.set_gains(g, rx_gain)
            if relative:
                got = _steady(radio, lambda: radio.play(x, 8))
                if seen(got)["peak_dbfs"] > steps.PEAK_DBFS[1]:
                    raise Refused("the receiver is near full scale: lower the receive gain")
                found = abs(np.mean(got * np.tile(x.conj(), 8)))
                if found == 0.0:  # below one step of the converter; the next gain stands for it
                    continue
                level = 20.0 * math.log10(found)
            else:
                level = _steady(radio, lambda g=g: radio.hold(x, lambda: read(g)))
                level += setup["attenuation_db"]
                if not math.isfinite(level):
                    raise Refused("the reading is not a number")
            rows.append([g, level])
            if not relative and level > limit:
                print(f"  {level:+.1f} dBm is above {limit:+.1f} dBm: stopped, point not stored")
                rows.pop()
                break
    finally:
        radio.close()
    if relative:
        top = max(v for _, v in rows)
        # weak readings are coarse; the next higher gain, which reads more, stands for them
        rows = [r for r in rows if r[1] >= top - READING_RANGE_DB]
        rows = [[g, v - top + levels.B210_PORT_MAX_DBM] for g, v in rows]
    if not rows:
        raise Refused("no point was measured")
    rows = [[g, round(v, 2)] for g, v in rows]
    return {"freq_hz": setup["freq_hz"], "rate_hz": setup["rate_hz"], "table": rows}


def _connect_text(setup: dict) -> str:
    fitted = f"{setup['attenuation_db']:g} dB"
    if setup["path"] == "terminated":
        return "Verici ve alıcı kapılarının ikisi de 50 ohm ile kapalı mı?"
    if setup["amplifier"] is None:
        return f"Verici ile alıcı arasında yalnızca {fitted} zayıflatma mı var, yükselteç yok mu?"
    a = setup["amplifier"]
    return (
        f"Sırayla: (1) yükselteç çıkışı ile alıcı arasında {fitted}, (2) girişte {a['pad_db']:g} dB ön "
        f"zayıflatıcı, yükselteç {a['model']}, (3) akım sınırı ayarlı, sonra {a['supply_v']:g} V verildi. "
        "Hepsi tamam mı? Kazanç en düşükten başlayacak."
    )


TEMPLATE = {
    "freq_hz": 450e6,
    "rate_hz": 20e6,
    "path": "cable",
    "attenuation_db": None,
    "isolation_db": None,
    "port_power": None,
    "amplifier": None,
}


def write_json(path: Path, content) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8") as f:
        json.dump(content, f, indent=1, ensure_ascii=False)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("template", help="write an empty setup file")
    p.add_argument("--out", type=Path, required=True)
    p = sub.add_parser("plan", help="write a list of captures")
    p.add_argument("kind", choices=("table", "leakage", "repeat", "curve"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--tx-gains", type=float, nargs="+", required=True)
    p.add_argument("--rx-gain", type=float, required=True)
    p.add_argument("--levels", type=float, nargs="+", default=(), help="dB full scale, mean")
    p.add_argument("--frames", type=int, default=5)
    p = sub.add_parser("tone", help="power of the transmit port against the gain")
    p.add_argument("--setup", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--gains", type=float, nargs="+", required=True)
    p.add_argument("--relative", action="store_true", help="receiver instead of a power meter")
    p.add_argument("--rx-gain", type=float, default=0.0)
    for name in ("check", "run"):
        p = sub.add_parser(name)
        p.add_argument("--setup", type=Path, required=True)
        p.add_argument("--plan", type=Path, required=True)
        if name == "run":
            p.add_argument("--out", type=Path, required=True)
            p.add_argument("--simulate", action="store_true", help="no radio; files say so")
    args = parser.parse_args(argv)
    try:
        if args.command == "template":
            write_json(args.out, TEMPLATE)
        elif args.command == "plan":
            plan = make_plan(args.kind, args.tx_gains, args.rx_gain, args.levels, args.frames)
            write_json(args.out, checked_plan(plan))
            print(f"{len(plan)} entries")
        elif args.command == "tone":
            if args.out.exists():
                raise Refused(f"{args.out} exists already")
            setup = read_setup(args.setup)
            got = port_power(setup, args.gains, B210, args.relative, args.rx_gain)
            write_json(args.out, got)
            print(f"{len(got['table'])} points; highest gain {got['table'][-1][0]:g} dB")
        else:
            setup = read_setup(args.setup)
            plan = checked_plan(json.loads(args.plan.read_text(encoding="utf-8")))
            if args.command == "check":
                refuse_unsafe(setup, plan)
                print("no rule is broken by the numbers in the setup file")
            else:
                n = session(setup, plan, args.out, Simulated if args.simulate else B210)
                print(f"{n} captures stored in {args.out}")
    except (ValueError, OSError) as err:
        print(f"stopped: {err}")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
