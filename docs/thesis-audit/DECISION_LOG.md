# DECISION_LOG.md

**Date opened:** 8 Dec 2026

Rules for this log, proposed for adoption with PD-1:

1. Every change of topic, scope, model or baseline gets an entry before work starts.
2. An entry states the decision, the alternatives, the reason, the cost and what it replaces.
3. Entries are never edited. A reversal is a new entry that refers to the old one.

---

## 1. Decisions reconstructed from the record

These were not logged when they were made. Source is a project file (F) or a conversation summary (R).

| ID | Date | Decision | Reason on record | Src | Still in force? |
|---|---|---|---|---|---|
| H-01 | 23 Sep | Four of eleven original ideas dropped | Prior art found | F | Yes |
| H-02 | 23 Sep | Guard-period radar recommended as the thesis idea among the original ideas | Deepest prior-art screen, physics plausible | F | Superseded if PD-1 is approved |
| H-03 | 23 Sep | LEO concept: suggested thread RQ3 + RQ1, then RQ5, with sensing as an extension | Well-posed, real data exists | F | Partly. The edge question (RQ5) is proposed for removal |
| H-04 | 24 Sep | Simulation in Python with numpy only, no laboratory | Free, reproducible | F | Yes |
| H-05 | 26 Sep | Project `leopnt`: ephemeris-robust positioning chosen from the twelve areas of the feasibility guide | Reuses the candidate's background, partly de-risked by the starter simulation | F | Yes, with a narrower claim |
| H-06 | 27 Sep | "Firmware-only" claim for guard-period radar withdrawn | Found too strong on review | R | Yes |
| H-07 | 8 Oct | Waveform study decisions D1 (CP-OFDM baseline), D2 (regenerate the decoded frame as sensing reference), D3 (120 kHz spacing) | Target-deck analysis | R | Relevant only to supporting analysis S2 |
| H-08 | 11 Oct | Synchronisation-error estimation in multistatic ISAC selected as thesis topic | Fit with background, simulation-only | R | **Unclear.** No later work refers to it |
| H-09 | 11 Oct | Finish `leopnt` first and bring it to preprint readiness | Establish a reference point before starting new work | R | Yes |
| H-10 | 11 Oct | Recommendation: narrow the claim to the correlation structure of orbit errors; drop "ISAC" and "edge" from the paper framing | Joint estimation and covariance-weighted estimation are equivalent under linearisation | R | Adopted in substance by this audit, except that an ISAC framing is retained for the thesis with a stated argument |
| H-11 | 23 Oct | Harness with physics oracles, claim ledger and approval gates | Risk of plausible but wrong simulation results | R | Principle retained. Implementation status unknown |
| H-12 | 27 Oct | Novelty statement: joint estimation is not claimed as new; systematic review required before any claim | Prior work identified | R | Yes |
| H-13 | 9 Nov | Plans 01 to 08 written; Plan 01 labelled recommended main thesis candidate, Plan 08 main project candidate | Not recorded | F | **Conflicts with H-08 and H-09.** Resolved by PD-1 |

Observation: H-08, H-09 and H-13 name three different main topics within one month.

---

## 2. Decisions taken in this audit

These concern the audit itself and required no approval.

| ID | Date | Decision | Reason |
|---|---|---|---|
| A-01 | 8 Dec | No project file modified. All checks on copies | Master prompt Section 2 |
| A-02 | 8 Dec | Artefacts outside the directory classified UNVERIFIED, not assumed correct | They could not be inspected |
| A-03 | 8 Dec | Diagnostic probes (noise sweep, clock consistency, rank of an augmented information matrix, link-budget check) run on the unmodified simulation | Needed to judge dead-end risk before recommending a direction. They are audit evidence, not project results |
| A-04 | 8 Dec | Phases 1 to 5 delivered. Three documents deferred to Phases 6 and 7: `TECHNICAL_ROADMAP.md`, `VERIFICATION_AND_VALIDATION_PLAN.md`, `PRELIMINARY_SEMINAR_OUTLINE.md` | Master prompt Section 14. They depend on the approved direction and on the calendar |
| A-05 | 8 Dec | An initial `RISK_REGISTER.md` delivered now, with deadlines relative to the approval date | Risk is an input to the direction decision |
| A-06 | 8 Dec | Documents written in English | The master prompt and its required file names are in English. A Turkish version can be produced on request |
| A-07 | 8 Dec | `EXECUTIVE_SUMMARY.md` delivered in a follow-up step on the same day. Until then the Phase 1 to 5 delivery noted in A-04 was incomplete by that one document | The first delivery was interrupted before the summary was written |
| A-08 | 8 Dec | The audit document set, the audit evidence and the master prompt pushed to `github.com/mythril33/ISAC` under `docs/`. The original project files (lessons, plans, simulation) were not pushed | Requested by the candidate. The repository is public, and the project files were not part of the request |
| A-09 | 8 Dec | A conditional work plan created at the candidate's request before PD-1 to PD-4 were answered: `PLAN.md` v0.1 in the repository, plus 30 GitHub issues in 8 milestones. It assumes PD-1 is approved as proposed, keeps the pending decisions as its first milestone, and does not replace the Phase 6 documents | The candidate asked for a plan. Calendar inputs (OI-01) are still missing, so dates are relative to T0 and durations assume about 10 hours per week |
| A-10 | 8 Dec | Plan and issues written in Turkish. Audit documents remain in English | Working language of the candidate. Identifiers (PD, OI, F, R, G) are shared |
| A-11 | 8 Dec | The identifiability gate in the plan (issue 19) is evaluated at nuisance stage N3, the last stage of the minimum viable thesis. `THESIS_TOPIC_SELECTION.md` Section 3.5 names stage N4, which is optional in `THESIS_PROPOSAL.md` Section 8 | Removes an inconsistency between the two documents without editing either |

---

## 3. Pending decisions

Each needs an explicit answer. Phase 6 does not start until PD-1 to PD-4 are answered.

### PD-1 Thesis direction and scope freeze
- **Proposal:** Primary direction D narrowed, fallback H narrowed, exclusions as listed (`THESIS_TOPIC_SELECTION.md` Sections 3.1, 3.2, 3.4). Plans 01 to 07 archived. Edge computing, OTFS, beamforming optimisation and learning-based methods out of scope.
- **Alternatives:** (a) swap primary and fallback; (b) choose B or C for lowest completion risk and accept low novelty; (c) choose G and accept a restart.
- **Cost of the proposal:** the eight plans and the concept's edge and waveform questions are not pursued within the thesis.
- **Decided by:** candidate, with the advisor.

### PD-2 Framing as ISAC
- **Proposal:** Ask the advisor whether terminal positioning from the communication downlink, with a supporting chapter on the passive-target dual, is acceptable as an ISAC thesis.
- **If no:** the fallback becomes the primary.
- **Decided by:** advisor.

### PD-3 Literature gate
- **Proposal:** No new simulation code until the twelve priority papers are read in full and each gap hypothesis is marked confirmed, narrowed or refuted. Target three weeks after approval.
- **Alternative:** start model corrections in parallel. This is acceptable for defect fixes (clock model, noise model) because they are needed under every outcome.
- **Decided by:** candidate.

### PD-4 Canonical code base
- **Proposal:** Upload the 27 Oct repository and the 23 Oct harness. Audit the repository with the method used here. If it passes, it becomes the single code base and the harness oracles are merged into its tests. If it cannot be recovered, rebuild from the audited starter script.
- **Decided by:** candidate, after the audit result.

### PD-5 Primary band and scenario
- **Proposal:** S-band NTN as the primary scenario, Ku-band as a sensitivity case. Number of visible satellites treated as a variable from 1 to 18.
- **Alternative:** keep Ku-band with a megaconstellation as primary, which matches the existing code but is further from the NTN terminal use case.
- **Decided by:** candidate, with the advisor. Can wait until Phase 6.

### PD-6 Adoption of the logging rules in this document
- **Decided by:** candidate.

---

## 4. Decisions after the audit

Opened 9 Dec 2026. On that day the candidate answered PD-1, PD-4 and OI-01, and approved a work plan that also settles PD-3, PD-6 and issue #5. Each entry follows rule 2 above. The prefix `DEC-` is used because `D01…` already numbers documents in `PROJECT_AUDIT.md` and `K1…` numbers the gates in `PLAN.md`.

### DEC-01 — PD-1 approved conditionally; T0 = 9 Dec 2026

- **Decision:** Primary direction D, narrowed, is the working direction: terminal positioning from LEO NTN downlink delay and Doppler under orbit and clock uncertainty, studied through identifiability, a hybrid CRB and GNSS-free uplink synchronisation accuracy. Fallback H, narrowed: bistatic target localisation with LEO illuminators. Out of scope: edge computing, OTFS/AFDM, beamforming optimisation, learning-based methods. Plans 01 to 07 are archived. T0 = 9 Dec 2026.
- **Condition:** The direction becomes final only when the advisor answers PD-2 favourably and the literature gate K2 (#10) passes. If either fails, a switch to the fallback needs its own entry.
- **Alternatives:** Unconditional approval now. Making the fallback primary. Deferring the decision until more literature evidence is in. Alternatives (a) to (c) under PD-1 in Section 3 were not chosen.
- **Reason:** Direction-independent work can start now, while the framing risk (R-02) and the novelty risk (R-01) are settled by the advisor and by the literature gate.
- **Cost:** The eight plans and the concept's edge and waveform questions are not pursued. A negative PD-2 or K2 outcome costs the direction-specific work done after T0; DEC-04 limits that work until K2.
- **Replaces:** H-02, H-08 and H-13 as statements of the thesis topic. Settles, conditionally, the conflict noted after H-13.

### DEC-02 — PD-4: clean rebuild of the code base

- **Decision:** The simulation is rebuilt from the model definitions in `MATHEMATICAL_MODEL_REVIEW.md` and `THESIS_PROPOSAL.md`, with tests written alongside the code. No earlier code is used: not the starter script `claude_leo_isac_pnt_edge_sim.py`, not the 27 Oct `leopnt` repository, not the 23 Oct harness. The numbers in `audit_evidence/audit_probe_log.txt` and `audit_evidence/original_scripts_rerun_log.txt` become acceptance targets: exact for deterministic quantities, within a stated tolerance otherwise. Issue #11 (audit of `leopnt`) is not planned.
- **Alternatives:** Upload the 27 Oct repository and audit it first (the PD-4 proposal). Defer the code decision until after K2.
- **Reason:** The earlier files are not in the repository. A clean rebuild with physics tests gives one canonical, reproducible code base, and the audit numbers still allow a check against the old behaviour.
- **Cost:** The 27 Oct work (a reference-aided estimator and a reported first version of G3) stays unaudited and unused. The old code's conventions (Walker phasing, satellite indexing, mask angle) must be recovered from the audit numbers.
- **Replaces:** The PD-4 proposal. H-09 ("finish `leopnt` first") no longer applies.

### DEC-03 — OI-01 working assumption: about 10 hours per week, no fixed dates

- **Decision:** Durations in `PLAN.md` keep the assumption of about 10 hours per week. Dates are counted from T0 (DEC-01); the estimated end is T0 + 24 weeks, 26 May 2027. The plan is rescaled when the seminar and submission dates are known (#3).
- **Alternatives:** About 20 hours per week. Fixed dates.
- **Reason:** No calendar input exists yet.
- **Cost:** Absolute dates are estimates and may move.
- **Replaces:** Nothing.

### DEC-04 — PD-3: literature gate kept, with an exception for direction-independent work

- **Decision:** No thesis-specific orbit-error model (stage N2 onward), no hybrid-bound claim and no contribution statement before the literature gate K2 (#10). Exception: direction-independent infrastructure (orbit and geometry, measurement generator, Fisher engine, Monte Carlo harness), the defect fixes #13 and #14, and the N0/N1 reproduction may proceed before K2.
- **Alternatives:** A strict gate with no code before K2. No gate.
- **Reason:** `PLAN.md` Section 7: the fallback direction uses the same infrastructure, so this work survives a change of direction.
- **Cost:** Some code may need adapting if K2 narrows the problem.
- **Replaces:** The PD-3 proposal and the rule in `PLAN.md` v0.1, Section 1.

### DEC-05 — PD-6: logging rules adopted

- **Decision:** The three rules at the top of this log are adopted.
- **Reason:** They were already followed. Adoption makes them binding.
- **Cost:** None.
- **Replaces:** Nothing.

### DEC-06 — Issue #5: repository visibility

- **Decision:** The repository stays public for now. Personal data and the candidate's private meeting-preparation note are never committed. The question is asked again before thesis writing (M7), or earlier if the advisor asks.
- **Alternatives:** Make the repository private now. Keep code in a separate private repository.
- **Reason:** Everything already in the repository is public, and the new material is of the same kind.
- **Cost:** Drafts and code are visible to anyone until the decision is revisited.
- **Replaces:** Nothing.

### DEC-07 — PD-2 still open; advisor meeting package prepared

- **Decision:** PD-2 stays open. An advisor-facing summary (`docs/danisman/DANISMAN_OZETI.md`, Turkish) and a meeting record form (`docs/danisman/GORUSME_KAYIT_FORMU.md`) are prepared. The advisor's answers will be logged as a new entry.
- **Reason:** The candidate asked for a document to take to the advisor.
- **Cost:** None.
- **Replaces:** Nothing.
