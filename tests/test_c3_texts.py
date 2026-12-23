"""Generated texts of the C3 paper and notes: which sentences the stored numbers permit."""

import copy
import dataclasses
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

from satisac import scenarios

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "results" / "c3" / "data"
RULE = 0.175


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
            for key in ("evm", "calibration", "amplitude_factor", "reason"):
                rec.pop(key, None)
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
    shaping.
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
            rec["calibration"] = cal | {"seconds": 1.0}
            rec["shaped"]["evm_max"] = 1.03 * rule if i == 0 else 0.5 * rule
            if block:
                rec["evm"] = {"rule": rule, "binding": i == 0 and base != "D4"}
            if base == "D4":
                rec["amplitude_factor"] = 0.9 if i == 0 else 1.0
        if i == 1:
            p["designs"]["D2"] = {"feasible": False, "reason": rep.EVM_REASON}
        if i == last:
            p["designs"]["D4"] = {"feasible": False, "reason": paper.SINDR_REASON}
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
            assert claim not in text and f"departs from this ratio by up to {off}" in text
            assert "the ratio alone does not explain it" in text
            assert "error-vector magnitude" not in text
        turkish = notes.notes(other, lim)
        assert "belirleyici olan" not in turkish and "oran tek başına" in turkish
    # just inside and just outside the stated tolerance
    for shift, follows in ((-0.01, True), (0.01, False)):
        gap |= {"low": ratio[0], "middle": ratio[0] + paper.POWER_TOL_DB + shift}
        r.power(paper.MAIN)["shaped"]["ratio_db"] = [ratio[0], ratio[0]]
        assert paper.advantage(r)["follows"] is follows


@pytest.mark.parametrize("how", [{}, {"binding": 0, "stopped": [1.0]}])
def test_a_binding_rule_is_named_as_a_second_cause(stored, how):
    r, lim = copy.deepcopy(stored)
    bind(r, [paper.MAIN], **how)
    where = (
        "leaves no design at 1 target of D3, 1 target of D4"
        if how
        else "binds at 2 of 5 points of D3, 0 of 5"
    )
    for part, claim in zip(PARTS, SOLE_CAUSE, strict=True):
        text = part(r, lim)
        assert claim not in text and "is a second cause" in text
        assert where in text or part is paper.abstract  # no counts in the abstract
    assert "practical question behind Q2" not in paper.discussion(r, lim)
    turkish = notes.notes(r, lim)
    assert "belirleyici olan" not in turkish and turkish.count("ikinci bir nedendir") == 2
    r, lim = copy.deepcopy(stored)
    bind(r, [paper.MAIN], designs=("D2",))  # the rule binds for neither of the two compared
    for part, claim in zip(PARTS, SOLE_CAUSE, strict=True):
        assert claim in part(r, lim)


def test_a_rule_without_stored_counts_leaves_the_cause_open(stored):
    r, lim = copy.deepcopy(stored)
    bind(r, r.cases(paper.LIMITED, "D3 - D2"), binding=None)
    for part, claim in zip(PARTS, SOLE_CAUSE, strict=True):
        text = part(r, lim)
        assert claim not in text and "may be a second cause" in text
        assert "the distance to it may contain the cost of the rule" in text
    assert "ikinci bir neden olabilir" in notes.notes(r, lim)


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


def test_no_sentence_about_the_rule_starts_without_its_subject(stored):
    r, _ = copy.deepcopy(stored)
    one = {"found": 5, "binding": None, "stopped": [1.0]}
    r.summary["evm_rule"] = {paper.MAIN: {"D2": one, "D3": dict(one, stopped=[])}}
    text = paper.evm_text(r, [paper.MAIN], ("D2", "D3"))
    start = "The error-vector magnitude rule leaves no admissible design at 1 target of D2. "
    assert text.startswith(start)
    r.summary["evm_rule"][paper.MAIN]["D2"] = dict(one, binding=3)
    text = paper.evm_text(r, [paper.MAIN], ("D2", "D3"))
    assert "rule binds at 3 of 5 points of D2. It leaves no admissible" in text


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
    assert facts["over"] == sum("calibration" in rec for rec in third) > 0
    text = "\n".join(paper._scenario_text(r, lim))
    assert "compared at the same measured SINDR, to within the 0.1 dB window" in text
    assert f"except at {facts['over']} of the {facts['n']} points" in text
    assert "between +0.04 and +0.30 dB of its target" in text and "per point: 2 to 4" in text
    assert "aynı ölçülen SINDR değerinde, 0,1 dB'lik pencere" in notes.notes(r, lim)
    # the same for the Ku band in its own section, and nothing for results without a calibration
    assert "same measured SINDR" in "\n".join(paper._ku_text(r))
    assert paper.calibration_text(stored[0], paper.LIMITED) == ""
    assert notes.calibration_notes(stored[0], paper.LIMITED) == []


def test_lowered_amplitudes_of_d4_are_named(ruled):
    r, lim = ruled
    first = r.front[paper.MAIN]["points"][0]["gamma_db"]
    text = paper.calibration_text(r, [paper.MAIN])
    where = f": {first:.2f} dB (0.9)".replace("-", "−")
    assert paper.CASE_TEXT[paper.MAIN] + where in text and "DC load ≤ 0.6" + where in text
    assert "steps of the amplitude are about 0.9 dB" in text
    assert "dB (0,9)" in "\n".join(notes.calibration_notes(r, [paper.MAIN]))
    assert paper.advantage(r)["lowered"] == 1  # the points under a DC cap are not part of it
    assert "below the amplitude its drive cap allows at 1 point" in paper.conclusion(r, lim)


def test_a_lowered_amplitude_alone_forbids_the_simple_reason(stored):
    r, lim = copy.deepcopy(stored)
    r.front[paper.MAIN]["points"][0]["designs"]["D4"]["amplitude_factor"] = 0.8
    assert not paper.advantage(r)["follows"]
    assert "dB (0.8)" in paper.calibration_text(r, [paper.MAIN])


def test_a_target_missed_after_pulse_shaping_is_no_failed_search(stored):
    r, _ = copy.deepcopy(stored)
    group = "emission limit"
    before, point = r.search_counts(), r.front[paper.MAIN]["points"][0]
    point["designs"]["D2"] = {"feasible": False, "reason": "none"}
    entry = {"kind": "max-min", "case": paper.MAIN, "group": group, "design": "D2"}
    health = r.summary["search_health"]
    health["list"].append(entry | {"gamma_db": point["gamma_db"], "detail": ""})
    health["counts_by_group"][group]["max-min"] += 1
    n = r.missing_d2([paper.MAIN])
    assert n[1] >= 1 and r.search_counts()["max-min"] == before["max-min"] + 1
    point["designs"]["D2"]["reason"] = paper.SINDR_REASON
    assert r.missing_d2([paper.MAIN]) == (n[0] - 1, n[1] - 1) and r.search_counts() == before
    text = paper.calibration_text(r, [paper.MAIN])
    assert "No design reaches the SINDR target after pulse shaping at 1 target of D2." in text


def test_compliance_is_told_from_the_value_on_the_reported_block(ruled, stored):
    r, _ = ruled
    above = paper.evm_above(r, [paper.MAIN])
    assert set(above) == {"D2", "D3", "D4"}
    assert above["D3"]["largest"] == pytest.approx(1.03)
    capped = len(r.front[paper.MAIN]["spec"]["caps"])
    assert 1 <= above["D3"]["n"] <= 1 + capped < above["D3"]["points"]
    text = "\n".join(paper._clipping_text(r))
    assert "is judged on their calibration measurement; on the reported block" in text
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


def test_the_design_section_describes_the_calibration():
    text = " ".join((paper.HERE / "sections_designs.md").read_text().split())
    for words in (
        "smallest SINDR over the users must reach the target",
        "largest error-vector magnitude over the users must stay within the rule",
        "The search brackets each setting",
        "0.9 and then 0.8 times that amplitude",
        "compared at the same measured SINDR, to within the window of the calibration",
        "judged on the calibration measurement",
    ):
        assert words in text
    assert "at most three such designs" not in text
