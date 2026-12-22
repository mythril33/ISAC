# dong2026wcl: reading record

## 1. Citation as verified
- H. Dong and O. B. Akan, "Distortion is Not Noise: On the Limits of the Kappa Model for Monostatic ISAC," IEEE Wireless Communications Letters, vol. 15, pp. 3284-3288, 2026. DOI 10.1109/lwc.2026.3697114.
- arXiv:2603.10958v1 [eess.SP], 11 Mar 2026, 5 pages. The arXiv API returns v1 as the current version.
- Verified: Crossref record of the DOI (title, authors, volume, pages, 17 references); arXiv API by id (title, authors, date); OpenAlex links the DOI and the arXiv entry as locations of one work.

## 2. What was read
- Read level: **full** for the arXiv preprint v1. All of pages 1-5 read as extracted text and as page images (all equations and figures viewed).
- **Not read: the published IEEE version.** It is not identical to v1: Crossref lists 17 references, v1 has 15; the abstract is reworded (OpenAlex). In the Crossref list, refs 11 (10.1109/LCOMM.2025.3649126) and 12 (Xiu, "Distributed distortion-aware robust optimization for movable antenna-aided cell-free ISAC systems", arXiv:2508.13839) are not in v1's list. Equation, theorem and page numbers below are those of v1. The final version could differ in the conclusion / future-work sentence.
- OpenAlex lists an open copy at the Cambridge repository (www.repository.cam.ac.uk/handle/1810/406377); that host is outside the permitted ones, so it was not tried.

## 3. System model
- Monostatic OFDM ISAC, N subcarriers, M symbols per coherent processing interval, T = 1/df + Tcp (Sec. II-A).
- **No array model**: scalar transmit signal, one PA, a single-antenna user, one point target with delay tau, Doppler nu, reflectivity alpha_s (Sec. II-A). Fig. 1's artwork draws panel antennas on the base station, but no equation has an antenna index. One communication stream.
- Symbols X[k,m] from a QAM constellation with energy P_X = E|X|^2. Sensing SNR gamma_s = |alpha_s|^2 P_X / sigma^2 per subcarrier (Sec. II-A).
- Sensing observation, eq. (2): Y[k,m] = alpha_s e^{-j2 pi k' df tau} e^{j2 pi nu m' T} e^{j theta_m} Z[k,m] + W[k,m], Z = PA output in the frequency domain, W ~ CN(0, sigma^2).
- Communication: Yc[k,m] = h[k] e^{j theta_m} Z[k,m] + Wc[k,m] (Sec. II-D).
- Phase noise: common phase error per symbol from a Wiener process, linewidth beta, eq. (1).
- Block-level OFDM; no precoder, no symbol-level design, no pulse-shaping filter.

## 4. Constraints and hardware
- **Power constraint: none written.** There is only the normalisation P_X = E|X[k,m]|^2; SNRs are referred to P_X, i.e. to PA *input* power, not to output or saturation power.
- **Amplifier**: memoryless Rapp, g(x) = x (1 + (|x|/A_sat)^{2p})^{-1/(2p)}, no AM/PM (Sec. II-B); p = 3 in the numerics (Sec. V-A). "Theorem 1 holds for any memoryless PA model; the Rapp model is adopted only for numerical evaluation" (Sec. II-B).
- **Back-off**: IBO = 10 log10(A_sat^2 / P_X) dB (Sec. II-B). Default 5 dB (Sec. V-A); swept 2-14 dB in Fig. 2(b), 2-12 dB in Fig. 4; 3, 5, 7 dB in Fig. 2(a). A swept parameter, not optimised and not derived from a requirement.
- **Emission / adjacent-channel limit: none.** "Spectral regrowth" occurs once (after Theorem 1), as a benefit to the range moment. The model uses an N-point transform with one time sample per subcarrier (Sec. II-B), so no spectrum outside the N occupied subcarriers is represented: the regrowth credited is distortion falling (or aliased) inside the occupied band.
- DC power / efficiency: none.

## 5. Metrics and design method
- Communication: SINR gamma_c = |h|^2 |alpha_B|^2 P_X / (|h|^2 sigma_d^2 + sigma_c^2), rate log2(1 + gamma_c) (Sec. III-C). Bussgang gain alpha_B = E[z x*]/E|x|^2, sigma_d^2 = E|z - alpha_B x|^2 (Sec. III-B). Distortion = noise. Footnote 2: rate is an upper bound for Gaussian signalling on a flat channel.
- Sensing: Cramer-Rao bound (CRB) of delay and Doppler. Distortion = part of the known waveform. Theorem 1, eqs. (3)-(4): CRB(tau) = sigma^2 / (2|alpha_s|^2 (2 pi df)^2 E20^(Z)), E20^(Z) = sum (k')^2 |Z[k,m]|^2; CRB(nu) likewise with E02^(Z) = sum (m')^2 |Z|^2 and T. The bound therefore depends on the *total* output energy |Z|^2, weighted, signal and distortion together.
- Theorem 2, eq. (5): CRB_Bussgang / CRB_PA = [E20^(Z) / (|alpha_B|^2 E20^(X))] (1 + |alpha_s|^2 sigma_d^2 / sigma^2); the error of the distortion-as-noise model grows linearly with SNR.
- Theorem 3, eqs. (6)-(7): Doppler CRB floor from phase noise. Corollary 1: delay CRB set by IBO, Doppler floor set by beta.
- Method: closed-form Fisher information; Monte Carlo with grid search. **No optimisation problem is posed**; the "Pareto frontier" of Fig. 5(a) is a sweep (points at discrete operating points), not an optimised boundary. No upper bound over transmission schemes.

## 6. Baselines and numerical results
Baseline: kappa/Bussgang distortion-as-noise model. Setting (Sec. V-A): N=256, M=14, df=120 kHz, 16-QAM, fc=28 GHz, Rapp p=3, IBO=5 dB, beta=100 Hz, Np=16; 1500 (PA) and 800 (phase noise) realisations.
- Range-CRB degradation by the PA with known Z: < 1.1 dB for IBO >= 3 dB, independent of SNR (Theorem 1); 0.49 dB at IBO 5 dB (Sec. V-D).
- Communication loss by the PA at IBO 5 dB, SNR 20 dB: 2.3 dB (Sec. V-D, Fig. 5(b)).
- Overestimation by the kappa model at 30 dB SNR: 12 dB at IBO 3 dB, about 4 dB at 7 dB (Sec. V-B, Fig. 2(a)).
- Template (PA knowledge) error: overhead < 1 dB for NMSE <= -25 dB, < 0.5 dB for <= -30 dB, at IBO 5 dB, SNR 20 dB (Sec. V-B, Fig. 3(b)).
- Velocity floors 0.96, 1.36, 3.04, 4.30 m/s for beta = 50, 100, 500, 1000 Hz (Sec. V-B).
- IBO 5 -> 3 dB: rate -0.8 bit/s/Hz, velocity CRB change < 0.001 m/s (Sec. V-C).
- Fig. 5(a): gap between the frontiers "<1 dB at 10 dB to ~8 dB at 30 dB" (Sec. V-D).

Reader's check (own script scripts/dong2026wcl/mom.py; not from the paper; 4000 OFDM symbols, 16-QAM, Rapp p=3, N=256): degradation 0.996 dB at IBO 3 dB and 0.464 dB at 5 dB; overestimation at 30 dB SNR 11.8 / 8.1 / 3.7 / 1.9 dB at IBO 3 / 5 / 7 / 8 dB. With 8x oversampling the degradations are 1.03 and 0.47 dB. The model is reproducible, and critical sampling does not drive the in-band numbers.

Internal inconsistencies to avoid copying:
- Sec. V-B says overestimation "exceeds 3 dB for IBO <= 8 dB at SNR = 30 dB"; Fig. 2(b) shows about 1.6 dB at 8 dB and a crossing near 7 dB (own check: 1.9 dB at 8 dB).
- Sec. V-C says beta 100 -> 50 Hz "halves the velocity CRB", but the velocity floor scales as sqrt(beta) (1.36 -> 0.96 m/s); halving is true only of the variance.

## 7. Claim by claim
- **A: partial.** The metric pair is the same: SINR with distortion as noise for communication, distortion useful for sensing because it is known, with a Rapp amplifier. Absent: array, precoding, constant envelope, a drive limit from leakage. The study should cite this for the asymmetric treatment and not present that treatment as its own.
  Quote: "Z[k, m] is a deterministic, known quantity at the sensing receiver—it is not noise." (Sec. II-B, p. 1)
- **B: none.** Compares two models of one amplifier; no bound over transmission schemes, no covariance-ordering argument, no dual certificate. (The dependence of eqs. (3)-(4) on |Z|^2 is consistent with counting total output power.)
- **C: none.** No precoder and no optimisation. Neighbouring but different statement: known distortion costs sensing little (Theorem 1). Here "distortion-aware" refers to the sensing receiver's model, not to transmit design.
- **D: none.** No constant-envelope signal, no emission limit.
- **E: none.** No clipping or crest-factor reduction.
- **F: none.** No DC power model.
- **G: none.** No array.
- **H: none.** Simulation only.

## 8. Answers to the specific questions
1. **Monitoring assumptions.** Two alternatives, both requiring a co-located receiver: the transmitter generates X and "applies g(.) digitally", i.e. has an amplifier model; or it "monitors the PA output via a digital pre-distortion (DPD) feedback path [12]" (Sec. II-B, p. 1). Imperfect knowledge is one scalar, template NMSE, with < 1 dB range-CRB overhead at -25 dB (Fig. 3(b)). No feedback hardware is modelled. For one PA the known Z is the complete radiated waveform; for an array, knowledge of every element's output would be needed. That last remark is the reader's inference, not the paper's.
2. **Arrays / non-co-located sensing receiver.** Neither is covered. The model is scalar and monostatic throughout. The only remote receiver is the communication one, for which Z is unknown: "the receiver cannot reconstruct Z[k, m]" (Sec. III-C, p. 2). By that logic a separate sensing receiver without a reference would not have the distortion known; the paper does not say this about sensing. **Consequence for the study:** the paper supports "distortion counted as useful" only for a co-located receiver, or one given the transmitted waveform by other means; the study must state its receiver assumption.
3. **Amplifier and back-off.** Rapp AM/AM, p = 3 (study: 2); IBO relative to A_sat^2/P_X, default 5 dB, swept 2-14 dB (Sec. II-B, V-A, Figs. 2, 4).
4. **Array case as future work.** Yes, as "MIMO": "Extension to MIMO, memory PA effects, I/Q imbalance, and multi-target scenarios is left for future work." (Sec. VI, p. 5, v1). The word "array" is not used. Wording of the published version unchecked.

## 9. What the authors leave open
- The sentence quoted in 8.4 (Sec. VI).
- "The ICI-aware model of [9] can be adopted for higher linewidths, where inter-subcarrier coupling modifies J_{tau,theta_m} and may weaken the delay-PN decoupling." (Sec. II-C)
- "achievable rates with finite-alphabet constellations over frequency-selective channels are lower" than R (footnote 2, p. 2).

## 10. What the study can reuse
- Citation for: communication treats distortion as noise, monostatic sensing treats it as signal, with the reason (Sec. II-B, III-C, eq. (2)).
- NMSE -25 dB / 1 dB range-CRB overhead (Fig. 3(b)) as a tolerance figure for "the sensing receiver knows the transmit signal"; valid for one PA at IBO 5 dB, SNR 20 dB, and for the range CRB, not for illumination.
- Theorem 2 as a statement of how wrong a distortion-as-noise sensing metric is; possible sensitivity run in the study with that metric.
- Test case for amplifier code: 16-QAM OFDM, N=256, Rapp p=3; 0.49 dB degradation at IBO 5 dB; < 1.1 dB at 3 dB.
- Caution on normalisation: P_X is fixed and A_sat moves with IBO, so more compression *lowers* output energy here. The study fixes the amplifier and moves the drive, where more drive raises output power. "Degradation" figures cannot be carried over directly.
- Follow-up reading: its ref. [7], Salman, Bjornson, Demir, "Hardware distortion aware precoding for ISAC systems", Asilomar 2025 (10.1109/ieeeconf67917.2025.11443693). Described here as using distortion-as-noise for the sensing SCNR (Sec. I); this is closer to claims A and C than the present paper.

## 11. Keyword scans
Full v1 text including references, case-insensitive, end-of-line hyphenation joined and also searched unjoined (scripts/dong2026wcl/scan.py). Text inside figure artwork was checked by eye.
- Zero hits: array, beamform, multi-user, multiuser, bistatic, multistatic, passive, LEO, adjacent, leakage, ACLR, out-of-band, emission, spectral mask, oversampl, constant envelope, constant-envelope, PAPR, peak, clipping, crest, efficien, DC power, consum, semidefinite, SDP, convex, optimi, power constraint, per-antenna, output power, symbol-level, root-raised, pulse, single carrier, illumination, Hermite, Saleh, measure, experiment, SDR.
- Non-zero: MIMO 3 (one future-work sentence, two reference titles); antenna 2 ("single-antenna user", one reference); precod 2 (description of ref. [7] and its title); satellite 2 (reference titles); regrowth 1; envelope 1 ("real-valued envelopes"); dual 8 (individual 1, residual 5, "dual-functional" and "dual-hop" in reference titles; none in the sense of optimisation duality); monitor 2; feedback 1; template 6; co-located 2; remote 1; Pareto 3; Rapp 5; Bussgang 7; IBO 21; future 1.
