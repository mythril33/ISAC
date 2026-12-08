# CURRENT_ARCHITECTURE.md

**Phase:** 1 and 2 · **Date:** 8 Dec 2026 · Describes the project as it is in the audited directory. It proposes no redesign.

---

## 1. Physical layout

The project is a flat file store. There is no package, no directory hierarchy, no build or test tooling.

```
project files (36)
├── Learning track (11 md, 7 py)
│   ├── isac-course-session-01 ... 06          waveform track, Stage 1 and start of Stage 2
│   ├── isac-beamforming-module-lesson-01      array track
│   ├── isac-mimo-module-lesson-02, -03        MIMO track
│   └── lesson01..05_*.py, mimo_lesson02/03_*.py
├── Background and explainers (3 md)
│   ├── isac-6g-network-as-sensor-research
│   ├── isac-algiladigin-yerde-hesapla-aciklama
│   └── isac-baz-istasyonu-rf-yazilim-eklentileri
├── Topic selection (3 md)
│   ├── isac-estimation-thesis-topics
│   ├── isac-msc-nolab-feasibility-guide
│   └── isac-original-ideas-prior-art-checked
├── LEO line (4 md, 1 py)
│   ├── leo-isac-pnt-edge-research-concept     concept, 23 Sep
│   ├── leo-isac-pnt-edge-python-research-plan plan and first results, 24 Sep
│   ├── leo_isac_pnt_edge_sim.py               the only research code
│   └── leopnt-project-structure-proposal      target structure, 26 Sep
├── Plans (8 md)                               plan-01 ... plan-08, 9 Nov
└── kisaltmalar-listesi                        glossary
```

Roughly half of the content by size is course material, a quarter is topic exploration, and a quarter is the LEO line.

---

## 2. Research code: one script, six modules

`leo_isac_pnt_edge_sim.py` is a single file with module-level functions and one `main()`. Dependencies are numpy and matplotlib. Run time is 28 s.

```
walker_delta ──► sat_ecef ──┐
                            ├──► geometry(ps, vs, pu) ──► simulate ──► jacobian ──► solve_position
lla2ecef, up_vector ────────┘            │                   │             └──────► crb_position
                                         │                   │
                                         │                   └─ measurements: z_rr, z_pr (believed vs true orbit)
                                         ├──► residual_doppler_hz ──► ofdm_sinr_db          (E5)
                                         │
bistatic_snr_db   (independent of the geometry chain, fixed ranges)                        (E3)
STAGES, edge_cost (independent of everything else)                                          (E6)
```

| Module | Inputs | Outputs | Coupled to |
|---|---|---|---|
| M1 orbits | planes, satellites per plane, altitude, inclination, time | ECEF position and velocity, shape (T, N, 3) | M2 |
| M2 measurements | user position, mask angle, noise sigmas, ephemeris sigma, clock bias and drift | believed satellite states, noisy range-rate and pseudorange for visible satellites | M3 |
| M3 estimation | measurement dictionary, initial state | state estimate, position CRB | nothing downstream. E5 does not use the estimator's output |
| M4 sensing | EIRP, RCS, two fixed ranges, gain, noise temperature, integration time | SNR | none |
| M5 closed loop | visible-satellite geometry at t = 0, position error | residual Doppler, SINR | M1, and the visibility mask from M2 |
| M6 edge | cut point, feeder rate | latency, energy | none |

Observations:

- The claim in the concept document that "one geometry function feeds three jobs" is true in the code only for PNT and for the closed-loop sketch. Sensing (M4) takes hard-coded ranges and does not use the constellation.
- State definitions are implicit. The estimator's state is `[p(3), drift]` or `[p(3), drift, bias]`, chosen by a boolean.
- Parameters are literals inside `main()`. There is no configuration object, no units convention and no parameter provenance.
- Randomness is seeded once (seed 1) and shared across all experiments, so changing one experiment changes the random stream of the next.
- The measurement dictionary carries both truth-derived and belief-derived fields without marking which is which.

---

## 3. Course code

Seven independent scripts, one per lesson. Each prints a table and writes figures. They share no code with each other or with the LEO simulation. Each re-implements its own constants and helpers.

| Script | Core content | Potential role in a thesis |
|---|---|---|
| `lesson01_ula.py` | Array factor, steering, grating lobes, taper | None for the recommended direction |
| `lesson02_waveform_requirements.py` | Range CRLB, ambiguity, PAPR, data-induced floor | Noise model input |
| `lesson03_architectures.py` | Monostatic and bistatic budgets, self-interference, LEO and GEO bistatic cases | Sensing supporting analysis |
| `lesson04_pareto.py` | Rate against delay-CRB frontier by convex optimisation | Background |
| `lesson05_radar_range.py` | Radar equation, delay CRB, threshold effect by Monte Carlo | Noise model and threshold check |
| `mimo_lesson02_sdr_crb.py` | SDR beamforming, CRB beamforming | Background, or candidate B |
| `mimo_lesson03_distributed.py` | Multistatic FIM, hybrid CRB with synchronisation nuisances | Fallback direction |

---

## 4. Document dependency

```
isac-6g-network-as-sensor-research
   ├──► algiladigin-yerde-hesapla ──► baz-istasyonu-rf-yazilim
   ├──► isac-estimation-thesis-topics ──► isac-msc-nolab-feasibility-guide
   └──► course sessions 01..06, MIMO lessons, beamforming lesson

isac-original-ideas-prior-art-checked ──► plan-01 ... plan-07

leo-isac-pnt-edge-research-concept ──► python-research-plan + sim ──► leopnt-structure-proposal
        └──────────────────────────────────────────────────────────► plan-08
```

Three independent roots lead to three sets of candidate topics. No document reconciles them. That is the structural origin of finding F-02.

---

## 5. Architecture reported outside the directory (unverified)

According to the conversation record, a package named `leopnt` exists with this shape. None of it was inspected.

```
src/leopnt/  orbits, geometry, measurements, fisher, estimators, bistatic, closed_loop, edge, montecarlo
experiments/ e01 ... e06        tests/ 28 tests        scripts/ run_all, make_paper_assets, make_docx
paper/ main.tex                 docs/ research questions, system model, methodology, verification matrix,
                                      literature and novelty, roadmap (items R1 to R7), thesis outline
```

A second structure, the harness of 23 Oct, adds physics oracles O1 to O14, a claim ledger, an experiment manifest runner and approval gates G0 to G5.

---

## 6. Gaps between the current state and a minimum thesis code base

This list states what is missing. It is not a design.

| Need | Present in the audited directory |
|---|---|
| Single canonical repository under version control | No |
| Explicit state and nuisance-parameter definitions | No |
| Measurement noise derived from a signal model | No |
| Orbit-error model with physical parameters | No |
| Consistent receiver and satellite clock models | No |
| Configuration with recorded provenance for every parameter | No |
| Automated physics and consistency tests | No (reported in the external artefacts) |
| Separate random streams per experiment | No (reported in the external repository) |
| Traceability from each quoted number to a run | No (reported in the external artefacts) |
