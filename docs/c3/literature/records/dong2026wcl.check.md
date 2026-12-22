# dong2026wcl: independent check of the reading record

Text checked: arXiv:2603.10958v1 PDF, all 5 pages read as text and page images. The published IEEE version was not read (not on an allowed host). Citation re-verified on Crossref, arXiv API and OpenAlex: correct.

## Verdict
The record is sound. Citation, model, equations, numbers, quotes and overlap levels hold. One statement needs a correction (template error), one lacks a caveat (Fig. 5(a)), and one important follow-up reference is missing.

## Quotes
18 strings quoted from the paper checked, all in v1 (the ICI sentence with the symbol J_{tau,theta_m} transcribed). Other quoted strings are not quotes from v1: the title of arXiv:2508.13839 is from Crossref (the record says so), two are the study's own wording.

## Keyword scan
Repeated independently, case-insensitive, hyphenation joined and unjoined: all listed zero-hit words have zero hits; all listed non-zero counts reproduced. The reader's script mom.py was rerun and gives the numbers in the record.

## Corrections
1. Sections 6, 8.1 and 10, template error "< 1 dB at NMSE -25 dB (Fig. 3(b))". The text (abstract; Sec. V-B) says this, but the star in Fig. 3(b) lies slightly above the 1 dB line (about 1.1 dB). Use "about 1 dB". The figure holds only at 20 dB SNR: the curve agrees with an overhead of about 10 log10(1 + c SNR NMSE), c about 0.9 (checker's inference), i.e. about 6 dB at 30 dB SNR. Not a general tolerance for "the sensing receiver knows the transmit signal".
2. Section 6, Fig. 5(a) gap "~8 dB at 30 dB". Correctly quoted from Sec. V-D, but the plotted gap at 30 dB SNR reaches about 14 dB at the lowest-rate point (about 2 against 16 dB); 8 dB is the IBO = 5 dB value (Fig. 2(a)). Belongs in the record's list of internal inconsistencies.

## Overlaps (own judgement)
A partial; B none; C none; D none; E none; F none; G none; H none.
- A: same asymmetric treatment of distortion with a Rapp amplifier and Bussgang SINR (Sec. II-B, III-B, III-C); no array, precoder, constant envelope or leakage-derived drive.
- B: no bound over schemes, but an ingredient is there: sensing depends on |Z|^2 (eqs. (3)-(4)), communication on |alpha_B|^2 P_X, and "the distortion energy adds useful high-frequency content" (after Theorem 1). Cite for the ingredient.
- C: "PA linearity is primarily a communication requirement" (Sec. VI) is a neighbouring statement about back-off, not about precoder design.

## Missed
- Ref. [10], same authors, arXiv:2512.13652, "Performance limits of hardware-constrained THz inter-satellite MIMO-ISAC systems". Its arXiv abstract (abstract only read) states per-element constant-envelope constraints, MIMO ISAC, power-amplifier nonlinearity and LEO operation. Nearer to claims A and D in setting than this letter; must be read in full.
- Communication loss by the PA grows with SNR (Sec. III-C/p. 3): Fig. 5(b) shows about 0.7, 2.3 and 8.4 dB at 10, 20, 30 dB SNR for IBO 5 dB, against a constant 0.49 dB for sensing. The record gives only the 20 dB value.
- alpha_B and sigma_d^2 are estimated under Gaussian-distributed OFDM signals (Sec. III-B) although the symbols are 16-QAM: the same Gaussian Bussgang assumption as the study's linear model.
- Conclusion sentence "PA linearity is primarily a communication requirement; oscillator quality is primarily a sensing requirement" (Sec. VI) is not in the record.
