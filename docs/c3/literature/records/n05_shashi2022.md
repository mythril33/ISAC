# n05_shashi2022: Kant et al., EVM mitigation with PAPR and ACLR constraints (TOP-ADMM)

**Verdict in one line.** Peripheral to the study. It is a crest-factor-reduction (CFR) algorithm paper for a terrestrial MIMO-OFDM downlink with an explicit per-antenna leakage constraint. It has no amplifier model, no constant-envelope waveform, no sensing and no drive limit. It is relevant only as background for the baseline family of claim E (clipping and filtering after linear precoding). It contains none of claims A to F.

## 1. Citation as verified
- Shashi Kant, Mats Bengtsson, Gabor Fodor, Bo Göransson, Carlo Fischione, "EVM Mitigation With PAPR and ACLR Constraints in Large-Scale MIMO-OFDM Using TOP-ADMM", IEEE Transactions on Wireless Communications, vol. 21, no. 11, pp. 9460-9481, November 2022. DOI 10.1109/TWC.2022.3177136.
- arXiv:2205.12894v1, 25 May 2022, 21 pages. The arXiv API returned v1 as the current version. arXiv comment: "Accepted to IEEE Transactions in Wireless Communications (TWC). This version fixes some typographical errors that may exist in the early access version of IEEE TWC".
- Verified through the Crossref record (title, authors, volume, issue, pages, DOI), OpenAlex (same bibliographic data, closed access at the publisher) and the arXiv API (title, authors, comment). The key uses the first author's given name; the family name is Kant.
- Conference precursor (named by the authors, p. 1 footnote and ref. [1]; not read): "Robust PAPR reduction in large-scale MIMO-OFDM using three-operator ADMM-type techniques", Asilomar 2021, pp. 616-622.

## 2. What was read
- Read level: **full**. The whole extracted text of the arXiv v1 PDF, pages 1 to 21 (Sections I to VI, Appendix A, references), was read. Pages 6-9 and 13-19 were also viewed as page images (metrics, problems P0 to P4, all result figures).
- Source: <scratch>/c3read/papers/n05_shashi2022/p.pdf (sha256 d21f86be6eaa054ecac56b41e33f0f68717ab17ca0adad0179cd33f34bf1d756); text p.txt (layout) and raw.txt (reading order, used for scans).
- Not read: the publisher's version; references [1], [19], [35], [46]. All page numbers below are arXiv v1 pages.

## 3. System model
- Terrestrial base station with N_T transmit antennas and digital precoding; MIMO-OFDM downlink; SU-MIMO or MU-MIMO; N_L <= min{N_T, N_R} spatial layers (Sec. III-A, p. 4; Fig. 1, p. 5).
- Simulated: N_T in {2, 4, ..., 256} (typical 64), N_R = 2 or 4, fixed rank 2 or 4, 256QAM, 15 kHz subcarrier spacing, 20 MHz, 1200 active subcarriers (Table II, p. 12; "typical" setup Sec. V-B, p. 13).
- Channel: tapped-delay-line models TDL-D (line of sight plus scattering, K-factor 9, 30 ns, high-like spatial correlation, "Test 1") and TDL-A (non line of sight, 300 ns, low-like correlation, "Test 2"); noisy channel estimate at the base station with estimation SNR 5 dB; CSI delay 1 ms (Table II, p. 12). No array geometry or steering directions are defined.
- Precoder: linear regularised zero forcing (alpha = 0.001) computed first; CFR is applied to the precoded block afterwards (Fig. 1, p. 5; Sec. V-B, p. 13).
- Sensing model: none.
- Waveform: cyclic-prefix OFDM; the optimisation variable is the whole frequency-domain block X-bar in C^(N_T x lK) of one OFDM symbol, l-times oversampled (eq. (1), p. 5; eq. (11a), p. 7). It is thus a data-dependent, block-level non-linear correction added after a linear precoder. The value of l was not found in the text or in Table II.

## 4. Constraints and hardware
- **Power constraint.** No power constraint appears in the optimisation problems P0 (eq. (11), p. 7) to P4 (eq. (22), p. 9). Power is a normalisation assumption: "we assume that the average transmit signal power for each j-th transmit antenna branch E{||X[j,:]||_2^2} is fixed, and the total signal energy per MIMO-OFDM symbol is the same before and after PAPR reduction" (Sec. III-B2(i), p. 6; mathematics transcribed). The precoder normalisation is a per-subcarrier total, ||W[k]||_F^2 = sum_s eta_s, an equality without equation number (Sec. V-B, p. 13).
- **Peak constraint**, per antenna, inequality: ||F^H X-bar^T||_inf^2 / ||F^H X-bar^T||_2^2 <= gamma_par (eq. (11b), p. 7; set P in eq. (12), p. 8). It limits the ratio peak/mean, not an absolute peak or an output power. The norms are as printed; the block-length factor of the mean is not written out.
- **Leakage constraint**, per antenna, inequality: ||X-bar[:,T_perp]||_2^2 / ||X-bar[:,T]||_2^2 <= psi_aclr (eq. (11d), p. 7; set U in eq. (13), p. 8). T_perp is the set of unused subcarriers, T the used ones; the definition is the reciprocal of the 3GPP one (Sec. III-B3, p. 6). Target psi_aclr = -50 dB, chosen so that the 45 dB minimum of 3GPP TS 38.104 is met after raised-cosine transmit windowing (p. 8; p. 13).
- The leakage constrained is that of the **digital CFR output**, before any amplifier. The leakage an amplifier would create is not computed.
- **Amplifier model: none.** Amplifiers appear only as motivation (Sec. I, p. 1; Sec. II-A, p. 2) and as blocks in Fig. 1. "Note that we do not model any additional radio hardware impairments at the transmitter and/or receiver besides the distortion generated at the transmitter by the considered PAPR reduction methods, if enabled" (Sec. V-A, p. 11).
- **Back-off: none.** The single occurrence is a remark on 1024QAM: "one might need to lower the target PAPR (or back off)" (p. 17).
- **DC power or efficiency model: none** (qualitative statements only, p. 1 and p. 2).

## 5. Metrics and design method
- Communication metrics: transmit EVM, predicted received EVM, estimated received EVM (Sec. III-B2, p. 6); instantaneous PAPR distribution; ACLR; normalised throughput with link adaptation (Fig. 15(f), p. 19). No sensing metric.
- How distortion enters: additive after linearisation, X-bar[:,k] = alpha[k] X[:,k] + eps[k], approximated by X + eps (eq. (1), p. 5). The distortion is called uncorrelated with but dependent on X, and beamformed in similar directions as the signal (p. 5). At the user it adds noise covariance H R_eps H^H (p. 5). Distortion is only harmful.
- Problem P0 (eq. (11)): minimise transmit distortion energy ||X-bar - X||_F^2 subject to PAPR (11b), received EVM per subcarrier (11c) and ACLR (11d). The solved form P3 (eq. (19)-(21), p. 9) puts the received EVM into the objective, weighted by Q[k] = H-hat^H H-hat + nu I (eq. (17)) for robustness to channel error. P4 (eq. (22)) is the convexified version with fixed denominators.
- Algorithms: TOP-ADMM (Algorithm 1, p. 10), Bregman ADMM (Algorithm 2) and Davis-Yin splitting (Algorithm 3), both p. 11. Cost per iteration O(N_T l K log(lK) + K_D N_T^2) (Table I, p. 12).
- Guarantees: convergence to a KKT point is stated for the convex problem; for the non-convex P3 it is a conjecture supported numerically (Sec. IV-C, p. 10; Appendix A, p. 20). No global optimum: "We do not know an optimal solution to problem P3 a priori" (p. 14). No performance bound: the dual function is mentioned as a lower bound but not computed (p. 9).

## 6. Baselines and main numerical results
Values marked "read" were read off a plot and are approximate; the others are printed in the paper.

Baselines: iterative clipping and filtering (ICF, ref. [4]), Bao et al. (ref. [19], channel-aware ADMM), two tone-reservation schemes (single antenna), CVX for P4 (single antenna), and unclipped OFDM ("NO CFR").

| Result | Values | Location |
|---|---|---|
| ACLR of the OFDM signal | 58.9 dB windowed, no clipping; 41.9 dB no window, no clipping; 28.9 dB no window, plain clipping at 4 dB target | Fig. 3, p. 12 |
| ACLR, single antenna, 4 dB target | ICF 52.2 dB; TOP-ADMM 49.8 dB; windowed unclipped OFDM 58.6 dB | Fig. 4(a), p. 14 |
| IPAPR at 10^-3 | unclipped 8.9, ICF 4.8, TOP-ADMM 4.2 dB (read) | Fig. 4(b), p. 14 |
| Broadcast case, transmit EVM and ACLR | TOP-ADMM P4 14.57 % / 49.6 dB; CVX P4 14.49 % / 49.7 dB; TOP-ADMM P3 16.43 % / 49.8 dB | Fig. 5, p. 14 |
| Received EVM against N_T, 2 layers | 16 % at 2 antennas, 3.3 % at 8, 2.8 % at 64 (read) | Fig. 10, p. 16 |
| IPAPR at 99.99 %, 64 antennas, 1000 iterations | ICF 4.5; TOP-ADMM 3.8; Bao 3.7 dB (read); text: Bao about 0.25 dB lower | Fig. 13(a), p. 17 |
| Transmit EVM, same case | ICF 15 %; TOP-ADMM 27 %; DYS and BADMM 31 %; Bao 49 % (read) | Fig. 13(c), p. 17 |
| Estimated received EVM, same case | ICF about 21 %; TOP-ADMM about 2.7 % (read) | Fig. 13(d), p. 17 |
| Normalised throughput | all curves nearly coincide below about 5 dB SNR; at 20 dB: no CFR 0.92, TOP-ADMM 0.88, Bao 0.80, ICF 0.73; ICF saturates at 0.79 (read) | Fig. 15(f), p. 19 |

Caution when citing:
- The text says the doubling of transmit EVM of Bao et al. "consequently penalizes the energy of the useful transmit signal by ~6 dB" (p. 17). A 6 dB rise in distortion energy is not a 6 dB loss of useful energy: with 49 % EVM the distortion is about 0.24 of the signal energy, a loss of about 1 dB at fixed total power (reader's arithmetic, not in the paper). Do not repeat the 6 dB figure as a signal loss.
- The text announces a power-spectral-density plot in Fig. 15 (p. 18) and the caption mentions ACLR; the figure in arXiv v1 has no such panel.
- "This is arguably the first work ..." (p. 19) is the authors' own claim about robust EVM mitigation algorithms, not about any topic of the study.

## 7. Claim by claim

| Claim | Level | Reason |
|---|---|---|
| A | partial | Shares one ingredient: an explicit per-antenna ACLR constraint in a multi-antenna transmit design. The constraint acts on the digital signal, not on an amplifier output, and no drive limit is derived from it. No amplifier, no constant envelope, no sensing. |
| B | partial | Contains only the elementary premise that signal and distortion share a fixed transmit power. No bound, no covariance argument, no certificate, no per-element output-power limit. |
| C | partial | Neighbouring observation only: channel-aware distortion shaping changes throughput against channel-blind clipping only at higher SNR (Fig. 15(f)). No amplifier model inside or outside the optimisation, no back-off search, no illumination. |
| D | none | No constant-envelope signal, no permitted output power, no AM/AM curve. |
| E | partial | Same baseline family: linear precoding followed by per-antenna clipping and filtering with a leakage limit, with quantified in-band distortion penalty. Not compared with constant envelope, not passed through an amplifier, no illumination metric. |
| F | none | No DC power model. |
| G | none | No comparison of per-element and total power limits; no angular separation. |
| H | none | Simulation only. |

Quotes (at most 40 words each):
- A: "this ACLR constraint is not shaping the spectrum such as the methods described in [35], [38]. However, this constraint could ensure that the minimum 3GPP requirement of 45 dB [24] is met after some spectrum shaping" (Sec. IV-B, pp. 7-8).
- B: "the total transmit power is fixed and shared by both the signal and distortion" (Sec. V-B, p. 17).
- C: "at high enough SNR, our proposed TOP-ADMM and the method in [19] will have a negligible impact on the throughput performance" (Sec. V-B, p. 18). This sentence compares the two channel-aware methods with no CFR; the low-SNR coincidence of all curves is a reading of Fig. 15(f), not a statement of the authors.
- E: "Iterative clipping and filtering [4], [5] is one of the simplest approaches, which clips the high amplitudes of the signal if above a given peak threshold while retaining the phase of the signals." (Sec. II-B3, p. 2).

## 8. Answers to the specific questions
1. **Power constraint?** None in the optimisation. Average power per antenna branch is assumed fixed and total energy per OFDM symbol is kept the same before and after CFR (p. 6). Per-antenna limits exist for the peak-to-average ratio (11b) and the leakage ratio (11d).
2. **Amplifier model?** None; stated on p. 11 (no hardware impairments besides the CFR distortion).
3. **Emission or back-off rule?** ACLR as an explicit design constraint on the digital signal (11d), -50 dB target against a 45 dB requirement (terrestrial base station, TS 38.104). No back-off rule.
4. **Sensing metric?** None.
5. **Any of claims A to F contained?** No. In particular: no bound on the gain of distortion-aware design; no drive limit derived from emission; no comparison of constant envelope with backed-off or clipped linear transmission through an amplifier model.
6. **The "medium risk" flag for claim E.** It can be lowered to low. The work makes clipping and filtering after linear precoding a standard baseline, which the study should acknowledge, and it shows a stronger baseline than plain clipping: distortion weighted by the user channels so that little of it reaches the users ("null space" is not a term of the paper; zero hits). With N_T much larger than the number of users this cuts received EVM from about 21 % (ICF) to about 2.7 % at the same 4 dB PAPR target (Fig. 13(d)). The study's statement that the clipped linear design has a worse in-band signal-to-distortion ratio therefore holds for plain clipping and filtering and should be worded so, not for all CFR.
7. **Relevant or not?** Peripheral. Cite once as a CFR reference; it does not reduce claims A to D or F.

## 9. What the authors leave open
- Convergence for the non-convex problem: "proving the conjecture is the topic of future research" (Sec. IV-C, p. 10; footnote mark 4 removed).
- Choice of the weight Q[k] without channel knowledge: "other possibilities can be explored in future work" (Sec. IV-B, p. 9).
- Stated limitation: received EVM "may not necessarily vanish entirely or become zero with very high excess spatial degrees of freedom" because of imperfect channel estimates and channel ageing (p. 16).
- Slower convergence with a stronger line-of-sight component and higher spatial correlation: "slows down for a channel with increasing Rician K-factor, i.e., LOS component, and spatial correlation" (Observation 1, p. 18).
- Not modelled and not listed as future work: a power amplifier after the CFR.

## 10. What the study can reuse
- Reference for "clipping and filtering is the common CFR practice": Sec. I, p. 1, "particularly clipping and filtering, are the most popular methods in practice".
- A leakage constraint in design form, eq. (11d)/(13), with iteration-dependent convexification (denominator from the previous iterate, p. 10), if the study wants a stronger clipped-linear baseline.
- A stronger baseline idea for claim E: CFR distortion weighted by H^H H + nu I (eqs. (17), (20)) so that it avoids the users. With 64 elements and 4 users this is applicable in principle, but Observation 1 warns of slow convergence in line of sight. Such distortion could also be steered to the sensing direction; that is an inference of this record, not in the paper.
- A sanity value: plain clipping of OFDM at a 4 dB PAPR target gives 28.9 dB ACLR without filtering (Fig. 3, p. 12). Definitions differ (all unused subcarriers, multicarrier signal, no amplifier), so it is only an order-of-magnitude comparison with the 24 dB limit.
- Contrast for the text: terrestrial target 45 dB (TS 38.104) against the study's 24 dB.
- Observation that CFR distortion is correlated across antennas and beamformed like the signal (p. 5, their refs [35], [39]-[42]).

## 11. Keyword scans
Case-insensitive, on raw.txt (whole paper with references), line-break hyphens joined, dashes replaced by spaces.
- Zero hits: constant envelope; envelope; constant modulus; symbol level; sensing; radar; ISAC; illuminat*; satellite; Rapp; Saleh; soft limiter; polynomial; memoryless; AM/AM; saturat*; Bussgang; Hermite; SINDR; certificate; upper bound; power added; drain; DC power; power constraint; per antenna; root raised; single carrier; software defined; angular; 38.108.
- Non-zero: back off 1 (p. 17 remark); lower bound 1 (dual function, not computed, p. 9); "bound" as a word start 2 (that one and "bounded set"); semidefinite 8 (relaxation in prior art, one matrix property); positive semidefinite 1 (a regularisation matrix); power amplifier 3 (introduction, measurement footnote, a reference title); PA/PAs 12 (motivation, block diagram, one implementation remark); output power 1 (motivation); power consumption 2 (motivation); total power 1 (precoder normalisation); transmit power 2; hardware impairments 1 (stated as not modelled); raised cosine 2 (transmit windowing); measure* 3 (EVM definition, 3GPP procedure footnote); line of sight 1 and LOS 11 (channel model); future 3 (two open points, one copyright notice); clipping 17; 38.104 1.
