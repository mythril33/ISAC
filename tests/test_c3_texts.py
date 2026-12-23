"""Generated texts of the C3 paper and notes: which sentences the stored numbers permit."""

import copy
import dataclasses
import importlib.util
import json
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
            rec["shaped"]["evm_max"] = 1.03 * rule if i == 0 else 0.5 * rule
            if block:
                rec["evm"] = {"rule": rule, "binding": i == 0 and base != "D4"}
                rec["evm"]["calibration_measured"] = 0.98 * rule if i == 0 else 0.5 * rule
            if base == "D3":
                rec["taken"] = "D2" if i == 0 else "D3"
            if base == "D4":
                rec["amplitude_factor"] = 0.9 if i == 0 else 1.0
                rec["amplitude_resolution"] = 0.025 if i == 0 else None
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


PARTS = (paper.abstract, paper.discussion, paper.conclusion)
SOLE_CAUSE = (  # the sentences that name the permitted power as the reason
    "What decides the result is the output power",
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
        gap |= {"low": ratio[0], "middle": ratio[0] + paper.POWER_TOL_DB + shift}
        r.power(paper.MAIN)["shaped"]["ratio_db"] = [ratio[0], ratio[0]]
        assert paper.advantage(r)["follows"] is follows


@pytest.mark.parametrize("how", [{}, {"binding": 0, "stopped": [1.0]}])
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
        assert where in text or part is paper.abstract  # no counts in the abstract
    assert "practical question behind Q2" not in paper.discussion(r, lim)
    turkish = notes.notes(r, lim)
    assert "belirleyici olan" not in turkish and turkish.count("net bir etkisi görünmüyor") == 2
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
        r.front[paper.MAIN]["points"][0]["designs"]["D4"]["amplitude_factor"] = 0.8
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


# ----------------------------------------------------------------------- reservations on the bounds


def test_every_quoted_distance_to_the_bound_says_that_it_does_not_know_the_rule(stored):
    r, lim = copy.deepcopy(stored)
    note = "so the distance to it contains the cost of the rule"
    assert not any("does not know" in part(r, lim) for part in PARTS)
    assert "EVM kuralını bilmez" not in notes.notes(r, lim)
    # the abstract and the discussion quote all limited cases, the conclusion the main case alone
    bind(r, ["s8_nadir_p3_k4"])
    assert note in paper.abstract(r, lim) and note in paper.discussion(r, lim)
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
    assert "0,24 dB yukarıdadır" in "\n".join(notes.calibration_notes(r, [paper.MAIN]))
    assert "dB (0,9)" in "\n".join(notes.calibration_notes(r, [paper.MAIN]))
    assert paper.advantage(r)["lowered"] == 1  # the points under a DC cap are not part of it
    assert "below the amplitude its drive cap allows at 1 point" in paper.conclusion(r, lim)


def test_a_lowered_amplitude_alone_forbids_the_simple_reason(stored):
    r, lim = copy.deepcopy(stored)
    r.front[paper.MAIN]["points"][0]["designs"]["D4"]["amplitude_factor"] = 0.8
    assert not paper.advantage(r)["follows"]
    text = paper.calibration_text(r, [paper.MAIN])
    assert "dB (0.8)" in text and "next larger amplitude" not in text  # step not stored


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
    del summary["search_health"], summary["checks"]["d3_by_group"]
    (tmp_path / "summary.json").write_text(json.dumps(summary))
    assert script.main(args) == 1
    message = capsys.readouterr().err
    assert "earlier version of scripts/c3_report.py" in message and "d3_by_group" in message
    # a run without the main case
    summary = copy.deepcopy(stored[0].summary)
    del summary["gaps"][paper.MAIN]
    (tmp_path / "summary.json").write_text(json.dumps(summary))
    assert script.main(args) == 1 and "no main case" in capsys.readouterr().err
    assert not out.exists()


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
    ):
        assert words in text
    assert "mutation" not in text and "{{" not in text
    # the block lengths are those of the records
    r.front[paper.MAIN]["run"] = {"linear_shaped_symbols": 333, "calibration_symbols": 4444}
    assert "shorter block of 333 symbols" in section() and "long block of 4444 symbols" in section()
    limits = paper.section_file("sections_limits.md", paper.model_numbers(lim, r))
    assert "resolved to 0.22 to 0.27 dB of output power" in " ".join(limits.split())
