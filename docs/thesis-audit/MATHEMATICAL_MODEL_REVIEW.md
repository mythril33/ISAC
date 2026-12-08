# MATHEMATICAL_MODEL_REVIEW.md

**Phase:** 1 (validation of what exists) and input to Phase 5 · **Date:** 8 Dec 2026

This document checks the mathematics that is already in the project. Section 5 states what a valid model for the recommended thesis must contain. It introduces no algorithm.

Notation: $\mathbf p_u$ user position, $\mathbf p_k,\mathbf v_k$ position and velocity of satellite $k$ in ECEF, $r_k=\lVert\mathbf p_k-\mathbf p_u\rVert$, $\mathbf u_k=(\mathbf p_k-\mathbf p_u)/r_k$ (unit vector from user to satellite), $\dot r_k=\mathbf v_k^\top\mathbf u_k$ for a static user. Clock terms are in metres ($b$) and metres per second ($d$).

---

## 1. Summary

| Model element | As implemented | Verdict |
|---|---|---|
| Orbit and frame conversion | Circular Kepler, rotation to ECEF, velocity corrected by $-\boldsymbol\omega\times\mathbf r$ | Correct |
| Range rate and its Jacobian | $\partial\dot r/\partial\mathbf p_u=-(\mathbf v-\dot r\,\mathbf u)/r$ | Correct, verified numerically |
| Pseudorange and its Jacobian | $\partial r/\partial\mathbf p_u=-\mathbf u$ | Correct |
| Receiver clock | Constant bias $b$ with non-zero drift $d$ | **Inconsistent** |
| Satellite clocks | Absent | **Missing** |
| Ephemeris error | One constant along-track scalar per satellite | **Too simple to support the thesis claim** |
| Measurement noise | $\sigma_f=1$ Hz, $\sigma_\rho=3$ m, white, fixed | **Unjustified** |
| Estimator | Weighted Gauss-Newton | Correct |
| CRB | $(\mathbf H^\top\mathbf W\mathbf H)^{-1}$ at the true state | Correct for the matched model only |
| Altitude aiding | Pseudo-measurement of geocentric radius, $\sigma_h=10$ m | Correct but inert |
| Bistatic SNR | Standard equation with coherent gain | Correct formula, invalid EIRP |
| OFDM ICI | $\mathrm{SIR}\approx 3/(\pi\varepsilon)^2$ | Correct approximation, wrong requirement |
| Edge latency and energy | Sum of compute and transfer terms | Dimensionally correct, parameters arbitrary |

---

## 2. The LEO model, element by element

### 2.1 Geometry

The script forms $\mathbf r_{\rm ECI}=a(\cos u\,\mathbf P+\sin u\,\mathbf Q)$ with $u=u_0+nt$ and rotates by $\theta=\omega_e t$. The ECEF velocity is the rotated inertial velocity plus $(\omega_e y,\,-\omega_e x,\,0)$, which equals $-\boldsymbol\omega\times\mathbf r$.

Checks: inertial speed 7.5851 km/s against $\sqrt{\mu/a}$ = 7.5851 km/s. ECEF velocity against a central difference of position: 2.5e-6 m/s. Range rate against $\mathrm d r/\mathrm d t$: 1.6e-3 m/s on a 0.1 s grid.

Simplifications to state in the thesis: two-body circular motion, no $J_2$, the local vertical is taken as the spherical direction at the geodetic latitude (elevation error below 0.2 deg), no light-time correction, no Sagnac term.

### 2.2 Doppler measurement

Implemented: $z_{\dot\rho,k}=\dot r_k+d+\varepsilon$, with $\sigma_{\dot\rho}=(c/f_c)\,\sigma_f$.

Jacobian check: the analytic form $-(\mathbf v_k-\dot r_k\mathbf u_k)/r_k$ agrees with finite differences to 4.5e-10 (largest entry is 1).

**Sign inconsistency (F-13).** The concept document writes

$$f_{D,k}=-\frac{f_c}{c}\,\dot r_k+f_c\,\dot{\delta t}_u .$$

Its own pseudorange equation, $\rho=r+c\,\delta t_u-\dots$, implies $\dot\rho=\dot r+c\,\dot{\delta t}_u$ and therefore $f_D=-\tfrac{f_c}{c}\dot\rho=-\tfrac{f_c}{c}\dot r-f_c\dot{\delta t}_u$. The code follows the second convention. Because the drift is a free parameter the estimates are unaffected, but the thesis must fix one convention and keep it.

### 2.3 Pseudorange measurement and the clock model

Implemented: $z_{\rho,k}(t)=r_k(t)+b+\varepsilon$ with constant $b$ = 300 m, together with $d$ = 0.5 m/s in the range rate.

A clock with frequency offset $d\neq 0$ has a time offset that grows: $b(t)=b_0+d\,(t-t_0)$. The simulation and the estimator share the same inconsistent model, so the error is invisible in the script's own results.

Effect, measured with a consistent truth and the script's estimator (100 runs):

| Window | RMSE as implemented [m] | RMSE with $b(t)=b_0+d\,t$ [m] |
|---|---|---|
| 10 s | 0.85 | 0.86 |
| 60 s | 0.34 | 0.38 |
| 300 s | 0.15 | 3.28 |

The drift used, 0.5 m/s, is a fractional frequency offset of 1.7e-9. An uncompensated temperature-compensated crystal oscillator at 1e-7 to 1e-6 would give 30 to 300 m/s. The estimator must therefore model the bias as a function of time, and for longer windows as a stochastic process.

Satellite clocks are absent. The concept document includes $-c\,\delta t_{s,k}$ in the pseudorange equation, but nothing in the code corresponds to it. This is acceptable only for a network whose satellites are synchronised to a common reference, and then a residual per-satellite timing error still belongs in the model.

### 2.4 Ephemeris error

Implemented: the true argument of latitude is $u_{0,k}+\delta_k/a$ with $\delta_k\sim\mathcal N(0,\sigma^2)$ drawn once per satellite, while the estimator uses $u_{0,k}$.

Physical meaning: an along-track shift of $\delta$ is a shift of that satellite's pass in time by $\delta/v$. For $\delta$ = 100 m this is 13 ms. Near closest approach the range acceleration is about 87 m/s$^2$ (measured in the simulation), so the range-rate error is about 1.15 m/s, or 43 Hz at 11.3 GHz.

This single number explains finding F-03. With 1 Hz Doppler noise a 43 Hz systematic term dominates by two orders of magnitude. With 100 Hz noise it barely matters.

What the model omits: radial and cross-track position error, velocity error, growth of along-track error with time since the ephemeris epoch, correlation between satellites sharing an orbit-determination source, and any difference between pseudorange and Doppler sensitivities other than through geometry. The 11 Oct review singled out exactly this correlation structure as the defensible contribution.

### 2.5 Measurement noise

$\sigma_f$ = 1 Hz and $\sigma_\rho$ = 3 m are entered as constants at 1 Hz measurement rate, independent of elevation, signal bandwidth, integration time and carrier-to-noise ratio.

They should follow from the signal. For a reference signal with RMS bandwidth $\beta$ and RMS duration $T_{\rm rms}$ at post-integration energy ratio $E/N_0$:

$$\sigma_\tau\ge\frac{1}{2\pi\beta\sqrt{2E/N_0}},\qquad \sigma_f\ge\frac{1}{2\pi T_{\rm rms}\sqrt{2E/N_0}} .$$

The first is implemented and verified in the project (`lesson02`, `lesson05`: 18.5 cm two-way at 100 MHz and 10 dB). Lesson 5 also shows the threshold: below about 15 dB post-integration SNR the estimator leaves the bound by orders of magnitude. The position-level bound inherits this condition. This link between the waveform lessons and the positioning layer does not exist in the code yet, and it is what makes the thesis an ISAC thesis rather than a navigation exercise.

### 2.6 Estimator and bound

Weighted Gauss-Newton on the stacked residual, step limited to 50 km, convergence at 1 mm. Initial error 10 km per axis.

Consistency for the matched model, 400 runs:

| Measurements | Window | RMSE [m] | CRB [m] | Ratio | Mean NEES (expected) |
|---|---|---|---|---|---|
| Doppler | 10 s | 1.170 | 1.171 | 0.999 | 4.17 (4) |
| Doppler | 60 s | 0.488 | 0.487 | 1.002 | 4.02 (4) |
| Doppler + delay | 10 s | 0.830 | 0.793 | 1.046 | 5.47 (5) |
| Doppler + delay | 60 s | 0.339 | 0.325 | 1.040 | 5.03 (5) |

The Doppler-only rows are consistent. The 10 s Doppler + delay row is about three standard errors high in NEES (F-15, unexplained).

The bound $(\mathbf H^\top\mathbf W\mathbf H)^{-1}$ is the CRB for deterministic unknowns under Gaussian noise when the model is correct. Three validity limits apply:

1. It says nothing when the estimator's model is wrong. With an unmodelled nuisance $\boldsymbol\eta\sim\mathcal N(\mathbf 0,\boldsymbol\Sigma_\eta)$ entering through $\mathbf D=\partial\mathbf h/\partial\boldsymbol\eta$, the blind estimator's error covariance to first order is
$$\mathbf P_{\rm blind}=(\mathbf H^\top\mathbf W\mathbf H)^{-1}+\mathbf A\boldsymbol\Sigma_\eta\mathbf A^\top,\qquad \mathbf A=(\mathbf H^\top\mathbf W\mathbf H)^{-1}\mathbf H^\top\mathbf W\mathbf D .$$
This audit evaluated the formula on the unmodified simulation and it predicts the Monte Carlo RMSE within 7 % (see `PROJECT_AUDIT.md` Section 5).
2. It assumes the measurement noise values are themselves attainable (Section 2.5).
3. It is a local bound. Lesson 5 and MIMO Lesson 3 both show cases where a local bound is far from the actual error.

### 2.7 Altitude aiding

A pseudo-measurement $h_{\rm ref}=\lVert\mathbf p_u\rVert$ with $\sigma_h$ = 10 m is appended. The Doppler-only solution already has a vertical sigma of 0.44 m at 30 s, so the aid changes nothing (0.4367 m to 0.4363 m). The reference value is the exact truth, which would bias a consistency test if the aid mattered. Either remove it or use it in a scenario where it matters (few satellites, short window).

### 2.8 Conditioning

For the 4-state Doppler problem at 30 s the Fisher matrix has condition number 1.7e5, caused by mixing metres and metres per second. For the augmented problem of the identifiability probe it is 4e8 to 1e10 (Doppler only) and 4e6 to 3e7 (with delay). Normal equations in double precision lose about half the digits at 1e8. State scaling and a QR or square-root formulation are required before any conclusion about rank is drawn from numerical experiments.

### 2.9 Sensing budget (M4)

$$\mathrm{SNR}=\frac{\mathrm{EIRP}\,\sigma\,\lambda^2G_rT_{\rm int}}{(4\pi)^3R_t^2R_r^2\,kT_{\rm sys}}$$

The formula is the bistatic radar equation with the full signal energy over $T_{\rm int}$ used coherently. That requires the receiver to know the whole transmitted waveform, not only its pilots, which the 8 Oct design study handled by regenerating the decoded frame.

Parameter check against the Radio Regulations: EIRP 55 dBW spread over 240 MHz from 700 km gives $55-127.9-23.8=-96.7$ dBW/m$^2$/MHz. The Article 21 limit for non-GSO FSS in 10.7 to 11.7 GHz is $-116$ dBW/m$^2$/MHz above 25 deg. The compliant EIRP is 35.7 dBW at 700 km and 33.6 dBW at 550 km.

| EIRP [dBW] | 13 dB range, 10 m$^2$ | 100 m$^2$ | $10^4$ m$^2$ |
|---|---|---|---|
| 55 (as documented) | 41.7 km | 132 km | 1,000 km |
| 40 (course lessons) | 7.4 km | 23.5 km | 234 km |
| 35.7 (limit-compliant) | 4.5 km | 14.3 km | 143 km |

Also missing: direct-path interference (about 58 dB above the echo for a 0 dBi sidelobe in the documented geometry), clutter, range and Doppler migration over the integration time, and losses.

### 2.10 Closed loop to communication (M5)

Residual Doppler is computed as $(f_c/c)\max_k\lVert\partial\dot r_k/\partial\mathbf p_u\rVert\,\Delta p$, giving 440 Hz per km at Ku, and timing error as $\Delta p/c$. Both are correct as worst-case first-order maps.

Two corrections are needed. The comparison should be against the NTN uplink timing and frequency error requirements for the UE, not against the downlink cyclic prefix. And the position error is not the only contributor: the UE computes its pre-compensation from its position *and* the broadcast ephemeris, so the ephemeris error enters the timing and Doppler error directly as well as through the position estimate. The two contributions are correlated.

### 2.11 Edge split (M6)

Latency is on-board operations over on-board throughput, plus bits over feeder rate, plus propagation, plus ground operations over ground throughput. The structure is reasonable. None of the numbers has a source, and no quantity in M1 to M5 depends on the cut point. It cannot support a research claim.

---

## 3. Checklist from the master prompt, Section 6

| Topic | State in the existing work | What a valid model must do |
|---|---|---|
| Identifiability and observability | Shown only for position + clock, and (probe) for one along-track scalar per satellite | Determine rank and conditioning for the full nuisance set, as a function of satellites, planes and window |
| Parameter ambiguity | Not analysed | See Section 5.3: three expected near-ambiguities |
| Clock bias and drift | Inconsistent | Time-varying bias; satellite terms |
| Ephemeris uncertainty | One scalar | Radial, along-track, cross-track, with time dependence and a justified prior |
| Doppler uncertainty | Fixed 1 Hz | From signal model, elevation dependent |
| Timing synchronisation | Not modelled | Per-satellite timing residual |
| Array calibration | Not applicable (single-antenna user) | State as out of scope |
| Geometric dilution | Implicit in the CRB | Report DOP-like factors separately from noise |
| CRB validity | Matched model only | Hybrid bound for random nuisances, plus mismatch analysis |
| Numerical conditioning | 1e5 to 1e10 | Scaling, QR, documented tolerance for rank decisions |
| Model mismatch | Demonstrated, not analysed | First-order mismatch covariance, checked by Monte Carlo |

---

## 4. Spot checks of the course mathematics

| Claim | Independent check | Result |
|---|---|---|
| Range CRLB, flat 100 MHz, $E/N_0$ = 10 dB: 18.49 cm | $c/(2\cdot2\pi\cdot B/\sqrt{12}\cdot\sqrt{20})$ = 18.48 cm | Agrees |
| $R_{ua}v_{ua}=c\lambda/8$ at 28 GHz: 4.018e5 m$^2$/s | 3e8 x 0.010707 / 8 = 4.015e5 | Agrees |
| OFDM PAPR at 1e-3, N = 1024: 11.6 dB | $10\log_{10}\ln(N/10^{-3})$ = 11.4 dB | Agrees |
| Noise floor, 100 MHz, NF 7 dB: -87.0 dBm | -174 + 80 + 7 | Agrees |
| Albersheim, Pd 0.9, Pfa 1e-6: 13.1 dB | Standard value 13.1 to 13.2 dB | Agrees |
| Distributed beamforming gain, M = 4, 30 deg phase error: 5.16 dB | $10\log_{10}(1+3e^{-\sigma^2})$ = 5.16 dB | Agrees |
| ULA, N = 8: HPBW 12.80 deg, D = 9.03 dBi | 0.886 x 2/N rad = 12.69 deg, $10\log_{10}8$ = 9.03 | Agrees |
| Water-filling frontier, cvxpy against KKT | Script's own cross-check: 9.8e-10 b/s/Hz | Agrees |
| Angle CRB closed form against brute-force FIM | Script's own cross-check: identical to 5 digits | Agrees |
| Extended-target SDR at 25 dB SINR | Re-run gives a different optimum and a violated SINR | **Does not reproduce (F-11)** |

No error was found in the course mathematics that was checked. The check covered the scripts' outputs and the closed forms above, not every derivation in the eleven documents.

---

## 5. What the thesis model must contain

Statement of the model to be validated in Phase 6. Nothing here is implemented.

### 5.1 Measurement model

For satellite $k$ at epoch $t_n$, with believed orbit $(\mathbf p_k,\mathbf v_k)$ and orbit error $(\mathbf e_k,\dot{\mathbf e}_k)$:

$$\rho_{k,n}=\lVert\mathbf p_k(t_n)+\mathbf e_k(t_n)-\mathbf p_u\rVert+b_u(t_n)-b_k+\varepsilon_{\rho},$$
$$\dot\rho_{k,n}=\big(\mathbf v_k(t_n)+\dot{\mathbf e}_k(t_n)\big)^{\!\top}\mathbf u_{k,n}+d_u-d_k+\varepsilon_{\dot\rho},$$
$$b_u(t)=b_0+d_u\,(t-t_0).$$

Orbit error in the satellite's radial, along-track, cross-track frame, as a starting hypothesis to be justified from the literature:

$$\mathbf e_k(t)=\mathbf R_{{\rm RTN},k}(t)\begin{bmatrix}\delta_{r,k}\\ \delta_{a,k}+\dot\delta_{a,k}(t-t_0)\\ \delta_{c,k}\end{bmatrix}.$$

Parameters of interest $\boldsymbol\theta=[\mathbf p_u,b_0,d_u]$. Nuisances $\boldsymbol\eta_k=[\delta_{r,k},\delta_{a,k},\dot\delta_{a,k},\delta_{c,k},b_k,d_k]$ with prior $\mathcal N(\mathbf 0,\boldsymbol\Sigma_\eta)$. The nuisance set is introduced in stages (Section 5.4).

### 5.2 Bound

Hybrid information matrix and the equivalent information for $\boldsymbol\theta$:

$$\mathbf J_H=\begin{bmatrix}\mathbf J_{\theta\theta}&\mathbf J_{\theta\eta}\\ \mathbf J_{\eta\theta}&\mathbf J_{\eta\eta}+\boldsymbol\Sigma_\eta^{-1}\end{bmatrix},\qquad
\mathbf J_e=\mathbf J_{\theta\theta}-\mathbf J_{\theta\eta}\big(\mathbf J_{\eta\eta}+\boldsymbol\Sigma_\eta^{-1}\big)^{-1}\mathbf J_{\eta\theta}.$$

By the matrix inversion lemma this equals $\mathbf H_\theta^\top(\mathbf R+\mathbf H_\eta\boldsymbol\Sigma_\eta\mathbf H_\eta^\top)^{-1}\mathbf H_\theta$: estimating the nuisances jointly and whitening by the nuisance-induced covariance give the same bound for $\boldsymbol\theta$ under linearisation. This equivalence was already noted in the 11 Oct review. It means the estimator itself is not the contribution. The contribution is the structure of $\boldsymbol\Sigma_\eta$ and $\mathbf H_\eta$, and what it implies.

Limits that must be reproduced as tests: $\boldsymbol\Sigma_\eta\to\mathbf 0$ gives the perfect-ephemeris CRB, and $\boldsymbol\Sigma_\eta\to\infty$ gives the deterministic-nuisance CRB where it exists.

Validity note: the hybrid bound applies to the mean squared error averaged over the prior. For one fixed constellation realisation the error can be larger or smaller. Monte Carlo runs must redraw the nuisances.

### 5.3 Expected near-ambiguities (hypotheses to test, not results)

1. **Along-track offset against user displacement along the ground track.** Both shift a satellite's Doppler curve in time. Satellites in planes with different track directions should separate them. A single plane should not.
2. **Along-track offset against per-satellite frequency offset, for short windows.** Over a window in which the range acceleration is nearly constant, a time shift of the Doppler curve is close to a constant Doppler offset.
3. **Radial offset against per-satellite time offset in pseudorange.** Identical at one epoch, separable only through the change of geometry over the pass.

If all three nuisance types are free and uninformed, the problem is expected to be unidentifiable for realistic windows. The scientific question is which priors, which measurement set and which geometry restore identifiability, and at what cost in accuracy.

### 5.4 Staged introduction of nuisances

| Stage | Nuisance set | Purpose |
|---|---|---|
| N0 | none | Reproduce the perfect-ephemeris bound |
| N1 | $\delta_a$ | Reproduce the existing project result |
| N2 | $\delta_a,\dot\delta_a$ | Time-growing along-track error |
| N3 | $\delta_r,\delta_a,\dot\delta_a,\delta_c$ | Full position-error structure |
| N4 | N3 + $b_k$ | Network timing residual |
| N5 | N4 + $d_k$ | Free-running satellite oscillators (opportunistic limit) |

Each stage has the same three outputs: rank and conditioning, the hybrid bound, and the Monte Carlo error of the baseline and the model-aware estimator.

### 5.5 Baselines

1. Ephemeris-blind weighted least squares (exists).
2. Perfect-ephemeris CRB (exists).
3. Blind estimator with the first-order mismatch covariance as its predicted error (verified in this audit).
4. Model-aware estimator: augmented MAP, or equivalently generalised least squares with the nuisance-induced covariance.
