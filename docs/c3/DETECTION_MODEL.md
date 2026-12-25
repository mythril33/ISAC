# C3 detection model: specification

Version 0.5, 24 December 2026. Decision records: DEC-32 (K2: a detection model is added to the
simulation), DEC-35, DEC-37 to DEC-40 and DEC-42 to DEC-50. DEC-43 fixes the comparison: designs
made for the same user SINDR target are compared. This file is the specification of the code:
`src/satisac/detect.py`, `src/satisac/post/detection.py` and `scripts/c3_detection.py`.

Status of the numbers in it: link and scenario inputs, assumptions (Section 10) and constants that
follow from the formulas. The simulated examples of Section 5 come from trial runs made while the
model was specified. The detection results of the study exist: they are in the generated report
`results/c3/detection/DETECTION.md` and are not repeated here.

Changes from version 0.4 (DEC-48): Sections 4, 9 and 11 state that the comparison holds for Gaussian
user symbols, and what a check with QPSK symbols gave. Section 9 states what is different with two users
(DEC-50). The formulas and the code are unchanged. The QPSK values in these sections are now those of all
compared targets of the two main cases (DEC-53).

Changes from version 0.3: the status above; Section 6 gives the interval limits as computed by the
code; Section 9 describes the report as it is generated (what a front takes instead of a compared
design, DEC-44; scatter over seeds and symbols, DEC-45), gives the level of the Ku-band direct path
of the present scenario, and no longer names a reference-antenna gain that restores the ranking by
illumination.

Changes from version 0.2 (DEC-38, items 4 and 5; DEC-39, items 5 to 7): Sections 5 and 11 state
where the formula holds in delay and Doppler; Section 9 compares designs at stored operating
points with the same target, without reading values between points, and states which designs
are ranked and when two are told apart.

Changes from version 0.1 (DEC-37, items 4 to 6):

- The signal-to-noise ratio of the recorded reference is `rho_r = a_ref I_ch / (1 + rolloff)`,
  the ratio in the occupied band (Sections 4 and 5). Version 0.1 left out the factor.
- The overlap `xi` is taken from the binned spectra for every pair of references. The value of
  the unsmoothed periodograms, stored with each reference, is a diagnostic (Section 5).
- Section 5 states for which delay and Doppler cells the formula holds.
- The third term of the denominator of `Gamma` is a check quantity (Section 5).
- The residual Doppler rate off nadir is stated (Section 6), and the verification steps 9, 11
  and 12 follow these changes (Section 8).

## 1. Purpose and the one thing it adds

Until now the study measures sensing by illumination: the power radiated towards a sensing
direction. Illumination is what a receiver with a perfect copy of the radiated waveform can
use. A real receiver has a reference that explains only part of the waveform. The model
measures what that costs, for each transmit design, at equal emission rules and equal user
SINDR.

With a perfect reference the detection signal-to-noise ratio is proportional to in-channel
illumination and the model adds nothing. Everything new comes from the direct path and from
the receiver's reference. Results are therefore always shown next to the perfect-reference
case, and stated as a map over reference quality and direct-path level (Section 9).

## 2. Geometry

- Satellite array at altitude `h`; a point target in the sensing direction `u_t` at slant range
  `R_t`.
- A cooperative ground receiver at distance `R_r` from the target, `R_r` up to about 10 km. At
  these distances receiver and target see the array under the same angle within a small part
  of a beamwidth (5 km in 636 km is 0.008 in direction cosine, the beamwidth is 0.22), so the
  direct path and the echo carry the same beam-space waveform. This is stated once and not
  modelled further.
- The receiver has an echo antenna with gain `G_r` towards the target and `G_d` towards the
  satellite, and optionally a reference antenna with gain `G_ref` towards the satellite.
  `G_ref` and `G_d` are separate parameters.

## 3. Signals

Per sensing direction, from the pulse-shaped amplifier outputs `y_n(t)` (units of the
saturation power):

- `f(t) = a(u_t)^H y(t)`: field towards the target.
- `q(t)`: `f(t)` after an ideal filter over the occupied band, `(1 + rolloff)` symbol rates.
- `I_ch = mean |q|^2`: in-channel illumination. One coherent saturated beam gives `N^2`.

Received by the echo antenna, after alignment to the tested delay and Doppler cell:

    r(t) = sqrt(A_d) q(t) + sqrt(A_e) exp(j phi) q(t - tau) exp(j 2 pi nu t) + n(t)

with white noise `n` of density `N0 = k T_sys`. Normalised by the noise:

- `a_e` [1/s]: echo power per unit illumination over `N0`,
  `P_sat g_e G_r lambda^2 sigma / ((4 pi)^3 R_t^2 R_r^2 L N0)`.
- `a_d`: direct-path signal-to-noise ratio per symbol per unit illumination,
  `P_sat g_e G_d lambda^2 / ((4 pi)^2 R_d^2 L N0 R_s)`, `R_s` the symbol rate.
- `a_ref`: the same with `G_ref`.
- Stationary clutter, optional: a power `chi` times the direct path, cancelled with the same
  reference. Moving clutter is not modelled.

`P_sat` is the element saturation power in watts, `g_e` the element gain towards the target,
`sigma` the bistatic cross section, `L` losses. The symbol rate and the powers in watts follow
the bandwidth convention of DEC-35.

## 4. Receiver and references

The receiver removes the direct path (and clutter) by a least-squares fit of a canceller
reference `p_c(t)`, then correlates over a coherent interval `T` with a detector reference
`p(t)`, delayed and Doppler-shifted to the tested cell. Normally `p_c = p`; the mixed receiver
of Section 6 uses two.

For any reference `p`, split `q = kappa p + e` with `e` orthogonal to `p`:

- coherence `eta(p) = |<p, q>|^2 / (|p|^2 |q|^2)`; `1 - eta` is the share of the waveform the
  reference does not explain;
- spectral overlap of the unexplained part with the detector reference,
  `xi = R_s * integral S_p S_e df / (P_p P_e)`; it is 1 for spectra that are flat over one
  symbol rate.

References:

| Name | Reference | What the receiver must know |
|---|---|---|
| R1u | least-squares combination of the pulse-shaped user symbol streams | the users' data |
| R1s | the same with all streams (users and sensing) | all streams |
| R1x | `a^H x(t)`, the amplifier inputs towards the target, clipping included | the transmitter's digital signal |
| R2 | `a^H A_model(x(t))` with an amplifier model that may be wrong | R1x and an amplifier model |
| R3 | `q` itself | everything (not realisable; the matched bound) |
| R3n | `q` plus white noise, reference signal-to-noise ratio `rho_r = a_ref I_ch / (1 + rolloff)` in the occupied band | nothing; a reference antenna |

For a constant-envelope design the waveform is no linear function of the data; what R1u leaves
unexplained there is mainly the symbol-level design, not amplifier distortion, and it is not
called distortion. How much R1u explains depends on the symbol alphabet of the users: in the check
of DEC-48 and DEC-53 (two main cases, 11 and 10 targets, three seeds each) it is 0.82 to 0.89 of the D4 waveform
in the sensing direction with Gaussian symbols and 0.98 to 0.99 with QPSK symbols.

## 5. Detection signal-to-noise ratio

    Gamma(p, p_c) = a_e T I_ch eta(p)
                    / ( 1 + (1 + chi) a_d I_ch (1 - eta(p_c)) xi + (a_e / R_s) I_ch (1 - eta(p)) xi' )

- numerator: matched-filter value times the loss of coherent gain;
- second term of the denominator: the floor left by the part of the direct path (and clutter)
  that the canceller reference does not explain; it is spread over all delay and Doppler cells
  and Doppler filtering does not remove it, away from the direct path (see below); `xi` is
  taken between `p` and the residual of the canceller;
- third term: the unexplained part of the echo itself, `xi'` between `p` and its own residual.
  It is a check quantity. At the delay of the echo the two are aligned, and the term is exact
  only for a residual that is Gaussian and independent of the reference; for
  other signals, clipped and constant-envelope ones among them, it can be wrong by more than a
  factor of ten. It is negligible at the echo levels of the study, and no result relies on it.

Overlap. `xi` is computed from the binned spectra for every pair of detector and canceller
reference, also when both are the same. The value of the unsmoothed periodograms of a block,
which is stored with every reference, equals the mean correlator output over all delays of the
block. It includes the delays next to the direct path, where the residual can still be
correlated with the reference, and is then too large for a target. In one simulated
constant-envelope waveform with the reference R1x it was 0.85, the binned value 0.74 and the
value at the delays of a target 0.74. The stored value is a diagnostic of this correlation and
does not enter `Gamma`.

Where the formula holds. The tested cell is more than about five symbols of delay away from the
direct path and from every strong stationary clutter path, at any Doppler shift; or at least one
to two symbols and a few Doppler cells away. Below about one symbol of delay the reference and
the residual come from the same signal samples, and in simulation the floor was up to two to
three times the formula at every Doppler shift tested (5 to 100 cells). Five symbols
are a path difference of about 100 m in S band and 20 m in Ku band. Closer in and at zero
Doppler the residual is not spread evenly: it leaves a peak that grows with `T` relative to the
floor, and a canceller with several delay taps would be needed there.

Recorded reference R3n: `a_ref I_ch` is the ratio to the noise of one symbol rate. The recording
is filtered over the occupied band and collects `1 + rolloff` times that noise, so that
`rho_r = a_ref I_ch / (1 + rolloff)`. Then `eta = rho_r / (1 + rho_r)` for detector and
canceller; `xi` for the residual, which consists of the filtered reference noise and a share of
`q`. Without direct path its loss is `1 + 1 / rho_r`.

Limits that are tests (Section 8): R3 gives `Gamma = a_e T I_ch`; a strong direct path makes
`Gamma` independent of illumination, `(a_e T / (a_d (1 + chi))) * eta(p) / ((1 - eta(p_c)) xi)`.

With several sensing directions, `Gamma` is computed per direction and the smallest is taken;
the minimum is not taken factor by factor.

Detection probability for one coherent interval, false-alarm probability `P_fa` per cell,
unknown phase:

- steady target: `P_d = Q_1(sqrt(2 Gamma), sqrt(-2 ln P_fa))`;
- Swerling 1: `P_d = P_fa^(1 / (1 + Gamma))`.

Required `Gamma` for `P_d = 0.9` at `P_fa = 1e-6`: 13.18 dB and 21.14 dB (to be reproduced by
a test).

## 6. Derived quantities

- Detection loss against the matched bound: `-10 log10(eta / (1 + floor))`.
- Critical direct-path level at which the floor equals thermal noise: `1 / ((1 - eta) xi)`.
- Mixed receiver: cancel with R3n, correlate with R1u or R1s. It separates the loss of
  coherent gain from the floor.
- Second-order two-channel level (upper reference curve for a receiver that has the data and
  a noisy recorded direct path), per frequency `nu` in the channel:
  `G = [S_L + mu^2 S_D rho / (1 + rho)] (1 + rho_0) / (1 + rho_0 + rho_1)`, with `S_L` the
  spectrum of the explained and `S_D` of the unexplained part of `q`, `rho_0` and `rho_1` the
  ratios of `S_D` to noise in the reference and the echo antenna, `rho = rho_0 + rho_1`
  (ratios of densities per symbol rate at one frequency, `a_ref S_D` and `a_d S_D`, which need
  no factor `1 + rolloff`),
  `mu^2 = 1` for a co-located receiver; `Gamma_level = (a_e T / R_s) * integral G dnu` in the
  normalisation above. It is used only after the discretised Fisher-matrix check of Section 8
  passes, and it is called a level, not a bound, for clipped and constant-envelope signals
  (their unexplained part is a deterministic function of the data).
- Smallest detectable cross section at given `R_r`, `T`, losses.
- Limits on the coherent interval from range walk and residual Doppler rate, printed with
  every budget table. Range walk: `c / (B v)` with the occupied bandwidth `B`, which is 39 ms in the
  20 MHz case and 8 ms in the 100 MHz case for a path rate `v` of 400 m/s without motion
  compensation. The residual Doppler rate is about
  `v^2 b / (R^2 lambda)` for a baseline `b`; off nadir, over a flat Earth, it is up to
  `2 / sqrt(3) = 1.155` times this value, which shortens the time by up to 7 %.

## 7. Code structure

The result cache of the experiments is keyed on the source of the package. What is stored in
a result record must therefore be final before a rerun; what is computed from stored
records must stay outside the hashed part.

- `src/satisac/detect.py` (hashed): the in-channel filter, the split (`eta`, `xi`, binned
  spectra), the references R1u, R1s, R1x, R2 (model smoothness and drive error as
  parameters), and one function that returns the sensing record of a waveform.
- `waveform.evaluate_waveform`: optional argument that asks for the sensing record; the
  result is unchanged without it. `bench` uses the same helper where it evaluates recorded
  outputs.
- `study`: the shaped records of D2, D2c (second block), D3 and D4 carry the sensing record
  per sensing direction: `I_ch`, and for every reference `eta`, `xi` and the binned in-channel
  spectra of the explained and the unexplained part (about 40 bins), so that R3n, the mixed
  receiver, the second-order level and all budget sweeps are post-processing.
- `src/satisac/post/detection.py` (not hashed; the experiment script's code hash skips
  `satisac/post/`): link budget (`a_e`, `a_d`, `a_ref`, thin wrappers of `satisac.link`),
  `Gamma` for any pair of references including R3n and the mixed receiver, the second-order
  level, detection probabilities, required `Gamma`, smallest cross section, integration-time
  limits.
- Tests: `tests/test_satisac_detect.py` (steps 1, 3 to 6 and 13 of Section 8) and
  `tests/test_satisac_post_detection.py` (steps 2 and 7 to 12).

## 8. Verification ladder (each step is a test)

1. Linear amplifier: `eta = 1` and no floor for R1s, R1x, R2 and R3; `Gamma` equals
   illumination times the link value.
2. R3 for any design: `Gamma = a_e T I_ch`; every other reference with the same canceller is
   at or below it.
3. One element, Gaussian signal, symbol rate: `eta = |b|^2 p / E|y|^2` from the Bussgang gain
   and the output power of `satisac.pa`.
4. Hard limiter: `eta` tends to `pi / 4`.
5. Third-order polynomial amplifier: `eta` from its closed form.
6. Symbol-rate array: `eta` from the stored linear and total illumination against the
   time-domain fit, D2 and D3.
7. No direct path and a strong echo, white spectra: the per-symbol ratio becomes
   `eta SNR0 / (1 + (1 - eta) SNR0)`.
8. Strong direct path: `Gamma` no longer depends on illumination.
9. Monte Carlo of the full receiver (direct path, noise, delayed echo, least-squares
   canceller, correlator) against the formula, for a linear, a clipped and a constant-envelope
   waveform, with R1u, R1x and R3n. Tolerance from the scatter of noise-only runs, fixed
   before the comparison. Also a constant-envelope waveform with R1x at a direct path of 33 dB
   per symbol: the formula agrees with the binned overlap and not with the stored one.
10. Detection probability: `Gamma = 0` gives `P_d = P_fa`; the two required values of
    Section 5; a Monte Carlo at `P_fa = 1e-3`.
11. R3n, with `rho_r` in the occupied band: with `rho_r` to infinity it tends to R3; without
    direct path its loss is `1 + 1 / rho_r`; at `rho_r = 1` the loss is 3.01 dB.
12. Second-order level: for white spectra and no reference antenna its first term equals the
    known-waveform formula; it is never below the simulated receiver, nor below the formula
    with binned overlaps for any receiver it covers; discretised Fisher-matrix check.
13. The sensing record does not change any existing number of a record (regression on stored
    keys), and `I_ch <= ` total illumination.

## 9. What is reported, and how it is worded

The report is `results/c3/detection/DETECTION.md`, written by `scripts/c3_detection.py` with the
numbers in `detection.json`. Two cases are shown in full: the main S-band case (20 MHz, leakage
ratio at least 24 dB) and the Ku-band case (100 MHz, 16 dB); the other cases are in one table at
their middle target.

- Main figure of each full case: at equal emission rules and at stored operating points with the
  same SINDR target, which of D2, D2c, D3 and D4 has the largest detection signal-to-noise ratio
  and by how much, as a map over the direct-path level in the echo antenna and the gain of the
  reference antenna, with the order for a perfect reference above it. The levels are the lowest,
  the middle and the highest target at which D2, D3 and D4 all have a record. A second figure and
  the tables give the values themselves, with the bound D1c on illumination next to the
  perfect-reference case. Values are not read between operating points (DEC-38). Each design's
  measured SINDR is printed; a design that is off its target by more than 0.15 dB is marked, not
  ranked and not drawn, and with fewer than two ranked designs no order is given (DEC-39).
- Equal user SINDR, not "at least" (DEC-43): every design in a comparison is the one of its own
  family made for that SINDR target. The fronts of the results report are read differently: they
  take, at a target, the admissible design made for it or for a higher target that illuminates
  most (DEC-42); the front of D2c also takes admissible designs of D2 that meet the leakage ratio
  and the mask on their reported block (DEC-44). Where a front takes another design than the one
  compared, and that one illuminates at least 0.05 dB more, a note names the design taken and the
  target it was made for; if the design compared is ranked, the target is also marked at the map
  and its table.
  The value ranked here is then not the most that design family can illuminate with at least this
  SINDR, and a text using it says so.
- Emission rules (DEC-40, `satisac.post.emission`): a leakage ratio or mask margin read at or
  above its rule is met, without a tolerance. One short of the rule is marked with the
  shortfall and with the output power that removing it would cost: the drive of the test signal
  behind the drive cap (constant envelope for D4, Gaussian for the others) is lowered until it
  has gained the shortfall. The design stays ranked if this cost is below 0.5 dB, the smallest
  difference by which two designs are told apart; otherwise it is not ranked. A design above the
  error-vector magnitude rule, or without a measured value for an active rule, is not ranked.
  The error-vector magnitude has no tolerance on a calibration measurement and 0.3 dB of error
  power where only the reported block is stored. Per case the report prints how many designs read
  short, the largest shortfall and its cost, and the lowest, median and highest reading of the
  test signals at the cap in blocks of the size of the stored record (32 fixed seeds). The
  elements of the test signals are independent, so this range describes neither D3 nor D4, and
  the report says so; it also names the families whose stored designs all read short of a rule
  (of D4 those at the full amplitude of the cap; DEC-45).
- Two ranked designs are told apart only if their difference reaches the larger of 0.5 dB and
  the difference of their measured SINDRs times the local slope of the detection ratio against
  the SINDR between neighbouring stored targets (DEC-39). The 0.5 dB are a rule, not a measured
  uncertainty: the report prints next to them the measured scatter over symbols and seeds
  (DEC-45), the steepest slopes, and the pairs whose lead lies within 0.05 dB of their margin.
- What the receiver must know: loss with R1u, R1s, R1x, R2 (model errors), R3n; the mixed
  receiver.
- Ku-band case as a contrast (its direct path is about 34 dB weaker relative to noise at
  0 dBi: a link-budget input, not a finding).
- Echo budget: smallest cross section against `R_r` and `T`, both bands, with the
  integration-time limits and the 3, 5 and 7 dB saturation-power sensitivity.
- Points are compared only where the shaped user SINDR meets the target, with D2c from its
  full search and D4 admissible on its measured values. Illumination, shares and detection
  values are those of the reported block; for calibrated records the printed SINDR is that of the
  calibration measurement.
- Scatter: over layouts and seeds where the stored fronts hold more than one of a case, else the
  report says that it cannot be stated from them. Between sets of symbols of one design it is
  tabulated from the robustness runs. What was measured over seeds outside the stored fronts
  (DEC-45) is quoted, and an order known to hold for the stored seed only is marked so.

Not claimed: that low-envelope designs "sense worse" or that "the ranking reverses". The ranking
by illumination need not hold for a receiver that knows the data: the part of the direct path that
its reference does not explain stays in the floor. In the stored cases with four or seven users the
user data explain less of the constant-envelope waveform than of the linear ones. With two users
(`s8_nadir_p2_k2`) this holds at the two lowest targets only. At 3.70 to 8.00 dB much of what D2 and
D3 send in the sensing direction comes from their sensing streams, which the user data do not
explain: all streams explain 0.98 of it, the user data 0.26 to 0.39 of D2 and 0.15 to 0.44 of D3,
against 0.45 to 0.71 of D4. Without a reference antenna D4 then leads D3 by more than with a
perfect reference (at 0 dBi towards the satellite 4.8 instead of 2.1 dB at 3.70 dB, 7.0 instead of
3.3 dB at 8.00 dB). A receiver that knows all streams and has no reference antenna sees D3 ahead of
D4 there (by 6.5 and 8.4 dB, Gaussian user symbols, not checked with QPSK). How much gain of a
reference antenna restores the ranking depends on the case, the SINDR target and the direct-path
level; the report gives it per target and `G_d` in the table under each map, and no single gain is
stated as sufficient. The statement is the map.

The map holds for Gaussian user symbols, which all stored designs use. Their order for a receiver
with the user data only (R1u) depends on that (DEC-48, DEC-53; `results/c3/alphabet/ALPHABET.md`). D3 minus
D4 in detection ratio without a reference antenna, over three seeds; for QPSK with the best variant of D3
tried that meets the SINDR target and the rule on the error-vector magnitude; a lead counts from 0.5 dB:

| Case, `G_d` | Target [dB] | Gaussian symbols [dB] | QPSK symbols [dB] |
|---|---|---|---|
| S band, 0 dBi | all 11, -14.79 to 6.61 | +1.4 to +4.0: D3 leads | -1.3 to -0.2: no lead of D3 |
| S band, 10 dBi | the six from 1.71 up | +7.5 to +8.9: D3 leads | +1.5 to +3.3: D3 leads |
| S band, 10 dBi | the five from -0.29 down | +6.2 to +8.2: D3 leads | -1.0 to +0.4: no lead of D3 |
| Ku band, 0 and 10 dBi | -9.56 | +0.6 to +1.0: D3 leads | +0.3 to +0.5: not told apart |
| Ku band, 0 and 10 dBi | the nine from -4.56 to 10.24 | -1.3 to +0.4: no lead of D3 | -0.7 to +0.4: no lead of D3 |

The stored fronts have no D3 at 7.01 dB (S band) and at 10.94 and 11.44 dB (Ku band), so nothing is
compared there. At 7.44 dB in Ku band the search of D3 for QPSK was extended after a first look at the
result; this favours D3 and changed no other target (DEC-53). At 0 dBi the lead of D4 with QPSK is
close to 0.5 dB at five of the 11 targets in S band and at the five from 5.94 dB up in Ku band: the
firm statement there is that D3 does not lead. At 3.21 and 4.21 dB in S band D4 is ahead by only
0.2 to 0.3 dB, so the two are not told apart. Every sentence that ranks D3 above D4 for R1u
carries the conditions "with Gaussian user symbols" and "no reference antenna" and the QPSK result.

## 10. Parameters and their status

| Parameter | Value | Status |
|---|---|---|
| Sensing receiver, S band | 24.3 dBi (12 x 12 half-wavelength array, aperture efficiency 0.6), noise figure 3 dB, 290 K | assumption with a precedent (arXiv:2611.20859; no reading record in `docs/c3/literature/`, not read by the candidate) |
| Sensing receiver, Ku band | the 60 cm dish of the communication case: 34.3 dBi, 2.5 dB, 150 K | 3GPP terminal values reused for sensing (assumption) |
| Gain of the echo antenna towards the satellite, `G_d` | -10, 0, +10 dBi, swept | assumption; the decisive parameter |
| Gain of the reference antenna, `G_ref` | none, 0, 10 dBi, and the receiver's own | assumption |
| Clutter-to-direct ratio `chi` | 0; sweep 0, 1, 10 | assumption |
| Target to receiver distance `R_r` | 0.5, 1, 5, 10 km | assumption |
| Cross section | -12.81 dBsm (small UAV), 11.25 dBsm (vehicle), 30 dBsm | first two: 3GPP monostatic means (TR 38.901 V19.6.0, clause 7.9, read in part, see `docs/c3/literature/L6_sensing_from_leo.md`), used as bistatic values (assumption); third: assumption |
| Coherent interval `T` | 10 ms, 0.1 s, 1 s | assumption; 1 s needs motion compensation |
| Losses | 5 dB in detectability tables, 0 dB in raw budgets | assumption |
| `P_fa` per cell, `P_d` | 1e-6, 0.9 | conventional |
| Amplifier model of R2 | truth Rapp s = 2; model s = 2 or 3, drive error 0, 0.5, 1 dB | assumption |

## 11. Limits of the model

- The floor depends on `G_d`, clutter and the canceller reference, all assumptions.
- The formula describes cells more than about five symbols of delay away from the direct path
  and from strong stationary clutter, or one to two symbols and a few Doppler cells away
  (Section 5). Below about one symbol of delay it can be too low by a factor of two to three.
- R1u and R1s need the users' data from the network: a cooperating receiver, not a passive
  one.
- Single carrier with Gaussian user symbols, while the limit on the error-vector magnitude (17.5 %) is
  the value for QPSK. With QPSK symbols the order of D3 and D4 changes for a receiver with the user
  data only (Section 9, DEC-48, DEC-53). That check covers the two main cases, with one user layout per
  band, in which one user lies close to the sensing direction. Not covered: the other 12 fronts, other
  layouts, 16QAM, D2c and a D3 designed for QPSK from the start.
- The 3GPP downlink is CP-OFDM. Its time samples are close to Gaussian whatever the alphabet of the
  subcarriers, so the QPSK values do not carry over to it. No detection result was computed for a
  multi-carrier signal; one single, unrepeated design trial with an OFDM-like waveform is noted in
  `TAKVIM_VE_YAYIN.md`, B.3.
- Memoryless, identical amplifiers make R2 almost perfect in simulation; only a measurement
  can say what R2 is worth.
- Point target, free space, one coherent interval, perfect alignment, no straddling or
  polarisation loss, no spatial processing beyond the antenna gains, no moving clutter.
- The least-squares canceller is ideal apart from its reference; converter dynamic range and
  oscillator phase noise are not modelled.
- Monostatic cross sections are used as bistatic values; forward scatter is ignored.

## 12. Nearest prior work (read level)

Abstract level unless stated; the candidate has read none: Liu, Li, Himed
2015 (10.1109/radar.2015.7131100; detection probability with a noisy reference and
direct-path interference); Searle, Lechner, Doğançay 2024 (10.1109/trs.2024.3462471);
arXiv:2110.10960 (forms of the detection probabilities); arXiv:2512.09803 (effective
signal-to-noise ratio with distortion on a single link; full text, reading record `n17_eya2025`);
arXiv:2611.20859 (LEO bistatic
geometry and receiver values). Those at abstract level are to be obtained and read in full before
any claim.
