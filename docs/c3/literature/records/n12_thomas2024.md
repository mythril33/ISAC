# Reading record: n12_thomas2024

Page numbers are those of arXiv v1 (29 pages, single column). "RN" marks a reader's note: a computation or inference of the reader, not a statement of the paper.

## 1. Citation as verified
- Thomas Feys, Liesbet Van der Perre, François Rottenberg, "Toward Energy-Efficient Massive MIMO: Graph Neural Network Precoding for Mitigating Non-Linear PA Distortion", IEEE Transactions on Cognitive Communications and Networking, vol. 11, no. 1, pp. 184-201. DOI 10.1109/tccn.2024.3440921. Record created August 2024 (early access), printed issue February 2025. Cite the year as 2025 for the issue, 2024 for early access.
- arXiv 2312.04591v1 (5 Dec 2023; v1 is the version served), 29 pages.
- Verified: arXiv API (title, three authors, abstract); OpenAlex W4401416402 (title, venue, vol. 11, issue 1, pp. 184-201, DOI); Crossref (DOI, publisher IEEE, issue 1, published-print 2025-02, created 2024-08-08; the author/page part of the Crossref answer was not seen because later requests were rate-limited, HTTP 429).
- Key name: "thomas2024" uses the first author's given name; the family name is Feys. The bibliography entry should be Feys et al.

## 2. What was read
- Read level: full, of the arXiv preprint v1 (extracted text p. 1-29, first line to last, including references and Appendix A). Pages 6, 8, 19, 21, 23, 24, 26 also viewed as images for equations (5)-(11), (15)-(22), (43)-(44) and Figs. 6, 8, 11, 13.
- Not read: the published IEEE version (18 pages). It may differ from v1; quotes and equation numbers below are from v1.

## 3. System model
- Downlink massive MIMO base station, M transmit antennas, K single-antenna users, one stream per user (Sec. II-A, eqs. (1)-(3), p. 4-5). M = 64, K = 1, 2, 4 in the simulations (Sec. V).
- Symbols zero-mean circular complex Gaussian, unit variance, justified by OFDM (Sec. II-A, p. 4-5); linear precoding x = Ws, y = phi(x), r = H^T phi(Ws) + v. Block-level precoding. Narrowband and memoryless, symbol-rate model; no pulse shape and no out-of-band spectrum.
- Channels: i.i.d. Rayleigh CN(0,1) for the rates; pure line of sight with a uniform linear array of half-wavelength spacing for the radiation patterns only (eq. (12), Sec. II-C p. 7; Sec. V p. 17; Figs. 7, 9, 10). Fig. 12 caption states Rayleigh explicitly; the caption of Fig. 8 says only "channel realizations taken from the test set".
- Sensing model: none.

## 4. Constraints and hardware
- Power constraint: total, on the amplifier INPUT, inequality: E(sum_m |x_m|^2) = Tr(W W^H) <= P_T (eq. (22), p. 8). Footnote 2 (p. 9): "For simplicity, the power constraint is taken before the PA, which neglects the non-linearly amplified power". The network output is normalised to equality, alpha = sqrt(P_T/Tr(W W^H)) (eq. (37), p. 13). P_T = M, so average p_in = 1 (Sec. V p. 17). The DAB benchmark is projected on an output constraint E||phi(Ws)||^2 = P_T (eq. (27), footnote 3, p. 10). There is no per-antenna limit.
- RN: because only the total is limited, individual antennas may be driven far above the average. In Fig. 6b (K = 1, 11th order) most antennas sit near amplitude 0.5 and about ten near 1.6-2.4. With p_sat = 2 (IBO -3 dB) an antenna at 2.4 has input power about 4.6 dB ABOVE saturation.
- Amplifier: identical memoryless amplifiers, odd-order complex polynomial (eqs. (7)-(8), p. 6), 11th order (N = 5), least-squares fit to the modified Rapp model with S = 2, q = 4, A = -0.315, B = 1.137 (eqs. (9)-(10), p. 6, adapted from a Nokia contribution to 3GPP RAN4, R4-163314, ref. [29]). AM/AM and AM/PM. Third order used for a special case. Validation on the modified Rapp model itself (Sec. V-D, Fig. 12). Perfect digital predistortion (DPD) = soft limiter without AM/PM (eq. (11), p. 6).
- RN: the AM/PM law (10) as printed is not normalised by p_sat, while p_sat is what is changed to set the back-off with p_in fixed. The AM/PM distortion therefore hardly falls when the back-off grows (Table III is consistent: the imaginary part of beta_3 is larger at -9 dB, -0.101, than at 0 dB, -0.047). See section 8.
- Back-off: IBO = p_in/p_sat, average over antennas, same for all precoders; -3 dB by default, swept from -9 to 0 dB in 1.5 dB steps by changing p_sat with p_in fixed (Sec. V-B p. 21, Fig. 8b). It is not an optimisation variable, but Fig. 11b compares precoders at the back-off each needs for the same rate. "this saturates the PAs significantly more than current cellular systems that require 9-12 dB back-off" (Sec. V p. 17).
- Emission or adjacent-channel constraint: none (scan, section 11).
- DC power: class B, eta_m = eta_max sqrt(p_m/p_sat), eta_max = 0.785 (eq. (42)); p_cons = sqrt(p_sat)/eta_max * sum_m sqrt(E|y_m|^2) (eq. (44), p. 23). Processing power of the network 2.2 W, that of ZF and DPD set to zero (Table II).

## 5. Metrics and design method
- Communication metric: achievable sum rate sum log2(1 + SNIDR_k) (eq. (14)), Bussgang decomposition, distortion and interference as Gaussian noise (eqs. (15)-(21)); distortion covariance as Hermite-type series C_e = sum_n L_n C_x (Hadamard) |C_x|^{2n} L_n^H (eqs. (18)-(19), taken from refs. [25], [31]).
- Sensing metric: none. Distortion is only harmful. The radiation patterns of the linear part and of the distortion are reported separately (eq. (13), P_lin, P_dist, P_SDR).
- Method: graph neural network H -> W, self-supervised with loss -R_sum (eq. (23)), Adam, 500 000 training channels, retrained per back-off (Fig. 8 caption); version with SNR input in Sec. III-C.
- Guarantees: none for K > 1 or high order: "the problem becomes non-convex, consequently, no optimal solution is known" (Sec. II-F p. 10). For K = 1 and third order the closed-form Z3RO precoder is used as the optimum (from ref. [23]).

## 6. Baselines and main results
Baselines: MRT, ZF, MRT/ZF + perfect DPD (soft limiter), Z3RO [22], DAB [25] (projected gradient, 50 starts, 1000 iterations, only 10 channels), MRT with ideal linear amplifier (K = 1 only).
- Fig. 8a (IBO -3 dB, P_T/sigma^2 = 30 dB, M = 64): GNN over ZF +8.60 bits/channel use (K = 2) and +8.84 (K = 4), sum over users. RN: that is 4.3 and 2.2 bits per user. ZF + DPD and DAB lie between (read off).
- Fig. 8b (P_T/sigma^2 = 20 dB, K = 4, read off the plot, +-0.3): GNN 31.8 / 31.2 / 29.8 / 28.8 at IBO -9 / -6 / -3 / 0 dB; ZF 28.8 / 27.2 / 24.7 / 22.3; ZF + DPD 41.2 / 34.6 / 26.2 / 20.8. ZF + DPD overtakes the GNN at about -4.5 dB (K = 4) and about -7 dB (K = 2).
- Low-SNR behaviour: the gain exists only at high SNR (Sec. V-A p. 19). The base GNN is worse than ZF at low P_T/sigma^2; the SNR-aware GNN equals ZF there (Sec. V-E p. 25, Fig. 13). RN, read off Fig. 13b at IBO -3 dB: the curves separate near 5-10 dB, at a sum rate of about 20 (K = 4, about 5 bits per user) and about 10 (K = 2, about 5 bits per user).
- Power at a sum rate of 30 bits/channel use, K = 4, 20 dB (Sec. V-C p. 23, Table II): amplifiers 85.57 W (GNN), 125.98 W (ZF + DPD), 284.29 W (ZF): ratios 1.47 and 3.32; with processing 87.77 W: ratios 1.44 and 3.24.
- RN, important: footnote 8 says these values come from "linear interpolation between the points of Fig. 11b", but the plotted ZF curve for K = 4 ends at about 209 W and 28.8 bits/channel use (IBO -9 dB) and never reaches 30. Extending its last segment gives about 280 W. The 284.29 W, and with it the ratios 3.32 and 3.24, are therefore an extrapolation beyond the simulated range, not an interpolation. The ratio to ZF + DPD (1.47) is inside the plotted range.
- Fig. 11a: at equal average back-off the GNN draws less amplifier power than ZF because some antennas are saturated (Sec. V-C p. 23).
- Patterns (Figs. 7, 9, 10): distortion moves to non-user directions, at a loss of array gain of the linear part (p. 19, 21); gain shrinks per user as K grows (p. 20).
- Complexity: about 51e6 against 14e12 FLOPs for DAB (Table I, p. 17).

## 7. Claim by claim
- A: PARTIAL. Bussgang/Hermite covariance model for linear precoding through per-antenna saturating amplifiers with a Rapp fit (S = 2). Not present: sensing, constant-envelope transmission in the model, drive limit from emission. Quote (Sec. II-D p. 8): "the covariance matrix of the non-linear distortion e can be derived as" [eq. (18)].
- B: PARTIAL (weak). It uses the same decomposition of the output covariance and shows an ideal linear-amplifier reference curve for K = 1 (Figs. 5, 13a, "MRT + linear PA"), but states no bound on distortion-aware design. Its only bound on power is footnote 2 (p. 9): "Due to the saturation characteristic of the PA, this can be seen as an upper bound on the actual transmit power."
- C: PARTIAL, with an apparently opposite headline. It reports large gains of distortion-aware linear precoding at high SNR and none in the noise-limited range. Quote (Sec. V-A p. 19): "Note that the GNN precoder only outperforms the benchmarks for large PT/σ²ν i.e., when the system is mostly corrupted by distortion and not by noise." So "no gain at low rate" is known for the rate metric; the statement under an emission limit, for illumination and against the best back-off is not in the paper.
- D: NONE. Constant envelope is mentioned once, as related work ([16], Sec. I-B p. 2); no comparison. (The "constant" amplitude over antennas in Fig. 6b is equal average power per antenna, not constant envelope in time.)
- E: PARTIAL (weak). ZF through a soft limiter, called perfect DPD, is a linear precoder followed by hard clipping, without filtering, and it is compared by rate with another linear design, not with constant envelope. Quote (Sec. VI p. 26): "DPD is limited by the distortion caused by saturation based clipping."
- F: PARTIAL. DC-power comparison of two linear designs at fixed rate with p_sat varied, i.e. amplifiers sized to the design, and a remark that a fair comparison needs a fixed quality of service. One definition only; no change of sign, no constant envelope. Quote (Sec. V-C p. 23): "for a fair comparison one needs to select a quality of service constraint, e.g., a sum rate constraint, and compare the consumed power for the different precoders meeting this rate constraint."
- G: NONE. Total power constraint only, no planar array.
- H: NONE. Simulation only; reference [24] is a measurement paper of the same group on the Z3RO precoder (title only, not read here).

## 8. Answers to the specific questions
1. Power constraint: total, amplifier input, inequality (eq. (22)); no per-antenna limit.
2. Amplifier: 11th-order polynomial fitted to the modified Rapp model S = 2 with AM/PM (eqs. (7)-(10), Table III); soft limiter as perfect DPD (eq. (11)).
3. Emission or back-off rule: no emission rule. Fixed average IBO of -3 dB; sweep -9 to 0 dB.
4. Sensing metric: none.
5. Claims A-F: none is anticipated. No bound on the gain of distortion-aware design, no emission-derived drive limit, no comparison of constant envelope with linear transmission through an amplifier model. It does compare unclipped/undistorted-amplifier ZF with ZF through a soft limiter.
6. Reconciliation with claim C. The search stage's description ("opposite regime, fixed back-off") is only partly right:
   a. SNR/rate. +8.6 and +8.84 are at P_T/sigma^2 = 30 dB. In the noise-limited range the paper itself finds no gain (p. 19, p. 25). Claim C is limited to low and medium rates; the paper's curves separate at about 5 bits per user at IBO -3 dB (RN, read off). The study should state its rate range in bits per user next to this number.
   b. Back-off. Fixed for +8.60/+8.84, but the 3.24x figure and Fig. 11b let each precoder take a different back-off at fixed rate, so "compared at fixed back-off" does not explain that figure away.
   c. Why more back-off does not rescue ZF there. RN: with the AM/PM law as printed (not scaled with p_sat), a Gaussian input has a signal-to-distortion ratio of only 13.8 dB at IBO -3 dB and 16.5 dB at -9 dB; a soft limiter goes from 17.2 to 46.2 dB. ZF with best back-off therefore keeps a distortion floor. With the soft limiter, where back-off works, ZF overtakes the GNN below about -4.5 dB (K = 4, Fig. 8b), which is the behaviour behind claim C. The study's amplifier has AM/AM only; claim C should be stated for that, or tested with this AM/PM law.
   d. The drive level is NOT far from the study's emission limit. RN: root-raised-cosine (roll-off 0.22) single-carrier Gaussian signal, IBO -3 dB, adjacent-channel ratio 26.1 dB with the Rapp AM/AM alone, 22.6 dB with the printed AM/PM, 25.5 dB with the Table III polynomial, 26.0 dB with the soft limiter. A 24 dB limit is reached at IBO about -1.6 dB (AM/AM alone). So an emission limit of 24 dB alone does not exclude the paper's average operating point.
   e. The per-element limit does. The GNN gain comes from unequal drive: a few antennas far above saturation cancel the distortion of the others (Fig. 6b). RN: an antenna at amplitude 2.4 with p_sat = 2 has an adjacent-channel ratio of about 18 dB, below a 24 dB limit applied per element. A limit on the total radiated leakage would not necessarily exclude it. The study should say that its limit is per element and that this matters.
   f. Metric. The paper maximises rate with distortion harmful; the study maximises illumination with distortion useful. The paper notes the price of suppression, "a reduction in array gain" (p. 19, 21), i.e. in the direction of illumination there is nothing in its results that shows a gain.
   Consequence: claim C does not conflict with the paper if it carries its conditions (per-element limit, AM/AM only, low and medium rate, illumination as metric). Without them it is contradicted by Figs. 8 and 13.
7. Relevance: relevant to claim C (must be cited and reconciled) and mildly to F; irrelevant to sensing, satellites, constant envelope and emission.

## 9. What the authors leave open
Sec. VI, p. 26-27:
- "the incorporation of additional knowledge into the precoder design, such as the PA parameters";
- "more complex PA models could be investigated that capture memory effects";
- "the impact of channel estimation and PA parameter estimation errors on the performance of the proposed method should be evaluated in future studies."
Sec. V-B, p. 21: combination of GNN and DPD "could produce even better sum rates".
Not raised by them: out-of-band emission of the saturated antennas; per-antenna limits.

## 10. What the study can reuse
- Amplifier test case with AM/PM: modified Rapp S = 2, q = 4, A = -0.315, B = 1.137 (Sec. II-B p. 6, from 3GPP R4-163314) and the polynomial Table III (p. 29; column scales 1e-2, 1e-3, 1e-5, 1e-7, 1e-9). Decide first how the AM/PM is scaled with p_sat.
- Test for claim C: M = 64, K = 2 and 4, high SNR, total input power constraint: an aware design must show a gain there; then add the per-element limit and see whether it vanishes.
- Initial points for the aware search: solutions with a few over-driven elements of opposite phase (Z3RO structure, eq. (26)), which a search started from equal drive may miss.
- Class-B DC-power formula (44) and fixed-rate comparison with amplifier size varied, as a literature example for one of the definitions in claim F.
- Separate patterns for linear part and distortion (eq. (13)).
- Reader's script for the adjacent-channel figures: <scratch>/c3read/scripts/n12_thomas2024/aclr.py and aclr2.py (rough check, one seed, symbol-rate offset 1.22; not validated against the study's code).

## 11. Keyword scans
Case-insensitive, whole extracted text including references, line breaks joined; end-of-line hyphenation tested both joined and split. Hits in brackets.
- Zero hits: satellite, sensing, radar, ISAC, illuminat, "constant envelope", symbol-level, symbol level, crest, ACLR, ACPR, adjacent, leakage, out-of-band, in-band, regrowth, mask, pulse, root-raised, oversampl, EVM, Saleh, per-antenna, planar, dual, semidefinite, certificate, class AB, software-defined.
- Non-zero: "constant-envel" 2 (one in text, p. 2; one in ref. [16]); clip 4 (all about DPD/saturation); PAPR 2 and peak-to-average 1 (related work, ref. [15]); emission 3 (all carbon emissions); 3GPP 1 (ref. [29]); spectr 3 (p. 3 spectral efficiency, p. 6 twice, harmonics); "per antenna" 1 (caption Fig. 6); "each antenna" 2; bound 2 (p. 7 lower bound on capacity, p. 9 footnote 2); measured 1 (accelerator prototype, p. 23); back-off 13; non-convex 6; soft limiter 2; class B 2; array gain 3.
