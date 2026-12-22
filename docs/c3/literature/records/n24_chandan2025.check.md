# n24_chandan2025: independent check

Checked against arXiv 2509.25937v2 (p.pdf, r.txt). The body (r.txt lines 1-3377, Sections I-XI, pp. 1-26) was read in full; p. 16 was viewed as an image; the reference list was scanned and selected entries read ([43], [145], [149], [152], [153], [161], [163], [171], [173], [184], [185]). arXiv API file agrees with the citation (title, v2, dates). 185 references, 30 pages: confirmed.

## Quotes
26 distinct quoted strings checked, all found at the stated pages. None missing.

## Corrections
1. Record sec. 4 (and the reason given for claim F): "Energy efficiency appears only as a metric of cited works." Not supported. The survey also presents energy efficiency as its own key performance indicator ("Enhanced Energy and Resource Efficiency", Sec. I-B item 3, p. 3) and as an advantage of joint payloads ("improves energy efficiency since one transmission yields data, sensing measurements, and PNT observables", Sec. V-D, p. 14), and lists it among the communication metrics (Sec. X-A, p. 24). It is qualitative; there is no DC power model. Claim F stays NONE.
2. Record sec. 3: the waveform list (OFDM, delay-Doppler, RSMA, DVB-S2X, 5G NTN; Sec. VI-A/B) is presented as complete but is not. Also named: pulsed, FMCW, chirp, scatterometer, SAR (Sec. III-A, p. 11), spread-spectrum meta-signals and chirp-embedded data signals (Sec. V-A, p. 14), chirp-OFDM (Sec. VI-G, p. 17), DSSS over OFDM (Sec. VII). The envelope property of none is discussed.

The rest is supported: no formulated power constraint, no amplifier model, no back-off or emission rule, Fig. 12 eye readings, numbers of [145], [153], [171], [173], keyword counts.

## Overlap levels
A partial (weak); B, C, D, E, F, G, H none.

## Missed
- Impairment-aware design: Sec. VI-C, p. 15 says work "has moved from general feasibility toward impairment-aware and resource-aware designs", with [153] (DAC quantisation inside an energy-efficiency design). Sec. VI-E, p. 16: in [145] a beam-squint-aware design detects better than a squint-unaware one at the same power. Different impairments, but the same aware/unaware comparison as claim C; [153] and [145] should be read in the original.
- Sec. VI-A, p. 15: sensing competes with communications for "radiated power"; the sensing beam must "radiate more power" or dwell longer because of the two-way path loss. Better support for illumination as metric than the Sec. X-A sentence.
- Sec. II, convergence boundary, p. 10: communications consumes EIRP, sensing consumes peak power.
- Table XI(b), p. 26 names "higher-power" as well as higher-linearity RF hardware as a cost of a multi-function payload.
- [163] (energy-efficiency maximisation, satellite-UAV MIMO ISAC, Sec. VI-C, p. 15) is a pointer for claim F that the record does not name.
