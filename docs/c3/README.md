# C3 — Payload-aware ISAC transmit design for LEO satellites

Working direction since 22 Dec 2026 (DEC-25). Question in one sentence: when every element of a LEO
direct-radiating array has its own saturating amplifier and an out-of-band emission limit, what happens to
the trade-off between user rate and illumination of a sensing direction, and which transmit design should be
used?

Who did what: the assistant wrote the specification, the code, the tests and these documents; parallel
agents read the literature, reviewed the specification and checked documents; the candidate decides, reads
the nearest works and checks the items in `QUESTIONS.md`. Nothing here has been read or checked by the
candidate yet, and every novelty statement is provisional.

## Read in this order

| Step | File | What it is |
|---|---|---|
| 1 | `OKUMA_REHBERI.md` | Turkish guide: the study explained from zero, and how to read the rest |
| 2 | `FORMULATION.md` | The specification: questions, model, designs D0–D4, bound, experiments, limitations |
| 3 | `../../results/c3/RESULTS.md` | Generated tables and figures; `RESULTS_NOTES.md` next to it interprets them |
| 4 | `QUESTIONS.md` | Open questions for the candidate and the supervisor, and the list of things to check |
| 5 | `PARAMETERS.md` | Every number, its source and its status (sourced, derived, assumption) |
| 6 | `LITERATURE.md` | State of the art, nearest works with read levels, what was not found, reading list |
| 7 | `VALIDATION.md` | What is verified, by which test, and what is not |
| 8 | `REVIEW_RESPONSE.md` | The three reviews of the specification, finding by finding |
| 9 | `paper/` | Paper draft and slides |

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
| `src/satisac/symbols.py`, `waveform.py` | Symbol alphabets; pulse shaping, leakage ratio, compliant drive |
| `src/satisac/designs/` | `sdr.py` (semidefinite reference), `firstorder.py` (D0, D1, D3), `certificate.py` (dual bound), `backoff.py` (D2), `constant_envelope.py` (D4) |
| `src/satisac/study.py` | All designs at one operating point, as plain numbers |
| `scripts/c3_experiments.py`, `scripts/c3_report.py` | Experiments E1–E5 and their report |
| `tests/test_satisac_*.py` | Tests (the verification ladder of `FORMULATION.md`, Section 5) |

## Run

```bash
uv sync
uv run pytest tests/test_satisac_*.py
uv run python scripts/c3_experiments.py all --quick     # smoke run, about four minutes
uv run python scripts/c3_experiments.py all             # full run, about an hour and a half on 4 cores
uv run python scripts/c3_report.py                      # writes results/c3/RESULTS.md and figures
```

The experiment script keeps one process per case and one thread per process; interrupted front runs continue
from the cached points in `results/c3/data/points/` (not committed).
