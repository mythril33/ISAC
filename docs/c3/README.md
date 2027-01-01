# C3 — Payload-aware ISAC transmit design for LEO satellites

Working direction since 22 Dec 2026 (DEC-25). Question in one sentence: when every element of a LEO
direct-radiating array has its own saturating amplifier and an out-of-band emission limit, what happens to
the trade-off between user rate and illumination of a sensing direction, and which transmit design should be
used?

**State on 25 Dec 2026.** The experiments have been run again completely for the present scenario (seed
20261222, finished on 24 Dec 2026, 08:48 UTC): 14 fronts in two bands, the sweep of the emission limit, the
radiation maps, the robustness checks, the per-element comparison and the clipping baseline. The stored results
are in `results/c3/data`, and `RESULTS.md`, `RESULTS_NOTES.md` and `detection/DETECTION.md` under `results/c3` and
`paper/paper.md` have been regenerated from them.

- *Scenario (DEC-32 to DEC-37).* Main case: S band, 2 GHz, 20 MHz channel, leakage ratio of at least 24 dB.
  Second case: Ku band, 11 GHz, 100 MHz channel, at least 16 dB. Both also keep the out-of-band emission mask
  and an error-vector magnitude of at most 17.5 % at every served user.
- *Designs and reading (DEC-38 to DEC-44).* D2, D3 and D4 are calibrated on their pulse-shaped SINDR and
  error-vector magnitude. The front of D2, D2c, D3 or D4 takes at each target the admissible design that illuminates
  most among those made for this and all higher targets, and starts at the rate asked for at the lowest target. The
  front of D2c can also take a D2 design, if that design meets the leakage ratio and the mask on its reported block.
  The detection report compares designs at equal user SINDR (DEC-43).
- *Checked (DEC-45, DEC-46).* The rerun and the reports made from it were checked independently: nine checks, each
  followed by one that tried to refute it. No error was found in the stored records; the low-rate end of the
  comparisons with D2 and D2c was changed (DEC-44). The findings are applied to the results report, the detection
  report, the model documents, the plan of the measurement and the hand-written paper sections; this changed no
  reported difference and corrected several statements of the decision log (DEC-46). The generated paper and
  `RESULTS_NOTES.md` were corrected in the same way in the next step (DEC-47). DEC-49 corrects two statements of
  DEC-45 and DEC-48. The last consistency reading of the regenerated texts is finished and its findings are applied
  (DEC-50).
- *Symbol alphabet (DEC-48, DEC-53).* All stored designs and detection results use Gaussian user symbols, while the limit of
  17.5 % is the value for QPSK. A separate check with QPSK symbols (`results/c3/alphabet/ALPHABET.md`; the two main cases
  with three seeds, compared at 11 targets in S band and 10 in Ku band) shows that the detection order of D3 and D4
  depends on this for a ground receiver that knows the user data only and has no reference antenna. For QPSK the best
  variant of D3 tried that meets the SINDR target and the rule is taken; a lead counts from 0.5 dB. In the main S-band
  case with 0 dBi towards the satellite, D3 leads D4 with Gaussian symbols at all 11 targets (+1.4 to +4.0 dB) and with
  QPSK at none (−1.3 to −0.2 dB; at 3.21 and 4.21 dB D4 is ahead by only 0.2 to 0.3 dB, so the two are not told apart).
  With 10 dBi it stays ahead at the six targets from 1.71 dB up, by +1.5 to +3.3 dB in place of +7.5 to +8.9 dB, and at
  none of the five below. In the main Ku case it leads with Gaussian symbols at the lowest target only, and with QPSK at
  none. At 7.01 dB (S) and at 10.94 and 11.44 dB (Ku) the stored fronts have no D3, so there is no
  comparison. The other 12 fronts, D2c and 16QAM symbols are not covered. The time samples of a multi-carrier signal
  are near Gaussian, so the QPSK values do not carry over to one. The stored results are unchanged.
- *Deliberate-error trial.* The complete list was run on the present code on 24 Dec 2026: the tests caught 154 of 154
  errors (`VALIDATION.md`, Section 5, also for what the trial does not cover).
- *Closed by the check (DEC-45).* The one-sided mask readings of D4 in Ku band (7 of 11 targets of the main Ku case,
  0.11 to 0.35 dB short) are an effect of the reading, not excess emission. Over three or four seeds the
  illumination of D4 at low targets of the two main cases ranges over 0.22 to 0.39 dB. At their compared targets above
  0 dB the design that a front takes ranges over 0.05 to 0.21 dB; at 4.44 dB in Ku band the designs made for that target
  range over 0.37 dB. At −2.79 and −0.29 dB in S band the range is 0.19 and 0.17 dB (three seeds, from the check of
  DEC-53).
- *16QAM sensitivity.* The two main fronts were also run with the error-vector magnitude limit of 16QAM (12.5 %),
  without D2c. They are stored in `results/c3/data_evm16qam` and reported in `RESULTS.md`, "Sensitivity to the
  modulation-quality limit (16QAM, 12.5 %)", and in a section of the paper draft.
- *Decided on 25 Dec 2026 (DEC-51).*
  - Scope: reduced (one small amplifier, the two main experiments, a short echo section, about 25 sources); final with
    the advisor. The hours worked are logged for four weeks and the plan is scaled to them (`SAAT_KAYDI.md`).
  - The earlier direction C1 is paused until the first amplifier sweep.
  - A simulation-only paper is attempted before the thesis is submitted. Reduced scope and paper together: about 82 to
    84 weeks at 10 h a week, a plain sum and not a new simulation (`TAKVIM_VE_YAYIN.md`, A.7).
  - Symbols: Gaussian stays the main case; QPSK is added for the two main cases at all 12 targets. The run is
    finished (DEC-53).
- *Gate for the paper (DEC-51; `TAKVIM_VE_YAYIN.md`, B.4).* Three conditions; G1 and G2 were fixed before they were
  computed. G3 (equal DC
  power) is known to fail from the stored fronts: with a DC load of at most 0.60, D3 − D2 is 0.01, 0.00 and 0.00 dB at the
  three middle targets of the main Ku case, against 1.25, 1.16 and 1.00 dB without the cap. No text may claim a gain of
  the amplifier-aware design at equal DC power in Ku band. G1 (stronger variants of D2) holds: the median of D3 minus
  the best baseline tried over five user layouts is 1.50, 1.32 and 1.14 dB. G2 (the same error accounting for D3 and D4) fails:
  the loss of array gain of D4 changes its sign with the layout, so no text may claim that a constant envelope costs array
  gain (DEC-56; `results/c3/gate/G1.md`, `G2.md`).
- *Amplifier curve (DEC-58, DEC-59).* The smoothness s = 2 has no source, so two checks were made with softer curves (Rapp s = 1; a published
  GaN curve with phase shift). The rule of G1 holds for both in Ku: the medians of D3 minus the best baseline are 1.62 dB or more. In S no target
  moves by more than 0.5 dB (one layout). On soft curves a DC load of at most 0.60 is not a comparison at equal power; the report gives
  D3 at the load of D2 as well. The main case is unchanged.
- *Still open.*
  - The search of D2c is weaker than that of D2, and the amplitude search of D4 has limits
    (`QUESTIONS.md`, A1).
  - Decisions with the advisor: final scope, submission date, new dates of the two gates of the experiment, which
    publication candidate and which venue (`TAKVIM_VE_YAYIN.md`; list in `QUESTIONS.md`, Section 2).
  - Nothing has been measured on hardware, and neither the candidate nor the advisor has checked the study.

Where a text written by hand and a generated report disagree, the report and the decision log
(`../thesis-audit/DECISION_LOG.md`, DEC-25 to DEC-59) hold; where two entries of the log disagree, the later one holds.

Every novelty statement is provisional (`OZGUNLUK.md`); the works a statement rests on carry their read
level, and the items to check are in `QUESTIONS.md`.

## Read in this order

| Step | File | What it is |
|---|---|---|
| 1 | `OKUMA_REHBERI.md` | Turkish guide: the study explained from zero, and how to read the rest |
| 2 | `FORMULATION.md` | The specification: questions, model, designs D0–D4, bound, experiments, limitations |
| 2a | `DETECTION_MODEL.md` | Specification of the detection model (DEC-35): cooperative ground receiver, references, detection signal-to-noise ratio, checks. Implemented in `satisac.detect` and `satisac.post.detection` |
| 3 | `../../results/c3/RESULTS.md` | Generated tables and figures; `RESULTS_NOTES.md` next to it interprets them (Turkish) |
| 3a | `../../results/c3/detection/DETECTION.md` | Generated detection results for a ground receiver, compared at equal user SINDR; all of it with Gaussian user symbols |
| 3b | `../../results/c3/alphabet/ALPHABET.md` | Check of that comparison with QPSK user symbols (DEC-48, DEC-53): the two main cases, 11 targets compared in S band and 10 in Ku band |
| 4 | `QUESTIONS.md` | Questions K1–K10 with their answers, what DEC-41 to DEC-50 closed, the questions A1–A12 (A6, A7, A10 and A12 answered by DEC-51, with what is left open), and the list of things to check (Turkish) |
| 5 | `PARAMETERS.md` | Every number, its source and its status (standard, technical report, derived, assumption) |
| 6 | `LITERATURE.md` | State of the art, nearest works with read levels, what was not found, reading list |
| 6a | `OZGUNLUK.md` | Turkish assessment of the novelty of each claim, and candidate directions (basis of DEC-32). Its numbers are those of 22 Dec 2026, before the rerun, and its schedule is superseded by `TAKVIM_VE_YAYIN.md` |
| 6b | `TAKVIM_VE_YAYIN.md` | Turkish: estimate of the schedule, the candidates for a publication from simulation alone (K8), the decisions of DEC-51 and the gate |
| 6b2 | `../../results/c3/gate/G1.md`, `G2.md` | Results of the gate of DEC-51: stronger rivals for D3, and one error accounting for D3 and D4 (DEC-56); `../danisman/MAKALE_SECIM_NOTU.md` is the one-page note for the advisor (Turkish) |
| 6b3 | `../../results/c3/PA_SENSITIVITY.md`, `CURVE_DESIGNS.md` | Turkish: what changes with other amplifier curves, for the permitted power (DEC-58) and for D3 against its baselines (DEC-59) |
| 6c | `SAAT_KAYDI.md` | Turkish: template of the four-week log of hours, and how the plan is scaled from it |
| 6d | `TEZ_ISKELETI.md` | Turkish: outline of the master's thesis at the reduced scope of DEC-51, for discussion with the advisor: chapters with their sources in this repository, what the thesis may and may not claim, the version without a measurement, and 28 sources in four reading blocks. The candidate has read none of them yet |
| 7 | `VALIDATION.md` | What is verified, by which test, and what is not |
| 8 | `REVIEW_RESPONSE.md` | The three reviews of the specification, finding by finding, as of 22 Dec 2026 (earlier scenario), with status notes on what later decisions changed |
| 8a | `EXPERIMENT_PLAN.md` | Turkish plan of the conducted bench measurement (DEC-28): questions E1–E6, acceptance criteria fixed before measuring, equipment, safety, steps. Nothing has been measured; expected values come from `../../results/c3/bench_dryrun.md`. Version 0.5 (25 Dec 2026) marks the reduced scope of DEC-51 and adds the echo part E6, whose criteria are a proposal until the candidate and the advisor approve them; the criteria of E1–E4 are those of version 0.3. Version 0.6 takes the numbers of E6 from its dry run in the repository, `../../results/c3/echo/ECHO_DRYRUN.md`, and changes no threshold |
| 8b | `PARTS_LIST.md` | Turkish proposal of the parts for the bench measurement (DEC-29): staged purchase, level plan of each amplifier candidate, radio limits with their read level, checklist before ordering. Part values and prices come from search summaries, not from opened data sheets. |
| 8c | `SIPARIS_OZETI.md` | Turkish two-page summary for the reduced scope of DEC-51: what to ask in the laboratory, what to order by mid January 2027, which data-sheet values would change the choice, and three safety points. Nothing has been ordered; its dates are proposals |
| 9 | `paper/paper.md` | Paper draft, assembled from the section files. The numbers in its results are inserted from `results/c3/summary.json` and the result files next to it. `paper.pdf` is a build of 1 Jan 2027 with the present results, the texts of DEC-56 and the softer curves of DEC-59; rebuild it with `paper/build.sh` after every change of `paper.md` |
| 10 | Slides | Turkish deck, kept as an artifact outside the repository: https://claude.ai/artifact/ED2fa3WfN1MpmsS6QQnqBH (private to the candidate). Renewed on 25 Dec 2026 to DEC-53 and DEC-56; 20 slides. Its figures come from `results/c3/slides/`, `results/c3/detection/` and `results/c3/fig_evm16qam.png`; it is not regenerated by a script |
| 11 | `DEVAM_NOTU.md` | Turkish continuation note: state of the work, how to repeat the runs, remaining steps |

Background material: `literature/` (eight cluster notes with bibliography files, five of them re-checked and three not,
and `records/` with reading records of single works) and `review/` (the review reports as delivered, among them a
second pass of the optimisation review).

## Code

| Path | Content |
|---|---|
| `src/satisac/array.py` | Planar array, steering vectors, beamwidth, element gain |
| `src/satisac/link.py` | LEO geometry, path gain, link and echo budgets |
| `src/satisac/pa.py` | Amplifier models; output covariance of Gaussian inputs (Bussgang part and distortion) |
| `src/satisac/scenario.py`, `scenarios.py` | Normalised scenario; 3GPP-anchored payloads, terminals, cell layouts |
| `src/satisac/metrics.py`, `evaluate.py` | SINDR, illumination, Fisher information; analytical and time-domain evaluation |
| `src/satisac/symbols.py`, `waveform.py` | Symbol alphabets; pulse shaping, emission rules (leakage ratio, mask, error-vector magnitude), compliant drive, iterative clipping and filtering |
| `src/satisac/detect.py` | What a sensing receiver can explain of the waveform with each of its references (`DETECTION_MODEL.md`): coherence, spectral overlap, binned in-channel spectra |
| `src/satisac/designs/` | `sdr.py` (semidefinite reference), `firstorder.py` (D0, D1, D3), `certificate.py` (dual bound), `backoff.py` (D2), `constant_envelope.py` (D4) |
| `src/satisac/study.py` | All designs at one operating point, as plain numbers; drive limits; calibration of D2, D3 and D4 on the pulse-shaped signal; the clipping-and-filtering baseline D2c |
| `src/satisac/post/` | Work on stored records and captures only: `detection.py` (detection ratio, probabilities, smallest cross section), `emission.py` (how the leakage ratio, the mask margin and the error-vector magnitude of a stored design are judged), `fronts.py` (which stored design a front takes at a target, DEC-42 and DEC-44) |
| `scripts/c3_experiments.py` | Experiments E1–E5 and the D2c stage (`cfr`); writes one JSON file per case in `results/c3/data` (`--out` for another folder, `--evm-rule` for another error-vector magnitude limit) |
| `scripts/c3_rerun.sh` | Complete rerun, stage by stage, resumable; writes to `results/c3/data_rerun` with the log `rerun.log`, and commits and **pushes** the results every ten minutes (`PUSH=0`: commit only) |
| `scripts/c3_report.py` | Writes `RESULTS.md`, `summary.json` and `fig_*.png` in `results/c3`; reads the 16QAM fronts from `results/c3/data_evm16qam` (`--data-evm16qam` for another folder) |
| `scripts/c3_detection.py` | Detection by a ground receiver from the stored sensing records at the stored targets; writes `DETECTION.md`, `detection.json` and `fig_det_*.png` in `results/c3/detection` |
| `scripts/c3_alphabet_check.py` | Check with QPSK in place of Gaussian user symbols (DEC-48): D4 designed again, D2 and D3 driven by QPSK streams, with a control against the stored records; writes `alphabet.json` and `ALPHABET.md` in `results/c3/alphabet`. It leaves `src/satisac` and the stored results unchanged |
| `scripts/c3_notes.py` | Writes `results/c3/RESULTS_NOTES.md` (interpretation in Turkish) from the stored results; sentences that depend on the numbers are chosen from them |
| `scripts/c3_paper.py`, `docs/c3/paper/build.sh` | Assemble `paper.md` from the section files and the results; build `paper.html` and `paper.pdf` (pandoc and headless Chromium, no LaTeX) |
| `scripts/c3_slide_figures.py` | Single-panel figures with large type for the slides; writes `results/c3/slides/*.png` |
| `src/satisac/bench.py` | Analysis for the bench measurement: probes and pilot frames, alignment, leakage ratio and in-band quality from a capture, gain curve and its fit, permitted output power from a drive sweep and predicted from a curve, array emulation from one chain; a simulated chain for dry runs |
| `scripts/c3_bench_dryrun.py` | Dry run of the measurement on simulated captures: expected values, precision, what the radio must deliver; writes `results/c3/bench_dryrun.md` |
| `src/satisac/post/echo.py`, `scripts/c3_echo.py` | Echo part of the measurement (E6): sensing record and detection ratio from a capture of one amplifier, a numerical echo that checks the formula, the acceptance criteria; the script writes the prediction before the sweeps (`predict`, never overwrites a file) and compares the captures with it (`judge`) |
| `scripts/c3_bench_capture.py` | Plays the frames on a USRP B210 (UHD, Python) and stores the captures; applies the safety rules of the plan before the radio is opened. Tested on a simulated radio only, not yet run on hardware |
| `scripts/c3_bench_steps.py` | Steps 1 and 3 of the measurement: conditions of the radio alone and its table (`radio`), one amplifier curve from eight signals (`curve`); from stored captures to the inputs of `c3_echo.py predict`. Tested on simulated captures only |
| `scripts/c3_bench_report.py` | Steps 4 and 5 of the measurement: writes the list of captures (`plan`) and the verdicts of E1, E2 and E3 from the stored sweeps (`report`), with the noise capture at the start and at the end of every sweep. Tested on simulated captures only |
| `scripts/c3_echo_dryrun.py` | Dry run of E6 on simulated captures, without and with faults of the chain; writes `ECHO_DRYRUN.md` (Turkish) and `echo_dryrun.json` in `results/c3/echo` |
| `scripts/c3_gate_baselines.py`, `scripts/c3_gate_accounting.py` | The two computed conditions of the gate of DEC-51 (G1, G2) on five user layouts; write `results/c3/gate/` |
| `src/satisac/post/pa_curves.py`, `scripts/c3_pa_sensitivity.py`, `scripts/c3_curve_designs.py` | Published amplifier curves; the permitted powers and the designs D2 and D3 with them; write `PA_SENSITIVITY.md` and `CURVE_DESIGNS.md` in `results/c3` |
| `scripts/c3_curve_explanation.py` | Evaluates the stored precoders of D2 and D3 again (input power, radiated distortion, the other Rapp curve) and designs D3 at the DC load of D2 at the lowest Ku targets; made after the results were seen; writes `data/curve_explanation.json` in `results/c3` for the paper |
| `scripts/c3_bench_levels.py` | Level plan of the bench measurement from an amplifier's data-sheet numbers: drive, attenuation, required isolation, warnings (arithmetic only) |
| `scripts/c3_mutation_trial.py` | Deliberate errors applied to a temporary copy of the package, to see whether the tests notice (154 errors) |

Tests:

| File in `tests/` | What it tests |
|---|---|
| `test_satisac_array.py`, `test_satisac_link.py`, `test_satisac_scenarios.py` | Array, geometry and link budget, reference scenarios against the 3GPP budget |
| `test_satisac_pa.py`, `test_satisac_evaluate.py`, `test_satisac_waveform.py` | Amplifier statistics, analytical evaluation, pulse-shaped chain and symbol alphabets |
| `test_satisac_designs.py`, `test_satisac_backoff_search.py`, `test_satisac_study.py` | Designs and bounds, search of the baseline D2, the operating-point driver |
| `test_satisac_detect.py`, `test_satisac_post_detection.py`, `test_satisac_post_fronts.py` | Stored sensing record, detection from stored records, reading of the fronts |
| `test_satisac_bench.py`, `test_c3_bench_levels.py` | Analysis and level plan of the bench measurement |
| `test_c3_bench_capture.py`, `test_c3_bench_steps.py`, `test_c3_bench_report.py` | Scripts of the measurement steps on simulated captures: safety rules and order of the steps, curve and table of the radio alone, verdicts of E1 to E3 and refusals |
| `test_satisac_echo.py` | Echo part E6: records, numerical echo, criteria on both sides of their thresholds, prediction and judgement from files, verdicts of the stored dry run |
| `test_c3_report.py`, `test_c3_detection.py`, `test_c3_texts.py`, `test_c3_paper_curves.py` | Report and detection report, and which sentences the numbers permit in the paper and the notes |
| `test_c3_pa_curves.py`, `test_c3_curve_designs.py`, `test_c3_curve_explanation.py` | Published curves against their paper, stored rows of the two sensitivity reports, distortion ratios behind the explanation in the paper |
| `test_c3_gate_baselines.py`, `test_c3_gate_accounting.py` | The two computed conditions of the gate (G1, G2): stronger variants of D2, the same error accounting for D3 and D4, stored reports |
| `test_c3_alphabet_check.py` | The QPSK check: control against stored records, counting of leads, rendering |

## Run

Reports from the stored results, in this order (each step reads what the one before it wrote or the stored data):

```bash
uv sync
uv run python scripts/c3_report.py                      # results/c3/RESULTS.md, summary.json, figures
uv run python scripts/c3_detection.py                   # results/c3/detection/
uv run python scripts/c3_notes.py                       # results/c3/RESULTS_NOTES.md
uv run python scripts/c3_paper.py                       # docs/c3/paper/paper.md
docs/c3/paper/build.sh                                  # paper.html, paper.pdf
uv run python scripts/c3_slide_figures.py               # results/c3/slides/*.png
```

`c3_report.py` needs `results/c3/data/pattern.json` (radiation maps, 5.6 MB, not in the repository) for the section
on where the distortion goes; without it `RESULTS.md` is written without that section. In a fresh clone run
`uv run python scripts/c3_experiments.py pattern` first (about ten minutes).

Tests and smoke run:

```bash
uv run pytest                                           # full suite, about 20 minutes
uv run python scripts/c3_experiments.py all --quick     # smoke run on tiny grids
uv run python scripts/c3_report.py --data results/c3/data/quick --out /tmp/c3_quick_report
```

Complete rerun of the experiments, about 17 CPU hours:

```bash
PUSH=0 scripts/c3_rerun.sh                              # commits to the current branch, does not push
```

The rerun of 24 Dec 2026 took four slices after a first start that finished one point, each started with the same
command, with three worker processes on four cores. Finished points are cached in `points/` under the output folder
(not in the repository) and skipped at the next start, as long as neither the settings, nor the code under
`src/satisac` outside `post/`, nor the worker functions in `scripts/c3_experiments.py` have changed. The run is complete only
if the last line of its log is "all stages done"; its files are then moved to `results/c3/data`. Elapsed times
from `results/c3/data/rerun.log`:

| Stage | Elapsed time |
|---|---|
| Two main fronts (`s8_nadir_p2_k4`, `k8_vsat_p2_k4`) | about 39 and 37 minutes, without the first point of the S-band front (about 9 minutes, in an earlier start) |
| Each of the other twelve fronts | about 8 to 30 minutes |
| `limits` | 17 minutes |
| `pattern` | 10 minutes |
| `robustness` | 11 minutes |
| `b1` | 1 minute |
| `cfr` (D2c for ten of the fourteen fronts and the sweep of the emission limit) | about 45 minutes in two slices |

`uv run python scripts/c3_experiments.py all` runs the same experiments without the driver, in one process pool
with one thread per process; files in `results/c3/data` whose key (case, settings, code) is current are kept. The
16QAM sensitivity used `fronts --only s8_nadir_p2_k4 k8_vsat_p2_k4 --evm-rule 16qam --out results/c3/data_evm16qam`;
`scripts/c3_report.py` compares these two fronts with the main ones in a section of `RESULTS.md`, and with
`--data results/c3/data_evm16qam --out <folder>` it writes their own tables.

Other scripts:

```bash
uv run python scripts/c3_mutation_trial.py              # all deliberate errors: some hours; or name some: pa-05,wf-01
uv run python scripts/c3_alphabet_check.py              # QPSK check at three targets of each main case: 3.8 h of processor time
uv run python scripts/c3_alphabet_check.py --all-targets   # the stored check, all 12 targets of both cases (DEC-53): 10.3 h of processor time in all
uv run python scripts/c3_alphabet_check.py --render     # ALPHABET.md again from alphabet.json
uv run python scripts/c3_bench_dryrun.py --quick        # dry run of the bench measurement, short records
uv run python scripts/c3_bench_dryrun.py                # full dry run, tens of minutes; writes results/c3/bench_dryrun.md
uv run python scripts/c3_echo_dryrun.py                 # dry run of the echo part E6, about six minutes; writes results/c3/echo/
uv run python scripts/c3_bench_levels.py --gain 27.9 --p1db 8 --max-input 5   # level plan of an amplifier
```
