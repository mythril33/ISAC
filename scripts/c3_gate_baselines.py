"""Gate G1 of DEC-51 for candidate C3: is the baseline strong enough?

    uv run python scripts/c3_gate_baselines.py --work DIR [--out results/c3/gate]
        [--layouts stored random_1 ...] [--seconds S] [--render]

Question: in the main Ku case, at the three middle targets, with given amplifiers and no DC cap,
does the amplifier-aware design D3 still illuminate at least 0.5 dB more than the best of the
baselines below, which do not model the distortion of the array but have more freedom than D2?
Writes g1.json and G1.md; every number of the text is read from the json, and ``--render`` writes
the text again without computing.

*Layouts.* Five: the stored one, and four drawn here with the seed 20261225. Rule, fixed before the
first run on a drawn layout. The cell, the array, the terminal, the number of users (four) and the
sensing direction are those of the scenario; the sensing direction is given relative to the cell
centre, (0.75, -0.9) beamwidths, and does not move. The users of a layout are drawn uniformly in
the disc around the cell centre whose radius is the user spacing of the scenario, 1.5 half-power
beamwidths in direction cosines: the stored users lie at its centre and on its edge. A draw of four
is accepted if every two users are at least 1.2 beamwidths apart (0.8 times the spacing of the
scenario, where the smallest distance is 1.5) and is otherwise drawn again as a whole. The four
layouts come one after the other from ``numpy.random.default_rng(20261225)``. Nothing but the
distances decides on a draw, and no layout is replaced because of its result: a target that no
design reaches there counts as missing.

*Verdict.* The gate holds if at each of the three targets the median over the layouts of D3 minus
the best baseline is at least 0.5 dB of illumination (symbol-rate value, the one behind the numbers
of DEC-51, Gaussian symbols). It fails if the median is below 0.5 dB at some target. A target that
D3 alone reaches counts as a difference above every number, one that only a baseline reaches as
one below. With fewer than three layouts at a target the gate is undecided, unless it already fails
at another target.

*What a baseline knows.* It optimises a linear precoder for amplifiers without distortion, like D2:
largest illumination for given SINDR targets and output power limits, a problem without local optima
(:class:`Linear`). The baselines are the designs of this one class, not all designs that could be
made without a model of the distortion. Like D2 they use the curve of a single element: its
compression is compensated, so that every element has the level the design asks for, and the drive
cap is turned into an output level; ``scalar`` also reads its distortion ratio from the curve. What
no baseline has is a model of the distortion of the array, that is of the directions it goes to.
Like D2 a baseline chooses its knobs by what the designs then measure. The knobs of D2 are one
back-off and one margin. Here they are

* ``users``: the common back-off, and for every user a target of its own and a floor on its own
  received power;
* ``taper``: a power limit of its own for every element, and one margin common to all users. The
  limits are kept symmetric about the array centre, which is a restriction: D3 has none, and drives
  opposite elements differently at some points. For symmetric limits the linear problem has a
  symmetric solution;
* ``scalar``: the back-off, and one distortion-to-signal ratio, read from the back-off and
  multiplied by one factor; the design treats this distortion as white over the elements, adds it to
  the noise of the users and keeps it below the error-vector rule at every user, with one margin
  on each of these two requirements, common to all users;
* ``both``: the limits of the elements together with the targets and floors of the users. The
  results of the other three are among its starting points.

*Search.* The knobs are moved in steps (:func:`climb`): every knob is changed a little, the design is
made again and measured, and a linear program within a trust region picks the next step. This is a
search on measured values, with the symbol-rate evaluator of the study standing in for the
measurement, exactly as in the back-off search of D2. ``both`` starts from the drive patterns of
:func:`patterns`: even, outer columns, outer rows or outer ring driven at the cap, the centre
driven at the cap, two random patterns, and the levels of D3. For the last one the output powers of
D3 are averaged over opposite elements; all patterns start with the common SINDR target and without
floors, so the received powers of D3 are not taken over. It still hands the baseline a result of the
amplifier-aware design, which can only narrow the difference.

*Calibration and measurement.* Every baseline passes the calibration of D2
(:class:`satisac.study._Calibration`: target and error-vector rule after pulse shaping on the
calibration block), starting from the aim and the limit D2 ended with, and gets its record from
the function that makes that of D2. The drive cap per element is that of D2. The D2 of the study is
always a candidate, so the best baseline is never below it, and so are the designs made for the DC
cap below, which are admissible without it as well. D2 and D3 come from the unchanged
functions of the study.

*DC power.* The same comparison is made at a DC load of at most 0.60 for D2, D3 and ``both``, and per
unit of DC power. *QPSK.* The final precoders are also driven by QPSK streams, unchanged. *Further
search.* ``both`` is searched again at every point, at the requirements its kept design was made for:
from this design, and from D3 with its targets and received powers. Where D3 drives opposite
elements more than 1 dB apart this is repeated without the symmetry, with a level of its own for
every element (:class:`Unpaired`): from D3, from the levels of D3 alone, and from the kept design
with random changes of its levels. These searches limit the penalty weight that a linear design
takes over from the one before (:class:`Renewed`); in :func:`climb` as used for the comparison it
can only grow, which can end a search early. None of these measures decides. QPSK for the drawn
layouts and the further search were added after the verdict was known; they leave the designs of
the comparison as they are.
"""

import argparse
import contextlib
import dataclasses
import functools
import hashlib
import inspect
import json
import os
import platform
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")  # before the first import of numpy
import c3_experiments as exp  # noqa: E402
import numpy as np  # noqa: E402
from scipy.optimize import linprog, minimize  # noqa: E402

from satisac import pa, scenarios, study, symbols, waveform  # noqa: E402
from satisac.designs.backoff import compensate_drive, linear_part_power  # noqa: E402
from satisac.designs.common import conjugate_beams  # noqa: E402
from satisac.evaluate import evaluate, evaluate_monte_carlo  # noqa: E402

CASE = "k8_vsat_p2_k4"
FRONT = ROOT / "results/c3/data" / f"front_{CASE}.json"
TARGETS_DB = (2.437, 4.437, 5.937)
GATE_DB = 0.5
LEAST_LAYOUTS = 3  # layouts with a value that a decision needs at a target
DRAWN = 4
LAYOUT_SEED = 20261225
RADIUS_BW = 1.5  # of the disc the users are drawn in
MIN_SPACING_BW = 1.2
LAYOUTS = ("stored", *(f"random_{i + 1}" for i in range(DRAWN)))
DC_CAP = 0.60
CONTROL_TOL_DB = 0.05  # that of DEC-48
VARIANTS = ("users", "taper", "scalar", "both")
NEAR_D2 = ("D2", "users", "taper", "scalar", "both, scaled")  # starting points that lie close
QPSK_SEEDS = (exp.SEED, 20261301, 20261302)  # those of the alphabet check
MC_SYMBOLS = 1 << 17

# search
FD_STEP = 0.05  # change of a knob (natural logarithm of a power) for its measured effect
FIRST_RADIUS, LARGEST_RADIUS, LEAST_RADIUS = 0.3, 0.7, 0.003  # trust region, same unit
STEPS, SCREEN_STEPS = 25, 6  # of the full search and of the short one that ranks the starts
KEPT_PATTERNS = 2  # drive patterns continued after the short search
LEAST_GAIN = 1e-4  # of the merit; two steps in a row below it end the search
MERIT = 3.0  # weight of the largest violation against the logarithm of the illumination
SCALAR_FACTORS = (1.0, 3.0, 9.0)  # of the distortion-to-signal ratio, where its search starts
AIM_SHARE = study.D3_AIM_SHARE * study.SINDR_SLACK  # where D2 ends and D3 aims within the tolerance


def _db(x) -> float:
    return float(10.0 * np.log10(x))


# --------------------------------------------------------------------------- layouts


def drawn_layouts(seed: int = LAYOUT_SEED, count: int = DRAWN, users: int = 4) -> np.ndarray:
    """User offsets from the cell centre in beamwidths, shape (count, users, 2); see the rule."""
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < count:
        radius = RADIUS_BW * np.sqrt(rng.random(users))
        angle = 2.0 * np.pi * rng.random(users)
        at = np.stack([radius * np.cos(angle), radius * np.sin(angle)], axis=1)
        if least_distance(at) >= MIN_SPACING_BW:
            out.append(at)
    return np.array(out)


def least_distance(at) -> float:
    gap = np.linalg.norm(at[:, None] - at[None], axis=-1)
    return float(np.min(gap[~np.eye(len(at), dtype=bool)]))


def case() -> dict:
    return json.loads(FRONT.read_text())


def scenario(spec: dict, layout: str):
    """The scenario of the case, with the users of ``layout``."""
    scn = exp._scenario(spec)
    if layout == "stored":
        return scn
    payload, terminal = scn.meta["payload"], scn.meta["terminal"]
    centre = scenarios.cell_centre(payload, scn.meta["elevation_deg"])
    at = drawn_layouts()[LAYOUTS.index(layout) - 1]
    users = centre + scn.meta["beamwidth_u"] * at
    gain = scenarios.user_gain(payload, terminal, users)
    return dataclasses.replace(scn, user_u=users, user_gain=gain)


def offsets(scn) -> dict:
    """Directions relative to the cell centre, in beamwidths."""
    centre = scenarios.cell_centre(scn.meta["payload"], scn.meta["elevation_deg"])
    users = (scn.user_u - centre) / scn.meta["beamwidth_u"]
    target = (scn.target_u[0] - centre) / scn.meta["beamwidth_u"]
    return {
        "users_bw": users.tolist(),
        "sensing_bw": target.tolist(),
        "least_user_distance_bw": least_distance(users),
        "sensing_to_nearest_user_bw": float(np.min(np.linalg.norm(users - target, axis=1))),
    }


# --------------------------------------------------------------------------- linear design


class Linear:
    """The design for amplifiers without distortion, with knobs per user and per element.

    Largest illumination of the sensing direction by a precoder W (rows: elements) subject to

    * ``signal_k >= exp(target_k) (interference_k + white_k + 1)`` and ``signal_k >= exp(floor_k)``,
    * output power of element n at most ``exp(level_n)``,

    where ``white_k`` is ``white[k]`` times the total radiated power (zero but for ``scalar``) and
    ``floor_k`` is then relative to it. In the covariances of the streams this is a convex problem;
    it is solved in the precoder by an augmented Lagrangian, as
    :func:`satisac.designs.firstorder.solve_first_order`, which takes one power limit for all
    elements and no floors. ``solves`` counts the designs made.

    *Symmetry.* Steering vectors take conjugate values at elements opposite to each other about the
    array centre. If the levels are symmetric, exchanging and conjugating the rows of a solution
    gives a solution, and so does the mean of their covariances. The solver works on precoders
    with this symmetry: half of the rows, and real gains towards all directions.
    """

    def __init__(self, scn):
        if scn.t != 1:
            raise ValueError("one sensing direction expected")
        self.n, self.k, self.s = scn.n, scn.k, scn.n_streams
        self.hh, self.a = scn.hh, scn.a_target[0]
        self.half = self.n // 2
        rows = np.vstack([self.hh, self.a.conj()])
        if self.n % 2 or not np.allclose(rows, rows[:, ::-1].conj()):
            raise ValueError("the array and the channels must be symmetric about the array centre")
        rows = rows[:, : self.half]
        self.rows = 2.0 * np.concatenate([rows.real, -rows.imag], axis=1)  # users, then sensing
        self.solves = 0

    def symmetric(self, w) -> np.ndarray:
        """The symmetric precoder next to ``w``; the phase of a stream has no effect."""
        mirrored = w[::-1].conj()
        turn = np.exp(-0.5j * np.angle(np.sum(mirrored.conj() * w, axis=0)))
        return 0.5 * (w * turn + (w * turn)[::-1].conj())

    def _lagrangian(self, x, lam, rho, rows, target, floor, white, power):
        """Value, gradient and constraints; ``x`` holds the scaled precoder and the epigraph."""
        k, half, on = self.k, self.half, self._on
        w = x[:-1].reshape(2 * half, self.s)
        gains = rows @ w
        p = gains * gains
        signal = p[on]
        squares = np.einsum("ij,ij->i", w, w)
        p_in = squares[:half] + squares[half:]
        sums = p.sum(axis=1)
        any_white = white is not None
        noise = sums[:k] - signal + 1.0
        g = np.empty(2 * k + 1 + half)
        g[k + 1 : 2 * k + 1] = floor - np.log(signal)
        if any_white:
            total = 2.0 * float(power @ p_in)
            noise += white * total
            g[k + 1 : 2 * k + 1] += np.log(white * total)
        g[0] = x[-1] - sums[k] / self.n**2
        g[1 : k + 1] = target + np.log(noise) - np.log(signal)
        g[2 * k + 1 :] = p_in - 1.0
        m = np.maximum(0.0, lam + rho * g)
        value = -x[-1] + (m @ m - lam @ lam) / (2.0 * rho)
        per_noise = m[1 : k + 1] / noise
        weight = np.empty_like(gains)
        weight[:k] = per_noise[:, None]
        weight[on] = -(m[1 : k + 1] + m[k + 1 : 2 * k + 1]) / signal
        weight[k] = -m[0] / self.n**2
        row = m[2 * k + 1 :]
        if any_white:
            row = row + 2.0 * power * (per_noise @ white + m[k + 1 : 2 * k + 1].sum() / total)
        out = np.empty_like(x)
        grad = rows.T @ (weight * gains) + np.concatenate([row, row])[:, None] * w
        out[:-1] = 2.0 * grad.ravel()
        out[-1] = -1.0 + m[0]
        return value, out, g

    @functools.cached_property
    def _on(self):
        return np.arange(self.k), np.arange(self.k)

    def solve(self, level, target, floor, start, warm=None, white=None, quick=False):
        """``(precoder, (multipliers, penalty), largest violation)`` from the precoder ``start``.

        ``level`` must be symmetric about the array centre.
        """
        self.solves += 1
        half = self.half
        tol, value_tol, inner = (1e-4, 1e-4, 100) if quick else (1e-5, 1e-6, 400)
        level = np.asarray(level, dtype=float)
        if not np.allclose(level, level[::-1], atol=1e-9):
            raise ValueError("the element levels must be symmetric about the array centre")
        power = np.exp(level[:half])
        root = np.sqrt(power)
        both = np.concatenate([root, root])
        data = (self.rows * both, target, floor, white, power)
        w = self.symmetric(start)[:half]
        x = np.append((np.concatenate([w.real, w.imag]) / both[:, None]).ravel(), 0.0)
        g = self._lagrangian(x, np.zeros(2 * self.k + 1 + half), 1.0, *data)[2]
        x[-1] = -g[0]
        lam, rho = (np.zeros_like(g), 10.0) if warm is None else warm
        before, last = np.inf, None
        for _ in range(40):
            x = minimize(
                lambda x, lam=lam, rho=rho: self._lagrangian(x, lam, rho, *data)[:2],
                x,
                jac=True,
                method="L-BFGS-B",
                options={"maxiter": inner, "maxcor": 30, "ftol": 1e-14, "gtol": 1e-9},
            ).x
            g = self._lagrangian(x, lam, rho, *data)[2]
            violation = float(np.max(np.maximum(g, 0.0)))
            lam = np.maximum(0.0, lam + rho * g)
            settled = last is not None and abs(x[-1] - last) <= value_tol * (1.0 + abs(x[-1]))
            if violation <= tol and settled:
                break
            if violation > 0.25 * before and violation > tol:
                rho = min(5.0 * rho, 1e7)
            before, last = violation, x[-1]
        x = x[:-1].reshape(2 * half, self.s) * both[:, None]
        w = x[:half] + 1j * x[half:]
        return np.concatenate([w, w[::-1].conj()]), (lam, rho), violation


# --------------------------------------------------------------------------- search of the knobs


@dataclasses.dataclass
class Seen:
    """A design through the amplifiers: what its knobs are judged by."""

    w: np.ndarray  # wanted output
    w_in: np.ndarray  # input precoder
    ev: object
    log_gs: float
    slack: np.ndarray  # logarithms; negative where a requirement is missed

    @property
    def merit(self):
        return self.log_gs - MERIT * max(0.0, -float(self.slack.min()))

    @property
    def ok(self):
        return bool(self.slack.min() >= -5e-4)


class Bench:
    """Requirements at one operating point, and the measurement of a design against them.

    The SINDR ``aim`` is met within the tolerance of the study, at the place inside it where D2
    ends and D3 aims; ``evm_max`` (None: no limit) and ``cap`` as for D2. The slack accepted at the
    end is 5e-4 in the logarithm of a power ratio, within the slack the study gives to D3.
    """

    def __init__(self, scn, limits, aim, evm_max=None, cap=None):
        self.scn, self.p_drive = scn, limits.p_gauss
        self.aim, self.evm_max, self.cap = aim, evm_max, cap
        self.top = float(np.log(linear_part_power(scn.amp, np.asarray(limits.p_gauss))))

    @functools.cached_property
    def ratios(self):
        """Distortion-to-signal ratio of one element against its linear output power (logarithms)."""
        drives = self.p_drive * 10.0 ** (np.linspace(-30.0, 0.0, 601) / 10.0)
        useful = linear_part_power(self.scn.amp, drives)
        return np.log(useful), np.log(pa.output_power(self.scn.amp, drives) / useful - 1.0)

    def white(self, linear, level, factor):
        """Distortion a user receives per unit of radiated power, if it is white; logarithms in."""
        ratio = np.exp(np.interp(level[0], *self.ratios) + factor)
        return ratio * np.abs(linear.hh[:, 0]) ** 2

    def __call__(self, w) -> Seen:
        w_in, _ = compensate_drive(self.scn.amp, w, self.p_drive)
        ev = evaluate(self.scn, w_in)
        slack = [np.log(ev.sindr / self.aim) + AIM_SHARE]
        if self.evm_max is not None:
            slack.append(2.0 * np.log(self.evm_max / ev.evm))
        if self.cap is not None:
            slack.append([np.log(self.cap / ev.dc_load)])
        gs = float(np.log(ev.sensing_gain / self.scn.n**2))
        return Seen(w, w_in, ev, gs, np.concatenate(slack))


NO_FLOOR = -50.0  # logarithm of a received power that never binds


def natural_knobs(linear, bench, w, mode: str, factor: float) -> np.ndarray:
    """Levels, targets, floors and the factor that a design meets with equality.

    The logarithms of all; levels per element, targets and floors per user. A knob common to all
    users takes the value of the worst one. ``factor`` stays as it is (``scalar`` alone has it).
    """
    power = np.abs(linear.hh @ w) ** 2
    signal = np.diag(power[:, : linear.k])
    p = np.sum(np.abs(w) ** 2, axis=1)
    level = np.minimum(np.log(p), bench.top)
    level = 0.5 * (level + level[::-1])  # equal but for rounding
    noise, least = power.sum(axis=1) - signal + 1.0, np.log(signal)
    if mode == "scalar":
        level = np.full(linear.n, min(np.log(p.max()), bench.top))
        white = bench.white(linear, level, factor) * p.sum()
        noise, least = noise + white, least - np.log(white)
    target = np.log(signal / noise)
    if mode == "taper":
        least = np.full(linear.k, NO_FLOOR)
    if mode in ("taper", "scalar"):
        target, least = np.full(linear.k, target.min()), np.full(linear.k, least.min())
    return np.concatenate([level, target, least, [factor]])


def directions(linear, mode: str) -> tuple[np.ndarray, np.ndarray]:
    """``(free, one-sided)`` changes of the knobs, one per row.

    Free: element levels, all together (``users``, ``scalar``) or pairwise symmetric about the
    centre; searched in both directions by the effect of a lower level. One-sided: more target,
    more floor or less of both for a user (less of one alone changes nothing while the other
    holds); the same for all users together (``taper``: without floors) and, for ``scalar``, more
    and less of the factor.
    """
    n, k = linear.n, linear.k
    eye = np.eye(n + 2 * k + 1)
    targets, floors = eye[n : n + k], eye[n + k : n + 2 * k]
    if mode in ("users", "scalar"):
        free = eye[:n].sum(axis=0)[None]
    else:
        free = np.array([eye[i] + eye[n - 1 - i] for i in range(n // 2)])
    if mode in ("taper", "scalar"):
        targets, floors = targets.sum(axis=0)[None], floors.sum(axis=0)[None]
    if mode == "taper":
        return free, np.concatenate([targets, -targets])
    one_sided = [targets, floors, -(targets + floors)]
    if mode == "scalar":
        one_sided += [eye[-1:], -eye[-1:]]
    return free, np.concatenate(one_sided)


def climb(linear, bench, start, mode: str, steps: int = STEPS, factor: float = 0.0):
    """Best design found from the precoder ``start`` by moving the knobs of ``mode``; see above.

    Returns the last design; its merit never falls below that of the design for the knobs of the
    start.
    """
    free, one_sided = directions(linear, mode)
    n, k = linear.n, linear.k

    def make(knobs, w, warm, quick=False):
        parts = knobs[:n], knobs[n : n + k], knobs[n + k : n + 2 * k]
        white = bench.white(linear, knobs[:n], knobs[-1]) if mode == "scalar" else None
        return linear.solve(*parts, w, warm, white=white, quick=quick)

    knobs = natural_knobs(linear, bench, start, mode, factor)
    w, warm, _ = make(knobs, start, None)
    at, radius, small = bench(w), FIRST_RADIUS, 0
    for _ in range(steps):
        rows = []
        for change in (*-free, *one_sided):
            seen = bench(make(knobs + FD_STEP * change, at.w, warm, quick=True)[0])
            rows.append(np.append(seen.log_gs - at.log_gs, seen.slack - at.slack) / FD_STEP)
        rows = np.array(rows)
        rows[: len(free)] *= -1.0  # effect of a higher level
        room = np.array([np.min((bench.top - knobs)[:n][d[:n] > 0]) for d in free])
        # one more variable, the shortfall that remains
        rise = np.append(rows[:, 0], -10.0)
        lhs = np.column_stack([-rows[:, 1:].T, -np.ones(at.slack.size)])

        def plan(slack, radius, rise=rise, lhs=lhs, room=room):
            box = [(-radius, max(0.0, min(r, radius))) for r in room]
            box += [(0.0, radius)] * len(one_sided) + [(0.0, None)]
            return linprog(-rise, A_ub=lhs, b_ub=slack, bounds=box, method="highs").x[:-1]

        better = None
        while radius >= LEAST_RADIUS and better is None:
            step = plan(at.slack, radius)
            trial = None
            for _ in range(3):  # the step, and at most two corrections for its curvature
                wanted = knobs + step @ np.concatenate([free, one_sided])
                source = (at.w, warm) if trial is None else (trial[0].w, trial[1])
                w, new_warm, violation = make(wanted, *source)
                if violation > 1e-3:
                    break
                seen = bench(w)
                if trial is not None and seen.merit <= trial[0].merit:
                    break
                trial = seen, new_warm, wanted[-1]
                if seen.slack.min() > -2e-4 or seen.slack.min() < -1.0:
                    break
                step = plan(seen.slack + rows[:, 1:].T @ step, radius)
            if trial is not None and trial[0].merit > at.merit + 1e-5:
                better = trial
            else:
                radius /= 2.5
        if better is None:
            break
        gain = better[0].merit - at.merit
        (at, warm, factor), radius = better, min(1.5 * radius, LARGEST_RADIUS)
        knobs = natural_knobs(linear, bench, at.w, mode, factor)
        small = small + 1 if gain < LEAST_GAIN else 0
        if small == 2 and at.ok:
            break
    return at


def patterns(scn, top: float, level: float, seed) -> dict:
    """Element levels (logarithms of output powers) the search starts from; ``level``: common one.

    The driven parts are at the cap and the other elements 0.5 dB below the common level.
    """
    at = np.abs(scn.array.positions())
    x, y = (at / at.max(axis=0)).T
    low = level - 0.05 * np.log(10.0)
    rng = np.random.default_rng(seed)
    out = {
        "outer columns": np.where(x > 0.99, top, low),
        "outer rows": np.where(y > 0.99, top, low),
        "outer ring": np.where(np.maximum(x, y) > 0.99, top, low),
        "centre": np.where(np.maximum(x, y) < 0.5, top, low),
    }
    for i in range(2):
        z = 0.15 * np.log(10.0) * rng.standard_normal(scn.n)
        out[f"random {i + 1}"] = np.minimum(level + (z + z[::-1]) / np.sqrt(2.0), top)
    return out


# --------------------------------------------------------------------------- one operating point


def made_by_study(spec, scn, limits, gamma_db: float) -> tuple[dict, dict]:
    """Records and precoders of D2 and D3, free and at the DC cap, from ``study.point``."""
    make_record = study._evaluated

    def keep(scn_, ev, w, *args, **extra):
        return make_record(scn_, ev, w, *args, **extra) | {"precoder": w}

    study._evaluated = keep
    try:
        records = exp._point(scn, spec, gamma_db, limits, (DC_CAP,), ("D2", "D3"))["designs"]
    finally:
        study._evaluated = make_record
    tag = f"@dc{DC_CAP:.2f}"
    names = ("D2", "D3", "D2" + tag, "D3" + tag)
    # with a target above the bounds the study makes no record for the DC cap
    records = {n: records.get(n) or dict(records[n.split("@")[0]]) for n in names}
    precoders = {n: records[n].pop("precoder", None) for n in names}
    return records, precoders


def calibrated(scn, limits, gamma: float, cap, search, knobs):
    """The calibration of D2 for the baseline ``search(bench, last)``, from the pair ``knobs``.

    Returns ``(record, precoder)``; the record is made as that of D2 by ``study.point``.
    """
    rule, last, begin = limits.emission.evm_max, [None], time.process_time()

    def design(aim, evm_max):
        seen = search(Bench(scn, limits, aim, evm_max, cap), last[0])
        if seen is None or not seen.ok:
            return None
        last[0] = seen
        sindr, evm = study.calibration_values(scn, seen.w_in, exp.SHAPED_SYMBOLS, exp.SEED)
        return {
            "ok": True,
            "sindr_model": seen.ev.sindr.min(),
            "sindr": sindr,
            "evm_model": seen.ev.evm.max(),
            "evm": evm,
            "gs": seen.ev.sensing_gain / scn.n**2,
            "seen": seen,
        }

    found = study._Calibration(gamma, rule, design).run(*knobs)
    seconds = time.process_time() - begin
    entries = study._calibration_records(
        gamma, rule, found.trials, found.shown, found.kept is not None, seconds
    )
    if found.kept is None:
        return {"feasible": False, "seconds": seconds} | entries, None
    seen = found.kept["seen"]
    args = gamma, limits, seconds, exp.SHAPED_SYMBOLS, exp.SEED
    rec = study._evaluated(scn, seen.ev, seen.w_in, *args, **entries) | {"feasible": True}
    return rec, seen.w_in


def output_of(scn, w_in):
    """Linear part of the output of an input precoder."""
    p = np.sum(np.abs(w_in) ** 2, axis=1)
    return pa.bussgang_gain(scn.amp, p)[:, None] * w_in


def last_knobs(rec: dict | None, gamma_db: float):
    """``(aim over the target in dB, limit)`` of the kept design of a record, else (0, none)."""
    if rec is None or not rec["feasible"]:
        return 0.0, None
    cal = rec["calibration"]
    return cal["sindr_aim_db"] - gamma_db, rec["evm"]["design_limit"]


def searched(scn, limits, gamma_db, cap, d2, starts: dict, mode: str):
    """One variant: several starts, the best continued, then calibrated.

    ``starts`` maps names to wanted outputs. The search for the first pair of knobs of the
    calibration tries all starts for ``SCREEN_STEPS`` steps and continues the best of those near
    D2 (``NEAR_D2``), the best ``KEPT_PATTERNS`` drive patterns and the levels of D3, so that
    the starts around D2 do not take the places of the others. The searches for the later pairs
    go on from the last design.
    """
    linear, log, tried = Linear(scn), {}, []

    def search(bench, last):
        if last is not None or tried:  # without a design that met the last pair: from the closest
            return climb(linear, bench, (last or tried[-1]).w, mode)
        short = {n: climb(linear, bench, w, mode, SCREEN_STEPS) for n, w in starts.items()}
        order = sorted(short, key=lambda n: -short[n].merit)
        near = [n for n in order if n in NEAR_D2]
        far = [n for n in order if n not in (*NEAR_D2, "levels of D3")]
        chosen = {*near[:1], *far[:KEPT_PATTERNS], "levels of D3"}
        full = {n: climb(linear, bench, short[n].w, mode) for n in order if n in chosen}
        for name in order:
            seen = full.get(name, short[name])
            log[name] = {
                "gs": float(np.exp(seen.log_gs)),
                "meets": seen.ok,
                "continued": name in full,
            }
        tried.extend(sorted(full.values(), key=lambda s: s.merit))
        good = {n: s for n, s in full.items() if s.ok}
        if not good:
            return None
        name = max(good, key=lambda n: good[n].log_gs)
        log[name]["chosen"] = True
        return good[name]

    def search_scalar(bench, last):
        for first in SCALAR_FACTORS:
            w = next(iter(starts.values())) if last is None else last.w
            seen = climb(linear, bench, w, mode, factor=float(np.log(first)))
            log[f"factor {first:g}"] = {"gs": float(np.exp(seen.log_gs)), "meets": seen.ok}
            tried.append(seen)
        good = [s for s in tried[-len(SCALAR_FACTORS) :] if s.ok]
        return max(good, key=lambda s: s.log_gs, default=None)

    run = search_scalar if mode == "scalar" else search
    gamma = 10.0 ** (gamma_db / 10.0)
    rec, w = calibrated(scn, limits, gamma, cap, run, last_knobs(d2, gamma_db))
    return rec | {"starts": log, "linear_designs": linear.solves}, w


def start_outputs(scn, limits, gamma_db, made: dict, precoders: dict, cap, seed) -> dict:
    """Wanted outputs the search ``both`` starts from; see the module docstring."""
    tag = "" if cap is None else f"@dc{cap:.2f}"
    if made["D2"].get("reason") == "upper bound infeasible":
        return {}  # proven: no design of this kind reaches the target
    top = float(np.log(linear_part_power(scn.amp, np.asarray(limits.p_gauss))))
    out, level = {}, top - 0.5
    even = precoders.get("D2" + tag)
    if even is not None:
        out["D2"] = output_of(scn, even)
        level = float(np.mean(np.log(np.sum(np.abs(out["D2"]) ** 2, axis=1))))
    linear = Linear(scn)
    target = np.full(scn.k, gamma_db / 10.0 * np.log(10.0))
    floor = np.full(scn.k, NO_FLOOR)
    begin = out.get("D2", conjugate_beams(scn, 0.5 * np.exp(level)))
    wanted = patterns(scn, top, level, seed)
    if even is None:
        wanted["even"] = np.full(scn.n, level)
    if cap is not None:
        wanted = {n: wanted[n] for n in ("outer columns", "random 1")}
    if precoders.get("D3" + tag) is not None:
        p = np.sum(np.abs(output_of(scn, precoders["D3" + tag])) ** 2, axis=1)
        wanted["levels of D3"] = np.minimum(np.log(0.5 * (p + p[::-1])), top)
    for name, levels in wanted.items():
        out[name] = linear.solve(levels, target, floor, begin)[0]  # may fall short of the target
    return out


# --------------------------------------------------------------------------- jobs


def _job_seed(layout, gamma_db):
    return [LAYOUT_SEED, LAYOUTS.index(layout), TARGETS_DB.index(gamma_db)]


def point_job(layout: str, gamma_db: float, store) -> dict:
    """Everything at one layout and target; ``store(name, compute)`` keeps finished parts."""
    spec = case()["spec"]
    scn, limits = scenario(spec, layout), exp._limits(spec)
    made, precoders = store("study", lambda: made_by_study(spec, scn, limits, gamma_db))
    out = {"layout": layout, "target_db": gamma_db, "designs": dict(made)}
    keep_w = dict(precoders)
    seed = _job_seed(layout, gamma_db)
    d2 = made["D2"]
    base = [n for n in ("D2",) if precoders["D2"] is not None]
    starts = {}

    def starting():
        if not starts:
            starts.update(start_outputs(scn, limits, gamma_db, made, precoders, None, seed))
        return starts

    for mode in ("users", "taper", "scalar"):

        def compute(mode=mode):
            names = base or ["even", *([] if mode != "taper" else ["outer columns"])]
            own = {n: starting()[n] for n in names if n in starting()}
            if not own:
                return {"feasible": False, "reason": "no starting point"}, None
            return searched(scn, limits, gamma_db, None, d2, own, mode)

        out["designs"][mode], keep_w[mode] = store(mode, compute)

    def compute_both():
        own = dict(starting())
        for mode in ("users", "taper", "scalar"):
            if keep_w[mode] is not None:
                own[mode] = output_of(scn, keep_w[mode])
        return searched(scn, limits, gamma_db, None, d2, own, "both")

    out["designs"]["both"], keep_w["both"] = store("both", compute_both)
    tag = f"@dc{DC_CAP:.2f}"

    def compute_capped():
        own = start_outputs(scn, limits, gamma_db, made, precoders, DC_CAP, seed)
        if keep_w["both"] is not None:
            w = output_of(scn, keep_w["both"])
            load = min(1.0, DC_CAP / out["designs"]["both"]["dc_load"])
            own["both, scaled"] = load * w
        return searched(scn, limits, gamma_db, DC_CAP, made["D2" + tag], own, "both")

    out["designs"]["both" + tag], keep_w["both" + tag] = store("both" + tag, compute_capped)
    if layout == "stored":
        out["qpsk"] = store("qpsk", lambda: (qpsk_values(scn, limits, gamma_db, keep_w), None))[0]
    return out


def qpsk_values(scn, limits, gamma_db, precoders) -> dict:
    """The designs driven by streams of either alphabet, unchanged; for information.

    ``long``: values on blocks of the length of the calibration block, ``gs``: symbol-rate
    illumination from ``MC_SYMBOLS`` symbols, as in ``c3_alphabet_check.py``.
    """
    out = {}
    for name, w in precoders.items():
        if w is None or "@" in name:
            continue
        for kind in ("gaussian", "qpsk"):
            rows = []
            for seed in QPSK_SEEDS:
                rng = np.random.default_rng([seed, study.EVM_STREAM])
                size = (w.shape[1], study.EVM_BLOCK * exp.SHAPED_SYMBOLS)
                s = symbols.draw(kind, size, rng)
                wf = waveform.evaluate_block(
                    scn, w @ s, s[: scn.k], emission=limits.emission, streams=s
                )
                draws = np.random.default_rng([seed, 1])
                mc = evaluate_monte_carlo(scn, w, MC_SYMBOLS, draws, kind=kind)
                rows.append(
                    {
                        "gs": float(mc.illum_total.min()) / scn.n**2,
                        "gs_matched": wf.sensing_gain_matched / scn.n**2,
                        "sindr_excess_db": _db(wf.sindr.min()) - gamma_db,
                        "evm": float(wf.evm.max()),
                        "complies": bool(wf.complies(limits.emission)),
                    }
                )
            out[f"{name}/{kind}"] = rows
    return out


# --------------------------------------------------------------------------- collected result


def numbers(rec: dict, gamma_db: float) -> dict:
    """What the report shows of a design record; powers in dB relative to their full value."""
    if not rec["feasible"]:
        return {"feasible": False, "reason": rec.get("reason")}
    shaped = rec["shaped"]
    out = {
        "feasible": True,
        "gs_db": _db(rec["gs"]),
        "gs_shaped_db": _db(shaped["gs"]),
        "sindr_model_db": rec["min_sindr_db"],
        "sindr_excess_db": rec["calibration"]["sindr_measured_db"] - gamma_db,
        "evm": rec["evm"]["calibration_measured"],
        "sindr_excess_report_db": shaped["min_sindr_db"] - gamma_db,
        "evm_report": shaped["evm_max"],
        "aclr_db": shaped["aclr_db"],
        "mask_margin_db": shaped["mask_margin_db"],
        "dc_load": rec["dc_load"],
        "radiated": rec["radiated"],
        "drive_spread_db": rec["drive_spread_db"],
        "at_drive_limit": rec["at_drive_limit"],
        "per_dc_db": _db(rec["gs"] / rec["dc_load"]),
        "designs": rec["calibration"]["designs"],
        "in_window": rec["calibration"]["in_window"],
        "seconds": rec["seconds"],
    }
    for key in ("taken", "starts", "linear_designs"):
        if key in rec and (key != "starts" or isinstance(rec[key], dict)):
            out[key] = rec[key]
    return out


def difference(d3: dict, base: dict, key: str = "gs_db") -> dict:
    """D3 minus a baseline in dB; ``only`` names the one side that reaches the target."""
    if d3["feasible"] and base["feasible"]:
        gap = d3["sindr_excess_db"] - base["sindr_excess_db"]
        return {
            "db": d3[key] - base[key],
            "only": None,
            "sindr_gap_db": gap,
            "same_sindr": abs(gap) <= study.SINDR_WINDOW_DB,
        }
    only = "D3" if d3["feasible"] else "baseline" if base["feasible"] else "none"
    return {"db": None, "only": only, "sindr_gap_db": None, "same_sindr": None}


def best_of(designs: dict, names, key: str = "gs_db") -> str | None:
    known = [n for n in names if designs[n]["feasible"]]
    return max(known, key=lambda n: designs[n][key], default=None)


def compared(point: dict) -> dict:
    """The differences at one layout and target."""
    d, tag = point["designs"], f"@dc{DC_CAP:.2f}"
    none = {"feasible": False}
    out = {}
    capped = ("D2" + tag, "both" + tag)
    free = ("D2", *VARIANTS, *capped)  # a design within the DC cap is one without it as well
    for name, aware, names, key in (
        ("illumination", "D3", free, "gs_db"),
        ("shaped", "D3", free, "gs_shaped_db"),
        ("per_dc", "D3", free, "per_dc_db"),
        ("capped", "D3" + tag, capped, "gs_db"),
    ):
        best = best_of(d, names, key)
        base = none if best is None else d[best]
        out[name] = difference(d[aware], base, key) | {"best": best}
        out[name]["over_d2_db"] = difference(d[aware], d[names[0]], key)["db"]
    out["variants"] = {n: difference(d["D3"], d[n])["db"] for n in ("D2", *VARIANTS)}
    return out


def median_of(diffs) -> dict:
    """Median over layouts; one side alone counts as beyond every number, none as missing."""
    signed = {"D3": np.inf, "baseline": -np.inf}
    values = [d["db"] if d["only"] is None else signed.get(d["only"]) for d in diffs]
    values = sorted(v for v in values if v is not None)
    out = {"layouts": len(values), "missing": len(diffs) - len(values), "median_db": None}
    if values:
        with np.errstate(invalid="ignore"):
            middle = float(np.median(values))
        out["median_db"] = middle if np.isfinite(middle) else None
        out["beyond"] = None if np.isfinite(middle) else "above" if middle > 0 else "below"
        finite = [v for v in values if np.isfinite(v)]
        out["least_db"], out["largest_db"] = (min(finite), max(finite)) if finite else (None, None)
    return out


def verdict(medians: dict) -> dict:
    """The rule of DEC-51: ``medians`` maps targets to the results of :func:`median_of`."""
    states = {}
    for target, m in medians.items():
        if m["layouts"] < LEAST_LAYOUTS:
            states[target] = "undecided"
        elif m["median_db"] is None:
            states[target] = "holds" if m["beyond"] == "above" else "fails"
        else:
            states[target] = "holds" if m["median_db"] >= GATE_DB else "fails"
    seen = set(states.values())
    gate = "fails" if "fails" in seen else "undecided" if "undecided" in seen else "holds"
    return {"targets": states, "gate": gate}


def collect(points: list, state: dict) -> dict:
    """The stored result of the finished points."""
    front = case()
    spec = front["spec"]
    rows = []
    for p in points:
        designs = {n: numbers(r, p["target_db"]) for n, r in p["designs"].items()}
        row = {"layout": p["layout"], "target_db": p["target_db"], "designs": designs}
        row["compared"] = compared(row)
        if "qpsk" in p:
            row["qpsk"] = p["qpsk"]
        rows.append(row)
    control = []
    for p in points:
        if p["layout"] != "stored":
            continue
        old = min(front["points"], key=lambda q: abs(q["gamma_db"] - p["target_db"]))["designs"]
        for name in ("D2", "D3", f"D2@dc{DC_CAP:.2f}", f"D3@dc{DC_CAP:.2f}"):
            new, was = _db(p["designs"][name]["gs"]), _db(old[name]["gs"])
            control.append(
                {"target_db": p["target_db"], "design": name, "stored_db": was, "again_db": new}
            )
    medians = {}
    for key in ("illumination", "shaped", "per_dc", "capped"):
        medians[key] = {}
        for t in TARGETS_DB:
            here = [r["compared"][key] for r in rows if r["target_db"] == t]
            medians[key][f"{t:g}"] = median_of(here)
    complete = len(rows) == len(LAYOUTS) * len(TARGETS_DB)
    limits = exp._limits(spec)
    return {
        "case": CASE,
        "question": "G1 of DEC-51",
        "rule": {
            "least_median_db": GATE_DB,
            "least_layouts": LEAST_LAYOUTS,
            "targets_db": list(TARGETS_DB),
            "dc_cap": DC_CAP,
            "evm_rule": limits.emission.evm_max,
            "aclr_min_db": limits.emission.aclr_min_db,
            "drive_cap_db": _db(limits.p_gauss),
            "window_db": study.SINDR_WINDOW_DB,
            "control_tolerance_db": CONTROL_TOL_DB,
        },
        "drawing": {
            "seed": LAYOUT_SEED,
            "radius_bw": RADIUS_BW,
            "least_distance_bw": MIN_SPACING_BW,
            "drawn": DRAWN,
        },
        "layouts": {n: offsets(scenario(spec, n)) for n in LAYOUTS},
        "complete": complete,
        "points": rows,
        "control": {
            "rows": control,
            "largest_deviation_db": max(
                (abs(c["again_db"] - c["stored_db"]) for c in control), default=None
            ),
        },
        "medians": medians,
        "verdict": verdict(medians["illumination"]) if complete else {"gate": "not complete"},
        "code": state,
    }


# --------------------------------------------------------------------------- additions, not deciding

UNEVEN_DB = 1.0  # drive of D3 at opposite elements, above which the symmetry is given up
FURTHER_STEPS = 40
PENALTY_LIMIT = 50.0  # of a warm start
CHANGE_DB = 1.5  # standard deviation of the random changes of the levels
PAIRED_STARTS = ("kept design", "D3")
UNPAIRED_STARTS = ("D3", "levels of D3", "kept design, levels changed")


def unevenness_db(w) -> float:
    """Largest difference in power between elements opposite to each other about the centre."""
    p = np.sum(np.abs(w) ** 2, axis=1)
    return float(np.max(np.abs(10.0 * np.log10(p / p[::-1]))))


class Renewed(Linear):
    """:class:`Linear` with a limit on the penalty weight that a warm start brings along."""

    def solve(self, level, target, floor, start, warm=None, white=None, quick=False):
        if warm is not None:
            warm = warm[0], min(warm[1], PENALTY_LIMIT)
        return super().solve(level, target, floor, start, warm, white, quick)


class Unpaired(Renewed):
    """The problem of :class:`Linear` with any level per element; no ``white``.

    The solver of the base class works on half of the rows of a symmetric precoder. Here all rows
    take the place of that half, and the gains are complex.
    """

    def __init__(self, scn):
        super().__init__(scn)
        self.half = self.n
        rows = np.vstack([self.hh, self.a.conj()])
        self.rows = np.concatenate([rows, 1j * rows], axis=1)

    def symmetric(self, w):
        return w

    def _lagrangian(self, x, lam, rho, rows, target, floor, white, power):
        k, on = self.k, self._on
        w = x[:-1].reshape(2 * self.n, self.s)
        gains = rows @ w
        p = np.abs(gains) ** 2
        signal, sums = p[on], p.sum(axis=1)
        noise = sums[:k] - signal + 1.0
        squares = np.einsum("ij,ij->i", w, w)
        g = np.concatenate(
            [
                [x[-1] - sums[k] / self.n**2],
                target + np.log(noise) - np.log(signal),
                floor - np.log(signal),
                squares[: self.n] + squares[self.n :] - 1.0,
            ]
        )
        m = np.maximum(0.0, lam + rho * g)
        value = -x[-1] + (m @ m - lam @ lam) / (2.0 * rho)
        weight = np.empty_like(p)
        weight[:k] = (m[1 : k + 1] / noise)[:, None]
        weight[on] = -(m[1 : k + 1] + m[k + 1 : 2 * k + 1]) / signal
        weight[k] = -m[0] / self.n**2
        row = m[2 * k + 1 :]
        grad = (rows.conj().T @ (weight * gains)).real + np.concatenate([row, row])[:, None] * w
        return value, np.append(2.0 * grad.ravel(), -1.0 + m[0]), g

    def solve(self, level, target, floor, start, warm=None, white=None, quick=False):
        if white is not None:
            raise ValueError("no distortion level here")
        level = np.concatenate([level, level[::-1]])
        w, state, violation = super().solve(level, target, floor, start, warm, None, quick)
        return w[: self.n], state, violation


@contextlib.contextmanager
def levels_unpaired():
    """Within it :func:`climb` moves the level of every element on its own."""
    names = globals()
    knobs_before, directions_before = natural_knobs, directions

    def knobs_of(linear, bench, w, mode, factor):
        knobs = knobs_before(linear, bench, w, mode, factor)
        knobs[: linear.n] = np.minimum(np.log(np.sum(np.abs(w) ** 2, axis=1)), bench.top)
        return knobs

    def all_directions(linear, mode):
        return np.eye(linear.n + 2 * linear.k + 1)[: linear.n], directions_before(linear, mode)[1]

    names.update(natural_knobs=knobs_of, directions=all_directions)
    try:
        yield
    finally:
        names.update(natural_knobs=knobs_before, directions=directions_before)


def further_search(scn, gamma_db, paired: bool, start: str, kept, aware, bench, seed) -> dict:
    """``both`` once more from one start; ``kept``, ``aware``: outputs of its design and of D3."""
    linear = Renewed(scn) if paired else Unpaired(scn)
    common = np.full(scn.k, gamma_db / 10.0 * np.log(10.0)), np.full(scn.k, NO_FLOOR)
    if start in ("D3", "kept design"):
        w = aware if start == "D3" else kept
    else:
        w = aware if start == "levels of D3" else kept
        level = np.log(np.sum(np.abs(w) ** 2, axis=1))
        if start != "levels of D3":
            change = np.random.default_rng([*seed, 1]).standard_normal(scn.n)
            level = level + CHANGE_DB / 10.0 * np.log(10.0) * change
        w = linear.solve(np.minimum(level, bench.top), *common, w)[0]
    with contextlib.nullcontext() if paired else levels_unpaired():
        seen = climb(linear, bench, w, "both", FURTHER_STEPS)
    return {
        "gs_db": _db(np.exp(seen.log_gs)),
        "meets": seen.ok,
        "least_slack": float(seen.slack.min()),
        "uneven_db": unevenness_db(seen.w_in),
        "linear_designs": linear.solves,
    }


def _not_there():
    raise RuntimeError("a part of the comparison is missing")


def additions(points: list, stores: dict) -> list:
    """QPSK for the layouts without it (into ``points``), and the further search."""
    spec, rows = case()["spec"], []
    limits = exp._limits(spec)
    for p in points:
        layout, gamma_db = p["layout"], p["target_db"]
        store = stores[layout, gamma_db]
        scn = scenario(spec, layout)
        precoders = dict(store("study", _not_there)[1])
        for name in VARIANTS:
            precoders[name] = store(name, _not_there)[1]
        if "qpsk" not in p:
            values = functools.partial(qpsk_values, scn, limits, gamma_db, precoders)
            p["qpsk"] = store("qpsk", lambda values=values: (values(), None))[0]
        aware, kept, rec = precoders["D3"], precoders["both"], p["designs"]["both"]
        if aware is None or kept is None:
            continue
        row = {"layout": layout, "target_db": gamma_db, "d3_uneven_db": unevenness_db(aware)}
        rows.append(row)
        aim = 10.0 ** (rec["calibration"]["sindr_aim_db"] / 10.0)
        bench = Bench(scn, limits, aim, rec["evm"]["design_limit"])
        kept, aware = output_of(scn, kept), output_of(scn, aware)
        row["kept_db"] = _db(np.exp(bench(kept).log_gs))
        for key, starts in (("paired", PAIRED_STARTS), ("unpaired", UNPAIRED_STARTS)):
            if key == "unpaired" and row["d3_uneven_db"] <= UNEVEN_DB:
                continue
            row[key] = {}
            for i, start in enumerate(starts):
                args = start, kept, aware, bench, _job_seed(layout, gamma_db)
                run = functools.partial(further_search, scn, gamma_db, key == "paired", *args)
                row[key][start] = store(f"further_{key}_{i}", lambda run=run: (run(), None))[0]
    return rows


# --------------------------------------------------------------------------- text


def _table(head, rows) -> list[str]:
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return [*lines, *("| " + " | ".join(str(c) for c in row) + " |" for row in rows), ""]


def _signed(x, nd: int = 2) -> str:
    if x is None:
        return "–"
    text = f"{x:+.{nd}f}"
    return text if float(text) else f"{0:.{nd}f}"


NAMES = {
    "D2": "D2 of the study",
    "users": "power knob per user",
    "taper": "uneven drive",
    "scalar": "one distortion level",
    "both": "users and elements",
    "D3": "D3 (amplifier-aware)",
}


def _name(design: str | None) -> str:
    if design is None:
        return "–"
    base, _, cap = design.partition("@dc")
    return NAMES[base] + (f", DC load ≤ {cap}" if cap else "")


def _difference_text(d: dict) -> str:
    if d["only"] is not None:
        return {"D3": "D3 only", "baseline": "baseline only", "none": "missing"}[d["only"]]
    return _signed(d["db"]) + ("" if d["same_sindr"] else " (*)")


def _median_text(m: dict) -> str:
    if m["median_db"] is not None:
        return _signed(m["median_db"])
    return "–" if not m["layouts"] else m["beyond"] + " every number"


def _layout_text(name: str) -> str:
    return "stored" if name == "stored" else "drawn " + name.split("_")[1]


def render(data: dict) -> str:
    """G1.md, from the stored result alone."""
    rule, points = data["rule"], data["points"]
    targets = [f"{t:g}" for t in rule["targets_db"]]
    layouts = list(data["layouts"])
    at = {(p["layout"], f"{p['target_db']:g}"): p for p in points}
    gate, medians = data["verdict"], data["medians"]["illumination"]
    lines = ["# Gate G1 of DEC-51: strength of the baseline", ""]
    lines += [
        f"Case `{data['case']}`, Gaussian symbols, given amplifiers, no DC cap. Written by "
        "`scripts/c3_gate_baselines.py` from `g1.json`; the rules of the comparison are in the "
        "docstring of that script.",
        "",
    ]
    if not data["complete"]:
        lines += [f"**Not complete: {len(points)} points so far, no verdict.**", ""]
    else:
        found = ", ".join(f"{_median_text(medians[t])} dB at {t} dB" for t in targets)
        lines += [
            f"**The gate {'is ' * (gate['gate'] == 'undecided')}{gate['gate']}.** Median over the "
            f"layouts of D3 minus the best of the tested baselines, which do not model the distortion "
            f"of the array: {found}. The rule asks for at least {rule['least_median_db']:g} dB at "
            "each target.",
            "",
            "The baselines do use the curve of a single element: its compression is compensated, as "
            "for D2, and the variant with one distortion level reads this level from the curve.",
            "",
        ]
    lines += ["## D3 minus the best baseline", ""]
    rows = []
    for name in layouts:
        row = [_layout_text(name)]
        for t in targets:
            p = at.get((name, t))
            if p is None:
                row += ["not run", "", ""]
                continue
            c = p["compared"]["illumination"]
            row += [_difference_text(c), _signed(c["over_d2_db"]), _name(c["best"])]
        rows.append(row)
    rows.append(
        ["**median**", *(x for t in targets for x in (f"**{_median_text(medians[t])}**", "", ""))]
    )
    head = ["Layout"]
    for t in targets:
        head += [f"{t} dB: D3 − best [dB]", "D3 − D2 [dB]", "best baseline"]
    lines += _table(head, rows)
    lines += [
        "Illumination at symbol rate, the quantity behind the numbers of DEC-51. (*): the measured "
        f"SINDRs of the two designs differ by more than the window of the study, "
        f"{rule['window_db']:g} dB, so that they do not compare at the same rate; the excess over "
        "the target is in the tables below.",
        "",
    ]
    lines += _text_mismatch(points, rule)
    lines += _text_reading(data, targets)
    lines += _text_variants(points, targets, layouts, at)
    lines += _text_other_measures(data, targets, layouts, at)
    lines += _text_designs(points)
    lines += _text_qpsk(points)
    lines += _text_search(points)
    lines += _text_further(data)
    lines += _text_control(data)
    lines += _text_layouts(data)
    lines += _text_limits(data)
    return "\n".join(lines).rstrip() + "\n"


def _span(values, nd: int = 2) -> str:
    lo, hi = (f"{x:.{nd}f}" for x in (min(values), max(values)))
    return lo if lo == hi else f"{lo} to {hi}"


def _text_reading(data, targets) -> list[str]:
    """Plain numbers next to the verdict: spread, use of the freedom, and what D3 pays."""
    pairs = []
    for p in data["points"]:
        c = p["compared"]["illumination"]
        if c["only"] is None:
            pairs.append((c, p["designs"]["D3"], p["designs"][c["best"]]))
    if not pairs:
        return []
    gaps = [c["db"] for c, _, _ in pairs]
    below = sum(g < data["rule"]["least_median_db"] for g in gaps)
    lines = [
        f"- Over the {len(pairs)} points with a value, D3 minus the best baseline lies between "
        f"{_signed(min(gaps))} and {_signed(max(gaps))} dB; {below} of them are below "
        f"{data['rule']['least_median_db']:g} dB."
    ]
    lines += _text_gain(data["points"])
    power = [10.0 * np.log10(a["radiated"] / b["radiated"]) for _, a, b in pairs]
    load = [100.0 * (a["dc_load"] / b["dc_load"] - 1.0) for _, a, b in pairs]
    lines.append(
        f"- Radiated power of D3 minus that of the best baseline: {_span(power)} dB. DC power that "
        f"D3 draws in addition: {_span(load, 0)} %."
    )
    medians = data["medians"]
    per_dc = ", ".join(_median_text(medians["per_dc"][t]) for t in targets)
    capped = ", ".join(_median_text(medians["capped"][t]) for t in targets)
    lines.append(
        f"- Medians per unit of DC power: {per_dc} dB at {', '.join(targets)} dB; at a DC load of "
        f"at most {data['rule']['dc_cap']:.2f}: {capped} dB. What the gate measures is a statement "
        "on given amplifiers without a DC limit."
    )
    return [*lines, ""]


def _text_gain(points) -> list[str]:
    """What the added freedom gives, apart from best baselines that have none of it."""
    known = [p for p in points if p["designs"]["D2"]["feasible"]]
    variants, over, plain = [], [], []
    for p in known:
        d, best = p["designs"], p["compared"]["illumination"]["best"]
        own = best_of(d, VARIANTS)
        if own is not None:
            variants.append(d[own]["gs_db"] - d["D2"]["gs_db"])
        over.append(d[best]["gs_db"] - d["D2"]["gs_db"])
        if best.startswith("D2@") and own is not None:
            plain.append((p, best, over[-1], variants[-1]))
    if not variants:
        return []
    lines = [
        f"- The best baseline lies {_span(over)} dB above the D2 of the study, the best variant with "
        f"added freedom {_span(variants)} dB."
    ]
    for p, best, one, other in plain:
        lines[0] += (
            f" At one point ({_layout_text(p['layout'])}, {p['target_db']:g} dB) the best baseline "
            f"has no added freedom: it is “{_name(best)}”, {_signed(one, 3)} dB above D2, which is "
            "scatter of the back-off search and the calibration; the best variant with added "
            f"freedom is at {_signed(other, 3)} dB."
        )
    return lines


def _text_mismatch(points, rule) -> list[str]:
    off = [
        (p, p["compared"]["illumination"])
        for p in points
        if p["compared"]["illumination"]["same_sindr"] is False
    ]
    if not off:
        gaps = [p["compared"]["illumination"]["sindr_gap_db"] for p in points]
        largest = max((abs(g) for g in gaps if g is not None), default=0.0)
        return [
            "No point is marked: the measured SINDRs of D3 and the best baseline differ by at most "
            f"{largest:.2f} dB.",
            "",
        ]
    listed = "; ".join(
        f"{_layout_text(p['layout'])}, {p['target_db']:g} dB: {_signed(c['sindr_gap_db'])} dB"
        for p, c in off
    )
    return [f"D3 minus best baseline in measured SINDR, where it is larger: {listed}.", ""]


def _text_variants(points, targets, layouts, at) -> list[str]:
    lines = ["## What each kind of freedom gives", ""]
    lines += ["Illumination of each baseline minus that of the D2 of the study [dB].", ""]
    rows = []
    for name in layouts:
        for t in targets:
            p = at.get((name, t))
            if p is None:
                continue
            v = p["compared"]["variants"]
            cells = []
            for n in VARIANTS:
                known = v[n] is not None and v["D2"] is not None
                cells.append(_signed(v["D2"] - v[n]) if known else "–")
            rows.append([_layout_text(name), t, *cells])
    lines += _table(["Layout", "Target [dB]", *(NAMES[n] for n in VARIANTS)], rows)
    return lines


def _text_other_measures(data, targets, layouts, at) -> list[str]:
    cap = data["rule"]["dc_cap"]
    lines = ["## The same difference measured otherwise", ""]
    titles = {
        "shaped": "after pulse shaping",
        "per_dc": "per unit of DC power",
        "capped": f"DC load at most {cap:.2f}",
    }
    for key, title in titles.items():
        rows = []
        for name in layouts:
            row = [_layout_text(name)]
            for t in targets:
                p = at.get((name, t))
                row.append("not run" if p is None else _difference_text(p["compared"][key]))
                row.append("" if p is None else _signed(p["compared"][key]["over_d2_db"]))
            rows.append(row)
        middle = [x for t in targets for x in (_median_text(data["medians"][key][t]), "")]
        rows.append(["median", *middle])
        head = ["Layout", *(x for t in targets for x in (f"{t} dB: D3 − best", "D3 − D2"))]
        lines += [f"**{title[0].upper() + title[1:]}** [dB]", "", *_table(head, rows)]
    lines += [
        "The best baseline is chosen anew by each measure. Per unit of DC power the designs were "
        "not optimised: it is the illumination divided by the DC load of the designs above. "
        "None of these three decides the gate.",
        "",
    ]
    return lines


def _text_designs(points) -> list[str]:
    lines = ["## The designs", ""]
    lines += [
        "SINDR excess and error-vector magnitude (EVM) are measured after pulse shaping on the "
        "calibration block, which decides whether a design is admissible; in brackets the values "
        "on the shorter block of the report, which scatter around them. Illumination relative to "
        "one coherent beam at saturation, radiated power relative to all elements at saturation.",
        "",
    ]
    head = ["Design", "Illumination [dB]", "shaped [dB]", "SINDR excess [dB]", "EVM [%]"]
    head += ["DC load", "Radiated", "Drive spread [dB]", "Leakage ratio [dB]", "Mask margin [dB]"]
    for p in points:
        lines += [f"**{_layout_text(p['layout'])}, {p['target_db']:g} dB**", ""]
        rows = []
        for name, d in p["designs"].items():
            label = _name(name)
            if not d["feasible"]:
                rows.append([label, "no admissible design", *[""] * 8])
                continue
            if d.get("taken") == "D2":
                label += " (D2 taken)"
            rows.append(
                [
                    label,
                    f"{d['gs_db']:.2f}",
                    f"{d['gs_shaped_db']:.2f}",
                    f"{_signed(d['sindr_excess_db'])} ({_signed(d['sindr_excess_report_db'])})",
                    f"{100 * d['evm']:.1f} ({100 * d['evm_report']:.1f})",
                    f"{d['dc_load']:.3f}",
                    f"{d['radiated']:.3f}",
                    f"{d['drive_spread_db']:.1f}",
                    f"{d['aclr_db']:.1f}",
                    f"{d['mask_margin_db']:.1f}",
                ]
            )
        lines += _table(head, rows)
    return lines


def _qpsk_means(point: dict) -> dict:
    """``{design: {alphabet: means over the seeds}}`` and the best baseline without a DC cap."""
    out = {}
    for key, rows in point["qpsk"].items():
        name, kind = key.split("/")
        mean = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
        out.setdefault(name, {})[kind] = mean | {"gs_db": _db(mean["gs"])}
    return out


def _qpsk_pairs(points) -> list:
    """``(point, means, best baseline)`` where both sides have a design."""
    found = []
    for p in points:
        best = best_of(p["designs"], ("D2", *VARIANTS))
        if "qpsk" in p and best is not None and p["designs"]["D3"]["feasible"]:
            found.append((p, _qpsk_means(p), best))
    return found


def _text_qpsk(points) -> list[str]:
    pairs = _qpsk_pairs(points)
    if not pairs:
        return []
    lines = ["## The precoders with QPSK streams", ""]
    rows, gaps, moved = [], {}, []
    for p, means, best in pairs:
        for name in ("D2", *([] if best == "D2" else [best]), "D3"):
            row = [_layout_text(p["layout"]), f"{p['target_db']:g}", _name(name)]
            for kind in ("gaussian", "qpsk"):
                seen = means[name][kind]
                row += [f"{seen['gs_db']:.2f}", _signed(seen["sindr_excess_db"])]
                row += [f"{100 * seen['evm']:.1f}"]
            rows.append(row)
        for kind in ("gaussian", "qpsk"):
            gap = means["D3"][kind]["gs_db"] - means[best][kind]["gs_db"]
            gaps.setdefault((p["target_db"], kind), []).append(gap)
        moved.append((gaps[p["target_db"], "qpsk"][-1], gaps[p["target_db"], "gaussian"][-1], p))
    head = ["Layout", "Target [dB]", "Design"]
    for kind in ("Gaussian", "QPSK"):
        head += [f"{kind}: illumination [dB]", "SINDR excess [dB]", "EVM [%]"]
    lines += _table(head, rows)
    shown = [
        [
            f"{t:g}",
            len(gaps[t, "qpsk"]),
            _signed(float(np.median(gaps[t, "gaussian"]))),
            _signed(float(np.median(gaps[t, "qpsk"]))),
            f"{_signed(min(gaps[t, 'qpsk']))} to {_signed(max(gaps[t, 'qpsk']))}",
        ]
        for t in dict.fromkeys(p["target_db"] for p, _, _ in pairs)
    ]
    lines += ["D3 minus the best baseline made without a DC cap [dB]:", ""]
    head = ["Target [dB]", "Layouts", "Gaussian: median", "QPSK: median", "QPSK: range"]
    lines += _table(head, shown)
    fallen = [m for m in moved if m[0] < m[1]]
    if fallen:
        after, before, p = min(fallen, key=lambda m: m[0] - m[1])
        lines += [
            f"With QPSK the difference is smaller than with Gaussian streams at {len(fallen)} of "
            f"{len(moved)} points, most at {_layout_text(p['layout'])}, {p['target_db']:g} dB "
            f"({_signed(before)} to {_signed(after)} dB).",
            "",
        ]
    lines += [
        f"Means over {len(pairs[0][0]['qpsk']['D3/qpsk'])} seeds of the same precoders, made for "
        "Gaussian streams and not calibrated again. QPSK does not decide the gate, and its values "
        "are an indication only; see the limits.",
        "",
    ]
    return lines


def _text_further(data) -> list[str]:
    check = data.get("further")
    if not check:
        return []
    points, starts = check["points"], check["starts"]
    uneven = sum("unpaired" in r for r in points)
    lines = ["## Further search of the baseline", ""]
    lines += [
        "The search over users and elements, made again at the requirements its kept design was made "
        "for, without a further calibration. Illumination minus that of the kept design [dB]; “not "
        "met” marks a result that misses the requirements by more than the search accepts. "
        "*Symmetric*: as in the comparison, with equal levels at elements opposite to each other "
        f"about the array centre. D3 has no such restriction; at {uneven} of {len(points)} points it "
        f"drives opposite elements more than {check['uneven_db']:g} dB apart. *Free*: there the "
        "search was also made with a level of its own for every element. All of these searches limit "
        "the penalty weight that a linear design takes over from the one before; in the search of "
        "the comparison it can only grow, which can end a search early.",
        "",
    ]
    rows, gains = [], []
    for r in points:
        row = [_layout_text(r["layout"]), f"{r['target_db']:g}", f"{r['d3_uneven_db']:.1f}"]
        for key, names in starts.items():
            for n in names:
                seen = r.get(key, {}).get(n)
                if seen is None:
                    row.append("–")
                    continue
                gain = seen["gs_db"] - r["kept_db"]
                if seen["meets"]:
                    gains.append((gain, r))
                row.append(_signed(gain, 3) + ("" if seen["meets"] else " (not met)"))
        rows.append(row)
    head = ["Layout", "Target [dB]", "D3: opposite elements differ by at most [dB]"]
    head += [f"symmetric, from {n}" for n in starts["paired"]]
    head += [f"free, from {n}" for n in starts["unpaired"]]
    lines += _table(head, rows)
    if gains:
        gain, r = max(gains, key=lambda x: x[0])
        medians = data["medians"]["illumination"].values()
        room = min(m["median_db"] - data["rule"]["least_median_db"] for m in medians)
        lines += [
            f"Largest value that meets the requirements: {_signed(gain, 3)} dB "
            f"({_layout_text(r['layout'])}, {r['target_db']:g} dB). The smallest distance of a "
            f"median to the threshold is {room:.2f} dB. This search was added after the verdict was "
            "known, and its designs are not among the baselines.",
            "",
        ]
    return lines


def _text_search(points) -> list[str]:
    lines = ["## How hard the baselines were searched", ""]
    if not points:
        return lines
    total = sum(d.get("linear_designs", 0) for p in points for d in p["designs"].values())
    seconds = sum(
        d["seconds"] for p in points for d in p["designs"].values() if "linear_designs" in d
    )
    lines += [
        f"{total} linear designs were made and measured over all baselines and points "
        f"({seconds / 3600:.1f} h of processor time). Starting points of the search over users and "
        "elements, without DC cap: difference to the chosen one after the search at the first pair "
        "of calibration knobs [dB]. A start that was not among the best after the short search is "
        "in brackets; “not met” marks one that did not meet the requirements by then.",
        "",
    ]
    names = []
    for p in points:
        names += [n for n in p["designs"]["both"].get("starts", {}) if n not in names]
    rows = []
    for p in points:
        starts = p["designs"]["both"].get("starts", {})
        chosen = [s["gs"] for s in starts.values() if s.get("chosen")]
        row = [_layout_text(p["layout"]), f"{p['target_db']:g}"]
        for n in names:
            s = starts.get(n)
            if s is None or not chosen:
                row.append("–")
                continue
            text = _signed(_db(s["gs"] / chosen[0])) if s["meets"] else "not met"
            row.append(text if s["continued"] else f"({text})")
        rows.append(row)
    lines += _table(["Layout", "Target [dB]", *names], rows)
    return lines


def _text_control(data) -> list[str]:
    c, tol = data["control"], data["rule"]["control_tolerance_db"]
    if not c["rows"]:
        return []
    worst = c["largest_deviation_db"]
    text = (
        f"D2 and D3 of the stored layout, made again, differ from the stored front by at most "
        f"{worst:.5f} dB in illumination ({len(c['rows'])} records, tolerance {tol:g} dB)."
    )
    if worst > tol:
        text += " **The control is not met.**"
    rows = [
        [f"{r['target_db']:g}", r["design"], f"{r['stored_db']:.4f}", f"{r['again_db']:.4f}"]
        for r in c["rows"]
    ]
    head = ["Target [dB]", "Design", "Stored [dB]", "Again [dB]"]
    return ["## Control", "", text, "", *_table(head, rows)]


def _text_layouts(data) -> list[str]:
    draw = data["drawing"]
    lines = [
        "## Layouts",
        "",
        f"Seed {draw['seed']}, users uniform in a disc of {draw['radius_bw']:g} beamwidths around "
        f"the cell centre, at least {draw['least_distance_bw']:g} beamwidths apart. Offsets from "
        "the cell centre in half-power beamwidths.",
        "",
    ]
    rows = []
    for name, x in data["layouts"].items():
        users = ", ".join(f"({a:.2f}, {b:.2f})" for a, b in x["users_bw"])
        rows.append(
            [
                _layout_text(name),
                users,
                f"{x['least_user_distance_bw']:.2f}",
                f"{x['sensing_to_nearest_user_bw']:.2f}",
            ]
        )
    head = ["Layout", "Users", "Least distance", "Sensing direction to nearest user"]
    return lines + _table(head, rows)


def _text_further_short(data) -> str:
    return (
        " The section on the further search gives a check without it."
        if data.get("further")
        else ""
    )


def _text_qpsk_limits(data) -> list[str]:
    pairs = _qpsk_pairs(data["points"])
    if not pairs:
        return []
    layouts = {p["layout"] for p, _, _ in pairs}
    base, aware = ([m[n]["qpsk"] for _, m, n in rows] for rows in (pairs, _aware(pairs)))
    evm = [_span([100.0 * x["evm"] for x in side], 1) for side in (base, aware)]
    excess = [
        f"{_signed(min(values))} to {_signed(max(values))}"
        for values in ([x["sindr_excess_db"] for x in side] for side in (base, aware))
    ]
    return [
        f"- QPSK: {len(layouts)} of {len(data['layouts'])} layouts, precoders made for Gaussian "
        f"streams and not designed again. All of them stay inside the error-vector rule of "
        f"{100 * data['rule']['evm_rule']:.1f} % with room they do not use (EVM {evm[0]} % for the "
        f"best baseline, {evm[1]} % for D3), and their SINDR excess differs ({excess[0]} dB for the "
        f"best baseline, {excess[1]} dB for D3). The differences with QPSK therefore do not compare "
        "designs at equal requirements; they are an indication only."
    ]


def _aware(pairs):
    return [(p, means, "D3") for p, means, _ in pairs]


def _text_limits(data) -> list[str]:
    return [
        "## Limits",
        "",
        "- One case (Ku band, Rapp model with one smoothness, four users, one sensing direction), "
        f"three targets and {len(data['layouts'])} layouts. The median hides the spread; it is in "
        "the tables.",
        "- The baselines choose their knobs by measured values, for which the symbol-rate "
        "evaluator of the study stands in. A payload would need these measurements on the ground "
        "or on the bench.",
        "- The search moves the knobs step by step and can stop at a local optimum; the starting "
        "points show the spread. A baseline better than the one found would lower the difference.",
        "- The baselines are one class: precoders that maximise the illumination of amplifiers "
        "without distortion, for given limits of the elements and given targets and floors of the "
        "users. The result is the best found there, not a bound on every design made without a "
        "model of the distortion.",
        "- A baseline here does not know, and does not measure, into which directions the "
        "distortion of the array goes. One that did would be amplifier-aware and is not tested.",
        "- The uneven drive of the baselines is symmetric about the array centre, and the start "
        "from the levels of D3 takes their mean over opposite elements and not the received powers "
        "of its users. D3 is free of this restriction and uses the freedom at some points."
        + _text_further_short(data),
        *_text_qpsk_limits(data),
        "- D3 is a stationary point as well, and is not searched harder than in the study.",
        "",
        f"Code: package `{data['code']['package']}`, computation `{data['code']['computation']}`, "
        f"commit `{data['code']['commit']}`.",
        "",
    ]


# --------------------------------------------------------------------------- running


def code_state() -> dict:
    """What the numbers depend on; ``computation`` does not change with the texts."""
    source = inspect.getsource(sys.modules[__name__])
    begin, end = source.index("CASE = "), source.index("# " + "-" * 75 + " collected result")
    digest = hashlib.sha256(source[begin:end].encode()).hexdigest()[:16]
    study_part = "".join(inspect.getsource(f) for f in (drawn_layouts, scenario, made_by_study))
    begin = source.index("UNEVEN_DB = ")
    added = source[begin : source.index("# " + "-" * 75 + " text")]
    study_part += str((CASE, TARGETS_DB, DC_CAP, LAYOUT_SEED, RADIUS_BW, MIN_SPACING_BW, LAYOUTS))
    git = functools.partial(subprocess.run, cwd=ROOT, capture_output=True, text=True, check=False)
    return {
        "commit": git(["git", "rev-parse", "HEAD"]).stdout.strip() or None,
        "package": exp._code_hash(),
        "computation": digest,
        "additions": hashlib.sha256((digest + added).encode()).hexdigest()[:16],
        "study_part": hashlib.sha256(study_part.encode()).hexdigest()[:16],
        "python": platform.python_version(),
        **{name: version(name) for name in ("numpy", "scipy", "jax")},
    }


class OutOfTime(Exception):
    pass


def _store(work: Path, layout: str, gamma_db: float, state: dict, until: float):
    """``store(name, compute)``: a finished part from ``work``, or computed and kept there."""
    common = {k: state[k] for k in ("package", "numpy", "scipy", "jax")}
    base = work / f"{layout}_{gamma_db:g}"

    def store(name, compute):
        part = "study_part" if name == "study" else "computation"
        part = "additions" if name.startswith("further") else part
        key = common | {part: state[part]}
        path, arrays = base / f"{name}.json", base / f"{name}.npz"
        if path.exists():
            old = json.loads(path.read_text())
            if old["key"] == key:
                if not old["arrays"]:
                    return old["result"], None
                kept = np.load(arrays) if arrays.exists() else {}
                found = {n: kept[n] if n in kept else None for n in old["arrays"]}
                return old["result"], found.get("w") if old["single"] else found
        if time.monotonic() > until:
            raise OutOfTime
        begin = time.monotonic()
        result, w = compute()
        single = not isinstance(w, dict)
        named = {"w": w} if single else w
        base.mkdir(parents=True, exist_ok=True)
        np.savez(arrays, **{n: a for n, a in named.items() if a is not None})
        text = {"key": key, "result": result, "arrays": list(named), "single": single}
        path.write_text(json.dumps(text))
        spent = time.monotonic() - begin
        print(f"  {layout} {gamma_db:g} dB {name}: {spent:.0f} s", flush=True)
        return json.loads(json.dumps(result)), w

    return store


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "results/c3/gate")
    parser.add_argument("--work", type=Path, help="directory that keeps finished parts")
    parser.add_argument("--layouts", nargs="+", choices=LAYOUTS, default=LAYOUTS)
    parser.add_argument("--seconds", type=float, default=np.inf, help="start no part after this")
    parser.add_argument("--render", action="store_true", help="write the text from g1.json only")
    args = parser.parse_args(argv)
    path = args.out / "g1.json"
    if args.render:
        data = json.loads(path.read_text())
    else:
        if args.work is None:
            parser.error("--work is needed to compute")
        state, until, points = code_state(), time.monotonic() + args.seconds, []
        stores, further = {}, None
        try:
            for layout in args.layouts:
                for gamma_db in TARGETS_DB:
                    store = _store(args.work, layout, gamma_db, state, until)
                    stores[layout, gamma_db] = store
                    points.append(point_job(layout, gamma_db, store))
            further = additions(points, stores)
        except OutOfTime:
            print("stopped for lack of time; run again to continue", flush=True)
        data = collect(points, state)
        if further is not None:
            data["further"] = {
                "uneven_db": UNEVEN_DB,
                "starts": {"paired": list(PAIRED_STARTS), "unpaired": list(UNPAIRED_STARTS)},
                "points": further,
            }
        args.out.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    (args.out / "G1.md").write_text(render(data))
    print(f"{path}: {data['verdict']['gate']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
