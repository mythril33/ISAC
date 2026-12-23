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

Every element has the same memoryless amplifier $y = x\,G(|x|^2)$. We use the Rapp model,
$|y| = r / (1 + r^{2s})^{1/(2s)}$ for an input amplitude $r$, with smoothness $s = 2$ in the main case, $s = 3$
as a variant, and the soft limiter ($s \to \infty$) as the ideally predistorted amplifier. The mean input power
of element $n$, $p_n = \mathrm{E}|x_n|^2$, is its *drive*.

*Emission rules.* An amplifier may not be driven arbitrarily hard, because the distortion it creates falls
partly outside the channel. Three rules apply, all with values from the 3GPP specification for satellite
access nodes of the LEO class. They are checked on pulse-shaped signals (root-raised cosine, roll-off 0.25).
The occupied band, 1.25 symbol rates wide, fills the channel up to the guard bands of the 3GPP channel.

- *Adjacent-channel leakage ratio (ACLR).* The power in the occupied band must exceed the power in either
  adjacent channel by at least {{aclr_db}} dB. The adjacent channels are measured with filters as wide as the
  occupied band, centred one channel bandwidth away. Below, "leakage ratio" means this quantity.
- *Out-of-band emission mask.* The power density outside the channel must stay below a mask that falls with
  the offset from the channel edge.
- *Error-vector magnitude (EVM).* At every served user, what the transmitter adds that is no linear function
  of its symbol streams, taken after the matched filter and without receiver noise, must be at most
  {{evm_max}} % of the user's own signal. For a constant-envelope design, which has no streams, the reference is
  the user's own symbols, so interference between the users counts as well.

The first two rules concern a single element. They cap its drive, and the cap depends on the statistics of the
signal the element carries:

- a Gaussian signal, as produced by linear precoding of Gaussian streams, may have a mean drive of at most
  $p_\mathrm{g}$ ({{drive_db}} dB relative to the saturation input power for $s = 2$), at which it radiates
  $P_\mathrm{g} = {{p_g}}\,P_\mathrm{sat}$;
- a signal of constant envelope at the symbol instants may be driven harder, because its envelope after pulse
  shaping fluctuates much less; the design value of its output power, which takes the envelope as constant at
  all times, is $P_\mathrm{c} = a_\mathrm{out}^2 = {{p_c}}\,P_\mathrm{sat}$ ({{ce_obo_db}} dB of output back-off
  for $s = 2$). The mean output power of the pulse-shaped signal is lower (Section 5.1).

The ratio of the two design values is $P_\mathrm{c} / P_\mathrm{g} = {{ratio_db}}$ dB; the ratio of the mean
output powers of the pulse-shaped signals is given in Section 5.1. These numbers hold for the S-band case. The
third rule concerns the signal that a user receives. It does not cap the drive of an element but restricts the
designs (Section 3). We also report an idealised case without any emission rule, in which a drive of up to
10 dB above saturation is allowed.

*DC power.* We use the class-B law as a model: the supply current of an amplifier follows its output envelope,
so that $P_{\mathrm{dc},n} \propto \sqrt{P_\mathrm{sat}}\;\mathrm{E}|y_n|$. The *DC load* of a design is the mean
over the elements of $\mathrm{E}|y_n| / \sqrt{P_\mathrm{sat}}$; it is one when every element is saturated.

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

$R_k$ is achievable with Gaussian symbols by a receiver that treats distortion as noise. For linear precoding,
$\mathrm{SINDR}_k = |h_k^H B w_k|^2 / (h_k^H R_y h_k - |h_k^H B w_k|^2 + 1)$. The figure of merit on the
communication side is the minimum rate over the users.

## 2.5 Sensing metric

The sensing metric is the *illumination*

$$ G_s = \min_t\; a(u_t)^H R_y\, a(u_t), $$

reported relative to $N^2 P_\mathrm{sat}$, the value of one coherent beam with every element saturated. The
echo power at any sensing receiver and the power flux density at the target are proportional to it. No
detection or estimation performance is claimed: the study is about how much power the payload can put on a
direction while it serves its users. Designs optimise the illumination by the whole output, including the
distortion; the illumination by the linear part alone is reported next to it.

## 2.6 Evaluation after pulse shaping

Designs are made at one sample per symbol; D2, D3 and D4 are calibrated so that their pulse-shaped signals meet
the SINDR target and the error-vector magnitude rule (Section 3). Every operating point is evaluated a second
time at waveform level: the symbol block is upsampled by eight, shaped by the root-raised-cosine filter, passed
through the amplifiers and received through the matched filter. This gives the SINDR that is really achieved, the
illumination inside the channel, the leakage ratio of the total radiated signal and the DC load. Designs are
compared at the rate they achieve at this level.
