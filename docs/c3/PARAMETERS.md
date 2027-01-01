# C3 — Parameters: values, sources, status (v1.1)

Status: 24 Dec 2026; companion to `docs/c3/FORMULATION.md`, section 7. Two main cases (DEC-32, DEC-35): S band
(`s8_nadir`, 2 GHz, 20 MHz) and Ku band (`k8_vsat`, 11 GHz, 100 MHz). Sources: the code, the stored results of
the rerun of 23 and 24 Dec 2026 (`results/c3/data/`; 16QAM sensitivity: `results/c3/data_evm16qam/`), the
decision log, the note `docs/c3/literature/L5_parameters_and_standards.md` (L5) and the 3GPP texts. The candidate
has read none of the 3GPP texts. Novelty statements built on this are provisional.

- Status: STANDARD (the value stands in a standard; table or clause given); REPORT (it stands in a 3GPP
  technical report or contribution, a study assumption there and no requirement); DERIVED (computed from the
  rows named; sourced only if all of them are); ASSUMPTION (ours, or no source found).
- Origin: **C** read in the code; **Q** source line seen in the converted text, or "via L5"; **R** computed for
  this file with the functions named next to the numbers; **S** stored with the results, in `meta` or `limits`
  of `front_s8_nadir_p2_k4.json` and `front_k8_vsat_p2_k4.json` (other files where named).
- Code: `sc` = `src/satisac/scenarios.py`, `li` = `link.py`, `ar` = `array.py`, `pa` = `pa.py`,
  `wf` = `waveform.py`, `st` = `study.py`, `ex` = `scripts/c3_experiments.py`.
- Sources, 3GPP, read level: listed clauses and tables read, the rest not. [821] TR 38.821 V16.2.0; [811] TR
  38.811 V15.4.0; [108] TS 38.108 V19.3.0, the version the code follows (L5 read V20.0.0; written
  [108 V20] where only that version is meant); [863] TR 38.863 V20.0.0; [R1] R1-167297. The lines quoted from
  [811] clause 6.3 and [863] clause 6a.2.3.1 were found by text search; these clauses are not on L5's list
  of clauses read in full.

## 1. Parameters as used in the code

### 1.1 Orbit, band, 3GPP sets, array

S band: two values are Set-2 on 8 x 8 (the main case) and Set-1 on 16 x 16 (a variant). Ku band: 8 x 8 only.

| # | Parameter | S band | Ku band | Code | Status | Origin |
|---|---|---|---|---|---|---|
| A1 | Altitude; Earth radius | 600 km; 6371 km | the same | `sc:Payload.altitude_m`, `li:R_EARTH` | REPORT | C, Q |
| A2 | Carrier | 2.0 GHz | 11.0 GHz | `sc:Payload.carrier_hz` | REPORT | C, Q, S |
| A3 | Minimum elevation of any direction | 10 deg | 10 deg | `sc:build` | REPORT (S band); ASSUMPTION (Ku band) | C, Q |
| A4 | Channel bandwidth | 20 MHz | 100 MHz | `sc:Payload.bandwidth_hz` | STANDARD (a channel width with a limit); its choice: DEC-32 | C, Q, S |
| A5 | Occupied band | 19.08 MHz | 98.28 MHz | `sc:Payload.occupied_hz` | STANDARD | C, Q, S |
| A6 | Symbol rate | 15.264 MHz | 78.624 MHz | `sc:Payload.symbol_rate_hz` | DERIVED (A5, P3) | R, S |
| B1 | EIRP density | 28; 34 dBW/MHz | 7 dBW/MHz | `sc:S8`, `sc:S16`, `sc:K8` | REPORT | C, Q |
| B2 | 3GPP transmit gain (not used) | 24; 30 dBi | 38.5 dBi | docstring of `sc` only | REPORT | Q |
| B3 | Array, half-wavelength spacing | 8 x 8; 16 x 16 | 8 x 8 | `sc:S8`, `sc:S16`, `sc:K8`, `ar:UPA` | ASSUMPTION | C |
| B4 | Element gain; array gain | pi cos(theta); 23.03; 29.05 dBi | pi cos(theta); 23.03 dBi | `ar:element_gain` | ASSUMPTION | C, R |
| B5 | Reference back-off | 5 dB (sensitivity 3 and 7 dB) | 5 dB | `sc:Payload.reference_obo_db`, `ex:front_specs` | ASSUMPTION, see note | C, Q, S |
| B6 | Saturation power per element | 3.101; 0.772 W | 0.123 W | `sc:Payload.p_sat_w` | DERIVED (A4, B1, B3–B5) | R, S |
| B7 | Half-power beamwidth, direction cosine | 0.2215; 0.11075 | 0.2215 | `ar:UPA.beamwidth_u` | DERIVED (B3) | R, S |

- A1: [821] Table 6.1.1.1-1, "Satellite altitude | 35786 km | 1200 km | 600 km"; [863] Table 6c.2.2.1-2,
  "Satellite altitude | 35786 km | 600 km"; [811] clause 6.3, "The Earth is approximated as a true sphere with
  radius of 6371 km". A3: [821] Table 4.2-2, "10° for service link"; it only rejects layouts.
- A2: [821] "S-band (i.e. 2 GHz)"; [863] Table 6c.2.2.1-2, "Ku-band (i.e. 11 GHz for DL)", and Table 6c.2.2.1-3,
  "14GHz(UL) / 11GHz(DL)". Bands of [108] Table 5.2-1: n256 downlink "2170 MHz – 2200 MHz", +0.77 dB path loss
  at 2185 MHz (R); n248 and n247 downlink "10700 MHz – 12750 MHz", which holds 11 GHz.
- A4: 20 MHz is the widest channel in the leakage-ratio table below 10 GHz (P2), 100 MHz the widest in the
  one for n248 and n247. The link budgets of [821] use another width in S band ([821] Table 6.1.1.1-5, "S-band:
  DL 30 MHz and UL 30 MHz"); the scenario does not. At a fixed EIRP density and equal occupancy the signal-to-
  noise ratios do not depend on the bandwidth (test in `tests/test_satisac_scenarios.py`); `P_sat` in watts does.
- A5: [108] Table 5.3.2-1: 106 resource blocks of 180 kHz (15 kHz spacing, 20 MHz); 273 of 360 kHz (30 kHz
  spacing, 100 MHz). Occupancy 0.954 and 0.9828 of the channel. That a single-carrier signal fills this band is
  ours (DEC-35 item 1); [108] is written for CP-OFDM.
- A6: occupied band / 1.25. The noise of a user is taken over the symbol rate, so the signal-to-noise ratios
  here are per symbol: 1.17 dB (S band) and 1.04 dB (Ku band) above those over the channel bandwidth.
- B1: [821] Table 6.1.1.1-1, "Satellite EIRP density | 59 dBW/MHz | 40 dBW/MHz | 34 dBW/MHz"; Table 6.1.1.1-2,
  "Satellite EIRP density | 53.5 dBW/MHz | 34 dBW/MHz | 28 dBW/MHz" (last column: LEO-600); "NOTE 3: All these
  satellite parameters are applied per beam." [863] Table 6c.2.2.1-2, "Satellite EIRP density | 43 dBW/MHz | 7
  dBW/MHz" (last column: LEO-600; a co-existence study). If wrong: `P_sat`, every SNR, dB for dB. The radiated
  power is the density times the channel bandwidth in both bands (DEC-35 item 1); [863] clause 6c.2.2.1
  multiplies by the occupied 273 x 360 kHz = 98.28 MHz instead, which would give 0.08 dB less in the Ku band.
- B2: "Satellite Tx max Gain | 51 dBi | 30 dBi | 30 dBi"; Set-2: "45.5 dBi | 24 dBi | 24 dBi"; Ku band: "43 dBi |
  38.5 dBi", from an "Equivalent satellite antenna aperture" of "0.91 m". Not used: the code anchors the EIRP
  and uses the ideal array gain 10 log10(pi N). In S band that is 0.97 and 0.95 dB lower. In Ku band it is
  15.5 dB lower, so the array needs about 35 times the transmit power of the 3GPP satellite: it stands in for
  that satellite and is not that satellite (DEC-35 item 2).
- B3, B4: the set-to-array mapping and the element pattern are ours. [863] clause 6a.2.3.1 (in the 17/27
  GHz co-existence study): "Use of phased array antenna model needs further discussion." At a fixed EIRP,
  `P_sat` per element goes as 1/N^2.
  B7: 0.886 / (n d), uniform weights, broadside; it is the unit of the user spacing and target offset.
- B5: [821] Table 6.1.1.1-1, "NOTE 5: The EIRP density values are provided assuming the satellite HPA is
  operated with a back-off of [5] dB." Bracketed; under the Set-1 table only; input or output back-off not
  stated. The code uses it as output back-off for Set-2, Set-1 and the Ku band: ASSUMPTION (DEC-32, K6; DEC-35
  item 2; a similar note for Ku band in R4-2502315 is reported in DEC-35 and was not checked). x dB off: all
  SNRs move x dB. The sensitivity cases `s8_nadir_p2_k4_obo3` and `_obo7` use 3 and 7 dB: `P_sat` 1.957 and
  4.915 W, full-beam SNR 14.48 and 18.48 dB (S). At 3 dB the case contradicts itself by 0.13 dB: the leakage
  ratio asks a Gaussian signal for 3.13 dB of output back-off (S). Ku band has no such sensitivity case.

Arithmetic of B6 (R; code: `Payload.eirp_w`, `.reference_element_power_w`, `.p_sat_w`):
- Set-2, 8 x 8: 10^2.8 W/MHz x 20 MHz = 12 619.1 W (41.01 dBW); / (64^2 x pi) = 0.98066 W per element
  (62.76 W in total); x 10^0.5 = x 3.1623 = 3.1011 W (34.92 dBm).
- Set-1, 16 x 16: 10^3.4 W/MHz x 20 MHz = 50 237.7 W (47.01 dBW); / (256^2 x pi) = 0.24401 W per element
  (62.47 W in total); x 3.1623 = 0.77161 W (28.87 dBm).
- Ku band, 8 x 8: 10^0.7 W/MHz x 100 MHz = 501.19 W (27.00 dBW); / (64^2 x pi) = 0.038948 W per element
  (2.493 W in total); x 3.1623 = 0.12317 W (20.90 dBm).
- One coherent beam with every element saturated: EIRP 46.01, 52.01 and 32.00 dBW, 5 dB above the 3GPP values.

### 1.2 Terminals, margins, reference cases

| # | Parameter | Value | Code | Status | Origin |
|---|---|---|---|---|---|
| C1 | S band, handheld: gain, noise figure, antenna temp. | 0 dBi, 7 dB, 290 K | `sc:HANDHELD` | REPORT | C, Q |
| C2 | S band, system temperature (T0 = 290 K) | 1453.4 K | `sc:Terminal.t_sys_k` | DERIVED (C1) | R, S |
| C3 | S band, fixed terminal | 10 dBi, 7 dB, 290 K | `sc:FIXED` | ASSUMPTION | C |
| C4 | Margins: `*_mid` cases; all others, Ku band included | 5.27 dB; 0 dB | `sc:HANDHELD_MARGINS` | part REPORT; 0 dB: ASSUMPTION | C, Q |
| C5 | Elevation of the cell centre | 50 deg (`*_mid`); 85 deg (all others) | `sc:REFERENCE` | ASSUMPTION | C, S |
| C6 | Users | K = 4 (S-band variants 2, 7), 1.5 beamwidths apart | `sc:build`, `ex` | ASSUMPTION | C, S |
| C7 | Sensing | 1 direction at (0.75, -0.9) beamwidths; 2 streams | `sc:build` | ASSUMPTION | C, S |
| C8 | Ku band, 60 cm dish: gain, noise figure | 34.3 dBi, 2.5 dB | `sc:VSAT` | REPORT | C, Q |
| C9 | Ku band, antenna temperature | 150 K | `sc:VSAT` | ASSUMPTION | C, Q |
| C10 | Ku band, system temperature | 375.7 K | `sc:Terminal.t_sys_k` | DERIVED (C8, C9) | R, S |

- C1: [821] Table 6.1.1.1-3, column "Handheld": "Rx Antenna gain | 39.7 dBi | 0 dBi per element",
  "Antenna temperature | 150 K | 290 K", "Noise figure | 1.2 dB | 7 dB". 3GPP antenna: "(1, 1, 2) with
  omni-directional antenna element"; the code has one element of 0 dBi.
- C2: T_a + T0 (10^0.7 - 1) = 290 + 290 x 4.0119 = 1453.4 K; G/T = -31.62 dB/K (R), "-31.6" in [821] Table
  6.1.3.3-1. Formula: [821] equation (6.1.3.1-3), an image; read level via L5. With 290 K every SNR would be
  7.0 dB higher (R).
- C4: 3.0 + 2.2 + 0.07 dB. [821] Table 6.1.3.2-1: "Shadowing margin | 0 dB for VSAT as terminal and 3 dB
  for others", "Ionospheric loss: = 2.2 dB (note 1)", "Atmospheric loss | Equation (6.6-8) in [2]". The
  code comment gives 0.07 dB (atmosphere) and cites Table 6.1.3.3-1; that table prints "0.1" (rows SC9,
  SC24). No source line for 0.07 was found. The 3GPP budget is for 30 deg; the margins are used at 50 deg.
  Both main cases are without margins, so no loss for rain or atmosphere is in the Ku-band case.
- C3, C5–C7: ours; C3 is not a 3GPP terminal. The 3GPP budget is for "Target elevation angle | 30 (LEO)". C6 and
  C7 hold for the fronts, the limit sweep and the robustness checks. E1 has one or two users, with a separation
  swept from 0.1 to 2.0 beamwidths; E3 has two users 1.8 beamwidths apart and a sensing direction 2.7 beamwidths
  off the centre (`ex:run_b1`, `ex:run_pattern`).
- C8: [863] Table 6c.2.2.2-1, column "VSAT Parabolic", "60 cm diameter aperture with Rx antenna gain 34.3 dBi for
  11GHz (DL)"; row 1.16, "Noise Figure | 6 dB | 6.0 dB | 2.5 dB" (last column: this dish).
- C9: the value [821] Table 6.1.1.1-3 gives for its Ka-band dish terminal, used here for a Ku-band one (DEC-35
  item 2). C10: 150 + 290 (10^0.25 - 1) = 375.7 K; G/T = 8.55 dB/K (R).

Reference cases (R: `scenarios.build(key, pa.Rapp(2.0))`, defaults; H = handheld, M = margins, F = fixed, V =
60 cm dish). SNRs are per symbol (A6). "Full beam" is `meta["full_beam_snr_db"]` = 10 log10(N^2 mean_k g_k);
`g_k` is per element, add 36.12 dB (N = 64) or 48.16 dB (N = 256) for N^2 g_k. "Target" is the elevation of
the sensing direction. `s16_mid` is in the code and in tests; the experiments do not use it.

| Key | Case | Centre [deg] | Full beam [dB] | g_k, four users [dB] | User elevation [deg] | Target [deg] |
|---|---|---|---|---|---|---|
| `s8_nadir` | S band, main: 8 x 8, H | 85 | 16.48 | -19.05, -19.46, -20.08, -20.08 | 85.0, 74.0, 65.5, 65.5 | 69.7 |
| `k8_vsat` | Ku band, main: 8 x 8, V | 85 | 20.72 | -14.81, -15.22, -15.84, -15.84 | as `s8_nadir` | 69.7 |
| `s8_mid` | 8 x 8, H + M | 50 | 8.23 | -27.26, -24.74, -32.02, -32.02 | 50.0, 73.8, 28.0, 28.0 | 31.5 |
| `s8_fixed` | 8 x 8, F | 85 | 26.48 | -9.05, -9.46, -10.08, -10.08 | as `s8_nadir` | 69.7 |
| `s16_mid` | 16 x 16, H + M | 50 | 14.70 | -33.30, -31.68, -34.85, -34.85 | 50.0, 62.5, 41.4, 41.4 | 42.1 |
| `s16_nadir` | 16 x 16, H | 85 | 22.93 | -25.09, -25.10, -25.38, -25.38 | 85.0, 84.6, 76.3, 76.3 | 77.9 |

### 1.3 Amplifier, emission rules, waveform

| # | Parameter | S band | Ku band | Code | Status | Origin |
|---|---|---|---|---|---|---|
| P1 | Rapp smoothness | 2 (main); 3; soft limiter; 1 and a GaN curve as sensitivity | 2 (main); 3; 1 and a GaN curve as sensitivity | `pa:Rapp.p`, `ex:front_specs` | ASSUMPTION | C, S |
| P2 | Leakage-ratio limit | 24 dB | 16 dB | `sc:ACLR_MIN_BELOW_10GHZ_DB`, `sc:ACLR_MIN_KU_DB` | STANDARD | C, Q, S |
| P3 | Roll-off; samples/symbol; span | 0.25; 8; 12 symbols a side | the same | `sc:Payload.rolloff`, `wf:evaluate_block` | ASSUMPTION | C |
| P4 | Overdrive cap | 10 dB | 10 dB | `st:drive_limits`, `wf:compliant_drive` | ASSUMPTION | C |
| P5 | Peak efficiency eta_max | no value in the code | the same | — | not set | C |
| P6 | Out-of-band emission mask, class term | 3 dB (LEO) | 3 dB (LEO) | `wf:MASK_DELTA_LEO_DB`, `wf:mask_margin_db` | STANDARD; way of measuring: ASSUMPTION | C, Q, S |
| P7 | Error-vector-magnitude limit | 17.5 % (QPSK); 12.5 % (16QAM) as sensitivity | the same | `wf:EVM_QPSK`, `wf:EVM_16QAM`, `ex:EVM_RULE` | STANDARD; choice of modulation: DEC-36 | C, Q, S |

- P1: p, the name in the code and in [R1], is the smoothness s of `docs/c3/FORMULATION.md` and of the reports.
  p = 2 has no source (an example model, DEC-32, K5). p = 3: [R1] Proposal 2, "Smoothness factor p | 3", a
  terrestrial base station below 6 GHz, "assuming 46 dBm total output power and 57.6 dBm saturation power (this
  model considers DPD and CFR)". No satellite value was found (L5 3.9). If wrong: drive limits; gaps between
  designs D2, D3, D4. Two checks of this assumption exist, both without a change of the main case:
  - *Permitted output power* (DEC-58, `results/c3/PA_SENSITIVITY.md`). A published curve of a GaN amplifier at 8 GHz, with its
    phase shift, gives the constant envelope 2.14 to 2.22 dB more permitted power than the Gaussian signal in S band, against 1.84 dB with p = 2.
    With the 30 dB leakage limit alone it is 3.11 against 2.70 dB. Ku could not be tested with that curve. No single p fits it.
  - *Gain of D3* (DEC-59, `results/c3/CURVE_DESIGNS.md`). In Ku the median of D3 minus the best baseline over five layouts is 1.50/1.32/1.14 dB
    with p = 2, 2.27/2.04/1.79 dB with p = 1 and 2.09/1.87/1.62 dB with the GaN curve; above the measured range that curve is assumed.
- P2, S band: [108] Table 6.6.3.2-2, "SAN ACLR limit for LEO class": channel bandwidths "3, 5, 10, 15, 20" MHz,
  "BW_Channel | NR of same BW (NOTE 2) | Square (BW_Config) (NOTE 1) | 24"; the next row has 24 dB at "2 x
  BW_Channel" too. Clause 9.7.3.2 applies the table to SAN type 1-O below 10 GHz. The 20 MHz channel of the case
  is in the table.
- P2, Ku band: [108] Table 9.7.3.2a-2, "SAN type 1-O ACLR limit for SAN LEO class": "n248, n247 | 10, 15, 20, 25,
  35, 50, 70, 100 | BW_Channel | ... | 16"; one adjacent channel only.
- P2, both: clause 9.7.3.1: "The measured power is TRP." Clause 6.6.3.2 defines the ratio "with a square filter of
  bandwidth equal to the transmission bandwidth configuration". `wf:aclr_db` takes filters as wide as the occupied
  band, one channel bandwidth apart, and returns the worse side (DEC-35 item 1); the second S-band row, at twice
  the offset, is not measured. GEO class: 14 dB (Table 6.6.3.2-1), 16 dB (Table 9.7.3.2a-1).
- P3: the roll-off sets the envelope peaks, hence both drive limits, and the symbol rate (A6).
- P4: the end of the search for the permitted drive, and the drive itself in the cases without emission rule
  (`*_free`). With the rules of the main cases no test signal reaches it.
- P5: DC results are in "DC load" (1 = every element saturated); L5 proposes eta_max = 0.55 (assumption), found no
  S-band amplifier curve.
- P6: [108] Table 6.6.4.2-1; clause 9.7.4.2 applies its limits over the air to SAN type 1-O. Up to two channel
  bandwidths from the channel edge the density lies at least `3 + 40 log10(2 F / BW + 1)` dB below that of the
  rated power spread over the channel. Ours (DEC-34): the rated power is the actual mean output power; the density
  is averaged over 2 % of the channel in place of 4 kHz; the spurious-emission floor is left out.
- P7: [108] Table 6.5.2.2-1: "QPSK 17.5 %", "16QAM 12.5 %", "64QAM (NOTE) 8 %"; clauses 9.6.2.2 (below 10 GHz)
  and 9.6.2.2a (above) apply it over the air. A design D2, D2c, D3 or D4 that exceeds it at a user after pulse
  shaping is not admissible; the rule does not cap the drive of an element, and the bounds do not know it
  (DEC-36, DEC-37). It is a model of the requirement, not a conformance value: the standard measures CP-OFDM
  after its own equaliser (DEC-36). The user symbols of all stored fronts are Gaussian, not QPSK; the
  two main cases were also checked with QPSK symbols, with D3 and D4 compared at 11 targets in S band and 10 in Ku
  band (DEC-48, DEC-53, `results/c3/alphabet/ALPHABET.md`). The 16QAM sensitivity (`--evm-rule 16qam`) was run for `s8_nadir_p2_k4` and
  `k8_vsat_p2_k4` only and is stored in `results/c3/data_evm16qam/`: D2, D3, D4 with their DC-capped variants and
  the bounds, no D2c (DEC-45). Its drive limits, SINDR targets, DC caps and seed are those of the main run (S).

Drive limits (S: `limits` of the front files; `study.drive_limits` with the leakage ratio and the mask gives the
same, R). Drives in dB relative to the saturation input power; OBO = output back-off at that drive, for the
constant-envelope (CE) signal at symbol rate; `p_out_max` (relative to `P_sat`) = limit of bound D1c, here always
the CE output power. "Stops": the rule without margin. EVM: error-vector magnitude of the test signal, for
information. One element, one sequence of 65 536 symbols, seed 0 (`wf:compliant_drive`).

| Amplifier | Rules | Gauss. drive | OBO | Stops | EVM | CE drive | CE OBO | Stops | EVM | `p_out_max` |
|---|---|---|---|---|---|---|---|---|---|---|
| Rapp, p = 2 | S band: 24 dB, mask | -0.91 dB | 3.13 dB | leakage | 16.6 % | +1.47 dB | 0.89 dB | leakage | 6.8 % | 0.814 |
| Rapp, p = 3 | S band | -1.04 dB | 2.84 dB | leakage | 16.6 % | +1.25 dB | 0.51 dB | leakage | 7.1 % | 0.890 |
| Soft limiter | S band | -1.47 dB | 2.69 dB | leakage | 16.1 % | +0.71 dB | 0.00 dB | leakage | 7.8 % | 1.000 |
| Rapp, p = 2 | Ku band: 16 dB, mask | +9.81 dB | 0.40 dB | leakage | 35.0 % | +9.55 dB | 0.03 dB | mask | 11.2 % | 0.994 |
| Rapp, p = 3 | Ku band | +8.82 dB | 0.37 dB | leakage | 35.1 % | +8.31 dB | 0.00 dB | mask | 11.3 % | 0.999 |
| Rapp, p = 2 | none (`*_free`) | +10 dB | 0.39 dB | drive cap | 35.1 % | +10 dB | 0.02 dB | drive cap | 11.3 % | 0.995 |

In S band the mask has 11.0 dB (Gaussian) and 7.4 dB (CE) of margin at these drives, p = 2; in Ku band the
Gaussian signal has 2.6 dB (S). The Gaussian test signal exceeds 17.5 % in Ku band: there the error-vector-
magnitude rule, which D2 and D3 must meet themselves, can ask for less drive than the cap.

### 1.4 Experiment grids (all ASSUMPTION, origin C)

| # | Parameter | Value | Code |
|---|---|---|---|
| G1 | DC caps (DC load); seed | 0.60, 0.45; 20261222 | `ex:DC_CAPS`, `ex:SEED` |
| G2 | Design D4 blocks; shaped check | 3 x 256; 2048 symbols (`s16_nadir`: 3 x 192; 768) | `st:point`, `ex` |
| G3 | E5: block lengths; pooled blocks | 64, 128, 256, 512, 1024; 1, 2, 4, 8 | `ex:_work_robustness` |
| G4 | Front targets, S band [dB] | top - {22, 17, 13, 10, 7.5, 5.5, 4, 3, 2, 1.2, 0.6, 0.2} | `ex:OFFSETS_DB` |
| G5 | Short grids, S band [dB] | top - {17, 10, 5.5, 3, 1.2, 0.2}; `s16_nadir`: {13, 5.5, 2} | `ex:front_specs` |
| G6 | Fixed targets | E1: 0, 5, 10 dB; E2b and E5: -3, 3 dB; E3: 4, 8 dB | `ex:run_*` |
| G7 | Leakage limits swept in E2b (S band; the mask and the error-vector-magnitude rule stay; "none", as in the `*_free` cases, is no rule at all, P7 included) | none, 16, 18, 21, 24, 27, 30, 35 dB | `ex:ACLR_SWEEP_DB` |
| G8 | Front targets, Ku band [dB] | D1c - {24, 19, 15, 12, 10, 8.5, 7, 6, 5, 4.2, 3.5, 3}; Rapp 3: every second one from 19 | `ex:KU_OFFSETS_DB` |
| G9 | Calibration on the pulse-shaped signal: block of D2, D3; SINDR window; tolerance | 16 384 symbols (`s16_nadir`: 6144); 0.1 dB; 0.2 % | `st:EVM_BLOCK`, `st:SINDR_WINDOW_DB`, `st:SINDR_SLACK` |
| G10 | Output amplitudes tried for D4, relative to the cap; the admissible design with the largest illumination is reported (DEC-41) | 1.0, then 0.9, then 0.8 until one has an admissible design; if that is below 1.0, two halvings towards the next larger one (step 0.025) | `st:AMPLITUDE_FACTORS`, `st:AMPLITUDE_HALVINGS` |
| G11 | Search of D2c: design margin; clipping level relative to the root-mean-square amplitude [dB]; block | 0, 1, 2, 3, 4, 5, 6, 8, 10, 12, refined; none, -12, -9, -6, -3, -1.5, 0, 1, 2, 3, 4, 6; 2 x 1024 symbols | `st:linear_cfr`, defaults `margins_db`, `clip_grid_db`, `n_symbols` |
| G12 | Designs per calibration; at each halved amplitude of D4 | 10 (D4: per amplitude); 4 | `st:CAL_DESIGNS`, `st:HALVING_DESIGNS` |
| G13 | Smallest difference by which two designs are told apart in the detection report; largest accepted cost of an emission shortfall | 0.5 dB | `src/satisac/post/emission.py`, `TIE_DB` |

"top" is the best max-min SINDR of designs D2, D3, D4 in the case (`study.max_min`, without the error-vector-
magnitude rule): 7.21 dB for `s8_nadir_p2_k4`. "D1c" is that of the bound D1c: 14.44 dB for `k8_vsat_p2_k4` (S,
`max_min_db`). Neither value depends on the error-vector-magnitude limit. G1: one seed per case; what is known of
the scatter over seeds and blocks, and its limits, is in `docs/c3/FORMULATION.md`, Section 4 (DEC-45). G10: lower
amplitudes are not tried where 1.0 has an admissible design. G11: D2 uses margins of 14.3 dB (`s8_nadir_p2_k4`)
and 15.1 dB (`s8_nadir_p2_k4_obo3`) at the lowest target, beyond the range of D2c (S, `design_margin_db`); the
fronts of D2c therefore also take D2 designs (DEC-44). DC caps: `s8_nadir_p2_k4`, `s8_fixed_p2_k4` and
`k8_vsat_p2_k4` only. Short grid: Rapp 3, soft limiter, K = 2, K = 7. The parameters of the detection model
(receivers, antenna gains, cross sections, integration times) and their status are in
`docs/c3/DETECTION_MODEL.md`, Section 10.

## 2. The 3GPP downlink budget reproduced with the code

`tests/test_satisac_scenarios.py::test_3gpp_beam_centre_cnr_is_reproduced` computes the beam-centre CNR
of the handheld at 30 deg elevation with `link.slant_range`, `link.path_gain`, `link.noise_power` and the
EIRP of each S-band set, and asserts 6.6 dB (Set-1) and 0.6 dB (Set-2) within 0.06 dB. [821] Table 6.1.3.3-1:
"SC9 | DL | 2.0 | 78.8 | -31.6 | 30.0 | 159.1 | 0.1 | 3.0 | 2.2 | 0.0 | 0.0 | 6.6"; SC24: "72.8", "0.6". The noise
is taken over the channel bandwidth here, as in the report, whose EIRP of 78.8 dBm belongs to its own
bandwidth; EIRP and noise both scale with it, so the ratio is the same at 20 MHz. (R):

    Set-1:  47.01 dBW - 159.10 dB (1075.09 km) - 5.27 dB - (-123.96 dBW: k T B, 1453.4 K, 20 MHz) = 6.61 dB
    Set-2:  41.01 dBW - 159.10 dB              - 5.27 dB - (-123.96 dBW)                          = 0.61 dB

- With 5.3 dB of margins (atmosphere 0.1 dB as printed in the table): 6.58 and 0.58 dB (R). Shown:
  geometry, path loss, noise temperature, EIRP conversion agree with the 3GPP single-beam handheld budget.
- Not shown: the array mapping, the back-off, `P_sat`. Nothing on interference: [821] Table 6.1.1.2-1
  lists a "DL Geometry SIR" of "-3.0 | -1.1 | 1.1" dB for SC9 (columns "@5% | @50% | @95%").
- A second test checks the chain to the scenario gain. Centre of `s16_mid` (R): 6.61 + 5.00 (back-off)
  + 3.00 (760.8 km instead of 1075.1 km) - 0.92 (cos of the 35.98 deg nadir angle) + 1.17 (channel bandwidth over
  symbol rate) = 14.87 dB = N^2 g_1.
- Ku band: no 3GPP link budget for this case was found to compare with. The test
  `test_ku_band_case_against_a_hand_link_budget` compares the code with a hand budget for one user at the cell
  centre (602.1 km): 27.0 dBW + 5.0 dB + 34.3 dBi, path loss at 11 GHz, noise over the symbol rate (375.7 K,
  -123.90 dBW), element scan loss 0.01 dB: 21.31 dB, within 0.02 dB.

## 3. Echo budget (S band; reported; no design uses it)

`link.echo_element_snr` is `P_sat G_e^2 lambda^2 sigma T_int / ((4 pi)^3 d^4 k T_sys L)`, the radar equation
per unit illumination and receive element; by its docstring, coherent reception on `n` elements gives
`n (a^H R a)` times it. This is a monostatic budget. The detection results of the study use a bistatic receiver on
the ground instead (`docs/c3/DETECTION_MODEL.md`). Below (R): illumination N^2 (one coherent beam, every element
saturated); "el." = per element = N^2 x value; "arr." = after array gain = N^3 x value; SNR in dB. Assumptions,
ours:

- Point target at nadir, range 600 km, free space, element gain pi both ways, no losses (`L` = 1),
  coherent integration over the whole time, no clutter, migration or transmit leakage. Cross sections
  (RCS) and integration times are the proposal of L5 section 3.9, unsourced.
- Noise temperature 776 K = 30 dBi - 1.1 dB/K (R), from the S-band uplink rows of [821] Table 6.1.1.1-1,
  "G/T | 19 dB K -1 | 1.1 dB K -1 | 1.1 dB K -1", "Satellite Rx max Gain | 51 dBi | 30 dBi | 30 dBi" (Set-2:
  -4.9 dB/K and 24 dBi, the same temperature). That is a receiver in the uplink band.
- An FDD payload has no receiver in the downlink band ([108] Table 5.2-1: "n256 | 1980 MHz – 2010 MHz |
  2170 MHz – 2200 MHz | FDD"), so the budget describes a receiver such a payload does not have.
- Two-way loss `lambda^2 sigma / ((4 pi)^3 d^4)` between isotropic antennas (R): 280.59 dB for 1 m^2, so
  270.59, 250.59 and 230.59 dB for 10, 30 and 50 dBsm. One-way free-space loss at 600 km: 154.03 dB.

| RCS | 8x8 el. 10 ms | el. 1 s | arr. 10 ms | arr. 1 s | 16x16 el. 10 ms | el. 1 s | arr. 10 ms | arr. 1 s |
|---|---|---|---|---|---|---|---|---|
| 10 dBsm | -39.9 | -19.9 | -21.8 | -1.8 | -33.9 | -13.9 | -9.8 | 10.2 |
| 30 dBsm | -19.9 | 0.1 | -1.8 | 18.2 | -13.9 | 6.1 | 10.2 | 30.2 |
| 50 dBsm | 0.1 | 20.1 | 18.2 | 38.2 | 6.1 | 26.1 | 30.2 | 50.2 |

Upper values: a design radiates at most `p_out_max` of this illumination (-0.89 dB, Rapp 2, S-band rules)
and shares it with the users. Cross-check (R): the 3GPP Set-1 EIRP at 20 MHz (47.01 dBW) and G/T (1.1 dB/K) give
26.12 dBHz for 30 dBsm at 600 km; the 16x16 array values are +5.00 - 0.95 dB off.

## 4. What the standards do not give, and what must not be quoted

Not given (per L5 sections 3.9, 7 and 10.2, for the clauses that were read or searched):
- **Array geometry**: no element count, spacing, element pattern or per-element power; [108] clause 4.3.1
  has "an implementation specific number of transmitter units". Pattern: circular aperture ([811], via L5).
- **Satellite amplifier model**: [821] clause 6.1.2, "HPA non-linearity modelling is not considered as
  part of the baseline for link level simulations." The Rapp values found are terrestrial (P1).
- **Sensing use case**: none in L5, which lists no search for one. Cross sections and times of section 3 and the
  sensing direction: ours. The detection model uses other cross sections, two of them attributed to TR 38.901,
  which was not read for this file (`docs/c3/DETECTION_MODEL.md`, Section 10). Also not given: amplifier
  efficiency, the number of beams sharing the array, the antenna temperature of the Ku-band dish (C9).

Must not be quoted as sourced:
- ITU Radio Regulations Article 21 power-flux-density limits: L5 found no value in a reachable source.
- The flux densities of L5 section 3.6 (-80, -108, -120 dB(W/m^2/MHz)): statements of the preprint
  arXiv:2610.14336 v1 (read level A, parts) about an operator filing and regulator documents that nobody
  here has seen; "as quoted by" only.
- "5 dB" as an agreed value or as an output back-off; p = 2 as a property of any amplifier; p = 3 as a satellite
  value; element counts of operating payloads; the 8 x 8 array as the 3GPP Ku-band satellite; 150 K as a
  Ku-band value; an error-vector magnitude of this study as a conformance value.

## 5. Checklist for the candidate (verify by hand first)

| # | Document, place | Compare |
|---|---|---|
| 1 | [821] Tables 6.1.1.1-1 and -2, LEO-600, S-band | 34, 28 dBW/MHz; 30, 24 dBi; NOTE 5 "[5] dB" (Set-1) |
| 2 | [821] Table 6.1.1.1-3, Handheld; equation (6.1.3.1-3) | 0 dBi, 290 K, 7 dB; recompute 1453.4 K |
| 3 | [821] Table 6.1.3.2-1 | 30 deg, 3 dB shadowing, 2.2 dB scintillation; atmosphere: a reference only |
| 4 | [821] Table 6.1.3.3-1, SC9, SC24 | 78.8 / 72.8 dBm; 159.1 dB; atmosphere 0.1 (code 0.07); 6.6 / 0.6 dB |
| 5 | [811] equations (6.6-2), (6.6-3) (images) | 1075.1 km and 159.10 dB at 600 km, 30 deg |
| 6 | [108] Table 6.6.3.2-2 and clause 9.7.3.2 | 24 dB, LEO class, 20 MHz in the bandwidth column |
| 7 | [108] Tables 5.3.2-1 and 5.2-1 | 106 and 273 resource blocks; n256, n248, n247 downlink, FDD |
| 8 | [108] clause 6.6.3.2, first sentence | filter definition against `waveform.aclr_db` |
| 9 | [R1] Proposal 2 and its table | p = 3; 46 dBm and 57.6 dBm; "DPD and CFR" |
| 10 | Section 1.1 arithmetic; drive-limit table | 3.101 W, 0.772 W, 0.123 W by hand; rerun `study.drive_limits` |
| 11 | [108] Table 9.7.3.2a-2 | 16 dB, LEO class, n248 and n247, 100 MHz in the bandwidth column |
| 12 | [108] Table 6.6.4.2-1 with NOTE 4; clause 9.7.4.2 | mask formula against `waveform.mask_margin_db`; 3 dB for LEO |
| 13 | [108] Table 6.5.2.2-1; clauses 9.6.2.2, 9.6.2.2a | 17.5 %, 12.5 %; both frequency ranges |
| 14 | [863] Tables 6c.2.2.1-2 and 6c.2.2.2-1 | 600 km, 11 GHz, 7 dBW/MHz, 38.5 dBi; 60 cm, 34.3 dBi, 2.5 dB |

## 6. Verification

Version 1.1 (24 Dec 2026), checked while it was written and then once more independently. The second check
recomputed with its own script the powers and EIRPs of B6, the cases of B5 with 3 and 7 dB, C2, C10, the
reference cases, the budgets of section 2 and the numbers of section 3, and compared the drive limits with the
stored files and the grids of section 1.4 with the code. It did not compare again most quoted lines of [821] nor
those of [811], [863] clause 6a.2.3.1 and [R1]. G11 to G13 and the 16QAM entry were added after it. First check:
- Recomputed with the package: sections 1.1 to 1.3 (B2, B4, B6, B7, C2, C10, all 6 rows of the reference cases,
  all 6 rows of the drive limits), section 2 and section 3 (776 K, 280.59 dB, 154.03 dB, 26.12 dBHz, all 24
  entries of the echo table). `P_sat`, full-beam SNR, user gains, noise temperatures, emission rules and drive
  limits agree with the stored front files.
- Seen in the converted text of [108] V19.3.0: Tables 5.2-1, 5.3.2-1, 6.5.2.2-1, 6.6.3.2-1, 6.6.3.2-2, 6.6.4.2-1,
  9.7.3.2a-1, 9.7.3.2a-2; clauses 4.3.1, 6.6.3.2, 9.6.2.2, 9.6.2.2a, 9.7.3.1, 9.7.3.2, 9.7.4.2. In that of [863]
  V20.0.0: Tables 6c.2.2.1-2, 6c.2.2.1-3 and 6c.2.2.2-1.
- Not seen: Table 5.3.5-1 of V19.3.0 (channel bandwidths per band), which the conversion dropped. For n256,
  [108 V20] lists 3 to 20 MHz there.

Version 1.0 (22 Dec 2026) had an adversarial check against the code, L5 and the converted 3GPP texts, with new
scripts: 37 statements or groups of numbers, 29 found as written, 8 corrected. It covered the earlier scenario;
its numbers in watts, signal-to-noise ratios and drive limits are replaced above. What still rests on it: the quoted
lines of [821], [811], [863] clause 6a.2.3.1 and [R1]; that NOTE 5 is under the Set-1 table only; the column
order of [821] Tables 6.1.1.1-1 to -3. A search for "sensing" in the four 3GPP
texts used then gave no hit.

Not checked, or not possible to check:
- Equations that are images: [821] (6.1.3.1-3); [811] (6.6-2), (6.6-3), (6.6-8). Only results were compared.
- Where the 0.07 dB comes from. It is not in the texts searched ("0.07" has no hit in [821]).
- "top" and "D1c" of section 1.4 and every absolute SINDR target: long solves, read from the stored files.
- Negative statements of L5 beyond the searches named above (no Article 21 value, no satellite Rapp
  value, no S-band efficiency curve, no element count of an operating payload) were taken from L5.
- Whether the bracketed back-off note of [821] has a counterpart for Ku band (R4-2502315, see B5).
