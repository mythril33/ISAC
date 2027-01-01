# C3 — What is verified, by what, and what is not

Status: 1 Jan 2027, for the results of the complete rerun (seed 20261222; scenario of DEC-32 and DEC-35: main
case S band, 2 GHz, 20 MHz; second case Ku band, 11 GHz, 100 MHz). "Verified" here means: a test or a generated
report line checks it on every run; Section 3 lists what was checked once. It does not mean that the candidate or
the supervisor has checked it. Results of the study are not repeated here; they are in `results/c3/RESULTS.md`
(generated). The counts of checks below were read on 24 Dec 2026, those of the tests on 1 Jan 2027.

## 1. Verification ladder: claim → test

The tests are in `tests/test_satisac_*.py` (model, designs, search, waveform, detection, bench) and
`tests/test_c3_*.py` (reports and texts). The CI runs the whole suite on Python 3.12 and 3.13 (`uv run pytest`).
Number of test cases as collected by `pytest --collect-only -q`, 1159 in all; a parametrised test function counts
once per parameter set:

| File | Cases | File | Cases |
|---|---|---|---|
| `test_satisac_array.py` | 7 | `test_satisac_post_detection.py` | 33 |
| `test_satisac_backoff_search.py` | 26 | `test_satisac_post_fronts.py` | 8 |
| `test_satisac_bench.py` | 62 | `test_satisac_scenarios.py` | 13 |
| `test_satisac_designs.py` | 28 | `test_satisac_study.py` | 92 |
| `test_satisac_detect.py` | 26 | `test_satisac_waveform.py` | 26 |
| `test_satisac_evaluate.py` | 12 | `test_c3_bench_levels.py` | 12 |
| `test_satisac_link.py` | 5 | `test_c3_detection.py` | 94 |
| `test_satisac_pa.py` | 17 | `test_c3_report.py` | 186 |
| `test_c3_alphabet_check.py` | 9 | `test_c3_texts.py` | 139 |
| `test_satisac_echo.py` | 65 | `test_c3_gate_baselines.py` | 24 |
| `test_c3_gate_accounting.py` | 24 | `test_c3_bench_steps.py` | 52 |
| `test_c3_bench_capture.py` | 60 | `test_c3_bench_report.py` | 60 |
| `test_c3_pa_curves.py` | 35 | `test_c3_curve_designs.py` | 4 |
| `test_c3_curve_explanation.py` | 8 | `test_c3_paper_curves.py` | 32 |

The table names the test functions behind the main claims; it is not a complete list of the tests.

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
| 7 | Two QPSK streams deviate by less than 1 dB from the Gaussian model | `waveform: test_two_qpsk_streams_deviate_by_less_than_one_decibel_from_the_gaussian_model` | Monte Carlo |
| 7 | Clipping and filtering lowers the peak, stays in the channel, and changes nothing when the level is far above the peaks | `waveform: test_clipping_and_filtering_lowers_the_peak_and_stays_in_the_channel` | behaviour |
| 7 | D2c meets target, leakage limit and DC cap on the block it was searched on, is reported from an independent block, and is at least as good as plain back-off at waveform level | `study: test_clip_and_filter_baseline_meets_its_constraints_and_beats_plain_back_off` | behaviour, hold-out |
| 4 | The bound for the Gaussian designs (`D1g`) holds for D2 and D3 and is tighter than `D1c` | `study: test_bound_for_the_gaussian_designs_holds_and_is_tighter` | numerical check of the proposition |
| 1 | A quadrature order whose weights overflow is refused | `pa: test_quadrature_order_that_overflows_is_refused` | guard |
| 8 | Constant-envelope blocks share the receiver scaling; the pooled value is at least the worst block | `designs: test_blocks_share_the_receiver_scaling_and_pool_to_the_target` | identity |
| 7 | Leakage ratio with the filter placement of the standard, mask margin and error-vector magnitude on signals with known content | `waveform: test_leakage_ratio_definition_on_a_signal_with_known_spectrum`, `test_leakage_ratio_with_a_guard_between_the_channels`, `test_mask_margin_of_a_flat_pedestal`, `test_a_spectrum_on_the_mask_has_no_margin_and_the_leakage_ratio_of_the_mask`, `test_error_vector_magnitude_of_a_stream`; `evaluate: test_error_vector_magnitude_matches_a_symbol_rate_simulation` | known signals |
| 7 | The drive caps name the rule that binds, under all three rules | `waveform: test_compliant_drive_under_the_three_rules`; `study: test_drive_limits_name_the_rule_that_binds` | behaviour |
| 9 | The searches of D2 and D2c reach a dense grid search on small problems, D2 also under a limit on the error-vector magnitude | `backoff_search: test_search_reaches_a_dense_brute_force`, `test_limit_on_the_error_vector_magnitude_against_a_dense_grid`; `study: test_clip_and_filter_search_against_brute_force` | brute force |
| 9 | The calibration on the pulse-shaped signal finds an admissible design if one exists (on test problems) and never returns one that is not | `study: test_calibration_ends_with_an_admissible_design_if_one_exists`, `test_calibration_never_returns_a_design_that_is_not_admissible`, `test_designs_meet_target_and_rule_as_measured` | behaviour |
| 9 | D4 reports the admissible amplitude that illuminates most (DEC-41); the calibrated D2 is a candidate of D3 (DEC-39) | `study: test_constant_envelope_reports_the_amplitude_that_illuminates_most`, `test_calibrated_backoff_design_is_a_candidate_of_the_amplifier_aware_one` | behaviour |
| 9 | D3 and D4 meet a limit on the error-vector magnitude; the gradients of these constraints are right | `designs: test_amplifier_aware_design_meets_a_limit_on_the_error_vector_magnitude`, `test_constant_envelope_blocks_meet_a_limit_on_the_residual`, `test_gradient_of_the_error_vector_constraint_of_the_amplifier_aware_design`, `test_gradient_of_the_residual_constraint_of_the_constant_envelope_design` | behaviour, numerical gradient |
| 10 | Reading of the fronts (DEC-42): best admissible design at or above the target, nothing from below, nothing read lower than computed, no rise with the target | `post_fronts:` eight tests | behaviour |
| 10 | Reading of the fronts (DEC-44): start at the lowest rate asked for; D2c read like the other designs and holding the D2 designs; no point at a rate its design does not reach | `c3_report: test_a_front_starts_at_the_rate_asked_for_at_the_lowest_target`, `test_the_front_of_the_clipping_baseline_also_takes_the_designs_without_clipping`, `test_a_point_taken_from_another_design_sits_at_a_rate_that_design_reaches` | behaviour |
| 11 | What a sensing receiver can explain of the waveform; the detection ratio against closed forms and against a simulated receiver | `detect: test_one_element_coherence_is_the_bussgang_value`, `test_hard_limiter_coherence_is_a_quarter_of_pi`, `test_record_against_the_time_domain_definitions`; `post_detection: test_full_receiver_against_the_formula`, `test_probability_against_simulated_threshold_crossings` | closed forms, Monte Carlo |
| 12 | Generated texts state a cause, a sign or a scope only where the stored data support it | `c3_texts:` and the text tests of `c3_report:` | behaviour |
| 13 | Alphabet check (DEC-48, DEC-53): the route with Gaussian symbols gives back a stored D4 record; the solver of the package is put back after the exchange of the symbols; leads are counted per target; the stored result is complete and its text follows from it | `c3_alphabet_check: test_quick_control_agrees_with_the_stored_record`, `test_block_solver_changes_the_symbols_and_is_put_back`, `test_verdict_goes_target_by_target`, `test_stored_result_is_complete_and_the_text_follows_from_it` | comparison with stored data, behaviour |
| 14 | Published amplifier curves (DEC-58, DEC-59): normalised to small-signal gain and saturation one, continued without a jump in value or slope, the gradient used by D3 is finite; the stored rows of both sensitivity reports belong to these curves and the texts follow from them | `c3_pa_curves: test_normalisation_and_saturation`, `test_continuation_matches_value_and_slope`, `test_numpy_and_jax_agree_and_the_gradient_is_finite`, `test_stored_rows_are_reproduced`, `test_stored_report_is_current`; `c3_curve_designs: test_configure_changes_the_amplifier_only`, `test_equal_load_rows_hold_the_load_of_the_baseline`, `test_the_stored_report_is_current` | identities, recomputation of stored rows (the designs of DEC-59 are not recomputed) |
| — | Geometry and link budget | `link: test_nadir_geometry`, `test_slant_range_matches_the_elevation_formula`, `test_ground_distance_round_trip_and_direction`, `test_link_budget_against_a_hand_calculation`, `test_echo_snr_scales_as_the_radar_equation` | hand calculation |
| — | Array | `array:` seven tests (steering, derivatives, beamwidth, element gain) | identities |
| — | 3GPP anchoring | `scenarios: test_payload_powers_follow_from_the_3gpp_eirp`, `test_handheld_noise_temperature`, `test_3gpp_beam_centre_cnr_is_reproduced` | reproduction of a published budget |
| — | Ku-band case and the bandwidths of both carriers | `scenarios: test_ku_band_case_against_a_hand_link_budget`, `test_symbol_rate_and_occupancy_of_the_two_carriers`, `test_emission_rules_follow_the_band` | hand calculation |

## 2. Checks made on every report run (in `results/c3/RESULTS.md`)

"Consistency checks over all stored operating points", as printed for the 145 stored operating points (one target
of one case each; fronts and limit sweep):

| Check | Checked | Violations |
|---|---|---|
| Dual bounds of D0, D1, D1c, D1g not below the primal value; largest gap 1.0e-3 dB | 558 | 0 |
| Order D0 ≥ D1 ≥ D1c ≥ D1g | 145 | 0 |
| D2 and D3 without DC cap not above D1g | 246 | 0 |
| D2, D3 and D4 without DC cap not above D1c | 374 | 0 |
| D2 and D3 under a DC cap not above D1g (loose: the bound ignores the cap) | 104 | 0 |
| D2, D3 and D4 under a DC cap not above D1c (loose, as above) | 141 | 0 |
| Illumination under a DC cap not above the DC load | 141 | 0 |
| D2c not above D1 at the achieved rate | 156 | 0 |
| D3 not below D2 where D2 is feasible | 178 | 0 |
| Starts of D3 that the solver reports as solved and the common evaluator rejects | 750 | 0 |
| Calibration measurement of D2, D3 and D4 meets the SINDR target and the error-vector magnitude rule | 521 | 0 |

- The bounds do not know the error-vector magnitude rule. Where it binds, "not above the bound" is a weak check.
- In 272 comparisons a calibrated design is held against the bound of the next lower target it reaches, which is
  valid but loose; in 12 cases there is no lower target and no comparison.
- The row on the D3 starts covers the starts stored in the records, which are those of the last calibration trial of
  each record only. 39 of the 217 D3 records have no design; for 25 of them designs were made and none measures the
  target after pulse shaping, for 14 none was made.

Other checks printed on every run:

| Check | Where in the report |
|---|---|
| Points that the search decided or may have decided: 22 entries. 2 missing D4 points in Ku band just below their own largest common SINDR; 16 records without a D4 design where D2 or D3 has one (4 in Ku band, 12 in S-band cases with an emission limit; 15 of the 16 under a DC cap), which can be a real limit of D4; 4 D2c points at an end of a search range. A D2c drive at the overdrive cap no longer counts as such an end | "Search health" |
| D2c accepted on a second block: 156 of 156 points. The reported value is that of the second block, which therefore takes part in the choice | "Seeds and block sizes" |
| Leakage ratio, mask margin and error-vector magnitude of every reported block, with shortfall and its cost | "Emission rules on the pulse-shaped points" |
| Effort, windows, lowered amplitudes and reasons of the calibration | "Calibration of D2, D3 and D4" |
| Which target each front point was made for | "Fronts — minimum user rate against illumination", table "Targets at which a front takes another design than the one made for the target" |
| Time sharing: distance of each front from its upper concave hull | "Would time sharing beat the fronts?" |
| Series truncation at orders 4, 8, 16 and 32; analytical model against time domain for Gaussian and finite alphabets; block length, number of blocks and alphabet of the constant-envelope design (two operating points of the main case) | "Checks of the modelling assumptions" |

At the two operating points of the last row the model and the time-domain simulation with Gaussian symbols differ
by at most 0.009 dB in the smallest SINDR. With finite alphabets the illumination is higher than in the model: by up
to 0.45 dB for the linear designs and by up to 1.2 dB for a constant-envelope block.

## 3. Checks made once (not automated)

**Independent check of 24 Dec 2026 (DEC-45).** Nine checks with their own scripts on the stored results of the rerun,
each followed by a second check that tried to refute the findings: 59 findings, 45 confirmed, 13 confirmed in part,
1 refuted; 51 further items came from the second checks. It was made before DEC-44.

- *Confirmed.*
  - Amplitude choice of D4 (DEC-41 item 1): recomputed from the stored trials for all 165 feasible D4 records, no
    disagreement.
  - Reading of the fronts (DEC-42): an implementation written from the text gives the same design at all 475
    entries; the 192 differences stored at that time agree to 1e-14 dB.
  - Stored records: one code hash in all files, complete, no value out of range. The numbers of the detection
    report were reproduced by an implementation that does not import the package.
- *Found and changed.* The low end of the comparisons with D2 and D2c; fronts now start at the lowest rate asked for,
  and D2c is read like the other designs and holds the D2 designs (DEC-44). The other findings concern texts; they are
  applied to the reports and documents (DEC-46) and to the generated paper and notes (DEC-47). No reported difference
  changed.
- *Second check of DEC-44, closed (DEC-46, DEC-47).* The start of the fronts and the reading of D2c were recomputed from
  the stored records in a separate reading. The one deviation found is that D2c reads 0.02 to 0.15 dB below D2 at five
  targets, where the D2 design misses the leakage ratio on its reported block and is therefore not taken. A further
  recount gives 56 targets in 10 fronts at which the front of D2c takes a D2 design.
- *Last consistency reading, finished (DEC-50).* The regenerated paper, the texts of the results, the detection report
  and the documents were compared once more with the stored data, each part with a second reading of its findings; what
  held is applied. Not compared: part of the per-case tables of `RESULTS.md` (bounds, drive, DC load, calibration, D2c
  settings), the cross-section, probability and loss tables of the detection report, the contents of most figures, and
  the values of runs that are not stored (DEC-45).
- *Mask readings of D4 in Ku band.* They fall short always to the same side (7 of 11 targets of the main Ku case, by up
  to 0.35 dB; 3 in the second Ku case). Explained as an effect of the reading: the smallest of 200 window margins of
  a short block is biased low, the elements of a D4 block carry related signals, and all targets share one symbol
  draw. Over twelve symbol draws at one target the mean excess over the expected spectrum is −0.04 dB (95 %
  interval −0.22 to +0.16 dB).
- *Spread over seeds.* D4 redesigned with further seeds at low targets of the two main cases: after pulse shaping its
  in-band illumination ranges over 0.22 dB at the designs the fronts take at their low end (four seeds) and over 0.34
  dB (S band) and 0.39 dB (Ku band) at the lowest targets (three seeds). The stored seed is the lowest of those run.
  D3 moves by 0.02 dB with the seed at symbol rate, and by a standard deviation of 0.04 to 0.05 dB with the
  reported block. With both redesigned, D4 − D3 after pulse shaping at the lowest common rate takes the values
  +0.53, +0.54 and +0.65 dB (S band) and +0.40, +0.42 and +0.53 dB (Ku band); the smallest is the stored one. For the
  higher targets checked later see Section 4.

**Symbol alphabet of the users (DEC-48, DEC-53).** `scripts/c3_alphabet_check.py`, result in
`results/c3/alphabet/ALPHABET.md`: QPSK in place of Gaussian user symbols at the 12 targets of the two main cases, three
seeds each. D3 and D4 are compared at 11 targets in S band and 10 in Ku band; at 7.01 dB (S) and at 10.94 and 11.44 dB
(Ku) the stored fronts have no D3.

- *Control.* The same route with Gaussian symbols reproduces the stored records within 2e-5 dB.
- *Repeated apart from the script* (for the three targets per case of DEC-48). The leads were recounted from the
  readings of each design; one D4 design and the search of D3 in Ku band were made again with other scripts.
- *Outcome.* For a ground receiver that knows the user data only and has no reference antenna, the lead of D3 over D4 in
  the main S-band case with 0 dBi towards the satellite holds with Gaussian symbols (33 of 33 combinations of target and
  seed) and not with QPSK (0 of 33, also with the best variant of D3 that was tried). At five of the 11 targets the lead
  of D4 with QPSK is close to the 0.5 dB from which designs are told apart. At 3.21 and 4.21 dB D4 is ahead by only 0.2
  to 0.3 dB, so the two are not told apart. The firm statement at these seven targets is that D3 does not lead.
- *One extension after a first look at the result.* At 7.44 dB in Ku band the search of D3 for QPSK was extended
  (DEC-53). It favours D3 and changed no other target.
- *Not covered.* The other 12 fronts, other user layouts, 16QAM, multi-carrier signals, D2c, a D3 designed for QPSK from
  the start.

**Other user layouts (DEC-56).** Checked in the main Ku case only, at 2.437, 4.437 and 5.937 dB, on the stored layout
and four drawn ones, with Gaussian symbols: the order D4 above D3 above D2 in illumination holds at all 15 points
(D4 minus D3 +0.58 to +2.17 dB after pulse shaping, D3 minus D2 +1.0 to +2.2 dB). The sign of the difference in array
gain between D4 and D3 does not hold. Neither the S band nor any other target was checked
(`results/c3/gate/G1.md`, `G2.md`).

**Sensitivity to the 16QAM limit (12.5 %).** The two main fronts were run with it (`results/c3/data_evm16qam/`, no D2c).
For the differences at equal rate, without a DC cap and with amplifiers of fixed size, the order of the designs does not
change; of all 76 tabulated differences three change their sign (DEC-46).

**Sources.** The leakage-ratio limits, the mask and the error-vector magnitude limits were read in the converted text
of TS 38.108 V19.3.0 (tables and clauses in DEC-32 and DEC-34 to DEC-36). The 24 dB limit (Table 6.6.3.2-2) covers
channels of 3 to 20 MHz, so the present main case lies inside the table.

**Checks of 22 Dec 2026 on the earlier scenario and code, not repeated.** They say nothing directly about the present
numbers.

- The continuous search of D2 (back-off and margin) was compared with a dense grid (0.1 dB in both, 4970 designs per
  target) on a 4 × 4 case with the 24 dB drive cap: at SINDR targets of 0, 5 and 8 dB it lay 0.001, 0.031 and 0.169
  dB above the best grid point, and with a DC cap of 0.45 at 0 and 5 dB 0.081 and 0.131 dB above it. Smaller
  comparisons of this kind are now tests (step 9 of Section 1).
- D2c with a wider clip grid (−12, −9, −6 and −3 dB) at five targets of the earlier main case gained 0.10 to 0.24 dB.
  The present grid runs from −12 to +6 dB; where an emission rule holds, no stored D2c point clips harder than
  +2 dB above the root-mean-square amplitude.

## 4. Not verified

- **The hand-over of the front reading to D2 and D2c.** The reading of DEC-44 was recomputed (Section 3), but it is a
  choice: every stated difference that involves D2 or D2c depends on it at low rates.
- **Seed spread beyond a few points.** D4 was redesigned with other seeds at low targets of the two main cases and, in
  the alphabet check (Section 3, three seeds), at every compared target of these cases. At those above 0 dB the
  illumination after pulse shaping of the design that a front takes ranges over 0.05 to 0.21 dB; the designs made for
  4.44 dB in Ku band range over 0.37 dB. At −2.79 and −0.29 dB in S band the range is 0.19 and 0.17 dB. The capped
  variants and the other 12 fronts were not redesigned. The stored results hold one seed for every design: the seed of
  D3 was varied only in the check of Section 3 and not in the stored results. The numbers of the seed and mask studies
  come from the check; one of the seed runs was repeated.
- **Global optimality of D3 and D4.** They are stationary points from a few starts. For D3 the distance to `D1g` bounds
  what a better optimiser could gain (main case, symbol rate: 0.16 / 0.30 / 1.95 dB at the lowest common rate, in the
  middle and at the end). For D4 only the distance to `D1c` is known (1.51 / 1.48 / 2.42 dB). Six stored D4 points did
  not converge; they are admissible as measured.
- **The amplitude search of D4.** Lower amplitudes are tried only if the full amplitude has no admissible design, so a
  record at full amplitude need not be the brightest (DEC-45).
- **The D2c search.** Its margin grid ends at 12 dB, and candidates are accepted on a second short block; it is weaker
  than the search of D2. The fronts compensate for this by admitting the D2 designs (DEC-44); the search itself was not
  rerun.
- **Emission rules as conformance.** Leakage ratio, mask and error-vector magnitude are models of the rules of TS 38.108
  on a single-carrier signal, not conformance measurements (DEC-35, DEC-36).
- **Amplifier parameters.** The Rapp smoothness is not sourced for a satellite amplifier; the DC law is a textbook model;
  the amplifiers have no memory and no phase shift.
- **Detection.** The detection ratio is checked against a simulated receiver, not against measured data. At the lowest
  Ku target the lead of D3 over D4 with a perfect reference, and on the whole map, holds for the stored seed only
  (DEC-45). For a receiver with the user data only and no reference antenna, at 0 and 10 dBi towards the satellite, it
  held there for the three seeds tried with Gaussian symbols (+0.6 to +1.0 dB) and falls below 0.5 dB with QPSK (DEC-48,
  DEC-53). All stored detection results are for Gaussian user symbols; with QPSK the order of D3 and D4 for a receiver
  with the user data only changes (Section 3, DEC-53). No detection result was computed for a multi-carrier signal,
  whose time samples are close to Gaussian; one single, unrepeated design trial with an OFDM-like waveform is noted in
  `TAKVIM_VE_YAYIN.md`, B.3.
- **Literature.** The candidate has read none of the nearest works. Three of the eight literature clusters were not
  checked a second time. Novelty statements are provisional.
- **Hardware.** Nothing was measured. A conducted bench measurement is planned (`EXPERIMENT_PLAN.md`, DEC-28); its
  analysis code has only been run on simulated captures (Section 6).

## 5. Mutation trial

`scripts/c3_mutation_trial.py` applies deliberate errors, one at a time, to a temporary copy of the package and runs
the tests named for each; the repository is never modified. It now holds 154 errors:

| Part | Errors |
|---|---|
| Operating-point driver and calibration (`st`) | 81 |
| Bench analysis (`bn`) | 16 |
| D4 (`ce`), waveform (`wf`), D2 search (`bo`) | 14, 13, 12 |
| Amplifier statistics (`pa`), front reading (`fr`), first-order solver (`fo`) | 6, 4, 3 |
| Metrics (`me`), evaluation (`ev`), scenarios (`sc`) | 2, 2, 1 |

- **The complete list was run on the present code on 24 Dec 2026: 154 of 154 errors caught.** It was run in several
  parts, each error once. `src/satisac` and the tests of it had their present state during all parts. The trial is not
  part of the CI.
- Earlier runs: 22 Dec 2026, the 32 errors in the study code that existed then, 32 of 32 caught, and the 16 bench
  errors, 16 of 16 caught; 24 Dec 2026, the four errors of the front reading, all caught (DEC-42).
- The first run of all (22 Dec 2026) caught 17 of 22. The five survivors were gaps in the tests and led to four
  tests: `pa: test_hard_limiter_cross_correlation_matches_its_closed_form`,
  `waveform: test_leakage_ratio_definition_on_a_signal_with_known_spectrum`,
  `evaluate: test_dc_load_is_the_mean_output_envelope`, and a tighter
  `designs: test_dc_cap_is_respected_and_costs_illumination`.
- What the trial does not cover: the experiment and report scripts, `satisac.detect`, `satisac.post.detection`, the
  link budget, and errors that change nothing the tests measure. The errors are a sample, not a proof.

## 6. Bench measurement code (`src/satisac/bench.py`, DEC-28)

No hardware was used, and there is no measured capture.

- **Tests** (`tests/test_satisac_bench.py`, 62 cases): alignment of a delayed, rotated, frequency-shifted
  capture; leakage ratio equal to the study's definition (`waveform.aclr_db`) on the same samples, with the filter
  placement of the 20 MHz channel; noise-floor subtraction; in-band quality including the processing gain of the matched
  filter; recovery of Rapp curves with and without a phase term from noisy captures; a model-free 1 dB compression point
  against the closed form; permitted power from a pilot-referenced sweep against the bisection of the study
  (`waveform.compliant_drive`), immune to gain drift between captures; prediction from a fitted law and from the measured
  curve itself; array emulation from one chain against the direct evaluation (`waveform.evaluate_waveform`); refusal of
  damaged captures; the verdict rules of the plan. The level plan has its own tests
  (`tests/test_c3_bench_levels.py`, 12 cases).
- **Full dry run of 24 Dec 2026** (`scripts/c3_bench_dryrun.py` → `results/c3/bench_dryrun.md`; not the quick mode): the
  analysis applied to simulated captures with assumed radio imperfections, leakage ratio defined as in the present main
  case. **102 of 102 checks passed:**

  | Kind | Passed | Meaning |
  |---|---|---|
  | against known truth | 46 of 46 | compared with a closed form or with a value computed by other code |
  | self-consistency | 45 of 45 | both sides share code, so a common error would not show |
  | must be refused | 11 of 11 | a wrong law, a memory effect or a damaged capture is recognised |

  Its Sections A, B and C (expected values, precision, radio faults) are descriptive and have no pass criterion. The
  tolerances are those set with version 0.3 of the plan. The quick mode runs in CI.
- **Mutation trial:** the 16 errors in the bench analysis were caught in the run of 24 Dec 2026 (Section 5). The simulated chain
  (`Chain`) is not mutated: an error there would make the dry run wrong without making the analysis wrong.
- **Two errors found by the first dry run (22 Dec 2026) and corrected.** (1) The first decision text quoted the
  symbol-level ratio of permitted powers as the value a bench would show; the shaped waveform gives less. (2) The first
  transmitter model was a cubic that folds back and could not show a leakage ratio worse than 36 dB; the model now
  saturates, and the calibration refuses a target it cannot reach.
- **Echo part E6** (`src/satisac/post/echo.py`, `scripts/c3_echo.py`): `tests/test_satisac_echo.py` (65 cases) and a dry
  run of its own on simulated captures (`scripts/c3_echo_dryrun.py` → `results/c3/echo/ECHO_DRYRUN.md`, 25 Dec 2026).
  Five chains without memory pass every criterion; three chains with an echo of 0.1 or 0.2 one symbol later get the
  verdicts written in the plan. The numerical echo agrees with the detection formula within 0.10 dB in the 130 cells
  that count (limit 0.2 dB). That is one draw: the receiver offset of the assumed radio shifts the difference from record
  to record, and correct software fails the check in roughly one set of eight records out of ten (scratch calculation, 64
  new simulated records per family; plan, Section 2, E6, and Section 13, item 6). The echo chains are self-consistency:
  prediction and judgement share the detection code. A trial with 36 single errors placed by hand in a private copy of
  `echo.py` and `c3_echo.py` (25 Dec 2026): the tests caught all 36. It is not part of `scripts/c3_mutation_trial.py`.
- **Scripts of the measurement steps**, tested on simulated captures and on a simulated radio only; the calls of the radio
  driver are not tested:
  - `scripts/c3_bench_capture.py` (`tests/test_c3_bench_capture.py`, 60 cases): every safety rule of the plan that can be
    checked by number stops what it is for, before the radio is opened; order of the steps; every capture is played at
    the gains that its file states; a noise capture before and after every sweep; no file is left by a sweep that stops
    half way, and none is replaced.
  - `scripts/c3_bench_steps.py` (`tests/test_c3_bench_steps.py`, 52 cases): Steps 1 and 3, the table of the radio alone and
    one curve from eight signals.
  - `scripts/c3_bench_report.py` (`tests/test_c3_bench_report.py`, 60 cases): list of the captures of Step 4; the criteria of
    E1, E2 and E3 against cases computed by hand; a row whose verdict changes with the noise capture at the end of the
    sweeps counts as undetermined, and only the capture at the start orders a repetition; refusals with their reason.
  - Errors placed by hand in copies of these scripts are reported in the plan, Section 9. They are not part of
    `scripts/c3_mutation_trial.py`.
- **Not verified:** everything that needs hardware. The imperfection values of the "typical radio" are assumptions, not
  measurements of a B210 or a Pluto. The scripts that take and read the captures exist, but
  have met no radio. Part of the hardware limits quoted in the plan
  comes from search summaries, not from data sheets read in full (read levels in the plan, Section 4.1).
