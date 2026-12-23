# C3 — Payload-aware ISAC transmit design for LEO satellites

Working direction since 22 Dec 2026 (DEC-25). Question in one sentence: when every element of a LEO
direct-radiating array has its own saturating amplifier and an out-of-band emission limit, what happens to
the trade-off between user rate and illumination of a sensing direction, and which transmit design should be
used?

**State on 22 Dec 2026: between two scenarios.** The package (`src/satisac`) already implements the
scenario of DEC-32 to DEC-35: S band with a 20 MHz channel (leakage ratio 24 dB) as the main case, Ku band
with a 100 MHz channel (16 dB) as the second case, the out-of-band emission mask and the error-vector
magnitude next to the leakage ratio, and one bandwidth convention. The documents listed below, the results
under `results/c3`, the paper draft and the slides still describe the earlier scenario (30 MHz, leakage ratio
only) and code from before the review fixes of DEC-30 and DEC-31. Their numbers are provisional until the
experiments have been run again. The detection model of DEC-35 is specified in `DETECTION_MODEL.md` and
implemented; its report (`scripts/c3_detection.py`) needs records of the new runs, and there are none under
`results/c3` yet.

Every novelty statement is provisional (`OZGUNLUK.md`); the works a statement rests on carry their read
level, and the items to check are in `QUESTIONS.md`.

## Read in this order

| Step | File | What it is |
|---|---|---|
| 1 | `OKUMA_REHBERI.md` | Turkish guide: the study explained from zero, and how to read the rest |
| 2 | `FORMULATION.md` | The specification: questions, model, designs D0–D4, bound, experiments, limitations |
| 2a | `DETECTION_MODEL.md` | Specification of the detection model (DEC-35): cooperative ground receiver, references, detection signal-to-noise ratio, checks. Implemented in `satisac.detect` and `satisac.post.detection`, reported by `scripts/c3_detection.py`; no results yet |
| 3 | `../../results/c3/RESULTS.md` | Generated tables and figures; `RESULTS_NOTES.md` next to it interprets them |
| 4 | `QUESTIONS.md` | Open questions for the candidate and the supervisor, and the list of things to check |
| 5 | `PARAMETERS.md` | Every number, its source and its status (sourced, derived, assumption) |
| 6 | `LITERATURE.md` | State of the art, nearest works with read levels, what was not found, reading list |
| 7 | `VALIDATION.md` | What is verified, by which test, and what is not |
| 8 | `REVIEW_RESPONSE.md` | The three reviews of the specification, finding by finding |
| 8a | `EXPERIMENT_PLAN.md` | Turkish plan of the conducted bench measurement (DEC-28): questions E1–E5, acceptance criteria fixed before measuring, equipment, safety, steps. Nothing has been measured; expected values come from `../../results/c3/bench_dryrun.md` |
| 8b | `PARTS_LIST.md` | Turkish proposal of the parts for the bench measurement (DEC-29): staged purchase, level plan of each amplifier candidate, radio limits with their read level, checklist before ordering. Part values and prices come from search summaries, not from opened data sheets. |
| 9 | `paper/paper.pdf` | Paper draft (12 pages). Every number in its results is inserted from `results/c3/summary.json` |
| 10 | Slides | Turkish deck of 15 slides, kept as an artifact outside the repository: https://claude.ai/artifact/ED2fa3WfN1MpmsS6QQnqBH (private to the candidate). Its figures are in `results/c3/slides/` |
| 11 | `seminar/` | Seminar deck (English slides, English and Turkish notes) and the sources of the explanatory video; its numbers are a preliminary rerun of the main case only (see its `README.md`) |

Background material: `literature/` (eight cluster notes with bibliography files; five re-checked by a second
agent, three not) and `review/` (the three review reports as delivered).

## Code

| Path | Content |
|---|---|
| `src/satisac/array.py` | Planar array, steering vectors, beamwidth, element gain |
| `src/satisac/link.py` | LEO geometry, path gain, link and echo budgets |
| `src/satisac/pa.py` | Amplifier models; output covariance of Gaussian inputs (Bussgang part and distortion) |
| `src/satisac/scenario.py`, `scenarios.py` | Normalised scenario; 3GPP-anchored payloads, terminals, cell layouts |
| `src/satisac/metrics.py`, `evaluate.py` | SINDR, illumination, Fisher information; analytical and time-domain evaluation |
| `src/satisac/symbols.py`, `waveform.py` | Symbol alphabets; pulse shaping, leakage ratio, compliant drive, iterative clipping and filtering |
| `src/satisac/detect.py` | What a sensing receiver can explain of the waveform with each of its references (`DETECTION_MODEL.md`): coherence, spectral overlap, binned in-channel spectra |
| `src/satisac/designs/` | `sdr.py` (semidefinite reference), `firstorder.py` (D0, D1, D3), `certificate.py` (dual bound), `backoff.py` (D2), `constant_envelope.py` (D4) |
| `src/satisac/study.py` | All designs at one operating point, as plain numbers; drive limits; the clipping-and-filtering baseline D2c |
| `src/satisac/post/` | Work on stored records only: `detection.py` (detection ratio, probabilities, smallest cross section), `emission.py` (how the leakage ratio, the mask margin and the error-vector magnitude of a stored design are judged) |
| `scripts/c3_experiments.py`, `scripts/c3_report.py` | Experiments E1–E5, the D2c stage (`cfr`) and their report |
| `scripts/c3_detection.py` | Detection by a ground receiver from the stored sensing records: tables, maps and figures at the stored targets; writes `DETECTION.md` and `detection.json` in `results/c3/detection` |
| `scripts/c3_notes.py` | Write `results/c3/RESULTS_NOTES.md` (interpretation in Turkish) from the stored results; stops if a fixed sentence is no longer supported by the numbers |
| `scripts/c3_paper.py`, `docs/c3/paper/build.sh` | Assemble `paper.md` from the section files and the results; build `paper.html` and `paper.pdf` (pandoc and headless Chromium, no LaTeX) |
| `scripts/c3_slide_figures.py` | Single-panel figures with large type for the slides |
| `src/satisac/bench.py` | Analysis for the bench measurement: probes and pilot frames, alignment, leakage ratio and in-band quality from a capture, gain curve and its fit, permitted output power from a drive sweep and predicted from a curve, array emulation from one chain; a simulated chain for dry runs |
| `scripts/c3_bench_dryrun.py` | Dry run of the measurement on simulated captures: expected values, precision, what the radio must deliver; writes `results/c3/bench_dryrun.md` |
| `scripts/c3_bench_levels.py` | Level plan of the bench measurement from an amplifier's data-sheet numbers: drive, attenuation, required isolation, warnings (arithmetic only) |
| `scripts/c3_mutation_trial.py` | Deliberate errors applied to a temporary copy of the package, to see whether the tests notice |
| `tests/test_satisac_*.py` | Tests (the verification ladder of `FORMULATION.md`, Section 5) |

## Run

```bash
uv sync
uv run pytest tests/test_satisac_*.py
uv run python scripts/c3_experiments.py all --quick     # smoke run, about four minutes
uv run python scripts/c3_experiments.py all             # full run, about an hour and a half on 4 cores
uv run python scripts/c3_experiments.py pattern         # radiation maps only (10 MB, not in the repository), 90 s
uv run python scripts/c3_report.py                      # writes results/c3/RESULTS.md and figures
uv run python scripts/c3_detection.py                   # writes results/c3/detection/DETECTION.md and figures
uv run python scripts/c3_notes.py                       # writes results/c3/RESULTS_NOTES.md
uv run python scripts/c3_paper.py && docs/c3/paper/build.sh   # paper.md, paper.html, paper.pdf
uv run python scripts/c3_slide_figures.py               # results/c3/slides/*.png
uv run python scripts/c3_mutation_trial.py              # about half an hour
uv run python scripts/c3_bench_dryrun.py --quick        # dry run of the bench measurement, about three minutes
uv run python scripts/c3_bench_dryrun.py                # full dry run, about ten minutes; writes results/c3/bench_dryrun.md
uv run python scripts/c3_bench_levels.py --gain 27.9 --p1db 8 --max-input 5   # level plan of an amplifier
```

The experiment script keeps one process per case and one thread per process; interrupted front runs continue
from the cached points in `results/c3/data/points/` (not committed).
