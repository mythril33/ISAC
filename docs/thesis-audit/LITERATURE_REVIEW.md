# LITERATURE_REVIEW.md

**Phase:** 3 (input to direction evaluation) · **Date:** 8 Dec 2026 · **Status: seed review, not a systematic review**

## 0. How to read this document

No paper was read in full for this audit. Entries were built from abstracts, first pages and search snippets. Every entry carries a verification tag:

| Tag | Meaning |
|---|---|
| **V** | Existence, title and the stated details were confirmed by a web search during this audit (8 Dec 2026) |
| **V2** | Seen only as a citation inside another verified source |
| **P** | Cited in the project files. Not re-verified in this audit |
| **R** | Mentioned in the project's conversation record. Not re-verified |

Fields that could not be filled from what was seen are marked TBD. They must be completed from the full text before the source is cited in a seminar or thesis. Bibliographic details marked "not captured" were not visible in the search result.

The project files contain about 140 web links. Most are in the estimation-topics list, the no-lab guide and the original-ideas document, and concern directions that are not recommended. They are not repeated here.

---

## 1. ISAC foundations

| Citation | Tag | Objective and method | Relevance |
|---|---|---|---|
| F. Liu et al., "Integrated Sensing and Communications: Toward Dual-Functional Wireless Networks for 6G and Beyond," IEEE JSAC, 2022 | P | Survey and framing of ISAC, performance trade-offs | Chapter 2 anchor. Read first |
| F. Liu et al., "Toward dual-functional radar-communication systems: optimal waveform design," IEEE TSP, 2018, doi:10.1109/TSP.2018.2847648 | P | Beampattern-matching waveform design | Background only |
| X. Liu et al., "Joint transmit beamforming for multiuser MIMO communications and MIMO radar," IEEE TSP, 2020 | P | Dedicated sensing streams, tight SDR | Background. Implemented in `mimo_lesson02` |
| F. Liu et al., "Cramér-Rao bound optimization for joint radar-communication beamforming," IEEE TSP, 2022 | P | CRB as the sensing objective | Method precedent for CRB-driven design |
| H. Godrich, A. Haimovich, R. Blum, "Target localization accuracy gain in MIMO radar-based systems," IEEE Trans. IT, 2010 | P | Coherent and non-coherent localisation bounds, GDOP form | Fallback direction |
| A. Haimovich, R. Blum, L. Cimini, "MIMO radar with widely separated antennas," IEEE SPM, 2008, doi:10.1109/MSP.2008.4408448 | P | Distributed MIMO radar overview | Fallback direction |

---

## 2. LEO positioning under orbit and clock uncertainty (core cluster)

This is the cluster the recommended thesis must position itself against. It is dense.

### 2.1 Ma et al., arXiv:2511.06060 (Nov 2025) — V

- **Citation:** J. Ma et al. (co-authors not captured). arXiv listing title "Positioning Using LEO Satellite Communication Signals Under Orbital Errors". The PDF carries the title "Orbital Errors in LEO Satellite Positioning: Modeling, Analysis, and Bayesian Calibration".
- **Objective:** LEO positioning under orbital errors in a signal-of-opportunity setting.
- **Model and method:** TBD from full text. The PDF title indicates an error model, an analysis and a Bayesian calibration step. The 11 Oct project review (R) described it as bounding an ephemeris-blind estimator and using ground-anchor calibration.
- **Results, limitations, open questions:** TBD.
- **Relevance:** Closest known prior art. Read in full before any novelty statement. Its reference list is also the fastest route into the cluster.

### 2.2 Khairallah and Kassas, IEEE TAES (2024) — V

- **Citation:** N. Khairallah, Z. M. Kassas, "Ephemeris Tracking and Error Propagation Analysis of LEO Satellites With Application to Opportunistic Navigation," IEEE Trans. Aerospace and Electronic Systems. Volume and pages not captured.
- **Objective:** Track LEO satellites with a receiver that extracts navigation observables opportunistically, and analyse how satellite-state errors propagate to measurements and then to the receiver state.
- **Method:** Filter-based tracking initialised from two-line elements. Error-propagation analysis with derived bounds for a stationary receiver. Experiments with Orbcomm carrier phase.
- **Main result (abstract):** Using the tracked ephemeris, a stationary receiver's horizontal error fell from 13,476 m to 343 m in about six minutes. With SGP4-propagated ephemeris it fell only to 6,852 m and the filter became inconsistent.
- **Limitations, open questions:** TBD.
- **Relevance:** Establishes ephemeris error as the dominant term and already contains an error-propagation analysis. The project's "first-order bias model" must be compared with it.

### 2.3 Khairallah and Kassas, ION GNSS+ 2021 — V

- **Citation:** "Ephemeris Closed-Loop Tracking of LEO Satellites with Pseudorange and Doppler Measurements."
- **Method:** A receiver at a known position tracks the satellite ephemeris. The process-noise covariance is expressed in the satellite body frame.
- **Main result (first page):** Adding Doppler to pseudorange gives little extra reduction of the satellite position error. Localisation of an unknown receiver improves from 1,687 m with SGP4 ephemerides to 782 m with tracked ones.
- **Relevance:** Evidence on which measurement type carries orbit information.

### 2.4 Hayek, Saroufim and Kassas — V

- **Citation:** S. Hayek, J. Saroufim, Z. M. Kassas, "Analysis and Correction of LEO Satellite Propagation Errors with Application to Navigation." Venue and year not captured.
- **Method:** Maps an error in the argument of latitude to position and velocity errors in the satellite body frame. Studies an adjustment of the ephemeris epoch time.
- **Main result (abstract):** The epoch-time adjustment substantially reduces open-loop SGP4 errors, shown with orbit data transmitted by an Orbcomm satellite and with operator-published orbit data for four Starlink satellites. The text states that SGP4 propagation produces a linearly growing error in the argument of latitude.
- **Relevance:** Supports the along-track, time-growing error structure proposed in `MATHEMATICAL_MODEL_REVIEW.md` Section 5.1, and the equivalence between an along-track offset and a time shift. Also shows that public operator orbit data can serve as a reference for error statistics.

### 2.5 Saroufim, Hayek, Kozhaya and Kassas — V

- **Citation:** "Improved LEO PNT Accuracy Enabled by Long Baseline Ephemeris Corrections." Venue and year not captured.
- **Method:** A two-parameter model of the time-varying effect of ephemeris error on ranging. A stationary reference receiver estimates the parameters and sends them to the user.
- **Main result (abstract):** At one point along the orbit the ephemeris error has no effect on pseudorange, which lets a reference receiver separate timing error from ephemeris error.
- **Relevance:** Direct prior art for the reference-aided estimator reported in the 27 Oct repository, and for the radial-against-clock ambiguity in the model review. The paper groups mitigation methods into categories (closed-loop tracking, machine-learning orbit determination, and others not captured). Use that taxonomy.

### 2.6 Emenonye, Dhillon and Buehrer, arXiv:2408.16728 — V

- **Citation:** D.-R. Emenonye, H. S. Dhillon, R. M. Buehrer, "Joint 9D Receiver Localization and Ephemeris Correction with LEO and 5G Base Stations," arXiv:2408.16728 (v1 Aug 2024, v4 Feb 2025).
- **Method:** Fisher information analysis of the LEO-receiver, LEO-base-station and base-station-receiver links, transformed to receiver position, velocity, orientation and LEO position and velocity offsets. Closed-form FIM entries.
- **Main result (abstract):** Identifies minimal combinations of satellites, base stations and time slots for which the joint problem is solvable.
- **Limitations:** TBD. The setting relies on terrestrial base stations as anchors.
- **Relevance:** Closest prior art on the bound side. The thesis must state clearly how its setting differs (no terrestrial anchors, structured priors, mapping to uplink synchronisation).

### 2.7 Further entries

| Citation | Tag | Note |
|---|---|---|
| D. Wang, H. Qin, Z. Huang, "Doppler positioning of LEO satellites based on orbit error compensation and weighting," IEEE Trans. Instrum. Meas., vol. 72, 2023 | V2 | Orbit-error compensation for Doppler positioning. Read |
| M. A. Hasan et al., "A double-difference Doppler shift-based positioning framework with ephemeris error correction of LEO satellites," IEEE Systems Journal, 18(4), 2157–2168, 2024 | V2 | Differential approach. Read |
| T. Mortlock, Z. M. Kassas, "Assessing machine learning for LEO satellite orbit determination in simultaneous tracking and navigation," IEEE Aerospace Conf., 2021 | V2 | Learning-based orbit propagation. Out of scope, cite only |
| T. Reid et al., "Broadband LEO Constellations for Navigation," NAVIGATION, 2018 | P | LEO constellation navigation analysis. Chapter 2 |
| M. Psiaki, Doppler navigation from a LEO constellation, NAVIGATION, 2021 | R | Doppler-only positioning theory. Exact title to be confirmed |
| Z. Kassas et al., simultaneous tracking and navigation (STAN), 2019 | R | Joint receiver and satellite state estimation. Exact reference to be confirmed |
| Kang et al., carrier-phase bounds for LEO PNT, 2024 | R | Exact reference to be confirmed |

---

## 3. NTN positioning without GNSS, and timing advance

| Citation | Tag | Objective and method | Result seen | Relevance |
|---|---|---|---|---|
| "LEO-based Positioning: Foundations, Signal Design, and Receiver Enhancements for 6G NTN," arXiv:2410.18301. Authors not captured | V | NR-compliant simulation of positioning from LEO NTN signals, building on an earlier CRLB study by the same authors | States that through Release 19 NR-NTN requires the UE to obtain its location from GNSS | Closest work on the NR-signal side. Check its orbit-error assumptions |
| "Location-Based Timing Advance Estimation for 5G Integrated LEO Satellite Communications," arXiv:2105.03858. Authors not captured | V | Timing and frequency offsets from downlink synchronisation signals give TDOA and FDOA. Timing advance is obtained either by locating the UE (ephemeris known) or by estimating the ephemeris (UE position known) | Methods approach a constrained CRLB | Treats the two unknowns in separate scenarios, not jointly. Confirm from full text |
| "Enhancing 5G NTN VSAT RACH in GNSS-Denied Environments: A Multi-Step Single-Satellite AoA/FoA/ToA Positioning Using Levenberg–Marquardt Kalman Filtering," Sensors, 2026, doi:10.3390/s26206414 (also arXiv:2609.29164). European Commission JRC | V | Single-satellite positioning for a Ku/Ka terminal with a phased array, with an error budget, mapped to timing-advance error in random access | Reduces initial position uncertainty from tens of kilometres to a few kilometres | Most recent work on the exact use case. Published two months ago. Read in full |
| Joint clock and location estimation for NTN using Fisher analysis. Title and authors not captured (NSF public-access record 10608702) | V | Fisher and CRLB analysis, then an algorithm, for positioning in NTN without GNSS or a gNB | Mean 3D error 48 m for 2 UEs and 11 LEO satellites | Identify and read |
| Opportunistic positioning with NR-NTN SSB, arXiv:2607.00967 | P | Simulation of SSB-based positioning | TBD | Read |

---

## 4. Satellite and LEO ISAC

| Citation | Tag | Objective and method | Relevance |
|---|---|---|---|
| L. You et al., "Beam Squint-Aware Integrated Sensing and Communications for Hybrid Massive MIMO LEO Satellite Systems," IEEE JSAC, 40(10), 2994–3009, 2022, doi:10.1109/JSAC.2022.3196114 | V | Hybrid precoding with statistical CSI, energy efficiency against sensing beampattern | Shows candidate B is occupied at the satellite level |
| L. You et al., "Integrated Communications and Localization for Massive MIMO LEO Satellite Systems," arXiv:2403.07305, journal version 2024 | V | Downlink precoding trading spectral efficiency against the squared position error bound | Precedent for treating localisation as the sensing function of a LEO system. Supports the thesis framing |
| L. You et al., "Ubiquitous Integrated Sensing and Communications for Massive MIMO LEO Satellite Systems," arXiv:2407.05029 | V | Overview, challenges, open issues | Chapter 2. Lists localisation among sensing services |
| "Distributed Integrated Sensing, Localization, and Communications over LEO Satellite Constellations," arXiv:2508.11029. Authors not captured | V | Concept article on cooperative multi-satellite sensing, localisation and communication with inter-satellite links | Fallback direction, and candidate H |
| "ISAC-Enabled Non-Terrestrial Networks for 6G: Design Principles, Standardization, Performance Tradeoffs, and Use Cases," arXiv:2604.11593. Authors not captured | V | Survey with a standardisation section | States that ISAC-enabled NTN is outside the SA2 6G study scope in Release 20 |
| Movable-antenna LEO ISAC, arXiv:2511.03984 | V | Beamforming and antenna positions, SINR against position error bound | Shows continued activity in candidate B |
| Blázquez-García et al., LEO broadband passive radar, IET RSN, 2023 | P | Passive radar with LEO broadband illuminators | Sensing supporting analysis |
| Starlink-based passive radar, IEEE document 9905046, 2022 | P | TBD | Sensing supporting analysis |

---

## 5. Standards and regulation

| Item | Tag | Content | Use |
|---|---|---|---|
| 3GPP Rel-20 study item "GNSS resilient NR-NTN operation" (FS_NR_NTN_GNSS_resilient, SID RP-251933, rapporteur Thales, target completion June 2026) | V | Studies NTN operation when the UE's GNSS is unavailable or degraded. Evaluation assumes the UE pre-compensates delay and Doppler on the service link. Draft summaries for a Release 20 work item on NTN GNSS resilience were circulating in June 2026 | Main motivation for the recommended thesis. Outcome of the work-item discussion is TBD |
| 3GPP TR 38.765 (Rel-20 study, ISAC for NR) and the Rel-20 NR ISAC work item | V | Scope is base-station monostatic sensing of UAVs. A work item was approved according to two 2026 overview papers (arXiv:2610.05694, arXiv:2610.22995) | The project's background document (Sep 2026) says no normative ISAC work exists. Update it |
| "A Tale of Two Mobile Generations: 5G-Advanced and 6G in 3GPP Release 20," arXiv:2506.11828 | V | Overview of Release 20 including NTN and ISAC | Chapter 2 |
| ITU Radio Regulations Article 21, Table 21-4; Rec. ITU-R SF.1482; 47 CFR 25.208 | V | Non-GSO FSS power flux-density limits: 10.7–11.7 GHz, -126 dBW/m^2/MHz below 5 deg rising to -116 above 25 deg. 11.7–12.7 GHz: -124 to -114 | Bounds the illuminator EIRP in any sensing analysis (finding F-06) |
| SpaceX FCC earth-station filing | V | Downlink emission designator 240MD7W in 10.7–12.7 GHz | Carrier bandwidth for the EIRP check |
| 3GPP TR 38.811, TR 38.821, TR 22.837, TR 38.901; ETSI GR ISC 001–003 | P | NTN channel and solutions, ISAC use cases, channel model, ETSI ISAC reports | Chapter 2 and model parameters |
| 3GPP TS 38.133, TS 38.101-5 (NTN UE timing and frequency error requirements) | not yet consulted | Requirement values are TBD | Needed for the closed-loop analysis (finding F-09) |

---

## 6. Synchronisation-limited multistatic sensing (fallback cluster)

| Citation | Tag | Note |
|---|---|---|
| "Clock-asynchronous bistatic ISAC," arXiv:2507.09215 | P, R | Per the 11 Oct conversation: EKF for UAV bistatic ISAC estimating time offset and carrier frequency offset. Only the abstract was accessible then |
| Wu et al., survey on clock asynchronism in ISAC, IEEE SPM, 2024 | R | Exact reference to be confirmed |
| "Fronthaul-Constrained Distributed Radar Sensing," arXiv:2409.17753 | P | Pre-processing level against fronthaul rate |
| G. Krieger et al., "TanDEM-X: a satellite formation for high-resolution SAR interferometry," IEEE TGRS, 2007 | P | Flown example of a bidirectional phase-synchronisation link |

---

## 7. What the seed review shows

1. Joint estimation of receiver state and satellite orbit corrections is established (Sections 2.2, 2.3, 2.6). It is not a thesis contribution by itself.
2. Along-track error that grows with time, and its equivalence to a time shift, is documented (2.4). The project's static along-track scalar is a special case of a known model.
3. Reference-station correction over long baselines exists (2.5).
4. Positioning from NR NTN signals without GNSS, aimed at timing advance, is an active topic with work as recent as October 2026 (Section 3).
5. 3GPP studied GNSS-resilient NTN operation in Release 20 (Section 5). The standards motivation is current and specific.
6. At the satellite level, ISAC beamforming is well covered by one group (Section 4). ISAC over NTN is not in the first 6G study scope.

---

## 8. Protocol for the systematic review (to be executed in Phase 6)

**Databases:** IEEE Xplore, Google Scholar, arXiv (eess.SP, cs.IT), ION (NAVIGATION, GNSS+ proceedings), 3GPP portal (RAN1 contributions on the GNSS-resilient study), Espacenet for patents.

**Query strings (record date and hit count for each):**

1. LEO Doppler positioning ephemeris error Cramér-Rao
2. joint receiver ephemeris estimation observability LEO
3. hybrid OR Bayesian Cramér-Rao bound orbit error positioning
4. NR NTN positioning without GNSS timing advance
5. GNSS resilient NTN uplink synchronization ephemeris accuracy
6. SIB19 ephemeris accuracy validity
7. differential LEO positioning reference station ephemeris
8. LEO integrated communication localization bound
9. bistatic LEO illuminator synchronization ephemeris sensing bound

**Inclusion:** peer-reviewed or arXiv from 2018 onward, LEO downlink signals, an explicit orbit-error or clock-error treatment, or a bound for NTN positioning. **Exclusion:** GNSS-only, learning-based orbit prediction without an estimation-theoretic result, terrestrial-only ISAC.

**Record per paper:** the nine fields of the master prompt, plus a tag "read in full: yes/no" and the page of each quoted number.

**Order of reading (first twelve):** 2.1, 2.5, 2.4, 2.2, 2.6, the JRC paper of Section 3, arXiv:2410.18301, arXiv:2105.03858, Psiaki 2021, Reid et al. 2018, Liu et al. 2022, arXiv:2604.11593.

**Exit criterion:** the three gap hypotheses in `RESEARCH_GAP_ANALYSIS.md` are each marked confirmed, narrowed or refuted, with the paper and page that decides it.
