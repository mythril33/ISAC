# n01_alberto2018 - independent check
Text: papers/n01_alberto2018/p.pdf (arXiv v1), all 6 pages read in extracted text and as page images; Fig. 4 also enlarged. Citation re-checked with Crossref and the saved arXiv record: correct. IEEE version not compared.

Quotes: 17 verbatim paper quotes checked, all present.

## Corrections (all minor; record is usable)
1. Sec. 5 "Guarantees: none stated": Sec. III p. 4 says "a 20 dB MUI suppression is guaranteed", and III-D "guarantee a minimum of 20 dB suppression". No optimality/convergence guarantee is right.
2. Sec. 11 "dual: zero hits": case-insensitive substring gives 3 hits, all inside "individual". Zero as a word.
3. Sec. 7 A "no covariance model": Eq. (8) is the covariance of the linear precoded samples BEFORE the PA. What is absent is a covariance model of the PA output/distortion.

## Missed
- Sec. III-B p. 4: CE "allows to push the PAs closer to their nonlinear operation zone for a given in-band distortion": the higher permitted drive at a fixed distortion criterion, stated in words. Closest sentence to claim D.
- Figs. 3-4 (checker's subtraction): ZF best SINR at about 6.5 dB mean back-off, CE still rising at 1.5 dB: at least 5 dB more drive, next to 5.2 dB best-against-best SINR. In-band criterion, input drive, not leakage or output power; the authors draw no such link.
- The 5 dB (equal Tx power) is net of the 1.9 dB CE beamforming loss.
- Fig. 4 estimate (checker's inference): fixed-EIRP ZF is roughly reproduced (7.0 dB against 7.1 dB read at 10 dB; 7.4 against 6.9 at 15 dB) by keeping the PA drive of the fixed-Tx-power case and lowering thermal SNR by 1.9 dB. So the "6 dB" end may come from a normalisation that did not relax the ZF drive; prefer the equal-Tx-power 5 dB.
- Intro p. 1: authors say earlier CE works [5]-[10] give no comprehensive evaluation with measured PA models nor a comparison with ZF.

## Overlaps
A partial; B none; C none; D partial; E none; F partial (weak); G none; H partial (weak).
