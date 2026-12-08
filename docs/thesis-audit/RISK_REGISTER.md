# RISK_REGISTER.md

**Version:** 0.1 (initial, from Phases 1 to 5) · **Date:** 8 Dec 2026

Scales: probability and impact are Low, Medium or High. Decision deadlines are relative to **T0**, the date the direction is approved, because the calendar constraints of the thesis are not yet known (see `OPEN_ISSUES.md`, OI-01). The register will be re-baselined with calendar dates in Phase 6.

Fallbacks follow the rule in the master prompt: they keep the research question where possible. Where a fallback changes the question, the register says so.

---

## 1. Register

### R-01 Novelty erosion
| Field | Entry |
|---|---|
| Description | The core contributions (EC1, EC3) turn out to be published already. The cluster is dense and one paper (Ma et al., arXiv:2511.06060) has not been read |
| Probability / Impact | High / High |
| Technical consequence | The thesis has no defensible contribution statement even if all simulations work |
| Early warning | A paper found with anchor-free identifiability results for a structured orbit error, or with the correlated uplink-synchronisation analysis |
| Mitigation | Literature gate: read the twelve priority papers in full before any new code. Record the outcome per gap hypothesis |
| Alternative | Narrow to EC3 with EC2 as foundation. If both G1 and G2 are closed, switch to the fallback direction (this changes the research question) |
| Decision deadline | T0 + 3 weeks |

### R-02 Framing: positioning accepted as ISAC or not
| Field | Entry |
|---|---|
| Description | The department or examiners read ISAC as radar-type sensing and consider a positioning thesis off-topic |
| Probability / Impact | Medium / High |
| Technical consequence | Late re-scoping, or a thesis title that does not match its content |
| Early warning | Advisor hesitates on the title; seminar committee asks "where is the sensing" |
| Mitigation | Put the question to the advisor with the one-paragraph argument in `THESIS_TOPIC_SELECTION.md` Section 3.3. Keep supporting analysis S2 |
| Alternative | Promote S2 to the core, which is the fallback direction |
| Decision deadline | T0 + 2 weeks, and in any case before the seminar abstract |

### R-03 Identifiability collapse under a realistic nuisance set
| Field | Entry |
|---|---|
| Description | With three-dimensional, time-varying orbit error and per-satellite clock residuals, the position is not identifiable for realistic numbers of satellites and windows |
| Probability / Impact | Medium to High / Medium |
| Technical consequence | No positive accuracy result. The estimator diverges or returns the prior |
| Early warning | Smallest singular value of the scaled information matrix at numerical noise level from stage N3 onward; bound equal to the prior-only bound |
| Mitigation | Introduce nuisances in stages N0 to N5 and stop at the first stage that breaks. Report which prior strength restores identifiability |
| Alternative | Present the identifiability boundary itself as the result (research question unchanged). Add reference-station aiding as an extension only if time allows |
| Decision deadline | Identifiability gate, to be dated in Phase 6. Provisional: T0 + 8 weeks |

### R-04 Orbit-error statistics cannot be justified
| Field | Entry |
|---|---|
| Description | No truth orbits are available. The prior covariance is a guess, and conclusions depend on it |
| Probability / Impact | Medium / Medium |
| Technical consequence | Results are conditional on parameters an examiner can dispute |
| Early warning | Full-text reading yields no consistent magnitudes for radial, along-track and cross-track errors |
| Mitigation | Take ranges from the cited experimental papers. Present every result as a curve against orbit-error magnitude, not at one value |
| Alternative | Calibrate against public operator orbit data compared with public two-line elements (in-scope item 9). The research question is unchanged |
| Decision deadline | T0 + 6 weeks |

### R-05 Measurement noise not credible
| Field | Entry |
|---|---|
| Description | Delay and Doppler variances stay as assumed constants. This audit showed the headline conclusion reverses between 1 Hz and 1 kHz Doppler noise |
| Probability / Impact | High if not addressed / High |
| Technical consequence | The statement of which error source dominates is unsupported |
| Early warning | Any result quoted at a single noise value |
| Mitigation | Derive variances from reference-signal parameters and a link budget. Enforce the threshold SNR. This is in-scope item 1 |
| Alternative | If a full link budget is not available in time, sweep C/N0 over a stated range and show the conclusions over the whole range |
| Decision deadline | Before any Monte Carlo result is used in the seminar |

### R-06 Artefact fragmentation and loss
| Field | Entry |
|---|---|
| Description | The repository, the harness, the earlier review and the waveform study are not in the project store. Two code lines exist |
| Probability / Impact | High (it has already happened) / Medium |
| Technical consequence | Work is repeated, or two versions with different results coexist |
| Early warning | A number in a document that cannot be regenerated |
| Mitigation | One canonical repository under version control, pushed to a remote. Upload it to the project. Archive the other code line |
| Alternative | Rebuild from the audited starter script, at a cost of roughly two to three weeks |
| Decision deadline | T0 + 1 week |

### R-07 Scope creep and topic drift
| Field | Entry |
|---|---|
| Description | The project has eight plans, three "main candidates" and four pillars in its concept. New directions have repeatedly displaced unfinished ones |
| Probability / Impact | High / High |
| Technical consequence | No direction reaches thesis depth |
| Early warning | A new plan document; a new simulation not listed in the approved scope; work on edge computing, OTFS, beamforming or any of plans 01 to 07 |
| Mitigation | Scope frozen by decision PD-1. Any addition needs a decision-log entry stating its value, its cost in weeks, and what is removed in exchange |
| Alternative | None. This is a discipline risk |
| Decision deadline | Continuous. Reviewed at every gate |

### R-08 Unverified citations and AI-assisted text
| Field | Entry |
|---|---|
| Description | Most references in the project were collected by an AI assistant and many were never read. Project text and code were AI-generated |
| Probability / Impact | High / High (academic integrity) |
| Technical consequence | A wrong or non-existent citation in the thesis; a contribution statement the candidate cannot defend; a breach of institutional rules |
| Early warning | A reference in a draft without a "read in full" mark; a derivation the candidate cannot reproduce by hand |
| Mitigation | A reference enters the thesis only after the candidate has read it. Keep the verification tag per source. Re-derive the central equations by hand. Check and follow the institution's AI-use policy and disclose accordingly |
| Alternative | None |
| Decision deadline | Policy check: T0 + 2 weeks. Reading rule: continuous |

### R-09 No real data
| Field | Entry |
|---|---|
| Description | All results are synthetic |
| Probability / Impact | Certain / Low to Medium |
| Technical consequence | External validity is limited |
| Early warning | Not applicable |
| Mitigation | State as a limitation. Make the synthetic model transparent and reproducible. Use parameter ranges from experimental papers |
| Alternative | In-scope item 9 (public orbit data) |
| Decision deadline | None |

### R-10 Calendar and effort unknown
| Field | Entry |
|---|---|
| Description | Seminar date, thesis deadline and weekly effort are not known. The candidate works full time |
| Probability / Impact | Unknown / High |
| Technical consequence | The roadmap cannot be sized; the minimum viable thesis may still be too large |
| Early warning | Not applicable |
| Mitigation | Obtain the three values before Phase 6. Size the minimum viable thesis to the available effort and cut in-scope items 7 to 9 first |
| Alternative | Reduce the minimum viable thesis to nuisance stages N0 to N2 plus S1 |
| Decision deadline | Before Phase 6 starts |

### R-11 Candidate's command of the theory
| Field | Entry |
|---|---|
| Description | The course's diagnostic, knowledge checks and Stage 1 gate were never answered. Mastery of estimation theory at the level needed to defend a hybrid-bound thesis is not evidenced |
| Probability / Impact | Medium / High |
| Technical consequence | Difficulty at the seminar and defence; inability to detect errors in generated material |
| Early warning | A central derivation cannot be reproduced without assistance |
| Mitigation | Before the seminar: derive by hand the Doppler and delay Jacobians, the Fisher matrix, the Schur complement and the mismatch covariance; answer the Stage 1 gate; explain the three ambiguity hypotheses on a whiteboard |
| Alternative | None |
| Decision deadline | Before the seminar |

### R-12 Model simplifications hide effects
| Field | Entry |
|---|---|
| Description | Circular two-body orbits, no atmosphere, no light-time correction, static terminal |
| Probability / Impact | Low to Medium / Medium |
| Technical consequence | A conclusion that fails under a more complete model |
| Early warning | Sensitivity runs change a conclusion qualitatively |
| Mitigation | State each simplification. For each, give an order-of-magnitude argument that it is smaller than the effects studied, or a sensitivity run |
| Alternative | Add the missing term as a bounded nuisance |
| Decision deadline | Before results are frozen for the thesis |

### R-13 Numerical conditioning
| Field | Entry |
|---|---|
| Description | Condition numbers of 1e8 to 1e10 were measured for the augmented information matrix |
| Probability / Impact | Medium / Medium |
| Technical consequence | False rank conclusions; unstable estimator |
| Early warning | Rank changes with the choice of units; results change between solvers |
| Mitigation | Scale the state. Use QR or a square-root information form. Decide rank from singular values of the scaled matrix with a stated tolerance. Test against analytic cases |
| Alternative | Extended-precision check for the rank experiments only |
| Decision deadline | Before the identifiability gate |

### R-14 Sensing link budget does not close
| Field | Entry |
|---|---|
| Description | With flux-density-compliant EIRP the bistatic detection range is a few kilometres for small targets |
| Probability / Impact | High / Low for the primary direction, High for the fallback |
| Technical consequence | Supporting analysis S2 is limited to large targets or long integration. The fallback direction needs a carefully chosen scenario |
| Early warning | Required integration time exceeds the coherence limit from range and Doppler migration |
| Mitigation | Keep S2 as a bound for a stated scenario. Use compliant EIRP everywhere |
| Alternative | Drop S2 from the thesis. For the fallback: large targets, or a terrestrial multistatic scenario with the same mathematics |
| Decision deadline | When S2 is scheduled in Phase 6 |

### R-15 Environment and solver dependence
| Field | Entry |
|---|---|
| Description | One course result changed with the solver version. No environment is pinned |
| Probability / Impact | Medium / Low |
| Technical consequence | Results that cannot be regenerated later |
| Early warning | A re-run that differs beyond Monte Carlo error |
| Mitigation | Pin versions, record them with every result, avoid external solvers in the thesis core |
| Alternative | Not applicable |
| Decision deadline | With the canonical repository (T0 + 1 week) |

---

## 2. Critical dependencies

| Dependency | Risk IDs | What it blocks |
|---|---|---|
| Advisor agreement on topic and framing | R-02, R-07 | Everything after Phase 5 |
| Outcome of the literature gate | R-01 | The contribution statement, and therefore the seminar |
| Access to the 27 Oct repository | R-06 | The starting point of Phase 6 |
| Calendar and effort | R-10 | The roadmap |
| Requirement values from the 3GPP specifications | part of R-05 | Supporting analysis S1 |

---

## 3. Ranking

| Rank | Risk | Reason |
|---|---|---|
| 1 | R-07 scope creep | The only risk that has already cost the project time, and the one most likely to prevent completion |
| 2 | R-01 novelty erosion | High impact, but cheap to test |
| 3 | R-08 citations and integrity | High impact, fully avoidable |
| 4 | R-02 framing | One conversation resolves it |
| 5 | R-05 noise credibility | Technical, well understood, in scope |
| 6 | R-03 identifiability | A technical risk whose bad outcome is still a result |
