# 3. Designs and bounds

All designs maximise the illumination $G_s$ subject to a common target $\gamma$ on every user's SINDR. Sweeping
$\gamma$ gives a front of minimum rate against illumination.

| | Design | Hardware model | Role |
|---|---|---|---|
| D0 | linear, total power $N P_\mathrm{sat}$ | ideal amplifiers | reference for the per-element limit |
| D1 | linear, $[R]_{nn} \le P_\mathrm{sat}$ | ideal amplifiers | upper bound for everything |
| D1c | linear, $[R]_{nn} \le P_\mathrm{c}$ | ideal amplifiers | upper bound under the emission limit |
| D1g | linear, $[R]_{nn} \le P_\mathrm{g}$ | ideal amplifiers | upper bound for Gaussian linear precoding |
| D2 | linear, designed without the distortion, best back-off | real amplifiers | baseline practice |
| D2c | D2 with clipping and filtering | real amplifiers, waveform level | baseline practice |
| D3 | linear, amplifier model in the optimisation | real amplifiers | amplifier-aware design |
| D4 | constant-envelope blocks | real amplifiers | symbol-level reference |

**D0, D1, D1c, D1g.** With ideal amplifiers the problem is convex in the covariance matrices
$(R, R_1, \dots, R_K)$ and the relaxation is tight. We solve it in factorised form and certify every solution
by a dual bound: multipliers fitted to the solution and shifted to dual feasibility give an upper bound by
weak duality, without a semidefinite solver.

**D2.** The designer ignores the distortion but not the hardware limits. A D1-type design at a reduced
per-element limit (the back-off) gives the wanted output of each element; each element is driven so that the
linear part of its output equals the design, which compensates the gain compression. The design aims a margin
above the target to leave room for the distortion. Back-off and margin are searched continuously, and the
point with the largest achieved illumination among those that really meet the target is kept.

**D2c.** The standard remedy against envelope peaks is to clip the signal and filter it back into the channel
before the amplifier. D2c takes the precoder of an ideal per-element design, clips the pulse-shaped signal of
each element at a chosen level, filters it, and drives the amplifiers at a chosen mean level. Precoder margin,
clip level and drive are searched at waveform level; a point is admissible if the matched-filter SINDR meets the
target and the measured waveform meets every emission rule of the case. The search uses one block of symbols.
Its candidates are then measured on a second block, the best one that is also admissible there is taken, and its
values on the second block are reported. The second block therefore takes part in the choice. If no candidate
passes, the best point of the search block is reported and marked as not validated.

**D3.** The amplifier statistics of Section 2.3 are differentiable in $W$. D3 maximises the illumination by
$R_y$ subject to the SINDR targets and the drive cap $p_n \le p_\mathrm{g}$ with an augmented-Lagrangian method,
started from the D2 point and from scaled bounds.

**D4.** For a block of $L$ symbol vectors, D4 chooses the phases of an $N \times L$ matrix of constant
amplitude $a_\mathrm{out}$ so that the users receive their symbols and the block illuminates the sensing
directions. It needs all symbols of a block in advance and one non-convex optimisation per block. It is
included as an upper reference for symbol-level transmission, not as a real-time scheme.

**The error-vector magnitude in D2, D3 and D4.** Leakage ratio and mask reach these designs through the drive
caps. The error-vector magnitude is enforced on the design itself. A point is designed without it at the start.
If the pulse-shaped signal exceeds the rule at a user, the design is repeated with a limit on the value that the
symbol-rate model predicts: D2 accepts only back-offs and margins that respect it, D3 and D4 have it as a
constraint. The limit is set from the ratio of the measured to the predicted value, with at most three such
designs per point. D2 and D3 are set on one block of symbols and reported on another; D4 is reported on the
blocks it was designed for. A target at which no design meets the rule is reported as infeasible for that
reason. The largest common SINDR of a design is computed without the rule.

**Proposition 1 (upper bound).** Consider any transmission scheme whose amplifier outputs satisfy
$\mathrm{E}|y_n|^2 \le P$ for every element, and let $v_k = \mathrm{E}[y\, s_k^*]$ for unit-power, mutually
uncorrelated user symbols. Then $R_y - \sum_k v_k v_k^H \succeq 0$ and $[R_y]_{nn} \le P$, and the
ideal-amplifier model with covariances $(R_y, v_k v_k^H)$ has user SINR equal to $\mathrm{SINDR}_k$ and
illumination equal to $a(u_t)^H R_y\, a(u_t)$. Hence the optimum of the ideal-amplifier problem with
per-element limit $P$ is an upper bound on the illumination of the scheme at the same SINDR targets.

*Use.* With $P = P_\mathrm{sat}$ the bound is D1 and holds for every scheme. Under the emission limit no
element of a Gaussian linear precoder radiates more than $P_\mathrm{g}$, so D1g bounds D2 and D3; no element
of the constant-envelope design radiates more than $P_\mathrm{c}$, so D1c bounds D4. The distance of D2 from
D1g is therefore the largest gain that *any* amplifier-aware optimisation of a Gaussian linear precoder can
have under the same drive cap. The bounds ignore the shape of the amplifier characteristic and do not know the
rule on the error-vector magnitude: where that rule binds, they remain valid but loose, and the distance to them
contains the cost of the rule. They are not claimed to be achievable.

# 4. Verification

The code is tested at each level: the amplifier statistics against closed forms and Monte Carlo simulation up
to a drive 10 dB above saturation; the analytical evaluator against a time-domain simulation; the factorised
solver against a semidefinite program and against the dual certificate; Proposition 1 at every tested point;
the waveform chain on signals of known spectrum. The continuous back-off search of D2 was compared with a
dense grid on a small case and was nowhere below it. A mutation trial applies deliberate errors to the code
and checks that a test fails; 32 of 32 were caught on the final code, after tests had been added for the
five that survived a first run. Every experiment run repeats a set of consistency checks over all stored operating
points: the dual gap of every bound, the ordering of designs and bounds, and that the amplifier-aware design
is never below the baseline it is started from.
