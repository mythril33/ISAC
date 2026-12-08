# THESIS_TOPIC_SELECTION.md

**Phases:** 3 and 4 · **Date:** 8 Dec 2026 · **Status:** recommendation, awaiting approval

---

## 1. Criteria and what "good" means here

The objective is a completed, defensible master's thesis by a candidate who works full time, has no laboratory, and already has a verified simulation baseline in one direction. Under that objective the ranking weights completion risk, simulation feasibility and reuse of verified assets above novelty headroom. Novelty still has a floor: the thesis needs one contribution that a literature-aware examiner accepts as incremental and new.

Ratings are the auditor's judgement, based on the audit, the seed literature review and the project's own documents. They are not measurements.

---

## 2. Candidate evaluation

| Criterion | A. LEO-ISAC-PNT (umbrella) | B. Joint beamforming / precoding | C. Delay-Doppler, OFDM / OTFS | D. Robust under ephemeris and clock errors |
|---|---|---|---|---|
| Scientific relevance | High | High | High | High. Matches the Rel-20 study on GNSS-resilient NTN |
| Novelty headroom | Low as a whole: too broad to state one claim | Low to medium. Needs a twist | Low. Very dense field | Medium, after narrowing (gap hypotheses G1, G2) |
| Literature maturity | Mixed across four sub-fields | Very mature | Very mature | Mature and dense |
| Mathematical complexity | High: four coupled models | Medium to high: SDR, non-convex extensions | Medium | Medium: Fisher information with nuisance parameters |
| Implementation complexity | High | Medium | Medium to high: full waveform chain, off-grid estimation | Low to medium |
| Simulation feasibility | Medium | High | High | High |
| Data availability | Synthetic only | Not needed | Not needed | Synthetic is sufficient. Public operator orbit data could support the error model |
| Hardware dependency | None | None | None | None |
| Computational needs | Low | Low to medium (SDP) | Low to medium | Low: full run in minutes on a laptop |
| Publication potential | Low as an umbrella | Medium | Low to medium | Medium: a conference paper is realistic |
| Thesis completion risk | **High** | Low to medium | Medium | **Low** |
| Dependency on other areas | Depends on C, D, H and edge computing | None | None | Needs only a signal-level noise model |
| Verified project assets | Concept, starter simulation | `mimo_lesson02` (one part does not reproduce) | `lesson05` only | Simulation verified in this audit. Repository with tests reported |

| Criterion | E. Geometry-aware positioning and fusion | F. CRB / FIM-based optimisation | G. Satellite ISAC with RF and payload constraints | H. Distributed / multistatic ISAC |
|---|---|---|---|---|
| Scientific relevance | Medium | High | High, and closest to the candidate's profession | High |
| Novelty headroom | Low alone | Not applicable | Medium to high: payload-realistic constraints are sparsely treated | Medium |
| Literature maturity | Mature | Mature | Sparse on the payload side | Growing. Clock-asynchronous bistatic ISAC exists |
| Mathematical complexity | Low to medium | Depends on host problem | High: per-element power, constant modulus, amplifier non-linearity make the problems non-convex | Medium: same nuisance-parameter machinery as D |
| Implementation complexity | Low | Depends | High | Low to medium |
| Simulation feasibility | High | High | Medium | High |
| Data availability | Synthetic | Synthetic | Needs credible payload parameters | Not needed |
| Hardware dependency | None | None | None | None |
| Computational needs | Low | Low to medium | Medium | Low |
| Publication potential | Low | Depends | Medium to high | Medium |
| Thesis completion risk | Low | Not applicable | **Medium to high** | Low to medium |
| Dependency on other areas | It is the toolbox of D | Needs a host problem | Builds on B | Needs clock and synchronisation models |
| Verified project assets | Same as D | Lessons 4, MIMO 2 | None | `mimo_lesson03` verified. Sensing module reported in the repository |

### Notes on individual candidates

**A** is the project's concept document. It is a research programme with six questions and eight work packages. The 12-month plan in that document already assumes two papers and four technical areas. It cannot be a master's thesis, and the master prompt's own Section 5 rules it out.

**E and F** are not topics. E is the set of tools D uses (geometry, dilution of precision, fusion of delay and Doppler). F is the method D uses (Fisher information, bounds). They are absorbed into D.

**B and C** are the safest in terms of finishing, and the weakest in terms of saying something new. The project has lesson-level code for both and nothing more. Choosing either would discard the only research-level work the project has.

**G** is the most attractive direction for this candidate in the long run, because few ISAC researchers know what a digital beamforming payload can and cannot do. It is also a new start with a hard optimisation core. It is better placed after the thesis. One part of it can be brought into D at low cost: payload realism in the parameters (flux-density-limited EIRP, satellite oscillator and timing residuals, beam dwell limiting measurement availability).

**H** shares its mathematics with D. On 11 Oct it was selected as a thesis topic and then not pursued.

---

## 3. Recommendation

### 3.1 Primary direction: D, narrowed

> **Positioning of a user terminal from LEO NTN downlink delay and Doppler under structured orbit and clock uncertainty: identifiability, hybrid Cramér-Rao bound, and the resulting uplink synchronisation accuracy.**

E and F are its tools and method. The supporting analyses are limited to two (Section 3.3).

Reasons, in order of weight:

1. **It is the only direction with verified research-level work.** The geometry, the measurement model for the matched case, the estimator and the bound were checked independently in this audit. A tested repository is reported to exist.
2. **Its main risk is known and can be tested early.** The risk is novelty, not feasibility. A three-week reading gate decides it (see `RISK_REGISTER.md`, R-01). No other candidate has a risk that can be retired that cheaply.
3. **The fallback costs little.** Direction H uses the same Fisher machinery with the unknown moved from the user to a target.
4. **The motivation is current and specific.** 3GPP studied NTN operation without GNSS in Release 20.
5. **It uses the candidate's background** in GNSS, link budgets and payload timing, without requiring a new field.

### 3.2 What the narrowing removes

Not part of the thesis: edge computing, OTFS or AFDM, beamforming optimisation, learning-based estimators, real-signal capture, dynamic users, carrier phase. Each is recorded as an optional extension in `THESIS_PROPOSAL.md` Section 8 and none is on the path to completion.

### 3.3 Why this is still an ISAC thesis

This point needs the advisor's agreement before the seminar (pending decision PD-2).

The thesis treats the communication downlink as the sensing signal. The sensed quantities are delay and Doppler, the same quantities a radar receiver estimates, and their accuracy is derived from the waveform. The estimated state is the terminal's own position and clock. The result feeds back into the communication function through uplink timing and frequency pre-compensation. Published satellite ISAC work treats localisation as a sensing service in the same way (You et al., arXiv:2403.07305 and arXiv:2407.05029).

A supporting chapter applies the same bound to a passive target in a bistatic geometry, so the thesis shows both roles of the same signal.

If the department reads ISAC strictly as radar-type sensing of non-cooperative targets, the fallback becomes the primary.

### 3.4 Fallback direction: H, narrowed

> **Bistatic localisation of a target with LEO downlink illuminators under synchronisation and orbit uncertainty: hybrid Cramér-Rao bound and synchronisation budget.**

It reuses the orbit model, the measurement generator, the nuisance-parameter Fisher engine and the Monte Carlo harness. It adds a target state, a bistatic measurement model, a detection-level link budget with compliant EIRP, and the direct-path reference. `mimo_lesson03` already implements a hybrid bound with synchronisation nuisances and was verified in this audit.

Its own main risk is the sensing link budget. With flux-density-compliant EIRP the detection range for a 10 m^2 target is a few kilometres (finding F-06), so the scenario must be chosen around large targets, long integration or large receive apertures.

### 3.5 Triggers for switching to the fallback

| Trigger | Checked at |
|---|---|
| Full-text reading shows gap hypotheses G1 and G2 are both already covered for the same model class | Literature gate, three weeks after approval |
| The advisor or department requires passive-target sensing as the core | Before the seminar abstract is submitted |
| With the nuisance set at stage N4 the position is unidentifiable for every realistic configuration and prior, leaving only a negative result | Identifiability gate, defined in the Phase 6 roadmap |

The third trigger does not force a switch. A well-characterised negative result with the conditions that restore identifiability is a valid thesis outcome. It forces a decision.

---

## 4. Objections to the recommendation

| Objection | Response |
|---|---|
| The field is crowded and one group dominates it | True. The thesis must claim a characterisation in a specific setting, not a method. The literature gate exists for this. For a master's thesis a correct and clearly positioned incremental result is sufficient |
| It is navigation, not ISAC | Addressed in Section 3.3, and it needs the advisor's agreement. The earlier review of 11 Oct recommended dropping the ISAC label from a paper for the same reason, so the concern is real |
| There is no real data | True for every candidate. The thesis states it as a limitation and uses a transparent synthetic model. Public operator orbit data is an optional way to ground the error statistics |
| The candidate's distinctive expertise is in payloads, and D does not use it fully | Partly true. Payload realism enters through parameters. Direction G is recommended as the follow-on |
| Guard-period radar was labelled the recommended main thesis candidate on 9 Nov | That label came from a prior-art screen, not from any simulation. It has no verified asset, its key claim was already weakened once (27 Sep), and it would restart the project |

---

## 5. Decision requested

Approve, modify or reject:

1. Primary direction as stated in 3.1.
2. Fallback direction as stated in 3.4.
3. The exclusions in 3.2.

The decision is recorded in `DECISION_LOG.md` as PD-1.
