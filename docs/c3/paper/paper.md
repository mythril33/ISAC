---
title: "Payload-aware ISAC transmit design for LEO satellites: what a saturating amplifier per element and an emission limit leave to the precoder"
author: "Draft for internal review; authors to be added"
lang: en-GB
---

::: {.notice}
**Status of this draft.** Text, code and experiments have not yet been checked by the candidate and the
supervisor. Statements about the literature rest on a preliminary search and on works read partly or at
abstract level; no claim of novelty is made. The results
quoted in the abstract and in the Results, Discussion and Conclusion sections are inserted by
`scripts/c3_paper.py` from the result files of the repository, and the drive limits in the model section are
computed by the same script. The parameters of the scenario (array size, orbit, carrier, bandwidth) and the
other numbers in those sections are typed by hand.
:::

**Abstract.** We simulate low-Earth-orbit integrated sensing and communication with saturating, memoryless amplifiers under emission and error-vector rules, comparing sensing-direction power at equal target signal-to-interference-noise-and-distortion ratio (SINDR). The simplest baseline (D2), linear precoding with best back-off, knows the amplifier curve but not where distortion goes. In Ku band, with given amplifiers and no limit on the DC power, an amplifier-aware design gains 1.50, 1.32 and 1.14 dB over the best baseline at SINDR targets of 2.4, 4.4 and 5.9 dB (five-layout medians) and draws 23 to 46 % more DC power. At D2's DC load under a 0.60 cap (saturation: 1), 0.02, 0.00 and 0.00 dB remain (largest layout 0.11 dB). In short, at these Ku-band targets: given amplifiers and no DC limit: gain; at equal DC load with the main curve: none. At the lowest common rate (one layout) the cap leaves 0.43 dB, but D2 draws only 0.58; at that load 0.2 dB. With two softer curves this median gain without a DC limit is at least 1.61 dB; at equal DC load it is 0.04 to 0.22 dB with one and 0.06 to 0.71 dB with the other (single layouts −0.01 to 0.94 dB), which is assumed above its measured range; above 0.24 dB only where D2 exceeds its target by over 1 dB. In the main S-band case the gain over D2 is 0.64 and 0.20 dB at −2.8 and 1.7 dB (D2 2.2 and 0.2 dB above target); 0.20 and 0.04 dB under the DC cap. There, constant-envelope transmission gives 0.9 dB more than the amplifier-aware design at the middle rate and 2.3 dB less under the DC cap (resized amplifiers: −0.47 and −0.19 dB). Clipping and filtering stays within 1.53 dB of the constant-envelope design here.

# Introduction

Low-Earth-orbit (LEO) satellites with direct-radiating arrays are expected to serve handheld terminals
directly, and the same downlink signal is a candidate illuminator for sensing: a receiver on or near the
ground can use the echo of a known communication waveform. Whatever the receiver, the transmit side of such
an integrated sensing and communication (ISAC) payload has to answer one question first: how much power can
the array put on a sensing direction while it serves its users?

Published satellite ISAC precoder designs answer this for an idealised transmitter. Of fourteen satellite
ISAC precoder optimisations whose constraints were checked in full text for this study, twelve use one total
power budget (for example @you2022beam; the two others, among them @yin2022, set an equal power per feed or
antenna) and all fourteen assume ideal amplifiers [@you2022beam; @yin2022 and the works listed in the
literature summary of the repository]. A direct-radiating array is different in three ways:

1. every element has its own solid-state amplifier, so the power limit is per element;
2. an amplifier is efficient only near saturation, where it is non-linear;
3. how hard it may be driven is limited by the out-of-band emission it then creates, and the distortion that
   stays inside the channel is limited by a rule on the signal quality at the users.

For communication alone, the power limit per element, the non-linear amplifier and transmission close to
saturation have each been modelled and designed for: per-antenna constraints are standard in satellite
precoding, distortion-aware precoders exist for terrestrial arrays [@aghdam2020] and for LEO arrays [@you2022;
@qureshi2026], and constant-envelope precoding, which lets an amplifier work close to saturation, has been
compared with linear precoding in consumed power for terrestrial massive MIMO [@mollen2016]. For terrestrial
ISAC, distortion-aware beamforming with a third-order amplifier model [@zhang2026] and distortion-aware
precoding under residual hardware impairments (@chukkapalli2025, read as an abstract only) have appeared
recently. We did not find the ISAC case for a LEO downlink array with a saturating amplifier per
element and an emission limit. This statement is provisional: it rests on two search interfaces and on works
of which some were read only as abstracts (Sections 7 and 8).

This paper studies that case by numerical experiment under one hardware model. It asks:

- **Q1.** With a saturating amplifier per element and Gaussian signalling, how far is a design that ignores
  the distortion, but uses the best back-off, from an upper bound, and how much of the distance does a design
  with the amplifier model in the optimisation recover?
- **Q2.** Does constant-envelope transmission near saturation give a larger rate–illumination region than
  backed-off linear precoding under the same emission rules, at equal hardware and at equal DC power, after
  pulse shaping, and when the linear design is allowed crest-factor reduction?

In S band the answers are less favourable to elaborate precoder designs than we expected. In Ku band the design
with the amplifier model gains more over the baseline at low and middle rates than in the main S-band case, but it
draws more DC power for it, and most of the gain is gone when the DC load is held to at most 0.60. At equal DC load,
the one that the baseline draws under this cap, nothing is left with the main amplifier curve at SINDR targets of 2.4,
4.4 and 5.9 dB (medians over five arrangements of the users: 0.02, 0.00 and 0.00 dB); at the lowest common rate 0.2 dB
is left, for one arrangement. We report both as found.

**Contributions.** The list says what the paper contains. No item is claimed to be new on its own: the
ingredients are largely known, the bound is a small step from known results, and every statement about what is
missing in the literature is provisional.

1. A common model and metric for linear and constant-envelope ISAC transmission through per-element saturating
   amplifiers, with drive caps derived from the adjacent-channel leakage ratio and the out-of-band emission
   mask, a rule on the error-vector magnitude at every user, designs that are held to the user SINDR and to
   this rule as measured on their pulse-shaped signals, and an open, tested implementation.
2. An upper bound (Proposition 1) that holds for any transmission scheme with a given per-element output power,
   with a dual certificate that needs no semidefinite solver. Applied to the output power that the drive cap
   permits to a Gaussian signal, it bounds the gain of *any* amplifier-aware linear precoder at the rates that
   the baseline reaches.
3. Numerical findings for a satellite at 600 km in two cases anchored on 3GPP parameters (Sections 2.7 and 5),
   each with the emission rules of its band: S band (20 MHz, leakage ratio of 24 dB) and Ku band (100 MHz,
   16 dB). For both: the size of that gain and its DC cost, and the comparison of constant-envelope and linear
   transmission after pulse shaping and against a clipping-and-filtering baseline. For S band also the comparison
   at equal DC power, with given amplifiers and with amplifiers resized for the waveform, a sweep of the leakage
   limit, and the main case at other saturation powers. For Ku band also stronger baselines and four further
   arrangements of the users. For both, designs on softer amplifier curves (S band with one arrangement only). The
   two bands are reported apart from each other.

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

## Amplifiers, emission rules and DC power

Every element has the same memoryless amplifier $y = x\,G(|x|^2)$. We use the Rapp model [@rapp1991],
$|y| = r / (1 + r^{2s})^{1/(2s)}$ for an input amplitude $r$, with smoothness $s = 2$ in the main case, $s = 3$
as a variant, and the soft limiter ($s \to \infty$) as the ideally predistorted amplifier. As a sensitivity check
D2 and D3 are also designed on two softer curves: the Rapp law with $s = 1$, and a polynomial with phase distortion
fitted to a measured GaN amplifier at 8 GHz (@thys2026, a preprint), which is continued above its measured range by
an assumed law (Section 5.10). The mean input power
of element $n$, $p_n = \mathrm{E}|x_n|^2$, is its *drive*.

*Emission rules.* An amplifier may not be driven arbitrarily hard, because the distortion it creates falls
partly outside the channel. Three rules apply in both cases of the study (Section 2.7), all with values from
the 3GPP specification for satellite access nodes, TS 38.108 [@ts38108], for the LEO class. They are checked on
pulse-shaped signals (root-raised cosine, roll-off 0.25). The occupied band, 1.25 symbol rates wide, fills the
channel up to the guard bands of the 3GPP channel.

- *Adjacent-channel leakage ratio (ACLR).* The power in the occupied band must exceed the power in either
  adjacent channel by at least 24 dB in the S-band case and 16 dB in the Ku-band case. The adjacent
  channels are measured with filters as wide as the occupied band, centred one channel bandwidth away. Below,
  "leakage ratio" means this quantity.
- *Out-of-band emission mask.* The power density outside the channel must stay below a mask that falls with the
  offset from the channel edge: 3 dB below the mean density inside the channel at the edge, and lower by
  $40 \log_{10}(2F/B + 1)$ dB more at an offset $F$, for a channel of bandwidth $B$ and up to $F = 2B$. The
  mean density is that of the actual mean output power, where the standard takes the rated power, and the
  emission is averaged over windows of 2 % of the channel, where the standard measures in 4 kHz. The
  spurious-emission limit, which the standard uses as a floor of the mask, is left out.
- *Error-vector magnitude (EVM).* At every served user, what the transmitter adds that is no linear function
  of its symbol streams, taken after the matched filter and without receiver noise, must be at most
  17.5 % of the user's own signal. For a constant-envelope design, which has no streams, the reference is
  the user's own symbols, so interference between the users counts as well.

The first two rules cap the drive of an element. The caps are found once per case on long test signals of one
element, and they depend on the statistics of the signal. In the S-band case:

- a Gaussian signal, as produced by linear precoding of Gaussian streams, may have a mean drive of at most
  $p_\mathrm{g}$ (−0.91 dB relative to the saturation input power for $s = 2$), at which it radiates
  $P_\mathrm{g} = 0.49\,P_\mathrm{sat}$;
- a signal of constant envelope at the symbol instants may be driven harder, because its envelope after pulse
  shaping fluctuates much less; the design value of its output power, which takes the envelope as constant at
  all times, is $P_\mathrm{c} = a_\mathrm{out}^2 = 0.81\,P_\mathrm{sat}$ (0.89 dB of output back-off
  for $s = 2$). The mean output power of the pulse-shaped signal is lower (Section 5.1).

The ratio of the two design values is $P_\mathrm{c} / P_\mathrm{g} = 2.23$ dB; the ratio of the mean
output powers of the pulse-shaped signals is given in Section 5.1. In the Ku-band case the same two rules allow
both signals a drive of more than 9 dB above saturation for $s = 2$ (more than 8 dB for $s = 3$), and the two
permitted output powers are much closer to each other (Section 5.6). The third rule concerns the signal that a user receives. It does not cap the drive of
an element but restricts the designs (Section 3). We also report an idealised case without any emission rule,
in which a drive of up to 10 dB above saturation is allowed.

*DC power.* We use the class-B law as a model: the supply current of an amplifier follows its output envelope,
so that $P_{\mathrm{dc},n} \propto \sqrt{P_\mathrm{sat}}\;\mathrm{E}|y_n|$. The *DC load* of a design is the mean
over the elements of $\mathrm{E}|y_n| / \sqrt{P_\mathrm{sat}}$; it is one when every element is saturated. It counts
the final stages only, not the stages that drive them (Section 7).

"Equal DC power" has two meanings, and neither is taken as the main one. With *given amplifiers*, the DC load
of all designs is held below the same cap (0.6 or 0.45), and D2, D2c, D3 and D4 are designed under this cap.
Such a cap describes a limit of the supply and is not equal consumption: where another rule stops a design first, it
draws less than the cap. With *resized amplifiers*, the saturation power is chosen for each design so that both draw
the same power. No designs were made for this second meaning; the difference is estimated from the designs without a
cap in two ways, by the illumination per unit DC power and by an estimate that also scales the SINDR of the users as
in a link limited by noise (Section 5.5).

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

$R_k$ is achievable with Gaussian symbols by a receiver that treats distortion as noise. The designs compared
in this paper use Gaussian user symbols; what a check with QPSK symbols gave is stated in Section 7. For linear precoding,
$\mathrm{SINDR}_k = |h_k^H B w_k|^2 / (h_k^H R_y h_k - |h_k^H B w_k|^2 + 1)$. The figure of merit on the
communication side is the minimum rate over the users.

## Sensing metric

The sensing metric is the *illumination*

$$ G_s = \min_t\; a(u_t)^H R_y\, a(u_t), $$

reported relative to $N^2 P_\mathrm{sat}$, the value of one coherent beam with every element saturated. The
echo power at any sensing receiver and the power flux density at the target are proportional to it. No
detection or estimation performance is claimed: the paper is about how much power the payload can put on a
direction while it serves its users. Designs optimise the illumination by the whole output, including the
distortion; for D2 and D3 the illumination by the linear part alone is listed in the results file.

A model of a receiver exists apart from this paper. It describes a cooperative receiver on the ground near the
target that cancels the direct path and correlates with a reference; the reference may be perfect or explain
only part of the waveform (`docs/c3/DETECTION_MODEL.md` in the repository). Its report compares the designs made
for one and the same SINDR target and does not rank a design whose measured SINDR lies off that target: it
compares at equal user SINDR. A front (Section 3) shows the most illumination with at least a given SINDR; at
low targets the two can show different designs. No detection result enters the comparison of the designs; the
order of D3 and D4 for one receiver is quoted in Section 7 (item “Symbol alphabet”).

## Evaluation after pulse shaping

Designs are made at one sample per symbol; D2, D3 and D4 are calibrated so that their pulse-shaped signals meet
the SINDR target and the error-vector magnitude rule (Section 3). Every operating point is evaluated a second
time at waveform level: the symbol block is upsampled by eight, shaped by the root-raised-cosine filter, passed
through the amplifiers and received through the matched filter. This gives the SINDR that is really achieved,
the illumination behind the matched filter ("in-band"), the leakage ratio and the margin to the emission mask
of the total radiated signal, the error-vector magnitude at every user and the DC load. Results are given at
both levels: at symbol rate, where the bounds apply, and after pulse shaping, where designs are compared at the
rate measured at this level.

## The two cases

| | S band (main case) | Ku band (second case) |
|---|---|---|
| Orbit, elevation at the cell centre | 600 km, 85° | 600 km, 85° |
| Carrier, channel bandwidth | 2 GHz, 20 MHz | 11 GHz, 100 MHz |
| Occupied band, symbol rate | 19.08 MHz, 15.26 MHz | 98.28 MHz, 78.62 MHz |
| Array | 8 × 8, half-wavelength spacing | the same |
| EIRP density at the reference back-off of 5 dB | 28 dBW/MHz | 7 dBW/MHz |
| Saturation power per element | 3.10 W | 0.123 W |
| User terminal | handheld, 0 dBi, noise figure 7 dB | 60 cm dish, 34.3 dBi, noise figure 2.5 dB |
| Users, sensing directions | 4, 1 | 4, 1 |
| Full-beam signal-to-noise ratio per symbol, mean over the users | 16.5 dB | 20.7 dB |
| Leakage ratio, at least | 24 dB | 16 dB |
| Emission mask | LEO class (3 dB) | the same |
| Error-vector magnitude, at most | 17.5 % | the same |

: The two cases with the Rapp amplifier, $s = 2$.

Orbit, carrier, EIRP density and terminal follow 3GPP TR 38.821 [@tr38821] (S band) and TR 38.863 [@tr38863] (Ku
band); bandwidths and rules follow TS 38.108 in version V19.3.0. Its tables with the limits for the leakage ratio, the
emission mask and the error-vector magnitude give the same values in the later version cited here [@ts38108]; the
clause that applies the mask over the air, as in Ku band, was read in V19.3.0 only. The array, the elevation of the
cell centre, the number and the placing of the users, the sensing direction, the reference back-off, from which the
saturation power follows, and the antenna temperature of the dish (150 K) are assumptions of this study. In Ku band
the array stands in for a satellite antenna with a much higher gain. Each element is assumed to have the power
gain $\pi \cos\theta$, with $\theta$ the angle from the array normal; $\pi$ is the gain of an aperture of half a
wavelength squared. This gain enters the link gains $g_k$ and, through the EIRP, the saturation power per element. No
margins for shadowing or scintillation are applied in either case; one S-band variant applies them (Section 5.1). The
noise of a user is taken over the symbol rate. Variants of both cases and other saturation powers of the main case are
reported in Section 5.

# Designs and bounds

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
D2 and D3 the measurement uses a long block of 16384 symbols. For D4 it uses all the blocks that were
designed, taken together, because they are the transmitted signal.

Two settings of the design are adjusted from these measurements: the SINDR it aims at, and a limit on the
error-vector magnitude that the symbol-rate model predicts. A point starts with the target as aim and without a
limit. D2 respects the limit by accepting only back-offs and margins that keep it, D3 and D4 have it as a
constraint. The settings are changed until both requirements hold and the design keeps no more than a small
margin to them, the window of the calibration: 0.1 dB above the SINDR target, and 3 %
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
its cap allows, 0.9 and then 0.8 times that amplitude are tried in turn, up to the first with an admissible design.
The sequence ends without one at any amplitude, the full one or a lower one, at which the designs neither met
their own model nor came near the measured target, because less power is not expected to help there; 0.8 is thus
not tried if the designs at 0.9 end this way. The range between the first amplitude with an admissible design and
the one tried before it is then halved twice, with fewer designs per step. Of the admissible designs of all
amplitudes tried the one that illuminates most is reported, together with its factor; a larger amplitude does not
always illuminate more, because the limit that the rule asks for changes with it. The largest amplitude with an
admissible design is found to within 0.025 of the amplitude at the cap, or 0.22 to 0.27 dB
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
from another, shorter block of 2048 symbols, on which SINDR and error-vector magnitude scatter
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

# Verification

The code is tested at each level: the amplifier statistics against closed forms and Monte Carlo simulation up
to a drive 10 dB above saturation; the analytical evaluator against a time-domain simulation; the factorised
solver against a semidefinite program and against the dual certificate; Proposition 1 at every tested point;
the waveform chain, the leakage ratio and the mask on signals of known spectrum; the reading of the fronts on
made-up fronts. The continuous back-off search of D2 was compared with a dense grid on a small case and was
nowhere below it. Every experiment run repeats a set of consistency checks over all stored operating points:
the dual gap of every bound, the ordering of designs and bounds, that every calibrated design meets its target
and the rule on the calibration measurement, and that the amplifier-aware design is never below the baseline,
which is one of its candidates.

# Results

## Scenario and drive limits

The main case is an 8 × 8 array at 600 km and 2 GHz with 20 MHz of bandwidth, a cell at nadir, four handheld users 1.5 beamwidths apart and one sensing direction between them. Variants change the amplifier model, the number of users, the array size, the cell position and the terminal class. The variant with the cell at 50° elevation also has 5.27 dB of link margins (3 dB for shadowing and 2.2 dB for scintillation as in TR 38.821, whose link budget is for 30° elevation, and 0.07 dB for the atmosphere); its full-beam signal-to-noise ratio is 8.2 dB, against 16.5 dB in the main case. The 16 × 16 array has the Set-1 EIRP density of TR 38.821, 34 dBW/MHz in place of 28 dBW/MHz. At the same reference back-off of 5 dB this gives 0.77 W of saturation power per element in place of 3.10 W; the full-beam signal-to-noise ratio is 22.9 dB, and the users are closer together, because their spacing is 1.5 beamwidths of a narrower beam. The fixed terminals have an antenna gain of 10 dBi in place of 0 dBi and a noise figure of 7 dB like the handheld ones. They are an assumption of this study and no 3GPP terminal, and give a case with a high signal-to-noise ratio: the full-beam signal-to-noise ratio is 26.5 dB. “The emission-limited cases” below are the 8 S-band cases computed with a leakage-ratio limit of 24 dB and the reference saturation power, the main case included; the Ku-band cases and those with another saturation power are named where they are counted. Powers are in units of the saturation power of one element and illumination is relative to one coherent beam with every element at saturation, $N^2 P_\mathrm{sat}$.

The emission rules of the main case are an adjacent-channel leakage ratio of at least 24 dB, the out-of-band emission mask and an error-vector magnitude of at most 17.5 % at every user. The first two cap the drive of an element; the last one acts on the designs, because it is about the signal that a user receives. Its value is the one for QPSK, while the user symbols of the designs are Gaussian (Section “Variants and checks”). With the Rapp amplifier ($s = 2$) and these drive caps, a Gaussian signal may be driven up to −0.91 dB relative to the saturation input power; the design value of its output power is $P_\mathrm{g} = 0.49\,P_\mathrm{sat}$ per element. For the constant envelope the design value is an output back-off of 0.89 dB, $P_\mathrm{c} = 0.81\,P_\mathrm{sat}$. The ratio of the two design values is 2.23 dB. It takes the envelope as constant at all times, as the symbol-rate model does. The pulse-shaped signals whose leakage was measured radiate −3.14 dB (Gaussian) and −1.30 dB (constant envelope at the symbol instants) relative to saturation: their ratio is 1.84 dB, and this is the permitted output power ratio that a power meter would show. Both ratios belong to the same signals at the same drives. They are properties of the amplifier, the pulse and the limit, not of the precoder.

Two fronts are compared at equal rate over their common range. Every difference has its own common range, that of its two designs at its level (symbol rate or after pulse shaping). It starts at the lowest common rate, the larger of the first rates of the two fronts. It ends at the last stored point of the longer front that does not lie beyond the last stored point of the shorter one; at the highest target for which both designs have a point, the smaller of their two rates counts as such a point too, and the larger of these rates is taken. “Low”, “middle” and “end” are the values at the start, at the mean of start and end, and at the end of this range. The end, and with it the middle, depends on the pair: middle and end values of different pairs of designs are in general at different rates and need not add up. The end follows from the sampled targets, not from what the designs can reach at best, so end values of different cases are not comparable. In the main case these three rates are, in bit/s/Hz, 0.05, 1.26 and 2.46 for D3 − D2 at symbol rate; 0.05, 1.26 and 2.47 for D4 − D3 at symbol rate; 0.05, 1.26 and 2.48 for D4 − D3 after pulse shaping; 0.05, 1.27 and 2.49 for D4 − D2c after pulse shaping. In the Ku-band case with Rapp $s = 2$ these three rates are, in bit/s/Hz, 0.15, 1.75 and 3.34 for D3 − D2 at symbol rate; 0.15, 1.76 and 3.38 for D4 − D3 at symbol rate; 0.15, 1.85 and 3.54 for D4 − D3 after pulse shaping; 0.15, 1.83 and 3.50 for D4 − D2c after pulse shaping. From the end of the range to the last point of the shorter front the longer front is known only by a chord between two points, so this last piece is not part of the range; statements such as “over the common range” and “at any common rate” refer to the range so defined. If the longer front is read on that chord, the two fronts are further apart at the last point of the shorter one than anywhere inside the range for D4 − D3, 8 × 8, nadir cell, Rapp s = 2, K = 2: at most 7.29 dB; D4 − D3 after pulse shaping, 8 × 8, nadir cell, Rapp s = 2, K = 2: at most 3.82 dB. "At least" and "at most" hold if the longer front bends down between its two points.

A design made for a SINDR target serves every lower target too, and where a rule on the signal quality binds it can illuminate more than the design made for the lower target. The fronts of D2, D2c, D3 and D4 therefore take, at each target, the admissible stored design that illuminates most among those made for this target and for all higher ones. For D2c the designs of D2 count as well, if they also meet the leakage ratio and the mask on their reported block: the signal of D2c without clipping is a design of that kind, which its own search reaches only on a grid of margins. A point is drawn at the rate of the design made for the target, or at that of the design taken if that is lower. Because a design serves every lower rate, each of these fronts starts at the rate asked for at the lowest target of the case, with the admissible design that illuminates most, unless a stored point lies less than 0.005 bit/s/Hz above this rate or below it, where the front then starts. The lowest common rate of two such fronts is therefore the rate asked for at the lowest target up to such an offset. The differences between designs and the figures use the fronts read in this way. The variants under a DC cap are read in the same way. The results file also lists every design as it was computed for its own target. This raises the front of D2c at 6 of its targets, by at most 0.55 dB and D4 at 2 of its targets, by at most 0.74 dB (8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)); of D2 at 4 of its targets, by at most 0.06 dB and D4 at 2 of its targets, by at most 0.90 dB (8 × 8, cell at 50° elevation, Rapp s = 2, K = 4); of D2c at 7 of its targets, by at most 0.26 dB and D4 at 2 of its targets, by at most 0.94 dB (8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4); of D2c at 3 of its targets, by at most 0.22 dB and D4 at 1 of its targets, by at most 0.10 dB (8 × 8, nadir cell, Rapp s = 3, K = 4); of D2c at 3 of its targets, by at most 0.24 dB (8 × 8, nadir cell, soft limiter, K = 4); of D4 at 1 of its targets, by at most 0.75 dB (8 × 8, nadir cell, Rapp s = 2, K = 7); of D2c at 9 of its targets, by at most 0.27 dB and D4 at 4 of its targets, by at most 1.00 dB (8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4); of D2c at 5 of its targets, by at most 0.18 dB and D4 at 1 of its targets, by at most 0.21 dB (8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4); of D2c at 6 of its targets, by at most 0.96 dB and D4 at 2 of its targets, by at most 0.65 dB (8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 3 dB); of D2c at 6 of its targets, by at most 0.27 dB and D4 at 2 of its targets, by at most 0.74 dB (8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 7 dB); of D2c at 6 of its targets, by at most 0.22 dB (8 × 8, nadir cell, Rapp s = 2, K = 4, no emission limit); of D2c at 5 of its targets, by at most 0.14 dB (8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4, no emission limit). No other front of these cases changes by 0.05 dB or more. The designs under a DC cap are not counted here. The design is chosen by its illumination after pulse shaping where that is measured; the other values of the same design can therefore lie below those of the design made for the target, here by at most 0.05 dB at symbol rate and by at most 0.10 dB per unit DC power. After pulse shaping the front of D2c still reads below that of D2 at some places. At 5 targets in 4 cases it does so by at most 0.15 dB (8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 7 dB, target 4.92 dB): the design that the front of D2 shows there does not count for D2c, because its reported block reads short of the leakage ratio or the mask or it misses its target or a rule as measured. At equal rate it does so by at most 0.09 dB (8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 7 dB, 2.04 bit/s/Hz); there also because the points of the two fronts can sit at different rates and are joined by straight lines.

D2, D3 and D4 are calibrated on their pulse-shaped signals (Section 3). Designs made for one target agree in measured SINDR to within the 0.1 dB window of the calibration, except at 37 of the 321 points (D2: 37), where a design exceeds its target by more. On the calibration measurement the smallest SINDR over the users lies −0.01 to +17.39 dB from its target over the 321 points, those under a DC cap included. At 37 of the points above the window the SINDR aim no longer sets the design, and a lower aim would not bring it back to the target (D2 where the error-vector magnitude rule binds: 37; only a larger back-off or margin lowers the error of D2). In a comparison at one target, an illumination difference that a change of the SINDR within the window would cause is not resolved (up to 0.57 dB along these fronts), and a point that exceeds its target by more is at another SINDR. The fronts are compared at equal achieved rate instead, where an exceeded target moves a point along its front. Where the limit on the error-vector magnitude acts on the kept design, the calibration may end up to 3 % below the rule; this is worth up to 0.14 dB of illumination along these fronts, and differences of this size between designs are not resolved there. At 3 of the 321 points the error-vector magnitude rule binds and the kept design measures more than 3 % below it, because the limit does not act on this design or the budget of designs ended first (target, in brackets the measured value): 8 × 8, cell at 50° elevation, Rapp s = 2, K = 4, D4: −24.13 dB (16.9 %); 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4, D4: 13.71 dB (14.9 %); 8 × 8, nadir cell, Rapp s = 2, K = 2, D4: −0.80 dB (15.8 %). After pulse shaping, tables and figures show D2 and D3 on a shorter block of symbols, whose smallest SINDR differs from the calibrated one by up to 0.40 dB. Designs made per point: 1 to 13. 2 of the 321 kept designs ended outside a window whose setting still acts, so a better design of the same kind may exist there. At 18 of 111 points D3 is the D2 design of the same point, which is one of its candidates. No design was found within the budget that reaches the SINDR target after pulse shaping at 9 targets of D2, 10 targets of D3, 12 targets of D4, 2 targets of D2 (DC load ≤ 0.45), 2 targets of D3 (DC load ≤ 0.45), 3 targets of D2 (DC load ≤ 0.6), 4 targets of D3 (DC load ≤ 0.6). No design was found that meets even the requirements of its own symbol-rate model at 12 targets of D4 (DC load ≤ 0.45), 10 targets of D4 (DC load ≤ 0.6), 6 targets of D2 (DC load ≤ 0.45), 6 targets of D3 (DC load ≤ 0.45), 3 targets of D2, 1 target of D2 (DC load ≤ 0.6), 2 targets of D3. At the following targets no admissible D4 design was found within the budget at the amplitude its cap allows, and D4 is stored at the given share of it: 8 × 8, cell at 50° elevation, Rapp s = 2, K = 4: −24.13 dB (0.95); 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case): −14.79 dB (0.95); 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4: −6.29 dB (0.95); 8 × 8, nadir cell, Rapp s = 2, K = 7: −12.13 dB (0.925). The next larger amplitude tried is 0.23 dB of output power higher; at 1 of these 4 targets it has an admissible design that illuminates less. At 3 of 99 points of D4 the block solver missed its own aim or limit in some block. These are settings of the calibration; the points are admissible on their measured values.

## Linear precoding: baseline, amplifier-aware design and their bound (Q1)

![Minimum user rate against illumination at symbol rate for three link budgets. Dashed and dotted lines are upper bounds; D1g bounds D2 and D3 only.](fig_fronts.png){width=100%}

Under the emission limit the amplifier-aware design D3 differs from the distortion-unaware baseline D2 also at low and middle rates. In the main case D3 − D2 is +1.06, +0.22 and +0.20 dB at the lowest common rate, the middle and the end of the common range. Over the 8 emission-limited cases the difference is at most 1.42 dB at the low and middle rates and at most 1.54 dB anywhere in the common range. The value of 1.42 dB for the low and middle rates belongs to the variant with link margins (8 × 8, cell at 50° elevation, Rapp s = 2, K = 4, at the lowest common rate, 0.006 bit/s/Hz), and the other 7 cases stay at or below 1.07 dB at their low and middle rates. D3 is below D2 at none of the 55 operating points of these cases (and at none of the others: 15 in Ku band, 16 in Ku band under a DC cap, 36 under a DC cap, 20 without an emission limit, 10 with reference back-off 3 dB, 11 with reference back-off 7 dB, 15 in the sweep of the limit). D2 is one of the candidates of D3 (Section 3), so D3 cannot be below it at the same target; at 4 of the 55 points D3 is this D2 design. At equal rate the difference is nowhere below −0.02 dB; a negative value here comes from reading both fronts between points whose own SINDRs differ.

Compared at one target instead of one rate, at symbol rate and with the designs made for that target, the gain lies where the error-vector magnitude rule binds for D2, which can lower its error only by backing off or by a larger margin. In the main case these are 6 targets: D3 − D2 is +0.20 to +1.06 dB there, at a mean drive of −2.03 to −1.31 dB for D2 and −0.98 to −0.91 dB for D3. At the 5 other targets D3 − D2 is 0.00 to +0.16 dB. Over the 8 emission-limited cases it is +0.09 to +1.41 dB where the rule binds for D2 and at most 0.06 dB elsewhere, except at the highest target that both designs reach in a case, where it is up to 1.73 dB (8 × 8, nadir cell, Rapp s = 2, K = 2).

The bound D1g limits what a better optimiser could add. D1g is the best that any transmission with per-element output power $P_\mathrm{g}$ can do, with ideal amplifiers. In the main case the baseline D2 is 1.22, 0.52 and 2.14 dB below it (lowest, middle and end of the common range); over the 8 emission-limited cases 0.91 to 1.57 dB at the low end, 0.28 to 0.88 dB in the middle and 1.08 to 5.82 dB at the rate where the distance is largest. At the rates that both D2 and D1g reach, no amplifier-aware linear precoder with Gaussian signalling and the same drive cap can gain more than this over the baseline, whatever the optimiser. Above the last point of D2 it says nothing: in the main case D1g still has designs at SINDR targets from 6.6 dB up to 7.1 dB, so a longer rate range of an amplifier-aware design is not excluded. At the largest drive that the leakage ratio and the mask permit, the distortion of a Gaussian signal at the element output is 14.1 dB below its useful part.

The error-vector magnitude rule binds at 32 of 55 points of D2, 33 of 55 points of D3. The bounds D1c and D1g do not know this rule: where it binds, the distance of a design from its bound contains the cost of the rule.

| Case | D3 − D2 low | middle | largest | D1g − D2 low | middle | largest |
|---|---|---|---|---|---|---|
| 8 × 8, cell at 50° elevation, Rapp s = 2, K = 4 | +1.41 | +0.18 | +1.41 | 1.57 | 0.39 | 1.57 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | +1.06 | +0.22 | +1.06 | 1.22 | 0.52 | 2.14 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | +0.91 | +0.49 | +0.91 | 1.06 | 0.88 | 3.33 |
| 8 × 8, nadir cell, Rapp s = 3, K = 4 | +0.87 | +0.18 | +0.87 | 1.08 | 0.48 | 1.08 |
| 8 × 8, nadir cell, soft limiter, K = 4 | +0.72 | +0.06 | +0.72 | 0.91 | 0.28 | 1.26 |
| 8 × 8, nadir cell, Rapp s = 2, K = 2 | +0.97 | +0.30 | +1.53 | 1.07 | 0.62 | 5.82 |
| 8 × 8, nadir cell, Rapp s = 2, K = 7 | +1.04 | +0.25 | +1.04 | 1.46 | 0.61 | 1.65 |
| 16 × 16, nadir cell, Rapp s = 2, K = 4 | +0.72 | +0.26 | +0.72 | 0.98 | 0.67 | 1.20 |

: Illumination differences in dB at equal minimum rate, emission-limited cases, symbol rate: at the lowest common rate, in the middle of the common range and the largest over the common range. Near the end of the range, where a front stops, a value depends on the sampled targets.

## Constant envelope against linear precoding (Q2)

At symbol rate the constant-envelope design D4 lies above D3 at every common rate of the 8 emission-limited cases. The symbol-rate difference D4 − D3 is +0.89, +1.44 and +4.19 dB in the main case (lowest common rate, middle, end of the common range), largest at the end, where the linear front bends down before the other. D4 is 1.51, 1.48 and 2.42 dB below its own bound D1c. After pulse shaping, with the achieved rate and the in-band illumination measured on the waveform, D4 − D3 is +0.53, +0.94 and +2.66 dB. The larger symbol-rate value counts the constant-envelope signal at an output power that it has only at the symbol instants; the shaped value is the one that a measurement should show. It also places D4 at the rate of its symbol-rate model, which the pulse-shaped signal does not reach: with the symbol-rate illumination at the measured rates D4 − D3 is +0.89, +1.34 and +3.06 dB. The value at the end of the range depends most on this and on where each front stops. Over the 8 emission-limited cases D4 − D3 after pulse shaping lies at most 1.63 dB below the ratio of its own case at the low and middle rates (8 × 8, nadir cell, Rapp s = 2, K = 7). It lies more than 0.2 dB above the ratio of its own case at these rates in 1 of the 8 cases: by 0.28 dB at the middle rate (8 × 8, nadir cell, Rapp s = 2, K = 2). The error-vector magnitude rule binds at 32 of 55 points of D2, 33 of 55 points of D3, 50 of 54 points of D4. Because of it the search found no admissible design at 1 target of D4 within its budget. The bounds D1c and D1g do not know this rule: where it binds, the distance of a design from its bound contains the cost of the rule. The error-vector magnitude of D4 also counts interference between the users, because D4 has no symbol streams to fit; that of the linear designs does not.

| Case | power ratio, design value | D4 − D3 symbol rate, low | middle | power ratio, pulse shaped | D4 − D3 shaped, low | middle | D1c − D4 middle |
|---|---|---|---|---|---|---|---|
| 8 × 8, cell at 50° elevation, Rapp s = 2, K = 4 | 2.23 | +0.85 | +1.47 | 1.84 | +0.49 | +0.94 | 1.53 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | 2.23 | +0.89 | +1.44 | 1.84 | +0.53 | +0.94 | 1.48 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | 2.23 | +0.86 | +1.36 | 1.84 | +0.51 | +0.94 | 1.38 |
| 8 × 8, nadir cell, Rapp s = 3, K = 4 | 2.33 | +0.99 | +1.51 | 1.87 | +0.56 | +0.96 | 1.50 |
| 8 × 8, nadir cell, soft limiter, K = 4 | 2.69 | +1.35 | +1.89 | 2.02 | +0.50 | +0.85 | 1.49 |
| 8 × 8, nadir cell, Rapp s = 2, K = 2 | 2.23 | +2.31 | +2.63 | 1.84 | +1.84 | +2.12 | 0.27 |
| 8 × 8, nadir cell, Rapp s = 2, K = 7 | 2.23 | +0.61 | +1.16 | 1.84 | +0.21 | +0.68 | 1.93 |
| 16 × 16, nadir cell, Rapp s = 2, K = 4 | 2.23 | +1.39 | +1.66 | 1.84 | +0.96 | +1.14 | 1.25 |

: Constant envelope against the amplifier-aware linear design, in dB at equal minimum rate, next to the ratio of the permitted output powers at the same level of evaluation.

![The same designs after pulse shaping, with the clipping-and-filtering baseline D2c. A hollow marker is a point that misses its SINDR target or the error-vector magnitude rule of its case, reads short of the leakage ratio or the emission mask by however little, or lacks a measured value for a rule (Section “Variants and checks” gives the shortfalls). SINDR and error-vector magnitude of D2, D3 and D4 are judged on their calibration measurement; the leakage ratio, the mask and all values of D2c are read on the block shown.](fig_fronts_shaped.png){width=100%}

A linear design with crest-factor reduction is a further competitor of D4. The clipping-and-filtering baseline D2c, searched and evaluated at waveform level, is −0.99, −0.20 and +2.10 dB relative to D3 in the main case (lowest common rate, middle, end), and D4 is +1.52, +1.14 and +0.52 dB relative to D2c. Over the whole common range of the main case D4 − D2c lies between +0.52 and +1.52 dB, so the two fronts are within 1.53 dB of each other. Over the 4 emission-limited cases for which D2c was computed (of 8), D2c is −0.46 to −0.05 dB relative to D3 at the middle rate and D4 is +0.89 to +1.40 dB relative to D2c; the largest distance of the two fronts is 3.08 dB (8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4). At the lowest common rate and in the middle the front of D2c lies within 0.01 dB of that of D2 in all of these cases, so clipping adds nothing there and D3 is the stronger linear design; at the end of the range it adds 1.07 to 2.28 dB, except in 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4, where it adds nothing. The illumination of a D2c point changes by up to 0.06 dB from one block of symbols to another, so differences of that size are not resolved.

Cautions. D2c is a search over design margin, clip level and drive on one block of symbols; a point is accepted on a second block and reported from that second block, so the reported block takes part in the choice. 31 of 31 points passed on it; on the reporting block 0 of the 31 points read short of the leakage ratio and 0 miss the SINDR target. The comparison is at achieved rate, not at target: a point that misses its SINDR target is plotted at the rate it achieved.

## Sweep of the emission limit

![Illumination at fixed SINDR targets against the leakage-ratio limit (main case; the other emission rules stay in place except at the entry without a limit).](fig_limits.png){width=80%}

| Design | no limit | 16 dB | 18 dB | 21 dB | 24 dB | 27 dB | 30 dB | 35 dB |
|---|---|---|---|---|---|---|---|---|
| D1c | −0.58 | −0.58 | −0.58 | −0.92 | −1.59 | −2.50 | −3.56 | −5.53 |
| D1g | −1.00 | −1.00 | −1.58 | −2.88 | −4.42 | −6.17 | −8.17 | – |
| D2 | −1.93 | −4.63 | −4.64 | −4.57 | −4.72 | −6.35 | −8.28 | – |
| D3 | −1.93 | −3.74 | −3.80 | −4.05 | −4.71 | −6.35 | −8.28 | – |
| D4 | −1.30 | −2.46 | −2.45 | −2.67 | −3.32 | −4.28 | −5.42 | −7.68 |

: Illumination in dB at an SINDR target of 3 dB against the leakage-ratio limit, main case, symbol rate; the target is that of the signal after pulse shaping for D2, D3 and D4, and the symbol-rate one for the bounds. A dash: the upper bound of the signal family has no design at this target.

At this target and at symbol rate the advantage of the constant envelope over D3 is 0.64 dB without a limit, 1.28 dB at 16 dB, 1.34 dB at 18 dB, 1.38 dB at 21 dB, 1.40 dB at 24 dB, 2.07 dB at 27 dB, 2.86 dB at 30 dB. It grows as the limit tightens. D2 and D3 have no design at 35 dB and the target of 3 dB because their bound D1g is certified to have none there; pulse shaping is not the reason. Over all targets of the sweep the error-vector magnitude rule binds at 7 of 13 points of D2, 7 of 13 points of D3, 14 of 14 points of D4. The bounds D1c and D1g do not know this rule: where it binds, the distance of a design from its bound contains the cost of the rule. The error-vector magnitude of D4 also counts interference between the users, because D4 has no symbol streams to fit; that of the linear designs does not. D3 − D2 at the target of −3 dB is 0.00 dB without a limit, 1.39 dB at 16 dB, 1.35 dB at 18 dB, 1.23 dB at 21 dB, 0.66 dB at 24 dB, 0.00 dB at 27 dB, 0.00 dB at 30 dB, 0.00 dB at 35 dB. D3 − D2 at the target of 3 dB is 0.00 dB without a limit, 0.89 dB at 16 dB, 0.84 dB at 18 dB, 0.52 dB at 21 dB, 0.00 dB at 24 dB, 0.00 dB at 27 dB, 0.00 dB at 30 dB. It is 0.52 to 1.39 dB at the 7 entries of the sweep at which the error-vector magnitude rule binds for D2 and less than 0.05 dB at the 8 others: the gain of D3 comes with this rule and grows when the leakage limit is loosened while the rule stays. The amplifier-aware design gains more than 0.1 dB over the baseline somewhere in the common range in 14 of the comparisons at symbol rate stored for the S-band cases with the reference saturation power (with and without an emission limit or a DC cap); the values are 1.53 dB (8 × 8, nadir cell, Rapp s = 2, K = 2); 1.41 dB (8 × 8, cell at 50° elevation, Rapp s = 2, K = 4); 1.06 dB (8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)); 1.04 dB (8 × 8, nadir cell, Rapp s = 2, K = 7); 0.91 dB (8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4); 0.87 dB (8 × 8, nadir cell, Rapp s = 3, K = 4); 0.81 dB (8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4, no emission limit); 0.72 dB (8 × 8, nadir cell, soft limiter, K = 4); 0.72 dB (16 × 16, nadir cell, Rapp s = 2, K = 4); 0.54 dB (8 × 8, nadir cell, Rapp s = 2, K = 4 (main case), DC load ≤ 0.6); 0.42 dB (8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4, DC load ≤ 0.45); 0.35 dB (8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4, DC load ≤ 0.6); 0.32 dB (8 × 8, nadir cell, Rapp s = 2, K = 4, no emission limit); 0.13 dB (8 × 8, nadir cell, Rapp s = 2, K = 4 (main case), DC load ≤ 0.45). Without a limit the bound leaves room, and D3 uses this part of it: 0.00 of 0.86 dB in the middle and at most 0.33 of 3.99 dB over the common range (8 × 8, nadir cell, Rapp s = 2, K = 4, no emission limit); 0.56 of 1.76 dB in the middle and at most 0.82 of 6.86 dB over the common range (8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4, no emission limit). Whether the rest is out of reach because the bound is loose when the amplifiers are driven hard (it ignores the distortion), or because D3 stops at a poor stationary point, these experiments cannot tell.

*Calibration of these cases.* The measured SINDRs of D2, D3 and D4 agree with the target to within the 0.1 dB window, except at 4 of the 46 points (D2: 4), where a design exceeds its target by more. On the calibration measurement the smallest SINDR over the users lies −0.01 to +2.41 dB from its target over the 46 points. At 4 of the points above the window the SINDR aim no longer sets the design, and a lower aim would not bring it back to the target (D2 where the error-vector magnitude rule binds: 4; only a larger back-off or margin lowers the error of D2). In a comparison at one target, an illumination difference that a change of the SINDR within the window would cause is not resolved, and a point that exceeds its target by more is at another SINDR. After pulse shaping, tables and figures show D2 and D3 on a shorter block of symbols, whose smallest SINDR differs from the calibrated one by up to 0.08 dB. Designs made per point: 1 to 11. At 5 of 15 points D3 is the D2 design of the same point, which is one of its candidates. No design was found within the budget that reaches the SINDR target after pulse shaping at 1 target of D2, 1 target of D3. At the following targets no admissible D4 design was found within the budget at the amplitude its cap allows, and D4 is stored at the given share of it: sweep at 16 dB: −3.00 dB (0.95); sweep at 18 dB: −3.00 dB (0.95). The next larger amplitude tried is 0.23 dB of output power higher; at each of these targets it has an admissible design that illuminates less.

## Equal DC power

At equal hardware the constant-envelope design consumes more DC power, because it radiates more. “Equal DC power” can mean two things: amplifiers of fixed size under a cap on their consumption, or amplifiers sized so that both designs draw the same power.

| Case | Comparison | Level | D4 − D3 low | middle | end | D3 − D2 middle | D2c − D3 middle |
|---|---|---|---|---|---|---|---|
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | fixed amplifiers, DC load ≤ 0.6 | symbol rate | −1.75 | −2.10 | −3.07 | +0.04 | – |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | fixed amplifiers, DC load ≤ 0.6 | shaped | −1.77 | −2.26 | −3.36 | +0.04 | −0.04 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | fixed amplifiers, DC load ≤ 0.45 | symbol rate | −1.96 | −2.42 | −3.09 | +0.11 | – |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | fixed amplifiers, DC load ≤ 0.45 | shaped | −1.86 | −2.41 | −3.14 | +0.12 | −0.12 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | illumination per unit DC power | shaped | −0.65 | −0.19 | not given | – | – |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | resized amplifiers, noise-limited estimate | shaped | −0.65 | −0.47 | not given | – | – |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | fixed amplifiers, DC load ≤ 0.6 | symbol rate | −1.70 | −1.81 | −1.99 | +0.07 | – |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | fixed amplifiers, DC load ≤ 0.6 | shaped | −1.82 | −1.93 | −2.45 | +0.07 | −0.06 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | fixed amplifiers, DC load ≤ 0.45 | symbol rate | −1.89 | −2.21 | −3.56 | 0.00 | – |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | fixed amplifiers, DC load ≤ 0.45 | shaped | −1.90 | −2.25 | −3.65 | +0.01 | +0.01 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | illumination per unit DC power | shaped | −0.68 | −0.21 | not given | – | – |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | resized amplifiers, noise-limited estimate | shaped | −0.68 | −0.27 | not given | – | – |

: Illumination differences in dB at equal minimum rate (class-B law). Level: design values at symbol rate, or measured after pulse shaping; the DC cap acts at symbol rate for D2, D3 and D4, so after shaping D4 draws somewhat less than the cap. No value is given at the end of the range for the last two comparisons, because they disagree there. A dash: not defined or no point found.

The error-vector magnitude rule binds at 8 of 20 points of D2 (DC load ≤ 0.6), 9 of 20 points of D3 (DC load ≤ 0.6), 14 of 14 points of D4 (DC load ≤ 0.6), 2 of 16 points of D2 (DC load ≤ 0.45), 2 of 16 points of D3 (DC load ≤ 0.45), 11 of 11 points of D4 (DC load ≤ 0.45). Because of it the search found no admissible design at 1 target of D4 (DC load ≤ 0.45) within its budget. The error-vector magnitude of D4 also counts interference between the users, because D4 has no symbol streams to fit; that of the linear designs does not.

*Fixed amplifiers.* If the amplifiers are given and the mean DC power is capped at a fraction of their saturated consumption (here 0.6), D4 is −1.77, −2.26 and −3.36 dB relative to D3 in the main case after pulse shaping: the constant-envelope design must back its envelope off and lies below D3 at every common rate. Under the class-B law a Gaussian signal of the same DC power has a larger mean output power than a constant envelope has, because DC power follows the mean envelope and radiated power the mean square. The clipping baseline D2c is −0.12 to +0.01 dB relative to D3 at the middle rate in the 4 capped comparisons for which its search found points. The front of D2c lies within 0.02 dB of that of D2 under the same cap there, so this distance to D3 is that of a linear design without clipping.

*Resized amplifiers.* If the saturation power may be chosen so that both designs draw the same DC power, two things change together: the illumination scales with the saturation power, and so does the received signal of the users against the receiver noise. The illumination per unit DC power contains the first effect only and is right if the user links are limited by interference; the noise-limited estimate scales the SINDR as well. The links here are between the two, and so is the true value. For D4 − D3 in the main case after pulse shaping the two estimates give −0.65 dB at the lowest common rate and −0.47 and −0.19 dB in the middle. They move apart as the rate grows, and at high rates we state neither a value nor a sign; that needs a design run with resized amplifiers. Over the 8 emission-limited cases the two estimates lie between −1.00 and +0.73 dB at the lowest common rate and between −0.93 and +1.00 dB in the middle; both favour the constant envelope at both rates in 8 × 8, nadir cell, Rapp s = 2, K = 2 only. The two have opposite signs at one of these rates in 16 × 16, nadir cell, Rapp s = 2, K = 4.

Which definition applies is a payload question (given amplifiers and a power budget, or amplifiers sized for the waveform).

## Second case: Ku band

The second case has the same array with a carrier of 11 GHz, a channel of 100 MHz, very small aperture terminals and a full-beam SNR of 20.7 dB. Its emission rules are an adjacent-channel leakage ratio of at least 16 dB, the out-of-band emission mask and an error-vector magnitude of at most 17.5 % at every user. The array stands in for the 3GPP satellite and is not that satellite. No statement about the S-band cases includes these numbers. The Gaussian test signal is stopped by the leakage ratio at a drive of +9.81 dB and the signal of constant envelope by the emission mask at +9.55 dB; the ratio of the permitted output powers is 0.38 dB as design value and 0.26 dB for the pulse-shaped signals. The error-vector magnitude rule binds at 13 of 15 points of D2, 13 of 15 points of D3, 16 of 16 points of D4. The bounds D1c and D1g do not know this rule: where it binds, the distance of a design from its bound contains the cost of the rule. The error-vector magnitude of D4 also counts interference between the users, because D4 has no symbol streams to fit; that of the linear designs does not. At symbol rate D3 − D2 is +1.40 dB at the lowest common rate and +1.17 dB in the middle in the case with Rapp $s = 2$. After pulse shaping and at the middle rate of the common range D4 is above D3 in the cases named here: D4 − D3 is +0.73 dB, and +0.40 dB at the lowest common rate (8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4); +0.74 dB, and +0.30 dB at the lowest common rate (8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4). At the middle rate this is 0.47 to 0.49 dB more than the ratio of the permitted output powers of the case, so the ratio alone does not explain it. The error-vector magnitude rule and not the drive cap holds D3 back there: its mean drive is +4.44 to +5.56 dB at the 9 targets at which the rule binds against a cap of +9.81 dB (8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4); +3.78 to +4.51 dB at the 4 targets at which the rule binds against a cap of +8.82 dB (8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4). With amplifiers of fixed size under a cap on their DC power D4 − D3 after pulse shaping is, at the lowest common rate and in the middle, −1.76 and −2.14 dB (DC load ≤ 0.6, 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4); −1.87 and −2.39 dB (DC load ≤ 0.45, 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4). At 4 targets of these cases, all of them under a DC cap, no D4 design was found although D2 or D3 has one; Section “Variants and checks” says what this leaves open.

*Calibration of these cases.* The measured SINDRs of D2, D3 and D4 agree with the target to within the 0.1 dB window, except at 11 of the 90 points (D2: 11), where a design exceeds its target by more. On the calibration measurement the smallest SINDR over the users lies −0.01 to +9.89 dB from its target over the 90 points, those under a DC cap included. At 11 of the points above the window the SINDR aim no longer sets the design, and a lower aim would not bring it back to the target (D2 where the error-vector magnitude rule binds: 11; only a larger back-off or margin lowers the error of D2). Where the limit on the error-vector magnitude acts on the kept design, the calibration may end up to 3 % below the rule; this is worth up to 0.56 dB of illumination along these fronts (D3 at the target of 9.44 dB, 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4; at every other target at most 0.12 dB), and differences of this size between designs are not resolved there. At 1 of the 90 points the error-vector magnitude rule binds and the kept design measures more than 3 % below it, because the limit does not act on this design or the budget of designs ended first (target, in brackets the measured value): 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4, D4: 10.94 dB (12.9 %). After pulse shaping, tables and figures show D2 and D3 on a shorter block of symbols, whose smallest SINDR differs from the calibrated one by up to 0.13 dB. Designs made per point: 1 to 12. At 4 of 31 points D3 is the D2 design of the same point, which is one of its candidates. No design was found within the budget that reaches the SINDR target after pulse shaping at 1 target of D2 (DC load ≤ 0.45), 1 target of D3 (DC load ≤ 0.45), 2 targets of D2 (DC load ≤ 0.6), 2 targets of D3 (DC load ≤ 0.6), 2 targets of D2, 2 targets of D3. No design was found that meets even the requirements of its own symbol-rate model at 7 targets of D4 (DC load ≤ 0.45), 5 targets of D4 (DC load ≤ 0.6), 4 targets of D2 (DC load ≤ 0.45), 4 targets of D3 (DC load ≤ 0.45), 1 target of D2, 1 target of D3, 2 targets of D4, 1 target of D2 (DC load ≤ 0.6), 1 target of D3 (DC load ≤ 0.6). At the following targets no admissible D4 design was found within the budget at the amplitude its cap allows, and D4 is stored at the given share of it: 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4: −9.56 dB (0.9), −4.56 dB (0.9), −0.56 dB (0.95), 2.44 dB (0.975); 8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4: −4.54 dB (0.95), 2.46 dB (0.975). The next larger amplitude tried is 0.22 to 0.47 dB of output power higher (largest at −4.56 dB, 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4); at 2 of these 6 targets it has an admissible design that illuminates less. The stored amplitude is the lowest one tried at −9.56 dB, 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4; −4.56 dB, 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4, so a still lower one was not examined there. At 1 of 28 points of D4 the block solver missed its own aim or limit in some block. These are settings of the calibration; the points are admissible on their measured values.

| Case | D3 − D2 low | middle | D4 − D3 shaped, low | middle | D4 − D2c shaped, low | middle | D1g − D2 middle | D1c − D4 middle |
|---|---|---|---|---|---|---|---|---|
| 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4 | +1.40 | +1.17 | +0.40 | +0.73 | +1.70 | +1.79 | 3.71 | 1.96 |
| 8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4 | +1.22 | +0.92 | +0.30 | +0.74 | +1.42 | +1.57 | 3.38 | 1.78 |

: Illumination differences in dB at equal minimum rate in the Ku-band cases, at the lowest common rate and in the middle of the common range; symbol rate unless marked. A dash: not computed or no common range.

*What the gain of D3 costs in DC power.* The gain of D3 over D2 is a statement about given amplifiers without a limit on the DC power: D3 drives the amplifiers harder and draws 1 to 28 % more DC power than D2 over the targets of the main Ku-band case (table below). With the DC load held to at most 0.60, in the stored layout, D3 − D2 is 0.43 dB at the lowest common rate, where D2 draws only 0.58; at D2's own load it is 0.2 dB (one redesign). From 2.4 to 9.4 dB it is at most 0.03 dB. At the three lowest targets, −9.6, −4.6 and −0.6 dB, D2 stays below the cap, because the error-vector magnitude rule stops it, while D3 uses the whole cap: the 0.43, 0.36 and 0.23 dB there are not differences at equal consumption. Nor are all of them at equal SINDR: designed again at its own load, D2 exceeds the target by 9.4 and 4.3 dB at −9.6 and −4.6 dB. A cap on the DC load describes a limit of the supply; per unit of DC power D3 − D2 is −0.06 to +0.48 dB.

| SINDR target [dB] | D3 − D2, no DC limit | DC load D2 / D3 | D3 − D2 per unit DC power | D3 − D2, DC load ≤ 0.60 | DC load D2 / D3 |
|---|---|---|---|---|---|
| −9.56 | +1.40 | 0.58 / 0.72 | +0.48 | +0.43 | 0.58 / 0.60 |
| −4.56 | +1.41 | 0.58 / 0.73 | +0.42 | +0.36 | 0.58 / 0.60 |
| −0.56 | +1.34 | 0.58 / 0.75 | +0.26 | +0.23 | 0.58 / 0.60 |
| 2.44 | +1.25 | 0.60 / 0.77 | +0.17 | +0.01 | 0.60 / 0.60 |
| 4.44 | +1.16 | 0.62 / 0.79 | +0.16 | 0.00 | 0.60 / 0.60 |
| 5.94 | +1.00 | 0.64 / 0.79 | +0.10 | 0.00 | 0.60 / 0.60 |
| 7.44 | +0.79 | 0.68 / 0.80 | +0.05 | 0.00 | 0.60 / 0.60 |
| 8.44 | +0.53 | 0.72 / 0.81 | −0.01 | 0.00 | 0.60 / 0.60 |
| 9.44 | +0.25 | 0.76 / 0.82 | −0.06 | +0.03 | 0.60 / 0.60 |
| 10.24 | 0.00 | 0.80 / 0.81 | −0.05 | – | – |

: Main Ku-band case, stored user layout: D3 − D2 in dB at equal SINDR target, symbol rate, each design as computed for its own target. A dash: no design of one of the two.

*Stronger baselines and other user positions.* At the targets 2.4, 4.4 and 5.9 dB the comparison was repeated with baselines that have more freedom than D2, which has one back-off and one margin: a power knob per user, a power limit per element, a distortion level added to the noise, and the first two together. Like D2 they know the curve of a single element; none of them models where the distortion of the array goes. The designs made under the DC cap are admitted as candidates for the best baseline as well, because they are also valid without it (2 of 15 points here). Five layouts of the four users were used, the stored one and four drawn at random. The rule was written before the run: the median over the layouts of D3 minus the best baseline is at least 0.5 dB at each target. It is met: the medians are 1.50, 1.32 and 1.14 dB, with single values from 0.97 to 2.17 dB; the best baseline lies at most 0.10 dB above D2. This again holds for given amplifiers without a DC limit: D3 draws 23 to 46 % more DC power than the best baseline. Per unit of DC power the medians are 0.17, 0.10 and 0.09 dB, and D3 − D2 with the DC load held to at most 0.60 has the medians 0.06, 0.00 and 0.00 dB. At the DC load that D2 draws under a cap of 0.60 the medians of D3 − D2 over the five layouts are 0.02, 0.00 and 0.00 dB at these targets, with single layouts from 0.00 to 0.11 dB. Differences of 0.06 dB or less carry no meaning, because D2 designed again for the same load moves by up to that much. In short, for these targets in Ku band: given amplifiers and no DC limit: gain; at equal DC load with the main curve: none.

## Sensitivity to the saturation power

The saturation power is not sourced: it follows from the assumption that the 3GPP EIRP is radiated at a given back-off below saturation. The main case was repeated with other values of this reference back-off, which change the saturation power and with it the signal-to-noise ratio of the users, but not the drive caps. After pulse shaping D4 − D3 at the middle rate is +0.93 to +0.96 dB over these 3 cases. The case “8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 3 dB” contradicts its own assumption by 0.13 dB: the drive caps ask a Gaussian signal for more back-off than the reference back-off. At a minimum rate of 0.98 bit/s/Hz and in the power reference of the main case, the in-band illumination of D4 is −5.45 dB (1.96 W), −3.13 dB (3.10 W), −0.98 dB (4.91 W). From one value to the next the illumination rises by 2.16 to 2.32 dB and the saturation power by 2.00 dB: it rises faster, because the signal-to-noise ratio of the users grows with the saturation power as well. The error-vector magnitude rule binds at 18 of 32 points of D2, 18 of 32 points of D3, 33 of 33 points of D4. The error-vector magnitude of D4 also counts interference between the users, because D4 has no symbol streams to fit; that of the linear designs does not.

For the other values of the back-off: *Calibration of these cases.* The measured SINDRs of D2, D3 and D4 agree with the target to within the 0.1 dB window, except at 12 of the 64 points (D2: 12), where a design exceeds its target by more. On the calibration measurement the smallest SINDR over the users lies +0.01 to +14.98 dB from its target over the 64 points. At 12 of the points above the window the SINDR aim no longer sets the design, and a lower aim would not bring it back to the target (D2 where the error-vector magnitude rule binds: 12; only a larger back-off or margin lowers the error of D2). Where the limit on the error-vector magnitude acts on the kept design, the calibration may end up to 3 % below the rule; this is worth up to 0.12 dB of illumination along these fronts, and differences of this size between designs are not resolved there. At 2 of the 64 points the error-vector magnitude rule binds and the kept design measures more than 3 % below it, because the limit does not act on this design or the budget of designs ended first (target, in brackets the measured value): 8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 3 dB, D4: 4.89 dB (16.5 %); 8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 7 dB, D4: 8.32 dB (16.9 %). After pulse shaping, tables and figures show D2 and D3 on a shorter block of symbols, whose smallest SINDR differs from the calibrated one by up to 0.07 dB. Designs made per point: 1 to 10. 1 of the 64 kept designs ended outside a window whose setting still acts, so a better design of the same kind may exist there. At 4 of 21 points D3 is the D2 design of the same point, which is one of its candidates. No design was found within the budget that reaches the SINDR target after pulse shaping at 3 targets of D2, 3 targets of D3, 2 targets of D4. At the following targets no admissible D4 design was found within the budget at the amplitude its cap allows, and D4 is stored at the given share of it: 8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 3 dB: −16.51 dB (0.95); 8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 7 dB: −13.08 dB (0.95). The next larger amplitude tried is 0.23 dB of output power higher; at each of these targets it has an admissible design that illuminates less. At 2 of 22 points of D4 the block solver missed its own aim or limit in some block. These are settings of the calibration; the points are admissible on their measured values.

| Case | saturation power [W] | reference EIRP out of reach by [dB] | D3 − D2 middle | D4 − D3 shaped, middle | D4 − D2c shaped, middle |
|---|---|---|---|---|---|
| 8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 3 dB | 1.96 | 0.13 | +0.22 | +0.93 | +1.08 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | 3.10 | 0.00 | +0.22 | +0.94 | +1.14 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 7 dB | 4.91 | 0.00 | +0.27 | +0.96 | +1.20 |

: The main case at other saturation powers; differences in dB at the middle of the common range.

## Variants and checks

The tables above include the variants: a sharper amplifier (Rapp $s = 3$, soft limiter), two or seven users, a 16 × 16 array, a cell at 50° elevation and fixed terminals. After pulse shaping D4 − D3 is +0.21 to +1.84 dB at the lowest common rate and +0.68 to +2.12 dB in the middle over the 8 emission-limited cases. At the end of the rate range of a linear design the differences can become large because that front ends; these values describe where a front stops, not a typical gain. All fronts use one set of random symbols. In separate runs at low targets of the two main cases the illumination of D4 after pulse shaping spread over 0.22 to 0.39 dB for a few sets of symbols, and that of one D3 design moved with the reported block by 0.04 to 0.05 dB (standard deviation over 40 blocks). At the compared targets above 0 dB of both cases the D4 design that a front takes spread over 0.05 to 0.21 dB (three sets); for the other cases no such spread is available (Limitations, “Random symbols”). The value of D4 − D3 at the lowest common rate is no larger than the largest spread of D4 found at low targets, 0.39 dB, in 2 cases (+0.21 dB, 8 × 8, nadir cell, Rapp s = 2, K = 7; +0.30 dB, 8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4); these runs do not secure its sign there.

All fronts use Gaussian user symbols, while the error-vector magnitude limit of 17.5 % is the value for QPSK. A separate check with QPSK symbols covers 11 SINDR targets of the main case in S band and 10 of the main case in Ku band, with 3 sets of symbols. At 7.01 dB (S band) and 10.94 and 11.44 dB (Ku band) there is no comparison, because the stored fronts have no D3 there. D4 was designed again on QPSK symbols, and D3 was driven by QPSK streams, as stored and in variants adapted to QPSK; a variant counts if it meets the SINDR target and the error-vector magnitude rule, and the one of these that illuminates most is not shown to be the best D3 for QPSK. The table gives the range of D4 − D3 after pulse shaping; the values of each target are in the report of the check. It compares designs made for the same SINDR target, whereas the fronts are compared at equal rate and can take a design made for a higher target, so its values are not those of the tables above. Relative to Gaussian symbols D4 − D3 changes by +0.33 to +1.80 dB with D3 as stored and by −1.28 to +1.06 dB with the variant of D3 that illuminates most, so the change has no common sign. Both ranges include pairs marked ‡ in the table, for which the comparison at equal SINDR does not hold; with the best of the variants without that mark the change is −1.28 to +1.72 dB. At 7.44 dB (Ku band) every variant has the mark. At 7.44 dB (Ku band) the search for the variants of D3 was extended after a first look at the result; this favours D3 and changes no other target. The value of D4 − D3 is therefore sensitive to the alphabet at these targets. At −14.79 dB (8 × 8, nadir cell, Rapp s = 2, K = 4, main case) D4 − D3 has either sign, depending on the set of symbols, with Gaussian symbols and is positive for every set of symbols with QPSK and the variant that illuminates most. At −4.56 and −0.56 dB (8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4) D4 − D3 is positive for every set of symbols with Gaussian symbols and is negative for every set of symbols with QPSK and the variant that illuminates most. At −9.56 dB (8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4) D4 illuminates less than D3 for every set of symbols, with Gaussian symbols as with QPSK and the variant that illuminates most. At the other 17 targets it illuminates more for every set, with both. Other cases and user layouts, 16QAM symbols, multi-carrier signals, D2c and a D3 designed for QPSK from the start were not checked, and the fronts were not computed again. The check is reported in `results/c3/alphabet/ALPHABET.md` in the repository.

| Case | SINDR targets [dB] (number) | Gaussian symbols | QPSK, D3 as stored | QPSK, variant of D3 that illuminates most |
|---|---|---|---|---|
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | −14.79 to −0.29 (5) | −0.21 to +1.03 | +1.33 to +1.68 ‡ 4 | +0.84 to +1.38 ‡ 5 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | 1.71 to 6.61 (6) | +0.93 to +2.54 | +1.42 to +3.79 ‡ 4 | +1.10 to +2.14 ‡ 6 |
| 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4 | −9.56 to −0.56 (3) | −0.59 to +0.55 | +0.99 to +1.24 | −0.49 to −0.16 |
| 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4 | 2.44 to 10.24 (7) | +0.57 to +2.01 | +1.37 to +2.73 ‡ 6 | +0.09 to +0.74 ‡ 1 |

: D4 − D3 in illumination after pulse shaping [dB] at equal SINDR target, smallest to largest over the targets and 3 sets of symbols. ‡: at this number of the targets a design measures more than 0.15 dB from the target, or misses the target or an emission rule.

The drive caps make long test signals of one element meet the leakage ratio and the emission mask. A stored design is read on its reported block, which is short, and its reading is not corrected. 107 of the 342 designs without a DC cap in the cases with an emission limit read below one of these two rules, by however little. The table gives the largest shortfall of each case and the output power that removing a shortfall would cost, estimated on the test signal of the same family (constant envelope for D4, Gaussian for the others), whose drive is lowered from the cap until it has gained the shortfall. Every such cost is below 0.5 dB, the smallest difference by which the comparison with the separate detection model (Section 2.5) ranks two designs. The shortfalls of D4 in the main case and Ku band and of D3 in the main case are one-sided: more than half of the designs of a front read short of the leakage ratio or the mask. Short are, in the main case and the Ku-band cases and without a DC cap, 9 of 10 D4 designs at the full amplitude and 6 of 11 D3 designs (8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)); 7 of 7 D4 designs at the full amplitude and 0 of 10 D3 designs (8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4); 3 of 3 D4 designs at the full amplitude and 0 of 5 D3 designs (8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4). The leakage ratio of D3 in the main case lies on both sides of the limit, by −0.08 to +0.05 dB, so for D3 this is a majority and no more. D3 has no short reading in Ku band: its leakage ratio lies 2.33 to 4.15 dB above the limit there. All targets of a case are read on the same draw of symbols, so these readings are close to one observation, and the band of the test signal describes neither design. What separate runs with other draws show, and which excess they leave open, is said in the Limitations under “Readings of the leakage ratio and the mask”.

| Case | designs | short of a rule | largest shortfall [dB] | where | largest cost of removing one [dB of output power] |
|---|---|---|---|---|---|
| 8 × 8, cell at 50° elevation, Rapp s = 2, K = 4 | 30 | 10 | 0.04 | D4, leakage ratio, target −12.13 dB | 0.01 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | 44 | 17 | 0.08 | D3, leakage ratio, target −5.79 dB | 0.03 |
| 8 × 8, nadir cell, fixed terminals, Rapp s = 2, K = 4 | 40 | 19 | 0.10 | D3, leakage ratio, target 2.71 dB | 0.04 |
| 8 × 8, nadir cell, Rapp s = 3, K = 4 | 20 | 7 | 0.03 | D4, leakage ratio, target −2.46 dB | 0.01 |
| 8 × 8, nadir cell, soft limiter, K = 4 | 20 | 0 | – | – | – |
| 8 × 8, nadir cell, Rapp s = 2, K = 2 | 17 | 8 | 0.38 | D4, leakage ratio, target −7.80 dB | 0.09 |
| 8 × 8, nadir cell, Rapp s = 2, K = 7 | 15 | 2 | 0.11 | D4, leakage ratio, target −5.13 dB | 0.03 |
| 16 × 16, nadir cell, Rapp s = 2, K = 4 | 9 | 0 | – | – | – |
| 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4 | 41 | 7 | 0.35 | D4, emission mask, target 4.44 dB | 0.05 |
| 8 × 8, Ku band, nadir cell, Rapp s = 3, K = 4 | 20 | 3 | 0.30 | D4, emission mask, target 5.96 dB | 0.03 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 3 dB | 42 | 15 | 0.09 | D3, leakage ratio, target −11.51 dB | 0.03 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4, reference back-off 7 dB | 44 | 19 | 0.09 | D3, leakage ratio, target −4.08 dB | 0.04 |

: Readings of the stored designs D2, D2c, D3 and D4 against the leakage ratio and the emission mask. The largest shortfall and the largest cost of a case can belong to different designs. The table rounds to the nearest 0.01 dB; a value given with “at most” in the text is rounded up and can be 0.01 dB larger.

145 operating points are stored over all cases, those of the other band and of the sensitivity runs included; the checks of this paragraph up to the searches run over all of them. The dual bounds lie between −2.4e−6 and 1.0e−3 dB above the primal values (558 bounds). None of 246 D2 or D3 points without a DC cap lies above D1g and none of 374 points of D2, D3 and D4 above D1c; 141 points under a DC cap were compared with the same bounds, which are loose there because they ignore the cap; none of 156 D2c points lies above D1. The solver reports 750 of the stored starts of D3 as solved, and the common evaluator accepts all of them; only the starts of the last calibration trial of each target are stored, so nothing is said about the earlier trials. At 39 of 217 targets there is no D3 design: at 25 of them designs were made and none measures the target after pulse shaping, at 14 none was made at all. Time sharing between two stored operating points of the same design would gain at most 0.18 dB at a stored point. This covers the 33 fronts of all cases without a DC cap that have 6 or more points (D2, D3 and D4 at symbol rate, D2c after pulse shaping; both bands); shorter fronts are not judged. The searches are less certain. In the S-band cases with the 24 dB limit and the reference saturation power, 0 targets have no point although other stored results show that one exists, 0 of 67 D2c points miss their target or an emission rule on the reporting block, and 0 have a parameter at an end of its search range. The results file lists them, and those of the other cases. At 12 targets of these cases no D4 design was found although D2 or D3 has one, all but one (8 × 8, nadir cell, Rapp s = 2, K = 2, target 9.00 dB) under a DC cap. This can be a real limit of D4 or a failure of its search; the stored data do not decide. With Gaussian symbols the analytical SINDR of the linear designs agrees with a time-domain simulation to within 0.01 dB at the 2 operating points of the main case that were examined. With ideal amplifiers the per-element limit costs at most 2.42 dB against a total power budget in the 173 of 180 geometries and targets that both D0 and D1 can serve; in 2 further cases D0 meets the target and D1 has no design, so the loss has no finite value there.

## Sensitivity to the error-vector magnitude limit

The fronts of D2, D3 and D4 in the two main cases were computed again with an error-vector magnitude limit of 12.5 %, the value for 16QAM, in place of 17.5 %. The rates are computed as before, and no 16QAM signal is simulated: the user symbols are Gaussian in both sets of runs. D2c was not run with this limit, and no other case was. Nothing but this limit differs between the two sets of runs. At the lowest common rate the three fronts lie 0.70 to 1.13 dB lower after pulse shaping, without a DC cap. The number of targets with a design changes for D4: 10 in place of 11 (8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)).

| Case | Difference | Level | low | middle | end |
|---|---|---|---|---|---|
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | D3 − D2 | symbol rate | +1.06 / +1.43 | +0.22 / +0.61 | +0.20 / +0.20 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | D4 − D3 | symbol rate | +0.89 / +0.97 | +1.44 / +1.77 | +4.19 / +2.55 |
| 8 × 8, nadir cell, Rapp s = 2, K = 4 (main case) | D4 − D3 | shaped | +0.53 / +0.58 | +0.94 / +1.33 | +2.66 / +1.63 |
| 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4 | D3 − D2 | symbol rate | +1.40 / +1.55 | +1.17 / +1.27 | +0.16 / +0.19 |
| 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4 | D4 − D3 | symbol rate | +0.69 / +0.79 | +0.99 / +1.25 | +3.16 / +4.01 |
| 8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4 | D4 − D3 | shaped | +0.40 / +0.44 | +0.73 / +0.92 | +2.02 / +3.14 |

: Differences in dB at equal minimum rate under the limit of 17.5 % / 12.5 %. Each value belongs to the common range of its pair under its own limit; where the two ranges differ, the middle and the end are at different rates.

Of the 76 low, middle and end values of differences between D2, D3 and D4 that exist under both limits, 3 change the sign (QPSK and 16QAM limit): D4 − D3 per unit DC power, shaped in “8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)”, middle (−0.19 and 0.08 dB); D3 − D2 at DC 0.45, shaped in “8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)”, low (−0.01 and 0.25 dB); D3 − D2 at DC 0.45, shaped in “8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4”, low (−0.05 and 0.03 dB). The differences in illumination at equal rate without a DC cap, on amplifiers of fixed size, all keep their sign. In each change listed, at least one of the two values is no larger than what the searches leave open: the shortfall of the QPSK front named below, or for D4 its spread over design seeds, 0.22 to 0.39 dB at low targets of these two cases and, for the design that a front takes, 0.05 to 0.21 dB at their compared targets above 0 dB, measured with the QPSK limit only. These changes do not show a different order of the designs. A design that keeps the 16QAM limit keeps the QPSK limit too, so a front under the QPSK limit would lie nowhere below the one under the 16QAM limit if both searches found the best design, every value were free of scatter and the fronts were known between their stored points. After pulse shaping and at equal rate it lies below, at most: D3 (DC load ≤ 0.45) in “8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)” by 0.13 dB at 0.05 bit/s/Hz; D4 in “8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4” by 0.12 dB at 3.74 bit/s/Hz and by 0.15 dB at the same target; D3 (DC load ≤ 0.45) in “8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4” by 0.10 dB at 0.44 bit/s/Hz; D2 (DC load ≤ 0.6) in “8 × 8, Ku band, nadir cell, Rapp s = 2, K = 4” by 0.02 dB at 2.74 bit/s/Hz (between targets only); D2 (DC load ≤ 0.45) in “8 × 8, nadir cell, Rapp s = 2, K = 4 (main case)” by 0.01 dB at 0.36 bit/s/Hz (between targets only). Between targets only: at no common target is the QPSK front lower, so the straight line between two of its points is the cause, not the search. Changes between the two limits of this size are not resolved.

## Sensitivity to the amplifier curve

The Rapp law with $s = 2$ is an assumption. D2, D3 and the stronger baselines were therefore designed again on softer curves, with the rules, targets and search settings of the two main cases: the Rapp law with $s = 1$, and a memoryless polynomial with phase shift that was fitted to a measured GaN amplifier at 8 GHz [@thys2026], continued above its measured range by an assumed law that saturates 3.9 dB (as a check 2.0 dB) above the end of the measured curve. Every design knows the curve it is used on. The reading was fixed before the run. The rule stated in Section “Second case: Ku band”, a median of at least 0.5 dB over the best baseline at each target, was applied to each curve; it is met on both.

*Ku band.* The median gain over the best baseline is 2.27, 2.04 and 1.79 dB (Rapp, $s = 1$) and 2.09, 1.87 and 1.62 dB (GaN fit, 3.9 dB) against 1.50, 1.32 and 1.14 dB with the main curve, again with given amplifiers and no DC limit: D3 draws 28 to 59 % and 22 to 46 % more DC power than D2. With the DC load held to at most 0.60 the medians of D3 − D2 are 1.06, 0.67 and 0.30 dB and 0.90, 0.51 and 0.06 dB. These are not values at equal DC power: D2 stays below the cap that D3 uses fully at 14 of 15 points (Rapp, $s = 1$) and 6 of 15 points (GaN fit, 3.9 dB), with a load down to 0.52. D3 was therefore designed again, with the same search and calibration, at the DC load that D2 draws there; this run was added after the results were seen and carries no verdict (second table). With the main curve the medians are 0.02, 0.00 and 0.00 dB. At the DC load that D2 draws under the cap, the medians are 0.22, 0.12 and 0.04 dB (single layouts −0.01 to 0.94 dB) with the Rapp curve $s = 1$ and 0.71, 0.38 and 0.06 dB (single layouts 0.00 to 0.84 dB) with the GaN fit. Under the cap 44 to 46 % of the input samples of D3 lie above the measured range of that fit, where the curve is assumed, so its values are no finding about a measured amplifier. This share is that of D3 at the cap itself; for the 6 designs of D3 made again at a lower load it was not stored. The values at equal DC load are differences at equal SINDR target and not at equal SINDR: at 12 of the 30 points on the two softer curves D2, which the error-vector magnitude rule stops, exceeds its target by more than 1 dB (by up to 3.85 dB), and there D3 − D2 is 0.22 to 0.94 dB. At the other 18 points it is −0.01 to 0.24 dB. At the 12 points D3 gives up SINDR that D2 still delivers, so these values are no gains at equal rate. Over all three curves D3 exceeds its target by at most 0.16 dB, and with the main curve D2 by at most 0.21 dB. Differences of 0.06 dB or less carry no meaning. Without a DC limit 75 to 84 % of the input samples of D3 lie above the measured range in the GaN rows, so these rows describe a soft curve with a phase shift and not a measured amplifier.

*S band.* Only the stored layout was run, so there is no verdict. D3 − D2 changes by at most 0.20 dB between the curves at the targets −14.8, −2.8, 1.7 and 5.2 dB, and no trend is seen. On the softer curves the leakage rule stops both designs, which then draw the same DC power to within 0.5 %: there the differences are values at equal DC power as well. Not all of them are values at equal SINDR: without a DC limit D2 exceeds its target by 14.2 to 16.7 dB at the target −14.8 dB and 2.2 to 4.8 dB at the target −2.8 dB on the four curves of the table. With the main curve, at −14.8 and −2.8 dB these are not differences at equal SINDR: D2 exceeds its target by 14.2 and 2.2 dB, under the cap by 13.8 and 1.8 dB.

| Band | Amplifier curve | D3 − D2 | D3 − best baseline | additional DC power of D3 over D2 | D3 − D2, DC load ≤ 0.60 |
|---|---|---|---|---|---|
| Ku, 5 layouts | Rapp, $s = 2$ (main curve) | 1.53 / 1.35 / 1.16 | 1.50 / 1.32 / 1.14 | 23 to 46 % | 0.06 / 0.00 / 0.00 |
| Ku, 5 layouts | Rapp, $s = 1$ | 2.36 / 2.11 / 1.85 | 2.27 / 2.04 / 1.79 | 28 to 59 % | 1.06 / 0.67 / 0.30 |
| Ku, 5 layouts | GaN fit, 3.9 dB | 2.19 / 1.94 / 1.68 | 2.09 / 1.87 / 1.62 | 22 to 46 % | 0.90 / 0.51 / 0.06 |
| S, 1 layout | Rapp, $s = 2$ (main curve) | 1.06 / 0.64 / 0.20 / 0.01 | 0.89 / 0.56 / 0.17 / 0.00 | 0 to 8 % | 0.55 / 0.20 / 0.04 / 0.05 |
| S, 1 layout | Rapp, $s = 1$ | 1.19 / 0.70 / 0.00 / 0.06 | 1.12 / 0.63 / 0.00 / 0.00 | 0 % | 1.19 / 0.70 / 0.00 / 0.06 |
| S, 1 layout | GaN fit, 3.9 dB | 1.06 / 0.60 / 0.00 / 0.04 | 0.99 / 0.54 / 0.00 / 0.00 | 0 % | 1.06 / 0.60 / 0.00 / 0.04 |
| S, 1 layout | GaN fit, 2.0 dB | 1.09 / 0.69 / 0.08 / 0.01 | 1.04 / 0.63 / 0.04 / 0.00 | 0 % | 0.83 / 0.41 / 0.04 / 0.06 |

: Illumination differences in dB at the SINDR targets 2.4, 4.4 and 5.9 dB (Ku band, medians over five layouts) and −14.8, −2.8, 1.7 and 5.2 dB (S band, one layout); symbol rate. Without a DC limit unless marked. GaN fit: the number is the assumed distance of the saturation above the end of the measured curve.

| Amplifier curve (Ku band) | DC load of both | target 2.4 dB | target 4.4 dB | target 5.9 dB | D2 above its SINDR target |
|---|---|---|---|---|---|
| Rapp, $s = 2$ (main curve) | 0.59 to 0.60 | 0.02 (0.00 to 0.03) | 0.00 (0.00 to 0.05) | 0.00 (0.00 to 0.11) | 0.21 / 0.03 / 0.04 |
| Rapp, $s = 1$ | 0.52 to 0.60 | 0.22 (0.05 to 0.94) | 0.12 (0.01 to 0.53) | 0.04 (−0.01 to 0.13) | 3.85 / 1.73 / 0.26 |
| GaN fit, 3.9 dB | 0.57 to 0.60 | 0.71 (0.49 to 0.84) | 0.38 (0.13 to 0.47) | 0.06 (0.00 to 0.12) | 3.59 / 1.64 / 0.25 |

: D3 − D2 in dB with D3 at the DC load that D2 draws under the cap of 0.60: median over the five layouts and, in brackets, the smallest and the largest layout. Last column: how far D2 exceeds its target in dB, the largest layout at each of the three targets. Added after the results were seen. The GaN fit is assumed above its measured range.

*An explanation, made after the results were seen.* It is restricted to the Ku-band case as computed (8 × 8 elements, four users, Gaussian symbols, an error-vector magnitude limit of 17.5 %, no DC limit). There the median gain of D3 over D2 grows from 1.53, 1.35 and 1.16 dB with $s = 2$ to 2.36, 2.11 and 1.85 dB with $s = 1$. In the designs made without the error-vector magnitude rule, with which the calibration starts, the difference is at most 0.38 dB at these targets. With the rule, the radiated distortion of D2 lies −16 to −13 dB relative to its linear part, while D3 works at −10 to −8 dB. Going from $s = 2$ to $s = 1$ costs D2 1.4 dB of illumination and D3 0.7 dB (medians). The output power at which an evenly driven array has the distortion ratio of D2 predicts the loss of D2 within 0.13 dB, but only 0.4 dB of that of D3. For the GaN fit, which also shifts the phase, the same estimate is worse: it misses the loss of D2 by up to 0.42 dB (medians 1.4 dB estimated, 1.1 dB found) and gives 0.3 of the 0.5 dB of D3. The explanation was not tested on a prediction made in advance, and it does not carry over to S band, where, with a leakage ratio of at least 24 dB and this error-vector magnitude limit, the leakage rule stops both designs on the softer curves.

# Discussion

*What the amplifier model inside the optimisation adds.* We expected the amplifier model inside the optimisation to pay off, as it does in published studies with other baselines (below). Once the baseline is allowed to choose its back-off and margin and the drive is capped by the emission rules, the gain is at most 1.42 dB at low and middle rates and at most 1.54 dB at any common rate of the 8 emission-limited cases in S band (Section “Scenario and drive limits”). The value of 1.42 dB for the low and middle rates belongs to the variant with link margins (lowest common rate, 0.006 bit/s/Hz), and the other 7 cases stay at or below 1.07 dB at their low and middle rates. The bound D1g limits what any other optimiser could add at these rates (the bound does not know the error-vector magnitude rule, which binds at some targets here, so the distance to it contains the cost of the rule). At the drive cap of −0.9 dB a memoryless Rapp amplifier compresses a Gaussian signal by 2.4 dB and leaves its distortion 14.1 dB below the useful part at the element output. The Gaussian test signal at this cap has an error-vector magnitude of 16.6 %, against a rule of 17.5 %, so the distortion is close to what the rule allows. The gain of D3 depends on this rule. In the sweep of the leakage limit in the main case it exists only where the rule binds for D2, which then has to back off; it grows as the leakage limit is loosened while the rule stays (up to 1.40 dB at equal target), and it is zero to two decimals in the runs without either rule. Over whole fronts D3 gains up to 0.82 dB in the cases without an emission limit, which have no rule on the error-vector magnitude either. The rule is not the only source of a gain: at one target near the end of a front (8 × 8, nadir cell, Rapp s = 2, K = 2, 9.00 dB) D3 gains 1.73 dB where the rule does not bind for D2. Phase distortion was studied for D2 and D3 only, on one soft curve (Section “Sensitivity to the amplifier curve”); an amplifier with memory was not studied and could change the finding. In Ku band the amplifier-aware (D3) and the distortion-unaware precoder (D2) are further apart than in the main case: at symbol rate D3 − D2 is +1.40 dB at the lowest common rate and +1.17 dB in the middle (Rapp s = 2) and +1.22 and +0.92 dB (Rapp s = 3); after pulse shaping D4 − D3 is +0.40 dB at the lowest common rate and +0.73 dB in the middle (Rapp s = 2) and +0.30 and +0.74 dB (Rapp s = 3).

*What the gain costs in DC power.* In Ku band, with given amplifiers and no limit on the DC power, D3 gains 1.50, 1.32 and 1.14 dB over the best of several baselines at SINDR targets of 2.4, 4.4 and 5.9 dB (medians over five user layouts) and draws 23 to 46 % more DC power. With the DC load held to at most 0.60, in the stored layout, D3 − D2 is 0.43 dB at the lowest common rate, where D2 draws only 0.58; at D2's own load it is 0.2 dB (one redesign). From 2.4 to 9.4 dB it is at most 0.03 dB. At the DC load that D2 draws under a cap of 0.60 the medians of D3 − D2 over the five layouts are 0.02, 0.00 and 0.00 dB at these targets, with single layouts from 0.00 to 0.11 dB. Differences of 0.06 dB or less carry no meaning, because D2 designed again for the same load moves by up to that much. In short, for these targets in Ku band: given amplifiers and no DC limit: gain; at equal DC load with the main curve: none. With two softer amplifier curves this median gain without a DC limit is at least 1.61 dB. At the DC load that D2 draws under the cap, the medians are 0.22, 0.12 and 0.04 dB (single layouts −0.01 to 0.94 dB) with the Rapp curve $s = 1$ and 0.71, 0.38 and 0.06 dB (single layouts 0.00 to 0.84 dB) with the GaN fit. Under the cap 44 to 46 % of the input samples of D3 lie above the measured range of that fit, where the curve is assumed, so its values are no finding about a measured amplifier. This share is that of D3 at the cap itself; for the 6 designs of D3 made again at a lower load it was not stored. The values at equal DC load are differences at equal SINDR target and not at equal SINDR: at 12 of the 30 points on the two softer curves D2, which the error-vector magnitude rule stops, exceeds its target by more than 1 dB (by up to 3.85 dB), and there D3 − D2 is 0.22 to 0.94 dB. At the other 18 points it is −0.01 to 0.24 dB. At the 12 points D3 gives up SINDR that D2 still delivers, so these values are no gains at equal rate. In the main S-band case D3 − D2 is 1.06, 0.64, 0.20 and 0.01 dB at the SINDR targets −14.8, −2.8, 1.7 and 5.2 dB without a DC limit, where D3 draws up to 8 % more DC power, and 0.55, 0.20, 0.04 and 0.05 dB with the DC load held to at most 0.60, which both designs use fully. At −14.8 and −2.8 dB these are not differences at equal SINDR: D2 exceeds its target by 14.2 and 2.2 dB, under the cap by 13.8 and 1.8 dB.

*Where the difference between D4 and D3 comes from.* After pulse shaping D4 − D3 is +0.53 dB at the lowest common rate and +0.94 dB in the middle; the ratio of the two permitted output powers is 1.84 dB. At the low and middle rates of the main case the difference lies up to 1.31 dB below this ratio. The error-vector magnitude rule, which this ratio does not contain, binds at 11 of 11 points of D4 in the main case; this can contribute to the deviation. The rule binds at 6 of 11 points of D3 in the main case; this acts in the opposite direction. The difference also depends on the alphabet of the user symbols: between designs made for the same SINDR target (not on the fronts, which were not computed again), at 11 SINDR targets of the main case in S band and 10 of the main case in Ku band and for 3 sets of symbols, QPSK in place of Gaussian symbols changes it by +0.33 to +1.80 dB with D3 as stored and by −1.28 to +1.06 dB with the variant of D3 that illuminates most among the admissible ones tried, or by −1.28 to +1.72 dB if that variant also has to measure within 0.15 dB of the target (Section “Variants and checks”). A constant envelope is paid for with a non-convex optimisation per block, knowledge of all symbols of the block, incompatibility with CP-OFDM and a higher DC consumption on the same hardware. The error-vector magnitude of D4 also counts interference between the users, because D4 has no symbol streams to fit; that of the linear designs does not. A linear precoder with clipping and filtering stays within 1.53 dB of D4 over the common range of the main case at a fraction of the cost; in the 3 other S-band cases with the same leakage-ratio limit and reference saturation power for which this baseline was computed it falls behind by up to 3.08 dB at some rate.

*Relation to earlier work.* @mollen2016 found the consumed power of constant-envelope and linear precoding about equal in terrestrial massive MIMO with a much stricter emission limit. Our comparison with fixed amplifiers under a DC cap gives −1.77 and −2.26 dB for the constant envelope at the lowest and the middle rate; for resized amplifiers our two estimates give −0.65 dB at the lowest and −0.47 and −0.19 dB at the middle rate. We did not reproduce their setting, and neither comparison uses their definition of consumed power, so this neither confirms nor contradicts their finding.

At equal consumed power or equal rate, an advantage of distortion-aware linear precoding is reported by @aghdam2020, @aghdam2021 and @feys2025 for terrestrial arrays and by @qureshi2026 for a LEO array, while in our Ku-band case little is left under a DC cap. The settings differ in several respects. Their baselines are zero forcing or a fixed design for linear amplifiers that is only rescaled, whereas D2 chooses its back-off and margin on measured values. They measure a rate or the power needed for it, and not the illumination of a sensing direction. They have no rule on the error-vector magnitude and no drive cap from an emission rule. In @feys2025 the amplifiers are resized for each precoder, and the phase distortion does not weaken with back-off. In @qureshi2026 the design that ignores the amplifier draws 8.3 to 52 % more power, and it met all user targets in only 8 to 100 % of the instances, depending on the load. From Fig. 8 of @aghdam2020 we read a consumed power that is about 0.3 dB lower for two designs scaled to one rate, and about 0.8 dB lower for a design made for low consumption. We did not reproduce these settings and do not know which of the differences matters.

*What would make the question interesting again.* The permitted output powers are measurable quantities. A single amplifier, a signal generator and a spectrum measurement suffice to check the ratio for Gaussian, clipped and constant-envelope signals under the emission rules. For the Rapp amplifier with $s = 2$ a power meter should show 1.84 dB between the Gaussian signal and the signal of constant envelope at the symbol instants, not the 2.23 dB of the symbol-rate design values. A waveform-level constant-envelope design and amplifiers with memory are the modelling steps that could change the conclusions. For sensing, a detection model with a receiver exists apart from this paper (Section 2.5); its results do not enter the comparison of the designs, and the illumination does not replace it.

# Limitations

The findings hold inside the following model, and each item could change them.

- *Design level.* D2, D3 and D4 are designed at one sample per symbol. Leakage ratio and mask enter as a
  per-element drive cap derived from a single-element signal; on the array signal they are measured, not
  constrained, and a reading can fall short of a rule (next item; Section 5.8 gives by how much). SINDR target and
  error-vector magnitude are enforced as measured on the pulse-shaped signal, through settings of the symbol-rate
  design that are adjusted per point with a limited number of designs; two designs at one target are therefore
  equal in SINDR to within the 0.1 dB window of that calibration at best, and a design can exceed
  its target by much more where the SINDR aim no longer sets it, as D2 does at low targets under the error-vector
  magnitude rule. Only D2c is searched at waveform level. A constant-envelope design made at waveform level could
  do better than D4 as evaluated here.
- *Readings of the leakage ratio and the mask.* A stored design is read on one short block (768 symbols for D4,
  2048 for D2 and D3), and the shortfalls of D4 and D3 are one-sided. In Ku band D4 reads short of the mask at
  every target at which it uses the full amplitude of its cap: at 7 of 11 targets by 0.11 to 0.35 dB for $s = 2$,
  at 3 of 5 by 0.22 to 0.30 dB for $s = 3$. In the main S-band case D4 reads short of the leakage ratio at 9 of
  its 10 targets at full amplitude, by at most 0.05 dB, and D3 at 6 of 11, by at most 0.09 dB; the largest
  shortfall of the stored designs without a DC cap is 0.38 dB (D4 with two users). We take this as an effect of
  the reading and not as excess emission, for three reasons. All targets of a case use the same random symbols, so
  its readings are close to one draw read many times. The reading of the mask is the smallest of 200 window
  margins and is therefore biased low: test blocks of constant envelope at the drive cap, of the size of a D4
  design, read short in about three of four draws. And the elements of a design carry related signals, so that the
  sum of their spectra averages out less than that of independent test signals. The effect was examined in
  additional runs, which are not among the stored results, at one target each. In Ku band ($s = 2$, target 5.94
  dB) D4 designs for twelve draws of the symbols do not lie above the expected spectrum of the test signal (mean
  −0.04 dB, 95 % interval −0.22 to +0.16 dB), while single blocks of eleven other draws read from −2.00 to +0.12
  dB, ten of them short. The D3 design of the main S-band case at −5.79 dB, read on 60 other draws, has a mean
  margin of +0.007 dB and reads short in 52 % of them. An excess of up to 0.16 dB is thus not excluded for D4.
  Removing a shortfall would cost at most 0.09 dB of output power for the stored readings (Section 5.8) and 0.28
  dB for the worst of the other draws.
- *Random symbols.* The stored fronts come from one set of random symbols. The blocks of D4 are the design, and D4 was
  designed again with other sets at low targets of the two main cases (additional runs, not among the stored results).
  Its in-band illumination after pulse shaping ranges over 0.22 dB at the designs that the fronts take at their low end
  (S band −5.79 dB, Ku band 2.44 dB; four sets each), and over 0.34 dB (S band) and 0.39 dB (Ku band) at the lowest
  targets themselves (three sets). At these low targets the sets keep their order from target to target, and the stored
  set gives the lowest value of those tried. The design of D3 hardly moves (0.02 dB at symbol rate), but its value after
  pulse shaping depends on the one block it is read on: at the lowest target of each main case the standard deviation
  over 40 blocks is 0.05 dB (S band) and 0.04 dB (Ku band), and the stored block lies on the low side. With D3 and D4
  both designed again, D4 − D3 after pulse shaping at the lowest common rate is at least +0.53, +0.54 and +0.65 dB in
  the main S-band case and +0.40, +0.42 and +0.53 dB in the main Ku-band case, the stored set first. Sign and rough size
  hold there, the second decimal does not. At the compared targets above 0 dB of the two main cases the design of D4
  that a front takes ranges over 0.07 to 0.16 dB (S band) and 0.05 to 0.21 dB (Ku band; three sets). At 4.44 dB in Ku
  band the designs made for that target range over 0.37 dB. At −2.79 and −0.29 dB in S band the range is 0.19 and 0.17
  dB. The spread in the other cases was not measured; a difference as small as +0.21 dB (seven users, lowest common
  rate) is smaller than the 0.22 to 0.39 dB found at low targets.
- *Amplitude search of D4.* Lower amplitudes are tried only where the full amplitude has no admissible design, so a
  design at full amplitude need not be the one that illuminates most. One such case was seen: at the Ku-band target of
  4.44 dB ($s = 2$) a separate run at 0.95 of the full amplitude gave 0.15 dB more at symbol rate than the stored
  design (the front takes the design made for 5.94 dB there, which illuminates more than both). At −4.56 dB in the
  same case the design reported has the lowest amplitude tried, 0.9, while the illumination still rose from 0.95 to
  0.9; the next larger amplitude tried is 0.47 dB of output power away (the front takes the design made for 2.44 dB
  there, which illuminates 0.34 dB more after pulse shaping). The amplitude 0.8 was tried at three targets of the
  fronts computed with an error-vector magnitude limit of 12.5 % (*Emission rules* below) and at no target of the other
  stored fronts. Where D4 has to lower its amplitude, only the largest amplitude with an admissible design is resolved
  to 0.22 to 0.27 dB of output power. Close to the end of its front a D4 point can lie 0.1 to 0.15 dB below
  what a design made directly at that target reaches (seen in the one case checked, in Ku band at 10.94 dB).
- *Fronts.* A front takes at each target the best admissible design among those stored for this and all higher
  targets. It depends on the targets that were computed, and it is a lower estimate of what the design family can
  do. The difference of two fronts is therefore an estimate and no bound.
- *Emission rules.* The limits are those of TS 38.108 for the LEO class: a leakage ratio of 24 dB in S band, specified
  for channels of 3 to 20 MHz (the main case uses 20 MHz), and of 16 dB in Ku band, specified for channels of 10 to 100
  MHz (the second case uses 100 MHz); the out-of-band emission mask; and an error-vector magnitude of 17.5 %.
  For the error-vector magnitude the specification gives 17.5 % for QPSK, 12.5 % for 16QAM and 8 % for 64QAM. Unless
  stated otherwise the results are for the value of 17.5 %. The fronts of D2, D3 and D4 in the two main cases
  were also computed with 12.5 %, without D2c: at the lowest common rate they lie 0.7 to 1.1 dB lower, and D4 has a
  design at one target fewer in S band. For the differences at equal rate, without a DC cap and with amplifiers of
  fixed size, the order of the three designs at the low end, in the middle and at the end of the common range does not
  change. Of all 76 low, middle and end values compared, three change their sign, two under a DC cap and one of
  illumination per unit of DC power; all of these values are at most 0.26 dB in size. No other case was run with this
  value. Our measurements approximate the 3GPP definitions. For the error-vector magnitude the standard measures a
  CP-OFDM signal of a given modulation after its own equaliser; here the streams are Gaussian, there is a single
  carrier and the reference is a least-squares fit, so the number is a model of the rule and not a conformance value.
  For the constant-envelope design it includes interference between the users. Section 5.4 sweeps the leakage ratio in
  S band.
- *Bounds.* D1c and D1g do not know the error-vector magnitude rule. Where it binds, their distance to a design
  contains the cost of the rule and is only a loose limit on what a better optimiser could gain. For D4 it binds at 50
  of 54 points without a DC cap of the eight emission-limited S-band cases and at all 16 such points in Ku band; for
  D2 and D3 at 32 and 33 of 55 points in S band, the lower targets of each case, and at 13 of 15 points each in Ku
  band.
- *Amplifier.* All amplifiers are memoryless and identical. The main results use one model, the Rapp law without phase
  distortion; its smoothness values are not taken from a satellite amplifier. No predistortion model beyond the soft
  limiter. In Ku band the drive caps lie more than 8 dB above saturation. The error-vector magnitude rule keeps the
  linear designs well below their cap: without a DC cap the mean drive relative to saturation is −2.5 to +2.7 dB for
  D2 and +1.8 to +5.6 dB for D3. Without a DC cap D4 works there within 1 dB of the saturated output power at symbol
  rate, so that its results lean on the behaviour of the model deep in saturation. An amplifier with memory was not
  studied, and no design has been checked on a measured amplifier.
- *Softer amplifier curves.* The designs of Section 5.10 cover D2, D3 and the stronger baselines. D2c and D4 were not
  designed on these curves, so phase distortion was studied for D2 and D3 only, and S band has one arrangement of the
  users. The GaN curve is a fit to one terrestrial amplifier at 8 GHz and is known only up to the largest input of its
  measurement: 75 to 84 % of the input samples of D3 in Ku band and 40 % in S band (saturation 3.9 dB above the end of
  the curve) lie above it, where the assumed continuation acts. The ratio of the permitted output powers was computed
  with the same curve as well: in S band it is 2.14 to 2.22 dB against 1.84 dB with $s = 2$, with 24 to 40 % of the
  Gaussian and 74 to 86 % of the constant-envelope samples above the measured range. In Ku band the curve does not test
  this ratio, because our limit of 10 dB on the drive and not an emission rule stops the signals there.
- *Knowledge of the amplifier curve.* Every design knows the curve it is evaluated on, D2 for its compensation and D3
  for the whole design. As a check made after the results were seen, the stored Ku-band precoders at 2.4, 4.4 and 5.9
  dB were evaluated at symbol rate on the other Rapp curve, without designing or calibrating them again. Made for
  $s = 2$ and used with $s = 1$, both designs end 0.8 to 1.3 dB below their SINDR target, and the error-vector magnitude
  of D2 rises by 1 to 8 % of its value, while that of D3 falls by 5 to 9 %. Made for $s = 1$ and used with $s = 2$, both
  keep the target, but the error-vector magnitude of D3 rises by 12 to 16 %, while that of D2 changes by −7 to +4 %.
  Since the designs are made at or near the limit of 17.5 %, such a rise breaks the rule. Applied to the calibrated
  values, the ratios give 19.4 to 19.9 % at all 15 points for D3 made for $s = 1$ and used with $s = 2$, up to 18.0 %
  and above the limit at 7 points for D2 made and used in the same way, and up to 18.6 % and above the limit at 10 of 15
  points for D2 made for $s = 2$ and used with $s = 1$; only D3 made for $s = 2$ stays within the rule. These values are
  inferred from ratios at symbol rate and were not measured on pulse-shaped signals. The illumination changes as well:
  with $s = 1$ in place of $s = 2$ it falls by 1.3 dB for D2 and by 0.7 to 1.0 dB for D3, and in the opposite case it
  rises by 1.3 dB and 0.7 to 0.9 dB. A design that has to work with an uncertain curve was not made.
- *DC power.* The class-B law is a textbook model without quiescent current or thermal limits. It counts the final
  stages only. D3 needs more input power than D2: in the main Ku-band case the mean input power per element is 6.3 to
  10.3 dB higher over the five arrangements of the users at 2.4, 4.4 and 5.9 dB (medians 8.6, 8.4 and 7.4 dB), and the
  stages that deliver it are not counted. As an illustration with assumed values, a final stage with 20 dB of gain and
  a driver with an efficiency of 40 % turn the medians of D3 − D2 per unit of DC power at these targets, +0.22, +0.16
  and +0.11 dB, into −0.13, −0.18 and −0.21 dB. Of the two meanings of equal DC power only the one with given
  amplifiers was designed for; for resized amplifiers there are two estimates, which disagree at high rates.
- *Sensing.* The results are about the illumination of a known direction only: no receiver, clutter, range or Doppler
  processing, and no detection or estimation performance. What a receiver can use also depends on how well its
  reference explains the waveform; this is the subject of the separate detection model (Section 2.5), whose results do
  not enter the comparison of the designs. Its report compares designs at equal user SINDR and not at "at least this
  SINDR", as the fronts do. At the lowest target of the main cases it ranks the D4 design made for that target, while
  the front takes one made for a higher target that illuminates 0.74 dB (S band) and 0.99 dB (Ku band) more; its value
  of D4 there is not the best that D4 can do.
- *Symbol alphabet.* The designs compared in this paper use Gaussian user symbols, while 17.5 % is the limit for QPSK. A
  separate check with QPSK symbols covers 11 SINDR targets of the main case in S band and 10 of the main case in Ku
  band, with three sets of symbols and one arrangement of users per case, in which one user lies close to the sensing
  direction. The stored fronts have no D3 at the other target in S band and the other two in Ku band. At equal SINDR
  target the in-band illumination of D4 minus that of D3 goes from −0.2 to +2.5 dB with Gaussian symbols to +0.8 to +2.1
  dB with QPSK in S band, and from −0.6 to +2.0 dB to −0.5 to +0.7 dB in Ku band, taking for QPSK the variant of D3 that
  illuminates most among those tried. The order of the two in the separate detection model depends on the alphabet as
  well, for a ground receiver that knows only the user data and has no reference antenna. For QPSK we take the best
  variant of D3 tried that meets the SINDR target and the error-vector magnitude rule; a lead counts from 0.5 dB. If the
  receiver sees the satellite with 0 dBi, D3 leads D4 at all 11 S-band targets with Gaussian symbols and at none with
  QPSK; at 3.21 and 4.21 dB D4 is ahead by only 0.2 to 0.3 dB, so the two are not told apart. With 10 dBi D3 leads with
  QPSK at the six targets from 1.71 dB up and at none of the five below. In Ku band, with either gain, it leads at the
  lowest target with Gaussian symbols and has no lead of 0.5 dB or more with QPSK. The other cases, 16QAM symbols, D2c,
  a D3 designed for QPSK from the start and other arrangements of users were not part of the check. QPSK carries at most
  2 bits per symbol, less than $\log_2(1 + \mathrm{SINDR})$ at the higher targets.
- *Signals.* Gaussian codebooks and a receiver that treats distortion as noise. Single-carrier pulse shaping, whereas
  the 3GPP downlink uses CP-OFDM, with which a constant envelope is not compatible. The time samples of a multi-carrier
  signal are close to Gaussian, so that the values found with QPSK do not carry over to it; no result of this paper was
  computed for a multi-carrier signal. The constant-envelope design needs all symbols of a block in advance and one
  non-convex optimisation per block.
- *Optimisation.* D3 and D4 are stationary points of non-convex problems. For D3 the bound D1g limits what a better
  optimiser could gain; for D4 only D1c does. A target without a design means that none was found within the budget.
  D2c is a search over design margin, clip level and drive, without a guarantee that it finds the best point, and it
  is a weaker search than that of D2: its margins end at 12 dB, where D2 uses up to 14.3 dB in the main case, and it
  finds the unclipped signal only on its grid. Its front therefore also holds the D2 designs (Section 3). Without a DC
  cap, and read this way, D2c lies within 0.01 dB of D2 at the lowest common rate and in the middle of every
  emission-limited case that has it, that is, clipping gains nothing there. It gains at the end of the common range,
  by 1.07 to 2.28 dB, in the S-band cases with handheld users, and not with fixed terminals or in Ku band. Under a DC
  cap the gain at the end is 0.25 dB in the main S-band case (DC load 0.60) and 0.41 dB with fixed terminals (DC load
  0.45), and zero under the other of the two caps in each of these cases and under both in Ku band.
- *Scenario.* Perfect channel knowledge, line of sight, one satellite, four users (two and seven in one variant
  each), one sensing direction, one arrangement of users per case. In additional runs, not among the stored fronts, D2, D3 and
  D4 were designed for four further arrangements of the main Ku-band case, at 2.44, 4.44 and 5.94 dB: with Gaussian
  symbols, given amplifiers and no DC cap, D4 stays above D3 at these points, by 0.58 to 2.17 dB after pulse shaping,
  and D3 above D2, by 1.0 to 2.2 dB, the stored arrangement included. With QPSK symbols,
  and the error defined in the same way for both designs, the lead of D4 over the five arrangements is 0.00 to 1.44 dB;
  at the two lower targets its median is 0.16 to 0.38 dB.
  Other targets and the S band were not checked. The mapping from 3GPP beam parameters to an
  array and the saturation power per element are assumptions; in Ku band the array stands in for a satellite
  antenna of much higher gain. For D4 and D2c equal DC power is discussed mainly for S band.
- *Literature.* The related-work statements rest on two search interfaces, and many works found were read partly or
  at abstract level. Of the nearest works some were read in full text, mostly as preprints, and others only as
  abstracts, among them works on which the question of novelty depends. The statements about them are provisional.

# Related work

*Per-element power.* @liu2020joint solve ISAC beamforming with equal per-antenna power by a semidefinite relaxation
that they prove tight; the max-min beampattern-gain objective that we call illumination is used by @hua2023. For LEO
ISAC, @yin2022 impose equal per-feed power. The loss of a per-element limit against a total budget for a planar
line-of-sight array is a baseline of this paper, not a contribution.

*Amplifier non-linearity.* The Bussgang decomposition for arrays and the spatial structure of the distortion are
established [@demir2021; @mollen2018]: in line of sight the distortion of steered beams is itself beamformed,
towards a small set of directions. Distortion-aware precoding for communication uses polynomial models and
gradient methods [@aghdam2020]; for LEO satellites @you2022 use a third-order polynomial and @qureshi2026 a
modified Rapp model per antenna with a covariance series close to ours. In terrestrial ISAC, @zhang2026 design
distortion-aware beamformers with a third-order polynomial and compare with a distortion-unaware version;
@chukkapalli2025, read as an abstract only, maximise target illumination under SINDR constraints, and @salman2025
compare a distortion-aware with a distortion-unaware ISAC precoder for an additive distortion without an amplifier
curve. None of these,
as far as they were read, combines a saturating model, a per-element drive limit derived from an emission
requirement, and a certified bound on what amplifier awareness can gain.

*Dependence on the amplifier curve and on consumed power.* That a design which knows the distortion gains more when
the amplifier is less linear is published: @zhang2026 report it for a growing third-order coefficient, and
@liu2025sigmadelta (read in part, as a preprint) find that the advantage of their spatial sigma-delta precoding over
a backed-off precoder shrinks as the smoothness of a modified Rapp amplifier grows. Our Ku-band results point in the
same direction and claim nothing beyond that; in S band, where one layout was run, no such trend is seen
(Section 5.10). Advantages of distortion-aware linear precoding at equal consumed power or equal rate are reported by
@aghdam2020, @aghdam2021 (text read almost in full, without the figures) and @feys2025 (read in full as a preprint)
for terrestrial arrays and by @qureshi2026 for a LEO array. Our Ku-band case leaves little of the gain under a DC cap;
the discussion lists how the settings differ.

*Constant envelope.* Per-antenna constant-envelope precoding for many users is studied by @mohammed2013. The study
closest to our second question is @mollen2016: with a Rapp amplifier, a class-B consumption law and an emission limit
of $-45$ dB they find the consumed power of constant-envelope and linear precoding about equal in terrestrial massive
MIMO. Our limits (a leakage ratio of 24 dB in S band and 16 dB in Ku band, an emission mask and an error-vector
magnitude), geometry (line of sight, few users) and sensing objective differ; we did not reproduce their setting, so
our comparisons at equal DC power, in either meaning of Section 2.2, neither confirm nor contradict theirs.
Symbol-level and constant-envelope precoding have been proposed for satellite forward links [@spano2018; @tsinos2020]
(the former read as an abstract only; the latter, whose text was read in the author version, without the curves of
its figure, compares constant-envelope with linear MMSE precoding through a memoryless Saleh amplifier model at the
same 10 dB input back-off, by uncoded symbol error rate, without an emission limit and without sensing) and
constant-modulus waveforms for ISAC [@liu2021cm; @wu2025]. The two ISAC works, read as preprints in full text,
have no amplifier model and no back-off in their comparisons with other designs.

*Distortion as illumination.* @dong2026wcl point out for a single antenna that amplifier distortion known to
the sensing receiver is signal, not noise. Our illumination metric counts the whole output for that reason; the
results file lists the linear part of D2 and D3 separately.

# Conclusion

For a LEO direct-radiating array with a saturating amplifier per element and an adjacent-channel leakage ratio of at least 24 dB, the out-of-band emission mask and an error-vector magnitude of at most 17.5 % at every user, a distortion-unaware linear ISAC precoder with well-chosen back-off (D2) is within 2.14 dB of a certified bound for its signal family at all rates that both reach in the main case (the bound does not know the error-vector magnitude rule, which binds at some targets here, so the distance to it contains the cost of the rule), and an amplifier-aware precoder (D3) illuminates the sensing direction there at most 1.07 dB more than this distortion-unaware precoder at any rate they have in common. A better design may extend the rate range. In the main S-band case D3 − D2 is 1.06, 0.64, 0.20 and 0.01 dB at the SINDR targets −14.8, −2.8, 1.7 and 5.2 dB without a DC limit, where D3 draws up to 8 % more DC power, and 0.55, 0.20, 0.04 and 0.05 dB with the DC load held to at most 0.60, which both designs use fully. At −14.8 and −2.8 dB these are not differences at equal SINDR: D2 exceeds its target by 14.2 and 2.2 dB, under the cap by 13.8 and 1.8 dB.

In Ku band, with given amplifiers and no limit on the DC power, an amplifier-aware design gains 1.50, 1.32 and 1.14 dB over the best baseline at SINDR targets of 2.4, 4.4 and 5.9 dB (five-layout medians) and draws 23 to 46 % more DC power. At D2's DC load under a 0.60 cap (saturation: 1), 0.02, 0.00 and 0.00 dB remain (largest layout 0.11 dB). In short, at these Ku-band targets: given amplifiers and no DC limit: gain; at equal DC load with the main curve: none. At the lowest common rate (one layout) the cap leaves 0.43 dB, but D2 draws only 0.58; at that load 0.2 dB. With two softer curves this median gain without a DC limit is at least 1.61 dB; at equal DC load it is 0.04 to 0.22 dB with one and 0.06 to 0.71 dB with the other (single layouts −0.01 to 0.94 dB), which is assumed above its measured range; above 0.24 dB only where D2 exceeds its target by over 1 dB. Details: Sections “Second case: Ku band” and “Sensitivity to the amplifier curve”.

In the main S-band case constant-envelope transmission illuminates the sensing direction 0.9 dB more than the amplifier-aware precoder at the middle rate after pulse shaping; the ratio of the permitted output powers is 1.8 dB. At the low and middle rates of the main case the difference lies up to 1.31 dB below this ratio. The error-vector magnitude rule, which this ratio does not contain, binds at 11 of 11 points of D4 in the main case; this can contribute to the deviation. The rule binds at 6 of 11 points of D3 in the main case; this acts in the opposite direction. Under the DC cap the constant envelope gives 2.3 dB less at the middle rate; for resized amplifiers two estimates give −0.47 and −0.19 dB. In the main Ku-band case this difference (D4 − D3) is +0.40 dB at the lowest common rate and +0.73 dB in the middle, without a DC limit. In the main S-band case clipping and filtering comes within 1.53 dB of the constant envelope over the common rate range; in the 3 other S-band cases with the same leakage-ratio limit and reference saturation power for which this baseline was computed the constant envelope is +0.89 to +1.40 dB relative to it at the middle rate. The study is numerical, uses memoryless amplifier models and an illumination metric, and has not been checked against hardware.

# References {-}
