"""Level plan of the bench measurement from the data-sheet numbers of an amplifier.

Arithmetic only (no radio, no simulation). Given the gain and the output 1 dB compression point
of the amplifier under test, it says how much power the radio must deliver, how much attenuation
protects the receiver and which margins are left. See ``docs/c3/EXPERIMENT_PLAN.md``, 4.4.

    uv run python scripts/c3_bench_levels.py --gain 24 --p1db 5
    uv run python scripts/c3_bench_levels.py --gain 41 --p1db 17 --pad 10 --max-input 13 --name "example"

Assumptions, all adjustable: the amplitude curve is a Rapp law with smoothness ``--rapp-s``
(only used to turn the 1 dB compression point into a saturation level; s = 2 puts saturation
2.2 dB above it); the characterisation probe is driven 1 dB beyond saturation on average and has
peaks 10.8 dB above its mean; the saturation drive sits 16 dB below the full scale of the
transmit converter; the peak at the receiver port is kept at or below -25 dBm; the transmitted
signal that reaches the receiver port without passing the amplifier (through the radio itself)
must stay 30 dB below the wanted signal (the condition of Step 1 of the plan), which fixes
the isolation the set-up needs.
"""

import argparse
import math
from dataclasses import dataclass


def compression_below_saturation_db(rapp_s: float, drop_db: float = 1.0) -> float:
    """Input back-off of the ``drop_db`` compression point of a Rapp law from its saturation drive."""
    u = (10.0 ** (rapp_s * drop_db / 10.0) - 1.0) ** (1.0 / (2.0 * rapp_s))
    return -20.0 * math.log10(u)


@dataclass(frozen=True)
class LevelPlan:
    sat_in_dbm: float  # input power at which the small-signal line reaches the saturation output
    sat_out_dbm: float  # saturation output power
    probe_mean_in_dbm: float  # mean drive of the characterisation probe at the amplifier input
    probe_peak_in_dbm: float  # its peaks
    radio_peak_out_dbm: float  # what the radio must deliver at its port for those peaks
    radio_full_scale_dbm: float  # port power of a full-scale tone with the planned digital levels
    attenuation_db: float  # between amplifier output and receiver port
    rx_peak_dbm: float  # peak at the receiver port with that attenuation
    first_attenuator_w: float  # average power the first attenuator must take (twice saturation)
    isolation_needed_db: float  # transmit port to receive port, for the leak margin asked for
    warnings: tuple


def level_plan(
    gain_db: float,
    p1db_out_dbm: float,
    pad_db: float = 10.0,
    rapp_s: float = 2.0,
    papr_db: float = 10.8,
    overdrive_db: float = 1.0,
    headroom_dbfs: float = 16.0,
    rx_peak_target_dbm: float = -25.0,
    rx_damage_dbm: float = -15.0,
    radio_max_out_dbm: float = 10.0,
    amp_max_input_dbm: float | None = None,
    leak_margin_db: float = 30.0,
    radio_worst_out_dbm: float | None = None,
) -> LevelPlan:
    # radio_max_out_dbm: what the radio delivers with usable quality (distortion warning);
    # radio_worst_out_dbm: the most it can put out at all, by a wrong setting (damage warning)
    worst = radio_max_out_dbm if radio_worst_out_dbm is None else radio_worst_out_dbm
    back = compression_below_saturation_db(rapp_s)
    p1db_in = p1db_out_dbm - gain_db + 1.0
    sat_in = p1db_in + back
    sat_out = sat_in + gain_db
    mean_in = sat_in + overdrive_db
    peak_in = mean_in + papr_db
    radio_peak = peak_in + pad_db
    full_scale = sat_in + pad_db + headroom_dbfs
    # steps of 10 dB, as fixed attenuators come; half a dB over the target is accepted
    attenuation = 10.0 * math.ceil((sat_out - rx_peak_target_dbm - 0.5) / 10.0)
    rx_peak = sat_out - attenuation
    warnings = []
    if radio_peak > radio_max_out_dbm - 10.0:
        warnings.append(
            f"radio must deliver peaks of {radio_peak:+.1f} dBm: less than 10 dB below its maximum "
            f"output ({radio_max_out_dbm:+.0f} dBm), expect distortion of its own"
        )
    if radio_peak > radio_max_out_dbm:
        warnings.append("radio cannot deliver the peaks at all: lower the pad or add a driver")
    if amp_max_input_dbm is not None and peak_in > amp_max_input_dbm - 3.0:
        warnings.append(
            f"peak drive {peak_in:+.1f} dBm is within 3 dB of the amplifier's maximum input "
            f"({amp_max_input_dbm:+.0f} dBm)"
        )
    if amp_max_input_dbm is not None and worst - pad_db > amp_max_input_dbm:
        warnings.append(
            f"a wrong gain setting could put {worst - pad_db:+.1f} dBm into the amplifier, above "
            f"its maximum input ({amp_max_input_dbm:+.0f} dBm): use a larger pad or cap the gain"
        )
    if rx_peak > rx_damage_dbm - 6.0:
        warnings.append("less than 6 dB between the peak at the receiver and its damage level")
    return LevelPlan(
        sat_in,
        sat_out,
        mean_in,
        peak_in,
        radio_peak,
        full_scale,
        attenuation,
        rx_peak,
        2.0 * 10.0 ** ((sat_out - 30.0) / 10.0),
        # small signal: wanted = radio - pad + gain - attenuation, leak = radio - isolation
        leak_margin_db + pad_db + attenuation - gain_db,
        tuple(warnings),
    )


def describe(name: str, plan: LevelPlan) -> str:
    rows = [
        ("saturation output", f"{plan.sat_out_dbm:+.1f} dBm"),
        ("input for saturation", f"{plan.sat_in_dbm:+.1f} dBm"),
        (
            "probe at the amplifier input, mean / peak",
            f"{plan.probe_mean_in_dbm:+.1f} / {plan.probe_peak_in_dbm:+.1f} dBm",
        ),
        ("radio port, peak", f"{plan.radio_peak_out_dbm:+.1f} dBm"),
        ("radio port, full-scale tone", f"{plan.radio_full_scale_dbm:+.1f} dBm"),
        ("attenuation after the amplifier", f"{plan.attenuation_db:.0f} dB"),
        ("peak at the receiver port", f"{plan.rx_peak_dbm:+.1f} dBm"),
        (
            "first attenuator, average power rating",
            f"at least {plan.first_attenuator_w * 1e3:.0f} mW",
        ),
        (
            "isolation needed, transmit port to receive port",
            f"{plan.isolation_needed_db:.0f} dB",
        ),
    ]
    width = max(len(k) for k, _ in rows)
    lines = [name] + [f"  {k:<{width}}  {v}" for k, v in rows]
    lines += [f"  WARNING: {w}" for w in plan.warnings] or ["  no warnings"]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--gain", type=float, required=True, help="small-signal gain [dB]")
    parser.add_argument("--p1db", type=float, required=True, help="output 1 dB compression [dBm]")
    parser.add_argument("--pad", type=float, default=10.0, help="pad before the amplifier [dB]")
    parser.add_argument("--rapp-s", type=float, default=2.0)
    parser.add_argument("--max-input", type=float, default=None, help="amplifier, no damage [dBm]")
    parser.add_argument("--radio-max", type=float, default=10.0, help="radio maximum output [dBm]")
    parser.add_argument(
        "--radio-worst", type=float, default=None, help="most the radio can put out at all [dBm]"
    )
    parser.add_argument("--name", default="amplifier")
    args = parser.parse_args()
    plan = level_plan(
        args.gain,
        args.p1db,
        pad_db=args.pad,
        rapp_s=args.rapp_s,
        radio_max_out_dbm=args.radio_max,
        amp_max_input_dbm=args.max_input,
        radio_worst_out_dbm=args.radio_worst,
    )
    print(describe(args.name, plan))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
