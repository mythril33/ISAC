# Independent check: n12_thomas2024
Text read: arXiv 2312.04591v1, all 29 pages (first line to last); pp. 6, 19-22 (20 and 22: top part), 24, 26 also as images; plot coordinates of Figs. 8, 11, 13 taken from the PDF vector paths. Published IEEE version not read. "CN" = checker's computation.

## Verdict
Citation, system model, power constraint, amplifier model, baselines and headline numbers are right. Citation now also confirmed on Crossref (authors, 11(1), 184-201, Feb 2025). 16 quotes/fragments checked, all present (the last future-work quote runs over the p. 26/27 page break). Keyword scan reproduced. Record is usable after the corrections below; the important ones are 1-3 (claim C).

## Corrections
1. Sec. 6 and 8.6a, "the gain exists only at high SNR" / "in the noise-limited range the paper itself finds no gain". This is the authors' wording, but their own Fig. 8a is not that clean. At P_T/sigma^2 = -10 dB the distortion-aware DAB precoder is ABOVE ZF: about 4.9 against 3.8 (K = 4) and 3.5 against 2.9 (K = 2) bits/channel use; at 5 dB it is equal to ZF. Not commented on by the authors, 10 channels only. CN: probably the normalisation, since DAB is scaled to OUTPUT power P_T (eq. (27), footnote 3) and the others to INPUT power (eq. (22)), about 1.3 dB at IBO -3 dB, which accounts for nearly all of the K = 4 gap.
2. Sec. 6 and 8.6a, "curves separate near 5-10 dB, about 5 bits per user". Fig. 13 vector data: SNR-aware GNN over the benchmark is +0.4 at 0 dB for K = 1 (4.4 against 3.95, vs MRT); for K = 2 about +0.3 at 0 dB (7.9/7.6), +0.7 at 5 dB (10.1/9.4), +1.8 at 10 dB (12.3/10.5); for K = 4 about +0.4 at 5 dB (18.3/17.95), +0.9 at 10 dB (22.7/21.8). So a visible gain starts at about 4 bits per user, not 5.
3. Quote used for claim C (p. 19) stands in Sec. V-A, single user, and is about the base GNN trained at 20 dB only (p. 17), so it is not evidence that no aware design can gain at low SNR. The better evidence is Sec. V-E p. 25 (SNR-aware GNN: "same performance as ZF in the noise limited regime").
4. Sec. 8.6c: signal-to-distortion 13.8 dB (-3 dB) and 16.5 dB (-9 dB) are for the Rapp law as printed; Fig. 8 is made with the 11th-order polynomial, for which the reader's own script gives 16.3 and 19.2 dB. The conclusion (a floor remains) stands.
5. Sec. 4: "about ten" antennas at 1.6-2.4 in Fig. 6b: there are 14 (nine near 1.6, five near 2.3-2.4). CN: a drive of 1.6 already gives about 20.8 dB adjacent-channel ratio (AM/AM only), so all 14 would break a 24 dB per-element limit. Supports 8.6e.
6. Sec. 10: "over-driven elements of opposite phase" is the third-order Z3RO structure. In Fig. 6b the nine antennas near 1.6 are roughly opposite in phase, but four of the five most driven are close to the common phase (about 1.7-1.85 against 2.1 rad). Initial points should cover both.
7. Sec. 7 F, "one definition only": the paper has two comparisons: same average back-off, i.e. same amplifiers and input power (Fig. 11a), and same rate with p_sat varied (Fig. 11b, Table II). The authors call the first "a same transmit power" (p. 23), which holds at the input only.
8. Sec. 6: ZF extrapolation "about 280 W": exact extension of the last segment gives 284.4 W, i.e. it reproduces the printed 284.29 W. The extrapolation finding is confirmed.

## Missed
- Fig. 11b, K = 4: GNN and ZF + DPD curves cross at about 133 W and 31.2 bits/channel use. The 1.47 (1.44) saving is quoted at 30, just below the crossing; above it ZF + DPD needs less power. The ranking depends on the rate target (relevant to C and F).
- Figs. 7, 9, 10: size of the array-gain loss. Scale maxima of the intended signal in line of sight: 36 -> 27 dB (K = 1), 33 -> 26 dB (K = 2), 30 -> 28 dB (K = 4). Aware design gives up up to about 9 dB of peak radiated linear power. This is the closest thing to an illumination result, and it supports C.
- Sec. I-B p. 2 names the premise of D: PAPR reduction "can reduce the amount of back-off needed", with constant-envelope precoding [16] as the example.
- Footnote 3 p. 10: input-constrained design satisfies the output constraint too (amplifier does not add power); the same passivity idea as in B.
- Captions of Figs. 7, 9, 10 swap (a) and (b) relative to the subcaptions.
- Table I example 51e6 FLOPs is for d_l = 128; Sec. V-C uses 164 MFLOPs for K = 4 (d_l = 256, Sec. V-E).

## Overlap
A partial; B partial (weak); C partial (opposite headline, must be reconciled); D partial (weak, one sentence, no number); E partial (weak); F partial; G none; H none (ref. [24] is a measurement of Z3RO, not read).
