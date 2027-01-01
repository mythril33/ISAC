# 2. System model

## 2.1 Array, users and sensing directions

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

## 2.2 Amplifiers, emission rules and DC power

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
  adjacent channel by at least {{aclr_db}} dB in the S-band case and 16 dB in the Ku-band case. The adjacent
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
  {{evm_max}} % of the user's own signal. For a constant-envelope design, which has no streams, the reference is
  the user's own symbols, so interference between the users counts as well.

The first two rules cap the drive of an element. The caps are found once per case on long test signals of one
element, and they depend on the statistics of the signal. In the S-band case:

- a Gaussian signal, as produced by linear precoding of Gaussian streams, may have a mean drive of at most
  $p_\mathrm{g}$ ({{drive_db}} dB relative to the saturation input power for $s = 2$), at which it radiates
  $P_\mathrm{g} = {{p_g}}\,P_\mathrm{sat}$;
- a signal of constant envelope at the symbol instants may be driven harder, because its envelope after pulse
  shaping fluctuates much less; the design value of its output power, which takes the envelope as constant at
  all times, is $P_\mathrm{c} = a_\mathrm{out}^2 = {{p_c}}\,P_\mathrm{sat}$ ({{ce_obo_db}} dB of output back-off
  for $s = 2$). The mean output power of the pulse-shaped signal is lower (Section 5.1).

The ratio of the two design values is $P_\mathrm{c} / P_\mathrm{g} = {{ratio_db}}$ dB; the ratio of the mean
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

## 2.3 Linear precoding of Gaussian streams through the amplifiers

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

## 2.4 Communication metric

For every design the noise-free received signal of user $k$ is regressed on the user's own symbols,
$h_k^H y = c_k s_k + e_k$ with $\mathrm{E}[e_k s_k^*] = 0$, and

$$ \mathrm{SINDR}_k = \frac{|c_k|^2}{\mathrm{E}|e_k|^2 + 1}, \qquad R_k = \log_2 (1 + \mathrm{SINDR}_k). $$

$R_k$ is achievable with Gaussian symbols by a receiver that treats distortion as noise. The designs compared
in this paper use Gaussian user symbols; what a check with QPSK symbols gave is stated in Section 7. For linear precoding,
$\mathrm{SINDR}_k = |h_k^H B w_k|^2 / (h_k^H R_y h_k - |h_k^H B w_k|^2 + 1)$. The figure of merit on the
communication side is the minimum rate over the users.

## 2.5 Sensing metric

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

## 2.6 Evaluation after pulse shaping

Designs are made at one sample per symbol; D2, D3 and D4 are calibrated so that their pulse-shaped signals meet
the SINDR target and the error-vector magnitude rule (Section 3). Every operating point is evaluated a second
time at waveform level: the symbol block is upsampled by eight, shaped by the root-raised-cosine filter, passed
through the amplifiers and received through the matched filter. This gives the SINDR that is really achieved,
the illumination behind the matched filter ("in-band"), the leakage ratio and the margin to the emission mask
of the total radiated signal, the error-vector magnitude at every user and the DC load. Results are given at
both levels: at symbol rate, where the bounds apply, and after pulse shaping, where designs are compared at the
rate measured at this level.

## 2.7 The two cases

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
| Error-vector magnitude, at most | {{evm_max}} % | the same |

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
