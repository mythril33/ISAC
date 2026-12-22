# C3 — Parameters: values, sources, status (v1.0)

Status: 22 Dec 2026; companion to `docs/c3/FORMULATION.md` v1.0, section 7. Sources: the code, the note
`docs/c3/literature/L5_parameters_and_standards.md` (L5), the 3GPP texts L5 downloaded. The candidate has
read none of them: SOURCED means an agent read the line. Novelty statements built on this are provisional.

- Origin: **C** read in the code; **Q** quoted source line (seen by this agent in the converted text, or
  "via L5"); **R** computed for this file by `params.py`, `limits.py`, `echo.py`, `misc.py`, which call the
  functions named next to the numbers and are kept outside the repository (section 3, last paragraph).
- Status: SOURCED; DERIVED (computed from the rows named; sourced only if all of them are); ASSUMPTION
  (ours).
- Code: `sc` = `src/satisac/scenarios.py`, `li` = `link.py`, `ar` = `array.py`, `pa` = `pa.py`,
  `wf` = `waveform.py`, `st` = `study.py`, `ex` = `scripts/c3_experiments.py`.
- Sources, 3GPP, read level A as in L5 (listed clauses read in full by an agent, the rest not): [821] TR
  38.821 V16.2.0; [811] TR 38.811 V15.4.0; [108] TS 38.108 V20.0.0; [863] TR 38.863 V20.0.0; [R1] R1-167297.
  The lines quoted from [811] clause 6.3, [108] clause 5.3.5 and [863] clause 6a.2.3.1 were found by text
  search; these clauses are not on L5's list of clauses read in full.

## 1. Parameters as used in the code

### 1.1 Orbit, band, 3GPP sets, array (two values: Set-2 on 8 x 8; Set-1 on 16 x 16)

| # | Parameter | Value | Code | Status | Origin |
|---|---|---|---|---|---|
| A1 | Altitude; Earth radius | 600 km; 6371 km | `sc:Payload.altitude_m`, `li:R_EARTH` | SOURCED | C, Q |
| A2 | Carrier; bandwidth | 2.0 GHz; 30 MHz | `sc:Payload.carrier_hz`, `.bandwidth_hz` | SOURCED | C, Q |
| A3 | Minimum elevation of any direction | 10 deg | `sc:build` | SOURCED | C, Q |
| B1 | EIRP density | 28; 34 dBW/MHz | `sc:S8`, `sc:S16` | SOURCED | C, Q |
| B2 | 3GPP transmit gain | 24; 30 dBi | docstring of `sc` only | SOURCED | Q |
| B3 | Array, half-wavelength spacing | 8 x 8; 16 x 16 | `sc:S8`, `sc:S16`, `ar:UPA` | ASSUMPTION | C |
| B4 | Element gain; array gain | pi cos(theta); 23.03; 29.05 dBi | `ar:element_gain` | ASSUMPTION | C, R |
| B5 | Reference back-off | 5 dB | `sc:Payload.reference_obo_db` | see note | C, Q |
| B6 | Saturation power per element | 4.652; 1.157 W | `sc:Payload.p_sat_w` | DERIVED (B1, B3–B5) | R |
| B7 | Half-power beamwidth, direction cosine | 0.2215; 0.11075 | `ar:UPA.beamwidth_u` | DERIVED (B3) | R |

- A1: [821] Table 6.1.1.1-1, "Satellite altitude | 35786 km | 1200 km | 600 km"; [811] clause 6.3, "The
  Earth is approximated as a true sphere with radius of 6371 km". A3: [821] Table 4.2-2, "10° for service
  link"; it only rejects layouts. A2: [821] "S-band (i.e. 2 GHz)"; Table 6.1.1.1-5, "S-band: DL 30 MHz and
  UL 30 MHz". [108] Table 5.2-1: n256 downlink "2170 MHz – 2200 MHz", +0.77 dB path loss at 2185 MHz (R).
  The SNRs do not depend on the bandwidth (EIRP and noise both scale with it); `P_sat` in watts does.
- B1: [821] Table 6.1.1.1-1, "Satellite EIRP density | 59 dBW/MHz | 40 dBW/MHz | 34 dBW/MHz"; Table
  6.1.1.1-2, "Satellite EIRP density | 53.5 dBW/MHz | 34 dBW/MHz | 28 dBW/MHz" (last column: LEO-600);
  "NOTE 3: All these satellite parameters are applied per beam." If wrong: `P_sat`, every SNR, dB for dB.
- B2: "Satellite Tx max Gain | 51 dBi | 30 dBi | 30 dBi"; Set-2: "45.5 dBi | 24 dBi | 24 dBi". Not used:
  the code anchors the EIRP and uses the ideal array gain 10 log10(pi N), 0.97 and 0.95 dB lower (R).
- B3, B4: the set-to-array mapping and the element pattern are ours. [863] clause 6a.2.3.1 (in the 17/27
  GHz co-existence study): "Use of phased array antenna model needs further discussion." At a fixed EIRP,
  `P_sat` per element goes as 1/N^2.
  B7: 0.886 / (n d), uniform weights, broadside; it is the unit of the user spacing and target offset.
- B5: [821] Table 6.1.1.1-1, "NOTE 5: The EIRP density values are provided assuming the satellite HPA is
  operated with a back-off of [5] dB." Bracketed; under the Set-1 table only; input or output back-off not
  stated. The code uses it as output back-off for both arrays: ASSUMPTION. x dB off: all SNRs move x dB.

Arithmetic of B6 (R; code: `Payload.eirp_w`, `.reference_element_power_w`, `.p_sat_w`; also by hand):
- Set-2, 8 x 8: 10^2.8 W/MHz x 30 MHz = 18 928.7 W (42.77 dBW); / (64^2 x pi) = 1.4710 W per element
  (94.14 W in total); x 10^0.5 = x 3.1623 = 4.6517 W (36.68 dBm).
- Set-1, 16 x 16: 10^3.4 W/MHz x 30 MHz = 75 356.6 W (48.77 dBW); / (256^2 x pi) = 0.36601 W per element
  (93.70 W in total); x 3.1623 = 1.15742 W (30.63 dBm).
- One coherent beam with every element saturated: EIRP 47.77 and 53.77 dBW, 5 dB above the 3GPP values.

### 1.2 Terminals, margins, reference cases

| # | Parameter | Value | Code | Status | Origin |
|---|---|---|---|---|---|
| C1 | Handheld: gain, noise figure, antenna temp. | 0 dBi, 7 dB, 290 K | `sc:HANDHELD` | SOURCED | C, Q |
| C2 | System temperature (T0 = 290 K) | 1453.4 K | `sc:Terminal.t_sys_k` | DERIVED (C1) | R |
| C3 | Fixed terminal | 10 dBi, 7 dB, 290 K | `sc:FIXED` | ASSUMPTION | C |
| C4 | Margins: `*_mid` cases; other cases | 5.27 dB; 0 dB | `sc:HANDHELD_MARGINS` | part SOURCED | C, Q |
| C5 | Elevation of the cell centre | 50 deg (`*_mid`); 85 deg | `sc:REFERENCE` | ASSUMPTION | C |
| C6 | Users | K = 4 (variants 2, 7), 1.5 beamwidths apart | `sc:build`, `ex` | ASSUMPTION | C |
| C7 | Sensing | 1 direction at (0.75, -0.9) beamwidths; 2 streams | `sc:build` | ASSUMPTION | C |

- C1: [821] Table 6.1.1.1-3, column "Handheld": "Rx Antenna gain | 39.7 dBi | 0 dBi per element",
  "Antenna temperature | 150 K | 290 K", "Noise figure | 1.2 dB | 7 dB". 3GPP antenna: "(1, 1, 2) with
  omni-directional antenna element"; the code has one element of 0 dBi.
- C2: T_a + T0 (10^0.7 - 1) = 290 + 290 x 4.0119 = 1453.4 K; G/T = -31.62 dB/K (R), "-31.6" in [821] Table
  6.1.3.3-1. Formula: [821] equation (6.1.3.1-3), an image; L5 agents read it, this one did not. With
  290 K every SNR would be 7.0 dB higher (R).
- C4: 3.0 + 2.2 + 0.07 dB. [821] Table 6.1.3.2-1: "Shadowing margin | 0 dB for VSAT as terminal and 3 dB
  for others", "Ionospheric loss: = 2.2 dB (note 1)", "Atmospheric loss | Equation (6.6-8) in [2]". The
  code comment gives 0.07 dB (atmosphere) and cites Table 6.1.3.3-1; that table prints "0.1" (rows SC9,
  SC24). No source line for 0.07 was found. The 3GPP budget is for 30 deg; the margins are used at 50 deg.
- C3, C5–C7: ours; C3 is not a 3GPP terminal. The 3GPP budget is for "Target elevation angle | 30 (LEO)".

Reference cases (R: `scenarios.build(key, pa.Rapp(2.0))`, defaults; H = handheld, M = margins, F = fixed).
"Full beam" is `meta["full_beam_snr_db"]` = 10 log10(N^2 mean_k g_k); `g_k` is per element, add 36.12 dB
(N = 64) or 48.16 dB (N = 256) for N^2 g_k. "Target" is the elevation of the sensing direction.
`s16_mid` is in the code and in one test; FORMULATION section 7 and the experiments do not use it.

| Key | Case | Centre [deg] | Full beam [dB] | g_k, four users [dB] | User elevation [deg] | Target [deg] |
|---|---|---|---|---|---|---|
| `s8_mid` | 8 x 8, H + M | 50 | 7.05 | -28.43, -25.92, -33.19, -33.19 | 50.0, 73.8, 28.0, 28.0 | 31.5 |
| `s8_nadir` | 8 x 8, H | 85 | 15.30 | -20.22, -20.64, -21.26, -21.26 | 85.0, 74.0, 65.5, 65.5 | 69.7 |
| `s8_fixed` | 8 x 8, F | 85 | 25.30 | -10.22, -10.64, -11.26, -11.26 | as `s8_nadir` | 69.7 |
| `s16_mid` | 16 x 16, H + M | 50 | 13.53 | -34.47, -32.85, -36.02, -36.02 | 50.0, 62.5, 41.4, 41.4 | 42.1 |
| `s16_nadir` | 16 x 16, H | 85 | 21.75 | -26.27, -26.27, -26.56, -26.56 | 85.0, 84.6, 76.3, 76.3 | 77.9 |

### 1.3 Amplifier, emission limit, waveform

| # | Parameter | Value | Code | Status | Origin |
|---|---|---|---|---|---|
| P1 | Rapp smoothness | 2 (main); 3; soft limiter | `pa:Rapp.p`, `ex:front_specs` | ASSUMPTION | C |
| P2 | Leakage-ratio limit | 24 dB | `st:ACLR_MIN_DB` | SOURCED to 20 MHz | C, Q |
| P3 | Roll-off; samples/symbol; span | 0.25; 8; 12 symbols a side | `wf:evaluate_block` | ASSUMPTION | C |
| P4 | Overdrive without emission limit | 10 dB | `st:drive_limits` | ASSUMPTION | C |
| P5 | Peak efficiency eta_max | no value in the code | — | not set | C |

- P1: p = 2 has no source. p = 3: [R1] Proposal 2, "Smoothness factor p | 3", a terrestrial base station
  below 6 GHz, "assuming 46 dBm total output power and 57.6 dBm saturation power (this model considers DPD
  and CFR)". No satellite value was found (L5 3.9). If wrong: drive limits; gaps between designs D2, D3, D4.
- P2: [108] Table 6.6.3.2-2, "SAN ACLR limit for LEO class": "| 3, 5, 10, 15, 20 | BW Channel | NR of same
  BW (NOTE 2) | Square (BW Config ) (NOTE 1) | 24 |"; the next row has 24 dB at "2 x BW Channel" too.
  Clause 9.7.3.2 applies the table to SAN type 1-O below 10 GHz; 9.7.3.1: "The measured power is TRP."
  (a) The table covers channel bandwidths of 3 to 20 MHz; the scenario uses 30 MHz. [108] Table 5.3.5-1
  lists 3 to 20 MHz for band n256 and notes: "Deployment of 30 MHz channel bandwidth for NTN SAN needs to
  be preceded by introduction of all applicable Tx RF, Rx RF, and demodulation requirements." So 24 dB at
  30 MHz is an extrapolation. (b) 3GPP defines the ratio "with a square filter of bandwidth equal to the
  transmission bandwidth configuration"; `wf:aclr_db` takes the occupied band (1.25 symbol rates) and its
  two equal-width neighbours, not the channel at twice the offset. (c) GEO class: 14 dB (Table 6.6.3.2-1).
- P3: the roll-off sets the envelope peaks, hence both drive limits. P5: DC results are in "DC load" (1 =
  every element saturated); L5 proposes eta_max = 0.55 (assumption), found no S-band amplifier curve.

Drive limits (R: `study.drive_limits(amp, 24.0)` and `(amp, None)`). Drives in dB relative to the
saturation input power; OBO = output back-off at that drive; `p_out_max` (relative to `P_sat`) = limit of
bound D1c, here always the constant-envelope (CE) output power. "None": no limit, both drives 10 dB, first
OBO Gaussian. Measured on one element, one sequence of 16 384 symbols, seed 0 (`wf:compliant_drive`).

| Amplifier | 24 dB: Gauss. drive | OBO | CE drive | CE OBO | `p_out_max` | None: OBO | CE OBO | `p_out_max` |
|---|---|---|---|---|---|---|---|---|
| Rapp, p = 2 | -1.52 dB | 3.45 dB | +0.96 dB | 1.08 dB | 0.780 | 0.39 dB | 0.02 dB | 0.995 |
| Rapp, p = 3 | -1.58 dB | 3.13 dB | +0.82 dB | 0.65 dB | 0.861 | 0.29 dB | 0.00 dB | 1.000 |
| Soft limiter | -1.92 dB | 2.95 dB | +0.39 dB | 0.00 dB | 1.000 | 0.22 dB | 0.00 dB | 1.000 |

### 1.4 Experiment grids (all ASSUMPTION, origin C)

| # | Parameter | Value | Code |
|---|---|---|---|
| G1 | DC caps (DC load); seed | 0.60, 0.45; 20261222 | `ex:DC_CAPS`, `ex:SEED` |
| G2 | Design D4 blocks; shaped check | 3 x 256; 2048 symbols (`s16_nadir`: 3 x 192; 768) | `st:point`, `ex` |
| G3 | E5: block lengths; pooled blocks | 64, 128, 256, 512, 1024; 1, 2, 4, 8 | `ex:_work_robustness` |
| G4 | Front targets [dB] | top - {22, 17, 13, 10, 7.5, 5.5, 4, 3, 2, 1.2, 0.6, 0.2} | `ex:OFFSETS_DB` |
| G5 | Short grids [dB] | top - {17, 10, 5.5, 3, 1.2, 0.2}; `s16_nadir`: {13, 5.5, 2} | `ex:front_specs` |
| G6 | Fixed targets | E1: 0, 5, 10 dB; E2b and E5: -3, 3 dB; E3: 4, 8 dB | `ex:run_*` |
| G7 | Leakage limits swept in E2b | none, 18, 21, 24, 27, 30, 35 dB | `ex:ACLR_SWEEP_DB` |

"top" is the best max-min SINDR of designs D2, D3, D4 in the case (`study.max_min`): a result, not recomputed
here. DC caps: `s8_nadir_p2_k4` and `s8_fixed_p2_k4` only. Short grid: Rapp 3, soft limiter, K = 2, K = 7.

## 2. The 3GPP downlink budget reproduced with the code

`tests/test_satisac_scenarios.py::test_3gpp_beam_centre_cnr_is_reproduced` computes the beam-centre CNR
of the handheld at 30 deg elevation with `link.slant_range`, `link.path_gain`, `link.noise_power` and the
EIRP of each set, and asserts 6.6 dB (Set-1) and 0.6 dB (Set-2) within 0.06 dB. [821] Table 6.1.3.3-1:
"SC9 | DL | 2.0 | 78.8 | -31.6 | 30.0 | 159.1 | 0.1 | 3.0 | 2.2 | 0.0 | 0.0 | 6.6"; SC24: "72.8", "0.6". (R):

    Set-1:  48.77 dBW - 159.10 dB (1075.09 km) - 5.27 dB - (-122.20 dBW: k T B, 1453.4 K, 30 MHz) = 6.61 dB
    Set-2:  42.77 dBW - 159.10 dB              - 5.27 dB - (-122.20 dBW)                          = 0.61 dB

- With 5.3 dB of margins (atmosphere 0.1 dB as printed in the table): 6.58 and 0.58 dB (R). Proved:
  geometry, path loss, noise temperature, EIRP conversion agree with the 3GPP single-beam handheld budget.
- Not proved: the array mapping, the back-off, `P_sat`. Nothing on interference: [821] Table 6.1.1.2-1
  lists a "DL Geometry SIR" of "-3.0 | -1.1 | 1.1" dB for SC9 (columns "@5% | @50% | @95%").
- A second test checks the chain to the scenario gain. Centre of `s16_mid` (R): 6.61 + 5.00 (back-off)
  + 3.00 (760.8 km instead of 1075.1 km) - 0.92 (cos of the 35.98 deg nadir angle) = 13.69 dB = N^2 g_1.

## 3. Echo budget (reported; no design uses it)

`link.echo_element_snr` is `P_sat G_e^2 lambda^2 sigma T_int / ((4 pi)^3 d^4 k T_sys L)`, the radar equation
per unit illumination and receive element; by its docstring, coherent reception on `n` elements gives
`n (a^H R a)` times it. Below (R, `echo.py`): illumination N^2 (one coherent beam, every element saturated);
"el." = per element = N^2 x value; "arr." = after array gain = N^3 x value; SNR in dB. Assumptions, ours:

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
| 10 dBsm | -38.1 | -18.1 | -20.1 | -0.1 | -32.1 | -12.1 | -8.1 | 11.9 |
| 30 dBsm | -18.1 | 1.9 | -0.1 | 19.9 | -12.1 | 7.9 | 11.9 | 31.9 |
| 50 dBsm | 1.9 | 21.9 | 19.9 | 39.9 | 7.9 | 27.9 | 31.9 | 51.9 |

Upper values: a design radiates at most `p_out_max` of this illumination (-1.08 dB, Rapp 2, 24 dB limit)
and shares it with the users. Cross-check (R): the 3GPP Set-1 EIRP (48.77 dBW) and G/T (1.1 dB/K) give
27.88 dBHz for 30 dBsm at 600 km (L5 section 3.8: 27.9); the 16x16 array values are +5.00 - 0.95 dB off.
The scripts are in `/tmp/claude-0/s/956804330469/scratchpad/c3docs/`, a scratch directory that may be cleared.

## 4. What the standards do not give, and what must not be quoted

Not given (per L5 sections 3.9, 7 and 10.2, for the clauses that were read or searched):
- **Array geometry**: no element count, spacing, element pattern or per-element power; [108] clause 4.3.1
  has "an implementation specific number of transmitter units". Pattern: circular aperture ([811], via L5).
- **Satellite amplifier model**: [821] clause 6.1.2, "HPA non-linearity modelling is not considered as
  part of the baseline for link level simulations." The Rapp values found are terrestrial (P1).
- **Sensing use case**: none in L5, which lists no search for one. Cross sections, times, direction: ours.
  Also not given: amplifier efficiency, the number of beams sharing the array, a requirement at 30 MHz.

Must not be quoted as sourced:
- ITU Radio Regulations Article 21 power-flux-density limits: L5 found no value in a reachable source.
- The flux densities of L5 section 3.6 (-80, -108, -120 dB(W/m^2/MHz)): statements of the preprint
  arXiv:2610.14336 v1 (read level A, parts) about an operator filing and regulator documents that nobody
  here has seen; "as quoted by" only.
- "24 dB" as the requirement for a 30 MHz carrier; "5 dB" as an agreed value or as an output back-off;
  p = 2 as a property of any amplifier; p = 3 as a satellite value; element counts of operating payloads.

## 5. Checklist for the candidate (verify by hand first)

| # | Document, place | Compare |
|---|---|---|
| 1 | [821] Tables 6.1.1.1-1 and -2, LEO-600, S-band | 34, 28 dBW/MHz; 30, 24 dBi; NOTE 5 "[5] dB" (Set-1) |
| 2 | [821] Table 6.1.1.1-3, Handheld; equation (6.1.3.1-3) | 0 dBi, 290 K, 7 dB; recompute 1453.4 K |
| 3 | [821] Table 6.1.3.2-1 | 30 deg, 3 dB shadowing, 2.2 dB scintillation; atmosphere: a reference only |
| 4 | [821] Table 6.1.3.3-1, SC9, SC24 | 78.8 / 72.8 dBm; 159.1 dB; atmosphere 0.1 (code 0.07); 6.6 / 0.6 dB |
| 5 | [811] equations (6.6-2), (6.6-3) (images) | 1075.1 km and 159.10 dB at 600 km, 30 deg |
| 6 | [108] Table 6.6.3.2-2 and clause 9.7.3.2 | 24 dB, LEO class; bandwidth column ends at 20 MHz |
| 7 | [108] Table 5.3.5-1 with its NOTE; Table 5.2-1 | n256: up to 20 MHz; 2170–2200 MHz downlink, FDD |
| 8 | [108] clause 6.6.3.2, first sentence | filter definition against `waveform.aclr_db` |
| 9 | [R1] Proposal 2 and its table | p = 3; 46 dBm and 57.6 dBm; "DPD and CFR" |
| 10 | Section 1.1 arithmetic; drive-limit table | 4.652 W, 1.157 W by hand; rerun `study.drive_limits` |

## 6. Verification

Adversarial check by a second agent on 22 Dec 2026 against the code, L5 and the converted 3GPP texts.
Numbers were recomputed with new scripts (`v1.py` to `v5.py` in the `verify/` folder of the scratch
directory of section 3), each within 30 s, one thread. The scripts of the first agent were not reused.

Checked: 37 statements or groups of numbers. Found as written: 29. Wrong or overstated and corrected: 8.

Confirmed by recomputation: the arithmetic of B6 and the saturated-beam EIRP; B4, B7; C2; +0.77 dB at
2185 MHz; all 5 rows of the reference-case table; all 24 entries of the drive-limit table and "always the
CE output power"; the CNR lines of section 2 (6.608, 0.608; 6.578, 0.578 with 5.3 dB); the `s16_mid`
chain; 776 K; 280.59 dB and 154.03 dB; all 24 entries of the echo table; 27.88 dBHz.
Confirmed in the text files: every quoted line of [821], [811], [108], [863] and [R1] in sections 1 to 4,
with its table or clause number; that NOTE 5 is under the Set-1 table only; the column order of Tables
6.1.1.1-1 to -3. Confirmed in the code: every file:symbol reference, the defaults of P3 and P4, the grids
G1 to G7, the test of section 2 and its tolerance, that only one test uses `s16_mid`, that `src/satisac`
has no efficiency value. A search for "sensing" in the four converted 3GPP texts gave no hit.

Corrected:
1. Checklist row 3 placed the atmospheric loss value in [821] Table 6.1.3.2-1. That table only refers to
   an equation of [811]; the value 0.1 is in Table 6.1.3.3-1. Rows 3 and 4 changed.
2. Note C4 said the 0.07 dB is "a code comment without a quoted source". The comment cites Table
   6.1.3.3-1, which prints 0.1. Reworded; the row of Table 6.1.3.2-1 is now quoted.
3. Section 4 called the sources behind the three flux densities "filings". In the preprint only -80 is an
   operator filing; -108 and -120 are attributed to regulator documents. Reworded.
4. Note C1 said "3GPP: two elements". The table gives "(1, 1, 2) with omni-directional antenna element";
   the verbatim text replaces the paraphrase.
5. Notes B3, B4 quoted [863] clause 6a.2.3.1 without its scope. The clause belongs to the 17/27 GHz
   co-existence study (L5 section 10.2, item 2). Scope added.
6. The header gave read level A for all quoted 3GPP lines. Three lines come from clauses that are not on
   L5's list of clauses read in full; they were found by search. Stated in the header.
7. Status of B6 and B7 was DERIVED, defined as "from sourced values". Both rest on assumptions (B3, B5).
   The legend and the cells of B6, B7, C2 now name the rows used. The unused status SETTING was removed.
8. Rows D1 to D5 of section 1.3 had the names of the designs D2 to D4 used in the same notes. Rows renamed
   P1 to P5; "designs" added where D2, D3, D4 mean designs.

Not checked, or not possible to check:
- Equations that are images: [821] (6.1.3.1-3); [811] (6.6-2), (6.6-3), (6.6-8). Only results were compared.
- Where the 0.07 dB comes from. It is not in the texts searched ("0.07" has no hit in [821]).
- "top" of section 1.4 and every absolute SINDR target: long solves, not run.
- Negative statements of L5 beyond the searches named above (no Article 21 value, no satellite Rapp
  value, no S-band efficiency curve, no element count of an operating payload) were taken from L5.
- Whether a 30 MHz carrier in n256 has any emission requirement outside the clauses searched.
- The scripts of the first agent (`params.py`, `limits.py`, `echo.py`, `misc.py`) were not reviewed.
With this section the file is longer than the 220 lines planned for sections 1 to 5.
