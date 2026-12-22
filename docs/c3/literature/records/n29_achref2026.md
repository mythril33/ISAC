# n29_achref2026 - reading record

**Bottom line.** Marginally relevant. It is a point-to-point MIMO power-allocation paper with a soft-limiter amplifier and no sensing, array geometry, satellite, users, constant envelope, or emission constraint. It contains none of claims A to H. It is a related ingredient for A (per-element amplifier, Bussgang model) and for C (it names a regime where amplifier-unaware allocation is "near-optimal"). Two cautions before citing it: its closed forms (8) and (12) do not follow from its own integrals (7) and (11), and its baseline is a water-filling that is not backed off.

## 1. Citation as verified
- Achref Tellili, Nathaniel Paul Epperson, Mohamed Akrout, "Power Amplifier-aware Power Allocation for Noise-limited and Distortion-limited Regimes", arXiv preprint arXiv:2604.08437v1 [cs.IT], submitted 9 April 2026. DOI 10.48550/arxiv.2604.08437. 5 pages, 9 references.
- Verified on 2026-12-22 by: arXiv API (id_list=2604.08437; v1 is the only version returned, published = updated = 2026-04-09), the arXiv abstract page (submission history shows v1), and OpenAlex W7152961680 (same title and DOI, type repository, not published). Crossref returns 404 for the DOI (an arXiv DOI is not a Crossref DOI). No journal or conference version is named in these records or in the PDF.
- The short key says "achref"; Achref is the given name. Cite as Tellili et al.

## 2. What was read
- Read level: **full**. The whole extracted text, pages 1 to 5, Sections I to V, acknowledgement and references; and all 5 PDF pages viewed as images for equations and figures. Fig. 3 and Fig. 4 were enlarged to read values.
- Source: <scratch>/c3read/papers/n29_achref2026/p.pdf (text p.txt), sha256 a69888d72557b64e8aba5955117ff3d2b190174e93f9eac4a8006f4127b6955b.
- Not read: nothing omitted. No appendix, supplement or code is referred to.

## 3. System model
- Point-to-point MIMO with N_T transmit and N_R receive antennas, one independent amplifier per RF chain (Sec. III, p. 3, eq. (13)). Numerical case N_T = N_R = 32 (Sec. IV, p. 4). No multi-user model.
- Channel: matrix H, received signal (15), p. 3. Rayleigh fading varied towards multipath in Fig. 4 (Sec. IV, p. 5). The channel generation and normalisation are not specified; no array geometry is given.
- Streams: input v_T ~ CN(0, R_v(p)) with **diagonal** R_v(p) = diag(P_1..P_NT) (Sec. III-A, p. 3). So each antenna sends an independent Gaussian signal and the only design variable is the vector of per-antenna input powers. There is no precoding or beamforming matrix. The text speaks of "eigen channels" (Sec. I-B, p. 1), but the optimised variable in (18) is antenna power, not eigenmode power.
- Distortion covariance R_eta diagonal, eq. (14), justified by independent RF chains. This is consistent with the diagonal input covariance; it would not carry over to a precoded array, where the antenna signals are correlated.
- Sensing model: none. Waveform: symbol-rate memoryless model, Gaussian signals; OFDM only mentioned as motivation for the Gaussian model (Sec. II, p. 1). No pulse shaping, no spectrum.

## 4. Constraints and hardware
- **Power constraint**, eq. (18), p. 4: sum_{i=1}^{N_T} P_i <= P_total, P_i >= 0 for all i. Total power, inequality, and it applies to the amplifier **input** power (P_i = E{|v_T,i|^2}, p. 3). No per-antenna upper limit; the saturation of the amplifier acts only through the objective.
- **Amplifier model**, eq. (6), p. 2: soft limiter, "ideal hard-limiting model (a.k.a., soft-limiter)", g(r) = G r for r < V_CC/G, else V_CC. Memoryless, amplitude only (no AM/PM is used). G = 10, V_CC = 1 V in Sec. IV; V_CC = 0.5 and 1.5 V in Fig. 1. P_sat = (V_CC/G)^2, i.e. 10 mW = 10 dBm input for the Sec. IV values.
- Bussgang: alpha(P) = G erf(V_CC/(G sqrt(2P))) (8); sigma_eta^2 = P_out - |alpha|^2 P (9); P_out in (12).
- **Reader's check (own computation, script <scratch>/c3read/scripts/n29_achref2026/chk.py): (8) and (12) are not the values of the integrals (7) and (11).** With a = r_th/sqrt(P), the integral (7) gives alpha = G[1 - exp(-a^2) + (sqrt(pi)/2) a erfc(a)], and (11) gives P_out = G^2 P (1 - exp(-a^2)). The published (8) and (12) are the results for a clipped *real* Gaussian of variance P. Numbers for G = 10, V_CC = 1:

| P/P_sat (dB) | alpha, paper (8) | alpha, integral (7) | distortion, paper | distortion, integral | alpha^2 P/distortion, paper (dB) | same, integral (dB) |
|---|---|---|---|---|---|---|
| -6 | 9.540 | 9.898 | 0.00241 | 0.00042 | 19.8 | 27.7 |
| -3 | 8.422 | 9.213 | 0.0161 | 0.0076 | 13.4 | 17.5 |
| 0 | 6.827 | 7.715 | 0.0500 | 0.0369 | 9.7 | 12.1 |
| 15 | 1.411 | 1.574 | 0.276 | 0.201 | 3.6 | 5.9 |

  Fig. 1 follows (8): alpha is about 6.8 at the P_sat lines. The paper thus overstates distortion, by about 8 dB in signal-to-distortion ratio at 6 dB input back-off. The derivative (21a) is consistent with (8) (checked numerically).
- **Back-off**: neither fixed nor swept; it results from the optimisation, because the inequality in (18) lets the design use less than P_total ("spatial back-off strategy", Sec. I-B, p. 1; Fig. 2 shows the used fraction).
- **Emission or adjacent-channel constraint**: none. "Out-of-band emissions" occurs once, in the introduction (p. 1), as a consequence of nonlinearity.
- DC power or efficiency model: none. The only remark is that supply voltages V_CC could be adjusted by a control loop (Sec. III-B, p. 4).

## 5. Metrics and design method
- Communication metric: MIMO capacity expression with Gaussian input and distortion treated as (coloured) Gaussian noise, eq. (17), p. 3, bits/s/Hz. Distortion passes through H and adds to the thermal noise covariance, (16).
- Sensing metric: none.
- Method: projected gradient on the per-antenna powers with projection onto the total-power simplex by thresholding, eqs. (20)-(22), p. 4. The objective is stated to be non-convex (Sec. III-B).
- Detail: below (22), mu is chosen such that sum max(0, P_tilde_i - mu) = P_total. Taken literally for every iterate this would force full power; Fig. 2 shows utilisation far below 100 %, so the projection must be applied only when the budget is violated.
- Guarantee: "converges to a stationary point" is asserted (p. 4) without proof. No global optimality, no upper bound.
- Threshold (25), p. 4: sigma_n,th^2 = sigma_eta^2(P_avg) ||H||_F^2 / N_R, obtained by equating the traces of thermal and distortion covariance under a *uniform* reference allocation. It is a definition of a crossover point, not a bound on the gain. P_avg is not defined explicitly. (Own check: with P_total = 40 dBm, P_avg = P_total/32 and ||H||_F^2/N_R = 32 the formula gives 39.4 dBm, close to the "approx. 40 dBm" of Fig. 3; these inputs are the reader's assumption, since P_total for Fig. 3 is not stated.)

## 6. Baselines and main numerical results
- Only baseline: standard water-filling that ignores the amplifier. It is **not** the best backed-off version of a distortion-unaware allocation, so part of the reported gain is plain back-off (reader's inference: at P_total = 40 dBm a uniform split over 32 antennas is about 15 dB above P_sat, and Fig. 2 shows the aware design using a small fraction of the budget).
- Fig. 1 (p. 3): a lower V_CC compresses alpha earlier; the text claims "a simultaneous 20 dB increase in the distortion floor at moderate power levels (e.g., 0 dBm)".
- Fig. 2 (p. 5): power utilisation 100 ||p||_1/P_total against budget (-10 to 40 dBm) and noise (-100 to 50 dBm). "Above 10 dBm, power utilization decreases significantly in low-noise environments" (Sec. IV, p. 4). At 40 dBm and the lowest noise the colour scale is below 0.1 %.
- Fig. 3 (p. 5), read off a log axis (approximate): at low noise about 1000 (aware) against about 55 (standard); threshold line near 40 dBm; at 150 dBm noise about 1e-9 against about 3e-11.
- **Text and figure disagree**: the text says that beyond the threshold "both methods converge as the system becomes noise-limited" (p. 5). In Fig. 3 the curves come closest around the threshold and then separate again; at 150 dBm the aware curve is still about 30 times higher. The figure therefore does not support the statement that standard water-filling is near-optimal in the noise-limited regime at that power budget. Likely reason (reader's inference): at low SNR water-filling concentrates the budget on few antennas and drives them into saturation.
- Fig. 4 (p. 5): P_total = 40 dBm, sigma_n^2 = 1e-9, 200 time slots; aware roughly 200 to 900, standard roughly 55, channel rank between about 1 and 20.
- Stated headline: capacity gains "exceeding 100% in deep saturation" (Sec. I-B, p. 1).

## 7. Claim by claim
- **A: partial.** Shares only the per-element saturating amplifier with a Bussgang gain/distortion model in a multi-antenna transmitter. No sensing, constant envelope, common metric for both signal types, or drive limit from leakage. Quote: "In a MIMO transmitter with N_T antennas, each RF chain is equipped with an independent power amplifier." (Sec. III, p. 3).
- **B: none.** No bound of any kind; no fixed-output-power comparison, no positive-semidefinite argument, no certificate. "Dual variable" (p. 4) is the threshold of the projection (22).
- **C: partial.** States that amplifier-unaware allocation is near-optimal when thermal noise dominates and that awareness matters when distortion dominates. The setting is capacity against noise level without emission limit, baseline without optimised back-off, no illumination; and Fig. 3 does not support the near-optimality statement (Section 6). It neither contains nor contradicts C. Quote: "Noise-limited regime when σ²_n ≫ σ²_n,th when the capacity is dominated by thermal effects and classical water-filling is near-optimal." (Sec. III-C, p. 4).
- **D: none.** No constant-envelope signal, no leakage limit.
- **E: none.** Clipping appears only as the amplifier's own characteristic; no crest-factor reduction or filtering.
- **F: none.** No DC power or efficiency model.
- **G: none.** Total input-power budget only; no per-element limit compared with it, no angular separation.
- **H: none.** Simulation only.

## 8. Specific questions
1. *Power constraint?* Total input power, inequality, eq. (18), p. 4. No per-antenna limit.
2. *Amplifier model?* Soft limiter, eq. (6), p. 2, per antenna, memoryless.
3. *Emission or back-off rule?* No emission rule. Back-off is an outcome of the capacity maximisation (Fig. 2).
4. *Sensing metric?* None.
5. *Claims A to F?* None contained. No bound on the gain of distortion-aware design; no emission-derived drive limit; no comparison of constant envelope with backed-off or clipped linear transmission.
6. *Flag for C (risk low)?* Confirmed as low. The regime threshold (25) offers a loose analogy: if distortion power at the user is well below thermal noise, distortion awareness cannot help the rate much. But it is a trace crossover under uniform allocation, not a derivation that gains vanish, and the paper's own Fig. 3 shows a persisting gap because its baseline is over-driven. It should not be cited as an explanation or proof of C. The useful contrast is methodological: the paper reports large gains against a baseline without back-off, whereas C compares with the best back-off.

## 9. What the authors leave open
- No future-work statement and no limitations section.
- They concede that the crossover noise level is unusual: "a thermal noise variance of 40 dBm is significantly higher than standard communication noise floors" (Sec. IV, p. 5).
- Not addressed (reader's list): multi-user, precoded (correlated) signals, smooth AM/AM, spectrum, comparison with a backed-off baseline.

## 10. What the study can reuse
- As a recent example (2026) of large reported gains of amplifier-aware allocation over a baseline that is not backed off, to motivate the choice of a distortion-unaware baseline with the best back-off.
- The way of stating the regime: ratio of received distortion power to thermal noise, (24)-(25), could be reported for the study's operating point, with the actual (not uniform) distortion covariance.
- Do **not** reuse (8), (12), (21a), (21b); use the correct complex-Gaussian soft-limiter forms given in Section 4.
- No parameter value is worth taking over (G = 10, V_CC = 1 V are illustrative, without source).

## 11. Keyword scans
Case-insensitive on the full extracted text (references included) with line breaks and spaces removed, and a second pass with hyphens replaced by spaces.
- Zero hits: sensing, radar, illuminat, satellite, beamform, precod, per-antenna / per antenna, ACLR, adjacent, leakage, regrowth, EVM, 3GPP, mask, constant envelope (both spellings), symbol-level, crest, PAPR, Saleh, polynomial, Hermite, DC power, consumption, upper bound, certificate, semidefinite, unaware, predistort, DPD, experiment, measure, future, single-carrier, pulse, user, line-of-sight.
- Hits judged irrelevant: "isac" 2 and "rapp" 1 (only across word boundaries: "is a complex", "is achieved", "power approaches"; zero as words); "global" 1 (conference name in [6]); "efficien" 3 ("spectral efficiency" p. 1, titles of [3] and [7]); "energy" 1 (title of [3]); "array" 1 ("nonlinear array", p. 3); "dual" 2 ("residual power", p. 2; "dual variable", p. 4).
- Others: out-of-band 1 (p. 1), peak-to-average 1 (p. 1), back-off 4 (p. 1), clipp 2 (p. 2), soft-limiter 1 (p. 2), bussgang 13, near-optimal 1 (p. 4), converge 2, stationary 2, OFDM 2.
