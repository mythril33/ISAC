# n01_alberto2018 - reading record

## 1. Citation as verified
A. Brihuega, L. Anttila, M. Valkama, "Performance Comparison of Constant Envelope and Zero-Forcing Precoders in Multiuser Massive MIMO", 2018 IEEE Wireless Communications and Networking Conference (WCNC), April 2018, pp. 1-6, DOI 10.1109/wcnc.2018.8377384. arXiv 1804.02224v1 (6 Apr 2018, eess.SP, comment "Accepted for publication at IEEE WCNC 2018"), 6 pages.
(The first author's given name is Alberto and family name Brihuega; the key "alberto2018" uses the given name.)
Verified: arXiv API (id 1804.02224: title, authors, v1, comment), Crossref (DOI: title, authors, venue, pages, 2018-04), OpenAlex (same DOI linked to the arXiv copy).

## 2. What was read
Read level: FULL. Source: papers/n01_alberto2018/p.pdf (arXiv v1), extracted to p.txt; all 6 pages, abstract to references, read in the extracted text and again as page images (all equations and figures). The IEEE published version was not compared with the arXiv version.
Values marked "read from figure" are by eye, about +/-0.2 dB.

## 3. System model
- Terrestrial large-scale multiuser MIMO downlink, Nt antennas, K single-antenna users, Nt >> K (Sec. II, p. 2). Numerical case 24 x 4, i.e. Nt = 24, K = 4, four 16-QAM streams (Sec. III, p. 4).
- Channel: narrowband flat-fading Rayleigh, zero mean, unit variance, perfect CSI at the transmitter (Sec. II, p. 2). No array geometry is given.
- Linear reference: x = W_TX s (Eq. 1), zero forcing W = H^H (H H^H)^-1 (Eq. 3), scaled by beta (Eqs. 10-11).
- CE: symbol-level nonlinear mapping, x_n = sqrt(Pt/Nt) e^{j theta_n} (Eq. 4), re-optimised at every symbol instant (p. 3).
- Waveform: single carrier; precoded symbols are upsampled and RRC filtered (Sec. II, p. 2), filter order 33, roll-off 0.4 (Sec. III, p. 4). Upsampling factor not given. The authors state that the filtered CE signal is not exactly constant envelope (p. 2).
- Sensing: none.

## 4. Constraints and hardware
- Power constraint: "a total symbol-rate transmit sum-power constraint Pt" (Sec. II, p. 2). ZF: E{||x||^2} = trace{W W^H} = Pt (Eq. 9), EQUALITY, on the total; no per-antenna constraint on ZF. CE: ||x||^2 = Pt and |x_n| = sqrt(Pt/Nt) (Eq. 7), equality per antenna. Both are written on the precoded samples x, i.e. before RRC filter and PA, not on the PA output power.
- Two normalisations (p. 3): same transmit sum-power (different EIRP), and same EIRP (different sum-power).
- PA model: per-antenna 9th-order memoryless polynomial with odd terms b1,b3,b5,b7,b9 (Eq. 2), index n for each PA; 24 different sets from RF measurements (p. 4; footnote 1 points to the Lund University Massive MIMO testbed); clipped at large amplitude "to reflect the true saturation levels of the individual PAs" (p. 2). Coefficients, saturation powers, carrier frequency and PA type are NOT printed. Whether the coefficients are complex (AM/PM) is not stated.
- Back-off: swept, not optimised and not set by any rule. It is "the mean back-off, relative to the 1dB compression point" (p. 4), 16.5 dB down to 1.5 dB as relative transmit power goes 0 to 15 dB (Figs. 2, 3 captions).
- Emission / adjacent-channel constraint: NONE; out-of-band emission is not computed or mentioned (scan in Sec. 11). Only in-band distortion is treated.
- DC power / efficiency: no model; energy efficiency is motivation only (abstract, Sec. I).

## 5. Metrics and design method
- Communication metric: BER (16-QAM) and "Estimated SINR" at the user (Figs. 2-4). In-band PA distortion, residual MUI and thermal noise all degrade it. The SINR estimator is not defined by a formula. No achievable rate.
- Sensing metric: none.
- CE design: minimise the summed instantaneous MUI over phases (Eq. 7), Algorithm 1 = per-antenna gradient / LMS updates, Nt x M iterations. PA distortion is explicitly neglected in the design: "by neglecting the PA induced distortion in the algorithm development phase" (p. 2). Beamforming gain alpha is chosen as large as the allowed MUI permits (p. 3); 20 dB MUI suppression used (p. 4).
- Guarantees: none stated (no optimality or convergence statement, no bound). ZF is also distortion-unaware. Hence no distortion-aware design of any kind.

## 6. Baselines and numbers
- Baseline: ZF only, plus "Ideal PA Units" (fully linear PA) curves for both precoders.
- CE beamforming gain is 1.9 dB below ZF at 20 dB MUI suppression (Sec. III, p. 4); "around 2 dB" (Sec. IV).
- PAPR after RRC: CE about 3 dB, ZF up to 12 dB (Sec. III-A, Fig. 1). Read from figure at CCDF 1e-3: about 3.3 and 12.6 dB.
- Fixed EIRP (Fig. 2): ZF BER floors (read from figure: minimum about 1.3e-2 near 12 dB relative power); CE is almost on its ideal-PA curve.
- Fixed transmit power (Fig. 3): at low power ZF is better by 1.9 dB; at high power CE gain "around 5 dB" (Sec. III-C).
- SINR (Fig. 4, read from figure): CE 13.3 dB at 15 dB relative power, slope only slightly reduced; ZF fixed Tx power peaks at 8.1 dB (relative power 10 dB, mean back-off about 6.5 dB) and is 7.7 dB at 15 dB; ZF fixed EIRP peaks at 7.2 dB and is 6.9 dB at 15 dB. CE crosses ZF fixed Tx power at about 9 dB relative power, i.e. mean back-off about 7.5 dB.
- Headline: text p. 5 "at best, 5 dB above that of ZF"; abstract and Sec. IV "up to 5-6 dB". From the figure: 5.6 dB (same Tx power) and 6.4 dB (same EIRP) at 15 dB; CE at its largest tested drive against ZF at its best drive: about 5.2 dB (reader's subtraction, not stated by the authors).
- Caution about what the gain means: it is a gain in user SINR at an in-band-distortion-limited, high-drive point (1.5 dB mean back-off) with fixed noise, NOT an output power ratio or an illumination gain. It must not be compared directly with the study's 2.4 / 2.0 dB.
- Reader's observation (inference, not in the paper): Figs. 2 and 3 show the same single back-off axis, and the fixed-EIRP ZF curve in Fig. 4 is not a 1.9 dB horizontal shift of the fixed-Tx-power curve (peaks 7.2 against 8.1 dB). So the drive of ZF at fixed EIRP is unclear.

## 7. Claim by claim
- A. PARTIAL. Contains the communication half: linear and symbol-level CE streams, RRC shaping, per-element saturating PA, one SINR for both, K = 4. No sensing, no emission-derived drive limit, no covariance / Bussgang model. Quote: "we adopt measurement based nonlinear PA models in every antenna branch of the base-station" (Sec. I, p. 1).
- B. NONE. No bound, no duality, no per-element output-power argument.
- C. NONE. No distortion-aware linear precoder; both designs ignore the PA.
- D. PARTIAL. The qualitative statement that low PAPR lets CE drive the PA harder than ZF, and that this survives RRC filtering, is already here, with numbers (5-6 dB SINR). The study's actual content is absent: no leakage limit, no permitted-output-power ratio, no explanation of the gain by such a ratio, no test over AM/AM shapes. Quote: "the CE precoder allows for pushing the PA units of a large-array base-station substantially harsher towards saturation, while allowing to reach higher SINRs at the intended receivers" (Sec. I, p. 2).
- E. NONE. No crest-factor reduction. "Clipped" in the paper refers to the polynomial PA model, not to the transmit signal (pp. 2, 4). The ZF reference is unclipped, so the paper's gain is against the weaker linear baseline.
- F. PARTIAL (weak). No DC power at all; related only in that the result is reported under two normalisations and changes with them, and that the sign changes with drive. Quote: "for low transmit powers, ZF precoder outperforms CE by 1.9 dB due to the larger beamforming gain" (Sec. III-C, p. 4).
- G. NONE. No line-of-sight planar array, no per-element against total power loss, no angular separation.
- H. PARTIAL (weak). Uses PA models fitted to RF measurements, but the CE / ZF comparison itself is simulated and no permitted output power is measured. Quote: "24 different clipped 9-th order memoryless polynomial models, obtained from extensive RF measurements, are adopted" (Sec. III, p. 4).

## 8. Answers to the specific questions
- Power constraint: total symbol-rate sum-power, equality (Eqs. 7, 9); CE additionally equal modulus per antenna. ZF has no per-antenna limit.
- Amplifier model: clipped measured 9th-order memoryless polynomials, one per antenna (Eq. 2).
- Emission or back-off rule: no emission rule; back-off swept 16.5 to 1.5 dB relative to the 1 dB compression point.
- Sensing metric: none.
- Claims A to F: no bound on distortion-aware gain (B, C no); no emission-derived drive limit (A only partly); YES a direct comparison of CE with linear (ZF) transmission through a PA model at swept back-off (part of A and D); NO clipped linear transmission (E no).
- The search-stage risk "high" for D, E, A is not confirmed: D and A partial, E none. The work is relevant, not irrelevant: it must be cited as earlier work comparing CE and ZF through nonlinear PAs after RRC shaping.
- Pulse shaping: RRC, roll-off 0.4, order 33. ACLR / OOB: absent.

## 9. What the authors leave open
- "Developing CE precoders with reduced complexity is thus an important future work item for us." (Sec. II, p. 3)
- They suggest "a transmit power aware precoding approach" switching between CE at high and ZF at low power (Sec. IV, p. 6); proposed, not evaluated.
- Stated simplifications: single carrier "For mathematical tractability"; narrowband fading "For simplicity"; perfect CSI (p. 2).

## 10. Reusable for the study
- Citation for CE against ZF through measured PA models with RRC shaping; the study should state the difference: drive set by in-band SINR there, by leakage here.
- Test case: Nt = 24, K = 4, 16-QAM, roll-off 0.4, filter order 33, Rayleigh, 20 dB MUI suppression; check values: PAPR about 3 dB CE and 12 dB ZF, CE beamforming loss 1.9 dB. The SINR curves cannot be reproduced exactly (coefficients, upsampling and SINR estimator missing).
- The CE array-gain loss (1.9 dB) stated separately from the drive gain: a useful way to split a net CE advantage.
- Reporting under both equal transmit power and equal EIRP.

## 11. Keyword scans
Case-insensitive, whole text including references, after ligature normalisation and with line-end hyphens both removed and kept.
Zero hits: ACLR, ACPR, adjacent, leakage, out-of-band, out of band, OOB, mask, emission, regrowth, spectrum, oversampl, OFDM, sensing, radar, illuminat, beampattern, ISAC, satellite, crest, Bussgang, Hermite, Gaussian, bound, semidefinite, semi-definite, convex, dual, duality, distortion-aware, predistort, DPD, DC, Rapp, Saleh, correlat, line-of-sight, line of sight, planar, separation, AM/AM, AM/PM, achievable rate, sum rate, SINDR, EVM, software-defined, output power.
Non-zero: spectral 4 (all "spectral efficiency" / "spectral and energy-efficiencies"), clip 2 (both the PA model), optimal 1 (reference title only), per-antenna 1 (reference title only), capacity 1 (reference title only), covariance 2 (Eq. 8 text), angle 1 (reference title), EIRP 14, PAPR 15, sum-power 14, testbed 1 (footnote), future 1.
