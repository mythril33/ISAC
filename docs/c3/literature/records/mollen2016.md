# mollen2016 - reading record

## 1. Citation as verified
C. Mollen, E. G. Larsson, T. Eriksson, "Waveforms for the Massive MIMO Downlink: Amplifier Efficiency, Distortion, and Performance," IEEE Transactions on Communications, vol. 64, no. 12, pp. 5050-5063, Dec. 2016. DOI 10.1109/tcomm.2016.2557781.
Preprint: arXiv 1510.01397v1 [cs.IT], 5 Oct 2015 (only version, v1), 12 pages.
Verified: Crossref record (title, authors, volume, issue, pages, date); OpenAlex (same volume, issue, pages); arXiv API (same DOI and journal reference in the arXiv entry).
Caution: what was read is the preprint v1 of 2015 (12 pages). The journal version has 14 pages and appeared 14 months later; it was not accessible. Numbers and equation, figure and page references below are those of the preprint; check them against the journal version before quoting page or equation numbers from it.

## 2. What was read
Read level: full (arXiv v1). The whole extracted text, pages 1-12 (Sections I-V, Appendix, Table II, references), was read, and all 12 PDF pages were viewed as images for equations and figures. Figures 5(c), 7 and 8 were also enlarged. Source: <scratch>/c3read/papers/mollen2016/p.pdf (text p.txt). Not read: the journal version.

## 3. System model
- Terrestrial massive MIMO downlink, single cell, M base-station antennas, K single-antenna users, one stream per user, frequency-selective channel (Sec. II, p. 2). Array geometry is not used: i.i.d. Rayleigh taps.
- Evaluation (Table I, p. 7): M = 100; K = 10 and 50; L = 4-tap Rayleigh fading; root-raised cosine, roll-off 0.22; class B amplifier; path loss exponent 3.8. Users uniform in an annulus with radius ratio 1:100 (Sec. IV, eq. (65)). Seven times oversampling (Sec. IV).
- Imperfect channel knowledge: uplink pilots of length Np = KL, MMSE estimate (eqs. (23)-(26); Sec. IV).
- Waveforms: linear block precoding, single carrier (49) or OFDM (46); symbol-level "discrete-time constant-envelope" (DTCE) precoding, also in single-carrier or OFDM form (Sec. III-C). Constant envelope holds for the discrete-time samples, before pulse shaping (eq. (55)), as in the study.
- Sensing model: none (zero hits, section 11).

## 4. Constraints and hardware
- Precoder normalisation: total, equality, sum_m E|u_m[n]|^2 = 1 for all n (eq. (1)); for linear precoders E||W[v]||_F^2 = K (eq. (48)). DTCE: |u_m[n]| = 1/sqrt(M) for all n, m (eq. (55)). No per-antenna power limit is imposed on the linear precoders (per-antenna constraints are only mentioned as prior literature, Sec. I).
- Radiated power: total, equality, time-averaged amplifier output summed over m equals P (eq. (4)).
- Amplifier: general AM-AM g and AM-PM Phi (eq. (3)); simulated with the Rapp model, p = 2, no AM-PM (Sec. IV-A, eq. (66)): g(u) = Amax (u/umax) / (1 + (u/umax)^(2p))^(1/(2p)). "the parameter p = 2 approximates a typical moderate-cost solid-state power amplifier [26]" (p. 8).
- Amplifier size is NOT held fixed: umax = M^(-1/2) (67), Amax = umax sqrt(P)/lambda0 (68), and "the correction factor is different for different signal types and backoffs" (p. 8). Together with the back-off factor b in (3), the saturation level is thus rescaled so that every signal at every back-off radiates P.
- Back-off b: input back-off relative to the 1-dB compression point (p. 2); one common value for all antennas; swept (Fig. 5) and then optimised through the efficiency (eq. (70)).
- Emission: ACLR = max(P[-3B/2,-B/2], P[B/2,3B/2]) / P[-B/2,B/2] (eq. (5), (6)), i.e. worst adjacent band over useful band, so it is NEGATIVE in dB (reciprocal of the 3GPP sign convention). B is the full pulse bandwidth, BT = 1.22; the adjacent bands touch the useful band and have the same width; no measurement filter. Limit: ACLR <= -45 dB, "which is the ACLR requirement in LTE [29]" (p. 9, TS 36.141), or no limit. No other value is evaluated.
- DC power: class B efficiency eta = (pi/4) E[g^2(|u_m|)] / (Amax E[g(|u_m|)]) (eq. (69)); eta <= pi/4; P = eta Pcons (Sec. IV-B). Only amplifier power is counted.

## 5. Metrics and design method
- Communication: achievable rate Rk = log2(1 + SINRk) (28), SINR (45): the part of the distortion correlated with the symbol is counted as (usually negative) signal gain c_k; the part correlated with interference scales the interference (rho_k); the uncorrelated part D_k is counted as noise (41)-(45). This is a Bussgang-type decomposition at the receiver, although the name is not used.
- Sensing metric: none.
- Design: closed-form MR (52), ZF (53), RZF (54) precoders; DTCE by cyclic coordinate minimisation of the received-signal error under fixed modulus (56), described as "approximately solved". None of the precoders contains the amplifier model. User powers: max-min fair (58)-(62), using a first-order model of D_k (59).
- Operating point: for given Pcons, maximise sum rate over eta in [0, eta_max] and a scalar (gamma for DTCE, rho for RZF), eta_max being the highest efficiency that keeps ACLR below the limit (70).
- Guarantees: Proposition 1, single carrier and OFDM give the same rate (28) (amplifiers neglected in the proof, Appendix). No optimality bound over transmission schemes.

## 6. Baselines and main numerical results
Compared: MR, ZF, RZF (linear) and DTCE; single carrier and OFDM.
- Fig. 1 (p. 1): amplitude CCDF; linear schemes near-identical for single carrier 4-QAM and OFDM Gaussian; DTCE after RRC far lower (about 5 dB against 12 dB at the end of the plotted tail, read from the figure).
- Text p. 10, ACLR <= -45 dB: optimal efficiency equals eta_max, "34 % for discrete-time constant-envelope precoding and 27 % for maximum-ratio and zero-forcing precoding", over all rates, for K = 10 and 50; back-off "8 dB and 11 dB respectively". Efficiency ratio 10log10(34/27) = 1.0 dB.
- Inconsistency: Fig. 8 shows the linear curve at about 25.5 % (K = 10) and 23.5 % (K = 50), DTCE about 34 % (figure readings), i.e. ratio 1.2 to 1.6 dB instead of 1.0 dB.
- No ACLR limit: DTCE about 72 %, linear about 67 % at low rate; the linear schemes back off as the rate rises (about 31 % near 90 bpcu for K = 10, about 40 % near 260 bpcu for K = 50), DTCE stays near saturation (Fig. 8, readings).
- Fig. 7: consumed power at equal sum rate is roughly equal for DTCE and the best linear precoder, with and without limit. K = 50, limit: DTCE is about level with RZF up to roughly 120-150 bpcu and needs more power beyond (about 3 dB near 230 bpcu; readings).
- Fig. 5(a): power loss due to clipping below 0.4 dB even near saturation.
- Fig. 5(c) readings, linear: back-off 10 dB: ACLR about -42 dB, eta about 30 %; 5.2 dB: -29 dB, 47 %; 2.2 dB: -24 dB, 57 %; -1.8 dB: -20 dB, 67 %. DTCE: 10 dB: -53 dB, 28 %; 5.2 dB: -36 dB, 47 %; 2.2 dB: -28 dB, 59 %; -1.8 dB: -21 dB, 71 %.
- Fig. 6: relative in-band distortion variance -18 dB (M = 4, K = 1) to -23...-27 dB (M = 100) at 1 dB back-off.
- Sec. I, quoting [17]: constant envelope costs "1-2 dB extra radiated power" at equal sum rate.

## 7. Claim by claim
- A: substantial. The work already compares linear and constant-envelope precoding through per-antenna Rapp (p = 2) amplifiers with RRC shaping, and derives the drive level from an ACLR limit (Sec. IV-A/B, eqs. (5), (66), (70)). Not contained: sensing, LEO line-of-sight channel, a per-element output-power limit in the precoder design, a covariance model of the array output. Quote (p. 8, Sec. IV-A): "A constraint on the ACLR will therefore constrain the maximum efficiency that the amplifier can operate at."
- B: none. There is an achievable-rate (lower) bound per scheme (28), no bound over schemes and no certificate.
- C: partial. The back-off of a distortion-unaware precoder is optimised under the leakage limit, and the limit, not in-band distortion, sets it; no precoder with the amplifier model inside is tested. Quote (p. 10, Sec. V): "the power efficiency of the amplifiers at the optimal operating point is limited by the out-of-band radiation requirement".
- D: substantial. The smaller back-off of the constant-envelope signal at a common ACLR limit is stated in numbers (8 against 11 dB input back-off at -45 dB) for the same Rapp p = 2 curve and RRC shaping. The paper does not turn it into an output-power ratio, does not equate the scheme advantage with it, uses one limit and one AM-AM curve. Quote (p. 10, Sec. IV-B): "This corresponds to a backoff of 8 dB and 11 dB respectively."
- E: partial. No clipping-and-filtering comparator. The high-rate ordering is reported and is the OPPOSITE of the study's: linear is ahead at very high rates (rate against consumed power, M = 100, Rayleigh). Quote (p. 9, Sec. IV-B): "At very high rates, the optimal linear precoder has an advantage over discrete-time constant-envelope precoding".
- F: substantial. The comparison is made per unit of consumed amplifier power with the saturation level rescaled to each signal and back-off, the study's second definition; outcome is a near tie, since array-gain loss offsets the efficiency gain. The fixed-amplifier definition and the dependence of the sign on the definition are not discussed. Quote (p. 9, Sec. IV-B): "seems to consume roughly the same amount of power as the conventional precoding schemes, both when the ACLR is constrained and when it is not".
- G: none. Per-antenna constraints appear only as cited literature (Sec. I); no line-of-sight or angular analysis.
- H: none. Simulation only; "Measurements" in the caption of Fig. 5 refers to a "Rapp-modeled" amplifier.

## 8. Answers to the specific questions
1. Equal what? Equal consumed amplifier power Pcons (rate against Pcons, eq. (70), Fig. 7): "it is in terms of consumed power the precoders should be compared" (p. 9). Equivalently, consumed power at equal sum rate. Not equal radiated power (P = eta Pcons differs), and not equal amplifier size (eqs. (67)-(68)): at the limit the linear design implicitly gets larger amplifiers.
2. Out-of-band limit: eq. (5), worst adjacent-band to in-band power ratio, contiguous bands of width B = 1.22/T; set at -45 dB (LTE) or not set (p. 9).
3. Channel and dimensions: i.i.d. Rayleigh, 4 taps, M = 100, K = 10 and 50 (Table I); M = 4 also in Fig. 6 and M = 10 to 100 in Fig. 4.
4. Back-off saving in numbers: yes for the back-off itself: 8 against 11 dB (3 dB input) and 34 % against 27 % (p. 10). It does NOT say that the scheme advantage equals this saving; it says the efficiency gain is spent on the lower array gain: low-PAR precoding "requires more radiated power to compensate for the lowered array gain compared to conventional precoders" (Sec. V, p. 10).
5. Limit relaxed to 24 dB: not evaluated in the paper. From Fig. 5(c), at -24 dB (readings): linear back-off about 2.2 dB, eta about 56-57 %; DTCE back-off about -0.2 dB, eta about 66 %. The back-off gap shrinks from about 3 dB to about 2.4 dB and the efficiency ratio from 1.0-1.6 dB to about 0.7 dB. With an unchanged array-gain loss, the consumed-power comparison would shift slightly AGAINST constant envelope; at high rates in-band distortion could stop the linear schemes from using the full limit (Fig. 8, no-limit curves), a counteracting effect.
   Reader's own check (not in the paper; script c3read/scripts/mollen2016/sim.py): Rapp p = 2, RRC 0.22, the paper's ACLR definition, complex Gaussian symbols against random-phase unit-modulus symbols as a stand-in for DTCE, no precoding:
   | ACLR limit | input back-off gap | output-power gap at equal saturation level | efficiency ratio (69) |
   | -45 dB | 3.6 dB | 3.6 dB | 1.4 dB (36 % / 26 %) |
   | -30 dB | 3.0 dB | 2.7 dB | 1.1 dB |
   | -24 dB | 2.5 dB | 2.0 dB | 0.8 dB (67 % / 56 %) |
   The efficiencies agree with Fig. 5(c); the absolute back-offs are about 2 dB lower than the paper's for both signals (reference point not reproduced), which leaves the gaps unaffected. The 2.0 dB agrees with the study's claim D after pulse shaping. This single run (131072 symbols, one seed) is a plausibility check, not a published value.
6. Clipping or other peak reduction of the linear precoder: not included. "Clipping" in the paper means amplitude loss in the amplifier (c_k, eqs. (37), (45)). PAR-aware OFDM precoding is only cited ([18], Sec. I).

## 9. What the authors leave open
No future-work section. Stated limitations: "For the simplistic power amplifier model used" (Sec. V, p. 10); AM-PM neglected (Sec. IV-A, p. 7); the amplifiers "are neglected" in the proof of Proposition 1 (Appendix, p. 10); equality of single-carrier and OFDM PAR claimed "at least in an i.i.d. Rayleigh fading environment" (Sec. III-E, p. 7).

## 10. What the study can reuse
- Source for Rapp smoothness p = 2 as a "typical moderate-cost solid-state power amplifier" (eq. (66), citing Benvenuto et al. 2010).
- Class B efficiency formula (69) (citing Ochiai 2013) for the DC-power comparison.
- Test case: reproduce Fig. 5(c) (ACLR against efficiency, Gaussian-like and DTCE, RRC 0.22) and the 34 % / 27 % and 8 / 11 dB points at -45 dB with the study's amplifier chain; state the differing ACLR sign and measurement bandwidth.
- Way of stating the result: rate against consumed power with the operating point optimised under an ACLR ceiling (70).
- The array-gain loss of constant envelope as the counterweight to the back-off saving; the study should explain why its case (K = 4 of 64, line of sight, sensing metric) keeps the full saving and why its high-rate ordering differs.

## 11. Keyword scans (full text, case-insensitive, line breaks joined and end-of-line hyphens removed)
Zero hits: ISAC, integrated sensing, sensing, radar, illuminat, target, satellite, line of sight, line-of-sight, planar, angular, crest, tone reserv, companding, predistort, DPD, lineariz/linearis, Bussgang, Hermite, semidefinite, upper bound, polynomial, distortion-aware, hardware-aware, experiment, software defined, class A, saturation power, amplifier size.
Non-zero: ACLR 23, clipping 13 and clipped 4 (all amplifier compression), Rapp 2, class B 3, per-antenna 6 (Sec. I and references), measur 2 ("seen as a measure", caption of Fig. 5), bound 3 (all on the achievable rate or capacity), "dual" 2 (only inside "residual"), future 1 (Sec. I, not future work), "24 dB" 1 (distortion variance in Fig. 6, not a limit).
