# Review of `docs/c3/FORMULATION.md` (v0.1) — lens: optimisation

Date: 2026-12-22. Object reviewed: the design table of section 4 and the verification ladder, with the parts of
section 3 they depend on. Nothing in the repository was changed by this review except this file.

## 0. Method, evidence and limits

- Derivations are given inline. Numerical evidence comes from eight small scripts (N = 16, one process, SCS for
  the semidefinite programmes). All scripts and their inputs are in
  `/tmp/claude-0/s/956804330469/scratchpad/c3review/opt/` (scratch space, not part of the repository; copy them
  into `scripts/c3/review/` if they are to be kept).
- Test instance unless stated: 4x4 half-wavelength array (N = 16), K = 3 users on a circle around one sensing
  direction at boresight (T = 1), radius 0.5, 1 or 2 half-power beamwidths, full-array single-user
  signal-to-noise ratio N² g = 20 dB at P_sat per element, noise power 1, P_sat = 1, Rapp p = 2.
  `G/N²` below is the illumination min_t a_t^H R a_t divided by N² P_sat (1 = full array gain at saturation).
- Scripts E2, E2b, E3, E4 and E7 import modules of the uncommitted working tree (`src/satisac/pa.py`,
  `designs/sdr.py`, `designs/firstorder.py`, `designs/constant_envelope.py`) read-only. Those modules were being
  edited while the review ran (the signature of `solve_constant_envelope` changed between two runs), so numbers
  from them describe the working tree at the time of the run. E1, E5, E6 and E8 are standalone.
- Read levels of sources: A = full text of the stated version, only the named sections read; B = abstract only;
  C = title and metadata only. The list is in section 11. No statement about a paper goes beyond its level.
- Not done: N > 16, Ka-band link budgets, the Cramér–Rao metric S2 as an objective, AM/PM, any experiment with
  finite constellations. Every numerical statement below holds for the instances named and is not a general law.

## 1. Verdict

The convex part (D0, D1) is sound once the variables are named correctly. The non-convex part is not yet a set of
well-posed problems: D2 as written can never meet its own targets, D3 has no finite optimum without a drive
limit that the draft does not contain, D4 has no defined rate metric, and the comparison in the form "same
target γ for every design" breaks because the feasible ranges of the designs differ by many dB. The headline
claim of RQ3 ("no back-off, no distortion") is true only in a symbol-rate model; with pulse shaping it is not,
and a verified source reports 8 dB back-off for constant-envelope precoding under an adjacent-channel limit.
All of this is repairable; sections 6–8 give a concrete proposal.

One structural fact is missing from the draft and should organise it:

> **Bound.** Any transmitter whose per-element mean output power is at most P_sat — D2, D3 and D4 included —
> achieves a pair (SINDR by linear regression on the user symbols, illumination a^H R_y a) that a linear precoder
> with ideal amplifiers and per-element power at most P_sat also achieves. So D1 at p_elem = P_sat is an upper
> bound for D2, D3 and D4, and D0 is an upper bound for D1.

Proof. Write the radiated vector as y = F s + e with F = E[y s^H] (s the K unit-power user streams) and
E[e s^H] = 0. The regression SINDR of user k is |h_k^H f_k|² / (Σ_{j≠k} |h_k^H f_j|² + h_k^H C_e h_k + 1). The
linear precoder [F, C_e^{1/2}] with Gaussian streams has the covariance F F^H + C_e = R_y, hence the same
per-element powers, the same illumination, and exactly this SINR. ∎ (The working tree states this for D4 in
`ConstantEnvelopeResult.equivalent_linear`; the draft does not state it at all.) Consequences: the loss tables
should be against D1, not only against D0; "D3 ≤ D1" and "D4 ≤ D1" are free invariant tests; a result above the
D1 front is a bug or a finite-sample artefact (one is shown in 3.5).

## 2. Numerical evidence (index)

| ID | Script | What it shows |
|---|---|---|
| E1 | `e1_sdr.py` (+ `common.py`) | D0/D1 by semidefinite relaxation, 15 instances: rank-one recovery exact; equality and inequality per-element constraints give the same optimum; solver returns high-rank sensing remainders; `infeasible` at γ = 15 dB for separations ≤ 1 beamwidth |
| E2, E2b | `e2_bm_rank.py`, `e2b_bm_multi_target.py` | factorised first-order solver reaches the relaxation optimum with M = 0 dedicated streams in 7 instances (T = 1 and T = 3); no spread over random starts |
| E3 | `e3_amp.py` | single beam: illumination with distortion grows monotonically with drive; D1 design scaled by any common back-off misses its SINR target by ≥ 3 dB |
| E4 | `e4_d3.py` | D3 optimum sits on the drive cap at γ = 0 dB and changes with the cap; interior optimum at γ = 10 dB with G/N² 7.6 dB below D1 |
| E5, E5b | `e5_quad_pulse.py`, `e5b_pulse_overdrive.py` | quadrature error of the Bussgang gain under overdrive; constant-envelope symbols after root-raised-cosine shaping have 4.0 dB PAPR |
| E6 | `e6_d4.py` | constant-envelope per-symbol rule: valid and invalid rate proxies, fresh-symbol check, block-length noise, local optima |
| E7 | `e7_block_overfit.py` | block-level constant-envelope design: result depends on block length and exceeds the D1 bound at L = 2 |
| E8 | `e8_limiter_closed_form.py` | closed forms for the soft limiter; class-B efficiency depends on the envelope distribution |

## 3. Design by design

### 3.1 D0 — total power, ideal amplifier

Statement of the problem that the table implies (noise power 1 after normalisation):

    maximise τ over W_1..W_K ⪰ 0, W_s ⪰ 0, τ          with R = Σ_k W_k + W_s
    s.t.  a_t^H R a_t ≥ τ                                  t = 1..T
          (1 + 1/γ_k) h_k^H W_k h_k − h_k^H R h_k ≥ 1      k = 1..K
          tr(R) ≤ P.

- **Convexity.** Linear objective, linear and semidefinite constraints: convex. It is convex in
  (W_1..W_K, W_s), not "in R": the SINR constraints are not functions of R alone. For a different objective
  that depends on R only (S2: the Fisher matrix is linear in R, and the Cramér–Rao bound enters through a Schur
  complement — Liu et al. 2022, level A, section IV, "it can be relaxed into a convex problem by using the
  classical SDR technique") the same structure holds.
- **Tightness and recovery.** Given any optimum, w_k = W_k h_k / sqrt(h_k^H W_k h_k) and
  W_s' = R − Σ_k w_k w_k^H keep R (hence objective and power constraints) and h_k^H W_k h_k (hence the SINR
  constraints), and W_s' ⪰ 0 by the Cauchy–Schwarz inequality. This is Theorem 1 and equations (33)–(34) of
  Liu et al. 2020 (level A, arXiv v2, section IV and appendix A: "There exists a global optimum for (32) …
  satisfying rank(R̃_k) = 1"); Hua et al. 2023 prove the same for the max–min beampattern-gain problem
  (level A, arXiv:2104.11871, Propositions 1–2). E1 confirms it: in all 9 feasible D0/D1 pairs the recovered
  precoder meets min_k SINR_k/γ = 1.0000, the remainder has smallest eigenvalue ≥ −2.4e-7, and the user blocks
  returned by SCS are already rank one (second-to-first eigenvalue ratio ≤ 1.2e-8).
- **The condition hidden in "tight".** The construction needs as many extra streams as rank(W_s'), which can be
  N (in Liu et al. the radar precoder is square). The draft fixes "M dedicated sensing streams" without saying
  what M is. With M fixed the problem in W is not the relaxed problem. See 3.2 for what the experiments say.
- **Feasibility.** With P fixed the SINR targets can be infeasible. E1: γ = 15 dB is reported `infeasible` by
  SCS for separations 0.5 and 1 beamwidth although the single-user full-array ratio is 20 dB; γ = 19 dB is
  infeasible for all three separations. The draft does not say what a design returns in that case, and section 5
  lists γ ∈ {0, 5, 10, 15} dB as if every point existed. Needed: a phase-1 problem (largest common SINR, by
  bisection on feasibility of the same programme; quasi-convex) per scenario and per design, a status field,
  and targets expressed relative to that maximum. Near the boundary SCS returns `*_inaccurate` statuses; treat
  them as "undecided" and tighten, never as optimal.
- **Scaling.** In SI units β_k is of order 1e-15 and conic solvers fail. Normalise: noise power 1, P_sat = 1,
  h_k = sqrt(g_k) a(u_k) with g_k the per-element signal-to-noise ratio at saturation; divide the illumination
  by N² P so τ ∈ [0, 1]. (The working tree does this; the draft should say it, because it defines the units of
  every reported number.)
- **Hardware.** D0 is not realisable with P_sat per element: in E1 the optimal D0 solution has per-element powers
  between 0.30 and 1.72 times P/N (sep 0.5, γ = 10 dB). It is a bound, not a design at "equal hardware".

### 3.2 D1 — per-element power

Same programme with [R]_nn ≤ P/N or [R]_nn = P/N in place of the trace constraint.

- **Is it convex with dedicated sensing streams and equality constraints?** Yes. [R]_nn = P/N is an affine
  equality in (W_1..W_K, W_s). The recovery of 3.1 leaves R unchanged, so it preserves equality constraints as
  well; Liu et al. 2020 use exactly the equality form ("the transmit power of each antenna is identical",
  their (31c)/(32c)). The claim in the table is correct with the two caveats of 3.1 (variables; M).
- **Equality or inequality.** In all 12 feasible instances of E1 the inequality form returned every element at
  the limit (p_n ∈ [1.000, 1.000]) and the same optimum as the equality form to four digits. I have no proof
  that this always holds (adding power on one element raises the interference at every user by g_k times that
  power, so tightness is not automatic). Recommendation: make the equality form the default D1 — it costs
  nothing in the tested instances, it gives every element the same input back-off, and that is what makes "the
  common back-off" of D2 a single number.
- **How many sensing streams.** SCS returns sensing remainders of rank 6–11 (of 16) for D1 and 1–16 for D0
  (E1), but these are artefacts of a non-unique optimum: the factorised solver with M = 0 (user beams only)
  reaches the relaxation optimum to 0.000 dB in all 7 instances tried, including T = 3 (E2, E2b). This agrees
  with two sources: Hua et al., Proposition 4 (level A; for line-of-sight users the relaxation without radar
  signals is tight for their matching criterion) and Attiah and Yu 2026 (level B, abstract: without interference
  cancellation and for one target, "when K ≥ 2, exactly K beamformers should be used, i.e., communication
  beamformers alone are already sufficient"; their sensing metric is the Cramér–Rao bound). Consequences:
  (a) M is an outcome to report, not a parameter to fix; (b) the draft's "dedicated sensing streams" may be
  unnecessary in exactly the line-of-sight setting of the thesis — check before building the narrative on them;
  (c) if a low-rank factor is wanted from the relaxation, a rank-reduction step is required (Huang and Palomar
  2010, level B: "rank reduction procedures to achieve a lower rank solution"; Pataki 1998, level B: "upper
  bounds on the rank of extreme matrices"). The quantitative bound Σ rank² ≤ number of constraints that I
  remember from these papers was not checked against their text.
- **RQ1 risk.** The loss of D1 against D0 in E1 is between 0.00 and 0.38 dB (largest at 0.5 beamwidth,
  γ = 10 dB: 0.3881 → 0.3554). Line-of-sight channels have unit-modulus entries, so little is lost by
  equalising element powers. If this holds at 8x8, RQ1 has a short answer ("almost nothing in sensing gain"),
  and the interesting quantity becomes the spread of element powers of D0 (5.4 dB between 0.30 and 1.72 above),
  which is what hurts when D0 is driven through real amplifiers.

### 3.3 D2 — distortion-unaware design through the amplifiers

- **As written it cannot meet its targets.** D1 makes the SINR constraints active (E1: min SINR/γ = 1.0000).
  Scale that precoder by any common factor c ≤ 1 and pass it through the amplifier: the linear gain drops
  (|b| < 1), distortion is added, noise stays. So SINDR_k < γ_k for every back-off. E3(b), Rapp p = 2,
  1 beamwidth: with γ = 5 dB the achieved min SINDR/γ is −3.01 dB at 0 dB back-off and falls monotonically to
  −14.0 dB at 15 dB; with γ = 10 dB it is −4.13 dB at 0 dB and −15.0 dB at 15 dB (Monte Carlo, 2e5 symbols,
  agrees: −3.03 and −4.17 dB). The "one-dimensional search over the common back-off" therefore returns
  "0 dB, target missed" in a noise-limited link, and D2 is infeasible by construction in a constraint-form
  comparison. That would make D3 look better than it is.
- **A sound D2.** For each back-off IBO redesign D1 with p_elem = P_sat/IBO and with design targets
  γ_k · m (margin m ≥ 1), evaluate with the amplifier, and keep the achieved pair (min rate, illumination). The
  search is two-dimensional (IBO, m). Report the upper envelope of the achieved points; the point that maximises
  achieved illumination subject to achieved SINDR ≥ γ is the D2 entry of a constraint-form table. (The working
  tree's `best_backoff` does this; the draft has to be brought in line.)
- **"D0 driven through the amplifiers" has no common back-off.** The element powers of D0 differ by up to 5.4 dB
  (3.1), so IBO_n differs per element. Define the back-off of that variant by the most loaded element, or drop it.
- **D2 ≤ D3 as a test.** Every D2 precoder is a feasible point of D3 (same amplifier, drive below the cap). D3
  started from the best D2 point must return at least its value.

### 3.4 D3 — distortion-aware design

**Not well posed as written.** "per-element P_sat" is not a constraint: the Rapp output never exceeds A_sat. The
only remaining constraints are the SINDR targets, and the objective a^H R_y a with R = R_y rewards output power:

- Single beam (E3a): G/N² = P_out(p) exactly; 0.539 at 0 dB input back-off, 0.696 at −3 dB, 0.915 at −10 dB,
  0.990 at −20 dB (Rapp p = 2). The supremum 1 is approached only for infinite drive.
- Multi-user (E4, γ = 0 dB): the optimum puts every element on the drive cap, and its value depends on the cap:
  G/N² = 0.680, 0.878, 0.922 for a cap of 3, 10, 20 dB above the saturation input power. With the linear part
  only (R = B R_x B^H) the picture is the same (0.623, 0.743, 0.760).
- At γ = 10 dB the optimum is interior (drive −0.1 … +2.0 dB) and independent of the cap; at γ = 5 dB most
  elements are still on the cap.

So in the sensing-dominated part of the front the "solution" is whatever bound the implementation puts on the
drive. The draft must contain that bound and justify it. Options, in order of physical content:
(1) a drive limit p_n ≤ p_max from the amplifier data sheet (absolute maximum input); (2) a limit on radiated
distortion, e.g. tr(C_d) ≤ ε tr(R_y) or the S3 metric as a constraint — this is the regulatory side the draft
already names but only reports; (3) both. Note that the infinite-drive limit of D3 is hard-limited Gaussian
precoding, y_n = A_sat exp(j arg x_n): a constant-envelope signal. D3 with a large cap and D4 are two ends of one
family, and the phase-only version of a D1/D3 precoder is the natural starting point and lower bound for D4.

**Feasibility.** With Gaussian signalling the SINDR has a ceiling set by the amplifier, not by the link: for one
beam the signal-to-distortion ratio at the user is |b|²p / (P_out − |b|²p) = 34.7, 23.2, 17.2, 13.0, 10.2 dB at
10, 6, 3, 0, −3 dB input back-off (Rapp p = 2; p = 3: 41.3, 25.1, 17.5, 12.7, 9.7 dB), and 5.63 dB for the hard
limiter (E3a, E8). Backing off to raise the ceiling costs output power, so the largest feasible γ of D3 is far
below that of D1: in E4, γ = 10 dB leaves G/N² = 0.145 for D3 against 0.825 for D1 (−7.6 dB). A target grid in
γ will have D3 missing or collapsing where D1 is comfortable. The solver must return the phase-1 value (largest
common SINDR) and a status; the comparison must be made on achieved pairs (section 5).

**A sound formulation.**

    variables   W ∈ C^{N×(K+M)}, τ ∈ R                       (2N(K+M)+1 real unknowns; M from 3.2, start with 0 or 1)
    model       R_x = W W^H, p = diag(R_x), (b, C_d) = Bussgang series of 3.2, R_y = B R_x B^H + C_d
    maximise    τ
    s.t.        τ − a_t^H R_• a_t / (N² P_sat) ≤ 0            t = 1..T   (R_• = R_y or B R_x B^H, stated)
                log γ_k − log SINDR_k(W) ≤ 0                  k = 1..K
                p_n / p_max − 1 ≤ 0                           n = 1..N
                [tr(C_d) − ε tr(R_y)] / (N P_sat) ≤ 0          optional distortion budget

- *Scaling.* P_sat = 1, noise 1, illumination divided by N² P_sat, SINDR in logarithms (the ratio spans decades
  and its gradient vanishes at high values), power constraints as ratios. Then every constraint and τ are O(1)
  and one penalty parameter serves all rows.
- *Differentiability.* α_q(p) = sqrt(p/(q+1)) ∫ t e^{−t} G(pt) L_q^{(1)}(t) dt is smooth in p > 0 for a smooth
  gain G (differentiate under the integral), so the model is differentiable in W wherever all p_n > 0. Three
  places need care. (a) p_n → 0: ρ_mn = R_mn / sqrt(p_m p_n) is singular. Use the equivalent form
  [C_d]_mn = Σ_{q≥1} c_q(p_m) c_q(p_n)^* R_mn |R_mn|^{2q} with c_q(p) = α_q(p) / p^{q+1/2}, which is bounded at
  p → 0 when G is analytic at 0 (L_q^{(1)} is orthogonal to t^j, j < q, under the weight t e^{−t}, so the
  integral is O(p^q)); or keep p_n ≥ p_floor (60 dB below saturation) as an explicit constraint. A clamp
  max(p, 1e-30) makes the function continuous but gives a zero or meaningless gradient for a switched-off
  element. (b) |R_mn|^{2q} is differentiable (it is (R R^*)^q), no issue; |R_mn| alone would not be. (c) Fixed
  Gauss–Laguerre nodes under overdrive: the knee of G(pt) sits at t ≈ 1/p, below the first nodes. E5: at +20 dB
  drive the relative error of P_out is 7e-3 (64 nodes), 3e-3 (96), 1e-6 (200) for p = 2, and for a sharp knee
  (p = 10) 5e-3 already at +10 dB with 64 nodes. E4 shows the consequence in the working tree: at a 20 dB cap the
  design is flagged feasible by the solver (64 nodes, q ≤ 12) but the evaluator (96 nodes, q ≤ 16) finds
  min SINDR/γ = 0.984. Fix: cap the drive at ≤ 10 dB, use the same series order and node count in solver and
  evaluator (or evaluate at higher accuracy and report the mismatch), or split the integral at the knee. For the
  soft limiter the quadrature of the kinked integrand is only piecewise smooth in p; use the closed forms
  b = 1 − e^{−c} + (sqrt(π c)/2) erfc(sqrt c), P_out = p (1 − e^{−c}), c = A_sat²/p (unit small-signal gain),
  which E8 confirms against adaptive quadrature to six digits and against Monte Carlo.
- *Series truncation.* With the missing power put on the diagonal (working tree, `tail="diagonal"`), the
  single-beam illumination — the worst case, all |ρ| = 1 — is exact to 4 digits down to −3 dB back-off and low
  by 0.12 % at +10 dB drive and 1.2 % at +20 dB (q ≤ 12, E3a). Acceptable inside a 10 dB cap; say so.
- *Method.* Penalty alone needs ρ → ∞ for feasibility to 1e-5 and L-BFGS then stalls. Successive convex
  approximation needs a convex surrogate of SINDR and illumination that is tight at the current point; with b
  and C_d depending on diag(R_x) and on |ρ|^{2q} there is no natural one, and "freeze B and C_d, solve the
  D1-like programme, repeat" is a fixed-point heuristic without a descent property. The augmented Lagrangian
  (Powell–Hestenes–Rockafellar form for inequalities) with a quasi-Newton inner solver and reverse-mode
  differentiation is the right primary method: all functions are smooth, there are only K + T + N (+1)
  constraints, and the multipliers come out as a by-product for the optimality test. Use the fixed-point
  semidefinite iteration as an independent cross-check and as a starting point, not as the solver. Algorithms in
  section 6.
- *Local optima.* E4: five random starts gave the same value to four digits at γ = 0, 5, 10 dB (0.8784, 0.6715,
  0.1448). At N = 16 the landscape looks benign; keep multi-start (cheap) and report the spread, do not claim
  global optimality. Aghdam et al. 2020 (level A, arXiv:2012.13337, section IV) solve the related sum-rate
  problem by projected gradient and state that "Algorithm 1 does not provide global optimality guarantees".

### 3.5 D4 — constant-envelope symbol-level transmission

The table entry ("per-block optimisation on the complex-circle manifold: multi-user interference energy against
sensing gain") leaves four things undefined: the rate, the scalarisation, the role of the block, and the model
in which the envelope is constant.

**(a) Rate.** A constant-envelope vector is a non-linear function of the symbols, so there is no precoder W and
no SINR formula. Two valid lower bounds exist for Gaussian symbols. (i) Regress the noise-free received signal on
the user's own symbols, r_k = ĉ_k s_k + e_k; then log2(1 + SINDR_k) with SINDR_k = |ĉ_k|² / (E|e_k|² + 1) is
achievable with a Gaussian codebook and nearest-neighbour decoding (Lapidoth 1996, level B: the achievable rates
"depend on the noise distribution only via its power"; Zhang 2012, level B: for transmit-side distortion the
decomposition into "the original signal part and a uncorrelated distortion part, achieves the GMI"). This is the
same bound that the Bussgang SINDR of D2/D3 is, so it is the common currency. (ii) With a target gain c and
interference energy MUI_k = E|h_k^H y − c s_k|², log2(c² / (MUI_k + 1)) — without the "1 +" — which is
equation (18) of Mohammed and Larsson 2013 (level A, arXiv v2, section IV; Gaussian alphabets "due to the
difficulty in analyzing the information rate achieved with discrete alphabets"). What is **not** valid is
log2(1 + c²/(MUI_k + 1)): the error h_k^H y − c s_k is correlated with s_k (a constant envelope cannot follow
large |s_k|, the received signal is compressed, ĉ_k < c). E6 shows the size: "fixed-gain SINDR" c²/(MUI+1)
exceeds the regression SINDR by 0.2 to 5.3 dB (c² = 9 dB, μ = 0.1: 8.50 against 7.62 dB; c² = 6 dB, μ = 0.003:
0.13 against −5.20 dB). The draft must define the D4 rate as (i).

**(b) Scalarisation.** With y = A e^{jθ} per symbol,

    f(θ; s) = Σ_k μ_k |h_k^H y − c_k s_k|² − Σ_t ν_t |a_t^H y|² / (N A)².

The trade-off has 2K + T parameters (c_k, μ_k, ν_t), two for symmetric users and one target. A sweep of the
weight alone at fixed c gives dominated points: E6, c² = 3 dB, μ = 1 gives (2.88 dB, 0.772) which is dominated by
c² = 6 dB, μ = 0.1 (5.05 dB, 0.824). Sweep (c, μ) and apply a non-dominated filter, or solve the constraint form
(maximise mean illumination subject to SINDR ≥ γ) by an augmented Lagrangian over a design block and read off
(c, μ, ν) from the solution. Both are legitimate; the second is what the working tree now does.

**(c) Block length.** The per-symbol cost f is separable over symbols, so in that form L affects only the
statistical error of the reported numbers: E6, std of the estimated min-SINDR over independent blocks 0.76 dB at
L = 32, 0.34 dB at 128, 0.15 dB at 512, 0.05 dB at 2048 (and a downward bias of the minimum over users at small
L). In the block form the constraint couples the symbols through ĉ_k, which is fitted on the same block that is
optimised. With few symbols the optimiser uses that freedom: E7, γ = 5 dB, G/N² = 0.958 at L = 2 (largest of
three blocks 0.990), 0.940 at L = 4, 0.903 at 16, 0.887 at 64, 0.878 at 256, 0.874 at 1024; γ = 10 dB: 0.74 at
L = 2 and 4, 0.644 at 1024. The value at L = 2 is above the D1 upper bound 0.9505 — impossible for a valid rate,
so the small-block number is an artefact (for L = 1 the regression is exact for any phases and the "SINDR" is
meaningless: the gain would have to be known to the receiver although it depends on the data). Rule: design
block L ≥ 1024 (bias ≤ 0.02 dB in E7), then freeze the rule (c, μ, ν, starting phases from a fixed linear
precoder) and report metrics on fresh symbols, L ≥ 2048, with the same symbol sequence for every operating point
(common random numbers). E6 confirms that a frozen per-symbol rule carries over to fresh symbols within
sampling error (regression SINDR within 0.3 dB, G/N² within 0.008 at L = 512).

**(d) Constellation.** Use Gaussian symbols and bound (i) for the primary comparison: same codebook, same decoder
and same bound for every design. A second, separately labelled comparison can use QPSK or 16-APSK with the
constellation-constrained mutual information estimated by Monte Carlo for all designs; constructive-interference
formulations (Liu et al. 2017, level A abstract and section II only; Shao et al. 2019, level B) belong there,
not in the primary one, because their gain comes from the finite alphabet. Mixing "Gaussian rate for D0–D3" with
"symbol-error rate for D4" would not be a comparison.

**(e) Where the envelope is constant.** Only at the symbol instants. See 5.2: this decides RQ3.

**Local optima.** E6: from four uniformly random starting phases the objective ends between −0.7898 and −0.7934
against −0.7987 from the phase-only conjugate-beam start; metrics differ by about 0.1 dB and 0.008. Start from
the phases of a linear precoder (D1 or D3), which is also the "hard-limited D3" lower bound of 3.4.

**Preliminary numbers (symbol-rate model, one instance, not a result).** 1 beamwidth, block form, L = 1024 (E7)
against E4 and E1: at γ = 5 dB, D1 0.951, D4 0.874, D3 (10 dB cap) 0.672; at γ = 10 dB, D1 0.825, D4 0.644,
D3 0.145. In this model D4 beats D3 at both targets; 5.2 explains why the model favours D4.

## 4. Verification ladder

| Step in the draft | Assessment |
|---|---|
| (i) first-order solver of D3 run on D0 and D1 | Passes in practice (E2, E2b: 0.000 dB gap in 7 instances, 6 random starts each identical). But it exercises only the constraint handling; the Bussgang path and its gradient — the part that is new — are not executed at all with a linear amplifier. Necessary, not sufficient. |
| (ii) statistics of 3.2 against Monte Carlo | Right. Add the tolerance: a z-test against the standard error from batch means, not a fixed percentage. E3: series −3.005 dB against −3.029 dB with 2e5 symbols. |
| (iii) time-domain re-evaluation of every design | Right, and it must be the same function for D0–D4 (section 7): each design supplies `transmit(symbols)`. As long as it is a symbol-rate simulation it cannot detect the issue of 5.2. |
| (iv-a) "with a large back-off D3 must approach D1" | D3 has no back-off parameter. Correct statement: with the drive cap p_max = P_sat/IBO and IBO → ∞, D3 → D1 at p_elem = P_sat/IBO; quantify (e.g. gap < 0.01 dB at 20 dB). |
| (iv-b) "one user and one target in the same direction: all designs must reach the array gain" | False for D2 and D3: the illumination is N² P_out(p), i.e. 0.539 N² P_sat at 0 dB back-off and 0.915 at +10 dB drive (E3a); N² P_sat is reached only at infinite drive, where the SINDR ceiling is 5.63 dB. D0/D1 reach N² P, D4 reaches N² A². Replace by these exact values. |

Steps to add:

1. Gradient check: reverse-mode gradient of the augmented Lagrangian against central differences at random W for
   Rapp, third-order polynomial and soft limiter (relative error < 1e-6).
2. Closed-form amplifier: third-order polynomial, where b = b1 + 2 b3 p and C_d = 2|b3|² R∘|R|² exactly; D3 with
   b3 → 0 must converge to D1 continuously.
3. Brute force: N = 2, K = 1, T = 1 has three real unknowns after removing the common phase; grid search against
   D3. N = 3 with K = 2 as a second case.
4. Optimality certificate at the returned point: norm of the Lagrangian gradient, multipliers ≥ 0, complementary
   slackness, largest violation — stored in the result.
5. Invariants over every run: D4 ≤ D1, D3 ≤ D1 ≤ D0, D2(best) ≤ D3 when D3 is started from it, fronts
   non-increasing in γ, results independent of the drive cap whenever no element sits on it.
6. Hard-limiter limit: D3 with a soft limiter at very high drive against the closed form of E8 (linear power
   fraction π/4).
7. An oversampled, pulse-shaped re-evaluation of at least one D3 and one D4 operating point (5.2).

## 5. Fairness of the comparison

### 5.1 Same target or same achieved point

Constraint-form tables ("illumination at γ") are only comparable where every design is feasible, and feasibility
differs by design: D0/D1 limited by power and geometry, D2/D3 additionally by the amplifier ceiling (3.4), D4 by
the compression of large symbols. Use achieved coordinates: for every design collect all achieved pairs
(min_k rate from the regression SINDR measured by the common evaluator, illumination), take the non-dominated
set, and plot it under the D1 front. State whether time-sharing between operating points is allowed (it makes
every front concave; if allowed, allow it for all designs).

### 5.2 "No back-off, no distortion" holds only at symbol rate

A sequence that has constant modulus at the symbol instants does not have it after band-limiting. E5: uniformly
random phases, root-raised-cosine roll-off 0.25, 8 samples per symbol: peak-to-average power 4.0 dB at the 99.9 %
level, 4.8 dB maximum. Through Rapp p = 2 with the mean input power at saturation: output back-off 1.89 dB and
in-band signal-to-distortion ratio 25.3 dB; with 10 dB overdrive 0.14 dB and 18.9 dB (plus spectral regrowth,
not measured). Gaussian symbols under the same shaping: 2.71 dB and 14.5 dB at 0 dB (symbol-rate series: 2.69 dB
and 13.0 dB), so the Gaussian designs are described correctly by the symbol-rate model and the constant-envelope
design is not. The symbol-rate model credits D4 with 0 dB output back-off and no distortion floor; the shaped
waveform has a floor of 19–25 dB, which matters for the 15 dB targets, and an out-of-band cost that the draft
excludes.

A verified source measured this trade-off: Mollén, Larsson and Eriksson 2016 (level A, arXiv:1510.01397v1,
sections III-C, IV and V; Rapp p = 2 class-B amplifier, root-raised-cosine roll-off 0.22, 7-fold oversampling)
find that discrete-time constant-envelope precoding "seems to consume roughly the same amount of power as the
conventional precoding schemes", and that with the adjacent-channel leakage ratio limited to −45 dB the best
operating points are "34 % for discrete-time constant-envelope precoding and 27 % for maximum-ratio and
zero-forcing precoding … This corresponds to a backoff of 8 dB and 11 dB respectively." Their system is
terrestrial massive MIMO without sensing, so the numbers do not transfer, but the mechanism does. RQ3 as posed
("when does constant envelope at saturation beat backed-off linear precoding") can come out as "always" in the
symbol-rate model and as "about equal" in a waveform model. The thesis has to either add a waveform-level
evaluation stage (pulse shaping, oversampling, a leakage metric) for D3 and D4, or carry the restriction in
every RQ3 statement and show the sensitivity of the conclusion to it.

### 5.3 Equal hardware

Same N, P_sat and amplifier for D1–D4 is sound. D0 is outside it (3.1). Two more items belong to "hardware":
the drive limit of 3.4 (the same p_max for D2 and D3) and the digital load — D4 solves a non-convex problem in
N phases for every symbol vector, D0–D3 apply one matrix per block. Report solver time per symbol for D4 and
state that it is treated as a bound on what constant-envelope transmission can reach.

### 5.4 Equal DC power

"DC power from a stated efficiency model η(OBO)" is not enough, for two reasons. First, efficiency is not a
function of the output back-off alone. For a class-B stage, Mollén et al. give η = (π/4) E[g²] / (A_max E[g])
(their (69)) and note "the efficiency is not a simple function of the backoff, but it depends on the signal
type". E8 with a soft limiter: at the same output power (6.1 dB output back-off) a Gaussian drive gives
η = 0.438 and a constant envelope 0.390; the two converge at saturation (0.784 and 0.783 at 20 dB drive).
Compute the DC power of every element from envelope samples of that design, P_dc,n = P_sat E|y_n| / (η_max A_sat)
for class B, in the common evaluator. Second, "compared at equal DC power" needs a protocol: which variable is
adjusted to equalise it. D4 at saturation draws the maximum; D1–D3 cannot be raised above P_sat. Proposal: add
Σ_n P_dc,n ≤ P_DC as an optional constraint in D3 and the amplitude A ≤ A_sat as a variable in D4, and plot the
fronts for two or three values of P_DC; or simply report P_dc next to every operating point and compare
illumination per watt. For a class-A stage P_dc is constant and "equal hardware" is "equal DC power".

## 6. Algorithms

Conventions: P_sat = 1, noise 1, illumination divided by N²; `gmi_sindr` is the regression SINDR of 3.5(a).

**A0 — phase 1 (every design).** Largest common SINDR.

    lo ← small, hi ← N² max_k g_k                 # single-user bound
    while hi/lo > 1 + 1e-3:  mid ← sqrt(lo·hi)
        feasible(mid)?  lo ← mid : hi ← mid        # D0/D1: SDP feasibility; D3/D4: rate-form solver reaches mid
    return lo
    # SDP statuses: optimal → feasible; infeasible → not; *_inaccurate → re-solve with eps/10, else "undecided"

**A1 — D0/D1 by semidefinite relaxation.**

    solve  max τ  s.t. constraints of 3.1 with tr(R) ≤ N (D0) or diag(R) = 1 (D1)       [SCS, eps 1e-8]
    if status ≠ optimal: return Design(status=…)
    for k: w_k ← W_k h_k / sqrt(h_k^H W_k h_k)
    W_s ← R − Σ_k w_k w_k^H ;  assert λ_min(W_s) ≥ −1e-6 ;  F ← eigen-factor of W_s (drop eigenvalues < 1e-7 λ_max)
    check: min_k SINR_k/γ_k ≥ 1 − 1e-5, diag error ≤ 1e-6
    optional: re-solve with the factorised solver A3(hardware = linear) for M = 0, 1, 2 from [w_1..w_K, F[:, :M]];
              report the smallest M that reaches τ to 0.01 dB
    return Design(kind="linear", w=[w_1..w_K, F], status="optimal", objective=τ, bound=τ)

**A2 — D2.**

    for ibo in grid (0 … 10 dB), for margin in grid (0 … 6 dB):
        d ← A1(D1, p_elem = 1/ibo, γ·margin) ; skip if infeasible
        ev ← evaluate(d, amplifier)                           # common evaluator
        store (ibo, margin, min rate(ev), illumination(ev))
    return all stored points; "best" = arg max illumination s.t. achieved SINDR ≥ γ(1 − 1e-4)

**A3 — D3 by augmented Lagrangian (sensing form; the rate form swaps the roles of τ).**

    input  γ, p_max, optional ε, start W (best D2 point, else D1 at 6 dB back-off), q_max, quadrature order
    g(W, τ) ← [ τ − illum_t(W),  log γ_k − log SINDR_k(W),  p_n(W)/p_max − 1,  (distortion budget) ]
    λ ← 0, ρ ← 10, τ ← min_t illum_t(W)
    repeat up to 40 times:
        (W, τ) ← L-BFGS on  −τ + (1/2ρ) Σ_i [ max(0, λ_i + ρ g_i)² − λ_i² ]    # gradient by reverse-mode AD, warm start
        v ← max_i max(0, g_i) ;  λ ← max(0, λ + ρ g)
        stop if v ≤ 1e-5 and |Δτ| ≤ 1e-7 (1 + |τ|)
        if v > 0.25 v_previous: ρ ← min(5ρ, 1e7)
    certificate ← (‖∇_W L‖, v, min λ, max |λ_i g_i|)
    re-evaluate with the evaluator's series order; status "stationary" only if the re-evaluated violation ≤ 1e-4
    continuation: sweep γ upward and downward with warm starts; keep the better of the two per γ
    multi-start: 3–5 random W; report the spread of τ

**A3b — fixed-point cross-check for D3 (not the solver).**

    R ← R of the start
    repeat: (b, C_d) ← Bussgang(R)                               # frozen
            solve the D1-type SDP with h_k ← B^H h_k, a_t ← B^H a_t, noise 1 + h_k^H C_d h_k,
                  illumination + a_t^H C_d a_t, diag(R') ≤ p_max, |diag(R') − diag(R)| ≤ δ diag(R)   # trust region
            R ← (1 − θ) R + θ R'                                   # damping, θ = 0.5
    until the element powers change by < 1e-4; compare the true (re-evaluated) value with A3

**A4 — D4.**

    design:  symbols S (K×L_d, L_d ≥ 1024), phases Θ ← arg(W_lin S_all) with W_lin from D1 or D3
             maximise τ s.t. τ ≤ mean_l |a_t^H y_l|²/N², gmi_sindr_k(Θ, S) ≥ γ_k        # same augmented Lagrangian as A3,
             unknowns Θ ∈ R^{N×L_d} (unconstrained angles = complex-circle manifold), A fixed (≤ A_sat)
             read off c_k = |ĉ_k| and weights (μ_k, ν_t) from the multipliers
    rule:    for a symbol vector s: θ ← L-BFGS on f(θ; s) of 3.5(b) from arg(W_lin s)
    report:  apply the rule to fresh symbols (L ≥ 2048, same sequence for every operating point);
             gmi_sindr, illumination, P_dc from the samples; status "stationary"
    simpler alternative: skip the design block, sweep (c, μ) on a grid with the rule, filter non-dominated points

Riemannian conjugate gradient on the product of circles (Liu et al. 2017; Alhujaili et al. 2019, level C) and
L-BFGS on the angles optimise the same function; the angle parametrisation is exact here and needs no
retraction, so no manifold library is required. Constraints on a manifold by augmented Lagrangian are covered by
Liu and Boumal 2019 (level B).

## 7. Common Python interface for `src/satisac`

The working tree has `Scenario`, `DesignResult` (linear precoder only), `Evaluation`, and a separate
`ConstantEnvelopeResult` that carries its own metrics. That breaks the draft's promise that "every design returns
the same result object, so the same evaluator computes …". Proposal (names chosen to extend, not replace, what
exists):

```python
from dataclasses import dataclass, field
from typing import Literal, Protocol
import numpy as np


class Amplifier(Protocol):
    p_sat: float

    def complex_gain(self, r2, xp=np): ...  # y = x * G(|x|^2)


@dataclass(frozen=True)
class Scenario:  # units: P_sat = 1, noise power = 1
    array: "UPA"
    user_u: np.ndarray  # (K, 2) direction cosines
    user_gain: np.ndarray  # (K,) per-element SNR at saturation, g_k
    target_u: np.ndarray  # (T, 2)
    amp: Amplifier
    p_drive_max: float = (
        10.0  # largest input power per element (linear, relative to saturation input)
    )
    efficiency: Literal["class_a", "class_b"] = "class_b"
    eta_max: float = np.pi / 4
    name: str = ""
    meta: dict = field(default_factory=dict, compare=False)
    # derived: n, k, t, hh (K, N) rows h_k^H, a_target (T, N)


@dataclass(frozen=True)
class Spec:  # what was asked of a solver
    form: Literal["sensing", "rate"]  # maximise illumination s.t. SINDR, or the reverse
    gamma: np.ndarray | None = None  # (K,) SINDR targets (sensing form)
    sensing_min: float | None = None  # illumination floor (rate form)
    sensing_metric: Literal["illum_total", "illum_linear", "crb"] = "illum_total"
    power: Literal[
        "total", "per_element_eq", "per_element_ineq", "amplifier", "constant_envelope"
    ] = "per_element_eq"
    p_elem: float = 1.0  # power limit of the linear-amplifier designs (1/IBO)
    n_sense: int | None = None  # None: as many as the solver needs
    distortion_budget: float | None = None  # epsilon in tr(C_d) <= eps tr(R_y)


@dataclass(frozen=True)
class Design:
    name: str  # "D0" .. "D4"
    kind: Literal["linear", "symbol_level"]
    spec: Spec
    status: Literal["optimal", "stationary", "infeasible", "undecided", "failed"]
    objective: float  # in the solver's own model
    violation: float  # largest constraint violation, solver's model
    w: np.ndarray | None = None  # (N, K+M) for kind == "linear"; first K columns = users
    rule: object | None = None  # symbol-level mapping: callable (K, L) symbols -> (N, L) inputs
    bound: float | None = None  # certified upper bound if any (relaxation value)
    certificate: dict = field(
        default_factory=dict
    )  # KKT residuals, multipliers, iterations, seconds, seeds

    def transmit(self, symbols: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        """Pre-amplifier samples x (N, L) for user symbols (K, L); draws the sensing streams itself."""


@dataclass(frozen=True)
class Evaluation:
    method: Literal["analytic", "monte_carlo"]
    sindr: np.ndarray
    rate: np.ndarray  # (K,) regression SINDR and log2(1 + SINDR)
    illum_total: np.ndarray
    illum_linear: np.ndarray
    illum_distortion: np.ndarray  # (T,)
    p_in: np.ndarray
    p_out: np.ndarray
    p_dc: np.ndarray  # (N,)
    radiated: float
    radiated_distortion: float
    r_y: np.ndarray | None = None  # (N, N)
    n_symbols: int | None = None
    stderr: dict | None = None  # standard errors of sindr and illum (batch means), Monte Carlo only
    # properties: min_rate, sensing_gain, obo_db, total_dc_power


def evaluate(
    scn: Scenario, design: Design, method="analytic", n_symbols=0, rng=None, qmax=16, order=96
) -> Evaluation: ...
def solve(
    scn: Scenario, spec: Spec, design_id: str, start: Design | None = None, **options
) -> Design: ...
def pareto(
    points: list[tuple[Design, Evaluation]],
) -> list[int]: ...  # indices of non-dominated (min_rate, sensing_gain)
```

Rules that make the interface carry the fairness argument: (1) `evaluate(..., method="monte_carlo")` uses only
`design.transmit`, the amplifier and the channel — identical code for D0–D4, and the only place where a
pulse-shaped variant has to be added later; (2) `method="analytic"` is defined for `kind == "linear"` only and
must agree with Monte Carlo within three standard errors; (3) a solver never reports performance — `objective`
is in its own model, the reported numbers come from `evaluate`; (4) `status` distinguishes a certified optimum
from a stationary point and from the three ways of failing, so that plots can refuse to draw infeasible points.

## 8. Numerical tests

| Solver | Test | Pass criterion |
|---|---|---|
| A1 | recovery | min SINR/γ ≥ 1 − 1e-5; λ_min(remainder) ≥ −1e-6 P; diag error ≤ 1e-6 |
| A1 | single user = target direction | G/N² = 1 (D0, D1) to 1e-4 |
| A1 | infeasible target (γ above the phase-1 value by 1 dB) | status `infeasible`, no precoder returned |
| A1 | D1 ≤ D0; equality = inequality on the E1 instances | to 1e-4 |
| A1 | dual check | SCS primal–dual gap ≤ 1e-6; same optimum from the factorised solver (0.01 dB) |
| A3 linear | D0/D1 from the relaxation (ladder step i), 5 random starts | gap ≤ 0.01 dB, spread ≤ 0.01 dB |
| A3 | gradient against central differences, three amplifier models | relative error ≤ 1e-6 |
| A3 | third-order polynomial, b3 → 0 | converges to D1; C_d equals 2|b3|² R∘|R|² to 1e-10 |
| A3 | N = 2 and N = 3 brute-force grids | A3 ≥ grid optimum − 0.02 dB |
| A3 | certificate | Lagrangian gradient ≤ 1e-6, violation ≤ 1e-5, multipliers ≥ 0, slackness ≤ 1e-6 |
| A3 | cap independence | same value for caps 10 and 13 dB when no element is on the cap |
| A3 | bound and warm start | D3 ≤ D1 (same P_sat); D3 from the best D2 point ≥ that point |
| A3 | solver/evaluator consistency | re-evaluated min SINDR/γ ≥ 1 − 1e-4 |
| A3b | agreement | true value within 0.1 dB of A3 on the E4 instances |
| A4 | envelope | max | |y_n| − A | ≤ 1e-12; amplifier output equals the scaled input |
| A4 | bound | D4 ≤ D1 at p_elem = A² for L ≥ 1024 |
| A4 | fresh symbols | regression SINDR within three standard errors of the design block |
| A4 | start | objective ≤ objective of the phase-only linear precoder |
| Evaluator | analytic against Monte Carlo for D1, D2, D3 | within three standard errors (batch means) |
| Evaluator | soft limiter closed forms (E8), hard-limiter fraction π/4 | 1e-6 |
| Evaluator | class-B efficiency of a constant envelope at saturation | π/4 exactly |
| Pareto | monotone fronts, D4/D3 ≤ D1 ≤ D0 on every plotted point | no violation beyond error bars |

## 9. Errors and required changes

| # | Severity | Where | Problem | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | high | §4 D2 | A D1/D0 design scaled by a common back-off never meets its own SINR targets; the one-dimensional search is not a design procedure | 3.3; E3(b): −3.0 … −14.0 dB at γ = 5 dB | redesign per (back-off, margin); report achieved points |
| 2 | high | §4 D3 | No constraint bounds the drive; "per-element P_sat" is satisfied automatically; the optimum is the implementation's cap | 3.4; E3(a), E4: 0.680/0.878/0.922 for caps 3/10/20 dB | add p_n ≤ p_max and/or a distortion budget, justified |
| 3 | high | §2 RQ3, §4 D4 | "no back-off, no distortion" holds only without pulse shaping | 5.2; E5: PAPR 4.0 dB, OBO 1.89 dB, SDR 25.3 dB; Mollén et al.: 8 dB back-off under −45 dB leakage | waveform-level evaluation stage, or the restriction in every RQ3 claim plus a sensitivity result |
| 4 | high | §4, §5 | Fixed targets γ ∈ {0, 5, 10, 15} dB assume feasibility; it differs per design by many dB and the draft has no infeasible outcome | 3.1, 3.4; E1 `infeasible` at 15 dB; E4: D3 7.6 dB below D1 at 10 dB | phase 1 per design, status field, comparison on achieved pairs |
| 5 | medium | §4 D4 | No rate metric for D4; the obvious one, log2(1 + c²/(MUI+1)), is not achievable | 3.5(a); E6: 0.2–5.3 dB too high; Mohammed–Larsson (18) has no "1 +" | regression SINDR, same evaluator as D2/D3 |
| 6 | medium | §4 D4 | Block length unspecified; block-fitted metrics are biased at small L and can exceed the D1 bound | 3.5(c); E7: 0.958 at L = 2 against bound 0.9505 | design L ≥ 1024, frozen rule, fresh symbols, L ≥ 2048 |
| 7 | medium | §4 D1, §3 | "convex in R" names the wrong variables; M is undefined although tightness needs up to N extra streams — while M = 0 already suffices in the tested line-of-sight cases | 3.1, 3.2; E1 ranks 6–11; E2/E2b 0.000 dB with M = 0 | state variables and recovery; treat M as an outcome |
| 8 | medium | ladder (iv) | "all designs must reach the array gain" is false for D2/D3 | 4; E3(a): 0.539 at 0 dB back-off | exact expected values N² P_out(p), N² A² |
| 9 | medium | ladder (i) | Does not execute the distortion model or its gradient | 4 | tests 1–6 of section 4 |
| 10 | medium | §3.5 | η(OBO) is not a function of OBO alone; "equal DC power" has no protocol | 5.4; E8: 0.438 against 0.390; Mollén et al. (69) | DC power from envelope samples; state what is adjusted |
| 11 | medium | §4 D0/D2 | D0 is not realisable at equal hardware and has no common back-off | 3.1; E1: element powers 0.30–1.72 | label D0 a bound; back-off by the peak element or drop the variant |
| 12 | low | §4 D4 | A weighted sum with one weight yields dominated points | 3.5(b); E6 | sweep (c, μ) and filter, or constraint form |
| 13 | low | §3.2, D3 | Fixed-node quadrature loses accuracy under overdrive; solver and evaluator can disagree | 3.4; E5: 7e-3 at +20 dB; E4: 0.984 | drive cap ≤ 10 dB, same orders, split at the knee, closed forms for the limiter |
| 14 | low | §4 | The bound "D1 ≥ D2, D3, D4" is missing; losses are quoted against D0 only | section 1 | add the bound, quote losses against D1 |

## 10. Questions for the candidate and the supervisor

1. Drive limit: is there a data-sheet value for the maximum input power of the assumed SSPA, or should the
   limit come from a distortion/leakage budget? (Decides the sensing end of the D3 front.)
2. Is the sensing waveform assumed known at the sensing receiver including its distortion (S1 with R_y), or only
   its linear part? E4: 0.879 against 0.743 at γ = 0 dB.
3. Is a pulse-shaped, oversampled evaluation in scope? Without it RQ3 needs the caveat of 5.2 in the title of
   every figure.
4. Gaussian codebook with the regression bound as the single rate currency — agreed? If finite constellations
   are wanted for D4, they have to be evaluated for D0–D3 as well.
5. Are dedicated sensing streams part of the contribution? In the tested line-of-sight cases they add nothing.
6. Is time-sharing between operating points allowed when fronts are compared?
7. RQ1: if the per-element loss stays below 0.5 dB at 8x8, is that an acceptable (short) answer, and should the
   emphasis move to the element-power spread of D0 under real amplifiers?
8. Equal DC power: class A or class B (or a measured efficiency curve), and which quantity is held fixed?

## 11. Sources and read levels

Texts were read from files already downloaded by other literature clusters under
`/tmp/claude-0/s/956804330469/scratchpad/c3lit/` (L3/txt, L7/txt), metadata from Crossref/OpenAlex/arXiv
responses stored in `c3lit/L2/cr/` and `c3lit/opt/`.

| Work | Identifier | Level | Used for |
|---|---|---|---|
| X. Liu, T. Huang, N. Shlezinger, Y. Liu, J. Zhou, Y. C. Eldar, "Joint Transmit Beamforming for Multiuser MIMO Communications and MIMO Radar", IEEE TSP 2020 | arXiv:1912.03420v2; doi 10.1109/TSP.2020.3004739 | A (section IV, eqs. (31)–(34), appendix A) | tightness, recovery, per-antenna equality |
| H. Hua, J. Xu, T. X. Han, "Optimal Transmit Beamforming for Integrated Sensing and Communication", IEEE TVT 2023 | arXiv:2104.11871; doi 10.1109/TVT.2023.3262513 | A (section III, Propositions 1–4) | tightness for max–min gain; line-of-sight case |
| F. Liu, Y.-F. Liu, A. Li, C. Masouros, Y. C. Eldar, "Cramér-Rao Bound Optimization for Joint Radar-Communication Beamforming", IEEE TSP 2022 | arXiv:2101.12530; doi 10.1109/TSP.2021.3135692 | A (section IV only) | convexity of the bound in R, rank-one extraction |
| K. M. Attiah, W. Yu, "How Many Simultaneous Beamformers are Needed for Integrated Sensing and Communications?", IEEE TIT 2026 | arXiv:2507.14982v3; doi 10.1109/TIT.2026.3704936 | B | number of beamformers |
| S. K. Mohammed, E. G. Larsson, "Per-Antenna Constant Envelope Precoding for Large Multi-User MIMO Systems", IEEE TCOM 2013 | arXiv:1201.1634v2; doi 10.1109/TCOMM.2013.012913.110827 | A (sections III–IV, eq. (18)) | rate bound for constant envelope, non-convexity |
| C. Mollén, E. G. Larsson, T. Eriksson, "Waveforms for the Massive MIMO Downlink: Amplifier Efficiency, Distortion, and Performance", IEEE TCOM 2016 | arXiv:1510.01397v1; doi 10.1109/TCOMM.2016.2557781 | A (sections III-C, IV, V; eq. (69)) | class-B efficiency, constant envelope under pulse shaping |
| S. R. Aghdam, S. Jacobsson, U. Gustavsson, G. Durisi, C. Studer, T. Eriksson, "Distortion-Aware Linear Precoding for Massive MIMO Downlink Systems with Nonlinear Power Amplifiers" | arXiv:2012.13337 | A (section IV only) | projected gradient, no global guarantee |
| F. Liu, C. Masouros, P. V. Amadori, H. Sun, "An Efficient Manifold Algorithm for Constructive Interference Based Constant Envelope Precoding", IEEE SPL 2017 | arXiv:1706.02900v1; doi 10.1109/LSP.2017.2748230 | A (abstract, sections I–II) | manifold method, constructive interference |
| M. Shao, Q. Li, W.-K. Ma, A. M.-C. So, "A Framework for One-Bit and Constant-Envelope Precoding over Multiuser Massive MISO Channels" | arXiv:1810.03159v2 | B | error-probability formulation with QAM |
| C. Liu, N. Boumal, "Simple algorithms for optimization on Riemannian manifolds with constraints" | arXiv:1901.10000v2 | B | augmented Lagrangian on manifolds |
| N. Boumal, V. Voroninski, A. S. Bandeira, "The non-convex Burer-Monteiro approach works on smooth semidefinite programs" | arXiv:1606.04970v3 | B | background for factorised solvers (their class of programmes is not shown to include ours) |
| A. Lapidoth, "Nearest neighbor decoding for additive non-Gaussian noise channels", IEEE TIT 42, 1520–1529, 1996 | doi 10.1109/18.532892 | B | Gaussian codebook, nearest-neighbour decoding |
| W. Zhang, "A General Framework for Transmission with Transceiver Distortion and Some Applications", IEEE TCOM 60, 384–399, 2012 | doi 10.1109/TCOMM.2011.121211.110222 | B | regression SINDR as generalised mutual information |
| Y. Huang, D. P. Palomar, "Rank-Constrained Separable Semidefinite Programming With Applications to Optimal Beamforming", IEEE TSP 2010 | doi 10.1109/TSP.2009.2031732 | B | rank reduction |
| G. Pataki, "On the Rank of Extreme Matrices in Semidefinite Programs and the Multiplicity of Optimal Eigenvalues", Math. Oper. Res. 1998 | doi 10.1287/moor.23.2.339 | B | rank bounds |
| W. Yu, T. Lan, "Transmitter Optimization for the Multi-Antenna Downlink With Per-Antenna Power Constraints", IEEE TSP 2007 | doi 10.1109/TSP.2006.890905 | C | per-antenna constraints (not relied on) |
| A. Wiesel, Y. C. Eldar, S. Shamai, "Linear precoding via conic optimization for fixed MIMO receivers", IEEE TSP 54, 161–176, 2006 | doi 10.1109/TSP.2005.861073 | C | bisection for max–min SINR (not relied on) |
| K. Alhujaili, V. Monga, M. Rangaswamy, "Transmit MIMO Radar Beampattern Design Via Optimization on the Complex Circle Manifold", IEEE TSP 2019 | arXiv:1904.07329 | C (title page only) | manifold method (not relied on) |

Not verified and therefore not cited: any textbook statement of the augmented-Lagrangian method; the quantitative
rank bound attributed from memory to Pataki / Huang–Palomar (3.2).
