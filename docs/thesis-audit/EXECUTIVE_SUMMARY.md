# EXECUTIVE_SUMMARY.md

**Project:** ISAC · **Date:** 8 Dec 2026 · **Covers:** Phases 1 to 5 of the master prompt · **Status:** findings presented, waiting for approval before Phase 6

No project file was modified and no new algorithm was implemented. Numbers quoted below come from re-running the project's own scripts or from read-only probes on them (`audit_evidence/`).

---

## 1. Verdict

The project can become a completed master's thesis. The main obstacle is not technical. Three different topics carry a "main thesis candidate" label, the most mature work is stored outside the project, and the headline result rests on assumptions that were never justified. One direction has verified research-level work behind it, and the recommendation is to commit to it, narrow it and freeze the scope.

---

## 2. What was audited

36 files, 472 kB: 28 documents and 8 Python scripts (1,383 lines). No version history, tests, dependency file or stored results.

| Result | Detail |
|---|---|
| All 8 scripts run and reproduce the numbers quoted in the documents | One exception: a high-SINR row in `mimo_lesson02` changes with the solver version |
| LEO simulation core verified independently | Orbit speed, frame conversion, Jacobians against finite differences, RMSE/CRB = 0.999 to 1.046 over 400 runs |
| Course mathematics spot-checked | Ten closed-form checks, nine agree |
| Not auditable | The `leopnt` repository and paper draft (27 Oct), the harness (23 Oct), the review report (11 Oct), the waveform study (8 Oct). None is in the project store |

---

## 3. Findings that change conclusions

| # | Finding | Evidence |
|---|---|---|
| 1 | Three "main" thesis topics are on record within one month, with no decision log | Synchronisation in multistatic ISAC (11 Oct), `leopnt` (11 and 27 Oct), guard-period radar (Plan 01, 9 Nov) |
| 2 | "Ephemeris error makes positioning about 100 times worse" depends on an assumed 1 Hz Doppler noise | Ratio is 192 at 1 Hz, 19 at 10 Hz, 2.3 at 100 Hz, about 1 at 1 kHz |
| 3 | The clock model is inconsistent: constant bias with non-zero drift | With a consistent truth the 300 s error rises from 0.15 m to 3.28 m |
| 4 | The orbit-error model is one static along-track scalar per satellite | Under it the joint problem is full rank almost by construction, so the result does not transfer to realistic errors |
| 5 | The sensing link budget uses 55 dBW EIRP, about 19 dB above the Article 21 flux-density limit for this band | Detection ranges fall from 41 km and 129 km to 4.5 km and 14 km |
| 6 | The core idea is published prior art and the field is dense | Kassas group, Emenonye et al., Ma et al. (arXiv:2511.06060). No paper has been read in full |
| 7 | The course diagnostics and gates were never answered | The candidate's command of the theory is not evidenced |

A positive result of the audit: a first-order formula for the error of the ephemeris-blind estimator predicts the Monte Carlo result within 7 %, and under the simplified model the achievable bound lies well below the blind error (for example 3.65 m against 93 m, Doppler only, 60 s). The baseline is sound enough to build on once the model defects are fixed.

---

## 4. Recommendation

**Primary direction.** Positioning of a user terminal from LEO NTN downlink delay and Doppler under structured orbit and clock uncertainty: identifiability, hybrid Cramér-Rao bound, and the resulting uplink synchronisation accuracy.

- One research question, one system model, one mathematical problem (estimation with random nuisance parameters), one method (hybrid bound validated by a model-aware estimator).
- Two supporting analyses only: the closed loop to uplink timing and frequency pre-compensation, and the same bound applied to a passive target.
- The claimed contribution is a characterisation, not a new estimator.
- Motivation is current: 3GPP studied GNSS-resilient NR-NTN operation in Release 20.

**Fallback direction.** Bistatic target localisation with LEO downlink illuminators under synchronisation and orbit uncertainty. It reuses the same Fisher machinery and most of the code.

**Out of scope.** Edge computing, OTFS or AFDM, beamforming optimisation, learning-based methods, and plans 01 to 07.

**Why this one.** It is the only direction with verified research-level work, its main risk (novelty) can be tested in three weeks of reading, and the fallback is cheap. Candidates B and C are safer to finish but would discard that work for low novelty. Candidate G fits the candidate's payload expertise best and is recommended as the follow-on, not as the thesis.

---

## 5. Top risks

| Rank | Risk | Control |
|---|---|---|
| 1 | Scope creep and topic drift | Scope freeze and decision log |
| 2 | Novelty already published | Literature gate before new code |
| 3 | Unverified citations and AI-generated material | Read-before-cite rule, institutional policy check, hand derivations |
| 4 | Positioning not accepted as ISAC | One question to the advisor; fallback ready |
| 5 | Measurement noise not credible | Derive from the reference signal and link budget |
| 6 | Identifiability collapses under realistic nuisances | Staged nuisance model; a boundary result is still a result |

---

## 6. Decisions and inputs required before Phase 6

| ID | Required | From |
|---|---|---|
| PD-1 | Approve, modify or reject the direction, the fallback and the exclusions | Candidate with advisor |
| PD-2 | Is terminal positioning from the communication downlink acceptable as an ISAC thesis? | Advisor |
| PD-3 | Accept the literature gate: no new simulation code until the twelve priority papers are read | Candidate |
| PD-4 | Upload `leopnt.zip`, the harness and the 11 Oct report so they can be audited and one code base chosen | Candidate |
| OI-01, OI-02 | Seminar date, thesis deadline, weekly hours, university regulations and template | Candidate |
| OI-05 | Institutional policy on AI assistance | Candidate |

---

## 7. Document set

| # | Document | Status |
|---|---|---|
| 1 | EXECUTIVE_SUMMARY.md | Delivered |
| 2 | PROJECT_AUDIT.md | Delivered |
| 3 | RESEARCH_HISTORY.md | Delivered |
| 4 | CURRENT_ARCHITECTURE.md | Delivered |
| 5 | MATHEMATICAL_MODEL_REVIEW.md | Delivered |
| 6 | LITERATURE_REVIEW.md | Delivered as a seed review. Systematic review is a Phase 6 task |
| 7 | RESEARCH_GAP_ANALYSIS.md | Delivered. All gaps are hypotheses until the reading is done |
| 8 | THESIS_TOPIC_SELECTION.md | Delivered |
| 9 | THESIS_PROPOSAL.md | Delivered, version 0.1 |
| 10 | PRELIMINARY_SEMINAR_OUTLINE.md | Deferred to Phase 7 |
| 11 | TECHNICAL_ROADMAP.md | Deferred to Phase 6 |
| 12 | RISK_REGISTER.md | Delivered, version 0.1, deadlines relative to approval |
| 13 | VERIFICATION_AND_VALIDATION_PLAN.md | Deferred to Phase 6 |
| 14 | OPEN_ISSUES.md | Delivered |
| 15 | DECISION_LOG.md | Delivered |
| — | `audit_evidence/` | Four probe scripts and two run logs |

Suggested reading order: this summary, `THESIS_TOPIC_SELECTION.md`, `THESIS_PROPOSAL.md`, `DECISION_LOG.md` Section 3, then `PROJECT_AUDIT.md` for the evidence.

---

## 8. Limits of this audit

1. It covers the project store only. The later repository may already fix some defects listed here.
2. Literature entries were built from abstracts and search snippets. No novelty statement in this document set is established.
3. The eleven course documents were checked through their code and closed forms, not derivation by derivation.
4. Ratings in the topic evaluation are judgements, not measurements.
