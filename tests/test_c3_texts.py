"""Generated texts of the C3 paper and notes: which sentences the stored numbers permit."""

import copy
import dataclasses
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

import pytest

from satisac import scenarios, study

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results" / "c3" / "data"
RULE = 0.175
NEW_KEYS = ("evm", "calibration", "amplitude_factor", "amplitude_resolution", "reason", "taken")
NEW_KEYS += ("converged", "block_sindr_measured_db", "block_evm_measured")


def _module(name):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


rep = _module("c3_report")
paper = _module("c3_paper")
notes = _module("c3_notes")


def results(root, data):
    """Reader of the results that the report makes from the files in ``data``."""
    assert rep.main(["--data", str(data), "--out", str(root)]) == 0
    return paper.Results(root)


def plain(fr):
    """A front without the rule, the mask, the calibration and their marks, whatever is stored."""
    limits = fr.get("limits") or {}
    limits.pop("emission", None)
    if limits.get("gauss_drive_db") is not None:
        limits["gauss_drive_db"] = -1.52
    for p in fr["points"] if isinstance(fr["points"], list) else fr["points"].values():
        (p.get("limits") or {}).pop("emission", None)
        for rec in p["designs"].values():
            for key in NEW_KEYS:
                rec.pop(key, None)
    fr.pop("run", None)
    return fr


def load(name):
    return plain(json.loads((DATA / f"{name}.json").read_text()))


@pytest.fixture(scope="module")
def stored(tmp_path_factory):
    """The results of the repository as old results: neither the rule nor a calibration.

    D4 - D3 of the main case is set to the ratio of the permitted output powers.
    """
    root = tmp_path_factory.mktemp("stored")
    (root / "data").mkdir()
    for f in DATA.glob("*.json"):
        text = json.dumps(load(f.stem)) if f.stem.startswith(("front", "limits")) else f.read_text()
        (root / "data" / f.name).write_text(text)
    r = results(root, root / "data")
    ratio = r.power(paper.MAIN)["shaped"]["ratio_db"][0]
    r.gaps[paper.MAIN]["D4 - D3, shaped"] |= {"low": ratio, "middle": ratio}
    return r, paper.drive_limit_values()


def calibrated(fr, rule=RULE, block=True):
    """A stored front as a run with the rule and the calibration would write it.

    The rule binds at the first target of D2 and D3 and closes the second target of D2. D4 is at
    0.9 of its amplitude at the first target, and no D4 design reaches the last one after pulse
    shaping. At the third target every design is 0.3 dB above it, D4 outside its window and from a
    block solver that did not converge. D3 is the D2 design at the first target.
    """
    emission = scenarios.emission_limit("s8_nadir", mask=True, evm_max=rule)
    fr["limits"] |= {"emission": dataclasses.asdict(emission), "gauss_drive_db": -0.91}
    last = len(fr["points"]) - 1
    for i, p in enumerate(fr["points"]):
        p.pop("limits", None)
        for name, rec in p["designs"].items():
            base = name.split("@")[0]
            if base not in ("D2", "D3", "D4") or not rec.get("feasible"):
                continue
            over = {0: 0.08, 2: 0.3}.get(i, 0.04)
            cal = {"sindr_target_db": p["gamma_db"], "sindr_aim_db": p["gamma_db"] + 0.3}
            cal |= {"sindr_measured_db": p["gamma_db"] + over, "designs": 2 + i % 3, "trials": []}
            rec["calibration"] = cal | {"seconds": 1.0, "in_window": not (base == "D4" and i == 2)}
            # the reported block next to the measurement, whatever the stored record holds
            rec["shaped"]["min_sindr_db"] = cal["sindr_measured_db"] - 0.02
            rec["shaped"]["evm_max"] = 1.03 * rule if i == 0 else 0.5 * rule
            if block:
                rec["evm"] = {"rule": rule, "binding": i == 0 and base != "D4"}
                rec["evm"]["calibration_measured"] = 0.98 * rule if i == 0 else 0.5 * rule
            if base == "D3":
                rec["taken"] = "D2" if i == 0 else "D3"
            if base == "D4":
                rec["amplitude_factor"] = 0.9 if i == 0 else 1.0
                rec["amplitude_resolution"] = 0.025 if i == 0 else None
                if i == 0:  # the amplitudes tried, the largest one without an admissible design
                    rec["calibration"]["trials"] = [
                        {"amplitude_factor": x, "admissible": x < 1.0, "ok": False}
                        for x in (1.0, 0.9, 0.925)
                    ]
                rec["converged"] = i != 2
        if i == 1:
            p["designs"]["D2"] = {"feasible": False, "reason": rep.EVM_REASON}
        if i == last:
            p["designs"]["D4"] = {"feasible": False, "reason": study.SINDR_REASON}
    return fr


def new_run(root, **kwargs):
    data = root / "data"
    data.mkdir()
    main = load(f"front_{paper.MAIN}")
    fronts = {paper.MAIN: {}, "k8_vsat_p2_k4": {"key": "k8_vsat"}}
    for x in (3.0, 7.0):
        fronts[f"{paper.MAIN}_obo{x:g}"] = {"obo": x}
    for name, extra in fronts.items():
        fr = calibrated(copy.deepcopy(main), **kwargs)
        fr["spec"] |= extra | {"name": name}
        obo = extra.get("obo", 5.0)
        ref = {"permitted_obo_gauss_db": 3.4, "shortfall_db": max(0.0, 3.4 - obo)}
        fr["meta"] |= {"reference_obo_db": obo, "reference_point": ref}
        (data / f"front_{name}.json").write_text(json.dumps(fr))
    sweep = load("limits")
    emission = dataclasses.asdict(scenarios.emission_limit("s8_nadir", mask=True, evm_max=RULE))
    for key, p in sweep["points"].items():
        if not key.startswith("none"):
            p["limits"]["emission"] = emission | {"aclr_min_db": float(key.split("_")[0])}
        if kwargs.get("block", True):
            for d in ("D2", "D3", "D4"):
                p["designs"].get(d, {})["evm"] = {"rule": RULE, "binding": d == "D3"}
    (data / "limits.json").write_text(json.dumps(sweep))
    return results(root, data)


@pytest.fixture(scope="module")
def ruled(tmp_path_factory):
    return new_run(tmp_path_factory.mktemp("ruled")), paper.drive_limit_values()


def bind(r, cases, designs=("D2", "D3"), binding=2, stopped=()):
    """Records of the rule in the summary: it binds for ``designs`` in ``cases``."""
    rules = dataclasses.asdict(scenarios.emission_limit("s8_nadir", mask=True, evm_max=RULE))
    for c in cases:
        r.front[c]["limits"]["emission"] = rules
        r.summary.setdefault("evm_rule", {})[c] = {
            d: {
                "found": 5,
                "binding": None if binding is None else binding * (d in designs),
                "stopped": list(stopped),
            }
            for d in ("D2", "D3", "D4")
        }


# The texts that give a reason for the lead of D4 or a distance to a bound. The abstract (about 250
# words) does neither; test_the_abstract_gives_no_reason_and_no_distance holds it to that.
PARTS = (paper.discussion, paper.conclusion)


def first_record(r, design="D4"):
    """The record that the front of the main case takes at its low end after pulse shaping."""
    return paper.used_points(r, design, 0.0)[0][3]


SOLE_CAUSE = (  # the sentences that name the permitted power as the reason
    "What a constant envelope buys is permitted output power",
    "because the emission requirement permits it a larger output power",
)


# ------------------------------------------------------------- where the advantage of D4 comes from


def test_the_power_ratio_is_the_reason_only_where_the_numbers_agree_and_the_rule_is_idle(stored):
    r, lim = copy.deepcopy(stored)
    for part, claim in zip(PARTS, SOLE_CAUSE, strict=True):
        assert claim in part(r, lim)
    assert "belirleyici olan" in notes.notes(r, lim)
    gap = r.gaps[paper.MAIN]["D4 - D3, shaped"]
    ratio = r.power(paper.MAIN)["shaped"]["ratio_db"]
    for key in ("low", "middle"):  # one disagreeing value is enough
        other = copy.deepcopy(r)
        other.gaps[paper.MAIN]["D4 - D3, shaped"][key] = ratio[1] + 1.5
        off = f"{1.5 + ratio[1] - ratio[0] + 0.005:.2f}"[:3]
        for part, claim in zip(PARTS, SOLE_CAUSE, strict=True):
            text = part(other, lim)
            assert (
                claim not in text and f"lies up to {off}" in text and " dB above this ratio" in text
            )
            assert "the ratio alone does not explain it" in text
            assert "error-vector magnitude" not in text and "contribute" not in text
        turkish = notes.notes(other, lim)
        assert "belirleyici olan" not in turkish and "oran tek başına" in turkish
        assert f"{off.replace('.', ',')}" in turkish and "dB üstünde" in turkish
    gap |= {"low": ratio[1] - 1.0, "middle": ratio[0]}  # as far below it as above
    assert not paper.advantage(r)["follows"]
    assert "dB below this ratio" in paper.conclusion(r, lim)
    assert "dB altında; oran tek başına" in notes.notes(r, lim)
    # just inside and just outside the stated tolerance
    for shift, follows in ((-0.01, True), (0.01, False)):
        gap |= {"low": ratio[0], "middle": ratio[0] + 0.2 + shift}
        r.power(paper.MAIN)["shaped"]["ratio_db"] = [ratio[0], ratio[0]]
        assert paper.advantage(r)["follows"] is follows


@pytest.mark.parametrize("how", [{}, {"binding": 0, "stopped": [-10.0]}])
def test_a_binding_rule_forbids_the_simple_reason(stored, how):
    r, lim = copy.deepcopy(stored)
    bind(r, [paper.MAIN], **how)
    where = (
        "is met by no design found at 1 target of D3, 1 target of D4"
        if how
        else "binds at 2 of 5 points of D3 in"
    )
    for part, claim in zip(PARTS, SOLE_CAUSE, strict=True):
        text = part(r, lim)
        assert claim not in text and "no net effect on the difference is visible" in text
        assert "contribute" not in text
        assert where in text
    assert "practical question behind Q2" not in paper.discussion(r, lim)
    turkish = notes.notes(r, lim)
    assert "belirleyici olan" not in turkish and turkish.count("net bir etkisi görünmüyor") == 2
    own = "D3: kuralı tutan tasarım bulunmayan 1 hedef" if how else "D3: 5 noktanın 2 tanesinde"
    assert turkish.count(own) >= 2
    r, lim = copy.deepcopy(stored)
    bind(r, [paper.MAIN], designs=("D2",))  # the rule binds for neither of the two compared
    for part, claim in zip(PARTS, SOLE_CAUSE, strict=True):
        assert claim in part(r, lim)


@pytest.mark.parametrize("shift", [1.0, -1.0])
@pytest.mark.parametrize("cause", ["D3", "D4", "lowered"])
def test_a_cause_is_named_only_where_its_sign_fits(stored, shift, cause):
    """What costs D3 illumination raises D4 - D3, what costs D4 illumination lowers it."""
    r, lim = copy.deepcopy(stored)
    ratio = r.power(paper.MAIN)["shaped"]["ratio_db"][0]
    r.gaps[paper.MAIN]["D4 - D3, shaped"] |= {"low": ratio + shift, "middle": ratio + shift}
    if cause == "lowered":
        first_record(r)["amplitude_factor"] = 0.8
        r.summary["front_reading"][paper.MAIN].pop(
            "D4", None
        )  # the notes count what the front shows
        words, own = "below the amplitude its drive cap allows at 1 point", "D4 1 noktada izin"
    else:
        bind(r, [paper.MAIN], designs=(cause,))
        words, own = f"binds at 2 of 5 points of {cause} in", f"{cause}: 5 noktanın 2 tanesinde"
    fits = (shift > 0) == (cause == "D3")
    assert paper.causes(paper.advantage(r)) == (([cause], []) if fits else ([], [cause]))
    text = paper.cause_text(paper.advantage(r))
    assert f"dB {'above' if shift > 0 else 'below'} this ratio" in text and words in text
    assert ("; this can contribute to the deviation" in text) is fits
    assert ("; this acts in the opposite direction" in text) is not fits
    assert ("the ratio alone does not explain it" in text) is not fits
    assert text in paper.discussion(r, lim) and text in paper.conclusion(r, lim)
    turkish = notes.cause_notes(paper.advantage(r))
    assert f"dB {'üstünde' if shift > 0 else 'altında'}" in turkish and own in turkish
    assert ("Sapmaya katkısı olabilecekler: " in turkish) is fits
    assert ("Ters yönde etkileyenler: " in turkish) is not fits
    assert ("oran tek başına" in turkish) is not fits
    assert notes.notes(r, lim).count(turkish) == 2


def test_both_directions_are_told_apart(stored):
    r, _ = copy.deepcopy(stored)
    ratio = r.power(paper.MAIN)["shaped"]["ratio_db"][0]
    bind(r, [paper.MAIN])
    r.summary["evm_rule"][paper.MAIN]["D4"]["binding"] = 3
    r.gaps[paper.MAIN]["D4 - D3, shaped"] |= {"low": ratio - 1.0, "middle": ratio}
    text = paper.cause_text(paper.advantage(r))
    first, second = text.index("3 of 5 points of D4"), text.index("2 of 5 points of D3")
    assert first < text.index("can contribute") < second < text.index("opposite direction")
    assert text.count("error-vector magnitude rule") == 1
    r.gaps[paper.MAIN]["D4 - D3, shaped"] |= {"low": ratio - 1.0, "middle": ratio + 1.0}
    text = paper.cause_text(paper.advantage(r))
    assert "above and up to" in text and "opposite" not in text


def test_a_rule_without_stored_counts_leaves_the_cause_open(stored):
    r, lim = copy.deepcopy(stored)
    bind(r, r.cases(paper.LIMITED, "D3 - D2"), binding=None)
    for part, claim in zip(PARTS, SOLE_CAUSE, strict=True):
        text = part(r, lim)
        assert claim not in text and "do not say where the error-vector magnitude rule" in text
        assert "the distance to it may contain the cost of the rule" in text
    assert "nerede bağladığını söylemiyor" in notes.notes(r, lim)
    # the sections, where the bounds are quoted
    own = [paper.MAIN]
    assert "may contain the cost of the rule" in paper.evm_text(r, own)
    assert "may contain" not in paper.evm_text(r, own, bounds=False)
    assert "içerebilir" in "\n".join(notes.evm_notes(r, own))
    # a design without a point has nothing to be unknown about
    for d in ("D2", "D3", "D4"):
        r.summary["evm_rule"][paper.MAIN][d]["found"] = 0
    assert not paper.evm_unknown(r, own, paper.evm_counts(r, own))


def test_the_sign_of_the_advantage_follows_the_data(stored):
    r, lim = copy.deepcopy(stored)
    r.gaps[paper.MAIN]["D4 - D3, shaped"]["middle"] = -0.3
    assert "0.3 dB less than the amplifier-aware" in paper.abstract(r, lim)
    assert "0.3 dB less than the amplifier-aware" in paper.conclusion(r, lim)
    assert "0,3 dB daha az" in notes.notes(r, lim)


@pytest.mark.parametrize("shift", [1.0, -1.0])
def test_a_rule_without_counts_can_explain_a_deviation_of_either_sign(stored, shift):
    r, _ = copy.deepcopy(stored)
    bind(r, [paper.MAIN], binding=None)
    ratio = r.power(paper.MAIN)["shaped"]["ratio_db"][0]
    r.gaps[paper.MAIN]["D4 - D3, shaped"] |= {"low": ratio + shift, "middle": ratio + shift}
    assert paper.causes(paper.advantage(r)) == (["unknown"], [])


@pytest.mark.parametrize("position, near", [(0, True), (-1, False)])
@pytest.mark.parametrize("design, how", [("D3", "binds"), ("D3", "stops"), ("D4", "lowered")])
def test_only_points_that_set_the_quoted_rates_count_as_a_cause(
    stored, position, near, design, how
):
    """The low and middle rates are quoted; a point above them cannot act on these values."""
    r, _ = copy.deepcopy(stored)
    points = [p for p in r.front[paper.MAIN]["points"] if p["designs"][design].get("feasible")]
    p = points[position]
    if how == "lowered":
        (first_record(r) if near else p["designs"][design])["amplitude_factor"] = 0.9
    else:
        stopped = [p["gamma_db"]] if how == "stops" else []
        bind(r, [paper.MAIN], designs=(design,), binding=int(how == "binds"), stopped=stopped)
        if how == "binds":
            p["designs"][design]["evm"] = {"rule": RULE, "binding": True}
        r.summary["evm_rule"][paper.MAIN]["D4"]["stopped"] = []
    why = paper.advantage(r)
    assert bool(why["rule"] or why["lowered"]) is near and why["follows"] is not near
    assert not why["unknown"]


def test_the_last_point_that_counts_is_the_first_one_past_the_rate(stored):
    r, _ = stored
    points = sorted(
        (rec["shaped"]["min_rate"], p["gamma_db"])
        for p in r.front[paper.MAIN]["points"]
        if (rec := p["designs"]["D3"]).get("feasible")
    )
    (a, _), (b, target) = points[1:3]
    assert paper.last_target(r, "D3", 0.5 * (a + b)) == target == paper.last_target(r, "D3", b)
    assert paper.last_target(r, "D3", points[-1][0] + 0.1) == float("inf")


def test_counts_of_the_rule_are_summed_over_cases(stored):
    r, _ = copy.deepcopy(stored)
    cases = [paper.MAIN, "s8_nadir_p3_k4"]
    bind(r, cases, stopped=[1.0])
    counts = paper.evm_counts(r, cases)
    assert counts["D2"] == {"found": 10, "binding": 4, "stopped": 2}


def test_abstract_and_conclusion_say_where_d4_falls_below_d3(stored):
    r, lim = copy.deepcopy(stored)
    low = "At the lowest common rate the constant envelope gives"
    some = "At some common rate the constant envelope gives"
    gap = r.gaps[paper.MAIN]["D4 - D3, shaped"]
    for values, expected, own in (
        ((1.0, 1.5, 0.9), "", ""),
        ((-0.27, 1.0, -0.27), f"{low} 0.27 dB less", "D3'ten 0,27 dB daha az"),
        ((0.3, -0.2, -0.2), f"{low} 0.30 dB more", "D3'ten 0,30 dB daha fazla"),
        ((0.3, 1.0, -0.4), f"{some} 0.40 dB less", "D3'ün 0,40 dB altında"),
        ((-0.2, -0.3, -0.3), "", ""),
    ):
        gap |= dict(zip(("low", "middle", "min"), values, strict=True))
        turkish = notes._summary_text(r, 0.1, 8)
        assert ("En düşük ortak hızda" in turkish or "Ortak aralığın bir" in turkish) is bool(own)
        assert own in turkish
        for part in (paper.abstract, paper.conclusion):
            text = part(r, lim)
            assert (low in text or some in text) is bool(expected) and expected in text


# ----------------------------------------------------------------------- reservations on the bounds


def test_every_quoted_distance_to_the_bound_says_that_it_does_not_know_the_rule(stored):
    r, lim = copy.deepcopy(stored)
    note = "so the distance to it contains the cost of the rule"
    assert not any("does not know" in part(r, lim) for part in PARTS)
    assert "EVM kuralını bilmez" not in notes.notes(r, lim)
    # the discussion quotes all limited cases, the conclusion the main case alone
    bind(r, ["s8_nadir_p3_k4"])
    assert note in paper.discussion(r, lim)
    assert "does not know" not in paper.conclusion(r, lim)
    bind(r, [paper.MAIN])
    assert all(part(r, lim).count(note) == 1 for part in PARTS)
    assert notes.notes(r, lim).count("D1g, EVM kuralını bilmez") == 2
    r, lim = copy.deepcopy(stored)
    bind(r, [paper.MAIN], designs=("D3",))
    assert all(part(r, lim).count(note) == 1 for part in PARTS)
    assert notes.notes(r, lim).count("D1g, EVM kuralını bilmez") == 2
    # the distances quoted there are those of the linear designs
    r, lim = copy.deepcopy(stored)
    bind(r, [paper.MAIN], designs=("D4",))
    assert not any("does not know" in part(r, lim) for part in PARTS)


@pytest.mark.parametrize("binding", [0, 2, None])
@pytest.mark.parametrize("shift", [0.0, 1.5, -1.5])
def test_the_abstract_gives_no_reason_and_no_distance(stored, binding, shift):
    """Both need reservations that a short text cannot carry, so neither may come back alone."""
    r, lim = copy.deepcopy(stored)
    if binding != 0:
        bind(r, r.cases(paper.LIMITED, "D3 - D2"), binding=binding)
    gap = r.gaps[paper.MAIN]["D4 - D3, shaped"]
    gap |= {k: gap[k] + shift for k in ("low", "middle")}
    text = paper.abstract(r, lim)
    for words in ("bound", "decides", "because", "contribute", "ratio is", "this ratio", "permit"):
        assert words not in text
    assert f"{paper.more_text(gap['middle'])} than the amplifier-aware design" in text


# ------------------------------------------------------------------------------ results sections


def test_sections_that_compare_d4_say_what_its_error_counts(ruled, stored):
    r, _ = ruled
    pairs = (
        (paper._limit_text, notes._limit_notes),
        (paper._dc_text, notes._dc_notes),
        (paper._sensitivity_text, notes._sensitivity_notes),
        (paper._envelope_text, None),
        (paper._ku_text, notes._ku_notes),
    )
    for english, turkish in pairs:
        assert "\n".join(english(r)).count(paper.D4_EVM_NOTE) == 1, english.__name__
        assert paper.D4_EVM_NOTE not in "\n".join(english(stored[0]))
        if turkish:
            assert "\n".join(turkish(r)).count(notes.D4_EVM_NOTE) == 1, turkish.__name__


def test_the_dc_section_counts_the_capped_designs(ruled):
    r, _ = ruled
    facts = r.summary["evm_rule"][paper.MAIN]
    text = "\n".join(paper._dc_text(r))
    for cap in r.front[paper.MAIN]["spec"]["caps"]:
        for d in ("D2", "D3", "D4"):
            e = facts[f"{d}@dc{cap:.2f}"]
            assert f"{e['binding']} of {e['found']} points of {d} (DC load ≤ {cap:g})" in text
    assert facts["D3@dc0.60"]["binding"] == 1
    assert "do not know this rule" not in text  # no bound is quoted in this section
    own = "\n".join(notes._dc_notes(r))
    assert f"D3 (DC yükü ≤ 0,6): {facts['D3@dc0.60']['found']} noktanın 1 tanesinde" in own


def test_the_sweep_gives_no_reason_where_the_rule_binds(ruled, stored):
    why = "because the Gaussian drive must back off faster"
    ruled, stored = copy.deepcopy(ruled), copy.deepcopy(stored)
    for r, _ in (ruled, stored):  # an advantage that grows with the limit
        for key in [k for k in r.summary["limits"] if k.startswith(("D3@", "D4@"))]:
            step = 1.0 if key.startswith("D3") else 0.5
            r.summary["limits"][key] = [-step * i for i in range(len(r.summary["limits"][key]))]
    assert why in "\n".join(paper._limit_text(stored[0]))
    text = "\n".join(paper._limit_text(ruled[0]))
    assert "It grows as the limit tightens. " in text and why not in text
    # neither where the records do not say if it binds, nor with D4 at a lower amplitude
    r = copy.deepcopy(stored[0])
    r.summary["evm_rule"] = {paper.SWEEP: {"D3": {"found": 4, "binding": None, "stopped": []}}}
    assert why not in "\n".join(paper._limit_text(r))
    r = copy.deepcopy(stored[0])
    point = next(p for _, p in r.points([paper.SWEEP]) if p["designs"]["D4"]["feasible"])
    point["designs"]["D4"]["amplitude_factor"] = 0.95
    text = "\n".join(paper._limit_text(r))
    assert why not in text and "dB (0.95)" in text and "limit sweep@" not in text
    assert "dB (0,95)" in "\n".join(notes._limit_notes(r))


def test_the_sweep_names_targets_that_no_design_reaches(stored):
    r = copy.deepcopy(stored[0])
    words = "none of them measures the target after pulse shaping"
    assert words not in "\n".join(paper._limit_text(r))
    row = r.summary["limits_cells"][f"D4@{max(r.sweep['gamma_db']):g}"]
    row[-1] = rep.NOT_REACHED
    assert paper.NOT_REACHED == rep.NOT_REACHED
    assert words in "\n".join(paper._limit_text(r))
    line = next(x for x in notes._limit_notes(r) if x.startswith("- D4: "))
    assert f"{r.sweep['aclr_db'][-1]:g} dB" in line and "hedefi tutmadı" in line


def test_every_mark_in_the_sweep_is_explained_only_if_it_is_there(stored):
    r, _ = copy.deepcopy(stored)
    row = r.summary["limits_cells"][f"D2@{max(r.sweep['gamma_db']):g}"]
    row[:] = ["-1.00"] * len(row)
    for other in r.summary["limits_cells"].values():
        other[:] = ["-1.00"] * len(other)
    for mark, words, own in (
        (paper.NOT_FOUND, "At the entries marked n.f. the search found no point", "nokta bulamadı"),
        (paper.NOT_ALLOWED, "At the entries marked EVM no design was found", "EVM kuralını tutan"),
        (paper.NOT_REACHED, "At the entries marked SINDR designs were made", "hedefi tutmadı"),
    ):
        for value in ("-1.00", mark):
            row[-1] = value
            assert (words in "\n".join(paper._limit_text(r))) is (value == mark)
            line = [x for x in notes._limit_notes(r) if x.startswith("- D2: ")]
            assert (own in "".join(line)) is (value == mark)
        row[-1] = "-1.00"


def test_a_growing_advantage_is_stated_only_if_it_grows_at_every_step(stored):
    r, _ = copy.deepcopy(stored)
    g = max(r.sweep["gamma_db"])
    n = len(r.sweep["aclr_db"])
    d3, d4 = (r.summary["limits"][f"{d}@{g:g}"] for d in ("D3", "D4"))
    d3[:] = [0.0] * n
    for gains, grows in ((range(n), True), ([*range(n - 1), n - 2], False)):
        d4[:] = map(float, gains)
        assert ("It grows as the limit tightens" in "\n".join(paper._limit_text(r))) is grows


def test_the_notes_say_from_which_limit_the_advantage_grows(stored, monkeypatch):
    r, _ = stored
    n = len(r.sweep["aclr_db"])
    up_all, down = (
        [0.1 * i for i in range(n)],
        [0.9, 1.0, 0.8, *(1.0 + 0.1 * i for i in range(n - 3))],
    )
    for first, second, title in (
        (up_all, up_all, "Sınır sıkılaştıkça sabit zarfın üstünlüğü büyüyor"),
        (up_all, down, f"Sınır {r.sweep['aclr_db'][2]:g} dB'nin üstüne sıkılaştıkça"),
        (up_all, up_all[:-1] + [0.0], "Yayın sınırının taranması"),
        ([*up_all[:-1], None], up_all, "Sınır sıkılaştıkça sabit zarfın üstünlüğü büyüyor"),
        ([None] * n, [None] * n, "Yayın sınırının taranması"),
    ):
        gains = {"simge hızı": first, "darbe biçimlendirmeden sonra": second}
        monkeypatch.setattr(notes, "sweep_gains", lambda r, g, gains=gains: gains)
        assert notes._limit_notes(r)[0].startswith(f"### B6. {title}")


def test_the_notes_compare_the_growth_with_what_can_be_told_apart(now, monkeypatch):
    r = now
    limits, worth = r.sweep["aclr_db"], paper.calibration_facts(r, [paper.MAIN])["worth"]["sindr"]
    n = len(limits)

    def section(step):
        v = [step * i for i in range(n)]
        gains = {"simge hızı": v, "darbe biçimlendirmeden sonra": v}
        monkeypatch.setattr(notes, "sweep_gains", lambda r, g: gains)
        return notes._limit_notes(r)

    own = notes._limit_notes(r)
    line = next(x for x in own if "ayırt edilemez" in x and "SINDR penceresi" in x)
    start = float(re.match(r"### B6\. Sınır (\d+) dB", own[0])[1])
    for g in r.sweep["gamma_db"]:
        for level, v in notes.sweep_gains(r, g).items():
            found = [(a, x) for a, x in zip(limits, v, strict=True) if x is not None]
            for (a, x), (b, y) in zip(found, found[1:], strict=False):
                words = f" {notes.t(g, 0)} dB hedefi, {level}, {a or 0:g} → {b:g} dB: "
                assert (words in line) is ((a or 0) >= start and y - x < worth)
    # steps that are all too small, with a total that is large enough or not
    out = "\n".join(section(1.1 * worth / (n - 1)))
    assert "üstünlüğü büyüyor" in out and "tek başına altında" in out
    assert section(0.9 * worth / (n - 1))[0].startswith("### B6. Yayın sınırının taranması")
    assert "tek başına altında" not in "\n".join(section(1.1 * worth))


def test_the_notes_read_the_sweep_at_both_levels(stored):
    r, _ = stored
    for g in r.sweep["gamma_db"]:
        gains = notes.sweep_gains(r, g)
        for i, a in enumerate(r.sweep["aclr_db"]):
            designs = r.sweep["points"][rep._sweep_name(a, g)]["designs"]
            both = [designs[d] for d in ("D3", "D4")]
            if not all(x["feasible"] for x in both):
                assert gains["darbe biçimlendirmeden sonra"][i] is None
                continue
            x, y = (rep._measured_gain(rec) for rec in both)
            assert gains["darbe biçimlendirmeden sonra"][i] == pytest.approx(paper.db(y / x))
            x, y = (r.summary["limits"][f"{d}@{g:g}"][i] for d in ("D3", "D4"))
            assert gains["simge hızı"][i] == pytest.approx(y - x)


@pytest.mark.parametrize(
    "low, coincide, heading", [(0.04, True, True), (0.06, False, True), (0.12, False, False)]
)
def test_d3_and_d2_coincide_only_below_the_threshold(stored, low, coincide, heading):
    r, lim = copy.deepcopy(stored)
    for c in r.cases(paper.LIMITED, "D3 - D2"):
        r.gaps[c]["D3 - D2"] |= {"low": 0.0, "middle": 0.0}
    r.gaps["s8_nadir_p3_k4"]["D3 - D2"]["low"] = low  # one case is enough
    text = "\n".join(paper._linear_text(r, lim))
    assert ("coincide at low and middle rates" in text) is coincide
    assert ("differs from the distortion-unaware baseline D2 also at low" in text) is not coincide
    turkish = notes.notes(r, lim)
    assert ("düşük ve orta hızlarda kazandırmıyor" in turkish) is coincide
    assert ("neredeyse hiçbir şey kaybetmiyor" in turkish) is coincide
    text = paper.discussion(r, lim)
    assert ("not the precoder, is the binding constraint" in text) is heading
    assert ("*What the amplifier model inside the optimisation adds.*" in text) is not heading


def test_d4_above_d3_everywhere_is_said_only_if_it_holds_in_every_case(stored):
    r, _ = copy.deepcopy(stored)
    words = "lies above D3 at every common rate"
    for lowest in (0.01, -0.01):
        r.gaps["s8_nadir_p3_k4"]["D4 - D3"]["min"] = lowest
        text = "\n".join(paper._envelope_text(r))
        assert (words in text) is (lowest > 0)
        assert ("does not lie above D3 everywhere" in text) is (lowest < 0)


def test_the_shaped_value_equals_the_power_ratio_only_if_it_is_close(stored):
    r, _ = copy.deepcopy(stored)
    ratio = sum(r.power(paper.MAIN)["shaped"]["ratio_db"]) / 2
    for shift in (0.09, 0.11, -0.11):
        r.gaps[paper.MAIN]["D4 - D3, shaped"]["low"] = ratio + shift
        text = "\n".join(paper._envelope_text(r))
        assert ("At low rates this equals the ratio" in text) is (abs(shift) < 0.1)


def test_the_symbol_rate_value_follows_from_the_limits_only_if_nothing_else_acts(stored):
    words = "so this value follows from the two power limits and not from the precoders"
    near = "The value at the lowest rate is within"

    def text(r):
        return "\n".join(paper._envelope_text(r))

    r, _ = copy.deepcopy(stored)
    design = r.power(paper.MAIN)["symbol"]["ratio_db"]
    for shift in (0.06, 0.04):
        r.gaps[paper.MAIN]["D4 - D3"]["low"] = design + shift
        assert (words in text(r)) is (near in text(r)) is (shift < 0.05)
    for binding in (2, None):
        other = copy.deepcopy(r)
        bind(other, [paper.MAIN], designs=("D4",), binding=binding)
        assert near in text(other) and words not in text(other)
    first_record(r)["amplitude_factor"] = 0.9
    assert near in text(r) and words not in text(r)


def test_the_two_estimates_with_resized_amplifiers_are_described_as_they_are(stored):
    r, _ = copy.deepcopy(stored)
    a = r.gaps[paper.MAIN]["D4 - D3 per unit DC power, shaped"]
    b = r.gaps[paper.MAIN]["D4 - D3 resized, noise-limited, shaped"]
    for low, middle, apart, ahead in (
        ((1.0, 1.1), (1.0, 1.5), True, True),
        ((1.0, 1.5), (1.0, 1.1), False, True),
        ((-0.1, 0.1), (1.0, 1.5), True, False),
    ):
        a |= {"low": low[0], "middle": middle[0]}
        b |= {"low": low[1], "middle": middle[1]}
        text, own = "\n".join(paper._dc_text(r)), "\n".join(notes._dc_notes(r))
        assert ("They move apart as the rate grows" in text) is apart
        assert ("Hız arttıkça ikisi ayrışıyor" in own) is apart
        assert ("in favour of the constant envelope" in text) is ahead


def test_the_ku_section_gives_sign_and_gain_of_its_own_case(ruled):
    r, lim = copy.deepcopy(ruled)
    ku = r.gaps["k8_vsat_p2_k4"]
    for middle, word in ((0.3, "above"), (-0.3, "below"), (0.0, "level with")):
        ku["D4 - D3, shaped"]["middle"] = middle
        assert f"D4 is {word} D3 in the case" in "\n".join(paper._ku_text(r))
    ku["D3 - D2"] |= {"low": 1.2, "middle": 1.07}
    assert "D3 − D2 is +1.20 dB at the lowest common rate and +1.07 dB in" in "\n".join(
        paper._ku_text(r)
    )
    # outside this section only where the two differ by more than in the main case
    most = paper.within(r.need(paper.MAIN, "D3 - D2"))
    for largest in (most + 0.5, most):
        ku["D3 - D2"] |= {"max": largest, "min": 0.0}
        for part in (paper.discussion, paper.conclusion):
            assert ("In Ku band the amplifier-aware" in part(r, lim)) is (largest > most)
        assert ("Ku bandında iki tasarım" in notes.notes(r, lim)) is (largest > most)


@pytest.mark.parametrize("case", [paper.MAIN, "s8_nadir_p3_k4", "k8_vsat_p2_k4", "obo"])
def test_the_recommendation_needs_every_emission_limited_case(stored, case):
    r, lim = copy.deepcopy(stored)
    case = paper.SENSITIVITY[0] if case == "obo" else case
    for other in paper.KU + paper.SENSITIVITY:  # of these groups only ``case``, whatever is stored
        if other != case:
            r.gaps.pop(other, None)
    if case not in r.gaps:
        r.gaps[case] = copy.deepcopy(r.gaps[paper.MAIN])
    words = "effort is better spent on the waveform"
    cases = r.cases(paper.LIMITED + paper.KU + paper.SENSITIVITY, "D3 - D2")
    for c in cases:
        r.gaps[c]["D3 - D2"] |= {"min": 0.0, "max": 0.1}
        r.gaps[c]["D4 - D3, shaped"] |= {"low": 2.0, "middle": 2.0}
    for key, gain, holds in (("low", 0.21, True), ("low", 0.19, False), ("middle", 0.19, False)):
        r.gaps[case]["D4 - D3, shaped"] |= {"low": 2.0, "middle": 2.0} | {key: gain}
        text = paper.conclusion(r, lim)
        assert (words in text) is holds
        assert (f"In all {len(cases)} emission-limited cases computed" in text) is holds
        named = ("those in Ku band included" in text, "another saturation power incl" in text)
        assert named == (holds and case in paper.KU, holds and case in paper.SENSITIVITY)


def test_variants_and_budgets_are_those_that_are_stored(stored, ruled):
    text = "\n".join(paper._checks_text(stored[0]))
    full = (
        "a sharper amplifier (Rapp $s = 3$, soft limiter), two or seven users, a 16 × 16 array, a "
    )
    assert (
        full + "cell at 50° elevation and fixed terminals. " in text
        and "over the 8 emission-" in text
    )
    r, lim = copy.deepcopy(ruled)  # the main case alone
    text = "\n".join(paper._checks_text(r))
    assert "include the variants" not in text and "in the one emission-limited case. " in text
    assert "Variants change" not in "\n".join(paper._scenario_text(r, lim))
    assert "at symbol rate for one link budget." in "\n".join(paper._linear_text(r, lim))
    assert "for three link budgets." in "\n".join(paper._linear_text(*stored))
    r.gaps["s8_nadir_p2_k7"] = copy.deepcopy(r.gaps[paper.MAIN])
    r.front["s8_nadir_p2_k7"] = r.front[paper.MAIN]
    assert "include the variants: seven users. " in "\n".join(paper._checks_text(r))
    assert "Variants change the number of users. " in "\n".join(paper._scenario_text(r, lim))


# ------------------------------------------------------------------------- the clipping baseline


def test_stored_clipping_points_without_a_common_range_are_not_called_absent(stored):
    r, _ = copy.deepcopy(stored)
    del r.gaps[paper.MAIN]["D2c - D3, shaped"]
    n = r.d2c(paper.MAIN)["n"]
    text, own = "\n".join(paper._clipping_text(r)), "\n".join(notes._clipping_notes(r))
    assert f"hold {n} points of" in text and "has no point" not in text
    assert f"saklanan {n} D2c noktası var" in own
    r.summary["d2c"][paper.MAIN] = {"n": 0}
    text, own = "\n".join(paper._clipping_text(r)), "\n".join(notes._clipping_notes(r))
    assert "D2c has no point in the main case" in text and "D2c noktası yok" in own


def test_a_share_of_the_advantage_needs_an_advantage(stored):
    r, _ = copy.deepcopy(stored)
    words = "of the advantage of D4"
    for c in r.cases(paper.LIMITED, "D4 - D2c, shaped"):  # whatever the stored results show
        r.gaps[c]["D4 - D3, shaped"]["middle"] = 1.0
        r.gaps[c]["D2c - D3, shaped"]["middle"] = 0.25
    assert "D2c thus has 25 to 25 % " + words in "\n".join(paper._clipping_text(r))
    for d4, d2c in ((-1.0, -0.5), (0.0, 0.5), (1.0, -0.5)):
        other = copy.deepcopy(r)
        other.gaps[paper.MAIN]["D4 - D3, shaped"]["middle"] = d4
        other.gaps[paper.MAIN]["D2c - D3, shaped"]["middle"] = d2c
        assert words not in "\n".join(paper._clipping_text(other))


def test_d2c_readings_short_of_a_rule_are_counted_with_their_cost(stored):
    r, _ = copy.deepcopy(stored)
    cases = r.cases(paper.LIMITED, "D4 - D2c, shaped")
    for c in cases:
        r.summary["d2c"][c] |= {"n_leaky": 0, "n_mask_missed": 0, "n_evm_missed": 0}
    text = "\n".join(paper._clipping_text(r))
    assert "0 of the" in text and "of the emission mask" not in text and "would cost" not in text
    assert "yayın maskesinin altında" not in "\n".join(notes._clipping_notes(r))
    r.summary["d2c"][cases[0]] |= {"n_leaky": 2, "n_mask_missed": 3, "n_evm_missed": 1}
    for i, c in enumerate(cases):
        r.summary["emission_readings"][c]["designs"]["D2c"]["largest_cost_db"] = 0.1 + 0.1 * i
    text = "\n".join(paper._clipping_text(r))
    assert (
        "points read short of the leakage ratio, 3 of the emission mask, 1 miss the error" in text
    )
    assert f"would cost at most 0.{len(cases)}0 dB of output power" in text
    own = "\n".join(notes._clipping_notes(r))
    assert "noktadan 2 tanesi sızıntı oranı kuralının altında" in own
    assert "3 tanesi yayın maskesinin altında" in own and "1 tanesi EVM kuralını kısa" in own
    r.summary["emission_readings"][cases[0]]["designs"]["D2c"]["largest_cost_db"] = None
    assert "more output power than the estimate covers" in "\n".join(paper._clipping_text(r))


# --------------------------------------------------------- readings against leakage ratio and mask


def reading(points=5, short=0, shortfall=0.0, at=None, cost=0.0, unread=0, unranked=0):
    e = {"points": points, "short": short, "largest_shortfall_db": shortfall}
    e |= {"largest_shortfall_at": at, "largest_cost_db": cost, "not_measured": unread}
    return e | {"evm_above": 0, "not_ranked": unranked, "tie_db": 0.5, "designs": {}}


def test_texts_give_the_emission_readings_of_the_report(ruled):
    r, _ = ruled
    stored = r.summary["emission_readings"]
    assert set(stored) == set(r.front) and any(e["short"] for e in stored.values())
    table = "\n".join(paper.emission_text(r)).splitlines()
    own = notes.emission_notes(r)
    for case, e in stored.items():
        line = next(x for x in table if x.startswith(f"| {paper.CASE_TEXT[case]} |"))
        assert f"| {e['points']} | {e['short']} |" in line
        turkish = next(x for x in own if x.startswith(f"  - {notes.tr_case(case)}: "))
        assert f"{e['points']} tasarımın {e['short']} tanesi" in turkish
        if e["short"]:
            design, rule, target = e["largest_shortfall_at"]
            assert f"| {paper.small(e['largest_shortfall_db'])} | {design}, " in line
            assert f"{paper.SPECTRAL[rule]}, target {paper.f(target)} dB" in line
            assert line.endswith(f"| {paper.small(e['largest_cost_db'])} |")
            assert (
                f"en büyük eksik {notes.small(e['largest_shortfall_db'])} dB ({design}" in turkish
            )
            assert f"en büyük bedel {notes.small(e['largest_cost_db'])} dB" in turkish
    n, short = (sum(e[k] for e in stored.values()) for k in ("points", "short"))
    assert f"{short} of the {n} designs without a DC cap" in "\n".join(paper._checks_text(r))
    assert f"{n} tasarımın {short} tanesi" in own[0]
    assert own[0] in notes._trust(r)


def test_what_a_shortfall_is_worth_is_said_as_it_is(stored):
    r, _ = copy.deepcopy(stored)
    main, ku = paper.MAIN, "k8_vsat_p2_k4"

    def texts(**kwargs):
        r.summary["emission_readings"] = {ku: reading(**kwargs), main: reading()}
        return "\n".join(paper.emission_text(r)), "\n".join(notes.emission_notes(r))

    english, turkish = texts()
    assert "None of the 10 designs" in english and "ranks two designs" not in english
    assert "10 tasarımın 0 tanesi" in turkish and "Bedel" not in turkish
    assert english.index(paper.CASE_TEXT[main]) < english.index(paper.CASE_TEXT[ku])
    at = {"short": 2, "shortfall": 0.35, "at": ["D4", "mask", 4.4]}
    for cost, below in ((0.49, True), (0.5, False), (None, False)):
        english, turkish = texts(**at, cost=cost)
        assert "2 of the 10 designs" in english
        assert ("Every such cost is below 0.5 dB" in english) is below
        assert ("In 1 of the 2 cases such a cost reaches 0.5 dB" in english) is not below
        assert ("Bedellerin hepsi 0,5 dB'nin altında" in turkish) is below
        assert ("2 durumun 1 tanesinde bir bedel" in turkish) is not below
        assert ("beyond the estimate |" in english) is (cost is None)
        assert ("en büyük bedel kestirimin dışında" in turkish) is (cost is None)
    assert "0.35 | D4, emission mask, target 4.40 dB" in english
    english, turkish = texts(short=1, shortfall=0.001, at=["D4", "aclr", 1.0], cost=0.001)
    assert "| less than 0.01 | D4, leakage ratio" in english and "0,01'den az dB" in turkish
    for key, words, own in (
        ("unread", "For 1 of the 10 designs a value is missing", "1 tasarımda bir kural için"),
        ("unranked", "leaves 1 of the 10 designs out of its", "raporu 1 tasarımı böyle"),
    ):
        for n in (0, 1):
            english, turkish = texts(**at, cost=0.1, **{key: n})
            assert (words in english) is (own in turkish) is bool(n)
    r.summary["emission_readings"] = {}
    assert paper.emission_text(r) == [] and notes.emission_notes(r) == []


def test_the_largest_difference_is_put_at_the_end_only_if_it_is_there(stored):
    r, _ = copy.deepcopy(stored)
    gap = r.gaps[paper.MAIN]["D4 - D3"]
    for values, at_end in (((1.0, 2.0, 3.0), True), ((4.0, 2.0, 3.0), False), ((1, 3, 2), False)):
        gap |= dict(zip(("low", "middle", "high"), map(float, values), strict=True))
        assert ("largest at the end" in "\n".join(paper._envelope_text(r))) is at_end


def test_the_symbol_rate_value_is_called_larger_only_if_it_is(stored):
    r, _ = copy.deepcopy(stored)
    words = "The larger symbol-rate value"
    shaped = r.gaps[paper.MAIN]["D4 - D3, shaped"]["middle"]
    for shift in (0.3, -0.3):
        r.gaps[paper.MAIN]["D4 - D3"]["middle"] = shaped + shift
        assert (words in "\n".join(paper._envelope_text(r))) is (shift > 0)


def test_d4_below_d3_after_pulse_shaping_is_stated(stored):
    r, lim = copy.deepcopy(stored)
    words = "After pulse shaping it lies below D3 at some common rate in 1 of these cases"
    assert words not in "\n".join(paper._envelope_text(r))
    r.gaps[paper.MAIN]["D4 - D3, shaped"]["min"] = -0.3
    assert words in "\n".join(paper._envelope_text(r))
    assert not notes._ahead(r, [paper.MAIN]) and notes._ahead(stored[0], [paper.MAIN])


def test_no_sentence_about_the_rule_starts_without_its_subject(stored):
    r, _ = copy.deepcopy(stored)
    one = {"found": 5, "binding": None, "stopped": [1.0]}
    r.summary["evm_rule"] = {paper.MAIN: {"D2": one, "D3": dict(one, stopped=[])}}
    text = paper.evm_text(r, [paper.MAIN], ("D2", "D3"))
    start = "Because of the error-vector magnitude rule the search found no admissible design at 1 "
    start += "target of D2 within its budget. "
    assert text.startswith(start)
    r.summary["evm_rule"][paper.MAIN]["D2"] = dict(one, binding=3)
    text = paper.evm_text(r, [paper.MAIN], ("D2", "D3"))
    assert "rule binds at 3 of 5 points of D2. Because of it the search found no" in text
    text = paper.evm_text(r, [paper.MAIN], ("D2", "D3"), lead="Here")
    assert text.startswith("Here the error-vector magnitude rule binds")


# ----------------------------------------------------------------------------------- calibration


def test_texts_say_at_which_measured_sindr_designs_are_compared(ruled, stored):
    r, lim = ruled
    facts = paper.calibration_facts(r, [paper.MAIN])
    assert facts["below"] == pytest.approx(0.04) and facts["above"] == pytest.approx(0.3)
    records = [
        rec
        for p in r.front[paper.MAIN]["points"]
        for name, rec in p["designs"].items()
        if "calibration" in rec
    ]
    assert facts["n"] == len(records) and facts["designs"][0] == 2 and facts["designs"][-1] == 4
    third = r.front[paper.MAIN]["points"][2]["designs"].values()
    over = sum("calibration" in rec for rec in third)
    assert sum(facts["over"].values()) == over > 0 and set(facts["over"]) == {"D2", "D3", "D4"}
    text = "\n".join(paper._scenario_text(r, lim))
    assert "agree in measured SINDR to within the 0.1 dB window" in text
    assert "fronts are compared at equal achieved rate instead" in text
    everything = paper.calibration_facts(r, paper.LIMITED + paper.FREE)
    assert f"except at {over} of the {everything['n']} points (D2: " in text
    assert "lies +0.04 to +0.30 dB from its target" in text and "per point: 2 to 4" in text
    turkish = "\n".join(notes.calibration_notes(r, [paper.MAIN]))
    assert f"{facts['n']} noktanın {over} tanesi hedefini bundan fazla aşıyor" in turkish
    assert "+0,04 ile +0,30 dB arasında" in turkish and "ulaşılan eşit hızda" in turkish
    assert "Nokta başına tasarım sayısı: 2 ile 4" in turkish
    # targets of the sweep are not fronts
    assert "equal achieved rate" not in paper.calibration_text(r, [paper.MAIN], fronts=False)
    assert "eşit hızda" not in "\n".join(notes.calibration_notes(r, [paper.MAIN], fronts=False))
    # the same for the Ku band in its own section, and nothing for results without a calibration
    assert "*Calibration of these cases.*" in "\n".join(paper._ku_text(r))
    assert paper.calibration_text(stored[0], paper.LIMITED) == ""
    assert notes.calibration_notes(stored[0], paper.LIMITED) == []


def one_point(r, name, index=1):
    p = r.front[paper.MAIN]["points"][index]
    return p, p["designs"][name]


@pytest.mark.parametrize("over, beyond", [(0.09, False), (0.15, True)])
def test_a_point_above_the_window_is_counted(ruled, over, beyond):
    r, _ = copy.deepcopy(ruled)
    before = paper.calibration_facts(r, [paper.MAIN])["over"]["D3"]
    p, rec = one_point(r, "D3")
    rec["calibration"]["sindr_measured_db"] = p["gamma_db"] + over
    assert paper.calibration_facts(r, [paper.MAIN])["over"]["D3"] == before + beyond


def test_why_a_design_exceeds_its_target_is_said_from_the_records(ruled):
    r, _ = copy.deepcopy(ruled)
    aim, back_off = "the SINDR aim no longer sets the design", "D2 where the error-vector magnitude"
    for p in r.front[paper.MAIN]["points"]:
        for rec in p["designs"].values():
            if "calibration" in rec:
                rec["calibration"] |= {"sindr_measured_db": p["gamma_db"] + 0.05, "in_window": True}
    assert aim not in paper.calibration_text(r, [paper.MAIN])
    p, rec = one_point(r, "D2", 0)
    rec["calibration"]["sindr_measured_db"] = p["gamma_db"] + 14.0
    for inside, binding in ((True, True), (True, False), (False, True)):
        rec["calibration"]["in_window"], rec["evm"]["binding"] = inside, binding
        text = paper.calibration_text(r, [paper.MAIN])
        turkish = "\n".join(notes.calibration_notes(r, [paper.MAIN]))
        assert (f"At 1 of the points above the window {aim}" in text) is inside
        assert ("SINDR nişanı belirlemiyor" in turkish) is inside
        assert (f"({back_off} rule binds: 1;" in text) is (inside and binding)
        assert ("bağladığı D2 noktası: 1;" in turkish) is (inside and binding)


def test_points_far_below_a_binding_rule_are_listed(ruled):
    r, _ = copy.deepcopy(ruled)
    english, own = "the kept design measures more than 3 % below it", "%3'ten fazla altında"
    assert english not in paper.calibration_text(r, [paper.MAIN])
    p, rec = one_point(r, "D4")
    where = f", D4: {p['gamma_db']:.2f} dB".replace("-", "−")
    for share, binding in ((0.971, True), (0.965, True), (0.965, False)):
        rec["evm"] |= {"binding": binding, "calibration_measured": share * RULE}
        text = paper.calibration_text(r, [paper.MAIN])
        turkish = "\n".join(notes.calibration_notes(r, [paper.MAIN]))
        listed = binding and share < 0.97
        assert (english in text) is (own in turkish) is listed
        assert (f"{where} (16.9 %)" in text) is listed
        assert (f"{where} (%16.9)".replace(".", ",") in turkish) is listed


def test_the_two_windows_are_quoted_with_their_own_worth(ruled):
    r, _ = copy.deepcopy(ruled)
    r.summary["calibration"]["window_worth"] = {
        paper.MAIN: {"D2": {"sindr": [0.1, 0.21], "evm": [0.1, 0.43]}}
    }
    text = paper.calibration_text(r, [paper.MAIN])
    assert "is not resolved (up to 0.21 dB along" in text
    assert "Where the limit on the error-vector magnitude acts on the kept design" in text
    assert "3 % below the rule; this is worth up to 0.43 dB of" in text
    turkish = "\n".join(notes.calibration_notes(r, [paper.MAIN]))
    assert "en çok 0,21 dB)" in turkish and "en çok 0,43 dB aydınlatmadır" in turkish


def shift_sindr(r, case, value):
    """The first D2 record of a case measures ``value`` dB above its target in the calibration."""
    p = r.front[case]["points"][0]
    p["designs"]["D2"]["calibration"]["sindr_measured_db"] = p["gamma_db"] + value


@pytest.mark.parametrize("order", [(0.71, 0.82, 0.93), (0.93, 0.82, 0.71)])
def test_each_section_states_the_calibration_of_its_own_cases(ruled, order):
    r, lim = copy.deepcopy(ruled)
    other = "s8_nadir_p3_k4"  # a second emission-limited case
    r.front[other] = copy.deepcopy(r.front[paper.MAIN])
    sections = (
        (other, lambda: paper._scenario_text(r, lim)),
        ("k8_vsat_p2_k4", lambda: paper._ku_text(r)),
        (f"{paper.MAIN}_obo3", lambda: paper._sensitivity_text(r)),
    )
    for (case, _), value in zip(sections, order, strict=True):
        shift_sindr(r, case, value)
    shift_sindr(r, paper.MAIN, order[0] - 0.01)
    for (_, section), value in zip(sections, order, strict=True):
        text = "\n".join(section())
        assert [v for v in order if f"to +{v} dB from its target" in text] == [value]


def test_the_block_difference_is_that_of_the_linear_designs(ruled):
    r, _ = copy.deepcopy(ruled)
    before = paper.calibration_facts(r, [paper.MAIN])["block"]
    p = r.front[paper.MAIN]["points"][1]["designs"]
    p["D4"]["shaped"]["min_sindr_db"] = p["D4"]["calibration"]["sindr_measured_db"] + 9.0
    assert paper.calibration_facts(r, [paper.MAIN])["block"] == before < 9.0
    p["D3"]["shaped"]["min_sindr_db"] = p["D3"]["calibration"]["sindr_measured_db"] - 9.0
    assert paper.calibration_facts(r, [paper.MAIN])["block"] == pytest.approx(9.0)
    assert "9,0" in "\n".join(notes.calibration_notes(r, [paper.MAIN]))


def test_what_the_calibration_leaves_open_is_stated(ruled, stored):
    r, _ = copy.deepcopy(ruled)
    c = paper.calibration_facts(r, [paper.MAIN], capped=False)
    points = [p["designs"] for p in r.front[paper.MAIN]["points"]]
    n, n4 = (sum(p[d]["feasible"] for p in points) for d in ("D3", "D4"))
    assert (c["d3"], c["taken"], c["d4"], c["loose"], c["outside"]) == (n, 1, n4, 1, 1)
    assert c["short"] == {"D4": 1} and c["silent"] == {} and not c["capped"]
    linear = "\n".join(paper._linear_text(r, paper.drive_limit_values()))
    assert f"at 1 of the {n} points D3 is this D2 design" in linear
    assert "one of the candidates of D3" not in "\n".join(
        paper._linear_text(stored[0], paper.drive_limit_values())
    )
    silent = r.front[paper.MAIN]["points"][-1]["designs"]["D4@dc0.60"]
    silent.clear()
    silent |= {"feasible": False, "calibration": {"designs": 1}}
    c = paper.calibration_facts(r, [paper.MAIN])
    text = paper.calibration_text(r, [paper.MAIN])
    turkish = "\n".join(notes.calibration_notes(r, [paper.MAIN]))
    assert f"{c['outside']} of the {c['n']} kept designs ended outside a window" in text
    assert f"{c['n']} noktanın {c['outside']} tanesi" in turkish
    assert f"At {c['taken']} of {c['d3']} points D3 is the D2 design" in text
    assert f"{c['d3']} D3 noktasının {c['taken']} tanesi" in turkish
    assert f"At {c['loose']} of {c['d4']} points of D4 the block solver" in text
    assert f"{c['d4']} D4 noktasının {c['loose']} tanesinde" in turkish
    assert (
        "after pulse shaping at 1 target of D4. " in text
        and "bulunmayan hedef sayısı. D4: 1." in turkish
    )
    assert "symbol-rate model at 1 target of D4 (DC load ≤ 0.6). " in text
    assert "D4 (DC yükü ≤ 0,6): 1." in turkish


def test_lowered_amplitudes_of_d4_are_named(ruled):
    r, lim = ruled
    first = r.front[paper.MAIN]["points"][0]["gamma_db"]
    text = paper.calibration_text(r, [paper.MAIN])
    where = f": {first:.2f} dB (0.9)".replace("-", "−")
    assert paper.CASE_TEXT[paper.MAIN] + where in text and "DC load ≤ 0.6" + where in text
    assert "next larger amplitude tried is 0.24 dB" in text  # 20 log10(0.925 / 0.9)
    assert "dB (0,9)" in "\n".join(notes.calibration_notes(r, [paper.MAIN]))
    r = copy.deepcopy(r)
    first_record(r)["amplitude_factor"] = 0.9
    assert paper.advantage(r)["lowered"] == 1  # the points under a DC cap are not part of it
    assert "below the amplitude its drive cap allows at 1 point" in paper.conclusion(r, lim)


def test_a_lowered_amplitude_alone_forbids_the_simple_reason(stored):
    r, lim = copy.deepcopy(stored)
    first_record(r)["amplitude_factor"] = 0.8
    assert not paper.advantage(r)["follows"]
    text = paper.calibration_text(r, [paper.MAIN])
    assert "dB (0.8)" in text and "next larger amplitude" not in text  # step not stored


def test_a_lowered_design_that_the_front_does_not_take_is_no_cause(stored):
    """At the lowest target the front takes a brighter design made for a higher one."""
    r, lim = copy.deepcopy(stored)
    own = r.front[paper.MAIN]["points"][0]["designs"]["D4"]
    if first_record(r) is own:
        pytest.skip("the stored front takes the design made for its lowest target")
    own["amplitude_factor"] = 0.8
    assert paper.calibration_facts(r, [paper.MAIN], capped=False)["lowered"]
    assert paper.advantage(r)["lowered"] == 0 and paper.advantage(r)["follows"]
    for part in PARTS:
        assert "below the amplitude its drive cap allows" not in part(r, lim)


def test_the_distance_to_the_next_amplitude_is_that_of_the_report():
    def entry(target, factor, step, admissible, lowest):
        seen = {"factor": 0, "db": step, "admissible": admissible, "lowest": lowest}
        return (paper.MAIN, "D4", target, factor, step, seen)

    far, near = entry(-4.56, 0.9, 0.47, True, True), entry(2.44, 0.975, 0.22, False, False)
    assert paper.step_db([far, near]) == [0.22, 0.47]
    text = paper.larger_amplitude_text([far, near])
    assert "tried is 0.22 to 0.47 dB of output power higher (largest at −4.56 dB," in text
    assert "at 1 of these 2 targets it has an admissible design that illuminates less" in text
    assert "the lowest one tried at −4.56 dB" in text and "2.44" not in text
    alone = paper.larger_amplitude_text([near])
    assert "largest at" not in alone and "admissible" not in alone and "lowest" not in alone
    assert paper.larger_amplitude_text([(*near[:4], None, None)]) == ""
    assert "resolved to this step" not in text


def test_the_largest_worth_of_a_window_is_placed_only_if_it_stands_out():
    at = [(0.55, "D3", 9.44, paper.MAIN), (0.46, "D2", 9.44, paper.MAIN), (0.1, "D2", 2.0, "x")]
    text = paper.worth_place({"worth": {"evm": 0.55}, "worth_at": at})
    assert (
        "(D3 at the target of 9.44 dB" in text and "at every other target at most 0.10 dB" in text
    )
    at[2] = (0.4, "D2", 2.0, "x")
    assert paper.worth_place({"worth": {"evm": 0.55}, "worth_at": at}) == ""
    assert paper.worth_place({"worth": {"evm": 0.7}, "worth_at": at}) == ""  # not the same value


def test_a_target_missed_after_pulse_shaping_is_no_failed_search(stored, tmp_path):
    before = stored[0].search_counts()
    (tmp_path / "data").mkdir()
    for f in (stored[0].root / "data").glob("*.json"):
        (tmp_path / "data" / f.name).write_text(f.read_text())
    path = tmp_path / "data" / f"front_{paper.MAIN}.json"
    front = json.loads(path.read_text())
    front["points"][0]["designs"]["D2"] = {
        "feasible": False,
        "reason": study.SINDR_REASON,
        "calibration": {"designs": 3, "seconds": 1.0},
    }
    path.write_text(json.dumps(front))
    r = results(tmp_path, tmp_path / "data")
    assert r.search_counts() == before
    text = paper.calibration_text(r, [paper.MAIN])
    assert "reaches the SINDR target after pulse shaping at 1 target of D2." in text


def test_compliance_is_told_from_the_value_on_the_reported_block(ruled, stored):
    r, _ = ruled
    above = paper.evm_above(r, [paper.MAIN])
    assert set(above) == {"D2", "D3", "D4"}
    assert above["D3"]["largest"] == pytest.approx(1.03)
    capped = len(r.front[paper.MAIN]["spec"]["caps"])
    assert 1 <= above["D3"]["n"] <= 1 + capped < above["D3"]["points"]
    text = "\n".join(paper._clipping_text(r))
    assert "is judged on their calibration measurement; on the reported block" in text
    r = copy.deepcopy(r)  # a value just above the rule counts as well
    r.front[paper.MAIN]["points"][1]["designs"]["D3"]["shaped"]["evm_max"] = 1.01 * RULE
    assert paper.evm_above(r, [paper.MAIN])["D3"]["n"] == above["D3"]["n"] + 1
    assert "by at most 3.0 % of the rule" in text or "by at most 3.1 % of the rule" in text
    assert "error-vector magnitude" not in "\n".join(paper._clipping_text(stored[0]))


# ----------------------------------------------------------------------------------------- notes


def test_notes_count_d3_against_d2_by_group(ruled):
    r, lim = copy.deepcopy(ruled)
    groups = r.summary["checks"]["d3_by_group"]
    r.summary["checks"]["d3_below_d2_evm"] = 7
    line = next(x for x in notes.notes(r, lim).splitlines() if "altında kaldığı" in x)
    for key, name in (
        ("DC cap", "DC sınırı altında"),
        ("Ku band", "Ku bandında"),
        ("Ku band, DC cap", "Ku bandında DC sınırı altında"),
        (f"{rep.SENSITIVITY} 3 dB", "referans geri çekilme 3 dB iken"),
        (f"{rep.SENSITIVITY} 7 dB, DC cap", "referans geri çekilme 7 dB iken, DC sınırı altında"),
    ):
        assert f"{name} {groups[key][0]} noktada {groups[key][1]}" in line
    assert "7 noktada D3" in line and "EVM kuralı bağlıyor" in line
    assert str(r.summary["checks"]["d3_checked"]) not in re.findall(r"\d+", line)


# ------------------------------------------------------------------------ paper as a whole, main()


def written(r, tmp_path, script=paper):
    out = tmp_path / "text.md"
    assert script.main(["--results", str(r.root), "--out", str(out)]) == 0
    return out.read_text()


@pytest.mark.parametrize("rule, name", [(0.125, "12.5"), (RULE, "17.5")])
def test_the_paper_states_one_value_of_the_rule(tmp_path, capsys, rule, name):
    r = new_run(tmp_path, rule=rule)
    text = written(r, tmp_path)
    assert "{{" not in text and "OLDER" not in text
    limits = text[text.index("# Limitations") : text.index("# Related work")]
    assert f"magnitude of {name} %" in limits.replace("\n  ", " ")
    model = text[text.index("# System model") : text.index("# Designs")]
    assert f"must be at most\n  {name} %" in model
    assert "do not follow the whole model" not in text and capsys.readouterr().err == ""
    own = written(r, tmp_path, notes)
    assert f"%{name.replace('.', ',')} hata" in own


def test_the_paper_says_which_parts_of_the_model_old_results_lack(stored, tmp_path, capsys):
    text = written(stored[0], tmp_path)
    notice = text[: text.index("**Abstract.**")]
    for part in ("emission mask", "error-vector magnitude", "calibration of D2, D3 and D4"):
        assert f"without the {part}" in notice.replace("out-of-band ", "").replace(
            "rule on the ", ""
        )
    assert "drive cap of −1.52 dB in place of −0.91 dB" in notice
    assert "do not follow the whole model" in capsys.readouterr().err


@pytest.mark.parametrize("script", [paper, notes])
def test_a_summary_of_an_earlier_report_stops_with_a_message(stored, tmp_path, capsys, script):
    (tmp_path / "data").symlink_to(DATA)
    out = tmp_path / "text.md"
    args = ["--results", str(tmp_path), "--out", str(out)]
    assert script.main(args) == 1 and "run scripts/c3_report.py" in capsys.readouterr().err
    summary = copy.deepcopy(stored[0].summary)
    del summary["emission_readings"], summary["checks"]["d3_by_group"]
    (tmp_path / "summary.json").write_text(json.dumps(summary))
    assert script.main(args) == 1
    message = capsys.readouterr().err
    assert "earlier version of scripts/c3_report.py" in message and "d3_by_group" in message
    assert "emission_readings" in message
    # a run without the main case
    summary = copy.deepcopy(stored[0].summary)
    del summary["gaps"][paper.MAIN]
    (tmp_path / "summary.json").write_text(json.dumps(summary))
    assert script.main(args) == 1 and "no main case" in capsys.readouterr().err
    assert not out.exists()


@pytest.fixture(scope="module")
def current():
    """The stored results as they are, with the summary written by the report."""
    if not (paper.ROOT / "results" / "c3" / "summary.json").exists():
        pytest.skip("no stored results")
    return paper.Results(paper.ROOT / "results" / "c3"), paper.drive_limit_values()


def test_range_and_reading_are_defined_by_the_texts_of_the_report(current, monkeypatch):
    r, _ = current
    for text, source, least in (
        (paper._range_text(r), rep.COMMON_RANGE, 1),
        (paper._reading_text(r), rep.READING_RULE, 5),
    ):
        kept = [s for s in source.replace("`", "").split(". ") if s.strip(". ") in text]
        assert len(kept) >= least and "`" not in text and "rows" not in text
    text = paper._range_text(r)
    assert "“Low”, “middle” and “end” are the values at the start" in text
    g = r.gap(paper.MAIN, "D4 - D3, shaped")
    rates = [g["from_rate"], 0.5 * (g["from_rate"] + g["to_rate"]), g["to_rate"]]
    assert f"{paper.join(map(paper.f, rates))} for D4 − D3 after pulse shaping" in text
    monkeypatch.setattr(rep, "COMMON_RANGE", "Another definition.")
    with pytest.raises(ValueError, match="no longer contains"):
        paper._range_text(r)


def test_every_front_that_the_reading_raises_is_named(current):
    r, _ = current
    text = paper._reading_text(r).partition("This raises the front of ")[2]
    for case, designs in r.summary["front_reading"].items():
        for name, entries in designs.items():
            gain = max((e["taken_db"] - e["own_db"] for e in entries), default=0.0)
            if "@" in name or gain < paper.READING_SMALL_DB:
                continue
            words = f"{name} at {len(entries)} of its targets, by at most {paper.at_most(gain)} dB"
            part = next(p for p in text.split("; of ") if f"({paper.CASE_TEXT[case]})" in p)
            assert words in part


def test_where_d2c_reads_below_d2_is_said(current):
    r, _ = copy.deepcopy(current)
    e = {"case": paper.MAIN, "design": "D2c@dc0.60", "target_db": 3.2, "lower_by_db": 0.121}
    below = {"targets": [e | {"refused": True}], "at_equal_rate": e | {"rate": 0.83}}
    r.summary["front_reading_d2c_below_d2"] = below
    text = paper._reading_text(r)
    assert "the front of D2c still reads below that of D2" in text
    assert (
        "At 1 target in 1 case it does so by at most 0.13 dB" in text
        and "does not count for" in text
    )
    assert "(main case), DC load ≤ 0.6, 0.83 bit/s/Hz)" in text
    r.summary["front_reading_d2c_below_d2"] = {"targets": [], "at_equal_rate": None}
    assert "still reads below" not in paper._reading_text(r)


def test_no_text_puts_d2c_nowhere_below_d2(current):
    english = "\n".join(paper.paper_parts(current[0]))
    for words in ("D2c is nowhere below", "D2c is never below", "D2c lies nowhere below"):
        assert words not in english


def test_the_gain_of_d3_is_tied_to_the_rule_only_if_the_sweep_shows_it(current):
    r, lim = copy.deepcopy(current)
    rows = paper.d3_gains(r, r.points([paper.SWEEP]))
    shown = paper._gains_with_the_rule(rows)
    assert ("the gain of D3 comes with this rule" in "\n".join(paper._limit_text(r))) is shown
    assert ("The gain of D3 depends on this rule" in paper.discussion(r, lim)) is shown

    def row(limit, gain, binds):
        return {"case": f"{paper.SWEEP}@{limit}", "target": 3.0, "gain": gain, "binds": binds}

    good = [
        row("none", 0.0, False),
        row("16", 0.9, True),
        row("21", 0.5, True),
        row("30", 0, False),
    ]
    assert paper._gains_with_the_rule(good)
    assert not paper._gains_with_the_rule([row("none", 0.3, False), *good[1:]])
    assert not paper._gains_with_the_rule([*good[:2], row("21", 1.2, True), good[3]])
    assert not paper._gains_with_the_rule(good[:1])


def test_the_starts_of_d3_are_reported_with_what_is_stored():
    chk = {"d3_starts_solved": 750, "d3_starts_rejected": 0, "d3_records": 217}
    chk |= {"d3_without_design": 39, "d3_short_as_measured": 25, "d3_none_made": 14}
    text = paper.d3_starts_text(chk)
    assert "reports 750 of the stored starts" in text and "accepts all of them" in text
    assert "only the starts of the last calibration trial" in text
    assert (
        "At 39 of 217 targets there is no D3 design: at 25 of them" in text and "at 14 none" in text
    )
    assert "accepts 747 of them" in paper.d3_starts_text(chk | {"d3_starts_rejected": 3})
    assert "no D3 design" not in paper.d3_starts_text(chk | {"d3_without_design": 0})


def test_targets_without_a_d4_design_are_mentioned_and_left_open(current):
    r, _ = copy.deepcopy(current)
    counts = r.summary["search_health"]["counts_by_group"][rep.LIMITED]
    text = "\n".join(paper._checks_text(r))
    assert (f"At {counts['d4-missing']} targets of these cases no D4 design" in text) is bool(
        counts["d4-missing"]
    )
    if counts["d4-missing"]:
        assert (
            "a real limit of D4 or a failure of its search; the stored data do not decide" in text
        )
    counts["d4-missing"] = 0
    assert "no D4 design was found although" not in "\n".join(paper._checks_text(r))


def test_time_sharing_covers_every_front_that_can_be_judged(current):
    r, _ = current
    gains = [
        g["gain_db"]
        for e in r.summary["time_sharing"].values()
        for g in e.values()
        if g and g["gain_db"] is not None
    ]
    text = paper.sharing_text(r.summary)
    assert f"at most {paper.at_most(max(gains))} dB" in text and f"the {len(gains)} fronts" in text
    assert f"have {rep.MIN_HULL_POINTS} or more points" in text
    assert paper.sharing_text({}) == ""


def test_spread_and_scatter_are_those_of_the_report(current, monkeypatch):
    r, _ = copy.deepcopy(current)
    lo, hi = rep.D4_SEED_SPREAD_DB
    for c in paper.LIMITED + paper.KU + paper.SENSITIVITY:
        r.gaps[c]["D4 - D3, shaped"]["low"] = hi + 0.1
    text = paper.scatter_text(r)
    assert (
        f"spread over {lo:.2f} to {hi:.2f} dB" in text and "no larger than the largest" not in text
    )
    assert "0.04 to 0.05 dB (standard deviation over 40 blocks)" in text
    a, b = rep.D4_SEED_SPREAD_HIGHER_DB
    assert (
        "At the compared targets above 0 dB of both cases the D4 design that a front takes spread "
        f"over {a:.2f} to {b:.2f} dB" in text
    )
    assert "For middle and high rates" not in text
    r.gaps["s8_nadir_p2_k7"]["D4 - D3, shaped"]["low"] = hi - 0.1
    text = paper.scatter_text(r)
    # the sentence names the spread it compares with, not the one of the sentence before it
    assert (
        f"no larger than the largest spread of D4 found at low targets, {hi:.2f} dB, in 1 case "
        f"(+{hi - 0.1:.2f} dB, {paper.CASE_TEXT['s8_nadir_p2_k7']})"
    ) in text
    limits = " ".join((paper.HERE / "sections_limits.md").read_text().split())
    low = current[0].gap("s8_nadir_p2_k7", "D4 - D3, shaped")["low"]
    words = f"as small as +{low:.2f} dB (seven users, lowest common rate) is smaller than the "
    assert low < lo and words + f"{lo:.2f} to {hi:.2f} dB found at low targets" in limits
    monkeypatch.setattr(rep, "SEED_SPREAD", "nothing")
    with pytest.raises(ValueError, match="no longer gives the scatter"):
        paper.scatter_text(r)


def test_the_largest_gain_of_d3_is_given_with_its_case(current):
    r, lim = copy.deepcopy(current)
    cases = r.cases(paper.LIMITED, "D3 - D2")
    size = {c: max(abs(r.gap(c, "D3 - D2")[k]) for k in ("low", "middle")) for c in cases}
    top = max(size, key=size.get)
    rest = max(v for c, v in size.items() if c != top)
    e = paper.largest_low_middle(r, cases)
    assert (e["case"], e["others"], e["others_db"]) == (top, len(cases) - 1, rest)
    assert top == "s8_mid_p2_k4" and e["margins_db"] == 5.27 and e["key"] == "low"
    assert e["rate"] == r.gap(top, "D3 - D2")["from_rate"]
    clause = (
        f"the other {len(cases) - 1} cases stay at or below {paper.at_most(rest)} dB",
        "belongs to the variant with link margins",
    )
    linear, discussion = "\n".join(paper._linear_text(r, lim)), paper.discussion(r, lim)
    rate = f"{r.gap(top, 'D3 - D2')['from_rate']:.3f}"
    for text in (linear, discussion):
        assert all(x in text for x in clause)
        assert f"lowest common rate, {rate} bit/s/Hz)" in text
    # where a second value stands in between, the sentence repeats the one it is about
    value = f"The value of {paper.at_most(size[top])} dB for the low and middle rates belongs to"
    # the abstract gives the main case at two targets instead, and no value over all cases
    assert paper.at_most(size[top]) not in paper.abstract(r, lim)
    assert value in linear and value in discussion
    assert "this value belongs" not in linear + discussion
    assert paper.CASE_TEXT[top] in paper.largest_text(r, cases)
    note = notes.largest_gain_note(r, cases)
    assert f"öbür {len(cases) - 1} durumda en çok {notes.up(rest)} dB" in note
    assert f"en düşük ortak hızda ({rate.replace('.', ',')} bit/s/Hz)" in note
    scope = notes.largest_gain_scope(r)  # the summary names the case as well
    assert f"tek değişkede, öbür {len(cases) - 1} durumda en çok {notes.up(rest)} dB" in scope
    assert scope in notes._summary_text(r, size[top], len(cases))
    # the middle of the common range has its own name and rate
    g = r.gap(top, "D3 - D2")
    g["middle"] = g["low"] + 1.0
    half = f"{0.5 * (g['from_rate'] + g['to_rate']):.3f}"
    assert half != rate and paper.largest_low_middle(r, cases)["key"] == "middle"
    assert f"{paper.RATE_NAME['middle']}, {half} bit/s/Hz)" in paper.largest_text(r, cases)
    assert f"ortak aralığın ortasında ({half.replace('.', ',')} bit/s/Hz)" in (
        notes.largest_gain_note(r, cases)
    )
    g["middle"] = 0.0
    # no such clause where another case reaches the same value, or alone
    r.gap(paper.MAIN, "D3 - D2")["low"] = size[top]
    assert paper.largest_text(r, cases) == notes.largest_gain_note(r, cases) == ""
    assert paper.largest_low_middle(r, [paper.MAIN]) is None
    # a case without margins is not called the variant with margins
    r.gap(paper.MAIN, "D3 - D2")["low"] = size[top] + 1.0
    assert "belongs to one case (" in paper.largest_text(r, cases)
    assert "bağlantı payları" not in notes.largest_gain_note(r, cases)
    assert notes.largest_gain_scope(r) == ""


def test_the_conclusion_names_the_baseline_that_d3_is_compared_with(current):
    r, lim = current
    text, d32 = paper.conclusion(r, lim), r.need(paper.MAIN, "D3 - D2")
    assert (
        f"at most {paper.at_most(d32['max'])} dB more than this distortion-unaware precoder at any "
        "rate they have in common"
    ) in text
    assert "dB of it" not in text


def test_what_the_variants_change_besides_their_name_is_said_from_the_fronts(current, ruled):
    r, lim = copy.deepcopy(current)
    text = "\n".join(paper._scenario_text(r, lim))
    meta = {c: fr["meta"] for c, fr in r.front.items()}
    for case in ("s8_mid_p2_k4", "s16_nadir_p2_k4", paper.FIXED):
        assert f"full-beam signal-to-noise ratio is {meta[case]['full_beam_snr_db']:.1f} dB" in text
    # the parts of the margins are those of the scenario, by name, and make up its value
    margins = scenarios.HANDHELD_MARGINS.margins_db
    source = Path(scenarios.__file__).read_text()
    found = re.findall(r"([\d.]+) dB (shadowing|scintillation|atmosphere)", source)
    parts = {name: value for value, name in found}
    assert sum(map(float, parts.values())) == pytest.approx(margins, abs=1e-9)
    assert (
        f"{margins:.2f} dB of link margins ({parts['shadowing']} dB for shadowing and "
        f"{parts['scintillation']} dB for scintillation as in TR 38.821"
    ) in text and f"and {parts['atmosphere']} dB for the atmosphere)" in text
    budget = (ROOT / "docs/c3/PARAMETERS.md").read_text()
    (elevation,) = re.findall(r"of the handheld at (\d+) deg elevation", budget)
    assert f"whose link budget is for {elevation}° elevation" in text
    assert "34 dBW/MHz in place of 28 dBW/MHz" in text
    large, main = (meta[c]["p_sat_w"] for c in ("s16_nadir_p2_k4", paper.MAIN))
    assert f"{large:.2f} W of saturation power per element in place of {main:.2f} W" in text
    assert "10 dBi in place of 0 dBi and a noise figure of 7 dB" in text
    for case in ("s8_mid_p2_k4", "s16_nadir_p2_k4", paper.FIXED):
        r.gaps.pop(case)
    assert paper.variant_notes(r) == ""
    assert "link margins" not in "\n".join(paper._scenario_text(*ruled))


def test_no_decision_numbers_and_only_known_works_stand_in_the_paper(current, tmp_path):
    r, _ = current
    assert "DEC-" not in "\n".join(paper._evm16_text(r))
    folder = ROOT / "docs/c3/paper"
    known = set(re.findall(r"^@\w+\{([^,]+),", (folder / "refs.bib").read_text(), re.M))
    for path in sorted(folder.glob("sections_*.md")):
        cited = set(re.findall(r"@([a-z]+\d+[a-z]*)", path.read_text()))
        assert cited <= known, path.name
    intro = " ".join((folder / "sections_intro.md").read_text().split())
    assert "all fourteen assume ideal amplifiers [@you2022beam; @yin2022 and" in intro


def test_one_sided_readings_are_stated_with_their_counts(current, monkeypatch):
    r, _ = current
    ku = paper.KU[0]
    counts = {(paper.MAIN, "D4"): (7, 7), (paper.MAIN, "D3"): (6, 9)}
    counts |= {(ku, "D4"): (4, 5), (ku, "D3"): (0, 8)}
    monkeypatch.setattr(paper, "short_counts", lambda r, case, d: counts[case, d])
    text = paper.one_sided_text(r, {paper.MAIN: {}, ku: {}})
    assert "of D4 in the main case and Ku band and of D3 in the main case are one-sided" in text
    # every count of the scope is there, also one that does not support the statement
    assert "7 of 7 D4 designs at the full amplitude and 6 of 9 D3 designs (" in text
    assert "4 of 5 D4 designs at the full amplitude and 0 of 8 D3 designs (" in text
    margins = [
        p["designs"]["D3"]["shaped"]["aclr_db"] - 16.0
        for p in r.front[ku]["points"]
        if p["designs"].get("D3", {}).get("feasible")
    ]
    words = f"{min(margins):.2f} to {max(margins):.2f} dB above the limit"
    assert f"D3 has no short reading in Ku band: its leakage ratio lies {words}" in text
    own = [
        p["designs"]["D3"]["shaped"]["aclr_db"] - paper.ACLR_DB
        for p in r.front[paper.MAIN]["points"]
        if p["designs"].get("D3", {}).get("feasible")
    ]
    assert ("this is a majority and no more" in text) is (min(own) < 0 < max(own))
    assert "“Readings of the leakage ratio and the mask”" in text
    assert "*Readings of the leakage ratio and the mask.*" in (
        paper.HERE / "sections_limits.md"
    ).read_text().replace("\n", " ")
    counts |= {(paper.MAIN, "D4"): (3, 7), (paper.MAIN, "D3"): (4, 9), (ku, "D4"): (2, 5)}
    assert paper.one_sided_text(r, {paper.MAIN: {}, ku: {}}) == ""


def test_short_designs_are_counted_from_the_readings():
    def design(aclr, mask=0.5, **more):
        shaped = {"aclr_db": aclr, "mask_margin_db": mask, "min_sindr_db": 3.0}
        shaped |= {"evm_max": 0.1}
        return {"feasible": True, "shaped": shaped} | more

    rules = dataclasses.asdict(scenarios.emission_limit("s8_nadir", mask=True, evm_max=RULE))
    limit = rules["aclr_min_db"]
    records = [
        {"D3": design(limit - 0.01), "D4": design(limit + 2, amplitude_factor=0.9)},
        {"D3": design(limit + 0.01, -0.02), "D4": design(limit - 0.1, amplitude_factor=1.0)},
        {"D3": design(limit + 0.01), "D4": design(limit + 0.1)},
        {"D3": {"feasible": False}, "D4": design(limit - 0.1) | {"feasible": False}},
    ]
    front = {"spec": {"key": "s8_nadir"}, "limits": {"emission": rules}}
    front["points"] = [{"gamma_db": float(i), "designs": d} for i, d in enumerate(records)]

    class Stored:
        pass

    Stored.front = {"x": front}
    assert paper.short_counts(Stored, "x", "D3") == (2, 3)
    assert paper.short_counts(Stored, "x", "D4") == (1, 2)
    assert paper.leakage_margins(Stored, ["x"], "D3") == pytest.approx([-0.01, 0.01, 0.01])


def test_the_scope_of_d4_against_d2c_in_other_cases_is_named(current):
    r, lim = current
    others = [
        c for c in paper.LIMITED if c != paper.MAIN and r.gaps.get(c, {}).get("D4 - D2c, shaped")
    ]
    gaps = [r.gaps[c]["D4 - D2c, shaped"] for c in others]
    scope = (
        f"in the {len(others)} other S-band cases with the same leakage-ratio limit and reference "
        "saturation power for which this baseline was computed"
    )
    middle = [g["middle"] for g in gaps]
    values = f"is {min(middle):+.2f} to {max(middle):+.2f} dB relative to it at the middle rate"
    assert f"{scope} the constant envelope {values}" in paper.conclusion(r, lim)
    short = paper.abstract(r, lim)  # the main case only, and it says so before the two comparisons
    assert "other S-band case" not in short and "dB of the constant-envelope design here." in short
    assert short.index("In the main S-band case") < short.index(
        "Clipping and filtering stays within"
    )
    top = math.ceil(100 * max(g["max"] for g in gaps)) / 100
    text = paper.discussion(r, lim)
    assert f"{scope} it falls behind by up to {top:.2f} dB at some rate" in text
    # every case outside this scope that has the comparison lies outside LIMITED
    rest = [c for c, g in r.gaps.items() if g.get("D4 - D2c, shaped") and c.startswith("s")]
    assert set(rest) - set(others) - {paper.MAIN} <= set(paper.FREE + paper.SENSITIVITY)


def test_cases_on_both_sides_of_the_power_ratio_are_named(current):
    r, _ = copy.deepcopy(current)
    cases = r.cases(paper.LIMITED, "D4 - D3, shaped")
    ratio = {c: r.summary["permitted_power"][c]["shaped"]["ratio_db"][0] for c in cases}
    for c in cases:
        r.summary["permitted_power"][c]["shaped"]["ratio_db"] = [ratio[c]] * 2
        r.gaps[c]["D4 - D3, shaped"] |= {"low": ratio[c] - 0.1, "middle": ratio[c]}
    assert paper._off_ratio(r, cases) == ""
    r.gaps["s8_nadir_p2_k7"]["D4 - D3, shaped"]["low"] = ratio["s8_nadir_p2_k7"] - 1.234
    r.gaps["s8_nadir_p2_k2"]["D4 - D3, shaped"]["middle"] = ratio["s8_nadir_p2_k2"] + 0.28
    text = paper._off_ratio(r, cases)
    seven, two = (paper.CASE_TEXT[f"s8_nadir_p2_k{k}"] for k in (7, 2))
    words = "at most 1.24 dB below the ratio of its own case at the low and middle rates"
    assert f"{words} ({seven})" in text
    assert f"in 1 of the {len(cases)} cases: by 0.28 dB at the middle rate ({two})" in text


# numbers of single functions, computed here once more from the stored files


def stored_front(case):
    return json.loads((DATA / f"front_{case}.json").read_text())


def decibel(x):
    return 10.0 * math.log10(x)


def signed(x):
    return f"{x:+.2f}".replace("-", "−")


def at_equal_rate(a, b):
    """a - b (dB) at the start, middle and end of the rates that ``rep._common_range`` gives.

    ``a``, ``b``: points of two fronts as :func:`c3_report._series` returns them."""
    lo, hi = rep._common_range(a, b)

    def read(points, rate):
        for p, q in zip(points, points[1:], strict=False):
            if p[0] <= rate <= q[0]:
                return p[1] + (q[1] - p[1]) * (rate - p[0]) / (q[0] - p[0])
        return points[-1][1]

    return [read(a, x) - read(b, x) for x in (lo, 0.5 * (lo + hi), hi)]


def test_the_gain_of_d3_at_equal_target_is_that_of_the_records(current):
    r, _ = current
    groups = {True: [], False: []}
    for p in stored_front(paper.MAIN)["points"]:
        a, b = p["designs"]["D3"], p["designs"]["D2"]
        if a["feasible"] and b["feasible"]:
            binds = b["evm"]["binding"]
            groups[binds].append((decibel(a["gs"]) - decibel(b["gs"]), b, a))
    rows = paper.d3_gains(r, r.points([paper.MAIN]))
    for binds, own in groups.items():
        assert [e["gain"] for e in rows if e["binds"] is binds] == pytest.approx(
            [x[0] for x in own]
        )
    text = paper._where_d3_gains(r, r.cases(paper.LIMITED, "D3 - D2"))
    if not text:
        pytest.skip("the stored gains of D3 do not lie where the rule binds")
    bound, free = groups[True], groups[False]
    assert f"these are {len(bound)} targets" in text and f"At the {len(free)} other targets" in text
    lo, hi = min(x[0] for x in bound), max(x[0] for x in bound)
    assert f"D3 − D2 is {signed(lo)} to {signed(hi)} dB there" in text
    for i, name in ((1, "D2"), (2, "D3")):
        drives = [x[i]["mean_drive_db"] for x in bound]
        words = f"{min(drives):.2f} to {max(drives):.2f} dB for {name}".replace("-", "−")
        assert words in text


def test_the_gain_of_clipping_is_d2c_minus_d2(current):
    r, _ = current
    cases = r.cases(paper.LIMITED, "D4 - D2c, shaped")
    ends, near = [], []
    for c in cases:
        front = stored_front(c)
        low, middle, end = at_equal_rate(*(rep._series(front, d, True) for d in ("D2c", "D2")))
        near += [abs(low), abs(middle)]
        ends.append(end)
    text = paper._clipping_gain(r, cases)
    gains = [x for x in ends if x > 0.05]
    if max(near) < 0.05:
        assert "within 0.0" in text and "clipping adds nothing there" in text
    assert (
        gains and f"at the end of the range it adds {min(gains):.2f} to {max(gains):.2f} dB" in text
    )
    assert ("where it adds nothing" in text) is (len(gains) < len(ends))


def test_d4_minus_d3_at_measured_rates_is_that_of_the_records(current):
    """The symbol-rate illumination of both designs, placed at the rates after pulse shaping."""
    r, _ = current
    front = stored_front(paper.MAIN)
    for p in front["points"]:
        for name in ("D3", "D4"):
            rec = p["designs"][name]
            if rec["feasible"]:
                rec["min_rate"] = rec["shaped"]["min_rate"]
    expected = at_equal_rate(*(rep._series(front, d) for d in ("D4", "D3")))
    g = paper.rates_as_measured(r, paper.MAIN)
    assert [g[k] for k in ("low", "middle", "high")] == pytest.approx(expected)
    if r.need(paper.MAIN, "D4 - D3")["high"] - expected[2] > 0.05:
        shown = "{}, {} and {} dB".format(*map(signed, expected))
        text = "\n".join(paper._envelope_text(r))
        assert f"with the symbol-rate illumination at the measured rates D4 − D3 is {shown}" in text


def test_the_ku_values_under_a_dc_cap_are_low_then_middle(current):
    r, _ = current
    case = paper.KU[0]
    front = stored_front(case)
    text = paper._ku_dc_text(r, paper.KU)
    for cap in front["spec"]["caps"]:
        a, b = (rep._series(front, f"{d}@dc{cap:.2f}", True) for d in ("D4", "D3"))
        low, middle, _ = at_equal_rate(a, b)
        assert signed(low) != signed(middle)
        words = (
            f"{signed(low)} and {signed(middle)} dB (DC load ≤ {cap:g}, {paper.CASE_TEXT[case]})"
        )
        assert words in text


def test_entries_without_a_linear_design_are_those_the_bound_excludes(current):
    r, _ = copy.deepcopy(current)
    excluded = [
        (key, p["gamma_db"])
        for key, p in r.sweep["points"].items()
        if p["designs"]["D1g"].get("infeasible_certified")
        and not any(p["designs"][d].get("feasible") for d in ("D2", "D3"))
    ]
    text = paper._excluded_text(r)
    assert text.count("and the target of") == len(excluded)
    for key, target in excluded:
        assert f"at {key.split('_')[0]} dB and the target of {target:.0f} dB" in text
    for p in r.sweep["points"].values():
        p["designs"]["D1g"]["infeasible_certified"] = False
    assert paper._excluded_text(r) == ""


def test_the_rates_of_both_main_cases_are_start_middle_and_end(current):
    r, _ = current
    text = paper._rates_text(r)
    for case, name in ((paper.MAIN, "main case"), (paper.KU[0], "Ku-band case")):
        part = text.partition(f"In the {name}")[2].partition("In the ")[0]
        front = stored_front(case)
        for label, a, b, shaped in (
            ("D3 − D2 at symbol rate", "D3", "D2", False),
            ("D4 − D3 after pulse shaping", "D4", "D3", True),
        ):
            lo, hi = rep._common_range(*(rep._series(front, d, shaped) for d in (a, b)))
            assert f"{lo:.2f}, {0.5 * (lo + hi):.2f} and {hi:.2f} for {label}" in part


def test_the_section_on_the_tighter_limit_follows_the_summary(current):
    r, _ = copy.deepcopy(current)
    if not r.summary.get("evm16qam"):
        pytest.skip("no runs with the 16QAM limit")
    text = "\n".join(paper._evm16_text(r))
    g = r.summary["evm16qam"][paper.MAIN]["gaps"]["D4 - D3, shaped"]
    cells = [f"{paper.f(g[k]['low'], 2, True)}" for k in ("qpsk", "16qam")]
    assert f"| {cells[0]} / {cells[1]} |" in text and "D2c was not run with this limit" in text
    assert "`" not in text and "DEC-" not in text and "@dc" not in text
    assert text in paper.results_section(r, paper.drive_limit_values())
    del r.summary["evm16qam"]
    assert paper._evm16_text(r) == []


def test_the_abstract_quotes_the_ku_band(current):
    r, lim = current
    text = paper.linear_gain_text(r)
    # with the gate the abstract gives the medians over five layouts, and their DC cost next to them
    short = paper.abstract(r, lim)
    assert paper.ku_gain_text(r, brief=True) in short and "more DC power." in short
    assert text in paper.discussion(r, lim)
    assert paper.ku_gain_text(r, brief=True).strip() in paper.conclusion(r, lim)
    without = copy.copy(r)
    without.gate = None
    assert text in paper.abstract(without, lim)
    assert text.strip() in paper.conclusion(without, lim)
    if text:
        d4 = r.gap(paper.KU[0], "D4 - D3, shaped")
        assert f"D4 − D3 is {paper.f(d4['low'], 2, True)} dB at the lowest common rate" in text


def test_the_ratio_of_the_powers_is_related_to_the_ku_gap_only_where_they_differ(current):
    r, _ = copy.deepcopy(current)
    for c in paper.KU:
        r.summary["permitted_power"][c]["shaped"]["ratio_db"] = [0.2, 0.2]
        r.gaps[c]["D4 - D3, shaped"]["middle"] = 0.7
    text = paper._ku_ratio_text(r, paper.KU)
    assert (
        "this is 0.50 dB more than the ratio" in text and "not the drive cap holds D3 back" in text
    )
    for c in paper.KU:
        r.front[c]["limits"]["gauss_drive_db"] = 0.0
    assert "holds D3 back" not in paper._ku_ratio_text(r, paper.KU)
    r.gaps[paper.KU[0]]["D4 - D3, shaped"]["middle"] = 0.3
    assert paper._ku_ratio_text(r, paper.KU) == ""


def test_the_resized_estimates_name_the_cases_with_the_other_sign(current):
    r, _ = copy.deepcopy(current)
    cases = r.cases(paper.LIMITED, "D4 - D3, shaped")
    labels = [f"D4 - D3 {x}, shaped" for x in ("per unit DC power", "resized, noise-limited")]
    for c in cases:
        for label in labels:
            r.gaps[c][label] |= {"low": -0.5, "middle": -0.3}
    text = paper._resized_text(r)
    assert f"Over the {len(cases)} emission-limited cases" in text and "favour" not in text
    for label in labels:
        r.gaps["s8_nadir_p2_k2"][label] |= {"low": 0.7, "middle": 0.8}
    r.gaps["s16_nadir_p2_k4"][labels[0]]["middle"] = 0.04
    text = paper._resized_text(r)
    assert f"both rates in {paper.CASE_TEXT['s8_nadir_p2_k2']} only" in text
    assert f"signs at one of these rates in {paper.CASE_TEXT['s16_nadir_p2_k4']}." in text


def test_the_paper_has_no_date_and_does_not_list_the_receiver_model_as_missing(current, tmp_path):
    r, lim = current
    first = written(r, tmp_path)
    assert "\ndate:" not in first and first == written(r, tmp_path)
    text = paper.discussion(r, lim)
    assert "A sensing metric with a receiver model" not in text and "(Section 2.5)" in text


def test_the_design_section_describes_the_calibration(ruled):
    r, lim = copy.deepcopy(ruled)

    def section():
        numbers = paper.model_numbers(lim, r)
        return " ".join(paper.section_file("sections_designs.md", numbers).split())

    text = section()
    for words in (
        "smallest SINDR over the users must reach the target",
        "largest error-vector magnitude over the users must stay within the rule",
        "The search brackets each setting",
        "one of its candidates: D3 is the admissible design with the largest illumination",
        "The aim and the limit are settings of the search and no requirements",
        "0.9 and then 0.8 times that amplitude",
        "is then halved twice",
        "0.025 of the amplitude at the cap, or 0.22 to 0.27 dB of output power",
        "0.1 dB above the SINDR target, and 3 % below the rule",
        "no admissible design was found within the budget, not that none exists",
        "judged on the calibration measurement",
        "to within the window only where the SINDR aim still sets the design",
        "neither met their own model nor came near the measured target",
    ):
        assert words in text
    assert "mutation" not in text and "{{" not in text
    # the block lengths are those of the records
    r.front[paper.MAIN]["run"] = {"linear_shaped_symbols": 333, "calibration_symbols": 4444}
    assert "shorter block of 333 symbols" in section() and "long block of 4444 symbols" in section()
    limits = paper.section_file("sections_limits.md", paper.model_numbers(lim, r))
    assert "resolved to 0.22 to 0.27 dB of output power" in " ".join(limits.split())


# --------------------------------------------------------------------- the notes on the stored run


@pytest.fixture(scope="module")
def now():
    """The results of the present run with the summary that the present report writes."""
    folder = ROOT / "results/c3"
    if not (folder / "summary.json").exists():
        pytest.skip("no stored results")
    r = paper.Results(folder)
    if "front_reading_d2c_below_d2" not in r.summary or "evm16qam" not in r.summary:
        pytest.skip("results of an earlier report")
    return r


def test_the_notes_say_where_and_why_the_front_of_d2c_reads_below_d2(now):
    r, below = copy.copy(now), now.summary["front_reading_d2c_below_d2"]
    text = "\n".join(notes._reading_notes(r))
    if below["targets"]:
        assert f"aynı hedefte {len(below['targets'])} yerde" in text
        assert "raporlanan bloğunda sızıntı oranının altında okunduğu için" in text
    r.summary = r.summary | {
        "front_reading_d2c_below_d2": {
            "targets": [],
            "at_equal_rate": None,
            "at_equal_rate_without": None,
        }
    }
    assert "altında okunuyor" not in "\n".join(notes._reading_notes(r))


def test_the_notes_keep_missing_d4_points_apart_from_the_faults_of_the_search(now):
    r = copy.deepcopy(now)
    counts = r.summary["search_health"]["counts"]
    missing, rest = notes.search_notes(r)[1:3]
    assert f"{counts['d4-missing']} kayıtta" in missing and "gerçek bir sınırı olabilir" in missing
    assert "tasarımın özelliği" not in missing and "tasarımın özelliği sayılmaz" in rest
    others = sum(counts[k] for k in notes.KIND_TR)
    assert f"Öbür {others} kayıt" in rest
    # every kind of the report has its place in the notes
    assert set(counts) == {*notes.KIND_TR, "d4-missing", "d2-d3"}
    counts |= dict.fromkeys(counts, 0)
    assert "Eksik D4" not in "\n".join(notes.search_notes(r))
    assert "sayılmaz." not in "\n".join(notes.search_notes(r)[:1])


def test_the_notes_state_the_starts_of_d3_with_their_scope(now):
    r = copy.deepcopy(now)
    chk = r.summary["checks"]
    line = next(x for x in notes._trust(r) if x.startswith("- D3 araması"))
    for key in ("d3_records", "d3_without_design", "d3_short_as_measured", "d3_none_made"):
        assert f"{chk[key]}" in line
    assert f"{chk['d3_starts_solved']} başlangıçtan" in line and "son ayarlama denemesinin" in line
    del chk["d3_starts_solved"]
    assert not any(x.startswith("- D3 araması") for x in notes._trust(r))


def test_the_notes_take_the_next_larger_amplitude_from_the_summary(now):
    r = copy.deepcopy(now)
    entry = [paper.KU[0], "D4", "1.00", 0.9, {"factor": 1.0, "db": 1.234, "admissible": True}]
    entry[-1]["lowest"] = True
    r.summary["calibration"]["d4_next_larger_amplitude"] = [entry]
    text = notes.amplitude_notes(r, [paper.KU[0]], [], True)
    assert "1,23 dB yukarıdadır" in text and "hâlâ artıyordu" in text
    entry[-1]["admissible"] = False
    assert "hâlâ artıyordu" not in notes.amplitude_notes(r, [paper.KU[0]], [], True)
    entry[-1]["lowest"] = False
    assert "en küçüğüdür" not in notes.amplitude_notes(r, [paper.KU[0]], [], True)
    assert notes.amplitude_notes(r, [paper.MAIN], [], True) == ""


def test_the_notes_state_the_sign_at_equal_dc_power_only_if_every_definition_agrees(now):
    r = copy.deepcopy(now)
    found = notes.dc_gaps(r, paper.MAIN)
    assert len(found) == 2 + len(r.front[paper.MAIN]["spec"]["caps"])
    for g in found.values():
        g |= {"low": -1.0, "middle": -1.0}
    text = notes.dc_behind(r)
    assert "bütün tanımlarda D3'ün altında" in text and "kesin sayılmamalı" not in text
    next(iter(found.values()))["middle"] = -0.1  # smaller than the spread over the seeds
    text = notes.dc_behind(r)
    assert "kesin sayılmamalı" in text and "en düşük hedefte" not in text
    assert "(1,71 dB) üç tohum arasında 0,16 dB" in text and "saklanan tohum veriyor" in text
    next(iter(found.values())).update(low=-0.1, middle=-1.0)  # there the lowest target counts
    text = notes.dc_behind(r)
    assert f"en düşük hedefte tohumdan tohuma ölçülen yayılımından ({notes.t(0.34)} dB)" in text
    assert "1,71" not in text
    next(iter(found.values()))["middle"] = 0.1
    assert notes.dc_behind(r) == ""
    assert "geride" not in notes._dc_notes(r)[0]


def test_the_notes_name_the_differences_no_larger_than_the_spread_over_seeds(now):
    r, spread = copy.deepcopy(now), notes.seed_spread()
    assert list(spread) == [paper.MAIN, paper.KU[0]]
    cases = r.cases(paper.LIMITED, "D4 - D3, shaped")
    for c in cases:
        r.gap(c, "D4 - D3, shaped").update(low=1.0, middle=1.0, high=1.0)
    assert notes.seed_close(r, cases, paper.MAIN) == ""
    r.gap(cases[0], "D4 - D3, shaped")["low"] = spread[paper.MAIN] - 0.01
    text = notes.seed_close(r, cases, paper.MAIN)
    assert f"{notes.tr_case(cases[0])}, düşük hız" in text and "tohum değiştirilmedi" in text
    assert text in "\n".join(notes._answers(r, cases, 1.0))
    r.gap(paper.MAIN, "D4 - D3, shaped")["low"] = 0.0
    assert "tohum değiştirilmedi" not in notes.seed_close(r, cases, paper.MAIN)


def test_the_notes_name_the_records_that_read_lower_at_symbol_rate(now):
    r = copy.deepcopy(now)
    found = r.summary["front_reading_lower"]["symbol rate"]
    text = notes._views_notes(r)
    assert not found or f"{len(found)} kayıtta" in text
    for e in found:
        entry = f"{notes.tr_design(e['design'])}, {notes.t(e['target_db'])} dB hedefi"
        assert f"{notes.tr_case(e['case'])}, {entry}" in text


def test_the_notes_count_the_signs_that_the_16qam_limit_changes(now):
    r, (old, new) = copy.deepcopy(now), rep.EVM16_KEYS
    text = "\n".join(notes._evm16_notes(r))
    n, changed = notes.sign_changes(r.summary["evm16qam"])
    assert n and (f"{len(changed)} tanesi işaret değiştiriyor" in text) is bool(changed)
    assert "D2c bu sınırla koşulmadı" in text and "benzetilmedi" in text
    gap = r.summary["evm16qam"][paper.MAIN]["gaps"]["D4 - D3, shaped"]
    gap[old]["low"], gap[new]["low"] = 1.0, -1.0
    text = "\n".join(notes._evm16_notes(r))
    assert f"{len(changed) + 1} tanesi işaret değiştiriyor" in text
    assert "başka bir sırasını göstermez" not in text and "hepsi işaretini koruyor" not in text


def test_a_changed_sign_is_dismissed_only_by_a_reason_of_its_own_designs(now):
    lo, higher = (rep.resolved_by_seeds(x, paper.MAIN) for x in ("low", "middle"))
    facts = copy.deepcopy(now.summary["evm16qam"])
    case = paper.MAIN
    above = facts[case]["above_main"]
    above["D2"]["db"] = above["D3"]["db"] = above["D4"]["db"] = 0.0
    above["D3@dc0.45"]["db"] = 0.12

    def why(label, x, where="low"):
        return notes._unresolved(facts, [(case, label, where, x, -1.0)])

    linear, capped = why("D3 - D2", lo - 0.01), why("D3 - D2 at DC 0.45, shaped", 0.1)
    assert linear == ""  # the spread of D4 says nothing about two linear designs
    assert "D3 (DC yükü ≤ 0,45)" in capped and "0,12 dB" in capped and "tohum" not in capped
    assert "tohum yayılımından" in why("D4 - D3, shaped", lo - 0.01)
    assert why("D4 - D3, shaped", lo + 0.01) == why("D3 - D2 at DC 0.45, shaped", 0.13) == ""
    # away from the low rate the spread at the higher targets counts
    middle = why("D4 - D3, shaped", higher - 0.01, "middle")
    assert "orta hıza en yakın ölçülen hedefte, 1,71 dB'de, 0,16 dB" in middle
    assert (
        "karşılaştırılan ve 0 dB'nin üstündeki hedeflerinde, cephenin aldığı tasarımda 0,05 ile "
        "0,21 dB"
        in middle
        and "16QAM sınırıyla ölç" in middle
    )
    assert "orta hıza en yakın" not in why("D4 - D3, shaped", lo - 0.01)
    assert why("D4 - D3, shaped", higher + 0.01, "middle") == ""


def test_the_notes_mark_what_lies_lower_between_targets_only(now):
    r = copy.deepcopy(now)
    for f in r.summary["evm16qam"].values():
        for v in f["above_main"].values():
            v |= {"db": 0.0, "at_target_db": 0.0}
    above, words = r.summary["evm16qam"][paper.MAIN]["above_main"], "alnızca hedefler arasında"

    def line():
        return next((x for x in notes._evm16_notes(r) if x.startswith("- Aramanın payı")), "")

    assert line() == ""
    above["D3"] |= {"db": 0.12, "at_target_db": 0.149}
    assert "0,12 dB (aynı hedefte 0,15 dB)" in line() and "eşit hızda" in line()
    assert words not in line()
    above["D2"] |= {"db": 0.02, "at_target_db": 0.0}
    assert "0,02 dB (yalnızca hedefler arasında)" in line() and "neden arama değil" in line()


def test_the_agreement_with_the_time_domain_is_stated_for_gaussian_symbols(now):
    if not now.summary.get("robustness"):
        pytest.skip("no stored check of the model")
    (line,) = [x for x in notes._trust(now) if "zaman bölgesi benzetimiyle" in x]
    assert "Gauss dağılımlı simgelerle" in line and "Checks of the modelling assumptions" in line
    assert "With Gaussian symbols the analytical SINDR" in "\n".join(paper._checks_text(now))


def test_the_notes_without_the_16qam_fronts_have_no_such_section(now):
    r = copy.deepcopy(now)
    del r.summary["evm16qam"]
    assert notes._evm16_notes(r) == []


def test_the_notes_take_the_numbers_of_separate_runs_from_the_report(now, monkeypatch):
    text = "\n".join(notes.seed_notes(now))
    lo, hi = (f"{x:.2f}".replace(".", ",") for x in rep.D4_SEED_SPREAD_DB)
    assert lo in text and hi in text and "bilinmiyor" in text
    lo, hi = (f"{x:.2f}".replace(".", ",") for x in rep.D4_SEED_SPREAD_HIGHER_DB)
    assert f"S bandında 0,07 ile 0,16 dB, Ku bandında {lo} ile {hi} dB" in text
    assert "4,44 dB hedefinin kendisi için yapılan tasarımlarda aralık 0,37 dB" in text
    assert "−2,79 ve −0,29 dB hedeflerinde, aralık 0,19 ve 0,17 dB" in text
    assert "6,61 dB'de en düşük değeri saklanan tohum vermiyor" in text
    assert "bütün olarak kaydırıyor" not in text
    assert notes.said("over 0.5 dB, @", "over # dB") == ["0,5"]
    monkeypatch.setattr(rep, "SEED_SPREAD", "nothing measured")
    with pytest.raises(ValueError, match="not stated"):
        notes.seed_notes(now)


def test_the_notes_name_target_and_bound_where_the_bound_excludes_a_point(now):
    lines = [x for x in notes._limit_notes(now) if "da tasarımı yok" in x]
    excluded = {
        (d, g): row.count("–")
        for d in ("D2", "D3", "D4")
        for g in now.sweep["gamma_db"]
        if (row := now.summary["limits_cells"][f"{d}@{g:g}"]).count("–")
    }
    assert len(lines) == sum(excluded.values())
    for (d, g), n in excluded.items():
        own = [x for x in lines if x.startswith(f"- {d}: {notes.t(g, 0)} dB hedefinde, ")]
        assert len(own) == n
        assert all(re.search(r"üst sınırın \((D1g|D1c)", x) for x in own)


def test_the_notes_point_to_the_detection_report(now, tmp_path):
    own = "\n".join(notes.detection_notes(now))
    if (now.root / "detection/DETECTION.md").exists():
        assert "DETECTION.md" in own and "burada yok" not in own
    r = copy.copy(now)
    r.root = tmp_path
    assert "burada yok" in "\n".join(notes.detection_notes(r))


def test_the_notes_give_the_detection_result_at_all_three_targets(now, tmp_path):
    folder = now.root / "detection"
    if not (folder / "DETECTION.md").exists():
        pytest.skip("no stored detection report")
    lines = notes.detection_notes(now)
    stored = json.loads((folder / "detection.json").read_text())
    for case in (paper.MAIN, paper.KU[0]):
        line = next(
            x for x in lines if x.startswith(f"  - {notes.tr_case(case)}, en düşük hedef (")
        )
        maps = stored["cases"][case]["maps"]
        ends = ["orta hedef (", "en yüksek hedef (", "\n"]
        for g, name, end in zip(
            sorted(maps, key=float), ("en düşük", "orta", "en yüksek"), ends, strict=True
        ):
            part = line.partition(f"{name} hedef (")[2].partition(end)[0]
            m = maps[g]["data"]
            assert part.startswith(f"{notes.t(float(g))} dB)")
            first = m["first_with_perfect_reference"]
            words = (
                f"{first[0]} önde" if len(first) == 1 else f"{' ve '.join(first)} ayırt edilemiyor"
            )
            assert f": {words}; haritada" in part
            for d in ("D3", "D4"):
                assert f"{d} %{100 * m['shares'][d]:.0f}," in part
            assert f"ayırt edilemeyen %{100 * m['shares']['not told apart']:.0f}" in part
    # the lead that holds for the stored seed only: case, target and numbers of the report
    text = (folder / "DETECTION.md").read_text()
    seed = [x for x in lines if "yalnızca saklanan tohum" in x]
    assert len(seed) == ("holds for the stored seed only" in " ".join(text.split()))
    r = copy.copy(now)
    r.root = tmp_path
    (tmp_path / "detection").mkdir()
    (tmp_path / "detection/detection.json").write_text(json.dumps(stored))
    (tmp_path / "detection/DETECTION.md").write_text("no such remark")
    assert not any("yalnızca saklanan tohum" in x for x in notes.detection_notes(r))
    if seed:
        target = next(iter(re.findall(r"At the target (\S+) dB the lead of D3", text)))
        assert (
            f"{notes.tr_case(paper.KU[0])}, {target.replace('-', '−').replace('.', ',')} dB"
            in seed[0]
        )


# ------------------------------------------------------------------ alphabet of the user symbols


@pytest.fixture(scope="module")
def alphabet(now):
    """The stored check with QPSK symbols, read without the class of the scripts."""
    path = now.root / "alphabet/alphabet.json"
    if not path.exists():
        pytest.skip("no stored check with QPSK symbols")
    data = json.loads(path.read_text())

    def values(case, target, kind, group="more_db", key="gs_matched_db"):
        (p,) = [
            p
            for p in data["points"]
            if p["case"] == case and round(p["target_db"], 2) == round(target, 2)
        ]
        # "best ranked" has no values at a target where no variant would be ranked
        return [x[group][key] for x in p["pairs"] if x["pair"] == kind and x[group]]

    return data, values


def elsewhere(r, tmp_path):
    """The same results without the files next to the summary."""
    other = copy.copy(r)
    other.root = tmp_path
    return other


def read_numbers(text):
    """Signed decimals of a text in the notation of the paper or of the notes."""
    text = text.replace("−", "-").replace(",", ".")
    return [float(x) for x in re.findall(r"(?<![\w.])[+-]?\d+\.\d+", text)]


def changes(data, values, kind):
    """Smallest and largest change of D4 - D3 from Gaussian to QPSK symbols, over all points."""
    v = [
        b - a
        for p in data["points"]
        if values(p["case"], p["target_db"], kind)
        for a, b in zip(
            *(values(p["case"], p["target_db"], k) for k in ("gaussian", kind)), strict=True
        )
    ]
    return [min(v), max(v)]


def named_targets_tr(data, case, words):
    """The targets that a phrase of the notes names, with its own count checked."""
    every = sorted(round(p["target_db"], 2) for p in data["points"] if p["case"] == case)
    said = read_numbers(words)
    if m := re.search(r"(\d+) hedefin hepsinde", words):
        assert int(m[1]) == len(every) and not said
        return every
    if m := re.search(r"dB (arasındaki|dışındaki) (\d+) hedefte", words):
        between = m[1] == "arasındaki"
        found = [t for t in every if (said[0] <= t <= said[1] if between else t not in said)]
        assert int(m[2]) == len(found) and set(said) <= set(every)
        return found
    assert re.search(r"dB hedef(inde|lerinde)", words)
    return said


def test_the_paper_gives_the_sensitivity_to_the_alphabet_as_checked(now, alphabet):
    data, values = alphabet
    lines = paper.alphabet_text(now)
    text = " ".join(lines[0].split())
    rows = [x.strip("|").split("|") for x in lines[2].splitlines()[2:]]
    names = {v: k for k, v in paper.CASE_TEXT.items()}
    assert len(rows) == 4  # below and above 0 dB in each case
    seen = 0
    for case, targets, *cells in rows:
        case, ends = names[case.strip()], read_numbers(targets)
        points = [
            p
            for p in data["points"]
            if p["case"] == case and ends[0] <= round(p["target_db"], 2) <= ends[1]
        ]
        assert f"({len(points)})" in targets and ends[0] * ends[1] > 0
        seen += len(points)
        for cell, kind in zip(cells, ("gaussian", "qpsk", "qpsk, best"), strict=True):
            v = [x for p in points for x in values(case, p["target_db"], kind)]
            assert read_numbers(cell) == pytest.approx([min(v), max(v)], abs=0.0051)
            off = sum(
                not all(x["ranked"]["gs_matched_db"] for x in p["pairs"] if x["pair"] == kind)
                for p in points
            )
            assert cell.partition("‡")[2].strip() == (str(off) if off else "")
    assert seen == len(data["points"])
    want = changes(data, values, "qpsk") + changes(data, values, "qpsk, best")
    said = re.search(r"changes by (\S+ to \S+) dB with D3 as stored and by (\S+ to \S+) dB", text)
    assert read_numbers(" ".join(said.groups())) == pytest.approx(want, abs=0.0051)
    # scope: cases, targets, sets of symbols, equal target instead of equal rate, what is left out
    n = [sum(p["case"] == c for p in data["points"]) for c in (paper.MAIN, paper.KU[0])]
    scope = (
        f"{n[0]} SINDR targets of the main case in S band and {n[1]} of the main case in Ku band"
    )
    assert f"{scope}, with 3 sets of symbols" in text
    assert "At 7.01 dB (S band) and 10.94 and 11.44 dB (Ku band) there is no comparison" in text
    assert "At 7.44 dB (Ku band) every variant has the mark" in text
    assert "extended after a first look at the result; this favours D3" in text
    assert "same SINDR target, whereas the fronts are compared at equal rate" in text
    assert "not shown to be the best D3 for QPSK" in text
    assert (
        "16QAM symbols, multi-carrier signals, D2c and a D3 designed for QPSK from the start were "
        "not checked" in text
    )
    # the range over variants that the detection report would rank, next to the one with ‡
    assert "meets the SINDR target and the error-vector magnitude rule" in text
    said = re.search(r"Both ranges include pairs marked ‡ .* the change is (\S+ to \S+) dB\.", text)
    want = changes(data, values, "qpsk, best ranked")
    assert read_numbers(said[1]) == pytest.approx(want, abs=0.0051)
    assert "\n".join(lines) in "\n".join(paper._checks_text(now))


def test_the_paper_names_the_targets_at_which_the_sign_changes(now, alphabet):
    """A sign that is the same with Gaussian symbols is not shown as an effect of QPSK."""
    data, values = alphabet
    text = " ".join(paper.alphabet_text(now)[0].split())

    def sign(v):
        return "negative" if max(v) < 0 else "positive" if min(v) > 0 else "either"

    same, other = {"negative": [], "positive": []}, {}
    for p in data["points"]:
        a, b = (sign(values(p["case"], p["target_db"], k)) for k in ("gaussian", "qpsk, best"))
        group = same[a] if a == b else other.setdefault((p["case"], a, b), [])
        group.append(round(p["target_db"], 2))
    assert len(other) == 2 and same["negative"]  # today: S -14.79, Ku -4.56 and -0.56; Ku -9.56 dB
    found = re.findall(
        r"At ([^()]*) dB \([^)]*\) D4 − D3 (.*?) with Gaussian symbols and (.*?) with", text
    )
    assert [(read_numbers(t), a, b) for t, a, b in found] == [
        (t, *("has either sign, depending on the set of symbols," if s == "either"
              else f"is {s} for every set of symbols" for s in (a, b)))
        for (_, a, b), t in other.items()
    ]  # fmt: skip
    (less,) = re.findall(
        r"At ([^.()]*\.\d+ dB \([^)]*\)) D4 illuminates less than D3 for every", text
    )
    assert read_numbers(less) == pytest.approx(same["negative"])
    assert "with Gaussian symbols as with QPSK" in text
    assert f"At the other {len(same['positive'])} targets it illuminates more" in text


def test_the_discussion_names_the_alphabet_and_changes_nothing_else(now, alphabet, tmp_path):
    data, values = alphabet
    clause = paper.alphabet_clause(now)
    lim = paper.drive_limit_values()
    want = changes(data, values, "qpsk") + changes(data, values, "qpsk, best")
    said = re.search(r"by (\S+ to \S+) dB with D3 as stored and by (\S+ to \S+) dB", clause)
    assert read_numbers(" ".join(said.groups())) == pytest.approx(want, abs=0.0051)
    (ranked,) = re.findall(r"or by (\S+ to \S+) dB if that variant also has to measure", clause)
    want = changes(data, values, "qpsk, best ranked")
    assert read_numbers(ranked) == pytest.approx(want, abs=0.0051)
    assert "designs made for the same SINDR target (not on the fronts" in clause
    assert "among the admissible ones tried" in clause
    assert f"{paper.checked_where(paper.symbol_check(now))} and for 3 sets of symbols" in clause
    assert clause.count(". ") == 1  # one sentence
    text, without = (paper.discussion(x, lim) for x in (now, elsewhere(now, tmp_path)))
    assert clause in text and text.replace(clause, "") == without


def test_the_paper_without_the_check_says_so(now, tmp_path):
    r = elsewhere(now, tmp_path)
    assert paper.alphabet_clause(r) == ""
    text = " ".join(paper.alphabet_text(r))
    assert "All fronts use Gaussian user symbols" in text and "17.5 % is the value for QPSK" in text
    assert "not among the results read here" in text and not re.search(r"\d\.\d+ dB", text)


def test_the_notes_give_the_lead_of_d3_with_its_condition(now, alphabet):
    """Every (case, gain) line: the ranges are those of its targets and the words fit them."""
    data, values = alphabet
    lines = notes.detection_notes(now)
    (at,) = [i for i, x in enumerate(lines) if "Gauss dağılımlı kullanıcı simgeleri için" in x][-1:]
    assert "geçerlidir (DEC-48, DEC-53)" in lines[at] and "(%17,5)" in lines[at]
    names = {notes.tr_case(p["case"]): p["case"] for p in data["points"]}
    seen, apart = [], []
    for line in lines[at:]:
        if not line.startswith("    - ") or line.startswith("    - Sıralanmazdı"):
            continue
        name, gain, parts, rest = re.match(
            r"    - (.*), uyduya doğru (\d+) dBi: (.*?\))\.((?: [^()]*\.)?)$", line
        ).groups()
        gone = []
        for part in re.split(r"(?<=\)); ", parts):
            targets, words, qpsk, gauss = re.match(
                r"(.*? hedef(?:inde|lerinde|te|in hepsinde)) (.*) \(QPSK (.*) dB; Gauss (.*) dB\)$",
                part,
            ).groups()
            targets = named_targets_tr(data, names[name], targets)
            a, b = (
                [
                    v
                    for g in targets
                    for v in values(names[name], g, kind, "lead_db", f"data_{gain}")
                ]
                for kind in ("gaussian", "qpsk, best")
            )
            assert read_numbers(qpsk) == pytest.approx([min(b), max(b)], abs=0.0051)
            assert read_numbers(gauss) == pytest.approx([min(a), max(a)], abs=0.0051)
            assert ("önde kalıyor" in words) == (min(b) >= 0.5)
            assert ("altına iniyor" in words) == (min(a) >= 0.5 and 0 <= max(b) < 0.5)
            behind = min(a) >= 0.5 and max(b) < 0
            assert (words == "D3 bütün tohumlarda D4'ün gerisinde") == behind
            assert ("de önde değildi" in words) == (max(a) < 0.5)
            seen += [(names[name], gain, g) for g in targets]
            gone += targets if behind else []
        # where D4 is ahead by less than 0.5 dB, for every seed or for some, the line says so
        leads = {
            g: [-x for x in values(names[name], g, "qpsk, best", "lead_db", f"data_{gain}")]
            for g in gone
        }
        every = [g for g, v in leads.items() if max(v) < 0.5]
        some = [g for g, v in leads.items() if min(v) < 0.5 <= max(v)]
        said = re.search(
            r" ([^.]*) D4 yalnızca (\S+ ile \S+) dB önde; iki tasarım orada ayırt edilemiyor\.",
            rest,
        )
        assert (named_targets_tr(data, names[name], said[1]) if said else []) == every
        if said:
            v = [x for g in every for x in leads[g]]
            assert read_numbers(said[2]) == pytest.approx([min(v), max(v)], abs=0.0051)
            apart.append((names[name], gain, every))
        said = re.search(r"([^.]*) D4'ün farkı bazı tohumlarda 0,5 dB'nin altında\.", rest)
        assert (named_targets_tr(data, names[name], said[1]) if said else []) == some
    assert (paper.MAIN, "0", [3.21, 4.21]) in apart
    assert sorted(seen) == sorted(
        (p["case"], g, round(p["target_db"], 2)) for p in data["points"] for g in ("0", "10")
    )
    text = "\n".join(lines)
    assert "ALPHABET.md" in text and "kabul edilebilir seçeneklerin" in text
    # a lead of D4 close to the margin, in both bands
    close = {}
    for line in lines:
        if "Kesin olan D3'ün önde olmadığıdır" in line:
            (name,) = [n for n in names if line.startswith(f"  - {n}, ")]
            targets, lead = re.match(
                r", (.*) dB, 0 dBi: D4 burada (.*) dB önde", line[len(f"  - {name}") :]
            ).groups()
            close[names[name]] = read_numbers(targets)
            v = [
                -x
                for g in close[names[name]]
                for x in values(names[name], g, "qpsk, best", "lead_db", "data_0")
            ]
            assert read_numbers(lead) == pytest.approx([min(v), max(v)], abs=0.0051)
    want = {}
    for p in data["points"]:
        v = [-x for x in values(p["case"], p["target_db"], "qpsk, best", "lead_db", "data_0")]
        if min(v) > 0 and 0.5 <= max(v) < 0.5 + data["d4_symbol_scatter_db"]:
            want.setdefault(p["case"], []).append(round(p["target_db"], 2))
    assert close == want and len(want) == 2
    # shares of the D4 waveform by alphabet
    want = []
    for symbols in ("gaussian", "qpsk"):
        v = [
            e["numbers"]["share_data"]
            for p in data["points"]
            for e in p["d4"]
            if e["symbols"] == symbols
        ]
        want += [min(v), max(v)]
    said = re.search(
        r"payı Gauss simgeleriyle (\S+ ile \S+), QPSK simgeleriyle (\S+ ile \S+)\.", text
    )
    assert read_numbers(" ".join(said.groups())) == pytest.approx(want, abs=0.0051)
    # pairs that the detection report would not rank
    assert any("QPSK çiftlerinin bir kısmını sıralamazdı" in x for x in lines)
    off = {}
    for p in data["points"]:
        for x in p["pairs"]:
            for gain in ("0", "10"):
                if x["pair"] == "qpsk, best" and not x["ranked"][f"data_{gain}"]:
                    at = off.setdefault(gain, {}).setdefault(notes.tr_case(p["case"]), set())
                    at.add(round(p["target_db"], 2))
    found = {}
    for line in lines:
        if said := re.match(r"    - Sıralanmazdı, (\d+) dBi: (.*)\.$", line):
            for part in said[2].split(" / "):
                (name,) = [n for n in names if part.startswith(n)]
                at = set(named_targets_tr(data, names[name], part[len(name) :]))
                found.setdefault(said[1], {})[name] = at
    assert found == off and off["0"] != off["10"]
    (decided,) = [x for x in lines if x.startswith("  - Karar (DEC-51)")]
    assert "`docs/c3/QUESTIONS.md`" in decided and "QPSK" in decided
    assert not any("Açık soru" in x for x in lines)
    (line,) = [x for x in lines if "karşılaştırılmayan hedefler" in x]
    out = read_numbers(line.partition("karşılaştırılmayan hedefler")[2])
    assert out == [round(x["target_db"], 2) for x in data["left_out"]]
    (line,) = [x for x in lines if "sonuca ilk bakıştan sonra genişletildi" in x]
    old, new = re.search(r"D3 − D4 (.* ile .*) dB yerine (.* ile .*) dB\. Başka", line).groups()
    for said, kind in ((old, "qpsk, calibrated again"), (new, "qpsk, best")):
        v = values(paper.KU[0], 7.44, kind, "lead_db", "data_0")
        assert read_numbers(said) == pytest.approx([min(v), max(v)], abs=0.0051)


def test_the_notes_without_the_check_keep_the_condition(now, tmp_path):
    folder = now.root / "detection"
    if not (folder / "DETECTION.md").exists():
        pytest.skip("no stored detection report")
    r = elsewhere(now, tmp_path)
    (tmp_path / "detection").mkdir()
    for name in ("DETECTION.md", "detection.json"):
        (tmp_path / "detection" / name).write_text((folder / name).read_text())
    text = "\n".join(notes.detection_notes(r))
    assert "Gauss dağılımlı kullanıcı simgeleri için geçerlidir (DEC-48, DEC-53)" in text
    assert "QPSK simgeleriyle yapılan kontrolün sonuç dosyası burada yok" in text
    assert "`docs/c3/QUESTIONS.md`" in text and "(QPSK " not in text
    assert notes._alphabet_illumination(r) == []


def test_the_notes_say_how_the_illumination_moves_with_the_alphabet(now, alphabet):
    data, values = alphabet
    lines = notes._alphabet_illumination(now)
    head, *points = lines
    assert head.startswith(
        "- Bu fark kullanıcı simgelerinin dağılımına da duyarlı (DEC-48, DEC-53)"
    )
    assert points and all(re.match(r" {2,4}- ", x) for x in points)
    line = "\n".join(lines)
    want = changes(data, values, "qpsk, best") + changes(data, values, "qpsk")
    said = re.search(
        r"D4 − D3 (\S+ ile \S+) dB değişiyor\. .* kullanılırsa değişim (\S+ ile \S+) dB\.", line
    )
    assert read_numbers(" ".join(said.groups())) == pytest.approx(want, abs=0.0051)
    # both ranges hold pairs off the target; the range without them stands beside
    said = re.search(r"alınırsa değişim (\S+ ile \S+) dB\.", line)
    want = changes(data, values, "qpsk, best ranked")
    assert read_numbers(said[1]) == pytest.approx(want, abs=0.0051)
    # each case has its full name once, with its count of targets, and a short one after that
    names = {"S bandı ana durumu": paper.MAIN, "Ku bandı ana durumu": paper.KU[0]}
    assert set(names.values()) == {p["case"] for p in data["points"]}
    for name, case in names.items():
        assert line.count(notes.tr_case(case)) == 1
        said = re.search(re.escape(f"{name} ({notes.tr_case(case)}) ") + r"(\d+) hedefte", line)
        assert int(said[1]) == sum(p["case"] == case for p in data["points"])
    words = {"Saklanan D3: ": "qpsk", "En çok aydınlatan seçenek: ": "qpsk, best"}
    for phrase, kind in words.items():
        found = {}
        for part in line.partition(phrase)[2].partition(".\n")[0].split(" / "):
            (name,) = [n for n in names if part.startswith(n)]
            found[names[name]] = named_targets_tr(data, names[name], part[len(name) :])
        want = {}
        for p in data["points"]:
            if not all(x["ranked"]["gs_matched_db"] for x in p["pairs"] if x["pair"] == kind):
                want.setdefault(p["case"], []).append(round(p["target_db"], 2))
        assert found == want and want
    # the range of D4 - D3 itself, in each case, and the targets that are not compared
    for name, case in names.items():
        said = re.search(name + r", D4 − D3: Gauss (.*?) dB, QPSK (.*?) dB", line).groups()
        for text, kind in zip(said, ("gaussian", "qpsk, best"), strict=True):
            v = [
                x
                for p in data["points"]
                if p["case"] == case
                for x in values(case, p["target_db"], kind)
            ]
            assert read_numbers(text) == pytest.approx([min(v), max(v)], abs=0.0051)
    assert "11 hedefte (−14,79 ile 6,61 dB arasında)" in line
    left = line.partition("Saklanan cephede D3 olmayan hedefler dışarıda kaldı: ")[2]
    out = read_numbers(left.partition("\n")[0])
    assert out == [round(x["target_db"], 2) for x in data["left_out"]]
    every = notes._envelope_notes(
        now, paper.drive_limit_values(), now.cases(paper.LIMITED, "D4 - D3, shaped")
    )
    at = every.index(head)
    assert every[at : at + len(lines)] == lines
