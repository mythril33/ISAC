---
title: "Payload-aware ISAC transmit design for LEO satellites: what a saturating amplifier per element and an emission limit leave to the precoder"
author: "Draft for internal review; authors to be added"
date: "22 December 2026"
lang: en-GB
---

::: {.notice}
**Status of this draft.** Text, code and experiments were produced by an AI assistant for the candidate's
review. The candidate and the supervisor have not yet checked them. Statements about the literature rest on a
preliminary search and on works read partly or at abstract level; no claim of novelty is made. Every number
in the abstract and in the Results, Discussion and Conclusion sections is inserted by `scripts/c3_paper.py` from
the result files of the repository.
:::

**Abstract.** Precoders for integrated sensing and communication (ISAC) from low-Earth-orbit satellites are usually designed for an ideal transmitter with one total power budget. We study the transmit side of a direct-radiating array in which every element has its own saturating amplifier whose drive is limited by an adjacent-channel leakage requirement, and ask how the trade-off between the minimum user rate and the power sent towards a sensing direction changes. Four designs are compared with certified upper bounds: linear precoding that ignores the amplifier but uses the best back-off, the same with clipping and filtering, linear precoding with the amplifier model inside the optimisation, and block-optimised constant-envelope transmission. In a 600 km S-band scenario with a 24 dB leakage requirement, amplifier-aware optimisation gains at most 0.01 dB over the distortion-unaware baseline at low and middle rates, and a bound shows that no linear precoder with Gaussian signalling can gain more than 0.24 dB at the middle of the rate range. What decides the result is the output power that the emission limit permits: 2.4 dB more for a constant envelope than for a Gaussian signal, of which the constant-envelope design keeps about 2.0 dB in illumination at the middle of the rate range after pulse shaping. A linear precoder followed by hard clipping and filtering comes within 0.1 dB of the constant-envelope design there, without block-level optimisation. At equal DC power the sign depends on the definition: −1.2 dB with fixed amplifiers and a DC cap, +0.8 dB per unit DC power. The amplifier model is memoryless, the sensing metric is illumination only, and the literature basis is preliminary.

# Introduction

Low-Earth-orbit (LEO) satellites with direct-radiating arrays are expected to serve handheld terminals
directly, and the same downlink signal is a candidate illuminator for sensing: a receiver on or near the
ground can use the echo of a known communication waveform. Whatever the receiver, the transmit side of such
an integrated sensing and communication (ISAC) payload has to answer one question first: how much power can
the array put on a sensing direction while it serves its users?

Published satellite ISAC precoder designs answer this for an idealised transmitter. Of fourteen satellite
ISAC precoder optimisations whose constraints were checked in full text for this study, twelve use one total
power budget and all fourteen assume ideal amplifiers [@yin2022; @you2022 and the works listed in the
literature summary of the repository]. A direct-radiating array is different in three ways:

1. every element has its own solid-state amplifier, so the power limit is per element;
2. an amplifier is efficient only near saturation, where it is non-linear;
3. how hard it may be driven is limited by the out-of-band emission it then creates.

For communication alone, each of the three has been modelled and designed for: per-antenna constraints are
standard in satellite precoding, distortion-aware precoders exist for terrestrial arrays [@aghdam2020] and
for LEO arrays [@you2022; @qureshi2026], and constant-envelope precoding, which lets an amplifier work close
to saturation, has been compared with linear precoding in consumed power for terrestrial massive MIMO
[@mollen2016]. For terrestrial ISAC, distortion-aware beamforming with a third-order amplifier model has
appeared recently [@zhang2026; @chukkapalli2025]. We did not find the ISAC case for a LEO downlink array with
a saturating amplifier per element and an emission limit. This statement is provisional: it rests on two
search interfaces and on works that were read partly or at abstract level (Section 8).

This paper studies that case by numerical experiment under one hardware model. It asks:

- **Q1.** With a saturating amplifier per element and Gaussian signalling, how far is a design that ignores
  the distortion, but uses the best back-off, from an upper bound, and how much of the distance does a design
  with the amplifier model in the optimisation recover?
- **Q2.** Does constant-envelope transmission near saturation give a larger rate–illumination region than
  backed-off linear precoding through the same amplifiers, at equal hardware and at equal DC power, after
  pulse shaping, and when the linear design is allowed crest-factor reduction?

The answers are less favourable to elaborate precoder designs than we expected, and we report them as
found.

**Contributions.**

1. A common model and metric for linear and constant-envelope ISAC transmission through per-element
   saturating amplifiers, with drive limits derived from an adjacent-channel leakage requirement, and an open,
   tested implementation.
2. An upper bound (Proposition 1) that holds for any transmission scheme with a given per-element output
   power, with a dual certificate that needs no semidefinite solver. Applied to the output power that the
   emission limit permits to a Gaussian signal, it bounds the gain of *any* amplifier-aware linear precoder.
3. Numerical findings for a 600 km S-band scenario anchored on 3GPP parameters (Section 5): the size of that
   gain, the comparison of constant-envelope and linear transmission at symbol rate and after pulse shaping,
   against a clipping-and-filtering baseline, and at equal DC power in two senses that give opposite signs.

# System model

## Array, users and sensing directions

The satellite carries a direct-radiating uniform planar array of $N = N_x N_y$ elements at half-wavelength
spacing. A direction is given by its direction cosines $u = (u_x, u_y)$ in the array frame; $a(u)$ is the
steering vector, whose entries have unit modulus. $K$ single-antenna users are in line of sight, and the delay
and Doppler shift of each user are assumed to be pre-compensated. With $y \in \mathbb{C}^N$ the vector of
amplifier outputs, user $k$ receives

$$ r_k = h_k^H y + n_k, \qquad h_k = \sqrt{g_k}\, a(u_k), \qquad n_k \sim \mathcal{CN}(0, 1). $$

Powers are in units of the saturation power $P_\mathrm{sat}$ of one amplifier and the receiver noise power is
one. $g_k$ is then the signal-to-noise ratio that user $k$ would see if one element alone radiated
$P_\mathrm{sat}$, and a coherent beam of all elements at saturation gives $N^2 g_k$, which we call the
full-beam signal-to-noise ratio. The array also illuminates $T$ known sensing directions $u_t$. Sensing
streams are not cancelled at the users.

## Amplifiers, drive limit and DC power

Every element has the same memoryless amplifier $y = x\,G(|x|^2)$. We use the Rapp model,
$|y| = r / (1 + r^{2s})^{1/(2s)}$ for an input amplitude $r$, with smoothness $s = 2$ in the main case, $s = 3$
as a variant, and the soft limiter ($s \to \infty$) as the ideally predistorted amplifier. The mean input power
of element $n$, $p_n = \mathrm{E}|x_n|^2$, is its *drive*.

*Emission limit.* An amplifier may not be driven arbitrarily hard, because the distortion it creates falls
partly outside the channel. We take the adjacent-channel leakage ratio (ACLR) as the limit: a pulse-shaped
signal (root-raised cosine, roll-off 0.25) at the amplifier output must keep a ratio of at least 24 dB between
the power in its channel and the power in either adjacent channel. The value is the one 3GPP specifies for
LEO satellite access nodes; its use for our carrier is an extrapolation (Section 7). The limit translates into
two numbers that depend on the statistics of the signal an element carries:

- a Gaussian signal, as produced by linear precoding of Gaussian streams, may have a mean drive of at most
  $p_\mathrm{g}$ ($-1.52$ dB relative to the saturation input power for $s = 2$), at which it radiates
  $P_\mathrm{g} = 0.45\,P_\mathrm{sat}$;
- a signal of constant envelope at the symbol instants may be driven harder, because its envelope after pulse
  shaping fluctuates much less; it radiates $P_\mathrm{c} = a_\mathrm{out}^2 = 0.78\,P_\mathrm{sat}$ (1.08 dB of
  output back-off for $s = 2$).

The ratio $P_\mathrm{c} / P_\mathrm{g} = 2.37$ dB will turn out to explain most of what follows. We also report
an idealised case without emission limit, in which a drive of up to 10 dB above saturation is allowed.

*DC power.* We use the class-B law as a model: the supply current of an amplifier follows its output envelope,
so that $P_{\mathrm{dc},n} \propto \sqrt{P_\mathrm{sat}}\;\mathrm{E}|y_n|$. The *DC load* of a design is the mean
over the elements of $\mathrm{E}|y_n| / \sqrt{P_\mathrm{sat}}$; it is one when every element is saturated.

## Linear precoding of Gaussian streams through the amplifiers

Let $x = W s$ with $W \in \mathbb{C}^{N \times (K + M)}$ and $s \sim \mathcal{CN}(0, I)$; the first $K$ columns
carry the users and the remaining $M$ are sensing streams. Let $R_x = W W^H$ and
$\rho_{mn} = [R_x]_{mn} / \sqrt{p_m p_n}$. For jointly Gaussian inputs and a memoryless amplifier the output
covariance has the series

$$ \mathrm{E}[y_m y_n^*] = \sum_{q \ge 0} \alpha_q(p_m)\, \alpha_q(p_n)^*\, \rho_{mn} |\rho_{mn}|^{2q}, \qquad
   \alpha_q(p) = \sqrt{\tfrac{p}{q+1}} \int_0^\infty t\, e^{-t}\, G(p t)\, L_q^{(1)}(t)\, dt, $$

with $L_q^{(1)}$ the generalised Laguerre polynomials. The term $q = 0$ is the Bussgang decomposition
$y = B x + d$ with a diagonal gain $B$ and distortion $d$ uncorrelated with $x$, so that
$R_y = B R_x B^H + C_d$. The same truncation ($q \le 16$) is used for design and evaluation, and the output
power that the truncation misses is added to the diagonal of $C_d$. The distortion is not spatially white:
its first term is radiated towards the directions $u_i + u_j - u_k$ formed from the stream directions, and for
a single beam it follows the beam.

## Communication metric

For every design the noise-free received signal of user $k$ is regressed on the user's own symbols,
$h_k^H y = c_k s_k + e_k$ with $\mathrm{E}[e_k s_k^*] = 0$, and

$$ \mathrm{SINDR}_k = \frac{|c_k|^2}{\mathrm{E}|e_k|^2 + 1}, \qquad R_k = \log_2 (1 + \mathrm{SINDR}_k). $$

$R_k$ is achievable with Gaussian symbols by a receiver that treats distortion as noise. For linear precoding,
$\mathrm{SINDR}_k = |h_k^H B w_k|^2 / (h_k^H R_y h_k - |h_k^H B w_k|^2 + 1)$. The figure of merit on the
communication side is the minimum rate over the users.

## Sensing metric

The sensing metric is the *illumination*

$$ G_s = \min_t\; a(u_t)^H R_y\, a(u_t), $$

reported relative to $N^2 P_\mathrm{sat}$, the value of one coherent beam with every element saturated. The
echo power at any sensing receiver and the power flux density at the target are proportional to it. No
detection or estimation performance is claimed: the study is about how much power the payload can put on a
direction while it serves its users. Designs optimise the illumination by the whole output, including the
distortion; the illumination by the linear part alone is reported next to it.

## Evaluation after pulse shaping

Designs are made at one sample per symbol. Every operating point is then evaluated a second time at waveform
level: the symbol block is upsampled by eight, shaped by the root-raised-cosine filter, passed through the
amplifiers and received through the matched filter. This gives the SINDR that is really achieved, the
illumination inside the channel, the leakage ratio of the total radiated signal and the DC load. Designs are
compared at the rate they achieve at this level.

# Designs and bounds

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
clip level and drive are searched at waveform level; a point is admissible if the matched-filter SINDR meets
the target and the measured leakage ratio meets the limit. The reported values of the chosen point are
measured on a block of symbols that was not used for the search.

**D3.** The amplifier statistics of Section 2.3 are differentiable in $W$. D3 maximises the illumination by
$R_y$ subject to the SINDR targets and the drive cap $p_n \le p_\mathrm{g}$ with an augmented-Lagrangian method,
started from the D2 point and from scaled bounds.

**D4.** For a block of $L$ symbol vectors, D4 chooses the phases of an $N \times L$ matrix of constant
amplitude $a_\mathrm{out}$ so that the users receive their symbols and the block illuminates the sensing
directions. It needs all symbols of a block in advance and one non-convex optimisation per block. It is
included as an upper reference for symbol-level transmission, not as a real-time scheme.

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
have under the same drive cap. The bounds ignore the shape of the amplifier characteristic and are not
claimed to be achievable.

# Verification

The code is tested at each level: the amplifier statistics against closed forms and Monte Carlo simulation up
to a drive 10 dB above saturation; the analytical evaluator against a time-domain simulation; the factorised
solver against a semidefinite program and against the dual certificate; Proposition 1 at every tested point;
the waveform chain on signals of known spectrum. The continuous back-off search of D2 was compared with a
dense grid on a small case and was nowhere below it. A mutation trial applies deliberate errors to the code
and checks that a test fails; 32 of 32 were caught on the final code, after tests had been added for the
five that survived a first run. Every experiment run repeats a set of consistency checks over all stored operating
points: the dual gap of every bound, the ordering of designs and bounds, and that the amplifier-aware design
is never below the baseline it is started from.

# Results

## Scenario and drive limits

The main case is an 8 × 8 array at 600 km and 2 GHz with 30 MHz of bandwidth, a cell at nadir, four handheld users 1.5 beamwidths apart and one sensing direction between them. Variants change the cell position, the terminal class, the amplifier model, the number of users and the array size. Powers are in units of the saturation power of one element and illumination is relative to one coherent beam with every element at saturation, $N^2 P_\mathrm{sat}$.

With the Rapp amplifier ($s = 2$) and a leakage ratio of at least 24 dB, a Gaussian signal may be driven up to −1.52 dB relative to the saturation input power and then radiates $P_\mathrm{g} = 0.45\,P_\mathrm{sat}$ per element. A constant envelope may be driven to an output back-off of 1.08 dB, $P_\mathrm{c} = 0.78\,P_\mathrm{sat}$. The two permitted output powers differ by 2.37 dB. This ratio is a property of the amplifier, the pulse and the limit, not of the precoder, and it turns out to decide most of what follows.

## Linear precoding: baseline, amplifier-aware design and their bound (Q1)

![Minimum user rate against illumination at symbol rate for three link budgets. Dashed and dotted lines are upper bounds; D1g bounds D2 and D3 only.](fig_fronts.png){width=100%}

Under the emission limit the amplifier-aware design D3 and the distortion-unaware baseline D2 coincide. In the main case D3 exceeds D2 by 0.00, 0.00 and 0.00 dB at the lowest, the middle and the highest rate that both reach. Over the eight emission-limited cases the difference is at most 0.01 dB at the low and middle rates and at most 0.31 dB at the highest; at none of the 108 operating points is D3 below D2.

The bound D1g shows that this is not a weakness of the D3 optimiser. D1g is the best that any transmission with per-element output power $P_\mathrm{g}$ can do, with ideal amplifiers. In the main case the baseline D2 is 0.00, 0.11 and 0.48 dB below it (low, middle, high rate); over all emission-limited cases 0.00–0.02 dB at the low end, 0.08–0.24 dB in the middle and 0.18–2.78 dB at the high end. No amplifier-aware linear precoder with Gaussian signalling and the same drive cap can gain more than that over the baseline, whatever the optimiser. The reason is visible in the drive limit: at a drive that keeps the leakage ratio at 24 dB the amplifier distorts a Gaussian signal so little that a design which ignores the distortion and picks its back-off and margin well loses almost nothing.

| Case | D3 − D2 low | middle | high | D1g − D2 low | middle | high |
|---|---|---|---|---|---|---|
| 8 × 8, 45° cell, Rapp s = 2, K = 4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.08 | 0.18 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | 0.00 | 0.00 | 0.00 | 0.00 | 0.11 | 0.48 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | 0.00 | +0.01 | +0.31 | 0.00 | 0.17 | 2.78 |
| 8 × 8, nadir cell, Rapp s = 3, K = 4 | 0.00 | 0.00 | 0.00 | 0.01 | 0.11 | 0.35 |
| 8 × 8, nadir cell, soft limiter, K = 4 | 0.00 | 0.00 | −0.01 | 0.01 | 0.12 | 0.38 |
| 8 × 8, nadir cell, Rapp s = 2, K = 2 | 0.00 | +0.01 | −0.03 | 0.00 | 0.17 | 1.24 |
| 8 × 8, nadir cell, Rapp s = 2, K = 7 | 0.00 | 0.00 | +0.03 | 0.01 | 0.11 | 0.38 |
| 16 × 16, nadir cell, Rapp s = 2, K = 4 | 0.00 | +0.01 | +0.02 | 0.02 | 0.24 | 0.99 |

: Illumination differences in dB at equal minimum rate (lowest, middle and highest rate both designs reach), emission-limited cases, symbol rate.

## Constant envelope against linear precoding (Q2)

The constant-envelope design D4 lies above D2 and D3 by the ratio of the permitted output powers and by more at high rates. In the main case D4 exceeds D3 by 2.37 dB at the lowest common rate, which equals the power ratio of 2.37 dB to within 0.00 dB, by 2.51 dB in the middle and by 3.79 dB at the highest common rate, where the linear front bends down first. D4 is 0.00, 0.50 and 2.63 dB below its own bound D1c. After pulse shaping, with the achieved rate and the in-band illumination measured on the waveform, the advantage is 2.03, 2.00 and 2.72 dB: shaping a constant-envelope symbol sequence gives it envelope variations, which costs some of the gain.

| Case | D4 − D3 low | middle | shaped, low | shaped, middle | D1c − D4 middle |
|---|---|---|---|---|---|
| 8 × 8, 45° cell, Rapp s = 2, K = 4 | +2.38 | +2.61 | +2.04 | +2.10 | 0.52 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | +2.37 | +2.51 | +2.03 | +2.00 | 0.50 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | +2.37 | +2.36 | +2.03 | +1.86 | 0.37 |
| 8 × 8, nadir cell, Rapp s = 3, K = 4 | +2.49 | +2.66 | +2.08 | +2.03 | 0.52 |
| 8 × 8, nadir cell, soft limiter, K = 4 | +2.97 | +3.25 | +2.12 | +2.06 | 0.50 |
| 8 × 8, nadir cell, Rapp s = 2, K = 2 | +2.37 | +2.77 | +2.02 | +2.17 | 0.31 |
| 8 × 8, nadir cell, Rapp s = 2, K = 7 | +2.38 | +2.55 | +2.04 | +1.98 | 0.75 |
| 16 × 16, nadir cell, Rapp s = 2, K = 4 | +2.37 | +2.49 | +1.94 | +1.97 | 0.43 |

: Constant envelope against the amplifier-aware linear design, in dB at equal minimum rate.

![The same designs after pulse shaping, with the clipping-and-filtering baseline D2c. A hollow marker is a point whose measured leakage ratio misses the limit by more than 0.3 dB.](fig_fronts_shaped.png){width=100%}

A fair linear competitor of D4 is not D2 but a linear design with crest-factor reduction. The clipping-and-filtering baseline D2c, searched and evaluated at waveform level, is +2.25, +1.88 and +2.39 dB relative to D3 in the main case (low, middle, high rate), and D4 is −0.22, +0.13 and +0.02 dB relative to D2c: the two fronts are within 0.22 dB of each other. Over the 4 emission-limited cases for which D2c was computed, D2c is +1.09 to +1.88 dB relative to D3 at the middle rate and D4 is +0.13 to +0.78 dB relative to D2c. With fixed terminals, where the front reaches high rates, D4 − D2c is −0.23, +0.78 and +2.48 dB: D2c follows D4 at low rates and falls back to the plain linear design at high rates.

The reason is in what the search chooses. At 8 of the 11 points of the main case it picks the hardest clip level of its grid, 6 dB below the root-mean-square amplitude, which after filtering leaves a signal with a peak-to-average ratio of about 2.1 dB: in effect the phase of the linear precoder's signal at a nearly constant envelope, obtained without any optimisation. Low SINDR targets tolerate the clipping distortion; with fixed terminals the search clips this hard at 3 of 10 points and not at all at 2. Hard clipping followed by filtering thus gives a linear precoder most of what the block-optimised constant-envelope design obtains, wherever the SINDR target leaves room for the clipping noise.

Three cautions. The hardest clip level is the edge of the search grid, so D2c is a lower estimate of what clipping can do; a check at five targets of the main case with clip levels down to 12 dB below the root-mean-square amplitude raised its illumination by 0.10–0.24 dB (not included in the figures). D2c is a grid search over three parameters, admitted on one block of symbols and reported from another; on the reporting block 5 of 31 D2c points miss the leakage limit by more than 0.3 dB (worst value 23.5 dB), all at the low-rate end, so the low-rate differences above are slightly optimistic for D2c. And the comparison is at achieved rate, not at target: a D2c point that misses its SINDR target on the reporting block is plotted at the rate it achieved.

## Sweep of the emission limit

![Illumination at fixed SINDR targets against the leakage-ratio limit that sets the drive limits (main case).](fig_limits.png){width=80%}

| Design | no limit | 18 dB | 21 dB | 24 dB | 27 dB | 30 dB | 35 dB |
|---|---|---|---|---|---|---|---|
| D1c | −0.78 | −0.82 | −1.28 | −2.09 | −3.15 | −4.36 | −6.72 |
| D2 | −2.61 | −3.06 | −4.20 | −5.81 | −7.86 | – | – |
| D3 | −2.57 | −3.04 | −4.19 | −5.80 | −7.86 | −10.87 | – |
| D4 | −1.45 | −1.49 | −2.00 | −2.91 | −4.12 | −5.57 | −9.02 |

: Illumination in dB at an SINDR target of 3 dB against the leakage-ratio limit, main case, symbol rate. A dash: the target is not met.

The advantage of the constant envelope over the linear designs at this target is 1.13 dB without an emission limit and 2.89 dB at 24 dB; it grows as the limit tightens, because the Gaussian drive must back off faster than the constant-envelope drive. The amplifier-aware design gains over the baseline only when the limit is absent or loose: without a limit, D3 exceeds D2 by 0.00, 0.03 and 0.15 dB in the main case and by 0.00, 0.40 and 0.33 dB with fixed terminals (low, middle, high rate). There the bound leaves room, D1g − D2 = 0.81 and 1.43 dB at the middle rate and 3.11 and 5.68 dB at the highest, and D3 closes little of it. Whether this is because the bound is loose when the amplifiers are driven hard (it ignores the distortion) or because D3 stops at a poor stationary point, these experiments cannot tell.

## Equal DC power

At equal hardware the constant-envelope design consumes more DC power, because it radiates more. Two definitions of “equal DC power” give opposite signs.

| Case | Definition | D4 − D3 low | middle | high | D3 − D2 middle |
|---|---|---|---|---|---|
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | fixed amplifiers, DC load ≤ 0.6 | −0.66 | −1.21 | −2.30 | +0.05 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | fixed amplifiers, DC load ≤ 0.45 | −0.89 | −1.78 | −4.04 | +0.13 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | per unit DC power (resized amplifiers) | +0.79 | +0.77 | +1.50 | – |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | fixed amplifiers, DC load ≤ 0.6 | −0.65 | −1.01 | −2.73 | +0.02 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | fixed amplifiers, DC load ≤ 0.45 | −0.88 | −1.35 | −3.25 | +0.02 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | per unit DC power (resized amplifiers) | +0.79 | +0.62 | +1.25 | – |

: Illumination differences in dB at equal minimum rate and equal DC power (class-B law).

*Fixed amplifiers.* If the amplifiers are given and the mean DC power is capped at a fraction of their saturated consumption (here 0.6), the constant-envelope design must back its envelope off and loses its advantage: D4 is −0.66, −1.21 and −2.30 dB relative to D3 in the main case. Under the class-B law a Gaussian signal of the same DC power has a larger mean output power than a constant envelope has, because DC power follows the mean envelope and radiated power the mean square.

*Resized amplifiers.* If the saturation power may be chosen so that both designs draw the same DC power, the comparison is, to first order, the illumination per unit DC power. On that measure D4 is ahead by 0.79, 0.77 and 1.50 dB in the main case after pulse shaping. This is exact only where the user links are not limited by receiver noise.

Which definition applies is a payload question (given amplifiers and a power budget, or amplifiers sized for the waveform), and the sign of the answer depends on it.

## Variants and checks

The two tables above include the variants. A sharper amplifier (Rapp $s = 3$, soft limiter) raises both permitted output powers and leaves the picture unchanged; with two or seven users, on a 16 × 16 array, in a cell at 45° and with fixed terminals the ordering and the size of the differences at low and middle rates are the same. At the top of the rate range of a linear design the differences become large because that front ends; these values describe where a front stops, not a typical gain.

Every stored operating point passes the consistency checks: the largest dual gap of a bound is 6.3e-04 dB; none of 230 D2 or D3 points lies above D1g and none of 358 amplifier-limited points above D1c; the solver's D3 points are all accepted by the common evaluator. Time sharing between two operating points of the same design would gain at most 0.15 dB over any front. The analytical SINDR of the linear designs agrees with a time-domain simulation to within 0.01 dB at the two operating points examined. With ideal amplifiers the per-element limit costs at most 2.17 dB against a total power budget over 172 geometries (D0 against D1).

# Discussion

*The emission limit, not the precoder, is the binding constraint.* We expected the amplifier model inside the optimisation to pay off, as it does in studies that fix a back-off or drive the amplifiers into saturation. Once the baseline is allowed to choose its back-off and margin and the drive is capped by a leakage requirement, nothing is left to gain, and the bound D1g makes this a statement about the problem and not about our optimiser. The finding depends on the cap: a memoryless Rapp amplifier at a drive of −1.5 dB is nearly linear for a Gaussian signal. A requirement that allowed a harder drive, or an amplifier with memory or phase distortion, would change it, and without any limit we do see a gain, though a small one.

*What a constant envelope buys is permitted output power.* The advantage of D4 at low rates equals the ratio of the two permitted output powers and is not a beamforming effect. It is paid for with a non-convex optimisation per block, knowledge of all symbols of the block, incompatibility with CP-OFDM, a higher DC consumption on the same hardware, and a loss after pulse shaping. A linear precoder with hard clipping and filtering reaches the same front in the main case at a fraction of the cost, and loses to it only where the SINDR target is too high for the clipping noise. The practical question behind Q2 is therefore one of waveform and crest factor (how large an output power a given signal family may use under the emission requirement) more than one of precoder design, and it applies to the block-level optimisation of D4 as much as to the amplifier awareness of D3.

*Relation to earlier work.* @mollen2016 found the consumed power of constant-envelope and linear precoding about equal in terrestrial massive MIMO with a much stricter emission limit. Our two equal-DC comparisons bracket that conclusion: a loss with fixed amplifiers and a gain of 0.8 to 0.8 dB at low and middle rates per unit DC power. We did not reproduce their setting, so this is agreement in kind only.

*What would make the question interesting again.* The permitted output powers are measurable quantities. A single amplifier, a signal generator and a spectrum measurement suffice to check the ratio for Gaussian, clipped and constant-envelope signals under a leakage requirement; two software-defined radios and one amplifier are enough. A sensing metric with a receiver model, a waveform-level constant-envelope design and amplifiers with memory are the modelling steps that could change the conclusions.

# Limitations

The findings hold inside the following model, and each item could change them.

- *Design level.* D2, D3 and D4 are designed at one sample per symbol. The emission limit enters as a
  per-element drive cap derived from a single-element signal; on the array signal it is measured, not
  constrained. Only D2c is searched at waveform level. A constant-envelope design made at waveform level
  could do better than D4 as evaluated here.
- *Emission limit.* The 24 dB requirement is specified for channel bandwidths of 3 to 20 MHz; the scenario
  uses 30 MHz. Our leakage measurement approximates the 3GPP definition, and the out-of-band emission mask
  of the same specification is not modelled. Section 5.4 sweeps the limit.
- *Amplifier.* Memoryless and identical Rapp amplifiers without phase distortion; the smoothness values are
  not taken from a satellite amplifier. No predistortion model beyond the soft limiter. The class-B law for
  DC power is a textbook model without quiescent current or thermal limits.
- *Sensing.* Illumination of a known direction only. No receiver, clutter, range or Doppler processing, and
  no detection or estimation performance.
- *Signals.* Gaussian codebooks and a receiver that treats distortion as noise. Single-carrier pulse
  shaping, whereas the 3GPP downlink uses CP-OFDM, with which a constant envelope is not compatible. The
  constant-envelope design needs all symbols of a block in advance and one non-convex optimisation per block.
- *Optimisation.* D3 and D4 are stationary points of non-convex problems. For D3 the bound D1g limits what a
  better optimiser could gain; for D4 only D1c does. D2c is a grid search over three parameters.
- *Scenario.* Perfect channel knowledge, line of sight, one satellite, four users (two and seven in one
  variant each), one sensing direction. The mapping from 3GPP beam parameters to an array and the saturation
  power per element are assumptions.
- *Literature.* The related-work statements rest on two search interfaces; most works were read partly or at
  abstract level by automated readers, and the nearest works have not yet been read in full by the authors.

# Related work

*Per-element power.* Per-antenna ISAC beamforming with a tight semidefinite relaxation is due to
@liu2020joint; the max-min beampattern-gain objective that we call illumination is used by @hua2023. For LEO
ISAC, @yin2022 impose equal per-feed power. The loss of a per-element limit against a total budget for a
planar line-of-sight array is a baseline of this paper, not a contribution.

*Amplifier non-linearity.* The Bussgang decomposition for arrays and the spatial structure of the distortion
are established [@demir2021; @mollen2018]: in line of sight the distortion of steered beams is itself
beamformed, towards a small set of directions. Distortion-aware precoding for communication uses polynomial
models and gradient methods [@aghdam2020]; for LEO satellites @you2022 use a third-order polynomial and
@qureshi2026 a modified Rapp model per antenna with a covariance series close to ours. In terrestrial ISAC,
@zhang2026 design distortion-aware beamformers with a third-order polynomial and compare with a
distortion-unaware version; @chukkapalli2025 maximise target illumination under SINDR constraints. None of
these, as far as they were read, combines a saturating model, a per-element drive limit derived from an
emission requirement, and a certified bound on what amplifier awareness can gain.

*Constant envelope.* Constant-envelope multi-user precoding was introduced by @mohammed2013. The study closest
to our second question is @mollen2016: with a Rapp amplifier, a class-B consumption law and an emission limit
of $-45$ dB they find the consumed power of constant-envelope and linear precoding about equal in terrestrial
massive MIMO. Our limit (24 dB), geometry (line of sight, few users) and sensing objective differ; our
finding at equal DC power is consistent with theirs in kind. Symbol-level and constant-envelope precoding
have been proposed for satellite forward links [@spano2018; @tsinos2020] and constant-modulus waveforms for
ISAC [@liu2021cm; @wu2025]; in the parts read, the comparison with linear precoding uses ideal amplifiers on
the linear side.

*Distortion as illumination.* @dong2026wcl point out for a single antenna that amplifier distortion known to
the sensing receiver is signal, not noise. Our illumination metric counts the whole output for that reason
and reports the linear part separately.

# Conclusion

For a LEO direct-radiating array with a saturating amplifier per element and a 24 dB leakage requirement, a distortion-unaware linear ISAC precoder with a well-chosen back-off is within 0.00–0.48 dB of a certified bound for its signal family in the main case, and an amplifier-aware precoder does not improve on it. Constant-envelope transmission illuminates the sensing direction about 2.0 dB more after pulse shaping because the emission requirement permits it a larger output power; hard clipping and filtering gives a linear design the same advantage at low and middle rates, and at equal DC power the sign depends on whether the amplifiers are fixed. The result is weaker than the one we set out to find and better founded: under an emission-limited drive, effort is better spent on the waveform and the amplifier operating point than on amplifier-aware precoder optimisation. The study is numerical, uses one memoryless amplifier model and an illumination metric, and has not been checked by an independent reviewer or against hardware.

# References {-}
