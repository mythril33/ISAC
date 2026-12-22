# Check of dong2026tcom.md

Checker read arXiv 2512.13652v1 in full (p.txt, pp. 1-12) and viewed pp. 9-11 as images. Journal version not read. Citation confirmed in Crossref (vol. 74, pp. 7794-7807, 2026, 32 references) and arXiv API (v1 only).

## Quotes
All verbatim quotes attributed to the paper were found (two carry harmless notation changes: "Gamma_eff" for the symbol, "represent[s]"). None missing. Zero-hit scans spot-checked: confirmed.

## Corrections (all minor; none changes a citation or a key fact)
1. Record sec. 4 and 7F: DC power / efficiency is "motivation only (Sec. I)". The missing efficiency model is correct, but the efficiency-linearity trade-off is also used qualitatively in Sec. IV-A (p. 8: Low-Cost tier "where PA efficiency is prioritized over linearity"), Sec. IV-C (p. 9: "fundamentally PA-efficiency-limited"), Sec. IV-F (p. 11: linearisation "sweet spot" against "SWaP cost").
2. Record sec. 6: "SNR_crit independent of array size" is given without a caveat although section 6 lists inconsistencies. Eq. (28) with constant Gamma_eff gives 1/(NtNr); the paper gets invariance by asserting Gamma_eff proportional to G_sig,avg (p. 6). Inserted in (28) that gives 1/G^2, not a constant, and it conflicts with the array-independent ceiling (27). Do not cite the invariance without care.
3. Record sec. 10: directional distortion is located only in Sec. IV-C; it is also used in Sec. III-A (after eq. 28, p. 6) and Sec. IV-B (p. 9).

## Overlap (independent)
A partial; B none; C none; D partial (premise only); E none; F partial (premise only, one step above the reader); G partial (single-direction end point); H none.
F: Sec. I (p. 1) asserts that a DC budget mandates near-saturation operation and that back-off of high-PAPR signals gives "unacceptable power efficiency degradation". This is the unquantified one-sided form of the comparison in F; the same sentence was the reader's basis for D partial. The finding itself (sign depends on the definition) is not there.

## Missed
- Conclusion (p. 12): future designs "should prioritize hardware linearity and phase synchronization over raw transmit power or aperture size". Opposite emphasis to a study in which permitted output power is the gain of constant envelope.
- The paper keeps a large PA distortion (-8 dB) and DPD under constant envelope; so it does not credit constant envelope with lower distortion or more permitted output power.
- References to follow: [16] constant-envelope precoding for satellite systems (ICASSP 2020), cited p. 1; [8] PAPR reduction, spectrum and energy efficiency with a class-A HPA (IEEE Trans. Broadcast. 2013), relevant to E and F; [14] arXiv 2509.15902 and [15] arXiv 2510.19007, companion papers and source of Gamma_eff.
- Sec. IV says results come from "Monte Carlo simulations" (p. 8); no trial count or signal-level PA simulation is described.
- Fig. 9b: plotted DSE and phase-noise curves meet near alpha = 0.05, not at 0.16 as the caption says (further inconsistency).
