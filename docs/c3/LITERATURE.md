# C3 — Literature summary

Status: 22 Dec 2026. Summary of the eight cluster notes `docs/c3/literature/L1..L8_*.md` and their `.bib`
files, set against `docs/c3/FORMULATION.md` v1.0 and DEC-25/DEC-26. The notes were partly
re-checked (Section 1 says which). **The candidate has read none of the works below. Every "not found" and every novelty
statement in this file is provisional** until the candidate has read the nearest works in full (Section 5).
Statements about this study's own scenario were brought to DEC-32 to DEC-45 on 24 Dec 2026; no work was
added, removed or read again for that. Three entries of Section 2.2 were added on 1 January 2027 from a later search;
they give their own read level.

**The study now, where this file refers to it.**

- Main case: S band (2 GHz), 20 MHz channel, leakage ratio at least 24 dB. Second case: Ku band (11 GHz),
  100 MHz channel, at least 16 dB (DEC-32, DEC-35). In both cases the out-of-band emission mask of TS 38.108
  (DEC-34) and an error-vector magnitude of at most 17.5 % at every user (DEC-36) are rules as well. The
  earlier scenario (30 MHz, leakage ratio only) is no longer used.
- Sensing is still designed for and compared by illumination (metric S1). A detection model for a cooperative
  ground receiver was added (`DETECTION_MODEL.md`). The works behind it are listed there in Section 12 with
  their read level; the cluster notes summarised here were written before it.
- A later assessment, claim by claim and with reading records of 74 works (`literature/records/`), is
  `OZGUNLUK.md`; its Section 5 names further works to be read in full. Where a record there rests on a deeper
  reading than a level given here, this file keeps its own level.

## 1. Scope and method

- Searches and reading: 2026-12-22 (L6\* also used three 3GPP files downloaded on 2026-12-09). Interfaces:
  arXiv API (metadata search only), OpenAlex API (keyword search and `cites:` filter), Crossref API (record
  look-up), www.3gpp.org for specifications. Full texts are arXiv PDFs and 3GPP documents; journal
  versions were not seen. Not reachable or not searched: IEEE Xplore, Google Scholar,
  Scopus, Semantic Scholar, publisher sites, itu.int, orbilu.uni.lu. L8 alone lists 117 queries and
  followed citations. "Not found" means "not found by the listed queries", not "does not exist".
- Read levels: **A** = full text read; **Ap** = full text in hand, only the sections listed in the note read
  (the notes write A−, A\*, A-part, "A (part)"); **B+** = abstract plus keyword scan of the full text;
  **B** = abstract only; **C** = title and metadata only. A level is given with the cluster that holds it,
  because clusters read the same work to different depths. The notes do not use "A" alike: L7\* writes A
  for "listed pages read, the rest not" (given as Ap here); L2\* and L6\* write A where simulation or
  algorithm sections were skipped or skimmed (kept as A here, as the notes count them).
- Re-checked a second time, corrections made in place: L1, L3, L4, L5, L8. **Not re-checked: L2, L6, L7;
  marked with an asterisk (L2\*, L6\*, L7\*) wherever this file relies on them.**

| Cluster | Topic | .bib entries | Levels as the note counts them | Re-checked |
|---|---|---|---|---|
| L1 | Satellite ISAC transmit design | 45 | A− at best; none read cover to cover | yes |
| L2\* | ISAC per-antenna power, constant modulus | 52 | 5 A, 7 Ap, 40 B | no |
| L3 | Amplifier non-linearity, Bussgang, arrays | 80 | 5 A, 15 Ap, 45 B, 15 C | yes |
| L4 | Satellite precoding with non-linear amplifiers | 49 | 2 A, 17 Ap, 29 B, 1 C | yes |
| L5 | Parameters and standards | 25 | 15 A (8 are 3GPP documents, stated clauses), 6 B, 4 C | yes |
| L6\* | Sensing from LEO | 40 | 19 A or Ap (5 are 3GPP documents), 19 B, 2 C | no |
| L7\* | Optimisation methods | 43 | 12 Ap (the note writes A: listed pages only), 7 more full texts at B or B+ | no |
| L8 | Adversarial novelty hunt | 45 | 4 A, 10 Ap, 21 B or B+, 10 C (counted from its table) | yes |

Clusters overlap; the number of distinct works was not established. Blind spots the notes list themselves:
conference papers without an arXiv copy were most likely missed (L1); forward citations were only sampled
(L2\*); OpenAlex topic searches were cut at 8 results (L3); the communication-only comparison of constant
envelope with linear precoding was covered by two queries (L8); passive-radar works are at abstract level
(L6\*). The re-checks did not re-run most hit counts and could not verify statements at level B or C.

## 2. State of the art by question

### 2.1 B1 — per-element power in ISAC and in satellite precoding

- Terrestrial ISAC. X. Liu et al. 2020 impose the per-antenna equality `[R]_mm = P/M` with dedicated radar
  streams and SINR constraints and prove the semidefinite relaxation tight (A, L2\*; Ap, L8). Hua et al. 2023
  solve the sum-power problem with a max-min beampattern-gain objective, which is metric S1 (A, L2\*; Ap,
  L7\*).
  F. Liu et al. 2018 give the only measured gap found: "1.7dB SINR gain" of total over per-antenna power,
  20-element linear array, 10 users, i.i.d. Rayleigh (Ap, L8, L2\*); not transferable to line of sight (L8).
- Satellite ISAC. Of 14 precoder optimisations whose constraints were checked in full text, 12 use a total
  power budget and all 14 an ideal amplifier (L1). The exceptions: Yin and Clerckx 2022 (equal per-feed
  power, eq. (17b), 9 feeds, bistatic, CRB objective; A, L8; Ap, L1) and the letter Yin et al. 2022 (B, L8;
  B+, L1). The first contains no total-power comparison (keyword search, L8).
- Satellite communication. Per-antenna constraints are standard since 2012–2015 (Zheng et al. 2012;
  Christopoulos et al. 2014, 2015; Ap, L4). Qureshi et al. 2026 use a per-antenna input cap (A, L3, L4).
- Structure. Steering vectors have unit modulus, so any superposition of steered beams has equal element
  powers; the limit costs nothing until interference nulling tapers the amplitudes (identity E11, L8).
  Indicative zero-forcing checks for 8 x 8 give 0 to 4.7 dB (L8), 0.1 to 5.5 dB (L1), 0 to 3.6 dB (L4);
  none is the loss of the optimal design.
- Not found in any cluster: the loss against angular separation for a planar line-of-sight array. L8 calls
  the question "PARTLY CLOSED, and weak as posed". FORMULATION v1.0 already treats it as a baseline.

### 2.2 RQ2 — non-linear amplifiers

- Array statistics. Bussgang decomposition (Demir and Björnson 2021; A, L3). Mollén et al. 2018 (A, L3; B,
  L4, L2\*; C, L8): in line of sight with maximum-ratio beams the third-degree distortion is beamformed in
  `(K^3 - K^2 + 2K)/2` directions; for one user its pattern equals that of the signal; Gaussianity relies
  on many users or taps. L3 finds the series of FORMULATION 3.3 "correct, including the normalisation"
  under five stated conditions. A diagonal distortion covariance is not acceptable for few streams (L3).
- Distortion-aware precoding, communication. Aghdam et al. 2020 (A, L3; Ap, L7\*, L8; B, L4): polynomial
  model, projected gradient, 20 starts, per-antenna output limit. L3: the method family of D3.
- Satellite, communication only. You et al. 2022 (Ap, L1, L3, L4, L8): LEO, third-order polynomial, same
  SINDR, one power budget. Qureshi et al. 2026 (A, L3, L4; B+, L1): LEO, modified Rapp per antenna,
  Itô–Hermite covariance series, per-antenna input cap; a design that ignores the amplifier needs 8.3 to
  52 % more power. Liu et al. 2020 (Saleh model; B+, L1; B, L4). Xiao et al. 2024 is unread (C everywhere).
- Dependence on the curve (added 1 January 2027). Zhang et al. 2026 (below): the gap to the distortion-unaware
  version grows with the third-order coefficient. Liu, Shao and Ma 2025 (arXiv 2309.00289; read in part): spatial
  sigma-delta precoding, modified Rapp model with smoothness 1, 1.5 and 2; the advantage over a backed-off
  precoder shrinks as the smoothness grows. Qi and Aïssa 2012 (IEEE Trans. Commun. 60(3), 876-887, DOI
  10.1109/tcomm.2012.021712.110006; abstract only, the first author's thesis in excerpts): single-stream beamforming
  that knows the amplifier, and the effect of its parameters. Wei, Li and Masouros 2024 (abstract; `wei2024slp`).
  Marwaha et al. 2026 (arXiv 2509.06491; full, `n08_s2025`): power allocation whose ranking survives a second
  curve. So "more non-linear amplifier, larger gain of a distortion-aware design" is published and no finding of ours.
- Measured curve in linear precoding (added 1 January 2027). Vidal Alegría, Sheikhi and Edfors 2025 (arXiv
  2512.02573, DOI 10.1109/ieeeconf67917.2025.11443522; full): zero forcing under a cubic fit to a measured GaN
  amplifier at 2.1 GHz; for 8 antennas and 2 users a slight degradation against plain zero forcing at low SNR.
- Equal consumed power or equal rate (added 1 January 2027). Aghdam et al. 2020, Fig. 8 (read off the figure): about
  0.3 dB for two designs scaled to one rate, about 0.8 dB for the design made for low consumption. Rezaei Aghdam and
  Eriksson 2021 (Sensors 21(16), 5534, DOI 10.3390/s21165534; text almost in full, figures not seen). Feys et al. 2025
  (DOI 10.1109/tccn.2024.3440921; full as arXiv 2312.04591v1, `n12_thomas2024`): amplifiers resized for each
  precoder, phase law not scaled with the saturation power. Qureshi et al. 2026: the 8.3 to 52 % above go with
  served instances of 8 to 100 %. All against zero forcing or a rescaled linear-amplifier design, by rate, without an
  error-vector rule or a drive cap from an emission rule. Our Ku-band case (`results/c3/gate/G1.md`) has almost no
  gain left at the targets of the gate with a DC load of at most 0.60; the settings were not reproduced.
- Terrestrial ISAC. Zhang et al. 2026 (A, L8; Ap, L3, L2\*; B, L7\*): third-order polynomial, Bussgang,
  SINDR, one equality on total radiated power (eq. (14c)), distortion in the denominator of the sensing
  ratio (eq. (11)), comparison with a distortion-unaware version. Variants: Xiu et al. 2025 (Ap, L3, L8),
  Sharma et al. 2026 (B), M. Zhang et al. 2026 with a per-chain "operating-region constraint" (B),
  Chukkapalli et al. 2025, which maximises target illumination under SINDR constraints and limits the
  illumination that comes from distortion (B, L3 only). Isotropic model: Salman et al. 2025 (A, L8).
- Satellite ISAC. No design with a per-element amplifier non-linearity was found (L1, L3, L8). Nearest:
  Dong and Akan 2026 TCOM (Ap, L1, L8), a single-stream THz inter-satellite link, scalar distortion ratio.
- Drive level. Satellite papers use 2 or 5 dB output, 25 dB input back-off, or leave it free (L4). TR 38.821
  quotes "[5] dB" in the Set-1 table only, bracketed; TS 38.108 V20.0.0 gives ACLR 24 dB for the LEO class
  below 10 GHz (Table 6.6.3.2-2) and no amplifier model (A, L5). No measured Rapp parameters (L4, L5).
- Where distortion radiates. Third-order terms of steered beams go to `u_i + u_j - u_k` (derived in L8;
  Mollén et al. 2018, Theorem 2, give these directions for line of sight with maximum-ratio beams, A, L3).
  Aghdam et al. Sec. IV show that such beams steer the distortion to the users; the explicit form was not
  looked for there (L8). Known distortion: Dong and Akan 2026 WCL (A, L3, L8; B+, L1), one antenna,
  monostatic; the array case is left as future work there.

### 2.3 RQ3 — constant envelope, symbol-level precoding, pulse shaping

- Communication. Mohammed and Larsson 2013 (Ap, L4, L2\*, L7\*; C, L8): constant-envelope multi-user
  precoding costs about 2 dB of radiated power in Rayleigh fading (Section 6, item 5); the 4 dB net gain
  claimed assumes an amplifier efficiency ratio of 4 to 6 and has no amplifier model.
- Consumed power. Mollén, Larsson, Eriksson 2016 (Ap, L3, L2\*) is the one work read beyond its abstract
  that compares constant-envelope with linear precoding through an amplifier model (Rapp `p` = 2, class-B
  law, roll-off 0.22, oversampling 7, ACLR −45 dB): efficiency 34 % against 27 %, back-off 8 dB against
  11 dB, consumed power about equal. Terrestrial massive MIMO, Rayleigh, no sensing. A discrete-time
  constant envelope is not constant after pulse shaping (same source). The LEO limit in TS 38.108 is 24 dB
  (L5), far from the −45 dB of that study; no note checks how the back-off figures change with the limit.
- Satellite. Symbol-level precoding with per-antenna and peak constraints (Spano et al. 2018 and companion
  papers; B, L3, L4; C, L1) is scored by symbol error rate over a non-linear channel. Tsinos et al. 2020
  (B in L1, L3, L4, L8): constant-envelope precoding for multibeam forward links, compared with linear
  MMSE precoding according to a survey; whether at equal saturation power is unknown. Wei et al. 2024
  (B, L4): polynomial amplifier inside symbol-level precoding. arXiv 2403.07435 (B, L1, L5) constrains
  beamforming weights, not the signal envelope.
- ISAC. R. Liu et al. 2021 (A, L2\*; Ap, L8): symbol-level constant-modulus design; its comparison with
  block-level precoding (Sec. VI-B) uses ideal amplifiers; "back-off" and "saturation" do not occur in the
  text (L8 scan). Wu et al. 2025 (B+, L8): quantised phases; the amplifier is motivation only. Bouziane and
  Arslan 2025 (Ap, L8): one transmit chain, Saleh model, constant envelope against CP-OFDM on bit error
  rate; no array, no precoding. Dong and Akan 2026 TCOM take constant envelope as a premise and do not
  evaluate linear precoding (keyword search, L8).
- Not found: the comparison for ISAC or for a line-of-sight LEO array (Section 4, G6).

### 2.4 Sensing from LEO (rests mainly on L6\*)

- Link budget. With TR 38.821 Set-1, LEO-600, S-band, the monostatic echo of a 100 m² target is 57 dB below
  thermal noise per sample (own arithmetic, L6\*). L5 computes 27.9 dBHz for 30 dBsm (own arithmetic).
  Satellite ISAC papers set the radar SNR freely, for example 28 dB in Yin and Clerckx 2022 (L6\*).
- Receiver. Band n256 is FDD (uplink 1980–2010 MHz, downlink 2170–2200 MHz; TS 38.108 Table 5.2-1, A, L5);
  L6\* concludes that the payload receiver is not tuned to its own downlink. Sheemar et al. 2026 (Ap, L1;
  B+, L8) study full duplex and quote self-interference 80 to 100 dB above the ground echo.
- What works. Every demonstrated use of a communication-satellite signal for radar found in L6\* has the
  receiver on or near the ground (passive-radar works, all B). Park et al. 2025 (Ap, L1; B+, L8) use a ground
  receiver; in their parametrisation the bound depends on the transmitter only through `a^H R a`, the basis
  of S1 (L1; not general: Yin and Clerckx keep derivative terms).
- Metrics in use: beampattern matching (X. Liu et al. 2020), Cramér–Rao bound (Yin and Clerckx 2022; Liu
  et al. 2024; F. Liu et al. 2022), max-min beampattern gain (Hua et al. 2023), sensing ratio with
  distortion as noise (Zhang et al.), illumination power (Chukkapalli et al., B).
- 3GPP sensing use cases (TR 22.837) are all terrestrial (L6\*). Own derivation in L6\*: for one direction
  the conventional beam is optimal and already has equal element power and constant modulus.

### 2.5 Optimisation methods of the nearest works (rests mainly on L7\*)

- D0 and D1 are known convex problems: D0 is problem (P4) of Hua et al. 2023; D1 adds the constraint of
  X. Liu et al. 2020, whose eq. (33)–(34) give the rank-one recovery (L7\*; D1 also L8).
- Distortion-aware linear designs: projected gradient with multi-start and no global guarantee (Aghdam et
  al.); penalty, alternating and manifold steps (Zhang et al.); graph neural networks (Qureshi, Xiu,
  Sharma); a convex form is known for spatially white distortion (Björnson et al. 2012; Ap, L7\*), and
  L7\* notes that it does not apply to beamformed distortion.
- Constant-modulus designs: Riemannian augmented Lagrangian (R. Liu et al. 2021), inexact augmented
  Lagrangian (Wu et al. 2025, B+), branch and bound for the least-squares form (the IEEE TSP paper of
  F. Liu et al. 2018, doi 10.1109/tsp.2018.2847648; Ap, L7\*; not the TWC paper of Section 2.1).
  Convergence theory used for D3 and D4: C. Liu and Boumal 2020, Scutari et al. 2017 (Ap, L7\*).
- L7\* on D3 and D4: "No work read here gives a global method for either." and "The thesis cannot claim
  either algorithm as new." The bound that FORMULATION Proposition 1 builds on (L7\* Section 4.10) and the
  dual certificate are derivations of L7\*; whether they are already published was not searched.
- L7\* derives that the interference-energy objective of Mohammed and Larsson overstates the SINR of
  FORMULATION 3.4 by exactly one (linear scale); a comparison must use one metric for all designs.

## 3. Nearest works

Level and cluster as "level (clusters)". Re-checked = at least one re-checked cluster covers the work.

| # | Work | What it does | Overlap with C3 | What C3 does that it does not (within the read level) | Level (cluster) | Re-checked |
|---|---|---|---|---|---|---|
| 1 | Zhang, Xiu, Yeoh, Liu, Wu, Wei, IEEE Commun. Lett. 30, 2026; doi 10.1109/lcomm.2025.3649126; arXiv 2507.14018 | Distortion-aware hybrid ISAC beamforming, third-order polynomial, Bussgang | RQ2 idea, SINDR, aware against unaware, distortion pattern | Per-element saturation, Rapp, drive cap, planar line-of-sight array, known-distortion metric, equal-hardware comparison | A (L8), Ap (L3, L2\*), B (L7\*) | yes |
| 2 | Chukkapalli, Sankar, Chepuri, IEEE WCL 14(5), 2025; doi 10.1109/lwc.2025.3541966 | Maximises target illumination under SINDR; limits illumination from distortion | Problem form of D3 | Unknown at level B; L3 reads the abstract as an additive residual-impairment model, not a saturation model | B (L3) | yes |
| 3 | M. Zhang et al., IEEE J. Microwaves, 2026; doi 10.1109/jmw.2026.3728101 | Wideband ISAC hybrid beamforming with a per-chain operating-region constraint | Per-chain drive limit in ISAC | Unknown at level B; main residual risk for "per-element saturation" | B (L8, L3, L2\*) | yes |
| 4 | Sharma et al., IEEE WCL 15, 2026; doi 10.1109/lwc.2026.3748523 | Graph neural network for distortion-aware ISAC beamforming | RQ2 | Unknown at level B (model order not stated in abstract) | B (L3, L8) | yes |
| 5 | Xiu et al., 2025; arXiv 2508.13839 | Robust distortion-aware cell-free ISAC, third-order polynomial | RQ2 | Saturating model, per-element limit (theirs is per array), satellite geometry | Ap (L3, L8) | yes |
| 6 | Salman, Björnson, Demir, Asilomar 2025; doi 10.1109/ieeeconf67917.2025.11443693; arXiv 2512.02153 | ISAC precoding with isotropic additive distortion | RQ2 as a question | Beamformed distortion, amplifier model | A (L8), Ap (L3, L2\*) | yes |
| 7 | Dong, Akan, IEEE WCL 15, 2026; doi 10.1109/lwc.2026.3697114; arXiv 2603.10958 | Known amplifier distortion is not sensing noise; one antenna, Rapp | Variant `R = R_y` of S1 | Array case, beamformer design | A (L3, L8), B+ (L1) | yes |
| 8 | Dong, Akan, IEEE Trans. Commun. 74, 2026; doi 10.1109/tcomm.2026.3686700; arXiv 2512.13652 | THz inter-satellite ISAC, single stream, constant envelope assumed | Satellite, ISAC, amplifier | Multi-user downlink; tests the premise instead of assuming it | Ap (L1, L8) | yes |
| 9 | Yin, Clerckx, WCNC 2022; doi 10.1109/wcnc51071.2022.9771644; arXiv 2203.14067 | LEO ISAC, equal per-feed power, CRB objective | Constraint of D1 on a LEO satellite | Loss against total power; planar array; amplifier | A (L8, L6\*), Ap (L1, L2\*) | yes |
| 10 | X. Liu, Huang, Shlezinger, Liu, Zhou, Eldar, IEEE TSP 68, 2020; doi 10.1109/tsp.2020.3004739; arXiv 1912.03420 | Per-antenna ISAC beamforming, tight relaxation | D1 | No new design; inequality form, illumination objective, measured loss against D0 | A (L2\*), Ap (L8) | yes |
| 11 | Hua, Xu, Han, IEEE TVT 72(8), 2023; doi 10.1109/TVT.2023.3262513; arXiv 2104.11871 | Sum-power ISAC, max-min beampattern gain | D0 and S1 | Per-element limit, amplifier | A (L2\*), Ap (L7\*) | no |
| 12 | F. Liu et al., IEEE TWC 17(4), 2018; doi 10.1109/twc.2018.2803045; arXiv 1707.00519 | Total against per-antenna power, 1.7 dB, Rayleigh | B1 data point | Line of sight, planar array, angular separation | Ap (L8, L2\*) | yes |
| 13 | Aghdam et al., 2020; arXiv 2012.13337 | Distortion-aware precoding, per-antenna limit, consumption model | D3 without sensing; method family | Sensing objective, saturating model | A (L3), Ap (L7\*, L8), B (L4) | yes |
| 14 | Qureshi, Adam, Ha, Ntontin, Chatzinotas, 2026; arXiv 2610.26153 | LEO precoding, modified Rapp per antenna, Itô–Hermite series | Amplifier statistics, per-element cap, LEO | Sensing, constant envelope (L3 text search); an emission-based drive limit is not reported by the notes, to be confirmed | A (L3, L4), B+ (L1) | yes |
| 15 | You et al., IEEE Trans. Commun. 70(8), 2022; doi 10.1109/TCOMM.2022.3182757; arXiv 2206.04250 | LEO hybrid precoding, third-order polynomial | SINDR, LEO | Sensing, per-element limit, saturating model | Ap (L1, L3, L4, L8) | yes |
| 16 | Xiao, You, Wang, Gao, Sci. China Inf. Sci. 67(6), 2024; doi 10.1007/s11432-023-3969-4 | Title: distortion-aware beamforming, multi-beam satellite | D3 by title | Unknown (title only, no abstract deposited) | C (L1, L3, L4, L8) | yes |
| 17 | Mollén, Larsson, Eriksson, IEEE Trans. Commun. 64(12), 2016; doi 10.1109/tcomm.2016.2557781; arXiv 1510.01397 | Constant envelope against linear precoding, consumed power, emission limit | RQ3 without sensing | Sensing, line of sight with few users, 24 dB (S band) and 16 dB (Ku band) limits, distortion-aware comparator | Ap (L3, L2\*) | yes |
| 18 | Mohammed, Larsson, IEEE Trans. Commun. 61(3), 2013; doi 10.1109/tcomm.2013.012913.110827; arXiv 1201.1634 | Per-antenna constant-envelope precoding, rate penalty | D4 communication part | Amplifier model, sensing | Ap (L4, L2\*, L7\*), C (L8) | yes |
| 19 | R. Liu, M. Li, Q. Liu, Swindlehurst, IEEE JSTSP 15(6), 2021; doi 10.1109/jstsp.2021.3111438; arXiv 2108.05043 | Symbol-level constant-modulus ISAC waveform | D4 as a design | Amplifier on both sides of the comparison, Gaussian-symbol rate metric | A (L2\*), Ap (L8, L7\*) | yes |
| 20 | Wu, Liu, Chen, Masouros, IEEE JSAC 43(4), 2025; doi 10.1109/jsac.2025.3531562; arXiv 2403.06185 | Quantised constant-envelope ISAC waveform | D4 | Amplifier model (none found by keyword scan) | B+ (L8), B (L2\*) | yes |
| 21 | Tsinos, Arora, Ottersten, ICASSP 2020; doi 10.1109/icassp40776.2020.9053717 | Constant-envelope precoding for satellite forward links | D4 for satellites, communication | Unknown at level B: amplifier model, equal-saturation comparison | B (L1, L3, L4, L8) | yes |
| 22 | Spano et al., IEEE TSP 66(5), 2018; doi 10.1109/tsp.2017.2781647 (companion: doi 10.1002/sat.1244) | Symbol-level precoding, per-antenna power, non-linear satellite channel | RQ3 for satellites, communication | Unknown at level B; scored by error rate | B (L3, L4); companion: B (L3, L4), C (L1) | yes |
| 23 | Mollén, Gustavsson, Eriksson, Larsson, IEEE TWC 17(10), 2018; doi 10.1109/twc.2018.2861872; arXiv 1711.02439 | Spatial characteristics of array distortion | Series of FORMULATION 3.3, distortion directions | Sensing direction among the distortion beams | A (L3), B (L4, L2\*), C (L8) | yes |
| 24 | Bouziane, Arslan, 2025; arXiv 2508.16107 | Constant-envelope against CP-OFDM through a Saleh amplifier, one chain | RQ3 at waveform level | Array, precoding, multi-user | Ap (L8) | yes |
| 25 | Cailleux et al., Zenodo, 2026; doi 10.5281/zenodo.23942522 | Spatial distribution of intermodulation in multibeam satellites | RQ2(c) for satellites | Unknown at level B; communication only by abstract | B (L4, L8) | yes |

## 4. What was not found

Quoted from the re-checked notes as they now read (italics where a quote has inner marks). All provisional.

- **G1 (B1).** L8: "Not found: the loss region (total power to per-element power) as a function of angular
  separation for a direct-radiating planar array in line of sight." L4: "the size of the loss for a planar
  line-of-sight array against angular separation in beamwidths". L1: "No work found quantifies what it
  costs." Evidence: 14 constraint sets checked in full text (L1). Could overturn: Yin et al. 2022 letter
  (B), level-B satellite ISAC works with unknown constraint (for example doi 10.1109/TVT.2026.3686270).
- **G2 (RQ2, satellite).** L8: "Any satellite ISAC downlink design with an amplifier non-linearity model."
  L1: "No satellite ISAC transmit design found puts a per-element amplifier non-linearity into the design."
  L3: "A LEO downlink ISAC transmit design with per-element saturating amplifiers (queries q4, s2, s6)."
  Evidence: 14 of 14 designs with ideal amplifiers (L1); 117 queries (L8). Could overturn: Xiao et al.
  2024 (C), the survey doi 10.1109/comst.2026.3733082 (B), doi 10.1109/twc.2025.3560619 (B).
- **G3 (known distortion, array level).** L8: "Distortion-aware ISAC design under the asymmetric model:
  distortion known to the monostatic sensing receiver (counts as illumination) and unknown to users (counts
  as noise)." L3: *The "known" variant inside an array design was not found.* Evidence: Dong and Akan 2026
  WCL (A) leave the array case as future work; Zhang et al. and Salman et al. treat distortion as noise.
  Could overturn: Chukkapalli et al. 2025 (B), arXiv 2612.15339 (B), the survey.
- **G4 (saturation, Rapp, back-off in an ISAC design).** L8: "Per-element saturation as the constraint
  (all read ISAC works use total power ...)"; "A saturating amplifier model (Rapp) in the design."; "Back-off
  as an explicit variable with a Pareto front, and the best back-off of a distortion-unaware design." L1:
  the Rapp model per element is not new for communication (Qureshi et al.). Evidence: eq. (14c), (25b),
  (17c) of the three ISAC designs read. Could overturn: rows 2, 3, 4 of Section 3 and the survey (all B).
- **G5 (validation).** L3: "Validation of the Gaussian covariance model for few single-carrier
  finite-alphabet streams in line of sight." Could overturn: unread result sections of the Ap works.
- **G6 (RQ3).** L8: "Not found: any ISAC work in which constant-envelope transmission and linear precoding
  are compared through an explicit amplifier model at equal saturation power or equal DC power." L1: "No
  work found compares constant-envelope symbol-level transmission with backed-off linear precoding for
  satellite ISAC." L3: "The comparison of RQ3 for ISAC, and for a LEO line-of-sight array." L4: "No work was
  found that compares constant-envelope SLP at saturation with backed-off, distortion-aware block-level
  linear precoding at equal hardware or equal DC power. ... With that qualification RQ3 is open even without
  sensing." Evidence: keyword scans of R. Liu et al. 2021 and Wu et al. 2025; arXiv queries with zero hits
  (L1 a13; L8 nos. 89, 100). Limit stated by L8: *a communication-only version of the comparison may exist
  and would reduce RQ3 to "add sensing"*; see Section 6, item 1. Could overturn: Tsinos et al. 2020, Spano
  et al. 2018, Wei et al. 2024 (all B), unread parts of R. Liu et al. 2021 and Wu et al. 2025.
- **G7 (parameters).** L4: "No verified source in this cluster gives measured Rapp parameters for a Ka- or
  S-band space SSPA." L5: no satellite amplifier model in the 3GPP documents read.

## 5. Reading list for the candidate (priority order)

| # | Work (row in Section 3) | Why | Sections | Questions to answer |
|---|---|---|---|---|
| 1 | Zhang et al. 2026 (1), arXiv and journal version | Published terrestrial form of D3; G2–G4 rest on it | All 5 pages | Is the power constraint only eq. (14c)? Is eq. (11) the only sensing convention? Does the journal version add saturation, back-off or per-antenna limits? |
| 2 | Chukkapalli et al. 2025 (2) | Same problem form as D3; unread | All | Is the distortion model additive or derived from an amplifier, and is it spatially correlated? Is distortion illumination limited or used? Any per-antenna limit? |
| 3 | M. Zhang et al. 2026 (3) | Main risk for G4 | Model, constraints, results | Is the operating-region constraint a per-chain drive cap? Which amplifier model? Is back-off a variable? |
| 4 | Mollén, Larsson, Eriksson 2016 (17) | Only amplifier-based comparison of constant envelope with linear precoding | Sec. I, III–V, eq. (69) | At equal what are the schemes compared? Which channel and how many users? How does the result move if the emission limit is relaxed towards 24 dB? |
| 5 | Tsinos et al. 2020 (21) | Satellite constant-envelope precoding; decides G6 without sensing | All | Is there an amplifier model? Is linear precoding backed off, at equal saturation power? Which metric? |
| 6 | Qureshi et al. 2026 (14) | Same amplifier statistics on a LEO array | All 6 pages | Is the series identical to FORMULATION 3.3? Is their "power scaled up" baseline D2? Any emission-based drive limit? |
| 7 | Xiao et al. 2024 (16) | Unread in four clusters | All | Any sensing term? Per-element amplifiers? Back-off? |
| 8 | Dong and Akan 2026 WCL (7) | Source of the `R = R_y` variant | Theorems 1–2, Sec. V, conclusion | Under which monitoring assumptions is the distortion known? Does anything cover arrays or a receiver that is not co-located? |
| 9 | R. Liu et al. 2021 (19) | Published form of D4 | Sec. II-D, IV, VI-B | Any amplifier or back-off in the comparison? Which rate or error metric? Any line-of-sight case? |
| 10 | Yin and Clerckx 2022 (9) and the letter arXiv 2205.02462 | Per-feed constraint on a LEO ISAC satellite | Sec. II, results | Any total-power baseline? Equality or inequality? |
| 11 | Aghdam et al. 2020 (13) | Method family of D3 | Sec. IV, VI | Is `u_i + u_j - u_k` stated? How is the per-antenna limit enforced? What separates the D3 solver from theirs? |
| 12 | Survey doi 10.1109/comst.2026.3733082 | Check before any "first" sentence | Amplifier and satellite parts | Does it list a satellite ISAC design with amplifier non-linearity, or a constant-envelope comparison? |

## 6. Open points and contradictions between clusters

1. **RQ3 without sensing.** L4 (re-checked) names Mohammed and Larsson 2013 as the nearest thing and calls
   RQ3 "open even without sensing"; it does not list Mollén et al. 2016. L3 (re-checked) and L2\* report
   that work as a terrestrial comparison with an amplifier model and consumed power, ending in a tie.
2. **Distortion echo when the receiver does not know the distortion.** L3: it is signal-dependent
   interference and belongs in the denominator (precedent: Zhang et al. eq. (11)). L6\*: below 10⁻³ of
   thermal noise in its link-budget cases, "It can be neglected". FORMULATION 3.5 neglects the term, as
   L6\* proposes; L6\* is not re-checked. The detection model carries the unexplained part of the echo as a
   check quantity that no result relies on, and treats the unexplained part of the direct path as the floor
   that matters (`DETECTION_MODEL.md`, Section 5).
3. **Read levels differ.** Qureshi et al.: A (L3, L4), B+ (L1). Mollén et al. 2018: A (L3), B (L4, L2\*),
   C (L8). Aghdam et al.: A (L3), Ap (L7\*, L8), B (L4). Zhang et al.: A (L8), Ap (L3, L2\*), B (L7\*).
4. **Keys and years differ.** Zhang et al. is 2025 in the keys of L3 and L8 and in FORMULATION, 2026 in
   L2\* and Crossref (vol. 30). doi 10.1109/LWC.2019.2952124 is `liu2020optimal` (L1, L4) and
   `liu2019optimal` (L3). arXiv 2205.02462 is `yin2022interplay` (L1) and `yin2022rsma` (L8).
5. **Numbers differ.** Per-element checks (Section 2.1): different set-ups; L1 and L4 call their figures
   upper bounds on the cost, the re-check of L8 removed that label from its row ("not a proven bound").
   Yin and Clerckx 2022: the per-feed equality is eq. (17b) in L8, L1 and L2\*, eq. (5) in L6\*.
   Mohammed–Larsson penalty:
   "roughly 2.0 dB" (L2\*), "usually less than 2 dB" (L4), 1.7 dB at 2 bit per channel use (L7\*).
6. L2\* lists doi 10.1109/lwc.2026.3748523 as not examined; L3 and L8 have it at B. L6\* counts its full
   texts as 17 in one place and 19 in another. The notes were written against FORMULATION v0.1 or v0.2:
   section numbers, the out-of-coverage metric and the AM/PM remarks do not match v1.0.
7. L8 verdicts: RQ3 "OPEN as a comparison, CLOSED as a design problem"; a thesis that claims only
   distortion-aware ISAC beamforming for LEO "would be a re-parameterisation" of Zhang et al. and You et
   al. 2022. L3: D3 "is an application of an existing method family".
8. Not established: content of Xiao et al. 2024; whether Tsinos et al. or Spano et al. compare at equal
   saturation power; parameters of a space amplifier; whether the derived tools of L7\* are published.
   To be checked by the candidate: TS 38.108 Table 6.6.3.2-2 (asked for in DEC-26) and the "[5] dB" note
   of TR 38.821. State on 24 Dec 2026: the table was read in V19.3.0 for DEC-32 (24 dB for channels of 3 to
   20 MHz), which covers the 20 MHz channel of the main case; the 5 dB stay an assumption of the study, with
   sensitivity points at 3 and 7 dB (DEC-32).

## 7. Verification

Record of a check made on 22 Dec 2026, before the scenario of DEC-32; it is kept as it was written, except for
its first words and the remark in square brackets at its end.

Second check, 22 Dec 2026, against the eight notes, their `.bib` files, FORMULATION v1.0, DEC-25/26
and, for one value, the code. The papers and 3GPP documents themselves were not opened (no network), so
this pass tests whether the summary matches the notes, not whether the notes match the papers.

**Checked: 26 statements or groups of statements.** Found correct as written: the 26 DOIs and 21 arXiv
identifiers of Sections 2–6 (present in the notes, attached to the stated authors, venue, volume and year in
the `.bib` files); `.bib` entry counts; level counts of L2–L6 and L8; 117 queries; the 1.7 dB figure and its
set-up; 14 / 12 / 14 (L1); eq. (17b), (14c), (11), (25b), (17c); the three zero-forcing ranges; the Mollén
2018 count and the L3 verdict on the series; Aghdam and Qureshi facts (8.3 to 52 %); drive-level values;
ACLR 24 dB, Table 6.6.3.2-2 (also `ACLR_MIN_DB = 24.0` in `src/satisac/study.py`); the Mohammed–Larsson and
Mollén 2016 numbers; band n256; the L7\* quotes; all gap quotes of Section 4 (verbatim in L1, L3, L4, L8)
with their query numbers; the other cross-cluster items of Section 6. Re-computed (scripts outside the
repository, under one second): the L5 echo budget (27.89 dBHz for 30 dBsm) and the L6\* budget (−56.9 dB per
sample for 100 m²) follow from the same inputs and agree; `(K^3 − K^2 + 2K)/2` reproduces the counts in L3;
the series of FORMULATION 3.3 with the v1.0 normalisation reproduces the third-order closed form of L8 (E1)
to 1e−12.

**Wrong or unsupported, corrected in place: 15.**

1. Section 1: not all reading was on 2026-12-22 (L6\* used 3GPP files of 2026-12-09); 3GPP documents are
   full texts too; Scopus was "not searched", not "not reachable".
2. Read level A given for L7\* works (Hua, Aghdam; Sections 1, 2.1, 2.2, 3, 6): L7\* read listed pages
   only. Changed to Ap; a note on the unequal use of "A" in the notes was added.
3. Section 2.2: Aghdam et al. Sec. IV was said to show the `u_i + u_j - u_k` directions. L8 says the
   explicit form was not looked for there. Reworded; Mollén 2018 Theorem 2 (L3) is the source.
4. Section 2.3: "the back-off figures do not carry over" is in no note. Softened. "The one work found"
   limited to works read beyond the abstract.
5. Section 2.4: the "receiver not tuned to its own downlink" conclusion is in L6\*, not in L5.
6. Section 2.4: Park et al. 2025 is B+ in L8 (abstract plus keyword scan), not B.
7. Section 2.5: branch and bound belongs to the IEEE TSP paper of F. Liu et al. 2018, not to the TWC paper
   cited in Section 2.1. Identifier added from the notes.
8. Section 2.5: "a convex form exists only for spatially white distortion" went beyond L7\*. Reworded.
9. Section 2.5: Proposition 1 itself is not in L7\*; L7\* Section 4.10 holds the bound it builds on.
10. Section 3, row 2: "not an amplifier model" changed to the wording of L3 ("not a saturation model").
11. Section 3, row 14: the absence of an emission-based drive limit in Qureshi et al. is not stated by any
    note. Marked "to be confirmed".
12. Section 3, row 22: level C (L1) belongs to the companion paper, not to the TSP paper.
13. Section 6, item 5: L4 also calls its zero-forcing figure an upper bound. Added, with the equation-number
    difference for Yin and Clerckx 2022 (eq. (17b) in L8, L1, L2\*; eq. (5) in L6\*).
14. Section 6, item 8: DEC-26 asks for the TS 38.108 check only, not for the TR 38.821 note.
15. Section 6, item 2: "FORMULATION 3.5 follows L6\*" reworded (it neglects the term; no source is named).

**Could not be checked.** Any statement against the papers or the 3GPP texts. Hit counts of the queries.
Statements taken from L2\*, L6\*, L7\* have no second check beyond this comparison with the notes. Whether
the 24 dB row, which L5 quotes for channel bandwidths of 3 to 20 MHz, applies to the 30 MHz of the
FORMULATION scenarios. The number of distinct works across clusters. [24 Dec 2026: the question about 30 MHz no
longer arises; the main case has a 20 MHz channel, which the table covers.]
