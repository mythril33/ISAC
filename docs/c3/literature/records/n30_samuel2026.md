# n30_samuel2026 - reading record

## 1. Citation as verified
- Samuel Sani, Mikail Erdem, Chong Han, Khalid Qaraqe, Wolfgang Gerstacker, Ozgur Gurbuz, "Waveform Selection for Terahertz-Band UAV-to-UAV Integrated Sensing and Communications: A Comparative Study", arXiv preprint, 2026.
- arXiv 2612.28256v1 [eess.SP], submitted 17 Dec 2026; DOI 10.48550/arxiv.2612.28256; 17 pages. Page 1: "This work has been submitted to the IEEE for possible publication." Not peer reviewed as read.
- First author's family name is Sani (the key uses the given name "samuel").
- Verified: arXiv API (id_list query; title, six authors, v1, date) and title page of the PDF. OpenAlex holds it as W7252901080 (title and DOI agree). Crossref: "Resource not found" for this DOI.

## 2. What was read
- Read level: full. Extracted text of v1 read from page 1 to page 17 (Sections I-V, Appendices A-C, Tables I-IV, references).
- PDF pages 5-9 also viewed as images (Eqs. (4)-(16), amplifier model, Table I), and the top of page 13 (Figs. 11, 12). Figs. 4-10, 15 were read only through caption, axis text and discussion.
- Source: <scratch>/c3read/papers/n30_samuel2026/p.pdf, p.txt.
- Not read: the announced source code ("will be available", p. 1); the cited ETSI GR THz 004 report.

## 3. System model
- Single transmit signal x(t), single link. Antennas enter only as a scalar linear gain G_a (25 or 35 dBi) in the link budget, Eq. (6a), (6b), p. 6; no array model, no spatial precoding. "Multi-antenna processing" is named as future work (Sec. V, p. 15).
- One receiving UAV and one target UAV; communication and sensing scenarios are "separately evaluated" (Fig. 3 caption, p. 6). No multi-user interference.
- Monostatic sensing: transmitter and sensing receiver share the oscillator (Sec. II, p. 3); point reflectors with delay, Doppler, RCS; the transmitted frame is the reference (Sec. II-C, p. 6).
- Waveforms (block level), x = APd, Eq. (1), with "unitary precoder" P meaning spreading in time/frequency, not beamforming: OFDM, DFT-s-OFDM, TS-OFDM, OTFS (one CP per symbol), ODDM, AFDM (one CP per frame), Eq. (2), p. 3. RRC pulse, Eq. (3), roll-off 0.1 (Table I).
- DFT-s-OFDM has full allocation, S = D in Eq. (2): it is a cyclic-prefixed single-carrier QAM signal. It is not constant envelope after shaping (frame PAPR 7.2 dB at CCDF 1e-3 for QPSK, p. 13).
- 300 GHz; f_s = 4.9152 GHz (full) / 491.52 MHz (reduced); M = 10240 / 1024; N = 32 (Table I, p. 9). Channels: four stochastic profiles A-D and four street-canyon cases (Tables I, II).

## 4. Constraints and hardware
- Power constraint: no optimisation problem, hence none as an inequality. A normalisation (equality): "the ISAC UAV transmits the same average power P_avg with every waveform" (Sec. II-B, p. 5); P_avg = 4 dBm (Table I). It enters through
  - (6a) rho_c = (P_avg G_a^2 / P_N) (lambda/(4 pi r))^2 10^(-kappa r/10)
  - (6b) rho_s,u = (P_avg G_a^2 / P_N) lambda^2 sigma_RCS,u / ((4 pi)^3 R_u^4) 10^(-2 kappa R_u/10)
- Second normalisation: equal PA saturation power P_sat, where "the radiated power of each waveform is reduced by its excess OBO at minimum TD relative to DFT-s-OFDM" (Sec. II-E.4, p. 9).
- Amplifier: one PA, Rapp AM-AM, no AM-PM, |y| = G|x| / [1 + (G|x|/V_sat)^(2 p_R)]^(1/(2 p_R)) (Sec. II-D, p. 7, unnumbered); G = 7.76, V_sat = 0.79 (normalised), p_R = 1.78, from ETSI GR THz 004 (Table I). Applied to the oversampled (factor 4) baseband signal "to account for spectral regrowth" (p. 7).
- Back-off: IBO = 10 log10[(V_sat/G)^2 / P_in], OBO = 10 log10(V_sat^2 / P_out) (p. 7). IBO is swept (Fig. 12: -4 to 10 dB for DFT-s-OFDM, 0 to 10 dB for the rest, markers every 1 dB) and "optimized separately for each waveform to minimize TD" (p. 9). TD = OBO + extra SNR needed for a given BER (p. 8).
- Emission constraint: none. No ACLR, mask or occupied-bandwidth rule sets the back-off and no out-of-band level is reported, although the simulation oversamples for regrowth. (Scans in Section 11. "Mask" in p. 7 is an oscillator phase-noise mask.)
- DC power or amplifier efficiency model: none (scans in Section 11).
- "Each hardware impairment is evaluated separately" (p. 7).

## 5. Metrics and design method
- Communication: uncoded BER, EVM, GMI per symbol with BICM, Eq. (11); net rate; spectral efficiency eta = GMI_1 n_d/n_f (pp. 7, 9).
- Sensing: detection probability with 2-D CA-CFAR, range/velocity RMSE against the CRB, dynamic range D_max, Eq. (16) (p. 8). Maximum ISAC range = largest distance with P_d >= 0.9 and GMI_1 >= 1 bit per symbol (p. 9). No illumination or beampattern metric.
- PA distortion in communication: simulated; counts as an SNR penalty inside TD (p. 8).
- PA distortion in sensing: not in the formula. The SDR in Eq. (16) "comprises the IQ image, LO leakage, and quantization noise" (p. 8). The PA reaches the range result only through the OBO difference in Eq. (6) (p. 9). Whether PA distortion counts as useful for the sensing receiver is not discussed.
- Design method: comparison of fixed waveforms by simulation and closed-form approximations; the only optimised quantity is the scalar IBO per waveform. No distortion-aware design.
- Analytical results: harmonic-mean SINR, Eq. (12); spreading cannot raise the Gaussian-input sum rate over OFDM with linear MMSE and a common prefix, Eq. (13) (proof App. A); matched-filter bound on BER (p. 8); D_max approximation (16). None concerns the amplifier.

## 6. Baselines and main numerical results
- PAPR (QPSK, after RRC, CCDF 1e-3): 7.2 dB for DFT-s-OFDM, 12.6-13.3 dB for the other five (p. 13, Fig. 11).
- Minimum TD (16-QAM, BER 1e-2, AWGN): 4.3 dB for DFT-s-OFDM, a 2.2 dB advantage; OBO 2.9 dB against 5.1 dB; common SNR penalty 1.4 dB (p. 13, Fig. 12). Read from Fig. 12: minima at IBO 1 dB and 4 dB.
- Maximum ISAC range, profile D (Table III, p. 14), in m:

| Waveform | 25 dBi, P_avg | 25 dBi, P_sat | 35 dBi, P_avg | 35 dBi, P_sat |
|---|---|---|---|---|
| OFDM | 25 | 22 | 76 | 67 |
| DFT-s-OFDM | 24 | 24 | 76 | 76 |
| TS-OFDM | 24 | 22 | 76 | 67 |
| OTFS | 24 | 22 | 76 | 67 |
| ODDM | 25 | 22 | 73 | 64 |
| AFDM | 25 | 22 | 73 | 64 |

- Reader's check: 10^(2.2/40) = 1.135; 76/1.135 = 67 and 73/1.135 = 64, so the P_sat columns are the fourth-root effect of 2.2 dB, as p. 14 says.
- OFDM dynamic-range advantage 4.4-5.1 dB at 20 dB clutter-to-noise ratio, 16-QAM, matched filter (p. 12, Fig. 10).
- Uncoded BER gain of spreading at 1e-3 with full LMMSE: at most 0.4 dB (profile A) to 8.4-9.7 dB (profile D) (p. 10, Fig. 4). ODDM/AFDM advantage 1.2-2.3 dB at equal net rate in the canyon (p. 11).

## 7. Claim by claim
- **A - partial.** One transceiver framework and one Rapp amplifier for several ISAC waveforms, with communication and sensing results; but one amplifier, no array, no linear-versus-constant-envelope precoding, and back-off chosen by BER degradation, not by leakage. Quote (Sec. II-D, p. 7): "The six waveforms share a common hardware model based on the report of the European Telecommunications Standards Institute (ETSI)".
- **B - none.** No per-element power, no output-covariance argument, no bound on amplifier-aware design. The bounds present are Eq. (13) (rate of spreading versus OFDM), the matched-filter bound and the CRB.
- **C - none.** No distortion-aware precoder or waveform is designed; only a scalar IBO is optimised. "Precoder" here is time-frequency spreading.
- **D - partial.** The logic is present: at equal saturation power the sensing advantage of the lower-PAPR waveform is computed as the OBO difference (2.2 dB), and at equal radiated power it vanishes. Different: neither waveform is constant envelope, the OBO comes from minimum total degradation at BER 1e-2 and not from an emission limit, there is no array or illumination trade-off, and one AM/AM curve only (no statement on dependence on its shape). The study should cite it and not present the general principle as its own; its values and its emission-derived form are not in this work. Quote (Sec. V, p. 15): "Under amplifier back-off at equal PA saturation power, DFT-s-OFDM achieves the longest ISAC range because its lower PAPR permits higher radiated power."
- **E - none.** No clipping, crest-factor reduction or clip-and-filter case (Section 11).
- **F - partial.** Shows that the ranking depends on the power normalisation (equal P_avg against equal P_sat), but for radiated and saturation power, not DC power. Quote (Sec. II-E.3, p. 9): "At equal average radiated power, OBO determines the required PA saturation power; at equal PA saturation power, OBO limits the available radiated power."
- **G - none.** No array, no per-element limit, no angular separation.
- **H - none.** Simulation only; no measurement by the authors (the channel statistics are adopted from published measurements, p. 9).

## 8. Answers to the specific questions
- Power constraint: equal average radiated power (normalisation, Eq. (6)), and alternatively equal PA saturation power (p. 9). No total, per-antenna or per-chain inequality.
- Amplifier model: Rapp AM-AM, p_R = 1.78, no AM-PM (p. 7, Table I).
- Emission or back-off rule: no emission rule; back-off minimises total degradation at BER 1e-2 per waveform.
- Sensing metric: P_d, RMSE, dynamic range D_max, maximum ISAC range.
- Bound on the gain of distortion-aware design: no.
- Emission-derived drive limit: no.
- Constant envelope against backed-off or clipped linear transmission through an amplifier model: no. The nearest case is DFT-s-OFDM (single-carrier QAM with CP) against OFDM-like signals through the Rapp model.
- Search-stage flag (D, risk low): confirmed. The first quoted phrase is verbatim in the abstract. The second, "nearly the same maximum ISAC range at equal average radiated power", is too. The reading that the difference comes from permitted output power is correct, but "permitted" here means BER-optimal, not emission-limited.
- Relevance: not irrelevant, but peripheral. A recent related-work citation for claim D; it threatens none of the claims A-H.

## 9. What the authors leave open
- "Future work should examine how practical channel and phase estimation, iterative detection, multi-antenna processing, and waveform-adaptive sensing receivers affect these trade-offs." (Sec. V, p. 15)
- Stated limits: impairments evaluated separately (p. 7); perfect CSI (p. 6); genie-aided common-phase-error estimate (p. 6); no additional blockage loss in the NLoS profile (p. 6); equal-P_sat range assumes "negligible residual phase noise" (p. 9); communication simulated on a reduced bandwidth (p. 9).

## 10. What the study can reuse
- Reference for the principle "advantage = difference in output back-off", with a number: 2.2 dB between single-carrier QAM and Gaussian-like signals (OBO 2.9 against 5.1 dB) at minimum total degradation, Rapp p = 1.78 (p. 13).
- Test case: Rapp with p = 1.78, 16-QAM, RRC roll-off 0.1, oversampling 4, BER 1e-2 in AWGN; the study's code should give OBO near 2.9 / 5.1 dB and TD near 4.3 / 6.5 dB (6.5 = 4.3 + 2.2).
- Rapp smoothness 1.78 as a sourced alternative to 2 (via ETSI GR THz 004; a 300 GHz-class model, so for a sensitivity check only, not as a 2 GHz value; check the ETSI report itself).
- Way of reporting: two columns, equal radiated and equal saturation power; conversion of a dB power advantage to sensing range by the fourth root.
- Caution for the study: its illumination metric is a power and does not see data-dependent sidelobes; Eq. (14)-(16) here show that a waveform with low PAPR can have lower sensing dynamic range (OFDM best, DFT-s-OFDM worse).

## 11. Keyword scans
Whole extracted text of v1 including references, case-insensitive, line breaks and end-of-line hyphens joined, also with all hyphens removed. Script: <scratch>/c3read/scripts/n30_samuel2026/scan.py.
- Zero hits: "constant envelope", "constant modulus" (with space), "envelope", "clip", "crest", "limiter", "tone reserv", "peak reduc", "ACLR", "ACPR", "adjacent", "out-of-band", "emission", "spectral mask", "TS 38.1", "occupied bandwidth", "Bussgang", "Hermite", "predistort", "DPD", "per-antenna", "per-element", "array", "MIMO", "multiuser", "multi-user", "semidefinite", "positive semi", "certificate", "Pareto", "illumination", "beampattern", "DC power", "power consumption", "PAE", "drain", "Saleh", "soft limit", "over-the-air", "testbed", "software-defined", "USRP", "LEO", "SINDR", "symbol-level".
- Hits checked in context: "constant-modulus" (hyphenated, 2 hits: constant-modulus or QPSK data symbols, p. 8 and p. 12, not the transmit envelope); "leakage" 4 (all LO leakage); "mask" 3 (verb twice, phase-noise mask once); "regrowth" 1 (p. 7); "beamform" 1 (about ref. [23]); "multi-antenna" 1 (future work); "satellite" 1 (title of ref. [33]); "measurement" 3 (published channel data and reference titles); "experiment" 1 ("control experiment", a simulation); "upper bound" 1 (App. A, on Eq. (13)); "Rapp" 3; "optimiz" 2 (GMI scaling factor, IBO).
- "efficiency" (15 hits): first eight inspected by context and the rest seen in the full reading; "power efficiency" / "amplifier efficiency" occur only as words, with no model.
