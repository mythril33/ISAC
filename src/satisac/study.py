"""All designs at one operating point, as plain numbers that can be stored as JSON.

Sensing gains are reported as a fraction of ``N**2`` (the illumination of one coherent beam
with every element at saturation); powers are in units of the per-element saturation power.
Every amplifier-limited record carries two evaluations: the symbol-rate one the designs are
made with, and ``"shaped"``, the same transmit signal after root-raised-cosine shaping at
eight samples per symbol (matched-filter SINDR, in-band illumination, leakage ratio). Its key
``"sensing"`` holds the record of :func:`satisac.detect.sensing_record`: what a sensing receiver
can explain of the waveform, per sensing direction; powers there are not divided by ``N**2``.

*Modulation quality.* If the rules of the drive limits hold an error-vector magnitude, the designs
D2, D3 and D4 of :func:`point` meet it as measured after pulse shaping. The designs know a
symbol-rate value of it only, which reads higher for D2 and D3 because part of the distortion falls
outside the matched filter; the limit on that value is therefore calibrated for every operating
point (:func:`_meet_evm_rule`), and the record holds the calibration under ``"evm"``.
"""

import time
from dataclasses import dataclass, replace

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
EVM_AIM = 0.99  # share of the error-vector-magnitude rule the calibration aims at
EVM_CLOSE = 0.02  # a design this close (relative) below the rule ends the calibration
EVM_DESIGNS = 3  # largest number of designs with a limit on the error-vector magnitude
EVM_STREAM = 20261223  # second entry of the seed of the calibration block of D2 and D3
EVM_BLOCK = 8  # length of that block in units of the block of the report
EVM_REASON = "error-vector magnitude rule"  # of a record without an admissible design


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


def _block_drive(scn: Scenario, pooled) -> tuple[np.ndarray, np.ndarray]:
    """Amplifier inputs (N, L) of the blocks of a constant-envelope design, and their symbols."""
    y = np.concatenate([b.y for b in pooled.blocks], axis=1)
    sym = np.concatenate([b.symbols for b in pooled.blocks], axis=1)
    r_in = drive_for_amplitude(scn.amp, pooled.a_out)
    return r_in * y / pooled.a_out, sym


def shaped_blocks(scn: Scenario, pooled, emission=None) -> dict:
    """Pulse-shaped evaluation of the blocks of a constant-envelope design."""
    return _shaped(scn, *_block_drive(scn, pooled), emission)


def calibration_evm(scn: Scenario, w: np.ndarray, n_symbols: int, seed: int) -> float:
    """Pulse-shaped error-vector magnitude (largest over the users) on the calibration block.

    The block has ``EVM_BLOCK * n_symbols`` symbols from the seed ``[seed, EVM_STREAM]``,
    normalised as those of :func:`linear_cfr`; the reported record of :func:`shaped_linear` has
    ``n_symbols`` symbols from ``seed``. The distortion has heavy tails: over blocks of 2048
    symbols the value scatters by 2 to 4 % (standard deviation, 64 elements), more than the
    calibration tolerates, and over the longer block by less than 1 %.
    """
    rng = np.random.default_rng([seed, EVM_STREAM])
    s = _normalised_block(w.shape[1], EVM_BLOCK * n_symbols, rng)
    return float(waveform.evaluate_block(scn, w @ s, s[: scn.k], streams=s).evm.max())


def _next_evm_limit(points, aim: float) -> float:
    """Design limit expected to give the measured value ``aim``.

    ``points`` are the pairs (design limit, measured value) so far, the first one with the value of
    the free design in place of a limit. After one design the measured value is taken as
    proportional to the limit. After more, a straight line through the squares (error powers) of
    the last two is used: pulse shaping adds an error power to a constant-envelope design that does
    not fall with the limit, and proportional steps would approach the rule too slowly from above.
    A line whose slope is not within a factor of two of the proportional one is not trusted, and
    the proportional step is taken.
    """
    (limit, measured) = points[-1]
    if len(points) > 1:
        before, measured_before = points[-2]
        run, rise = limit**2 - before**2, measured**2 - measured_before**2
        slope = rise / run if run != 0.0 else 0.0
        if 0.5 <= slope * (limit / measured) ** 2 <= 2.0:
            square = limit**2 + (aim**2 - measured**2) / slope
            if square > 0.0:
                return float(np.sqrt(square))
    return float(limit * aim / measured)


def _meet_evm_rule(rule: float, design) -> tuple[dict | None, dict]:
    """Design under a rule on the pulse-shaped error-vector magnitude (a ratio).

    ``design(limit)`` makes a design whose own value of the error-vector magnitude is at most
    ``limit`` (None: no limit) and returns None if it finds none, or a dictionary with ``ok``
    (it meets the other requirements), ``model_max`` (its own value), ``measured`` (the value
    after pulse shaping), both the largest over the users, and ``gs`` (its illumination).

    The first design has no limit; if it meets the rule it is kept, and the rule does not bind.
    Otherwise the limit is set to the design's own value times ``EVM_AIM * rule / measured`` and
    the design is repeated with new limits (:func:`_next_evm_limit`). This ends with a design that
    measures within ``EVM_CLOSE`` below the rule, when no design is found, or after
    ``EVM_DESIGNS`` designs. The design with the largest illumination among those that measure at
    most ``rule`` is kept.

    Returns ``(design or None, record)``. The record holds ``rule``, ``binding``, the
    ``design_limit``, ``model_max`` and ``calibration_measured`` of the kept design, and one entry
    per design under ``trials``. If no design is kept, the three values are those of the design
    with the smallest measured value (None if there is no design at all).
    """
    trials, made = [], []

    def attempt(limit):
        got = design(limit)
        trial = {"design_limit": limit, "model_max": None, "measured": None, "gs": None}
        if got is not None:
            trial |= {k: float(got[k]) for k in ("model_max", "measured", "gs")}
        fine = got is not None and bool(got["ok"])
        trial["admissible"] = fine and trial["measured"] <= rule
        trials.append(trial)
        made.append(got)
        return trial if fine else None

    trial = attempt(None)
    binding = trial is not None and not trial["admissible"]
    if binding:
        points = [(trial["model_max"], trial["measured"])]
        for _ in range(EVM_DESIGNS):
            limit = _next_evm_limit(points, EVM_AIM * rule)
            trial = attempt(limit)
            if trial is None:
                break
            if trial["admissible"] and trial["measured"] >= (1.0 - EVM_CLOSE) * rule:
                break
            points.append((limit, trial["measured"]))
    admissible = [i for i, t in enumerate(trials) if t["admissible"]]
    if admissible:
        shown = max(admissible, key=lambda i: trials[i]["gs"])
        kept = made[shown]
    else:
        there = [i for i, t in enumerate(trials) if t["measured"] is not None]
        shown = min(there, key=lambda i: trials[i]["measured"], default=0)
        kept = None if binding else made[0]
    record = {
        "rule": float(rule),
        "binding": binding,
        "design_limit": trials[shown]["design_limit"],
        "model_max": trials[shown]["model_max"],
        "calibration_measured": trials[shown]["measured"],
        "trials": trials,
    }
    return kept, record


def _evaluated(scn, ev: Evaluation, w, gamma, limits, seconds, shaped_symbols, seed, **extra):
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
    (:func:`_best_amplifier_aware`). ``evm_max`` limits the symbol-rate error-vector magnitude;
    the rule of ``limits`` on the measured one is not enforced here but in :func:`point`.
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


def _constant_envelope(scn, gamma, a_out, w_init, ce_blocks, ce_symbols, seed, emission=None):
    """Record of D4. An error-vector magnitude among the rules of ``emission`` is enforced.

    It is measured on the designed blocks themselves: they are the design, and there is no other
    block to calibrate or to report it on. The amplitude stays at ``a_out``. Close to saturation
    the pulse-shaped envelope alone can then give more than the rule allows, whatever the residual
    at symbol rate is: "infeasible" is a statement about this amplitude, and a smaller one (a DC cap
    in :func:`point`) can meet the rule at the same target.
    """
    start = time.perf_counter()

    def design(evm_max=None):
        pooled = solve_blocks(
            scn,
            gamma,
            ce_blocks,
            ce_symbols,
            np.random.default_rng(seed),
            a_out=a_out,
            w_init=w_init,
            evm_max=evm_max,
        )
        ok = pooled.feasible
        if gamma is not None:
            ok = ok and bool(np.all(pooled.sindr >= gamma * (1 - SINDR_SLACK)))
        return pooled, bool(ok)

    def attempt(evm_max):
        pooled, ok = design(evm_max)
        return {
            "pooled": pooled,
            "ok": ok,
            "model_max": pooled.evm.max(),
            "measured": waveform.evaluate_block(scn, *_block_drive(scn, pooled)).evm.max(),
            "gs": pooled.sensing_gain / scn.n**2,
        }

    evm = {}
    if emission is None or emission.evm_max is None:
        pooled, ok = design()
    else:
        kept, record = _meet_evm_rule(emission.evm_max, attempt)
        evm = {"evm": record}
        if kept is None:
            seconds = time.perf_counter() - start
            return {"feasible": False, "reason": EVM_REASON, "seconds": seconds} | evm
        pooled, ok = kept["pooled"], kept["ok"]
    return {
        "feasible": ok,
        "gs": pooled.sensing_gain / scn.n**2,
        "min_sindr_db": _db(pooled.sindr.min()),
        "min_rate": pooled.min_rate,
        "obo_db": _db(1.0 / a_out**2),
        "dc_load": float(a_out),
        "dc_load_rms": float(a_out),
        "blocks": ce_blocks,
        "n_symbols": ce_symbols,
        "block_sindr_db": [_db(b.sindr.min()) for b in pooled.blocks],
        "violation": float(max(b.info["violation"] for b in pooled.blocks)),
        "shaped": shaped_blocks(scn, pooled, emission),
        "seconds": time.perf_counter() - start,
        **evm,
    }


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

    *Error-vector magnitude.* If it is among the rules (``limits.emission.evm_max``), D2, D3 and
    D4 are made to meet it as measured after pulse shaping, separately for every DC cap
    (:func:`_meet_evm_rule`), and their records hold the calibration under ``"evm"``. D2 and D3
    are measured for this on a block of ``EVM_BLOCK * shaped_symbols`` symbols drawn from the seed
    ``[seed, EVM_STREAM]`` (:func:`calibration_evm`) and reported on the shorter block of the seed
    ``seed``, so that the reported ``"evm_max"`` can exceed the rule by the scatter of that
    block; D4 is measured on the blocks it consists of. A target that no design meets together
    with the rule has the reason ``"error-vector magnitude rule"``. The bounds D0, D1, D1c and
    D1g do not know the rule.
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
    table, seconds, memo = None, 0.0, {}
    if "D2" in designs or "D3" in designs:
        start = time.perf_counter()
        grid = backoff_grid(scn.amp, limits.p_gauss, backoff_points)

        def search(**kwargs):
            return best_backoff(
                scn,
                gamma,
                grid,
                margin_grid_db,
                rel_tol=SINDR_SLACK,
                p_drive_max=limits.p_gauss,
                memo=memo,
                **kwargs,
            )[2]

        table = search(refine_dc_caps=dc_caps)
        seconds = time.perf_counter() - start

    def backoff_under_rule(cap, row):
        """D2 under the rule, from the row of the search without it: ``(row, record, seconds)``."""
        start = time.perf_counter()

        def attempt(evm_max):
            got = row
            if evm_max is not None:
                got = pick(search(dc_cap=cap, only_dc_cap=True, evm_max=evm_max), cap)
            if got is None:
                return None
            return {
                "row": got,
                "ok": True,
                "model_max": got["evaluation"].evm.max(),
                "measured": calibration_evm(scn, got["result"].w, shaped_symbols, seed),
                "gs": got["sensing_gain"] / scn.n**2,
            }

        kept, record = _meet_evm_rule(rule, attempt)
        seconds = time.perf_counter() - start
        return None if kept is None else kept["row"], record, seconds

    def aware_under_rule(cap, starts, d2_row):
        """D3 under the rule: ``(record, precoder of the design without the rule)``."""
        start = time.perf_counter()
        made, last_tried = [], []

        def attempt(evm_max):
            nonlocal last_tried
            begin = starts
            if evm_max is not None:
                begin = [("D3", made[-1][0].w)]
                begin += [("D2", d2_row["result"].w)] if d2_row is not None else []
                begin += starts[1:] if d2_row is not None else starts
            best, tried = _best_amplifier_aware(scn, gamma, begin, limits, cap, evm_max)
            last_tried = tried
            if best is None:
                return None
            made.append(best)
            return {
                "best": best,
                "tried": tried,
                "ok": True,
                "model_max": best[1].evm.max(),
                "measured": calibration_evm(scn, best[0].w, shaped_symbols, seed),
                "gs": best[1].sensing_gain / scn.n**2,
            }

        kept, record = _meet_evm_rule(rule, attempt)
        seconds = time.perf_counter() - start
        free = made[0][0].w if made else None
        if kept is None:
            rec = {"feasible": False, "starts": last_tried, "seconds": seconds}
            return rec | ({"reason": EVM_REASON} if made else {}) | {"evm": record}, free
        rec, _ = _amplifier_aware_record(
            scn, gamma, kept["best"], kept["tried"], limits, seconds, shaped_symbols, seed
        )
        return rec | {"evm": record}, free

    w3_free = None
    for cap in [None, *dc_caps]:
        tag = "" if cap is None else f"@dc{cap:.2f}"
        row = pick(table, cap) if table is not None else None
        kept, evm, more = row, {}, 0.0  # the row D2 keeps, with the calibration if there is a rule
        if table is not None and rule is not None:
            kept, record, more = backoff_under_rule(cap, row)
            evm = {"evm": record}
        if "D2" in designs:
            if kept is None:
                why = {} if row is None else {"reason": EVM_REASON}
                rec["D2" + tag] = {"feasible": False, "seconds": seconds + more} | why | evm
            else:
                rec["D2" + tag] = _evaluated(
                    scn,
                    kept["evaluation"],
                    kept["result"].w,
                    gamma,
                    limits,
                    seconds + more,
                    shaped_symbols,
                    seed,
                    design_backoff_db=kept["backoff_db"],
                    design_margin_db=kept["margin_db"],
                    **evm,
                )
        if "D3" in designs:
            starts = [("D2", None if row is None else row["result"].w), ("D1c", w1c)]
            if cap is None:
                starts.append(("D1c x 0.7", 0.7 * w1c))
            else:
                starts.append(("D3 scaled", None if w3_free is None else cap * w3_free))
                starts.append(("D1c scaled", cap * w1c))
            if rule is None:
                rec["D3" + tag], w3 = _amplifier_aware(
                    scn, gamma, starts, limits, shaped_symbols, seed, cap
                )
            else:
                rec["D3" + tag], w3 = aware_under_rule(cap, starts, kept)
            if cap is None:
                w3_free = w3
        if "D4" in designs:
            a_out = limits.a_out if cap is None else min(cap, limits.a_out)
            rec["D4" + tag] = _constant_envelope(
                scn, gamma, a_out, w1c, ce_blocks, ce_symbols, seed, limits.emission
            )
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
