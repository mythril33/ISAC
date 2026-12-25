# C3 — Payload-aware ISAC transmit design for LEO satellites: formulation (v1.2)

Status: v1.2, 24 Dec 2026. It follows the literature deep-read (`docs/c3/literature/`), the review of v0.1/v0.2
(`docs/c3/review/`, answers in `docs/c3/REVIEW_RESPONSE.md`) and the code in `src/satisac`, which implements
every item below unless marked *not implemented*. Decision record: DEC-25 to DEC-27, DEC-30, DEC-32 and DEC-34 to
DEC-50. Results: `results/c3/RESULTS.md` (generated) and `results/c3/RESULTS_NOTES.md` (interpretation). Function
names without a module are in `src/satisac/study.py`.

Every novelty statement is provisional: the literature notes rest on two search interfaces, most works were read
in part or at abstract level, and the candidate has not yet read the nearest works in full. The assessment in
`docs/c3/OZGUNLUK.md` found that none of the claims of this study carries the main contribution of a thesis as it
stands; the study is the simulation chapter of a thesis with an experimental core (DEC-32).

## 1. Problem in one paragraph

A LEO direct-radiating array has one solid-state amplifier per element. Each amplifier saturates at its own
power `P_sat`, must work close to saturation to be power efficient, and may not be driven harder than the
emission rules allow: two limits on what is radiated outside the channel and one on the quality of the signal
inside it. Satellite ISAC precoder designs almost always assume one total-power budget
and ideal amplifiers. For communication alone, per-element non-linear amplifiers are already modelled and
designed for (Section 9). What was not found is the ISAC case for a LEO downlink array: how the amplifiers and
the emission rules change the trade-off between user rate and illumination of a sensing direction, whether a
design that knows the amplifier model gains anything over a well-driven design that does not, and whether
constant-envelope transmission near saturation beats backed-off linear precoding at equal hardware and at
equal DC power.

## 2. Questions

- **B1 (baseline) — per-element power.** Where does a per-element power limit cost anything against a
  total-power budget? Reported as a map; not claimed as a contribution (for line-of-sight beams the loss is
  small when the beams are a beamwidth or more apart and grows when they are closer; numbers in the results).
- **RQ2 — non-linearity and drive level.** With a saturating amplifier per element and Gaussian signalling:
  (a) how far is a distortion-unaware design with the best back-off from the upper bound;
  (b) how much does a design with the amplifier model in the loop recover, and under which drive limit and
  signal-quality rule;
  (c) where is the distortion radiated relative to users and sensing direction.
- **RQ3 (headline) — constant envelope against backed-off linear precoding.** At equal saturation power and
  at equal DC power, for which rate targets and emission rules does constant-envelope block transmission give
  a larger rate–illumination region than Gaussian linear precoding through the same amplifiers, does the
  answer survive pulse shaping, and does it survive when the linear design is given crest-factor reduction
  (clipping and filtering)?

Deliverables: fronts (minimum user rate against illumination) of all designs under one hardware model, with a
certified upper bound; the same after pulse shaping with the measured leakage ratio, mask margin and
error-vector magnitude, in an S-band and a Ku-band case (Section 7); tested open code.

## 3. System model

### 3.1 Array, users, sensing directions

- Uniform planar array, `N = Nx Ny` elements, half-wavelength spacing. Directions are direction cosines
  `u = (ux, uy)` in the array frame (boresight = nadir). Steering vector `a(u)` with unit-modulus entries.
  Element power gain `g_e(u) = pi cos(theta)` (assumption; valid for half-wavelength spacing only).
- `K` single-antenna users in line of sight, delay and Doppler pre-compensated per user:
  `r_k = h_k^H y + n_k`, `h_k = sqrt(g_k) a(u_k)`.
- Normalisation, enforced in code: powers in units of `P_sat`, drives in units of the saturation input power,
  receiver noise power one. `g_k` is the signal-to-noise ratio per symbol (noise taken over the symbol rate,
  Section 7; `scenarios.user_gain`) that user `k` would see if one element alone radiated `P_sat`; a coherent
  beam of all elements at saturation gives `N^2 g_k` ("full-beam SNR").
- `T` sensing directions `u_t`, assumed known. The field in direction `u` is proportional to `a(u)^H y`.
- Sensing streams are not cancelled at the users (the conservative receiver).

### 3.2 Amplifiers, drive limits, DC power

Every element has the same memoryless amplifier `y = x G(|x|^2)`.

- Rapp model: `|y| = r / (1 + r^{2s})^{1/(2s)}` with smoothness `s` (`p` in the code). Main case `s = 2`
  (unsourced), variant `s = 3` (a 3GPP precedent exists for a terrestrial base station with predistortion,
  R1-167297; using it near saturation is an extrapolation), and the soft limiter (`s -> inf`, the ideally
  predistorted amplifier).
- Drive of element `n`: `p_n = E|x_n|^2`. Output back-off `OBO = -10 log10 (mean_n E|y_n|^2)`.
- **Emission rules** (`waveform.EmissionLimit`; the set of a case: `scenarios.emission_limit`). Three rules of
  TS 38.108 V19.3.0 for the LEO class hold in both main cases (DEC-34 to DEC-36):

  | Rule | S band, 20 MHz | Ku band, 100 MHz | Measured by |
  |---|---|---|---|
  | adjacent-channel leakage ratio, at least | 24 dB (Table 6.6.3.2-2) | 16 dB (Table 9.7.3.2a-2) | `waveform.aclr_db` |
  | out-of-band emission mask (Table 6.6.4.2-1; over the air, clause 9.7.4.2) | `delta` = 3 dB | `delta` = 3 dB | `waveform.mask_margin_db` |
  | error-vector magnitude, at most | 17.5 % (QPSK, Table 6.5.2.2-1) | 17.5 % | `waveform.evaluate_waveform` |

  - *Leakage ratio.* Power in the occupied band over the power in an equally wide filter centred one channel
    bandwidth away, rectangular filters, worse side, powers summed over the elements (total radiated power).
  - *Mask.* At an offset `F` from the channel edge, `0 <= F < 2 B` with `B` the channel bandwidth, the density must
    lie at least `delta + 40 log10(2 F / B + 1)` dB below the mean density of the rated power over the channel.
    Assumptions: the rated power is the actual mean output power (a transmitter used below its rating has more
    room); the density is averaged over 2 % of the channel, not 4 kHz; the spurious-emission floor is left out.
  - *Error-vector magnitude.* After the matched filter, at every user, without receiver noise: the root of the
    power that is no linear function of the transmitted symbol streams, over the power of the user's own symbols.
    For D2, D3 and D2c the fit is on all streams, so that interference a precoder leaves between its streams is
    not counted. D4 has no streams; its fit is on the user's own symbols, and interference between users counts.
    The standard measures a CP-OFDM signal after its own equaliser, and its limit belongs to a modulation while
    the streams here are Gaussian: the number models the rule and is no conformance value. The 16QAM limit,
    12.5 %, is run as a sensitivity for the two main fronts, and QPSK symbols, to which the limit of 17.5 %
    belongs, are checked at the targets of the two main cases (Section 6).
- **How the rules act on the designs** (DEC-37). The leakage ratio and the mask cap the drive (`drive_rules`,
  `drive_limits`); the error-vector magnitude is a rule on the signal a user receives, which the designs shape,
  and is enforced on every design as measured (Section 4), not through the drive.
  - The caps come from single-element, pulse-shaped test signals of 65 536 symbols (root-raised cosine,
    roll-off 0.25): the largest mean drive, at most 10 dB, at which both rules hold (`waveform.compliant_drive`).
    If every element meets the leakage ratio and the mask, so does the total radiated power.
  - Gaussian test signal: cap `p_gauss` on the mean drive of each element of D2 and D3. For `s = 2`: −0.91 dB in
    S band and +9.81 dB in Ku band; the leakage ratio stops it in both.
  - Unit-modulus test signal: the drive, hence the output amplitude `a_out`
    (`constant_envelope.saturated_amplitude`), that D4 may use at most. For `s = 2`: output back-off 0.89 dB in S
    band, where the leakage ratio stops it, and 0.03 dB in Ku band, where the mask does. In S band this low-peak
    signal may be driven harder than the Gaussian one (+1.47 against −0.91 dB); in Ku band its permitted drive is
    slightly lower (+9.55 against +9.81 dB), but its output power is still the larger one. `a_out^2` is a design
    value: the envelope is constant at the symbol instants only, and the shaped test signal radiates less
    (`waveform.shaped_output_power`; both values are stored).
  - D2c is checked on its own waveform against all three rules.
  - The error-vector magnitude of the two test signals is stored as a diagnostic and caps nothing.

  The idealised alternative "no emission limit" sets none of the three rules, allows 10 dB of overdrive and is
  reported separately.
- **How emission readings are judged** (DEC-40; `satisac.post.emission`). The caps make the long test signal
  comply. The leakage ratio and the mask margin of a stored design are read on its short reported block. For a
  design driven at its cap they scatter about those of the test signal and can fall on either side of the rule;
  a design driven less has more margin. The stored readings of the main cases without a DC cap fall short by at
  most 0.08 dB (S band) and 0.35 dB (Ku band); other symbol draws can read further below (Section 8). A reading
  at or above a rule is met. One below it is stated with its shortfall and with the output power that removing
  it would cost: the drive of the test signal of the family is lowered until it has gained the shortfall
  (`emission.cost_db`). In the detection report the design stays ranked if this cost is below 0.5 dB, the
  smallest difference by which two designs are told apart; a design above the error-vector magnitude rule, or
  with a missing reading under an active rule (it counts as not measured), is not ranked. The fronts exclude no
  design of D2, D3 or D4 for the leakage and mask readings (Section 4). A calibration measurement (Section 4)
  has no tolerance on the error-vector magnitude. Such readings are no independent samples (DEC-45): all targets
  of a case use the same symbols, the elements of a design carry related signals, and the mask margin is the
  smallest over many frequency windows and therefore biased low. The band of readings that the report gives for
  the test signal, whose elements carry symbols of their own, is therefore not the scatter to expect of a D3 or
  D4 design.
- **DC power** (class-B law, a model): the supply current follows the output envelope, so
  `P_dc,n = sqrt(P_sat) E|y_n| / eta_max`. "DC load" is the mean over the elements of `E|y_n| / sqrt(P_sat)`
  (1 = every element saturated). No quiescent current, thermal limit or duty cycle is modelled. The
  mean-power law `sqrt(P_sat E|y_n|^2)` used in part of the literature is
  reported alongside; it overstates the DC power of a Gaussian signal by 13 % at low drive and by 6 % at a
  mean drive equal to the saturation input power.

### 3.3 Linear precoding with Gaussian streams: statistics after the amplifiers

`x = W s`, `W` of size `N x (K + M)`, `s ~ CN(0, I)`; the first `K` columns carry the users, the other `M` are
sensing streams (`M = 2` in every experiment; whether the designs use them is reported, not assumed).
`R_x = W W^H`, `rho_mn = [R_x]_mn / sqrt(p_m p_n)`. For jointly circular Gaussian inputs and a memoryless phase-covariant
amplifier (generalised-Laguerre expansion)

    E[y_m y_n^*] = sum_{q >= 0} alpha_q(p_m) alpha_q(p_n)^* rho_mn |rho_mn|^{2q},
    alpha_q(p)   = sqrt(p / (q+1)) * int_0^inf t e^{-t} G(p t) L_q^{(1)}(t) dt .

- `q = 0` is the Bussgang part: `y = B x + d`, `b_n = alpha_0(p_n) / sqrt(p_n)`, `R_y = B R_x B^H + C_d`.
- The series is truncated at `q_max = 16` (96-point Gauss–Laguerre quadrature), the same setting for design and
  evaluation. The missing output power, known per element to quadrature accuracy (the 96-point rule is accurate
  for the smooth Rapp curve; for the soft limiter, which has a kink, the error is up to 7e-3 of the saturation
  power for drives of −20 to 10 dB), is added to the diagonal of `C_d`, i.e. treated as spatially white. This
  slightly understates beamformed distortion (optimistic for users, pessimistic for illumination); the size is
  reported in the truncation check.
- The `q = 1` term radiates towards `u_i + u_j - u_k` over all stream triples when the element powers are
  equal, modulo the grating period of the array; for a single beam all distortion follows the beam.
- At one sample per symbol all distortion is counted in band. After pulse shaping part of it falls outside
  the channel; the pulse-shaped evaluation (Section 3.6) measures how much, and the calibration
  of Section 4 corrects the designs for it.
- The symbol-rate error-vector magnitude of user `k` (`evaluate.Evaluation.evm`) is
  `sqrt(h_k^H C_d h_k) / |h_k^H B w_k|`.

### 3.4 One communication metric for every design

Regress the noise-free received signal of user `k` on its own symbols: `h_k^H y = c_k s_k + e_k`,
`E[e_k s_k^*] = 0`. Then

    SINDR_k = |c_k|^2 / (E|e_k|^2 + 1),        R_k = log2(1 + SINDR_k) .

`R_k` is a lower bound on the mutual information when `s_k` is Gaussian and independent over time and the
receiver knows `c_k` and treats the distortion as noise. It is loose when the distortion is a function of the
wanted symbol (single beam near saturation), so the drive levels found are those that suit such a receiver.
For linear precoding: `SINDR_k = |h_k^H B w_k|^2 / (h_k^H R_y h_k - |h_k^H B w_k|^2 + 1)`.

For a constant-envelope block (`N x L`) the symbols of the block are orthogonalised (`S S^H = L I`), and the
receiver of user `k` scales its samples by a real, positive number `u_k` that is the same for every block of
a design. The block rate is `-log2 MSE_k(u_k)`, `MSE_k` being the mean squared error of `u_k r_k` as an
estimate of `s_k`; this is achievable for any fixed `u_k`. The first block of a design chooses `u_k`; all
further blocks are designed with it fixed. Results are reported from one regression over all blocks, whose
SINDR is at least the smallest block value.

The error-vector magnitude of a block is defined in the same way without the noise. With a real scaling `v_k`,
chosen by the first block and kept by the others, and `MSE0_k` the mean squared error of `v_k h_k^H y` as an
estimate of `s_k`, it is `EVM_k = (1 / MSE0_k - 1)^(-1/2)` (`designs/constant_envelope.py`).

### 3.5 Sensing metrics

- **S1 (primary): illumination** `G_s = min_t a(u_t)^H R a(u_t)`, reported relative to `N^2 P_sat` (0 dB = one
  coherent beam with every element saturated). Echo power at any receiver and the power flux density on the
  ground are linear in it. Two variants: `R = R_y` (the sensing receiver can reconstruct the distortion; designs
  optimise this one, although only a receiver that knows the transmitted waveform can use the distortion part)
  and `R = B R_x B^H` (it cannot, and the distortion echo is then a disturbance that this variant neglects; both
  values are reported for every point). The trade-off studied here is therefore *illumination against rate*; how
  a front is read from the stored designs and how two fronts are compared is defined in Section 4. What a
  receiver with an imperfect reference makes of the illumination is the subject of a separate model of a
  cooperative ground receiver near the target (`docs/c3/DETECTION_MODEL.md`, DEC-35), evaluated on the stored
  designs (`src/satisac/detect.py`, `src/satisac/post/detection.py`). No design optimises a detection quantity.
- **S2 (secondary, implemented as a metric only):** Cramér–Rao bound for the direction of a point target with
  the same array on receive. It presumes a co-located receiver in the downlink band that an FDD payload does
  not have. Not used in the experiments.
- The pattern of the linear part and of the distortion over the visible region is reported (E3). A separate
  "distortion outside the coverage" metric is *not implemented*: the 3GPP leakage-ratio limit and the mask as
  modelled here are on total radiated power. Regulatory power-flux-density limits on the ground are not modelled
  (no value was found in a source that could be read).

### 3.6 Pulse-shaped evaluation

Every amplifier-limited operating point is evaluated a second time (`waveform.evaluate_block`): the symbol block
is upsampled by 8, shaped with a root-raised-cosine filter (roll-off 0.25, 12 symbols on each side), passed through
the amplifiers, received through the matched filter. Reported: matched-filter SINDR, in-band illumination, leakage
ratio and mask margin of the total radiated power, error-vector magnitude, mean envelope (DC load). The designs
D2, D3 and D4 are made at one sample per symbol. Pulse shaping enters through the drive limits, through the
calibration of Section 4, which makes the measured SINDR and error-vector magnitude meet the requirements, and
through this evaluation; it is not part of the optimisation itself. D2 and D3 are calibrated on one block (16 384
symbols, unit sample covariance; `calibration_values`) and reported on another (2048 symbols; 6144 and 768 for the
16 x 16 array), whose values scatter around those of the calibration. D4 is measured on its designed blocks, which
are the transmitted signal.
The waveform is single-carrier; the 3GPP downlink is CP-OFDM, which is not modelled.

## 4. Designs

| ID | Name | What is optimised | Status |
|---|---|---|---|
| D0 | Total power, ideal amplifiers | `max G_s` s.t. `SINR_k >= gamma`, `tr(R) <= N P_sat` | known problem; global optimum |
| D1 | Per-element power, ideal amplifiers | same with `[R]_nn <= P_sat` | known problem; global optimum; **upper bound** |
| D1c | D1 at the compliant output power | same with `[R]_nn <= P_out,max` | upper bound that respects the drive limits |
| D1g | D1 at the Gaussian output power | same with the largest output power of a Gaussian signal at its cap | upper bound for D2 and D3 |
| D2 | Distortion-unaware, best back-off | D1 at a reduced limit; drive compensates the gain compression | baseline practice |
| D2c | D2 with clipping and filtering | waveform-level search over precoder shape, clip level and drive | baseline practice; waveform level only |
| D3 | Amplifier in the loop | `max G_s` s.t. `SINDR_k >= gamma`, `EVM_k <=` design limit, `p_n <=` drive cap, through Section 3.3 | stationary point |
| D4 | Constant-envelope blocks | `max G_s` s.t. block rate and `EVM_k <=` design limit, over the phases of `N x L` blocks of amplitude at most `a_out` | stationary point |

- **D0** may put more than `P_sat` on an element; it is a reference for B1, not a bound for the hardware.
- **D0/D1** are convex in `(R, R_1..R_K)` and tight (rank-one user covariances). Solved in factorised form by
  the same first-order solver as D3, validated against a semidefinite program at `N = 16` and certified by a
  dual bound at any `N`. Only the inequality form of the per-element limit is implemented.
- **D2.** For a target `gamma`: sweep the output back-off and a design margin (the linear design aims `margin` dB
  above the target). The design gives the wanted output of each element; each element is driven so that the
  linear part of its output equals the design, within the drive cap. Keep the points whose achieved SINDR meets
  the target and whose symbol-rate error-vector magnitude is within the design limit at every user, if there is
  one; report the largest achieved `G_s`. The search is continuous (DEC-27, DEC-30; `backoff.best_backoff`): the
  margin is divided until the tighter of the two requirements, the SINDR target or the design limit on the
  error-vector magnitude, is met with almost nothing to spare, the back-off is refined around its best grid value
  (to about 0.1 dB), and under a DC cap the back-off is found at which the DC load meets the cap. Under the
  error-vector rule a D2 point can exceed a low target by many decibels, because a larger margin is what lowers
  its relative error. A naive variant that feeds the design to the inputs unchanged is kept for comparison only;
  it exceeds the drive cap.
- **D2c** (DEC-27, DEC-30; `linear_cfr`). Ideal per-element designs that aim 0 to 12 dB above the target give the
  precoder shape. The pulse-shaped signal of each element is clipped at a level between −12 and 6 dB relative to
  its root-mean-square amplitude, or not at all, and filtered to the occupied band, repeatedly; the mean drive is
  searched (no element above 10 dB). A point is admissible if the matched-filter SINDR meets the target and the
  *measured* waveform meets every rule of the case (leakage ratio, mask, error-vector magnitude) and the DC cap.
  The points are ranked by in-band illumination on one block of 1024 symbols; the best one that is also
  admissible on a second, independent block is kept and reported from that block. This design exists at waveform
  level only. Its signal without clipping is a design of the kind of D2, so the *family* of D2c also holds the D2
  designs (DEC-44). The search does not make use of this; the front does (below). Taken alone the search is
  weaker than that of D2 at low targets: its margins end at 12 dB, while D2 uses 14.3 dB at the lowest target of
  the main S-band case and 15.1 dB with a reference back-off of 3 dB, and a candidate has to pass on two blocks
  of 1024 symbols. D2c has not been searched again with a longer range of margins or with D2 as a candidate.
- **D3.** Augmented Lagrangian over `W`, quasi-Newton inner solver, gradients by automatic differentiation
  through Section 3.3. Started from the D2 point and from scaled D1c solutions; the best result the common
  evaluator accepts is kept. The calibrated D2 of the same operating point meets every requirement of D3 and is a
  candidate too: the record says whether it was taken (DEC-39). For the starts of the last design made, the
  record says whether the solver and the evaluator accepted each.
- **D4.** Augmented Lagrangian over the phases, started from the phases of a D1c solution or from an earlier design
  of the same point; three blocks of 256 symbols per operating point (192 for the 16 x 16 array; block length and
  number of blocks are checked in E5). It needs all user symbols of a block in advance and one non-convex solve
  per block; it is an upper reference for symbol-level transmission, not a real-time scheme.
- **Amplitude of D4** (DEC-38, DEC-39, DEC-41; `_constant_envelope`). Close to saturation the shaped envelope can
  give more error than the rule allows whatever the phases are. The full amplitude (`a_out`, or the DC cap if
  that is smaller) is tried first; if it has no admissible design, 0.9 and then 0.8 times it are tried until one
  has. The search stops before the next lower amplitude if no design converged or came close to the target at the
  last one, because less power cannot help there. The range between the first of these amplitudes with an
  admissible design and the one above it is then halved twice. Reported is the admissible design with the largest
  symbol-rate illumination among those of *all* amplitudes tried, the larger amplitude if two are equal; it need
  not be the one with the largest amplitude. The record holds the factor of the reported design and the
  resolution, which is the distance between the largest amplitude with an admissible design and the next larger
  one tried (0.025 of the full amplitude, about 0.2 dB). *Limits of this search* (DEC-45): lower amplitudes are
  tried only when the full amplitude has no admissible design, so a record at full amplitude need not be the
  brightest that the search could find. The stored resolution belongs to the largest admissible amplitude, not to
  the reported design: in the main Ku-band case at −4.56 dB the reported factor is 0.9, the next larger one tried
  is 0.95, 0.47 dB away, and 0.9 is the lowest amplitude tried although the illumination still rose towards it.
- **Calibration of D2, D3 and D4 on pulse-shaped values** (DEC-37 to DEC-40; `_Calibration`). The designs know
  symbol-rate values only. For D2 and D3 these read worse than the measured ones, because part of the distortion
  falls outside the matched filter; for D4 they read better, because its envelope is constant at the symbol
  instants only. Two knobs are therefore set for every operating point and every DC cap: the SINDR a design aims
  at and its limit on the symbol-rate error-vector magnitude. The first design aims at the target without a
  limit; the limit is introduced when a design measures above the rule. After each design both knobs are moved by
  what was measured, with bracketing.
  - *Admissible* is a design that, as measured after pulse shaping, reaches the target at every user within the
    tolerance below and does not exceed the error-vector magnitude of the rule, within the drive and DC caps. For
    D4 the measurement is over all its blocks together; whether its solver met its own knobs is stored and steers
    the search but does not decide.
  - The search ends with an admissible design that measures at most 0.1 dB above the target and, where the limit
    acts, at most 3 % below the rule, three designs after the first admissible one, after ten designs (for D4 ten
    per amplitude, four at each halved amplitude), or when no useful step is left; up to two more designs may
    then be made to find the reason of a failure. A window counts only where its knob acts. Kept is the
    admissible design with the largest symbol-rate illumination.
  - The calibration also runs without the error-vector rule; it then sets the SINDR aim alone.
  - "Infeasible" means that no admissible design was found within this budget. The record names the reason
    (error-vector magnitude rule, or SINDR target after pulse shaping) if some design came close enough to tell,
    and none otherwise. Where the bound D1c has no design, D2 to D4 are not tried and the record says so.
- **Acceptance.** One tolerance for all: achieved SINDR at least the target within a relative `2e-3`; none on the
  error-vector magnitude. D2 and D3 are judged on their calibration block, D4 on its designed blocks, D2c on its
  second block. D3 aims at three quarters of this tolerance below its SINDR aim, because the search of D2 ends
  there as well (DEC-30). The symbol-rate SINDR of a calibrated D2 or D3 can lie below the target, that of D4
  above.
- **Bounds.** `D1` (every element at saturation) bounds everything. `D1c` is D1 at the largest output power that
  the drive limits allow to either signal family (the constant envelope's) and bounds D2, D3 and D4. `D1g` is D1
  at the largest output power of a Gaussian signal at its drive cap and bounds D2 and D3 (Proposition 1 applied
  to that family). At equal symbol-rate SINDR the distance of a Gaussian design from `D1g` is therefore an upper
  limit on what any amplifier-aware optimisation of a Gaussian linear precoder can add; for a calibrated D2 the
  bound is to be taken at the symbol-rate SINDR it really has (see the end of this item). No bound is proven for
  D2c other than `D1`. The bounds know neither the error-vector rule nor pulse shaping. Where that rule binds
  they are loose, above all in the Ku-band case, and a gap to them is no measure of what is left to gain. They
  hold for symbol-rate values: a design whose own symbol-rate SINDR lies below the target is covered by the bound
  at that lower SINDR, and the consistency check of the report compares it there.
- **Reading a front** (DEC-41, DEC-42, DEC-44; `post.fronts.sources`, `front_origin` and `_series` in
  `scripts/c3_report.py`). A design made for a higher target serves every lower one, and where the error-vector
  rule binds it can illuminate more, because a larger wanted signal lowers the relative error. The front thus
  answers "the most illumination with *at least* this SINDR". Nothing is computed anew; the choice is made among
  stored records.
  1. *Choice.* At each target the fronts of D2, D2c, D3 and D4, and of each of their DC-capped variants by the
     records of the same cap, take the admissible stored design with the largest measured in-band illumination
     among those made for this and all higher targets. Admissible is meant as in the calibration: the design
     reaches its own SINDR target and keeps the error-vector rule, both as measured. The leakage and mask
     readings are judged apart (Section 3.2).
  2. *Family of D2c.* The front of D2c also takes the admissible D2 design of the same DC cap, made for this or a
     higher target, if it illuminates more than what the front has so far and if its reported block meets the
     leakage ratio and the mask, which the search of D2c enforces there. At every target D2c is therefore read no
     lower than such a D2 design. The curves can still cross slightly, because a D2 design whose block reads
     short is left out and because the points sit at different rates: after pulse shaping D2c lies at most
     0.08 dB below D2 at equal rate in the ten fronts with D2c. At the same target it reads 0.02 to 0.15 dB below D2
     at five targets, where the D2 design is left out because its block reads short of the leakage ratio (DEC-46).
  3. *Nothing is read lower than it was computed.* A design that misses stays at its own target with its marks
     unless an admissible one from above illuminates more. A target without a feasible design of its own gets no
     point from above.
  4. *Rate.* A point sits at the rate of the design made for the target, or at that of the design taken if that
     is lower, so that the design drawn reaches the rate it is drawn at.
  5. *Start.* A design serves every rate below its own. If the stored points start later, the front therefore
     gets a first point at the rate asked for at the lowest target of the case, `log2(1 + gamma)`, with the
     admissible design that illuminates most; without an admissible design nothing is added. This matters for D2,
     whose designs exceed low targets: in the main S-band case those for the four lowest targets all give about
     0.89 bit/s/Hz. The time-sharing check uses the front as read by items 1 to 4, without this added start.
  6. *Not read this way:* the bounds, the tables of each case (every design as computed) and the detection
     report, which compares designs made for the *same* SINDR target (DEC-43). The two reports can therefore show
     different D4 designs at low targets.
- **Comparing two fronts** (`_gap`). The difference in illumination is taken at equal minimum user rate, both
  fronts being interpolated linearly in (rate, dB). "Low" is the lowest common rate, which for D2, D2c, D3 and D4
  is the lowest rate asked for (up to the scatter of the measured rate); "end" is the last rate that both reach
  with stored points, "middle" the midpoint between them. "After pulse shaping" both rate and illumination are
  those of the pulse-shaped evaluation of the reported block; otherwise both are symbol-rate values.
- **Seed and block scatter** (DEC-45). Every case is stored for one seed (20261222); it was not exchanged after
  the check below, because that would be a selection.
  - *D4* is the design of a given set of symbols, so its illumination changes with the seed. After pulse shaping
    it ranged over 0.22 dB in both main cases at the designs which the fronts take at their low end (made for
    −5.79 dB in S band and 2.44 dB in Ku band; four seeds) and over 0.34 dB (S band) and 0.39 dB (Ku band)
    between the designs made for the lowest target itself (three seeds). There the seed acts mostly as a common offset
    of a front, so the points of a front do not average it out. After pulse shaping the stored seed gave the
    lowest value of those run (in S band at −5.79 dB by less than 0.01 dB).
  - *D3* hardly moves with the seed as a design (0.02 dB at symbol rate). Its pulse-shaped value moves with the
    one reported block: standard deviation 0.04 to 0.05 dB over 40 blocks, checked for the design made for the
    lowest target of each main case. The stored block lies on the low side of these.
  - For D4 − D3 after pulse shaping at the lowest common rate this means: the sign and the rough size of the
    stored values (+0.53 dB in the main S-band case, +0.40 dB in the main Ku-band case) held for the three seeds
    with which both designs were made (at least +0.53 to +0.65 dB and +0.40 to +0.53 dB), the second decimal does
    not.
  - *Limits.* Few seeds and the two main cases only. Above the low end only D4 was made again, with three seeds, in the
    alphabet check of DEC-48 and DEC-53. At the compared targets above 0 dB the illumination after pulse shaping of the
    design that a front takes ranged over 0.07 to 0.16 dB (S band) and 0.05 to 0.21 dB (Ku band). At 4.44 dB in Ku band
    the designs made for that target ranged over 0.37 dB; for two of the three seeds a front takes a design made for a
    higher target there. At −2.79 and −0.29 dB in S band the range was 0.19 and 0.17 dB. For the other cases, the
    DC-capped designs and D2c no spread was determined. The runs of DEC-45 are not stored in the repository; those of
    the alphabet check are (`results/c3/alphabet/alphabet.json`). The 0.5 dB rule of the detection report is of the size
    of the seed spread of D4 at low targets.
- **Equal DC power has two meanings**, reported side by side, neither as the main one (DEC-32, K3).
  1. *Given amplifiers.* The same array under a cap on the DC load of Section 3.2. The caps (0.60 and 0.45) are
     constraints of D2 and D3 on the symbol-rate DC load and of D2c on the measured one; for D4 the cap is the
     largest amplitude, since its symbol-rate DC load equals its amplitude. After pulse shaping D4 draws 4 to 5 %
     less than its cap, because its envelope then fluctuates (0.570 and 0.431 in both main cases).
  2. *Amplifiers resized for the waveform.* `P_sat` of design `a` is multiplied by `rho = L_b / L_a`, `L_b` being
     the DC load of `b` at the rate compared and `L_a` that of the point of `a` which reaches this rate once
     resized, so that both draw the same power there. Illumination and user SINDR of `a` are both multiplied by
     `rho` (for the SINDR this holds if receiver noise dominates), the rate is computed again and the fronts are
     compared at equal rate (`_resized_gap` in `scripts/c3_report.py`). Illumination divided by DC load at equal
     rate is reported next to it; it leaves out that smaller amplifiers also lower the user SINDR.
- **Time sharing** between operating points is not a design here. The report states, for every front, how far
  the upper concave hull of the front and of a sensing-only slot lies above the front.

**Proposition 1 (upper bound).** Take any scheme whose outputs satisfy `E|y_n|^2 <= P` and write
`h_k^H y = c_k s_k + e_k` as in Section 3.4, with unit-power, mutually uncorrelated user symbols. With
`v_k = E[y s_k^*]`: `R_y - sum_k v_k v_k^H >= 0`, `[R_y]_nn <= P`, the SINR of the ideal-amplifier model at
`(R_y, v_k v_k^H)` equals `SINDR_k`, and its illumination equals `a_t^H R_y a_t`. Hence D1 with per-element
limit `P` bounds the scheme from above at the same targets. With `P = P_sat` this is D1; with
`P = P_out,max`, the largest mean output power the drive limits allow (Gaussian drive at its cap, or `a_out^2`),
it is D1c. The bound is not claimed to be achievable: it ignores the shape of the amplifier characteristic.
The D4 metric with a fixed real scaling is never above the regression SINDR, so the bound covers it.

**Dual certificate for D0/D1.** With multipliers `nu_t >= 0` (gain), `lambda_k >= 0` (SINR) and `mu_n >= 0`
(power), the dual is `min P sum_n mu_n - sum_k lambda_k` subject to `sum_t nu_t = 1`,
`M_s = D(mu) - A(nu) + sum_j lambda_j h_j h_j^H >= 0` and
`M_k = M_s - (1 + 1/gamma_k) lambda_k h_k h_k^H >= 0`. Multipliers fitted to a factorised solution and shifted
to feasibility give an upper bound without a semidefinite solver (weak duality holds for any precoder).

## 5. Verification ladder (each step is a test in `tests/test_satisac_*.py`)

1. Amplifier statistics: closed forms (third-order polynomial, soft limiter, hard limiter for all orders of
   the series), Monte Carlo of the Rapp amplifier at drives from −8 dB to 10 dB above saturation; mean
   envelope against closed form and Monte Carlo.
2. Evaluator: analytical SINDR and illumination against a time-domain simulation.
3. Convex designs: factorised solver against the semidefinite program and the dual certificate; a poor
   precoder still yields a valid bound.
4. Proposition 1 holds numerically (equivalent linear model of constant-envelope blocks; ordering
   D2, D3, D4 <= D1c <= D1 <= D0 at every tested point).
5. Limiting cases: one beam (D0, D1, D4); infeasible targets reported as such.
6. Drive compensation: the linear part after the amplifiers equals the design.
7. Waveform: Nyquist property of the filter pair; a linear amplifier reproduces the symbol-rate metrics; the
   leakage ratio and the mask margin on signals of known spectrum; the leakage ratio falls with the drive; the
   compliant drive meets the rules; the error-vector magnitude of a stream and of an array; clipping and
   filtering lowers the peak and keeps the signal in the channel.
8. Constant envelope: blocks share the receiver scaling; pooled SINDR at least the worst block.
9. Calibration: it ends with an admissible design if one exists on test problems and never returns one that is not;
   the amplitude search of D4 reports the design that illuminates most; the calibrated D2 is a candidate of D3.
10. Front reading: nothing is taken from a lower target, nothing is read lower than computed, the admissible
    values do not rise with the target, the front of D2c also takes D2 designs, and a front starts at the rate
    asked for at the lowest target, with an admissible design only.
11. Scenarios: 3GPP powers, symbol rates and occupancy; the Ku-band case against a hand link budget.
12. A mutation trial (`scripts/c3_mutation_trial.py`, 154 deliberate errors, those of the bench code included)
    checks that the tests notice errors. The complete list was run on the present code on 24 Dec 2026, with 154 of
    154 caught; `VALIDATION.md`, Section 5, records the runs and what the trial does not cover.

## 6. Experiments (`scripts/c3_experiments.py`, report in `results/c3/RESULTS.md`)

- E1 (B1): loss D0 -> D1 against user–user and user–target separation, with certified intervals.
- E2 (RQ2, RQ3): fronts of all designs for the reference scenarios under the emission rules, symbol-rate and
  pulse-shaped; the S-band cases `s8_nadir` and `s8_fixed` also without any emission rule; variants (amplifier
  model in both bands; number of users, array size and reference back-off in S band). 14 fronts. D2c is added to
  the 8 x 8, four-user cases except `s8_mid`.
- E2, 16QAM sensitivity (DEC-36, DEC-45): the fronts of the two main cases, `s8_nadir_p2_k4` and `k8_vsat_p2_k4`,
  once more with an error-vector magnitude of at most 12.5 % (`--evm-rule 16qam`), stored apart in
  `results/c3/data_evm16qam/`. Same code, seed, SINDR targets, drive caps and DC caps as the main run. Run were
  the bounds D0, D1, D1c and D1g and the designs D2, D3 and D4 with their DC-capped variants; D2c was not run, so
  nothing is known about clipping under this limit. No other case was run. `scripts/c3_report.py` compares them with
  the main fronts in the section "Sensitivity to the modulation-quality limit (16QAM, 12.5 %)" of
  `results/c3/RESULTS.md` (DEC-46).
- E2b: all designs at fixed targets of the main S-band case while the leakage limit is swept from 16 to 35 dB, with
  the other two rules unchanged, and without any emission rule.
- E3 (RQ2c): pattern of linear part and distortion; sensing direction on and off an intermodulation direction.
- E4 (RQ3): fronts under DC caps (`s8_nadir`, `s8_fixed`, `k8_vsat`; `s = 2`).
- E5: series truncation; analytical model against time domain with Gaussian and finite alphabets; pulse
  shaping; block length, number of blocks and alphabet for D4, with the knobs at which its calibration ended; the
  two ways of driving D2.
- Detection comparison on the stored designs (`scripts/c3_detection.py`, report in `results/c3/detection/`),
  specified in `DETECTION_MODEL.md`.
- Alphabet check (DEC-48, DEC-53; `scripts/c3_alphabet_check.py`, report in `results/c3/alphabet/ALPHABET.md`): all 12
  targets of both main cases, three seeds each, QPSK in place of Gaussian user symbols. D3 and D4 are compared at 11
  targets in S band and 10 in Ku band; at 7.01 dB (S) and at 10.94 and 11.44 dB (Ku) the stored fronts have no D3. D4
  is made again by the function behind the stored fronts; D2 and D3 are driven by QPSK streams, unchanged and
  calibrated again; D3 is also searched again at five targets of Ku band. At one of these, 7.44 dB, the search was
  extended after a first look at the result; this favours D3 and changed no other target. With Gaussian symbols the
  same route reproduces the stored records within 2e-5 dB. The stored fronts are not changed by it.

## 7. Scenarios and parameters (details and sources in `docs/c3/PARAMETERS.md`)

3GPP defines no satellite array geometry and no satellite amplifier model. The mapping from the 3GPP beam
parameters to an array is ours and is labelled as an assumption.

- **Two main cases** (DEC-32, DEC-35), both LEO at 600 km, 8 x 8 elements, `s = 2`, `K = 4` users on a hexagonal
  grid 1.5 beamwidths apart, one sensing direction, cell centre at 85 degrees elevation:

  | | S band, `s8_nadir` | Ku band, `k8_vsat` |
  |---|---|---|
  | carrier; channel bandwidth | 2 GHz; 20 MHz | 11 GHz; 100 MHz |
  | occupied band; occupancy | 19.08 MHz; 0.954 | 98.28 MHz; 0.9828 |
  | symbol rate | 15.264 MHz | 78.624 MHz |
  | EIRP density | 28 dBW/MHz (TR 38.821, Set-2) | 7 dBW/MHz (TR 38.863) |
  | terminal | handheld, 0 dBi, 7 dB, 290 K, no margins | 60 cm dish, 34.3 dBi, 2.5 dB, 150 K |
  | `P_sat` per element | 3.10 W | 0.123 W |
  | full-beam SNR | 16.5 dB | 20.7 dB |
  | leakage ratio; mask; error-vector magnitude | 24 dB; yes; 17.5 % | 16 dB; yes; 17.5 % |

- **Bandwidth convention** (DEC-35; `scenarios.Payload`). The radiated power is the 3GPP EIRP density times the
  channel bandwidth. The single-carrier signal fills the transmission bandwidth configuration of the channel (TS
  38.108 Table 5.3.2-1), so that symbol rate = occupied band / (1 + roll-off). User noise is taken over the
  symbol rate: SNRs are per symbol, 1.17 dB (S band) and 1.04 dB (Ku band) above the ratio over the channel. The
  leakage filters are as wide as the occupied band and one channel bandwidth apart. With a fixed EIRP density and
  occupancy the bandwidth changes powers in watts and no SNR.
- `P_sat` per element (`Payload.p_sat_w`): the per-element power that reproduces the 3GPP EIRP with one beam,
  times a reference back-off of 5 dB. The 5 dB figure appears only in the Set-1 table of TR 38.821, bracketed,
  and does not say whether it is input or output back-off; applying it to every payload here is our assumption
  (DEC-32, K6). The main S-band case is repeated at 3 and 7 dB. The 3GPP EIRP is per beam; here `K` users and the
  sensing streams share the array.
- The Ku-band payload is the same half-wavelength array scaled to the 3GPP EIRP density. It has 23.0 dBi where
  the 3GPP satellite has 38.5 dBi: it stands in for that satellite and is not that satellite. The antenna
  temperature of 150 K is the value of TR 38.821 for a Ka-band dish terminal (assumption).
- **Other S-band cases**, with the rules and the carrier of the main one: `s8_mid` (handheld, 50 degrees elevation,
  with the 3GPP link margins of 5.27 dB, which 3GPP defines for 30 degrees; full-beam SNR 8.2 dB), `s8_fixed` (10 dBi
  terminal, an assumption; 26.5 dB; the high-SNR case), `s16_nadir` (16 x 16 elements anchored on Set-1, 34 dBW/MHz,
  0.77 W per element; 22.9 dB). The full-beam SNR is what one user would see with the whole array at saturation; with
  four users sharing the power it is 6 dB lower per user (2.2, 20.5 and 16.9 dB; main cases 10.5 and 14.7 dB).
- SINDR targets are set relative to what the amplifier-limited designs can reach in each case (S band: the largest
  common SINDR of D2, D3 and D4; Ku band: that of the bound D1c). That largest SINDR is computed without the
  error-vector rule and without calibration (`max_min`), so that the highest targets can turn out infeasible.
- Echo budget: reported in `PARAMETERS.md`, not optimised. An FDD payload has no receiver in the downlink
  band, so a monostatic echo is not assumed anywhere.

## 8. Limitations (to be stated with every result)

- The designs are made at one sample per symbol. The leakage ratio and the mask act through a per-element drive
  cap derived from a single-element signal, and are then measured, not constrained, on the array signal; short
  readings are stated with their cost (Section 3.2). In the main Ku-band case the seven reported designs of D4
  without a DC cap at the full amplitude `a_out` all read below the mask, by 0.11 to 0.35 dB; removing this would
  cost at most 0.05 dB of output power on the test signal. Designs at a lower amplitude or under a DC cap keep a
  margin. DEC-45 attributes the common sign to the reading (Section 3.2) and not to excess emission: at one
  target (5.94 dB), over twelve symbol draws, the design does not lie above the expected spectrum of the test
  signal (mean −0.04 dB, 95 % interval −0.22 to +0.16 dB, so that a small excess is not excluded). Single blocks
  of eleven other draws read between 2.0 dB below and 0.1 dB above the mask, ten of them below; removing the
  shortfall would cost up to 0.28 dB of output power.
- The three rules are models of the standard's requirements, not conformance tests: single carrier instead of
  CP-OFDM, rated power taken as the actual power, Gaussian symbols under a limit defined per modulation. The
  error-vector magnitude counts interference between users for D4 and not for the linear designs.
- D4 is searched on a grid of amplitudes and within a budget of designs, and lower amplitudes are tried only if
  the full one fails, so that a stored D4 value is a lower estimate of what the family reaches (Section 4). In
  the main Ku-band case the design made for 5.94 dB illuminates 0.18 dB more than the one made for 4.44 dB, both
  at full amplitude; the front takes the former. Close to the end of a front a direct design was found to reach
  0.1 to 0.15 dB more in one checked case (DEC-41).
- Results hold for one seed. The spread of D3 over symbol blocks is known at the low end of the two main fronts only,
  that of D4 over seeds at the compared targets of these two fronts, with three seeds (Section 4).
- The search of D2c is weaker than that of D2 at low targets (Section 4). The front makes up for this only with
  D2 designs, not with better clipped ones.
- The 16QAM limit was run for the two main fronts only, without D2c (Section 6).
- "Sensing" means illumination of a known direction. The receiver, its reference, the direct path and stationary
  clutter are modelled only in the detection model, with the limits stated there; no design uses it.
- Memoryless, identical amplifiers; no failures or calibration errors; no predistortion model beyond the
  soft limiter; DC law and `P_sat` mapping are assumptions.
- Gaussian codebooks and a distortion-as-noise receiver for the linear designs; the constant-envelope design
  uses Gaussian symbols too (orthogonalised within a block), needs non-causal block knowledge and a per-block
  solve.
- The user symbols are Gaussian, the error-vector limit of 17.5 % is that of QPSK. Finite alphabets were checked at two
  operating points of the main S-band case (E5) and, for QPSK, in the two main cases, at 11 targets in S band and 10 in
  Ku band (DEC-48, DEC-53). There the order of D3 and D4 in detection by a ground receiver that knows the user data only
  and has no reference antenna depends on the alphabet. For QPSK the best variant of D3 tried that meets the SINDR
  target and the rule is taken, and a lead counts from 0.5 dB. With 0 dBi towards the satellite D3 leads in the S-band
  case at all 11 targets with Gaussian symbols and at none with QPSK (at 3.21 and 4.21 dB D4 is ahead by only 0.2 to 0.3
  dB, so the two are not told apart); with 10 dBi it leads with QPSK at the six targets from 1.71 dB up and at none of
  the five below. In Ku band it leads at the lowest target with Gaussian symbols and at none with QPSK. The illumination
  of D4 over D3 at equal SINDR target changes too (S band −0.2 to +2.5 dB with Gaussian symbols, +0.8 to +2.1 dB with
  QPSK and the variant of D3 that illuminates most; Ku band −0.6 to +2.0 dB and −0.5 to +0.7 dB). The other 12 fronts,
  D2c, 16QAM symbols and a D3 designed for QPSK from the start are not covered. The rate `log2(1 + SINDR)` is not the
  rate QPSK carries, which is at most 2 bit per symbol. A multi-carrier signal has nearly Gaussian time samples, so the
  QPSK values do not carry over to it.
- No time sharing or beam hopping as a competing scheme (the hull check of Section 4 is the only statement).
- DC caps are applied under the envelope law only. The comparison at equal DC power has the two forms of Section 4,
  which can differ in sign; both are reported and neither models a real amplifier line-up. The resized form
  assumes links limited by receiver noise.
- "Infeasible" means that the search found no admissible point within its budget; except where the bound `D1g` or
  `D1c` is itself infeasible, this is not certified.
- Perfect channel knowledge, line of sight, one satellite, single carrier.
- D3 and D4 are stationary points of non-convex problems, bracketed from above by D1c (D3 by
  the tighter D1g); neither bound knows the error-vector rule.

## 9. Nearest works (provisional; read levels and verification status in `docs/c3/LITERATURE.md`)

Communication-only satellite precoding with non-linear amplifiers: You et al. 2022 (LEO, third-order
polynomial), Qureshi et al. 2026 (LEO, per-element modified Rapp), Liu et al. 2020 (multibeam satellite,
Saleh model in the loop), Xiao et al. 2024 (title only, unread). LEO array weights under constant-modulus
constraints: arXiv 2403.07435 (abstract). Terrestrial distortion-aware ISAC: Zhang et al. 2026 (includes a
sensing term with distortion), Xiu et al. 2025, Sharma et al. 2026. Per-antenna ISAC: X. Liu et al. 2020;
satellite per-feed: Yin and Clerckx 2022. Constant-envelope precoding: Mohammed and Larsson 2013 (achievable
rates), Mollén et al. 2016 (consumed power against linear precoding, terrestrial), R. Liu et al. 2021 and
Wu 2025 (ISAC), Tsinos et al. 2020 and Spano et al. 2018 (satellite, abstracts only). Distortion as
illumination: Dong and Akan 2026, a letter on single-antenna monostatic OFDM; their separate paper on
inter-satellite THz links assumes a constant envelope and a scalar distortion ratio.

## 10. Changes

- v1.2 against v1.1 (DEC-30, DEC-32 to DEC-50): two main cases, S band 20 MHz and Ku band 100 MHz, in place of S
  band 30 MHz; one bandwidth convention with SNRs per symbol and the leakage filters of the standard; emission
  mask and error-vector magnitude as rules next to the leakage ratio; D2, D3 and D4 calibrated on pulse-shaped
  values; the amplitude of D4 searched and its design chosen by illumination; the calibrated D2 a candidate of
  D3; D2c searched more widely, under all rules, and reported from a second block; rules for judging emission
  readings and for reading fronts (start at the lowest rate asked for, D2 designs in the family of D2c); seed and
  block scatter stated; 16QAM sensitivity; check with QPSK user symbols; equal DC power with resized amplifiers computed at the resized
  operating point; detection model referred to; quadrature error of the soft limiter corrected.
- v1.1 against v1.0 (DEC-27): baseline D2c (clipping and filtering) added; D2 searched continuously; bound
  `D1g` for the Gaussian designs added; one acceptance tolerance; statements
  corrected after a comparison of v1.0 with the code and the sources (B1 loss, acceptance tolerances,
  block length of the large array, quadrature accuracy, filter span, test coverage, scope of the 24 dB table,
  the two papers of Dong and Akan); limitations extended.

- v1.0 against v0.2 (DEC-26): D2 output-referred; drive limits from the leakage limit; envelope DC law;
  constant-envelope blocks with a shared real receiver scaling and pooled evaluation; D1c bound; pulse-shaped
  evaluation of every point; one statistics setting and one acceptance rule; dual stated completely;
  statements on the bound, the rate metric, the truncation and the intermodulation directions corrected;
  scenarios as implemented; S3 dropped.
- v0.2 against v0.1 (DEC-25): per-element question demoted to a baseline; RQ2 moved to the ISAC side; RQ3 made
  the headline; one communication metric; upper bound and dual certificate added.
