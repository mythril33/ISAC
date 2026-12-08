# RESEARCH_HISTORY.md

**Phase:** 2 (reconstruct the research history) · **Date:** 8 Dec 2026

Sources: dated headers of the 36 project files, and the summaries of the ten conversations recorded in this project. There is no version-control history in the directory. Each statement below is tagged:

- **[F]** fact, read directly from a project file or reproduced in this audit
- **[R]** reported in a conversation summary, artefact not available for inspection
- **[I]** interpretation by the auditor

---

## 1. Original objective

**[F]** The project profile states the goal as: learn ISAC and ISCC from fundamentals, assuming an RF and satellite-payload background, then pick a feasible research problem for a thesis, paper, simulation study or implementation project.

**[F]** The course documents state the same thing in their headers: a staged course with diagnostics and gates, pitched at a GEO payload and GNSS engineer.

**[I]** The project therefore started as a learning programme, not as a thesis. The thesis objective was added later, and the directory still has the shape of a learning archive: lessons, idea lists and plans, with one starter simulation.

---

## 2. Chronology

| Date (2026) | Event | Tag | Output |
|---|---|---|---|
| 22 Sep | Technical guide on integrated sensing, communication and computation | R | Chat only |
| 23 Sep | Course Session 01 (diagnostic + Lesson 1), Session 02 (MIMO-ISAC), Session 03 (Lesson 2), Session 04 (Lesson 3), beamforming Lesson 1, MIMO Lessons 2 and 3. Several were produced by scheduled runs with nobody present | F | Nine documents, six scripts |
| 23 Sep | Background study "ISAC and 6G's network as a sensor", plus two Turkish explainer notes | F | Three documents |
| 23 Sep | Eleven original ideas generated and screened against prior art. Seven kept, four dropped. Guard-period radar recommended | F | `isac-original-ideas-prior-art-checked.md` |
| 23 Sep | LEO + ISAC + PNT + edge research concept (5W1H), six research questions, eight work packages | F | `leo-isac-pnt-edge-research-concept.md` |
| Sep (undated) | Thesis-topic list for channel and target estimation. No-lab feasibility guide | F | Two documents |
| 24 Sep | Starter simulation and Python research plan. First numerical results (E1, E2, E3, E5, E6). Course Session 05 with the Stage 1 gate | F | `leo_isac_pnt_edge_sim.py`, plan, session document |
| 25 Sep | Course Session 06 (radar equation, range estimation) | F | Document and script |
| 26 Sep | `leopnt` structure proposal: "ephemeris-robust LEO ISAC positioning", 16-week roadmap, stubs only | F | Proposal. The scaffold itself is not in the directory |
| 27 Sep | Draft e-mail to the thesis advisor listing topic clusters. Review of a revised topic document: the "firmware-only" claim for guard-period radar was withdrawn and novelty claims for two ideas were narrowed | R | Chat only. Advisor's reply unknown |
| 8 Oct | Waveform "design studio" for a LEO Ku downlink used as a bistatic illuminator. Decisions D1 (CP-OFDM), D2 (regenerate the decoded frame as reference), D3 (120 kHz spacing). The 10 m^2, 50 m/s, 1 km baseline target was found optimistic | R | Two scripts and an interactive explorer, not in the directory |
| 11 Oct | Topic discussion: synchronisation-error estimation in multistatic ISAC selected from four options | R | Chat only |
| 11 Oct | Decision to finish `leopnt` and bring it to preprint readiness. An extended research task produced an audit, a hybrid CRB derivation and draft modules. It had no access to the project files and ran no code. It recommended narrowing the claim to the correlation structure of ephemeris errors, and dropping the "ISAC" and "edge" framing from the paper | R | Report, not in the directory |
| 13 Oct | 36-slide Turkish presentation of all topics studied | R | Published deck |
| 23 Oct | "Harness engineering" plan and v0 implementation: modular port, 9 of 14 physics oracles passing, claim ledger, approval gates. Reported result: a 100 m along-track error inflates the 3D error by about 165 times. The oracles caught a Jacobian sign error introduced in the port | R | `leopnt_harness_v0.zip`, not in the directory |
| 27 Oct | Full `leopnt` repository: baseline, augmented MAP, reference-aided estimators, experiments E01 to E06, 28 tests, 7-page paper (PDF and DOCX), documentation set. Explicit statement that the core idea is not new and that several cited papers had not been read | R | `leopnt.zip`, not in the directory |
| 9 Nov | Eight Turkish research plans (Plan 01 to 08) and a glossary. Plan 01 (guard-period radar) is labelled recommended main thesis candidate. Plan 08 (LEO) is labelled main project candidate | F | Nine documents |
| 8 Dec | This audit | F | This document set |

---

## 3. Questions investigated, and with what result

| Question | Evidence level | Result |
|---|---|---|
| Can a LEO downlink position a static user from Doppler, or Doppler + delay? | Simulated, verified for the matched model in this audit | Yes. Sub-metre to metre bounds with about 18 satellites, under optimistic noise |
| What does an along-track ephemeris error do? | Simulated, verified here including a first-order prediction | Error is linear in the ephemeris error and does not average out with time |
| Can joint estimation remove that error? | Reported for the 27 Oct repository. A rank and bound probe in this audit supports it for the simplified model only | Open for realistic error models |
| Is bistatic sensing with a LEO illuminator feasible? | First-order link budget | The documented ranges are too large by roughly a factor of nine because of the EIRP assumption (audit finding F-06). The 8 Oct study independently found the baseline target optimistic |
| How accurate must positioning be for NTN uplink synchronisation? | Sketch only | Not yet tied to the 3GPP requirement |
| Where should processing be split between satellite and ground? | Toy model | No usable result |
| Guard-period radar and six other original ideas | First-order physics and a prior-art screen | Plans exist, no simulation |

---

## 4. Approaches abandoned or superseded

| Item | Status | Reason on record |
|---|---|---|
| Track handover, CFR-residual radar, DPD-receiver radar, polarimetric weather radar | Dropped, 23 Sep | Prior art found [F] |
| "Firmware-only" claim for guard-period radar | Withdrawn, 27 Sep | Found too strong on review [R] |
| "ISAC" and "edge" framing for the leopnt paper | Recommended for removal, 11 Oct | Neither affects estimation accuracy as scoped [R] |
| Original 10 m^2 sensing target baseline | Found optimistic, 8 Oct | Target-deck sweep [R] |
| Synchronisation-error multistatic topic | Selected 11 Oct, then no further work on record | No reason recorded [I]: displaced by the leopnt work the same day |
| Harness v0 code line | Possibly superseded by the 27 Oct repository | Not recorded. Open issue |

**[I]** Nothing was abandoned because of a technical dead end. Directions were displaced by newer ones. The pattern is topic drift, not failure.

---

## 5. Unresolved items inherited by this audit

1. Which topic is the thesis. Three candidates carry a "main" label (finding F-02).
2. Whether the advisor replied to the 27 Sep e-mail, and what the department accepts as an ISAC thesis.
3. Whether the 27 Oct repository already fixes the modelling defects found here (F-04, F-05).
4. The systematic literature review that the 27 Oct work itself listed as a precondition for any novelty claim.
5. Realistic values for measurement noise and ephemeris error statistics.
6. The course diagnostics and the Stage 1 gate, which were never answered.

---

## 6. Technical maturity

| Element | Maturity |
|---|---|
| Understanding of ISAC fundamentals | Documented by lessons with verified code. The learner's own mastery is not evidenced, because no check was answered |
| LEO positioning baseline (geometry, measurement model, WLS, CRB) | Verified in this audit for the matched model. Roughly roadmap Stage 4 |
| Ephemeris-robust estimation | Reported as implemented and tested. Unverified here |
| Realistic impairments | Not present in the audited code. Stage 7 not started |
| Literature review | Seed level. Not systematic |
| Thesis text, seminar material | A paper draft is reported. No thesis outline or seminar material in the directory |

**[I]** In terms of the master prompt's ten stages, the audited directory sits at Stage 3 to 4 with Stage 5 partly done in the starter script. The unverified repository may be at Stage 5 to 6 for the simplified model.
