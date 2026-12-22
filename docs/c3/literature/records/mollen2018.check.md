# mollen2018 - independent check

Text used: arXiv 1711.02439v2, 16 pages. The whole extracted text (papers/mollen2018/c.txt) was read first page to last; pages 6, 7, 8, 11, 13, 15 were also viewed as images. Read level: full. The published IEEE version was not seen. Citation agrees with the stored Crossref record (vol. 17, no. 10, pp. 6663-6679, Oct. 2018).

Quotes: all 19 verbatim quotations of passages are in the text, at the pages given. The main keyword counts of Section 11 were reproduced. Theorem 2 values for K = 2, 4, 5 (4, 28, 55) are right.

## Corrections
1. Claim C / Section 7: "pointing the OTHER way" is one-sided. Remark 3 (Sec. VII-B, p. 10) says the ratio of linear term to distortion "commonly is tens of decibels" and the limitation "might be of little practical consequence"; the Conclusion (p. 16) says the limit "is large even with low-end amplifiers and would therefore not constitute a significant impairment". Remark 4 itself lists the costs of steering. The paper has statements on both sides.
2. Section 4: "no drive limit is derived" is right for a numerical limit, but Sec. VII-E (p. 13) gives a qualitative back-off rule tied to emission. The record quotes only its first half; the sentence continues: "to maximize spectral efficiency, the sidelobe level should be suppressed to meet the out-of-band radiation requirement (with some margin to accommodate for the distortion)".
3. Section 8, second list, item 4 and closing paragraph: the array ACLR is below the ACLR in Fig. 3, whose caption says all users are served with the same power; the record omits this condition. Eq. (59) uses the LOWEST useful power among the served users. With a dominant sensing beam and weak users (checker's inference) the array ACLR towards the dominant beam can exceed the conventional ACLR, so "could permit more drive" does not carry over to the study without calculation.
4. Sections 5 and 10: eq. (55) is recommended without a warning. As printed it divides by Stx(f), the TOTAL radiated density (eq. (47)), not tr(Sdd(f)). The stated property Gmax >= 0 dBi holds only where Stx = tr(Sdd), i.e. out of band. For in-band use the denominator must be tr(Sdd(f)).
5. Section 6, Remark 2: the levelling value "beta_x Stx(f)" is what p. 10 prints, but p. 8 gives beta_x tr(Sdd(f)). Same inconsistency as item 4; not flagged.
6. Section 5: SINR is said to be discussed only in Remarks 3 and 4; it is also in the Conclusion (p. 16).

## Overlap levels (independent)
A partial; B partial; C partial; D none; E none; F none; G partial (weak); H partial. Same as the reader; the reason for C changes (item 1).

## Missed
- Reference [29], Mollen, Larsson, Eriksson, "Waveforms for the massive MIMO downlink: Amplifier efficiency, distortion and performance" (IEEE Trans. Commun. 2016), cited in Sec. III (p. 4). By its title it bears on claims C, D and F. The record does not name it as a lead. The folder has a separate record for it, mollen2016.md; add a cross-reference. Not read here.
- The headline statement (Abstract p. 1, Conclusion p. 16): without a dominant beam the distortion is "practically isotropic" / "close to isotropic". The record only gives the direction count. It sits uneasily with the paper's own Fig. 6 (about 16 dBi at K = 2, 9 dBi at K = 5, M = 100).
- Fig. 6 at K = 5: the plotted gain (about 9 dBi, by eye) is some 3 dB above the M/K^2 approximation (6 dBi), so M/K^2 should not be used for numbers at 4 users plus a sensing beam. The paper calls it loose as K grows (p. 11).
- Leads on array emission measures: [1], [5], [34] ("other measures are proposed and evaluated", p. 7) and [4], [15].
- Remark 1 (p. 9): amplifier characteristics do not change the distortion directions when all element powers are equal (one strong path, maximum ratio). For other precoders with unequal element powers they do.
