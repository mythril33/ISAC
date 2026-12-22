# C3 — Payload-aware ISAC transmit design for LEO satellites: formulation (v0.1, draft for review)

Status: draft written before the literature deep-read and before any code. Every novelty statement is provisional.

## 1. One-sentence problem

ISAC beamforming papers assume an ideal array with one total-power budget and linear amplifiers. A LEO digital
beamforming payload has one solid-state power amplifier (SSPA) per element, each with its own saturation power,
and it must run close to saturation to be power efficient. We quantify what this costs on the
sensing–communication trade-off and design transmit strategies that recover part of the loss.

## 2. Research questions

- **RQ1 (per-element power).** How much of the sensing–communication region is lost when the total-power
  constraint is replaced by a per-element power constraint, for LEO line-of-sight geometry (users and sensing
  direction separated by a fraction of a beamwidth to several beamwidths)?
- **RQ2 (non-linearity).** With a memoryless SSPA per element, where is the distortion radiated (towards users,
  towards the sensing direction, or elsewhere), how much does a distortion-unaware design lose, what is the best
  back-off, and how much does a distortion-aware design recover?
- **RQ3 (constant envelope).** When does constant-envelope symbol-level transmission at saturation (no back-off,
  no distortion, fewer degrees of freedom) beat backed-off linear precoding (more degrees of freedom, back-off
  loss and distortion)?

Deliverable: Pareto fronts (minimum user rate against sensing metric) for each design under identical hardware,
loss tables against the ideal benchmark, design rules, and tested open code.

## 3. System model

- Satellite at altitude h with a uniform planar array of N = Nx·Ny elements, spacing d, element pattern g_e(u).
  Direction is parameterised by direction cosines u = (ux, uy) in the array frame. Steering vector a(u) in C^N with
  unit-modulus entries; element gain is carried in the channel gain.
- K single-antenna users, line of sight, Doppler and delay pre-compensated per user:
  h_k = sqrt(beta_k) a(u_k), with beta_k = element gain x path gain x losses x user antenna gain.
  Noise power sigma_k^2 = k_B T_sys B. Received signal r_k = h_k^H y + n_k.
- Sensing directions u_t, t = 1..T (a point target or the centre of a surveillance cell).
- Pre-amplifier signal, block-level linear precoding: x = W s, W in C^{N x (K+M)}, s ~ CN(0, I). The first K
  columns carry user data, the last M are dedicated sensing streams. R_x = W W^H, p_n = [R_x]_nn.

### 3.1 Amplifier model

Each element has the same memoryless amplifier: y_n = g(|x_n|) exp(j(arg x_n + phi(|x_n|))).

- Rapp (SSPA): g(r) = G r / (1 + (G r / A_sat)^{2p})^{1/(2p)}, phi = 0. Saturation output power P_sat = A_sat^2.
- Input back-off of element n: IBO_n = A_sat^2 / (G^2 p_n). Output back-off OBO_n = P_sat / E|y_n|^2.
- Optional: modified Rapp with AM/PM, soft limiter (p -> infinity), third-order polynomial (for closed forms).

### 3.2 Second-order statistics after the amplifiers (Gaussian input)

For jointly circular Gaussian (x_m, x_n) with variances p_m, p_n and correlation coefficient rho_mn:

    E[y_m y_n^*] = sum_{q>=0} alpha_q(p_m) alpha_q(p_n)^* rho_mn |rho_mn|^{2q},

    alpha_q(p) = E[ f(x) psi_q(x)^* ],  psi_q(x) = x L_q^{(1)}(|x|^2/p) / sqrt(p (q+1)),  x ~ CN(0, p),

with L_q^{(1)} the generalised Laguerre polynomial. The q = 0 term is the Bussgang (linear) part:
y = B x + d, B = diag(b_n), b_n = alpha_0(p_n)/sqrt(p_n), E[d x^H] = 0, and

    R_y = B R_x B^H + C_d,   C_d = sum_{q>=1} (alpha_q alpha_q^H) ∘ (rho ∘ |rho|^{2q})   (∘ = entry-wise product).

To be verified: the expansion itself (derivation and Monte Carlo), truncation error against q_max, and the
coefficients by Gauss–Laguerre quadrature for an arbitrary g and phi.

### 3.3 Communication metric

Signal-to-interference-noise-and-distortion ratio of user k (distortion treated as uncorrelated noise):

    SINDR_k = |h_k^H B w_k|^2 / ( sum_{j != k} |h_k^H B w_j|^2 + h_k^H C_d h_k + sigma_k^2 ),

rate R_k = log2(1 + SINDR_k). The sum over j includes the sensing streams (not cancelled at the user).

### 3.4 Sensing metrics

- **S1, illumination gain:** G_s = min_t a(u_t)^H R a(u_t), with R = R_y if the transmitter monitors its
  amplifier outputs (distortion known, counts as useful illumination) and R = B R_x B^H if it does not.
- **S2, angle Cramér–Rao bound:** monostatic point target, receive array equal to the transmit array,
  unknown (ux, uy, Re a, Im a); the bound depends on R through a^H R a, a_dot^H R a and a_dot^H R a_dot.
- **S3, out-of-coverage radiation:** radiated power density outside the service and sensing regions
  (peak and integrated), as the regulatory side of the distortion.
- A link budget turns S1 into an absolute echo signal-to-noise ratio for stated radar cross-sections and
  integration times, as a reality check. It is reported, not optimised.

### 3.5 Payload power

Hardware constraint: every element has the same P_sat. Radiated power P_rad = tr(R_y). DC power from a stated
efficiency model eta(OBO). Designs are compared at equal hardware (same N, same P_sat), and also at equal DC power.

## 4. Designs

| ID | Name | Constraint set | Method |
|---|---|---|---|
| D0 | Ideal benchmark | total power, linear amplifier | max G_s s.t. SINR_k >= gamma_k, tr(R) <= P; semidefinite relaxation |
| D1 | Per-element power | [R]_nn <= P/N (or = P/N), linear amplifier | semidefinite relaxation (convex in R) |
| D2 | Distortion-unaware under non-linearity | D0 or D1 driven through the Rapp amplifiers | evaluation with 3.2; one-dimensional search over the common back-off |
| D3 | Distortion-aware | per-element P_sat, Rapp amplifier, SINDR_k >= gamma_k | non-convex; first-order method with automatic differentiation, started from D1; multi-start |
| D4 | Constant-envelope symbol-level | |x_n[l]| = A for every element and symbol | per-block optimisation on the complex-circle manifold: multi-user interference energy against sensing gain |

Every design returns the same result object, so the same evaluator computes rates, sensing metrics, radiated
distortion and power for all of them.

Verification ladder: (i) the first-order solver of D3 is run on the convex problems D0 and D1, where the
semidefinite relaxation gives the global optimum; (ii) the statistics of 3.2 are checked against a Monte Carlo
simulation of the actual amplifier; (iii) every design is re-evaluated by a time-domain Monte Carlo simulation
(symbols through W, the Rapp amplifiers and the channel) and the measured rates and gains are compared with the
analytical ones; (iv) limiting cases: with a large back-off D3 must approach D1; with one user and one target in
the same direction all designs must reach the array gain.

## 5. Scenarios (parameters to be sourced; placeholders until then)

- LEO at 600 km. S-band (2 GHz) and Ka-band (20 GHz) downlink parameter sets after 3GPP TR 38.821.
- Arrays: 8x8 (reference, all solvers) and 16x16 (scalable solvers only).
- K = 2..8 users; angular separation between users and to the sensing direction swept from 0.25 to 4 beamwidths.
- SSPA: Rapp smoothness p in {2, 3}; back-off swept 0..10 dB.
- Target rates expressed as SINR thresholds gamma in {0, 5, 10, 15} dB.

## 6. What is deliberately out of scope

Receive-side sensing processing, clutter, wideband effects (beam squint), amplifier memory, mutual coupling,
quantised converters, multi-satellite cooperation, imperfect channel knowledge (may enter later as a robustness study).
