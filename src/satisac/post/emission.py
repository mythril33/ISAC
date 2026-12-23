"""How the emission readings of a stored design are judged.

The drive caps make long single-element test signals meet the leakage ratio and the emission mask:
the constant-envelope signal for D4, the Gaussian one for the other designs. A design is read on its
own reported block, which is short, so that its reading scatters around that of its test signal. A
reading at or above the rule is met. One short of the rule is stated with its shortfall and with
the output power that removing it would cost, estimated on the test signal at its cap. If that
cost is below ``TIE_DB``, the smallest difference by which two designs are told apart, it cannot
change an order and the design stays ranked. A reading that is missing or not a number under
an active rule counts as not measured, and the design is not ranked.

The error-vector magnitude is a rule on the design itself and not on the test signals, so that a
value above it has no such cost: the design is not ranked.
"""

import functools
import math
from dataclasses import dataclass

import numpy as np

from .. import pa, study, symbols, waveform

# Smaller differences of a detection ratio are never ranked: about 1.5 standard deviations of the
# difference of two values limited by the direct path, each with 0.23 dB of scatter from one
# 2048-symbol block to the next
TIE_DB = 0.5
SPECTRAL = {"aclr": "leakage ratio", "mask": "emission mask"}  # rules that cap the drive
BAND_SEEDS = tuple(range(32))  # of the test signals behind :func:`band`
SPS, SPAN, ROLLOFF = 8, 12, 0.25  # those of the stored records


def family(design: str) -> str:
    """Test signal of a design: ``"ce"`` for D4, ``"gaussian"`` for the others."""
    return "ce" if design.split("@")[0] == "D4" else "gaussian"


def _number(x) -> bool:
    return x is not None and math.isfinite(x)


@dataclass(frozen=True)
class Signal:
    """Test signal at its drive cap: amplifier, rules of the case, family and drive (dB).

    ``drive_db`` is the stored one of the case; None: the largest drive that meets the rules.
    """

    amp: object
    rules: waveform.EmissionLimit
    kind: str
    drive_db: float | None = None

    @property
    def cap_db(self) -> float:
        if self.drive_db is not None:
            return self.drive_db
        return _cap_db(self.amp, study.drive_rules(self.rules), self.kind)


@functools.cache
def _cap_db(amp, rules, kind) -> float:
    return float(10.0 * np.log10(waveform.compliant_drive(amp, rules, kind)))


@functools.cache
def _seen(amp, rules, kind: str, drive_db: float) -> dict:
    """Margins (dB) and output power (dB) of the long test signal at one drive."""
    drive = 10.0 ** (drive_db / 10.0)
    out = waveform.stream_margins(amp, drive, rules, kind)
    n = waveform.MASK_TEST_SYMBOLS if rules.mask_delta_db is not None else 16384  # as the margins
    power = waveform.shaped_output_power(amp, drive, kind, n_symbols=n)
    return out | {"power_db": 10.0 * math.log10(power)}


# steps by which the drive is lowered below the cap (dB); between two steps the margin is a line
_STEPS_DB = (*np.arange(0.1, 2.0, 0.1).round(6), *np.arange(2.0, 30.1, 0.5))


def cost_db(signal: Signal, rule: str, shortfall_db: float) -> float:
    """Output power (dB) the test signal gives up to gain ``shortfall_db`` of margin to ``rule``.

    The drive is lowered from the cap until the margin of the signal to this rule has grown by the
    shortfall. Infinite if 30 dB less drive do not suffice.
    """
    if shortfall_db <= 0.0:
        return 0.0
    rules, cap = study.drive_rules(signal.rules), signal.cap_db
    start = last = _seen(signal.amp, rules, signal.kind, cap)
    for step in _STEPS_DB:
        now = _seen(signal.amp, rules, signal.kind, cap - float(step))
        if now[rule] - start[rule] >= shortfall_db:
            part = (shortfall_db - last[rule] + start[rule]) / (now[rule] - last[rule])
            power = last["power_db"] + part * (now["power_db"] - last["power_db"])
            return float(start["power_db"] - power)
        last = now
    return math.inf


def read(shaped: dict, rules, evm: float | None = None, evm_tol_db: float = 0.0) -> dict:
    """Which emission rules the readings of a stored design meet.

    ``shaped`` is the pulse-shaped record, ``rules`` the :class:`satisac.waveform.EmissionLimit` of
    the case (None: no rules), ``evm`` the error-vector magnitude the design is held to its rule by
    and ``evm_tol_db`` what is allowed for its scatter (dB of error power).

    Returns ``short``: the shortfall (dB) for each of the two spectral rules the reading misses;
    ``evm_above``; ``not_measured``: the active rules without a value; ``met``: none of these.
    """
    short, not_measured, evm_above, values = {}, [], False, {}
    if rules is not None:
        if rules.aclr_min_db is not None:
            values["aclr"] = (shaped.get("aclr_db"), rules.aclr_min_db)
        if rules.mask_delta_db is not None:
            values["mask"] = (shaped.get("mask_margin_db"), 0.0)
        for rule, (value, limit) in values.items():
            if not _number(value):
                not_measured.append(rule)
            elif value < limit:
                short[rule] = float(limit - value)
        if rules.evm_max is not None:
            if not _number(evm):
                not_measured.append("evm")
            else:
                evm_above = 20.0 * math.log10(max(evm, 1e-300) / rules.evm_max) > evm_tol_db
    met = not (short or evm_above or not_measured)
    return {"short": short, "evm_above": evm_above, "not_measured": not_measured, "met": met}


def judge(
    shaped: dict,
    signal: Signal | None,
    evm: float | None = None,
    evm_tol_db: float = 0.0,
    tie_db: float = TIE_DB,
) -> dict:
    """The result of :func:`read` with the cost of the shortfalls, and whether the design is ranked.

    ``signal`` is the test signal of the design with the rules of the case (None: no rules). Added
    are ``cost_db``, the output power (dB) that removing the shortfalls would cost, the larger one
    of two (0 without a shortfall), and ``ranked``: every rule is measured, the error-vector
    magnitude is not above its rule, and the cost is below ``tie_db``.
    """
    out = read(shaped, None if signal is None else signal.rules, evm, evm_tol_db)
    cost = max((cost_db(signal, *item) for item in out["short"].items()), default=0.0)
    ranked = not (out["evm_above"] or out["not_measured"]) and cost < tie_db
    return out | {"cost_db": cost, "ranked": ranked}


def cost_text(cost: float | None) -> str:
    """A cost in words; None and infinity: not reached on the test signal."""
    if not _number(cost):
        return "not removable by 30 dB less drive"
    return (
        f"{cost:.2f} dB of output power" if cost >= 0.005 else "less than 0.01 dB of output power"
    )


def short_text(judgement: dict) -> str:
    """The shortfalls of a result of :func:`judge` in words, with what removing them would cost."""
    parts = [f"{SPECTRAL[r]} {_shortfall(v)} short" for r, v in judgement["short"].items()]
    if not parts:
        return ""
    return " and ".join(parts) + f" (removing it: {cost_text(judgement['cost_db'])})"


def _shortfall(v: float) -> str:
    return f"{v:.2f} dB" if v >= 0.005 else "less than 0.01 dB"


@functools.cache
def band(signal: Signal, block: tuple[int, int, int], seeds: tuple = BAND_SEEDS) -> dict:
    """Readings of the test signal at the cap in blocks of the size of a stored record.

    ``block``: elements, blocks and symbols per block. Every element carries symbols of its own; the
    blocks follow each other in one waveform, as those of a stored D4 do. For each spectral rule:
    the margin to it (dB), lowest, median and highest over ``seeds``.
    """
    rows, blocks, n = block
    rules, taps = study.drive_rules(signal.rules), waveform.rrc_taps(SPS, SPAN, ROLLOFF)
    amplitude, seen = 10.0 ** (signal.cap_db / 20.0), []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        if signal.kind == "ce":
            s = np.exp(2j * np.pi * rng.random((rows, blocks * n)))
        else:
            s = symbols.draw(signal.kind, (rows, blocks * n), rng)
        wave = pa.amplify(signal.amp, amplitude * waveform.shape(s, SPS, taps))
        seen.append(waveform.spectral_margins(wave, SPS, ROLLOFF, rules))
    return {
        rule: [float(f([m[rule] for m in seen])) for f in (np.min, np.median, np.max)]
        for rule in seen[0]
    }
