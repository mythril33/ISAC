# n25_zhuoran2026 - reading record

## 1. Citation as verified
Zhuoran Li, Osamu Muta, Haris Gacanin, "Joint Optimization of Antenna Partitioning and Distortion-Aware Precoding for Massive MIMO-OFDM with Peak Cancellation and In-Band Distortion Compensation", arXiv:2611.18405v1 [eess.SP], 13 November 2026, 13 pages (references on p. 13). DOI 10.48550/arxiv.2611.18405. Preprint: "This work has been submitted to the IEEE for possible publication" (p. 1; same in the arXiv comment field).
- Verified through the arXiv API (id_list=2611.18405): title, three authors, date and category match; v1 is the version served. OpenAlex holds the same title under the DOI (W7234202369, 2026).
- Crossref title query (5 best results inspected): no published version of this work among them; it returns the group's earlier papers, e.g. [7] 10.1109/vtc2025-fall65116.2025.11310214, [6] 10.1109/access.2020.2986280, [9] 10.23919/transcom.2026ebp3083. This is not proof that none exists.

## 2. What was read
Read level: full. Source <scratch>/c3read/papers/n25_zhuoran2026/p.pdf (text q.txt). The whole extracted text, pp. 1-13 with references, was read; pp. 2-13 were also viewed as page images, so all equations, tables and figures were checked on the page. Nothing was left out. Values marked "by eye" are read from a plotted curve. The cited earlier papers ([4]-[9]) were not read here; what is said of them is what this paper says.

## 3. System model
- Array and channel: base station with a uniform planar array of M antennas, split into Md data antennas and Me compensation antennas, M = Md + Me, all active (Sec. III-A, p. 2; Sec. IV, p. 4). Multipath channel per subcarrier, eqs. (1)-(3). Simulated: 10 x 10, half-wavelength spacing, frequency-selective NLOS, 6 equal-power taps, 16 rays per tap, perfect channel knowledge, no large-scale attenuation (Sec. VII-A, Table II, p. 9). Terrestrial-type model; carrier frequency not stated.
- Users and streams: U single-antenna users, one stream each; U = 10 (Table II).
- Sensing: none. Communication only.
- Waveform: OFDM, block-level linear precoding (scalar regularised zero forcing (RZF), eqs. (4)-(5)); 512-point DFT, 64 occupied subcarriers (oversampling 8), 64-QAM, cyclic prefix 128.
- Processing chain (Fig. 1, p. 3): data precoding -> IDFT -> peak cancellation (PC) per data antenna -> CP -> amplifier. The PC signal d is passed through the data channel, precoded and sent with opposite sign from the separate compensation antennas: z = -We Hd d (eq. (11)). Received signal eq. (14); compensation residual (I - He We) Hd d (eq. (15)).
- PC: pulses -A_p e^{j theta} g'[n - n_i] (eq. (6)), with g' a circular sinc kernel band-limited to the occupied subcarriers, are added at samples above the threshold Ath (eqs. (6)-(8), p. 3). The cancellation signal is therefore confined to the occupied subcarriers: the PC stage itself creates in-band distortion only. This is the counterpart of "clip and filter".

## 4. Constraints and hardware
- Power constraint: TOTAL, at the amplifier INPUT, inequality: "Pd(theta) + Pe(theta) <= Pmax" (eq. (43e), problem (P0), p. 7), Pd and Pe being the PA-input powers of the data and compensation branches. The data precoder is normalised with equality before PC: sum_l tr(Cx[l]) = Pmax (eq. (45), p. 7). The compensation power is capped at Pcth = Pmax - Pd through the factor alpha_e (eq. (16), p. 4; Sec. VI-B, p. 7), applied only after the design point has been selected; during the search alpha_e = 1 and (P1), eq. (48), has no explicit power constraint.
- No per-antenna power constraint. Per-antenna power enters only as the resulting input back-off: "The actual input power, and therefore the effective back-off, can differ between antennas" (Sec. VII-A, p. 9). No constraint on, or value of, radiated (output) power.
- Amplifier model: memoryless Rapp, no AM/PM, one per RF chain: g(r) = A r [1 + (r/rmax)^(2p)]^(-1/(2p)) (eq. (33), p. 6), A = 1. Simulated smoothness p = 200 (Table II, p. 9), which the authors call a "near-soft-limiting PA" (p. 11). Same law as the study's, but practically an ideal limiter, not smoothness 2.
- Back-off: per-antenna input back-off xi_m = rmax^2 / sigma_v,m^2 (eqs. (34), (44)). Nominal value FIXED at 4 dB relative to a common reference Pavr = 1 (Table II, Sec. VII-A). Not swept; the per-antenna effective value follows from the design. PC threshold also FIXED, 3 dB relative to the data signal power reference (Table II), "chosen below and close to the PA saturation-reference amplitude" (Sec. VI-B, p. 7). The general problem (P0) would let Ath vary (eq. (43c)), but it is not solved.
- Emission / adjacent channel: none. The adjacent-channel leakage ratio (ACLR) appears only in a description of the group's earlier paper [5] (Sec. II, p. 2), and the paper departs from it: "Unlike [5], which derived the PC threshold from EVM and ACLR limits, we fix the threshold as described in Section VI-B" (Sec. III-D, p. 3). No spectrum or leakage result is shown for the transmitted signal. In the model the out-of-band part of the PA error is put into the occupied band: "The PA allocation additionally assigns all modeled distortion power to the occupied band" (Sec. V-A, p. 5).
- DC power or efficiency: none; one motivating sentence that more back-off "reduces power efficiency" (Sec. I, p. 1).

## 5. Metrics and design method
- Communication metric: per-user, per-subcarrier signal-to-interference-plus-distortion-and-noise ratio (SIDNR), eqs. (38), (40); sum of log2(1 + SIDNR) (eq. (41)); average spectral efficiency (eqs. (42), (61)); 64-QAM bit error rate (BER). Waveform-measured SIDNR, eq. (60).
- Sensing metric: none.
- Distortion is noise throughout. The PC term uses the covariance of the whole cancellation signal d = (c_pc - 1) x + eta (eq. (29)), including its signal-correlated part, relative to the nominal response beta_uu s_u (eq. (38)); the PA term uses the raw error g(r) - r (eq. (35)), not the uncorrelated Bussgang residual. Gain compression is therefore counted as distortion. This is stricter than the Bussgang convention in which the gain is taken out.
- Covariance model (Sec. V, pp. 4-6): Gaussian per-antenna input; PC gain and power in closed form, eq. (30): c_pc ~ 1 - [Si(2 pi)/sqrt(3 pi)] (gamma e^{-gamma^2} + sqrt(pi) erfc(gamma)), sigma_pc^2 ~ [pi sigma_x^2/(2 sqrt 3)] erfc(gamma), gamma = Ath/sigma_x (from Song and Ochiai [4]); PA error power by a one-dimensional integral, eq. (35). Spatial structure is a "precoder-guided correlation proxy": the correlation matrix of W Upsilon W^H (eqs. (24)-(26)). This is an assumed structure, not a term-by-term series (Hermite) result; the numerical choice of the weighting matrices Upsilon is not given. Cross-correlation of PA distortion between the two branches is neglected (eq. (27)); interference, PC error and PA error are taken as pairwise uncorrelated (p. 6).
- Design problem solved (P1), eq. (48): maximise the rate metric over the compensation set Me and the scalar lambda_e. Data precoder fixed to zero forcing, lambda_d = 0; data-branch PA distortion is dropped from the design metric (eq. (46)) but kept in the waveform evaluation. "Distortion-aware" thus means: one regularisation scalar and the antenna partition.
- Method: logarithmic grid over lambda_e (Algorithm 1); relaxation of the binary antenna roles, penalised projected gradient with backtracking, rounding to the K largest entries, search over K (Algorithm 2); refinement of 5 candidates with sample covariances from generated waveforms (eq. (59)).
- Guarantees: only "a non-decreasing F_mu during the q-update" (p. 8). No global optimality, no stationary-point statement, no performance bound.

## 6. Baselines and main results (all simulation; 200 channel trials, 20 OFDM symbols each)
- Baselines: Random Partition (K = 30); Outer Placement (K = 30, zero-forcing compensation, from [8]); Iterative Compensation over the full array (11 rounds); Proposed lambda Sweep (fixed K = 30, optimised lambda_e); Proposed Full (K from 25 to 35).
- BER at Es/N0 = 60 dB (Table III, p. 12; Fig. 5): Proposed Full 2.2e-5; lambda Sweep 5.8e-4; Outer Placement 3.1e-3; iterative 8.3e-3 (11 rounds), 4.7e-3 (30 rounds).
- Spectral efficiency per user at 60 dB (Fig. 10, p. 11 text): Proposed Full 13.4, lambda Sweep 11.5, Outer Placement 11.3 bit/s/Hz; the partition adds "approximately 16%" over lambda Sweep. By eye, at 30 and 40 dB lambda Sweep and Outer Placement coincide (about 5 and 8 bit/s/Hz) and Iterative Compensation is the best scheme at both points.
- Median per-user SIDNR at 60 dB (Fig. 6): near 40 dB for Proposed Full, about 34 dB for the two structured fixed-partition schemes.
- Model check (Fig. 4): analytical SIDNR tracks the measured one at low to moderate SIDNR; "increasing scatter and an optimistic bias for some high-SIDNR records" (p. 11).
- Selected K: at 30 dB, K = 25 in 37.5 % and K = 30 in 60 % of trials; at 60 dB, 28 to 35 (Fig. 9, 40 trials). At 60 dB the boundary elements are preferred, at 30 dB the interior (Fig. 8).
- Runtime (Table III): Outer 13.00 s, lambda Sweep 17.59 s, Proposed Full 102.56 s, iterative 11 rounds 123.99 s.
- What is absent from the comparison: a purely linear precoder without PC and with larger back-off. "w/o PAPR reduction" is a curve only in the amplitude statistics of Fig. 2, not in any BER, SIDNR or rate figure. The paper therefore does not show what PC gains over back-off.

## 7. Claim by claim
- A. partial. Shared ingredient: linear precoding through one memoryless Rapp amplifier per element, with a Gaussian-input covariance model of clipping-type and amplifier distortion leading to a per-user SIDNR. Missing: sensing, constant envelope, output-power accounting, and any drive limit derived from leakage (threshold and nominal back-off are fixed numbers).
  Quote (Abstract, p. 1): "we derive a covariance-based analytical model of PC and PA distortion to predict the per-user, per-subcarrier signal-to-interference-plus-distortion-and-noise ratio (SIDNR)."
  Quote (Sec. III-D, p. 3): "Unlike [5], which derived the PC threshold from EVM and ACLR limits, we fix the threshold as described in Section VI-B."
- B. none. No bound on any transmit scheme; the "bound" hits are a majorisation step (p. 8), complexity orders (p. 13) and the word "boundary".
- C. partial (weak, indirect). A design that weighs amplifier distortion (lambda Sweep) is compared with a zero-forcing compensation baseline: the spectral-efficiency gain is small even at 60 dB (11.5 against 11.3) and by eye not visible at 30-40 dB, the same direction as C. But the setting is a compensation branch, the metric is rate, the back-off of the baseline is not optimised, there is no emission limit, and with the partition also optimised a clear gain is reported at high Es/N0, limited by distortion. The authors do not state a "no gain" finding.
  Quote (Sec. VII-C, p. 11): "Proposed Full achieves approximately 13.4 bit/s/Hz per user, compared with 11.5 for Proposed lambda Sweep and 11.3 for Outer Placement." (symbol lambda written out)
- D. none. No constant-envelope signal, no output-power ratio, no leakage limit.
- E. partial. The processing is the same class as the study's clipped linear baseline: linear precoding, peak reduction with an in-band-only cancellation signal, then a Rapp amplifier, with distortion counted at the users. It is not compared with constant envelope, nor with back-off alone, and no illumination or output-power result exists. It goes beyond the study's baseline by cancelling the clipping distortion at the users from reserved antennas.
  Quote (Sec. I, p. 1): "stronger peak suppression introduces greater in-band distortion [4], [5]. In mMIMO, this distortion can be mitigated at the users by exploiting the spatial redundancy of the array [3]."
- F. none. No DC power or amplifier efficiency model.
- G. none. Planar array, but no per-element power limit, no sensing direction, no comparison of power constraints.
- H. none. Simulation only; "measured" means waveform-simulated.

Overall: a neighbour of the clipped linear baseline and of the covariance model, not of the study's findings. No claim is anticipated or substantially overlapped. It is not irrelevant (it is a recent citation for peak cancellation with distortion compensation), but its risk to the study is low, as the search stage said.

## 8. Answers to the specific questions
- Power constraint: total PA-input power, inequality, eq. (43e); equality normalisation of the pre-PC data signal, eq. (45); cap on the compensation branch, eq. (16). No per-antenna constraint.
- Amplifier model: Rapp, eq. (33), p = 200, no AM/PM, one per RF chain.
- Emission or back-off rule: no emission rule. Nominal input back-off fixed at 4 dB, PC threshold fixed at 3 dB (Table II).
- Sensing metric: none.
- Bound on the gain of distortion-aware design: not contained.
- Emission-derived drive limit: not contained here; attributed to [5] (Kageyama, Muta, Gacanin, IEEE Trans. Veh. Technol. 69(6), 6230-6241, 2020), where ACLR and EVM limits set the PC threshold (Sec. II, p. 2). That paper is the one to read for claims A and E.
- Constant envelope against backed-off or clipped linear transmission through an amplifier model: not contained. Clipped linear schemes are compared only with each other.

## 9. What the authors leave open
- No future-work statement (word "future": 0 hits).
- Gaussian-input model: "This shows the limitation of the current Gaussian-input approximation used in the analytical PA model." (Sec. VII-C, p. 11); it can "consequently overestimate the SIDNR" (p. 11).
- "This cross-branch decorrelation is an additional approximation." (Sec. V-A, p. 5)
- "The practical design metric neglects additional data-branch PA distortion in the considered operating regime" (Sec. VIII, p. 13).
- "These gains come with additional partition-search cost" (Sec. VIII, p. 13).
- Threshold optimisation is set aside: fixing it "avoids an additional search over the PC threshold" (Sec. VI-B, p. 7).

## 10. What the study can reuse
- Closed-form gain and power of peak cancellation, eq. (30) with (28), (29), (31) (origin: Song and Ochiai [4], IEEE Trans. Commun. 64(1), 261-270, 2016): an analytical cross-check of the clipped linear baseline. Evaluated here at a 3 dB threshold: c_pc = 0.874, cancellation power 0.0415 sigma_x^2, useful-to-uncorrelated-residual ratio 14.8 dB (own calculation, script <scratch>/c3read/scripts/n25_zhuoran2026/num.py). These hold for the long-sinc approximation; check against [4] before use.
- Test point: Rapp p = 200, input back-off 4 dB, Gaussian input. Own evaluation of eq. (35): raw error -19.6 dB relative to the input power; for smoothness 2 at the same back-off -16.3 dB (script pa.py in the same directory).
- Caution on the Gaussian assumption for signals after peak reduction or compensation (p. 11): supports checking the covariance model by waveform simulation at high SINDR.
- Presentation: predicted against measured SIDNR scatter with sample-covariance and analytical-covariance points separated (Fig. 4) is a clear way to validate a covariance model.
- As a citation: the worse in-band distortion of clipped linear transmission (claim E) can be lowered at the users with reserved antennas, so the study's plain clip-and-filter result is not the best a clipped linear design can do at high rates. The price is array gain and compensation power; no leakage result is given.
- Differences to state if cited: p = 200 against 2, NLOS OFDM against line-of-sight single carrier, input-referred total power against per-element output power, raw error against Bussgang residual.

## 11. Keyword scans
Script scripts/n25_zhuoran2026/scan.py and ctx.py on q.txt: case-insensitive, spaces, line breaks and hyphens removed. Counts are whole text (with references).
- Zero hits: sensing, radar, illuminat, beampattern, target, constant envelope, constant modulus, symbol level, spectral mask, emission, 38.104, 38.108, 3gpp, obo, output back(-off), output power, per element, dc power, consum, drain, class b, certificate, stationary, hermite, saleh, polynomial, predistort, dpd, root raised, single carrier, measurement, testbed, software defined, future, unaware.
- Hits checked in context: aclr 3 (p. 2, p. 3, ref. [5]); adjacent channel 1 and leakage 1 (p. 2, on [5]); out of band 2 (p. 1; p. 2 on [5]); evm 3 (same places and ref. [5]); back off 3 and ibo 8 (eqs. (34), (44), Table II, text); clip 4 (p. 2 on [13], [14]; ref. [14]); satellite 1 (only the venue name of ref. [21]); isac 1 ("is accepted", p. 8); leo 1 (letters across words, no "LEO"); line of sight 1 and nlos 2 (all "non-line-of-sight"); bound 9 (see B); dual 15 (all "residual" or "individual"); semidefinite 2 (positive semidefinite matrices, p. 5); global 1 (p. 8, majoriser); experiment 2 (simulation comparison and runtime); limitation 2 (p. 11); power efficiency 1 (p. 1).
