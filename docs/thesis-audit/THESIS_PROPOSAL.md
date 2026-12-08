# THESIS_PROPOSAL.md

**Phase:** 5 · **Version:** 0.1 draft for approval · **Date:** 8 Dec 2026

This proposal depends on approval of the direction in `THESIS_TOPIC_SELECTION.md`. Items marked TBD need information the audit did not have. The chapter plan, milestones and acceptance criteria belong to Phase 6 and are not included.

---

## 1. Working title

**Communication-signal-based terminal positioning in LEO non-terrestrial networks under orbit and clock uncertainty: identifiability, hybrid Cramér-Rao bounds and uplink synchronisation accuracy**

Short form for the seminar: *Sensing with the NTN downlink when the orbit data is imperfect.*

---

## 2. Problem statement

An NTN terminal must pre-compensate its uplink timing and frequency. Today it does so with a GNSS position and the broadcast satellite ephemeris. If GNSS is unavailable, the terminal can estimate its position from the delay and Doppler of the downlink signals themselves. Those estimates rely on the same broadcast ephemeris, which is imperfect, and on satellite and terminal clocks, which are imperfect too.

The existing project showed, in a simplified model, that an orbit error of 100 m produces a position error of the same order that does not average out. The literature shows the same effect with real signals. What a system designer still needs is a statement of the following kind: *with this many satellites, this observation time, this reference-signal quality and this orbit-data quality, the terminal's position is identifiable to within x metres, and its uplink timing and frequency error is y, which does or does not meet the requirement.*

---

## 3. Research question

**Primary question.**
For a static terminal that measures delay and Doppler on LEO NTN downlink reference signals, with broadcast ephemeris subject to a structured orbit error and with unknown terminal and residual satellite clock terms: under which conditions is the terminal position identifiable, what is the achievable accuracy, and is it sufficient for uplink synchronisation without GNSS?

**Sub-questions.**

- **SQ1 (identifiability).** For which combinations of number of satellites, number of orbital planes, observation window, measurement set (Doppler, delay, both) and prior on the nuisances is the equivalent Fisher information for position full rank and well conditioned?
- **SQ2 (bound and attainability).** What is the hybrid Cramér-Rao bound on position under the structured nuisance model, how far is it from the perfect-ephemeris bound, and does a model-aware estimator attain it?
- **SQ3 (consequence for communication).** What uplink timing and frequency pre-compensation error results, given that the ephemeris error enters both through the position estimate and directly, and how does it compare with the NTN terminal requirements?

**Hypotheses to be tested.**

- H1. Along-track orbit error and terminal displacement along the ground track are separable only when satellites from planes with different track directions are observed.
- H2. For windows short enough that the range acceleration is nearly constant, an along-track orbit error cannot be separated from a per-satellite frequency offset.
- H3. Radial orbit error and per-satellite time offset are separable in pseudorange only through geometry change over the pass.
- H4. The uplink timing error is less sensitive to orbit error than the position error is. The fitted position reproduces the measured delays under the same believed orbit, so for the satellites used in the fit the orbit error largely cancels in the pre-compensation. The residual is then set by how well the terminal clock bias is separated from range.

H4 is a reasoned conjecture. No computation supports it yet.

---

## 4. System model (one)

| Element | Choice | Status |
|---|---|---|
| Space segment | $K$ LEO satellites at about 600 km on circular orbits, controlled Walker-type geometry. $K$ and the number of planes are experimental variables, from 1 to about 18 | Geometry code verified |
| Network | Satellites disciplined to a common time reference. A residual per-satellite time and frequency offset is a nuisance | To be modelled |
| Terminal | Static, single antenna, unknown position, clock bias and clock drift | Clock model to be corrected |
| Signal | Downlink reference signal with given bandwidth, duration, repetition period and C/N0 against elevation. Primary band: S-band. Sensitivity case: Ku-band | Parameters TBD from 3GPP NTN reference scenarios |
| Measurements | Per satellite and epoch: delay (pseudorange) and Doppler (pseudorange rate). Variances from the delay and Doppler bounds for the reference signal, valid above the threshold SNR | Delay bound verified in the course code |
| Orbit data | Broadcast ephemeris equals truth plus an error in the radial, along-track, cross-track frame. Along-track error may grow linearly in time | Structure supported by the literature; magnitudes TBD |
| Propagation | Free space. Ionosphere and troposphere excluded, stated as a limitation | Assumption |

Equations are in `MATHEMATICAL_MODEL_REVIEW.md` Section 5.1.

---

## 5. Principal mathematical problem (one)

Non-linear Gaussian estimation with random nuisance parameters.

- Parameters of interest: $\boldsymbol\theta=[\mathbf p_u,\,b_0,\,d_u]$.
- Nuisances per satellite: $\boldsymbol\eta_k=[\delta_r,\delta_a,\dot\delta_a,\delta_c,b_k,d_k]$, Gaussian prior with covariance $\boldsymbol\Sigma_\eta$, introduced in stages N0 to N5.
- Object of study: the equivalent Fisher information $\mathbf J_e=\mathbf J_{\theta\theta}-\mathbf J_{\theta\eta}(\mathbf J_{\eta\eta}+\boldsymbol\Sigma_\eta^{-1})^{-1}\mathbf J_{\eta\theta}$, its rank, its conditioning and its inverse.

---

## 6. Method (one), baselines and supporting analyses

**Primary method.** Hybrid Cramér-Rao analysis, validated by a model-aware Gauss-Newton MAP estimator in Monte Carlo simulation. The estimator is a validation instrument. It is not claimed as a contribution.

**Baselines.**

| Baseline | Purpose | Status |
|---|---|---|
| Perfect-ephemeris CRB | Lower reference | Verified |
| Ephemeris-blind weighted least squares | What a terminal does if it trusts the broadcast orbit | Verified |
| First-order mismatch covariance of the blind estimator | Analytical prediction of the blind error | Checked in this audit, within 7 % of Monte Carlo |
| Deterministic-nuisance CRB (no prior) | Upper reference where it exists | To be built |

**Supporting analyses (two, no more).**

- **S1. Closed loop to communication.** Linear map from the joint covariance of position and orbit error to the uplink timing and Doppler pre-compensation error. Comparison with requirement values per subcarrier spacing. Answers SQ3.
- **S2. The sensing dual.** The same nuisance-aware bound for a passive target in a bistatic geometry, with and without a direct-path reference, using flux-density-compliant EIRP. One chapter section, bound only, no detector design.

---

## 7. Metrics

| Metric | Definition |
|---|---|
| Identifiability | Numerical rank of the scaled $\mathbf J_e$ with a stated tolerance; condition number; smallest singular direction expressed in local east, north, up |
| Position accuracy | 3D and horizontal RMSE; square root of the trace of the hybrid bound |
| Bound tightness | RMSE divided by bound |
| Estimator consistency | Mean normalised estimation error squared against its expected value, with confidence interval |
| Ephemeris penalty | Hybrid bound divided by perfect-ephemeris bound |
| Uplink timing error | Standard deviation and 95th percentile, in microseconds |
| Uplink frequency error | Standard deviation and 95th percentile, in Hz and in parts per million |
| Requirement margin | Fraction of Monte Carlo runs meeting the requirement. Requirement values TBD from TS 38.133 and TS 38.101-5 |

---

## 8. Scope

**In scope (minimum viable thesis).**

1. Corrected measurement and clock model with signal-derived noise.
2. Nuisance stages N0 to N3 (orbit position error with along-track growth), Doppler + delay.
3. Identifiability map over satellites, planes and window (SQ1).
4. Hybrid bound and Monte Carlo validation (SQ2).
5. Supporting analysis S1 with tabulated requirements (SQ3).
6. Reproducible code with tests, and every reported number traceable to a run.

**In scope if time allows, in this order.**

7. Nuisance stages N4 and N5 (satellite time and frequency residuals).
8. Supporting analysis S2.
9. Orbit-error magnitudes calibrated against public operator orbit data.

**Optional extensions, outside the thesis unless separately approved.**

Reference-station aiding. Moving terminal with a tracking filter. Carrier phase. Real two-line-element propagation. Atmospheric delays. OTFS or AFDM. Beamforming or resource allocation. Edge placement. Learning-based estimators. Recorded signals.

**Explicitly out of scope.** Everything in plans 01 to 07.

---

## 9. Expected contributions

Conditional on the literature gate. Stated as what the thesis would deliver, not as established novelty.

| ID | Contribution | Depends on gap hypothesis | Confidence that it survives the literature gate |
|---|---|---|---|
| EC1 | An identifiability map for anchor-free, network-cooperative LEO positioning with a structured nuisance set, including tests of H1 to H3 | G1 | Moderate |
| EC2 | The hybrid bound for that setting with signal-derived measurement noise, validated by Monte Carlo, and the ephemeris penalty as a design curve | G1, G4 | Moderate. The bound itself is standard; the setting and the validated curves are the content |
| EC3 | A requirement-level result: orbit-data accuracy and measurement quality needed for uplink synchronisation without GNSS, with the correlated treatment of position and orbit error | G2 | Moderate to good |
| EC4 | The same framework applied to bistatic target localisation, showing where a direct-path reference removes orbit and clock terms | G3 | Framing value; weak as a novelty claim |
| EC5 | Open, tested, reproducible simulation code | none | High |

If the gate removes EC1, the thesis rests on EC3 with EC2 as its foundation. If it removes EC1 and EC3, the fallback direction is triggered.

---

## 10. Simulation environment

Python 3.10 or later with numpy, scipy and matplotlib. No licensed software, no GPU, no network access at run time. Fixed seeds, one independent random stream per experiment, pinned dependency versions, automated physics tests. One canonical repository under version control.

Whether this is built on the reported `leopnt` repository of 27 Oct or on the starter script is pending decision PD-4. The repository could not be audited.

---

## 11. Assumptions and limitations to state in the thesis

1. Synthetic data only. Orbit-error statistics are a parametric model with literature-based ranges, not measured.
2. Circular two-body orbits. The effect of a higher-fidelity propagator on the conclusions is argued, not simulated, unless extension 9 is done.
3. Line-of-sight, free-space propagation. No multipath, no atmosphere.
4. Static terminal.
5. Gaussian measurement errors at the level of the bound, valid above the threshold SNR.
6. Gaussian nuisance priors.
7. The sensing analysis S2 is a bound. It contains no clutter or direct-path cancellation model.

---

## 12. Information still needed (TBD)

| Item | Needed for | Source |
|---|---|---|
| University, department, degree regulations, thesis language and template | Thesis structure, seminar format | Candidate |
| Advisor's view on the topic and on the ISAC framing | PD-1, PD-2 | Candidate and advisor |
| Seminar date and thesis deadline | Phase 6 roadmap | Candidate |
| Weekly time available | Phase 6 roadmap | Candidate |
| NTN terminal timing and frequency error requirements | S1, metrics | TS 38.133, TS 38.101-5 |
| Reference-signal parameters and link budget for the chosen band | Noise model | TR 38.821 and related specifications |
| Orbit-error magnitudes and time behaviour | Prior $\boldsymbol\Sigma_\eta$ | Papers in `LITERATURE_REVIEW.md` Section 2, read in full |
| Institution's policy on AI assistance in theses | Methods statement, integrity | University regulations |
