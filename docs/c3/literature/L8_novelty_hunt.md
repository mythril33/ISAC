# L8 — Adversarial novelty hunt for C3 (payload-aware ISAC transmit design for LEO satellites)

Date of search and reading: 2026-12-22. Formulation checked against: `docs/c3/FORMULATION.md` v0.1 (commit
493166d). All "FORMULATION x.y" section numbers below are v0.1 numbers. In v0.2 the same material sits at:
amplifier statistics 3.2 -> 3.3, communication metric 3.3 -> 3.4, sensing metrics 3.4 -> 3.5, payload power
3.5 -> 3.2, scenarios 5 -> 7, out of scope 6 -> 8; RQ1 was renamed B1.
Bibliography: `docs/c3/literature/L8.bib` (45 entries: 41 generated from OpenAlex API responses, 4 added by the
verifier; all checked against Crossref and the arXiv API, see the section "Verification" at the end).

## 0. Result in ten lines

1. No work was found that combines {satellite downlink} x {ISAC} x {per-element amplifier non-linearity}. The closest
   satellite works are: per-feed power constraint in LEO ISAC beamforming (yin2022rate), low-resolution DACs in LEO
   ISAC (liu2024rate), and constant-envelope single-stream THz inter-satellite ISAC (dong2026performance).
2. The terrestrial version of RQ2 exists. zhang2025distortion designs distortion-aware ISAC beamforming with a
   third-order polynomial amplifier, the Bussgang decomposition and the same SINDR as FORMULATION 3.3. Four further
   works do variants (sharma2026graph, zhang2026paaware, xiu2025distributed, salman2025hardware).
3. D1 (per-element power, semidefinite relaxation, dedicated sensing streams) is liu2020joint (with a beam-pattern
   matching objective). A total-power versus per-antenna comparison exists terrestrially (liu2018mumimo: 1.7 dB SINR,
   20-element linear array, i.i.d. Rayleigh channel, 10 users). yin2022rate uses the per-feed constraint on a LEO
   satellite with 9 feeds, one feed per beam; yin2022rsma (abstract) uses a per-antenna constraint in a satellite
   scenario as well.
4. D4 (constant-modulus symbol-level ISAC waveform on the complex-circle manifold) is liu2021dual; wu2025quantized
   adds phase quantisation. Neither puts an amplifier model in the comparison with linear precoding. At waveform
   level (one transmit chain, no precoding) such a comparison exists: bouziane2025constant passes a constant-envelope
   waveform and CP-OFDM through a Saleh amplifier model at stated input back-off (added by the verifier).
5. For line-of-sight steering vectors, per-element power is automatically equal for any superposition of steered
   beams (identity E11, checked numerically). RQ1 as written will return "no loss" over most of its sweep.
6. Verdicts: RQ1 partly closed and weak; RQ2 partly closed (terrestrial core closed, satellite + per-element
   saturation + Rapp + back-off open); RQ3 open as a quantified comparison, closed as a waveform-design problem.
7. The sharpest contribution not shown to be taken is in section 8.

Read levels used below: **A** = full text read; **A-part** = full text obtained, only the listed sections read;
**B** = abstract only; **C** = title and metadata only. A statement about a paper never goes beyond its level.
Quotes are verbatim except that line-break hyphenation and PDF spacing artefacts are removed.

## 1. Scope and method

Target: any published or preprint work, 2019-2026 (older foundational works added when cited by the hits), in
{satellite, LEO, NTN} x {ISAC, DFRC, joint radar-communication} x {per-antenna power, constant modulus / constant
envelope, amplifier non-linearity, Bussgang, hardware impairments, payload constraints, back-off}; plus the terrestrial
ISAC versions of RQ2 and RQ3; plus the satellite communication-only versions (to judge how much is re-parameterisation).

Sources: OpenAlex works API (`search=`, `filter=cites:`) and arXiv API (`export.arxiv.org/api/query`). Full texts:
arXiv PDFs only (21 downloaded to the scratch area, text extracted with `pdf2txt.py`). Crossref used once in the
search (the verification pass later looked up every DOI in Crossref).
117 distinct queries; full list in Appendix A. Citation following: works citing zhang2025distortion (13),
salman2025hardware (4), dong2026performance (6), dong2025fundamental (5), dong2026distortion (0), liu2024rate (62),
yin2022rate (52), wu2025quantized (25), and works citing you2022beam filtered by "amplifier", "per-antenna",
"constant modulus", "hardware" (20, 43, 20, 65).

Limits of the method: recall depends on OpenAlex and arXiv indexing; IEEE Xplore, Google Scholar, Semantic Scholar
and publisher sites are not reachable. A negative result here means "not found by these 117 queries", not "does not exist".

Two small numerical checks were run (numpy, seconds): `papc_check.py` (E11) and `chk3.py` (E1, E7). They are in the
scratch area, not in the repository; the numbers are reproduced in section 5.

## 2. Table of works

Existence verified by: OA = OpenAlex record returned by the API (record id in the .bib note); AX = arXiv PDF downloaded
and opened; CR = Crossref record.

| Key | Work (short) | Identifier | Read level | Verified |
|---|---|---|---|---|
| zhang2025distortion | Zhang et al., Distortion-aware hybrid beamforming for ISAC, IEEE Commun. Lett. vol. 30 (2026) | doi 10.1109/lcomm.2025.3649126; arXiv 2507.14018v1 | A (arXiv v1, all 5 pages; the journal version was not seen) | OA, AX |
| salman2025hardware | Salman, Björnson, Demir, Hardware distortion aware precoding for ISAC, Asilomar | doi 10.1109/ieeeconf67917.2025.11443693; arXiv 2512.02153v1 | A (v1, all 5 pages) | OA, AX |
| yin2022rate | Yin, Clerckx, RSMA for DFRC satellite systems, WCNC | doi 10.1109/wcnc51071.2022.9771644; arXiv 2203.14067v1 | A (v1; Sec. III algorithm derivation skimmed) | OA, AX |
| dong2026distortion | Dong, Akan, Distortion is not noise (kappa model, monostatic ISAC), IEEE WCL | doi 10.1109/lwc.2026.3697114; arXiv 2603.10958v1 | A (v1, pages 1-4; on page 5 only the last sentence of the conclusion) | OA, AX |
| liu2024rate | Liu, Yin, Shin, Clerckx, RSMA for quantized ISAC LEO, IEEE TWC | doi 10.1109/twc.2024.3429229; arXiv 2402.09253v2 | A-part (abstract, contributions, Sec. II signal and DAC model, energy model eq. 18-21, constraint 26b) | OA, AX |
| dong2026performance | Dong, Akan, Hardware-constrained THz inter-satellite MIMO-ISAC, IEEE TCOM | doi 10.1109/tcomm.2026.3686700; arXiv 2512.13652v1 | A-part (Sec. I, eq. 16-17, critical-SNR paragraph, Remark "Directional Distortion") | OA, AX |
| dong2025fundamental | Dong, Akan, Fundamental limits of THz inter-satellite ISAC under hardware impairments | arXiv 2509.15902v1 | B (abstract on page 1 of the PDF) | OA, AX |
| xiu2025distributed | Xiu et al., Distortion-aware robust optimisation, movable-antenna cell-free ISAC | arXiv 2508.13839v3 | A-part (motivation, eq. 1-8, problem 25, Fig. 6 text) | OA, AX |
| liu2021dual | R. Liu et al., DFRC waveform design: symbol-level precoding, IEEE JSTSP | doi 10.1109/jstsp.2021.3111438; arXiv 2108.05043v1 | A-part (Sec. II-D with eq. 9, two passages of Sec. VI) | OA, AX |
| wu2025quantized | Wu et al., Quantized constant-envelope waveform design, massive MIMO DFRC, IEEE JSAC | doi 10.1109/jsac.2025.3531562; arXiv 2403.06185v1 | B + Sec. I read + keyword scan of full text | OA, AX |
| liu2020joint | X. Liu et al., Joint transmit beamforming for MU-MIMO communications and MIMO radar, IEEE TSP | doi 10.1109/tsp.2020.3004739; arXiv 1912.03420v2 | A-part (abstract, Sec. II constraint passage, section headings; keyword scan) | OA, AX |
| liu2018mumimo | F. Liu et al., MU-MIMO communications with MIMO radar, IEEE TWC | doi 10.1109/twc.2018.2803045; arXiv 1707.00519v1 | A-part (Sec. I passage, system-model assumption 2, first paragraph of Sec. VI, Fig. 7 text) | OA, AX |
| liu2018toward | F. Liu et al., Toward DFRC systems: optimal waveform design, IEEE TSP | doi 10.1109/tsp.2018.2847648; arXiv 1711.05220v1 | B + keyword scan of full text | OA, AX |
| liu2021cramer | F. Liu et al., CRB optimisation for joint radar-communication beamforming, IEEE TSP vol. 70 (2022) | doi 10.1109/tsp.2021.3135692; arXiv 2101.12530 (not downloaded) | C | OA |
| aghdam2020distortion | Aghdam et al., Distortion-aware linear precoding, massive MIMO downlink, non-linear PAs | arXiv 2012.13337v2 | A-part (Sec. I, II-B, II-C, III-A, IV-A, opening of VI) | OA, AX |
| you2022massive | You et al., Massive MIMO hybrid precoding for LEO satcom, non-linear PAs, IEEE TCOM | doi 10.1109/tcomm.2022.3182757; arXiv 2206.04250v1 | A-part (contributions, Sec. II-B/C with eq. 5-11, Fig. 5 text) | OA, AX |
| you2022beam | You et al., Beam squint-aware ISAC, hybrid massive MIMO LEO, IEEE JSAC | doi 10.1109/jsac.2022.3196114; arXiv 2203.00235v1 | B + keyword scan of full text | OA, AX |
| salman2024performance | Salman, Demir, Björnson, ISAC with 1-bit DACs, ISWCS | doi 10.1109/iswcs61526.2024.10639073; arXiv 2607.23216v1 | A-part (Sec. I, eq. 5-9, Fig. 1 text) | OA, AX |
| sheemar2026fundamental | Sheemar et al., Monostatic JCAS in LEO satellites (full duplex) | arXiv 2611.01164 | B + keyword scan of full text | OA, AX |
| park2025bistatic | Park et al., Bistatic ISAC framework for LEO: rate splitting, IEEE TAES | doi 10.1109/taes.2025.3603500; arXiv 2407.08923v1 | B (abstract of arXiv v1, a 33-page preprint whose author list differs from the journal version) + keyword scan of the v1 text | OA, AX |
| yin2024integrated | Yin et al., ISAC enabled LEO satellite systems, IEEE Network | doi 10.1109/mnet.2024.3371172; arXiv 2304.00941v2 | C + keyword scan of full text | OA, AX |
| wang2024massive | Wang et al., Massive MIMO-ISAC with 1-bit ADCs/DACs | arXiv 2405.15553v3 | C + keyword scan of full text | OA, AX |
| sharma2026graph | Sharma et al., GNN real-time hybrid beamforming for distortion-aware ISAC, IEEE WCL | doi 10.1109/lwc.2026.3748523 | B | OA |
| zhang2026paaware | M. Zhang et al., PA-aware partially-connected hybrid beamforming, wideband ISAC, IEEE J. Microwaves | doi 10.1109/jmw.2026.3728101 | B | OA |
| he2026beamforming | He et al., Beamforming for multiuser multi-target ISAC with transceiver hardware impairments, IEEE TWC | doi 10.1109/twc.2026.3655924 | B | OA |
| dai2026multiuser | Dai et al., Multi-user ISAC beamforming, hardware impairments of linear PAs, WCNC workshops | doi 10.1109/wcncw67598.2026.11555318 | B | OA |
| dai2024joint | Dai et al., Joint radar-communication beamforming, hardware impairments and imperfect CSI, IEEE WCL | doi 10.1109/lwc.2024.3395503 | B | OA |
| akca2024guc | Akca, "Güç yükselteci destekli ISAC" (thesis, Istanbul Technical University) | OpenAlex W7111885479 (no DOI) | B (English abstract in OpenAlex) | OA |
| akca2024integrated | Akca et al., ISAC with power amplifier impairment, ICCSPA | doi 10.1109/iccspa61559.2024.10794378 | B (abstract in OpenAlex, read by the verifier) | OA |
| ismail2024robustness | Ismail et al., Robustness of ISAC waveforms to PA distortion, JC&S | doi 10.1109/jcs61227.2024.10646258 | B | OA |
| li2026hardware | Li et al., Hardware impairments in ISAC systems: a comprehensive survey, IEEE COMST | doi 10.1109/comst.2026.3733082 | B | OA |
| xiao2024distortion | Xiao, You, Wang, Gao, Distortion-aware beamforming, multi-beam satcom, non-linear PAs, Sci. China Inf. Sci. | doi 10.1007/s11432-023-3969-4 | C (no abstract in OpenAlex or Crossref) | OA, CR |
| tsinos2020constant | Tsinos, Arora, Ottersten, Constant-envelope precoding for satellite systems, ICASSP | doi 10.1109/icassp40776.2020.9053717 | B | OA |
| cailleux2026spatial | Cailleux et al., Spatial behaviour of intermodulation distortion in multibeam satcom (Zenodo) | doi 10.5281/zenodo.23942522 | B | OA |
| mollen2018spatial | Mollén et al., Spatial characteristics of distortion radiated from antenna arrays, IEEE TWC | doi 10.1109/twc.2018.2861872 | C | OA |
| sandrin1973spatial | Sandrin, Spatial distribution of intermodulation products in active phased array antennas, IEEE Trans. Antennas Propag. | doi 10.1109/tap.1973.1140612 | C | OA |
| mohammed2013perantenna | Mohammed, Larsson, Per-antenna constant envelope precoding, IEEE TCOM | doi 10.1109/tcomm.2013.012913.110827 | C | OA |
| moghadam2018energy | Moghadam et al., Energy efficiency of MIMO hybrid beamforming with non-linear PAs, IEEE TWC | doi 10.1109/twc.2018.2865786 | C | OA |
| lukito2025learning | Lukito et al., Learning to design transceiver for ISAC: satellite perspective, IEEE TWC | doi 10.1109/twc.2025.3560619 | B | OA |
| elbir2024hybrid | Elbir et al., Hybrid beamforming for ISAC with low resolution DACs, IEEE WCL vol. 14 (2025) | doi 10.1109/lwc.2024.3489632; arXiv 2411.02827 (not downloaded) | C | OA |
| gourar2025ambiguity | Gourar et al., Ambiguity function of OFDM-based ISAC signals under non-ideal PAs | arXiv 2512.09803 | C | OA |
| bouziane2025constant | Bouziane, Arslan, Constant-envelope ISAC via FM-OFDM (added by the verifier) | arXiv 2508.16107v2 | A-part (abstract, simulation set-up paragraph on p. 7, Fig. 4 discussion on p. 7-8; keyword scan) | AX |
| yin2022rsma | Yin, Mao, Dizdar, Clerckx, RSMA for 6G, Part II: interplay with ISAC, IEEE Commun. Lett. (added by the verifier) | doi 10.1109/lcomm.2022.3192032; arXiv 2205.02462 | B (arXiv abstract) | CR, AX |
| bazzi2023tunable | Bazzi, Chafii, ISAC waveforms with tunable PAPR, IEEE TWC (added by the verifier) | doi 10.1109/twc.2023.3250263 | B (abstract in OpenAlex) | CR, OA |
| mirabella2026impairment | Mirabella et al., Impairment-aware sensing in SETFS (added by the verifier) | arXiv 2612.15339v1 | B (abstract in OpenAlex) | AX, OA |

Verification pass: every DOI above was also looked up in Crossref and every arXiv identifier in the arXiv API. All 41
original works exist with the stated titles. Crossref cannot confirm three records (no Crossref DOI): the ETH DOI of
aghdam2020distortion (the work itself is confirmed as arXiv 2012.13337), the Zenodo record cailleux2026spatial and the
thesis akca2024guc; the last two rest on OpenAlex alone. Year corrections from Crossref, applied in the .bib without
changing keys: zhang2025distortion is volume 30, 2026 (first online 2025-12-29); liu2021cramer is volume 70, 2022;
elbir2024hybrid is volume 14 issue 1, January 2025. Author-name corrections are listed in "Verification".

## 3. The closest fifteen works

Each entry: model / constraints / method / result / quotes / overlap with RQ1-RQ3 and D0-D4 / what remains new.

### 3.1 zhang2025distortion — the terrestrial D3 (read level A)

- Model: monostatic base station, partially-connected hybrid array (uniform linear array, N_t antennas, N_RF chains),
  K single-antenna users with multipath channels, one point target. One non-linear amplifier per antenna,
  third-order memoryless polynomial. Bussgang decomposition with B = beta_1 I + 2 beta_3 (F F^H ∘ I) (their eq. 6)
  and C_e = 2|beta_3|^2 F F^H ∘ |F F^H|^2 (eq. 7).
- Metrics: user SINDR (eq. 9), identical in form to FORMULATION 3.3. Sensing "signal-to-noise-and-distortion ratio"
  (eq. 11) with the distortion in the denominator: the distortion is treated as noise for sensing as well.
- Constraint: one equality on total radiated power after the amplifiers, E||phi(F_A F_D s)||^2 = P_tot (eq. 14c).
  No per-element limit, no saturation level, no back-off variable.
- Method: weighted sum of user rates and sensing mutual information; penalty reformulation; alternating optimisation
  with conjugate-gradient manifold optimisation on a fixed-Frobenius-norm manifold, then hybrid decomposition.
- Result: gain over MRT, ZF and a distortion-unaware version of the same algorithm, growing with |beta_3| and SNR
  (Fig. 2). Fig. 4 plots the "linear and nonlinear beam pattern".
- Quotes: Sec. I, p. 1: "existing ISAC-related references usually assume perfect linear amplification."
  Sec. IV, p. 4-5, on Fig. 4 (one user, one path, N_t = 16): with the MRT precoder "the nonlinear pattern is also
  beamformed towards the user"; "the nonlinear power at the user
  direction of the proposed algorithm has a remarkable 42 dB reduction. The notch of the nonlinear pattern also
  appears at 60° where the target is located."
- Overlap. RQ2: the statement of the problem, the Bussgang model, the SINDR, the distortion-aware design, the
  comparison with a distortion-unaware design, and a plot of where the distortion goes are all here. D3: same idea,
  same class of method (first-order on a manifold). D2: their "unknown PA model" curve is D2 without a back-off search.
  RQ1, RQ3, D1, D4: none.
- Not in the paper: per-element saturation, Rapp or any model with hard saturation, back-off as a variable, minimum-rate
  (Pareto) formulation, planar array and line-of-sight satellite geometry, sensing metric with known distortion,
  out-of-coverage radiation, equal-hardware and equal-DC-power comparison, symbol-level Monte Carlo validation of the
  Bussgang statistics (the reported averages are over 10^3 channel realisations of the closed-form rate).
  Text search of the full extracted text: "saturation" occurs once (Sec. I, motivation); "back-off", "IBO", "Rapp",
  "per-antenna", "peak" and "PAPR" do not occur.

### 3.2 salman2025hardware (read level A)

- Model: base station with M antennas, K users (correlated Rayleigh), monostatic target, Q clutter sources. Transmit
  distortion by the aggregate uncorrelated model R_t = kappa_t (rho_tot / M) I; receive distortion proportional to
  received power.
- Method: closed-form sensing signal-to-clutter-plus-noise ratio; precoder closest to MMSE subject to a sensing
  constraint (successive convex approximation); a power-allocation variant (quadratic program).
- Quotes: abstract: "their effect on sensing performance remains unexplored"; Sec. II-A, p. 2: "the uncorrelated
  distortion model becomes practical if the number of transmitted streams increases, since the distortion is radiated
  in approximately (K + 1)^2 directions [5]."
- Overlap. RQ2: "distortion-aware versus distortion-unaware ISAC precoding" as a question is taken, but with isotropic
  distortion and no amplifier model. Total power only. RQ1, RQ3: none.
- Remains new: everything that depends on the distortion being beamformed (few streams), which is the regime of
  FORMULATION section 5 (K = 2..8).

### 3.3 yin2022rate — per-feed power on a LEO ISAC satellite (read level A)

- Model: LEO satellite, N_t = 9 feeds (single feed per beam, uniform circular array), K = 9 beams (users inside a
  beam served in time division), 20 GHz, 1000 km, bistatic receiver (N_r = 10) on a buoy or balloon. Rate splitting.
  No amplifier appears anywhere in the paper (the word does not occur in the text); the transmitter is ideal.
- Constraint: diag(P P^H) = (P_t / N_t) 1 (their eq. 17b), equality.
- Method: minimise the trace of the Cramér–Rao bound subject to rate constraints; semidefinite programming with
  successive convex approximation.
- Quote: Sec. II, p. 2: "Due to the lack of flexibility in sharing energy resources amongst satellite feeds, we
  consider a per-feed available power constraint".
- Overlap. RQ1: the per-element constraint on a LEO ISAC transmitter is taken (2022). D1: same constraint set, different
  objective (CRB instead of illumination gain). No comparison with a total-power design (the baseline is SDMA-based
  beamforming; "total" occurs only in "total transmit power budget", the name of P_t), so the *loss* is not reported.
  RQ2, RQ3: none.
- Remains new for RQ1: the size of the loss against total power, as a function of angular separation, for a
  direct-radiating planar array.

### 3.4 liu2024rate — hardware-aware LEO ISAC, but DACs not amplifiers (read level A-part)

- Model: LEO, monostatic, rate splitting, low-resolution DACs through the additive quantisation noise model
  x_q = Delta x + epsilon (eq. 8-10). Amplifier enters only as a constant efficiency: "kappa is the power amplifier
  (PA) efficiency" (p. 6). Constraint tr(Delta P P^H Delta) <= P_t (eq. 26b): total power.
- Objective: max-min energy efficiency under a CRB constraint.
- Overlap: closest published "satellite x ISAC x transmitter hardware non-ideality". The quantisation model is
  structurally a Bussgang model with diagonal gain, but the distortion is uncorrelated across elements. RQ1-RQ3: none
  directly. Quantised converters are out of scope in FORMULATION section 6, so no conflict.

### 3.5 dong2026performance and dong2025fundamental — satellite, ISAC, amplifier, constant envelope, but an inter-satellite point-to-point link (A-part, B)

- Model: THz LEO-to-LEO link, one data stream, phase-only precoding, per-element constant envelope
  x = sqrt(P_tx/N_t)[e^{j theta_1},...,e^{j theta_Nt}]^T (eq. 17 context). Hardware lumped into a quality factor
  Gamma_eff (amplifier, converters, phase noise). Capacity ceiling and sensing bounds; no beamformer optimisation over
  users, no downlink.
- Quotes: Sec. I, p. 1: "conventional linear MIMO precoding schemes, such as Singular Value Decomposition (SVD) or
  Zero-Forcing (ZF), become practically infeasible due to their inherently high Peak-to-Average Power Ratio (PAPR)";
  "rather than pursuing spatial multiplexing, the array gain is leveraged ... effectively employing an equivalent
  single-stream architecture". Remark (Directional Distortion): "the distortion beamforms coherently with the signal
  toward the receiver".
- Overlap. RQ3: the *argument* that a satellite must transmit constant envelope is made, and linear precoding is
  dismissed, not evaluated. No comparison of constant envelope against backed-off linear precoding. RQ2: the
  beamformed-distortion effect is stated for one beam. RQ1: none.
- Remains new: multi-user downlink; a quantified comparison instead of an assertion.

### 3.6 dong2026distortion — known distortion is not sensing noise (read level A)

- Model: single-antenna monostatic OFDM, Rapp amplifier g(x) = x [1 + (|x|/A_sat)^{2p}]^{-1/(2p)}, input back-off
  defined as A_sat^2 / P_X, phase noise.
- Result: Cramér–Rao bounds with the amplifier output treated as the known waveform; the aggregate model overestimates
  the sensing loss by a factor (1 + |alpha_s|^2 sigma_d^2 / sigma^2) (Theorem 2).
- Quotes: abstract: "the transmitter can monitor its distorted transmit waveform"; Theorem 1: the degradation "remains
  below 1.1 dB for IBO >= 3 dB" (Rapp p = 3, 16-QAM); Sec. V: "The kappa overestimation grows from <1 dB at low SNR to
  12 dB at SNR = 30 dB with IBO = 3 dB".
- Overlap: this is the published justification of the "R = R_y if the transmitter monitors its amplifier outputs"
  branch of metric S1. It is waveform-level (one antenna). It names salman2025hardware as a work that inherits the
  distortion-as-noise assumption for sensing. Its conclusion (p. 5) leaves the array case open: "Extension to MIMO,
  memory PA effects, I/Q imbalance, and multi-target scenarios is left for future work."
- Remains new: the array-level consequence. With an array the known distortion has its own spatial pattern (E7), so it
  adds illumination in some directions and none in others; no work found designs the beamformer under the asymmetric
  model (distortion useful for monostatic sensing, harmful for users).

### 3.7 xiu2025distributed (read level A-part)

- Model: cell-free ISAC, movable antennas, per-antenna amplifiers with the third-order polynomial
  z = beta_1 x + beta_3 x|x|^2 (eq. 1), uncertain beta_3 (bounded), Bussgang gain beta_1 I + 2 beta_3 diag{W W^H}
  (eq. 7), distortion covariance 2|beta_3|^2 (W W^H ∘ |W W^H|^2) (eq. 8).
- Constraint: ||W_a||_F^2 <= P_t per access point (eq. 25b): total power per array. CRLB constraint for sensing.
- Method: worst-case robust design, graph neural network.
- Overlap. RQ2: distortion-aware ISAC with robustness to amplifier parameter uncertainty is taken. RQ1, RQ3: none.

### 3.8 liu2021dual — the terrestrial D4 (read level A-part)

- Model: multi-antenna DFRC base station, K users with PSK, constructive-interference constraints, beampattern
  matching, constant modulus per antenna and per symbol: |x_m[n]| = sqrt(P_tot / M) (eq. 9).
- Method: two algorithms; one is a Riemannian (constant-modulus manifold) method inside an augmented Lagrangian.
- Quotes: Sec. II-D: "each transmit antenna uses its maximal available power to transmit the radar waveform in order
  to achieve the highest power efficiency"; the constant modulus "guarantees an extraordinarily low peak-to-average
  power ratio (PARR), which is earnestly pursued in commercial radar systems employing low-cost and non-linear
  amplifiers."
- Overlap. D4: same constraint, same manifold, same pair of objectives (multi-user interference against beampattern).
  RQ3: the comparison with block-level precoding in Sec. VI-B is made with ideal amplifiers ("can exploit more DoFs
  than the linear block-level precoding approach"); no amplifier model, no back-off. Text search of the full
  extracted text: "amplifiers" occurs twice (Sec. I and the Sec. II-D quote above); "back-off", "saturation" and
  "PAPR" do not occur.
- Remains new for RQ3: the amplifier in the loop on both sides of the comparison.

### 3.9 wu2025quantized (read level B + Sec. I)

- Abstract: quantised constant-envelope waveform for massive MIMO DFRC, beampattern error minimised under
  constructive-interference constraints, inexact augmented Lagrangian.
- Quote, Sec. I: "when constant-envelope (CE) waveforms are transmitted, the PAs can operate close to saturation
  without distortion and achieve their highest efficiency [12]."
- Keyword scan of the full text: "amplifier" appears only in the abstract, in Sec. I and in one reference title;
  "back-off" and "backoff" do not appear. So no amplifier model is used (statement limited to that scan).
- Overlap: D4 with a finite phase alphabet. RQ3: motivation only.

### 3.10 liu2020joint — D0/D1 structure (read level A-part)

- Model: joint transmit beamforming with precoders for user streams and for dedicated radar streams,
  R = W_r W_r^H + W_c W_c^H, per-antenna equality [R]_mm = P/M.
- Quote, Sec. II: "we require that the transmit waveform satisfies a per-antenna power constraint, namely, that the
  transmit power of each antenna is identical."
- Method (abstract and section headings of the PDF; derivations not read): SINR thresholds per user, radar
  beamforming objective, semidefinite relaxation (Sec. "Joint Transmit Beamforming via SDR"). Abstract: "it can be
  relaxed into a convex one, which can be solved in polynomial time, and we prove that the relaxation is tight."
- Overlap. D1: this is D1 (same streams, same constraint, same relaxation, with a tightness proof). The keyword scan
  finds "total power" once, as a possible extension ("can be extended to represent other power-related limitations,
  such as total power constraints"); so no total-versus-per-antenna comparison is expected in it. RQ1: loss not reported.

### 3.11 liu2018mumimo — total versus per-antenna power, measured (read level A-part)

- Sec. I: considers "the total power constraint and the per-antenna power constraint".
- Quote, Sec. VI (Fig. 7, K = 10): "the beamforming methods under total power constraints outperform the methods
  that employ per-antenna power constraints with a 1.7dB SINR gain".
- Set-up (Sec. VI, first paragraph): P_0 = 20 dBm, N = 20, uniform linear array at half-wavelength spacing, "each
  entry of the channel matrix H obeys the i.i.d. standard complex Gaussian distribution".
- Overlap. RQ1: one terrestrial data point of the loss exists, for a rich-scattering channel; the number must not be
  transferred to line-of-sight.

### 3.12 aghdam2020distortion — distortion-aware precoding with per-antenna limit, communication only (read level A-part)

- Model: massive MIMO downlink, polynomial amplifier of order 2K+1 (eq. 2), Bussgang gains
  [G]_bb = sum_k (k+1)! beta_{2k+1} (sigma_xb^2)^k (eq. 8), amplifier consumption rho_cons = sqrt(rho_tx rho_max)/eta_max
  (eq. 5, attributed to their ref. [28]).
- Sec. IV ("Spatial direction of transmitted distortion", line-of-sight, uniform linear array, third order):
  third-order closed forms G = A_1 I + 2 A_3 diag(P P^H) and C_e = 2 A_3 (P P^H ∘ |P P^H|^2) A_3^* (eq. 23-24,
  attributed to their ref. [20]); "MRT precoding steers the distortion in the direction of user(s)" (Fig. 2 caption);
  for one user "the directivity of the distortion matches exactly that of the linear term". Only Sec. IV-A was read.
- Method: iterative "distortion-aware beamforming" maximising a sum-rate bound under total power; then an
  energy-efficient version with "a per-antenna maximum radiated power constraint" (Sec. VI, eq. 34).
- Quote, Sec. VI: "The average total power constraint in (29) does not take into account the maximum output power
  constraint of the individual PAs."
- Overlap. D3 without sensing: distortion-aware + per-element limit + consumption model is taken for communication.
  RQ2: the "how much does distortion-aware recover" question is answered for communication.
- Remains new: the sensing side.

### 3.13 you2022massive — the satellite communication-only RQ2 (read level A-part)

- Model: massive MIMO LEO downlink, statistical CSI, hybrid precoding, "third-order polynomial NPA model"
  rho_n = beta_1 + beta_3 |u_n|^2 (eq. 6, the instantaneous gain), from which the average gain
  beta_1 I + 2 beta_3 diag{U} (eq. 10) and the distortion covariance 2|beta_3|^2 B B^H ∘ |B B^H|^2 (eq. 11) follow;
  energy-efficiency objective, one power budget P. Sec. I lists back-off only as a known mitigation technique.
- Result (Fig. 5 text): the design that accounts for the non-linearity "performs better than the conventional hybrid
  precoding one that assumes the linear operation of the PAs ... especially for higher transmit power values."
- Overlap: a LEO re-parameterisation of distortion-aware precoding already exists for communication.
  xiao2024distortion (same group, level C) has a title that says the same for multi-beam satellites.
- Consequence: "LEO + distortion-aware" is not new by itself; "LEO + distortion-aware + sensing" was not found.

### 3.14 sharma2026graph and zhang2026paaware — follow-ups of 3.1 (read level B)

- sharma2026graph, abstract: heterogeneous graph neural network for "real-time distortion-aware ISAC beamforming",
  "differentiable Bussgang-based objective", reaches "96% of the weighted sum-rate" of the alternating/manifold
  benchmark.
- zhang2026paaware, abstract: hybrid beamforming for wideband OFDM ISAC with "a soft operating-region constraint,
  derived from the statistical distribution of the OFDM input power ... to regulate the excitation level of each RF
  chain", validated with "parameterized PA models and measurement-based PA characteristics".
- Overlap. RQ2: zhang2026paaware comes closest to a per-chain operating-point (back-off) constraint in ISAC. Its
  formulation could not be read. This is the main residual risk for the "per-element saturation" part of D3.

### 3.15 he2026beamforming, dai2026multiuser, dai2024joint — additive-distortion ISAC beamforming (read level B)

- he2026beamforming, abstract: max-min radar SINR with "general additive Gaussian distortions caused by transceiver
  hardware impairments"; proves that with one target the ideal-hardware strategy stays optimal.
- dai2026multiuser, abstract: CRB minimisation "with hardware imperfections in linear power amplifiers".
- dai2024joint, abstract: CRB minimisation with hardware impairments and imperfect CSI.
- Overlap. RQ2 with the aggregate model only (as far as abstracts show). No non-linear amplifier model is claimed.

### Other works in the table, one line each

- tsinos2020constant (B): constant-envelope precoding for multi-beam satellite forward links, motivated by on-board
  travelling-wave-tube amplifiers. Satellite communication-only precedent for D4.
- cailleux2026spatial (B): spatial distribution of intermodulation in multibeam satellites; patterns "converge towards
  an omnidirectional distribution as number of beam increases"; studies back-off under iso-flux conditions.
  Communication only. Satellite precedent for the "where does the distortion go" half of RQ2.
- salman2024performance (A-part): ISAC with 1-bit DACs, Bussgang sensing SNR; a constant-modulus sensing stream
  "improves the sensing SNR performance by approximately 1 dB".
- ismail2024robustness (B): amplifier distortion raises delay/Doppler sidelobes for OFDM, single-carrier and chirp
  waveforms. Waveform level, no array.
- akca2024guc (B), akca2024integrated (B): CP-OFDM ISAC with a known amplifier model (travelling-wave tube)
  inserted in the sensing reference signal. Waveform level. salman2025hardware cites akca2024integrated as the ISAC
  work that "analyzes power amplifier nonlinearities on the sensing signal-to-noise ratio".
- li2026hardware (B): survey of hardware impairments in ISAC. Not read; it should be read before any "first to"
  sentence is written.
- you2022beam (B + scan): LEO ISAC hybrid beamforming with beam squint. The amplifier appears only as a constant
  efficiency in the consumption model ("1/xi is the efficiency of the power amplifier", eq. 16; 0.5 in the parameter
  table); "back-off", "per-antenna" and "nonlinear amplifier" do not occur; the power constraint is a single budget P.
- sheemar2026fundamental (B + scan): monostatic full-duplex LEO; abstract: self-interference 80 to 100 dB "stronger
  than the ground echo"; Sec. II: single-carrier waveform "preferred for its low peak-to-average power ratio at the
  power-limited satellite amplifier"; constraint tr(R_x) <= P_max.
- bouziane2025constant (A-part): single-chain waveform study. "For the nonlinear PA analysis (Fig. 4), we use Saleh
  model for the PA" (p. 7), with the input back-off stated ("IBO = 0 dB corresponds to fully saturated operation");
  frequency-modulated and constant-envelope OFDM are compared with CP-OFDM on bit error rate through that amplifier
  (Fig. 4); the sensing results (Fig. 7-8) were not read for an amplifier. It is the only work found that puts constant envelope and a non-constant-envelope scheme
  through one amplifier model in an ISAC context; there is no array and no precoding.
- yin2022rsma (B): tutorial letter; its design example minimises the CRB and maximises the minimum rate "subject to
  the per-antenna power constraint", with results "in both terrestrial and satellite scenarios". A second satellite
  ISAC use of the constraint of D1.
- bazzi2023tunable (B): waveform design "with adjustable peak-to-average power ratio (PAPR)", multi-user interference
  against similarity to a chirp. An intermediate point between D4 (0 dB) and unconstrained precoding; no amplifier
  model is mentioned in the abstract.
- mirabella2026impairment (B): single-antenna sensing with amplifier non-linearity among the impairments; proposes
  "hardware reuse strategies" that "exploit the observation receiver of digital predistortion and the direct path of
  bistatic links". Supports the "known distortion" branch of metric S1, for monostatic and bistatic receivers.
- park2025bistatic, yin2024integrated, lukito2025learning, wang2024massive, elbir2024hybrid, gourar2025ambiguity,
  liu2018toward, liu2021cramer, mollen2018spatial, sandrin1973spatial, mohammed2013perantenna, moghadam2018energy:
  context only; see table for level.

## 4. Equations the thesis needs, in the notation of FORMULATION.md

Notation: N elements, x = W s, R_x = W W^H, p_n = [R_x]_nn, B = diag(b_n), C_d, h_k = sqrt(beta_k) a(u_k).
To avoid a clash with the path gain beta_k, polynomial amplifier coefficients are written c_1, c_3 below
(the papers write beta_1, beta_3).

**E1. Third-order polynomial amplifier** f(x) = c_1 x + c_3 x|x|^2 (zhang2025distortion eq. 5-7; xiu2025distributed
eq. 1, 7, 8; you2022massive eq. 6, 10, 11; aghdam2020distortion eq. 23-24). The first two lines are in all four
papers; the third line (diagonal of R_y) is derived here from E|x|^4 = 2p^2 and E|x|^6 = 6p^3:

    b_n = c_1 + 2 c_3 p_n ,           C_d = 2 |c_3|^2  R_x ∘ |R_x|^2 ,
    [R_y]_nn = |c_1|^2 p_n + 4 Re{c_1^* c_3} p_n^2 + 6 |c_3|^2 p_n^3 .

In the expansion of FORMULATION 3.2 this is alpha_0(p) = sqrt(p)(c_1 + 2 c_3 p), alpha_1(p) = -sqrt(2) c_3 p^{3/2},
alpha_q = 0 for q >= 2 (derived here from x|x|^2 = p x (2 - L_1^{(1)}(|x|^2/p))). Monte Carlo check (2e6 samples,
c_1 = 1.14 - 0.08j, c_3 = -0.08 + 0.1j, p_m = 0.7, p_n = 0.3, rho = 0.6 e^{0.9j}):
E[y_m y_n^*] = 0.17360 + 0.25677j simulated, 0.17366 + 0.25684j from b_m b_n^* R_mn + 2|c_3|^2 R_mn |R_mn|^2.
This is a ready-made closed-form test case for the general Laguerre code.

**E2. Odd polynomial of order 2K+1** (aghdam2020distortion eq. 8): b_n = sum_{k=0}^{K} (k+1)! c_{2k+1} p_n^k.

**E3. User SINDR** (zhang2025distortion eq. 9): identical to FORMULATION 3.3.

**E4. Two sensing conventions.**

    distortion unknown to the sensing receiver (zhang2025distortion eq. 11, salman2025hardware):
        SNDR_t = |alpha_t|^2 a_t^H B R_x B^H a_t / ( |alpha_t|^2 a_t^H C_d a_t + sigma_s^2 )
    distortion known (monitored transmitter, dong2026distortion Theorem 1, written here for an array):
        SNR_t  = |alpha_t|^2 a_t^H R_y a_t / sigma_s^2 ,     R_y = B R_x B^H + C_d .

The array form of the second line is this note's transcription of a single-antenna result, not a published equation.
The single-antenna ratio between the two bounds is (1 + |alpha_s|^2 sigma_d^2 / sigma^2) times a factor that the
paper marks as approximately 1 (dong2026distortion eq. 5).

**E5. Per-element constraints already in the literature.**

    D1:  [R_x]_nn = P/N  for all n      (liu2020joint Sec. II; yin2022rate eq. 17b on a LEO satellite)
    D4:  |x_n[l]| = sqrt(P/N) for all n, l      (liu2021dual eq. 9)

**E6. Aggregate (isotropic) limit** (salman2025hardware Sec. II-A): B = I, C_d = kappa_t (P/N) I. Valid when the
number of streams is large; it is the opposite limit to E7.

**E7. Where the third-order distortion is radiated.** If R_x = sum_i pi_i a(u_i) a(u_i)^H (independent steered beams,
unit-modulus steering vectors that are linear in the direction cosines), then

    R_x ∘ |R_x|^2 = sum_{i,j,k} pi_i pi_j pi_k  a(u_i + u_j - u_k) a(u_i + u_j - u_k)^H ,

because a(u) ∘ a(v) ∘ a(w)^* = a(u + v - w). The distortion consists of steered beams at u_i + u_j - u_k: on the
original beams (j = k or i = k) and at the intermodulation directions 2u_i - u_k and u_i + u_j - u_k. Derived here;
checked numerically (uniform linear array, N = 32, equal-power beams at u = -0.30, 0.05, 0.25: the matrix identity
holds to 1e-15; every peak of a^H C_d a within 7 dB of the maximum is at a predicted direction; predicted directions
closer than a beamwidth merge; three further local maxima at -11 to -16 dB are sidelobes between neighbouring
distortion beams). The effect itself is published for communication: aghdam2020distortion Sec. IV shows by eq. 23-24
and a pattern plot that MRT "steers the distortion in the direction of user(s)" in line of sight; the explicit
u_i + u_j - u_k form was not looked for in that paper. The titles of sandrin1973spatial and mollen2018spatial
indicate it is long known (both level C: not read). ISAC reading: a sensing beam at u_t and a user
at u_k produce distortion beams at 2u_t - u_k and 2u_k - u_t; a distortion beam hits the sensing direction when
u_t = u_i + u_j - u_k for some streams.

**E8. Constant envelope through a memoryless amplifier.** |x_n| = A for all n and l gives
y_n = g(A) e^{j(arg x_n + phi(A))}: one complex gain, no distortion term. This is the premise of D4. With one beam the
same statement is the "directional distortion" remark of dong2026performance.

**E9. Amplifier consumption model** (aghdam2020distortion eq. 4-5): eta_n = eta_max sqrt(P_out,n / P_sat), hence
P_DC,n = sqrt(P_out,n P_sat) / eta_max. A candidate for the eta(OBO) of FORMULATION 3.5; its original source
(their ref. [28]) was not checked.

**E10. DAC quantisation** (liu2024rate eq. 8-10): x_q = Delta x + epsilon, Delta = diag(delta_n),
delta_n = 1 - (pi sqrt(3)/2) 2^{-2 b_n}. Out of scope for C3; listed because it is the only transmitter-hardware
model used so far in LEO ISAC beamforming.

**E11. Line-of-sight per-element power identity.** [a(u) a(u)^H]_nn = 1 for every n. Hence any
R_x = sum_i pi_i a(u_i) a(u_i)^H has [R_x]_nn = sum_i pi_i: the equality constraint of D1 holds with no loss.
Numerical check (8 x 8 planar array, half-wavelength spacing, two users and one sensing direction, separation in
units of the first-null beamwidth 1/(N_x d)): ratio of the largest to the mean per-element power

| separation | 0.25 | 0.5 | 1.0 | 1.5 | 2.0 | 4.0 |
|---|---|---|---|---|---|---|
| MRT superposition | 0.00 dB | 0.00 dB | 0.00 dB | 0.00 dB | 0.00 dB | 0.00 dB |
| zero-forcing columns | 4.71 dB | 3.95 dB | 0.00 dB | 2.30 dB | 0.00 dB | 0.00 dB |

The zero-forcing row is the power a zero-forcing design loses if it is scaled down until its strongest element meets
the limit. It is an indication, not the loss of the optimal D1 and not a proven bound on it (the reference
total-power optimum is not zero-forcing). It is zero whenever the directions are mutually orthogonal, and not zero at
1.5 beamwidths.

## 5. What is done and what is not, per research question

### RQ1 (per-element power) — verdict: PARTLY CLOSED, and weak as posed

Done: per-antenna equality constraint in joint radar-communication beamforming (liu2020joint; liu2018mumimo with a
total-versus-per-antenna comparison, 1.7 dB SINR in one terrestrial Rayleigh setting); per-feed constraint on a LEO
ISAC satellite with a CRB objective (yin2022rate; yin2022rsma by abstract). D0 and D1 as optimisation problems are therefore not new.

Not found: the loss region (total power to per-element power) as a function of angular separation for a
direct-radiating planar array in line of sight.

Why weak: E11. With unit-modulus steering vectors the per-element constraint costs nothing whenever the optimal
covariance is a sum of steered beams, and costs something only when interference nulling between directions closer
than about one beamwidth (or at non-orthogonal spacings) forces amplitude tapering. The answer to RQ1 is therefore
predictable in kind: 0 dB wherever no nulling is needed (orthogonal spacings, or users far enough apart that
interference is tolerable), and of the order of the zero-forcing row above (0 to 5 dB in that example) where nulling
tapers the amplitudes. The size for the optimal design was not computed here. That is a useful baseline table, not a
research contribution.

### RQ2 (amplifier non-linearity) — verdict: PARTLY CLOSED

Closed terrestrially: Bussgang model of per-antenna amplifiers in ISAC beamforming with SINDR, distortion-aware
design, comparison with distortion-unaware design, plot of the distortion pattern (zhang2025distortion); learning
version (sharma2026graph, B); robust version (xiu2025distributed); aggregate-distortion versions
(salman2025hardware, he2026beamforming, dai2024joint, dai2026multiuser). Distortion-aware precoding with a
per-antenna limit and consumption model for communication (aghdam2020distortion). LEO communication-only
(you2022massive; xiao2024distortion by title; cailleux2026spatial by abstract for the spatial distribution).
Direction of the distortion: E7; published for line-of-sight communication arrays in aghdam2020distortion Sec. IV.

Not found, in decreasing order of confidence:
1. Any satellite ISAC downlink design with an amplifier non-linearity model.
2. Distortion-aware ISAC design under the asymmetric model: distortion known to the monostatic sensing receiver
   (counts as illumination) and unknown to users (counts as noise). dong2026distortion proves the asymmetry for one
   antenna; zhang2025distortion and salman2025hardware use the symmetric (noise) convention in their designs.
3. Per-element saturation as the constraint (all read ISAC works use total power: zhang2025distortion eq. 14c,
   xiu2025distributed eq. 25b, salman2025hardware eq. 17c). Risk: zhang2026paaware (B) has a per-chain
   "operating-region constraint".
4. A saturating amplifier model (Rapp) in the design. All read ISAC designs use the third-order polynomial, which has
   no saturation and is wrong near 0 dB back-off. Rapp appears in ISAC only at waveform level (dong2026distortion).
5. Back-off as an explicit variable with a Pareto front, and the best back-off of a distortion-unaware design.
6. Out-of-coverage radiation of the distortion beams as a sensing-design side constraint (S3).

### RQ3 (constant envelope against backed-off linear precoding) — verdict: OPEN as a comparison, CLOSED as a design problem

Closed: constant-modulus ISAC waveform design, block level (liu2018toward, scan) and symbol level on the
complex-circle manifold (liu2021dual), with phase quantisation (wu2025quantized); constant envelope for satellites,
communication only (tsinos2020constant, B); constant envelope asserted as mandatory for a satellite ISAC link, single
stream (dong2026performance).

Not found: any ISAC work in which constant-envelope transmission and linear precoding are compared through an
explicit amplifier model at equal saturation power or equal DC power. In the works read, the amplifier is the
motivation (quotes in 3.5, 3.8, 3.9) and then disappears from the evaluation. Caveat: the communication-only
literature on constant-envelope precoding was not searched in depth (mohammed2013perantenna is level C); a
communication-only version of the comparison may exist and would reduce RQ3 to "add sensing".

## 6. Implications for the formulation

1. **RQ1 must be demoted or re-posed.** Either fold it into the baseline ("D0 and D1 coincide for separations
   >= 1 beamwidth; table of the gap below") or re-pose it where the constraint binds: sub-beamwidth separation
   between a user and the sensing direction, non-uniform element patterns, failed or derated elements (unequal
   P_sat), or amplitude tapering for sidelobe control. Cite liu2020joint and yin2022rate for D1; do not present D1 as
   a design of this thesis.
2. **D3 needs a published baseline inside the comparison.** Implement the zhang2025distortion setting as "D3-poly-TP"
   (third-order polynomial, total radiated power equality) and show what changes with per-element saturation and Rapp.
   Without it a reviewer will read D3 as a re-parameterisation of that letter.
3. **State the sensing convention explicitly and report both** (E4). The "known distortion" branch is defensible only
   for a monostatic sensing receiver that has the amplifier outputs (or an accurate model: dong2026distortion reports
   "less than 1 dB overhead at a typical −25 dB NMSE" of the template). The published LEO ISAC designs are mostly
   bistatic (yin2022rate, park2025bistatic); for a bistatic receiver the distortion is unknown unless a reference is
   relayed. FORMULATION 3.4 S2 assumes "receive array equal to the transmit array" on the satellite, i.e. full duplex;
   sheemar2026fundamental quotes self-interference 80-100 dB above the echo. The formulation must pick a sensing
   geometry and say which convention follows from it.
4. **The isotropic and the beamformed distortion regimes are both inside the planned sweep.** K + M small gives E7
   (few strong distortion beams); many streams tends to E6 (salman2025hardware, cailleux2026spatial). Report the
   transition; it decides whether distortion-aware design can gain anything.
5. **Use E7 as a test and as a design rule, not as a finding.** Test: the evaluator's a^H C_d a must peak at
   u_i + u_j - u_k for a third-order polynomial. Rule: choose or constrain the sensing direction so that
   2u_t - u_k and 2u_k - u_t fall outside users and, for S3, inside or outside the Earth disc as required.
6. **D3 and D4 do not share a rate metric.** FORMULATION 3.3 uses a Gaussian-signalling rate with distortion as
   noise. D4 is symbol-level with a finite constellation and constructive-interference constraints (liu2021dual,
   wu2025quantized); its Gaussian rate is undefined. RQ3 needs one metric valid for both: for example mutual
   information of a fixed constellation estimated by Monte Carlo, or symbol error rate at fixed modulation and equal
   DC power. This is a gap in the current formulation, not a detail.
7. **The Gaussian statistics of FORMULATION 3.2 do not apply to D4.** For D4 use E8 (deterministic gain).
8. **Keep "equal hardware" and add "equal radiated power".** The first is the thesis's own (payload) comparison; the
   second is what zhang2025distortion and aghdam2020distortion use, and is needed to compare numbers with them.
9. **A consumption model with a citation exists** (E9); adopt it or justify another.
10. **Third-order polynomial as a limiting case of the Rapp expansion.** E1 gives closed forms for b_n, C_d and R_y;
    add them to the verification ladder (a second independent check besides Monte Carlo).
11. Before any novelty sentence is written, read li2026hardware (survey) and zhang2026paaware in full text.

## 7. Per-design status

| Design | Status in the literature found | Closest work |
|---|---|---|
| D0 ideal benchmark | taken | liu2020joint, liu2021cramer (C) |
| D1 per-element power | taken, including on a LEO satellite | liu2020joint, yin2022rate |
| D2 distortion-unaware through the amplifier, back-off search | baseline taken without back-off search | zhang2025distortion ("unknown PA model") |
| D3 distortion-aware | taken for polynomial + total power; not found for per-element saturation + Rapp + asymmetric sensing metric | zhang2025distortion, aghdam2020distortion, zhang2026paaware (B) |
| D4 constant-envelope symbol-level | taken as a design | liu2021dual, wu2025quantized |
| D3 against D4 with an amplifier model | not found | — |
| All of the above on a LEO downlink with sensing | only D1 found | yin2022rate |

## 8. Sharpest contribution not shown to be taken

"For a LEO direct-radiating array with one saturating amplifier per element, at equal per-element saturation power and
at equal DC power: (i) the sensing–communication Pareto fronts of distortion-unaware linear precoding with optimised
back-off, distortion-aware linear precoding under per-element saturation, and constant-envelope symbol-level
transmission, evaluated with one finite-constellation rate metric and one explicit Rapp model; (ii) the crossover
conditions (back-off, number of users, user–target separation in beamwidths, link SNR) at which constant envelope
wins; (iii) the effect of the sensing convention — distortion known to a monostatic sensing receiver against
distortion as noise — on the design and on the front."

Each ingredient exists separately (sections 3.1, 3.3, 3.6, 3.8, 3.12, 3.13). The evidence found does not show their
combination, nor item (ii), nor item (iii) at array level. Item (iii) is the only part that is new in kind rather than
in parameterisation; items (i)-(ii) are a new comparison. A thesis that claims only "distortion-aware ISAC
beamforming for LEO" would be a re-parameterisation of zhang2025distortion and you2022massive.

## 9. What could not be reached or was not done

- Full texts behind IEEE Xplore, Springer, Zenodo and the ITU thesis archive: sharma2026graph, zhang2026paaware,
  he2026beamforming, dai2026multiuser, dai2024joint, akca2024guc, akca2024integrated, ismail2024robustness,
  li2026hardware, xiao2024distortion (no abstract either), tsinos2020constant, cailleux2026spatial,
  lukito2025learning, elbir2024hybrid. arXiv copies were looked for only for xiao2024distortion, tsinos2020constant
  and li2026hardware (title queries, none found); for the others no arXiv lookup was attempted.
- Not read although on arXiv or probably on arXiv: mollen2018spatial, liu2021cramer, gourar2025ambiguity,
  mohammed2013perantenna, moghadam2018energy; and the unread parts of the A-part works (algorithms and most numerical
  sections of liu2024rate, dong2026performance, xiu2025distributed, liu2021dual, wu2025quantized, liu2020joint,
  liu2018mumimo, aghdam2020distortion, you2022massive).
- Google Scholar, Semantic Scholar, IEEE Xplore search, ResearchGate, 3GPP contributions: not queried (3GPP is
  reachable but no query was made; standardisation documents were outside this cluster).
- The communication-only constant-envelope-versus-linear comparison with amplifier models (RQ3 without sensing) was
  covered by two queries only.
- Records dated late 2026 have few or no citations; citation following cannot find their successors.

## Appendix A. Queries (all run 2026-12-22; number = total hits reported by the API, or entries returned for arXiv)

OpenAlex `search=` with `filter=publication_year:2019-2026` unless a title lookup needed another range:

1. satellite integrated sensing and communication per-antenna power constraint (10984)
2. LEO satellite ISAC nonlinear power amplifier (164)
3. satellite ISAC hardware impairments beamforming (757)
4. ISAC nonlinear power amplifier Bussgang beamforming (22)
5. integrated sensing and communication power amplifier nonlinearity distortion-aware (2073)
6. dual-functional radar-communication nonlinear power amplifier precoding (436)
7. joint radar communication power amplifier distortion massive MIMO (947)
8. LEO satellite integrated sensing and communication beamforming per-antenna power (1685)
9. satellite ISAC constant modulus waveform (189)
10. LEO satellite dual-functional radar-communication precoding (331)
11. non-terrestrial network ISAC transmit beamforming power amplifier efficiency (404)
12. LEO satellite ISAC symbol-level precoding (276)
13. satellite joint radar communication nonlinear amplifier back-off (836)
14. massive MIMO LEO satellite ISAC hybrid beamforming energy efficiency (495)
15. constant envelope precoding integrated sensing and communication symbol-level (553)
16. constant modulus ISAC waveform multi-user interference radar beampattern manifold (94)
17. ISAC beamforming per-antenna power constraint Cramer-Rao (1118)
18. ISAC transmit design peak-to-average power ratio power amplifier efficiency beamforming (504)
19. nonlinear distortion beam direction radar sensing massive MIMO intermodulation (95)
20. ISAC constant envelope versus linear precoding power amplifier back-off (76)
21. symbol-level precoding ISAC constructive interference constant envelope (56)
22. Joint transmit beamforming for multiuser MIMO communications and MIMO radar (563)
23. MU-MIMO communications with MIMO radar: from co-existence to joint transmission (65; years 2017-2019)
24. Toward dual-functional radar-communication systems: optimal waveform design (322; 2017-2019)
25. Cramér-Rao bound optimization for joint radar-communication beamforming (577)
26. dual-functional radar-communication waveform design symbol-level precoding approach (308)
27. constant envelope precoding MIMO radar communication dual-function interference exploitation (316; 2017-2026)
28. ISAC 1-bit DAC precoding sensing communication Bussgang (17)
29. ISAC low-resolution DAC per-antenna transmit beamforming quantization distortion sensing beampattern (30)
30. multibeam satellite integrated sensing and communication per-feed power constraint precoding (163)
31. satellite radar-communication rate-splitting per-feed power (1115)
32. satellite ISAC payload constraints digital beamforming amplifier (118)
33. LEO satellite sensing communication waveform peak-to-average power amplifier saturation (155)
34. NTN ISAC OFDM high power amplifier nonlinear sensing performance (69)
35. satellite ISAC OTFS power amplifier nonlinearity (114)
36. spaceborne joint communication radar phased array transmit amplifier saturation constant modulus (12)
37. active phased array satellite intermodulation beam direction multibeam nonlinear amplifiers (54)
38. distortion-aware linear precoding massive MIMO nonlinear power amplifiers (606)
39. satellite precoding nonlinear power amplifier distortion-aware multibeam beamforming (60)
40. symbol-level precoding nonlinear satellite per-antenna power amplifier (519)
41. ISAC energy efficiency power amplifier efficiency model per-antenna output power beamforming (716)
42. radar communication transmit beamforming amplifier saturation instantaneous per-antenna peak power constraint (145)
43. nonlinear power amplifier ISAC sensing beampattern distortion radiated towards target third-order (22)
44. ISAC digital predistortion MIMO array sensing (101)
45. cell-free ISAC nonlinear power amplifier (444)
46. Spatial characteristics of distortion radiated from antenna arrays with transceiver nonlinearities (174; 2017-2019)
47. Out-of-band radiation from large antenna arrays (10546; 2017-2019)
48. Spatial distribution of intermodulation products in active phased array antennas (29; 1970-1980)
49. Per-antenna constant envelope precoding for large multi-user MIMO systems (118; 2012-2014)
50. Beamforming optimization for multiuser ISAC with transceiver hardware impairments (498; 2023-2026)
51. Integrated sensing and communication with power amplifier impairment (6405; 2023-2026)
52. constant envelope precoding linear precoding comparison power amplifier back-off efficiency massive MIMO nonlinear (276; 2015-2026)
53. Z3RO precoder canceling nonlinear power amplifier distortion massive MIMO (19; 2021-2026)
54. spatial distribution of distortion nonlinear power amplification line-of-sight massive MIMO satellite (340)
55. Hardware-friendly baseband design LEO broadband LoS-MIMO (20; 2025-2026)
56. dual-function radar communication transmit beamforming nonlinear power amplifier energy efficiency (1068)
57. ISAC waveform PAPR nonlinear amplifier sensing degradation out-of-band radar OFDM power amplifier (116; 2022-2026)
58. Constant-Envelope Precoding for Satellite Systems Tsinos (34)
59. Robustness of ISAC Waveforms to Power Amplifier Distortion (464)
60. One ISAC Array, Two Worst Cases: Hardware Impairments in Beamforming and AoA Estimation (151)
61. NOMA-Enhanced Active RIS-Aided MISO ISAC System Under NTN With Hardware Impairment (55)
62. Hybrid Precoding Design for RSMA-Enabled LEO–ISAC Satellite System in PIoT (6)
63. LEO Satellite-Enabled ISAC: Bistatic Framework and Beamforming Design (130)
64. Joint Communications and Sensing for 6G Satellite Networks: Use Cases and Challenges (8527)
65. Integrated Sensing, Communication, and Power Transfer for Fluid-Antenna LEO Satellite Systems (487)
66. Distortion-Aware Linear Precoding for Massive MIMO Downlink Systems with Nonlinear Power Amplifiers (122; 2020-2022)
67. Massive MIMO Hybrid Precoding for LEO Satellite Communications With Twin-Resolution Phase Shifters and Nonlinear Power Amplifiers (6; 2022)
68. Integrated Sensing and Communications Enabled Low Earth Orbit Satellite Systems (3063; 2023-2024)
69. Integrated Sensing and Communication with Power Amplifier Impairment Akca (2; 2024)
70. On the energy efficiency of MIMO hybrid beamforming for millimeter-wave systems with nonlinear power amplifiers (95; 2018)

OpenAlex citation filters (`filter=cites:<id>`, sorted by citations, optional `search=`):

71. cites zhang2025distortion (13)
72. cites salman2025hardware (4)
73. cites dong2026performance (6)
74. cites dong2025fundamental (5)
75. cites dong2026distortion (0)
76. cites liu2024rate (62)
77. cites you2022beam, search "amplifier" (20)
78. cites you2022beam, search "per-antenna" (43)
79. cites you2022beam, search "constant modulus" (20)
80. cites you2022beam, search "hardware" (65)
81. cites yin2022rate (52)
82. cites wu2025quantized (25)

arXiv API `search_query=` (max 25 results, relevance order):

83. all:"integrated sensing and communication" AND all:"power amplifier" (19)
84. all:ISAC AND all:Bussgang (2)
85. all:"integrated sensing" AND all:satellite AND all:"per-antenna" (1)
86. all:ISAC AND all:LEO AND all:"hardware impairments" (1)
87. all:ISAC AND all:"nonlinear" AND all:"distortion-aware" (3)
88. all:"sensing and communication" AND all:"per-antenna power" (2)
89. all:ISAC AND all:"constant envelope" AND all:precoding (0)
90. all:"dual-functional" AND all:"constant envelope" (3)
91. all:ISAC AND all:satellite AND all:"power amplifier" (2)
92. all:"sensing" AND all:satellite AND all:"nonlinear" AND all:beamforming AND all:amplifier (0)
93. all:ISAC AND all:"amplifier" AND all:beamforming (9)
94. all:"radar-communication" AND all:"power amplifier" (0)
95. all:ISAC AND all:"back-off" (4)
96. all:"dual-function" AND all:radar AND all:"nonlinear power amplifier" (0)
97. all:"integrated sensing" AND all:"Rapp" (1)
98. all:satellite AND all:"sensing and communication" AND all:"constant modulus" (0)
99. all:"sensing and communication" AND all:"intermodulation" (0)
100. all:"sensing and communication" AND all:"constant-envelope" AND all:"symbol-level" (0)
101. all:"LEO" AND all:"ISAC" AND all:"per-antenna" (0)
102. all:"radar" AND all:"communication" AND all:"Bussgang" AND all:"amplifier" (0)
103. all:"multi-beam satellite" AND all:"nonlinear power amplifiers" AND all:beamforming (1)
104. ti:"spatial" AND all:intermodulation AND all:satellite AND all:multibeam (0)
105-117. Title lookups (`ti:`) to locate arXiv versions: liu2021dual (1), liu2020joint (1), you2022beam (1),
     you2022massive (2), "Distortion-aware" AND satellite (0), "Constant-Envelope Precoding" AND satellite (0),
     "Distortion-Aware Linear Precoding" (2), park2025bistatic (1), yin2024integrated (1), liu2018toward (1),
     liu2018mumimo (1), "Hardware Impairments in ISAC" (0), "Cramer-Rao Bound Optimization for Joint
     Radar-Communication" (0).

Crossref: one record lookup, `works/10.1007/s11432-023-3969-4` (xiao2024distortion; no abstract deposited).

## Verification

Two verification passes were made on 2026-12-22. The first one was interrupted before it wrote this section; its
changes were reconstructed from its scratch files (bibliography snapshot before and after) and re-checked by the
second pass. Raw API responses and extracted texts are in the scratch area (`c3lit/L8/`, sub-folders `v2/` and
`verify/`), not in the repository.

### Bibliography (45 entries)

- Second pass, independent re-check: all 36 Crossref-registered DOIs fetched again from `api.crossref.org/works/<doi>`
  and all 27 arXiv identifiers from the arXiv API (`id_list`), then compared field by field with the .bib by script
  (title, author list in order, year, venue, volume, issue, pages). Result: no mismatch other than spelling variants
  ("Reißland" / "Reissland", "W. A. Sandrin" / "W. Sandrin", HTML entities in two venue names) and the known
  differences already stated in the .bib notes (article number of xiao2024distortion; arXiv v1 titles of
  liu2020joint "... MIMO Communication and MIMO Radar", liu2018toward "Towards ...", liu2021cramer "... Design";
  arXiv v1 author list of park2025bistatic).
- Not in Crossref, confirmed through OpenAlex records fetched again: cailleux2026spatial (W7225270599, Zenodo, type
  "article" in OpenAlex, no venue), akca2024guc (W7111885479, dissertation, ITU archive), aghdam2020distortion
  (W3113922747, type "report"; a Crossref title search returned no journal version). mirabella2026impairment and the
  other arXiv-only entries are confirmed by the arXiv API.
- No entry was removed: every work exists with the stated title and identifier.
- Changes made to the .bib by the first pass (all confirmed by the second): year of zhang2025distortion 2025 -> 2026,
  liu2021cramer 2021 -> 2022, elbir2024hybrid 2024 -> 2025 (keys kept); author names corrected from OpenAlex forms
  to Crossref forms in zhang2025distortion ("Z H Wu" -> "Zixing Wu"), dai2026multiuser ("C P Huang" -> "Chongwen
  Huang", "Z Zhang" -> "Zhaoyang Zhang"), wang2024massive ("Bin Yih Liao" -> "Bin Liao"), you2022massive, liu2021dual,
  liu2018toward, sharma2026graph, akca2024integrated, yin2024integrated; conference names replaced by the Crossref
  container titles (six entries); journal of sandrin1973spatial "IRE Transactions" -> "IEEE Transactions"; a spurious
  volume removed from akca2024integrated; the non-Crossref DOI removed from aghdam2020distortion (kept in its note);
  arXiv identifiers added to liu2021cramer and elbir2024hybrid; four entries added (bouziane2025constant,
  yin2022rsma, bazzi2023tunable, mirabella2026impairment).
- The second pass changed nothing in the .bib.

### Full texts on disk

All works marked A or A-part have the PDF and extracted text on disk: 21 under `c3lit/L8/pdf` and `txt`,
bouziane2025constant under `c3lit/L8/verify/pdf_new`. Versions match the table (checked against the arXiv API:
2507.14018v1, 2512.02153v1, 2203.14067v1, 2603.10958v1, 2402.09253v2, 2512.13652v1, 2508.13839v3, 2108.05043v1,
2403.06185v1, 1912.03420v2, 1707.00519v1, 1711.05220v1, 2012.13337v2, 2206.04250v1, 2203.00235v1, 2607.23216v1,
2611.01164v1, 2407.08923v1, 2304.00941v2, 2405.15553v3, 2509.15902v1, 2508.16107v2). No read level had to be lowered.

### Quotes

Every quotation that the note took from a full text before this pass (38 strings from 14 papers) was searched by
script in the extracted text after removing whitespace, hyphenation and ligatures: all 38 were found. The nine
quotations from abstracts of level-B works (sharma2026graph, zhang2026paaware, he2026beamforming, dai2026multiuser,
cailleux2026spatial) were found in the OpenAlex abstracts. The quotations added by this pass (aghdam2020distortion
Sec. IV, dong2026distortion conclusion, liu2018mumimo set-up, you2022beam, bouziane2025constant, salman2025hardware
on akca2024integrated, and the abstracts of yin2022rsma, bazzi2023tunable, mirabella2026impairment) were copied from
the extracted texts or API abstracts. Page and section labels were checked for zhang2025distortion, salman2025hardware, yin2022rate,
liu2024rate, dong2026performance, liu2021dual and aghdam2020distortion.

### Claims checked against the texts (second pass)

Confirmed as written: (1) zhang2025distortion eq. 6, 7, 9, 11, 14c, uniform linear array, multipath users, single
point target, baselines, "unknown PA model" curve; (2) salman2025hardware distortion model, Rayleigh users, clutter,
eq. 17c, convex-concave step, quadratic program; (3) yin2022rate eq. 17b, 9 feeds, 20 GHz, 1000 km, buoy or balloon;
(4) liu2024rate eq. 8-10, 26b, monostatic, amplifier as constant efficiency; (5) dong2026performance constant-envelope
vector at eq. 17, Gamma_eff, no linear-precoding evaluation ("IBO", "SVD", "ZF" occur only in the Sec. I passage);
(6) dong2026distortion Rapp model, back-off definition, Theorems 1 and 2, citation of salman2025hardware;
(7) xiu2025distributed eq. 1, 7, 8, 25b; (8) liu2021dual eq. 9 and the Riemannian algorithm; (9) wu2025quantized
abstract and the amplifier scan; (10) liu2020joint per-antenna equality and the single occurrence of "total power";
(11) liu2018mumimo 1.7 dB at K = 10; (12) aghdam2020distortion eq. 2, 4, 5, 8, 34; (13) you2022massive Fig. 5 text;
(14) sheemar2026fundamental quotes and tr(R_x) <= P_max; (15) the numbers of E1 and E11 (both scripts re-run, same
output); (16) alpha_0 and alpha_1 of E1 re-derived from the v0.1 definition of alpha_q; (17) four query counts
re-run (arXiv "ISAC AND Bussgang" 2, "integrated sensing AND Rapp" 1, OpenAlex cites zhang2025distortion 13, cites
yin2022rate 52): unchanged.

Wrong or unsupported, corrected in place:

1. you2022beam: "the scan finds no amplifier ... term" was wrong. The paper has a constant amplifier efficiency in
   its consumption model (eq. 16). The first scan missed it because the PDF text uses the "fi" ligature. Corrected in
   "Other works". All negative statements of the form "X does not occur" were re-run with ligature-tolerant patterns.
2. yin2022rate: "Linear amplifiers" was not in the paper; it does not mention amplifiers. "K = 9 users" is K = 9
   beams. Corrected in 3.3.
3. liu2021dual: the block-level comparison is in Sec. VI-B, not Sec. V (Sec. V is Doppler processing). Corrected in 3.8.
4. liu2018mumimo: section 0 said "Rayleigh channel" while 3.11 said the channel of that figure was not read. The
   set-up paragraph was read now (N = 20 linear array, i.i.d. Rayleigh); both places agree.
5. E1 cited you2022massive eq. 6 for the Bussgang gain. Eq. 6 is the instantaneous gain beta_1 + beta_3 |u|^2; the
   Bussgang gain and distortion covariance are eq. 10 and 11. Corrected in E1 and 3.13.
6. E7: "the peaks ... fall on the predicted set" was too strong; three local maxima 11 to 16 dB down are not at
   predicted directions (sidelobes). Reworded with the re-computed levels. "Textbook" in section 5 replaced by a
   citation: aghdam2020distortion Sec. IV (read now) shows the beamformed third-order distortion in line of sight.
7. E11 / RQ1: the zero-forcing row was called "an upper bound on the loss of a per-element design" and the RQ1 loss
   "about 0 dB for separations of one beamwidth or more". Neither is supported: the row is not a bound on the optimal
   design, and it is 2.30 dB at 1.5 beamwidths. Reworded. The identity E11 and the 0 dB result for superposed steered
   beams stand.
8. zhang2025distortion: the "beamformed towards the user" sentence is about the MRT precoder in a one-user example;
   context added. "Monte Carlo validation ... none is reported" made precise (channel averaging is reported;
   symbol-level validation of the statistics is not).
9. akca2024integrated was level B in the table and C in the text; it is B.
10. E4: the published ratio has a second factor marked "approximately 1"; added.
11. Section references: the note cites FORMULATION v0.1 section numbers; a mapping to v0.2 was added at the top.

Added from the first pass and kept after checking: bouziane2025constant (section 0 item 4 and one line in 3),
yin2022rsma, bazzi2023tunable, mirabella2026impairment (one line each in 3; the last three at abstract level only).
The first pass also ran 8 arXiv queries (satellite AND ISAC AND nonlinear AND amplifier; LEO AND "integrated sensing"
AND Bussgang; "integrated sensing" AND "constant envelope" AND "back-off"; ISAC AND "per-antenna power" AND
satellite; "integrated sensing" AND "distortion-aware"; ISAC AND "symbol-level" AND "power amplifier";
"dual-functional" AND "nonlinear power amplifier"; satellite AND "sensing and communication" AND "power amplifier"
AND beamforming) and 10 OpenAlex queries whose text was not kept. The second pass ran 3 more OpenAlex queries
(satellite ISAC nonlinear amplifier Bussgang beamforming; constant envelope versus linear precoding nonlinear
amplifier back-off comparison sensing; LEO ISAC per-antenna power constraint beamforming amplifier saturation;
2024-2026). None returned a work that changes the verdicts of section 5.

### Not verified (residual doubts)

- The hit counts of the 117 queries in Appendix A, except the four re-run above. The 10 OpenAlex queries of the first
  verification pass cannot be listed.
- Everything stated from abstracts only (level B) and titles only (level C). In particular zhang2026paaware
  (per-chain operating-region constraint in ISAC hybrid beamforming) and li2026hardware (survey) remain unread and
  remain the main risk to the "not found" items 3 to 5 of RQ2.
- "No comparison of constant envelope against backed-off linear precoding for ISAC" rests on the works read; the
  unread parts of liu2021dual and wu2025quantized were covered by keyword search only (no amplifier model, no
  "back-off"), and the communication-only literature was not searched in depth.
- dong2026performance: only the passages listed in the table were read; the statement that it contains no evaluation
  of linear precoding rests on a keyword search ("IBO", "SVD", "ZF", "linear precod", "back-off").
- The array form of the "known distortion" sensing metric in E4 and the direction formula E7 are derivations of this
  note (E7 checked numerically), not quotations. Whether aghdam2020distortion, mollen2018spatial or
  sandrin1973spatial state E7 explicitly was not checked.
- Journal versions were not seen; all quotes and equation numbers are from the arXiv versions listed.
