# dong2026tcom - reading record

## 1. Citation as verified
- Haofan Dong, Ozgur B. Akan, "Performance Limits of Hardware-Constrained THz Inter-Satellite MIMO-ISAC Systems", IEEE Transactions on Communications, vol. 74, pp. 7794-7807, 2026, doi 10.1109/tcomm.2026.3686700. (The title given in the task was a paraphrase.)
- arXiv 2512.13652, v1 only (published = updated = 15 Dec 2025), 12 pages, eess.SP.
- Verified with: Crossref works record (title, authors, volume, pages, year; no issue number, no abstract), arXiv API (title, authors, version), OpenAlex W4417460431 (links DOI and arXiv number).

## 2. What was read
- Read level: FULL for arXiv v1 (12 pages, extracted text read first page to last, Abstract to biographies). Pages 2-5 and 8-11 were also viewed as page images (equations 1-23, Table I, Figs. 1-11). Equations 24-43 (pp. 6-7) were read from the extracted text only.
- NOT read: the published journal version. It differs: 14 journal pages against 12, and 32 references in Crossref against 24 in arXiv v1 (new ones include TR 38.811 and several others). Every location and every "does not" below holds for arXiv v1 only.
- OpenAlex lists a repository copy at University of Cambridge Apollo, handle 1810/402701 (not on a reachable host, not tried). Likely the accepted manuscript, unverified.

## 3. System model
- LEO-to-LEO inter-satellite link, one transmitter, one receiver (Fig. 1). ULA with N_t transmit and N_r receive elements (Sec. II-A); 64 / 64, lambda/2, steering 30 deg, 140 GHz, B = 20 GHz (Table I). (Reference configuration in Sec. II-B is another one: L_ap/lambda = 50, B/f_c = 0.067.)
- Channel: rank-1 line of sight, H = sqrt(G_path) a_r a_t^H, eq. (16). One stream: "equivalent single-flow (ESF)" (Sec. II-B). No multi-user case.
- Sensing: ranging between the two cooperating terminals by two-way time transfer, "rather than passive monostatic echo" (after eq. 33). Parameters theta = [tau, f_D]. Debris scattering is only mentioned as motivation (Sec. I). There is no separate sensing direction.
- Waveform: "dual-use ISAC waveform that embeds communication data through continuous phase modulation (CPM) on the radar chirp carrier" (Sec. II-C); appears only as a residual sideband noise density S_RSM(f). Communication rate is computed with a Gaussian-input formula (text after eq. 22), not with a constant-envelope input. Frequency-domain, block-level link budget; no symbol-level design, no pulse shape.
- Resource split: pilot / sensing fraction alpha in (0,1], constant energy E_total = P_tx T (Sec. II-D).

## 4. Constraints and hardware
- Power constraint: per-element constant envelope, equality. Text after eq. (16): x = sqrt(P_tx/N_t) [e^{j theta_1}, ..., e^{j theta_Nt}]^T with |x_n|^2 = P_tx/N_t. (The constraint itself is unnumbered; result is eq. 17.) P_tx is a free parameter swept through SNR_0 = P_tx/(N_0 B); it is not tied to an amplifier saturation level. The term "Per-PA Power Constraint (PAPC)" occurs in Sec. I; "per-PA power constraint" after eq. (27).
- Phase-only precoder theta_n = arg([a_t]_n), eq. (17).
- Amplifier model: no input-output law. A constant distortion-to-signal ratio Gamma_PA ("PA nonlinearity (EVM floor)"), added to ADC, I/Q and clock terms: Gamma_eff,total = Gamma_PA + Gamma_ADC + Gamma_IQ + Gamma_LO, eq. (10). Typical value quoted "-30 to -20 dB for class-AB amplifiers at mmWave frequencies under CE operation" (Sec. II-C, no source there). Used values: -8 dB (Low-Cost), -22 dB (Baseline, assumes digital predistortion), Table I. Gamma_PA is independent of drive level and P_tx. A generic memoryless d_n = g(|x_n|) x_n appears in the "Directional Distortion" remark (Sec. IV-C); g is never specified.
- Back-off: named once, qualitatively, in Sec. I; no value, no sweep, no optimisation.
- Emission / adjacent-channel constraint: none (scans in section 11).
- DC power / efficiency: motivation only (Sec. I). No efficiency model.

## 5. Metrics and design method
- Communication: SINR(f), eq. (21), with distortion as noise term SNR_0 G_sig(f) Gamma_eff,total in the denominator; spectral efficiency eq. (22); Jensen upper bound C_J, eqs. (23)-(24); ceiling C_sat = log2(1 + e^{-sigma_phi^2}/Gamma_eff,total), eq. (27); SNR_crit = 1/(G_sig,avg Gamma_eff,total), eq. (28); net rate (1-alpha) C_J, eq. (45).
- Sensing: ranging RMSE / BCRLB from the Whittle Fisher information, eqs. (32)-(37). Hardware distortion is NOISE for sensing too: N(f) in eq. (29) contains sigma_Gamma^2 = Gamma_eff,total P_sig,ref/B. This is the opposite of the C3 convention (distortion useful for illumination).
- Bussgang decomposition is applied to the residual PHASE NOISE factor e^{j phi} (eqs. 18-20), not to the amplifier.
- Method: closed forms plus a scan over the scalar alpha (eq. 46, "the Pareto frontier is generated via parameter scan"). No precoder optimisation. "Bounds" are the Jensen bound on rate and Cramer-Rao type bounds on ranging; there is no optimality bound over transmission schemes.

## 6. Baselines and numerical results
- No transmission-scheme baseline. Compared are hardware tiers (Ideal / SoA / Low-Cost), array sizes and bandwidths, all with the same CE phase-only transmitter.
- C_sat about 7.4 bit/s/Hz (Baseline, Gamma_eff = -22 dB) and 2.8 (Low-Cost, -7.7 dB): Table I, Sec. IV-C, Fig. 5. Times 20 GHz: 148 / 56 Gbit/s.
- Jensen gap at most 0.065 bit/s/Hz (Fig. 5). PA share of distortion budget 88.7 % (Sec. IV-C).
- SNR_crit independent of array size (slope about 0; plotted value about 4.27 dB, read from Fig. 4); RMSE slope -0.42 (text and caption of Fig. 4).
- Crossover alpha* = 0.16 (Fig. 6). Operating points (Fig. 8 / Sec. IV-D): alpha 0.05: 6.9 bit/s/Hz, 5.8 um; 0.10: 6.6, 2.6 um; 0.30: 5.1, 2.1 um.
- Better hardware: 16 % capacity gain, below 5 % sensing gain (Sec. IV-E, Fig. 10b). Diminishing return beyond Gamma_PA about -25 dB (Fig. 11).

Internal inconsistencies noticed (reader's checks; do not cite the numbers without care):
- Table I inputs do not add up to its Baseline total: -22 dB (PA) + -20 dB (I/Q) + 7-bit ADC + jitter gives -17.9 dB and C_sat = 5.94, not -22 dB and 7.4. Low-Cost does add up (-7.73 dB, 2.78). The 88.7 % PA share matches neither tier (94 % and 39 % from Table I).
- Fig. 11 puts the "Baseline" marker at Gamma_PA about -8 dB with C_sat about 7.35, while text and Table I give -8 dB as Low-Cost with 2.8.
- Fig. 10b shows Low-Cost net rates of about 6 to 8 bit/s/Hz, above the stated Low-Cost ceiling of 2.8.
- Fig. 4 legend gives RMSE slope -0.38, caption and text -0.42.
- Rate uses Gaussian input (after eq. 22) while the transmitter is constant envelope; and with |x_n| constant and one memoryless g, d_n = g(|x_n|)x_n is a fixed complex gain, which a receiver could absorb in channel estimation, so the constant-SDR ceiling does not follow from the stated memoryless model (reader's argument, not the authors').
- Some references do not match the statement they support (e.g. [10], cited for the per-PA power constraint, is about 2-bit phase-shifter quantisation; [12], cited for power efficiency, is about photonic Bragg gratings). Crossref shows the reference list was revised for publication.

## 7. Claim by claim
- A (common model with emission-derived drive limit): PARTIAL. Same broad setting (LEO, ISAC, per-element constant envelope, amplifier distortion in the SINR), but one scheme only, a drive-independent distortion constant instead of an amplifier law, and no emission limit. Quote: "A physical layer model for THz-ISL under per-element CE constraint, resolving the Gamma_eff normalization and enforcing spectral consistency for phase noise single-counting." (Sec. I, contribution 1, p. 2)
- B (bound by the ideal amplifier at equal per-element output power, dual certificate): NONE. The bounds are Jensen (eq. 23), saturation ceiling (eq. 27) and Fisher-information bounds (eqs. 32-37) for a fixed transmitter. No covariance-domain argument.
- C (no gain of amplifier-aware precoding under the emission limit): NONE. No precoder is optimised and no distortion-aware / unaware pair is compared.
- D (CE advantage equals the ratio of emission-permitted output powers): PARTIAL, only as an unquantified premise. The paper says that high-PAPR linear precoding needs back-off or suffers distortion, and concludes CE without a number. Quote: "high PAPR signals necessitate large Input Back-Off (IBO), resulting in either unacceptable power efficiency degradation [11], [12] or severe signal distortion when IBO is reduced [13]." (Sec. I, p. 1)
- E (clipped and filtered linear precoding): NONE. Clipping / crest-factor reduction does not occur.
- F (sign of the equal-DC-power comparison depends on the definition): NONE. DC power is motivation only; the paper takes for granted that CE wins under a DC budget: "mandating High Power Amplifiers (HPAs) to operate near saturation to maximize DC-to-RF conversion efficiency [8]" (Sec. I, p. 1). C3's finding F is a qualification of this kind of premise.
- G (loss of a per-element limit against angular separation): PARTIAL, only the zero-separation end point. Eq. (17): for one line-of-sight direction phase-only precoding reaches the full array gain. Quote: "demonstrating that the CE loss vanishes asymptotically for large arrays." (after eq. 17, p. 5). No second direction, no separation sweep. (Reader's note: for equal-modulus steering vectors the equality in (17) is exact for every N_t.)
- H (conducted amplifier measurement): NONE. Numerical work only.

## 8. Answers to the specific questions
1. Power constraint: per-element constant envelope, |x_n|^2 = P_tx/N_t (equality; text between eqs. 16 and 17), P_tx free.
2. Amplifier model: none as a transfer curve; constant distortion ratio Gamma_PA inside eq. (10), -8 or -22 dB (Table I).
3. Emission or back-off rule: none. Back-off is mentioned once in Sec. I; no emission quantity appears.
4. Sensing metric: ranging RMSE / Bayesian Cramer-Rao bound via Whittle Fisher information, eqs. (32)-(37), cooperative two-way ranging; hardware distortion counted as noise.
5. Bound on the gain of distortion-aware design: no. Emission-derived drive limit: no. CE against backed-off or clipped linear transmission through an amplifier model: no.
6. Constant envelope is ASSUMED, not compared. Linear schemes are dismissed in one sentence: "conventional linear MIMO precoding schemes, such as Singular Value Decomposition (SVD) or Zero-Forcing (ZF), become practically infeasible due to their inherently high Peak-to-Average Power Ratio (PAPR) [9]" (Sec. I, p. 1).

## 9. What the authors leave open
- "Extending this analysis to strongly structured waveforms remains an open direction." (Sec. IV-A, p. 8; about the Whittle approximation)
- Limitation: constant SDR "represent[s] a worst-case (fully correlated) impairment model; partial decorrelation relaxes but does not eliminate distortion-induced saturation in practical array sizes." (Sec. IV-C, p. 9)
- "alternative protocol designs may decouple these degrees of freedom" (Sec. III-C, p. 7; about alpha)
- The Baseline "should therefore be interpreted as an optimistic upper bound" (Sec. IV-A, p. 8).
- No future-work section in arXiv v1.

## 10. What the study can reuse
- Motivation: an example, in satellite ISAC, of work that adopts constant envelope as a hardware necessity without quantifying it against a backed-off linear design (Sec. I, p. 1). Say "arXiv version" when citing this.
- Contrast for the sensing convention: distortion as sensing noise (eq. 29) against distortion as useful illumination. Worth one sentence justifying the C3 convention.
- "Directional distortion" remark (Sec. IV-C): distortion follows the beam when all amplifiers see the same constant modulus. Useful as a pointer on beamformed distortion for a single stream; the C3 covariance model covers the multi-user Gaussian case. Check the caveat in section 6.
- Rate ceiling log2(1 + 1/Gamma) (eq. 27) as a way to state a distortion-limited rate.
- Not recommended: Gamma_PA values as parameters (no measurement or source, inconsistent table).

## 11. Keyword scans
Case-insensitive, on the full extracted text of arXiv v1, hyphenated line breaks joined, plus a second pass with all spaces and hyphens removed. Script: <scratch>/c3read/scripts/dong2026tcom/scan.py
- Zero hits: adjacent, aclr, acpr, leakage, out-of-band, emission, spectral mask, regrowth, 3gpp, 38.108, saleh, limiter, am/am, clip, crest, illuminat, beampattern, beam pattern, sindr, semidefinite, kkt, root-raised, multi-user, multiuser, users, interference, experiment, testbed, software-defined, amplifier-aware, distortion-aware, hardware-aware, angular separation, planar, single carrier.
- rapp: 0 hits as text; 2 in the space-free pass, produced by joining neighbouring words.
- OFDM: 0 in body, 2 in references. back-off: 1 (Sec. I). IBO: 2 (Sec. I). leak: 1 (residual sideband energy into the sensing band, Sec. II-C). polynomial: 1 ("polynomially", Sec. III-C). measure: 2 (an angle; slopes of simulated curves). covariance: 2 in the scan (one text passage is a noise covariance, Sec. II-C; the other is a heading on noise covariance, Sec. III-B). zero-forcing / SVD: 1 each (Sec. I). DPD: 9. Bussgang: 5 in body.
