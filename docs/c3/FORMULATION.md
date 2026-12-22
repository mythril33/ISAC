# C3 — Payload-aware ISAC transmit design for LEO satellites: formulation (v1.1)

Status: v1.1, 22 Dec 2026. Written after the literature deep-read (`docs/c3/literature/`), after three
reviewers attacked v0.1/v0.2 (`docs/c3/review/`, answers in `docs/c3/REVIEW_RESPONSE.md`) and with the code in
`src/satisac` implementing every item below unless marked *not implemented*. Decision record: DEC-25, DEC-26,
DEC-27. Results: `results/c3/RESULTS.md` (generated) and `results/c3/RESULTS_NOTES.md` (interpretation).

Every novelty statement is provisional: the literature notes rest on two search interfaces, most works were
read in part or at abstract level, and the candidate has not yet read the nearest works in full.

## 1. Problem in one paragraph

A LEO direct-radiating array has one solid-state amplifier per element. Each amplifier saturates at its own
power `P_sat`, must work close to saturation to be power efficient, and may not be driven harder than the
out-of-band emission limit allows. Satellite ISAC precoder designs almost always assume one total-power budget
and ideal amplifiers. For communication alone, per-element non-linear amplifiers are already modelled and
designed for (Section 9). What was not found is the ISAC case for a LEO downlink array: how the amplifiers and
the emission limit change the trade-off between user rate and illumination of a sensing direction, whether a
design that knows the amplifier model gains anything over a well-driven design that does not, and whether
constant-envelope transmission near saturation beats backed-off linear precoding at equal hardware and at
equal DC power.

## 2. Questions

- **B1 (baseline) — per-element power.** Where does a per-element power limit cost anything against a
  total-power budget? Reported as a map; not claimed as a contribution (for line-of-sight beams the loss is
  small when the beams are a beamwidth or more apart and grows when they are closer; numbers in the results).
- **RQ2 — non-linearity and drive level.** With a saturating amplifier per element and Gaussian signalling:
  (a) how far is a distortion-unaware design with the best back-off from the upper bound;
  (b) how much does a design with the amplifier model in the loop recover, and under which drive limit;
  (c) where is the distortion radiated relative to users and sensing direction.
- **RQ3 (headline) — constant envelope against backed-off linear precoding.** At equal saturation power and
  at equal DC power, for which rate targets and emission limits does constant-envelope block transmission give
  a larger rate–illumination region than Gaussian linear precoding through the same amplifiers, does the
  answer survive pulse shaping, and does it survive when the linear design is given crest-factor reduction
  (clipping and filtering)?

Deliverables: fronts (minimum user rate against illumination) of all designs under one hardware model, with a
certified upper bound; the same after pulse shaping with the measured leakage ratio; tested open code.

## 3. System model

### 3.1 Array, users, sensing directions

- Uniform planar array, `N = Nx Ny` elements, half-wavelength spacing. Directions are direction cosines
  `u = (ux, uy)` in the array frame (boresight = nadir). Steering vector `a(u)` with unit-modulus entries.
  Element power gain `g_e(u) = pi cos(theta)` (assumption; valid for half-wavelength spacing only).
- `K` single-antenna users in line of sight, delay and Doppler pre-compensated per user:
  `r_k = h_k^H y + n_k`, `h_k = sqrt(g_k) a(u_k)`.
- Normalisation, enforced in code: powers in units of `P_sat`, drives in units of the saturation input power,
  receiver noise power one. `g_k` is the signal-to-noise ratio user `k` would see if one element alone radiated
  `P_sat`; a coherent beam of all elements at saturation gives `N^2 g_k` ("full-beam SNR").
- `T` sensing directions `u_t`, assumed known. The field in direction `u` is proportional to `a(u)^H y`.
- Sensing streams are not cancelled at the users (the conservative receiver).

### 3.2 Amplifiers, drive limits, DC power

Every element has the same memoryless amplifier `y = x G(|x|^2)`.

- Rapp model: `|y| = r / (1 + r^{2s})^{1/(2s)}` with smoothness `s` (`p` in the code). Main case `s = 2`
  (unsourced), variant `s = 3` (a 3GPP precedent exists for a terrestrial base station with predistortion,
  R1-167297; using it near saturation is an extrapolation), and the soft limiter (`s -> inf`, the ideally
  predistorted amplifier).
- Drive of element `n`: `p_n = E|x_n|^2`. Output back-off `OBO = -10 log10 (mean_n E|y_n|^2)`.
- **Drive limits.** The reference limit comes from the out-of-band emission: a pulse-shaped signal
  (root-raised cosine, roll-off 0.25) through the amplifier must keep an adjacent-channel leakage ratio of at
  least 24 dB (TS 38.108 Table 6.6.3.2-2, LEO class, read in the specification text; our measurement uses the
  occupied band and its two neighbours of equal width, an approximation of the 3GPP definition). The table
  covers channel bandwidths of 3 to 20 MHz; applying 24 dB to the 30 MHz carrier of the scenario is an
  extrapolation. The out-of-band emission mask of the same specification (clause 6.6.4) is not modelled.
  If every element meets the ratio, so does the total radiated power. This gives
  - a cap on the mean drive of an element that carries a Gaussian signal (D2, D3): −1.52 dB for `s = 2`;
  - the drive, hence the output amplitude `a_out`, of the constant-envelope design (D4): output back-off
    1.08 dB for `s = 2`, because a low-peak signal may be driven harder.
  The idealised alternative "no emission limit" allows 10 dB of overdrive and is reported separately.
- **DC power** (class-B law, a model): the supply current follows the output envelope, so
  `P_dc,n = sqrt(P_sat) E|y_n| / eta_max`. "DC load" is the mean over the elements of `E|y_n| / sqrt(P_sat)`
  (1 = every element saturated). No quiescent current, thermal limit or duty cycle is modelled. The
  mean-power law `sqrt(P_sat E|y_n|^2)` used in part of the literature is
  reported alongside; it overstates the DC power of a Gaussian signal by 13 % at low drive and by 6 % at a
  mean drive equal to the saturation input power.

### 3.3 Linear precoding with Gaussian streams: statistics after the amplifiers

`x = W s`, `W` of size `N x (K + M)`, `s ~ CN(0, I)`; the first `K` columns carry the users, the other `M` are
sensing streams (`M = 2` in every experiment; whether the designs use them is reported, not assumed). `R_x = W W^H`, `rho_mn = [R_x]_mn / sqrt(p_m p_n)`. For jointly circular Gaussian inputs and a
memoryless phase-covariant amplifier (generalised-Laguerre expansion)

    E[y_m y_n^*] = sum_{q >= 0} alpha_q(p_m) alpha_q(p_n)^* rho_mn |rho_mn|^{2q},
    alpha_q(p)   = sqrt(p / (q+1)) * int_0^inf t e^{-t} G(p t) L_q^{(1)}(t) dt .

- `q = 0` is the Bussgang part: `y = B x + d`, `b_n = alpha_0(p_n) / sqrt(p_n)`, `R_y = B R_x B^H + C_d`.
- The series is truncated at `q_max = 16` (96-point Gauss–Laguerre quadrature), the same setting for design
  and evaluation. The missing output power, known per element to quadrature accuracy (the 96-point rule is
  accurate for the smooth Rapp curve; for the soft limiter, which has a kink, the error is about 2e-3 of the
  saturation power), is added to the diagonal of `C_d`, i.e. treated as spatially white. This slightly understates beamformed distortion (optimistic for users,
  pessimistic for illumination); the size is reported in the truncation check.
- The `q = 1` term radiates towards `u_i + u_j - u_k` over all stream triples when the element powers are
  equal, modulo the grating period of the array; for a single beam all distortion follows the beam.
- At one sample per symbol all distortion is counted in band. After pulse shaping part of it falls outside
  the channel; the pulse-shaped evaluation (Section 3.6) measures how much.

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

### 3.5 Sensing metrics

- **S1 (primary): illumination** `G_s = min_t a(u_t)^H R a(u_t)`, reported relative to `N^2 P_sat` (0 dB = one
  coherent beam with every element saturated). Echo power at any receiver and the power flux density on the
  ground are linear in it. Two variants: `R = R_y` (the sensing receiver can reconstruct the distortion;
  designs optimise this one, although only a receiver that knows the transmitted waveform can use the
  distortion part) and `R = B R_x B^H` (it cannot, and the distortion echo is then a disturbance that this
  variant neglects; both values are reported for every point). The trade-off studied is therefore *illumination against rate*; no detection or
  estimation performance is claimed.
- **S2 (secondary, implemented as a metric only):** Cramér–Rao bound for the direction of a point target with
  the same array on receive. It presumes a co-located receiver in the downlink band that an FDD payload does
  not have. Not used in the experiments.
- The pattern of the linear part and of the distortion over the visible region is reported (E3). A separate
  "distortion outside the coverage" metric is *not implemented*: the 3GPP leakage-ratio limit is on total
  radiated power. Regulatory power-flux-density limits on the ground are not modelled (no value was found in
  a source that could be read).

### 3.6 Pulse-shaped evaluation

Every amplifier-limited operating point is evaluated a second time: the symbol block is upsampled by 8,
shaped with a root-raised-cosine filter (roll-off 0.25, 12 symbols on each side), passed through the amplifiers,
received through the matched filter. Reported: matched-filter SINDR, in-band illumination, leakage ratio of
the total radiated power, mean envelope (DC load). The designs D2, D3 and D4 are made at one sample per
symbol; pulse shaping enters through the drive limits and through this evaluation, not through the
optimisation. They are therefore compared at the rate the shaped signal really achieves, not at the target.
The waveform is single-carrier; the 3GPP downlink is CP-OFDM, which is not modelled.

## 4. Designs

| ID | Name | What is optimised | Status |
|---|---|---|---|
| D0 | Total power, ideal amplifiers | `max G_s` s.t. `SINR_k >= gamma`, `tr(R) <= N P_sat` | known problem; global optimum |
| D1 | Per-element power, ideal amplifiers | same with `[R]_nn <= P_sat` | known problem; global optimum; **upper bound** |
| D1c | D1 at the compliant output power | same with `[R]_nn <= P_out,max` | upper bound that respects the drive limits |
| D2 | Distortion-unaware, best back-off | D1 at a reduced limit; drive compensates the gain compression | baseline practice |
| D2c | D2 with clipping and filtering | waveform-level search over precoder shape, clip level and drive | baseline practice; waveform level only |
| D3 | Amplifier in the loop | `max G_s` s.t. `SINDR_k >= gamma`, `p_n <=` drive cap, through Section 3.3 | stationary point |
| D4 | Constant-envelope blocks | `max G_s` s.t. block rate, over the phases of `N x L` blocks of amplitude `a_out` | stationary point |

- **D0** may put more than `P_sat` on an element; it is a reference for B1, not a bound for the hardware.
- **D0/D1** are convex in `(R, R_1..R_K)` and tight (rank-one user covariances). Solved in factorised form by
  the same first-order solver as D3, validated against a semidefinite program at `N = 16` and certified by a
  dual bound at any `N`. Only the inequality form of the per-element limit is implemented.
- **D2.** For a target `gamma`: sweep the output back-off and a design margin (the linear design aims
  `margin` dB above the target). The design gives the wanted output of each element; each element is driven
  so that the linear part of its output equals the design, within the drive cap. Keep the points whose achieved
  SINDR meets the target; report the largest achieved `G_s`. The search is continuous (DEC-27): the margin
  is bisected, the back-off is refined around its best grid value (to about 0.1 dB), and under a DC cap the
  back-off is bisected to the value at which the DC load meets the cap. A naive variant that feeds the design
  to the inputs unchanged is kept for comparison only; it exceeds the drive cap.
- **D2c** (DEC-27). Ideal per-element designs that aim 0.1 to 3 dB above the target give the precoder shape.
  The pulse-shaped signal of each element is clipped at a level between −6 and 6 dB relative to its
  root-mean-square amplitude and filtered to the occupied band, repeatedly; the mean drive is swept. A point
  is admissible if the matched-filter SINDR meets the target and the *measured* leakage ratio meets the limit.
  The admissible point with the largest in-band illumination is kept. This design exists at waveform level
  only and is measured on one block of 1024 symbols.
- **D3.** Augmented Lagrangian over `W`, quasi-Newton inner solver, gradients by automatic differentiation
  through Section 3.3. Started from the D2 point and from scaled D1c solutions; the best result the common
  evaluator accepts is kept. A failed point records whether the solver or the evaluator rejected it.
- **D4.** Augmented Lagrangian over the phases, started from the phases of a D1c solution; three blocks of
  256 symbols per operating point (192 for the 16 x 16 array; block length and number of blocks are checked
  in E5). It needs all user
  symbols of a block in advance and one non-convex solve per block; it is an upper reference for
  symbol-level transmission, not a real-time scheme.
- **Acceptance.** One tolerance for all: achieved SINDR at least the target within a relative `2e-3`. D2 and
  D3 are judged by the same analytical evaluator, D4 on the pooled regression over its blocks, D2c on its
  measured matched-filter SINDR.
- **Bounds.** `D1` (every element at saturation) bounds everything. `D1c` is D1 at the largest output power
  that the drive limits allow to either signal family (the constant envelope's) and bounds D2, D3 and D4.
  `D1g` is D1 at the largest output power of a Gaussian signal at its drive cap and bounds D2 and D3
  (Proposition 1 applied to that family). The distance of D2 from `D1g` is therefore the largest gain that
  any amplifier-aware optimisation of a Gaussian linear precoder can have. No bound is proven for D2c other
  than `D1`.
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
7. Waveform: Nyquist property of the filter pair; a linear amplifier reproduces the symbol-rate metrics;
   the leakage ratio on a signal of known spectrum; it falls with the drive; the compliant drive meets the
   limit; clipping and filtering lowers the peak and keeps the signal in the channel.
8. Constant envelope: blocks share the receiver scaling; pooled SINDR at least the worst block.
9. A mutation trial (`scripts/c3_mutation_trial.py`, 22 deliberate errors) checks that the tests notice
   errors; see `VALIDATION.md`.

## 6. Experiments (`scripts/c3_experiments.py`, report in `results/c3/RESULTS.md`)

- E1 (B1): loss D0 -> D1 against user–user and user–target separation, with certified intervals.
- E2 (RQ2, RQ3): fronts of all designs for the reference scenarios under the leakage limit, symbol-rate and
  pulse-shaped; the same without emission limit; variants (amplifier model, number of users, array size).
  D2c is added to the 8 x 8, four-user cases.
- E2b: all designs at fixed targets while the leakage limit is swept.
- E3 (RQ2c): pattern of linear part and distortion; sensing direction on and off an intermodulation direction.
- E4 (RQ3): fronts under DC caps.
- E5: series truncation; analytical model against time domain with Gaussian and finite alphabets; pulse
  shaping; block length, number of blocks and alphabet for D4; the two ways of driving D2.

## 7. Scenarios and parameters (details and sources in `docs/c3/PARAMETERS.md`)

3GPP defines no satellite array geometry and no satellite amplifier model. The mapping from the 3GPP beam
parameters to an array is ours and is labelled as an assumption.

- LEO at 600 km, S-band downlink (2 GHz), 30 MHz. Array 8 x 8 anchored on TR 38.821 Set-2 (EIRP density
  28 dBW/MHz) and 16 x 16 anchored on Set-1 (34 dBW/MHz).
- `P_sat` per element: the per-element power that reproduces the 3GPP EIRP with one beam, times a reference
  back-off of 5 dB. The 5 dB figure appears only in the Set-1 table of TR 38.821, bracketed, and does not say
  whether it is input or output back-off; applying it to both arrays is our assumption. About 4.65 W (8 x 8)
  and 1.16 W (16 x 16). The 3GPP EIRP is per beam; here `K` users and the sensing streams share the array.
- Reference cases (`K = 4` users on a hexagonal grid 1.5 beamwidths apart, one sensing direction):
  `s8_mid` (handheld, 50 degrees elevation, with the 3GPP margins, which 3GPP defines for 30 degrees;
  full-beam SNR 7.1 dB), `s8_nadir` (handheld, 85 degrees, no margins; 15.3 dB; the main case), `s8_fixed`
  (10 dBi terminal, an assumption; 25.3 dB; the case where distortion can bind), `s16_nadir` (21.8 dB).
  The full-beam SNR is what one user would see with the whole array at saturation; with four users sharing
  the power it is 6 dB lower per user (1.0, 9.3, 19.3 and 15.7 dB).
- SINDR targets are set relative to what the amplifier-limited designs can reach in each case.
- Echo budget: reported in `PARAMETERS.md`, not optimised. An FDD payload has no receiver in the downlink
  band, so a monostatic echo is not assumed anywhere.

## 8. Limitations (to be stated with every result)

- The designs are made at one sample per symbol; the emission limit acts through a per-element drive cap
  derived from a single-element signal, and is then measured, not constrained, on the array signal.
- "Sensing" means illumination of a known direction. No receiver, clutter, range or Doppler processing.
- Memoryless, identical amplifiers; no failures or calibration errors; no predistortion model beyond the
  soft limiter; DC law and `P_sat` mapping are assumptions.
- Gaussian codebooks and a distortion-as-noise receiver for the linear designs; the constant-envelope design
  uses Gaussian symbols too (orthogonalised within a block), needs non-causal block knowledge and a per-block
  solve. Finite alphabets are checked at one case only. No error-vector-magnitude requirement is imposed.
- No time sharing or beam hopping as a competing scheme (the hull check of Section 4 is the only statement).
- DC caps are applied under the envelope law only. The comparison at equal DC power has two forms with
  opposite signs (a cap on amplifiers of fixed size, and illumination per unit DC power, i.e. amplifiers
  resized); both are reported and neither models a real amplifier line-up.
- "Infeasible" means that the solver found no point; except where the bound `D1g` or `D1c` is itself
  infeasible, this is not certified.
- Perfect channel knowledge, line of sight, one satellite, single carrier.
- D3 and D4 are stationary points of non-convex problems, bracketed from above by D1c.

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

- v1.1 against v1.0 (DEC-27): baseline D2c (clipping and filtering) added; D2 searched continuously; bound
  `D1g` for the Gaussian designs added; one acceptance tolerance; statements
  corrected after a second agent compared v1.0 with the code and the sources (B1 loss, acceptance tolerances,
  block length of the large array, quadrature accuracy, filter span, test coverage, scope of the 24 dB table,
  the two papers of Dong and Akan); limitations extended.

- v1.0 against v0.2 (DEC-26): D2 output-referred; drive limits from the leakage limit; envelope DC law;
  constant-envelope blocks with a shared real receiver scaling and pooled evaluation; D1c bound; pulse-shaped
  evaluation of every point; one statistics setting and one acceptance rule; dual stated completely;
  statements on the bound, the rate metric, the truncation and the intermodulation directions corrected;
  scenarios as implemented; S3 dropped.
- v0.2 against v0.1 (DEC-25): per-element question demoted to a baseline; RQ2 moved to the ISAC side; RQ3 made
  the headline; one communication metric; upper bound and dual certificate added.
