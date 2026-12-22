# Reading record: aghdam2020

Conventions: "p." = PDF page of arXiv v2 (same as printed page number). Values marked [read off] were read by eye from a figure; the paper does not print them. Statements marked [reader] are the reader's own inference or calculation, not the paper's.

## 1. Citation as verified

- Sina Rezaei Aghdam, Sven Jacobsson, Ulf Gustavsson, Giuseppe Durisi, Christoph Studer, Thomas Eriksson, "Distortion-Aware Linear Precoding for Massive MIMO Downlink Systems with Nonlinear Power Amplifiers".
- arXiv:2012.13337v2 [cs.IT], 30 pages, 10 figures. v1 submitted 24 Dec 2020, v2 dated 14 Nov 2021.
- arXiv DOI 10.48550/arXiv.2012.13337; ETH Research Collection copy DOI 10.3929/ethz-b-000521458 (OpenAlex W3113922747, listed as "report" / working paper).
- Venue: no journal or conference version of this long paper was found (three Crossref title/author queries, one OpenAlex title query; the arXiv record has no journal_ref). Cite as arXiv preprint.
- Shorter predecessor, not read: "Distortion-Aware Linear Precoding for Millimeter-Wave Multiuser MISO Downlink", IEEE ICC Workshops, May 2019, pp. 1-6, DOI 10.1109/iccw.2019.8757031 (Crossref; the paper cites it as [1], p. 1 footnote).
- Verified through: arXiv API (title, authors, versions, page count), pdfinfo (30 pages), OpenAlex, Crossref.

## 2. What was read

- Read level: full. Source: https://arxiv.org/pdf/2012.13337 (v2), local copy <scratch>/c3read/papers/aghdam2020/a.pdf, text b.txt (pdftotext -layout), read from first line to last including Appendix A and references.
- Viewed as page images: pp. 9, 10, 14, 15, 18, 21, 22, 23 (also Fig. 7 enlarged at 400 dpi), 24, 26. Not viewed as images: Figs. 1, 2, 3, 9 (captions and text read only); the Appendix A gradients were read in extracted text but not checked.
- Not read: arXiv v1, the 2019 workshop paper, the MATLAB code (p. 5: to be made available after review).

## 3. System model

- Downlink, B antennas, U single-antenna users, y_u = h_u^T f(x) + w_u, eq. (1), Sec. II-A. One PA per antenna, i.e. fully digital.
- Linear precoding x = P s, s ~ CN(0, I_U), so one Gaussian stream per user; no extra (sensing) stream (Sec. II-A, p. 6). Perfect channel knowledge except Fig. 6.
- Channels: single-path line of sight on a uniform linear array with half-wavelength spacing, eq. (20), for the analysis of Sec. IV, Figs. 2-4 and 10; geometric non-line-of-sight channel with 4 paths, eqs. (39)-(41), 28 GHz, users 5-40 m, for Figs. 5-9.
- Array sizes: B = 10, 16, 32, 64; U = 1, 2, 4, 8.
- Waveform: symbol-rate, memoryless, block-level model. OFDM (1024 subcarriers, 300 occupied, one-sided bandwidth 2.25 MHz) appears only in the spectrum example, Fig. 10 (Sec. VII-F, pp. 26-27).
- Sensing: none (see scans).

## 4. Constraints and hardware

Power constraints (all on the PA OUTPUT and including distortion power):
- Total, equality: E[||f(Ps)||^2] = rho_tot, eq. (29); enforced by scalar rescaling, eqs. (17)-(19). Used for Figs. 4 (normalisation of Sec. III-C), 5, 6, 9a and the "full power" curves of Fig. 7.
- Total, inequality: E[||f(Ps)||^2] <= rho_tot,max, eq. (44); the "power control" curves of Fig. 7.
- Per antenna, inequality: rho_tx,b = E[|f_b(x_b)|^2] <= rho_max,b, eq. (34); used in EE-DAB (problem (35), Alg. 2) and in Fig. 10. This is a limit on mean, not peak, output power.

Amplifier model: memoryless odd-order polynomial of order 2K+1 with complex coefficients (AM/AM and AM/PM), eq. (2). All numerical examples use third order: beta_1 = 1, beta_3 = -0.049 - 0.023j (Figs. 5-9); 0.98 and -0.02 - 0.01j (Fig. 2); ten unequal PAs in Table I (Figs. 3, 4). Fig. 10 adds an even-order term beta_2 = -0.02 - 0.01j, eq. (45). No saturating model.
- [reader] |f| of the Figs. 5-9 polynomial peaks at |x| = 2.81 with |f| = 1.80, i.e. 35.1 dBm if signals are in sqrt(W), and folds back beyond. The paper states neither the unit nor a validity range.

Back-off: the word does not occur. Its equivalent is the total power: fixed at 43 dBm in Figs. 5, 6, 9a; swept and optimised in Fig. 7.

Emission constraint: none in any optimisation problem. Sec. VII-F shows afterwards that lowering rho_max,b in (34) lowers the regrowth. No numerical mask or adjacent-channel ratio is given.

DC power: rho_cons,b = (1/eta_max,b) sqrt(rho_tx,b rho_max,b), eq. (5), taken from Persson et al. [28]; eta_max,b = 0.55 and rho_max,b = 25 dBm in Fig. 8.

## 5. Metrics and design method

- Communication: sum of log2(1 + SINDR_u), eqs. (15)-(16); distortion h_u^T C_e h_u^* is in the denominator. Presented as an auxiliary-channel lower bound on the achievable rate (p. 9).
- Bussgang decomposition f(x) = Gx + e, eq. (6); gain matrix eqs. (9)-(10); distortion covariance eqs. (12)-(13), a series of Hadamard products C_x o |C_x|^{2k}. For K = 1: G = A_1 + 2 A_3 diag(PP^H), C_e = 2 A_3 (PP^H o |PP^H|^2) A_3^*, eqs. (23)-(24).
- Sensing metric: none.
- DAB (Alg. 1): projected gradient ascent on (15), step halving, several initialisations including MRT and ZF. Fig. 5 uses 20 initialisations, 50 iterations each, mu(0) = 0.1.
- EE-DAB (Alg. 2): S1 maximises rate subject to (34); S2 then descends in consumed power until R_sum >= R_0 (33) would be violated.
- Guarantees: none global, "it can return a local maximum" (Sec. V, p. 17). Including MRT and ZF among the starting points "guarantees that the DAB precoder does not perform worse than these precoders" (p. 17). No upper bound.
- Analytical result: in the single-user line-of-sight case with unequal PAs, precoder (28) (even B, third order) makes distortion towards the user exactly zero; for B = 2 with identical PAs it also nulls the useful signal (pp. 12-13).

[reader] Eq. (19) looks inconsistent with (9), (12)-(13) for general K: scaling P by alpha multiplies C_x by alpha^2, so the gain series should contain alpha^{2k} (printed: alpha^k), the k-th distortion term alpha^{4k+2} (printed: alpha^{2k+4}, equal only at k = 1) and L_k itself depends on alpha for K > 1. The resulting degree in xi = alpha^2 is 2K+1, not K+2 (equal only at K = 1). Do not copy (19) for higher order; solve (18).

## 6. Baselines and main numbers

Baselines: MRT and ZF only, plus the zero-distortion precoder in Fig. 4 and "DAB with power scaling" in Fig. 8. No regularised ZF/MMSE and no sum-rate-optimal distortion-UNAWARE precoder (scans: mmse 0, regulariz 0, water-fill/waterfill 0).

- Fig. 3 (B = 10, U = 1, unequal PAs): zero-distortion precoder loses "about 25 dB" of array gain against MRT (caption, p. 13).
- Fig. 4 (B = 10, U = 1, LoS): MRT saturates at about 6.5 bit/s/Hz [read off]; DAB equals MRT up to about 10 dB SNR and approaches zero-distortion precoding at high SNR. SNR is varied at stated normalisation rho_tot; MRT gets no back-off in this figure as described.
- Fig. 5 (B = 32, U = 4, rho_tot fixed at 43 dBm), median sum rates [read off]: at 25 dB SNR, MRT 13, ZF 29, DAB 32.6 bit/c.u.; at -15 dB SNR, ZF 1.6, MRT 4.9, DAB 5.3.
- Fig. 6 (43 dBm, 18 dB SNR), perfect channel knowledge, medians [read off]: U = 8, ZF about 49, DAB about 55; U = 2, about 1 bit apart. Imperfect knowledge costs both about 5 % (U = 2) and 20 % (U = 8) at CDF = 0.9 (text, p. 23).
- Fig. 7 (B = 32, U = 4, N0 = -85 dBm), average sum rate [read off from 400 dpi enlargement, about +/-0.2]:

| total power | MRT | ZF | DAB | DAB - ZF |
|---|---|---|---|---|
| 5 dBm | 3.2 | 0.8 | 3.4 | 2.6 (0.2 over MRT) |
| 20 dBm | 9.1 | 9.1 | 12.9 | 3.8 |
| 30 dBm | 12.6 | 20.9 | 24.3 | 3.4 |
| 45 dBm, full power | 11.8 | 21.4 | 27.9 | 6.5 |
| 45 dBm, power control | 13.9 | 31.7 | 33.6 | 1.9 (about 6 %) |

  Printed in the text (p. 24): maxima at 38.2 dBm (MRT), 39.7 dBm (ZF), 40.5 dBm (DAB). So DAB's own best power is only 0.8 dB above ZF's.
- Fig. 8 (B = 64, U = 4, R_0 = 35 bit/c.u.), median consumed power [read off]: EE-DAB 42.4, DAB scaled 42.9, ZF scaled 43.2 dBm; about 0.8 dB between EE-DAB and ZF.
- Fig. 10 (B = 16, U = 1, LoS, DAB with (34)), in-band level to shoulder at the band edge [read off]: about 49, 44, 38 dB for rho_max,b = 21, 24, 27 dBm.

[reader] Three interpretive points.
(a) DAB's lead over ZF at low and medium power cannot come from distortion. With uniform per-antenna power and signals in sqrt(W), the per-antenna signal-to-distortion ratio of this polynomial is about 72 dB at 20 dBm total and 52 dB at 30 dBm. The 3-4 bit lead there is the ordinary gain of a sum-rate-optimised precoder over ZF/MRT. The 1.9 bit lead at the best power therefore mixes that ordinary gain with the benefit of distortion awareness, and the paper contains no baseline that separates them.
(b) Simulation of eq. (45) with the stated OFDM numerology (script psd.py) reproduces the shoulders of Fig. 10 (49.5 / 44.6 / 39.4 dB) if mean power per antenna is rho_max,b x 300/1024, and gives 40.6 / 35.2 / 29.5 dB if it equals rho_max,b. The figure's power normalisation is thus not what a literal reading of (34) gives. Adjacent-channel ratio (equal-width neighbour) is about 54 / 49 / 44 dB or 45 / 40 / 34 dB respectively: in both cases far better than 24 dB.
(c) Hence the Fig. 7 optimum (about 25 dBm per antenna) lies well inside a 24 dB leakage limit for this polynomial; it is set by in-band distortion at about 8 bit/c.u. per user, a high-rate regime.

## 7. Claim by claim

**A. partial.** Per-element nonlinear amplifiers, Bussgang covariance model, SINDR and a per-antenna limit on output power that is linked qualitatively to spectral regrowth are all present for linear precoding. Missing: sensing, constant envelope, saturating model, and a derivation of the limit from a leakage requirement (rho_max,b is simply swept).
Quote (Fig. 10 caption, p. 26): "By controlling ρmax,b, we can bound the spectral regrowth within a given mask limit."

**B. partial.** Only the ingredient: total output covariance is written as useful part plus distortion covariance, and output power includes both. No ideal-amplifier bound, no dual certificate, no upper bound on DAB; the "lower bound" is on the rate of a given precoder.
Quote (Sec. V, p. 17): "Due to the non-convexity of the problem, Algorithm 1 does not provide global optimality guarantees, i.e., it can return a local maximum."

**C. partial.** Same question (aware versus unaware linear precoder), different metric and constraint: rate, total power, no emission limit. The headline is the opposite sign (considerable gains), but it agrees with C in the noise-limited region, where awareness is said to be unnecessary, and the gain shrinks from 6.5 to 1.9 bit/c.u. at 45 dBm once ZF picks its power (Fig. 7). C must be worded with its regime (emission limit, low/medium rate) and its baseline (optimised unaware precoder with best back-off) to avoid apparent contradiction.
Quote (Sec. VII-B, p. 22): "at low SNR (i.e., SNRavg = −15 dB), the thermal noise dominates the nonlinear distortion. As a result, dealing with distortion is not necessary and the DAB precoder converges to the MRT precoder"

**D. none.** No constant-envelope transmission, no leakage ratio, no comparison of AM/AM curves.

**E. none.** No clipping, filtering or crest-factor reduction.

**F. partial.** Minimises PA consumption with fixed amplifiers under a square-root efficiency model, for linear precoders only. No comparison with constant envelope and no discussion of alternative definitions of equal DC power.
Quote (Sec. II-C, p. 7): "the consumed power is proportional to the square root of the output power"

**G. none.** Total and per-antenna constraints are both used, but in different problems; their loss against each other is not evaluated, nor any dependence on angular separation; linear array only.

**H. none.** Simulation only. (Eq. (4) rests on measurements by others, [28].)

## 8. Answers to the specific questions

1. **How is the per-antenna limit enforced?** As the inequality (34) on mean output power of each PA. After each gradient step, only rows of P whose antenna violates (34) are rescaled by a scalar found from E[|f(alpha x_b)|^2] = rho_max,b ("occasional normalization", eq. (36), p. 18). It applies only in Sec. VI (EE-DAB, Fig. 8, Fig. 9b) and Sec. VII-F (Fig. 10). The main spectral-efficiency comparisons (Figs. 5-7) have a total-power constraint only.
2. **Is the unaware baseline given its best back-off?** In Figs. 5 and 6: no; both run at 43 dBm, which is 3.3 dB above the ZF optimum of 39.7 dBm reported for Fig. 7 (same PA, B; U = 4). In Fig. 7 with power control: yes, ZF and MRT each pick the best total power up to rho_tot,max (p. 23). In Fig. 8, ZF is scaled in total power to reach R_0; no per-antenna limit is stated for this baseline. But the baselines are ZF and MRT, not an optimised unaware precoder.
3. **How large is the gain, and where?** With best power for both: about 1.9 bit/c.u. sum rate (33.6 against 31.7, about 6 %) for B = 32, U = 4 [read off Fig. 7]. At fixed 45 dBm: 6.5 bit/c.u.; at fixed 43 dBm and 25 dB SNR: median about 3.6 bit/c.u. (Fig. 5). At low SNR it converges to MRT. Consumed power: about 0.8 dB at the median (EE-DAB against ZF, Fig. 8). Part of each gain over ZF is not due to distortion awareness [reader, Sec. 6 (a)].
4. **Out-of-band or adjacent-channel constraint?** None in the optimisation. Regrowth is only plotted for three values of rho_max,b (Fig. 10); explicit inclusion is left to future work (p. 27).
5. **Bound on the gain?** No. Only the trivial one-sided statement that DAB is not worse than its ZF/MRT initialisations (p. 17).

## 9. What the authors leave open

- Out-of-band emission in the design: "It is indeed possible to generalize the proposed precoder optimization framework to account explicitly for out-of-band emission on top of in-band distortion. A detailed study of this more general framework is left for future work." (Sec. VII-F, p. 27)
- Memory effects: "the analysis of their impact on precoder design is left for future studies" (Sec. II-B, p. 6).
- Global optimality and algorithm speed: the aim is to show the gain "rather than proposing an optimal transmission scheme" (Sec. V, p. 17).

## 10. What the study can reuse

- Test case for the Bussgang covariance code: eqs. (23)-(24) with beta_1 = 1, beta_3 = -0.049 - 0.023j; and the zero-distortion precoder (28) with Table I, which must give zero distortion towards the user and about 25 dB array-gain loss.
- Aware-precoder benchmark: projected gradient ascent with MRT/ZF (and the study's unaware optimum) among the initialisations, so that "aware is never worse than unaware" holds by construction; per-row rescaling (36) for the per-element limit.
- Benchmark to discuss next to finding C: Fig. 7 with power control (1.9 bit/c.u., about 6 %), and the shrinkage from 6.5 to 1.9 bit/c.u. when the baseline picks its power.
- Motivation: the future-work sentence of p. 27 on out-of-band emission.
- DC model rho_cons = sqrt(rho_tx rho_max)/eta_max, eq. (5), eta_max = 0.55, for claim F with fixed amplifiers (original source is [28], Persson, Eriksson, Larsson, IEEE Commun. Lett. 17(6), 2013).
- Way of stating rate: auxiliary-channel lower bound with Gaussian codebook and nearest-neighbour decoding (p. 9).
- Warning: do not reuse eq. (19) for order above three (Sec. 5), nor absolute levels of Fig. 10 (Sec. 6 (b)).

## 11. Keyword scans

Case-insensitive substring search in the full text (line-break hyphens joined), body / reference list:

- Sensing: sensing 0/0, radar 0/0, isac 0/0, illuminat 0/0, target 0/0, beampattern 0/0, satellite 0/0.
- Emission: aclr 0/0, acpr 0/0, leakage 0/0, 3gpp 0/0, adjacent 1/0 ("adjacent bands", p. 26), mask 1/0 (Fig. 10 caption), out-of-band 9/3, spectral regrowth 6/0.
- Waveform: constant envelope and constant-envelope 0/0, envelope 0/0, symbol-level 0/0, clipping 0/0, crest 0/0, papr 0/0, peak-to-average 0/0, filter 0/0, pulse shap 0/0, root-raised 0/0, ofdm 1/1.
- Amplifier: rapp 0/1 (author name Rappaport), saleh 0/0, limiter 0/0, saturat 1/1 (body: rate "saturates"), polynomial 6/0.
- Drive: back-off, backoff, back off 0/0; power control 9/1; power scaling 2/0.
- Bounds: upper bound and upper-bound 0/0, lower bound 6/0 (all on rate), semidefinite 0/0, sdp 0/0, certificate 0/0, kkt 0/0, relax 0/0, positive semi 0/0, ideal 0/1, dual 3/4 (all "individual"/"residual" type substrings, checked by reading), global 2/1.
- Baselines: mmse 0/0, regulariz 0/0, waterfill and water-fill 0/0.
- Geometry: planar 0/0, rectangular 0/0, angular separation 0/0.
- Hardware tests: testbed 0/0, software-defined 0/0, measured 1/0 ("measured in bits per joule"), measurement 1/0 (measurements in [28]), experiment 1/0 ("numerical experiments").
- Power: dc power 0/0, consumed power 17/0.
