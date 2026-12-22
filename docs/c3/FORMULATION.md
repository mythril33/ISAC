# C3 — Payload-aware ISAC transmit design for LEO satellites: formulation (v0.2)

Status: v0.2, 22 Dec 2026. Written after the literature deep-read (`docs/c3/literature/`, eight clusters)
and after the core code existed (`src/satisac`); not yet through the specification review. Every novelty
statement is provisional: the literature notes rest on two search interfaces, most works were read in part or
at abstract level only, and the candidate has not read the nearest works in full (DEC-25).

Changes against v0.1 are listed in Section 10.

## 1. Problem in one paragraph

A LEO direct-radiating array has one solid-state amplifier per element. Each amplifier saturates at its own
power `P_sat`, and it must work close to saturation to be power efficient. Satellite ISAC precoder designs
almost always assume one total-power budget and ideal amplifiers; the exceptions found are an equal per-feed
power constraint (Yin and Clerckx 2022), converter quantisation (Liu et al. 2024) and a scalar amplifier term
on inter-satellite THz links (Dong and Akan 2026). For communication alone the per-element non-linear
amplifier is already modelled and designed for (You et al. 2022; Qureshi et al. 2026). What was not found is
the ISAC case: how the amplifiers change the sensing–communication trade-off of a LEO downlink array, how hard
they should be driven, where the distortion is radiated relative to the sensing direction, and whether
constant-envelope transmission at saturation beats backed-off linear precoding.

## 2. Questions

- **B1 (baseline, formerly RQ1) — per-element power.** Where does a per-element power limit cost anything
  against a total-power budget? Expectation from the structure: nothing for superposed steered beams
  (`|a_n(u)| = 1`), something only when interference suppression tapers the amplitudes, i.e. below about one
  beamwidth of separation. Reported as a map, not claimed as a contribution.
- **RQ2 — non-linearity and drive level.** With a saturating amplifier per element and Gaussian signalling:
  (a) how much of the ideal region is lost by a distortion-unaware design with the best common back-off;
  (b) how much a design that has the amplifier model in the loop recovers, and what drive level it chooses;
  (c) where the distortion goes (users, sensing direction, outside the coverage) as a function of the geometry,
  including the third-order intermodulation directions `u_i + u_j - u_k`.
- **RQ3 — constant envelope against backed-off linear precoding.** At equal saturation power and at equal DC
  power, for which rate targets, number of beams and separations does constant-envelope symbol-level
  transmission give a larger sensing–communication region than Gaussian linear precoding through the same
  amplifiers, and does the answer survive pulse shaping?

Deliverables: the fronts (minimum user rate against illumination) of all designs under one hardware model with a
certified upper bound; loss tables; the drive-level and crossover rules; tested open code.

## 3. System model

### 3.1 Array, users, sensing directions

- Uniform planar array, `N = Nx Ny` elements, spacing `d` (default half a wavelength). Directions are direction
  cosines `u = (ux, uy)` in the array frame (boresight = nadir). Steering vector `a(u)` with unit-modulus
  entries, phase reference at the array centre. Element power gain `g_e(u) = pi cos(theta)` (assumption).
- `K` single-antenna users in line of sight, delay and Doppler pre-compensated per user. User `k` receives
  `r_k = h_k^H y + n_k`, `h_k = sqrt(g_k) a(u_k)`.
- Normalisation used everywhere: powers in units of `P_sat`; receiver noise power one. Then `g_k` is the
  signal-to-noise ratio user `k` would see if one element alone radiated `P_sat`; a coherent beam of all elements
  at saturation gives `N^2 g_k`. `g_k` comes from the link budget (Section 7).
- `T` sensing directions `u_t`, assumed known (tracking or cell-centre mode). The field in direction `u` is
  proportional to `a(u)^H y`.
- Sensing streams are not cancelled at the users (the conservative receiver).

### 3.2 Amplifiers

Every element has the same memoryless amplifier `y = x G(|x|^2)`, complex gain `G` (AM/AM and AM/PM).

- Rapp: `|y| = r / (1 + r^{2p})^{1/(2p)}` in normalised units (small-signal gain one, saturation amplitude one).
  Main cases `p = 2` (unsourced) and `p = 3` (3GPP precedent for a terrestrial base station, R1-167297).
- Input drive of element `n`: `p_n = E|x_n|^2`. Input back-off `IBO_n = -10 log10 p_n`; output back-off
  `OBO_n = -10 log10 E|y_n|^2`. Results are indexed by OBO; IBO is the internal variable.
- The output power never exceeds `P_sat`, so no output-power constraint is needed. The design variable is the
  drive. It is capped at `p_n <= 10` (10 dB overdrive): beyond that the output no longer changes, real
  amplifiers must not be overdriven, and the statistics below were checked against simulation only up to there.
- DC power (class-B law, a model, not a measurement): `P_dc,n = sqrt(P_sat E|y_n|^2) / eta_max`.

### 3.3 Linear precoding with Gaussian streams: statistics after the amplifiers

`x = W s`, `W` of size `N x (K + M)`, `s ~ CN(0, I)`; the first `K` columns carry the users, the other `M` are
dedicated sensing streams. `R_x = W W^H`, `rho_mn = [R_x]_mn / sqrt(p_m p_n)`.

Conditions: the pair `(x_m, x_n)` is jointly circular Gaussian (an assumption on the waveform; exact for
Gaussian streams, approximate for a few finite-alphabet streams), the amplifier is memoryless and phase-covariant,
the output power is finite. Then (Itô–Hermite / generalised-Laguerre expansion; Mollén et al. 2018)

    E[y_m y_n^*] = sum_{q >= 0} alpha_q(p_m) alpha_q(p_n)^* rho_mn |rho_mn|^{2q},
    alpha_q(p)   = sqrt(p / (q+1)) * int_0^inf t e^{-t} G(p t) L_q^{(1)}(t) dt .

The `q = 0` term is the Bussgang part: `y = B x + d`, `B = diag(b_n)`, `b_n = alpha_0(p_n) / sqrt(p_n)`,
`E[d x^H] = 0`, and `R_y = B R_x B^H + C_d` with `C_d` the sum over `q >= 1`. Rows and columns with `p_n = 0`
are zero. The series is truncated at `q_max`; the missing output power (known exactly per element) is added
to the diagonal of `C_d`. Checks: third-order polynomial closed forms (`b = b1 + 2 b3 p`,
`C_d = 2 |b3|^2 R_x o |R_x|^2`), soft-limiter closed forms, Monte Carlo of the actual amplifier.

For line-of-sight beams the `q = 1` term radiates towards `u_i + u_j - u_k` over all stream triples (sensing
streams included); for a single beam all distortion is beamformed along the beam.

### 3.4 One communication metric for every design

For any transmit scheme, regress the noise-free received signal of user `k` on its own symbols:
`h_k^H y = c_k s_k + e_k` with `E[e_k s_k^*] = 0`. Then

    SINDR_k = |c_k|^2 / (E|e_k|^2 + 1),        R_k = log2(1 + SINDR_k),

which is an achievable rate for Gaussian `s_k` (uncorrelated-noise bound). For linear precoding through the
amplifiers this is

    SINDR_k = |h_k^H B w_k|^2 / ( h_k^H R_y h_k - |h_k^H B w_k|^2 + 1 ),

because interference plus distortion equals `h_k^H R_y h_k` minus the wanted power. For constant-envelope
blocks the same expression holds with the block quantities `w^_k = Y s_k^H / L` and `R^ = Y Y^H / L`. A
"multi-user interference energy" objective with free symbol energy would measure `1 + SINDR` and is not used.

### 3.5 Sensing metrics

- **S1 (primary): illumination** `G_s = min_t a(u_t)^H R a(u_t)`. Monostatic echo power, bistatic echo power and
  power flux density on the ground are all linear in it, and it assumes nothing about the receiver. Reported
  normalised by `N^2 P_sat` and in physical units (EIRP towards the direction, power flux density).
- Two variants are always reported: `R = R_y` (the sensing receiver can reconstruct the distortion: it knows the
  symbols, the precoder and the amplifier model, or the outputs are monitored; an idea published for a single
  antenna by Dong and Akan 2026) and `R = B R_x B^H` (it cannot). Designs optimise the first by default.
- **S2 (secondary): Cramér–Rao bound** for `(ux, uy)` of a point target with unknown complex amplitude, same
  array for transmit and receive, thermal noise only. For a rank-one `R` it is a monotone function of S1. It
  presumes a co-located full-duplex receiver that an FDD payload does not have; it is a relative figure.
- **S3: radiated distortion outside the coverage**, `a(u)^H C_d a(u)` over the visible region, in-band and
  spatial only (one sample per symbol cannot give spectral regrowth).
- The echo link budget is reported, not optimised (Section 7).

## 4. Designs

All designs are compared at equal hardware (`N`, `P_sat`), and additionally under a DC-power cap.

| ID | Name | What is optimised | Status |
|---|---|---|---|
| D0 | Total power, ideal amplifiers | `max G_s` s.t. `SINR_k >= gamma_k`, `tr(R) <= N P_sat` | known problem (Hua et al. 2023); global optimum |
| D1 | Per-element power, ideal amplifiers | same with `[R]_nn <= P_sat` (D1-ineq) or `= P_sat` (D1-eq) | known problem (X. Liu et al. 2020); global optimum |
| D2 | Distortion-unaware with back-off | D1 at a reduced power limit, then evaluated through the real amplifiers | baseline practice |
| D3 | Amplifier in the loop | `max G_s` s.t. `SINDR_k >= gamma_k`, drive cap; `G_s` and SINDR computed with Section 3.3 | method family known (Aghdam et al. 2020); stationary point |
| D4 | Constant-envelope block | `max G_s` s.t. block `SINDR_k >= gamma_k` over the phases of an `N x L` block of amplitude `a_out` | method family known (R. Liu et al. 2021); stationary point |

- **D0/D1** are convex in `(R, R_1..R_K)` with `R - sum_k R_k >= 0`, and tight: `w_k = R_k h_k / sqrt(h_k^H R_k h_k)`,
  sensing streams from a factor of `R - sum_k w_k w_k^H` (X. Liu et al. 2020, Theorem 1; the argument only needs
  the objective and the power constraint to depend on `R`). The number of sensing streams `M` is an output.
  Under total power an optimum lies in `span{h_k, a_t}` and the program reduces to `(K+T) x (K+T)`; under
  per-element power it does not.
- **D2 selection rule.** For a target `gamma`, sweep the back-off and a design margin (the linear design aims
  `margin` dB above the target); keep the points whose achieved SINDR meets the target; report the largest
  achieved `G_s`. The back-off grid includes overdrive.
- **D3**: augmented Lagrangian over `W` with a quasi-Newton inner solver, gradients by automatic
  differentiation through Section 3.3; started from the best D2 point and from scaled D1 solutions; the best
  feasible result is kept. It is a KKT point, bracketed from below by D2 and from above by Proposition 1.
- **D4**: augmented Lagrangian over the `N L` phases, started from the phases of a D1 solution. `a_out` is the
  amplifier output at the drive cap (`0.9975` for Rapp `p = 2`). Block length `L` is a swept parameter.
- **Same solver, convex cases.** The D3 solver run with ideal amplifiers solves D0 and D1 in factorised form;
  this is how it is validated (against the semidefinite program and against the dual certificate).

**Proposition 1 (upper bound).** Take any scheme whose amplifier outputs satisfy `E|y_n|^2 <= P_sat` and write
`h_k^H y = c_k s_k + e_k` as in Section 3.4. With `v_k = E[y s_k^*]`, `R~ = R_y` and `R~_k = v_k v_k^H`:
`R~ - sum_k R~_k >= 0`, `[R~]_nn <= P_sat`, the SINR of the ideal-amplifier model at `(R~, R~_k)` equals
`SINDR_k`, and its illumination equals `a_t^H R_y a_t`. Hence the optimum of D1-ineq at per-element limit
`P_sat` bounds D2, D3 and D4 from above at the same targets, and D0 at `N P_sat` bounds D1. The gap between D2
and D1 is what a better design could recover; RQ2 and RQ3 ask how much of it D3 and D4 do recover.
(Proof: the residual `y - sum_k v_k s_k` is uncorrelated with every `s_k`, so `R_y = sum_k v_k v_k^H + C` with
`C >= 0`; the rest is substitution. Assumes unit-power, mutually uncorrelated user symbols.)

**Dual certificate for D0/D1.** With multipliers `nu_t` (gain), `lambda_k` (SINR) and `mu_n` (power), the dual
of D1 is `min p sum_n mu_n - sum_k lambda_k` s.t. `sum_t nu_t = 1` and
`M_k = D(mu) - A(nu) - (lambda_k / gamma_k) h_k h_k^H + sum_{j != k} lambda_j h_j h_j^H >= 0`. Multipliers fitted
to a factorised solution and shifted to feasibility give an upper bound without a semidefinite solver.

## 5. Verification ladder

1. Amplifier statistics: closed forms; Monte Carlo of the amplifier at several drives including overdrive.
2. Evaluator: analytical SINDR and illumination against a time-domain simulation (symbols, precoder,
   amplifiers, channel).
3. Convex designs: factorised solver against the semidefinite program (N = 16, 36, one N = 64 case) and against
   the dual certificate (any N); rank-one recovery reproduces constraints and objective.
4. Proposition 1 holds numerically for every D2, D3, D4 point (equivalent linear model).
5. Limiting cases: large back-off (D3 -> D1 at the reduced power); one sensing direction and no users
   (D0 = D1 = D4 = conjugate beam); one user and one sensing direction in the same place.
6. Robustness of the assumptions: finite-alphabet streams instead of Gaussian; oversampled pulse-shaped
   transmission (root-raised-cosine) for D3 and D4; block length of D4; series truncation.

## 6. Experiments

- E1 (B1): loss D0 -> D1 against user–user and user–target separation in beamwidths, and against the target.
- E2 (RQ2): fronts of D0, D1, D2, D3 for the reference scenarios; chosen OBO; split of the loss into back-off and
  distortion; isotropic-distortion model for comparison.
- E3 (RQ2c): distortion pattern; sensing direction on and off the intermodulation directions.
- E4 (RQ3): D4 against D3 at equal `P_sat` and under DC caps; crossover against rate target, number of users and
  separation; single-beam sanity case.
- E5 (RQ3 robustness): pulse-shaped check, finite-alphabet check, block length.

## 7. Scenarios and parameters

3GPP defines no satellite array and no satellite amplifier model (TR 38.821 values are per beam and
reflector-equivalent). The mapping below is ours and is labelled as an assumption.

- LEO at 600 km, S-band downlink (2 GHz), 30 MHz. Array 8 x 8 anchored on TR 38.821 Set-2 (EIRP density
  28 dBW/MHz, 24 dBi) and 16 x 16 anchored on Set-1 (34 dBW/MHz, 30 dBi).
- `P_sat` per element: the per-element power that reproduces the 3GPP EIRP with one beam, times a reference
  back-off of 5 dB (NOTE 5 of TR 38.821 Table 6.1.1.1-1). About 4.65 W for the 8 x 8 case, 1.16 W for 16 x 16.
- Users: handheld terminal of TR 38.821 (0 dBi, noise figure 7 dB, `T_sys` about 1453 K). The 3GPP link is
  noise-limited: beam-centre carrier-to-noise ratio 0.6 to 6.6 dB at 30 degrees elevation with margins. A second,
  high-SNR case (VSAT-class terminal or nadir without margins, about 14 to 17 dB) is defined so that distortion
  can bind.
- Rate targets are set relative to the single-user signal-to-noise ratio of the scenario, not on a fixed grid.
- Ka-band (400 MHz) is where the memoryless-amplifier assumption is weakest and the monostatic echo is not
  credible; it is not a main scenario.
- Echo budget (reported only): targets of 10, 30, 50 dBsm (assumptions), coherent integration 10 ms to 1 s.

## 8. Limitations (to be stated with every result)

One sample per symbol unless stated (no spectral regrowth, no adjacent-channel figure); memoryless amplifiers;
identical amplifiers, no failures, no calibration errors; perfect channel knowledge and known sensing direction;
line of sight only; no clutter, range or Doppler processing; Gaussian codebooks; a single satellite; DC law and
`P_sat` mapping are assumptions.

## 9. Nearest works (provisional, see the literature notes for read levels)

Communication-only, LEO, non-linear amplifiers: You et al. 2022 (third-order polynomial, hybrid precoding);
Qureshi et al. 2026 (per-element modified Rapp, same covariance series, DC-power minimisation); Xiao et al. 2024
(title only, unread). Terrestrial distortion-aware ISAC: Zhang et al. 2025, Xiu et al. 2025, Sharma et al. 2026.
Per-antenna ISAC: X. Liu et al. 2020; satellite per-feed: Yin and Clerckx 2022. Constant-modulus symbol-level
ISAC: R. Liu et al. 2021; satellite constant envelope: Tsinos et al. 2020 (abstract). Distortion as illumination:
Dong and Akan 2026.

## 10. Changes against v0.1

RQ1 demoted to baseline B1; RQ2 moved to the ISAC side (drive level, distortion direction, recovery against a
bound); RQ3 made the headline and given an equal-DC-power form and a pulse-shaping check. One block-level
communication metric for all designs. S1 primary with two variants, S2 secondary. Drive (not output power) is
the variable, with a cap. D1 split into inequality and equality forms; `M` is an output. Upper bound
(Proposition 1) and dual certificate added. D2 selection rule defined. Scenarios tied to the 3GPP link budget.
