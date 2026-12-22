# Check of reading record: salman2025

Text checked: arXiv 2512.02153v1, all 5 pages (extracted text, page images, Figs. 1-4 at 300 dpi). Citation confirmed on Crossref and the arXiv API. IEEE version not compared.

## Verdict
Record is reliable. 12 of 12 verbatim quotes found in both extractions; all keyword counts reproduced; plot readings agree with my own.

## Corrections (both minor)
1. Sec. 10 "Relevance caution": the introduction's gap sentence does concern receiver impairments and clutter only, but the ABSTRACT makes a broader statement: the effect of hardware impairments on sensing performance "remains unexplored". That sits badly with the paper's own refs. [8] and [14] (Sec. I). Neither sentence should be cited as support for a gap.
2. Sec. 5, reader's inference: "Setting kappa_r = 0 removes every clutter term" holds for the simplified (14), (18), (22) only. In the general SCNR (8), (10)-(13) direct clutter remains with kappa_r = 0, and there kappa_t also enters without kappa_r, through R_t in the clutter sum. The conclusion holds for the designs actually optimised, which use (18) and (22).

## Missed
- Strongest statements against claim C: Sec. I "distortion-aware design is essential for reliable ISAC operation under practical hardware constraints"; Sec. IV (Fig. 1) "the importance of explicitly accounting for hardware-induced nonlinear distortion in the precoder design", although no nonlinearity is modelled.
- Sec. IV (Fig. 3) attributes part of the SE loss with rising kappa_t to the beamformer being "modified more to satisfy the sensing SCNR". This is in tension with the record's inference that kappa_t hardly affects the design; the record should mention it.
- With kappa_r = 0, (14) reduces to a constant times P(theta_0), the linear-signal power radiated to the target, and kappa_t drops out of (18) and (22). So with ideal receivers the paper's own aware and unaware designs coincide under an illumination-type metric. Useful for claim C (checker's inference, not the authors' statement).
- Fig. 1: the aware precoder is below -3 dB in roughly a quarter to 30 % of cases (read), by a few tenths of a dB mostly, although the text says it "successfully meets" the requirement.
- Direct design P1 has no dedicated sensing stream (rho_0 = 0, after (16)); only the power allocation has one.
- Sec. IV: transmit distortion has "a more significant impact on SE than receive distortion".

## Overlap
A partial, B none, C partial, D none, E none, F none, G none, H none (same as the reader).
