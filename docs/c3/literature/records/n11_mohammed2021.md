# n11_mohammed2021 - reading record

**Verdict in one line: largely irrelevant to the study.** This is a receive-side (uplink) paper on the linearity and ADC resolution needed in a base-station receiver. It has no transmit design, sensing, power-amplifier nonlinearity, emission constraint or constant envelope. The link flagged for claim B is a loose analogy and its bound points the other way: the ideal system gives a *lower* (pessimistic) bound on SINR, not an upper bound on what a design can gain.

## 1. Citation as verified
- Journal version: M. Abdelghany, A. A. Farid, M. Eslami Rasekh, U. Madhow, M. J. W. Rodwell, "A Design Framework for All-Digital mmWave Massive MIMO With per-Antenna Nonlinearities", IEEE Transactions on Wireless Communications, vol. 20, no. 9, pp. 5689-5701, Sept. 2021, DOI 10.1109/twc.2021.3069378 (13 pages by page range).
- Preprint: arXiv 1912.11643v2 (v1 25 Dec 2019; v2 30 Jun 2020), 12 pages, eess.SP. The preprint lists FOUR authors (no Eslami Rasekh); the journal version lists five.
- Verified through: Crossref bibliographic search (record returned with the DOI; the direct /works/<DOI> request returned an empty reply), OpenAlex search (same DOI, volume, issue, pages), arXiv API (id_list=1912.11643). First author's family name is Abdelghany (the key says "mohammed").
- Related conference paper: "Towards All-digital mmWave Massive MIMO: Designing around Nonlinearities", Asilomar 2018, pp. 1552-1557, DOI 10.1109/acssc.2018.8645214 (Crossref; cited as [16]; not read).

## 2. What was read
- Read level: full, of arXiv v2. All 12 pages of extracted text, first to last (Sections I-VII, Appendices A-C, references), plus all 12 PDF pages viewed as images for equations, figures and Table I.
- Source: https://arxiv.org/pdf/1912.11643 -> <scratch>/c3read/papers/n11_mohammed2021/1912.11643.pdf (text: t.txt in the same directory).
- Not read: the published journal version. It is later than v2, one page longer and has one more author, so it may contain material not covered here. All locations and all "does not" statements below refer to arXiv v2.

## 3. System model
- Multiuser MIMO UPLINK at 140 GHz, outdoor picocell (Abstract; Sec. I). Base station receives with a 1-D half-wavelength linear array, N = 256 in the running example (Sec. II, p. 2-3).
- Users K = 16 to 128, load factor beta = K/N from 1/16 to 1/2 (Sec. II, "Running example"). One stream per user; each mobile is assumed to beamform ideally to the base station (Sec. II).
- Channel: line of sight, h_k = A_k e^{j phi_k}[1, e^{j Omega_k}, ...]^T, Friis path loss (eq. (1)). Range 5-100 m, field of view +-60 degrees, minimum spatial-frequency separation 2.783/N, half the 3 dB beamwidth (Sec. VI-A).
- Received signal z = g(y) = g(Hx + n) (eq. (2)): the nonlinearity acts at the RECEIVER, after thermal noise is added.
- Waveform: 5 Gbaud QPSK, 10 Gb/s per user uncoded (Sec. II). Symbol-rate memoryless model; no pulse shaping appears (scan: "pulse", "raised", "filtering" zero hits). Frequency-flat model; OFDM only in related work.
- Sensing model: none (scan: "sensing", "radar", "illumination", "ISAC", "dual-function" zero hits).

## 4. Constraints and hardware
- Transmit power constraint: no formal constraint (total, per antenna or per chain) is written as an equation. Users transmit at equal power (no power control), or are scaled down (Sec. VI-B): "naive" (equal received power, alpha_p = 0 dB) or "adaptive" (Algorithm 1: a mobile whose SINR exceeds SINR_th reduces its power by the excess; alpha_p about -2 dB). Without power control alpha_p = -7.8 dB (eq. (38)). Link budget: P_PA = SNR_edge|dB - 9 dBm per mobile amplifier (eq. (42), App. A). That is the only role of a power amplifier in the model: an output-power figure, no nonlinearity.
- Nonlinearities (Sec. II-B, II-C), all on receive:
  - Passband (LNA + mixer) and baseband (VGA, on I and Q separately): saturated third-order polynomial (eq. (4)), checked on the page image:
    g(y) = y (1 - 0.44|y|^2/(3 P1dB)) if |y|^2 <= P1dB/0.44; g(y) = (y/|y|) sqrt(P1dB) otherwise. Memoryless, "free of phase distortion" (after eq. (4)).
  - ADC: overloaded uniform quantiser, b bits for I and Q, MSE-optimised for Gaussian input, preceded by AGC.
  - Limiter: used only as an illustration of the method (Sec. IV, Figs. 6-7).
- Linearisation: Bussgang (eqs. (8)-(16)). Spatial correlation of the distortion is acknowledged and then ignored: "we ignore it in our analysis here" (after Corollary 1, p. 5), citing [22].
- Back-off: the term is not used. The equivalent quantity is the P1dB normalised to average input power (in dB), chosen so that an "intrinsic SNR" target is met (Sec. IV, VI-C). It is derived from a BER/SINR requirement, NOT from emission.
- Emission or adjacent-channel constraint: none (scan, Section 11). DC power or efficiency model: none; "efficiency" means LMMSE efficiency SINR/SNR (Sec. V; eq. (40)) or general wording.

## 5. Metrics and design method
- Communication metric: LMMSE output SINR of an edge user (100 m), mapped to uncoded QPSK BER 1e-3 at 95 % availability, i.e. a 9.7 dB SINR target (Sec. V-D, VI).
- Sensing metric: none.
- Distortion is always harmful: white additive noise of variance nu_g^2 = sigma_y^2/gamma_g (eq. (26)).
- Intrinsic SNR: gamma_g = |a~|^2 / sigma~_g^2 of the input-power-normalised nonlinearity (Definition IV.1, eq. (17)).
- Theorem V.1 (matched filter bound): self-noise only, SNR_k(g) = gamma_g A_k^2/(beta A_rms^2) (eq. (28)); with thermal noise, eq. (29).
- Theorem V.2 (LMMSE lower bound): SINR >= SNR(g, sigma_n^2) * eta_ideal, eta_ideal = SINR(Ideal)/SNR(Ideal) (eqs. (39)-(40)). The proof uses Lemma C.1(b): SNR/SINR decreases as the noise level grows. Lemma C.1(a): SINR and SNR both decrease with the noise level, by positive-definite ordering of R_I + sigma_n^2 I (App. C, Remark 1).
- Method: analytical bound plus Monte-Carlo simulation of the ideal system, then contour reading for hardware specifications. There is no optimisation of a precoder or signal, and no global-optimality or duality statement. The receive filter is the LMMSE filter with the distortion variance included (eq. (7)); it is not compared with a distortion-unaware filter.
- The guarantee holds inside the linearised model with spatially white Gaussian self-noise.

## 6. Baselines and main numerical results
- Compared: ideal system (no nonlinearity), four load factors, three power-control schemes; analysis against simulation.
- Ideal system: SNR_edge required 14 dB at beta = 1/2 without power control, hence efficiency 9.7 - 14 = -4.3 dB (Sec. V-D, Fig. 8(b)).
- Table I (required SNR_edge in dB, analytical upper bound / simulation; columns are b, P1dB baseband, P1dB passband, gamma_g):
  - beta 1/2: none 5 b, 8.4, 6.7, 20: 20 / 17.5; naive 4 b, 8.4, 4.9, 17.5: 18.7 / 18.4; adaptive 4 b, 8.4, 4.9, 17.5: 16 / 14.7
  - beta 1/4: none 4 b, 8.2, 2.4, 15: 14 / 12.8; naive 3 b, 3.7, 0.7, 10.5: 15 / 14.8; adaptive 3 b, 3.4, 1.9, 11.5: 12.5 / 11.9
  - beta 1/8: none 3 b, 4.2, 1.4, 12: 13 / 12.2; naive 3 b, 2.2, -1.1, 8.7: 12.7 / 12.7; adaptive 3 b, 3.2, 1.9, 11: 10.9 / 10.8
  - beta 1/16: none 3 b, 4.2, 1.4, 12: 11.2 / 10.8; naive 2 b, 1.4, -1.1, 7.6: 11.5 / 11.5; adaptive 2 b, -1.1, -1.9, 7: 11.8 / 11.2
  - The bound exceeds the simulated value by 0 to 2.5 dB (reader's subtraction).
- Limiter: clipping threshold at least 6 dB above input power for gamma_g = 20 dB (Sec. IV, Fig. 7(b)).
- Inconsistencies in v2 (reader's observations): Sec. I-A gives "passband/baseband P1dB of 8.4 dB / 5 dB", while Table I lists 8.4 under baseband and 4.9 under passband; Sec. V-D calls the ideal efficiency an "upper bound" on the actual one, while Theorem V.2 and Sec. V (item 2) state that it is a lower bound; Sec. VI-C prints efficiencies as +4.5 dB where Sec. V-D has a negative value.

## 7. Claim by claim
- **A (model): partial (weak).** It has a Bussgang model of per-antenna nonlinearities and derives a per-chain linearity limit from a system requirement. But the chain is the receiver, the requirement is BER/SINR rather than leakage, and there is no sensing or constant envelope.
  Quote: "MIMO performance speciﬁcations lead to a requirement for the intrinsic SNR for the per-antenna nonlinearities, ignoring the speciﬁc nature of the nonlinearities." (Sec. IV, "Design Approach", p. 6)
- **B (bound): partial (weak).** It bounds a nonlinear system through an ideal one, using positive-definite ordering, so the idea of the comparison is shared. The content differs: a lower bound on receive SINR for a fixed LMMSE receiver under white self-noise; no per-element output-power limit, no output-covariance-minus-useful-part argument, no rate-illumination trade-off, no dual certificate, no bound on the gain of distortion-aware design. Lemma C.1(a) would give the opposite, upper-bound direction (SINR <= SINR(Ideal)), but the paper does not use it as a design bound.
  Quote: "a lower bound on the output SINR of a linear MMSE for any user is given as SINR >= SNR(g, sigma_n^2) eta_ideal" (Theorem V.2, eq. (39), p. 8; symbols transcribed)
- **C (no gain from distortion-aware precoding): none.** No precoder is designed; no aware/unaware comparison ("distortion-aware" zero hits; "precod" one body hit, related work).
- **D (constant-envelope advantage = permitted power ratio): none.** "constant envelope", "constant-envelope", "constant modulus", "PAPR", "peak-to-average" and all emission terms zero hits.
- **E (clipping and filtering): none.** Clipping appears only as the limiter example for a receive chain (Sec. IV); "crest" and "filtering" zero hits.
- **F (equal DC power): none.** "DC power" and "power consumption" zero hits.
- **G (per-element against total power for a planar array): none.** "planar", "total power" and "power budget" zero hits. The only separation rule is the minimum user spacing 2.783/N (Sec. VI-A).
- **H (measurement): none.** Simulation only; "measurement" (body), "testbed" and "software-defined" zero hits.

## 8. Answers to the specific questions
1. Power constraint: none as an equation; equal-power users or received-power/SINR-based uplink power control (Sec. VI-B, Algorithm 1); per-PA link-budget relation eq. (42).
2. Amplifier model: receive LNA/mixer and VGA as a saturated third-order polynomial set by P1dB, AM/AM only (eq. (4)), plus a b-bit ADC. No transmit PA nonlinearity.
3. Emission or back-off rule: no emission rule; P1dB relative to input power follows from the intrinsic-SNR requirement (Sec. IV, VI-C).
4. Sensing metric: none.
5. Bound on the gain of distortion-aware design: no. The ideal system supplies the interference-suppression efficiency used in a pessimistic SINR estimate (Theorem V.2).
6. Emission-derived drive limit: no (zero hits for all emission terms). A performance-derived receive linearity limit: yes.
7. Constant envelope against backed-off or clipped linear transmission: no.
8. Search-stage flag (claim B, risk medium): should be lowered to low. The abstract sentence is quoted correctly, but "bound" there is a lower bound on SINR, whereas claim B is an upper bound on achievable performance.

## 9. Left open by the authors
- "important open issues related to the digital backend, given the challenges of both computation and data transport" (Sec. VII).
- "the extensive effort required to realize our design prescriptions in hardware" (Sec. VII).
- "While we have considered LoS channel models here, we note that our approach extends to sparse multipath channels." (Sec. VII; not demonstrated.)
- Distortion correlation ignored (p. 5). On the downlink: "the design framework for modeling downlink nonlinearities such as power ampliﬁers and digital-to-analog converters (DACs) is well known to be entirely analogous" (Sec. I-B, p. 2; stated, not worked out).

## 10. What the study can reuse
- Definition of the intrinsic SNR gamma_g = |a|^2/sigma_g^2 at normalised input power (eq. (17)) as an established name for the per-element signal-to-distortion ratio of a Gaussian signal (at unit input power).
- Way of stating a result: requirement -> one scalar per element -> hardware figure, with an analytical/simulated table such as Table I.
- Possible one-line citation as receive-side use of an ideal system for bounding, stating the opposite bound direction.
- Unit test for Bussgang code: limiter threshold 6 dB above input power gives gamma_g about 20 dB. Reader's own check (script scan.py): this holds for a REAL Gaussian through a real limiter (19.8 dB); an envelope limiter on a COMPLEX Gaussian gives 27.7 dB at the same ratio. Not to be copied for a complex-envelope amplifier model.
- Caution on eq. (4): applied to the complex envelope with |y|^2 = P1dB the gain drops by 1.38 dB, not 1 dB; the coefficient gives 1.01 dB only with the 3/4 factor of a real sinusoid (reader's own calculation).

## 11. Keyword scans
Script: <scratch>/c3read/scripts/n11_mohammed2021/scan.py. Case-insensitive substring search over the full extracted text of arXiv v2, ligatures and end-of-line hyphens repaired; body and reference list counted separately. (Removing line-end hyphens can join compounds, so hyphenated counts may be slightly low.)
- Zero in body and references: adjacent, ACLR, ACPR, leakage, emission, spectral mask, out-of-band, regrow, sidelobe, back-off, backoff, back off, constant envelope, constant-envelope, constant modulus, symbol-level, peak-to-average, PAPR, crest, filtering, pulse, raised, Saleh, solid-state, sensing, radar, illumination, ISAC, dual-function, satellite, orbit, semidefinite, dual certificate, duality, convex, water, DC power, power consumption, total power, power budget, planar, software-defined, testbed, distortion-aware, predistort, future work.
- Zero in body, hits only in references: Rapp (2, both the name Rappaport), measurement (1), single-carrier (1), AM-to-PM (1).
- Body hits: clip 5, limiter 9, polynomial 2, power amplifier 2, precod 1, downlink 2, covariance 5, positive definite 3, upper bound 5, lower bound 12, optimiz 2, efficiency 12, per-antenna 10, hardware 19, OFDM 1, distortion 2, self-noise 9, phase distortion 1, saturat 2, open issues 2.
