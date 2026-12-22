# qureshi2026 - reading record

Notation warning: in this paper K = number of ANTENNAS and M = number of USERS (the reverse of the study's K = 4 users).

## 1. Citation as verified
Hamza Ahmed Qureshi, Abuzar Babikir Mohammad Adam (printed "Abuzar B. M. Adam"), Vu Nguyen Ha, Konstantinos Ntontin, Symeon Chatzinotas, "Physics-Driven Framework for QoS-Constrained Satellite System with Non-Linear PA Distortion", arXiv:2610.26153v1 [eess.SP], 19 Oct 2026, 6 pages. arXiv comment field: "Accepted at IEEE GLOBECOM 2026 Workshops (GC Wkshps)".
Verified with the arXiv API (id_list=2610.26153; only v1 returned) and against the title page. No DOI: the arXiv record gives none, and a Crossref title query (first 3 results inspected, 2026-12-22) did not return the paper. The workshop version was not seen; whether it differs from v1 is unknown.

## 2. What was read
Read level: FULL. All 6 pages, abstract to reference list, as `pdftotext -layout` text and as page images (equations (1)-(26), Algorithm 1, Figs. 1-5 and Table I checked on the images).
Source: <scratch>/c3read/papers/qureshi2026/in.pdf (text: out.txt, raw.txt). Nothing left unread. Refs. [7], [10], [14], [17], [18], to which it delegates parts of the model, were not read here.

## 3. System model
- Array: "uniform rectangular array (URA) of K antenna elements that serve M single-antenna ground users" (Sec. II, pp. 1-2); K = 100 in the simulations (Sec. IV, p. 4).
- Channel: LEO, Starlink satellite, forward link 19 GHz (Ka band per Sec. I-B), user antenna gain 16 dBi, terminal temperature 224.5 K, users random in latitude/longitude (51.0, 5.5) to (54.0, 9.5) (Sec. IV, p. 4). Channel model "adopted and callibrated as in [17] from [18]" (Sec. IV); not written out, so line of sight / fading is not stated. Element spacing, altitude and noise bandwidth are also not given.
- Streams: one per user, linear precoding x = Ws, s ~ CN(0, I_M) (eq. (1)); M up to 10 (Figs. 2-4 use M = 2...10, and 6).
- Sensing: none.
- Waveform: memoryless symbol-level-in-time Gaussian model with block-level linear precoding; no pulse shaping, no single-carrier/OFDM statement (scans in Sec. 11).

## 4. Constraints and hardware
- Power constraint: per antenna, INEQUALITY, on the amplifier INPUT: "||W_(k,:)||^2 <= c_max^2, for all k" (15c), with c_max^2 = 50 (Sec. IV, p. 5). No total-power constraint in (15). The cap is not a hardware-derived output limit: it is "chosen so that the antennas can reach all p_sat in [-4,+3] dB at their output" (Sec. III-B.1, p. 4), i.e. it deliberately allows deep saturation. With c_max^2 = 50 (17 dB) and p_sat = -4...3 dB it corresponds to an input back-off of -21...-14 dB (my arithmetic).
- Amplifier: memoryless "true modified Rapp", one per antenna, eq. (3): AM/AM G(|x|) = |x| / (1 + (|x|/sqrt(p_sat))^(2S))^(1/(2S)), AM/PM phi(|x|) = A|x|^q / (1 + (|x|/B)^q), S = 2, q = 4, A = -0.315, B = 1.137, cited to [13] (Nokia, 3GPP R4-163314, 2016). Small-signal gain is 1. AM/AM depends only on IBO psi_k = p_sat/sigma_xk^2; AM/PM depends on the raw drive (Sec. II-A, p. 2). The unit of phi is not stated.
- Back-off: a result of the optimisation, per antenna; not swept as a parameter. p_sat is swept, -4 to 3 dB (Fig. 3).
- Emission / adjacent-channel constraint: none (scans in Sec. 11).
- DC power: class-B law, per amplifier, P_dc,k = zeta sqrt(P_rad,k), zeta = sqrt(p_sat)/eta_max, eta_max = 0.785 (eq. (12)); P_rad,k = E|z_k|^2 INCLUDES distortion power (eq. (13)); P_con = sum_k P_dc,k is the objective (15a).

## 5. Metrics and design method
- Communication: per-user SINDR, eq. (11): |h^H B w_m|^2 / (interference + h^H C_dd h + sigma^2); distortion counted as noise, with full inter-antenna distortion covariance (8). Rate R_m = log2(1 + SINDR_m).
- Sensing metric: none.
- Problem P0 (15): minimise total DC power subject to a minimum rate per user and (15c). Stated as nonconvex.
- Proposed: self-supervised graph neural network with penalised loss (17), followed by Algorithm 1 (fixed beam directions; Yates-type power update with SINDR of (11); greedy removal of the user with the highest power).
- Guarantees: none claimed for the proposed method: "the convergence guarantee does not hold. Therefore, this power update and greedy admission are a heuristic" (Sec. III-C, p. 4). The SCA reference is named only (SOCP / majorization-minimization, CVXPY/Clarabel); its surrogate, initialisation and stopping rule are not given. No bound on the optimum.

## 6. Baselines and results
Baselines: (i) "SCA (SOCP/majorization-minimization(MM))", distortion-aware, solves the original problem for the users admitted by Alg. 1; (ii) "Linear, Power Scaled up" (see Sec. 8). 750 test samples.
- Users sweep (Fig. 2): proposed vs SCA gap 1.24% at M = 2 to 7.20% at M = 10. Distortion-ignorant baseline needs 13.4% to 52.0% more DC power for M >= 4, and fully served instances fall from 100% to 8%.
- Saturation sweep, M = 6, gamma = 0 dB (Fig. 3): proposed within 3.5-5.2% of SCA; baseline fully serves 24% of instances at p_sat = -4 dB, 74% at the +3 dB end.
- Target sweep, M = 6, gamma = -3...3 dB (Fig. 4): baseline serves 96% down to 24%, with 8.3% to 45.4% more power; proposed within 2-5.7% of SCA.
- Run time (Fig. 5): 36x to 582x faster than SCA.
- Table I (users served, all 750): network only 95.8%, + power control 93.1%, + admission 98.7%.
- Values I read off the figures (about +-1 W), SCA / proposed / baseline: Fig. 2, M = 2: 31/31/31; M = 4: 45/46/52; M = 6: 56/58/84; M = 8: 66/70/106; M = 10: 74/80/121. Fig. 3, -4 dB: 36/37/47; +3 dB: 79/84/124. Fig. 4, -3 dB: 39/40/43; +1 dB: 63/66/96; +3 dB: 78/82/115.
- The quoted baseline percentages are relative to the PROPOSED method, not SCA (121/80 = 1.52; 121/74 = 1.63); inferred from the figures. In Fig. 4 the largest percentage is near gamma = 0...1 dB, not at the highest target.

Reader's inference, not in the paper: with (12), full saturation of all 100 amplifiers costs 100 p_sat/0.785 = 127.4 W at p_sat = 0 dB (50.7 W at -4 dB, 254 W at 3 dB). So P_con implies an average output back-off (OBO) of at most -20 log10(P_con/P_con,max) (upper bound by Jensen, assumes the plotted units are consistent with (12), and p_sat = 0 dB in Figs. 2 and 4, which is not stated but the M = 6 point agrees with Fig. 3 at 0 dB):
| point | SCA OBO at most | baseline OBO at most | extra power of baseline over proposed |
|---|---|---|---|
| M = 2 | 12.3 dB | 12.3 dB | about 0 (curves coincide) |
| M = 4 | 9.0 dB | 7.8 dB | 13.4% (text) |
| M = 6 | 7.1 dB | 3.6 dB | about 44% |
| M = 10 | 4.7 dB | 0.4 dB | 52.0% (text) |
| M = 6, p_sat = -4 dB | 3.0 dB | 0.7 dB | about 27% |

## 7. Claim by claim
- **A: partial.** Shares the LEO planar array, linear Gaussian precoding, one Rapp amplifier (smoothness 2) per element and the correlated-distortion SINDR. Has no constant-envelope branch, no sensing, and the drive cap is a free number, not derived from leakage. Quote: "differentiable Ito-Hermite model of the modified Rapp nonlinear amplifier that models Bussgang-gain and correlated distortion covariance" (Sec. I-B, p. 1; accent on "Ito" dropped here).
- **B: none.** No outer bound, no ideal-amplifier comparison and no dual certificate. Eq. (13) splits radiated power into useful plus distortion power, which is only the bookkeeping behind such an argument.
- **C: partial (contrast, not anticipation).** It compares aware with unaware precoding on the same type of amplifier and reports a large advantage for aware design, with no emission limit and in part deep in saturation; metric is DC power and outage, not illumination. This is the result a reader will hold against claim C, so the study should explain the difference. Quote: "PA ignorant baseline unable to manage nonlinear distortion consumes 8.3 - 52 % higher power while still suffering from significant outage of per-user QoS" (Sec. V, p. 6).
- **D: none.** No constant-envelope signal, leakage limit or pulse shaping.
- **E: none.** No clipping or crest-factor reduction.
- **F: partial.** Uses a class-B DC law with p_sat as a parameter and shows that a larger amplifier costs more DC power for the same demand, i.e. the sizing effect; it compares no waveforms and no DC-power definitions. Quote: "zeta(p_sat) scales the consumed power with increasing p_sat for the same required radiated power" (Sec. IV, p. 5; symbols transliterated).
- **G: none.** Per-antenna cap only; no comparison with a total budget, no angular-separation study.
- **H: none.** Simulation only.

## 8. Specific questions
1. **Same covariance series as a Hermite / Ito series of the Rapp law? Yes.** Eqs. (4)-(8) are the complex Ito-Hermite expansion, taken from [14] (Mollen's thesis): odd orders only, coefficients by projection (5), F_n = ((n+1)/2)! ((n-1)/2)!, a_1 = Bussgang gain, distortion covariance [C_dd]_kk' = sum_{n=3,5,...} a_n^k conj(a_n^k') F_n r|r|^(n-1) (8). Coefficients are numerical integrals (no closed form), N = 41 (21 coefficients), tabulated over 64 p_sat x 700 IBO points (Sec. III-B.1, IV). Difference from a pure AM/AM Rapp law: AM/PM is included, so a_n are complex. I evaluated the formulas (script <scratch>/c3read/scripts/qureshi2026/chk.py, p_sat = 1): the series to n = 41 captures at least 99.9% of the distortion power for IBO >= -5 dB, 99.5% at -10 dB, 97.4% at -17 dB, 96.2% at -21 dB. So "insignificant energy" beyond N = 41 holds except at the extreme overdrive the cap allows. Index caution: (8) prints r_{xk xk'} = sum_m w_{k'm} w*_{km}, the conjugate of E[x_k x_k'*]. A two-antenna Monte Carlo check matches E[d_k d_k'*] only with r = E[x_k x_k'*] = sum_m w_{km} w*_{k'm}; use that form.
2. **Is "Linear, Power Scaled up" a best-back-off distortion-unaware design? Not in the study's sense.** Text: it "solves SOCP problem for linear PA and linear QoS over the admitted users of Alg. 1 for linear PA, and then scaled until the nonlinear QoS per-user is reached or the per-antenna power constraint is met" (Sec. IV, p. 5). When the target is reachable by scaling, stopping there is the smallest sufficient scale for that ONE fixed precoder. But (a) the precoder is not re-solved with a higher linear target or another drive level, so there is no search over a family of unaware designs; (b) when the target is not reached, scaling goes on to the input cap (IBO -21...-14 dB), far past the best back-off; (c) users are those admitted by the proposed algorithm, a set chosen for the aware design. The paper does not say whether plotted baseline power averages over all instances or served ones only; if over all, unserved instances at the cap inflate it. The "back-off sweep, best point" baseline of claim C is therefore stronger and is not tested here.
3. **Emission-based drive limit? None.** The only limits are (15c) and p_sat; zero hits for the emission terms in Sec. 11. The 3GPP reference [13] is used only for amplifier parameters.
4. **Size of the reported gain.** Aware over unaware: baseline uses 13.4-52.0% more DC power for M >= 4 (Fig. 2) and 8.3-45.4% more over the target sweep (Fig. 4), overall "8.3 - 52 %" (Sec. V) = 0.35-1.8 dB in DC power; fully served instances 8% against 100% at M = 10. At M = 2 the curves coincide and both serve 100% (Fig. 2). Under the square-root law (12) and equal loading this would be roughly 0.7-3.6 dB in radiated power (my conversion, indicative only). No illumination or sensing gain is reported.

## 9. Left open by the authors
- "This gap in consumed power can be closed by integrating admission and power control into GNN, which we leave to future work." (Sec. V, p. 6)
- "comparing against an independent admission baseline is also left for future work" (Sec. V, p. 6)
- Stated limits: "the network has 7dB range of p_sat outside which it should be retrained" (Sec. III-B.1, p. 4); power update and admission "are a heuristic" (Sec. III-C, p. 4).

## 10. Reusable for the study
- Independent recent use of Rapp S = 2 per element for a LEO array, and of the series (4)-(8), as support for the model choice.
- AM/PM parameter set q = 4, A = -0.315, B = 1.137 with unit small-signal gain (cited to 3GPP R4-163314) for an AM/PM sensitivity case; check normalisation and units in [13] first. In my check with p_sat = 1 (angle taken in radians) the AM/PM lowers useful-to-distortion ratio from 17.2 to 14.6 dB at IBO 3 dB and from 23.2 to 19.9 dB at IBO 6 dB.
- Test case for claim C: remove the emission limit and allow deep saturation; an aware gain should then appear, as here, and shrink as the leakage limit is tightened. The paper's own M = 2 point (no gain, average OBO at most about 12 dB) points the same way.
- Class-B DC law (12)-(14) with p_sat as sizing parameter for claim F.
- Reporting style: outage (instances fully served) beside mean power.

## 11. Keyword scans
Case-insensitive, on the whole text including references (raw.txt, whitespace collapsed, line-end hyphens tried both joined and kept).
- Zero hits: sensing, radar, ISAC, illuminat, beampattern, leakage, ACLR, ACPR, adjacent, emission, out-of-band, spectral mask, spectral regrowth, mask, 38.108, spectrum, PSD, constant envelope, constant-envelope, symbol-level, clipping, crest, PAPR, peak-to-average, pulse, raised, roll-off, oversampl, single carrier, single-carrier, OFDM, bandwidth, back-off, OBO, bound, semidefinite, certificate, global, optimality, measure, testbed, software-defined, USRP, experiment, total power, sum power, separation, predistort, DPD, line-of-sight, fading.
- Non-zero: backoff 1 ("input-backoff (IBO)"), IBO 4, dual 1 (inside "residual"), angular 2 (inside "rectangular"), 3GPP 1 (ref. [13]), convergence 1, Hermite 6, Bussgang 5, ignorant 4, future 3 (one is a reference title), noise 1.
