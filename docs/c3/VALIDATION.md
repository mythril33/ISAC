# C3 — What is verified, by what, and what is not

Status: 22 Dec 2026. "Verified" here means: a test or a generated report line checks it on every run. It does
not mean that the candidate or the supervisor has checked it. Numbers are not copied into this file; they are
in `results/c3/RESULTS.md` (generated) so that they cannot drift.

## 1. Verification ladder: claim → test

All tests are in `tests/test_satisac_*.py` and run in CI on Python 3.12 and 3.13 (`uv run pytest`).

| Step | Claim | Test (file: function) | Kind of evidence |
|---|---|---|---|
| 1 | Rapp is linear at small signal, saturates at one, tends to the soft limiter | `pa: test_rapp_is_linear_at_small_signal_and_saturates`, `test_rapp_tends_to_the_soft_limiter` | limits |
| 1 | Quadrature and Laguerre functions are orthonormal | `pa: test_laguerre_functions_are_orthonormal_under_the_quadrature` | identity |
| 1 | Series coefficients are right | `pa: test_third_order_polynomial_matches_its_closed_forms`, `test_soft_limiter_closed_forms` | closed forms |
| 1 | Output covariance of a Rapp array is right, including overdrive | `pa: test_rapp_output_covariance_matches_monte_carlo` | Monte Carlo of the amplifier |
| 1 | Truncation error falls with the order; the tail keeps the output power | `pa: test_series_truncation_error_decreases_and_tail_keeps_the_trace` | convergence |
| 1 | Fully correlated inputs give a fully coherent output; unused elements are harmless | `pa: test_fully_correlated_inputs_give_a_fully_coherent_output`, `test_unused_elements_do_not_break_the_covariance` | limiting cases |
| 1 | Mean output envelope (DC law) is right | `pa: test_mean_envelope_matches_closed_form_and_monte_carlo` | closed form, Monte Carlo |
| 2 | With a linear amplifier the evaluator gives the textbook SINR | `evaluate: test_linear_amplifier_reduces_to_the_textbook_sinr` | reduction |
| 2 | Analytical SINDR and illumination equal a time-domain simulation | `evaluate: test_analytical_evaluation_matches_time_domain_simulation` | independent computation |
| 2 | Radiated power equals the integral of the pattern | `evaluate: test_radiation_pattern_integrates_to_the_radiated_power_for_half_wavelength_spacing` | conservation |
| 2 | The normalisation cannot be bypassed | `evaluate: test_scenario_rejects_an_amplifier_that_is_not_normalised` | guard |
| 3 | First-order solver finds the optimum of the convex problems | `designs: test_first_order_solver_agrees_with_the_semidefinite_program` | independent solver |
| 3 | The dual certificate closes the gap, and is valid for any precoder | `designs: test_dual_certificate_closes_the_gap`, `test_dual_bound_is_valid_for_a_poor_precoder` | weak duality |
| 4 | Proposition 1: construction from any feasible scheme, and ordering of the designs | `designs: test_upper_bound_construction_of_proposition_1`, `test_amplifier_aware_design_is_feasible_and_below_the_per_element_bound`, `test_constant_envelope_block_metrics_and_bound`; `study: test_point_orders_the_designs_and_is_serialisable`, `test_max_min_is_ordered_by_the_bounds` | numerical check of the proof steps |
| 5 | One beam, no interference: the known answer, with ideal amplifiers (D0, D1, D4) and through the amplifiers at the drive cap (D2, D3) | `designs: test_one_beam_limit`, `test_one_beam_limit_through_the_amplifiers` | limiting case |
| 5 | Infeasible targets are reported, not silently relaxed | `designs: test_infeasible_target_is_reported`; `study: test_infeasible_target_skips_the_bounded_designs` | behaviour |
| 5 | Per-element limit costs nothing for separated beams | `designs: test_per_element_limit_costs_nothing_for_separated_beams_and_little_for_close_ones` | structure |
| 6 | Drive compensation makes the linear part equal the design; the naive variant does not | `designs: test_drive_compensation_makes_the_linear_part_equal_the_design`, `test_input_referred_variant_feeds_the_design_unchanged` | identity |
| 6 | The back-off search returns a point that meets the target; margin and back-off refinement only help and find points between the grid values | `designs: test_back_off_search_returns_an_operating_point_that_meets_the_target` | behaviour |
| 6 | Under a binding DC cap the back-off search ends at the cap, not a grid step below it | `designs: test_back_off_search_reaches_a_binding_dc_cap` | behaviour |
| 6 | A DC cap is respected and costs illumination | `designs: test_dc_cap_is_respected_and_costs_illumination` | behaviour |
| 7 | Filter pair is Nyquist; an ideal chain returns the symbols | `waveform: test_rrc_pulse_is_a_unit_energy_nyquist_root`, `test_shaping_keeps_power_and_an_ideal_chain_returns_the_symbols` | identity |
| 7 | With a linear amplifier the waveform metrics equal the symbol-rate model | `waveform: test_linear_amplifier_waveform_metrics_equal_the_symbol_rate_model` | reduction |
| 7 | Leakage ratio falls with the drive; the compliant drive meets the limit | `waveform: test_leakage_ratio_falls_with_the_drive_and_the_compliant_drive_meets_the_limit`; `study: test_drive_limits_follow_the_leakage_limit` | monotonicity, bisection |
| 7 | Pulse shaping breaks the constant envelope; out-of-band distortion makes the symbol-rate model conservative | `waveform: test_pulse_shaping_breaks_the_constant_envelope`, `test_out_of_band_distortion_makes_the_symbol_rate_model_conservative` | behaviour |
| 7 | Finite alphabets stay close to the Gaussian model | `waveform: test_finite_alphabet_streams_stay_close_to_the_gaussian_model` | Monte Carlo |
| 7 | Clipping and filtering lowers the peak, stays in the channel, and changes nothing when the level is far above the peaks | `waveform: test_clipping_and_filtering_lowers_the_peak_and_stays_in_the_channel` | behaviour |
| 7 | D2c meets target, leakage limit and DC cap on the block it was searched on, is reported from an independent block, and is at least as good as plain back-off at waveform level | `study: test_clip_and_filter_baseline_meets_its_constraints_and_beats_plain_back_off` | behaviour, hold-out |
| 4 | The bound for the Gaussian designs (`D1g`) holds for D2 and D3 and is tighter than `D1c` | `study: test_bound_for_the_gaussian_designs_holds_and_is_tighter` | numerical check of the proposition |
| 1 | A quadrature order whose weights overflow is refused | `pa: test_quadrature_order_that_overflows_is_refused` | guard |
| 8 | Constant-envelope blocks share the receiver scaling; the pooled value is at least the worst block | `designs: test_blocks_share_the_receiver_scaling_and_pool_to_the_target` | identity |
| — | Geometry and link budget | `link: test_nadir_geometry`, `test_slant_range_matches_the_elevation_formula`, `test_ground_distance_round_trip_and_direction`, `test_link_budget_against_a_hand_calculation`, `test_echo_snr_scales_as_the_radar_equation` | hand calculation |
| — | Array | `array:` seven tests (steering, derivatives, beamwidth, element gain) | identities |
| — | 3GPP anchoring | `scenarios: test_payload_powers_follow_from_the_3gpp_eirp`, `test_handheld_noise_temperature`, `test_3gpp_beam_centre_cnr_is_reproduced` | reproduction of a published budget |

## 2. Checks made on every experiment run (in `results/c3/RESULTS.md`)

| Check | Where in the report |
|---|---|
| Dual certificate gap of every D0, D1, D1c, D1g point | "Consistency checks" table |
| No amplifier-limited point above the D1c bound; D0 ≥ D1 ≥ D1c | "Consistency checks" table |
| No D2 or D3 point above the `D1g` bound | "Consistency checks" table |
| D3 never below D2 where D2 is feasible | "Consistency checks" table |
| Time sharing: distance of each front from its upper concave hull | "Would time sharing beat the fronts?" table |
| Operating point chosen for D2c (margin, clip level, drive): at a grid edge or inside | "Operating points chosen for D2c" table |
| D3 points the solver reached but the common evaluator rejected | "Consistency checks" table |
| Measured leakage ratio of every pulse-shaped point | front tables (hollow markers in the figures when below the limit) |
| Series truncation: results at orders 4, 8, 16, 32 | "Robustness" section |
| Analytical model against time domain, Gaussian and finite alphabets | "Robustness" section |
| Block length, number of blocks and alphabet for the constant-envelope design | "Robustness" section |

## 3. Checks made once by the assistant (not automated)

- Mutation trial (deliberately wrong code, to see whether the tests notice): see Section 5.
- The continuous search of D2 (back-off and margin) was compared with a dense grid (0.1 dB in back-off, 0.1 dB
  in margin, 4970 designs per target) on a 4 × 4 case with the 24 dB drive cap, at SINDR targets of 0, 5 and
  8 dB, with and without a DC cap of 0.45. Illumination of the search minus that of the best grid point:

  | target [dB] | no DC cap | DC cap 0.45 |
  |---|---|---|
  | 0 | +0.001 dB | +0.081 dB |
  | 5 | +0.031 dB | +0.131 dB |
  | 8 | +0.169 dB | not run |

  The search is nowhere below the grid; it is above it because it is continuous in both variables. One case
  and three targets are a sample. The script is not in the repository (it took about 40 minutes).
- The consistency table of the final run was read by the assistant: 0 of 230 D2 or D3 points above `D1g`,
  0 of 358 amplifier-limited points above `D1c`, D3 below D2 at 0 of 108 points, largest dual gap 6.3e-4 dB.
- The operating points chosen for D2c were read: at low and middle rates the search picks the hardest clip
  level of its grid (−6 dB relative to the rms amplitude), i.e. a grid edge, and on the reporting block 5 of
  31 D2c points of the emission-limited cases miss the 24 dB limit by more than 0.3 dB (worst 23.5 dB), all
  at the low-rate end. Both facts are stated wherever D2c is interpreted.
- Sensitivity of D2c to that grid edge: the search was repeated at five targets of the main case with clip
  levels of −12, −9, −6 and −3 dB (same seed and blocks). It then picks −12 dB at four targets and −9 dB at
  one, the peak-to-average ratio falls from about 2.1 to 1.9 dB, and the illumination rises by 0.10 to
  0.24 dB at a minimum rate that is 0.005 to 0.03 bit/s/Hz lower. The stored D2c results therefore
  understate clipping by about 0.1 to 0.2 dB in the main case; they were not replaced. The script is not in
  the repository.
- The 24 dB leakage-ratio limit was read in the text of TS 38.108 V20.0.0, Table 6.6.3.2-2.
- The reviewers' two main objections were reproduced by measurement before the model was changed (leakage
  ratio against drive; DC law against Monte Carlo).
- Figures were looked at after rendering.

## 4. Not verified

- **Sources.** The candidate has read none of the nearest works. Three of eight literature clusters were not
  re-checked by a second agent. Novelty statements are provisional.
- **Global optimality of D3 and D4.** They are stationary points from a few starts. No stationarity
  residual is computed by the code (a reviewer computed one for D3 by hand: 1.6e-7, and found a spread of
  0.07 dB over starts for D4). For D3 the distance to `D1g` bounds what a better optimiser could gain; for
  D4 only the distance to `D1c` is known.
- **Optimality of the D2 and D2c searches.** D2 is compared with a dense grid on one small case (Section 3);
  D2c is a grid search over three parameters with a refined drive, not an optimisation.
- **The acceptance tolerance of the DC cap** differs between D2 (relative 1e-9) and D3 (relative 2e-3); the
  effect on illumination is at most 0.03 dB.
- **The leakage-ratio definition.** Ours is an approximation of the 3GPP measurement, and the table read
  covers channel bandwidths up to 20 MHz while the scenario uses 30 MHz.
- **Amplifier parameters.** Rapp smoothness values are not sourced for a satellite amplifier; the DC law is a
  textbook model.
- **Anything about a sensing receiver.** Illumination only.
- **Hardware.** Nothing was measured. A conducted bench measurement is planned (`EXPERIMENT_PLAN.md`,
  DEC-28); its analysis code has only been run on simulated captures (Section 6).
- **Independent review of the revised code and of the results.** A second optimisation review was made
  (`review/REVIEW_optimisation_pass2.md`; its findings led to DEC-27). A six-lens review of the final code,
  scripts and documents was started on 22 Dec 2026 and stopped by the usage limit before any lens
  reported; it has not been repeated. The assistant's own checks in its place are listed in Section 3.

## 5. Mutation trial

`scripts/c3_mutation_trial.py` applies 32 deliberate errors to the study code (and 16 to the bench code,
Section 6), one at a time, to a temporary copy of the
package and runs the tests named for each (the repository is never modified).

- First run (22 Dec 2026, after the model revision): **17 of 22 caught, 5 survived.** The survivors were
  gaps in the tests, not errors in the code:

  | Survivor | Gap | Test added or tightened |
  |---|---|---|
  | wrong exponent of the correlation in the terms of order two and higher | no test reached those terms with enough weight | `pa: test_hard_limiter_cross_correlation_matches_its_closed_form` (closed form of the hard limiter) |
  | leakage ratio takes the better side | the definition itself was never tested | `waveform: test_leakage_ratio_definition_on_a_signal_with_known_spectrum` |
  | adjacent channel twice as wide | same | same test |
  | DC load computed from the mean power | only its use was tested | `evaluate: test_dc_load_is_the_mean_output_envelope` |
  | DC cap in the solver on the mean-power law | the test only asked that the cap is not exceeded | `designs: test_dc_cap_is_respected_and_costs_illumination` now requires the cap to bind |

- After these four tests: **22 of 22 caught** (each former survivor re-run against the new tests).
- Ten mutations were added with the later code (drive limits and the bounds `D1c` and `D1g`, the continuous
  back-off search and its DC-cap bisection, clipping and filtering, the quadrature guard of the amplifier
  series). Complete run on the final code (22 Dec 2026, 32 mutations, about 30 minutes): **32 of 32 caught.**
- What the trial does not cover: the experiment and report scripts, the scenario and link-budget modules
  (covered by a hand calculation and the 3GPP reproduction instead), and errors that change nothing the tests
  measure. Thirty-two mutations are a sample, not a proof.

## 6. Bench measurement code (`src/satisac/bench.py`, DEC-28)

Written and checked by the assistant alone on 22 Dec 2026; no second reader, no hardware.

- **Tests** (`tests/test_satisac_bench.py`, 31 functions): alignment of a delayed, rotated, frequency-shifted
  capture; leakage ratio equal to the study's definition (`waveform.aclr_db`) on the same samples; noise-floor
  subtraction; in-band quality including the processing gain of the matched filter; recovery of Rapp curves
  with and without a phase term from noisy captures; a model-free 1 dB compression point against the closed
  form; permitted power from a pilot-referenced sweep against the bisection of the study
  (`waveform.compliant_drive`), immune to gain drift between captures; prediction from a fitted law and from
  the measured curve itself (on an amplifier that is not a Rapp law); array emulation from one chain against
  the direct evaluation (`waveform.evaluate_waveform`, equal to 1e-12 on simulated outputs).
- **Mutation trial:** 16 deliberate errors in `bench.py` (`bn-01` … `bn-16`), **16 of 16 caught** on
  22 Dec 2026. The simulated chain (`Chain`) is not mutated: an error there would make the dry run wrong
  without making the analysis wrong.
- **Dry run** (`scripts/c3_bench_dryrun.py` → `results/c3/bench_dryrun.md`): the analysis applied to
  simulated captures with assumed radio imperfections. Its checks (tolerances fixed before the run) pass.
  It runs in quick mode in CI.
- **Two errors found by the dry run and corrected before anything was committed.** (1) The first decision
  text quoted the symbol-level ratio (2.4 dB) as the value a bench would show; the shaped waveform gives
  about 2.0 dB. (2) The first transmitter model was a cubic that folds back, and could not show a leakage
  ratio worse than 36 dB: rows labelled "radio alone leaks at 30 dB" and "34 dB" were in fact at 36 dB. The
  model now saturates, and the calibration refuses a target it cannot reach.
- **Not verified:** everything that needs hardware. The imperfection values of the "typical radio" are
  assumptions, not measurements of a B210 or a Pluto. The capture scripts do not exist yet. Hardware limits
  quoted in the plan come from search summaries, not from data sheets read in full.
