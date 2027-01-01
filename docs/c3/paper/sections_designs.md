# 3. Designs and bounds

All designs maximise the illumination $G_s$ subject to a common target $\gamma$ on every user's SINDR. Sweeping
$\gamma$ gives a front of minimum rate against illumination; how a front is read from the designs is described
below.

| | Design | Hardware model | Role |
|---|---|---|---|
| D0 | linear, total power $N P_\mathrm{sat}$ | ideal amplifiers | reference for the per-element limit |
| D1 | linear, $[R]_{nn} \le P_\mathrm{sat}$ | ideal amplifiers | upper bound for everything |
| D1c | linear, $[R]_{nn} \le P_\mathrm{c}$ | ideal amplifiers | upper bound for D2, D3 and D4 under the drive caps |
| D1g | linear, $[R]_{nn} \le P_\mathrm{g}$ | ideal amplifiers | upper bound for D2 and D3 under their drive cap |
| D2 | linear, designed without the distortion, best back-off | real amplifiers | baseline practice |
| D2c | D2 with clipping and filtering | real amplifiers, waveform level | baseline practice |
| D3 | linear, amplifier model in the optimisation | real amplifiers | amplifier-aware design |
| D4 | constant-envelope blocks | real amplifiers | symbol-level reference |

**D0, D1, D1c, D1g.** With ideal amplifiers the problem is convex in the covariance matrices
$(R, R_1, \dots, R_K)$ and the relaxation is tight. We solve it in factorised form and certify every solution
by a dual bound: multipliers fitted to the solution and shifted to dual feasibility give an upper bound by
weak duality, without a semidefinite solver.

**D2.** The designer ignores the distortion but not the hardware limits. We call this design *distortion-unaware*,
and the word is narrower here than in most papers, where it stands for a design that assumes ideal amplifiers: D2
knows the curve of one element and compensates its gain and phase, and its one back-off and one margin are chosen on
measured values. What it does not model is where the array radiates the distortion. A D1-type design at a reduced
per-element limit (the back-off) gives the wanted output of each element; each element is driven so that the
linear part of its output equals the design, which compensates the gain compression. The design aims a margin
above the target to leave room for the distortion. Back-off and margin are searched continuously, and the
point with the largest achieved illumination among those that really meet the target is kept. The margin
concerns the symbol-rate model; the pulse-shaped signal is held to the target by the calibration described
below.

**D2c.** The standard remedy against envelope peaks is to clip the signal and filter it back into the channel
before the amplifier. D2c takes the precoder of an ideal per-element design, clips the pulse-shaped signal of
each element at a chosen level, filters it, and drives the amplifiers at a chosen mean level. Precoder margin (up
to 12 dB), clip level and drive are searched at waveform level; a point is admissible if the matched-filter SINDR meets the
target and the measured waveform meets every emission rule of the case. The search uses one block of symbols.
Its candidates are then measured on a second block, the best one that is also admissible there is taken, and its
values on the second block are reported. The second block therefore takes part in the choice. If no candidate
passes, the best point of the search block is reported and marked as not validated.

**D3.** The amplifier statistics of Section 2.3 are differentiable in $W$. D3 maximises the illumination by
$R_y$ subject to the SINDR targets and the drive cap $p_n \le p_\mathrm{g}$ with an augmented-Lagrangian method,
started from the D2 point and from scaled bounds. The D2 design that is kept at the same target meets every
requirement of D3 and is one of its candidates: D3 is the admissible design with the largest illumination among
its own ones and this D2, and its record says which was taken. D3 is therefore never below D2 at the same target.

**D4.** For a block of $L$ symbol vectors, D4 chooses the phases of an $N \times L$ matrix of constant
amplitude $a_\mathrm{out}$ so that the users receive their symbols and the block illuminates the sensing
directions. It needs all symbols of a block in advance and one non-convex optimisation per block. It is
included as an upper reference for symbol-level transmission, not as a real-time scheme.

**Calibration of D2, D3 and D4.** These designs are made with the symbol-rate model, but a point counts only if
its pulse-shaped signal meets the requirements. Leakage ratio and mask reach the designs through the drive caps.
The other two requirements are measured on the pulse-shaped signal: the smallest SINDR over the users must reach
the target, and the largest error-vector magnitude over the users must stay within the rule where one is set. For
D2 and D3 the measurement uses a long block of {{cal_symbols}} symbols. For D4 it uses all the blocks that were
designed, taken together, because they are the transmitted signal.

Two settings of the design are adjusted from these measurements: the SINDR it aims at, and a limit on the
error-vector magnitude that the symbol-rate model predicts. A point starts with the target as aim and without a
limit. D2 respects the limit by accepting only back-offs and margins that keep it, D3 and D4 have it as a
constraint. The settings are changed until both requirements hold and the design keeps no more than a small
margin to them, the window of the calibration: {{cal_window_db}} dB above the SINDR target, and {{evm_window}} %
below the rule. A window applies only where its setting acts on the design: the first where the aim still sets
the SINDR, the second where the design is at its limit. The search brackets each setting: if the measured value
does not follow a change as predicted, a larger change is made; if the solver finds no design at a setting, one
between it and the last setting that had a design is tried. The number of designs per point is limited. Among the
designs that meet every requirement as measured, the one with the largest illumination is kept, and a design that
misses one is never reported as a point.

The aim and the limit are settings of the search and no requirements. A D4 design is therefore admissible if
its measured values meet the target and the rule and its amplitude is within the caps, also if its block solver
missed the aim or the limit in some block. Whether it did is stored, together with the measured values of each
block, and steers the next step of the search. A design that misses the measured target by less than the window
is not admissible either, but its measured values are used in the same way to set the next aim and limit.

D2 and D3 lower their drive as part of their own search. If no admissible D4 design is found at the amplitude that
its cap allows, {{amplitudes}} times that amplitude are tried in turn, up to the first with an admissible design.
The sequence ends without one at any amplitude, the full one or a lower one, at which the designs neither met
their own model nor came near the measured target, because less power is not expected to help there; 0.8 is thus
not tried if the designs at 0.9 end this way. The range between the first amplitude with an admissible design and
the one tried before it is then halved {{halvings}}, with fewer designs per step. Of the admissible designs of all
amplitudes tried the one that illuminates most is reported, together with its factor; a larger amplitude does not
always illuminate more, because the limit that the rule asks for changes with it. The largest amplitude with an
admissible design is found to within {{amplitude_step}} of the amplitude at the cap, or {{amplitude_step_db}} dB
of output power; the amplitude that illuminates most is not resolved to this step (Section 7).

A target without an admissible design is reported as infeasible, with the requirement that rules out the designs
made, if there is one: the SINDR target after pulse shaping, or the error-vector magnitude rule. Such a record
says that no admissible design was found within the budget, not that none exists.

**Fronts.** A design made for one SINDR target also serves every lower target, and where the error-vector
magnitude rule binds it can illuminate more than the design made for the lower target: a larger wanted signal
lowers the relative error. At each target the front of D2, D2c, D3 or D4 therefore takes, among the admissible
stored designs made for this target and for all higher ones, the one with the largest in-band illumination after
pulse shaping. Admissible means here that the design reaches its own SINDR target and keeps the rule on the
error-vector magnitude, both as measured. The front of D2c also holds the admissible D2 designs that meet the
leakage ratio and the mask on their reported block: the signal of D2c without clipping is a design of that kind,
but the search of D2c reaches it only on a grid of margins, and at the lowest targets D2 can use a larger margin
than this grid has.

A point is placed at the rate of the design made for the target, or at that of the design taken if that is lower,
so that the design shown reaches the rate it is shown at. A front starts at the rate asked for at the lowest
target of its case. Where all designs give the users more than that, as D2 does under the error-vector magnitude
rule, a first point is added there with the admissible design that illuminates most, because it serves the lower
rate as well. No new design is computed for a front. Designs under a DC cap are read in the same way, each cap by
itself. A front thus answers how much illumination a design family can give with at least a certain SINDR. The
fronts and the differences between them are read this way; the counts of the calibration, of the binding rule and
of the emission readings concern each design as computed for its own target.

Three consequences matter for reading the results. First, designs made for one target agree in measured SINDR
to within the window only where the SINDR aim still sets the design. Under the error-vector magnitude rule D2 can
exceed a low target by many decibels, because only a larger back-off or margin lowers its error; the points
concerned are counted with the results. The baseline D2c must reach
the target as measured as well, but it is not brought down to it: it comes from a search for the largest
illumination among admissible points and can exceed the target by more. Second, whether a point meets the
requirements is judged on the calibration measurement. The values shown for D2 and D3 after pulse shaping come
from another, shorter block of {{report_symbols}} symbols, on which SINDR and error-vector magnitude scatter
around the calibrated values and can lie slightly on the wrong side of a limit. Third, the largest common SINDR of
a design is computed without the error-vector magnitude rule and without the calibration.

**Proposition 1 (upper bound).** Consider any transmission scheme whose amplifier outputs satisfy
$\mathrm{E}|y_n|^2 \le P$ for every element, and let $v_k = \mathrm{E}[y\, s_k^*]$ for unit-power, mutually
uncorrelated user symbols. Then $R_y - \sum_k v_k v_k^H \succeq 0$ and $[R_y]_{nn} \le P$, and the
ideal-amplifier model with covariances $(R_y, v_k v_k^H)$ has user SINR equal to $\mathrm{SINDR}_k$ and
illumination equal to $a(u_t)^H R_y\, a(u_t)$. Hence the optimum of the ideal-amplifier problem with
per-element limit $P$ is an upper bound on the illumination of the scheme at the same SINDR targets.

*Use.* With $P = P_\mathrm{sat}$ the bound is D1 and holds for every scheme. Under the drive caps no element of
a Gaussian linear precoder radiates more than $P_\mathrm{g}$, so D1g bounds D2 and D3; no element of the
constant-envelope design radiates more than $P_\mathrm{c}$, so D1c bounds D4. A clipped and filtered signal can
radiate more within the same rules; only D1 bounds D2c. The distance of D2 from D1g is therefore the largest
gain that *any* amplifier-aware optimisation of a Gaussian linear precoder can have under the same drive cap,
at the rates that D2 reaches. The bounds ignore the shape of the amplifier characteristic and do not know the
rule on the error-vector magnitude: where that rule binds, they remain valid but loose, and the distance to
them contains the cost of the rule. They are not claimed to be achievable.

# 4. Verification

The code is tested at each level: the amplifier statistics against closed forms and Monte Carlo simulation up
to a drive 10 dB above saturation; the analytical evaluator against a time-domain simulation; the factorised
solver against a semidefinite program and against the dual certificate; Proposition 1 at every tested point;
the waveform chain, the leakage ratio and the mask on signals of known spectrum; the reading of the fronts on
made-up fronts. The continuous back-off search of D2 was compared with a dense grid on a small case and was
nowhere below it. Every experiment run repeats a set of consistency checks over all stored operating points:
the dual gap of every bound, the ordering of designs and bounds, that every calibrated design meets its target
and the rule on the calibration measurement, and that the amplifier-aware design is never below the baseline,
which is one of its candidates.
