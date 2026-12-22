# zhang2026: Distortion-aware hybrid ISAC beamforming

Items marked [READER] are the reader's own calculation or inference, not statements of the work.

## 1. Citation as verified
Z. Zhang, Y. Xiu, P. L. Yeoh, G. Liu, Z. Wu, N. Wei, "Distortion-Aware Hybrid Beamforming for Integrated Sensing and Communication," IEEE Communications Letters, vol. 30, pp. 682-686, 2026. DOI 10.1109/lcomm.2025.3649126 (Crossref record created 29 Dec 2025). Preprint: arXiv:2507.14018v1, 18 Jul 2025, 5 pages (only v1 returned by the arXiv API).
Verified through: arXiv API (title, six authors, v1), Crossref (title, authors, volume, pages, 2026), OpenAlex (links DOI and arXiv version as one work; its other locations are not reachable). The title is identical in both versions.

## 2. What was read
Read level: full, for the arXiv v1 text. All 5 pages of extracted text read start to end, and all 5 pages viewed as images (equations, Figs. 2 and 4 enlarged).
Source: <scratch>/c3read/papers/zhang2026/a.pdf (text a.txt).
NOT read: the published IEEE version. It is known to differ at least in the reference list (13 references in Crossref, 11 in arXiv v1). Its abstract in OpenAlex is word for word the arXiv abstract. Every location below refers to arXiv v1.

## 3. System model
- Terrestrial-type monostatic ISAC base station; K users and one point target; users and the sensing receiver have one antenna each (Sec. II, p. 1).
- Uniform linear array, half-wavelength spacing, Nt antennas; partially connected hybrid structure with NRF non-overlapping subarrays (Sec. II, p. 1; eqs. 1, 3, 4).
- Multipath user channel with L paths (eq. 2); single-path target (eq. 3).
- K streams for K users, E{ss^H} = I_K; no dedicated sensing stream ("sense the target via the communication signals", Sec. II, p. 1).
- Linear block-level precoding x = F_A F_D s (eq. 4). Memoryless symbol-rate covariance model; no waveform, pulse shape or bandwidth is specified (scan, Sec. 11).
- Gaussianity of s is not stated explicitly (the only "Gaussian" is the noise), but eqs. 6-7 are the Gaussian-input results, taken from ref. [7]. [READER]

## 4. Constraints and hardware
- Power, eq. 14c, exact: E{ ||phi(F_A F_D s)||^2 } = P_tot. Total, at the amplifier OUTPUT, distortion included, EQUALITY. Described as "the overall power budget" (p. 2). In terms of F, eq. 17b: |b1|^2 Tr(FF^H) + 4 Re{b1* b3} Tr(U) + 6|b3|^2 Tr(V) = P_tot, where U and V are penalty copies of FF^H o F*F^T and U o FF^H.
- Other constraint, eq. 14b: F_A in A, block structure with unit-modulus entries (phase shifters, not the transmitted signal).
- No per-antenna, per-amplifier or per-RF-chain power constraint.
- Amplifier: third-order polynomial, eqs. 5-7: phi(x) = Bx + e; B = b1 I + 2 b3 (FF^H o I); C_e = 2|b3|^2 FF^H o |FF^H|^2. Parameters b1 = 1.14 - 0.08j, b3 = -0.08 + 0.1j "extracted from the polynomial model of mm-wave AWMF-0108 PA [11]" (Sec. IV, p. 4). Same amplifier on every antenna; no memory.
- No saturation level in the model. [READER] With these coefficients |phi|^2 = 1.306 q - 0.1984 q^2 + 0.0164 q^3 (q = |x|^2) is monotone increasing for all q (discriminant of the derivative negative; also true after scaling b3), so the curve has neither a peak nor a flat region and becomes expansive at large q.
- Back-off: none defined, swept or optimised. P_tot fixed at 13 dBm (Figs. 2, 3) and 20 dBm (Fig. 4).
- Emission / adjacent-channel constraint: none. DC power or efficiency model: none (energy efficiency only as motivation, Sec. I).
- The amplitude unit that relates b3 to dBm is not stated.

## 5. Metrics and design method
- Communication: R_k = log2(1+gamma_k) (eq. 12); gamma_k has C_e in the denominator: h_k^H C_e h_k (eq. 9). Distortion = noise.
- Sensing: "conditional sensing mutual information" R_s = log2(1+gamma_s) (eq. 13), gamma_s = ||alpha_s a_s^H B F_A F_D||^2 / (|alpha_s|^2 a_s^H C_e a_s + sigma_s^2) (eq. 11). Distortion = noise here too.
- Objective: weighted sum w_c Sum R_k + w_s R_s, w_c + w_s = 1 (eq. 14a). A weighted sum, not a rate constraint; no rate-illumination region is traced (weights fixed at 0.5 each, Sec. IV).
- Method: design the fully digital F (P1), then factorise into F_A F_D (P2). P1 by penalty reformulation (eq. 17) and alternating optimisation: Riemannian conjugate gradient for F (eqs. 22-23), closed forms for U and V (eqs. 25-26).
- Guarantees: only convergence is asserted, by analogy with conjugate gradient: "the convergence of this algorithm is guaranteed" (Sec. IV, p. 4). No global optimum, no upper bound on the ISAC objective, no dual certificate. The one "dual variable" (eq. 25b) belongs to the U-subproblem.

## 6. Baselines and numerical results
Baselines: random beamforming (RBF), MRT, ZF, and the same algorithm "with the assumption of ideal amplification" ("Proposed, unknown PA model") (Sec. IV, p. 4).

The paper gives no numerical gain in the text; the following are read from the figures at 600 dpi [READER, about +-0.2 bps/Hz].

Fig. 2(a): Nt = 64, NRF = 16, K = 2, L = 5, P_tot = 13 dBm, SNR = 20 dB; sum of communication rate and sensing MI, 10^3 realizations.
| |b3'|/|b1| | aware | unaware | gap |
|---|---|---|---|
| 0 | 23.2 | 23.2 | 0 |
| 0.1 | 22.0 | 21.2 | 0.8 |
| 0.2 | 21.5 | 19.8 | 1.7 |
| 0.3 | 21.3 | 18.7 | 2.6 (about 14 %) |

At 0.3: ZF about 14.9, MRT about 8.7, RBF about 3.9.

Fig. 2(b): same setting, nominal b3 (|b3|/|b1| = 0.112 [READER]).
| SNR (dB) | aware | unaware | gap |
|---|---|---|---|
| -10 to 5 | - | - | not visible (markers coincide) |
| 10 | 12.6 | 12.4 | about 0.2 |
| 15 | 17.2 | 16.9 | about 0.3 |
| 20 | 22.3 | 21.4 | about 0.9 |
| 25 | 26.5 | 23.9 | about 2.6 |
| 30 | 30.8 | 25.5 | about 5.3 (about 21 %) |

SNR is defined as P_tot/N0 (Sec. IV), and P_tot is fixed in the caption, so the SNR sweep changes the noise level, not the amplifier drive. [READER inference]

Fig. 3: MO convergence, Nt = 16, K = 2, L = 3; plateaus about 2.7, 10, 18.7 bps/Hz at 0, 10, 20 dB.

Fig. 4: Nt = 16, NRF = 4, K = 1, L = 1, P_tot = 20 dBm, SNR = 25 dB; user at 106 deg, target at 60 deg. Proposed against MRT at the user: 7 dB less linear power, 42 dB less nonlinear power; notch of the nonlinear pattern also at the target (p. 5). The comparison is with MRT, not with the unaware version of the algorithm. The reduction of 42 dB is in distortion power at the user direction, not a gain in illumination.

[READER] Operating-point caution. If the polynomial were normalised to mW, 13 dBm over 64 equal elements would give an in-band per-element signal-to-distortion ratio of about 27 dB (model of eqs. 6-7), and 20 dBm over 16 elements about 1 dB. But the MRT curves in Fig. 4 show distortion only about 28 dB below the linear peak, so that normalisation does not reproduce Fig. 4. The true drive level cannot be reconstructed from the paper; do not quote a back-off for it.

## 7. Claim by claim
- **A: partial.** Per-element nonlinear amplifiers with a Bussgang covariance model inside an ISAC precoder design are here already. Absent: constant envelope, saturation, a drive limit, an emission requirement, per-element limits. Quote: "we consider a third-order polynomial to model the PA nonlinearity" (Sec. II-B, p. 2).
- **B: none.** No bound for arbitrary schemes, no per-element output limit, no certificate. The decomposition output covariance = useful part + C_e (eqs. 5-7) is standard and is used only to write the metrics.
- **C: partial.** This is the direct counterpart: an ISAC design with the amplifier model inside the optimisation compared with the same algorithm that assumes ideal amplifiers, and it reports a GAIN at high SNR or strong nonlinearity. The settings differ in four ways: weighted rate + sensing MI instead of illumination; distortion counted as noise for sensing; total-power equality; no best back-off for the unaware design. At SNR <= 10 dB its gap is at most about 0.2 bps/Hz, consistent in tendency with C. It neither contains nor refutes C, but C must be stated with its conditions and this paper cited as the opposite-looking result. Quote: "Fig. 2(b) further indicates that the gain of the proposed algorithm increases with higher SNR." (Sec. IV, p. 4).
- **D: none.** No constant-envelope signal, no leakage limit.
- **E: none.** No clipping, filtering or crest-factor reduction.
- **F: none.** No DC power model or comparison.
- **G: none.** Only a total-power budget and a linear array; no comparison with a per-element limit and no angular-separation sweep.
- **H: none.** Simulation only; amplifier coefficients come from ref. [11].

## 8. Answers to the specific questions
1. **Only a total-power constraint?** Yes. Eq. 14c is the only power constraint: an equality on the mean total amplifier output power, distortion included. The other constraint (14b) is the hybrid structure with unit-modulus phase shifters.
2. **Distortion as noise for sensing too?** Yes. Eq. 11 has |alpha_s|^2 a_s^H C_e a_s in the denominator; the paper calls it "signal-to-noise-and-distortion ratio of the sensing link". This is the opposite of the study's convention. The paper does not discuss that a monostatic receiver could know the distorted transmit signal.
3. **Saturation, back-off, per-antenna or emission limit?** None of them. "Saturation" occurs once, in the introduction, as motivation. Zero hits for back-off, per-antenna, adjacent, ACLR, leakage, out-of-band, emission.
4. **Gain, operating point, best back-off for the unaware design?** Figure readings: about 0.9 bps/Hz (22.3 against 21.4) at SNR 20 dB with the nominal amplifier; about 5.3 (30.8 against 25.5) at 30 dB; about 2.6 (21.3 against 18.7) at 20 dB with |b3'|/|b1| = 0.3; not visible at 5 dB and below. All at P_tot = 13 dBm, Nt = 64, NRF = 16, K = 2, L = 5. The unaware design was NOT given its best back-off: no back-off variable or drive sweep is reported, and P_tot is fixed by an equality. The aware design is held to the same equality, so it also cannot reduce total output power; it can only reshape F. How the unaware precoder is scaled to meet 14c at the real amplifier output is not stated. Part of the gap could therefore vanish against a backed-off unaware design; the paper does not allow this to be decided. [last sentence READER]

## 9. What the authors leave open
Nothing is stated: Sec. V has no future-work sentence and no limitations. Only simplification stated: "For proof of concept, we consider a single point target case with single path model" (Sec. II-A, p. 2).

## 10. What the study can reuse
- Contrast case for claim C: rerun the study's aware/unaware comparison with (i) total-power equality, (ii) distortion as sensing noise (eq. 11), (iii) low noise, and show whether the gain appears and how much remains once the unaware design may back off.
- Eqs. 6-7: third-order special case for a unit test of the Hermite-series covariance model; eq. 17b: closed-form total output power (coefficients 4 and 6).
- Polynomial coefficients b1, b3 (Sec. IV, from ref. [11]) as a non-saturating alternative amplifier curve. Take the normalisation from ref. [11], not from this paper.
- Precedent for treating distortion as noise in sensing: needed as a sensitivity case beside the study's "distortion is useful" convention.
- The observation that the aware gain grows when thermal noise falls below distortion.
- Introduction statement: "existing ISAC-related references usually assume perfect linear amplification" (Sec. I, p. 1), to be cited as the authors' view, not as a fact.

## 11. Keyword scans
Full text of arXiv v1 including references, lower case, line-break hyphens joined.
- Zero hits: back-off, backoff, back off, ibo, obo, rapp, saleh, clip, limiter, per-antenna, per antenna, per-element, per-rf, individual power, constant envelope, constant-envelope, constant modulus, papr, peak-to-average, crest, adjacent, aclr, acpr, leakage, out-of-band, emission, bandwidth, ofdm, single carrier, single-carrier, pulse, filter, root-raised, symbol-level, symbol level, dc power, consum, watt, satellite, leo, line-of-sight, planar, elevation, illuminat, semidefinite, sdp, upper bound, sweep, swept, input power, output power, rescal, power control, limitation, extend, measure, testbed, software-defined, known to, self-interference.
- Non-zero, checked in context: saturat 1 (introduction); modulus 1 (unit-modulus analog beamformer); dual 2 (the word "individual" and the dual variable of eq. 25b); bound 1 (Cramer-Rao bound, ref. [5] description); global 1 (conference name); future 1 ("6G and future networks"); normaliz 1 (Fig. 4 axis); efficien 5 (spectral and energy efficiency in the introduction, "coefficients", title of ref. [7]); experiment 2 (numerical); guarantee 1 (convergence); predistort 1 (title of ref. [11]); gaussian 1 (noise); stationary point 1 (gradient ascent remark, Sec. III).
