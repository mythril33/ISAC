# Check of the reading record: mirabella2026

Checked against arXiv 2612.15339v1 (arXiv API: title, 4 authors, published 2026-12-09, v1; 17 pages; sha256 matches the record).
Checker read the whole extracted text (p.txt, pp. 1-17) and viewed pp. 9 and 12 (Figs. 4 right, 6; eqs. 44-45) as images.

## Quotes
12 verbatim quotes searched (white space and hyphens removed; "beta" read as the symbol): all 12 found. Not found: none.
All zero-hit words of Sec. 11 of the record that were re-scanned (69) again have zero hits; the listed non-zero counts are reproduced.
The stationary-Gaussian SDR check was recomputed independently: 14.2 / 17.1 / 23.2 / 28.5 / 34.7 dB (record 17.2 at IBO 3 dB; rounding).

## Corrections (all minor; none changes an overlap level)
1. Record Sec. 6 cites "Fig. 4 left" for the designed pilot's PAPR (4.9/3.9/4.5 dB). Fig. 4 left shows random pilots only; the caption puts the designed pilot in the right panel (beta = 0.9). These numbers are in the text only (Sec. VI-B comment 2, p. 11).
2. Record Sec. 10: "an estimator that knows only the input has an error floor". The paper says the distortion is "a deterministic, but unknown, function of C" because it depends on A(.), and that an estimator that NEGLECTS it has the floor (Sec. II-C comment 1, p. 4). Input plus known amplifier law is not evaluated and not excluded. So "must know the output" is too strong.
3. Record Sec. 10: receiver knowing the output "reaches the ideal bound", with Table II as support. Table II gives 3.2 ps / 0.67 Hz against 3.0 ps / 0.56 Hz, i.e. about 7 % and 20 % above the CRB. The text says "achieves the CRB" for Fig. 5 (Sec. VI-B) but only "close to the CRB" for Fig. 6 (comment 3).
4. Record Sec. 5(a): "correlated with the echo" is located at Sec. III-C comment 2; that comment has only the SNR-independent floor. The correlation statement is in Sec. I, p. 1.
5. Record Sec. 4: "DPD: not simulated as a linearizer" is an inference (no DPD entry in Table I, amplifier model applied directly); the paper does not say it. It should be labelled as such.

## Missed
- Appendix A comment 3 (p. 14): PAPR increase and SDR loss "can be mitigated by a precoder making P(t) (approximately) constant", by shaping the transmit covariance (47). A suggestion of distortion-reducing linear precoding, not evaluated; nearest text to claim C.
- Fig. 6 / Sec. VI-B comment 3: the DPD-based estimator with RANDOM QPSK is close to the CRB in all cases, down to IBO 1 dB. So, at fixed received SNR, the low-PAPR pilot has little left to gain once distortion is known. This is the study's own sensing assumption (distortion useful); a constant-envelope gain must then come from output power, which this paper does not evaluate. Consistent with the logic of D, not a statement of the paper.
- Sec. III-A comment 2 (p. 5): the symbol matrix is known to a monostatic receiver even if it carries data. Direct support for "the sensing receiver knows the transmit signal".
- The designed pilot carries no data (offline design, Sec. V comment 3), so the comparison is pilot against random symbols, not a rate-sensing comparison of two ISAC schemes.

## Overlap (independent)
A partial; B none; C none; D partial; E none; F none; G none; H none.
