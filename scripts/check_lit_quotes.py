"""Check that every quote in the literature reading records appears in its source text.

The reading records (docs/literatur/okuma_kayitlari.json) hold, for each source, claims with a
verbatim quote and a location. This script looks each quote up in text files extracted from the
source itself and writes a Turkish report.

Usage:
    uv run python scripts/check_lit_quotes.py --texts <dir> \
        [--records docs/literatur/okuma_kayitlari.json] [--out docs/literatur/alinti_denetimi.md]

<dir> holds one sub-directory per source key; every *.txt file below it is searched. The source
texts are not in the repository (copyright); each record says where its text came from. PDF text
is expected to carry page markers of the form "===== PAGE n =====".

A quote may contain "..." for omitted words; then every fragment must be found, however short,
and the fragments that are found exactly must share one text file. The order of the fragments is
not checked. A quote needs at least one fragment of MIN_FRAGMENT characters; shorter quotes are
reported as missing, because a few characters can be found anywhere. Tiers, from strongest to
weakest:
    birebir     exact match after Unicode, quote-mark, dash and whitespace normalisation
    sıkıştırma  exact match once spaces, hyphens, sub/superscript marks (_ ^ { }) and accents are
                removed; PDF extraction splits accented letters ("cram ´er") and moves hats
                and tildes before the letter they belong to
    kesintili   as sıkıştırma, but the source has up to two insertions inside the quote, typically
                a table or a figure caption that the PDF extraction placed mid-sentence; the
                inserted text is printed in the report so that a reader can judge it
    yakın       at least 90 % of the fragment's characters match in order (extraction noise)
    yok         none of the above
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE_MARK = re.compile(r"=+\s*PAGE\s+(\d+)\s*=+")
ELL = chr(0x2026)
ELLIPSIS = re.compile(rf"\s*(?:\[\s*(?:\.\.\.|{ELL})\s*\]|\.\.\.|{ELL})\s*")
# Typographic quotes, dashes and minus, invisible characters and unusual spaces; then glyphs that
# PDF fonts use in place of a symbol: the increment sign for the Greek capital delta and the ring
# operator for the degree sign.
TRANSLATE: dict[int, str] = {
    **dict.fromkeys([0x2018, 0x2019, 0x201A, 0x201B, 0x2032], "'"),
    **dict.fromkeys([0x201C, 0x201D, 0x201E, 0x2033], '"'),
    **dict.fromkeys([0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2212], "-"),
    **dict.fromkeys([0x00AD, 0x200B, 0x200C, 0x200D, 0xFEFF], ""),
    **dict.fromkeys([0x00A0, 0x2002, 0x2003, 0x2009, 0x202F], " "),
    0x2206: chr(0x0394),
    0x2218: chr(0x00B0),
}
# Private-use code points: symbol-font glyphs (bullets, arrows) that have no meaning as text.
PRIVATE_USE = re.compile(f"[{chr(0xE000)}-{chr(0xF8FF)}]")
# Spacing accents that NFKC keeps as letters: modifier circumflex, caron, macron, acute, grave.
ACCENT_LETTERS = re.compile(f"[{chr(0x02C6)}{chr(0x02C7)}{chr(0x02C9)}{chr(0x02CA)}{chr(0x02CB)}]")
TIERS = ["birebir", "sıkıştırma", "kesintili", "yakın", "yok"]
EXACT_TIERS = ("birebir", "sıkıştırma")
NEAR = 0.90
MIN_FRAGMENT = 12
SEED = 15
MIN_PIECE = 20
MAX_GAP = 3000
MAX_BREAKS = 2


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).translate(TRANSLATE)
    text = PRIVATE_USE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def compact(text: str) -> str:
    """Drop spaces, hyphens, sub/superscript marks and accents, which PDF extraction moves."""
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[\s\-_^{}]", "", ACCENT_LETTERS.sub("", text))


@dataclass
class Page:
    file: str
    number: str
    text: str
    packed: str

    @property
    def place(self) -> str:
        return self.file if self.number == "-" else f"{self.file} s.{self.number}"


@dataclass
class Hit:
    tier: str
    score: float
    places: list[str] = field(default_factory=list)
    gaps: list[str] = field(default_factory=list)
    window: str = ""
    files: list[str] = field(default_factory=list)


def load_pages(folder: Path) -> list[Page]:
    pages: list[Page] = []
    for path in sorted(folder.rglob("*.txt")):
        raw = path.read_text(encoding="utf-8", errors="replace")
        parts = PAGE_MARK.split(raw)
        chunks = [("-", parts[0])] + list(zip(parts[1::2], parts[2::2], strict=True))
        for number, body in chunks:
            text = normalise(body)
            if text:
                rel = str(path.relative_to(folder))
                pages.append(Page(rel, number, text, compact(text)))
    return pages


def pairs(pages: list[Page]) -> Iterator[tuple[Page, Page | None]]:
    """Each page with the next page of the same file, for quotes that run across a page break."""
    for i, page in enumerate(pages):
        nxt = pages[i + 1] if i + 1 < len(pages) and pages[i + 1].file == page.file else None
        yield page, nxt


def first_per_file(found: list[Page]) -> list[Page]:
    seen: dict[str, Page] = {}
    for page in found:
        seen.setdefault(page.file, page)
    return list(seen.values())


def locate(needle: str, pages: list[Page], packed: bool) -> list[Page]:
    def body(p: Page) -> str:
        return p.packed if packed else p.text

    found = [p for p in pages if needle in body(p)]
    if not found:
        sep = "" if packed else " "
        found = [p for p, n in pairs(pages) if n is not None and needle in body(p) + sep + body(n)]
    return first_per_file(found)


def common_prefix(a: str, t: str, pos: int) -> int:
    n = 0
    while n < len(a) and pos + n < len(t) and a[n] == t[pos + n]:
        n += 1
    return n


def pieces(f: str, t: str, pos: int, breaks: int) -> list[str] | None:
    """Match f at t[pos:] as consecutive pieces; return the inserted texts, or None.

    Every piece must be at least MIN_PIECE characters long, so that a short tail cannot be matched
    somewhere else in the text: a one-character glyph difference must not pass as an insertion.
    """
    n = common_prefix(f, t, pos)
    if n == len(f):
        return []
    rest = f[n:]
    if breaks == 0 or n < MIN_PIECE or len(rest) < MIN_PIECE:
        return None
    lo, seed = pos + n, rest[:SEED]
    j = t.find(seed, lo, lo + MAX_GAP + len(seed))
    while j != -1:
        gaps = pieces(rest, t, j, breaks - 1)
        if gaps is not None:
            return [t[lo:j], *gaps]
        j = t.find(seed, j + 1, lo + MAX_GAP + len(seed))
    return None


def interrupted(f: str, pages: list[Page]) -> Hit | None:
    if len(f) < 2 * SEED:
        return None
    for page, nxt in pairs(pages):
        t = page.packed + (nxt.packed if nxt is not None else "")
        start = t.find(f[:SEED])
        while start != -1:
            gaps = pieces(f, t, start, MAX_BREAKS)
            if gaps is not None:
                where = nxt if nxt is not None and start >= len(page.packed) else page
                return Hit("kesintili", 1.0, [where.place], gaps, files=[where.file])
            start = t.find(f[:SEED], start + 1)
    return None


def fuzzy(fragment: str, pages: list[Page]) -> Hit:
    """Best in-order character match around the fragment's rarest words.

    The score divides the matched characters by the longer of the fragment and the matched source
    span, so that text present in the source but missing from the quote (an undisclosed omission)
    lowers the score as much as text missing from the source does.
    """
    words = sorted(set(re.findall(r"[a-z0-9]{5,}", fragment)), key=len, reverse=True)[:4]
    best = Hit("yok", 0.0)
    for page in pages:
        for word in words:
            for hits, m in enumerate(re.finditer(re.escape(word), page.text)):
                if hits >= 50:
                    break
                lo = max(0, m.start() - len(fragment))
                window = page.text[lo : m.end() + len(fragment)]
                matcher = difflib.SequenceMatcher(None, fragment, window, autojunk=False)
                blocks = [b for b in matcher.get_matching_blocks() if b.size]
                if not blocks:
                    continue
                span = window[blocks[0].b : blocks[-1].b + blocks[-1].size]
                score = sum(b.size for b in blocks) / max(len(fragment), len(span))
                if score > best.score:
                    best = Hit("yok", score, [page.place], window=span, files=[page.file])
    if best.score >= NEAR:
        best.tier = "yakın"
    return best


def find(fragment: str, pages: list[Page]) -> Hit:
    for tier, packed in (("birebir", False), ("sıkıştırma", True)):
        found = locate(compact(fragment) if packed else fragment, pages, packed=packed)
        if found:
            return Hit(tier, 1.0, [p.place for p in found], files=[p.file for p in found])
    return interrupted(compact(fragment), pages) or fuzzy(fragment, pages)


def check_quote(quote: str, pages: list[Page]) -> Hit:
    fragments = [f for f in (normalise(x) for x in ELLIPSIS.split(quote)) if f]
    if not any(len(f) >= MIN_FRAGMENT for f in fragments):
        return Hit("yok", 0.0, window="alıntı çok kısa")
    total = Hit("birebir", 1.0)
    shared: set[str] | None = None
    for fragment in fragments:
        hit = find(fragment, pages)
        if TIERS.index(hit.tier) > TIERS.index(total.tier):
            total.tier = hit.tier
        total.score = min(total.score, hit.score)
        total.places += [p for p in hit.places if p not in total.places]
        total.gaps += hit.gaps
        total.window = " … ".join(x for x in (total.window, hit.window) if x)
        if hit.tier in EXACT_TIERS:  # for these, hit.files lists every file that has the fragment
            shared = set(hit.files) if shared is None else shared & set(hit.files)
    if total.tier != "yok" and shared is not None and not shared:
        total.tier, total.window = "yok", "parçalar aynı dosyada değil"
    return total


def cell(text: str, limit: int = 90) -> str:
    text = text.replace("|", "/").replace("\n", " ")
    return text if len(text) <= limit else text[: limit - 1] + "…"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--texts", required=True, type=Path)
    parser.add_argument(
        "--records", type=Path, default=ROOT / "docs/literatur/okuma_kayitlari.json"
    )
    parser.add_argument("--out", type=Path, default=ROOT / "docs/literatur/alinti_denetimi.md")
    args = parser.parse_args()

    records = json.loads(args.records.read_text(encoding="utf-8"))["kaynaklar"]
    summary, detail, cut, near, missing = [], [], [], [], []
    totals = dict.fromkeys(TIERS, 0)
    for rec in records:
        reader = rec.get("okuyucu")
        if not reader:
            continue
        key = rec["anahtar"]
        folder = args.texts / key
        pages = load_pages(folder) if folder.is_dir() else []
        counts = dict.fromkeys(TIERS, 0)
        for claim in reader.get("claims", []):
            cid = claim["id"]
            hit = (
                check_quote(claim["quote"], pages) if pages else Hit("yok", 0.0, window="metin yok")
            )
            counts[hit.tier] += 1
            totals[hit.tier] += 1
            where = "; ".join(hit.places)
            detail.append(
                f"| {key} | {cid} | {hit.tier} | {hit.score:.2f} | {cell(where, 70)} | "
                f"{cell(claim['location'], 70)} |"
            )
            if hit.tier == "kesintili":
                inserted = " ‖ ".join(cell(g, 110) for g in hit.gaps)
                cut.append(f"| {key} | {cid} | {cell(where, 50)} | {inserted} |")
            elif hit.tier in ("yakın", "yok"):
                row = (
                    f"| {key} | {cid} | {hit.score:.2f} | {cell(claim['quote'], 160)} | "
                    f"{cell(hit.window, 160)} |"
                )
                (near if hit.tier == "yakın" else missing).append(row)
        summary.append(
            f"| {key} | {len({p.file for p in pages})} | {sum(counts.values())} | "
            + " | ".join(str(counts[t]) for t in TIERS)
            + " |"
        )

    n_all = sum(totals.values())
    tally = ", ".join(f"{totals[t]} {t}" for t in TIERS)
    compare = [
        "| Kaynak | İddia | Skor | Alıntı | Kaynaktaki en yakın metin |",
        "|---|---|---|---|---|",
    ]
    lines = [
        "# Alıntı denetimi",
        "",
        "Bu dosya `scripts/check_lit_quotes.py` tarafından üretilir; elle düzenlenmez.",
        "",
        "Okuma kayıtlarındaki (`docs/literatur/okuma_kayitlari.json`) her iddianın alıntısı, kaynağın",
        "kendisinden çıkarılmış metinde aranır. Kaynak metinleri telif nedeniyle depoda değildir.",
        "Bu denetim yalnızca alıntının metinde geçtiğini gösterir; iddianın alıntıyı doğru yorumladığını",
        "göstermez. Yorumun denetimi ayrı yapılır (`on_okuma_2026-12.md`).",
        "",
        "Eşleşme düzeyleri:",
        "",
        "- **birebir:** Unicode, tırnak, tire ve boşluk farkları giderildikten sonra aynen bulundu.",
        "- **sıkıştırma:** boşluklar, tireler ve alt/üst simge işaretleri (`_ ^ { }`) atılınca aynen",
        "  bulundu. Satır sonu bölmeleri ve matematik yazımı farkları buraya düşer.",
        "- **kesintili:** sıkıştırılmış metinde parçalar halinde, sırayla bulundu; arada en çok iki",
        f"  ekleme var ve her parça en az {MIN_PIECE} karakter. Bu genellikle PDF'ten metin çıkarılırken",
        "  cümlenin ortasına bir tablo ya da şekil yazısının girmesidir. Araya giren metin aşağıda",
        "  gösterilir.",
        f"- **yakın:** karakterlerin en az %{NEAR * 100:.0f}'ı sırayla eşleşti (metin çıkarma gürültüsü).",
        "  Alıntı ile kaynaktaki metin aşağıda yan yana verilir.",
        "- **yok:** bulunamadı.",
        "",
        "Üç noktayla bölünmüş bir alıntının her parçası ayrı aranır ve hepsi bulunmalıdır; düzey en zayıf",
        "parçanınkidir. Aynen bulunan parçalar aynı metin dosyasında olmalıdır. Parçaların sırası",
        f'denetlenmez. Hiçbir parçası {MIN_FRAGMENT} karakteri bulmayan alıntı "yok" sayılır.',
        "",
        f"**Toplam:** {n_all} alıntı; {tally}.",
        "",
        "## Kaynak başına",
        "",
        "| Kaynak | Metin dosyası | Alıntı | " + " | ".join(TIERS) + " |",
        "|---|---|---|" + "---|" * len(TIERS),
        *summary,
        "",
        "## Bulunamayan alıntılar",
        "",
        *([*compare, *missing] if missing else ["Yok."]),
        "",
        "## Kesintili eşleşmeler: araya giren metin",
        "",
        "Araya giren metin sıkıştırılmış biçimdedir (boşluksuz); birden çok ekleme ‖ ile ayrılır.",
        "",
        *(
            ["| Kaynak | İddia | Bulunan yer | Araya giren metin |", "|---|---|---|---|", *cut]
            if cut
            else ["Yok."]
        ),
        "",
        "## Yakın eşleşmeler: alıntı ve kaynaktaki metin",
        "",
        *([*compare, *near] if near else ["Yok."]),
        "",
        "## Tüm alıntılar",
        "",
        "Skor, alıntının en zayıf parçasının eşleşme oranıdır. Bulunan yer, metin dosyası ve PDF sayfa",
        "dizinidir; basılı sayfa numarasıyla aynı olmayabilir. Alıntı birden çok dosyada (ör. bir",
        "standardın iki sürümünde) geçiyorsa her dosyadaki ilk yer yazılır. Kaydın verdiği konum",
        "karşılaştırma için yanına konmuştur.",
        "",
        "| Kaynak | İddia | Düzey | Skor | Bulunan yer | Kayıttaki konum |",
        "|---|---|---|---|---|---|",
        *detail,
        "",
    ]
    args.out.write_text("\n".join(lines), encoding="utf-8")
    print(f"{n_all} quotes: {tally}")
    print(f"report: {args.out}")
    return 1 if totals["yok"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
