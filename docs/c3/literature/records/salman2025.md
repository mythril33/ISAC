# Reading record: salman2025

## 1. Citation as verified
- Murat Babek Salman, Emil Björnson, Özlem Tuğfe Demir, "Hardware Distortion Aware Precoding for ISAC Systems", 2025 59th Asilomar Conference on Signals, Systems, and Computers, Pacific Grove, CA, USA, 26-29 Oct. 2025, pp. 918-922. DOI 10.1109/ieeeconf67917.2025.11443693. arXiv:2512.02153v1 [eess.SP], 1 Dec 2025, 5 pages, 4 figures.
- Verified on Crossref (works record of the DOI: title, authors, event, pages 918-922, 14 references) and on the arXiv API (id_list=2512.02153: one version, v1; comment "5 pages, 4 figures, Asilomar Conference on Signals, Systems, and Computers, 2025"). The task's short title "ISAC precoding with hardware distortion" is not the actual title.

## 2. What was read
- Read level: FULL. All 5 pages (Abstract, Sections I-V, references) read in extracted text and again as page images; Figs. 1-4 enlarged.
- Source: arXiv PDF v1, <scratch>/c3read/papers/salman2025/p.pdf (text: p.txt).
- Not read: the IEEE version of record (not reachable). Differences from arXiv v1 were not checked.

## 3. System model
- Terrestrial base station, M antennas used for both transmission and reception, monostatic; K single-antenna users (Sec. II). Array response [1, e^{j pi sin theta}, ...]: half-wavelength uniform linear array in one angle (after eq. 5). Same M is written for transmit and receive; full-duplex self-interference is not modelled in (5).
- User channel: correlated Rayleigh, h_k ~ CN(0, R_k) (Sec. II-B).
- Transmit signal, eq. (1): x[n] = sqrt(rho_tot) W sqrt(rho) s[n] + sqrt(rho_tot rho_0) w_0 s_0[n] + eta_t[n]; K communication streams plus an optional dedicated radar stream. E[s s^H] = I_K; the distribution of s is not stated.
- Sensing: one point target at theta_0 plus Q clutter sources at theta_q with delays tau_q, receiver distortion eta_r and thermal noise mu, eq. (5).
- Waveform: linear block-level precoding, sample index n in a coherence block. No pulse shaping, no OFDM, no spectrum model (scans, Sec. 11).
- Numbers (Sec. IV): 28 GHz, K = 8, cell radius 1 km, angular spread 5 deg, target at 400-500 m, Q = 5 clutter sources at 20-100 m, clutter RCS power 10-20 dB (uniform), bandwidth 50 MHz, noise -90 dBm, target RCS 1 m^2, M = 64 in Figs. 3-4, kappa = 0.01 as base value. The value of the total transmit power rho_tot is NOT given anywhere; nor is M for Fig. 1.

## 4. Constraints and hardware
- Power constraint: TOTAL power, inequality. Eq. (17c) and (19c): trace(W W^H) <= 1 (normalised by rho_tot). Power-allocation design, eq. (23c): 1^T rho_bar <= 1. Sec. II-A also states sum_{k=0}^K rho_k = 1. No per-antenna constraint.
- Amplifier model: NONE. Transmit hardware is an additive distortion eta_t ~ CN(0, R_t), uncorrelated with the signal, R_t = kappa_t (rho_tot/M) I_M, kappa_t >= 0 (Sec. II-A, unnumbered, citing their ref. [5]). No AM/AM curve, no gain compression, no saturation output power.
  - R_t is the same for every antenna and depends only on rho_tot, not on the precoder or on the actual per-antenna power. Authors' text after (4): "the effective distortion power is primarily determined by the total transmit power, regardless of how it is allocated between communication and sensing signals."
  - Stated validity: "practical if the number of transmitted streams increases, since the distortion is radiated in approximately (K + 1)^2 directions" (Sec. II-A).
- Receiver hardware: eta_r ~ CN(0, R_r), R_r = kappa_r diag(E[z z^H]) = kappa_r sum_{q=0}^Q alpha_q^2 rho_tot (M P(theta_q) + kappa_t) I_M, eq. (6).
- Back-off: none. rho_tot is a fixed, unstated quantity; kappa_t is a free parameter swept from 0.005 to 0.1 (Fig. 3), not tied to drive level.
- Emission / adjacent-channel constraint: none. DC power / efficiency model: none.

## 5. Metrics and design method
- Communication metric: per-user SINR with distortion as noise, eq. (4): term (kappa_t/M)||h_k||^2 in the denominator. Reported as average sum spectral efficiency (SE); no SE formula is printed.
- Sensing metric: signal-to-clutter-plus-noise ratio (SCNR) after receive combining, eq. (8); simplified for large arrays and well separated clutter to eq. (14): Y0 = M a0^2 rho_tot M P(theta_0) / (sigma_mu^2 + kappa_r sum_{q=0}^Q rho_tot a_q^2 (M P(theta_q) + kappa_t)).
- How distortion enters sensing: only as a loss. The numerator of (8) holds the linear part W~ rho~ rho~^H W~^H only; R_t appears in the denominator, reflected by the clutter (q = 1..Q). This is the opposite convention to the study, which counts distortion in the sensing direction as useful. The target echo of the transmit distortion is in neither the numerator nor the clutter sum of (8); it appears only through the receiver-distortion term (q = 0).
- Design 1 (direct precoder), P1 eq. (17): minimise ||W_MMSE - W||_F s.t. Y0(W) >= Gamma_0 and trace(WW^H) <= 1. The SCNR constraint is rewritten as a difference of convex functions (18) and solved by successive convex approximation (first-order Taylor), P2^(i) eq. (19). The user SINR (4) is NOT in the optimisation; W_MMSE (15)-(16) does not contain kappa_t.
- Design 2 (power allocation), P3 eq. (23): fixed MMSE directions (20) plus a sensing beam projected towards the clutter null space (21); a convex quadratic program in the power coefficients.
- Guarantees: none claimed for P1; the authors say a global optimum is "infeasible to obtain ... in polynomial time" (Sec. III-B). No convergence statement, no bound, no duality.
- Reader's inference (not stated by the authors): in (14), (18) and (22) kappa_t appears only in the product kappa_r*kappa_t, as a constant that the precoder cannot change, and is small against M P(theta_q), whose angular average is about 1. d_q in (18) is proportional to kappa_r. Setting kappa_r = 0 removes every clutter term. The aware-versus-unaware gain of Fig. 1 therefore comes from knowing the RECEIVER distortion raised by clutter, hardly from knowing the transmit distortion.

## 6. Baselines and main results
Values marked (read) were read off the plots by eye.
- Baselines: ideal hardware; distortion-unaware precoder (same design with kappa_r = kappa_t = 0); communication-only MMSE; precoding against power allocation.
- Fig. 1 (CDF of SCNR, Gamma_0 = 0.5 = -3 dB, kappa_r = kappa_t = 0.01): the aware precoder has median about -2.8 dB (read) and lies close to ideal hardware; the unaware precoder has median about -10 dB (read; CDF 0.51 at the left axis limit) and meets -3 dB in about 2-3 % of cases (read). Unaware power allocation: CDF about 0.78 already at -10 dB (read). The aware power allocation sits almost exactly at -3 dB.
- Fig. 2 (average sum SE against M): at M = 64, communication only 39.5 / 37, aware precoding 33 / 28, aware power allocation 27.5 / 15 bps/Hz (ideal / imperfect; read). At M = 200: 54.5 / 51.5, 53 / 49, 53 / 45 (read).
- Fig. 3 (M = 64, kappa_r = 0.01, kappa_t 0.005 to 0.1): aware precoding 28.8 to 21, power allocation 15.6 to 8.2 bps/Hz; ideal 32.8 and 27.3 (read).
- Fig. 4 (M = 64, kappa_t = 0.01, kappa_r 0.005 to 0.1): aware precoding 28.5 to 24.7, power allocation 16.6 to 9.7 bps/Hz (read). The text says "approximately 5 bps/Hz degradation versus approximately 10 bps/Hz"; the plot gives 3.8 and 6.9 over the sweep, or 8.1 and 17.6 at 0.1 against ideal hardware, so do not cite 5/10 without this remark.
- No unaware curve is shown for SE; the gain over the unaware design is shown only as SCNR in Fig. 1, and the two designs are not compared at equal communication rate.

## 7. Claim by claim
- A: PARTIAL. An ISAC precoding model with transmit distortion as noise at the users, but additive isotropic distortion under a total power limit; no amplifier curve, no constant envelope, no leakage-derived drive. Quote (Sec. II-A): "In this work, we adopt the uncorrelated additive distortion model, where its second-order statistics can be modeled as Rt = κt ρtot/M IM, where κt ≥ 0 is the hardware distortion factor [5]."
- B: NONE. No bound, no per-element output power, no dual certificate. The only optimality remark is that P1 cannot be solved globally in polynomial time.
- C: PARTIAL, as an apparently opposite result in a different model. The paper reports large gains of distortion-aware over distortion-unaware precoding. The gain is in SCNR with clutter and receiver distortion, at one fixed power, with no back-off tuning for the unaware design. The study's finding (illumination, transmit amplifier, emission limit, best back-off for the unaware design) is neither contained nor refuted. The study should cite this paper and explain the difference. Quote (Abstract): "Numerical results confirm the effectiveness of the proposed approaches in overcoming hardware- and clutter-induced limitations, demonstrating significant performance gains over distortion-unaware designs."
- D: NONE. No constant-envelope signal, amplifier curve or leakage limit.
- E: NONE. No clipping or crest-factor reduction.
- F: NONE. No DC power model.
- G: NONE. Total power only; no per-element comparison. (Remarks that SE loss falls with M and that SCNR is higher when a user is close to the target, Sec. IV, are not about a per-element limit.)
- H: NONE. Simulation only.

## 8. Answers to the specific questions
- Power constraint: total power, inequality, trace(WW^H) <= 1, eqs. (17c), (19c); 1^T rho_bar <= 1, eq. (23c).
- Amplifier model: none; additive uncorrelated Gaussian distortion R_t = kappa_t rho_tot/M I_M (Sec. II-A).
- Emission or back-off rule: none; kappa_t is a free parameter, 0.005-0.1 (Fig. 3).
- Sensing metric: SCNR, eq. (8), simplified in (14). Not illumination; distortion is not counted as useful.
- Bound on the gain of distortion-aware design: no.
- Emission-derived drive limit: no.
- Constant envelope against backed-off or clipped linear transmission through an amplifier model: no.
- Claims A to F: none is anticipated. A and C have partial contact.

## 9. Left open by the authors
- Sec. V: "Future work will extend this framework to wideband systems and multi-target scenarios."
- Stated limits: distortion model "becomes practical if the number of transmitted streams increases" (Sec. II-A); no global optimum (Sec. III-B); eq. (14) needs a large array and "sufficient angular separation between the target and clutter sources" (Sec. III-A).

## 10. What the study can reuse
- As the contrast case for claim C: state that the aware-design gain reported here is for receiver distortion with clutter and an unaware design without back-off tuning.
- As an example of the common isotropic model R_t = kappa_t rho_tot/M I_M, which has no drive dependence: the study's Rapp/Hermite covariance can be compared against it (is the distortion isotropic for K = 4 streams?). The "(K + 1)^2 directions" remark (Sec. II-A, attributed there to ref. [5]) is the argument to test.
- Eq. (8) shows the alternative convention (transmit distortion only harmful in sensing); useful as a sensitivity check of the convention "distortion counts as useful".
- Follow-up references: their [8], Akca et al., ICCSPA 2024, 10.1109/ICCSPA61559.2024.10794378 (described as analysing power amplifier nonlinearities on the sensing SNR in ISAC), and [14], He et al., WCNC 2024, 10.1109/WCNC57260.2024.10571197 (transmit distortion noise, sensing SNR maximised under communication constraints). Not read here.
- Relevance caution: the introduction's statement about earlier work concerns receiver impairments and clutter only; it does not support any gap statement on amplifier or emission limits.

## 11. Keyword scans
Script <scratch>/c3read/scripts/salman2025/scan_ns.py, case-insensitive, whitespace and hyphens removed before matching, on two independent extractions of the full text including references (p2.txt from pdf2txt.py, p3.txt from pdftotext).
- Zero hits: per antenna, per element, saleh, limiter, bussgang, hermite, backoff, leakage, aclr, acpr, adjacent, out of band, emission, 3gpp, 38.108, regrowth, constant envelope, constant modulus, symbol level, papr, peak to average, crest, clipp, dc power, consumption, satellite, line of sight, planar, ofdm, pulse, single carrier, lagrang, certificate, semidefinite, convergence, measure, experiment, testbed, illuminat.
- Hits that are not the concept: "rapp" 2 (letters of "Taylor approximation" and of one reference); "mask" 1 ("masks target echoes"); "leo" 1 ("multiple-output"); "polynomial" 1 ("polynomial time"); "saturat" 1 (clutter saturating the receiver front end, Sec. I); "bound" 2 (Cramér-Rao bound of other works, and a reference title); "dual" 3 ("residual", two reference titles); "filter" 3 (spatial matched filter); "efficiency" 4 (spectral, general, and energy efficiency in the title of ref. [5]).
- "amplifier" 2: only the description and the title of ref. [8]. "nonlinear" 3: refs. [8], [9] and one sentence in Sec. IV; no nonlinear function is defined. "wideband" 1: future work. "total transmit power" 3. "trace(" 2: (17c), (19c).
