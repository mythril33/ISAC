# 7. Limitations

The findings hold inside the following model, and each item could change them.

- *Design level.* D2, D3 and D4 are designed at one sample per symbol. Leakage ratio and mask enter as a
  per-element drive cap derived from a single-element signal; on the array signal they are measured, not
  constrained, and a reading can fall short of a rule (Section 5.8 gives by how much). SINDR target and
  error-vector magnitude are enforced as measured on the pulse-shaped signal, through settings of the
  symbol-rate design that are adjusted per point with a limited number of designs; two designs at one target
  are therefore equal in SINDR to within the {{cal_window_db}} dB window of that calibration at best, and a
  design can exceed its target by much more where the SINDR aim no longer sets it, as D2 does at low targets
  under the error-vector magnitude rule. Where D4 has to lower its amplitude, it is resolved to
  {{amplitude_step_db}} dB of output power. Only D2c is searched at waveform level. A constant-envelope design
  made at waveform level could do better than D4 as evaluated here.
- *Fronts.* A front takes at each target the best admissible design among those stored for this and all higher
  targets. It depends on the targets that were computed, and it is a lower estimate of what the design family
  can do. The stored fronts come from one set of random symbols; how much D4 changes with another set is not
  part of the results.
- *Emission rules.* The limits are those of TS 38.108 for the LEO class: a leakage ratio of 24 dB in S band,
  specified for channels of 3 to 20 MHz (the main case uses 20 MHz), and of 16 dB in Ku band, specified for
  channels of 10 to 100 MHz (the second case uses 100 MHz); the out-of-band emission mask; and an error-vector
  magnitude of {{evm_max}} %. For the error-vector magnitude the specification gives 17.5 % for QPSK, 12.5 %
  for 16QAM and 8 % for 64QAM; the results are for one value only. Our measurements approximate the 3GPP
  definitions. For this quantity the standard measures a CP-OFDM signal of a given modulation after its own
  equaliser; here the streams are Gaussian, there is a single carrier and the reference is a least-squares fit,
  so the number is a model of the rule and not a conformance value. For the constant-envelope design it
  includes interference between the users. Section 5.4 sweeps the leakage ratio in S band.
- *Bounds.* D1c and D1g do not know the error-vector magnitude rule. Where it binds, in Ku band at most
  targets, their distance to a design contains the cost of the rule and is only a loose limit on what a better
  optimiser could gain.
- *Amplifier.* One model: memoryless and identical Rapp amplifiers without phase distortion; the smoothness
  values are not taken from a satellite amplifier. No predistortion model beyond the soft limiter. In Ku band
  the drive caps lie more than 9 dB above saturation, so that the results lean on the behaviour of the model
  deep in saturation. Nothing has been checked against a measured amplifier.
- *DC power.* The class-B law is a textbook model without quiescent current or thermal limits. Of the two
  meanings of equal DC power only the one with given amplifiers was designed for; for resized amplifiers there
  are two estimates, which disagree at high rates.
- *Sensing.* The results are about the illumination of a known direction only: no receiver, clutter, range or
  Doppler processing, and no detection or estimation performance. What a receiver can use also depends on how
  well its reference explains the waveform; this is the subject of the separate detection model (Section 2.5),
  whose comparison at equal user SINDR is not used here.
- *Signals.* Gaussian codebooks and a receiver that treats distortion as noise. Single-carrier pulse
  shaping, whereas the 3GPP downlink uses CP-OFDM, with which a constant envelope is not compatible. The
  constant-envelope design needs all symbols of a block in advance and one non-convex optimisation per block.
- *Optimisation.* D3 and D4 are stationary points of non-convex problems. For D3 the bound D1g limits what a
  better optimiser could gain; for D4 only D1c does. A target without a design means that none was found within
  the budget. D2c is a search over design margin, clip level and drive, without a guarantee that it finds the
  best point.
- *Scenario.* Perfect channel knowledge, line of sight, one satellite, four users (two and seven in one variant
  each), one sensing direction, one arrangement of users per case. The mapping from 3GPP beam parameters to an
  array and the saturation power per element are assumptions; in Ku band the array stands in for a satellite
  antenna of much higher gain. DC-power results are discussed for S band only.
- *Literature.* The related-work statements rest on two search interfaces; most works were read partly or at
  abstract level, and the nearest works have not yet been read in full.
