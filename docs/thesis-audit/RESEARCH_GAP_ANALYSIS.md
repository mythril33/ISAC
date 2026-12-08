# RESEARCH_GAP_ANALYSIS.md

**Phase:** 3 · **Date:** 8 Dec 2026

A gap is called **established** only when the decisive papers have been read in full and do not cover it. None of the gaps below meets that standard yet. They are **hypotheses**, each with the test that would confirm or refute it. This follows from the status of `LITERATURE_REVIEW.md`, where no paper was read in full.

---

## 1. What is not a gap

These were presented, at some point in the project, as possible contributions. The seed review shows they are covered.

| Claim | Why it is not a gap | Source |
|---|---|---|
| Ephemeris error dominates LEO positioning and does not average out | Demonstrated experimentally, with error-propagation analysis | Khairallah and Kassas, IEEE TAES |
| Estimating orbit corrections together with the receiver state | Established as simultaneous tracking and navigation, and analysed with Fisher information | Kassas group; Emenonye et al., arXiv:2408.16728 |
| Along-track error as the dominant, time-growing component | Modelled and corrected through an epoch-time adjustment | Hayek, Saroufim, Kassas |
| Differential correction from a reference station | Published, including a long-baseline two-parameter model | Saroufim et al. |
| Positioning from NR NTN downlink signals for timing advance without GNSS | Several papers from 2021 to 2026 | `LITERATURE_REVIEW.md` Section 3 |
| CRB-optimal ISAC beamforming for LEO satellites | Covered for hybrid arrays, beam squint and localisation metrics | You et al., 2022 to 2024 |
| A first-order formula for the blind estimator's error | The formula is the textbook covariance of a least-squares estimator under an unmodelled random bias. It may still be useful, but it is not new mathematics | Standard estimation theory; compare with the TAES paper |

Consequence: a thesis whose stated contribution is "we jointly estimate the ephemeris and close the gap" would not survive a literature-aware examiner.

---

## 2. Gap hypotheses

### G1. Identifiability map for network-cooperative LEO positioning with a structured nuisance set

**Statement.** For a UE that positions itself from delay and Doppler of NTN downlink signals, with broadcast ephemeris and no terrestrial anchors, there is no published characterisation of when the position is identifiable jointly with a structured orbit error (radial, along-track with growth, cross-track) and per-satellite timing and frequency residuals, as a function of the number of satellites, the number of orbital planes, the window length, the measurement set and the prior quality.

**Why it may be open.** The Kassas-group work is filter-based and opportunistic (unknown signals, free-running satellite clocks). Emenonye et al. use terrestrial base stations as anchors. The NTN timing-advance papers appear to treat either the UE position or the ephemeris as known. The network-cooperative middle case, where clocks are disciplined but orbit data is imperfect, sits between these.

**Why it may be closed.** Ma et al. (arXiv:2511.06060) has "modeling, analysis" in its title and may contain exactly this. The Emenonye analysis may cover the anchor-free case as a special case.

**Decisive test.** Read Ma et al., Emenonye et al. (v4) and Saroufim et al. in full. Check for (a) a rank or observability result without anchors, (b) the three near-ambiguities listed in `MATHEMATICAL_MODEL_REVIEW.md` Section 5.3.

**Status: hypothesis. Prior probability that a usable delta remains: moderate.**

### G2. Requirement-level closed loop: from orbit-data accuracy to uplink synchronisation without GNSS

**Statement.** There is no published bound that maps broadcast-ephemeris accuracy and downlink measurement quality to the UE's uplink timing and frequency pre-compensation error, with the position error and the ephemeris error treated as correlated contributors, and compared against the NTN UE requirements per numerology.

**Why it may be open.** In GNSS-resilient operation the UE uses the same imperfect ephemeris twice: to position itself and to compute the pre-compensation. The two errors partly cancel or add depending on geometry. A treatment that carries the full covariance through to the timing-advance and Doppler error was not seen in the search results. The topic is driven by a Release 20 study that completed only in mid-2026.

**Why it may be closed.** RAN1 contributions to the study item are likely to contain evaluations of exactly this kind. The JRC paper (Oct 2026) maps position uncertainty to timing-advance error for a single satellite. arXiv:2410.18301 may include it.

**Decisive test.** Read the JRC paper and arXiv:2410.18301 in full. Sample the RAN1 contributions and the study's technical report for the evaluation methodology. Look for whether ephemeris error enters the pre-compensation directly as well as through the position.

**Status: hypothesis. Prior probability that a usable delta remains: moderate to good**, mainly because academic papers lag the standard and the correlated treatment is specific.

### G3. One bound for both roles of the same downlink: UE state and passive target state

**Statement.** The same nuisance-aware Fisher framework has not been applied to both the UE-positioning problem and the bistatic target-localisation problem for a LEO NTN downlink, showing how orbit and synchronisation errors enter each and where a direct-path reference cancels them.

**Why it may be open.** Navigation papers and passive-radar papers come from separate communities. The 27 Oct repository reportedly contains a first version (direct-path-referenced delay against absolute delay).

**Why it may be closed, or not worth claiming.** Each half is known. The combination is an organising idea more than a result. The sensing half is also limited by the link budget once the EIRP is realistic (finding F-06).

**Decisive test.** Search for bistatic or passive-radar bounds with illuminator ephemeris error (query 9 in the review protocol).

**Status: hypothesis. Useful as the framing that makes the thesis an ISAC thesis. Weak as a standalone novelty claim.**

### G4. Signal-derived measurement noise in LEO positioning bounds

**Statement.** Many LEO positioning bounds assume fixed measurement variances. Deriving them from the reference-signal structure (bandwidth, duration, C/N0 over elevation) and including the threshold effect changes which error source dominates.

**Why it matters here.** This audit showed that the project's headline ratio moves from 192 to about 1 as the assumed Doppler noise goes from 1 Hz to 1 kHz. Any statement about dominance needs this link.

**Why it may be closed.** arXiv:2410.18301 uses an NR-compliant link-level chain and probably already does this.

**Status: not a novelty claim. A validity requirement for the thesis.**

---

## 3. Gaps noted in the project but not recommended

| Gap as stated in the project | Assessment |
|---|---|
| OTFS or AFDM against OFDM for LEO ISAC (concept RQ2) | Large and active literature. No existing project code. Does not need the positioning work |
| Edge placement of the processing chain (concept RQ5) | No physical model in the project connects placement to accuracy. A separate thesis in systems optimisation |
| Phase-synchronisation limit for coherent multi-satellite sensing (MIMO Lesson 3) | Genuinely interesting. Needs an inter-satellite link phase-noise model the project does not have. Kept as an extension of the fallback |
| Guard-period radar and the other original ideas | Unrelated to the LEO line. Each would be a new start. Novelty rests on screens their own author marks as incomplete |

---

## 4. Position after this analysis

1. The defensible thesis is not "a new estimator". It is a characterisation: when the problem is identifiable, what the bound is under a justified nuisance structure, and what that means for uplink synchronisation. G1 and G2 together.
2. G2 is the more distinctive half and the one tied to a current standardisation need. G1 is the mathematical core that G2 depends on.
3. G3 supplies the ISAC framing and a supporting chapter. It should not carry the novelty claim.
4. G4 is mandatory groundwork.
5. For a master's thesis the bar is a correct, well-bounded, reproducible study with a clearly stated incremental contribution. A narrowed G1 plus G2 can meet that bar even if parts of G1 turn out to be published, provided the thesis says so and positions itself accordingly.

The literature gate that decides this is defined in `RISK_REGISTER.md` (R-01) and `DECISION_LOG.md` (pending decision PD-3).
