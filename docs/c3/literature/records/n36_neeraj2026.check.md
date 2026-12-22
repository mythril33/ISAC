# Check of n36_neeraj2026 (Varshney, "ISAC in 3GPP: Evolution Toward 6G", arXiv 2608.15283v1)

**Result.** The record is sound; no finding changes a verdict. Four small corrections, listed below.

## Read level
Full: p.txt read first page to last (pp. 1-27, references included); p. 11 also viewed as an image. Record's "full" is consistent with its content.

## Citation
arXiv API and OpenAlex agree on title, author, date and DOI. Crossref title search returned HTTP 429 for me too, so a journal version remains unchecked.

## Quotes
23 quoted strings of 20+ characters checked: 21 are in the text, one (the arXiv comment) is in the arXiv API record, one is not in the text:
- "amplifier saturation and emission limits restrict transmit power, trading sensing range" (record, Sec. 7 A) is a paraphrase in quotation marks. The two real quotes below it are correct.
Two further strings in Sec. 8 item 3 quote the search-stage flag, not the paper.

## Corrections
1. Sec. 7 A: the paraphrase above must lose its quotation marks.
2. Sec. 7 D: "low-PAPR and constant-envelope signals need less backoff". The text (Sec. IV-A, p. 9) ties backoff only to DFT-s-OFDM; for constant envelope it says only "similar hardware-efficiency objectives".
3. Sec. 7 D: "for user-equipment transmitters". For constant envelope the text names "power-constrained IoT and UE-based sensing applications" (p. 9).
4. Sec. 7 C: "states the opposite expectation" is too strong. The text says hardware-aware design is needed to keep theoretical gains (p. 11); it does not say it beats best back-off. The record itself later says "not as a contradiction".

## Own overlap
A partial (weak, words only); D partial (weak, words only); B, C, E, F, G, H none.

## Missed (all minor)
- Sec. IV-A, pp. 9-10: data-bearing channels can be used for sensing when the receiver "has access to the transmitted symbols or can reconstruct them reliably", with conditions on symbol knowledge. Touches the study's assumption that the sensing receiver knows the transmit signal; the text does not extend it to amplifier distortion.
- Sec. IV-D, p. 12 and Sec. VII-A, p. 18: nonlinear and transmitter distortion in the self-interference masks echoes in monostatic sensing. This is a caveat on counting distortion as useful.
- Sec. IV-A, p. 9: lower PAPR of DFT-s-OFDM is said to reduce energy consumption as well as backoff; relevant wording for F, recorded only under D.
- Sec. IV-A, p. 9: suitability of constant-envelope waveforms also depends on ambiguity, receiver complexity and ability to carry data; a caveat on D.
- Sec. IV-E, p. 12: ISAC design "defines a Pareto frontier"; generic, no bound.

## Zero-hit words re-run (case-insensitive, line-break hyphens joined)
All zero-hit words re-tested are zero: rapp, saleh, limiter, bussgang, hermite, aclr, oob, clip, crest, per-antenna, per-element, power constraint, power budget, semidefinite, convex, covariance, 38.108, dc power, testbed, experiment, conducted, software-defined, gaussian. Scripts: scripts/n36_neeraj2026/check.py, check2.py.
