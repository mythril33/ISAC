# Review of `docs/c3/FORMULATION.md` — lens: optimisation (second pass)

Date: 2026-12-22. This file replaces the first-pass review of v0.1 that stood at this path (the answers to that
pass are in `docs/c3/REVIEW_RESPONSE.md`, rows O-1 … O-23). Nothing in the repository was changed by this review
except this file.

## 0. What was reviewed, and under which conditions

- **The object moved while it was reviewed.** The task named formulation v0.2. The document and the code were
  edited throughout the review. Three read-only copies were taken into scratch space and every number below
  names the copy it was computed with:

  | copy | time (UTC) | `HEAD` | formulation | directory |
  |---|---|---|---|---|
  | A | 05:34 | `83bfabd` + uncommitted edits | v0.2 | `/tmp/claude-0/s/956804330469/scratchpad/c3review/opt/snap/` |
  | B | 05:54 | `bc350b0` + uncommitted edits | v0.2 | `/tmp/claude-0/s/956804330469/scratchpad/c3review/opt/snapB/` |
  | C | 06:07 | `d8041e4` + uncommitted edits | **v1.0** | `/tmp/claude-0/s/956804330469/scratchpad/c3review/opt/snapC/` |

  Each directory holds `src/satisac`, the tests, the two experiment scripts, the formulation, `SNAPSHOT_TIME`
  and `SHA256SUMS`. **This report reviews copy C (formulation v1.0).** At 06:25 UTC (`HEAD` `0747670`) the
  files `designs/sdr.py`, `designs/firstorder.py`, `designs/constant_envelope.py`, `designs/certificate.py`,
  `designs/backoff.py`, `evaluate.py`, `pa.py` and the formulation were byte-identical to copy C; `study.py` and
  `waveform.py` had changed again and those later changes are not reviewed.
- Section 9 lists the findings made on copy A that copy C has already repaired, with the measurements, so that
  the repairs can be traced to evidence.
- **Test instance** unless stated: 4 x 4 half-wavelength array (N = 16), K = 3 users on a circle of radius one
  half-power beamwidth around one sensing direction at boresight (T = 1), full-beam SNR `N^2 g = 20 dB`,
  Rapp `s = 2`, one sensing stream (M = 1). `G/N^2` is the illumination divided by `N^2 P_sat`. Targets are
  SINDR 0, 5, 10 (and 12) dB. This is one small synthetic geometry, not one of the reference cases of
  Section 7 of the formulation; every number holds for it and is not a general law. N <= 16 was a rule of the
  review.
- **Two drive-limit settings** of copy C are used, both computed by `study.drive_limits`:
  "leakage limit" (the default: Gaussian drive <= −1.52 dB, i.e. `P_out` <= 0.4517; constant envelope
  `a_out^2` = 0.7803; `P_out,max` = 0.7803) and "no limit" (drive <= 10 dB, `P_out` <= 0.9149,
  `a_out^2` = 0.9950).
- Scripts and logs are in `/tmp/claude-0/s/956804330469/scratchpad/c3review/opt/` (scratch space; it is cleared
  on reboot, so copy what is to be kept). File names are given with each result; Section 10 is the index.
  Scripts select the copy through the environment variable `SNAP` (`snap`, `snapB`, `snapC`).
- Sources: read levels are in Section 12. No statement about a paper goes beyond its level.
- Not done: N > 16; the reference scenarios; finite alphabets; the soft limiter; AM/PM; any change to code or
  formulation. The later `study.py` (after 06:07) was not run.

## 1. Verdict

The convex part is correct and now certified: D0, D1 and D1c are solved to the semidefinite optimum by the
factorised solver in every case tried, the stated dual is right, and the dual bound closes to four decimals.
The amplifier-in-the-loop solver D3 returns points that satisfy the first-order optimality conditions to
`1.6e-7` on the test instance. Formulation v1.0 repaired the three largest defects found on v0.2 during this
review (Section 9).

What remains is not in the solvers but in **how the baseline is searched, what it is compared against, and
what the comparison is conditioned on**:

1. The distortion-unaware baseline D2 is still searched on grids, and the grids bias it downwards wherever the
   optimum lies between grid points: by 0.5 to 0.7 dB under the DC caps, by 0.4 dB without emission limit. The
   gain attributed to D3 in those cases (0.5 to 0.9 dB) is the grid, not the amplifier model; with a
   continuous search it is 0.02 to 0.23 dB on the test instance.
2. The upper bound D1c is taken at the largest output power of *either* signal family. For the Gaussian
   designs it is 2.4 dB loose by construction. Against the bound that is valid for them, D2 is 0.02 to 0.17 dB
   from optimal at 0 and 5 dB; against D1c it appears 2.4 to 2.8 dB away. The answer to RQ2(a) depends on which
   bound is drawn.
3. The headline RQ3 is decided by two inputs rather than by optimisation: the per-family drive caps (2.37 dB
   more radiated power for the constant envelope; the measured advantage of D4 over D3 is 2.33 to 2.34 dB at 0
   and 5 dB) and the DC law (at equal DC power the sign reverses: D4 is 1.4 to 3.1 dB *below* D3). The
   formulation plans both comparisons; it should say that their signs differ and why.
4. Status claims ("stationary point", "infeasible") are not checked by the code. They can be, cheaply
   (Sections 6 and 7 give the methods; both were run).

None of the fronts should be used to answer RQ2(b) or RQ3 before items 1 and 2 are fixed. The remaining
findings are of medium or low weight.

## 2. Findings

Severity: high = changes a number that answers a research question; medium = changes how a result must be
stated or leaves a claim unproven; low = defect without effect on the stated results.

| id | severity | where | finding | evidence |
|---|---|---|---|---|
| F1 | high | F§4 D2, F§6 E4; `backoff.best_backoff`, `backoff.pick`, `study.point` | Under a DC cap D2 can only pick back-off values of a 0.75 dB grid, so it does not use the cap. Leakage limit, 5 dB: at cap 0.60 the study's D2 has DC load 0.566 and `G/N^2` 0.31449; with the back-off searched continuously it is 0.35440 at DC load 0.5998 (+0.52 dB). At cap 0.45: 0.15592 against 0.18419 (+0.72 dB). D3 is 0.35578 and 0.18977. D3 − D2 is therefore 0.02 and 0.13 dB, not the 0.54 and 0.85 dB the study records. | `v2_c3_dc.py`, `v2_c3.log`; `v2_c4_d2_dc.py`, `v2_c4.log` (copy C) |
| F2 | high | F§4 D1c and Proposition 1; `study.drive_limits` (`p_out_max = max(...)`) | One bound for two families. Leakage limit: D1c uses 0.7803, the Gaussian designs cannot exceed 0.4517. D1 at 0.4517 is a valid bound for D2 and D3 by Proposition 1 and gives 0.44214 / 0.40255 / 0.21378 at 0 / 5 / 10 dB against D1c 0.77137 / 0.73254 / 0.59245. D2 (0.44002 / 0.38684 / 0.09103) is 0.02 / 0.17 / 3.71 dB below the family bound and 2.44 / 2.77 / 8.13 dB below D1c. At 12 dB D1c is feasible (0.41729) while the family bound is infeasible, which proves that D2 and D3 are infeasible there; D1c cannot show that. | `v2_b3_limits.py` part (b), `v2_b3.log`; `v2_c2_bound.py`, `v2_c2.log`; `v2_c1_aclr.log`, `v2_c1_aclr10.log` |
| F3 | high | F§4 D2; `study.DEFAULT_MARGIN_GRID_DB = (0, 1, 2, 4)`, `best_backoff(refine=…)` | The margin search of copy C bisects only between grid values, so a margin above 4 dB is never tried. No limit, 5 dB: the study's D2 is 0.58652 (back-off 1.93 dB, margin 2.44 dB); at back-off 1.18 dB a margin of 4.93 dB meets the target with 0.63738 (+0.36 dB). D3 is 0.67159: its gain is 0.23 dB, not 0.59 dB. Near the feasibility edge the 0.75 dB back-off grid decides the outcome: no limit, 10 dB: one of eight back-off values reaches the target at all, and 0.08 dB of margin moves the illumination by 0.69 dB (0.09337 at 2.00 dB, 0.10950 at 1.92 dB). | `v2_b1_study.py` → `v2_c1_cap.log` (copy C); `v2_b2_d2_root.py` → `v2_b2_cap.log`, `v2_b2_cap10.log` (copy B code of `design_with_backoff`, unchanged in C) |
| F4 | medium | F§2 RQ3, F§3.2, F§8 | The "equal hardware" result of RQ3 is the drive-cap rule. Head start of the constant envelope in radiated power per element: 0.7803 / 0.4517 = 2.37 dB. D4 over D3: 2.33, 2.34, 6.22 dB at 0, 5, 10 dB. At 0 and 5 dB the constant envelope gains nothing beyond the head start. The head start depends on the limit: 1.07 dB at 18 dB leakage ratio, 3.67 dB at 40 dB (Rapp 2; 1.01 to 3.97 dB for Rapp 3). At equal DC load under the envelope law the sign reverses: cap 0.60: D4 0.25630 against D3 0.35578 (−1.42 dB); cap 0.45: 0.09316 against 0.18977 (−3.09 dB). The reason is in the law: for a given mean envelope a constant envelope has the smallest mean power (at DC load 0.7 and 0.5 a Gaussian-driven Rapp 2 element radiates 0.48 and 0.79 dB more). | `v2_b3_limits.py` part (a); `v2_c1_aclr.log`, `v2_c1_aclr10.log`; `v2_c3.log`; `v2_e8_dc.py` |
| F5 | medium | F§3.6, F§4 "one acceptance rule"; `study._constant_envelope`; `tests/test_satisac_study.py` (shaped tolerance 1.5 dB) | Points are accepted at one sample per symbol only. After pulse shaping D4 misses its target by 0.31 / 0.47 / 0.60 dB (leakage limit, 0 / 5 / 10 dB) and loses 0.43 dB of in-band illumination; D3 is at −0.08 / +0.14 / +0.24 dB and loses 0.04 to 0.08 dB. Measured leakage ratio of the D4 array signal: 23.88, 24.00, 24.01 dB against the limit 24 (the 0 dB point is below it). Without limit the D4 shortfall is 0.34 / 0.64 / 0.92 dB. The symbol-rate front therefore favours D4. (`REVIEW_RESPONSE.md` A2 reports the same on another scenario; this is an independent confirmation.) | `v2_c1_aclr.log`, `v2_c1_aclr10.log`, `v2_c1_cap.log`, `v2_b1_cap10.log` |
| F6 | medium | F§3.4 "this is achievable for any fixed `u_k`"; F§4 last sentence of Proposition 1 | The rate claim and the bound need opposite symbol statistics. The rate bound (derivation in 5.3) needs symbols that are independent across time and users. Proposition 1 per block needs exactly orthogonal, unit-power rows, which the code produces by a QR step that makes each user's symbols a function of the other users' symbols. With independent symbols the per-block bound fails: 4 of 16 blocks exceeded it at L = 4 (largest 0.96054 against 0.94561), and the equivalent-linear SINR was 0.16 dB below the block SINDR at L = 256. | derivation; `v2_e6_d4.py`, `v2_e6_g5.log` (copy A) |
| F7 | medium | F§4 status column "stationary point"; `firstorder.solve_first_order`, `constant_envelope.solve_constant_envelope` | Neither solver computes an optimality residual or returns multipliers; the stopping rule is constraint violation plus change of the objective. For D3 the claim was checked here and holds: with multipliers from a non-negative least-squares fit the stationarity residual is `1.6e-7`, `7.3e-8`, `4.3e-8` (norm of the objective gradient = 1), complementary slackness below `4e-8`, and the active constraint gradients are independent (20, 10, 4 active). Four random starts gave the same values. For D4 perturbed starts end at different values (spread up to 1.5 %, 0.07 dB), and the study starts D4 from one point only. | `v2_e11_kkt.py`, `v2_e11.log`; `v2_e3_d3.py`, `v2_e3.log`; `v2_e7b_d4_conv.py`, `v2_e7b.log` (copy A) |
| F8 | medium | F§5 step 5 "infeasible targets reported as such"; `study.point` ("upper bound infeasible"), `tests/test_satisac_designs.py::test_infeasible_target_is_reported` | A failed run of a non-convex solver is reported as infeasibility. No certificate is produced. A certificate exists and costs one small computation: the dual of "smallest per-element limit that meets the targets". Verified: one-beamwidth ring, 15 dB: primal 1.03757, dual 1.03757, exactly feasible multipliers 1.03653 > 1, hence infeasible at `P_sat`; 14 dB: 0.82323, feasible. (Known as A7 in `REVIEW_RESPONSE.md`; the algorithm is new.) | `v2_e13_phase1.py`, `v2_e13.log` |
| F9 | low | F§3.3 ("the other M are sensing streams"), F§4; `Scenario.n_sense` | M is a fixed input (default 1; 2 in the reference cases) and the formulation does not give its value or say how it is chosen. The factorised solver restricts the rank of R to K + M. With T = 1 this cost nothing in 12 cases (M = 0, 1, 2 all reach the semidefinite value). With T = 3 and M = 0 it does: 0.33889 against 0.33901, and the dual certificate shows the gap (0.050 dB). For D3 at 10 dB without limit M = 0 gives 0.13778, M >= 1 gives 0.14477 (0.21 dB). | `v2_e2_fo_linear.py`, `v2_e9_cert.py`, `v2_e9.log`, `v2_e3.log` (copy A) |
| F10 | low | F§4 "One acceptance rule … relative 2e-3"; `backoff.best_backoff(rel_tol=1e-4)` | D2 is accepted at `1e-4`, D3 and D4 at `2e-3` (0.0087 dB). Where the front is steep this is not negligible: at the edge point of F3 the slope is 8.6 dB of illumination per dB of margin, i.e. about 0.07 dB for the difference of the two tolerances. (Known as A10; the "below 0.01 dB" estimate there does not hold at the edge.) | code lines `backoff.py:89`, `study.py:24`; `v2_b2_cap10.log` |
| F11 | low | F§5 step 5; `tests/test_satisac_designs.py::test_one_beam_limit` | The one-beam test runs D0, D1 and D4 with `a_out = 1`; its docstring says "every design is the full beam". For a Gaussian drive the full beam is not reachable: the one-beam value of D3 is `N^2 P_out(p_cap)`, measured 0.91387 `N^2` at 10 dB drive. D2 and D3 have no limiting-case test. | `v2_e5_small.py`, `v2_e5_small.log` (copy A) |
| F12 | low | `designs/sdr.py::solve_sdr`; `firstorder.solve_first_order(gamma=None)` | With K = 0 (sensing only) `solve_sdr` raises `ValueError: need at least one array to stack` and the rate form of the first-order solver raises `ValueError: zero-size array to reduction operation maximum`. The sensing form of the first-order solver handles K = 0 (returns 1.00000 `N^2`). | `v2_b3_limits.py` part (c), `v2_b3.log` (copy B; files unchanged in C) |
| F13 | low | `pa._nodes` (via `evaluate(order=…)`) | `evaluate(scn, w, order=400)` returns NaN without an error (the Gauss–Laguerre weights overflow). Orders up to 250 are finite. | `v2_b3.log`, `v2_e5_small.log` |
| F14 | low | `constant_envelope.solve_constant_envelope` | With `orthogonal=True` and fewer symbols than streams of `w_init` the call fails with a `matmul` shape error instead of a message. | `v2_b3.log` |
| F15 | low | `designs/__init__.py` ("Every solver returns a `DesignResult`") | D4 returns `ConstantEnvelopeResult` and `PooledBlocks`; `study` stores plain dictionaries with different keys per design; D4 is scored by `constant_envelope.pool`, D2 and D3 by `evaluate.evaluate`. A common interface is proposed in Section 8. | code |

## 3. Design by design

### 3.1 D0, D1, D1c (convex)

- **Variables and convexity.** "Convex in `(R, R_1..R_K)`" is correct: with `R = sum_k R_k + R_s`, the SINR
  constraint `(1 + 1/gamma_k) h_k^H R_k h_k >= h_k^H R h_k + 1` is linear, the illumination is linear in R,
  and both the inequality `[R]_nn <= P` and the equality `[R]_nn = P` are affine. Dedicated sensing streams do
  not break convexity; they are the block `R_s = R − sum_k R_k >= 0`.
- **Tightness and recovery.** Objective and power constraints depend on R only, and the SINR of user k depends
  on `R_k` only through `h_k^H R_k h_k`. Replacing `R_k` by `w_k w_k^H`, `w_k = R_k h_k / sqrt(h_k^H R_k h_k)`,
  keeps R, keeps `h_k^H R_k h_k`, and leaves `R_k − w_k w_k^H >= 0` to be added to the sensing block. So a
  rank-one optimum always exists, for total and for per-element power, inequality or equality. Conditions:
  `gamma_k > 0` (then `h_k^H R_k h_k > 0`) and noise power > 0. The solver may return a higher-rank optimum;
  the recovery must always be applied. This is the argument of X. Liu et al. 2020, Theorem 1 with (33)–(34),
  and of Hua et al. 2023, Proposition 5 (both level A for those passages).
  Check: 24 cases (radius 0.5, 1, 2 beamwidths; 0, 5, 10, 15 dB; D0 and D1): the recovered precoder meets
  `min SINR / gamma` within −0.00004 dB and reproduces the objective; SCS returned sensing blocks of rank 0 to 3
  (D0) and 4 to 15 (D1), i.e. the optimum is not unique. `v2_e1_sdr.py`, `v2_e1_sdr.log` (copy A; `sdr.py`
  unchanged since).
- **Equality form.** The formulation now says that only the inequality form exists. In 33 cases (15 ring cases,
  18 random with K = 2 to 4 at 0.5, 0.9, 0.99 of the largest feasible target) the inequality form put every
  element at the limit and the equality form gave the same value. `v2_e1b_eq_dual.py`, `v2_e1c_eq_boundary.py`.
  No proof was found: raising the power of one element raises the interference at every user, so the usual
  "add slack power" argument does not apply. State it as an observation.
- **Method.** Factorised problem, augmented Lagrangian, L-BFGS-B, automatic differentiation; the same code as
  D3 with an ideal amplifier. It reached the semidefinite value to five digits in 12 feasible cases with
  M = 0, 1, 2. `v2_e2_fo_linear.py`, `v2_e2_fo_linear.log`.
- **Dual.** The dual in F§4 is correct. Derivation: the Lagrangian of `max tau` with multipliers `nu_t`
  (illumination), `lambda_k` (SINR), `mu_n` (power) has the coefficient of `R_s` equal to `−M_s` and of `R_k`
  equal to `−M_k` with the matrices stated; `M_s >= 0` is implied by any `M_k >= 0` when K >= 1. A direct dual
  semidefinite programme gave the primal value to six digits in four cases (0.615180, 0.950527, 0.825430,
  0.770558). `v2_e1b_eq_dual.py`. The package's fitted certificate closed to 0.0000 dB in all cases except the
  rank-deficient one of F9, which it flagged. `v2_e9_cert.py`.
- **Scaling.** Powers in `P_sat`, noise one, illumination divided by `N^2`, SINR constraints in logarithms,
  drive constraints as `p_n / p_lim − 1`. This is well conditioned; no change proposed.
- **Infeasible targets.** See F8 and algorithm A0. The front does not end at zero illumination: at the largest
  feasible target the illumination is 0.154 `N^2` (radius 0.5) and 0.063 `N^2` (radius 1). `v2_e10_boundary.py`.
  Semidefinite bisection and the rate form of the first-order solver agree on the largest target (14.312
  against 14.314 dB; 14.839 against 14.841 dB).

### 3.2 D2 (distortion-unaware, best back-off)

- **Formulation of v1.0.** The design is output-referred: the linear part of each element's output equals the
  ideal-amplifier design, the drive compensates the gain compression, and a design margin is swept. This is a
  fair "good practice" baseline and removes the main defect of v0.2 (Section 9, R1).
- **It is a two-dimensional search and both dimensions are still gridded** (F1, F3). For a fixed back-off the
  achieved SINDR is increasing in the margin until the design becomes infeasible, so the best margin is a root,
  not a grid value; for a fixed margin rule the achieved illumination is unimodal in the back-off on every
  instance tried. Algorithm A2 replaces both grids. Results on the test instance:

  | setting | target | D2 of `study.point` (copy C) | D2, continuous search | D3 |
  |---|---|---|---|---|
  | no limit | 0 dB | 0.87607 | 0.87646 | 0.87867 |
  | no limit | 5 dB | 0.58652 | 0.63738 | 0.67159 |
  | no limit | 10 dB | 0.09337 (copy B) | 0.10950 | 0.14477 |
  | leakage limit | 0 dB | 0.44002 | 0.44012 | 0.44014 |
  | leakage limit | 5 dB | 0.38684 | 0.38684 | 0.38767 |
  | leakage limit, DC 0.60 | 5 dB | 0.31449 | 0.35440 | 0.35578 |
  | leakage limit, DC 0.45 | 5 dB | 0.15592 | 0.18419 | 0.18977 |

  "Continuous" means: smallest sufficient margin by bisection at each back-off; back-off on the study's grid
  for the first five rows (so those are still lower limits), bisected on the DC load for the last two.
- **Under the leakage limit all elements of D2 and D3 sit on the drive cap** (`at_drive_limit` = 1.0 at 0, 5 and
  10 dB). The cap, not the optimiser, sets the operating point; D3 − D2 is 0.001, 0.009 and 0.37 dB. The
  amplifier model in the loop matters only where distortion binds (10 dB here, 3.3 dB below the family bound).
  `REVIEW_RESPONSE.md` A1 reports the same for the reference cases.

### 3.3 D3 (amplifier in the loop)

- **Problem.** `max tau` over `W` (N x (K + M), complex) and `tau`, subject to
  `a_t^H R_y(W) a_t >= tau N^2`, `log SINDR_k(W) >= log gamma_k`, `p_n(W) <= p_cap`, and optionally a DC
  constraint. It is well posed: the feasible set is compact because of the drive cap, and non-empty whenever D2
  is feasible. Without the cap the problem has no interior optimum at low targets (the solution runs to the
  cap: 0.526, 0.680, 0.793, 0.879 `N^2` for caps of 0, 3, 6, 10 dB at 0 dB target; `v2_e3.log`), so every D3
  number must be quoted with its cap. v1.0 does this by naming the two settings.
- **Differentiability.** `alpha_q(p)` is an integral of a smooth function of `p t` against `t e^{-t}` and is
  smooth for `p > 0` for the Rapp model with integer `s`. Two places are not smooth:
  (i) `p_n -> 0`, where `rho_mn = [R_x]_mn / sqrt(p_m p_n)` is 0/0; the code clamps. Elements are never switched
  off at the solutions found, so this did not bite; a start with a zero row would.
  (ii) The soft limiter: the integrand has a kink at `p t = 1`. The exact `alpha_q(p)` is still smooth, but a
  fixed-node quadrature of a kinked integrand is only piecewise smooth in `p` (a node crosses the kink as `p`
  moves) and has low accuracy. Use closed forms for the limiter. (Not run here; `REVIEW_RESPONSE.md` A8 gives an
  error of 1.7e-3.)
- **Accuracy of the model inside the loop.** Copy C uses one setting (16 terms, 96 nodes) for design and
  evaluation, which removes the mismatch found on copy A (Section 9, R4). At 10 dB drive the truncated series
  holds 0.99958 of the single-beam output power (0.99996 with 40 terms); the remainder is put on the diagonal.
  `v2_e5_small.log`. Quadrature error of the output power at 10 dB drive: `4e-5` (Rapp 2), `9.6e-5` (Rapp 3,
  96 nodes).
- **Method.** The augmented Lagrangian is the right choice.
  - A quadratic penalty needs the penalty weight to grow without limit to meet the SINDR target exactly, and the
    comparison across designs is at *equal* SINDR; the augmented Lagrangian reaches `1e-7` violation at a weight
    of 10 to 250.
  - Successive convex approximation needs a convex surrogate of each constraint. The linear part admits the
    usual ones; the distortion covariance `C_d(R_x)` (products `rho |rho|^{2q}` weighted by `alpha_q(p_m)
    alpha_q(p_n)^*`) has no natural convex majoriser, so a surrogate would be a linearisation inside a trust
    region, i.e. a sequential convex programme with one cone programme of N (K + M) complex variables per
    iteration. Keep it as a cross-check at N = 16, not as the method.
  - Convergence theory: with a subproblem gradient tolerance that goes to zero, limit points where the active
    constraint gradients are independent satisfy the first-order conditions (Liu and Boumal, Proposition 3.2,
    level A for that statement). The code stops the inner solver on SciPy defaults and never checks; F7 and A3.
- **What was verified.** Feasibility by the common evaluator; KKT residual (F7); independence of four random
  starts; the bound of Proposition 1 at every point; a time-domain test exists in the package for one point.

### 3.4 D4 (constant-envelope blocks)

- **Problem of v1.0.** Variables: N x L phases; `y = a_out exp(j theta)`. Constraints per block:
  `−log MSE_k(u_k; theta) >= log(1 + gamma_k)` with a real scaling `u_k > 0` shared by all blocks of a design;
  objective: block-average illumination. This repairs the main defect of v0.2 (Section 9, R2): a real, shared
  scaling means that a rotation of the received constellation counts as error.
- **Objective for multi-user interference with sensing.** The mean-squared-error form is the right one for a
  comparison with Gaussian-signalling designs: it penalises residual interference, self-distortion and noise in
  one number, and for the best scaling `MSE = 1 / (1 + SINDR)`, the same quantity the linear designs use. A
  constructive-interference objective would be tied to one alphabet and could not be compared with D2 and D3.
- **Rate statement.** See 5.3 and F6: the block figure is an achievable rate only for independent symbols and
  in expectation over blocks. Either design with independent symbols and apply Proposition 1 to the pooled
  statistics, or keep the orthogonalisation and call the figure "block SINDR", not a rate.
- **Choice of `u_k`.** The first block chooses `u_k`, the others inherit it. A better and equally cheap rule is
  to alternate: after all blocks are solved, set `u_k` to the pooled least-squares value and re-solve from the
  current phases (A4). On copy A, pinning the scaling to the phase of the linear start cost at most 0.03 dB of
  SINDR at L >= 64 (`v2_e7_d4_pinned.py`), so the effect is small.
- **Block length.** With a fixed scaling the block length matters little: mean `G/N^2` 0.86876, 0.87197, 0.87377
  at L = 16, 64, 256 (5 dB, no limit; `v2_e7.log`, copy A). Below L = K + M the block is a linear precoder in
  disguise and its values are not rates. 3 x 256 is adequate.
- **Constellation.** Gaussian symbols make D4 comparable with D2 and D3 under one metric. Any claim for a
  standard alphabet needs the mutual information of that alphabet through the measured error statistics, for
  all designs alike; the regression SINDR is not it.
- **Non-convexity.** Several stationary points exist (F7). The study starts from the phases of D1c only. Use at
  least three starts for the first block of each operating point and report the spread.
- **Cost.** One solve of N L phases per block: 3 x 256 symbols at N = 16 took part of a 20 to 150 s operating
  point on a loaded machine; a single block of 1024 symbols took 101 s (copy A).

## 4. Proposition 1 and the bounds

- The proof is right. With `v_k = E[y s_k^*]` and unit-power uncorrelated symbols,
  `R_y − sum_k v_k v_k^H` is the covariance of the part of `y` uncorrelated with the symbols, hence positive
  semidefinite; `(R_y, v_k v_k^H)` is feasible for the ideal-amplifier problem at per-element limit
  `max_n [R_y]_nn`, with the same SINR and illumination. The package test builds the equivalent precoder
  `[B W, C_d^{1/2}]` and checks it for one D3 point.
- **Use it per family (F2).** For D2 and D3, `[R_y]_nn = P_out(p_n) <= P_out(p_cap)` because the output power
  grows with the drive. For D4, `[R_y]_nn = a_out^2`. Draw two bounds:
  `D1g` = D1 at `P_out(p_cap)` for the Gaussian designs and `D1e` = D1 at `a_out^2` for D4. `D1c` as defined is
  `max(D1g, D1e)`; it stays valid and says little. On the test instance (leakage limit):

  | target | D1 | D1e (= D1c) | D4 | D1g | D3 | D2 |
  |---|---|---|---|---|---|---|
  | 0 dB | 0.99098 | 0.77137 | 0.75261 | 0.44214 | 0.44014 | 0.44002 |
  | 5 dB | 0.95053 | 0.73254 | 0.66459 | 0.40255 | 0.38767 | 0.38684 |
  | 10 dB | 0.82543 | 0.59245 | 0.41489 | 0.21378 | 0.09905 | 0.09103 |
  | 12 dB | – | 0.41729 | infeasible (10.4 dB reached) | infeasible | infeasible | infeasible |

  Read this way the table says: at 0 and 5 dB every design is within 0.02 to 0.42 dB of the best that its
  radiated power allows; the designs differ because their power limits differ. Distortion costs something only
  at 10 dB (3.3 to 3.7 dB for the Gaussian designs, 1.5 dB for D4).
- The bound "ignores the shape of the amplifier characteristic" (F§4) and is not achievable; the table shows
  how far that matters.
- For D4 the bound holds per block only with orthogonal symbol rows (F6).

## 5. Fairness of the comparison

### 5.1 Equal hardware

"Equal hardware" in v1.0 means: same array, same amplifiers, same leakage limit, each signal family driven as
hard as the limit allows *for a single-element test signal of that family*. Consequences:

- The families radiate different powers (F4). This is a legitimate physical advantage of a low-peak signal,
  but it is an input of the study, fixed before any design is computed, by `waveform.compliant_drive` with a
  pulse-shaped stream of independent unit-modulus symbols. Report D4 − D3 next to the head start at every
  point, and report the sweep of the limit (E2b) as the primary figure for RQ3, because the head start moves
  from 1.1 to 3.7 dB with the limit.
- The drive cap of D4 is derived from a signal with independent phases; the designed blocks are not that
  signal. The measured leakage ratio of the designed array signal is 23.88 to 24.01 dB (F5). F§8 states that
  the limit is measured and not constrained. A point below the limit is not at equal hardware; either reject it
  or back `a_out` off until the measured ratio holds.
- Acceptance must be at the level at which the claim is made. If RQ3 is to "survive pulse shaping", accept
  points on the shaped SINDR, by an outer loop on the target (A5).

### 5.2 Equal DC power

- v1.0 uses the envelope law `P_dc ∝ E|y_n|`. This agrees with the class-B expression of Mollén et al. 2016,
  eq. (69) (level A for that equation and the sentences quoted in Section 12).
- Under this law a constant envelope is the *least* efficient signal at a given DC power below saturation:
  `E|y|^2 >= (E|y|)^2` with equality for a constant envelope. So an equal-DC comparison under this law
  handicaps D4 by construction (0.48 dB at DC load 0.7, 0.79 dB at 0.5 for Rapp 2; `v2_e8_dc.py`), and under
  the mean-power law it would not. The sign of RQ3 at equal DC therefore depends on the law (F4). Report the
  capped fronts under both laws (`dc_load` and `dc_load_rms` are both stored already) and say which amplifier
  class each law stands for.
- Under the leakage limit the Gaussian designs have DC load 0.627 and D4 0.883. A cap of 0.60 barely binds for
  D2 and D3 and removes 3.4 dB of radiated power from D4. Choose the caps relative to the uncapped DC load of
  each front (for example the DC load of D3 at the leakage limit), and state them.
- The D2 search under a cap must be continuous (F1).

### 5.3 The rate metric of D4 (derivation for F6)

Let the symbols `s_k[i]` be independent over `i` and `k`, `CN(0, 1)`, and let the transmit block be a fixed
function of all symbols of the block. For user k:
`I(s_k^L; r_k^L) >= sum_i I(s_k[i]; r_k^L) >= sum_i I(s_k[i]; r_k[i]) >= sum_i log(1 / MSE_k[i])`,
where `MSE_k[i] = E|s_k[i] − u_k r_k[i]|^2` is an expectation over the symbol ensemble. The first step needs
independence over `i`, the last needs a Gaussian `s_k[i]`. By convexity of `log(1/x)`,
`(1/L) sum_i log(1 / MSE_k[i]) >= log(1 / mean_i MSE_k[i])`, and the mean of the ensemble errors is estimated
by the average of the block errors over many blocks. The solver enforces the block error on every block, so the
bound holds if (a) the symbols are independent and (b) the solver succeeds on (nearly) every block. The QR
orthogonalisation violates (a): row k is made orthogonal to rows 1 … k−1, a change of relative size
`sqrt((k−1)/L)` (11 % for the fourth user at L = 256) that depends on the other users' data. The receiver would
have to decode symbols that no independent codebook produced.

## 6. Verification ladder (F§5), step by step

| step | claim in F§5 | state in copy C | missing |
|---|---|---|---|
| 1 | amplifier statistics | outside this lens; `REVIEW_RESPONSE.md` 2.4 item 2 | 16-term series at 10 dB drive |
| 2 | evaluator against time domain | present | – |
| 3 | factorised solver against SDP and certificate | present at N = 16 for one geometry and one target (5 dB) | targets near the feasibility edge; T > 1; rank growth (F9) |
| 4 | Proposition 1; ordering D2, D3, D4 <= D1c <= D1 <= D0 | one D3 point; one D4 block; one study point at 3 dB; max-min ordering | per-family bounds (F2); a non-orthogonal block (it must fail per block and hold pooled) |
| 5 | limiting cases; infeasible targets | D0, D1, D4 one beam; a 40 dB target fails | D2, D3 one-beam value `N^2 P_out(p)`; K = 0 (F12); a certificate (F8) |
| 6 | drive compensation | present | – |
| 7 | waveform | outside this lens | acceptance on shaped SINDR (F5) |
| 8 | blocks share the scaling; pooled >= worst block | present | spread over starts |

Not on the ladder at all, and needed to support the status column of F§4:

- a KKT residual for D3 and D4 (F7, test T3);
- the gradient of the augmented Lagrangian against finite differences for each amplifier model (T4);
- a brute-force or semidefinite cross-check of D3 on a tiny instance (T5);
- the D2 search against an independent root search (T6);
- an infeasibility certificate (T2).

The 16 design tests of copy C pass (`pytest tests/test_satisac_designs.py`: 16 passed in 247 s on the shared
machine). Copy B failed two of 14 because the tests lagged the code by a few minutes; not a finding.

## 7. Algorithms (pseudo-code)

Notation: `eval(scn, W)` is the common analytical evaluator; `tol_s` the one SINDR tolerance (2e-3).

**A0 — phase 1 with certificate (D0, D1, D1c, D1g, D1e).**

```
input: scenario, targets gamma_k, per-element limit P
solve   p* = min t  s.t. SINR_k(W) >= gamma_k, sum_j |W_nj|^2 <= t     (factorised, augmented Lagrangian)
fit     lambda >= 0, mu >= 0, sum(mu) = 1 by non-negative least squares on the stationarity equations
shrink  lambda <- s * lambda until every
        M_k = D(mu) + sum_{j != k} lambda_j h_j h_j^H - (lambda_k / gamma_k) h_k h_k^H  is PSD   (bisection on s)
lower   bound  p_lb = sum(lambda)                      # weak duality: p* >= p_lb for any such (lambda, mu)
if p_lb > P:            return INFEASIBLE (certified)
elif p* <= P (1 + tol): return FEASIBLE, W
else:                   return UNDECIDED               # report as such; never as infeasible
```

Verified with a semidefinite programme for primal and dual (`v2_e13_phase1.py`): values agree to five digits;
the shrunk multipliers lose 0.1 % of the bound.

**A1 — D0 / D1 with rank growth.**

```
M <- 1
repeat
    W <- factorised augmented Lagrangian (K + M columns), start: conjugate beams plus one beam per target
    ub <- dual_bound(scn, W, gamma)                    # existing designs/certificate.py
    if 10 log10(ub / value(W)) <= 0.01 dB: return W, ub
    M <- M + 1                                         # the rank of R was the restriction (F9)
until M > N - K
```

**A2 — D2 with continuous search.**

```
function margin_root(b):                               # b = output back-off in dB
    W_lin(m) <- D1 at limit 10^(-b/10) and targets gamma * 10^(m/10)      (warm start from previous m)
    W_in(m)  <- compensate_drive(W_lin(m), p_cap)
    ok(m)    <- W_lin feasible and all rows reachable and min SINDR(eval(W_in(m))) >= gamma (1 - tol_s)
    bracket: m_hi <- 0; while not ok(m_hi) and D1 feasible at m_hi: m_hi <- max(1, 2 m_hi)   # no fixed top
    if not ok(m_hi): return NONE
    bisect on [m_lo, m_hi] until m_hi - m_lo <= 0.01 dB
    return m_hi, eval(W_in(m_hi))

function d2(dc_cap = None):
    coarse: b on a 0.75 dB grid from the smallest reachable back-off; G(b) <- illumination at margin_root(b)
            (skip b whose DC load exceeds dc_cap)
    refine: golden-section search of G(b) on the bracket around the best grid point, 8 steps;
            with a DC cap also bisect b on  dc_load(b) = dc_cap  and take the better of the two
    return the best point; store b, m, DC load, drive statistics
```

Cost: about 8 solves per back-off with warm starts, as now.

**A3 — D3 with optimality report.**

```
for each start in {D2 point, 0.7 * D1g, D1g scaled to the DC cap, two random starts}:
    for M in {1, 2}:
        (W, tau) <- augmented Lagrangian; inner L-BFGS-B with projected-gradient tolerance eps_j,
                    eps_j <- max(1e-8, 0.1 eps_{j-1}); stop when violation <= 1e-6 and KKT residual <= 1e-5
        report: g(W) (constraints), J = dg/dx (automatic differentiation),
                lambda = nnls(J_active^T, -grad f), residual = |grad f + J_active^T lambda|,
                rank(J_active), max |lambda_i g_i|
keep the best point accepted by eval; store all starts with their values and residuals
bound: D1g at the same targets; store the gap in dB
```

**A4 — D4 with shared scaling, several starts and pooled acceptance.**

```
draw B blocks of L independent Gaussian symbol vectors (no orthogonalisation for a rate claim)
u_k <- best real scaling of the D1e start, k = 1..K
repeat twice:
    for each block: theta <- augmented Lagrangian (phases), constraint -log MSE_k(u_k) >= log(1 + gamma_k),
                    objective block illumination; first block from 3 starts (D1e phases, two perturbed)
    u_k <- Re(sum over all blocks of r_k s_k^*) / (sum |r_k|^2 + B L)          # pooled least squares
evaluate pooled: one regression over all blocks; illumination = average over blocks
bound: with independent symbols apply Proposition 1 to the pooled (R_y, v_k); with orthogonal rows per block
```

**A5 — one operating point of a front, accepted at the level of the claim.**

```
for design in {D2, D3, D4}:
    g <- gamma
    repeat up to 4 times:
        point <- design(scn, targets g, limits)
        s <- shaped min SINDR of the point (waveform evaluator)
        if s >= gamma (1 - tol_s) and measured leakage ratio >= limit: accept; break
        g <- g * gamma / s                                # raise the design target by the shortfall
        if leakage ratio < limit: reduce the drive cap or a_out by 0.1 dB
    store achieved (rate, illumination) at symbol rate and shaped, the design target used, the bound of the family
```

## 8. Common Python interface for `src/satisac`

The package has `Scenario`, `DriveLimits`, `DesignResult` (linear precoders only), `ConstantEnvelopeResult`,
`PooledBlocks`, `Evaluation`, `WaveformEvaluation`, and dictionaries in `study`. The proposal keeps the existing
classes and puts one thin layer on top, so that a front is a list of one record type.

```python
from dataclasses import dataclass, field
from typing import Literal
import numpy as np


@dataclass(frozen=True)
class Spec:
    """What is asked of a design at one operating point."""

    gamma: np.ndarray  # (K,) SINDR targets, linear
    limits: "DriveLimits"  # p_gauss, a_out, p_out_gauss, p_out_ce (two limits, not their maximum)
    dc_cap: float | None = None
    dc_law: Literal["envelope", "rms"] = "envelope"
    accept_on: Literal["symbol", "shaped"] = "symbol"
    sindr_tol: float = 2e-3  # the one acceptance tolerance


@dataclass(frozen=True)
class Signal:
    """A transmit signal in one of two forms; everything downstream takes this."""

    kind: Literal["linear", "blocks"]
    w: np.ndarray | None = None  # (N, K + M) amplifier-input precoder
    x: np.ndarray | None = None  # (N, L_total) amplifier-input samples (blocks side by side)
    symbols: np.ndarray | None = None  # (K, L_total)
    rx_scaling: np.ndarray | None = None  # (K,) real, for kind == "blocks"


@dataclass(frozen=True)
class Certificate:
    status: Literal["optimal", "stationary", "feasible", "infeasible", "undecided", "failed"]
    violation: float  # largest constraint violation in the solver's model
    kkt_residual: float | None = None
    multipliers: np.ndarray | None = None
    upper_bound: float | None = None  # bound of the design's own family (dual value)
    gap_db: float | None = None
    starts: tuple = ()  # (label, value, residual) of every start


@dataclass(frozen=True)
class Design:
    name: Literal["D0", "D1", "D1g", "D1e", "D2", "D3", "D4"]
    signal: Signal | None
    value: float  # objective in the solver's own model
    certificate: Certificate
    info: dict = field(default_factory=dict)  # back-off, margin, block length, seconds, ...


@dataclass(frozen=True)
class Evaluation:
    """Achieved figures of a Signal; the only source of numbers in tables and figures."""

    level: Literal["analytic", "block", "shaped"]
    sindr: np.ndarray  # (K,)
    illum_total: np.ndarray  # (T,)
    illum_linear: np.ndarray | None  # (T,) without the distortion part
    p_in: np.ndarray  # (N,)
    p_out: np.ndarray  # (N,)
    envelope: np.ndarray  # (N,) mean output amplitude
    aclr_db: float | None = None

    def rate(self):
        return np.log2(1.0 + self.sindr)

    def dc_load(self, law="envelope"): ...


def solve(name: str, scn: "Scenario", spec: Spec, **options) -> Design: ...
def evaluate(scn: "Scenario", signal: Signal, level: str = "analytic", **options) -> Evaluation: ...
def accept(
    ev: Evaluation, spec: Spec
) -> bool: ...  # the one acceptance rule, used for every design
def family_bound(scn: "Scenario", spec: Spec, family: Literal["gaussian", "ce"]) -> Design: ...
```

Rules that the layer enforces: no design is scored by its own solver; `accept` is the only place the tolerance
appears; every record carries the bound of its own family and a status that separates "infeasible" from
"failed"; `DriveLimits` keeps the two output-power limits apart.

## 9. Findings on copy A (formulation v0.2) that copy C has repaired

Kept for traceability; none of these is an open finding.

| id | v0.2 defect, measured on copy A | repair in copy C | check on copy C |
|---|---|---|---|
| R1 | D2 was input-referred with a margin grid of 0 to 4 dB while the gain compression needed 7 to 15 dB of margin at overdrive. The study's D2 was 0.4615 (5 dB) and 0.6755 (0 dB); with a root-found margin 0.6385 and 0.8458. D3's apparent gain 1.63 and 1.14 dB was really 0.22 and 0.17 dB. `v2_e4c_study_point.py`, `v2_e4d_d2_root_snap.py`. | output-referred D2 with drive compensation; margin bisection between grid values | partly: F1 and F3 remain |
| R2 | D4 fitted one complex gain per block. The phase of that gain wandered by more than 3 rad between blocks; one gain over all blocks gave −10.6 dB (L = 4), −8.9 dB (L = 64), −2.1 dB (L = 256) relative to the target. Pinning the phase cost at most 0.03 dB at L >= 64. `v2_e6_d4.py`, `v2_e7_d4_pinned.py`. | real scaling shared by all blocks; pooled evaluation | pooled SINDR 5.0004 dB at a 5 dB target, three blocks (`v2_c1_cap.log`) |
| R3 | DC law `sqrt(P_sat E|y|^2)`: against the class-B law it withheld 0.48 / 0.79 dB of output power from a Gaussian-driven element at DC load 0.7 / 0.5, while the constant-envelope figure was exact. `v2_e8_dc.py`. | envelope law, both stored | F4 states the consequence |
| R4 | Solver used 12 terms and 64 nodes, evaluator 16 and 96; at the drive cap the achieved SINDR was 0.0054 dB below target, 0.0095 dB against a 40-term reference, beyond the 2e-3 slack. `v2_e3_d3.py`. | one setting (16, 96) | D3 min SINDR 5.0000 dB |
| R5 | "M is an output" in the text; fixed input in the code. | sentence removed | F9 (value of M still not stated) |
| R6 | D1 at `P_sat` as the only bound. | D1c | F2 (one bound for two families) |

## 10. Index of numerical evidence

All under `/tmp/claude-0/s/956804330469/scratchpad/c3review/opt/`. "Copy" is the code the run used.

| script | log | copy | what it shows |
|---|---|---|---|
| `v2_e1_sdr.py` | `v2_e1_sdr.log` | A | rank-one recovery in 24 cases; rank of the solver's sensing block; element powers |
| `v2_e1b_eq_dual.py`, `v2_e1c_eq_boundary.py` | printed | A | dual programme equals primal; equality and inequality forms agree in 33 cases |
| `v2_e2_fo_linear.py` | `v2_e2_fo_linear.log` | A | factorised solver equals the semidefinite value, M = 0, 1, 2 |
| `v2_e3_d3.py` | `v2_e3.log` | A | D3 values, dependence on the drive cap, on M, on the start; solver against evaluator |
| `v2_e5_small.py` | `v2_e5_small.log` | A | quadrature and truncation errors; K = 0 limits; one-beam values |
| `v2_e6_d4.py`, `v2_e7_d4_pinned.py`, `v2_e7b_d4_conv.py` | `v2_e6_g5.log`, `v2_e7*.log`, `v2_e7b.log` | A | D4 block length, free and pinned gain, bound with and without orthogonal symbols, spread over starts |
| `v2_e8_dc.py` | printed | – | the two DC laws for a Gaussian-driven Rapp element and for a constant envelope |
| `v2_e9_cert.py` | `v2_e9.log` | A | package certificate; the T = 3, M = 0 gap |
| `v2_e10_boundary.py` | `v2_e10.log` | A | largest feasible target by two methods; illumination at the edge |
| `v2_e11_kkt.py` | `v2_e11.log` | A | KKT residual, active sets and rank for D3 at 0, 5, 10 dB |
| `v2_e12_misc.py` | `v2_e12.log` | A | D1 at `P_out(10 dB)` = 0.9149: 0.90590 / 0.86618 / 0.73643 |
| `v2_e13_phase1.py` | `v2_e13.log` | – | phase-1 primal and dual; certificate of infeasibility |
| `v2_b1_study.py` | `v2_b1_cap.log`, `v2_b1_cap10.log`, `v2_b1_aclr.log` | B | `study.point` under both settings |
| `v2_b1_study.py` | `v2_c1_cap.log`, `v2_c1_aclr.log`, `v2_c1_aclr10.log` | C | the same on copy C; targets 0, 5, 10, 12 dB |
| `v2_b2_d2_root.py` | `v2_b2_cap.log`, `v2_b2_cap10.log`, `v2_b2_aclr.log` | B | smallest sufficient margin per back-off |
| `v2_b3_limits.py` | `v2_b3.log` | B | head start against the leakage limit; family bound; defects F12 to F14 |
| `v2_c2_bound.py` | `v2_c2.log` | C | family bound at 0, 5, 10, 12 dB |
| `v2_c3_dc.py` | `v2_c3.log` | C | DC-capped points of D2, D3, D4 |
| `v2_c4_d2_dc.py` | `v2_c4.log` | C | D2 under a DC cap with a continuous back-off |

## 11. Tests that would prove each solver right

"Exists" refers to copy C.

| id | test | pass criterion | exists |
|---|---|---|---|
| T1 | D0, D1 against the semidefinite programme, N = 16, three geometries, targets at 0.5 / 0.9 / 0.99 of the largest feasible, T = 1 and T = 3 | value within 1e-4 relative; dual gap <= 0.01 dB; rank growth triggers for T = 3 | one geometry, one target |
| T2 | phase 1: target above the edge | certified infeasible (`p_lb > P`); a target below the edge is feasible; a truncated run returns "undecided" | no |
| T3 | KKT residual of D3 at three targets and two drive caps | residual <= 1e-5 of the objective gradient; active Jacobian of full row rank | no (run here: 1.6e-7) |
| T4 | gradient of the augmented Lagrangian against central differences, Rapp 2, Rapp 3, soft limiter, at a random W and at a W with one row scaled by 1e-3 | relative error <= 1e-5 (limiter: with closed forms) | no |
| T5 | D3 on N = 4, K = 1, T = 1 against a dense multi-start (200 random starts) | no start exceeds the reported value by more than 1e-3 | no |
| T6 | D2 search against an independent root search of the margin on a fine back-off grid (0.1 dB), with and without a DC cap | reported value within 0.02 dB; DC load within 0.5 % of the cap when the cap binds | no (fails now: F1, F3) |
| T7 | ordering with family bounds at every stored point: D2, D3 <= D1g; D4 <= D1e; D1g, D1e <= D1 <= D0 | holds within 1e-6 relative | D1c only |
| T8 | one beam, K = 1, user = target: D2 and D3 give `N^2 P_out(p_cap)`; D4 gives `N^2 a_out^2`; D1 gives `N^2` | within 1e-3 relative | D0, D1, D4 |
| T9 | K = 0: every solver returns the full beam of its family | no exception | no (F12) |
| T10 | D4, independent symbols, 8 blocks: per-block bound may fail, pooled bound holds; pooled SINDR >= target (1 − tol) | as stated | orthogonal rows only |
| T11 | D4 spread over five starts of the first block | spread reported; best start within 0.1 dB of the stored value | no |
| T12 | acceptance: one tolerance for D2, D3, D4, read from one constant | a grep-level test on the call sites, plus equality of the achieved SINDR floors | no (F10) |
| T13 | shaped acceptance (if RQ3 is claimed after shaping): every stored point has shaped SINDR >= target (1 − tol) and leakage ratio >= limit | as stated | no (tolerance 1.5 dB in the study test) |
| T14 | quadrature order guard | `order > 250` raises | no (F13) |

## 12. Sources and read levels

Level A = full text of the stated version available and the named passages read; B = abstract or metadata
only. Files are under `/tmp/claude-0/s/956804330469/scratchpad/c3lit/`.

| work | version read | level | passages relied on |
|---|---|---|---|
| X. Liu, T. Huang, N. Shlezinger, Y. Liu, J. Zhou, Y. C. Eldar, "Joint transmit beamforming for multiuser MIMO communications and MIMO radar", 2020 | arXiv:1912.03420 | A (named passages) | constraint (32c) `[R]m,m = Pt/M`; "Theorem 1. There exists a global optimum for (32) … satisfying rank(R̃k) = 1"; "the global optimum to (32) may not be unique and convex optimization software may not give a rank-one solution"; recovery (33), (34) |
| H. Hua, J. Xu, T. X. Han, "Optimal transmit beamforming for integrated sensing and communication", 2023 | arXiv:2104.11871 | A (named passages) | Proposition 5: "There always exist globally optimal solutions to problems (SDR4) and (SDR5) … rank(T̃k) = 1"; Section on line-of-sight channels: "the dedicated radar signals are not needed in this special case with LOS communication channels" (for their receivers of type I and their problem (P4), total power) |
| C. Mollén, E. G. Larsson, T. Eriksson, "Waveforms for the massive MIMO downlink: amplifier efficiency, distortion and performance", 2016 | arXiv:1510.01397 | A (named passages) | eq. (69) `η = (π/4) E[g²(|u_m(t)|)] / (A_max E[g(|u_m(t)|)])`; "η ≤ π/4, with equality only if the continuous-time input signal um(t) has perfectly constant envelope and the amplifier operates in saturation"; "the efficiency is not a simple function of the backoff, but it depends on the signal type"; "discrete-time constant-envelope precoding, seems to consume roughly the same amount of power as the conventional precoding schemes" |
| S. K. Mohammed, E. G. Larsson, "Per-antenna constant envelope precoding for large multi-user MIMO systems", 2013 | arXiv:1201.1634 | A (eq. (18) only) | an achievable-rate expression for constant-envelope precoding exists in closed form as a bound; not used numerically |
| C. Liu, N. Boumal, "Simple algorithms for optimization on Riemannian manifolds with constraints", 2020 | arXiv:1901.10000 | A (Proposition 3.2 only) | "if at each iteration k the subsolver produces a point x_{k+1} satisfying ‖grad_x L_ρk(x_{k+1},λ_k,γ_k)‖ ≤ ϵ_k, and if the sequence {x_k} has a limit point x ∈ Ω where LICQ is satisfied, then x satisfies KKT conditions" |
| S. R. Aghdam, S. Jacobsson, U. Gustavsson, G. Durisi, C. Studer, T. Eriksson, "Distortion-aware linear precoding for massive MIMO downlink systems with nonlinear power amplifiers", 2020 | arXiv:2012.13337 | A (p. 17 only) | "Due to the non-convexity of the problem, Algorithm 1 does not provide global optimality guarantees, i.e., it can return a local maximum … we repeat it with multiple initializations" |
| A. Lapidoth, "Nearest neighbor decoding for additive non-Gaussian noise channels", 1996 | doi 10.1109/18.532892 | B | existence and topic only; the bound in 5.3 is derived here, not quoted |
| W. Zhang, "A general framework for transmission with transceiver distortion and some applications", 2012 | doi 10.1109/TCOMM.2011.121211.110222 | B | existence and topic only |

The Hua et al. result on line-of-sight channels is for a total-power constraint and their gain-maximisation
problem; it is quoted as context for F9, not as a proof that M = 0 suffices here (F9 shows a case where it
does not under a per-element limit with T = 3).

## 13. Questions for the candidate

1. Is D2 allowed a continuous back-off (a level-controlled payload) or only steps? If steps, state the step
   and apply it to every design.
2. Which claim does RQ3 make: at symbol rate, or after pulse shaping? The acceptance level follows from it.
3. Which amplifier class does the DC law stand for? The sign of RQ3 at equal DC depends on it (F4).
4. Is the rate of D4 to be an achievable rate (independent symbols, pooled bound) or a block figure with exact
   per-block bound (orthogonal rows)? Both cannot be had at once (F6).
5. What is M in each experiment, and is the rank of R allowed to grow when the certificate shows a gap?
