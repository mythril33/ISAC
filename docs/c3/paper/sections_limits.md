# 7. Limitations

The findings hold inside the following model, and each item could change them.

- *Design level.* D2, D3 and D4 are designed at one sample per symbol. The emission limit enters as a
  per-element drive cap derived from a single-element signal; on the array signal it is measured, not
  constrained. Only D2c is searched at waveform level. A constant-envelope design made at waveform level
  could do better than D4 as evaluated here.
- *Emission limit.* The limits are those of TS 38.108 for the LEO class: a leakage ratio of 24 dB, specified
  for channels of 3 to 20 MHz (the scenario uses 20 MHz), and the out-of-band emission mask. Our measurements
  approximate the 3GPP definitions of both. Section 5.4 sweeps the leakage ratio.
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
  abstract level by automated readers, and the nearest works have not yet been read in full by the authors.
