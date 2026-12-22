# n14_siddarth2025 - reading record

**Bottom line.** Communication-only, terrestrial, cellular energy-efficiency (EE) paper. No sensing, no satellite, no emission constraint, no constant-envelope scheme. It contains none of claims A to F. It is not irrelevant: it is a nearby work on distortion-aware allocation and must be cited for (C) and (F) as a contrast. The gains quoted by the search stage (40% / 20%) come from version 1 only, are measured against a fixed 6 dB back-off reference, and no longer appear in version 2.

## 1. Citation as verified
- Siddarth Marwaha, Pawel Kryszkiewicz, Eduard Jorswieck, "Energy-Efficient Resource Allocation for PA Distortion-Aware M-MIMO OFDM System", arXiv:2510.09238 [eess.SP]. DOI 10.48550/arXiv.2510.09238.
- v1: 10 Oct 2025, 13 pages. v2: 26 May 2026, 14 pages (current version).
- Verified: arXiv API (title, authors, dates, v2); OpenAlex W4417127466 (preprint, CC-BY); the PDF title pages of both versions. A Crossref bibliographic query (4 rows inspected) returned no journal version of this title. It did return the authors' single-user conference precursor (reference [1] of v2): "Energy-Efficient Power Control in Single-User M-MIMO-OFDM System with PA Nonlinearity", IEEE ICC 2026, doi 10.1109/icc59461.2026.11586926 (not read).
- Caution: the arXiv listing still shows the v1 abstract (40% / 20%, 5 km) beside the v2 PDF, whose own abstract is different ("up to 3x"). Quote with the version number.

## 2. What was read
- Read level: **full**, both versions, first page to last including appendices and references.
- v2: <scratch>/c3read/papers/n14_siddarth2025/p.pdf (text t.txt, 14 pages); pages 3 to 13 also viewed as page images for equations, tables and figures.
- v1: v1.pdf / v1.txt in the same directory, 13 pages, text only. Equations of v1 were read from extracted text; those that matter are the same as in v2.
- Locations below refer to v2 unless "v1" is written.

## 3. System model
- Downlink of one base station (BS), M antennas, K single-antenna users, K < M (Sec. II, p. 2). Fully digital, one amplifier per antenna (Fig. 1; v1 Sec. II-A).
- Channel: i.i.d. Rayleigh small-scale fading, large-scale gain beta_k (Sec. II). Not line of sight, no array geometry.
- Precoding: zero forcing (ZF), fixed. The precoder itself is NOT optimised; only total power P, user power fractions omega and the antenna count M are.
- Waveform: OFDM, N_U >> 1 subcarriers, block level, one stream per user; time-domain amplifier input modelled as complex Gaussian (Sec. II, p. 2).
- Distortion of different transmit chains assumed to add incoherently at the receiver (text before Eq. (5)); v1 (p. 3) justifies this by the Rayleigh channel and says explicitly that in a line-of-sight channel the distortion is directed towards the intended receivers. The incoherent model is therefore not transferable to the study's line-of-sight array.
- Sensing model: none.
- Parameters (Table III): N_U = 1200, 15 kHz spacing, eta = 2/3, P_max = 160 W per amplifier, P_const = 348 W, P_SPRF = 23 W per chain, f_c = 3 GHz, noise -174 dBm/Hz, path loss 22.7 + 36.7 log10(d) + 26 log10(f_c).

## 4. Constraints and hardware
- **Power constraint: none.** Problem (9): max over p >= 0, M in N+ of EE = sum_k R_k / P_tot (9a), s.t. M > K (9b). Sub-problem (13) has sum_k omega_k = 1 (13b), a normalisation. Total power P = sum_k p_k (1); mean input power P/M at each amplifier (p. 3).
- **Amplifier: soft limiter** (linear up to P_max, clipped above), p. 3; explicit law in v1 Eq. (3). Linear small-signal gain normalised out. v1 (p. 3) assumes predistortion makes a real amplifier close to this.
- Input back-off (IBO) Psi = P_max / (P/M) (2).
- Bussgang: lambda = (1 - e^-Psi + (1/2) sqrt(pi Psi) erfc(sqrt Psi))^2 (3); in-band distortion D = (2/3)(1 - e^-Psi - lambda) P (4).
- **Back-off:** optimised without an explicit bound (through P and M) in the proposed scheme; fixed 6 dB in REF-E; optimised within 3 to 9 dB in FixedSDR.
- **Emission / adjacent-channel constraint: none.** v2 does not mention out-of-band radiation. v1 (p. 3) only states that part of the distortion leaks out of band and that about 2/3 stays in band (from T. Lee and H. Ochiai, 2014; v1 ref. [23]). The only standards-related rule is in-band: REF-E's 6 dB is chosen so that the mean error vector magnitude (EVM) meets 4.5% for 256-QAM (TS 38.141-1), Sec. IV p. 8. It is a reference point, not a constraint of the optimisation: the optimised IBO falls to about -5 dB (DEEP, Class B, Fig. 4) and about 3 dB (DEEP-DEAL, Class B, Figs. 4, 8).
- **DC power:** P_tot = P_PA + P_const + M P_SPRF (7). P_PA (8) = (2 M P_max / sqrt(pi Psi)) erf(sqrt Psi) for Class B; (M P_max / Psi)(1 - e^-Psi) for "Perfect PA" (consumes exactly the radiated power).
- Remark by the reader: Eq. (27) writes M P_max in the denominator for both classes although Eq. (25) gives (4/pi) M P_max for Class B; a small inconsistency.

## 5. Metrics and design method
- Communication: SNDR gamma_k = (M-K) lambda p_k beta_k / (sigma_k^2 + beta_k D) (5), distortion counted as noise; rate R_k = N_U df log2(1 + gamma_k) (6). Objective: EE in bit/J.
- Sensing metric: none.
- Method: alternating optimisation over P (bisection on derivative; Lemma 1, existence of at least one root), omega (water filling; Lemma 2, global for the block), M (bisection; Lemma 3; integer rounding under an ASSUMED unimodality, Prop. 1 and Remark 1).
- Guarantee: cluster points satisfy first-order KKT conditions of the relaxed problem (Lemma 4). Global optimality is only checked numerically, by exhaustive search in the two-user homogeneous case (Fig. 3, p. 9).
- No performance bound of the kind in claim B. "Bound" in the text refers to finite P, compact level sets and the like.

## 6. Baselines and main results
Baselines (Table II): DEEP (power only, fixed M); REF-E (IBO 6 dB, equal user power, fixed M); FixedSDR (constant signal-to-distortion ratio, kappa = 0.0011, equal user power, M = 32, IBO optimised in 3 to 9 dB, P_PA ~ bP with b = 0.98 / 2.24).
- K = 2, equal path loss: about 50% EE gain over REF-E at 80 dB (Class B); more than 10x on very short links, "since DEEP-DEAL activates only the minimum number of antennas" (p. 8-9, Fig. 3).
- Around 160-170 dB the schemes nearly coincide, because fixed 6 dB happens to be close to the optimum (p. 9).
- K = 2, unequal path loss: ratio to REF-E 1.0 to about 17 (Fig. 6 colour scale).
- **Against FixedSDR** (Fig. 10, p. 10-11): similar in "a broad central region"; 20-40% in moderately asymmetric cases; can exceed 2x in extreme cases.
- K = 60, 10 km cell, M = 512 references, 1000 drops: median EE about 3x REF-E, 40-50% over DEEP (p. 11, Fig. 11a).
- v1 only: K = 60, 5 km cell: median gain over REF-E about 40% (Perfect) and 20% (Class B) (v1 p. 9, Fig. 10a). The v1 abstract calls REF-E "distortion-neglecting"; it is a fixed 6 dB back-off with equal power split and fixed M = 512, not a distortion-unaware design with its best back-off.
- Convergence: median 5 (Class B) / 4 (Perfect) outer iterations (p. 12).

## 7. Claim by claim
- **A: partial.** Per-element clipping amplifiers with a Bussgang model for linear precoding and distortion as noise; no sensing, no constant envelope, no emission-derived limit. Quote: "The nonlinear PA distortion naturally restricts the feasible operating region, eliminating the need for externally imposed transmit-power constraints." (Abstract, v2 p. 1). This is the opposite premise to the study's, where an external emission limit sets the drive.
- **B: none.** No bound by an ideal-amplifier design, no covariance argument, no dual certificate. (Lagrange dual appears only for water filling, Lemma 2.)
- **C: partial.** It compares distortion-aware allocation with simplified references, but for EE, with fixed ZF, without emission limit, and the gains mix back-off, user split and antenna count. Quote: "The ratio surface shows that both approaches perform similarly in a broad central region of the (β1, β2) plane, where the optimal operating point remains close to the reference IBO of 6 dB" (Sec. IV-B, p. 11). Neither a confirmation nor a contradiction of C: no baseline is a distortion-unaware precoder with the best back-off and everything else equal.
- **D: none.** No constant-envelope signal, no leakage limit.
- **E: none.** The soft limiter clips the ZF signal, but as an amplifier model; no deliberate clipping, no filter, no crest-factor reduction, no comparison with constant envelope.
- **F: partial.** The DC power of clipped Gaussian signals is modelled for two amplifier architectures and the optimum differs between them; no sign change between constant envelope and linear, no fixed-versus-resized amplifier comparison. Quote: "Systems with Perfect PAs typically activate more antennas than those with Class B PAs." (Sec. IV-A, p. 9).
- **G: none.** Rayleigh channel, no array geometry, no per-element versus total power comparison.
- **H: none.** Simulation only.

## 8. Specific questions
1. Power constraint: none explicit (Eq. (9)); only per-amplifier saturation through the soft limiter. Amplifier: soft limiter, Bussgang, Class B or "Perfect" DC model. Emission rule: none; back-off rule: optimised, or 6 dB from an EVM requirement in the reference. Sensing metric: none.
2. Claims A to F: none is contained. No bound on the gain of distortion-aware design; no emission-derived drive limit; no comparison of constant envelope with backed-off or clipped linear transmission.
3. The search-stage flag for C and F: the quoted gains are from v1 (abstract) and are gains over a fixed 6 dB back-off. Recommended risk: low for C and F. Yet a reader could cite this paper against C ("distortion-aware gives 40%"), so the study should state the difference: metric (bit/J with circuit power), optimised antenna count, reference with un-optimised back-off, no emission limit.

## 9. Left open by the authors (Sec. V, p. 12)
- "extending the framework to other schemes such as MRT or hybrid precoding"
- "incorporating multi-cell scenarios with inter-cell interference and coordinated antenna activation"
- "the present work assumes perfect CSI that can be extended to consider the channel estimation errors"
- "integrating traffic-aware or QoS-driven objectives"
- "the hardware model can be extended, e.g., considering the envelope tracking PA, or distortions coming from different front-end elements like the DAC"
- Stated limitation: unimodality of EE(M) not proven, only numerical evidence (Remark 1, p. 6).

## 10. Reusable
- Closed forms for a Gaussian signal through a soft limiter: (3), (4), and total output power (1 - e^-Psi) P (from (8), Perfect PA). A test case for the study's Bussgang/Hermite code in the limit of large Rapp smoothness.
- Class B DC-power formula for Gaussian drive (8) (source given there: refs. [9], [22] = Kryszkiewicz, Sensors 2023; Ochiai, IEEE T-COM 2013). Full-saturation limit (4/pi) P_max per amplifier (25), i.e. 78.5% efficiency at saturation. Useful for claim F.
- Check values, computed by the reader from (3), (4), (8), not printed in the paper except those marked *: IBO 6 dB: lambda 0.980, (2/3)(1-e^-Psi-lambda) = 0.0011*, Class B P_PA/P = 2.24*, Perfect 0.98*. IBO 3 dB: lambda 0.849, radiated power 3.6 dB below saturation, Class B efficiency 0.57.
- Reader's estimate, NOT a result of the paper: with eta = 2/3 taken as constant and the remaining 1/3 of distortion split equally into the two adjacent channels, a soft limiter gives leakage of about 25 dB at 3 dB IBO and 35 dB at 6 dB; 24 dB is reached at about 2.4 dB IBO, radiated power 3.3 dB below saturation. Rough, because eta and the spread beyond the adjacent channel depend on back-off. It suggests that the 6 dB EVM-driven reference is far more conservative than a 24 dB leakage limit.
- v1 p. 3: approximately 2/3 of soft-limiter distortion falls in band for OFDM (T. Lee and H. Ochiai, EURASIP JWCN 2014); follow up at source.
- v1 Appendix B, after Eq. (43): total distortion of a hard-limited Gaussian signal is at most (1 - pi/4) P_max, about 20% of saturation power.
- FixedSDR benchmark as an example of a distortion model that is only locally valid.
- Related work to check: Marwaha et al., "Optimal Distortion-Aware Multi-User Power Allocation for Massive MIMO Networks", IEEE TWC vol. 25, 2026, arXiv 2509.06491 (sum-rate version; closer to claim C than this one); Parvini et al., EuCNC/6G Summit 2025 (energy versus spectral efficiency over back-off).

## 11. Keyword scans
Case-insensitive, hyphenation at line breaks joined, whole text including references. Script: <scratch>/c3read/scripts/n14_siddarth2025/scan.py. Counts v2 / v1.
- Zero in both: sensing, radar, illumination, ISAC, beampattern, satellite, LEO, non-terrestrial, planar, constant envelope / constant-envelope, constant modulus, symbol-level, leakage, ACLR, adjacent, spectral regrowth, emission, mask, crest, PAPR, peak-to-average, filter, Rapp, Saleh, AM/AM, Hermite, upper bound, semidefinite, certificate, covariance, measure, testbed, software-defined, single carrier, pulse, Doherty, distortion-unaware.
- line-of-sight 0/1; out-of-band 0/1; DPD 0/1; neglecting 0/4; 20% 0/3; 40% 1/2; "5 km" 0/3.
- clipping 2/2 (the saturation region; title of ref. "Clipping Noise Cancellation"); clip as a word stem 3/3; bound 8/2 (none a performance bound); dual 2/1 (water filling and its complexity); EVM 2/1; experiment 1/0 ("For each experiment, 1000 random UE location realizations", a simulation); envelope 2/2 (envelope tracking; a reference title); polynomial 3/2 (description of other work); power constraint 3/3 (all about its absence, or other work's need for it).
