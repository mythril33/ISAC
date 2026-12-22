# mohammed2013 - independent check

Checked: whole extracted text of arXiv 1201.1634v2 (pp. 1-27) read; pages 9, 25, 26 also viewed as images. Journal version not read. Citation confirmed with Crossref and the arXiv API.
Result: record is sound; no error that changes a conclusion. 19 quotes checked, 18 found verbatim.

## Quote not verbatim
- Section 4 of the record: "average-only or a peak-only power constraint (see [6], [7])". Text (p. 2): "an average-only or a peak-only power constraint (see [6], [7] and references therein)". The bracket was closed early without an ellipsis. Meaning unchanged.

## Corrections (minor)
- Section 3 of the record calls the channel "narrowband"; the word is not in the text (zero hits). The text says discrete-time complex baseband (footnote 4). It is the reader's inference from eq. (1).
- Claim E, "matches ... at large N/M and low rate": holds only at very large N/M (N=480, M=12, Fig. 5). At N/M = 4 the ZF phase-only precoder stays 1-1.5 dB behind also at low rate (p. 14, Fig. 4). The quote carries "very large"; the record's own sentence does not.

## Missed
- Fig. 3, M=10: at N about 150 (N/M about 15, close to the study's 64/4 = 16) the ZF phase-only curve lies only about 0.3 dB above the optimised CE precoder at 2 bpcu (plot reading). The most relevant data point for claim E.
- Authors' own words on the gap: "usually less than 2 dB for scenarios of interest" (p. 16) and less than 2.5 dB for a wide range of rates (p. 14).
- The abstract calls the CE signals "near-optimal", although no optimality guarantee is given.
- Footnote 6 (p. 4): CE transmission differs from equal gain transmission. Footnote 3 (p. 2): inefficient amplifiers take roughly 40-50 percent of base station power [5].

## Own overlap levels
A partial; B partial (weak); C none; D partial; E substantial (reader: partial); F partial; G partial (weak); H none.
E raised: a linear precoder with complete per-element limiting performs like the optimised CE design at low and medium rate and loses only at high rate, which is the communication-only core of claim E. Not in the work: finite clipping threshold, filtering, leakage limit, illumination, in-band signal-to-distortion ratio.

## Zero-hit scan repeated (case-insensitive, spaces and hyphens removed)
All zero-hit words of the record confirmed, plus prototype, hardware. Script: scripts/mohammed2013/check.py.
