"""Tests for scripts/check_lit_quotes.py: matching tiers and guards against false matches."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_lit_quotes.py"
_spec = importlib.util.spec_from_file_location("check_lit_quotes", SCRIPT)
clq = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = clq
_spec.loader.exec_module(clq)

RING, DEGREE, BULLET = chr(0x2218), chr(0x00B0), chr(0xF0B1)
LQ, RQ, EN_DASH = chr(0x201C), chr(0x201D), chr(0x2013)


def pages_of(tmp_path: Path, *texts: str) -> list:
    body = "".join(f"\n\n===== PAGE {i} =====\n{t}" for i, t in enumerate(texts, start=1))
    (tmp_path / "paper.txt").write_text(body, encoding="utf-8")
    return clq.load_pages(tmp_path)


def test_exact_after_quote_and_dash_normalisation(tmp_path):
    pages = pages_of(tmp_path, f"The {LQ}reference{RQ} value is 0.5{EN_DASH}3.8% of the largest.")
    hit = clq.check_quote('the "reference" value is 0.5-3.8% of the largest', pages)
    assert hit.tier == "birebir"
    assert hit.places == ["paper.txt s.1"]


def test_line_break_hyphen_and_subscripts_need_compaction(tmp_path):
    pages = pages_of(
        tmp_path, "the gain components are nui- sance parameters with p i,k and v i,k known"
    )
    hit = clq.check_quote("are nuisance parameters with p_i,k and v_{i,k} known", pages)
    assert hit.tier == "sıkıştırma"


def test_degree_glyph_and_symbol_font_bullet(tmp_path):
    text = (
        f"deviation baselined at 1.5 m at 5{RING} elevation. Te_NTN: {BULLET} is specified in table"
    )
    pages = pages_of(tmp_path, text)
    assert clq.check_quote(f"baselined at 1.5 m at 5{DEGREE} elevation", pages).tier == "birebir"
    assert clq.check_quote("Te_NTN: - is specified in table", pages).tier == "sıkıştırma"


def test_split_accents_and_moved_hats_need_compaction(tmp_path):
    # PDF text: an acute accent as a spacing glyph inside "Cramer", a modifier circumflex before
    # theta instead of a combining one after it, and a line-break hyphen.
    acute, hat, combining_hat = chr(0x00B4), chr(0x02C6), chr(0x0302)
    text = f"limits using Cram{acute}er-Rao bounds; we exclude it from {hat}\u03b8 to en- sure that"
    pages = pages_of(tmp_path, text)
    hit = clq.check_quote(
        f"using Cram\u00e9r-Rao bounds; we exclude it from \u03b8{combining_hat} to ensure", pages
    )
    assert hit.tier == "sıkıştırma"


def test_table_inserted_mid_sentence_is_interrupted_and_shown(tmp_path):
    text = (
        "We adopt the orthogonal TABLE II SIMULATION PARAMETERS Parameter Value Center "
        "frequency 12.7 GHz frequency-division multiplexing (OFDM) signal model in [28], "
        "and Table II is used."
    )
    hit = clq.check_quote(
        "We adopt the orthogonal frequency-division multiplexing (OFDM) signal model in [28]",
        pages_of(tmp_path, text),
    )
    assert hit.tier == "kesintili"
    assert len(hit.gaps) == 1
    assert hit.gaps[0].startswith("tableiisimulationparameters")


def test_one_wrong_character_is_not_taken_for_an_insertion(tmp_path):
    # After the wrong character the tail "yelevation" also occurs a little later, inside
    # "many elevation"; a short tail must not be stitched on there as a second piece.
    text = (
        "baselined at 1.5 m (position) and 0.1 m/s at 5x elevation. "
        "With many elevation angles the bias grows."
    )
    quote = "baselined at 1.5 m (position) and 0.1 m/s at 5y elevation"
    hit = clq.check_quote(quote, pages_of(tmp_path, text))
    assert hit.tier == "yakın"
    assert hit.score == pytest.approx(1 - 1 / len(quote), abs=1e-9)


def test_undisclosed_omission_is_not_a_near_match(tmp_path):
    # Every character of the quote occurs in order, but the source has words the quote dropped
    # without an ellipsis; the pieces are too short for the interrupted tier.
    pages = pages_of(tmp_path, "The orbit error largely and mostly cancels in timing.")
    hit = clq.check_quote("orbit error cancels in timing", pages)
    assert hit.tier == "yok"
    assert hit.score < 0.7


def test_absent_quote_is_reported_missing(tmp_path):
    pages = pages_of(tmp_path, "A short page about orbit determination and clocks.")
    hit = clq.check_quote("the terminal transmits without any timing advance at all", pages)
    assert hit.tier == "yok"


def test_ellipsis_fragments_are_each_found_and_page_is_not_shifted(tmp_path):
    pages = pages_of(
        tmp_path,
        "First page text that does not hold the quote at all.",
        "Second page: the error is bounded by the window length, and the bound is tight.",
    )
    hit = clq.check_quote("the error is bounded by the window length ... the bound is tight", pages)
    assert hit.tier == "birebir"
    assert hit.places == ["paper.txt s.2"]


def test_quote_across_a_page_break(tmp_path):
    pages = pages_of(tmp_path, "The residual timing error is set by", "the clock bias estimate.")
    hit = clq.check_quote("timing error is set by the clock bias estimate", pages)
    assert hit.tier == "birebir"
    assert hit.places == ["paper.txt s.1"]


def test_command_line_report_and_exit_code(tmp_path, monkeypatch):
    texts = tmp_path / "texts"
    (texts / "src").mkdir(parents=True)
    (texts / "src" / "paper.txt").write_text("\n\n===== PAGE 1 =====\nOrbit error cancels.")
    records = tmp_path / "records.json"
    claims = [
        {"id": "C1", "quote": "Orbit error cancels.", "location": "p. 1"},
        {"id": "C2", "quote": "Nothing like this is written there.", "location": "p. 9"},
    ]
    rec = {"kaynaklar": [{"anahtar": "src", "okuyucu": {"claims": claims}}]}
    records.write_text(json.dumps(rec), encoding="utf-8")
    out = tmp_path / "report.md"
    argv = ["x", "--texts", str(texts), "--records", str(records), "--out", str(out)]
    monkeypatch.setattr(sys, "argv", argv)
    assert clq.main() == 1
    report = out.read_text(encoding="utf-8")
    assert "**Toplam:** 2 alıntı; 1 birebir, 0 sıkıştırma, 0 kesintili, 0 yakın, 1 yok." in report
    assert "| src | C2 |" in report


TWO_PAGES = (
    "First page text that does not hold the quote at all.",
    "Second page: the error is bounded by the window length, and the bound is tight.",
)
FOUND = "the error is bounded by the window length"


def test_every_ellipsis_fragment_must_be_found(tmp_path):
    pages = pages_of(tmp_path, *TWO_PAGES)
    assert clq.check_quote(f"{FOUND} ... and it never exceeds fifty metres", pages).tier == "yok"
    # A fragment too short to stand alone is still checked, not dropped.
    assert clq.check_quote(f"{FOUND} ... by 50 m", pages).tier == "yok"
    assert clq.check_quote(f"{FOUND} ... is tight", pages).tier == "birebir"


def test_the_weakest_fragment_sets_the_tier(tmp_path):
    text = "the bias is a nui- sance parameter here, and the bound is tight in every case"
    pages = pages_of(tmp_path, text)
    exact, packed = "the bound is tight in every case", "the bias is a nuisance parameter"
    assert clq.check_quote(exact, pages).tier == "birebir"
    assert clq.check_quote(packed, pages).tier == "sıkıştırma"
    # Whichever fragment comes last; the order of the fragments is not checked.
    assert clq.check_quote(f"{packed} ... {exact}", pages).tier == "sıkıştırma"
    assert clq.check_quote(f"{exact} ... {packed}", pages).tier == "sıkıştırma"


def test_a_quote_without_a_long_fragment_is_missing(tmp_path):
    pages = pages_of(tmp_path, *TWO_PAGES)
    assert len("is tight") < clq.MIN_FRAGMENT
    hit = clq.check_quote("is tight", pages)
    assert (hit.tier, hit.window) == ("yok", "alıntı çok kısa")
    assert clq.check_quote("is tight ... the bound", pages).tier == "yok"
    assert clq.check_quote("the bound is tight", pages).tier == "birebir"


def test_fragments_and_page_breaks_do_not_join_two_files(tmp_path):
    (tmp_path / "a.txt").write_text("===== PAGE 1 =====\nthe error is bounded by the window length")
    (tmp_path / "b.txt").write_text("===== PAGE 1 =====\nand the bound is tight in every case")
    pages = clq.load_pages(tmp_path)
    assert clq.check_quote(FOUND, pages).tier == "birebir"
    hit = clq.check_quote(f"{FOUND} ... the bound is tight in every case", pages)
    assert (hit.tier, hit.window) == ("yok", "parçalar aynı dosyada değil")
    # The last page of one file is not joined to the first page of the next file.
    assert clq.check_quote("by the window length and the bound is tight", pages).tier == "yok"


PIECES = (
    "We adopt the orthogonal frequency-division",
    "multiplexing signal model of the reference",
    "and take the parameters of the second table",
    "for every satellite of the constellation",
)
INSERT = " TABLE II SIMULATION PARAMETERS Center frequency 12.7 GHz "


def test_interrupted_tier_allows_two_insertions_and_no_more(tmp_path):
    quote = " ".join(PIECES)
    two = PIECES[0] + INSERT + PIECES[1] + INSERT + PIECES[2] + " " + PIECES[3]
    three = INSERT.join(PIECES)
    hit = clq.check_quote(quote, pages_of(tmp_path, two))
    assert (hit.tier, len(hit.gaps)) == ("kesintili", clq.MAX_BREAKS)
    assert clq.check_quote(quote, pages_of(tmp_path, three)).tier not in (
        "birebir",
        "sıkıştırma",
        "kesintili",
    )


def test_interrupted_tier_limits_the_length_of_an_insertion(tmp_path):
    quote = f"{PIECES[0]} {PIECES[1]}"
    row = "Parameter Value 12.7 GHz "
    short = row * (clq.MAX_GAP // len(clq.compact(row)) - 2)
    long = row * (clq.MAX_GAP // len(clq.compact(row)) + 2)
    assert len(clq.compact(short)) < clq.MAX_GAP < len(clq.compact(long))
    assert clq.check_quote(quote, pages_of(tmp_path, PIECES[0] + short + PIECES[1])).tier == (
        "kesintili"
    )
    assert clq.check_quote(quote, pages_of(tmp_path, PIECES[0] + long + PIECES[1])).tier == "yok"


def test_interrupted_tier_needs_pieces_of_the_minimum_length(tmp_path):
    # The second piece has 17 packed characters, fewer than MIN_PIECE.
    tail = "of every single pass"
    assert len(clq.compact(tail)) < clq.MIN_PIECE
    hit = clq.check_quote(f"{PIECES[0]} {tail}", pages_of(tmp_path, PIECES[0] + INSERT + tail))
    assert hit.tier != "kesintili"


def test_a_changed_digit_is_a_near_match_at_most(tmp_path):
    text = "the residual timing error stays below 0.35 microseconds for all passes"
    pages = pages_of(tmp_path, text)
    hit = clq.check_quote(text.replace("0.35", "0.85"), pages)
    assert hit.tier == "yakın"
    assert hit.score == pytest.approx(1 - 1 / len(text), abs=1e-9)


def test_near_tier_needs_ninety_percent_of_the_characters(tmp_path):
    text = "the residual timing error stays below the stated bound"
    pages = pages_of(tmp_path, text)

    def damaged(count):  # replace ``count`` separate letters outside the word "residual"
        chars = list(text)
        for i in range(count):
            chars[14 + 7 * i] = "#"
        return "".join(chars)

    below, above = damaged(6), damaged(5)
    assert (len(text) - 6) / len(text) < clq.NEAR <= (len(text) - 5) / len(text)
    hit = clq.check_quote(above, pages)
    assert (hit.tier, hit.score) == ("yakın", pytest.approx((len(text) - 5) / len(text)))
    hit = clq.check_quote(below, pages)
    assert (hit.tier, hit.score) == ("yok", pytest.approx((len(text) - 6) / len(text)))


def test_a_source_without_text_is_missing_and_fails_the_run(tmp_path, monkeypatch):
    (tmp_path / "texts").mkdir()
    records = tmp_path / "records.json"
    claims = [{"id": "C1", "quote": "Orbit error cancels in the timing.", "location": "p. 1"}]
    rec = {"kaynaklar": [{"anahtar": "nosuch", "okuyucu": {"claims": claims}}]}
    records.write_text(json.dumps(rec), encoding="utf-8")
    out = tmp_path / "report.md"
    argv = ["x", "--texts", str(tmp_path / "texts"), "--records", str(records), "--out", str(out)]
    monkeypatch.setattr(sys, "argv", argv)
    assert clq.main() == 1
    report = out.read_text(encoding="utf-8")
    assert "**Toplam:** 1 alıntı; 0 birebir, 0 sıkıştırma, 0 kesintili, 0 yakın, 1 yok." in report
    assert "metin yok" in report
