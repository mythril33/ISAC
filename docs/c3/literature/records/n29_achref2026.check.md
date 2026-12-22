# n29_achref2026 - independent check

**Verdict: record sound; no statement contradicted by the text.** Read level full confirmed (whole p.txt plus all 5 PDF pages as images; Figs. 1, 3, 4 enlarged).

- Citation: arXiv API (v1 only, 2026-04-09) and OpenAlex W7152961680 agree; Crossref 404 reproduced (intermittent 429 otherwise). PDF sha256 matches.
- Quotes: 13 verbatim quotes of the paper checked, all present. String mismatches came only from ligatures, line breaks and subscript notation; those were confirmed on the page images.
- Equations (6)-(12), (14)-(18), (20)-(22), (24)-(25) read on the page images: as recorded.
- Own numerical integration of (7) and (11): the record's table is reproduced in every cell. (8) and (12) do not equal their integrals. Threshold estimate 39.4 dBm and 14.9 dB above P_sat also reproduced.
- Fig. 3: closest near the threshold, then apart again (about 1e-9 against 3e-11 at 150 dBm). The record is right that the figure contradicts the text's "both methods converge".
- Zero-hit words re-run, case-insensitive with spaces and hyphens removed: confirmed. Also zero: constant modulus, filter (other than the ligature forms "water-filling"/"filtered" in the PDF text), bandwidth.

## Overlap (own)
A partial; B none; C partial; D none; E none; F none; G none; H none.

## Missed (additions, not errors)
1. Sec. I-A, p. 1: prior work named by the paper that bears on C: [7] Mezghani, Damak, Nossek (ISWCS 2010), optimal input back-off as a function of path loss; [6] Fozooni et al. (GLOBECOM 2015), closed-form ergodic capacity of MIMO with nonlinear amplifiers. Not read here.
2. Sec. III-C, p. 4: the distortion floor rises above thermal noise "much earlier than it would in a fading or long-range far-field environment", i.e. weak long-range links are less distortion-limited. Qualitative, but the nearest remark to the study's satellite setting and to C.
3. Sec. III, eq. (19), p. 4 and Sec. I-B, p. 1: the stated mechanism of any awareness gain is to reduce power on antennas that contribute most distortion "even if they possess a strong channel".
4. Fig. 1 against text, p. 3: the text's "20 dB increase" of distortion at 0 dBm is not what is plotted. The 0.5 V curve is near -26 dBW and the 1.5 V curve is below the -60 dBW axis limit (about -78 dBW from (8), (9), (12)). The record quotes the 20 dB without this flag; do not cite the number.
