# 7. Limitations

The findings hold inside the following model, and each item could change them.

- *Design level.* D2, D3 and D4 are designed at one sample per symbol. Leakage ratio and mask enter as a
  per-element drive cap derived from a single-element signal; on the array signal they are measured, not
  constrained, and a reading can fall short of a rule (Section 5 gives by how much). SINDR target and error-vector magnitude are enforced as measured on the pulse-shaped signal,
  through settings of the symbol-rate design that are adjusted per point with a limited number of designs; two
  designs at one target are therefore equal in SINDR to within the {{cal_window_db}} dB window of that calibration
  at best, and a design can exceed its target by much more where the SINDR aim no longer sets it, as D2 does at
  low targets under the error-vector magnitude rule. Where D4 has to lower its
  amplitude, it is resolved to {{amplitude_step_db}} dB of output power. Only D2c is searched at waveform level. A
  constant-envelope design made at waveform level could do better than D4 as evaluated here.
- *Emission rules.* The limits are those of TS 38.108 for the LEO class: a leakage ratio of 24 dB, specified for
  channels of 3 to 20 MHz (the scenario uses 20 MHz), the out-of-band emission mask, and an error-vector
  magnitude of {{evm_max}} %. For the error-vector magnitude the specification gives 17.5 % for QPSK, 12.5 % for
  16QAM and 8 % for 64QAM. Our measurements approximate the 3GPP definitions. For this
  quantity the standard measures a CP-OFDM signal of a given modulation after its own equaliser;
  here the streams are Gaussian, there is a single carrier and the reference is a least-squares fit, so the
  number is a model of the rule and not a conformance value. For the constant-envelope design it includes
  interference between the users. Section 5.4 sweeps the leakage ratio.
- *Amplifier.* Memoryless and identical Rapp amplifiers without phase distortion; the smoothness values are
  not taken from a satellite amplifier. No predistortion model beyond the soft limiter. The class-B law for
  DC power is a textbook model without quiescent current or thermal limits.
- *Sensing.* Illumination of a known direction only. No receiver, clutter, range or Doppler processing, and
  no detection or estimation performance.
- *Signals.* Gaussian codebooks and a receiver that treats distortion as noise. Single-carrier pulse
  shaping, whereas the 3GPP downlink uses CP-OFDM, with which a constant envelope is not compatible. The
  constant-envelope design needs all symbols of a block in advance and one non-convex optimisation per block.
- *Optimisation.* D3 and D4 are stationary points of non-convex problems. For D3 the bound D1g limits what a
  better optimiser could gain; for D4 only D1c does. D2c is a search over design margin, clip
  level and drive, without a guarantee that it finds the best point.
- *Scenario.* Perfect channel knowledge, line of sight, one satellite, four users (two and seven in one
  variant each), one sensing direction. The mapping from 3GPP beam parameters to an array and the saturation
  power per element are assumptions.
- *Literature.* The related-work statements rest on two search interfaces; most works were read partly or at
  abstract level, and the nearest works have not yet been read in full.
