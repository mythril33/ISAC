# n11_mohammed2021 - independent check

Read level of the checker: full text of arXiv 1912.11643v2 (t.txt, pages 1-12) with the Read tool; PDF pages 2-12 viewed as images.

**Result: record sound; small corrections only.** Citation re-verified (Crossref direct DOI record, OpenAlex, arXiv API). All 14 verbatim quotes found. All keyword counts reproduced by an independent script. Table I agrees with the page image. Limiter figures (19.8 / 27.7 dB) and compression figures (1.38 / 1.01 dB) reproduced.

## Corrections
1. Sec. 7 B and returned "why" for B: "fixed LMMSE receiver". The LMMSE filter is not fixed: eq. (7) contains sigma_n^2 + nu_g^2, and "any adaptive implementation of the linear MMSE receiver automatically accounts for the nonlinearities" (Sec. II-D, p. 4; also p. 3). The bound is for a receiver adapted to the distortion level. The record says this itself in Sec. 5.
2. Verdict line and Sec. 8 item 7: "the ideal system gives a lower bound on SINR". Exact statement: the ideal system gives the efficiency eta_ideal; the lower bound is eta_ideal times the SNR WITH nonlinearity (eqs. (39)-(40)). SINR(Ideal) itself is not a lower bound (Lemma C.1(a)).
3. Sec. 3: range 5-100 m is attributed to Sec. VI-A; the numbers are in Fig. 1 and Sec. V-B after eq. (38); VI-A has only the symbols Rmin, Rmax. Minor.

## Missed
- The paper has an upper-side bound too: the matched filter bound (Theorem V.1, eqs. (28)-(29)) includes self-noise and, since interference can only lower SINR, caps the SINR of a linear receiver in the linearised model. "Points the other way" is true of Theorem V.2 only.
- Sec. I: the all-digital solution is "more efficient in terms of power and area compared to the hybrid architecture" (cites [1]); only power-efficiency remark, no model. No effect on F.
- Trend: linearity and ADC requirements relax at lower load factor and with power control (Sec. VI-D, VII).

## Overlap (checker)
A partial (weak); B partial (weak); C, D, E, F, G, H none.
