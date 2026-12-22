# Reading record: mirabella2026

## 1. Citation as verified
- Michele Mirabella, Pasquale Di Viesti, Christos Masouros, Giorgio Matteo Vitetta, "Impairment-Aware Sensing in SETFS: Bounds, Hardware-Informed Estimation and Hardware Reuse", arXiv:2612.15339v1 [eess.SP], submitted 9 Dec 2026, 17 pages, 8 figures, 3 tables. DOI (arXiv/DataCite) 10.48550/arXiv.2612.15339.
- Verified on the arXiv API (id_list=2612.15339: title, four authors, one version v1, no journal reference and no comment field) and on OpenAlex (W7250257864, submittedVersion). A Crossref bibliographic search of the title (first 3 hits) returned no matching record. It is a preprint; no peer-reviewed version was found.
- SETFS = spectrally efficient time-frequency space modulation (a non-orthogonal, compressed form of OTFS).

## 2. What was read
- Read level: FULL. All 17 pages of extracted text, first line to last (Secs. I-VII, Appendices A-C, references).
- Also viewed as page images: pp. 2, 3, 9, 12, 13, 14 (eqs. 1-15, 44-51, Figs. 1, 4-8, Table II, Algorithm 1); Fig. 4 (right) and Fig. 6 enlarged.
- Source: arXiv PDF v1, <scratch>/c3read/papers/mirabella2026/p.pdf (text p.txt), sha256 9fadee18...eda9bd.
- Equations on the other pages were read in extracted text only. The derivations were not re-derived.

## 3. System model
- SINGLE transmit antenna ("single-antenna SETFS ISAC transceiver", Sec. II, Fig. 1). No array, no precoder across antennas.
- Users: none modelled. No communication receiver, no user channel. "Communication" is present only because the matrix C may carry pilot or information symbols (Sec. II-A).
- Sensing: receiver-side ESTIMATION of delay and Doppler of L point targets (L = 3), monostatic (transmit symbols known) or bistatic (with direct path), eqs. (7)-(10).
- Waveform: block-level multicarrier delay-Doppler waveform, eqs. (1)-(2), root-raised-cosine pulse per subband, alpha = 0.15; compression factor beta in {1, 0.9, 0.8}, beta = 1 is OTFS. M = N = 32, f_c = 5.8 GHz, Delta f = 15 kHz, T_s = 1/(N Delta f), sampling rate 128/T_s (Table I).
- Random QPSK / 16-QAM pilots (approximately Gaussian signal, Sec. III-B, Sec. V) against one designed pilot with approximately constant envelope (Sec. V, Algorithm 1).

## 4. Constraints and hardware
- Power constraint: there is NO power constraint in an optimisation. The only power rule is an ENERGY NORMALISATION (equality) of the pilot after the design: ||A_S c||^2 is scaled to E_ref = E{||A_S c_r||^2} = ||A_S||_F^2, eq. (45), Algorithm 1 step 3; and "the transmitted energy is the same for all the considered pilots" (Sec. VI, p. 10). This is energy of the samples BEFORE the amplifier (s = A_S c). The design problem (44) has a regulariser lambda ||c||^2, not a power limit.
- Amplifier: memoryless AM/AM and AM/PM operator A(.), eq. (3); Bussgang split A(u) = kappa_B u + d, eq. (4). Simulated with the RAPP model (their ref. [15]) with smoothness p_R = 2 (Table I): g(rho) = rho/[1+(rho/A_sat)^(2 p_R)]^(1/(2 p_R)) (Appendix A, text before eq. 51). This is the same law and the same smoothness as in the study. AM/PM is neglected in the Appendix A formula.
- Other impairments: transmit and receive IQ imbalance, phase noise (3GPP TR 38.803 model, B_L = 112 kHz), carrier frequency offset (Sec. II-B).
- Digital predistortion (DPD): not simulated as a linearizer. Its observation receiver is reused, so that the sensing receiver knows the true amplifier output (Sec. IV-D).
- Back-off: input back-off IBO = A_sat^2 / E{|u|^2}, eq. (5). SWEPT from 1 to 10 dB (Figs. 4, 6), fixed at 3 and 6 dB in Fig. 5 and at 6 dB in Table II. Not optimised, not derived from any requirement.
- Emission / adjacent-channel rule: NONE (scan, Sec. 11). The only "spectral leakage" sentence concerns pulse truncation (Sec. II-A).
- DC power / efficiency model: NONE (scan). "Power consumption" appears once, as a parameter of the phase-noise model, eq. (55).

## 5. Metrics and design method
- Communication metric: none evaluated. No rate, SINR or error-rate result (scan). "Spectral efficiency advantage" is only stated in the abstract.
- Sensing metric: root mean square error (RMSE) of delay/range and Doppler/velocity, compared with the Cramer-Rao bound (CRB, eq. 23), the misspecified CRB (MCRB, eqs. 27-28) and a CRB with phase noise (eq. 32). No illumination, no beampattern.
- Waveform metrics: peak-to-average power ratio (PAPR; CCDF eq. 50) and signal-to-distortion ratio SDR = |kappa_B|^2 E|u|^2 / E|d|^2 (eq. 5; closed form for a Gaussian signal with time-varying mean power, eq. 51). The SDR counts all distortion power, in band and out of band.
- How distortion enters sensing: (a) for a hardware-agnostic estimator, as a model mismatch that is correlated with the echo and gives an SNR-independent ERROR FLOOR (Sec. III-C comment 2); (b) for an estimator that observes the amplifier output, as USEFUL signal (Sec. IV-D comment 1).
- Methods: variable-projection Gauss-Newton estimator (eqs. 38-41), initialised by a modified NESCA algorithm. Pilot design: alternating projections on a regularised least-squares phase-matching cost (eq. 44, Algorithm 1; w_T = w_S = 1, lambda = 10, N_it = 200, N_rs = 5 restarts); best iterate kept.
- Guarantees: none stated for the pilot design; "optimal", "global", "convex" have zero hits. The bounds are bounds on ESTIMATION error, not on what a transmit design can gain.

## 6. Baselines and main results
Numbers from the text unless marked (read) = read off the plot by eye.
- PAPR at probability 1e-2, random pilots: 11.7 / 12.4 / 13.7 dB for beta = 1 / 0.9 / 0.8; designed pilot 4.9 / 3.9 / 4.5 dB (Sec. VI-B comments 1-2, Fig. 4 left). So the designed pilot is only APPROXIMATELY constant envelope.
- SDR at IBO 3 dB: loss of 0.8 / 2.5 dB (beta = 0.9 / 0.8) against OTFS. Designed pilot: SDR gain "approximately 13 dB for beta = 0.9" (Sec. VI-B comment 2; no IBO is named there).
- Fig. 4 right (read): beta = 1 random about 16 dB at IBO 3 dB and 32 dB at IBO 10 dB. beta = 0.9 random about 13 / 15 / 20.5 / 25 / 31 dB at IBO 1 / 3 / 6 / 8 / 10 dB. Designed pilot (beta = 0.9) about 23 / 28 / 38 / 45 dB at IBO 1 / 3 / 6 / 8 dB. The gain therefore varies from about 10 dB (IBO 1) to about 20 dB (IBO 8); 13 dB is the value near IBO 3 dB.
- Hardware-agnostic estimator, beta = 0.9: error floor for SNR >= 30 dB, 0.045 ns / 6.5 Hz at IBO 6 dB and 0.08 ns / 12 Hz at IBO 3 dB; the DPD-based estimator reaches the CRB (Fig. 5).
- Floor at IBO 6 dB: 0.023 / 0.053 / 0.10 ns for beta = 1 / 0.9 / 0.8 (Fig. 6, SNR 50 dB).
- Designed pilot lowers the floor by a factor from about 2 (beta = 0.8, IBO 1 dB) to more than 10 (beta = 0.9); beta = 0.9, IBO 1 dB: Doppler RMSE 17 -> 2.8 Hz (Fig. 6).
- Table II (beta = 0.9, SNR 50 dB; ps / Hz), PA only at IBO 6 dB: LS 49/7.0, DPD-based 3.2/0.67, CRB 3.0/0.56. PA+IQ: LS 57/22, WL-DPD 3.5/0.65.
- What the comparison does NOT charge: Fig. 6 holds SNR = 50 dB at every IBO, and SNR is defined by the received amplitudes A_l (Sec. VI), so the lower output power caused by back-off never appears as a sensing loss. The constant-envelope gain is a distortion gain at equal input power, not an output-power gain.

## 7. Claim by claim
- A (common model for linear and constant-envelope ISAC, drive limit from an adjacent-channel requirement): **partial**. Shares the per-antenna Rapp p = 2 law, the Bussgang split, SDR against IBO, and distortion counted as useful when the transmitter output is known. Missing: array, users, rate metric, illumination, any emission-derived drive limit.
  Quote: "The distortion term [...] appearing in (18) becomes part of the useful signal, so that the error floor due to the PA is removed if the observation receiver is ideal" (Sec. IV-D, comment 1, p. 8).
- B (bound on any scheme at given per-element output power; dual certificate): **none**. The work's bounds (CRB, MCRB) limit estimation error for a given signal. There is no output-power-based bound on a transmit design, no positive-semidefinite covariance argument about signal and distortion, no dual certificate.
- C (distortion-aware precoder gains no measurable illumination over best back-off): **none**. No precoder optimisation and no illumination. Do not confuse it with the work's own result: a distortion-aware RECEIVER gains a lot over an unaware one at a fixed back-off (Fig. 5, Table II). That is estimation accuracy, a different quantity, and it does not contradict C.
- D (constant-envelope advantage equals the larger permitted output power): **partial**. An almost constant-envelope waveform is compared with a Gaussian-like one through a Rapp p = 2 amplifier, for sensing. But at equal IBO (equal input power), measured as SDR and error floor, with no leakage limit; no permitted-output-power ratio and no dB value comparable with 2.4 / 2.0 dB; one amplifier curve only.
  Quote: "The designed pilot achieves a PAPR of 4.9, 3.9 and 4.5 dB for beta = 1, 0.9 and 0.8, respectively, and an SDR gain of approximately 13 dB for beta = 0.9" (Sec. VI-B, comment 2, p. 11).
- E (clipped and filtered linear precoder reaches constant-envelope illumination): **none**. No clipping, crest-factor reduction or filtering ("clip", "crest", "filtered": 0 hits). PAPR is lowered by pilot design only.
- F (sign of the comparison at equal DC power): **none**. No DC power or amplifier-efficiency model.
- G (per-element against total power loss of a planar array): **none**. Single antenna.
- H (conducted measurement on one amplifier): **none**. Simulation only.

## 8. Answers to the specific questions
- Power constraint: none in an optimisation; equality normalisation of the transmitted sample energy to that of a random pilot, eq. (45); single antenna.
- Amplifier model: Rapp AM/AM, p_R = 2 (Table I, Appendix A), inside a generic memoryless AM/AM + AM/PM operator (eq. 3), with Bussgang decomposition (eq. 4).
- Emission or back-off rule: no emission rule; IBO swept 1-10 dB, fixed at 3 or 6 dB in some results.
- Sensing metric: RMSE of delay and Doppler against CRB / MCRB; no illumination.
- Claims A to F: none is anticipated. Bound on the gain of distortion-aware design: no. Emission-derived drive limit: no. Constant envelope against backed-off linear transmission through an amplifier model: only as designed low-PAPR pilot against random pilot at equal IBO (Figs. 4, 6), single antenna, no communication, no emission limit; no clipped transmission.
- Nearest danger for the study: the authors announce symbol-level precoding and multiple antennas as future work (Sec. VII), so a follow-up of this group could come close to claims A and D.

## 9. What the authors leave open
- "Future work will concern symbol-level precoding, multiple-antenna transceivers and PAs with memory." (Sec. VII, p. 13)
- "nonlinear precoders exploiting constructively the inter-symbol and inter-carrier interference of non-orthogonal signals (e.g., see [23]) might reduce the PAPR of data-bearing SETFS symbols too" (footnote 7, p. 9).
- In a multiple-antenna transceiver the constant-envelope result holds per antenna only with an analog beamformer, "whereas digital precoding generally modifies the envelope of each antenna signal" (Sec. V, comment 2, p. 9).
- Additivity of error floors "has been verified for the considered scenario only and may not hold if the pilot is deterministic or if strong impairments are present" (Appendix C, p. 16).
- Not discussed by the authors (reader's remark): out-of-band emission at the low IBO values (1-3 dB) at which the designed pilot is shown.

## 10. What the study can reuse
- Support for "distortion is useful for sensing": Sec. IV-D comment 1 with Fig. 5 and Table II (3.2/0.67 against CRB 3.0/0.56 at IBO 6 dB) shows that a receiver which knows the amplifier OUTPUT reaches the ideal bound. Condition to copy: the receiver must know the output, not only the baseband input; an estimator that knows only the input has an error floor. The observation-receiver SNR must exceed the amplifier SDR. The study's statement "the sensing receiver knows the transmit signal" should name this.
- Precedent for the Rapp law with smoothness 2 in a 2026 ISAC paper (Table I). It is an assumption there too, not a measurement, and at 5.8 GHz.
- Test case: SDR against IBO of a Gaussian signal through Rapp p = 2 (eq. 51). Own check (script scripts/mirabella2026/sdr.py) for a stationary Gaussian signal: SDR 14.2 / 17.2 / 23.2 / 28.5 / 34.7 dB at IBO 1 / 3 / 6 / 8 / 10 dB. The paper's beta = 1 curve lies about 1 dB lower at IBO 3 dB (about 16 dB, read) and about 2 dB lower at 10 dB; the authors' model has a time-varying mean power, which lowers the SDR. So use the stationary numbers for a test, not the plotted ones.
- Way of stating a result: error floor against IBO with the ideal-hardware bound drawn as a line (Fig. 6).
- Reader's estimate, not a statement of the paper: at an SDR of about 23 dB the designed pilot needs IBO about 1 dB and the random pilot (beta = 0.9) about 7 dB (read, Fig. 4), i.e. about 6 dB difference in INPUT back-off. This must not be compared with 2.4 dB, which is an OUTPUT-power ratio at a LEAKAGE limit.

## 11. Keyword scans
Case-insensitive, on the whole text including references (line-end hyphens joined; repeated with all spaces and hyphens removed to catch lost spaces). Script: scripts/mirabella2026/scan.py.
- Zero hits: ACLR, ACPR, emission, out-of-band, spectral mask, mask, regrowth, 38.108, 38.104, in-band, regulat; non-terrestrial, array, steering, line-of-sight / line of sight; users, SINR, SINDR, sum rate, achievable rate, mutual information, capacity, bit error, error rate, error probability, throughput, EVM; illumination, beampattern; power constraint, power budget, total power, per-antenna, equal power; DC power, power-added, class B, drain, energy efficien, output power; clipping, clip, crest, tone reservation, filtered; convex, certificate, upper bound, Pareto, trade-off, optimal, global; Hermite, Saleh, polynomial, soft limiter, solid-state; measurement, experiment, testbed, software-defined, USRP, conducted; single carrier.
- Hits that do not concern the study's topic: adjacent 1 ("adjacent subbands", Appendix B); leakage 2 (pulse truncation, Sec. II-A; mutual leakage of echoes, Sec. VI); satellite 1 (title of a conference in ref. [15]); LEO 0 (3 hits only with spaces removed: accidental, across word boundaries); MIMO 1 and multiuser 1 (title of ref. [23]); prototyp 1 (ref. [23]); power consumption 1 (phase-noise model, Appendix B); efficiency 2 (spectral efficiency in the abstract; title of ref. [25]); semidefinite 1 (notation); angular 2 ("triangular"); dual 12 (11 inside "residual", 1 in the title of ref. [1], "Dual-Functional"; none about duality).
- Relevant hits: IBO 29, DPD 24, precod 8, Bussgang 4, constant envelope 3, distortion-aware 1 (Sec. I, citing ref. [10], the record salman2025), symbol-level 1 (future work), beamform 2 (Sec. V comment 2; ref. [23]).
