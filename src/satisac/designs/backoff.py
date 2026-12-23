"""Distortion-unaware designs driven through the real amplifiers (design D2).

The precoder is designed for ideal amplifiers and a per-element power limit below saturation;
the back-off is the only protection against distortion and :func:`best_backoff` searches it.
Two ways of applying the design to the amplifiers are provided:

* ``reference="output"`` (the baseline of the study): the design gives the wanted *output*
  of each element. The drive of each element is set so that the linear part of its output
  equals the design, i.e. the gain compression of the amplifier is compensated, as a
  level-controlled payload does. The designer ignores the distortion, not the compression.
* ``reference="input"`` (naive variant): the design is fed to the amplifier inputs unchanged.
"""

import numpy as np

from .. import pa
from ..evaluate import Evaluation, evaluate
from ..scenario import Scenario
from .common import DesignResult
from .firstorder import solve_first_order

REACH_TOL = 1e-4  # relative power excess over the drive limit; the design solver accepts as much
CAP_TOL = 1e-4  # the back-off under a DC cap is accepted when the load is this close to the cap
MARGIN_TOL_DB = 0.005  # a margin bracket below this width is not divided further
NEAR_DB = 1.0  # a back-off whose max-min design misses by more than this is given up
EVM_NEAR_DB = 6.0  # the same for the error-vector magnitude, whose minimum can lie far below it
EVM_PROBES_DB = (1.5, 0.5, 3.0)  # margins below the largest one tried for that minimum
EVM_GIVE_UP_DB = 0.5  # a back-off that misses the limit by more than this after them is given up
MIN_STEP_DB = 0.02  # smallest back-off step of the interval halving


def linear_part_power(amp, p, order: int = 96):
    """Power of the linear (Bussgang) part of the output for a Gaussian drive of power ``p``."""
    p = np.asarray(p, dtype=float)
    return p * np.abs(pa.bussgang_gain(amp, p, order=order)) ** 2


def compensate_drive(amp, w: np.ndarray, p_drive_max: float, order: int = 96):
    """Input precoder whose linear part after the amplifiers equals ``w``.

    Returns ``(w_in, reachable)``. Element ``n`` is driven with the power ``p_n <= p_drive_max``
    at which the linear part of its output has the power of row ``n`` of ``w`` (bisection; the
    linear-part power grows with the drive). Rows that ask for more than the drive limit gives
    are driven at the limit. ``reachable`` is False if some row asks for more by a relative
    excess above ``REACH_TOL``, the power violation the design solver may leave.
    """
    target = np.sum(np.abs(w) ** 2, axis=1)
    top = linear_part_power(amp, np.full_like(target, p_drive_max), order)
    lo, hi = np.zeros_like(target), np.full_like(target, p_drive_max)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        below = linear_part_power(amp, np.maximum(mid, 1e-30), order) < target
        lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
    p_in = np.where(target >= top, p_drive_max, 0.5 * (lo + hi))
    b = pa.bussgang_gain(amp, np.maximum(p_in, 1e-30), order=order)
    scale = np.sqrt(p_in / np.maximum(target, 1e-300)) * np.exp(-1j * np.angle(b))
    return w * scale[:, None], bool(np.all(target <= top * (1 + REACH_TOL)))


def design_with_backoff(
    scn: Scenario,
    gamma_design,
    backoff_db: float,
    hardware: str = "per_element",
    reference: str = "output",
    p_drive_max: float = 10.0,
    **kwargs,
) -> DesignResult:
    """Ideal-amplifier design at a per-element limit ``backoff_db`` below saturation.

    With ``reference="output"`` the returned precoder is the *input* precoder after drive
    compensation and ``feasible`` also requires every element to be reachable.
    """
    if reference not in ("output", "input"):
        raise ValueError("reference must be 'output' or 'input'")
    p_elem = 10.0 ** (-backoff_db / 10.0)
    res = solve_first_order(
        scn, gamma_design, hardware, p_elem=p_elem, name=f"D2-{reference}", **kwargs
    )
    info = res.info | {"backoff_db": float(backoff_db), "reference": reference, "w_design": res.w}
    if reference == "input" or not res.feasible:
        return DesignResult(res.name, res.w, res.feasible, res.value, info)
    w_in, reachable = compensate_drive(scn.amp, res.w, p_drive_max)
    return DesignResult(res.name, w_in, reachable, res.value, info | {"reachable": reachable})


def backoff_grid(amp, p_drive_max: float, n_points: int = 16, step_db: float = 0.75) -> np.ndarray:
    """Output back-off grid starting at the largest linear-part power the drive limit allows."""
    start = -10.0 * np.log10(float(linear_part_power(amp, p_drive_max)))
    return start + 1e-6 + step_db * np.arange(n_points)


class _Search:
    """State of :func:`best_backoff`: all evaluated designs, kept per back-off.

    What is done at a back-off (:meth:`advance`) depends on that back-off alone, not on the DC
    cap it is searched for. The searches for several caps therefore share their designs without
    influencing each other.

    ``evm_max`` is the limit on the error-vector magnitude of a row (None: no limit). ``memo``
    holds the designs and evaluations of earlier searches of the same problem; they do not depend
    on ``evm_max`` and are taken from there instead of being made again.
    """

    def __init__(
        self,
        scn,
        gamma,
        margins,
        hardware,
        rel_tol,
        reference,
        p_drive_max,
        refine,
        kwargs,
        evm_max=None,
        memo=None,
    ):
        self.scn, self.gamma, self.hardware = scn, gamma, hardware
        self.margins = sorted(float(m) for m in margins)
        self.rel_tol, self.reference, self.p_drive_max = rel_tol, reference, p_drive_max
        self.refine, self.kwargs = refine, kwargs
        self.evm_max = evm_max
        self.memo = {} if memo is None else memo
        self.table = []
        self.rows = {}  # back-off -> rows of the table
        self.done = set()  # back-offs whose margin search has ended
        self.steps = {}  # back-off -> margin bisection steps made
        self.same_end = {}  # back-off -> (end moved last, how often in a row)
        self.w_top = {}  # back-off -> design with the largest margin
        self.power_limited = np.inf  # smallest back-off without a design at the smallest margin

    # --- one design ---------------------------------------------------------------------------

    def _scaled(self, designs: dict, backoff_db):
        """Design of the nearest back-off in ``designs``, scaled to the power of ``backoff_db``."""
        if not designs:
            return None
        near = min(designs, key=lambda b: abs(b - backoff_db))
        return designs[near] * 10.0 ** ((near - backoff_db) / 20.0)

    def _start(self, backoff_db, margin_db):
        """Starting point: same back-off, next smaller margin; else the same margin elsewhere."""
        here = {
            r["margin_db"]: r["w_design"]
            for r in self.rows[backoff_db]
            if r["designed"] and not r["max_min"]
        }
        if here:
            return here[max((m for m in here if m <= margin_db), default=min(here))]
        same = {
            b: r["w_design"]
            for b, rows in self.rows.items()
            for r in rows
            if r["designed"] and not r["max_min"] and r["margin_db"] == margin_db
        }
        return self._scaled(same, backoff_db)

    def _design(self, gamma, backoff_db, w0):
        start = {} if w0 is None or "w0" in self.kwargs else {"w0": w0}
        return design_with_backoff(
            self.scn,
            gamma,
            backoff_db,
            self.hardware,
            self.reference,
            self.p_drive_max,
            **start,
            **self.kwargs,
        )

    def _record(self, backoff_db, margin_db, res, max_min=False):
        row = {
            "backoff_db": float(backoff_db),
            "margin_db": float(margin_db),
            "designed": res is not None and bool(res.feasible),
            "meets_target": False,
            "w_design": None if res is None else res.info["w_design"],
            "max_min": max_min,
            "within_evm": True,
        }
        if row["designed"]:
            key = ("evaluation", backoff_db, margin_db, max_min)
            if key not in self.memo:
                self.memo[key] = evaluate(self.scn, res.w)
            ev = self.memo[key]
            ratio = float(np.min(ev.sindr / self.gamma))
            excess_db = sindr_excess_db = 10.0 * np.log10(ratio / (1 - self.rel_tol))
            meets = bool(np.all(ev.sindr >= self.gamma * (1 - self.rel_tol)))
            if self.evm_max is not None:
                evm = float(np.max(ev.evm))
                row["within_evm"] = evm <= self.evm_max
                meets = meets and row["within_evm"]
                excess_db = min(excess_db, 20.0 * np.log10(self.evm_max / max(evm, 1e-300)))
            row |= {
                "meets_target": meets,
                "sensing_gain": ev.sensing_gain,
                "min_sindr": float(ev.sindr.min()),
                "dc_load": ev.dc_load,
                "result": res,
                "evaluation": ev,
                # achieved SINDR over the smallest accepted one, worst user (dB); under a limit
                # on the error-vector magnitude the smaller of this and the distance to the limit
                "excess_db": excess_db,
                "sindr_excess_db": sindr_excess_db,
            }
        self.table.append(row)
        self.rows[backoff_db].append(row)
        return row

    def run(self, backoff_db, margin_db):
        """Design, evaluate and record one back-off and margin of the designable range."""
        key = ("design", backoff_db, margin_db)
        if key not in self.memo:
            self.memo[key] = self._run(backoff_db, margin_db)
        return self._record(backoff_db, margin_db, self.memo[key])

    def _run(self, backoff_db, margin_db):
        gamma = self.gamma * 10 ** (margin_db / 10)
        res = self._design(gamma, backoff_db, self._start(backoff_db, margin_db))
        if not res.feasible and "reachable" not in res.info:
            # the design exists, so the starting point is to blame
            res = self._design(gamma, backoff_db, self.w_top[backoff_db])
        return res

    def _largest_margin(self, backoff_db):
        """``(margin_db, design)`` with the largest margin the ideal design can have."""
        key = ("largest margin", backoff_db)
        if key not in self.memo:
            self.memo[key] = (*self._solve_largest_margin(backoff_db), self.w_top[backoff_db])
        top, res, self.w_top[backoff_db] = self.memo[key]
        return top, res

    def _solve_largest_margin(self, backoff_db):
        w0 = self._scaled(self.w_top, backoff_db)
        res = self._design(None, backoff_db, w0)
        if w0 is not None and not res.feasible:  # the starting point may be the reason
            res = self._design(None, backoff_db, None)
        self.w_top[backoff_db] = res.info["w_design"]
        top = 10.0 * np.log10(res.value / self.gamma)  # one entry per user
        if np.ptp(top) > 1e-9:
            # unequal targets: the max-min design brackets the largest margin, which is then
            # bisected on whether the design exists
            lo, hi = float(top.min()), float(top.max())
            w0 = self.w_top[backoff_db]
            lo = max(lo, self.margins[0])
            res = self._design(self.gamma * 10 ** (lo / 10), backoff_db, w0)
            if not res.feasible:
                return (lo, res) if "reachable" in res.info else (-np.inf, None)
            while hi - lo > MARGIN_TOL_DB:
                mid = 0.5 * (lo + hi)
                trial = self._design(self.gamma * 10 ** (mid / 10), backoff_db, w0)
                if trial.feasible:
                    lo, res = mid, trial
                else:
                    hi = mid
            return lo, res
        w = res.info["w_design"]
        gain = np.sum(np.abs(self.scn.a_target.conj() @ w) ** 2, axis=1)
        res = DesignResult(res.name, res.w, res.feasible, float(gain.min()), res.info)
        return float(top[0]), res

    # --- the margin search at one back-off ----------------------------------------------------

    def _bracket(self, backoff_db):
        """``(largest miss below the smallest hit, smallest hit)``; an entry is None if absent."""
        rows = [r for r in self.rows[backoff_db] if r["designed"]]
        hit = min(
            (r for r in rows if r["meets_target"]), key=lambda r: r["margin_db"], default=None
        )
        miss = max(
            (r for r in rows if hit is None or r["margin_db"] < hit["margin_db"]),
            key=lambda r: r["margin_db"],
            default=None,
        )
        return miss, hit

    def _open(self, backoff_db, shortcut=True):
        """The two ends of the margin range: the largest designable and the smallest margin.

        Without ``shortcut`` the design with the largest margin is made even if a smaller
        back-off is known to be power limited; its DC load is then available.
        """
        self.rows[backoff_db] = []
        self.steps[backoff_db], self.same_end[backoff_db] = 0, (None, 0)
        low = self.margins[0]
        if shortcut and backoff_db >= self.power_limited:  # with less power no design exists either
            self._record(backoff_db, low, None)
            self.done.add(backoff_db)
            return
        top, res = self._largest_margin(backoff_db)
        if top < low - MARGIN_TOL_DB:
            self.power_limited = min(self.power_limited, backoff_db)
        if res is None or not res.feasible:  # no design, or not reachable at the drive limit
            self._record(backoff_db, low, res)
            self.done.add(backoff_db)
            return
        row = self._record(backoff_db, top, res, max_min=True)
        far = row["sindr_excess_db"] < -NEAR_DB or row["excess_db"] < -EVM_NEAR_DB
        if far or top <= low:
            self.done.add(backoff_db)
            return
        if self.run(backoff_db, low)["meets_target"]:
            self.done.add(backoff_db)  # no smaller margin is allowed

    def _probe_for_evm(self, backoff_db):
        """Look for a hit under a limit on the error-vector magnitude.

        The error-vector magnitude falls with the margin at first. Close to the largest margin it
        can rise again, by up to 3 dB for users less than a beamwidth apart, because the designs
        there separate the users at the cost of their received power. The minimum is broad and was
        found up to 2 dB below the largest margin. A few margins tell whether the limit is within
        reach; if so, :meth:`_probe_below_top` looks more closely. A back-off none of whose designs
        misses the limit is searched as without one.
        """
        if self._within_evm(backoff_db):
            self._probe_below_top(backoff_db)
            return
        low, top = self.margins[0], self.rows[backoff_db][0]["margin_db"]
        for distance in EVM_PROBES_DB:
            if top - distance > low and self.run(backoff_db, top - distance)["meets_target"]:
                return
        best = max(r["excess_db"] for r in self.rows[backoff_db] if r["designed"])
        if best >= -EVM_GIVE_UP_DB:
            self._probe_below_top(backoff_db)

    def _within_evm(self, backoff_db):
        return all(r["within_evm"] for r in self.rows[backoff_db])

    def _probe_below_top(self, backoff_db):
        """Look for a hit where the design with the largest margin misses the target.

        The achieved SINDR rises with the margin up to a maximum that can lie below the largest
        margin, because the designs close to it concentrate the distortion on the users.
        """
        low, top = self.margins[0], self.rows[backoff_db][0]["margin_db"]
        tried = [r for r in self.rows[backoff_db] if r["designed"]]
        plain = self._within_evm(backoff_db)  # the SINDR alone keeps the designs from a hit

        def attempt(margin_db):
            row = self.run(backoff_db, margin_db)
            if row["designed"]:
                tried.append(row)
            return row["meets_target"]

        for distance in (1.0, 0.5, 0.2, 0.05, 0.01, 2.0):
            if not plain and distance in EVM_PROBES_DB:
                continue  # tried already
            if top - distance > low and attempt(top - distance):
                return
        for _ in range(3):
            tried.sort(key=lambda r: r["margin_db"])
            k = max(range(len(tried)), key=lambda i: tried[i]["excess_db"])
            if tried[k]["excess_db"] < (-0.1 if plain else -EVM_GIVE_UP_DB):
                return  # the maximum is not that sharp
            for other in (
                tried[k - 1] if k else None,
                tried[k + 1] if k + 1 < len(tried) else None,
            ):
                if other is not None and abs(other["margin_db"] - tried[k]["margin_db"]) > 0.01:
                    if attempt(0.5 * (other["margin_db"] + tried[k]["margin_db"])):
                        return

    def advance(self, backoff_db):
        """One more step of the margin search at ``backoff_db``."""
        if backoff_db not in self.rows:
            self._open(backoff_db)
            return
        miss, hit = self._bracket(backoff_db)
        if hit is None:
            if self.evm_max is None:
                self._probe_below_top(backoff_db)
            else:
                self._probe_for_evm(backoff_db)
            if self._bracket(backoff_db)[1] is None:
                self.done.add(backoff_db)
            return
        if miss is None:
            self.done.add(backoff_db)
            return
        # coarse values: the smallest margin of the grid that can make up for the shortfall
        lo, hi = miss["margin_db"], hit["margin_db"]
        tried = {r["margin_db"] for r in self.rows[backoff_db]}
        coarse = [m for m in self.margins if lo - miss["excess_db"] <= m < hi and m not in tried]
        if coarse and self.steps[backoff_db] == 0:
            self.run(backoff_db, coarse[0])
            return
        slack_db = -10.0 * np.log10(1 - self.rel_tol) / 4.0
        if (
            hit["excess_db"] <= slack_db
            or hi - lo < MARGIN_TOL_DB
            or self.steps[backoff_db] >= self.refine
        ):
            self.done.add(backoff_db)
            return
        self.steps[backoff_db] += 1
        end, repeats = self.same_end[backoff_db]
        mid = 0.5 * (lo + hi)
        if repeats < 2:  # interpolate; halve the bracket if the same end moved twice in a row
            share = (0.5 * slack_db - miss["excess_db"]) / (hit["excess_db"] - miss["excess_db"])
            mid = lo + min(max(share, 0.01), 0.99) * (hi - lo)
        row = self.run(backoff_db, mid)
        moved = "hit" if row["meets_target"] else "miss"
        self.same_end[backoff_db] = (moved, repeats + 1 if moved == end and repeats < 2 else 1)
        if not row["designed"]:  # a solver failure inside the designable range
            self.done.add(backoff_db)

    # --- several back-offs --------------------------------------------------------------------

    def hit(self, backoff_db, cap):
        """Row with the largest illumination that meets the target and the cap, or None."""
        return _best(self.rows.get(backoff_db, ()), cap)

    def bound(self, backoff_db, cap):
        """Largest illumination this back-off can still give.

        The illumination of the ideal design falls with the margin, and the distortion adds
        little to it, so the largest margin that misses the target bounds everything the margin
        search can still find.
        """
        if backoff_db not in self.rows:
            return np.inf
        if backoff_db in self.done:
            row = self.hit(backoff_db, cap)
            return -np.inf if row is None else row["sensing_gain"]
        miss, hit = self._bracket(backoff_db)
        if hit is None or miss is None:
            return np.inf
        return miss["sensing_gain"]

    def best(self, backoffs, cap):
        """Best row over ``backoffs`` under ``cap``, or None.

        The back-off with the largest bound is advanced until the largest bound belongs to a
        finished back-off, so no back-off is given up that could still be the best.
        """
        while True:
            lead = max(sorted(backoffs), key=lambda b: self.bound(b, cap))
            if lead in self.done:
                return self.hit(lead, cap)
            self.advance(lead)

    def finish(self, backoff_db):
        """Run the margin search at one back-off to its end."""
        while backoff_db not in self.done:
            self.advance(backoff_db)

    def nearest_miss(self, backoffs, cap):
        """Row that misses by least under ``cap``, or None if all are far off.

        The miss is that of the SINDR target or, if it is larger, that of the limit on the
        error-vector magnitude (``excess_db``).
        """
        rows = [
            r
            for b in backoffs
            for r in self.rows.get(b, ())
            if r["designed"] and (cap is None or r["dc_load"] <= cap * (1 + 1e-9))
        ]
        row = max(rows, key=lambda r: r["excess_db"], default=None)
        return None if row is None or row["excess_db"] < -NEAR_DB else row

    def full_drive_backoff(self, cap, backoff_min):
        """Back-off at which the DC load is ``cap`` if every element is at its power limit.

        ``-inf`` if the load stays below the cap even at the drive limit.
        """
        amp = self.scn.amp
        p_max = self.p_drive_max if self.reference == "output" else 10.0 ** (-backoff_min / 10.0)
        if float(pa.mean_envelope(amp, np.asarray(float(p_max)))) <= cap:
            return -np.inf
        lo, hi = 0.0, float(p_max)
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if float(pa.mean_envelope(amp, np.asarray(mid))) < cap * (1 - 0.3 * CAP_TOL):
                lo = mid
            else:
                hi = mid
        p = 0.5 * (lo + hi)
        if self.reference == "output":
            p = float(linear_part_power(amp, p))
        return -10.0 * np.log10(p)

    def cap_backoff(self, cap, backoff_min, steps):
        """Smallest back-off whose designs respect ``cap``, or None if the cap does not bind.

        The start is :meth:`full_drive_backoff`. The load of the designs made there (whether or
        not they meet the target) then corrects it, which matters only if some elements stay
        below their limit. The load is then usually smaller than assumed, and the back-off wanted
        can be smaller than the start. At a back-off with too little power for the target,
        the load of the max-min design is used; for unequal targets no design is made there,
        and the interval towards ``backoff_min`` is halved instead.
        """
        b = self.full_drive_backoff(cap, backoff_min)
        if b <= backoff_min:
            return None
        lo, hi = backoff_min, None
        upper = np.inf  # smallest back-off known to be too large
        for _ in range(steps):
            if b not in self.rows:
                self._open(b, shortcut=False)  # must not depend on earlier searches
            loads = [r["dc_load"] for r in self.rows[b] if r["designed"]]
            if not loads and b >= self.power_limited:
                upper = b
                b = 0.5 * (lo + upper)
                continue
            if not loads:  # not reachable at the drive limit
                break
            if not all(cap * (1 - CAP_TOL) <= load <= cap for load in loads):
                self.finish(b)
            row = self.hit(b, None) or max(
                (r for r in self.rows[b] if r["designed"]), key=lambda r: r["excess_db"]
            )
            load = row["dc_load"]
            if load <= cap:
                hi = upper = b
                if load >= cap * (1 - CAP_TOL):
                    break
            else:
                lo = b
            step = b + 20.0 * np.log10(load / (cap * (1 - 0.3 * CAP_TOL)))
            step = step if lo < step < upper else 0.5 * (lo + min(upper, b + 1.0))
            if abs(step - b) < 1e-5:
                break
            b = step
        return b if hi is None else hi


def _neighbours(values, centre: float):
    """Nearest of ``values`` on each side of ``centre``, at least two smallest steps away."""
    gap = 2.0 * MIN_STEP_DB
    left = [v for v in values if v <= centre - gap]
    right = [v for v in values if v >= centre + gap]
    return ([max(left)] if left else []) + ([min(right)] if right else [])


def best_backoff(
    scn: Scenario,
    gamma_target,
    backoff_grid_db=None,
    margin_grid_db=(0.0, 0.5, 1.0, 2.0, 3.0, 5.0),
    hardware: str = "per_element",
    rel_tol: float = 1e-4,
    dc_cap: float | None = None,
    reference: str = "output",
    p_drive_max: float = 10.0,
    refine: int = 12,
    refine_dc_caps=(),
    cap_refine: int = 6,
    backoff_refine: int = 3,
    evm_max: float | None = None,
    memo: dict | None = None,
    only_dc_cap: bool = False,
    **kwargs,
) -> tuple[DesignResult | None, Evaluation | None, list[dict]]:
    """Best distortion-unaware operating point that really meets ``gamma_target``.

    The linear design aims a *margin* above the target to leave room for the distortion. Over
    the back-off and the margin, the search looks for the design with the largest achieved
    illumination among those whose achieved SINDR, evaluated with the amplifier, is at least
    ``gamma_target * (1 - rel_tol)`` for every user and whose DC load is at most ``dc_cap`` (if
    given). It returns ``(result, evaluation, table)``; the first two are None if no such design
    was found. The table holds one row per design made. :func:`pick` selects from it for each of
    ``refine_dc_caps``, for which the same search is run, and for no cap.

    *Margin at one back-off.* The rate form of the ideal design gives the largest margin that can
    be designed (for unequal targets: bisection on whether the design exists). The margin range
    goes from the smallest value of ``margin_grid_db`` to that margin. If the design at the upper
    end misses the target by less than ``NEAR_DB``, margins just below it are tried as well,
    because the achieved SINDR can have its maximum there; if it misses by more, the back-off is
    given up. Once some margin meets the target, the values of ``margin_grid_db`` that can make
    up for the shortfall of the largest miss are tried in ascending order until one meets the
    target or none is left between the two ends. The bracket between the largest margin that
    misses and the smallest that meets the target is then divided further, by linear
    interpolation of the achieved SINDR in dB and by halving when the interpolation moves the same
    end twice. This ends when the achieved SINDR is within ``rel_tol / 4`` (in dB) of the smallest
    accepted value, when the bracket is below ``MARGIN_TOL_DB`` or after ``refine`` divisions
    (0: grid values only). The design returned therefore usually lies below ``gamma_target`` by
    most of ``rel_tol``; a design that meets the target exactly is at a disadvantage against it.

    *Error-vector magnitude.* With ``evm_max`` (a ratio) a design counts as meeting the target only
    if its symbol-rate error-vector magnitude (:attr:`satisac.evaluate.Evaluation.evm`) is at most
    ``evm_max`` at every user. The searches above and below then work with the smaller of the two
    distances, that of the SINDR to the target and that of the error-vector magnitude to its
    limit, both in dB of power. What they assume about the margin holds for the second distance up
    to its maximum, which can lie some decibels below the largest margin when users are close to
    each other. A back-off is therefore not given up because the design with the largest margin
    misses the limit; margins below it are tried first.

    *Back-off.* The values of ``backoff_grid_db`` are searched best first: the illumination falls
    with the margin, so the largest margin that misses the target bounds what a back-off can
    give, and a margin search is broken off once that bound is below the best design found. The
    interval to the neighbour on each side of the best back-off is then halved ``backoff_refine``
    times (to about 0.1 dB for the default grid). If nothing meets the target but some design
    misses it by less than ``NEAR_DB``, the halving is done around the back-off with the largest
    achieved SINDR. The grid defaults to :func:`backoff_grid` for the output reference; for the
    input reference it must be given (negative values overdrive).

    *DC cap.* For each cap that binds, the back-off at which the load meets the cap (within
    ``CAP_TOL``) is computed for elements at their power limit and corrected, in at most
    ``cap_refine`` steps, with the load of the designs made there, whether or not they meet the
    target. For unequal targets no design exists where the power is too low; a step then halves
    the interval towards the smallest grid value. The search then runs on that back-off and the
    larger grid values, including the interval halving. ``cap_refine=0`` leaves the grid values
    alone. The rows used for a cap are marked with it, so the result for one cap does not depend
    on the other caps passed. ``only_dc_cap`` leaves out the search without a cap.

    *Repeated searches.* ``memo``, a dictionary the caller keeps, collects the designs made and
    their evaluations. A search of the same problem (every argument but ``evm_max``, the grids,
    the caps and the numbers of refinements unchanged) that is given the same dictionary uses
    them again.
    """
    if backoff_grid_db is None:
        if reference != "output":
            raise ValueError("backoff_grid_db is required for the input reference")
        backoff_grid_db = backoff_grid(scn.amp, p_drive_max)
    grid = sorted({float(b) for b in backoff_grid_db})
    gamma = np.broadcast_to(np.asarray(gamma_target, dtype=float), (scn.k,))
    search = _Search(
        scn,
        gamma,
        margin_grid_db,
        hardware,
        rel_tol,
        reference,
        p_drive_max,
        refine,
        kwargs,
        evm_max,
        memo,
    )
    used = {}  # cap -> back-offs searched for it
    free = () if only_dc_cap and dc_cap is not None else (None,)
    for cap in dict.fromkeys((*free, dc_cap, *refine_dc_caps)):
        values = set(grid)
        if cap is not None and cap_refine > 0:
            b_cap = search.cap_backoff(cap, grid[0], cap_refine)
            if b_cap is not None:
                values = {b_cap, *(b for b in grid if b > b_cap)}
        best = search.best(values, cap)
        for _ in range(backoff_refine):
            centre = best or search.nearest_miss(values, cap)
            if centre is None:
                break
            b = centre["backoff_db"]
            new = {0.5 * (b + other) for other in _neighbours(values, b)}
            if not new:
                break
            values |= new
            best = search.best(values, cap)
        used[cap] = values
    for row in search.table:
        row["caps"] = tuple(c for c, values in used.items() if row["backoff_db"] in values)
    best = pick(search.table, dc_cap)
    if best is None:
        return None, None, search.table
    return best["result"], best["evaluation"], search.table


def _best(rows, cap):
    """Row with the largest illumination among those that meet the target and the cap."""
    ok = [
        r for r in rows if r["meets_target"] and (cap is None or r["dc_load"] <= cap * (1 + 1e-9))
    ]
    return max(ok, key=lambda r: r["sensing_gain"], default=None)


def pick(table: list[dict], dc_cap: float | None = None) -> dict | None:
    """Row of a :func:`best_backoff` table with the largest illumination that meets the target.

    If the table was searched for ``dc_cap``, only the rows of that search are considered;
    otherwise all rows are, and the result is then only as good as the rows that happen to lie
    under the cap.
    """
    own = [r for r in table if dc_cap in r.get("caps", ())]
    return _best(own or table, dc_cap)
