# 7. Limitations

The findings hold inside the following model, and each item could change them.

- *Design level.* D2, D3 and D4 are designed at one sample per symbol. Leakage ratio and mask enter as a
  per-element drive cap derived from a single-element signal; on the array signal they are measured, not
  constrained, and a reading can fall short of a rule (next item; Section 5.8 gives by how much). SINDR target and
  error-vector magnitude are enforced as measured on the pulse-shaped signal, through settings of the symbol-rate
  design that are adjusted per point with a limited number of designs; two designs at one target are therefore
  equal in SINDR to within the {{cal_window_db}} dB window of that calibration at best, and a design can exceed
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
  to {{amplitude_step_db}} dB of output power. Close to the end of its front a D4 point can lie 0.1 to 0.15 dB below
  what a design made directly at that target reaches (seen in the one case checked, in Ku band at 10.94 dB).
- *Fronts.* A front takes at each target the best admissible design among those stored for this and all higher
  targets. It depends on the targets that were computed, and it is a lower estimate of what the design family can
  do. The difference of two fronts is therefore an estimate and no bound.
- *Emission rules.* The limits are those of TS 38.108 for the LEO class: a leakage ratio of 24 dB in S band, specified
  for channels of 3 to 20 MHz (the main case uses 20 MHz), and of 16 dB in Ku band, specified for channels of 10 to 100
  MHz (the second case uses 100 MHz); the out-of-band emission mask; and an error-vector magnitude of {{evm_max}} %.
  For the error-vector magnitude the specification gives 17.5 % for QPSK, 12.5 % for 16QAM and 8 % for 64QAM. Unless
  stated otherwise the results are for the value of {{evm_max}} %. The fronts of D2, D3 and D4 in the two main cases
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
