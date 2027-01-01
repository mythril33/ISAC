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

Entries DEC-08 to DEC-13 were taken on 9 and 10 Dec 2026, after a four-lens review of the two advisor documents (128 findings: 22 high, 55 medium, 51 low). The candidate answered each question separately.

### DEC-08 — Authorship wording: the work is described as joint, with who did what

- **Decision:** Every document that describes this project says that the candidate and the AI assistant carry it out jointly, and states who did what. The assistant ran the December audit, wrote the N0 code core, did the literature pre-reading and drafted the advisor documents. The direction was proposed by that audit. The candidate approved it conditionally (DEC-01), took every decision in this log and directed and approved the work. In the meeting the candidate says "we did" and gives this split when asked. Full-text reading, the core derivations and the interpretation of results remain the candidate's work, done with the assistant's help.
- **Alternatives:** Keep the first-person wording of the first draft of the preparation note. Describe the assistant only as a tool.
- **Reason:** The first draft of the preparation note told the audit, the code and the reading in the candidate's voice ("I did"). The candidate asked for this to be corrected. It also bears on R-08 and on the AI-policy question to the advisor.
- **Cost:** None in weeks. The advisor sees the real division of work before answering the AI-policy question.
- **Replaces:** Nothing.

### DEC-09 — Contribution: three working targets, two possible extensions kept open

- **Decision:** Until K2 the documents list three targets, not a contribution statement. (1) A conditioning map for a terminal of unknown position under structured orbit and clock uncertainty. (2) The hybrid CRB of the position in that setting, and a Monte Carlo demonstration that a model-aware estimator reaches it. (3) The propagation of position, clock and orbit error into the uplink pre-compensation error, its comparison with the 3GPP requirements, and the test of H4. Target (3) is the main one. Two extensions stay open and unscheduled: bounds on network-side verification of the UE location (TS 38.300 clause 16.14.10), and detection of GNSS spoofing with NTN signals. The perfect-ephemeris CRB and the estimator are validation tools, not contributions.
- **Alternatives:** Three targets only. The uplink target only. Three targets plus one extension fixed now.
- **Reason:** The candidate chose to keep all options open until the advisor meeting and K2. DEC-04 already forbids a contribution statement before K2.
- **Cost:** Each extension is estimated at 2 to 3 weeks and lies outside the minimum thesis. The novelty of neither has been scanned. Adding one needs its own entry, with the task it displaces (R-07).
- **Replaces:** Nothing.

### DEC-10 — Minimum thesis tests H1 and H4; the N4–N5 question goes to the advisor

- **Decision:** The minimum thesis covers nuisance stages N0 to N3 and tests H1 and H4. H2 needs N5 (per-satellite frequency offset) and H3 needs N4 (per-satellite time offset). Both stay optional, with #25. Whether N4 and N5 enter the minimum thesis is put to the advisor (question 2 of `docs/danisman/DANISMAN_OZETI.md`). Until the answer, the minimum thesis treats satellite clocks as known.
- **Alternatives:** Move N4 and N5 into the minimum thesis now (about 2 weeks). Move only N4 (about 1 week).
- **Reason:** `PLAN.md` v0.2 gave "H1–H3 tested" as the M3 acceptance criterion while N4 and N5 were optional, so the minimum thesis could not test H2 and H3. The candidate chose to ask the advisor.
- **Cost:** None now. If the advisor asks for N4 and N5, 1 to 2 weeks are added.
- **Replaces:** The M3 acceptance criterion "H1–H3 tested" in `PLAN.md` v0.2.

### DEC-11 — Timeline stated as a range: 24 to 30 weeks

- **Decision:** The duration of the minimum thesis is stated as 24 to 30 weeks from T0, with an estimated end between 26 May and 7 July 2027. The 24-week figure holds only if M0, M1 and M2 run in parallel during the first three weeks; the milestone durations add up to 27 to 32 weeks. The assumption of about 10 hours per week (DEC-03) stands. The plan is rescaled when the submission date is known (#3).
- **Alternatives:** Keep 24 weeks and shrink the minimum thesis. Keep 24 weeks and work about 15 hours per week for the first six weeks. Give both figures to the advisor and decide after the meeting.
- **Reason:** The document review found that the single 24-week figure was optimistic.
- **Cost:** The estimated end moves by up to six weeks.
- **Replaces:** The end date in DEC-03 ("T0 + 24 weeks, 26 May 2027").

### DEC-12 — Advisor summary restructured; the preparation note stays out of the repository

- **Decision:** The advisor summary has a main text of at most five pages (four in the version of 10 Dec 2026): decisions and questions first, then topic, problem, question and hypotheses, method, ISAC framing with options A, B and C, novelty status, and plan. Method details, requirements and the novelty table, the audit of the earlier work, risks and gates, and terms and sources move to appendices A to E. Nothing was deleted. The repository copy is `docs/danisman/DANISMAN_OZETI.md`. The candidate's preparation note is not committed (DEC-06).
- **Alternatives:** Keep the ten-page main text. Keep the risk table or the audit summary in the main text.
- **Reason:** The review measured the main text at ten pages against a target of five. Each high and medium finding was checked against its source, or by computation, before it was applied; findings the sources did not support were not applied. About 20 low-severity style findings in the preparation note were left as they are.
- **Cost:** None.
- **Replaces:** Nothing.

### DEC-13 — H4 is an open question; a one-off check is recorded as first evidence

- **Decision:** H4 is presented as a question whose direction is not known, not as an expected result. In S1 (#23) the self-positioning terminal is compared with a terminal that knows its position, and the delay error is reported as two terms: the clock-bias estimation error and the post-fit residual of the serving satellite. No further H4 analysis is done before K2.
- **Alternatives:** Rewrite H4 in two parts (the component of the orbit error common to all satellites cancels, the independent component does not). Extend the check before the advisor meeting (one to four satellites, multiple epochs, Doppler). Ask the advisor.
- **Reason:** The error of the delay that the terminal computes for the serving satellite is the sum of two terms: the clock-bias estimation error and, with opposite sign, the post-fit residual of that satellite. A one-off check (`docs/danisman/h4_mekanizma_denemesi.py`; output in `h4_mekanizma_ciktisi.txt`; not thesis code) used the simplest model: one epoch, pseudorange only, no noise, 18 satellites at 550 km, mask 20 degrees, 100 m error, RMS over 2000 random geometries. Results, as position error / delay error of the self-positioning terminal / delay error of a terminal that knows its position: all satellites shifted by the same vector, 100 m / 0 m / 58 m; the same amount added to every range, 0 m / 100 m / 100 m; independent along-track errors, 86 m / 65 m / 27 m. H4 therefore holds for a common shift and fails for independent errors in this model. The candidate chose to keep H4 as an open question. Extending the check would be thesis-specific analysis before K2 (DEC-04).
- **Cost:** The hypothesis that the documents call the most distinctive may turn out false for realistic ephemeris errors. Target (3) of DEC-09 keeps its value either way, because it reports the propagated error.
- **Replaces:** The sentence "No computation supports it yet" after H4 in `THESIS_PROPOSAL.md`. The text of H4 is unchanged; a rewrite, if any, is decided at K2.

### DEC-14 — Monte Carlo acceptance rule for the M2 baseline, fixed before the runs

- **Decision:** The rule below is fixed before any result of the new baseline is produced.
  - **Runs:** 4000 per row for matched-model rows; 2000 per row for rows of the ephemeris-blind estimator.
  - **Streams:** base seed 20261210, which no earlier run or prototype used. Each acceptance row has its own independent streams, and run `i` depends only on the seed, the row name and `i`. Common random numbers are used only between estimators inside one row.
  - **Ratio:** a row passes if the 95 % confidence interval of RMSE / bound lies inside 0.95 to 1.05. For the blind estimator the bound is the first-order mismatch covariance and the band is 0.90 to 1.10. The standard error is ratio / sqrt(2 ν N), with ν = tr(P)² / tr(P²) of the predicted position covariance P; the empirical standard error is printed beside it.
  - **Consistency tests (matched rows):** mean NEES, mean residual sum of squares per degree of freedom, and the mean error (N ē' P⁻¹ ē against chi-square). Every test prints its z value, or p value, and a flag at the nominal 95 % level. A table passes or fails at the Šidák-corrected level for all tests of that table taken together. For blind rows NEES and the mean-error test against the first-order covariance are printed but are not pass criteria, because that covariance is an approximation.
  - **Convergence:** a run that does not converge is never dropped. Its last iterate enters the statistics, and a matched row with such a run fails.
  - **Failing row:** thresholds and seed are not changed. The cause is investigated and reported. A rerun, if any, uses seed 20261211 with four times the runs and is reported beside the original.
  - The audit's own Monte Carlo tables are reproduced separately, on the audit's random streams and digit for digit. This rule does not apply to them.
- **Alternatives:** 2000 runs with the point estimate inside the band (PLAN v0.3, "order of a thousand"). A separate 95 % interval for each row. A scipy dependency for the chi-square quantiles.
- **Reason:** "Point estimate inside the band" does not separate a true ratio of 1.00 from 1.05. With the interval rule and 2000 runs a correct row fails about 1 % of the time; with 4000 runs the margin is more than four standard errors. With twelve rows judged separately at 95 %, the chance that at least one fails by chance is 46 %. The residual test is far more sensitive to wrong weights than NEES. The need for a pre-declared rule is shown by finding F-15: the audit's NEES of 5.47 (five states, 400 runs) reproduces exactly on the audit's stream (seed 10), falls to 5.12 when that stream is continued to 4000 runs, and twelve other seeds with 2000 runs each give 4.88 to 5.10. These numbers come from in-memory checks made before the implementation; `results/m2_baseline.md` will carry them.
- **Cost:** The baseline script runs for several minutes instead of seconds.
- **Replaces:** The sentence on the run count in the M2 acceptance criterion of PLAN v0.3 ("the run count is fixed in M2"). OI-17 ("re-test with 2,000 runs") is answered by the F-15 table of the report.

### DEC-15 — Altitude aid leaves the baseline

- **Decision:** The new baseline uses no altitude pseudo-measurement. The aid stays only in the rows that reproduce the audit's numbers digit for digit.
- **Alternatives:** Keep the aid with a noisy reference drawn around the truth. Remove it everywhere, which would make the audit's Monte Carlo tables impossible to reproduce.
- **Reason:** The audit states that the aid changes nothing (OI-18). That holds at 1 Hz Doppler noise only. For Doppler only at 60 s the position bound without and with the aid is 4.87 and 4.79 m at 10 Hz, 48.7 and 38.9 m at 100 Hz, and 487 and 377 m at 1000 Hz; the aided values are the "CRB" column of audit probe P6b. The aid's reference is the true geometric radius itself, so the aided estimator's real covariance is P_aid J_meas P_aid and the aided rows are optimistic at high noise.
- **Cost:** None for the baseline. The audit's P6b rows at 100 and 1000 Hz are reported with and without the aid.
- **Replaces:** The open choice in issue #16 and OI-18 ("remove it or keep it only where it matters").

### DEC-16 — The elevation mask is applied to the believed geometry

- **Decision:** `simulate` selects the visible satellite-epoch pairs from the believed (broadcast) orbits by default. Selection from the true orbits remains available as an option.
- **Alternatives:** Keep the mask on the true geometry and use a per-run bound and covariance.
- **Reason:** A receiver computes elevation from the ephemeris it holds. With the mask on the believed geometry the measurement set, the Jacobian, the nuisance design matrix and the predicted covariance are the same in every run, so a Monte Carlo result can be compared with one predicted covariance. With the mask on the true geometry the set changes from run to run once an orbit error is present (5353 to 5356 measurements at 300 s with 100 m errors, against 5354 without). The earlier simulation also used the believed geometry: the audit's P6 table reproduces digit for digit only with this convention.
- **Cost:** A satellite that the believed orbit puts above the mask and the true orbit puts below it is still measured. With a 20 degree mask and errors up to kilometres this changes the elevation by less than a tenth of a degree. Without an orbit error the two conventions coincide, so the N0 reproduction is unaffected.
- **Replaces:** The convention of the N0 core (commit `597fae1`), where visibility followed the true geometry.

### DEC-17 — Issue #14 is done in two parts; only the formula layer now

- **Decision:** Part 14a is implemented now: the delay and Doppler bounds from RMS bandwidth, RMS duration and E/N0, their conversion to pseudorange and range-rate standard deviations, per-measurement standard deviations, a slant-range law for C/N0 and a threshold, with every parameter a required argument and no default scenario value. Two cross-checks are tests: 18.5 cm two-way at 100 MHz and 10 dB (`MATHEMATICAL_MODEL_REVIEW.md` Section 2.5), and the single-SSB values of arXiv:2608.10270 (101 Hz and 0.60 m at 0 dB per resource element). Part 14b waits for K2: sourced parameter values, the link budget and every result curve.
- **Alternatives:** Produce curves now with illustrative values. Leave #14 untouched until K2.
- **Reason:** The acceptance criterion of #14 requires every value to come from a sourced parameter. The candidate has not read the sources yet; arXiv:2608.10270 was read in full by the assistant only. The formula layer is direction-independent infrastructure (DEC-04).
- **Cost:** #14 stays open. The M2 baseline rows still use the constants of the earlier simulation (1 Hz and 3 m). They test the estimator against its own bound, which holds for any noise value; they are not performance results.
- **Replaces:** Nothing.

### DEC-18 — Corrections found in the review of the N0 core

- **Decision:** Three points from the review of the N0 core (five lenses, 40 findings, none of high severity, no physics or number error in the code) are recorded.
  - **Local vertical.** The unit vector (cos φ cos λ, cos φ sin λ, sin φ) at the geodetic latitude φ is the exact normal of the WGS84 ellipsoid. `MATHEMATICAL_MODEL_REVIEW.md` Section 2.1 ("the spherical direction at the geodetic latitude (elevation error below 0.2 deg)") and finding F-16 ("spherical local vertical") describe it wrongly. The thesis states the vertical as the ellipsoid normal and lists no simplification for it. The 0.19 degree figure is the angle between this normal and the geocentric direction at the user's latitude, which the code does not use.
  - **Audit probe P3.** The value 4.5e-10 printed for the Doppler-only Jacobian check is the finite-difference round-off of the altitude-aid row. The range-rate rows agree to 2.0e-10 and the pseudorange rows to 6.9e-8; all three are at round-off level. The reproduction script therefore treats P3 as a threshold check per block and does not use "equals 4.5e-10" as a pass condition.
  - **Interface.** `t0_s` is a required keyword of `fisher.predict` and `fisher.jacobian`, and `fisher.true_state` gives the bias at `t0_s`. `theta0_rad` is removed from `simulate` and `along_track_design` and stays, tested with a non-zero value, in the low-level orbit functions. The Earth rotation rate is passed through to `along_track_partials` and `inertial_velocity`.
- **Alternatives:** Keep defaults for `t0_s` in several places. Carry `theta0_rad` through every layer. Add a CI check that the committed report equals a fresh run.
- **Reason:** With independent defaults a clock defined at 17 s and predicted with the default reference time left 8.5 m in the true state, with no test failing. No scenario uses a non-zero `theta0_rad`, and an argument accepted in one layer and ignored in the next is worse than no argument. A mutation check on commit `b7b7b45` showed the gap: of ten single deliberate errors, seven passed both the test suite and the reproduction script (altitude aid removed, true instead of believed states, mask on the other geometry, changed stream key, wrong time origin, ignored `theta0_rad`, mask with ">=" instead of ">"). The report check in CI was not added because the report header carries the Python and numpy versions and the last digits of round-off values depend on the platform; the date line was removed so that the report changes only when a number changes.
- **Cost:** The reproduction report grows from 39 to 49 rows (45 target comparisons, 4 threshold checks) and its tolerances move to the printed digits, so a numpy or platform change can break a row that earlier passed.
- **Replaces:** The description of the local vertical in `MATHEMATICAL_MODEL_REVIEW.md` Section 2.1 and in F-16, for use in the thesis. The audit documents themselves are not edited. "39/39" as the reproduction count in PLAN v0.3 and in the advisor summary.

### DEC-19 — The H4 trial is described more narrowly; H4 stays an open question

- **Decision:** The review of the helper scripts found that the documents state the result of the one-off H4 trial (DEC-13) more generally than the trial supports. Four corrections are recorded. No new computation is added, and the trial is not extended (DEC-13).
  - **Two assumptions of the trial.** The serving satellite is the nearest one, and the "along-track" error of case 4 is a random horizontal direction for each satellite, not the direction of a real orbit. The script's output now prints both. Documents that give the 86 / 65 / 27 m row state them.
  - **Scope of the conclusion.** "H4 fails for independent errors" becomes: with the nearest satellite as serving satellite and independent horizontal errors, the delay error of the self-positioning terminal was of the same order as the position error and larger than that of a terminal that knows its position. The comparison with the position-aware terminal depends on both assumptions, because that terminal's delay error is to first order the line-of-sight component of the serving satellite's own orbit error, and a horizontal error of a near-zenith satellite has a small line-of-sight component. The values are from one seed.
  - **Decomposition.** With the measurement ρ_s = d_s + b + n_s and the post-fit residual r_s = ρ_s − (d̂_s + b̂), the delay error is d̂_s − d_s = (b − b̂) − r_s + n_s. This follows from the definition of the residual alone and holds for any estimate. The two-term form in DEC-13 is the noise-free case. The uplink analysis of M5 uses the three-term form with this sign convention.
  - **Text of H4.** The advisor summary words H4 differently from `THESIS_PROPOSAL.md`: it says which part of the orbit error cancels (the part that a position shift can explain) and names two residual terms. DEC-13 stated that the text of H4 was unchanged; for the summary that was not accurate. Which text stands is decided at K2.
- **Alternatives:** Extend the trial now with other serving rules, error directions and several epochs. Remove the trial from the advisor summary.
- **Reason:** A sentence that omits the two assumptions reads as a general result on independent ephemeris errors, which one epoch, one error direction and one serving rule cannot support. The identity that the script checks in every run is definitional, so it tests the script's bookkeeping and nothing about the mechanism; the script's output now says so and also counts runs that did not converge (none in the committed configuration). DEC-04 and DEC-13 keep thesis-specific analysis after K2.
- **Cost:** The advisor summary, README, PLAN and the literature note change wording; the candidate receives new exports of the advisor documents.
- **Replaces:** The sentence "H4 therefore holds for a common shift and fails for independent errors in this model" and the sentence "The text of H4 is unchanged" in DEC-13, and the two-term description of the delay error there.

### DEC-20 — The K2 reading requirement is the eight-item minimum list

- **Decision:** The condition of gate K2 is the full-text reading of the eight items of the minimum reading list in `docs/literatur/on_okuma_2026-12.md`, Section 9. Three papers found in the search of 10 Dec 2026 (arXiv:2607.00967, arXiv:2603.18360, arXiv:2501.13488) are suggested extra reading and not a condition. The candidate chose this at checkpoint B.
- **Alternatives:** Keep twelve papers as the condition by adding four sources. Leave the number to the advisor meeting.
- **Reason:** PLAN v0.3 asked for "12 priority papers", a count taken from the audit's first list, while the advisor summary and the literature note give the eight-item list that came out of the pre-reading. Two numbers for one gate cannot both be checked. The eight items are the ones that carry the novelty verdicts.
- **Cost:** The three new papers were not read in full by anyone; their descriptions come from search summaries and their bibliographic data are checked by the candidate at K2.
- **Replaces:** "12 priority papers" in the M1 acceptance criterion and in issue #7 as listed in PLAN v0.3.

### DEC-21 — The task-level duration is written down; the range is rescaled when the deadline is known

- **Decision:** PLAN states that the task durations of its Section 6 add up to 31–36 weeks, beside the milestone sum of 27–32 weeks and the range of 24–30 weeks given to the advisor (DEC-11). The plan marks the tasks that run in parallel: #8 and #9 with #7 in M1, #29 and #30 with #28 in M7. The range of DEC-11 is not changed now. When the advisor gives the submission date, the plan is rescaled to that date together with the candidate. The candidate chose this at checkpoint B.
- **Alternatives:** Raise the range to 31–36 weeks now and send the advisor new documents. Shorten the M1 and M7 tasks to fit 24–30 weeks.
- **Reason:** The review of the documents found the gap (finding BEL-04). The real constraint is the submission date, which is not known yet; changing the range before it is known would be a second estimate without new information. Writing the gap down keeps the plan honest in the meantime.
- **Cost:** The 24–30 week range in the advisor summary holds only if the marked tasks overlap, which needs more than 10 hours in those weeks. This is stated in PLAN Section 2.
- **Replaces:** The sentence in PLAN v0.3.1 that gave only the milestone sum.

### DEC-22 — Pass rules for the tables of the M2 baseline report that DEC-14 does not cover

- **Decision:** Fixed before the report script is run for the first time.
  - **Table A (the audit's Monte Carlo tables):** the script prints each table line in the audit's own format. A line passes if it is found character for character in `audit_evidence/audit_probe_log.txt`. There are 18 lines with 55 numbers.
  - **Table B (finding F-15):** information only, no pass criterion. It continues the audit's stream (seed 10) to 4000 runs, repeats the row on twelve other seeds with 2000 runs each, and applies three other estimators to the audit's first 400 data sets (started at the truth, without the altitude row, one exact linear step).
  - **Table D (clock-model mismatch):** constant-bias estimator on data with the consistent clock. Rows: drift 0.5 m/s at 10, 60 and 300 s; 30 and 300 m/s at 300 s. 4000 runs per row. The errors are centred on the estimate that the same estimator gives from noise-free data, and the centred errors are judged by the matched-row rule of DEC-14 against the inverse Fisher information of the constant-bias model at that estimate. The residual test is left out, because the residuals carry the mismatch. The closed-form first-order bias is printed beside the noise-free one with their relative difference; it has no threshold, because the linearisation error grows with the drift.
  - **Table E, three more rows:** Doppler only, 60 s, 100 m orbit error, at 10, 100 and 1000 Hz Doppler noise, under the blind-row rule of DEC-14. They stand beside the audit's P6b rows (DEC-15).
  - **Šidák count:** the number of judged consistency tests of one table: 18 for table C (six rows, three tests), 10 for table D (five rows, two tests).
  - Rows are computed in parallel processes. Every row has its own streams, so this does not change any number.
- **Alternatives:** Judge table D by the total RMSE against sqrt(bias² + trace). Give the closed-form bias a fixed tolerance.
- **Reason:** DEC-14 names matched and blind rows only. The mismatch table needs its own rule, and the rule has to exist before its Monte Carlo is run. So far only the noise-free bias at 0.5 m/s and 300 s has been computed (3.268 m, in memory); no Monte Carlo of table D has been run. Centring separates the two claims of the table: the bias is what the noise-free estimate says, and the scatter around it is what the bound says.
- **Cost:** None.
- **Replaces:** Nothing; it adds to DEC-14.

### DEC-23 — The advisor summary lists five areas outside satellites as unscreened options

- **Decision:** The advisor summary gains an option D in its Section 5 ("an area outside satellites") and a new Appendix F that lists five areas the candidate named on 11 Dec 2026: terrestrial ISAC, passive radar, radar and electronic warfare, GNSS security, and UAV communication and positioning. Question 1 of the summary and of the meeting record form now also asks whether the area is fixed to satellites. The appendix states that none of the five has been screened: no literature was read for them, and their novelty, feasibility and completion risk are not known. The primary and fallback directions (DEC-01) are unchanged.
- **Alternatives:** Screen the five areas before the meeting and present a ranked table. Leave the document as it is and raise the question orally.
- **Reason:** The candidate wants the advisor to see the options. Whether the area is fixed to satellites or to ISAC is the advisor's and the department's call and has not been asked. Screening five areas before knowing which of them the advisor would accept spends reading time that the K2 list needs.
- **Cost:** The summary shows options without evidence behind them, which the appendix says in its first paragraph. If an area outside satellites is chosen, the literature pre-reading and gate K2 start again and M3–M5 are rewritten; the bound, estimator and Monte Carlo layers of M2 remain, and whether the orbit layer remains depends on the area.
- **Replaces:** Nothing. It adds to DEC-07 and DEC-12.

### DEC-24 — Advisor meeting: three candidate topics, no direction fixed yet

- **Decision:** The advisor's feedback is recorded as reported by the candidate in chat on 19 Dec 2026 (the meeting record form has not been filled in). The advisor named three candidates, using labels from a candidate list that is not in this repository: (C3) satellite ISAC with RF and payload constraints, the advisor's first preference; (C1) LEO NTN terminal positioning under orbit and clock uncertainty, the current primary direction, judged important but with doubt about how saturated the literature is ("research it well; be sure a gap can be found"); (C13) an SDR LEO ground-station receiver with joint Doppler and carrier-phase estimation, recommended because experimental work is gaining weight. Available equipment: two USRP B210 and two ADALM-Pluto; more may be bought. The advisor's criterion: novelty and feasibility together; a topic that cannot be finished on time is not acceptable. The direction stays conditional (DEC-01). The next step is a comparative pre-screen of the three candidates (novelty, feasibility, completion risk, what remains of the code), after which the candidate and the advisor choose.
- **Alternatives:** Switch to C3 at once. Keep C1 without a comparison.
- **Reason:** The advisor gave a preference order but tied it to two conditions that are not yet checked: a real gap and on-time feasibility. None of the three has a screening that meets both.
- **Cost:** The literature gate (K2) can no longer close on 30 Dec 2026 for C1 alone; its date follows the choice. The minimum reading list for C1 stays useful, since the advisor asks for exactly that check.
- **Replaces:** Nothing. It answers part of PD-2 (the advisor accepts NTN and ISAC as the frame) and adds to DEC-07 and DEC-23. The five areas of DEC-23 were not taken up.

### DEC-25 — Work starts on candidate C3 (satellite ISAC with RF and payload constraints)

- **Decision:** On 22 Dec 2026 the candidate instructed a full-scale implementation of candidate C3, the advisor's first preference (DEC-24): code, documentation, a paper draft and slides. C3 becomes the working direction. The C1 code base (`src/leoloc`), its tests and reports are frozen as they stand and stay in the repository as a verified asset; nothing in them is deleted. C3 is built as a separate package, `src/satisac`, with its documents under `docs/c3/`. Working mode for C3: the assistant writes the specification and verifies; parallel agents research, implement and review under that specification; the candidate decides, reads and checks (the open questions and what to check are kept in `docs/c3/QUESTIONS.md`).
- **Alternatives:** Finish the three short checks of the pre-screen first (two weeks) and then choose. Keep C1 as primary and treat C3 as follow-on work, as the audit recommended.
- **Reason:** The candidate's explicit instruction, in line with the advisor's stated first preference.
- **Cost:** The pre-screen found the gap for C3 narrowing and read only abstracts; no literature gate has been passed for C3. The gate therefore runs in parallel with the implementation, and every novelty statement in the C3 documents and paper draft is provisional until the candidate has read the nearest works in full. The audit rated C3's completion risk medium to high; the milestones M3–M5 and the dates in `PLAN.md` describe C1 and no longer describe the active work. New dependencies (scipy, cvxpy, jax, matplotlib).
- **Replaces:** DEC-01 as far as the primary direction is concerned (C1 is no longer the active direction; it is kept, not abandoned). DEC-04 does not apply to C3: for C3 the candidate chose to build before the gate.

### DEC-26 — C3: research questions repositioned; model and baselines changed after the specification review

- **Decision (22 Dec 2026, before any C3 result is reported):** After the literature deep-read (eight clusters, `docs/c3/literature/`) and the three-lens review of the formulation (`docs/c3/review/`), whose main claims the assistant re-checked numerically, the C3 formulation changes as follows.
  1. *Questions.* The per-element power question becomes a baseline (B1), not a contribution: in line of sight the loss is near zero by structure. RQ2 is restated on the ISAC side (drive level, where the distortion is radiated, how much of a certified gap a distortion-aware design recovers). RQ3 (constant envelope against backed-off linear precoding under one amplifier model) is the headline question.
  2. *Baseline D2.* The distortion-unaware baseline is output-referred: the linear design is made for a per-element output power, and the drive of each element is set so that the linear part of the amplifier output equals the design (gain compression compensated). The earlier input-referred version, which let the designer believe an overdriven element radiates more than saturation, is kept only as a labelled naive variant.
  3. *Drive limit.* The 10 dB overdrive cap is no longer the reference. The reference drive limit is the largest mean drive at which a pulse-shaped signal meets an adjacent-channel leakage ratio of 24 dB (the LEO value in the literature note L5, to be checked by the candidate against TS 38.108); 10 dB overdrive is kept as an idealised "no emission limit" case.
  4. *DC power.* The class-B law uses the mean output envelope, `P_dc = sqrt(P_sat) E|y| / eta_max`; the mean-power law `sqrt(P_sat E|y|^2) / eta_max` of part of the literature is reported alongside.
  5. *Constant envelope (D4).* The user gain is real, positive and the same for all blocks of a design; rates are computed from a pooled regression over several independently designed blocks, and the symbol streams of a block are orthogonalised. Its results are also reported after pulse shaping at the leakage-compliant drive.
  6. *One statistics setting* (series order and quadrature) and one acceptance rule for all designs.
- **Alternatives:** Keep v0.1/v0.2 as they were and list the reviewers' points as limitations. Make the oversampled pulse-shaped chain the design model (not only the evaluation model), as one reviewer recommends.
- **Reason:** With the earlier choices part of the measured effects came from the baseline, the arbitrary cap and the DC law rather than from the designs (reviewer checks; re-measured here: leakage of 24 dB is reached at about −1.5 dB drive for a Gaussian signal and about +1 dB for a shaped constant-envelope signal with a Rapp amplifier; the two DC laws differ by up to 6 % for Gaussian drive).
- **Cost:** The first-run numbers quoted in earlier status messages (D2 and D3 at 10 dB overdrive, single-block D4) are superseded and are not reported. The designs still work at one sample per symbol; pulse shaping enters through the drive limit and through the evaluation, not through the optimisation. This is a stated limitation.
- **Replaces:** The research questions and the design table of `docs/c3/FORMULATION.md` v0.1 and v0.2.

### DEC-27 — C3: the baselines are searched continuously, a clipping baseline and a family bound are added

- **Decision (22 Dec 2026, before any C3 front is reported):** After the first complete run and a second-pass optimisation review (`docs/c3/review/REVIEW_optimisation_pass2.md`; its findings F1 to F3 re-checked by the assistant on the stored points), the comparison changes as follows.
  1. *Baseline D2 is searched continuously.* The design margin is bisected, larger margins are tried (grid up to 9 dB), the back-off is refined around its best grid value, and under a DC cap the back-off is bisected to the value at which the DC load meets the cap. With the grids alone the baseline lost 0.5 dB under the DC caps (DC load 0.566 against a cap of 0.600) and up to 0.4 dB without emission limit; these losses had appeared as gains of the amplifier-aware design D3.
  2. *One acceptance tolerance* (relative 2e-3 on the SINDR) for D2, D3, D4 and D2c.
  3. *A bound per signal family.* `D1g` is the ideal-amplifier design at the largest output power a Gaussian signal reaches at its drive cap. It bounds D2 and D3. `D1c` (largest output power of either family) remains the bound for D4. The distance of D2 from `D1g` is the most that any amplifier-aware optimisation of a Gaussian linear precoder can gain.
  4. *New baseline D2c: clipping and filtering.* The linear design is clipped and band-filtered before the amplifiers; precoder shape, clip level and drive are searched at waveform level under the measured leakage ratio. It is the standard practical answer to envelope peaks and was missing as a competitor of the constant-envelope design D4.
  5. *Both equal-DC comparisons are reported*, with their opposite signs: a DC cap on amplifiers of fixed size (the class-B law then favours a fluctuating envelope) and illumination per unit DC power (amplifiers resized; favours a constant envelope).
- **Alternatives:** Report the first run and list the reviewers' points as limitations. Drop D3 and D4 and report bounds only.
- **Reason:** A baseline that is searched on a coarse grid is not a baseline. The first complete run already shows, and the second-pass review confirms independently, that under the leakage limit D3 and D2 coincide within 0.03 dB and that the advantage of D4 over them equals the difference of the permitted output powers of the two signal families. What the study can then say honestly depends on a fair linear competitor (D2c) and on the right bound (D1g).
- **Cost:** All fronts, the limit sweep, the pattern and the robustness cases are recomputed. The reading of the research questions changes: RQ2(b) is answered by a certified bound ("at most this much"), not by a gain; RQ3 is answered at waveform level against D2c, and its sign depends on how DC power is held equal. Numbers from the first complete run are not reported.
- **Replaces:** The baseline search of DEC-26 item 2 (output-referred D2 stays; only its search changes) and DEC-26 item 6 as far as the acceptance tolerance of D2 is concerned.

### DEC-28 — C3: an experimental leg is planned; its questions and acceptance rules are fixed before any measurement

- **Decision (22 Dec 2026):** Shown the final C3 results (the finding is weaker than hoped: under an emission limit the permitted output power of the signal family decides, not the optimisation of the precoder), the candidate chose "plan the experimental leg". This answers K7 of `docs/c3/QUESTIONS.md` with "plan it"; K1 (does C3 continue as it is) stays open until the advisor has seen the finding. The leg is a conducted (cabled) measurement on one amplifier chain with the software-defined radios at hand (two USRP B210, two ADALM-Pluto, DEC-24): nothing is radiated. It asks five questions, in this order of priority.
  - *E1.* For a real amplifier and a leakage limit, how much more output power may a pulse-shaped constant-envelope signal use than a Gaussian-like signal? (With a Rapp amplifier, s = 2, and a limit of 24 dB the design model of the study says 2.4 dB at symbol level; for the pulse-shaped waveform, which is what a bench measures, the simulation says about 2.0 dB.)
  - *E2.* Does hard clipping and filtering give the Gaussian-like signal the same permitted output power? (The dry run says: a probe clipped at -6 dB is permitted about 0.3 dB more than the constant-envelope probe, at an in-band signal-to-distortion ratio about 16 dB lower; the answer is therefore a pair of numbers, power and in-band quality.)
  - *E3.* Does a memoryless characteristic (amplitude and phase) fitted to the same amplifier predict the measured leakage-against-drive curves and the in-band distortion, and up to which bandwidth?
  - *E4.* If the element signals of the designs D2, D2c, D3 and D4 are played one after another through the one amplifier and combined in software (array emulated by sequential captures), do the measured illumination and SINDR reproduce the simulated ordering?
  - *E5.* How does the DC current of the amplifier depend on the signal family at equal radiated power, i.e. which of the two "equal DC power" definitions of DEC-27 item 5 describes the amplifier at hand?
- **Rules.** (1) The analysis code is written and tested on simulated captures first (a dry run with known truth), and the plan quotes its expected values and precision from that dry run. (2) The acceptance thresholds of E1 to E4 are written in `docs/c3/EXPERIMENT_PLAN.md` before the first measurement and are not changed afterwards for a measurement that misses them (as DEC-14 for the Monte Carlo rows). (3) Predictions for the measured amplifier are made from the characteristic fitted to that amplifier, not from the Rapp s = 2 model of the simulations; a disagreement with the s = 2 numbers alone is not a failure. (4) The baseline quality of the radio alone (transmitter to receiver through attenuators, no amplifier) is measured first; a limit is only tested if the baseline leakage ratio is at least 10 dB better than that limit.
- **Alternatives:** Take the finding to the advisor first and plan afterwards (the other option offered to the candidate). An over-the-air demonstration with two or four coherent transmit channels (needs antennas, a shielded space or a licence, and phase calibration; not needed for E1 to E3). No experiment, extend the simulations instead (waveform-level design of the constant-envelope signal, amplifier with memory).
- **Reason:** The advisor asked for experimental work and named the equipment (DEC-24). The study's central numbers are ratios of output powers at a leakage limit, which one radio, one amplifier and attenuators can measure without absolute power calibration.
- **Cost:** An amplifier and attenuators must be chosen and probably bought (the candidate's equipment answers are pending); by the assistant's estimate, not a measurement, four to six weeks at about 10 hours a week for E1 to E3 and more for E4 and E5. The measurement itself can only be done by the candidate. The independent review of the C3 code is still outstanding (usage limit until 25 Dec 2026), and the plan itself has not been reviewed by anyone but the assistant. A single-chain measurement cannot show coupling between elements, differences between amplifiers, or radiated patterns.
- **Replaces:** Nothing. Scripts that drive the radios are written after the candidate has said which devices and software are used.

### DEC-29 — C3 experimental leg: a parts list is proposed; purchase in stages; isolation is measured first

- **Decision (22 Dec 2026):** The candidate asked for a parts list for the bench measurement of DEC-28. The proposal is `docs/c3/PARTS_LIST.md`; nothing has been ordered and the choice is the candidate's and the advisor's.
  - *Stages.* (0) Now: attenuators (30, 20 and two 10 dB, 2 W), four terminations and cables. They are the same for every amplifier and are enough for Step 1 of the plan (radio alone). (1) After Step 1: the amplifier; the default is a Mini-Circuits ZFL-500LN+ near 450 MHz, the alternative a ZKL-1R5+ near 1 GHz, chosen by the peak power the radio delivers cleanly. (2) Not now: a class-AB evaluation board for E5; every candidate found needs a driver stage and a 5 W attenuator, and for two of them the planned peak drive exceeds the stated maximum input.
  - *Changes to the plan (`EXPERIMENT_PLAN.md` v0.2).* The leak from transmitter to receiver inside the radio becomes the first measurement of Step 1, and the isolation the set-up needs is written as 30 dB + pad + output attenuation - gain (46 to 59 dB for the candidates). Three radio arrangements are listed (one B210 on two channels, two B210s, Pluto transmitting and B210 receiving). Three safety rules are added (a fixed upper limit of the transmit gain in the capture script, no supply and no drive without a load on the amplifier output, amplifier supply off while the radio is being tuned). A fifth selection criterion is added (a wrong gain setting must not exceed the amplifier's maximum input after the pad).
  - *Not changed.* The questions E1 to E5 and their acceptance thresholds (DEC-28, rule 2).
- **Evidence and its level.** Four parallel agents searched and four others checked their results independently; the assistant read both, opened the radio documentation itself and computed the level plans (`scripts/c3_bench_levels.py`). This session's network refuses the manufacturers' and distributors' sites, so **every part value and every price comes from search summaries; no data sheet was opened**. Opened and read: the B200/B210 page of the UHD manual source (no more than -15 dBm into any RF input; at least 30 dB attenuation in loopback; transmit connector +20 dBm maximum; bandwidth, clock and reference input), the gain ranges in the UHD driver code, Analog Devices' Pluto transmit documentation (loopback rule; transmit calibration when the carrier moves by more than 100 MHz) and the pyadi-iio source. The isolation of the B210 between transmit and receive ports has no manufacturer value; user reports range from 20 dB to 50 dB and more.
- **Alternatives:** Buy an amplifier at once (rejected: which one fits depends on two quantities that only Step 1 measures, the clean peak power of the radio and the isolation). Start with a class-AB board (rejected for now, see stage 2). Use an amplifier already in the laboratory (preferred if one exists; the candidate has not yet said).
- **Reason:** The level plans show that all affordable candidates need peaks of about 0 to +4 dBm at the radio port and 46 to 59 dB of isolation, and that the cheaper amplifiers tolerate less input power than a B210 can deliver by a wrong setting. These are measurable without the amplifier.
- **Cost:** Items whose price was seen add up to about 183 USD for stage 0 (without the 30 dB attenuator and the cables) and about 134 to 151 USD for the default amplifier, from undated listings, without shipping and taxes. Open software work before a measurement with two radios: a correction of the sample-clock offset in the analysis and an option to subtract the leak, both to be tested in the dry run first (DEC-28, rule 1); the capture scripts.
- **Replaces:** The examples of Section 4.3 and the unverified table of Section 4.1 of `EXPERIMENT_PLAN.md` v0.1.

### DEC-30 — C3: findings of the independent code review are fixed; stored numbers are provisional until the rerun

- **Decision (22 Dec 2026):** The independent review of the C3 code, results and documents (nine lenses, a second reviewer for every finding) gave 117 findings: 95 confirmed, 21 partly confirmed, 1 refuted. The confirmed defects in code are fixed in four work packages, each written by one agent in its own working copy, checked by an independent verifier and repaired once. The assistant merged them, ran the full test suite on the merged tree (exit code 0) and checked the permitted-power values itself.
  - *Search of the distortion-unaware baseline (D2).* The old search dropped reachable targets near the end of a front and could place a design at a worse back-off. The new search probes margins below the largest designable one, searches back-offs best first, gives every DC cap its own search and stops by the achieved SINDR.
  - *Clipping and filtering (D2c).* The design power now follows the output power of use; margins are refined; candidates are validated on a second block; symbol blocks are normalised to unit sample covariance; a point at the edge of a search grid is marked.
  - *Permitted output power.* 0.78 P_sat and the ratio 2.37 dB are design values at symbol rate. The pulse-shaped signals give -1.49 dB (constant envelope) and -3.47 dB (Gaussian) relative to saturation, a ratio of 1.99 dB. Both are stored; the documents must name which one they quote.
  - *Equal DC power with resized amplifiers.* The comparison is computed at the resized operating point, not at an unchanged rate.
  - *Same tolerance for D2 and D3.* D2 now ends within the acceptance tolerance (0.2 %, 0.0087 dB) below its target, while D3 aimed at the exact target. From this record on D3 aims at `gamma * (1 - 0.75 * SINDR_SLACK)`; the acceptance test is unchanged. Without it the comparison D3 - D2 is biased against D3 by up to about 0.09 dB at the end of a front (verifier's estimate).
  - *Bench analysis.* Capture checks (overload, lost samples, carrier offset), the lowest leakage crossing instead of the last, and the corrected class-AB table of the parts list (peak drives +21.9 / +20.5 / +24.2 / +16.7 dBm; the earlier values were 1.0 dB too low).
  - *Result files* carry a key of the code and settings that made them; a file made by other code is recomputed.
- **Not reliable until the experiments are rerun with the corrected code:** D2 at high rates and under DC caps; D2c; every difference against D2 or D2c (among them "D3 - D2 at most 0.31 dB" and "within 0.22 dB"); the equal-DC-power rows; "largest loss 2.17 dB" (8 of 180 cases were left out of that statistic).
- **Open, not decided here:** whether the constant-envelope design D4 should also be compared after clipping-free pulse shaping only, or with its own emission search (review item W4, rated high by its reviewer). The hand-written paper sections and the notes are corrected after the rerun.
- **Evidence and its level.** Review results, verifier and repair reports: agent work, read by the assistant. Checked by the assistant itself: full test suite and lint on the merged tree; the permitted powers above; the Bussgang gain (-2.07 dB) and signal-to-distortion ratio (14.9 dB) of a Gaussian signal at the emission-limited drive, which contradict the draft's wording "nearly linear". The candidate has not reviewed the code.
- **Alternatives:** Keep the stored results and list the defects as limitations (rejected: several stated numbers would be known to be wrong). Rerun without fixing the searches (rejected for the same reason).
- **Cost:** The stored results of all fronts, the limits study and the clipping baseline must be recomputed (several hours of computing); report, paper draft, notes and slides must be regenerated and their hand-written parts corrected.
- **Replaces:** The numbers listed above in `results/c3/RESULTS.md`, `results/c3/RESULTS_NOTES.md`, `docs/c3/paper/` and the slides, once the rerun is done.

### DEC-31 — C3 experimental leg: acceptance criteria revised before any measurement (plan version 0.3)

- **Decision (22 Dec 2026):** The review found that the acceptance rules of `docs/c3/EXPERIMENT_PLAN.md` v0.2 had a zone in which E1 could not be decided, compared the measurement with the symbol-rate value 2.37 dB instead of the shaped value 2.0 dB, and lacked safety rules for two steps. **No measurement has been made**, so the criteria are revised now and fixed again (DEC-28, rule 2, forbids changes after a measurement, not before).
  - *E1* is split: E1a asks whether the advantage is clear (supported if mean - 2 SE >= 1.5 dB; refuted if mean + 2 SE < 1.0 dB; "partial" if the whole interval lies between; one repeat at most, then "undecided"). E1b asks whether the prediction from the measured curve is within 0.3 dB.
  - *E2* is split: (a) the power difference between clipped and constant-envelope signals is within 0.2 dB of the prediction; (b) the in-band SDR of the clipped signal is at least 10 dB lower, which checks the chain, not the amplifier.
  - *E3, E4* state the statistic (mean over eight records per family and limit).
  - *A limit is tested only if the radio alone is at least 10 dB better* (34 dB for the 24 dB limit, 40 dB for 30 dB).
  - *Safety:* the transmit-gain cap is recomputed whenever the pad before the amplifier changes (rule 9); the leak test has its own level rule and comes after a first gain calibration (rule 15).
- **Evidence and its level.** Thresholds are the assistant's proposal, tested on simulated captures only (dry run, quick version: 102 of 102 checks; the full dry run has not been rerun with the new code). The safety rules are arithmetic on limits quoted from documentation and search summaries; nobody who will operate the set-up has read them yet.
- **Alternatives:** Keep v0.2 (rejected: an undecidable zone and a wrong comparison value). Decide the thresholds after the first captures (rejected: DEC-28, rule 2).
- **Reason:** A rule that cannot be decided, or that compares with the wrong number, is cheaper to correct before the first capture than to explain after it.
- **Cost:** None in measurements. The candidate and the advisor may change the thresholds before the first measurement; that needs a new record.
- **Replaces:** The acceptance rules of E1 to E4 in `EXPERIMENT_PLAN.md` v0.2 and the class-AB table of `PARTS_LIST.md` v0.1.

### DEC-32 — C3 after the novelty assessment: combined thesis; answers to K1-K6, K8 and K10a

- **Decision (22 Dec 2026, the candidate's answers to the assistant's questions):**
  - *Novelty (`docs/c3/OZGUNLUK.md`).* None of the eight claims of the C3 study carries a thesis contribution on its own (seven largely anticipated, the bound incremental), and none of the 21 proposed directions was found untouched. This rests on agents' readings; the candidate has read none of the works.
  - *K1, direction.* **Combined thesis**: an experimental core (three signal families through one real amplifier at the same measured leakage; permitted power and echo detection against a prediction written before the measurement), the corrected present study as the simulation chapter, and optionally a requirement table from TS 38.108.
  - *K2, sensing metric.* **A detection model is added to the simulation** (a bistatic receiver on the ground and a detection metric), against the assistant's recommendation to keep illumination only. Estimated 3 to 4 weeks.
  - *K3, equal DC power.* Both definitions are reported side by side (given amplifiers at equal mean DC consumption; amplifiers resized for the waveform); neither is declared the main one.
  - *K4, band and carrier.* The candidate supplied TS 38.108 V19.3.0; the assistant read the tables in it. Conducted and below-10-GHz over-the-air limit for the LEO class (Table 6.6.3.2-2): 24 dB for 3 to 20 MHz channels. Ku band n248/n247, LEO class (Table 9.7.3.2a-2): 16 dB for 10 to 100 MHz channels. Ka band (Table 9.7.3.3-2): 12 or 16 dB for 50 to 400 MHz. The present scenario (2 GHz, 30 MHz) is in none of the tables. **Main case: S band, 20 MHz, 24 dB. Second case: Ku band, 100 MHz, 16 dB.**
  - *K5, amplifier model.* Rapp (s = 2 and s = 3) stays, labelled as an example model; the comparison is repeated with the curve of the measured amplifier once it exists.
  - *K6, saturation power.* The 5 dB reference back-off stays as an assumption; the rerun adds one sensitivity point each at 3 and 7 dB.
  - *K8, publication.* The candidate: a contribution that does not wait for the measurement must be found ("ölçümsüz çözmemiz gerekiyor"). The assistant reads this together with K1 as: the thesis stays combined, and a simulation-only contribution fit for a paper is sought in addition. A later answer ("measurement cannot be done") was withdrawn by the candidate in the same sitting ("accept my earlier answers").
  - *K10a, C1.* The C1 work (terminal positioning: code, eight-item reading list, literature gate) continues in parallel.
- **Open:** K9 (declaration of AI use) and the GitHub items of K10 (issues 7, 13, 16, pull request 32): the candidate's answers to these were given in the dialog that was then withdrawn, so nothing is changed until confirmed. Lab equipment for the bench measurement.
- **Evidence and its level.** The band table above was read by the assistant in the document the candidate supplied. Time estimates (17 to 20 weeks for the experimental core, 3 to 4 for the corrected study, 24 to 29 in total) are the scorers' judgement, made before K2 and the Ku case were added and before C1 was set to run in parallel; they are too low now and must be re-estimated.
- **Alternatives:** Standards limits as the core; the corrected study alone; leaving C3 (all offered in K1 and not chosen).
- **Reason:** The candidate's choice; the advisor asked for an experimental component and for novelty together with feasibility (DEC-24).
- **Cost:** The scenario of the study changes (20 MHz main case, a Ku-band case with its own link budget, two sensitivity points), a detection model must be specified, implemented and reviewed, and all experiments rerun. With about 10 hours a week and C1 in parallel the schedule of DEC-11 no longer holds; a new estimate is due with the next plan.
- **Replaces:** The scenario "2 GHz, 30 MHz" of DEC-25 and the default answers of K1 to K6, K8 and K10 in `docs/c3/QUESTIONS.md`.

### DEC-33 — K9 and the GitHub items of K10: the candidate's answers confirmed

- **Decision (22 Dec 2026):** The candidate confirmed the two answers that DEC-32 had left open.
  - *K9.* The candidate decided that the use of AI tools need not be declared and need not be mentioned in the texts. From this record on, new and revised texts meant for readers (paper draft, thesis chapters, advisor documents) do not describe who produced a piece of work. Two things are kept, because they are about evidence and not about authorship: every literature statement keeps its read level (full text, part, abstract only) and whether the candidate has read the source, and nothing is attributed to a person who did not do it. Earlier records in this log are not changed (append-only).
  - *K10, issue 7.* Title and list updated to the eight-item minimum reading list of DEC-20, with the three suggested extras.
  - *K10, pull request 32.* Not changed: it was merged on 13 Dec 2026 and describes what was merged then. The branch is now 30 commits ahead of `main` (the C3 study, the novelty assessment, the review fixes); bringing them to `main` needs a new pull request, which is opened only if the candidate asks.
  - *K10, issues 13 and 16.* Stay open.
- **Evidence and its level.** The candidate's answers in the question dialog and the confirmation that followed. Whether the institution or a target venue requires a declaration was not established; the candidate was told that this depends on their rules.
- **Alternatives:** Ask the advisor first and keep stating who did what (the assistant's recommendation; not chosen).
- **Reason:** The candidate's decision.
- **Cost:** If the institution or a venue requires a declaration, it has to be added then.
- **Replaces:** The working rule of earlier records that documents state who did which part of the work.

### DEC-34 — C3: the out-of-band emission mask of TS 38.108 is modelled next to the leakage ratio

- **Decision (22 Dec 2026, the candidate):** The out-of-band emission mask of TS 38.108 V19.3.0 (Table 6.6.4.2-1; clause 9.7.4.2 applies the same limits over the air) is modelled in addition to the leakage-ratio limit. The assistant applies it to both cases (S band 20 MHz and Ku band 100 MHz), so that each case states which rule binds.
- **What the mask is (read by the assistant in the document the candidate supplied).** From the channel edge to twice the channel bandwidth beyond it, the emission in 4 kHz must not exceed the mean in-band density of the rated power, lowered by `delta + 40 log10(2 F / BW + 1)` dB, where `F` is the offset from the channel edge, `BW` the channel bandwidth and `delta` 3 dB for the LEO class (0 dB for GEO); the spurious-emission limit is a floor. A spectrum lying exactly on this mask has a leakage ratio of 10.9 dB.
- **First numbers (the assistant's own script, one seed, 65 536 symbols, density averaged over 1 % of the channel, rated power taken as the actual mean output power):**
  - S band, 24 dB: at the drives the leakage ratio permits, the mask has 11.5 dB of margin for the Gaussian signal and 8.2 to 8.7 dB for the constant-envelope signal. The leakage ratio binds; the mask does not.
  - Ku band, 16 dB: the Gaussian signal has 2.7 dB of mask margin at the drive the leakage ratio permits (+9.0 dB, Rapp s = 2). The constant-envelope signal violates the mask by 0.2 dB (s = 2) to 0.5 dB (s = 3) at the 10 dB overdrive cap of the study; the mask allows it +9.2 dB (s = 2) and +8.0 dB (s = 3).
  - Consequence: with the mask, both signals may still be driven far into saturation in the Ku case. The mask replaces the unsourced 10 dB overdrive cap for the constant-envelope design, but changes its output power by less than 0.1 dB. In the Ku case neither emission rule restricts the output power materially; the designs are limited by in-band distortion and DC power, as in the stored case without emission limit.
- **Evidence and its level.** Clause text and formula: read by the assistant in the converted text of V19.3.0. Numbers above: computed by the assistant; an agent's independent single-element check gave -0.7 dB (constant envelope) and +2.4 dB (Gaussian) in the Ku case with another seed and averaging. Not yet tested, not yet in the package.
- **Assumptions to be fixed in the specification before the rerun:** what "rated power" is (here: the actual mean output power; the standard means the manufacturer's declared rated power, so a transmitter backed off from its rating has more room), the averaging bandwidth in place of 4 kHz, the occupancy of the channel (transmission bandwidth configuration over channel bandwidth), and that the emission is the sum over the elements.
- **Alternatives:** Ku case without the mask (then the unsourced 10 dB cap is the active limit for the constant-envelope design); mask only in the Ku case (rejected: each case should state which rule binds).
- **Reason:** The candidate's decision, after the finding that 16 dB hardly binds in this model.
- **Cost:** A compliance function with tests, the drive limits and the clipping search extended by it, and the statement of the binding rule in the report. Smaller than the 1 to 2 weeks the assistant had estimated when asking.
- **Replaces:** "Leakage ratio only" as the emission model of DEC-25 and of `docs/c3/FORMULATION.md` Section 3.2.

### DEC-35 — C3 before the rerun: one bandwidth convention, the Ku-band case, the emission rules as implemented, the detection model

- **Decisions (22 Dec 2026; specification decisions of the assistant under the working mode of DEC-25, on the results of a 17-agent research and design workflow; item 4 is left to the candidate):**
  1. *Bandwidths.* The radiated power is the 3GPP EIRP density times the channel bandwidth (20 MHz, 100 MHz). The single-carrier signal fills the transmission bandwidth configuration of the channel (TS 38.108 V19.3.0 Table 5.3.2-1: 106 x 180 kHz = 19.08 MHz; 273 x 360 kHz = 98.28 MHz), so the symbol rate is 15.264 MHz and 78.624 MHz at a roll-off of 0.25. User noise is taken over the symbol rate. The leakage ratio is measured with the standard's filter placement (filters as wide as the occupied band, one channel bandwidth apart), no longer with adjacent channels that touch the occupied band.
  2. *Ku-band case `k8_vsat`.* LEO at 600 km, 11 GHz, EIRP density 7 dBW/MHz, 100 MHz; terminal with a 60 cm dish, 34.3 dBi, noise figure 2.5 dB (TR 38.863 V20.0.0 Tables 6c.2.2.1-2 and 6c.2.2.2-1); cell centre at 85 degrees. Assumptions of the study: the 8 x 8 half-wavelength array scaled to that EIRP (it has 23.0 dBi where the 3GPP satellite has 38.5 dBi; it stands in for that satellite and is not that satellite), 5 dB reference back-off, 150 K antenna temperature (the value of TR 38.821 for a Ka-band dish terminal). Saturation power 0.123 W per element; full-beam signal-to-noise ratio per symbol 20.7 dB with four users (S band, 20 MHz, handheld without margins: 16.5 dB).
  3. *Emission rules in the code.* `satisac.waveform.EmissionLimit` holds up to three rules: leakage ratio, out-of-band emission mask (DEC-34), error-vector magnitude. The error-vector magnitude counts what the transmitter adds that is no linear function of its symbol streams (amplifier distortion, clipping noise), after the matched filter, relative to the user's own symbols, without receiver noise; interference a linear precoder leaves between its streams is not counted. The drive limits of the Gaussian and the constant-envelope designs come from single-element test streams under all rules that are set; the clipped design is checked on its own waveform.
  4. *Open, for the candidate:* whether the modulation-quality rule of TS 38.108 (Table 6.5.2.2-1: QPSK 17.5 %, 16QAM 12.5 %, 64QAM 8 %; clauses 9.6.2.2 and 9.6.2.2a apply it over the air, as a directional requirement) becomes a rule of the two cases. The assistant recommends the QPSK limit in both cases. Until decided, the error-vector magnitude is measured and reported for every design and is no rule.
  5. *Detection model.* Of three independent designs, three independent judges chose the same one: a cooperative ground receiver near the target that cancels the direct path and correlates over a coherent interval, with the detection signal-to-noise ratio written for a detector reference and a canceller reference (known symbols; the digital amplifier input; an amplifier model; the actual output; a recorded direct path with its own antenna gain). Taken from the other two designs: the recorded-reference closed form, the limits on the integration time, and a two-channel second-order level as an upper reference curve (not called a bound for clipped and constant-envelope signals). Specification: `docs/c3/DETECTION_MODEL.md`.
- **First numbers with the package functions (Rapp s = 2, the assistant's runs; they replace the first numbers of DEC-34, which used touching channels, another seed and another averaging):**
  - S band, 24 dB and mask: the leakage ratio stops both test signals. Gaussian drive -0.91 dB (touching channels: -1.52 dB), error-vector magnitude there 16.6 %; constant envelope at 0.814 of the saturation power. Permitted-power ratio 2.23 dB as design values and 1.84 dB between the shaped test signals (touching channels: 2.37 and 1.99 dB). The mask has more than 7 dB of margin.
  - Ku band, 16 dB and mask: the leakage ratio stops the Gaussian signal at +9.81 dB of drive (error-vector magnitude 35 %), the mask stops the constant-envelope signal at 0.994 of the saturation power; ratio 0.38 dB (design values), 0.26 dB (shaped).
  - Ku band with the QPSK limit: the Gaussian signal stops at -0.54 dB of drive, by the error-vector magnitude; the constant-envelope signal keeps its drive (11.2 %); ratio 2.91 dB (design values), 2.80 dB (shaped). In S band the QPSK limit changes nothing (16.6 % at the leakage-limited drive), the 16QAM limit would.
- **Evidence and its level.**
  - Read by the assistant in the documents: TS 38.108 V19.3.0 (the candidate's upload) Tables 5.3.2-1, 6.5.2.2-1, 6.6.3.2-2, 6.6.4.2-1, 9.7.3.2a-2 and clauses 9.6.2.2, 9.6.2.2a, 9.7.4.2; TR 38.863 V20.0.0 Tables 6c.2.2.1-2 and 6c.2.2.2-1 (values quoted above). Not read by the assistant: the other clauses of both documents; R4-2502315 (the bracketed 5 dB back-off note for Ku, reported by an agent).
  - Computed by the assistant: the numbers above; the hand link budget of the Ku case (agrees with the code within 0.02 dB); the mask and leakage definitions on signals with known spectra (tests).
  - Agent results, not recomputed by the assistant: the detection designs' prototype numbers (for example a loss of 11 to 12 dB for the constant-envelope design with a data-only reference and 0 dBi towards the satellite in S band, about 1 dB in Ku band); two judges recomputed parts of them independently.
  - The candidate has read none of the works behind the detection model.
- **What must not be claimed (from the judges).** That designs with a low envelope "sense worse" or that "the illumination ranking reverses": the prototypes show the reversal only for a receiver that knows the data and has no usable recording of the direct path; with a reference antenna of about 0 dBi it is gone. The defensible statement is a map over reference quality and direct-path level. "Bound" is not used for the second-order level of clipped and constant-envelope signals.
- **Simulation-only contribution (K8), state.** Three sets of candidates were written and each was attacked by a separate agent with literature searches: all nine are "partly done", none was found published as a whole, four are worth pursuing in narrowed form: (a) the detection map at equal leakage limit and equal user SINDR over direct-path level and reference-antenna gain; (b) which transmitter rule sets the operating point in each band, and whether an amplifier-aware precoder gains once the modulation-quality rule binds (a hypothesis; the stored runs without emission limit show at most 0.40 dB); (c) that meeting the modulation-quality rule at the users does not limit the share of a constant-envelope waveform that a data-aided sensing receiver cannot explain; (d) a waveform-fidelity constraint in the sensing direction as its remedy (the device itself is published). The decisive nearest works were read as abstracts only (Searle et al. 2024; Liu, Li, Himed 2015). Nothing is decided; the choice is the candidate's.
- **Alternatives:** keep touching adjacent channels (conservative by 0.2 to 0.8 dB against the standard's filters); take the noise over the channel bandwidth (inconsistent with the symbol rate of the waveform by 1.0 to 1.2 dB); 11.7 GHz (band centre) for the Ku carrier (the 3GPP study uses 11 GHz); a larger array for the Ku case (about 47 x 47 elements for 38.5 dBi; outside what the solvers have been run on).
- **Reason:** one convention for signal, noise and leakage was required by two judges before any detection number; the Ku case needs sourced values; the rerun has to start from a frozen package because the result cache is keyed on the whole package.
- **Cost:** every number of the study changes slightly (signal-to-noise ratios per symbol up by 1.17 dB in S band; permitted-power ratio 2.23 instead of 2.37 dB) and is recomputed in the rerun. The time estimates of DEC-32 remain too low.
- **Replaces:** the scenario of DEC-25 and DEC-32 item K4 in its details (bandwidth bookkeeping, filter placement); the first numbers of DEC-34.

### DEC-36 — C3: the modulation-quality requirement is a rule of both cases

- **Decision (22 Dec 2026, the candidate: "EVM kural olsun"):** the error-vector-magnitude limit of TS 38.108 becomes a rule of the S-band and the Ku-band case, next to the leakage ratio and the out-of-band emission mask. Main value: the QPSK limit, 17.5 %. The 16QAM limit, 12.5 %, is run as a sensitivity. This closes item 4 of DEC-35.
- **How it is applied:** as defined in DEC-35 item 3 (what the transmitter adds that is no linear function of its symbol streams, after the matched filter, relative to the user's own symbols, without receiver noise), at every served user, for every design. A design point that exceeds the limit at a user is not admissible. The experiment script holds the value in one place.
- **Evidence:** TS 38.108 V19.3.0 Table 6.5.2.2-1 and clauses 9.6.2.2 and 9.6.2.2a, read by the assistant in the candidate's upload. First numbers of DEC-35 (assistant's runs, Rapp s = 2): in S band the QPSK limit does not change the drive of either test signal (16.6 % and 6.8 % at the leakage-limited drives); in Ku band it stops the Gaussian test signal at -0.54 dB of drive where the leakage ratio would allow +9.81 dB, and leaves the constant-envelope signal at the mask-limited drive (11.2 %).
- **Known gaps of this choice:** the standard measures the error-vector magnitude on a CP-OFDM signal after its own equaliser (Annex B); the study uses a single-carrier signal and a least-squares fit on the symbol streams. The limit is defined per modulation; the study's user streams are Gaussian. The number is therefore a model of the rule, not a conformance value. For a constant-envelope design the fit is on the user's own symbols, so interference between users counts as error there and not for the linear designs; this is stated wherever the two are compared.
- **Alternatives:** report the error-vector magnitude without making it a rule (the Ku-band case then nearly repeats the case without emission limit); the 16QAM or 64QAM limit as the main value (tighter than what the S-band link of the scenario supports).
- **Reason:** the standard requires it over the air in both frequency ranges, and it is the only one of the three rules that restricts the output power in the Ku-band case.
- **Cost:** none beyond the rerun that is pending anyway; the design search of the clipped baseline needs a larger design margin under this rule.
- **Replaces:** DEC-35 item 4.

### DEC-37 — C3: how the modulation-quality rule is enforced; corrections to the detection specification

- **Decision (22 Dec 2026, the assistant, as author of the specification under DEC-25; it carries out DEC-36 and changes no decision of the candidate):**
  1. **The rule is enforced as measured, in the same way for every design.** DEC-36 says that a design point that exceeds the limit at a user is not admissible. The code at the time of DEC-36 did this for the clipped baseline D2c only (its search checks its own pulse-shaped waveform); D2, D3 and D4 only inherited a drive cap from a single-element test signal. From now on: D2 accepts a (back-off, margin) candidate only if the model's error-vector magnitude at every user is within a design limit; D3 has the same quantity as a constraint; D4 has the noise-free residual of every user as a constraint. The design limit is calibrated per operating point so that the *pulse-shaped* value meets the rule: an unconstrained design first; if its measured value exceeds the rule, the design limit is set from the measured-to-model ratio and the design is repeated (at most three constrained designs). D2 and D3 are calibrated on one symbol block and reported on another, as D2c is; D4 is reported on the blocks it was designed for, because its blocks are the design.
  2. **The drive caps come from the element-level rules only** (leakage ratio and mask). The error-vector magnitude of the single-element test signals stays a reported diagnostic and no longer caps the drive: the rule is about the signal a user receives, which the designs shape.
  3. **The stage that finds the largest common SINDR is left without the rule.** Targets above what the rule allows are reported as infeasible with the reason.
  4. **Detection model, reference recorded from the direct path:** its signal-to-noise ratio is rho_r = a_ref I_ch / (1 + roll-off), not a_ref I_ch. The recorded reference is filtered over the occupied band and so collects 1 + roll-off times the noise of one symbol rate.
  5. **Detection model, overlap:** the overlap between a detector reference and what a canceller leaves is taken from the binned spectra for every pair of references, also when both are the same. The value stored with the block is kept as a diagnostic.
  6. **Detection model, where it holds:** the detection ratio describes cells more than about five symbols or a few Doppler cells away from the direct path and from strong stationary clutter. Closer in, the residual is not spread evenly. The third term of the denominator (unexplained part of the echo itself) is a check quantity, exact only for a residual that is Gaussian and independent of the reference.
  7. **Sensing records are stored compactly** (rounded, without indentation), so that the result files stay within a few megabytes.
- **Evidence:**
  - Item 1: finding of the wiring verifier, checked by the assistant in the code (`study.point` passes the rule to the pulse-shaped evaluation only). The verifier's runs at full settings with the rule at 17.5 %: S band, target -3 dB, D2 24.6 % and D3 24.7 %; Ku band, target -9.56 dB, 52.4 % and 52.5 %; D2c under the same rule complies and falls 3.1 dB in illumination, below D2. Assistant's own run (S band, Rapp s = 2, D2): the model's value is above the pulse-shaped one, 30.5 % against 24.6 % at -3 dB and 20.4 % against 16.7 % at +3 dB (1.9 and 1.7 dB), because part of the distortion falls outside the matched filter. A model constraint without calibration would therefore over-constrain D2 and D3 against D2c.
  - Items 4 to 6: both detection verifiers, each with an own simulation of the receiver. With rho_r as first specified the formula is 0.5 to 0.8 dB optimistic; with the correction it agrees within 0.1 dB. Stored against binned overlap for a constant-envelope waveform with the amplifier-input reference: 0.85 against 0.74 (6144 symbols), and the end-to-end simulation at a direct path of 33 dB per symbol gives 13.44 dB against 12.97 dB (stored) and 13.46 dB (binned). The assistant recomputed stored and binned overlaps from the records of a quick run: ratio 1.19 to 1.22 for the constant-envelope design with that reference, 0.92 to 1.04 for the stream references.
  - Item 7: the quick result files grew from 0.2 to 1.1 MB with the records; extrapolated to about 12 MB for the full run (verifier's estimate, not measured).
- **What DEC-36 got wrong:** "Cost: none beyond the rerun" and "in S band the limit does not change the drive of either test signal" were statements about the single-element test signals. For the designs the rule does bind in S band at low targets, and enforcing it costs up to three more designs per operating point.
- **Consequences:** in the Ku-band case the bounds D1c and D1g, which do not know the rule, are loose; this is stated with every gap to a bound. The test-signal numbers of DEC-35 remain what they are: properties of single-element test signals, not of designs.
- **Alternatives:** a single-element cap with misses reported (uneven against D2c, and too coarse where the rule is the binding one); a model constraint without calibration (penalises D2 and D3 by about 1.8 dB of error-vector magnitude).
- **Open:** whether losses in the detection link are propagation losses (they then lower the direct path as well, as specified) or processing losses (they would not); the false-alarm rate with a non-Gaussian floor (one author saw about twice the nominal rate for a constant-envelope waveform with the stream reference at 20 dB of direct path; a verifier could not reproduce it with few events).
- **Cost:** one more implementation and verification round before the rerun; the rerun takes longer.

### DEC-38 — C3: every design is calibrated on its pulse-shaped SINDR and error-vector magnitude; D4 may lower its amplitude; detection is compared at stored points

- **Decision (23 Dec 2026, the assistant, as author of the specification under DEC-25; no decision of the candidate is changed):**
  1. **D2, D3 and D4 are calibrated on two measured quantities, not one.** A reported design point must meet, on its pulse-shaped signal, the SINDR target of every user and, where the rule is set, the error-vector-magnitude limit. The SINDR aim of the design and its limit on the model's error-vector magnitude are adjusted from the measurements until both hold and neither is exceeded by more than a stated window. This replaces the "at most three constrained designs" of DEC-37 item 1 by a budget of designs with bracketing: a step that does not lower the measured value as predicted is followed by a larger one; after a design the solver cannot make, a limit between it and the last feasible one is tried. The calibration never returns a design whose calibration measurement misses a requirement. It applies with and without the error-vector-magnitude rule.
  2. **D4 may lower its output amplitude under the rule.** If no admissible design is found at the amplitude the drive cap allows, 0.9 and 0.8 times that amplitude are tried, and the largest amplitude with an admissible design is reported with its factor. D2 and D3 already lower their drive in their searches.
  3. **Compliance is judged on the calibration measurement.** For D2 and D3 this is a long block (16384 symbols) that is not the block of the reported record; the reported record is a short block (2048 symbols) and is shown for information. For D4 both are its designed blocks.
  4. **Detection is compared at stored operating points with the same SINDR target.** Values are not interpolated between operating points.
  5. **Correction to DEC-37 item 6:** the detection ratio holds more than about five symbols of delay away from the direct path at any Doppler shift, or one to two symbols and a few Doppler cells away. "A few Doppler cells" alone is not enough below about one symbol of delay.
- **Evidence:**
  - Item 1, false infeasible records: both verifiers of the second round, independently, and the assistant's own run. Ku band, target 7.44 dB, seed 0: the calibration of DEC-37 tried the limits 0.170, 0.157 and 0.151, measured 0.185, 0.177 and 0.178, and reported the point as infeasible. A direct design with the limit 0.12 at the same amplitude measures 0.1726 (assistant's run: feasible, -2.145 dB of illumination; D3 is at -4.13 dB there in the implementer's run). The measured value has a part that does not fall with the limit and scatters by about 2 % from design to design.
  - Item 1, SINDR: in the same run of the assistant D4 reaches 6.73 and 6.74 dB after pulse shaping at a target of 7.44 dB. First-round author's run, one layout and seed: D4 misses the target by 0.50 dB (S band) and 0.69 dB (Ku band); D2 and D3 exceed it by 1.19 and 0.61 dB in Ku band. Designs at the same target were therefore compared at achieved values up to 1.9 dB apart, while the clipped baseline D2c has always been held to the measured target.
  - Item 2: implementer's runs (not repeated): Ku band, target -0.56 dB, no admissible D4 design at the full amplitude; admissible at 0.90 (-2.17 dB, measured 0.1731) and 0.80 (-3.08 dB). A verifier found no admissible design at the full amplitude at -0.56 and 4.4 dB with limits down to 0.08.
  - Item 3: verifier's runs: the reported short block exceeds the rule by up to 5.0 % (0.1838) at designs that measure 0.1714 to 0.1736 on an independent block of 65536 symbols.
  - Item 4: verifier of the detection report computed the operating points between two stored ones: linear interpolation in dB was wrong by up to 6.9 dB (D3, receiver with the user data, 10 dBi) and changed which design leads on the map.
  - Item 5: verifier's simulation, 2048 symbols, floor over formula averaged over 192 Doppler cells at offsets 5 to 100: 1.95 to 2.82 at zero delay for three of six waveform and reference pairs, 1.25 to 1.60 at 0.25 to 1 symbol, 0.92 to 1.06 from one to two symbols on.
- **Consequences:** without the error-vector-magnitude rule the stored numbers are no longer those of earlier code, because the SINDR aim is calibrated as well. A point takes several designs; the rerun takes hours. The amplitude ladder of D4 has steps of 0.9 dB, so a D4 point on a lower rung can be up to that much below what a finer search would find; the rung is stored and stated.
- **Alternatives:** keep the three-design calibration and add amplitude caps to the Ku cases (leaves false infeasible points); report achieved SINDR and interpolate (rejected by item 4's evidence); calibrate nothing and count misses (uneven against D2c).
- **Cost:** a third implementation and verification round before the rerun.

### DEC-39 — C3: what makes a D4 design admissible, finer amplitude steps, D2 as a candidate of D3, and when detection values are ranked

- **Decision (23 Dec 2026, the assistant, as author of the specification under DEC-25; clarifies DEC-38, changes no decision of the candidate):**
  1. **A D4 design is admissible on its measured values.** Its designed blocks are the transmitted signal. It is admissible if the pulse-shaped SINDR of every user and the error-vector magnitude, both measured over all its blocks together, meet the target and the rule, and its amplitude is within the drive cap and the DC cap. Whether the block solver met its own symbol-rate aims and limits (which are the knobs of the calibration, not requirements) is stored with each design and steers the next step; it does not decide admissibility. The measured values of each block are stored for information.
  2. **Amplitude of D4.** After the steps 1.0, 0.9 and 0.8 of DEC-38 item 2, the range between the largest amplitude with an admissible design and the smallest one above it without is halved twice. The resolution is 0.025 of the cap amplitude (about 0.2 dB) and is stated with every D4 point below the full amplitude. This replaces "steps of 0.9 dB".
  3. **The kept D2 design is a candidate of D3.** D3 starts from D2, and the D2 design of the same call meets every requirement of D3. D3 is the admissible candidate with the largest illumination among its own designs and that D2 design; the record says which was taken.
  4. **Smaller points of the calibration.** A limit interpolated between a design below the rule and one above it is not placed above the largest limit the search uses otherwise. A D4 design at a DC cap starts from the blocks of the design without a cap, so that it does not depend on which other caps are computed. A kept design outside the calibration window is flagged in its record.
  5. **Detection: which designs are ranked.** A design that misses an emission rule (leakage ratio, mask, error-vector magnitude) at the operating point is marked and not ranked, like a design off its SINDR target. With fewer than two ranked designs no order and no map are given.
  6. **Detection: when two designs are told apart.** The margin is the larger of 0.5 dB and the difference of the two measured SINDRs times the local slope of the detection ratio against the measured SINDR between neighbouring stored targets. The slope widens a margin; no value is read between points (DEC-38 item 4 stands).
  7. **Texts.** A generated text names the rule, or a lowered amplitude of D4, as something that *can contribute* to a difference, and only where the sign of the deviation fits; it does not state it as a cause.
- **Evidence:**
  - Item 1: stored trials of the third-round implementation, read by the assistant: Ku band, target 4.44 dB, seed 0, full amplitude, third design: 0.007 dB above the target, error-vector magnitude 0.1721, illumination -1.978 dB, discarded because one block missed a symbol-rate limit; the record reports the amplitude factor 0.9 with -2.578 dB (0.60 dB less). The code requires `pooled.feasible` for admissibility (`study._constant_envelope`). A verifier measured the same design with its own chain and found a second case (Ku band, -3.56 dB: 0.77 dB less, which puts D4 below D3 there). D2 and D3 are judged on one long block as a whole as well.
  - Item 2: verifier's direct designs (not repeated): Ku 4.44 dB, factor 0.97: -1.972 dB; factor 0.95: -2.109 dB; reported -2.578 dB. Ku -3.56 dB, factor 0.85: -2.570 dB against -3.039 dB. Each such design took 13 to 16 s with a warm start.
  - Item 3: implementer's and verifier's runs agree: without the rule in Ku band D3 is below D2 by 0.01 to 0.11 dB (4.44 dB: -1.650 against -1.539 dB), because the calibration allows D2 a lower SINDR aim.
  - Item 4: stored trials: S band, -3 dB, DC cap 0.45: limits 0.138, 0.392, 0.180, 0.172; the second is 2.2 times the rule. Verifier: D4 at a DC cap changes in the sixth digit with the list of caps.
  - Items 5 and 6: verifier of the detection report: in a Ku test front D4 led the map by 1.3 dB while 1.60 dB short of the mask; with one design on target the map showed it as leading everywhere; slopes of up to -7.2 dB per dB of measured SINDR (D3, receiver with the user data only, quick S-band points) make 0.3 dB of SINDR worth 2.1 dB.
  - Item 7: verifier of the texts: the sentence was printed with the rule binding at 1 of 10 points while the difference agreed with the power ratio within 0.07 dB.
- **Consequences:** D4 points move up where a design was discarded (0.6 to 0.8 dB at the two points seen). D3 is never below D2 at the same operating point again. An infeasible record still means that no admissible design was found within the budget, not that none exists.
- **Cost:** a fourth implementation and verification round before the rerun; a few more D4 designs per point below the full amplitude.

### DEC-40 — C3: D4 search near a missed target, limits after a missed limit, starting blocks, and how emission readings are judged

- **Decision (23 Dec 2026).** Specification of the fifth round of fixes; DEC-37 to DEC-39 stand except where an item says otherwise.
  1. **Near misses steer the D4 search.** A D4 design that did not converge and measures less than the SINDR window (0.1 dB) below the target steers the search by its measured values: the aim is raised, and the limit is lowered if the design lies above the error-vector magnitude rule. The limit is not raised after a design above the rule unless a design below the rule is known at that amplitude. Such a design does not end the search. It is not admissible; admissibility stays as in DEC-39 item 1.
  2. **Limits after a missed limit.** After a design that missed the limit it was given, the next limit is computed from that limit (scaled by the wanted value over the reached value), and after a design above the rule it is at most 0.92 times the last limit.
  3. **Starting blocks.** While no limited design has converged in all blocks, later designs of the point may start from the phases, not the multipliers, of the best limited design so far. This is kept only if, at the lowest targets measured for it, the kept design is not worse and the time falls; the measurement is reported either way.
  4. **Emission readings.** The drive caps stay those of the family test signals (leakage ratio and mask on a stream of 65 536 symbols). The leakage ratio and the mask of a stored design are read on its reported block. A reading short of a rule is marked with the shortfall and with the output power that removing it would cost, estimated on the family test signal (the drive is lowered until the test signal gains the shortfall). The design stays in the ranking of the detection report if this cost is below the margin the report needs to tell two designs apart; otherwise DEC-39 item 5 applies. The fixed tolerance of 0.3 dB is dropped. A reading that is missing or not a number under an active rule counts as not measured, and the design is not ranked. The reports give, per case, the band of readings of the test signals at the cap in blocks of the size of the stored records, and paper and notes state how many designs read short, the largest shortfall and its cost. The error-vector magnitude rule keeps no tolerance on the calibration measurement.
  5. **Tests.** No test reads rendered pixels or depends on the order of test files.
- **Why.**
  - *Items 1 and 2:* the fourth round's verifier found that the D4 search stops short of admissible designs. A design that did not converge and measured 0.02 to 0.04 dB below the target counted as not made; the search then raised the limit or stopped. Direct designs showed what is lost: 0.31 dB at Ku band −9.56 dB, 0.48 dB at 10.94 dB, 0.34 dB at S band −14 dB, 0.12 dB at Ku band −3.56 dB (agent runs, rule 17.5 %, seed 0, full settings). Read in the code of the fourth round: `_Calibration.counts` needs "converged or on the target", and `at()` returns the reached value, not the limit, for a design that did not converge.
  - *Item 3:* at the lowest targets a D4 point took 20 to 30 CPU minutes, because every limited design started cold until one converged (agent runs: 1912 s at S band −14 dB, 1378 s at Ku band −9.56 dB).
  - *Item 4:* the documents disagreed on whether D4 misses the mask in Ku band, and the fixed 0.3 dB removed one point from the ranking (−0.35 dB) and kept the next (−0.27 dB). Own check (`mask_scatter.py` in the session scratchpad, 40 seeds): the constant-envelope test signal at the Ku cap reads between −0.31 and +0.12 dB (median −0.05) in blocks of the size of a D4 record (64 × 3 × 256 symbols), and between −0.68 and +0.15 dB in the blocks of the quick run; the S-band leakage reading scatters by −0.04 to +0.05 dB. The stored D4 readings in Ku band (−0.35, −0.27, −0.22 dB) lie at the lower end of that band. The amplifier is saturated there: the fourth round's verifier measured 0.33 dB of margin for 1 dB less drive at a cost of 0.044 dB of output. A shortfall of this size cannot change an order that needs 0.5 dB or more, so it is stated with its cost and not used to remove a design.
  - *Item 5:* the map test of the detection report compared rendered pixels with design colours. It passed here and failed on both CI machines at one gain pair (CI of commit 595931f, 23 Dec), so the default branch was red after the merge of that commit.
- **Not chosen for item 4.** Lowering the drive of every design until its own reading meets every rule (a change in the hashed core, one more calibration at about half of the points) for an effect of a few hundredths of a decibel; a reserve in the cap of the constant-envelope family, which needs a number without a source.
- **Consequences.** The hashed core changes once more (items 1 to 3); the complete rerun starts after this round. D4 values of the fourth round's reference points can rise where the search stopped short; D2 and D3 do not change. Report, detection report, paper and notes share one function for emission readings.

### DEC-41 — C3: D4 is reported by its illumination, not by its amplitude; fronts do not rise with the target

- **Decision (24 Dec 2026).** Two corrections after the independent check of the fifth round, both confirmed on the stored records of the rerun started on 23 Dec (seed 20261222).
  1. **Amplitude search of D4 (changes DEC-38 item 2 and DEC-39 item 2).** Of the admissible designs of all amplitudes tried, the one with the largest illumination is reported, the larger amplitude if two are equal. The search itself is unchanged: the same amplitudes are tried in the same order, and each goes on from the search at the largest amplitude with a design. `"amplitude_factor"` is the factor of the design reported; `"amplitude_resolution"` stays the distance between the largest amplitude with an admissible design and the next larger one tried.
  2. **Fronts (D2, D3, D4 and their DC-capped variants).** A design made for a higher SINDR target of the same front meets every requirement of a lower target of that front: the same case, seed, drive caps, DC cap and rules, and a measured SINDR above the lower target. At each target the front therefore takes the admissible design with the largest illumination among those stored for that target and all higher ones, and the record says for which target it was made. The single-point records stay as computed. This is done when the results are read, from the stored records; it is not part of the design search and needs no new designs.
- **Evidence.**
  - Item 1: at Ku −0.56 dB the search kept the design of factor 0.975 (−2.718 dB) although its own admissible design at 0.95 gave −2.233 dB; at Ku −4.56 dB it kept −2.800 dB (0.95) against −2.490 dB (0.9); at S −14.79 dB the loss was 0.044 dB. No other point of the two main fronts was affected. A test with a stand-in solver in which the larger amplitude illuminates less fails on the old rule.
  - Item 2: the stored D4 front of the Ku case rises with the target (−3.146, −2.800, −2.718, −2.173 dB at −9.56, −4.56, −0.56, 2.44 dB; −2.509 at 4.44 against −2.325 at 5.94), and so does that of the S band below −5.79 dB (−3.213, −2.523, −2.402). At Ku −9.56 dB the record put D4 below D3 (−3.146 against −2.872), while the D4 design of 2.44 dB (−2.173) is admissible there. D2 and D3 fall with the target to within 0.01 dB already.
  - Why the search misses it: with the error-vector magnitude rule binding, a design that gives the users more signal than asked has a smaller error relative to it and may radiate more. The D4 search moves its aim only as far as the SINDR target needs. D2 shows the same effect openly: under the rule it exceeds low targets by up to 14 dB.
- **Consequences.** Item 1 changes the hashed code, so the rerun of 23 Dec is stopped and started again from the beginning; its records are not used. The single-point stages (limit sweep, pattern, robustness) use S-band targets of −3 dB and above, which lie at or above the target where the D4 front of the S band peaks (about −5.8 dB), so item 2 does not reach them; if a single point is ever placed below such a peak, its D4 value is a lower estimate and is to be marked as such.
- **Not chosen.** (a) A D4 search that also tries aims several dB above the target: more designs at every point for a gain that the fronts obtain from designs they already hold. (b) Leaving the fronts as computed and stating the shortfall: the order of D4 and D3 at the lowest Ku target would be reported the wrong way round.
- **Open.** A D4 design at a target close to the end of its front can lie 0.1 to 0.15 dB below what a direct design reaches (one case checked, Ku 10.94 dB); this is below the 0.5 dB that the reports need to tell designs apart and is stated with the results. The spread of D4 over seeds at low Ku targets (about 0.3 dB between three seeds at −0.56 dB before these corrections) is to be measured after the rerun and stated next to the front. Item 1 was made and tested without a second independent check; one is to follow.

### DEC-42 — C3: how the fronts are read (carrying out DEC-41 item 2)

- **Decision (24 Dec 2026).** The reading of DEC-41 item 2 is made where results are read (`satisac.post.fronts.sources`, `front_reading` in `scripts/c3_report.py`); no stored record changes. Its details:
  1. **One choice per case, design and target.** For D2, D3 and D4, and for each DC-capped variant by its own records, the front takes at a target the admissible stored design that illuminates most among those made for this target and for all higher ones. The illumination compared is the measured in-band one after pulse shaping where every feasible record of the design has it, the symbol-rate one otherwise. The symbol-rate and the pulse-shaped view of a front show the same design.
  2. **Admissible** is what the searches enforce as measured: the design reaches its own SINDR target and keeps the rule on the error-vector magnitude. The leakage ratio and the mask read on the one reported block are not asked here: all designs of a family in a case stand under the same drive caps, and those readings are judged where they are reported (DEC-40).
  3. **Nothing is read lower than it was computed** (this narrows the wording of DEC-41 item 2). A design that is not admissible is never taken by another target; at its own target it stays, with the marks of its miss, unless an admissible design from above illuminates strictly more. Of equal designs the own one is kept. There is no smallest gain: the rule has no threshold.
  4. **The point keeps its rate**, the one asked for at the target; illumination and record are those of the design taken. A target without a feasible design of its own gets no point from above.
  5. **Where it is used.** The differences between fronts, the front figures, the time-sharing check, the sensitivity curves and the slide figures. The tables of each case and every statement about the computation (search health, calibration, emission readings, counts of the binding rule) keep each design as computed for its own target. The report lists every target at which a design from above is taken; the paper and the notes state the rule and name the fronts it raises by 0.05 dB or more (a threshold of the texts only).
  6. **Detection report.** Its comparison stays at equal user SINDR, with every design the one made for the target. Where a front takes a design from above that illuminates at least 0.05 dB more, a note names it.
- **Evidence** (the two main fronts of the rerun, seed 20261222, code after DEC-41 item 1; trial report in a separate working copy, 24 Dec).
  - D4 takes a design from above at 2 targets in the S band (−14.79 dB: +0.74 dB; −9.79 dB: +0.12 dB, both from −5.79 dB) and at 4 in the Ku band (−9.56 dB: +0.99 dB; −4.56 dB: +0.34 dB; −0.56 dB: +0.09 dB, all from 2.44 dB; 4.44 dB: +0.18 dB from 5.94 dB), measured after pulse shaping. D2 and D3 change by at most 0.01 dB.
  - D4 − D3 at the lowest common rate, symbol rate: S band 0.13 → 0.89 dB, Ku band −0.28 → +0.69 dB; after pulse shaping: S band −0.21 → +0.53 dB, Ku band −0.59 → +0.40 dB. D3 − D2 is unchanged to 0.01 dB.
  - The choice by symbol-rate illumination and the choice by measured illumination agree at every target of both fronts, for D2, D3, D4 and the capped variants.
  - A first version asked the block readings too (item 2). Readings short by 0.01 to 0.09 dB of the leakage ratio (S band) or by 0.11 to 0.35 dB of the mask (D4, Ku band) then ruled out 24 stored designs of D2, D3 and D4 (capped variants not counted) and read D3 in the S band up to 0.68 dB lower than computed. Rejected for the reason given in item 2.
  - Tests: `tests/test_satisac_post_fronts.py` (8), 9 new tests in `tests/test_c3_report.py`, 1 in `tests/test_c3_detection.py`; the four mutants `fr-01` to `fr-04` of `scripts/c3_mutation_trial.py` are caught. Two older tests whose made-up fronts rose with the target were given falling ones.
- **Not chosen.** (a) Replacing a design that misses by a lower admissible one from above (the wording of DEC-41): the miss would vanish from the figure, and files made before the calibration, whose designs do not measure their targets, would be read about 1 dB lower (D3 in the stored main case of the earlier study). (b) A smallest gain below which nothing is taken: a further setting, and a front could then rise with the target by that much. (c) Using the reading in the ranking of the detection report now: see below.
- **Open.**
  1. **Detection at the lowest levels.** At the lowest stored target of both main cases the front takes for D4 a design made for a higher target; the detection report ranks the design made for the target itself, which is not the best D4 design for the requirement "at least this SINDR". A comparison at "at least the target" would rank the design taken, would for the same reason have to rank D2 designs that exceed low targets under the error-vector rule, and needs a new rule for telling two designs apart, since the present margin grows with the difference of their measured SINDR. This is a change of the comparison specified in DEC-35 and is to be decided before the detection results are used in a text.
  2. **Mask readings of D4 in the Ku band.** On the reported blocks D4 reads short of the mask at 7 of its 11 targets, by 0.11 to 0.35 dB, always to the same side. They are judged by the cost of removing them (DEC-40), but a one-sided shortfall is no scatter and is to be looked at once the rerun is complete.
  3. This change was made and tested without a second independent check; one is to follow together with that of DEC-41 item 1.

### DEC-43 — C3: the detection report keeps its comparison at equal user SINDR

- **Decision (24 Dec 2026, by the candidate: "Eşit SINDR kalsın").** Closes open item 1 of DEC-42. The detection report compares the designs made for one SINDR target, as specified in DEC-35 and DEC-39; a design made for a higher target is not ranked at a lower one. The rule for telling two designs apart stays as it is.
- **What this means for reading the two reports.** The fronts of the results report answer "the most illumination with at least this SINDR" (DEC-41 item 2, DEC-42); the detection report answers "at this SINDR". At the lowest stored targets they can show different designs for D4: there the front takes a design made for a higher target, and the detection report ranks the one made for the target itself, which illuminates less (by up to 0.99 dB in the main Ku case and 0.74 dB in the main S case on the fronts finished so far). The detection report says so in a note at each such target (gain of 0.05 dB or more). A text that uses detection results at those levels must state that the comparison is at equal user SINDR and must not present the D4 value there as the best D4 can do.
- **Not chosen.** A comparison at "at least the target": consistent with the fronts, but it changes the specified comparison, would have to rank D2 designs that exceed low targets for the same reason, and needs a new rule for telling designs apart (estimated one to two days).
- **Consequences.** No code change: the report already works this way and carries the note (`_front_note` in `scripts/c3_detection.py`). `docs/c3/DETECTION_MODEL.md` Section 9 states the difference between the two reports.

### DEC-44 — C3: fronts start at the lowest rate asked for; the clipping baseline is read like the other designs and holds the designs without clipping

- **Decision (24 Dec 2026; specification decision of the assistant under the working mode of DEC-25, on findings of the independent check of DEC-41 and DEC-42, which the assistant verified on the stored records).**
  1. **A front starts at the rate asked for at the lowest target of the case.** A design serves every rate below its own (the premise of DEC-41 item 2). The fronts of D2, D2c, D3 and D4, with or without a DC cap, therefore get a first point at that rate if their stored points start later, with the admissible design that the reading puts first (largest illumination measured after pulse shaping; at symbol rate without a measurement). Without an admissible design nothing is added. The lowest common rate of two such fronts is then the lowest rate asked for, not the lowest rate a design happens to reach.
  2. **D2c is read like D2, D3 and D4** (DEC-42 named only these three): at each target its front takes the admissible stored design that illuminates most among those made for this target and for all higher ones. Admissible as in DEC-42: it reaches its own SINDR target and keeps the error-vector magnitude rule, both as measured.
  3. **The family of D2c holds the designs of D2.** The signal of D2c without clipping is a design of the kind of D2, but the search of D2c reaches it only on a grid of margins that ends at 12 dB, while D2 uses 14.3 dB at the lowest target of the main case and up to 15.1 dB in the cases that have D2c (back-off 3 dB). At each target the front of D2c also takes the admissible D2 design of the same DC cap, made for this target or a higher one, if it illuminates more than what the front has so far and if it meets on its reported block what the search of D2c enforces there (leakage ratio and mask). D2c is thereby nowhere below D2, in the way the kept D2 design is a candidate of D3 (DEC-39).
  4. **Rate of a point taken from another design:** the rate of the design made for the target, or that of the design taken if that is lower, so that the design drawn reaches the rate it is drawn at. This corrects the sentence of DEC-42 item 4 ("the point keeps its rate"), which the code did not follow where a design exceeds its target.
  5. The time-sharing check keeps the stored points only. The tables of each case keep every design as computed. The report lists, per target, the design taken and the target it was made for. DEC-43 is not touched: the detection report compares designs made for the same target.
- **Reason.** Under the error-vector magnitude rule D2 cannot go below a certain SINDR: in the main case its designs for the four lowest targets (asked rates 0.047 to 0.610 bit/s/Hz) all give the users about 0.89 bit/s/Hz. The front of D2 started there, so D3 − D2 was compared from 0.89 bit/s/Hz upwards and its "low" value (+0.41 dB) left out the rates below, which D2 serves with the same design and where D3 gains most (+1.06 dB at the lowest target). The texts said "at most 0.89 dB at low and middle rates" without that restriction. For D2c the lowest stored design of the main case (in-band −4.94 dB at 0.42 bit/s/Hz, margin 11.875 dB next to the end of the grid) is dominated by the D2c design for −2.79 dB (−4.49 dB at 0.66 bit/s/Hz) and by D2 (−4.39 dB at 0.89 bit/s/Hz); the headline "D2c within 2.05 dB of D4" rested on that point. At low targets D2c without clipping lay 0.1 to 0.95 dB below D2 at the same target, always in the direction that favours D4.
- **Evidence (assistant's runs on the stored results, seed 20261222; `scripts/c3_report.py` at this commit).** Differences at the lowest common rate / middle / end, before → after:
  - Main S case: D3 − D2 +0.41/+0.01/+0.20 → +1.06/+0.22/+0.20 dB (after pulse shaping +0.99/+0.20/+0.20); D1g − D2 +0.76/+0.34/+2.14 → +1.22/+0.52/+2.14; D4 − D2c (shaped) +2.05/+1.17/+0.52 → +1.52/+1.14/+0.52; D2c − D3 (shaped) −1.24/−0.20/+2.10 → −0.99/−0.20/+2.10. D4 − D3 (shaped) unchanged at +0.53/+0.94/+2.66.
  - Main Ku case: D3 − D2 +1.31/+1.02/+0.16 → +1.40/+1.17/+0.16; D4 − D2c (shaped) +1.91/+1.85/+2.18 → +1.70/+1.79/+2.12. D2c − D2 is 0.00 dB over the whole common range in both Ku cases: clipping gains nothing there.
  - Over the 8 emission-limited S-band cases D3 − D2 at the lowest common rate is 0.72 to 1.41 dB (was 0.23 to 0.88) and in the middle 0.06 to 0.49 dB; "at most 0.89 dB at low and middle rates" becomes at most 1.41 dB. The largest value over the whole range stays 1.53 dB.
  - D2c − D2 (shaped) is 0.00 at the lowest common rate and in the middle of every emission-limited case with D2c, and +1.07 to +2.28 dB at the end of the S-band cases: clipping helps at the high-rate end only.
  - The front of D2c without a DC cap takes a D2 design at 56 targets in the 10 cases with D2c, by at most 0.95 dB (back-off 3 dB, lowest target; 0.54 dB in the main case).
  - Tests: 6 new or rewritten tests and 4 adapted ones in `tests/test_c3_report.py`; the four report-side test files pass; reports, detection report, notes, paper and slide figures regenerated without a missing part.
- **Not chosen.** (a) Keeping the achieved-rate start and stating the restriction beside every value: the comparison would still leave out rates the baseline serves. (b) Placing every point at the rate asked for: the symbol-rate view of the calibrated designs would no longer show where the symbol-rate model puts them. (c) Rerunning D2c with a longer margin grid or with D2 as a candidate inside the search: a change of the hashed core, which invalidates all stored points; left for a later run, and stated as a limit.
- **Consequences.** Every difference that involves D2 or D2c changes at its low end, and middle values move with the range; the texts generated from the summary follow. The statements of the paper, the notes and the documents that quote the earlier values ("0.89 dB", "2.05 dB", "D3 and D2 nearly coincide at low rates") are to be corrected with the other findings of the independent check. The reading is still a property of the reports (`scripts/c3_report.py`, `satisac.post.fronts`), not of the stored results.
- **Open.** A second check of this change; the D2c search itself (margin grid, two-block validation) is weaker than that of D2 and is stated as a limit until it is rerun.

### DEC-45 — C3: outcome of the independent check of the rerun; mask readings of D4 and seed spread closed; 16QAM sensitivity stored

- **What was checked (24 Dec 2026).** Nine checks, each followed by a second check that tried to refute its findings and looked for what it had missed (agents with their own scripts, on commit 45ad0c6): the amplitude choice of D4 (DEC-41 item 1), the reading of the fronts (DEC-42), a recomputation of the stored differences, the paper text, the notes and report text, the mask readings of D4 in the Ku band, the detection report, the spread of D4 over seeds, and an audit of the stored records. 59 findings, of which the second checks confirmed 45, confirmed 13 in part and refuted 1, and 51 further items. The assistant verified the findings that change a reported number on the stored records and repeated one of the seed runs (below); the remaining findings concern wording and are verified when they are applied.
- **Confirmed as correct.**
  - DEC-41 item 1: the kept design, its amplitude, resolution and calibration values were recomputed from the stored trials for all 165 feasible D4 records without a disagreement.
  - DEC-42: an implementation written from the text gives the same design at all 475 (front, design, target) entries; the 192 stored differences were reproduced to 1e-14 dB; the permitted output powers were reproduced.
  - The stored records: one code hash in all files, complete, no value out of range. The numbers of the detection report were reproduced by an implementation that does not import the package.
- **Found and changed.** The low end of the comparisons with D2 and D2c (DEC-44). All other findings are in texts: which cases a sentence covers, causes named that the data do not support, counts without their scope, statements left from the earlier scenario. They are corrected in the scripts that write the texts and in the documents, each against the data.
- **Mask readings of D4 in the Ku band (closes open item 2 of DEC-42).** The one-sided shortfall is an effect of the reading, not excess emission. (a) The reading is the smallest of 200 window margins and is biased low: ordinary constant-envelope blocks of the reported size at the drive cap read −0.06 dB on average and short in about three of four draws. (b) The 64 elements of a D4 block carry related signals, so summing their spectra averages less; one window scatters by 0.46 to 0.70 dB instead of 0.12 dB. (c) All targets of a case, and both Ku cases, use the same symbols, so the 7 + 3 short readings are close to one draw read ten times. Over twelve symbol draws at one target (5.94 dB) the design does not lie above the expected spectrum of the test signal (mean −0.04 dB, 95 % interval −0.22 to +0.16 dB). Single blocks of other draws read from −2.00 to +0.12 dB (11 draws, 10 short, median −0.50 dB), at a cost of up to 0.28 dB of output power, against the 0.5 dB by which two designs must differ. The treatment of DEC-40 stands; the drive cap is not changed and D4 is not rerun. The leakage readings of D3 and D4 in the S band are one-sided for the same reason (one shared draw; D3 rebuilt at one target and read on 60 other draws: mean +0.007 dB, 52 % short). The band of the test signal printed in the report describes neither D3 nor D4 and is to say so. Numbers of this paragraph: runs of the two checks (scripts under `c3verify/ku-mask` and `c3verify/refute-ku-mask` of the session scratchpad), not repeated by the assistant.
- **Spread of D4 over seeds (closes the open item of DEC-41).** D4 was redesigned with further seeds at low targets of the two main cases. After pulse shaping the in-band illumination ranges over 0.22 dB at the designs the fronts take at their low end (S −5.79 dB, Ku 2.44 dB; four seeds) and over 0.34 and 0.39 dB at the lowest targets themselves (three seeds). The seeds keep their order from target to target, so the seed acts mostly as a common offset of a D4 front; the stored seed is the lowest of those run. For D3 the design hardly moves with the seed (0.02 dB at symbol rate); its pulse-shaped value moves with the one reported block (standard deviation 0.04 to 0.05 dB over 40 blocks, the stored block on the low side). With D3 and D4 both redesigned, D4 − D3 at the lowest common rate is at least +0.53 / +0.54 / +0.65 dB (S) and +0.40 / +0.42 / +0.53 dB (Ku): sign and rough size hold, the second decimal does not. The stored values are kept; replacing the seed afterwards would be a selection. The texts state the spread. In the detection report the lead of D3 over D4 at the lowest Ku target holds for the stored seed only and is to be marked so. Numbers: runs of the two checks; the assistant repeated one of them (Ku 2.44 dB, seed 20261301: −2.013 dB at symbol rate, −2.468 dB after pulse shaping, as reported).
- **Limits of the D4 search to be stated with the results.** Lower amplitudes are tried only when the full amplitude has no admissible design, so a record at full amplitude need not be the brightest (seen at Ku 4.44 dB, where the front takes the design for 5.94 dB); at Ku −4.56 dB the kept amplitude is the lowest tried while the illumination still rose. The distance to the next larger amplitude tried is to be taken from the stored trials (0.47 dB at that point, not 0.24 dB).
- **16QAM sensitivity (DEC-36).** The two main fronts were run with the 16QAM limit of 12.5 % (same seed and code; D2, D3, D4 with their DC-capped variants and the bounds; no D2c), stored in `results/c3/data_evm16qam/`. First reading by the assistant (differences at the lowest common rate / middle / end, QPSK rule → 16QAM rule): main S case D3 − D2 +1.06/+0.22/+0.20 → +1.43/+0.61/+0.20 dB; D4 − D3 after pulse shaping +0.53/+0.94/+2.66 → +0.58/+1.33/+1.63 dB (D4 has one target fewer); main Ku case D3 − D2 +1.40/+1.17/+0.16 → +1.55/+1.27/+0.19 dB; D4 − D3 after pulse shaping +0.40/+0.73/+2.02 → +0.44/+0.92/+3.14 dB. At the lowest rate the fronts lie 0.7 to 1.1 dB lower than under the QPSK rule. The order of the designs does not change.
- **Not done.** The mutation trial as a whole was not rerun on this state. The comparison in the detection report keeps its 0.5 dB rule although the seed spread of D4 at low targets is of similar size; changing it would be a change of DEC-35 and is left open.

### DEC-46 — C3: findings of the independent check applied to the reports and documents; corrections to statements of DEC-44 and DEC-45

- **What was done (24 Dec 2026).** The confirmed findings of the independent check (DEC-45) were applied in seven parts, each written, checked by a second reader with its own scripts and corrected: search health and readings in the results report, reading of the fronts and a new section on the 16QAM sensitivity, the detection report and its model text, formulation and parameters, questions and guides, the hand-written paper sections, validation and experiment plan. The two changes of `scripts/c3_report.py` were merged without conflict. Nothing under `src/satisac` changed and no experiment was rerun.
- **No reported difference changed.** A key-by-key comparison of `results/c3/summary.json` before and after shows new keys and changed search-health counts only; every stored gap is the same.
- **Corrections to earlier entries (the entries themselves stay as written).**
  - DEC-44 item 3, "D2c is thereby nowhere below D2": does not hold. At five targets the D2 design is not taken into the family of D2c, because its reported block reads short of the leakage ratio (23.96 to 24.00 dB against 24 dB), and the front of D2c reads below that of D2 there: `s8_nadir_p2_k4_obo7` 4.92 dB by 0.15 dB, `s8_nadir_p2_k4_obo3` 1.49 dB by 0.14 dB, `s8_nadir_p2_k4` 3.21 dB by 0.13 dB, `s8_fixed_p2_k4` 12.71 dB by 0.12 dB and 11.71 dB by 0.02 dB. Between targets the straight line between the points of D2c can lie up to 0.08 dB below D2 at equal rate. The five targets and the leakage readings were recomputed here from the stored records. The report now lists them from the data.
  - DEC-44 item 1: the start of the fronts is the rate asked for at the lowest target up to about 0.01 bit/s/Hz; the low values of one case can be compared with each other, the middle and end values of different pairs are in general at different rates.
  - DEC-42: the reading chooses by the illumination measured after pulse shaping. The symbol-rate view and the view per unit DC power show the same designs and can therefore read lower than a design made for the target (2 targets, at most 0.05 dB; 15 targets, at most 0.10 dB). Stated in the report.
  - DEC-45, "The order of the designs does not change" under the 16QAM limit: holds for the differences at equal rate without a DC cap. Three of 76 values change sign (D4 − D3 per unit DC power at the middle rate of the main S case, −0.19 → +0.08 dB; D3 − D2 at DC load 0.45 at the low rate, −0.01 → +0.25 dB in S band and −0.05 → +0.03 dB in Ku band); each is within the search shortfall or the seed spread of D4 and shows no different order.
  - Search health: the count "D3 records the evaluator rejected" was 12 by a wrong label; of 750 stored starts that the solver reports as solved the common evaluator rejects none (recounted here: 831 starts, 750 solved, 0 rejected). Of 217 D3 records 39 have no design: at 25 designs were made and none measures the target, at 14 none was made. A mean drive at the overdrive cap no longer counts as the end of a search range (4 entries instead of 18). A new kind lists the 16 targets at which D4 has no design; these can be a real limit of D4 and the data do not decide.
  - The clipping baseline against D2 at the same target without clipping: D2c reads below D2 at 58 of 61 points without a DC cap (median −0.12 dB), which measures the coarser search of D2c, not a cost of clipping. The fixed "0.05 to 0.2 dB" of the earlier report is removed.
- **16QAM sensitivity.** Now a section of the results report with a figure (`results/c3/fig_evm16qam.png`) and the summary key `evm16qam`.
- **Open after this entry.** The generated paper and the Turkish notes still carry text findings (their scripts were not part of this step): among them the count of search-health entries in the notes (22, of which 16 are of the new kind and are not an artefact of the search), the distance to the next larger amplitude (0.47 dB at one Ku target), the statement on D3 starts, and the definition of the common range. A second reader measured the block scatter of the difference D3 − D2 on shared symbols (0.04 dB in S band, 0.06 dB in Ku band, 40 blocks, lowest target of the main cases); this was not repeated here and is not used in the texts. The report script still stops on a record without a leakage reading (no stored record lacks one).

### DEC-47 — C3: text findings applied to the generated paper and notes; remaining items of the report scripts; schedule and publication document

- **Decision (24 Dec 2026).** The open items of DEC-46 are applied in a second step of six parts (paper script, notes script, report scripts, remaining documents, a new document on schedule and publication, slide deck). Each part was written, checked by a second reader against the stored data and corrected. No stored result and no reported difference changes: `results/c3/summary.json` keeps every one of its 9782 values and gains 113 (keys `limits_readings` and `calibration.rule_distance`); `results/c3/detection/detection.json` is unchanged (key-by-key comparison before and after).
- **Generated paper (`scripts/c3_paper.py`).** No date in the front matter (the data files hold none). The abstract has a statement on the Ku-band cases. The discussion no longer lists a sensing metric with a receiver model as future work. The distance to the next larger amplitude comes from the summary (0.47 dB at one Ku target); the statement that D4 is resolved to this step only is removed. The statement on D3 starts gives the counts of DEC-46 and says that only the starts of the last calibration trial are stored. The comparison of D4 with D2c outside the main case is scoped to the 3 other S-band cases with the 24 dB limit and the reference saturation power that have D2c: +0.89 to +1.40 dB at the middle rate, at most 3.08 dB anywhere in the common range (rounded up; recomputed from the summary). The one-sided readings are stated per design and case, including that D3 has no short reading in the Ku band. D4 − D3 lies above the permitted-power ratio of its own case in one of the 8 cases (K = 2, by 0.28 dB at the middle rate); this is now stated. A section on the 16QAM limit is added.
- **Turkish notes (`scripts/c3_notes.py`).** The search list is given for all cases with the share of each group; the 16 records without a D4 design are named apart (15 of them under a DC cap) as a possible real limit of D4. Section 5 reports the detection results of both main cases at the lowest, middle and highest target instead of saying that there is no detection model, and marks the lead of D3 at the lowest Ku target as holding for the stored seed only. The heading of the limit sweep claims growth only where the total growth exceeds the seed spread of D4 (0.39 dB); the step from 24 to 27 dB at the −3 dB target is below it. Differences D4 − D3 no larger than the seed spread measured in the same band are named.
- **Report scripts.** `scripts/c3_report.py` no longer stops on a record without a leakage reading (dash in the tables; test added). New counts, printed with their scope: the short readings of the limit sweep (15 of 54 designs under a limit: D2 1, D3 2, D4 12; by up to 0.15 dB; recounted from `limits.json` with a separate script), and the designs made with a limit on their own error-vector magnitude (298: D2 78, D3 81, D4 139; six of them, all D4, measure more than 3 % below the rule, each with its reason; these counts are those of the writer and the second reader and were not recounted here). `scripts/c3_detection.py`: scope of two intro statements.
- **Tests.** Two tests of `tests/test_c3_report.py` were adapted after the merge: a hand-made front-reading entry now has every field the report writes (`taken_design`, `measured`), and the test of the search counts follows the notes' new all-case scope. No threshold or tolerance was changed.
- **Open item of DEC-44 (second check of the front reading).** Closed by the checks behind DEC-46 (a second reader recomputed the reading and found the five targets where D2c reads below D2; recounted here with a separate script) and by a further recount in this step (56 targets, 10 fronts). The limit stated there on the D2c search (margin grid, two-block validation) stands.
- **Schedule and publication (`docs/c3/TAKVIM_VE_YAYIN.md`, new).** Two separate estimates of the candidate's hours, both judgement and not measurement: core thesis up to submission 297 / 562 / 998 hours in the first (about 65 calendar weeks at 10 hours a week from 28 Dec 2026), about 670 hours in the second (about 89 weeks from 9 Dec 2026; 73 weeks at reduced scope). The 24 to 29 weeks of `docs/c3/OZGUNLUK.md` are superseded as an estimate; no plan date is fixed by this entry. Five candidates for a publication from simulation alone were assessed three times; none is recommended as a separate paper now. The decisions (weekly hours, scope, whether C1 pauses, when a publication is attempted) are the candidate's and are listed in the document and in `docs/c3/QUESTIONS.md`; DEC-32 (K8, K10a) stands until the candidate changes it.
- **Open after this entry.** A check of how the detection ranking depends on the symbol alphabet of the users (Gaussian symbols are drawn, the error-vector limit is that of QPSK) is running; its result goes to `results/c3/alphabet/`. The deliberate-error trial on this state is running (107 of 154 mutations tried so far, all caught). Still to do: a last consistency reading of the regenerated texts, the rebuild of `docs/c3/paper/paper.html` and `paper.pdf`, the slide deck, the hand-written sentence on the 16QAM order in `docs/c3/paper/sections_limits.md` (scope: equal rate, no DC cap, amplifiers of fixed size), stale statements in `docs/c3/VALIDATION.md`, `PLAN.md` and `docs/c3/literature/README.md`.

### DEC-48 — C3: the detection ranking of D3 and D4 for a data-only receiver depends on the symbol alphabet

- **Why.** The study draws Gaussian user symbols while its limit on the error-vector magnitude (17.5 %) is the value of the standard for QPSK. The report `results/c3/detection/DETECTION.md` ranks D3 ahead of D4 for a ground receiver that knows only the user data (S-band main case, all three targets reported here; Ku-band main case, lowest target). Single unrepeated trials with QPSK symbols had changed that sign.
- **Check (24 Dec 2026).** `scripts/c3_alphabet_check.py`, results in `results/c3/alphabet/`. Both main cases, three targets each, three seeds. D4 made again with QPSK symbols by the function behind the stored fronts; D2 and D3 driven by QPSK streams, unchanged, calibrated again and (Ku band, two targets) searched again. The same route with Gaussian symbols reproduces the stored records within 1.3e-05 dB. The leads were recounted from the per-design readings with a separate script and agree; a second reader repeated one D4 design and the D3 search in Ku band with their own scripts.
- **Result (D3 minus D4 in detection ratio, receiver with the user data only; a lead counts from 0.5 dB).**
  - S band, 0 dBi towards the satellite: with Gaussian symbols D3 leads in 9 of 9 combinations of target and seed (+1.4 to +3.9 dB); with QPSK it leads in none, also against the best D3 that was tried (−1.3 to −0.5 dB). At two of the three targets the lead of D4 is close to the margin: the firm statement is that D3 does not lead.
  - S band, 10 dBi: D3 stays ahead at 1.71 and 6.61 dB, by +1.6 to +2.4 dB instead of +7.5 to +8.4 dB; at −14.79 dB its lead falls below the margin.
  - Ku band: D3 leads with Gaussian symbols only at −9.56 dB (+0.6 to +1.0 dB); with QPSK this falls below the margin (+0.3 to +0.5 dB). At the two higher targets D3 has no lead with either alphabet.
  - Reason seen in the data: the user streams explain 0.82 to 0.89 of the D4 waveform in the sensing direction with Gaussian symbols and 0.98 to 0.99 with QPSK.
- **Decision.** Every text that says D3 detects better than D4 for a data-only receiver carries the condition "with Gaussian user symbols" and the QPSK result. The stored fronts, the detection report's numbers and the scenario are not changed: the study stays with Gaussian symbols, and whether the study should move to QPSK (a complete rerun) or keep the present alphabet with this limit stated is a question for the candidate, listed in `docs/c3/QUESTIONS.md`.
- **Not covered.** Other user layouts, 16QAM, multi-carrier signals (their time samples are close to Gaussian, so the QPSK values do not carry over to an OFDM downlink), a D3 designed for QPSK from the start, D2c.
- **CI and trial.** The commit of DEC-47 passes on Python 3.12 and 3.13. Of the deliberate-error trial 141 of 154 mutations are tried, all caught; the last 13 are running.

### DEC-49 — C3: result of the alphabet check carried into the texts; corrections to DEC-45 and DEC-48; deliberate-error trial complete

- **Decision (24 Dec 2026).** The condition "with Gaussian user symbols" and the QPSK result of DEC-48 stand at every place of the detection report, the Turkish notes and the hand-written documents that ranks D3 ahead of D4 for a receiver with user data. The paper draft states how the illumination difference D4 − D3 moves with the alphabet, as a sensitivity at three targets per main case. The numbers are read from `results/c3/alphabet/alphabet.json` when the scripts run. `results/c3/detection/detection.json` is unchanged byte for byte; no reported number of the study changes.
- **Correction to DEC-48.** S band, 10 dBi towards the satellite, QPSK, targets 1.71 and 6.61 dB: the lead of D3 over D4 is +1.5 to +2.4 dB (lowest stored value 1.548 dB), not +1.6 to +2.4 dB.
- **Correction to DEC-45.** "The seeds keep their order from target to target" holds at the low targets only; at 6.61 dB (S band) and 10.24 dB (Ku band) the order differs. The spread of D4 over three seeds is now known at two higher targets of each main case as well: 0.05 to 0.16 dB after pulse shaping (Gaussian symbols). The report texts are corrected and a test computes the range from the stored check.
- **Deliberate-error trial.** Complete on the present code: 154 of 154 mutations caught, none survived. It ran in several parts because of a time limit on one run. It is a sample and no proof, and does not cover the report and experiment scripts.
- **Open.** A last consistency reading of the regenerated texts; the build of the paper and the update of the slide deck; the choice of the symbol alphabet (question A12 of `docs/c3/QUESTIONS.md`) and the decisions listed in `docs/c3/TAKVIM_VE_YAYIN.md`.

### DEC-50 — C3: corrections from the last consistency reading of the texts

- **Decision (25 Dec 2026).** The paper draft, `RESULTS.md`, the Turkish notes, the detection texts and the documents were read once more against the stored data and the decision log, each part with a second reading of its findings: 24 findings, 22 confirmed, 2 partly, none refuted, and further points found by the second reading. What held is applied in the scripts and documents, and the texts are generated again. No design, front or detection value changes.
- **What changed in the statements.**
  - The case `s8_mid_p2_k4` was called "45° cell". Its cell is seen at 50° elevation (about 36° off nadir at the satellite), and it has 5.27 dB of link margins that the paper did not mention. The 16 × 16 case has another EIRP density and saturation power per element; this is now stated.
  - The largest D3 − D2 at low and middle rates in the S band, at most 1.42 dB, belongs to that case only. The other seven cases stay at or below 1.07 dB.
  - The conclusion of the paper read as if D3 were within 1.07 dB of the certified bound. The value is the gain of D3 over D2; the distance to the bound reaches 1.96 dB.
  - One citation in the introduction named a communication-only work as satellite ISAC; two sentences claimed priority for works without support in the reading records. Both are corrected.
  - The spread of D4 over seeds at higher targets (0.05 to 0.16 dB, DEC-49) replaces "not measured" in the 16QAM sections. The size below which a changed sign counts as open is 0.22 dB at the low rate and 0.16 dB elsewhere; the three sign changes listed there stay the same. The sign of D4 − D3 per unit DC power at the middle rate (−0.19 dB) stays uncertain.
  - A receiver with user data only and no reference antenna detects D3 better than D4 in S band with Gaussian symbols, except in the two-user case at 3.70 and 8.00 dB, where D4 leads by 4.8 and 7.0 dB.
- **Redefinition.** `evm16qam.*.targets.*.rule_binds` in `summary.json` counts only targets with a design; six values fall by one or two. In `detection.json` one case label changes. All other stored values are the same.
- **Limits of the reading.** Listed in `docs/c3/VALIDATION.md`, Section 3.
- **Open.** The decisions of the candidate and the advisor: weekly hours and scope, C1, publication, symbol alphabet (`docs/c3/TAKVIM_VE_YAYIN.md`; `docs/c3/QUESTIONS.md`, A6, A7, A10 and A12).

### DEC-51 — C3: scope, hours, C1, publication and symbol alphabet; gate for a simulation-only paper

- **Decisions (25 Dec 2026, the candidate's answers to four questions).**
  - *Scope and hours.* **Reduced scope** (one small amplifier, the two main experiments, a short echo section, about 25 sources; `docs/c3/TAKVIM_VE_YAYIN.md`, A.2). The candidate logs the hours actually worked for four weeks; the plan is then scaled to the measured rate. The scope becomes final with the advisor.
  - *C1.* **Paused** until the first amplifier sweep of C3. Code, reports and the reading list stay in the repository. This replaces item K10a of DEC-32.
  - *Publication.* **A simulation-only paper is attempted before the thesis is submitted**, against the assistant's recommendation to wait. Estimated extra work 87 to 110 h, 9 to 11 weeks at 10 h a week. The estimate of 73 weeks for the reduced scope does not contain it; added as a plain sum (not simulated again) this gives about 82 to 84 weeks. Which candidate is developed, and for which venue, is chosen with the advisor.
  - *Symbol alphabet (A12).* **QPSK is added for the two main cases at all 12 targets.** Gaussian symbols stay the main case, the stored fronts stay valid, and the other 12 fronts get no QPSK result.
- **Extension of the QPSK check.** `scripts/c3_alphabet_check.py --all-targets`: the same jobs, seeds (three) and tolerances as DEC-48 for the remaining nine targets of each case. The control with Gaussian symbols must reproduce the stored records within the same 0.05 dB; seeds and tolerances are not changed for a point that fails. It also gives the spread of D4 over three seeds at every target.
- **Gate for candidates (b) and (e), fixed before it is computed.** "Middle targets" are 2.437, 4.437 and 5.937 dB of the main Ku case. Five user layouts: the stored one and four drawn from one seed that is fixed before the first run. Gaussian symbols decide; QPSK is reported next to them.
  - *G1, strength of the baseline.* D2 is given a power knob per user, an uneven drive of the elements, and a variant that knows only one scalar distortion level. The gate holds if the median over the layouts of D3 minus the best of these designs is at least 0.5 dB in illumination at each middle target, with given amplifiers and no DC cap.
  - *G2, same error accounting.* D3 and D4 are compared with the error-vector magnitude defined in the same way for both. The gate holds if D4 still loses at least 0.5 dB of array gain against D3 at the middle targets.
  - *G3, equal DC power: known to fail before the gate.* In the stored fronts D3 − D2 at a DC load of at most 0.60 is 0.01, 0.00 and 0.00 dB at the three middle Ku targets (1.25, 1.16 and 1.00 dB without the cap), and at most 0.43 dB at any Ku target. So no text may claim a gain of the amplifier-aware design at equal DC power in Ku band; what can remain is a statement on given amplifiers without a DC limit.
  - *If G1 fails,* (b) stays a section of the thesis; if G2 fails, (e) is reduced to its radiated-power term. A failed gate is reported as it is; limits, layouts and seeds are not changed afterwards.
- **Conditions of any submission.** The candidate has read the cited works in full (DEC-32); the advisor agrees with the candidate, the claim and the venue; the author rules of the venue on declaring tools are checked and followed (DEC-33 covers the repository texts, not the rules of a publisher); no novelty sentence says "first".
- **Not decided.** New dates of the two gates of the experiment (`TAKVIM_VE_YAYIN.md`, A.4), the publication candidate, the venue.

### DEC-52 — C3: echo part of the bench plan written; candidate (f) for a paper examined and dropped

- **Echo part (25 Dec 2026).** `docs/c3/EXPERIMENT_PLAN.md` is version 0.5. It marks the parts that the reduced scope of DEC-51 leaves out and adds E6: an echo and a direct path are added in software to the captures of E1 and E2; the prediction is committed to the repository before the first sweep capture. No amplifier capture is added; Step 1 gains a table of 42 captures of the radio alone.
- **Proposed criteria, before any measurement.** E6a at most 0.3 dB in the detection ratio and at most 0.1 dB in its coherence part (no direct path); E6b at most 0.5 dB (direct path of 12 and 22 dB per symbol, ideal and data-only references); E6c at most 0.5 dB (22 dB, amplifier model as reference); chain check at most 0.2 dB. The criteria of E1 to E4 are unchanged.
- **Status of these criteria.** They are a proposal: the candidate and the advisor approve or change them before the first measurement (`EXPERIMENT_PLAN.md`, Section 13, item 5). Without a direct path, E6 nearly repeats E1 and comes close to a stopping criterion of `OZGUNLUK.md`, Section 4.
- **Candidate (f).** "At equal DC power, amplifier awareness gains nothing" was examined with the stored fronts and then challenged separately. Dropped as a paper: largely a consequence of the class-B power law in line of sight, not true at low targets of the S band (up to 0.55 dB in the main case, 1.41 dB in the 50° cell at nearly equal load), and close to a published result (arXiv 2206.03936, relevant passages read only). It may become a conditional paragraph of the thesis (`docs/c3/TAKVIM_VE_YAYIN.md`, B.4).
- **Gate G3 of DEC-51 is tied to the EVM limit of 17.5 %.** At 12.5 % the difference under the same cap is 0.89, 0.68 and 0.44 dB, but D2 then draws less DC power (load 0.53 to 0.56 against 0.60).
- **Documents.** `docs/c3/SIPARIS_OZETI.md` (order summary) and `docs/c3/TEZ_ISKELETI.md` (outline and 28 sources) are new. DEC-29 stands: the amplifier is ordered after Step 1.
- **Open.** Code for E6 (`EXPERIMENT_PLAN.md`, Appendix C) and its dry run in the repository.

### DEC-53 — C3: QPSK result at all targets of the two main cases

- **Run (25 Dec 2026).** The check of DEC-48 was extended to all 12 targets of both main cases, with the same three seeds and tolerances (DEC-51). 10.3 h of processor time in all. The control with Gaussian symbols reproduces the stored records to within 2e-5 dB. The six targets computed for DEC-48 are unchanged.
- **Compared targets: 11 in S band, 10 in Ku band.** At 7.01 dB (S) and at 10.94 and 11.44 dB (Ku) the stored front lacks D2 and D3; these targets are listed separately. With QPSK symbols, D4 has a design at all three, and D2 and D3 calibrated for QPSK have one at the first two.
- **Result, receiver with user data only and no reference antenna** (D3 minus D4 in detection ratio; QPSK with the best variant of D3 that was tried; "ahead" means 0.5 dB or more).
  - S band, 0 dBi towards the satellite: Gaussian symbols, D3 ahead at all 11 targets (+1.4 to +4.0 dB); QPSK, at none (-1.3 to -0.2 dB).
  - S band, 10 dBi: Gaussian, D3 ahead at all 11 (+6.2 to +8.9 dB); QPSK, ahead at the six targets from 1.71 dB up (+1.5 to +3.3 dB) and at none of the five below (-1.0 to +0.4 dB).
  - Ku band, 0 and 10 dBi: Gaussian, D3 ahead at the lowest target only; QPSK, at none (-0.7 to +0.5 dB).
- **Illumination, D4 minus D3 after pulse shaping (matched).** With QPSK and the variant of D3 that illuminates most: S band +0.8 to +2.1 dB, Ku band -0.5 to +0.7 dB (Gaussian: -0.2 to +2.5 and -0.6 to +2.0 dB).
- **One extension of the search, made after a first look at the result.** At 7.44 dB in Ku band the calibration for QPSK had stopped at a D3 that measured 1.77 dB above its target, and the further search of DEC-48 did not start, because the only admissible design had no limit of its own to start from. The search now starts there from the largest limit whose design keeps the rule. This favours D3 (from -1.3 to -0.65 dB) and changes no other target. The design still measures slightly more than 0.15 dB above the target, so the detection report would not rank it.
- **Reading.** The statements of DEC-48 and DEC-49 now hold at every compared target instead of three. Every sentence that ranks D3 above D4 for this receiver keeps the condition "with Gaussian user symbols" and names the QPSK result.
- **Not covered.** The other 12 fronts, D2c, 16QAM, a D3 designed for QPSK from the start, and OFDM.

### DEC-54 — C3: code and dry run of the echo part E6; one check still to be settled

- **Added (25 Dec 2026).** `src/satisac/post/echo.py`, `scripts/c3_echo.py` (writes the prediction file, judges the captures), `scripts/c3_echo_dryrun.py` with its report `results/c3/echo/ECHO_DRYRUN.md`, and tests. `docs/c3/EXPERIMENT_PLAN.md` is version 0.6; its E6 numbers come from this dry run, except three that the plan marks. Nothing has been measured.
- **Dry run.** All eleven verdict rows are those the plan states. No threshold of E1 to E4 or E6 was changed. Two separate checks gave 13 points; all held and were applied.
- **Weakness found in the software check of E6.** The plan accepts at most 0.2 dB between the formula and an echo added in software. The carrier leakage of the radio shifts that echo by an amount that more noise draws do not remove, so correct software would fail the check in roughly 9 % of the runs (another estimate: 16 %) with the assumed typical radio. A failure withholds every E6 verdict.
- **Open, for the candidate and the advisor before the first capture** (`EXPERIMENT_PLAN.md`, Section 13, item 6): (a) keep the rule, which applies if nothing is chosen; (b) leave the zero-frequency line out of this check only, recommended there; (c) keep it and write a rule for that failure. The criteria of E6 are still a proposal (DEC-52).
- **Still to be written.** The capture script, the curve of Step 3 from its eight signals, the radio table of Step 1.

### DEC-55 — C3: texts brought to DEC-53; seed spread of D4 at higher targets corrected

- **Texts (25 Dec 2026).** Documents, generated reports, paper draft and thesis outline now give the QPSK result at all compared targets. Two separate readings raised 16 points; all held and were applied. No stored number changed.
- **Seed spread of D4 above 0 dB.** DEC-49 gave 0.05 to 0.16 dB from two targets per case. With three seeds at every compared target, the illumination after pulse shaping of the design a front takes ranges over 0.07 to 0.16 dB in S band and 0.05 to 0.21 dB in Ku band; designs made for 4.44 dB in Ku band range over 0.37 dB. In the 16QAM sections the size below which a changed sign counts as open is therefore 0.21 dB for Ku band above the low rate (S band stays at 0.16 dB). The same three sign changes are listed as before.
- **Publication candidates.** (a), (c) and (e) read weaker with QPSK (`docs/c3/TAKVIM_VE_YAYIN.md`, B.3). The scores were not changed.
- **CI.** Commit `dd0f489` was pushed before the texts that depend on it, so its text tests failed until this change.
- **Not checked.** The slide deck against DEC-53.

### DEC-56 — C3: result of the publication gate of DEC-51 (G1 holds, G2 fails)

- **G1 holds.** Main Ku case, targets 2.437, 4.437 and 5.937 dB, five user layouts (the stored one and four drawn from
  seed 20261225), Gaussian symbols. D2 was given per-user power, uneven drive over the elements, one scalar level of
  distortion, and the last two together. The median of D3 minus the best of them, at symbol rate, is +1.50, +1.32 and
  +1.14 dB (threshold 0.5 dB); the 15 single points lie between +0.97 and +2.17 dB. The added freedom improves D2 by at
  most 0.09 dB. A further search after the verdict found nothing better.
- **Conditions of the G1 statement.** Given amplifiers and no limit on DC power. D3 draws 23 to 46 % more DC power;
  per unit of DC power the medians are +0.17, +0.10 and +0.09 dB, and at a DC load of at most 0.60 they are +0.05, 0.00
  and 0.00 dB. With QPSK symbols, precoders not redesigned, the medians are +1.64, +1.29 and +1.04 dB (not deciding).
- **G2 fails.** Loss of array gain of D4 against D3 after pulse shaping, median over the same layouts: 0.06, -0.15 and
  -0.11 dB when all interference counts as error in both designs, -0.16, -0.05 and -0.27 dB when it counts in
  neither. D4 has more array gain than D3 at 8 and 9 of the 15 points. With QPSK symbols, which do not
  decide, D4 has more array gain than D3 on every layout and at every target, by 0.14 to 0.74 dB.
- **Correction.** The first version of the G2 script used the stored layout with three seeds of the symbols in place of
  the five layouts, which departs from DEC-51, and its report did not say so. An independent check found it. Its verdict
  was "fails" too, but its conclusion (D4 loses array gain everywhere, only the size is missing) was wrong and is
  withdrawn. The corrected reading is not blind: results on the stored layout, and a check of the drawn layouts at two
  targets, were known when it was fixed. The search under the second definition was changed after one deciding design had
  been seen; the change works against the gate. Threshold, targets and definitions were not changed.
- **Completed after the verdict.** DEC-51 asks for QPSK next to the Gaussian result. For the four drawn layouts of G2 it
  was missing at first and was computed afterwards (60 designs).
- **Consequences.** Candidate (b) of `TAKVIM_VE_YAYIN.md` stays, as a narrow case study with the conditions above.
  Candidate (e) is reduced to its term of radiated power, which depends on layout and symbols (+0.36 to +1.74 dB with
  Gaussian symbols, -0.33 to +0.70 dB with QPSK), and does not carry a paper. No text may claim that a constant envelope costs array gain.
- **By-product.** First check of other user layouts: in the main Ku case at these three targets the order D4 above D3
  above D2 in illumination holds on all five layouts (D4 minus D3 +0.58 to +2.17 dB after pulse shaping, D3 minus D2 +1.0
  to +2.2 dB). With QPSK D4 stays above D3 there, at the lower two targets in the median by only 0.16 to 0.38 dB. Other
  targets, the S band and detection were not checked.
- **Prior work.** By the works found, read partly or as abstracts, neither (b) nor (e) can be claimed as a new principle.
  Two works must be read in full before anything is written for submission: a student thesis of Lund University of
  2026 on distortion-aware power allocation, and Tsinos et al. 2020.
- **Open, with the advisor.** Whether (b) is developed, and the venue: `docs/danisman/MAKALE_SECIM_NOTU.md`.

### DEC-57 — C3 measurement: the radios are driven with UHD and Python

- **Decision (31 Dec 2026, candidate).** "UHD ve Python", chosen over GNU Radio. The B210 is driven through the Python
  interface of UHD. The ADALM-Pluto needs another library (pyadi-iio); its support is added after the B210 has been run once.
- **Consequence.** `scripts/c3_bench_capture.py` plays the frames and stores captures in the format that
  `scripts/c3_bench_steps.py` and `scripts/c3_echo.py` read. It applies the rules of `EXPERIMENT_PLAN.md`, Section 5, that can be
  checked by numbers before the radio is opened. No rule and no threshold was changed.
- **State.** Tested on a simulated radio only. The calls to UHD follow its source and have not met hardware.
- **Open.** Operating system and UHD version of the laboratory computer.
- **Completed (31 Dec 2026, candidate).** The laboratory computer runs Windows. UHD 4.11.0.0 with Python 3.13: of the
  Windows packages of UHD only this pair accepts numpy 2, which the project needs. Steps: `docs/c3/KURULUM_WINDOWS.md`.

### DEC-58 — C3: sensitivity of the permitted output power to measured amplifier curves

- **Decision (31 Dec 2026, candidate).** "Tabloya başla": the table proposed as E-1 in `EKARASTIRMA.md` and E-4 in
  `AKADEMIKEKARASTIRMA.md` is computed. It looks only at the output power the emission rules permit (constant envelope over
  Gaussian). No design is run again, no stored result, threshold or acceptance criterion changes, and the Rapp law with s = 2
  stays the main case (DEC-32, K5).
- **Curves.** The memoryless polynomials of Table III of arXiv 2610.19889 (a GaN amplifier at 8 GHz and a second amplifier at
  7.2 and 15 GHz; the receiver amplifier of that table is left out). The coefficients of 3GPP TR 38.803 are not used: whether
  they may stand in a public repository is a question for the advisor.
- **Fixed before the run.**
  - A polynomial is valid up to the largest input amplitude of its measurement. What the amplifier does above it is not known
    from the polynomial, so it is a parameter: the *headroom*, the saturation output above the output at the end of the curve.
    Headroom 0 holds the last output. For the GaN amplifier the paper gives two further points: the largest measured peak
    output, 34.5 dBm (a lower bound of the saturation output), and the data-sheet value, 36.4 dBm. For the second amplifier no
    saturation output is given; 0, 2 and 4 dB are shown.
  - With headroom the polynomial is used up to 0.9 of the range and continued by the Rapp law that has the same output and the
    same slope there and the given saturation output. Splice points 0.8 and 0.95 are shown as a check.
  - Rules: those of the two main cases as in the stored results, through the same function (`study.drive_limits`); in addition
    a leakage ratio of 30 dB alone, the second limit of the bench plan.
  - Control: the row Rapp s = 2 must give the stored values (1.84 and 0.26 dB) within 0.01 dB.
  - Reading: the ratio is called sensitive to the curve if it moves by more than 0.5 dB from the value with s = 2, the margin
    already used to tell designs apart. Every row states the share of samples beyond the measured range.
- **Known before the rule was written.** Trial values with headroom 0 (S band, 24 dB): 2.26 dB, and 2.04 dB without the phase
  shift. No value with headroom had been computed.

### DEC-59 — C3: does the gain of D3 survive a softer amplifier curve? Rules before the run

- **Decision (31 Dec 2026, candidate).** "D2 ve D3 denemesini koş": D2 and D3 are designed again for softer amplifier curves.
  This is a sensitivity check. The Rapp law with s = 2 stays the main case; no stored result, threshold or acceptance
  criterion changes, and the outcome is reported whichever way it goes.
- **Written and pushed before the first design was made on any of these curves.** Known at this point: the results with
  s = 2 and s = 3 and with the ideal clipper, the gate G1 (DEC-56) and the permitted output powers of DEC-58. Numerical checks of
  the curve (derivatives, quadrature, analytic against Monte Carlo values for conjugate beams) were made; they compare no designs.
- **Curves.** Rapp s = 1; the GaN curve of DEC-58 with its phase shift and a headroom of 3.9 dB (data-sheet saturation). As a check
  the same curve with 2.0 dB (largest measured peak). Splice 0.9. D2 compensates the gain and phase of the curve per element
  and D3 is designed on the curve itself: both know the amplifier exactly.
- **Cases.** The two main cases with their rules, the drive cap of 10 dB, symbols, seeds and search settings of the stored results.
  The SINDR targets are the stored absolute values, since the demand of the users does not depend on the amplifier: Ku 2.437, 4.437
  and 5.937 dB (those of G1); S −14.787, −2.787, 1.713 and 5.213 dB. Ku with the five layouts of G1 for s = 1 and GaN 3.9 dB; the
  stored layout alone for GaN 2.0 dB and for all of S. The mean permitted output is lower on softer curves, so high targets
  may be out of reach; that is reported as such.
- **Baselines.** D2, and the stronger ones of G1 (`users`, `taper`, `scalar`, `both`), through the unchanged code of the gate. Left out
  for time: `both` designed for the DC cap, which G1 also counted among the baselines without a cap.
- **Reading, Ku (the claim of the paper).** The rule of G1, for each curve: at each of the three targets the median over the five layouts
  of D3 minus the best baseline is at least 0.5 dB. If it holds for both curves, the claim does not hang on the assumed curve within
  what these curves test. If it fails for one, the claim is restricted to the curves it holds for, and the text says so.
- **Reading, S.** One layout, so no verdict: D3 − D2 and D3 − best baseline are shown beside those with s = 2. A change of more than
  0.5 dB at a target is called sensitive (margin of DEC-58).
- **Equal DC power.** D3 − D2 at a DC load of at most 0.60 is reported (medians in Ku), without a verdict: G3 already failed at s = 2.
- **Controls.** With s = 2 the script must give the stored D2 and D3 within 0.05 dB (tolerance of DEC-48) at one Ku and all S targets.
  For every kept design the analytic illumination and SINDR must agree with a Monte Carlo simulation of the curve within 0.1 dB.
- **Known limits.** In Ku most samples lie above the measured range of the GaN curve, and the cap of 10 dB, not a rule, stops the drive.
  The review of DEC-58 found this, and a run with the cap at 25 dB confirms it: the constant-envelope ratio is then 0.26–0.28 dB
  against 0.25 dB with s = 2. The GaN rows of Ku therefore test a soft curve with a phase shift, not a measured amplifier.
  The share of samples beyond the range is given with every GaN row.
- **Changed before the first run.** `both` designed for the DC cap is computed as well: it was the best baseline at some points of G1,
  and leaving it out would favour D3. The list of baselines is now that of G1 without exception.

### DEC-58, completion

- **Completed (31 Dec 2026), after an independent recomputation and a review of code and text.** The recomputation, written without reading
  the code here, agrees within the spread of the symbol draw. Largest change against s = 2 for the GaN curve with headrooms 2.0 and
  3.9 dB: S 0.38 dB, 30 dB alone 0.40 dB; neither passes 0.5 dB. Report: `results/c3/PA_SENSITIVITY.md`.
  - Ku is **not tested** by this curve: the cap of 10 dB stops the drive. With the cap at 25 dB the ratio is 0.26–0.28 dB.
  - The 30 dB row lies close to the threshold: over twelve further symbol draws the change is 0.39 dB on average, 0.25 to 0.51 dB.
  - Taking the verdict from the six GaN rows with phase was a choice made after the rule was written. Over all rows, eight at 30 dB
    exceed 0.5 dB: the ideal clipper, the GaN curve without its phase shift (six) and the second amplifier at 7.225 GHz with headroom 0.
  - Also known before the rule was written, and missing in the list above: 3.21 dB (GaN, headroom 0) against 2.70 dB at 30 dB, and 2.22 against
    1.83 dB at 24 dB, from 8192 symbols (`AKADEMIKEKARASTIRMA.md`, 2.3). The 30 dB row is therefore not a blind test. Rules and results
    entered the repository in one commit, so its history cannot show their order.

### DEC-59, completion

- **Result (1 Jan 2027): the rule holds for both softer curves.** In Ku the median over the five layouts of D3 minus the best baseline is
  +2.27/+2.04/+1.79 dB with Rapp s = 1 and +2.09/+1.87/+1.62 dB with the GaN curve (headroom 3.9 dB) at 2.437/4.437/5.937 dB, against
  +1.50/+1.32/+1.14 dB with s = 2; the threshold was 0.5 dB. The smallest single value is +1.48 dB. Within what these curves test, the claim
  of the paper does not hang on the assumed curve. Report: `results/c3/CURVE_DESIGNS.md`.
- **S, one layout, no verdict.** No target moves by more than 0.5 dB, so none is called sensitive. D3 − D2 stays at 1.06 to 1.19 dB at the
  lowest target; the 0.20 dB at 1.713 dB goes to 0.00 dB with s = 1 and with GaN 3.9 dB. The larger gain on softer curves is seen in Ku only.
- **Controls passed.** With s = 2 the stored D2 and D3 come back within 0.001 dB; analytic and Monte Carlo values agree within 0.04 dB.
  A second evaluation of the stored precoders, written independently, found no error in the records.
- **DC load of at most 0.60, no verdict.** D3 − D2 in Ku: +1.06/+0.67/+0.30 dB with s = 1 and +0.90/+0.51/+0.06 dB with GaN 3.9 dB. This is
  **not a comparison at equal DC power**: with s = 1 the error-vector rule stops D2 at a load of 0.52 to 0.60 while D3 uses the whole 0.60.
- **Added after these results were seen, no verdict:** D3 designed again at the DC load that D2 really draws, wherever the two
  loads differ by more than 0.1 %. Two rough checks outside the study's calibration put the medians for s = 1 near +0.2 dB and below.
- **What this does not show.** Both designs know the curve exactly. The drive cap of 10 dB stops the drive in Ku. That a more non-linear
  amplifier gives a larger gain is published for other settings and is not a finding of this study.
- **Result of the addition (1 Jan 2027).** At the DC load that D2 really draws, the medians of D3 − D2 in Ku are +0.02/0.00/0.00 dB with s = 2,
  +0.22/+0.12/+0.04 dB with s = 1 (single layouts −0.01 to +0.94 dB) and +0.71/+0.38/+0.06 dB with GaN 3.9 dB. Designing D2 again changes it
  by up to 0.06 dB, so smaller differences carry no meaning. No text may claim a gain at equal DC power from the values at "at most 0.60";
  for softer curves the values here are quoted, with the spread over the layouts.
