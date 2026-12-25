# C3 — Response to the three reviews of the formulation

Written 22 Dec 2026 (file last written 06:23 UTC); re-checked against the files 06:24 to
06:33 UTC, corrections are listed in section 6. Not read or checked by the candidate.

- Reviews: `docs/c3/review/REVIEW_math.md` (M, reviewed v0.2), `REVIEW_optimisation.md` (O, reviewed v0.1),
  `REVIEW_payload_thesis.md` (P, reviewed v0.2).
- Compared with: `FORMULATION.md` v1.0 (cited as F§n), DEC-26, and the code and tests of the working tree
  as read between 06:05 and 06:23 UTC. The tree changed meanwhile (`designs/backoff.py`,
  `study.py` at 06:06:53; `tests/test_satisac_pa.py` at 06:16:30; the design, evaluator and waveform
  test files at 06:20 to 06:21; `waveform.py` at 06:24:39 and `study.py` again at 06:32:05, see A4). Statuses
  describe the later state; the cited tests and symbols were re-read in it (section 6).
  `FORMULATION.md` was unchanged (06:04:52).
- Statuses were decided from the files, not from DEC-26. ADDR = addressed, PART = partly, NOT = not
  addressed, DISP = disputed. A sentence in the formulation alone was not accepted as evidence for code.
- Evidence codes. Modules are under `src/satisac`; `ce` = `designs/constant_envelope.py`. Test files:
  `td` = `tests/test_satisac_designs.py`, `ts` = `…_study.py`, `tw` = `…_waveform.py`, `tp` = `…_pa.py`,
  `te` = `…_evaluate.py`, `tsc` = `…_scenarios.py`. Tests: T1 `test_mean_envelope_matches_closed_form_…`,
  T2 `test_blocks_share_the_receiver_scaling_…`, T3 `test_constant_envelope_block_metrics_and_bound`,
  T4 `test_scenario_rejects_an_amplifier_…`, T5 `test_back_off_search_returns_an_operating_point_…`,
  T6 `test_point_orders_the_designs_…`, T7 `test_leakage_ratio_falls_with_the_drive_…`.
  E5(a)–(e) = parts of `_work_robustness` in `scripts/c3_experiments.py`. C1, C2 = checks run for this file and
  R = stored results (section 5). An = open item n of section 3.
- Severity is the review's own: "med." = medium, "prio n" = rank among review P's required changes.

> **Status after DEC-27 (22 Dec 2026; superseded where the note below says so).** This file was written before the second-pass
> optimisation review and before DEC-27. Since then: the search of D2 is continuous (A1, A3 and the grid
> part of A10 are answered; the acceptance tolerance is now one value), the clipping-and-filtering baseline
> D2c exists, is tested and is part of the experiments (A4, second half; scope item 6), the bound `D1g` for
> the Gaussian designs was added, the formulation is v1.1 and states the scope of the 24 dB table and the
> points of A6, A9, A12, A14 and A16. Still open as listed below: A2 (pulse shaping is checked, not designed
> for, except for D2c), the time-sharing chord of A4, A5, A7, A8, A11, A13, A15, A17 and the scope items
> 1 to 5 and 7 to 10. The second-pass review is `review/REVIEW_optimisation_pass2.md`; its findings F1 to F3
> and F10 are answered by DEC-27, F13 and F14 are fixed, F4 to F9, F11, F12 and F15 are open or stated as
> limitations in FORMULATION section 8.

> **Status after DEC-45 (24 Dec 2026).** Sections 1 to 6 are the record of 22 Dec 2026. Their section numbers are
> those of `FORMULATION.md` v1.0, and every number in them belongs to the earlier scenario (2 GHz, 30 MHz, leakage
> ratio of 24 dB as the only emission rule) and to code from before DEC-30. The present scenario is S band with a
> 20 MHz channel and Ku band with a 100 MHz channel, each with a leakage ratio, an out-of-band emission mask and an
> error-vector magnitude rule (DEC-32 to DEC-37). All experiments were run again for it, finished on 24 Dec 2026; the
> numbers that count are in `results/c3/RESULTS.md` and `results/c3/detection/DETECTION.md`. These
> results were checked independently (DEC-45); the reading of the fronts at their low-rate end was changed as a
> result (DEC-44), and that change was recomputed in a second check (DEC-46, DEC-47). What this changes below:
>
> - *A1 and the last sentences of section 1 no longer hold as written.* D3 is calibrated and has the D2 design as
>   a candidate (DEC-38, DEC-39), and the error-vector magnitude rule binds at part of the targets. The
>   differences D3 − D2 at the lowest common rate / the middle / the end of the common range (symbol rate) are
>   +1.06 / +0.22 / +0.20 dB in the main case and +1.40 / +1.17 / +0.16 dB in the main Ku-band case. Over the
>   eight S-band cases at 24 dB and 5 dB reference back-off they are at most 1.42 dB at the low and the middle
>   rate and at most 1.54 dB anywhere in the range (two users, end of the range). The largest low-rate value, 1.41
>   dB, belongs to `s8_mid_p2_k4` at 0.006 bit/s/Hz, the cell seen at 50 degrees elevation with 5.27 dB of link
>   margins (full-beam SNR 8.2 dB); in the other seven cases the low and middle values are at most 1.07 dB. In the
>   two main cases D2 exceeds the lowest target by 14 dB (S band) and 10 dB (Ku band) under the error-vector
>   magnitude rule. In the two S-band cases that were also run without any emission rule (nadir and fixed
>   terminal, four users), D3 − D2 at the lowest common rate is 0.00 dB there. For the other cases the cause of
>   the gain at low rates was not tested separately.
> - *A2, P-14:* D2, D3 and D4 are now calibrated until their pulse-shaped signal meets the SINDR target and the
>   error-vector magnitude rule (DEC-37, DEC-38). The leakage ratio and the mask still act through a drive cap and
>   are read, not constrained, on the array signal (DEC-40).
> - *A4, O-19:* the report tests at the stored points whether time sharing between two points of a front would beat
>   it (section "Would time sharing beat the fronts?"; at most 0.17 dB over the fronts without a DC cap that have six
>   or more points; shorter fronts are not judged). Time sharing is still no competing scheme.
> - *A6, M-26, P-20, scope item 4:* a separate ground receiver is specified and reported (`DETECTION_MODEL.md`,
>   DEC-35). The designs still maximise illumination.
> - *A9, P-27:* the error-vector magnitude is a rule of both cases (17.5 %, DEC-36), and the channel bandwidths of
>   both cases are covered by the tables of TS 38.108 that were read (DEC-32, DEC-35).
> - *Section 2.4, item 8:* the largest per-element loss is now 2.41 dB (173 of 180 cases that both designs serve).
>
> The other open items were not gone through again for this note.

## 1. Summary

| Review | Items | ADDR | PART | NOT | DISP |
|---|---|---|---|---|---|
| Mathematics (M) | 26 | 20 | 6 | 0 | 0 |
| Optimisation (O) | 23 | 8 | 12 | 3 | 0 |
| Payload and thesis (P) | 42 | 15 | 18 | 9 | 0 |
| Total | 91 | 43 | 36 | 12 | 0 |

All findings rated high by a review are addressed in code, except O-4 (partly) and the first required
change of review P (P-14: the pulse-shaped chain is an evaluation, not the design model). No finding was
found wrong. The repaired baseline has a consequence for RQ2 that the formulation does not state: under
the 24 dB leakage limit D3 exceeds the baseline D2 by at most 0.03 dB in the six points stored on 22 Dec (A1;
earlier scenario, see the status after DEC-45 above).

## 2. Finding by finding

### 2.1 Mathematics review (errors E1–E11, document–code D1–D10, bugs B1–B4, remarks of its §2.5)

| id | finding | sev. | status | evidence |
|---|---|---|---|---|
| M-1 | E1 DC law overcharges a varying envelope | high | ADDR | F§3.2; `pa.mean_envelope`; tp (T1); C1 |
| M-2 | E2 block gain free per block | high | ADDR | F§3.4; `ce.solve_blocks`, `ce.pool`; td (T2); C2 |
| M-3 | E3 block formulas need orthonormal symbols | med. | ADDR | F§3.4; `orthogonal=True` in `ce`; td (T3) |
| M-4 | E4 drive cap decides the low-rate end | med. | PART | cap from the leakage limit (F§3.2); A1 |
| M-5 | E5 rate bound: conditions and looseness | med. | ADDR | F§3.4; E5(b), `evaluate_monte_carlo(kind=…)` |
| M-6 | E6 truncation: `q_max`, tail, sign | low | ADDR | F§3.3; `qmax=16, order=96` in both; E5(a) |
| M-7 | E7 dual: block `M_s` and signs | low | ADDR | F§4; `certificate.dual_bound`; td certificate tests |
| M-8 | E8 S2: state exactly what holds | low | PART | sentence removed, S2 unused (F§3.5); no closed form |
| M-9 | E9 notation collisions | low | PART | smoothness now `s`, also the symbol vector; `G`, `R` kept |
| M-10 | E10 intermodulation: conditions | low | ADDR | F§3.3 (equal element powers, grating period) |
| M-11 | E11 back-off reference and array value | low | ADDR | F§3.1, §3.2; `study._evaluated` (`obo_db`) |
| M-12–14 | D1–D2, D3, D4 | – | ADDR | as M-3, M-7, M-6 |
| M-15 | D5 D1-eq not implemented | – | ADDR | F§4: only the inequality form is implemented |
| M-16 | D6 element gain `pi` for any spacing | – | PART | F§3.1 states it; `array.element_gain` unchecked |
| M-17 | D7 S3 not implemented | – | ADDR | F§3.5 marks it not implemented |
| M-18 | D8 D3 multi-start left to the caller | – | ADDR | `study._amplifier_aware`: three starts stored |
| M-19 | D9 DC law consistent with the wrong law | – | ADDR | as M-1 |
| M-20 | D10 Proposition 1 at "every point" | – | ADDR | `c3_report.report_checks` (no report yet); ts (T6) |
| M-21 | B1 `equivalent_linear` (fixed during the review) | – | ADDR | td (T3) |
| M-22 | B2 amplifier normalisation not enforced | open | ADDR | `Scenario.__post_init__`; te (T4) |
| M-23–24 | B3, B4 | open | ADDR | as M-2, M-1 |
| M-25 | §2.5 in-band share of distortion: no number | – | PART | measured per point (`study._shaped`) |
| M-26 | §2.5 which receiver can use `R = R_y` | – | PART | F§3.5 names both variants, not the receiver; A6 |

### 2.2 Optimisation review (table of its §9, then recommendations by section)

| id | finding | sev. | status | evidence |
|---|---|---|---|---|
| O-1 | 1 scaled D1 never meets its targets | high | ADDR | F§4; `backoff.best_backoff`; td (T5) |
| O-2 | 2 D3 has no drive bound | high | ADDR | F§3.2; `p_drive_max`, `study.drive_limits`; tw (T7) |
| O-3 | 3 "no back-off" holds at symbol rate only | high | ADDR | F§3.6; `waveform.evaluate_block`; tw; A2 |
| O-4 | 4 fixed targets assume feasibility | high | PART | `study.max_min`; infeasibility uncertified; A7 |
| O-5 | 5 D4 has no valid rate metric | med. | ADDR | F§3.4; `ce._block_metrics` |
| O-6 | 6 block length, block-fitted metrics | med. | PART | 3 x 256, shared scaling; E5(d); A13 |
| O-7 | 7 "convex in R"; M undefined | med. | PART | F§4 names variables; M = `n_sense` = 2 not in F; A14 |
| O-8 | 8 "all designs reach the array gain" | med. | PART | claim removed; td one-beam test lacks D2, D3 |
| O-9 | 9 ladder skips the distortion model | med. | PART | four of seven tests exist; A11 |
| O-10 | 10 efficiency law; equal-DC protocol | med. | ADDR | F§3.2; `dc_cap`, `study.point(dc_caps)` |
| O-11 | 11 D0 is not at equal hardware | med. | PART | D2 is built on D1 only; F§4 does not call D0 a bound |
| O-12 | 12 weighted sum gives dominated points | low | ADDR | constraint form, `ce._compiled` |
| O-13 | 13 quadrature under overdrive | low | PART | one setting, cap ≤ 10 dB; limiter by quadrature; A8 |
| O-14 | 14 bound D1 ≥ D2, D3, D4 missing | low | ADDR | F§4 Proposition 1, D1c; td, ts |
| O-15 | §3.2 equality form as default D1 | – | NOT | not in F§8; R: inequality form equalises (A15) |
| O-16 | §3.4 gradient at `p_n -> 0` (clamp) | – | NOT | `pa.output_covariance` still clamps; not in F§8 |
| O-17 | §3.4 fixed-point cross-check, random starts | – | PART | three fixed starts stored; neither added |
| O-18 | §3.5(d) finite alphabets for all designs | – | PART | E5(b), E5(d) by SINDR; no mutual information |
| O-19 | §5.1 achieved pairs; time sharing | – | PART | achieved values stored; time sharing not stated; A4 |
| O-20 | §5.3 digital load of D4 | – | ADDR | F§4, §8; `seconds` per D4 record (not per symbol) |
| O-21 | §7 one interface, one evaluator | – | PART | only `waveform.evaluate_block` is common (2.4) |
| O-22 | §4, §8 z-tests with batch means | – | NOT | fixed tolerances in te, td; not in F§8 |
| O-23 | §10 eight questions | – | PART | DEC-26: Q1, Q3, Q7, Q8; F§3.4–3.5: Q2, Q4; Q5, Q6 open (section 4) |

### 2.3 Payload and thesis review (table of its §8, required changes R1–R11 of its §12, other sections)

| id | finding | sev. | status | evidence |
|---|---|---|---|---|
| P-1 | C1 D2 input-referred: a strawman | high | ADDR | F§4; `backoff.compensate_drive`; td (T5); A1, A3 |
| P-2 | C2 DC cap for D3 only | high | ADDR | `study.point(dc_caps)` for D2, D3, D4; ts (T6) |
| P-3 | C3 DC law | high | ADDR | as M-1 |
| P-4 | C4 no scenario builder | med. | ADDR | `scenarios.build`; tsc (six tests); C1 |
| P-5 | C5 S1 in physical units | med. | PART | claim withdrawn (F§3.5); no EIRP or flux-density output |
| P-6 | C6 D1-eq | low | ADDR | as M-15 |
| P-7 | C7 starts of D3 and D4 | med. | ADDR | `study.point`: D2, D1c, 0.7 D1c; D4 from D1c |
| P-8 | C8 M is an input | low | PART | as O-7 |
| P-9 | C9 claimed checks that did not exist | med. | ADDR | S3 dropped; checks exist (tw, E5); new gaps 2.4 |
| P-10 | C10 acceptance rules differ | low | PART | D3, D4: 2e-3; D2: `rel_tol` 1e-4 (section 2.4); A10 |
| P-11 | C11 `P_sat = 1` not enforced | low | ADDR | as M-22 |
| P-12 | C12 Proposition 1 for D4 (fixed in the review) | – | ADDR | as M-3 |
| P-13 | C13 D3 not bracketed by D2 | med. | ADDR | D3 starts from D2 (T6); `report_checks` counts D3 < D2 |
| P-14 | R1 pulse-shaped chain as design model | prio 1 | PART | evaluation and drive caps only (F§3.6); A2 |
| P-15 | R2 D2 output-referred, proper search | prio 2 | ADDR | as P-1 |
| P-16 | R3 DC for all designs, two more laws | prio 3 | PART | all designs; one more law; caps: one law; A5 |
| P-17 | R4 limiter, clipping, time sharing | prio 4 | PART | one limiter front; clipping coded, unused; A4 |
| P-18 | R5 text after Proposition 1; peak-limited bound | prio 5 | PART | text fixed, D1c added; no bound |
| P-19 | R6 scenario builder; NOTE 5, K, scan loss | prio 6 | ADDR | F§7; `scenarios.py`; tsc |
| P-20 | R7 rename; echo table; receiver | prio 7 | PART | renamed (F§3.5); echo table not in F; A6 |
| P-21 | R8 limit the compression of D4 | prio 8 | ADDR | `a_out` from leakage limit, 2.0 dB (C1) |
| P-22 | R9 D4 signalling and block gain | prio 9 | PART | gain fixed (M-2); fronts: Gaussian symbols; A5 |
| P-23 | R10 one setting, one rule, `P_sat = 1` | prio 10 | PART | as M-6, P-10, P-11 |
| P-24 | R11 document in line with the code | prio 11 | PART | section 2.4 |
| P-25 | §4.2 Rapp 2 unsourced, Rapp 3 extrapolated | – | ADDR | F§3.2 says both |
| P-26 | §4.4 waveform: the handheld expects CP-OFDM | – | NOT | F§8 says "single carrier" only; section 4 |
| P-27 | §4.5 EVM limit; 30 MHz in the leakage table | – | NOT | no in-band error figure; not in F§8; A9 |
| P-28 | §4.7–8 per-user SNR when K users share | – | PART | sharing stated (F§7); full-beam SNR only; A12 |
| P-29 | §4.10 thermal limit, duty cycle | – | NOT | not in F§8 |
| P-30 | §4.11 S3 as adjacent-band flux on the ground | – | NOT | S3 dropped (F§3.5); not in F§8 |
| P-31 | §4.13–14 calibration, failures (Q10) | – | NOT | F§8 states the idealisation; no Monte Carlo run |
| P-32 | §4.15 memory effects | – | NOT | F§8 states it |
| P-33 | §4.16 regulatory flux density | – | NOT | not in F§8; review P could not reach the limit values |
| P-34 | §6.2 D4: knowledge and computation | – | PART | F§4, §8; where it would be computed is not said |
| P-35 | §6.2 orthogonalised symbols favour D4 | – | PART | fact in F§3.4; not listed in F§8 |
| P-36 | §6.2 solver failure against infeasibility | – | PART | as O-4, O-17 |
| P-37 | §7 SINDR ceiling curve; ranking per DC law | – | NOT | no experiment; section 4 |
| P-38 | §9 twelve limitations | – | PART | F§8 lacks 1 (EVM), 4 (cap), 5 (per-user SNR), 7 (thermal) |
| P-39 | §10 three figures | – | PART | shaped fronts with hollow markers; no chord, no flux axis |
| P-40 | §11 Q8 nearest works read; differences | – | NOT | no candidate read (F header) |
| P-41 | §2 re-scope for six months | – | PART | B1 demoted, S2 unused; no redesign under the limit |
| P-42 | §5 "not credible at Ka-band" sentence | – | ADDR | removed; F§7: no monostatic echo assumed |

### 2.4 Document says, code does not

1. F§4 "One acceptance rule … the same evaluator … relative 2e-3". `study.point` calls `best_backoff`
   without `rel_tol`, so D2 rows are accepted at 1e-4; D3 and D4 at `SINDR_SLACK` = 2e-3. D4 is scored by
   `ce.pool`, D2 and D3 by `evaluate.evaluate`. D4 also needs a solver violation below 1e-4 in each block.
2. F§5 step 1 "Monte Carlo of the amplifier at several drives including overdrive". The Rapp covariance
   is tested at mean drives of 0, −3 and −8 dB (tp `test_rapp_output_covariance_matches_monte_carlo`).
   Overdrive is tested for the mean envelope (10 dB) and for the limiter with 40 terms against a closed
   form (tp, added 06:16). The Monte Carlo test of the evaluator (te) runs at −10.5 and −2.5 dB. No
   test fixes a 10 dB drive, the "no limit" case, for the 16-term Rapp series of the study.
3. F§5 step 5 (limiting case, one direction). td `test_one_beam_limit` runs D0, D1 and D4 with
   `a_out = 1`. D2 and D3 are not run; the docstring still says "every design is the full beam".
4. F§6 points to `results/c3/RESULTS.md`, which did not exist at 06:27 UTC. `docs/c3/PARAMETERS.md` and
   `LITERATURE.md` appeared at 06:17 and 06:18 and were rewritten at 06:25 and 06:27; the first pass
   scanned the first by keyword and did not read the second. The echo budget that F§7 defers to
   `PARAMETERS.md` was computed there by a scratch script (`echo.py`): nothing in `src/` or `scripts/`
   calls `link.echo_element_snr`; only `tests/test_satisac_link.py` does.
5. F§4 "three blocks of 256 symbols per operating point". The 16 x 16 front uses 192 (`front_specs`).
6. F§3.3 "missing output power, known exactly per element". It is a 96-node quadrature; for the soft
   limiter its error is 1.7e-3 of the output power at the compliant drive (C1, A8).
7. Reverse cases. The code refines the D2 margin by bisection; F§4 describes a grid only. The docstring
   of `designs/firstorder.py` still says "beyond that the output no longer changes" (false, M-4).
8. Document against data. F§2 says the B1 loss "is close to zero for line-of-sight beams by structure".
   Stored `b1_per_element.json` (172 feasible cases of 180): median 0.01 dB, up to 0.68 dB at one
   beamwidth or more, 2.17 dB for two directions 0.6 beamwidths apart at a 10 dB target.

## 3. Still open, ranked by possible effect on the conclusions

- **A1 (M-4, P-1, P-38) — under the leakage limit D3 is the cap and equals D2** (22 Dec, earlier scenario; see the
  status after DEC-45). R (regenerated after
  the D2 fix): all elements of D3 sit on the drive cap (`at_drive_limit` 1.0, spread 0.0 dB). D3 − D2 in
  illumination is 0.008 and 0.015 dB (`s8_nadir`, four users, targets −3 and 3 dB) and 0.001 to 0.023 dB
  (`s8_fixed`, two users, four cases). D2 overshoots its target by at most 0.03 dB. In the same four
  `s8_fixed` cases without the limit D3 runs at 8.6 to 10.0 dB drive and gains 0.9 to 2.0 dB over D2
  (this does not carry over to `s8_nadir`, see section 6). The answer to RQ2 under the limit is then
  "none beyond compensated back-off" in these six cases. Action: state it in F§2 and F§8 once the fronts
  confirm it; print `at_drive_limit` and the D2 overshoot next to every D3 − D2 number; fix the
  docstring (2.4).
- **A2 (P-14, O-3) — pulse shaping is checked, not designed for.** R, `s8_nadir`, targets −3 and 3 dB,
  1 dB drive (compliant: 0.96 dB): shaped D4 is 0.50 to 0.51 dB below its SINDR target and loses 0.43 to
  0.45 dB of in-band illumination. Shaped D3 is 0.04 to 0.09 dB below with 8192 symbols and 0.36 to
  0.40 dB in its 512-symbol record. Leakage ratios of these records are 23.8 to 24.1 dB.
  Action: a margin loop so that the shaped SINDR meets the target; compare at equal shaped rate only.
- **A3 (P-1) — the two D2 variants are not compared alike; fronts not yet regenerated.** In E5(e) the
  input-referred D2 runs at 0 dB drive, above the −1.52 dB cap. It shows 0.8 to 1.0 dB more illumination
  than the output-referred D2, with a shaped leakage ratio of 22.1 dB, below the limit. The numbers
  here come from `robustness.json`, `pattern.json` and `b1_per_element.json`, which postdate the fix
  (06:09 to 06:17 UTC); `limits.json` followed at 06:22 (section 6). The `quick/` files predate the fix;
  their D3 − D2 gap of 0.1 to 1.0 dB goes with a D2 overshoot of 0.6 to 1.5 dB and is read here as an
  effect of the old margin grid. No full front was stored at 06:27 (ten max-min files only).
  Action: hold the naive variant to the cap or label it non-compliant; discard `quick/`.
- **A4 (P-17, O-19) — no time-sharing chord; clipping baseline coded but not run.** Review P: a
  single-beam estimate with mask-limited back-off favours time sharing at 0 to 5 dB SNR (its script; not
  rerun here). `waveform.clip_and_filter` (06:24:39) and `study.linear_cfr`, a baseline "D2c" (06:32:05),
  were being added during the check; at 06:32 no script, test or `study.point` called them, and F does
  not mention them. Action: state in F whether time sharing is allowed; add the chord between the
  sensing-only D4 point and the rate-only D3 point of each front (post-processing plus one solve per
  front); test and run the clipping baseline.
- **A5 (P-22, P-16, O-18) — choices that can change the sign of RQ3.** The fronts score D4 with Gaussian
  symbols only (E5(d) tries QPSK and 16-APSK at one case, by SINDR); DC caps are applied under the
  envelope law only. The sign change is review P's one-beam estimate (its §3.1), not rerun here.
  Action: a one-user table with unit-modulus mutual information as a stated caveat; re-select capped
  points under `dc_load_rms`; one further law.
- **A6 (M-26, P-20) — the optimised metric presumes a receiver.** Designs maximise `a^H R_y a`. Review M
  holds that only a co-located receiver can use the distortion part; F§7 says there is none. Size: the
  linear part of D3 is 0.07 to 0.14 dB lower at the six leakage-limited points (R), more than the
  D3 − D2 gap of A1. Action: one sentence in F§3.5; print `gs_linear_part` in the front tables.
- **A7 (O-4, P-36) — infeasible or solver failure.** `study.point` takes a failed first-order solve of
  D1 or D1c (`_ideal`) as infeasibility and marks D2–D4 "upper bound infeasible". `sdr.solve_sdr` accepts
  `optimal_inaccurate`. Action: on failure compare the target with the D1c value of `study.max_min`, or
  call `sdr.max_min_sinr_sdr`; store "infeasible", "failed" and "undecided" separately.
- **A8 (O-13) — soft limiter accuracy.** C1 at its compliant drive (−1.92 dB): output power −1.7e-3,
  Bussgang gain −7.8e-4 against the closed forms; that is about 6 % of the distortion power. E5(a) runs
  for Rapp 2 at the leakage drive only. Action: limiter closed forms; E5(a) for the limiter and at 10 dB.
- **A9 (P-27) — second emission limit and table coverage.** No in-band error figure is reported. Review P
  read TS 38.108 Table 6.6.3.2-2 (level A, three items) and noted channel bandwidths of 3 to
  20 MHz; the scenario uses 30 MHz. F§3.2 cites the table without this. Action: one sentence in F§3.2;
  report the noise-free shaped signal-to-distortion ratio per point.
- **A10 (P-10)** Pass `rel_tol=SINDR_SLACK` to `best_backoff` in `study.point`. The two tolerances
  differ by 0.008 dB of SINDR; the effect on the illumination was not measured.
- **A11 (O-9, O-8, O-22)** Present: polynomial closed forms, hard-limiter limit, invariants, pulse-shaped
  re-evaluation. Missing: gradient of the augmented Lagrangian against differences for the three
  amplifiers; brute force at N = 2; a KKT residual; one-beam values `N^2 P_out(p)` for D2 and D3.
- **A12 (P-28)** Per-user SNR `N^2 g / K` is 1.0, 9.3, 19.3 and 15.7 dB for `s8_mid`, `s8_nadir`,
  `s8_fixed`, `s16_nadir` (C1). F and the records give the full-beam value only. Action: add both.
- **A13 (O-6)** E5(d): block length 64 to 1024 moves the illumination by at most ±0.05 dB, `s8_nadir`
  only. Action: repeat for `s8_fixed`. **A14 (O-7, P-8)** State M = 2 in F§3.3; print the power share of
  the sensing streams (R, quick front, two users, D1: 0 % at the low target, 46 % at the high one).
- **A15 (low)** M-8, M-9, M-16, M-25, O-11, O-16, O-17, O-21, P-5, P-18, P-34, P-35, P-39. O-15: in R the
  inequality form returns equal element powers (spread below 1e-5 dB) in all 172 feasible B1 cases.
- **A16 (text only)** Add to F§8: thermal limit and duty cycle (P-29), flux density (P-33), EVM (P-27),
  orthogonalised symbols (P-35). **A17 (P-40)** The candidate has read none of the nearest works; every
  novelty statement stays provisional.

## 4. Requests that would change the scope (for the candidate and the supervisor)

1. Make the oversampled chain the design model, with leakage and in-band error as constraints (P-14).
   DEC-26 lists this as the alternative not taken. Review P allots six to eight weeks to it. A1 adds
   weight: in the stored points the limit leaves D3 at most 0.03 dB beyond D2 at symbol rate.
2. Waveform: single-carrier root-raised-cosine, as now, or CP-OFDM as the 3GPP handheld expects (P-26).
   The meaning of "constant envelope" and of the block length changes with it.
3. Time sharing or beam hopping as a competitor on every front (P-17; O question 6). If it wins at low
   SNR, the headline of RQ3 changes.
4. Sensing framing: illuminator for a separate receiver, with one receiver-side quantity that S1 drives
   (P §5, question 1); or keep "illumination" only and drop the ISAC claim to that level.
5. Regulatory flux density (P-33). If a limit binds, the problem becomes "meet an illumination target at
   least DC power". Review P could not reach the limit values; none is given in F.
6. New designs: clipping and filtering (being coded at 06:32, see A4), a bounded-envelope design, a
   peak-limited bound (P-17, P-18).
7. An ISAC-specific result: user SINDR ceiling against the power of the sensing stream (P-37). Review P
   holds it necessary to separate the work from the communication-only papers; this rests on abstracts
   and partial reads, not on a candidate read.
8. Hardware robustness: Monte Carlo over saturation power, gain and phase errors, a failed element (P-31).
9. Are dedicated sensing streams part of the contribution (O question 5)? See A14.
10. A third DC law with quiescent current, and a ranking per law (P-16, P-37).

## 5. Checks run for this document, and what could not be established

- Scratch scripts are in `/tmp/claude-0/s/956804330469/scratchpad/c3docs/` (not durable).
- C1, `rr_check1.py` (numpy, 1.7 s). Leakage-compliant drives for Rapp 2: −1.52 dB (Gaussian), +0.96 dB
  and output back-off 1.08 dB (constant envelope), as in F§3.2. Mean-power law over envelope law: 1.128
  at low drive, 1.058 at 0 dB drive. Full-beam SNR 7.05, 15.30, 25.30, 21.75 dB, as in F§7. Soft limiter
  against its closed forms (A8).
- C2, `rr_check2.py` (5 s). 4 x 4 array, three users, target SINDR 1, four blocks of 64 symbols with a
  shared scaling: the block gains have phases within ±3.5 degrees and the pooled SINDR is 1.000 to 1.0005.
  The review measured −50 to +57 degrees and 0.56 to 0.95 before the fix.
- R: `results/c3/data/robustness.json`, `pattern.json`, `b1_per_element.json` as written 06:09 to 06:17
  UTC by the job started at 06:07:55 (after the D2 fix in `designs/backoff.py`), and `quick/` (05:55 to
  05:58, old code). The job was still running; these are intermediate files, read with short scripts.
- Tests run: the limiter and mean-envelope tests of tp (4 passed, under 10 s). Not run: the rest of the
  suite (load on the machine), any front, any 8 x 8 design. Not established: that all tests pass on the
  present tree; the reviews' own numbers, which are quoted and not reproduced; the content of
  `c3_report.py` beyond `report_checks`, `_gap` and `_front_axes` (it was being edited).

## 6. Verification (22 Dec 2026, 06:24 to 06:33 UTC)

Checked: 34 statements or groups of statements (all counts and severities of section 2, the numbers of
C1, C2 and R, the seven test ids, about 30 code symbols, the items of 2.4, the quotes from the reviews
and from DEC-26). Symbols were opened and read, except `certificate.dual_bound` and
`sdr.max_min_sinr_sdr`, which were only located. 20 held as written. 14 were wrong, outdated or
unsupported; they are corrected in place and listed here in 13 items:

1. Times. The text gave 06:20 to 06:30 and "at 06:25"; the file was last written at 06:23:06. Times are
   now those of the file and of this pass. Three test files had changed again at 06:20 to 06:21.
2. O-11 was ADDR with "F§4: D0 is a bound". F§4 has no such label. Now PART; counts O 8/12/3, total
   43/36/12; O-11 added to A15.
3. O-23: "six answered by DEC-26". DEC-26 covers Q1, Q3, Q7, Q8; Q2 and Q4 are choices made in F.
4. A1: the `s8_fixed` range was 0.000 to 0.024 dB; the files give 0.001 to 0.023 dB. The sentence on
   "without the limit" is now tied to the four `s8_fixed` cases it was computed from. Summary reworded.
5. A6: 0.07 to 0.12 dB covered the two `robustness.json` points only; over all six it is 0.07 to 0.14 dB.
6. A5, P-22: "Gaussian symbols only" ignored E5(d), which also runs QPSK and 16-APSK (scored by SINDR).
7. A3: the list of files that postdate the fix lacked `limits.json`; "is a grid artefact" was asserted,
   it is now given with its evidence (D2 overshoot 0.6 to 1.5 dB in `quick/`) and marked as a reading.
8. A2: "RQ3 is decided at this level" had no support in the stored numbers. Removed.
9. A10: "Effect below 0.01 dB" named no quantity. Replaced by the tolerance difference in SINDR.
10. P-9: evidence "F§5, §6 as implemented" contradicted 2.4. Reworded. M-20, O-20: evidence narrowed.
11. P-33, section 4 item 5: "verified by anyone" narrowed to what review P and F say.
12. A7: the infeasibility shortcut is in `study.point`, for D1 as well as D1c. 2.4 item 2: te drive
    levels added; last sentence narrowed to what the tests fix.
13. P-17, A4, section 4 item 6: "no clipping baseline" was overtaken after the first pass:
    `waveform.clip_and_filter` (06:24:39) and a routine in `study.py` (06:24:39 as
    `crest_factor_reduced`, 06:32:05 as `linear_cfr`) were added. Read at 06:31 and 06:32: called by nothing, not
    run here. `study.point` still calls `best_backoff` without `rel_tol`. The running job predates both.

Recomputed in this pass (single thread, each under 10 s; scripts `v_*.py` in the scratch directory of
section 5): drive limits −1.52 dB, +0.96 dB, back-off 1.08 dB, compression 2.04 dB; law ratio 1.128 and
1.058; full-beam SNR 7.05, 15.30, 25.30, 21.75 dB and per-user values of A12; limiter errors of A8;
C2 (rerun of `rr_check2.py`: ±3.5 degrees, 1.000 to 1.0005); every number quoted from R. Tests run:
4 of tp (limiter, envelope), T4, T7 and the scenario tests: 13 cases passed.

Data that appeared after the first pass, read for A1 only: `limits.json` (06:22; `s8_nadir`, four
users, targets −3 and 3 dB, seven limits). Where D2 and D3 are both feasible (12 of 14 points) every
element of both sits on the drive cap and D3 − D2 is 0.001 to 0.034 dB. This includes the two points
without emission limit (0.016 and 0.034 dB at 10 dB drive), so the 0.9 to 2.0 dB of the `s8_fixed`
cases is not general. At the 30 dB limit and 3 dB target D2 has no feasible point and D3 has one.

Could not be checked: the reviews' own numbers (their scripts were not rerun); T2, T3, T5, T6 and the
rest of the suite (read, not run); `report_checks` on real fronts (no front and no `RESULTS.md` at
06:27); the content of `PARAMETERS.md`, `LITERATURE.md` and TS 38.108; which version of the test files
the first pass read. Rows of section 2 not named above were compared with F and the code by reading
only. Left as written although open to argument: P-19 (ADDR; F§7 does not state the scan loss in
words, the code and tsc include it) and O-16 (NOT; tp checks that an unused element gives finite
values, not the gradient). This section takes the file beyond the 260 lines asked of the first pass.
