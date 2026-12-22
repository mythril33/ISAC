# Check of n05_shashi2022

Read level of this check: full extracted text (raw.txt, pp. 1-21) plus page images 5-9 and 12-19; Figs. 13 and 15(f) enlarged.
Citation: agrees with the stored Crossref and arXiv records. PDF checksum agrees.

## Quotes
All verbatim quotes of the work were found. Three needed a manual look because of a page break (ACLR quote, pp. 7-8), mathematics (fixed power, p. 6) and a footnote mark (conjecture, p. 10). The arXiv comment is in ax.xml. None missing.

## Corrections (none changes the verdict)
1. Record sec. 4, peak constraint "limits the ratio peak/mean, not an absolute peak". True for (11b)/(12) in P0, P1, P3. Not true for the convexified P2/P4: P^(0) (p. 8) fixes the denominator to the unclipped signal, so it is an absolute per-antenna peak-amplitude limit relative to a fixed input energy; ICF clips at A = sqrt(gamma_par P_avg) (p. 13), also an absolute level. The record says only "fixed denominators".
2. Record sec. 5, P3 objective. The simulations set zeta = 0 except where stated (p. 13), which removes the transmit-EVM term; non-CSI-aware runs use Q = 0, zeta = 0.05 (p. 14). So most results do not minimise transmit distortion. The record omits this; it explains transmit EVM 27 % against 15 % for ICF.
3. Record sec. 11, "per antenna: zero hits" (also given as support for G). True for the string only: "each transmit antenna" 5 hits, "per transmit antenna" 1, "per j-th antenna" p. 6; PAPR and ACLR limits are per antenna. Do not use the zero as evidence that per-antenna limits are absent. G stays none because no per-element against total POWER comparison is made.
4. Record sec. 6, throughput of TOP-ADMM at 20 dB: about 0.89, not 0.88 (reading tolerance).

## Overlap (own judgement)
A partial; B partial; C partial; D none; E partial; F none; G none; H none.

## Missed
- Sec. I, p. 1: high PAPR with high average power and a small, efficient PA gives out-of-band emission; otherwise a bigger, inefficient PA is needed; low PAPR lets the PA "operate close to its bias point". This is the qualitative premise behind D and the amplifier-sizing part of F. No number, so the level stays none, but the premise must not be presented as the study's own.
- zeta = 0 (see 2).
- Fig. 11, p. 16: channel-aware shaping loses its advantage once channel-error variance exceeds roughly 0 dB (figure reading). Relevant to C and to a stronger clipped baseline.
- p. 18: all methods except ICF meet the stated 5.6 % received-EVM target.
- Table II gives 10 Hz Doppler for TDL-A, the text on p. 12 gives 100 Hz: inconsistency of the paper.
