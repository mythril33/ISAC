"""All designs at one operating point, as plain numbers that can be stored as JSON.

Sensing gains are reported as a fraction of ``N**2`` (the illumination of one coherent beam
with every element at saturation); powers are in units of the per-element saturation power.
Every amplifier-limited record carries two evaluations: the symbol-rate one the designs are
made with, and ``"shaped"``, the same transmit signal after root-raised-cosine shaping at
eight samples per symbol (matched-filter SINDR, in-band illumination, leakage ratio). Its key
``"sensing"`` holds the record of :func:`satisac.detect.sensing_record`: what a sensing receiver
can explain of the waveform, per sensing direction; powers there are not divided by ``N**2``.

*Calibration.* The designs D2, D3 and D4 of :func:`point` meet the SINDR target, and the
error-vector magnitude if the rules of the drive limits hold one, as measured after pulse shaping.
They know symbol-rate values only. For D2 and D3 these read worse, because part of the distortion
falls outside the matched filter; for D4 they read better, because its envelope is constant at
the symbol instants only. The SINDR a design aims at and its limit on the symbol-rate error-vector
magnitude are therefore calibrated for every operating point (:class:`_Calibration`); the record
holds the calibration under ``"calibration"`` and, with the rule, ``"evm"``.
"""

import time
from dataclasses import dataclass, replace
from functools import partial

import numpy as np
from scipy.optimize import nnls

from . import pa, symbols, waveform
from .designs.backoff import backoff_grid, best_backoff, compensate_drive, pick
from .designs.certificate import dual_bound
from .designs.constant_envelope import drive_for_amplitude, saturated_amplitude, solve_blocks
from .designs.firstorder import solve_first_order
from .evaluate import Evaluation, evaluate
from .scenario import Scenario

DEFAULT_MARGIN_GRID_DB = (0.0, 1.0, 2.0, 4.0, 6.0, 9.0)
SINDR_SLACK = 2e-3  # relative shortfall of an achieved SINDR that still counts as meeting a target
D3_AIM_SHARE = 0.75  # share of that tolerance the amplifier-aware design aims to use
ACLR_MIN_DB = 24.0  # reference leakage limit (see docs/c3/PARAMETERS.md)
EVM_SLACK = 1e-3  # relative excess over a design limit on the error-vector magnitude D3 may have
EVM_STREAM = 20261223  # second entry of the seed of the calibration block of D2 and D3
EVM_BLOCK = 8  # length of that block in units of the block of the report
EVM_REASON = "error-vector magnitude rule"  # of a record without an admissible design
SINDR_REASON = "SINDR target after pulse shaping"  # the same, if the target is out of reach

# Calibration on the pulse-shaped values (:class:`_Calibration`), the same for D2, D3 and D4
SINDR_WINDOW_DB = 0.1  # a measured SINDR this far above the target ends the calibration
SINDR_AIM_DB = 0.04  # measured SINDR aimed at, above the target
EVM_CLOSE = 0.03  # a measured error-vector magnitude this close (relative) below the rule ends it
EVM_AIM = 0.985  # share of the rule aimed at
CAL_DESIGNS = 10  # largest number of designs (for D4: per amplitude)
CAL_PROBES = 2  # further designs that may be made to find the reason of a failure
CAL_POLISH = 3  # designs made at most after the first admissible one
AMPLITUDE_FACTORS = (1.0, 0.9, 0.8)  # output amplitudes of D4, relative to that of the drive cap
AMPLITUDE_HALVINGS = 2  # halvings of the range between an admissible amplitude and the one above
HALVING_DESIGNS = 4  # largest number of designs at each amplitude of these


def _db(x) -> float:
    return float(10.0 * np.log10(x))


@dataclass(frozen=True)
class DriveLimits:
    """How hard the amplifiers may be driven.

    ``p_gauss`` caps the mean drive power of an element carrying a Gaussian signal (designs D2
    and D3); ``a_out`` is the output amplitude of the constant-envelope design D4, defined at
    symbol rate: the amplitude an envelope that stays constant has at the compliant drive.
    ``p_out_max`` is the largest mean output power per element that D2, D3 or D4 can have, i.e.
    the larger of the Gaussian output power at its cap and ``a_out**2``. It is the per-element
    limit of the bound D1c. It is not the largest output power the leakage limit permits to
    every signal: a clipped and filtered signal can radiate more within the same limit, and only
    D1 bounds such signals.

    ``p_out_gauss_shaped`` and ``p_out_ce_shaped`` are what a measurement at the compliant drives
    would show: the mean output power of the pulse-shaped Gaussian and constant-envelope test
    signals from which the drives were found. The shaped constant-envelope signal fluctuates and
    radiates less than ``a_out**2``. The designs and bounds do not use these two values.

    ``emission`` holds all rules of the case. The drives were found from the leakage ratio and
    the mask among them (:func:`drive_rules`), which every element can be held to; ``label``
    names these. ``binding_gauss`` and ``binding_ce`` name the rule that stops each test signal
    ("aclr", "mask", or "drive cap" if none does below the overdrive cap). The error-vector
    magnitude is a rule about the signal a user receives, which the designs shape: it does not
    limit the drives, and :func:`point` enforces it on the designs. ``evm_gauss`` and ``evm_ce``
    are its values (ratios) for the two single-element test signals at their drives, for
    information.
    """

    label: str
    p_gauss: float
    a_out: float
    p_out_max: float
    p_out_gauss_shaped: float | None = None
    p_out_ce_shaped: float | None = None
    emission: waveform.EmissionLimit | None = None
    binding_gauss: str | None = None
    binding_ce: str | None = None
    evm_gauss: float | None = None
    evm_ce: float | None = None


def largest_gaussian_output(amp, p_cap: float) -> float:
    """Largest mean output power of a Gaussian signal over the drive powers up to ``p_cap``.

    For the Rapp model and the soft limiter this is the value at the cap; an amplifier whose
    output falls again at high drive has its largest value below it.
    """
    drives = p_cap * 10.0 ** (-np.arange(0.0, 40.0, 0.1) / 10.0)
    return float(np.max(pa.output_power(amp, drives)))


_DRIVE_LIMITS = {}  # (amplifier, rules, overdrive) -> DriveLimits; the search takes seconds


def drive_rules(limit) -> waveform.EmissionLimit | None:
    """The rules of ``limit`` that cap the drive of an element: all but the error-vector magnitude.

    None if no other rule is set.
    """
    limit = waveform.as_limit(limit)
    return None if limit is None else waveform.as_limit(replace(limit, evm_max=None))


def drive_limits(amp, limit=ACLR_MIN_DB, overdrive: float = 10.0):
    """Drive limits from emission rules, or (``limit=None``) a plain overdrive cap.

    ``limit`` is a leakage ratio in dB or a :class:`satisac.waveform.EmissionLimit` (leakage
    ratio, emission mask, error-vector magnitude; whichever are set). The error-vector magnitude
    is kept in ``emission`` of the result and has no influence on the caps. The amplifier must
    saturate: every power is in units of the saturation power and the bound D1 assumes that no
    element radiates more than that.
    """
    if not np.isfinite(amp.p_sat):
        raise ValueError(
            f"{type(amp).__name__} has no saturation power; the drive limits and the bounds D1, "
            "D1c and D1g need a saturating amplifier"
        )
    emission = waveform.as_limit(limit)
    limit = drive_rules(emission)
    if emission != limit:
        return replace(drive_limits(amp, limit, overdrive), emission=emission)
    key = (amp, limit, float(overdrive))
    if key in _DRIVE_LIMITS:
        return _DRIVE_LIMITS[key]
    hi_db = _db(overdrive)
    found = {}
    for kind in ("gaussian", "ce"):
        if limit is None:
            drive = float(overdrive)
            margins = waveform.stream_margins(amp, drive, None, kind)
        else:
            drive = waveform.compliant_drive(amp, limit, kind, hi_db=hi_db)
            margins = waveform.stream_margins(amp, drive, limit, kind)
        at_cap = drive >= overdrive * (1 - 1e-9)
        n = waveform._stream_length(limit or waveform.EmissionLimit(), None)
        found[kind] = (
            drive,
            waveform.binding_rule(margins, at_cap),
            margins["evm_value"],
            waveform.shaped_output_power(amp, drive, kind, n_symbols=n),
        )
    (p_gauss, bind_g, evm_g, shaped_g), (p_ce, bind_c, evm_c, shaped_c) = (
        found["gaussian"],
        found["ce"],
    )
    label = f"drive <= {hi_db:.0f} dB" if limit is None else limit.label
    a_out = saturated_amplitude(amp, p_ce)
    p_out = largest_gaussian_output(amp, p_gauss)
    out = DriveLimits(
        label,
        float(p_gauss),
        float(a_out),
        float(max(p_out, a_out**2)),
        shaped_g,
        shaped_c,
        limit,
        bind_g,
        bind_c,
        evm_g,
        evm_c,
    )
    _DRIVE_LIMITS[key] = out
    return out


def _shaped(scn: Scenario, x_block, sym, emission=None, streams=None) -> dict:
    wf = waveform.evaluate_block(
        scn, x_block, sym, emission=emission, streams=streams, sensing=True
    )
    return _shaped_record(scn, wf)


def _shaped_record(scn: Scenario, wf) -> dict:
    mask = {} if wf.mask_margin_db is None else {"mask_margin_db": wf.mask_margin_db}
    sensing = {} if wf.sensing is None else {"sensing": wf.sensing}
    return mask | {
        "evm_max": float(wf.evm.max()),
        "min_sindr_db": _db(wf.sindr.min()),
        "min_rate": float(np.log2(1.0 + wf.sindr.min())),
        "gs": wf.sensing_gain / scn.n**2,
        "gs_matched": wf.sensing_gain_matched / scn.n**2,
        "aclr_db": wf.aclr_db,
        "obo_db": _db(1.0 / np.mean(wf.p_out)),
        "dc_load": wf.dc_load,
        "dc_load_rms": wf.dc_load_rms,
        "input_papr_db": wf.input_papr_db,
        "max_element_drive_db": _db(wf.p_in.max()),
        **sensing,
    }


def _normalised_block(n_streams: int, n_symbols: int, rng) -> np.ndarray:
    """Gaussian symbol streams (n_streams, n_symbols) whose sample covariance is the identity.

    The power of a stream over a finite block scatters around one (0.14 dB standard deviation at
    1024 symbols) and the streams are slightly correlated. In a link limited by noise and
    interference this scatter passes directly to the SINDRs, so that the smallest of them reads
    low, and it is removed here by a linear transform of the streams.
    """
    s = symbols.draw("gaussian", (n_streams, n_symbols), rng)
    values, vectors = np.linalg.eigh(s @ s.conj().T / n_symbols)
    return (vectors / np.sqrt(values)) @ (vectors.conj().T @ s)


def linear_cfr(
    scn: Scenario,
    gamma,
    limit,
    dc_caps=(),
    margins_db=(0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0),
    clip_grid_db=(-12.0, -9.0, -6.0, -3.0, -1.5, 0.0, 1.0, 2.0, 3.0, 4.0, 6.0),
    drive_range_db=(-12.0, 10.0),
    p_design: float | None = None,
    n_symbols: int = 1024,
    seed: int = 0,
    refine_top: int = 4,
    margin_refine: int = 4,
    max_candidates: int = 10,
) -> dict:
    """Waveform-level baseline "D2c": linear precoding, clipping and filtering, then the amplifiers.

    A point is a precoder shape, a clipping level (none, or ``clip_grid_db`` relative to the
    root-mean-square amplitude of each element) and a mean drive over the array. Its pulse-shaped
    waveform is clipped and filtered, amplified and measured. It is admissible if every
    matched-filter SINDR reaches ``gamma``, the measured waveform meets every rule of ``limit``
    (None, a leakage ratio in dB, or an :class:`satisac.waveform.EmissionLimit` with leakage
    ratio, emission mask and error-vector magnitude), no element is driven above the upper end
    of ``drive_range_db`` (10 dB, the overdrive cap of the other designs) and the DC load is
    within the cap. The mask margin of a block of ``n_symbols`` symbols reads low by its
    sampling scatter (:func:`satisac.waveform.mask_margin_db`), so that a point near the mask
    is found a little below it. Returns
    one record per operating region, keyed ``"D2c"`` (no DC cap) and ``"D2c@dc0.60"``; the
    largest in-band illumination wins.

    *Shapes.* A shape is the ideal per-element design at the element output power ``p`` for
    targets a margin above ``gamma``; the level of the design is replaced by the drive. Only
    ``p`` times the margin matters when noise dominates: a shape designed at ``p`` and used at
    ``q`` acts like one with ``10 log10(q / p)`` dB more margin. ``p`` is therefore the output
    power at which the shape will be used, i.e. that of a few test streams at the largest drive
    the region and the clipping level permit, rounded up to a whole decibel (so that few designs
    are needed; the rounding takes up less than 1 dB of the margin). ``p_design`` replaces it by
    a fixed value.

    *Blocks.* The Gaussian symbols of a block are normalised to unit sample power and zero sample
    correlation (:func:`_normalised_block`). With plain random symbols the acceptance on two
    blocks of 1024 symbols asks for 0.1 to 0.2 dB more SINDR than the target, which costs up to
    0.6 dB of illumination near the largest reachable target, where the designs accepted at
    symbol rate (D2, D3) carry no such reserve. On normalised blocks the loss against a point
    that meets the target exactly is below 0.1 dB there.

    *Search*, on one block of ``n_symbols`` symbols per stream, for every region:

    1. For a shape and a clipping level the largest permitted drive is found from the leakage
       ratio, the DC load and the drive cap. Illumination grows with the drive, so this drive is
       the best one if the SINDR target holds there; otherwise the drive is lowered for as long
       as that raises the SINDR, and the largest drive that meets the target is taken.
    2. For every clipping level the margin with the largest illumination is found by moving
       along ``margins_db``. A larger margin costs illumination, so a margin that meets the
       target at the largest permitted drive ends the search upwards.
    3. The ``refine_top`` clipping levels with the largest admissible illumination are refined:
       the margin intervals next to the best value are halved ``margin_refine`` times. A few
       points with more reserve (lower drive, larger margin) are measured as well.

    *Validation rule.* All admissible points of the search block are ranked by their in-band
    illumination, and the ranking is walked down until a point is also admissible on a second,
    independent block; at most ``max_candidates`` points are measured on it. A point is passed
    over without a measurement if a better one missed a limit there by some decibels and this one
    does not have at least half of them as additional reserve to that limit on the search block.
    The reported values (``"shaped"``) are those of the second block, with ``"validated": True``,
    and only they hold the record for sensing receivers (``"sensing"``); the values of the search
    block are kept under ``"selection"``, and ``"search_best_gs_matched"`` is the illumination of
    the point at the top of the ranking. If no candidate passes, that point is reported with its
    values on the second block and ``"validated": False``: it can then miss a limit by the
    sampling noise of a block.

    ``"at_edge"`` tells whether the chosen margin is an end of ``margins_db``, the clipping level
    the lowest of ``clip_grid_db`` (above the highest one lies "no clipping", which is searched),
    and the drive within 0.5 dB of an end of its range. At low targets the lowest clipping level,
    -12 dB, is chosen; the illumination is flat there (levels down to -24 dB gained at most
    0.03 dB on a 4 x 4 array at a target of -4 dB and a leakage limit of 24 dB).

    An infeasible record has the reason
    ``"ideal shape design infeasible"`` if not even ideal amplifiers of that output power meet
    the target with the smallest margin, and ``"no admissible point"`` otherwise. ``"tried"``
    counts the full waveform measurements on both blocks for all regions together,
    ``"drive_checks"`` the cheaper ones of leakage and DC load alone. The record holds no
    symbol-rate values: this design exists at waveform level only.
    """
    t0 = time.perf_counter()
    limit = waveform.as_limit(limit)
    spectral = limit is not None and bool(set(limit.rules) & {"aclr", "mask"})
    gamma = np.broadcast_to(np.asarray(gamma, dtype=float), (scn.k,))
    margins = sorted(float(m) for m in margins_db)
    clips = (None, *sorted((float(c) for c in clip_grid_db), reverse=True))
    drive_lo, drive_hi = (float(d) for d in drive_range_db)
    taps = waveform.rrc_taps(8, 12, 0.25)
    n_streams = scn.n_streams
    s = _normalised_block(n_streams, n_symbols, np.random.default_rng(seed))
    # a second, independent block: the chosen point is reported from it, so that choosing the
    # best of several hundred points on one block does not flatter the result
    s_fresh = _normalised_block(n_streams, n_symbols, np.random.default_rng([seed, 20261222]))
    tried = checks = 0

    # ---- shapes and waveforms
    designs = {}  # (design power, margin) -> precoder, or None if the design is infeasible

    def design(p, margin):
        if (p, margin) not in designs:
            lower = [m for q, m in designs if q == p and m < margin]
            if any(designs[(p, m)] is None for m in lower):
                return None  # a smaller margin was already infeasible
            known = [key for key, w in designs.items() if w is not None]
            start = {}
            if known:  # the closest design in the noise-limited sense, at the new level
                at = margin - _db(p)
                q, m = min(known, key=lambda key: abs(key[1] - _db(key[0]) - at))
                start = {"w0": designs[(q, m)] * np.sqrt(p / q)}
            aim = gamma * 10.0 ** (margin / 10.0)
            res = solve_first_order(scn, aim, "per_element", p_elem=p, **start)
            if not res.feasible and start and margin == margins[0]:
                # this one decides whether the target is out of reach: also from a cold start
                res = solve_first_order(scn, aim, "per_element", p_elem=p)
            designs[(p, margin)] = res.w if res.feasible else None
        return designs[(p, margin)]

    def normalised(x_t, clip_db):
        if clip_db is not None:
            x_t = waveform.clip_and_filter(x_t, 8, 0.25, clip_db)
        return x_t / np.sqrt(np.mean(np.abs(x_t) ** 2))

    def unit_wave(w, clip_db, block):
        """Element signals of one block, scaled to unit mean power over the array."""
        return normalised(waveform.shape(w @ block, 8, taps), clip_db)

    def evaluated(unit, drive_db, block, sensing=False):
        x_t = unit * 10.0 ** (drive_db / 20.0)
        return waveform.evaluate_waveform(
            scn, x_t, block[: scn.k], emission=limit, streams=block, sensing=sensing
        )

    def measure(unit, drive_db, block):
        nonlocal tried
        tried += 1
        wf = evaluated(unit, drive_db, block)
        ok = bool(np.all(wf.sindr >= gamma * (1 - SINDR_SLACK)))
        ok = ok and bool(wf.p_in.max() <= 10.0 ** (drive_hi / 10.0) * (1 + 1e-9))
        ok = ok and wf.complies(limit)
        return ok, wf

    def quality(wf):
        """Smallest reserve (as a power ratio) of the limits that distortion works against."""
        worst = np.min(wf.sindr / gamma)
        if limit is not None and limit.evm_max is not None:
            worst = min(worst, (limit.evm_max / wf.evm.max()) ** 2)
        return worst

    def admissible(ok, wf, cap):
        return ok and (cap is None or wf.dc_load <= cap * (1 + 1e-9))

    # ---- largest permitted drive
    def drive_top(unit):
        """Mean drive at which the hardest driven element reaches the drive cap."""
        return drive_hi - _db(np.max(np.mean(np.abs(unit) ** 2, axis=1))) - 1e-9

    def permitted_drive(unit, cap, guess):
        """Largest mean drive within the spectral rules, the DC cap and the drive cap.

        Secant steps inside a bracket on the reserve to the nearest limit, which falls with the
        drive (expressed in roughly decibels of drive); stops at a reserve below 0.02 dB.
        Returns None if the limits are not met at the lower end of the drive range.
        """
        nonlocal checks
        end = drive_top(unit)
        if not spectral and cap is None:
            return end
        below = above = None  # (drive, reserve) known to respect / to violate the limits
        d = min(max(guess, drive_lo), end)
        for _ in range(20):
            checks += 1
            y = pa.amplify(scn.amp, unit * 10.0 ** (d / 20.0))
            reserve = np.inf
            if spectral:
                reserve = min(waveform.spectral_margins(y, 8, 0.25, limit).values()) / 2.5
            if cap is not None:
                reserve = min(reserve, 2.0 * _db(cap / np.mean(np.abs(y))))
            if reserve >= 0.0:
                below = (d, reserve)
                if d >= end or reserve < 0.02:
                    break
            else:
                above = (d, reserve)
                if d <= drive_lo:
                    return None
            if below is None or above is None:
                d = min(max(d + 1.5 * reserve + np.sign(reserve) * 0.02, drive_lo), end)
                continue
            width = above[0] - below[0]
            if width < 0.01:
                break
            zero = below[0] + width * below[1] / (below[1] - above[1]) - 0.004
            d = min(max(zero, below[0] + 0.05 * width), above[0] - 0.05 * width)
        return None if below is None else below[0]

    # ---- one shape and one clipping level: the largest admissible drive
    pool = {}  # (design power, margin, clip, drive) -> (ok, waveform evaluation), search block
    units = {}  # the last few waveforms, by (design power, margin, clip)

    def unit_of(p, margin, clip_db):
        key = (p, margin, clip_db)
        if key not in units:
            while len(units) >= 6:
                units.pop(next(iter(units)))
            units[key] = unit_wave(design(p, margin), clip_db, s)
        return units[key]

    def look(p, margin, clip_db, drive_db):
        key = (p, margin, clip_db, float(drive_db))
        if key not in pool:
            pool[key] = measure(unit_of(p, margin, clip_db), drive_db, s)
        return pool[key]

    guesses = {}  # (cap, clip) -> last permitted drive

    def best_drive(p, margin, clip_db, cap):
        """Row with the largest admissible drive, or None; ``at_top``: it is the permitted one."""
        if design(p, margin) is None:
            return None
        top = permitted_drive(unit_of(p, margin, clip_db), cap, guesses[(cap, clip_db)])
        if top is None:
            return None
        guesses[(cap, clip_db)] = top

        def row(drive_db, wf):
            return {
                "p": p,
                "margin": margin,
                "clip": clip_db,
                "drive": float(drive_db),
                "gs": wf.sensing_gain_matched,
                "at_top": drive_db == top,
            }

        ok, wf = look(p, margin, clip_db, top)
        if admissible(ok, wf, cap):
            return row(top, wf)
        worst, d, found = quality(wf), top, None
        while found is None and d - 1.0 >= drive_lo:
            d -= 1.0
            ok, wf = look(p, margin, clip_db, d)
            if admissible(ok, wf, cap):
                found = row(d, wf)
            elif quality(wf) <= worst:
                return None  # noise, not distortion, keeps the SINDR below the target
            worst = quality(wf)
        if found is None:
            return None
        width = 1.0
        for _ in range(5):  # to about 0.03 dB
            width /= 2.0
            ok, wf = look(p, margin, clip_db, found["drive"] + width)
            if admissible(ok, wf, cap):
                found = row(found["drive"] + width, wf)
        return found

    # ---- one clipping level: the best margin
    def better(a, b):
        return a is not None and (b is None or a["gs"] > b["gs"])

    def climb(p, clip_db, cap, j):
        """Best row over the margin grid, starting at index ``j``; returns (row, index)."""
        while j > 0 and design(p, margins[j]) is None:
            j -= 1
        row = best_drive(p, margins[j], clip_db, cap)
        while row is None and j + 1 < len(margins) and design(p, margins[j + 1]) is not None:
            j += 1
            row = best_drive(p, margins[j], clip_db, cap)
        if row is None:
            if j + 1 < len(margins) and design(p, margins[j]) is not None:
                # the target may need more margin than this and less than the next, infeasible one
                lo, hi = margins[j], margins[j + 1]
                for _ in range(margin_refine):
                    mid = 0.5 * (lo + hi)
                    if design(p, mid) is None:
                        hi = mid
                        continue
                    lo = mid
                    row = best_drive(p, mid, clip_db, cap)
                    if row is not None:
                        break
            return row, j
        for step in (1, -1):
            moved = False
            while 0 <= j + step < len(margins) and not (step == 1 and row["at_top"]):
                other = best_drive(p, margins[j + step], clip_db, cap)
                if not better(other, row):
                    break
                row, j, moved = other, j + step, True
            if moved:
                break
        return row, j

    def refine(row, cap):
        """Halve the margin intervals on both sides of the best margin."""
        m0 = row["margin"]
        down = m0 - max((m for m in margins if m < m0), default=m0)
        up = min((m for m in margins if m > m0), default=m0) - m0
        for _ in range(margin_refine):
            down, up = down / 2.0, up / 2.0
            centre = row
            for shift in (-down, up):
                if shift == 0.0 or (shift > 0.0 and centre["at_top"]):
                    continue
                other = best_drive(row["p"], centre["margin"] + shift, row["clip"], cap)
                row = other if better(other, row) else row
            if row["margin"] < centre["margin"]:
                up = down
            elif row["margin"] > centre["margin"]:
                down = up
        return row

    def add_reserve(row, cap):
        """Points next to ``row`` that keep some distance to the limits, for the second block."""
        p, clip_db = row["p"], row["clip"]

        def look_below(at, backs):
            for back in backs:
                if at["drive"] - back >= drive_lo:
                    look(p, at["margin"], clip_db, at["drive"] - back)

        look_below(row, (0.03, 0.06, 0.125, 0.25, 0.5, 1.0))
        for more in (0.0625, 0.125, 0.25, 0.5, 1.0, 2.0):
            if row["margin"] + more <= margins[-1]:
                other = best_drive(p, row["margin"] + more, clip_db, cap)
                if other is not None:
                    look_below(other, (0.06, 0.25, 0.5, 0.75))

    # ---- search all regions; the measured points are shared between them
    streams = waveform.shape(s[: min(4, n_streams)], 8, taps)
    tests = {c: normalised(streams, c) for c in clips}
    caps = (None, *dc_caps)
    designable = {}
    for cap in caps:
        rows, j, powers = [], 0, set()
        for clip_db in clips:
            top = permitted_drive(tests[clip_db], cap, 0.0)
            if top is None:
                continue  # the limits are not met anywhere in the drive range
            guesses[(cap, clip_db)] = top
            y = pa.amplify(scn.amp, tests[clip_db] * 10.0 ** (top / 20.0))
            p = p_design
            if p is None:
                p = 10.0 ** (min(np.ceil(_db(np.mean(np.abs(y) ** 2))), 0.0) / 10.0)
            powers.add(p)
            row, j = climb(p, clip_db, cap, j)
            if row is not None:
                rows.append(row)
        rows.sort(key=lambda r: -r["gs"])
        rows = [refine(r, cap) for r in rows[:refine_top]]
        rows.sort(key=lambda r: -r["gs"])
        for r in rows[:2]:
            add_reserve(r, cap)
        designable[cap] = not powers or any(design(p, margins[0]) is not None for p in powers)

    # ---- selection and validation
    def reserves(wf, cap):
        """Distance to every limit in dB; negative where the limit is violated."""
        out = {
            "sindr": _db(np.min(wf.sindr / gamma) / (1 - SINDR_SLACK)),
            "drive": drive_hi - _db(wf.p_in.max()),
        }
        if limit is not None:
            out.update(wf.margins(limit))
        if cap is not None:
            out["dc"] = _db(cap / wf.dc_load)
        return out

    fresh = {}  # points measured on the second block

    def second_block(key):
        if key not in fresh:
            unit = unit_wave(design(key[0], key[1]), key[2], s_fresh)
            fresh[key] = measure(unit, key[3], s_fresh)
        return fresh[key]

    out = {}
    for cap in caps:
        name = "D2c" if cap is None else f"D2c@dc{cap:.2f}"
        ranked = [(key, wf) for key, (ok, wf) in pool.items() if admissible(ok, wf, cap)]
        ranked.sort(key=lambda item: -item[1].sensing_gain_matched)
        if not ranked:
            reason = "no admissible point" if designable[cap] else "ideal shape design infeasible"
            out[name] = {"feasible": False, "reason": reason}
            continue
        chosen, failed, checked = None, {}, 0
        for key, wf in ranked:
            has = reserves(wf, cap)
            if any(has[c] <= needed for c, needed in failed.items()):
                continue
            if checked == max_candidates:
                break
            checked += 1
            ok, wf_fresh = second_block(key)
            if admissible(ok, wf_fresh, cap):
                chosen = (key, wf, wf_fresh)
                break
            for c, left in reserves(wf_fresh, cap).items():
                if left < 0.0:
                    failed[c] = max(failed.get(c, -np.inf), has[c] - 0.5 * left)
        validated = chosen is not None
        if not validated:
            key, wf = ranked[0]
            chosen = (key, wf, second_block(key)[1])
        (p, margin, clip_db, drive_db), wf, wf_fresh = chosen
        # the reported point alone is evaluated once more, now with the sensing record
        unit = unit_wave(design(p, margin), clip_db, s_fresh)
        wf_fresh = evaluated(unit, drive_db, s_fresh, sensing=True)
        shaped = _shaped_record(scn, wf_fresh)
        end = drive_hi - _db(wf.p_in.max() / np.mean(wf.p_in))  # mean drive at the element cap
        out[name] = {
            "feasible": True,
            "waveform_only": True,
            "validated": validated,
            "candidates_checked": checked,
            "shaped": shaped,
            "selection": _shaped_record(scn, wf),
            "search_best_gs_matched": ranked[0][1].sensing_gain_matched / scn.n**2,
            "dc_load": shaped["dc_load"],
            "design_margin_db": margin,
            "design_power": float(p),
            "clip_db": clip_db,
            "mean_drive_db": drive_db,
            "at_edge": {
                "margin": margin in (margins[0], margins[-1]),
                "clip": clip_db is not None and clip_db == clips[-1],
                "drive": drive_db >= end - 0.5 or drive_db <= drive_lo + 0.5,
            },
        }
    for rec in out.values():
        rec["tried"] = tried
        rec["drive_checks"] = checks
        rec["designs_solved"] = len(designs)
        rec["seconds"] = time.perf_counter() - t0
        rec["n_symbols"] = n_symbols
    return out


def shaped_linear(scn: Scenario, w: np.ndarray, n_symbols: int, seed: int, emission=None) -> dict:
    """Pulse-shaped evaluation of a linear precoder driven by Gaussian symbol streams.

    With ``emission`` (an :class:`satisac.waveform.EmissionLimit`) the record also holds the
    margin to its mask, and the leakage ratio is measured with its occupancy. ``"evm_max"`` is
    the largest error-vector magnitude over the users, fitted on all streams of the precoder.
    """
    s = symbols.draw("gaussian", (w.shape[1], n_symbols), np.random.default_rng(seed))
    return _shaped(scn, w @ s, s[: scn.k], emission, s)


def _block_drive(scn: Scenario, pooled, which=slice(None)) -> tuple[np.ndarray, np.ndarray]:
    """Amplifier inputs (N, L) of the blocks of a constant-envelope design, and their symbols.

    ``which`` selects some of the blocks (a slice).
    """
    y = np.concatenate([b.y for b in pooled.blocks[which]], axis=1)
    sym = np.concatenate([b.symbols for b in pooled.blocks[which]], axis=1)
    r_in = drive_for_amplitude(scn.amp, pooled.a_out)
    return r_in * y / pooled.a_out, sym


def shaped_blocks(scn: Scenario, pooled, emission=None) -> dict:
    """Pulse-shaped evaluation of the blocks of a constant-envelope design."""
    return _shaped(scn, *_block_drive(scn, pooled), emission)


def _single_blocks(scn: Scenario, pooled) -> dict:
    """Measured values of every block of a constant-envelope design alone, for information.

    The smallest SINDR (dB) and the largest error-vector magnitude over the users, each block
    pulse-shaped by itself and with a receiver gain of its own.
    """
    seen = [
        waveform.evaluate_block(scn, *_block_drive(scn, pooled, slice(i, i + 1)))
        for i in range(len(pooled.blocks))
    ]
    return {
        "block_sindr_measured_db": [_db(wf.sindr.min()) for wf in seen],
        "block_evm_measured": [float(wf.evm.max()) for wf in seen],
    }


def calibration_values(scn: Scenario, w: np.ndarray, n_symbols: int, seed: int):
    """``(sindr, evm)`` of a linear precoder after pulse shaping, on the calibration block.

    The smallest SINDR and the largest error-vector magnitude over the users (ratios). The block
    has ``EVM_BLOCK * n_symbols`` symbols from the seed ``[seed, EVM_STREAM]``, normalised as those
    of :func:`linear_cfr`; the reported record of :func:`shaped_linear` has ``n_symbols`` symbols
    from ``seed``. The distortion has heavy tails: over blocks of 2048 symbols the error-vector
    magnitude scatters by 2 to 4 % (standard deviation, 64 elements), and over the longer block by
    less than 1 %.
    """
    rng = np.random.default_rng([seed, EVM_STREAM])
    s = _normalised_block(w.shape[1], EVM_BLOCK * n_symbols, rng)
    wf = waveform.evaluate_block(scn, w @ s, s[: scn.k], streams=s)
    return float(wf.sindr.min()), float(wf.evm.max())


def _calibration_records(gamma, rule, trials, shown, kept: bool, seconds: float):
    """The entries ``"calibration"``, ``"evm"`` (with a rule) and ``"reason"`` of a record.

    ``trials`` are those of :class:`_Calibration` and ``shown`` is the index of the one whose
    values stand for the record (None: there is none). A point without an admissible design has the
    reason ``EVM_REASON`` if some design meets everything but the rule and ``SINDR_REASON`` if
    the best measured SINDR falls short of the target. It has none if no design met even the
    requirements of its own model or came close to the target (:meth:`_Calibration.counts`).
    """
    at = _db(gamma)
    level = {
        "sindr_aim_db": "aim_db",
        "sindr_model_db": "model_db",
        "sindr_measured_db": "excess_db",
    }
    same = {
        "evm_limit": "limit",
        "evm_model": "model",
        "evm_measured": "evm",
        "gs": "gs",
        "ok": "ok",
        "admissible": "admissible",
        "seconds": "seconds",
    }
    rows = []
    for t in trials:
        row = {name: None if t[key] is None else t[key] + at for name, key in level.items()}
        row |= {name: t[key] for name, key in same.items()}
        if "amplitude_factor" in t:  # D4
            row |= {key: t[key] for key in ("converged", "amplitude_factor")}
        rows.append(row)
    best = dict.fromkeys(rows[0]) if shown is None else rows[shown]
    out = {
        "calibration": {
            "sindr_target_db": at,
            "sindr_aim_db": best["sindr_aim_db"],
            "sindr_measured_db": best["sindr_measured_db"],
            "in_window": kept and trials[shown]["in_window"],
            "designs": len(rows),
            "seconds": float(seconds),
            "trials": rows,
        }
    }
    good = [t for t in trials if _Calibration.counts(t)]
    if rule is not None:
        names = {
            "design_limit": "evm_limit",
            "model_max": "evm_model",
            "measured": "evm_measured",
            "gs": "gs",
            "ok": "ok",
            "admissible": "admissible",
        }
        if "converged" in rows[0]:
            names["converged"] = "converged"
        out["evm"] = {
            "rule": float(rule),
            "binding": best["evm_limit"] is not None
            if kept
            else any(t["evm"] > rule for t in good),
            "design_limit": best["evm_limit"],
            "model_max": best["evm_model"],
            "calibration_measured": best["evm_measured"],
            "trials": [{name: row[key] for name, key in names.items()} for row in rows],
        }
    if not kept and good:
        on_target = any(_Calibration.on_target(t) for t in good)
        out["reason"] = EVM_REASON if on_target else SINDR_REASON
    return out


def _closest(trials):
    """Index of the design shown for a point without an admissible one, or None.

    Designs that meet everything but the rule come first (smallest error-vector magnitude), then
    those that miss the measured target (largest SINDR). One that is not ``ok``, or that has
    neither converged nor reached the measured target, nor missed it narrowly, is never shown.
    """
    good = [i for i, t in enumerate(trials) if _Calibration.counts(t)]
    on = [i for i in good if _Calibration.on_target(trials[i])]
    if on:
        return min(on, key=lambda i: trials[i]["evm"])
    return max(good, key=lambda i: trials[i]["excess_db"], default=None)


class _Calibration:
    """Search for a design that meets the SINDR target and a rule as measured after pulse shaping.

    ``design(aim, limit)`` makes a design for the SINDR ``aim`` (a ratio) whose own error-vector
    magnitude is at most ``limit`` (None: no limit). It returns None if it finds none, or a
    dictionary with ``ok`` (the design meets its other requirements: drive cap, DC cap), its
    own values ``sindr_model`` and ``evm_model``, the measured ``sindr`` and ``evm`` (smallest and
    largest over the users) and ``gs``, its illumination. ``converged`` (default: ``ok``) says
    whether the design met the aim and the limit it was made for.

    A design is *admissible* if it is ``ok``, measures at least ``target * (1 - SINDR_SLACK)`` and,
    with a ``rule``, at most that error-vector magnitude. The search ends with an admissible design
    that measures at most ``SINDR_WINDOW_DB`` above the target and, if it has a limit, at most
    ``EVM_CLOSE`` below the rule. A window counts only where its knob acts: the SINDR of a design
    that exceeds its own aim cannot be lowered by the aim. The search also ends after ``budget``
    designs, ``CAL_POLISH`` designs after the first admissible one, or when nothing is left to try.
    ``kept`` is the admissible design with the largest illumination, None if there is none. The
    trial entry ``in_window`` tells whether an admissible design lies in both windows.

    *Convergence.* The aim and the limit are knobs, not requirements: a design that measures
    admissible is admissible whether it converged or not. Convergence steers the search: a design
    that missed its knobs and measures ``SINDR_WINDOW_DB`` or more below the target counts as one
    that could not be made (:meth:`counts`). One that missed them but measures on the target is
    used like any other, and so is a near miss (:meth:`near_miss`): it is not admissible, but the
    aim is raised from the one it was given. After a design above the rule the limit is raised only
    if a design below the rule is known, or if no design counts yet. The own value of a design that
    missed its limit is larger than the limit. The next limit is then the last one times the wanted
    own value over the reached one, and at most ``STEP`` times the last one if the design lies above
    the rule (but not below a limit that is known to meet the rule).

    *Steps.* Both knobs are set from the last design. The measured SINDR is taken to follow the
    design's own one at a constant distance in dB. The square of the measured error-vector
    magnitude is taken as a straight line in the square of the design's own one: through two
    earlier designs of about the same SINDR if they give a plausible slope, else with the slope of
    a proportional law, but at most ``SLOPE``, because pulse shaping adds an error power
    that does not fall with the limit. The limit is introduced when a design measures above the
    rule: from the ratio of the design's own value to the measured one if that is above one, else
    at ``FIRST`` times the rule. The measured value scatters by some per cent from design to
    design, so that such a step can fail near the rule; with every further design above it in a
    row the limit falls by a larger factor. Between a design above the rule and one below it the
    limit is interpolated.
    After a design that could not be made a limit (or an aim, if the limit is not the cause)
    between it and the last one that was is tried; if no design has reached the target yet, one
    without a limit tells which of the two is the cause.
    """

    SLOPE = 0.8  # slope of the squares assumed when no pair of designs gives one
    FIRST = 0.8  # first limit over the rule if a design measures no less than its own value
    TOP_SLOPE = 1.25  # above the largest slope seen (1.1): decides that no limit can help
    SAME_DB = 0.15  # designs whose SINDRs differ by less are compared in their second value
    TOP_LIMIT = 1.5  # limits above this multiple of the rule were never seen to meet it
    STEP = 0.92  # factor on the limit, to the power of the designs above the rule in a row
    LOWER_DB = (-0.5, -1.0)  # aims tried if there is no design for the target itself
    CLOSED = 1.02  # two limits closer than this are not divided further
    CLOSED_DB = 0.03  # two aims closer than this are not divided further

    def __init__(self, target, rule, design, budget=None, probe=True):
        self.target, self.rule, self.design = float(target), rule, design
        self.budget = CAL_DESIGNS if budget is None else budget
        self.probe = probe
        self.trials = []  # plain numbers, one entry per design
        self.made = []  # what ``design`` returned
        self.kept = None

    # --- one design ---------------------------------------------------------------------------

    def attempt(self, aim_db, limit):
        """One design, ``aim_db`` being relative to the target."""
        start = time.perf_counter()
        got = self.design(self.target * 10.0 ** (aim_db / 10.0), limit)
        trial = {
            "aim_db": float(aim_db),
            "limit": None if limit is None else float(limit),
            "ok": got is not None and bool(got["ok"]),
            "converged": got is not None and bool(got.get("converged", got["ok"])),
            "admissible": False,
            "in_window": False,
            **dict.fromkeys(("model_db", "excess_db", "model", "evm", "gs")),
        }
        if got is not None:
            trial |= {
                "model_db": _db(got["sindr_model"] / self.target),
                "excess_db": _db(got["sindr"] / self.target),
                "model": float(got["evm_model"]),
                "evm": float(got["evm"]),
                "gs": float(got["gs"]),
            }
            trial["admissible"] = self.on_target(trial) and not self.above(trial)
            trial["in_window"] = trial["admissible"] and not (self.high(trial) or self.low(trial))
        trial["seconds"] = time.perf_counter() - start
        self.trials.append(trial)
        self.made.append(got)
        return trial

    @staticmethod
    def on_target(t):
        return t["ok"] and t["excess_db"] >= _db(1.0 - SINDR_SLACK)

    @classmethod
    def counts(cls, t):
        """The values of this design steer the search and may stand for the point: it converged,
        measures on the target or misses it narrowly. Any other counts as not made."""
        return t["ok"] and (t["converged"] or cls.on_target(t) or cls.near_miss(t))

    @classmethod
    def near_miss(cls, t):
        """It did not converge and measures below the target by less than the window."""
        if not t["ok"] or t["converged"] or cls.on_target(t):
            return False
        return t["excess_db"] > -SINDR_WINDOW_DB

    def above(self, t):
        return self.rule is not None and t["evm"] > self.rule

    @staticmethod
    def at_aim(t):
        """The aim acts: the design does not exceed it."""
        return t["model_db"] <= t["aim_db"] + 0.05

    def high(self, t):
        """The measured SINDR lies above its window, and a lower aim would change that."""
        return self.at_aim(t) and t["excess_db"] > SINDR_WINDOW_DB

    def low(self, t):
        """The measured error-vector magnitude lies below its window, and the limit is why."""
        if self.rule is None or not self.limited(t):
            return False
        return t["evm"] < (1.0 - EVM_CLOSE) * self.rule

    @staticmethod
    def limited(t):
        """The limit acts: the design is at it (up to a few per cent between its blocks)."""
        return t["limit"] is not None and t["model"] >= 0.96 * t["limit"]

    def at(self, t):
        """Limit that gives this design: its own value where no limit acts or it was missed."""
        return t["limit"] if self.limited(t) and t["converged"] else t["model"]

    @staticmethod
    def missed(t):
        """The design did not converge and its own error-vector magnitude exceeds its limit."""
        return t["limit"] is not None and not t["converged"] and t["model"] > t["limit"]

    def as_limit(self, own, t):
        """Limit to ask for to get the own value ``own``, judged by the design ``t``."""
        return own * t["limit"] / t["model"] if self.missed(t) else own

    # --- the next pair of knobs ---------------------------------------------------------------

    def next_aim(self, t):
        """``(aim, whether it has to change)`` after the design ``t``."""
        if self.on_target(t) and not self.at_aim(t):
            return t["aim_db"], False
        base = max(t["model_db"], t["aim_db"]) if self.near_miss(t) else t["model_db"]
        slope = 1.0
        for other in reversed(self.trials):
            if self.counts(other) and abs(other["model_db"] - t["model_db"]) > 0.02:
                rise = other["excess_db"] - t["excess_db"]
                slope = rise / (other["model_db"] - t["model_db"])
                slope = slope if 0.5 <= slope <= 1.5 else 1.0
                break
        aim = base + (SINDR_AIM_DB - t["excess_db"]) / slope
        lost = [f for f in self.trials if not self.counts(f)]
        failed = [f["aim_db"] for f in lost if f["limit"] == t["limit"]]
        room = min(failed, default=np.inf) - base
        if aim > base + 0.75 * room:
            aim = base + 0.5 * room
            if not self.on_target(t) and self.too_little(room, t):
                return aim, None
        return aim, not self.on_target(t) or t["excess_db"] > SINDR_WINDOW_DB

    def comparable(self, t):
        good = [o for o in self.trials if self.counts(o)]
        return [o for o in good if abs(o["model_db"] - t["model_db"]) <= self.SAME_DB]

    def next_limit(self, t):
        """``(limit, whether it has to change)`` after the design ``t``."""
        if self.rule is None or (t["limit"] is None and not self.above(t)):
            return None, False
        if t["limit"] is None and not self.on_target(t) and self.failed_free():
            return None, False  # the aim comes first: it is out of reach even without a limit
        if not (self.above(t) or self.low(t)):
            return t["limit"], False
        aim2 = (EVM_AIM * self.rule) ** 2
        known = self.comparable(t)
        under = max((o for o in known if not self.above(o)), key=self.at, default=None)
        if under is not None and not under["admissible"] and self.above(t):
            if self.at(t) <= self.at(under):
                under = None  # below the rule by chance
        over = min(
            (o for o in known if self.above(o) and (under is None or self.at(o) > self.at(under))),
            key=self.at,
            default=None,
        )
        if under is not None and over is not None:
            lo, hi = self.at(under), self.at(over)
            if hi / lo < self.CLOSED:  # the scatter is larger than what the limit changes
                if any(o["admissible"] for o in known):
                    return t["limit"], False
                return self.as_limit(0.97 * lo, under), True
            share = (aim2 - under["evm"] ** 2) / (over["evm"] ** 2 - under["evm"] ** 2)
            new2 = lo**2 + share * (hi**2 - lo**2)
            # not too close to either end; a design far above the rule is no end to stay close to
            top = self.TOP_LIMIT * self.rule
            span = (min(hi, top) if lo < top else hi) ** 2 - lo**2
            least = lo**2 + 0.1 * span
            new = self.as_limit(np.sqrt(np.clip(new2, least, lo**2 + 0.9 * span)), t)
            if self.missed(t) and self.above(t):
                new = min(new, max(self.STEP * t["limit"], self.as_limit(np.sqrt(least), t)))
            return float(new), True
        if under is not None:
            t = under  # a design below the rule at a higher limit than all those above it
        x = self.at(t)
        slope = min((t["evm"] / x) ** 2, self.SLOPE)
        for other in reversed(known):
            run = self.at(other) ** 2 - x**2
            if abs(run) > 0.05 * x**2:
                seen = (other["evm"] ** 2 - t["evm"] ** 2) / run
                slope = seen if 0.3 <= seen <= self.TOP_SLOPE else slope
                break
        if t["limit"] is None:  # far away: a share of the rule
            share = x / t["evm"] if x > t["evm"] else self.FIRST
            new = float(np.sqrt(aim2)) * share
        else:
            new = float(np.sqrt(max(x**2 + (aim2 - t["evm"] ** 2) / slope, 0.6**2 * x**2)))
        if not self.above(t):
            return self.as_limit(min(new, 1.4 * x), t), True
        row = 0  # designs with a limit above the rule in a row
        for other in reversed(known):
            if not (self.limited(other) and self.above(other)):
                break
            row += 1
        new, top = self.as_limit(min(new, x * self.STEP ** max(row - 1, 0)), t), x
        if self.missed(t):
            top = self.STEP * t["limit"]
            new = min(new, top)
        failed = self.failed_limit(t)
        if new <= failed * self.CLOSED:
            top = min(top, self.TOP_LIMIT * self.rule)
            if top <= failed * self.CLOSED**2:
                return t["limit"], None  # nothing left between the last two
            new = self.higher(failed, top)
        return float(new), True

    def failed_limit(self, t):
        """Largest limit that left no design at about the SINDR of ``t`` or less (0: none did).

        Aims that are out of reach without a limit as well say nothing about the limit.
        """
        top = min(t["model_db"] + self.SAME_DB, min(self.failed_free(), default=np.inf) - 1e-9)
        lost = [f for f in self.trials if not self.counts(f)]
        failed = [f for f in lost if f["limit"] and f["aim_db"] <= top]
        return max((f["limit"] for f in failed), default=0.0)

    def failed_free(self):
        """Aims (dB) of the designs without a limit that could not be made."""
        lost = [f for f in self.trials if not self.counts(f)]
        return [f["aim_db"] for f in lost if f["limit"] is None]

    def hopeless(self, t, aim_db):
        """Even the smallest possible limit would leave this design above the rule."""
        if self.rule is None or not (self.above(t) and self.limited(t)):
            return False
        run = self.at(t) ** 2 - self.failed_limit(t) ** 2
        settled = abs(aim_db - t["model_db"]) <= self.SAME_DB
        return settled and t["evm"] ** 2 - self.TOP_SLOPE * run > self.rule**2

    def after_success(self, t):
        aim, move_aim = self.next_aim(t)
        limit, move_limit = self.next_limit(t)
        if move_aim is None or move_limit is None or self.hopeless(t, aim):
            return None
        if not (move_aim or move_limit):
            return None
        return aim, limit

    def after_failure(self, t):
        good = [o for o in self.trials if self.counts(o)]
        if any(o["admissible"] for o in good):
            return None
        if not good:
            if t["limit"] is None:
                return self.lower_start(t)
            if t["limit"] >= self.TOP_LIMIT * self.rule:
                return None
            return t["aim_db"], self.higher(t["limit"], np.inf)
        last = good[-1]
        if t["limit"] is not None and t["evm"] is not None:
            if self.above(t) and all(self.above(o) for o in good):
                return None  # too little SINDR and above the rule: neither knob helps
        if t["limit"] is not None and not any(self.on_target(o) for o in good):
            tried = [o["aim_db"] for o in self.trials if o["limit"] is None]
            if max(tried, default=-np.inf) < t["aim_db"]:
                return t["aim_db"], None  # is it the aim or the limit?
        if t["limit"] is not None:
            top = min((self.at(o) for o in good), default=np.inf)
            top = min(top, self.TOP_LIMIT * self.rule)
            if top > t["limit"] * self.CLOSED:
                return t["aim_db"], self.higher(t["limit"], top)
        room = t["aim_db"] - last["model_db"]
        if self.too_little(room, last):
            return None
        return 0.5 * (t["aim_db"] + last["model_db"]), t["limit"]

    def too_little(self, room, t):
        """An aim less than ``room`` dB above ``t`` is not worth a try: the interval is closed, or
        the measured SINDR would have to rise much faster than the aim to reach the target."""
        return room < self.CLOSED_DB or 1.25 * room < _db(1.0 - SINDR_SLACK) - t["excess_db"]

    def lower_start(self, t):
        """Next step if not even the first design exists.

        The measured SINDR of D2 and D3 lies up to about 1 dB above their own one, so that a target
        above the end of their own range can still be met. If the design left values behind, they
        show the difference, and it is not tried when they are below the design's own.
        """
        if t["evm"] is not None and t["excess_db"] <= t["model_db"]:
            return None
        lower = [d for d in self.LOWER_DB if d < t["aim_db"] - 1e-9]
        return (lower[0], None) if lower else None

    @staticmethod
    def higher(limit, top):
        return float(min(np.sqrt(limit * top), 1.25 * limit))

    # --- the search ---------------------------------------------------------------------------

    def run(self, aim_db=0.0, limit=None):
        step, good = (aim_db, limit), 0
        while step is not None and len(self.trials) < self.budget and good <= CAL_POLISH:
            t = self.attempt(*step)
            good += good > 0 or t["admissible"]
            step = self.after_success(t) if self.counts(t) else self.after_failure(t)
        if self.probe:
            self.look_for_the_reason()
        found = [i for i, t in enumerate(self.trials) if t["admissible"]]
        if found:
            self.shown = max(found, key=lambda i: self.trials[i]["gs"])
            self.kept = self.made[self.shown]
        else:
            self.shown = _closest(self.trials)
        return self

    def look_for_the_reason(self):
        """Without a design on the target: is it out of reach also without a limit?"""
        good = [t for t in self.trials if self.counts(t)]
        if self.rule is None or not good or any(self.on_target(t) for t in good):
            return
        if self.failed_free():
            return  # tried already
        top = max(good, key=lambda t: t["excess_db"])
        step = (top["model_db"] + SINDR_AIM_DB - top["excess_db"], None)
        for _ in range(CAL_PROBES):
            if self.counts(self.attempt(*step)):
                return
            step = (0.5 * (step[0] + top["model_db"]), None)

    def last_good(self):
        """``(aim in dB, limit)`` to continue with at another amplitude, or None.

        Those after the kept design; without one, after the last design that counts, preferably
        one with a limit. None if there is none.
        """
        if self.kept is not None:
            t = self.trials[self.shown]
        else:
            good = [t for t in self.trials if self.counts(t)]
            if not good:
                return None
            t = ([t for t in good if self.limited(t)] or good)[-1]
        return self.next_aim(t)[0], t["limit"]


def _evaluated(scn, ev: Evaluation, w, gamma, limits, seconds, shaped_symbols, seed, **extra):
    """Record of a linear precoder; feasible if its symbol-rate SINDRs reach ``gamma``."""
    return {
        "feasible": bool(np.all(ev.sindr >= np.asarray(gamma) * (1 - SINDR_SLACK))),
        "gs": ev.sensing_gain / scn.n**2,
        "gs_linear_part": ev.sensing_gain_linear / scn.n**2,
        "min_sindr_db": _db(ev.sindr.min()),
        "min_rate": ev.min_rate,
        "sum_rate": ev.sum_rate,
        "obo_db": _db(1.0 / np.mean(ev.p_out)),
        "mean_drive_db": _db(np.mean(ev.p_in)),
        "drive_spread_db": _db(ev.p_in.max() / ev.p_in.min()),
        "at_drive_limit": float(np.mean(ev.p_in >= 0.98 * limits.p_gauss)),
        "dc_load": ev.dc_load,
        "dc_load_rms": ev.dc_load_rms,
        "radiated": float(ev.radiated) / scn.n,
        "distortion_share": float(ev.radiated_distortion / ev.radiated),
        "shaped": shaped_linear(scn, w, shaped_symbols, seed, limits.emission),
        "seconds": seconds,
        **extra,
    }


def _infeasibility_ray(scn: Scenario, w, gamma: float, hardware: str, p_elem: float) -> float:
    """Value of a dual ray that proves infeasibility when it is negative.

    The dual of :mod:`satisac.designs.certificate` without the illumination term: if ``mu, lambda
    >= 0`` satisfy ``M_s = D(mu) + sum_j lambda_j h_j h_j^H >= 0`` and ``M_k = M_s - (1 + 1 /
    gamma) lambda_k h_k h_k^H >= 0`` for all users, then every design that meets ``gamma`` has
    ``sum_k lambda_k <= p_elem sum_n mu_n``. A negative ``p_elem sum_n mu_n - sum_k lambda_k``
    therefore excludes all designs. The multipliers are fitted to the user precoders ``w`` at the
    SINRs these achieve (``M_k w_k = 0`` holds at a largest-common-SINR design); ``lambda`` is
    scaled to the wanted target and ``mu`` shifted until the matrices are positive semidefinite,
    so the statement holds whatever the quality of the fit. ``sum_k lambda_k = 1`` before scaling.
    """
    n, k = scn.n, scn.k
    w = np.asarray(w)[:, :k]
    h = scn.hh.conj()  # rows h_k
    power = np.abs(scn.hh @ w) ** 2
    signal = np.diag(power)
    reached = signal / (power.sum(axis=1) - signal + 1.0)
    if not np.all(np.isfinite(reached)) or reached.min() <= 0.0:
        return float("inf")
    n_mu = n if hardware == "per_element" else 1
    rows = []
    for c in range(k):
        block = np.zeros((n, n_mu + k), dtype=complex)
        block[:, :n_mu] = np.diag(w[:, c]) if n_mu == n else w[:, c : c + 1]
        for j in range(k):
            coef = -1.0 / reached[j] if c == j else 1.0
            block[:, n_mu + j] = coef * h[j] * (h[j].conj() @ w[:, c])
        rows += [block.real, block.imag]
    lhs = np.concatenate(rows)
    size = np.linalg.norm(lhs, axis=0)
    size[size == 0.0] = 1.0
    norm = np.concatenate([np.zeros(n_mu), np.ones(k)]) / size
    weight = 1e3 / np.max(norm)
    lhs = np.concatenate([lhs / size, weight * norm[None, :]])
    rhs = np.concatenate([np.zeros(lhs.shape[0] - 1), [weight]])
    theta = nnls(lhs, rhs, maxiter=50 * (n_mu + k))[0] / size
    mu, lam = theta[:n_mu], theta[n_mu:] * gamma / reached
    m_s = np.diag(np.broadcast_to(mu, (n,))) + (h.T * lam) @ h.conj()
    lowest = min(
        float(
            np.linalg.eigvalsh(m_s - (1.0 + 1.0 / gamma) * lam[j] * np.outer(h[j], h[j].conj()))[0]
        )
        for j in range(k)
    )  # M_s itself is positive semidefinite
    return float(p_elem * (mu.sum() * n / n_mu + n * max(0.0, -lowest)) - lam.sum())


def _certified_infeasible(scn: Scenario, w, gamma: float, hardware: str, p_elem: float) -> bool:
    """True if duality proves that no ideal-amplifier design meets ``gamma``.

    ``w`` is the precoder of the failed solve. Illumination cannot be negative, so a negative
    value of :func:`satisac.designs.certificate.dual_bound`, an upper bound valid for any
    precoder, means that the constraints have no solution. That bound is often loose here,
    because its normalisation fixes the weight of the illumination while an infeasible problem
    needs multipliers that grow without limit. The limiting direction is therefore tried as well
    (:func:`_infeasibility_ray`), for ``w`` and for the design with the largest common SINR.
    False means undecided, not feasible.
    """
    tol = 1e-9
    try:
        if dual_bound(scn, w, gamma, hardware, p_elem=p_elem)[0] < -tol * scn.n**2:
            return True
        if _infeasibility_ray(scn, w, gamma, hardware, p_elem) < -tol:
            return True
        w = solve_first_order(scn, None, hardware, p_elem=p_elem).w
        return _infeasibility_ray(scn, w, gamma, hardware, p_elem) < -tol
    except (RuntimeError, np.linalg.LinAlgError):  # the fit of the multipliers did not finish
        return False


def _ideal(scn: Scenario, gamma: float, hardware: str, p_elem: float = 1.0):
    """D0 / D1: ideal amplifiers, with the dual certificate.

    The record of a failed solve says under ``"infeasible_certified"`` whether the certificate
    proves that the target cannot be met (see :func:`_certified_infeasible`).
    """
    start = time.perf_counter()
    res = solve_first_order(scn, gamma, hardware, p_elem=p_elem)
    rec = {"feasible": bool(res.feasible), "seconds": time.perf_counter() - start}
    if not res.feasible:
        rec["infeasible_certified"] = _certified_infeasible(scn, res.w, gamma, hardware, p_elem)
        return rec, None
    bound, _ = dual_bound(scn, res.w, gamma, hardware, p_elem=p_elem)
    p = np.sum(np.abs(res.w) ** 2, axis=1)
    k = scn.k
    rec |= {
        "gs": res.value / scn.n**2,
        "gs_dual_bound": bound / scn.n**2,
        "certificate_gap_db": _db(bound / res.value),
        "min_sindr_db": _db(gamma),
        "min_rate": float(np.log2(1.0 + gamma)),
        "element_power_spread_db": _db(p.max() / p.min()),
        "sensing_power_share": float(np.sum(np.abs(res.w[:, k:]) ** 2) / p.sum()),
        "seconds": time.perf_counter() - start,
    }
    return rec, res.w


def _best_amplifier_aware(scn, gamma, starts, limits, dc_cap=None, evm_max=None):
    """D3 from several starting points: ``((result, evaluation, start) or None, starts tried)``.

    The best result the evaluator accepts is kept. Accepted means: every SINDR reaches the
    target, no element is driven above the drive cap (the bounds D1g and D1c rely on it), the DC
    load is within ``dc_cap`` and the symbol-rate error-vector magnitude of every user is within
    ``evm_max`` (up to the relative ``EVM_SLACK``).
    """
    best, tried = None, []
    # The back-off search of D2 ends within the acceptance tolerance below its target. D3 aims
    # at the same place, so that neither design is favoured by the tolerance (DEC-30).
    aim = np.asarray(gamma) * (1 - D3_AIM_SHARE * SINDR_SLACK)
    for label, w0 in starts:
        if w0 is None:
            continue
        res = solve_first_order(
            scn,
            aim,
            "amplifier",
            w0=w0,
            dc_cap=dc_cap,
            p_drive_max=limits.p_gauss,
            evm_max=evm_max,
        )
        ev = evaluate(scn, res.w)
        ok = bool(np.all(ev.sindr >= gamma * (1 - SINDR_SLACK)))
        ok = ok and bool(ev.p_in.max() <= limits.p_gauss * (1 + 1e-3))
        ok = ok and (dc_cap is None or ev.dc_load <= dc_cap * (1 + SINDR_SLACK))
        ok = ok and (evm_max is None or bool(ev.evm.max() <= evm_max * (1 + EVM_SLACK)))
        tried.append(
            {
                "start": label,
                "feasible": ok,
                "solver_feasible": bool(res.feasible),
                "gs": ev.sensing_gain / scn.n**2,
            }
        )
        if ok and (best is None or ev.sensing_gain > best[1].sensing_gain):
            best = (res, ev, label)
    return best, tried


def _amplifier_aware(scn, gamma, starts, limits, shaped_symbols, seed, dc_cap=None, evm_max=None):
    """Record and precoder of D3, the best of several starting points.

    ``solver_feasible`` in the record of a failed point tells a point no start could reach
    (possibly infeasible) from one the solver reached but the evaluator rejected
    (:func:`_best_amplifier_aware`). ``gamma`` and ``evm_max`` hold for the symbol-rate values;
    the pulse-shaped ones are not calibrated here but in :func:`point`.
    """
    start_time = time.perf_counter()
    best, tried = _best_amplifier_aware(scn, gamma, starts, limits, dc_cap, evm_max)
    seconds = time.perf_counter() - start_time
    return _amplifier_aware_record(scn, gamma, best, tried, limits, seconds, shaped_symbols, seed)


def _amplifier_aware_record(scn, gamma, best, tried, limits, seconds, shaped_symbols, seed):
    if best is None:
        return {"feasible": False, "starts": tried, "seconds": seconds}, None
    rec = _evaluated(
        scn,
        best[1],
        best[0].w,
        gamma,
        limits,
        seconds,
        shaped_symbols,
        seed,
        starts=tried,
        start=best[2],
    )
    return rec, best[0].w


def _constant_envelope(
    scn, gamma, a_out, w_init, ce_blocks, ce_symbols, seed, emission=None, start=None
):
    """``(record, blocks)`` of D4, calibrated on the pulse-shaped values of its own blocks.

    They are the design, and there is no other block to calibrate or to report it on. A design is
    admissible if the SINDR of every user and the error-vector magnitude, measured over all its
    blocks together, meet the target and the rule; its amplitude is within the caps by
    construction. Whether the block solver met its own aim and limit in every block is stored as
    ``"converged"`` and steers the search only (:class:`_Calibration`).
    ``"block_sindr_measured_db"`` and ``"block_evm_measured"`` hold the measured values of each
    block alone, for information.

    *Amplitude.* Close to saturation the pulse-shaped envelope can give more error than the rule
    allows, whatever the residual at symbol rate is. If the calibration finds no admissible design
    at ``a_out``, it is repeated at the next of ``AMPLITUDE_FACTORS`` times ``a_out``, continuing
    with the aim, the limit and the blocks of the one above. The range between the first amplitude
    with an admissible design and the one above it is then halved ``AMPLITUDE_HALVINGS`` times,
    with at most ``HALVING_DESIGNS`` designs at each amplitude. The design reported is the
    admissible one with the largest illumination among those of all amplitudes tried, the larger
    amplitude if two are equal; a larger amplitude does not always illuminate more, because the
    limit that the rule asks for changes with it. The record holds the factor of that design
    (``"amplitude_factor"``) and the distance between the largest amplitude with an admissible
    design and the next larger one tried (``"amplitude_resolution"``, None if the full amplitude
    has an admissible design); both are None for an infeasible record. That one says that no
    admissible design was found at these amplitudes within the calibration budget. The lower
    amplitudes are left out if no design converged or measured on the target or close to it,
    because less power cannot help there.

    *Starting point.* A design with a limit starts from the blocks of the last converged one that
    had a limit (``start``: of an earlier call for the same blocks). While there is none, it starts
    from the phases, not the multipliers, of the design with a limit whose largest violation over
    the blocks is smallest. All others start from the phases of the linear precoder ``w_init`` or,
    without a limit, from the last converged design. The blocks returned are the last converged ones
    that had a limit (None: there are none).
    """
    begin = time.perf_counter()
    rule = None if emission is None else emission.evm_max
    latest = {"free": None, "limited": start}
    rough = None  # (largest violation, design with a limit) while none of these has converged

    def design(factor, aim, evm_max):
        nonlocal rough
        kind = "free" if evm_max is None else "limited"
        first = latest[kind]
        if first is None and kind == "limited" and rough is not None:
            first = rough[1].phases()
        pooled = solve_blocks(
            scn,
            aim,
            ce_blocks,
            ce_symbols,
            np.random.default_rng(seed),
            start=first,
            a_out=factor * a_out,
            w_init=w_init,
            evm_max=evm_max,
        )
        if pooled.feasible:
            latest[kind] = pooled
        elif kind == "limited":
            violation = max(b.info["violation"] for b in pooled.blocks)
            if rough is None or violation <= rough[0]:
                rough = violation, pooled
        wf = waveform.evaluate_block(scn, *_block_drive(scn, pooled))
        return {
            "pooled": pooled,
            "ok": True,
            "converged": pooled.feasible,
            "sindr_model": pooled.sindr.min(),
            "sindr": wf.sindr.min(),
            "evm_model": pooled.evm.max(),
            "evm": wf.evm.max(),
            "gs": pooled.sensing_gain / scn.n**2,
        }

    trials = []

    def calibrated(factor, knobs, **kwargs):
        """The search at one amplitude, and the index of its first design among all."""
        first = len(trials)
        search = _Calibration(gamma, rule, partial(design, factor), **kwargs).run(*knobs)
        trials.extend(t | {"amplitude_factor": factor} for t in search.trials)
        return search, first

    above = None  # smallest amplitude without an admissible design
    knobs = (0.0, None)
    for factor in AMPLITUDE_FACTORS:
        search, first = calibrated(factor, knobs, probe=not trials)
        if search.kept is not None:
            break
        above, knobs = factor, search.last_good()
        if knobs is None:
            break
    if search.kept is None:
        seconds = time.perf_counter() - begin
        return {
            "feasible": False,
            "amplitude_factor": None,
            "amplitude_resolution": None,
            "seconds": seconds,
            **_calibration_records(gamma, rule, trials, _closest(trials), False, seconds),
        }, latest["limited"]
    top = factor  # largest amplitude with an admissible design
    if above is not None:
        reached = search  # the search at that amplitude; the next one goes on from it
        for _ in range(AMPLITUDE_HALVINGS):
            middle = round(0.5 * (top + above), 6)
            knobs = reached.last_good()
            tried, at = calibrated(middle, knobs, budget=HALVING_DESIGNS, probe=False)
            if tried.kept is None:
                above = middle
                continue
            reached, top = tried, middle
            # a larger amplitude is not always a larger illumination: the design is chosen by it
            if tried.kept["pooled"].sensing_gain >= search.kept["pooled"].sensing_gain:
                search, first, factor = tried, at, middle
    seconds = time.perf_counter() - begin
    pooled = search.kept["pooled"]
    return {
        "feasible": True,
        "gs": pooled.sensing_gain / scn.n**2,
        "min_sindr_db": _db(pooled.sindr.min()),
        "min_rate": pooled.min_rate,
        "amplitude_factor": factor,
        "amplitude_resolution": None if above is None else round(above - top, 6),
        "converged": bool(pooled.feasible),
        "obo_db": _db(1.0 / pooled.a_out**2),
        "dc_load": float(pooled.a_out),
        "dc_load_rms": float(pooled.a_out),
        "blocks": ce_blocks,
        "n_symbols": ce_symbols,
        "block_sindr_db": [_db(b.sindr.min()) for b in pooled.blocks],
        **_single_blocks(scn, pooled),
        "violation": float(max(b.info["violation"] for b in pooled.blocks)),
        "shaped": shaped_blocks(scn, pooled, emission),
        "seconds": time.perf_counter() - begin,
        **_calibration_records(gamma, rule, trials, first + search.shown, True, seconds),
    }, latest["limited"]


def point(
    scn: Scenario,
    gamma_db: float,
    limits: DriveLimits | None = None,
    backoff_points: int = 14,
    margin_grid_db=DEFAULT_MARGIN_GRID_DB,
    dc_caps=(),
    ce_blocks: int = 3,
    ce_symbols: int = 256,
    shaped_symbols: int = 2048,
    seed: int = 0,
    designs=("D0", "D1", "D1c", "D2", "D3", "D4"),
) -> dict:
    """Every design at the SINDR target ``gamma_db`` (same target for all users).

    ``limits`` are the drive limits (default: from the reference leakage limit). ``D1c`` is the
    ideal-amplifier design at ``limits.p_out_max``, the largest per-element output power that D2,
    D3 or D4 can have within the drive limits: an upper bound for these three designs (not for
    clipped signals, see :class:`DriveLimits`). ``D1g`` is the same at the largest output power
    of a Gaussian signal at its drive cap: the upper bound for D2 and D3 alone. The record of an
    infeasible bound says whether the infeasibility is certified (``"infeasible_certified"``);
    the designs below it are then skipped with the reason ``"upper bound infeasible"``, or
    ``"upper bound not solved (undecided)"`` if the certificate proves nothing.
    ``dc_caps`` adds, for D2, D3 and D4, operating points whose DC load (mean output envelope
    over the elements, class-B law) is limited; for D4 the cap sets the envelope amplitude. Returns
    ``{"gamma_db", "limits", "designs": {name: record}}``; records of capped points are named
    like ``"D3@dc0.70"``.

    *Calibration.* D2, D3 and D4 are made to meet the target, and an error-vector magnitude among
    the rules (``limits.emission.evm_max``), as measured after pulse shaping, separately for every
    DC cap (:class:`_Calibration`). ``"feasible"`` means that they do in the calibration
    measurement: for D2 and D3 on a block of ``EVM_BLOCK * shaped_symbols`` symbols drawn from
    the seed ``[seed, EVM_STREAM]`` (:func:`calibration_values`), for D4 on the blocks it consists
    of, where its amplitude may be lowered (:func:`_constant_envelope`). D4 at a DC cap starts from
    the blocks of the design without a cap, so that its record does not depend on the other caps.
    ``"shaped"`` of D2 and D3
    is the shorter block of the seed ``seed``; its values scatter around those of the calibration
    and can miss the target or the rule. ``"gs"`` and ``"min_sindr_db"`` are symbol-rate values:
    the latter lies below the target where pulse shaping raises the SINDR (D2, D3), above it for
    D4. ``"calibration"`` holds the target, the aim and the measured value of the design (dB), and
    one entry per design made, and whether the design lies in the windows of the calibration
    (``"in_window"``). A window counts only where its knob acts: a design that exceeds its own aim
    is in the window however far above the target it measures (D2 under the rule can lie several
    decibels above it), and one that stays below its own limit however far below the rule.
    ``"evm"``, with the rule, is the counterpart for the error-vector magnitude. Infeasible records
    have the reason ``"error-vector magnitude rule"`` or ``"SINDR target after pulse shaping"``, or
    none if the designs neither reach the target in their own model nor come close to it as
    measured; they mean that no admissible design was found within the budget. The kept D2 is a
    candidate of D3, whose record is that of the admissible design with the largest illumination:
    ``"taken"`` says whether it is one of its own ("D3") or that D2 ("D2"). In the second case
    ``"calibration"`` and ``"evm"`` hold the aim, the limit and the measured values of the D2, but
    the entries of the designs made for D3. The bounds D0, D1, D1c and D1g know neither the rule
    nor the pulse shaping: they hold for the target at symbol rate.
    """
    limits = drive_limits(scn.amp) if limits is None else limits
    gamma = float(10.0 ** (gamma_db / 10.0))
    out = {
        "gamma_db": float(gamma_db),
        "limits": {
            "label": limits.label,
            "gauss_drive_db": _db(limits.p_gauss),
            "ce_obo_db": _db(1.0 / limits.a_out**2),
            "p_out_max": limits.p_out_max,
            "p_out_gauss_shaped": limits.p_out_gauss_shaped,
            "p_out_ce_shaped": limits.p_out_ce_shaped,
        },
        "designs": {},
    }
    rec = out["designs"]
    if "D0" in designs:
        rec["D0"], _ = _ideal(scn, gamma, "total")
    rec["D1"], w1 = _ideal(scn, gamma, "per_element")
    w1c = None
    if w1 is not None:
        rec["D1c"], w1c = _ideal(scn, gamma, "per_element", limits.p_out_max)
        # the bound for the Gaussian designs alone: no element of D2 or D3 can radiate more
        # than a Gaussian signal at the drive cap does
        p_gauss_out = largest_gaussian_output(scn.amp, limits.p_gauss)
        if p_gauss_out < limits.p_out_max * (1 - 1e-9):
            rec["D1g"], _ = _ideal(scn, gamma, "per_element", p_gauss_out)
        elif "D1c" in rec:
            rec["D1g"] = dict(rec["D1c"])
    if w1c is None:  # nothing below D1c can meet the target if the certificate proves it for D1c
        failed = rec.get("D1c", rec["D1"])
        proven = failed["infeasible_certified"]
        reason = "upper bound infeasible" if proven else "upper bound not solved (undecided)"
        for name in designs:
            if name not in ("D0", "D1", "D1c"):
                rec[name] = {"feasible": False, "reason": reason}
        return out
    rule = None if limits.emission is None else limits.emission.evm_max
    table, seconds, memos = None, 0.0, {}
    if "D2" in designs or "D3" in designs:
        start = time.perf_counter()
        grid = backoff_grid(scn.amp, limits.p_gauss, backoff_points)

        def search(aim, **kwargs):
            return best_backoff(
                scn,
                aim,
                grid,
                margin_grid_db,
                rel_tol=SINDR_SLACK,
                p_drive_max=limits.p_gauss,
                memo=memos.setdefault(aim, {}),
                **kwargs,
            )[2]

        table = search(gamma, refine_dc_caps=dc_caps)
        seconds = time.perf_counter() - start

    def measured(w, ev):
        sindr, evm = calibration_values(scn, w, shaped_symbols, seed)
        return {
            "ok": True,
            "sindr_model": ev.sindr.min(),
            "sindr": sindr,
            "evm_model": ev.evm.max(),
            "evm": evm,
            "gs": ev.sensing_gain / scn.n**2,
        }

    def calibrated(design):
        """``(kept design or None, entries of its record)``."""
        start = time.perf_counter()
        found = _Calibration(gamma, rule, design).run()
        spent = time.perf_counter() - start
        kept = found.kept
        return kept, _calibration_records(
            gamma, rule, found.trials, found.shown, kept is not None, spent
        )

    def backoff_calibrated(cap):
        """D2 after calibration; its first design is that of the search for all caps."""

        def design(aim, evm_max):
            if aim == gamma and evm_max is None:
                got = pick(table, cap)
            else:
                own = search(aim, dc_cap=cap, only_dc_cap=cap is not None, evm_max=evm_max)
                got = pick(own, cap)
            return got and measured(got["result"].w, got["evaluation"]) | {"row": got}

        return calibrated(design)

    def aware_calibrated(cap, starts, d2, d2_entries):
        """The record of D3 after calibration and the precoder of its first design.

        The first design starts from ``starts``, the others from the last one, the calibrated D2
        (``d2``, with the entries of its record) and the scaled bounds. The D2 meets every
        requirement of D3; it is taken if no own design illuminates at least as much.
        """
        made, tries = [], []
        own_effort = ("designs", "seconds", "trials")  # these stay those of the calibration of D3

        def design(aim, evm_max):
            begin = starts
            if made:
                begin = [("D3", made[-1][0].w), *starts[1:]]
                begin[1:1] = [] if d2 is None else [("D2", d2["row"]["result"].w)]
            best, tried = _best_amplifier_aware(scn, aim, begin, limits, cap, evm_max)
            tries.append(tried)
            if best is None:
                return None
            made.append(best)
            return measured(best[0].w, best[1]) | {"best": best, "tried": tried}

        kept, entries = calibrated(design)
        spent = entries["calibration"]["seconds"]
        free = made[0][0].w if made else None
        taken = "D3"
        if d2 is not None and (kept is None or d2["gs"] > kept["gs"]):
            taken, row = "D2", d2["row"]
            kept = {"best": (row["result"], row["evaluation"], "D2"), "tried": tries[-1]}
            entries = {
                name: entries[name] | {k: v for k, v in block.items() if k not in own_effort}
                for name, block in d2_entries.items()
            }
        if kept is None:
            failed = {"feasible": False, "taken": None, "starts": tries[-1], "seconds": spent}
            return failed | entries, free
        rec, _ = _amplifier_aware_record(
            scn, gamma, kept["best"], kept["tried"], limits, spent, shaped_symbols, seed
        )
        return rec | {"feasible": True, "taken": taken} | entries, free

    w3_free = blocks_free = None
    for cap in [None, *dc_caps]:
        tag = "" if cap is None else f"@dc{cap:.2f}"
        kept = None
        if table is not None:
            kept, entries = backoff_calibrated(cap)
            spent = seconds + entries["calibration"]["seconds"]
        if "D2" in designs:
            rec["D2" + tag] = {"feasible": False, "seconds": spent} | entries
            if kept is not None:
                row = kept["row"]
                rec["D2" + tag] = _evaluated(
                    scn,
                    row["evaluation"],
                    row["result"].w,
                    gamma,
                    limits,
                    spent,
                    shaped_symbols,
                    seed,
                    design_backoff_db=row["backoff_db"],
                    design_margin_db=row["margin_db"],
                    **entries,
                ) | {"feasible": True}
        if "D3" in designs:
            row = pick(table, cap)
            starts = [("D2", None if row is None else row["result"].w), ("D1c", w1c)]
            if cap is None:
                starts.append(("D1c x 0.7", 0.7 * w1c))
            else:
                starts.append(("D3 scaled", None if w3_free is None else cap * w3_free))
                starts.append(("D1c scaled", cap * w1c))
            rec["D3" + tag], w3 = aware_calibrated(cap, starts, kept, entries)
            if cap is None:
                w3_free = w3
        if "D4" in designs:
            a_out = limits.a_out if cap is None else min(cap, limits.a_out)
            rec["D4" + tag], blocks = _constant_envelope(
                scn, gamma, a_out, w1c, ce_blocks, ce_symbols, seed, limits.emission, blocks_free
            )
            if cap is None:
                blocks_free = blocks
    return out


def max_min(
    scn: Scenario,
    limits: DriveLimits | None = None,
    backoff_points: int = 14,
    ce_blocks: int = 3,
    ce_symbols: int = 256,
    seed: int = 0,
) -> dict:
    """Largest common SINDR each design can give when sensing is ignored (dB).

    ``D1c`` bounds D2, D3 and D4, and ``D1g`` bounds D2 and D3, as in :func:`point`: the distance
    of D2 from ``D1g`` is the largest gain in reachable SINDR of any amplifier-aware optimisation
    of a Gaussian linear precoder.
    """
    limits = drive_limits(scn.amp) if limits is None else limits
    out = {}
    w_lin = {}
    for name, hardware, p_elem in (
        ("D0", "total", 1.0),
        ("D1", "per_element", 1.0),
        ("D1c", "per_element", limits.p_out_max),
        ("D1g", "per_element", largest_gaussian_output(scn.amp, limits.p_gauss)),
    ):
        res = solve_first_order(scn, None, hardware, p_elem=p_elem)
        out[name] = _db(res.value)
        w_lin[name] = res.w
    best = -np.inf
    for backoff_db in backoff_grid(scn.amp, limits.p_gauss, backoff_points):
        res = solve_first_order(scn, None, "per_element", p_elem=10.0 ** (-backoff_db / 10.0))
        w_in, _ = compensate_drive(scn.amp, res.w, limits.p_gauss)
        best = max(best, float(evaluate(scn, w_in).sindr.min()))
    out["D2"] = _db(best)
    res = solve_first_order(scn, None, "amplifier", w0=w_lin["D1c"], p_drive_max=limits.p_gauss)
    # an element the solver left above the drive cap is scaled back, so that D1g bounds the value
    drive = np.sum(np.abs(res.w) ** 2, axis=1, keepdims=True)
    w3 = res.w * np.sqrt(limits.p_gauss / np.maximum(drive, limits.p_gauss))
    out["D3"] = _db(evaluate(scn, w3).sindr.min())
    pooled = solve_blocks(
        scn,
        None,
        ce_blocks,
        ce_symbols,
        np.random.default_rng(seed),
        a_out=limits.a_out,
        w_init=w_lin["D1c"],
    )
    out["D4"] = _db(pooled.sindr.min())
    return out
