# Review of `docs/c3/FORMULATION.md` v0.2 — lens: mathematics

Date: 22 Dec 2026. Reviewer scope: every formula of the formulation, and the code under `src/satisac`
where it implements a formula.

## 0. What was reviewed, and how

- Document: `docs/c3/FORMULATION.md` v0.2 as committed in `73c9398` (unchanged since).
- Code: the repository changed several times while this review ran. `array.py`, `pa.py`, `link.py`,
  `metrics.py`, `scenario.py` are those of commit `8e49291` (unchanged since). Designs, evaluator and tests were
  reviewed at commit `fe8c7e4` ("dual certificate, DC cap, exact block identities, tests"). Where a result
  was obtained on the earlier commit `73c9398` this is said. `scenarios.py` (commit `83bfabd`) and the
  uncommitted files `symbols.py`, `waveform.py`, `study.py` were read only; for `waveform.py` one scaling
  check was run (Section 5.9). They are not covered by the findings.
- Method: each formula was re-derived by hand; the derivations that matter are written out in Section 2.
  Numerical experiments are numpy scripts in
  `/tmp/claude-0/s/956804330469/scratchpad/c3review/math/` (scripts `m1`–`m9`, helper `c3math.py`, outputs
  `m*_out.txt`), run with `/home/user/ISAC/.venv/bin/python`. The helper `c3math.py` computes the
  coefficients and the exact two-element output correlation by composite Gauss–Legendre quadrature and
  shares no code with `src/satisac`.
- Sources and read levels are listed in Section 7. No statement below rests on a source that was not opened,
  except where marked "C: metadata only".

## 1. Verdict

The amplifier statistics of Section 3.3 are correct, including normalisation, conjugation convention,
positive semidefiniteness and the trace identity; `pa.py` reproduces an independent reference to 1e-4 or
better for the Rapp model up to the drive cap. The SINDR expression for linear precoding is correct and is
a valid lower bound on the mutual information. The Fisher information in `metrics.py` is correct, and the
statement about rank-one `R` is true. The dual of D1 is correct (one block and the sign conditions are not
written). The numbers of Section 7 that could be recomputed are right.

Four things are wrong or unproved and affect the research questions:

| ID | Severity | Where | Problem in one line |
|---|---|---|---|
| E1 | high (RQ3) | 3.2 DC law; `Evaluation.dc_load`, `dc_cap` | Mean-power class-B law overstates the DC power of a non-constant envelope; under an equal-DC cap it costs Gaussian precoding 0.08 to 1.05 dB of radiated power against constant envelope. |
| E2 | high (RQ3) | 3.4 block SINDR; `constant_envelope.py` | The block regression gain `c_k` is free per block; its phase moves by tens of degrees between blocks. `log2(1 + SINDR_block)` is achievable only with per-block gain knowledge; with one gain per user the SINDR drops from 1.00 to 0.56–0.95 in the test case. |
| E3 | medium | 3.4, Proposition 1 (D4) | The block formulas and Proposition 1 need exactly orthonormal symbol blocks. The document does not say so; the code does it since `fe8c7e4`. Without it a block SINDR of 1.65 was obtained where D1 is infeasible above 1. |
| E4 | medium (RQ2b, RQ3) | 3.2 drive cap | "Beyond that the output no longer changes" is false for a Gaussian drive (0.915 of `P_sat` at the cap, 0.990 at 20 dB). At the sensing-only corner D3 must sit at the cap and its result is set by the cap. |

Further findings (E5–E11) are of lower weight: conditions and looseness of the rate bound, the bias of the
truncation tail, the missing block of the dual, the exact form of the S2 statement, notation, and three
document–code discrepancies. Full list in Section 3.

## 2. Formula-by-formula check, with derivations

### 2.1 Section 3.1 (array, users, normalisation) — correct

- `r_k = h_k^H y + n_k`, `h_k = sqrt(g_k) a(u_k)`, unit-modulus `a`. With `y = a(u_k)` (all elements at unit
  power) `|h_k^H y|^2 = g_k N^2`. The statement "a coherent beam of all elements at saturation gives
  `N^2 g_k`" is correct. Code: `tests/test_satisac_evaluate.py::test_scenario_channel_convention`.
- `g_e = pi cos(theta)`: `4 pi A / lambda^2` with `A = lambda^2 / 4`, correct for `d = lambda/2` only.
  `array.element_gain` uses `pi` whatever `dx, dy` are (Section 4, D6).
- `max a^H R a` under `[R]_nn <= P_sat` is `N^2 P_sat` (Cauchy–Schwarz on `sum_mn a_m^* R_mn a_n`), so the
  normalisation of S1 by `N^2 P_sat` is the right one.

### 2.2 Section 3.2 (amplifiers)

- Rapp: `|y| = r (1 + r^{2p})^{-1/(2p)}`: small-signal gain one, saturation amplitude one. Correct. Output at
  the input saturation amplitude `r = 1` is `2^{-1/(2p)}`, i.e. 1.51 dB (p = 2) and 1.00 dB (p = 3) below
  `P_sat`.
- IBO, OBO: `IBO_n = -10 log10 p_n` is the back-off relative to the input saturation power
  `A_sat^2 / G_ss^2`, which is one in normalised units; `OBO_n = -10 log10 E|y_n|^2` is relative to `P_sat`.
  Both are standard and consistent with each other. Two things are not said: the reference of IBO (state it),
  and what "indexed by OBO" means when the elements have different drives (define the array value
  `OBO = -10 log10( tr(R_y) / (N P_sat) )`). Numbers (script `m1_series.py`, part d):

  | Rapp p | IBO −10 dB (cap) | −6 | −3 | 0 | 3 | 6 | 10 |
  |---|---|---|---|---|---|---|---|
  | 2: OBO [dB] | 0.386 | 0.881 | 1.573 | 2.685 | 4.333 | 6.538 | 10.117 |
  | 3: OBO [dB] | 0.287 | 0.691 | 1.299 | 2.345 | 3.997 | 6.297 | 10.031 |

  With the cap `p_n <= 10` the smallest OBO a Gaussian drive can reach is 0.386 dB (p = 2), 0.287 dB (p = 3).
- `a_out` of D4: `sqrt(10) / (1 + 100)^{1/4} = 0.99752` (p = 2) and `0.99983` (p = 3). Correct; it is an
  amplitude, the power is 0.99504 and 0.99967.
- Drive cap: see E4. DC law: see E1.

### 2.3 Section 3.3 (statistics after the amplifiers) — correct

**Derivation.** Let `x ~ CN(0, p)`, `t = |x|^2 / p` (exponential, mean one), and

    psi_q(x) = x L_q^{(1)}(|x|^2 / p) / sqrt(p (q + 1)),   q = 0, 1, ...

(i) Orthonormality. `E[psi_q psi_r^*] = (1 / sqrt((q+1)(r+1))) int_0^inf t e^{-t} L_q^{(1)}(t) L_r^{(1)}(t) dt`
and `int_0^inf t e^{-t} L_q^{(1)} L_r^{(1)} dt = Gamma(q+2) / q! delta_qr = (q+1) delta_qr`. So the `psi_q` are
orthonormal; the factor `1/sqrt(q+1)` in the document is the exact normalisation. Checked: Gram matrix for
`q <= 40` equals the identity to 7e-16, and the unnormalised integrals are 1, 2, 3, 4, 5, 6 (`m1`, part a).

(ii) Completeness. A memoryless phase-covariant amplifier is `y = x G(|x|^2)`. The functions
`x F(|x|^2)` with `E|x F|^2 < inf` are `F in L^2(t e^{-t} dt)`, where the `L_q^{(1)}` are complete. Hence
`y = sum_q alpha_q psi_q(x)` in mean square, `sum_q |alpha_q|^2 = E|y|^2` (Parseval), and

    alpha_q(p) = E[y psi_q(x)^*] = E[ p t G(p t) L_q^{(1)}(t) ] / sqrt(p (q+1))
               = sqrt(p / (q+1)) int_0^inf t e^{-t} G(p t) L_q^{(1)}(t) dt .

This is the formula of the document, with the same normalisation.

(iii) Kernel. For jointly circular Gaussian `(x_m, x_n)` with `rho = E[x_m x_n^*] / sqrt(p_m p_n)`, write
`u = x_m / sqrt(p_m)`, `v = x_n / sqrt(p_n)`. The joint density is
`(pi^2 (1 - |rho|^2))^{-1} exp( -(|u|^2 + |v|^2 - 2 Re(rho^* u v^*)) / (1 - |rho|^2) )`. Integrating
`u v^* F_1(|u|^2) F_2(|v|^2)` over the two phases leaves the first angular harmonic of the density, which is
`e^{j arg rho} I_1( 2 |rho| |u||v| / (1 - |rho|^2) )` times the radial factor. The bilinear generating function
of the Laguerre polynomials (Hardy–Hille formula, order one) expands exactly this kernel:

    sum_q (q! / (q+1)!) L_q^{(1)}(s) L_q^{(1)}(t) w^q
        = (1 - w)^{-1} exp( -(s + t) w / (1 - w) ) (s t w)^{-1/2} I_1( 2 sqrt(s t w) / (1 - w) ),  w = |rho|^2 .

Matching terms gives `E[psi_q(x_m) psi_r(x_n)^*] = delta_qr rho |rho|^{2q}`. (The generating function was
checked numerically at three points to 12 digits, `m1` part f.) This is eq. (28) of Mollén et
al. (2018) in Hermite form: "E[H_w(X) H_w'^*(Y)] = ((w+1)/2)! ((w−1)/2)! E[XY^*] |E[XY^*]|^{w−1} delta[w − w']"
(arXiv:1711.02439v2, Section III-B), with `w = 2q + 1` and
`psi_q = (−1)^q H_{2q+1} / sqrt((q+1)! q!)`. I did not rely on the citation: the identity was tested
numerically, see below.

(iv) Result. `E[y_m y_n^*] = sum_q alpha_q(p_m) alpha_q(p_n)^* rho_mn |rho_mn|^{2q}`. The series converges
absolutely for `|rho| <= 1` because `sum_q |alpha_q(p_m)| |alpha_q(p_n)| <= sqrt(E|y_m|^2 E|y_n|^2)`.

(v) Bussgang part. `x_n = sqrt(p_n) psi_0(x_n)`, so
`E[y_m x_n^*] = sqrt(p_n) alpha_0(p_m) rho_mn = (alpha_0(p_m) / sqrt(p_m)) [R_x]_mn`, i.e. `E[y x^H] = B R_x`
with `b_n = alpha_0(p_n) / sqrt(p_n)`, and `d = y − B x` satisfies `E[d x^H] = 0`. `R_y = B R_x B^H + C_d`,
`C_d = sum_{q>=1}`. As in the document.

(vi) `C_d` is positive semidefinite. Term `q` is `(alpha_q alpha_q^H) o rho o (rho o rho^*)^{o q}`
(`o` = entrywise product). `rho` is a correlation matrix, `rho^*` is positive semidefinite, and the entrywise
product of positive semidefinite matrices is positive semidefinite (Schur product theorem). Each term, every
partial sum, and the partial sum plus a non-negative diagonal are positive semidefinite. The diagonal added
for the truncated tail is non-negative by Bessel's inequality.

(vii) Trace. `[R_y]_nn = sum_q |alpha_q(p_n)|^2 = E|y_n|^2` (Parseval, `rho_nn = 1`). With the tail on the
diagonal the truncated model has `[R_y]_nn = E|y_n|^2` exactly, hence `tr(R_y) = sum_n E|y_n|^2`.

(viii) Closed forms. Third order `y = x (b1 + b3 |x|^2)`: `alpha_0 = sqrt(p)(b1 + 2 b3 p)`,
`alpha_1 = −sqrt(2) b3 p^{3/2}`, `alpha_q = 0` for `q >= 2`; hence `b = b1 + 2 b3 p` and
`[C_d]_mn = 2 |b3|^2 (p_m p_n)^{3/2} rho |rho|^2 = 2 |b3|^2 [R_x]_mn |[R_x]_mn|^2`. As in the document.

(ix) Intermodulation directions. With equal element powers and `R_x = sum_i P_i a(u_i) a(u_i)^H`, the `q = 1`
term is proportional to `rho o rho o rho^* = sum_ijk c_i c_j c_k a(u_i + u_j − u_k) a(u_i + u_j − u_k)^H`.
Correct, modulo the grating-lobe period in `u`; the statement needs equal `p_n` (true for superposed steered
beams, not for tapered solutions).

**Numerical tests.**

- Kernel identity by Monte Carlo, `q, r <= 3`, complex `rho`, unequal powers: agrees within Monte Carlo error;
  the conjugated convention fails by order one (`m1`, part b).
- Full series against direct quadrature of the bivariate density and against Monte Carlo (4e6 samples per
  case; `m2_xcorr_mc.py`): 84 cases — Rapp p = 2, p = 3, and p = 2 with an added AM/PM curve (complex
  `alpha_q`); drives 6 dB back-off to the 10 dB overdrive cap, equal and unequal on the two elements;
  `rho = 0.3`, `0.7 e^{j1.1}`, `0.95 e^{−j2.3}`, `0.99 e^{j0.4}`. Series with 200 terms against quadrature:
  worst relative error 2.6e-9. Monte Carlo against quadrature: largest deviation 2.16 standard errors, mean
  0.87, 2.4 % of the cases above 2 (as expected for correct values). Convention: `series(rho)` matches,
  `series(conj rho)` gives the conjugate.
- Truncation. Share of the distortion power `D = E|y|^2 − |alpha_0|^2` not captured by `q = 1..Q` (this is
  the error of `[C_d]_nn` and of every fully correlated entry; `m1`, part d):

  | Rapp p, drive | D / E\|y\|^2 | Q=1 | 3 | 5 | 8 | 12 | 16 | 24 | 40 |
  |---|---|---|---|---|---|---|---|---|---|
  | 2, IBO 3 dB | 0.019 | 3.0e-2 | 4.9e-3 | 1.2e-3 | 3.3e-5 | 2.9e-6 | 6.3e-7 | 2.9e-9 | 6e-12 |
  | 2, IBO 0 dB | 0.048 | 1.1e-1 | 2.4e-3 | 1.7e-3 | 6.7e-4 | 7.0e-5 | 3.5e-6 | 7.9e-7 | 2.7e-9 |
  | 2, IBO −6 dB | 0.127 | 3.3e-1 | 6.5e-2 | 1.7e-2 | 2.5e-3 | 3.4e-4 | 2.6e-4 | 1.7e-4 | 2.0e-5 |
  | 2, IBO −10 dB (cap) | 0.168 | 4.3e-1 | 1.4e-1 | 6.4e-2 | 2.3e-2 | 7.3e-3 | 2.5e-3 | 3.2e-4 | 8.3e-5 |
  | 3, IBO 0 dB | 0.051 | 1.1e-1 | 7.4e-3 | 6.1e-3 | 1.4e-3 | 1.0e-4 | 8.0e-5 | 8.8e-6 | 5.5e-7 |
  | 3, IBO −10 dB (cap) | 0.176 | 4.5e-1 | 1.6e-1 | 7.3e-2 | 2.8e-2 | 8.9e-3 | 3.1e-3 | 5.7e-4 | 3.8e-4 |

  For `|rho| < 1` the terms carry the extra factor `|rho|^{2q}`; worst relative truncation error of the
  distortion cross-correlation over the 84 cases of `m2`, at the cap: `|rho| = 0.3`: 7e-5 at Q = 3;
  `|rho| = 0.7`: 1.3e-3 at Q = 5; `|rho| = 0.95`: 2.6e-3 at Q = 12; `|rho| = 0.99`: 8.8e-3 at Q = 12, 3.6e-3
  at Q = 16.

  Answer to "does the series converge fast enough near saturation": yes for the Rapp model with p = 2 and 3.
  The decay is not geometric near saturation (the coefficients decay algebraically and irregularly), but with
  `q_max = 12` the missed distortion power is below 0.9 % of `D` (0.16 % of the output power) at the cap and
  about 0.01 % of `D` at 0 dB back-off; with `q_max = 16` below 0.34 % of `D` at the cap. A first-order
  (`q = 1`) model misses 11 % of `D` at 0 dB back-off and 43 to 45 % at the cap. For the soft limiter
  (`p -> inf`) the tail decays only like a small power of `Q` and `q_max` of the order of 100 would be
  needed; the document does not use it as a main case.

### 2.4 Section 3.4 (communication metric)

**Linear precoding.** `c_k = E[h_k^H y s_k^*] = h_k^H E[y s^H] e_k`. `s` is a linear function of `x` plus a
part independent of `x` (joint Gaussianity), and `d` is a function of `x` with `E[d x^H] = 0`, hence
`E[d s^H] = 0` and `E[y s^H] = B W`: `c_k = h_k^H B w_k`. `E|e_k|^2 = h_k^H R_y h_k − |c_k|^2`. The expression
of the document is correct. It needs `E[s s^H] = I`; this holds for all linear designs of Section 4.

**Diagonal, power-dependent B.** `b_n` depends on `p_n = [W W^H]_nn`, i.e. on all streams; the expression uses
`h_k^H B w_k`, not `b h_k^H w_k`, and `R_y` uses `rho_mn`. This is consistent. Test with drives that differ
by a factor of about three over the aperture (so `B` is not a scalar), largest drive 1, 3 and 10, element
correlations between 0.12 and 0.97, two users and one sensing stream, Rapp 2 and 3: analytical SINDR against
a time-domain simulation of 2e6 symbols agrees within 0.3 % in all eight cases, and the two forms of the
denominator agree to 1e-15 (`m4_sindr.py`, part a). In these cases the distortion is 3 to 61 % of the
disturbance, so the test is not vacuous.

**Lower bound.** Claim: for Gaussian `s_k` and `r = c s + e + n`, `E[e s^*] = 0`, `e` not independent of `s`,
`I(s; r) >= log2(1 + |c|^2 / (E|e|^2 + 1))`. Proof: `I(s; r) = h(s) − h(s | r) >= h(s) − h(s − beta r)` for any
`beta`, and `h(s − beta r) <= log2(pi e E|s − beta r|^2)`. With the linear-MMSE `beta`,
`E|s − beta r|^2 = 1 − |E[s r^*]|^2 / E|r|^2 = 1 − |c|^2 / (|c|^2 + E|e|^2 + 1)`, where only
uncorrelatedness was used. With `h(s) = log2(pi e)` the claim follows. So "treating the distortion as
independent noise" is a valid lower bound although the distortion is not independent. Conditions that the
document does not state: the receiver knows `c_k`; all streams are Gaussian (otherwise the statistics of
Section 3.3 change); symbols are independent over time. See E5 for the looseness and E2 for the block form.

**Numerical test of the bound** (`m4`, part b): one user, one beam, equal drives, where the channel is the
scalar `r = c0 f(sqrt(p) s) + n` and the mutual information can be integrated exactly. The bound holds in all
32 cases and is tight at low SNR and loose at high SNR and hard drive:

| Rapp 2, drive p | SNR at saturation | SINDR | log2(1+SINDR) | exact I(s;r) |
|---|---|---|---|---|
| 0.25 | 10 dB | 3.38 dB | 1.668 | 1.678 |
| 1 | 10 dB | 6.10 dB | 2.343 | 2.569 |
| 1 | 20 dB | 11.54 dB | 3.932 | 5.416 |
| 10 | 10 dB | 4.78 dB | 2.001 | 2.811 |
| 10 | 20 dB | 6.68 dB | 2.499 | 4.887 |

### 2.5 Section 3.5 (sensing metrics)

**S1.** `G_s = min_t a_t^H R a_t`. Transmit power density towards `u`, and with it one-way flux and
monostatic or bistatic echo power, are linear in `a(u)^H R a(u)`. Correct.

**Fisher information for S2.** Model: `z_l = alpha b(u) a(u)^H y_l + n_l`, `b = conj(a)` (reciprocity for the
convention "field proportional to `a^H y`"), `n_l ~ CN(0, sigma^2 I)`, `y_l` known, `R = (1/L) sum_l y_l y_l^H`.
Parameters `(ux, uy, Re alpha, Im alpha)`. Write `a'_i = da/du_i`, `A' = [a'_x, a'_y]`, `s = a^H R a`,
`c_i = a^H R a'_i`, `Q_ij = a'_i^H R a'_j`, `g_ij = a'_i^H a'_j`, `m_i = a^H a'_i` (zero when the phase
reference is the centroid of the array), `kappa = 2 L / sigma^2`. From
`d mu_l / d u_i = alpha (b'_i a^H y_l + b a'_i^H y_l)` and `d mu_l / d alpha = b a^H y_l`:

    F[u_i, u_j]        = kappa |alpha|^2 Re{ g_ij^* s + m_i c_j^* + m_j^* c_i + N Q_ji } ,
    F[u_i, Re alpha]   = kappa Re{ alpha^* E_i } ,   F[u_i, Im alpha] = kappa Re{ j alpha^* E_i } ,   E_i = m_i s + N c_i ,
    F[alpha, alpha]    = kappa N s I_2 .

Eliminating `alpha` (Schur complement) the cross terms with `m` cancel and the result is

    J = (2 L |alpha|^2 / sigma^2) Re{ s A'^H (I − a a^H / N) A'  +  N A'^H ( R − R a a^H R / s ) A' } ,
    CRB(ux, uy) = J^{-1} .

So the Fisher information needs exactly the 3 x 3 matrix `[a, A']^H R [a, A']`: the scalar `a^H R a`, the two
complex numbers `a^H R da/du_i`, and the 2 x 2 matrix `A'^H R A'`. `metrics.monostatic_fim` computes the same
thing through traces; the closed form above and `metrics.angle_crb` agree to 1e-15 for rank-one, rank-three
and identity `R` (`m5_fim.py`).

Consequences:

- Rank-one `R = w w^H`: `R − R a a^H R / s = 0`, so
  `CRB = sigma^2 / (2 L |alpha|^2 S1) [Re A'^H (I − a a^H / N) A']^{-1}` exactly. The statement of the
  document ("for a rank-one `R` it is a monotone function of S1") is true, and stronger: the bound is
  inversely proportional to the illumination of that direction.
- Any `R`: `R − R a a^H R / s` is positive semidefinite (Cauchy–Schwarz), so the rank-one expression is an
  upper bound on the CRB at equal S1. Numerically the trace of the CRB is 0.80 (random rank three) and 0.50
  (identity) of the S1-only value; three covariances with the same S1 = 12 give traces 2.49e-5 (beam),
  1.66e-5 (half beam, half isotropic), 1.24e-5 (isotropic) (`m5`). S1 is therefore a conservative proxy for S2.

**Is "distortion counts as useful illumination" legitimate?** It depends on what is measured.

1. Power flux density, total echo energy, energy detection: all radiated in-band power counts. `R = R_y` is
   exact.
2. Coherent processing against a reference (matched filter, the CRB above): the reference must be `y_l`. For a
   memoryless amplifier `d_l` is a deterministic function of `x_l`, so a receiver that has the symbols, the
   precoder and a calibrated model of each amplifier (or samples the outputs) can form it, and then the Fisher
   information with `R` = sample covariance of `y_l` is exact. This is plausible only for the co-located
   receiver; a separate bistatic receiver does not have these.
3. If the receiver cannot form `d_l`, the usable part is `B R_x B^H` and the distortion echo
   `alpha b a^H d_l` is an additional disturbance of power `N |alpha|^2 a^H C_d a` per snapshot, in the same
   spatial direction as the echo. The variant `R = B R_x B^H` of the document drops this term. That is
   justified when the echo is far below the thermal noise per sample, which is the case for the budgets of
   Section 7, but it should be said.
4. A symbol-rate model counts all distortion as in-band. For a flat band-limited input the third-order term
   has one third of its power outside the band (`P(|f1 + f2 − f3| <= 1/2) = 2/3` for uniform `f_i`; `m7`,
   part b), so the symbol-rate model overstates the in-band `q = 1` distortion by up to 1.76 dB, both as
   interference at the users and as illumination. The document lists the limitation without a number.

The two variants differ most at the cap: for a single beam, `a^H R_y a / N^2 = 0.915` and
`a^H B R_x B^H a / N^2 = |alpha_0|^2 = 0.761` (Rapp 2, p = 10), a difference of 0.80 dB (`m9`, part c).
Reporting both, as the document does, is the right decision.

### 2.6 Section 4 (designs, Proposition 1, dual)

- Tightness of D0/D1: with `w_k = R_k h_k / sqrt(h_k^H R_k h_k)`, `h_k^H w_k w_k^H h_k = h_k^H R_k h_k` and
  `R_k − w_k w_k^H >= 0`; the constraints use only `h_k^H R_k h_k` and `R`. Correct.
- Reduction under total power: projecting `R` and `R_k` on `span{h_k, a_t}` leaves every `h^H R h` and
  `a^H R a` unchanged and does not increase the trace. Correct.
- Proposition 1. `v_k = E[y s_k^*]`; the residual `y − sum_k v_k s_k` is uncorrelated with every `s_k` when
  the `s_k` have unit power and are mutually uncorrelated, so `R_y − sum_k v_k v_k^H >= 0`;
  `c_k = h_k^H v_k`; `SINR_k(R~, R~_k) = |h_k^H v_k|^2 / (h_k^H R_y h_k − |h_k^H v_k|^2 + 1) = SINDR_k`.
  Correct for D2 and D3 (`v_k = B w_k`), also for the truncated model (its `C_d` is positive semidefinite and
  its diagonal is exact). It also covers the variant `R = B R_x B^H`, because
  `a^H B R_x B^H a <= a^H R_y a`. For D4 see E3.
- Dual of D1. Lagrangian with multipliers `nu_t, lambda_k, mu_n >= 0`; maximising over `tau` gives
  `sum_t nu_t = 1`; over `R_k >= 0` gives `M_k >= 0`; over `R_s >= 0` gives
  `M_s = D(mu) − A(nu) + sum_j lambda_j h_j h_j^H >= 0`; the dual objective is `p sum_n mu_n − sum_k lambda_k`.
  `M_s = M_k + lambda_k (1 + 1/gamma_k) h_k h_k^H`, so `M_s >= 0` follows from any `M_k >= 0` when `K >= 1`.
  The document's dual is correct for `K >= 1`; see E7 for `K = 0` and the signs. Numerical check: the dual as
  written (plus signs), solved as a semidefinite program, equals the primal optimum of `solve_sdr` to 6e-10
  relative in three cases (`m8_dual.py`). `certificate.dual_bound` builds `M_s` and `M_k` correctly, shifts
  `mu` by the most negative eigenvalue and adds `N p shift` to the bound; this is valid by weak duality.

### 2.7 Section 7 (numbers that follow from formulas)

`EIRP = N^2 P g_e` with `g_e = pi`: 28 dBW/MHz over 30 MHz is 42.77 dBW; 8 x 8: `P = 1.471 W`, times 5 dB:
`4.652 W`. 34 dBW/MHz: 48.77 dBW; 16 x 16: `P = 0.366 W`, `P_sat = 1.157 W`. `T_sys = 290 (10^0.7 − 1) + 290 =
1453.4 K`. Array directivity `N pi` = 23.0 and 29.1 dBi. All as stated (`m9`, part a). The 3GPP values
themselves were not re-checked here (not this lens).

## 3. Errors and corrections

### E1 (high, RQ3) — the DC-power law charges a non-constant envelope too much

Where: Section 3.2, "DC power (class-B law ...): `P_dc,n = sqrt(P_sat E|y_n|^2) / eta_max`"; Section 4,
"additionally under a DC-power cap"; code `Evaluation.dc_load`, `firstorder.solve_first_order(dc_cap=...)`,
`waveform.WaveformEvaluation.dc_load`.

Problem. In a class-B stage the supply current follows the output envelope: instantaneous efficiency
`eta(t) = eta_max |y(t)| / A_sat`, hence `P_dc(t) = |y(t)|^2 / eta(t) = sqrt(P_sat) |y(t)| / eta_max` and

    mean P_dc = sqrt(P_sat) E|y| / eta_max .

The document puts the mean inside the square: `sqrt(P_sat E|y|^2) / eta_max`. By Jensen
`E|y| <= sqrt(E|y|^2)`, with equality only for a constant envelope. The document's law is therefore exact for
D4 and too high for every Gaussian design.

Evidence. (a) Derivation above. (b) Mollén, Larsson and Eriksson (2016), eq. (69): "eta = (pi/4)
E[g^2(|u_m(t)|)] / (A_max E[g(|u_m(t)|)])" and "eta <= pi/4, with equality only if the continuous-time input
signal u_m(t) has perfectly constant envelope and the amplifier operates in saturation" (arXiv:1510.01397v1,
Section V; read level: that passage only). This is `P_dc = E[g^2] / eta = A_max E[g] / (pi/4)`, the envelope
law. (c) Size, `m7_dc.py` part a, Gaussian drive through the Rapp model:

| drive p | OBO (Rapp 2) | E\|y\| / sqrt(E\|y\|^2) | DC overstated by | radiated power lost under an equal-DC cap |
|---|---|---|---|---|
| 0.01 | 20.0 dB | 0.886 | 0.52 dB | 1.05 dB |
| 0.25 | 6.56 dB | 0.903 | 0.44 dB | 0.88 dB |
| 1 | 2.69 dB | 0.945 | 0.25 dB | 0.49 dB |
| 4 | 0.88 dB | 0.980 | 0.09 dB | 0.18 dB |
| 10 | 0.39 dB | 0.991 | 0.04 dB | 0.08 dB |

(last column: at a DC cap `C`, the document's law allows `E|y|^2 <= C^2`, the envelope law
`E|y|^2 <= C^2 / kappa^2`, `kappa` = third column). Rapp 3 gives the same DC column within 0.03 dB.
The mean-power law does exist in the literature the project cites (the project's notes quote it from Aghdam
et al. 2020, eq. (5), You et al. 2022, eq. (12), and Qureshi et al. 2026, eq. (12); I did not open those
papers), so this is a modelling choice, but it is the wrong
one for a comparison whose point is constant envelope against non-constant envelope: a bias of 0.2 to 1 dB
in favour of D4 is of the size of the differences RQ3 is meant to resolve.

Corrected text (Section 3.2):

> DC power (ideal class-B stage, a model, not a measurement): the supply current follows the output envelope,
> so `P_dc,n = sqrt(P_sat) E|y_n| / eta_max`, `eta_max = pi/4`, with
> `E|y_n| = sqrt(p_n) int_0^inf sqrt(t) e^{-t} |G(p_n t)| dt` for a Gaussian drive. For a constant envelope
> this equals `sqrt(P_sat E|y_n|^2) / eta_max`; for any other signal it is smaller, by 0.52 dB at large
> back-off and 0.04 dB at the drive cap. The mean-power form `sqrt(P_sat E|y_n|^2) / eta_max` used by Aghdam
> et al. (2020), You et al. (2022) and Qureshi et al. (2026) is reported alongside for comparability; it
> favours constant-envelope transmission.

Code: `dc_load` should be `mean_n E|y_n|` (a Gauss–Laguerre rule for the weight `t^{1/2} e^{-t}`, or the mean
of `|y_t|` in `waveform.py` and in the block of D4), with the present quantity kept under another name.

### E2 (high, RQ3) — the block SINDR of D4 presumes that the receiver knows a gain that changes every block

Where: Section 3.4, "For constant-envelope blocks the same expression holds with the block quantities";
`constant_envelope.py` (`_block_metrics`, module docstring "With Gaussian symbols `log2(1 + SINDR_k)` is an
achievable rate").

Problem. The bound of Section 2.4 needs a gain `c_k` that the receiver knows. For linear precoding
`c_k = h_k^H B w_k` is one number for the whole transmission. For D4 `c_k` is the least-squares gain of one
block, and nothing in the design fixes it: the block SINDR and the illumination do not depend on `arg c_k`
(a common rotation of `Y` is an exact symmetry of the problem), and the optimiser moves it. A receiver that knows only one gain per user sees the pooled
regression, which is lower.

Evidence (`m6_block.py` part c and `m6c_gain_phase.py`, code at `fe8c7e4`, defaults, 4 x 4 array, three users,
one sensing direction, sensing form with `gamma = 1`, independent symbol blocks):

- `L = 64`, six blocks: every block reports SINDR = 1.000 for all users; `arg c_k` over the blocks: user 1
  −17° to +13°, user 2 −34° to +57°, user 3 −50° to +3°; `|c_k|` constant within 1 %. Pooled regression over
  the six blocks (one gain per user): SINDR = 0.947, 0.558, 0.816.
- `L = 256`, four blocks: every block reports SINDR = 1.000; `arg c_2` = −39°, −5°, −26°, +22°;
  `arg c_3` = −2°, +23°, −6°, −12°; pooled SINDR = 0.996, 0.732, 0.899. The drift is smaller than at `L = 64`
  but does not vanish. `L = 1024` was not run (cost).
- The same drift was seen at commit `73c9398` with raw symbol blocks (`m6_out_commit73c9398.txt`: phases
  between −71° and +90°, pooled SINDR 0.938, 0.405, 0.570), so it is not caused by the orthogonalisation.

So the D4 rates as computed are those of a receiver with a genie-given gain per block, while D2/D3 rates need
no such knowledge. The comparison of RQ3 is biased towards D4 by the pilot overhead that is not counted, or,
without pilots, D4's rate is overstated (here: SINDR 0.56 to 0.95 instead of 1 at `L = 64`, 0.73 to 1.00 at
`L = 256`).

Corrected text (Section 3.4, replacing the sentence on constant-envelope blocks):

> For constant-envelope blocks the regression is done over the block: with the symbol block `S` (K x L)
> orthogonalised so that `S S^H = L I`, `w^_k = Y s_k^H / L`, `R^ = Y Y^H / L`, `c_k = h_k^H w^_k`, and the
> expression above. This is an achievable rate only if the receiver knows `c_k`. The design therefore fixes
> the gain: `arg c_k = 0` and `|c_k| = kappa_k` with one `kappa_k` per user for all blocks (constraints of the
> block problem). Reported D4 rates use the pooled gain over all designed blocks,
> `c-_k = mean_blocks c_k`, `SINDR_k = |c-_k|^2 / (mean_blocks h_k^H R^ h_k − |c-_k|^2 + 1)`; the per-block
> value is reported next to it as the rate with per-block pilots (pilot cost not counted).

Code: add the phase (and optionally modulus) constraint on `c_k` to `_compiled` in `constant_envelope.py`, and
an evaluator that pools several blocks.

### E3 (medium) — block formulas and Proposition 1 need orthonormal symbol blocks; the document does not say so

Where: Section 3.4 (`w^_k = Y s_k^H / L`), Proposition 1 ("Assumes unit-power, mutually uncorrelated user
symbols"), verification step 4.

Problem. On a block of independent Gaussian symbols the sample energies differ from `L` and the sample
cross-correlations are of order `L^{-1/2}`. Then (i) `w^_k = Y s_k^H / L` is not the least-squares gain, and
`h_k^H R^ h_k − |h_k^H w^_k|^2` can be negative (for `r_k = c s_k` exactly it equals
`|c|^2 e (1 − e)` with `e = s_k s_k^H / L`, negative when `e > 1`); (ii) `R^ − sum_k w^_k w^_k^H` is not positive
semidefinite in general, so the premise of Proposition 1 fails; (iii) the single-user block regression counts
the part of the other users' signals that is sample-correlated with `s_k` as signal.

Evidence.

- Proposition 1 violated (`m6b_colocated.py`, code at `fe8c7e4` with `orthogonal=False`): two users in the same
  direction with the same gain. D1 (semidefinite program) is feasible at `gamma = 0.9` and infeasible at 1.05
  and 1.5, as it must be. Rate-form D4 block, `L = 8`, sample correlation 0.357: block SINDR = 1.647 for both
  users. `L = 64` (0.174): 0.875 against 0.647 with orthogonalised symbols; `L = 512` (0.032): 0.655 against
  0.647. The overstatement is about `(1 + |eps|) / (1 − |eps|)` in the interference-limited case.
- At commit `73c9398`, `ConstantEnvelopeResult.equivalent_linear` claimed "the same per-element powers, the
  same illumination and at least the same SINDR". On a synthetic block (`m6_out_commit73c9398.txt`): per-element
  power off by 3.1 % at `L = 1024` (53 % at `L = 16`), SINDR of the equivalent precoder lower by up to 8.3 % at
  `L = 1024`, and `R^ − sum w^_k w^_k^H` indefinite at `L = 16` (smallest eigenvalue −0.45 of the largest).
- Commit `fe8c7e4` fixes the code: `solve_constant_envelope(orthogonal=True)` (default) orthogonalises the
  block and `equivalent_linear` uses the joint regression. Re-run (`m6_out.txt`, part a): powers and
  illumination exact to 1e-15 for any block, SINDR equal for orthogonalised blocks, and still different by up
  to 4.5 % at `L = 1024` for raw blocks (the new docstring says so). In the three-user test scenario D4 stayed
  below D1 in every run: 0.94 to 0.985 of D1 with raw blocks, 0.93 with orthogonalised blocks
  (`gamma = 3`, `L = 16` and 64).

The document is now behind the code. Corrected text: the first sentence of the replacement under E2, and in
Proposition 1:

> (... Assumes unit-power, mutually uncorrelated user symbols. For D4 the statement is applied to one block
> with sample averages in place of expectations; the assumption then holds exactly because the symbol block
> is orthogonalised, `S S^H = L I`. Without orthogonalisation the block SINDR can exceed the bound.)

### E4 (medium, RQ2b and RQ3) — the drive cap is a modelling choice that decides the low-rate end

Where: Section 3.2, "It is capped at `p_n <= 10` (10 dB overdrive): beyond that the output no longer changes".

Problem. For a constant-envelope drive the statement is true (0.995 of `P_sat` at `p = 10`). For a Gaussian
drive it is not: `E|y|^2 = 0.915` (Rapp 2) and `0.936` (Rapp 3) at `p = 10`, and `0.990` / `0.993` at
`p = 100` (`m1`, part e; `m9`, part c). Both `E|y|^2` and the linear part `|alpha_0(p)|^2` increase
monotonically with `p` (limits 1 and `pi/4`). For one beam (no users, or a user in the sensing direction
with a slack target) D3 therefore maximises the illumination by going to the cap, under either sensing
variant; for several beams and slack rate targets the same is expected but was not run here. The value at
that corner is the cap's: for one beam `G_s / N^2 = 0.915` (variant `R_y`) or `0.761` (variant `B R_x B^H`), against `0.995` for
D4. The advantage of D4 at that corner, 0.36 dB or 1.16 dB, is `a_out^2 / E|y|^2(cap)` or
`a_out^2 / |alpha_0(cap)|^2` and nothing else. Also, the cap limits the mean drive of D3 but the peak drive
of D4; "real amplifiers must not be overdriven" is a statement about peaks, and a Gaussian drive of mean 10
exceeds 10 in 37 % of the samples.

Corrected text:

> The mean drive is capped at `p_n <= 10`. The cap is a modelling choice, not a saturation effect: with a
> Gaussian drive the output power at the cap is 0.915 `P_sat` (Rapp 2) or 0.936 `P_sat` (Rapp 3) and would be
> 0.990 / 0.993 at `p_n = 100`; a constant-envelope drive of the same level gives 0.995 / 0.9997. Design
> points with an active cap are flagged, and the cap is varied (3, 10, 20 dB) in a sensitivity run. The cap is
> on the mean drive for Gaussian designs and on the (constant) instantaneous drive for D4.

and in Section 6, E4: "single-beam sanity case: expected ratio D4/D3 = `a_out^2 / E|y|^2(p_cap)`".

### E5 (medium) — the rate bound: conditions missing, and it is loose where the drive is decided

Where: Section 3.4, "which is an achievable rate for Gaussian `s_k` (uncorrelated-noise bound)".

Problem. (i) Conditions are not stated (Section 2.4). (ii) The bound is not close to the mutual information of
the non-linear channel when the distortion at the user comes from the user's own beam: it is then a function
of the wanted symbol and carries information. In the scalar test the gap is 0.23 bit at 10 dB and 1.48 bit at
20 dB for `p = 1`, and 0.81 / 2.39 bit at the cap (table in Section 2.4, `m4` part b). The drive level that
RQ2(b) reports is therefore the best drive for a receiver that treats distortion as noise, not a property of
the hardware. (iii) "approximate for a few finite-alphabet streams" understates the effect: with three QPSK
streams (exhaustive expectation over the 64 symbol vectors, same precoder) the true SINDR is 0.8 to 3.6 dB
above the Gaussian model at 1 beamwidth separation and 0.06 to 0.7 dB at 0.4 beamwidth, and the radiated power
3.4 to 4.7 % higher (`m4`, part c). The document already plans this check (step 6); the size should be
expected.

Corrected text:

> ... `R_k = log2(1 + SINDR_k)`. For Gaussian `s_k` this is a lower bound on `I(s_k; r_k)`: it needs
> `E[e_k s_k^*] = 0`, not independence, a receiver that knows `c_k`, and symbols independent over time. It is
> the rate of a receiver that treats `e_k` as noise; it is not the capacity of the non-linear channel (for one
> beam the exact mutual information is 0.2 to 1.5 bit higher at 10 to 20 dB and `p_n = 1`). Drive levels
> reported under RQ2 are optimal for this receiver.

### E6 (low) — truncation: state `q_max`, the size of the tail and the sign of its bias

Where: Section 3.3, "The series is truncated at `q_max`; the missing output power ... is added to the
diagonal of `C_d`."

The construction is sound (Section 2.3 vi, vii). It treats the missed terms as spatially white, while for
strongly correlated elements they are beamformed. For one beam the exact `a^H C_d a` is `N^2 D`; the code
gives (`m3_code_pa.py`, part c, N = 64): −0.007 % (`p = 1`), −0.03 % (`p = 4`), −0.73 % (`p = 10`) with
`q_max = 12` for Rapp 2; −0.91 % at the cap for Rapp 3; −0.26 % (Rapp 2) and −0.34 % (Rapp 3) at the cap
with `q_max = 16`. The bias is
optimistic for the users (less distortion on the beam) and pessimistic for the illumination with `R_y`. It is
negligible, but the document should give the numbers, and it does not say which `q_max` is used.

Corrected text: "The series is truncated at `q_max` (12 in the designs, 16 in the evaluation); the missing
output power, at most 0.9 % of the distortion power at the drive cap and about 0.01 % at 0 dB back-off, is
added to the diagonal of `C_d`. This keeps `[R_y]_nn = E|y_n|^2` exact and `C_d` positive semidefinite; it
underestimates the beamformed distortion by at most that share."

### E7 (low) — dual of D1: one block and the signs are missing

Where: Section 4, "Dual certificate for D0/D1".

The dual also has the constraint `M_s = D(mu) − A(nu) + sum_j lambda_j h_j h_j^H >= 0` (from the sensing
covariance) and the sign conditions `nu, lambda >= 0`, `mu >= 0` for D1-ineq (`mu` free for D1-eq). `M_s >= 0`
is implied when `K >= 1`, but for `K = 0` (the limiting case "one sensing direction and no users" of step 5)
the dual as written has no matrix constraint: it is unbounded below, or zero if `mu >= 0` is imposed, and in
neither case an upper bound. The code (`certificate.py`) has all of
it. Corrected text: add "and `M_s = D(mu) − A(nu) + sum_j lambda_j h_j h_j^H >= 0`, with `nu, lambda >= 0` and
`mu >= 0` (`mu` free for D1-eq); `M_s >= 0` is implied by any `M_k >= 0` when `K >= 1`".

### E8 (low) — S2: say exactly what holds

Where: Section 3.5, "For a rank-one `R` it is a monotone function of S1."

True, and it can be stated exactly (Section 2.5). Corrected text:

> **S2 (secondary): Cramér–Rao bound** for `(ux, uy)` ..., thermal noise only, the transmitted samples known
> to the receiver. The Fisher information depends on `R` through `[a, da/dux, da/duy]^H R [a, da/dux, da/duy]`
> only: `J = (2 L |alpha|^2 / sigma^2) Re{ (a^H R a) A'^H (I − a a^H / N) A' + N A'^H (R − R a a^H R / (a^H R a)) A' }`.
> For a rank-one `R` the second term vanishes and the bound is inversely proportional to the illumination of
> the target direction; for any `R` the S1-based value is an upper bound on the bound. With `R = B R_x B^H` the
> echo of the distortion is neglected as a disturbance, which presumes an echo far below the noise per sample.

### E9 (low) — notation collisions

`p` is the Rapp smoothness (3.2), the element drive `p_n` (3.2, 3.3) and the per-element power limit in the
dual (4). `G` is the complex gain and `G_s` the illumination. `R` in 3.5 is a placeholder for `R_y` or
`B R_x B^H`, in Section 4 the ideal-amplifier covariance. Suggested: smoothness `s`, power limit `P_el`,
illumination `Gamma_s` or `S1` throughout.

### E10 (low) — conditions of the intermodulation statement

Where: Section 3.3, last paragraph. Add "for equal element powers (superposed steered beams)", and "modulo the
grating-lobe period `1/d` in `u`". With a tapered solution `alpha_1(p_n)` varies over the aperture and the
intermodulation beams are broadened.

### E11 (low) — back-off definitions: reference and array value

Where: Section 3.2. Corrected text: "Input back-off `IBO_n = −10 log10 p_n`, relative to the input saturation
power `A_sat^2 / G_ss^2` (one in normalised units, where the linear characteristic would reach `P_sat`); output
back-off `OBO_n = −10 log10 (E|y_n|^2 / P_sat)`. Results are indexed by the array value
`OBO = −10 log10 (tr(R_y) / (N P_sat))`. A Gaussian drive at the cap reaches OBO = 0.39 dB (Rapp 2), 0.29 dB
(Rapp 3)."

## 4. Document against code, and bugs

Discrepancies (code at `fe8c7e4` unless stated):

| ID | Document | Code | Comment |
|---|---|---|---|
| D1 | 3.4: `w^_k = Y s_k^H / L`, any block | least-squares gain `cross / sym_energy`; symbol blocks orthogonalised by default | Code is right; document to be updated (E3). |
| D2 | Proposition 1 applied to D4 without condition | holds exactly only with `orthogonal=True` | E3. |
| D3 | Dual without `M_s` and signs | `certificate.py` has both | E7. |
| D4 | `q_max` unspecified | designs `qmax=12, order=64`; `evaluate` `qmax=16, order=96` | Mismatch of the two models at the cap: 5e-4 on `h^H C_d h`, below 1e-4 on `h^H R_y h` (`m3`, part d). A D3 point feasible to `tol = 1e-5` in the design model can miss the target by about 1e-4 in the evaluator. Use one setting or widen the tolerance statement. |
| D5 | D1 has an equality form (D1-eq) | `sdr.py` and `firstorder.py` implement `[R]_nn <= p` only | Not implemented. |
| D6 | `g_e = pi cos(theta)` "(assumption)" | `element_gain(peak_gain=pi)` for any `dx, dy` | Right for `d = lambda/2` only; for other spacings the large-array value is `4 pi dx dy`. |
| D7 | S3 defined | `metrics.radiation_pattern` exists, no S3 figure | Not implemented. |
| D8 | D3 "started from the best D2 point and from scaled D1 solutions; the best feasible result is kept" | `solve_first_order` takes one start; multi-start is left to the caller (`study.py`, not reviewed) | Not checked. |
| D9 | DC law in watts with `eta_max` | `dc_load = mean_n sqrt(p_out)` (relative to all elements at saturation) | Consistent with the document's law; both carry E1. |
| D10 | Section 5, step 4: "Proposition 1 holds numerically for every D2, D3, D4 point" | tested for one D3 point and one D4 block (`tests/test_satisac_designs.py`) | Adequate as a test; the claim "every point" needs the check in the experiment script. |

Bugs and weaknesses demonstrated:

- **B1 (fixed in `fe8c7e4`)** `equivalent_linear` at `73c9398`: false claims in the docstring, numbers under E3.
- **B2 (open, latent)** `Evaluation.ibo_db`, `obo_db`, `dc_load` and the drive cap `p_drive_max` assume
  `amp.gain = 1` and `amp.a_sat = 1`, and nothing enforces it. `Scenario` accepts `Rapp(gain=3, a_sat=2)`; then
  for `p_in = 0.25`: `ibo_db = 6.02` (true value relative to the input saturation power: 2.50), `obo_db = −2.00`
  (true: 4.02), `dc_load = 1.26` (above one) (`m9`, part b). Either validate in `Scenario.__post_init__` or
  compute the three properties from `amp.gain` and `amp.p_sat`.
- **B3 (open, E2)** `constant_envelope.py`: per-block gain not constrained; reported rate presumes per-block
  gain knowledge. Numbers under E2.
- **B4 (open, E1)** `dc_load` and `dc_cap` implement the mean-power law.
- No error was found in `pa.py`, `metrics.py`, `evaluate.py` (analytical part), `certificate.py`, `link.py`
  formulas, or `sdr.py`. `pa.py` against the independent reference (`m3`, part a), Rapp 2 and 3, `q <= 12`:
  coefficient error relative to `sqrt(E|y|^2)` at most 1e-7 for `p <= 1`, 4e-5 (order 64) and 5e-6 (order 96) at
  `p = 4`, 1.8e-4 and 7e-5 at `p = 10`; output power 5.6e-4 and 1e-4 at `p = 10`. Soft limiter: 1e-3 to 6e-3 at
  all orders (kink; the test file says so). Trace identity exact to 3e-16 with `tail="diagonal"`, deficit up
  to 1.4e-3 with `tail="none"`; smallest eigenvalue of `C_d` at rounding level (`m3`, part b).

## 5. Numerical results in one place

| # | Script | What | Result |
|---|---|---|---|
| 5.1 | `m1_series.py` | orthonormality, kernel identity, closed forms, tail against `q_max`, cap outputs, Hardy–Hille formula | Section 2.3 |
| 5.2 | `m2_xcorr_mc.py` | series against quadrature and Monte Carlo, 84 cases, complex `rho` | series error 2.6e-9; Monte Carlo within 2.16 standard errors |
| 5.3 | `m3_code_pa.py` | `pa.py` against the reference; trace; positive semidefiniteness; tail bias; model mismatch | Sections 3 (E6) and 4 |
| 5.4 | `m4_sindr.py` | SINDR against simulation; exact mutual information; QPSK streams | Sections 2.4, E5 |
| 5.5 | `m5_fim.py` | closed-form Fisher information against `metrics.angle_crb`; rank-one identity; bound | Section 2.5 |
| 5.6 | `m6_block.py`, `m6b_colocated.py`, `m6c_gain_phase.py` | block identities, bound violation without orthogonalisation, gain phase over blocks | E2, E3 |
| 5.7 | `m7_dc.py` | envelope law against mean-power law; in-band share of third-order distortion | E1, Section 2.5 |
| 5.8 | `m8_dual.py` | dual of the document against the primal semidefinite program | equal to 6e-10 |
| 5.9 | `m9_misc.py`; inline check of `waveform.py` | Section 7 numbers; non-normalised amplifier; `shape`/`matched_samples` scaling | 4.652 W, 1.157 W, 1453.4 K; B2; waveform power ratio 0.99997, matched-filter error 1.3e-3, unit noise 1.0006 |

The existing tests `tests/test_satisac_pa.py`, `test_satisac_evaluate.py`, `test_satisac_array.py`,
`test_satisac_link.py` pass (33 tests). `tests/test_satisac_designs.py` was read, not run.

## 6. Not checked

- The optimisation claims (global optimality, KKT, bracketing of D3) beyond the algebra of the dual and of
  Proposition 1.
- 3GPP source values, link margins and the echo budget numbers (the radar-equation algebra in
  `link.echo_element_snr` was checked dimensionally and term by term, no numbers).
- D4 at the default block length 1024 (runs were made at 8 to 512 symbols).
- `scenarios.py`, `study.py`, `symbols.py`, `waveform.py` beyond the one scaling check.
- Whether the mean-power DC law is closer to a measured solid-state amplifier than the envelope law; E1 is
  about the consistency of the class-B model, not about measurements.

## 7. Sources and read levels

| Work | Used for | Read level |
|---|---|---|
| Mollén, Gustavsson, Eriksson, Larsson, "Spatial characteristics of distortion radiated from antenna arrays with transceiver nonlinearities", arXiv:1711.02439v2 | orthogonality relation, eq. (28) | A for Section III-B around eqs. (22)–(32) (extracted text); the rest not re-read here |
| Mollén, Larsson, Eriksson, "Waveforms for the massive MIMO downlink: amplifier efficiency, distortion, and performance", arXiv:1510.01397v1 | class-B efficiency, eq. (69) | A for the passage around eq. (69) only |
| Hassibi and Hochwald, "How much training is needed in multiple-antenna wireless links?", IEEE Trans. Inf. Theory 2003, doi:10.1109/tit.2003.809594 | usual reference for the worst-case uncorrelated-noise argument | C: metadata only (Crossref). Not relied on: the bound is proved in Section 2.4. |
| Médard, "The effect upon channel capacity in wireless communications of perfect and imperfect knowledge of the channel", IEEE Trans. Inf. Theory 2000, doi:10.1109/18.841172 | same | C: metadata only. Not relied on. |
| Aghdam et al. 2020; You et al. 2022; Qureshi et al. 2026 (as quoted in `docs/c3/literature/L1`, `L3`) | mean-power DC law | not opened by me; cited through the project's notes only |

The Hardy–Hille formula is quoted without a verified source; it was checked numerically (series of 401
terms against the closed form, three points, 12 digits; `m1` part f), and the identity it yields was verified
independently (5.1, 5.2).
