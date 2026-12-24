# QPSK in place of Gaussian user symbols

The stored fronts draw Gaussian user symbols, while their limit on the error-vector magnitude (17.5 %) is the value TS 38.108 gives for QPSK. Here D4 is made again with QPSK symbols, and D2 and D3 are driven by QPSK streams. The question is whether a ground receiver that knows only the user data still does worse with D4 than with D3, and whether D4 keeps its advantage in illumination.

Targets are user SINDRs after pulse shaping. The detection ratio is the one of `results/c3/detection/DETECTION.md`, with the same receivers and link budget. A lead below 0.5 dB is not told apart there, and it is not here. Two further rules of that report are not applied to the counts over all combinations below. A design that measures more than 0.15 dB from the target is not ranked there; here it is counted, marked with ‡, and the number of combinations that would be ranked is given next to each count. The margin of that report grows where the difference of the two measured SINDRs times the local slope of the detection ratio exceeds 0.5 dB; here it is 0.5 dB throughout. At the levels and gains of the tables there that product is at most 0.33 dB between two ranked designs; it was not computed for the designs made here.

## Answer

Counts are over the combinations of target and seed. A design is ahead if it leads by 0.5 dB or more. In brackets: D3 minus D4, lowest to highest. The best variant of D3 is, for each receiver and target, the one with the largest detection ratio among the admissible ones that were tried for QPSK (see below). That favours D3 among them, but none of them is shown to be the best D3 for QPSK. A combination would be ranked if the detection report ranks both designs, that is if they measure at most 0.15 dB from the target and miss neither the target nor a rule by more than it allows.

**S band** (`s8_nadir_p2_k4`)

- Receiver with user data only, 0 dBi towards the satellite: at -14.79, 1.71 and 6.61 dB D3 loses its lead with QPSK, and D4 leads by the margin or more (+1.38 to +3.91 dB with Gaussian symbols, -1.27 to -0.54 dB with QPSK and the best variant).
  - Gaussian symbols: D3 ahead in 9, D4 ahead in 0 of 9 (+1.4 to +3.9 dB); all of them would be ranked.
  - QPSK symbols, stored D3: D3 ahead in 0, D4 ahead in 9 of 9 (-2.9 to -0.8 dB); 3 would be ranked: D3 ahead in 0, D4 ahead in 3 of 3 (-0.9 to -0.8 dB).
  - QPSK symbols, best variant of D3: D3 ahead in 0, D4 ahead in 9 of 9 (-1.3 to -0.5 dB); 3 would be ranked: D3 ahead in 0, D4 ahead in 3 of 3 (-0.7 to -0.6 dB).
  - QPSK symbols, best variant of D3 among those that would be ranked: D3 ahead in 0, D4 ahead in 9 of 9 (-1.5 to -0.6 dB).
- Receiver with user data only, 10 dBi towards the satellite: at 1.71 and 6.61 dB D3 stays ahead with QPSK (+7.54 to +8.43 dB with Gaussian symbols, +1.55 to +2.44 dB with QPSK and the best variant); at -14.79 dB the lead of D3 falls below the margin with QPSK (+6.24 to +6.97 dB with Gaussian symbols, -0.19 to +0.37 dB with QPSK and the best variant).
  - Gaussian symbols: D3 ahead in 9, D4 ahead in 0 of 9 (+6.2 to +8.4 dB); all of them would be ranked.
  - QPSK symbols, stored D3: D3 ahead in 9, D4 ahead in 0 of 9 (+0.5 to +1.8 dB); 3 would be ranked: D3 ahead in 3, D4 ahead in 0 of 3 (+1.4 to +1.8 dB).
  - QPSK symbols, best variant of D3: D3 ahead in 6, D4 ahead in 0, not told apart in 3 of 9 (-0.2 to +2.4 dB); 3 would be ranked: D3 ahead in 3, D4 ahead in 0 of 3 (+1.5 to +1.9 dB).
  - QPSK symbols, best variant of D3 among those that would be ranked: D3 ahead in 6, D4 ahead in 1, not told apart in 2 of 9 (-0.6 to +2.3 dB).
- At -14.79 and 1.71 dB the lead of D4 over the best variant at 0 dBi, 0.54 to 0.69 dB, is close to the margin of 0.5 dB. For this receiver one D4 design moves by up to 0.34 dB between sets of symbols (S band, Gaussian symbols, detection report). The firm statement there is that D3 does not lead, not that D4 does.
- With QPSK streams the stored D3 measures more than its target: 0.38 dB at 6.61 dB. This excess is illumination given away, so it is part of the deficit of the stored design there.
- Illumination of D4 minus that of D3 after pulse shaping (matched filter): -0.21 to +2.54 dB with Gaussian symbols, +1.33 to +3.79 dB with QPSK symbols and the stored D3, +0.84 to +2.14 dB with QPSK symbols and the variant of D3 that illuminates most. The median goes from +0.99 to +1.53 and +1.25 dB.
- Share of the D4 waveform in the sensing direction that the user data explain: 0.820 to 0.884 with Gaussian and 0.977 to 0.990 with QPSK symbols.

At -14.79 dB the stored D3 misses the target or the rule with QPSK streams (marked §), by the shortfall listed below; unchanged it is not one of the variants there, although it is in the counts of the stored design.

**Ku band** (`k8_vsat_p2_k4`)

- Receiver with user data only, 0 dBi towards the satellite: at -9.56 dB the lead of D3 falls below the margin with QPSK (+0.61 to +0.99 dB with Gaussian symbols, +0.32 to +0.49 dB with QPSK and the best variant); at 5.94 and 10.24 dB D3 has no lead with Gaussian symbols that could be lost (-1.31 to -0.49 dB; -0.67 to -0.54 dB with QPSK and the best variant).
  - Gaussian symbols: D3 ahead in 3, D4 ahead in 5, not told apart in 1 of 9 (-1.3 to +1.0 dB); all of them would be ranked.
  - QPSK symbols, stored D3: D3 ahead in 0, D4 ahead in 9 of 9 (-2.7 to -1.0 dB); 3 would be ranked: D3 ahead in 0, D4 ahead in 3 of 3 (-1.2 to -1.0 dB).
  - QPSK symbols, best variant of D3: D3 ahead in 0, D4 ahead in 6, not told apart in 3 of 9 (-0.7 to +0.5 dB); all of them would be ranked.
- Receiver with user data only, 10 dBi towards the satellite: at -9.56 dB the lead of D3 falls below the margin with QPSK (+0.63 to +1.01 dB with Gaussian symbols, +0.32 to +0.49 dB with QPSK and the best variant); at 5.94 and 10.24 dB D3 has no lead with Gaussian symbols that could be lost (-1.28 to -0.46 dB; -0.67 to -0.54 dB with QPSK and the best variant).
  - Gaussian symbols: D3 ahead in 3, D4 ahead in 4, not told apart in 2 of 9 (-1.3 to +1.0 dB); all of them would be ranked.
  - QPSK symbols, stored D3: D3 ahead in 0, D4 ahead in 9 of 9 (-2.6 to -1.0 dB); 3 would be ranked: D3 ahead in 0, D4 ahead in 3 of 3 (-1.2 to -1.0 dB).
  - QPSK symbols, best variant of D3: D3 ahead in 0, D4 ahead in 6, not told apart in 3 of 9 (-0.7 to +0.5 dB); all of them would be ranked.
- At 5.94 and 10.24 dB the lead of D4 over the best variant at 0 dBi, 0.54 to 0.67 dB, is close to the margin of 0.5 dB. For this receiver one D4 design moves by up to 0.34 dB between sets of symbols (S band, Gaussian symbols, detection report). The firm statement there is that D3 does not lead, not that D4 does.
- With QPSK streams the stored D3 measures more than its target: 0.39 dB at 5.94 dB, 1.30 dB at 10.24 dB. This excess is illumination given away, so it is part of the deficit of the stored design there.
- Illumination of D4 minus that of D3 after pulse shaping (matched filter): -0.59 to +2.01 dB with Gaussian symbols, +1.03 to +2.73 dB with QPSK symbols and the stored D3, -0.49 to +0.74 dB with QPSK symbols and the variant of D3 that illuminates most. The median goes from +1.01 to +1.65 and +0.52 dB.
- Share of the D4 waveform in the sensing direction that the user data explain: 0.829 to 0.886 with Gaussian and 0.978 to 0.991 with QPSK symbols.

The observation that led to this check was D3 minus D4 = +3.8 dB with Gaussian symbols and -1.6 dB with QPSK symbols in D4 only (S band, 1.71 dB, user data only, 0 dBi). The same comparison gives here +3.7 (+3.5 to +3.9) dB and -1.6 (-1.7 to -1.6) dB. With QPSK streams in D3 as well it is -0.8 (-0.9 to -0.8) dB, and with the best variant of D3 -0.6 (-0.7 to -0.6) dB.

D3 minus D4 by target, mean and range over the seeds [dB]. ‡: this D3 measures more than 0.15 dB from the target; §: it misses the target or a rule. The detection report ranks neither.

| Case | Target [dB] | Quantity | Gaussian symbols | QPSK, stored D3 | QPSK, D3 calibrated again | QPSK, best variant of D3 | QPSK, best variant that would be ranked |
|---|---|---|---|---|---|---|---|
| S band | -14.79 | detection ratio, user data only, 0 dBi | +3.6 (+3.4 to +3.9) | -0.9 (-0.9 to -0.8) § | -1.2 (-1.3 to -1.1) | -0.6 (-0.7 to -0.5) ‡ | -1.2 (-1.3 to -1.1) |
| S band | -14.79 | detection ratio, user data only, 10 dBi | +6.5 (+6.2 to +7.0) | +0.7 (+0.5 to +1.1) § | -0.4 (-0.6 to 0.0) | 0.0 (-0.2 to +0.4) ‡ | -0.4 (-0.6 to 0.0) |
| S band | -14.79 | illumination, matched | +0.1 (0.0 to +0.2) | -1.4 (-1.4 to -1.3) § | -1.5 (-1.5 to -1.5) | -0.9 (-0.9 to -0.8) ‡ | -1.5 (-1.5 to -1.5) |
| S band | 1.71 | detection ratio, user data only, 0 dBi | +3.7 (+3.5 to +3.9) | -0.8 (-0.9 to -0.8) | -0.7 (-0.8 to -0.7) | -0.6 (-0.7 to -0.6) | -0.6 (-0.7 to -0.6) |
| S band | 1.71 | detection ratio, user data only, 10 dBi | +8.1 (+7.9 to +8.4) | +1.6 (+1.4 to +1.8) | +1.7 (+1.5 to +1.9) | +1.7 (+1.5 to +1.9) | +1.7 (+1.5 to +1.9) |
| S band | 1.71 | illumination, matched | -1.0 (-1.0 to -0.9) | -1.5 (-1.6 to -1.5) | -1.4 (-1.5 to -1.4) | -1.2 (-1.3 to -1.2) ‡ | -1.3 (-1.3 to -1.2) |
| S band | 6.61 | detection ratio, user data only, 0 dBi | +1.5 (+1.4 to +1.6) | -2.9 (-2.9 to -2.9) ‡ | -1.4 (-1.5 to -1.4) | -1.3 (-1.3 to -1.3) ‡ | -1.4 (-1.5 to -1.4) |
| S band | 6.61 | detection ratio, user data only, 10 dBi | +7.8 (+7.5 to +8.0) | +0.9 (+0.8 to +0.9) ‡ | +2.3 (+2.2 to +2.3) | +2.4 (+2.4 to +2.4) ‡ | +2.3 (+2.2 to +2.3) |
| S band | 6.61 | illumination, matched | -2.5 (-2.5 to -2.4) | -3.8 (-3.8 to -3.8) ‡ | -2.3 (-2.3 to -2.3) | -2.1 (-2.1 to -2.1) ‡ | -2.3 (-2.3 to -2.3) |
| Ku band | -9.56 | detection ratio, user data only, 0 dBi | +0.8 (+0.6 to +1.0) | -1.1 (-1.2 to -1.0) | +0.3 (+0.2 to +0.4) ‡ | +0.4 (+0.3 to +0.5) | +0.4 (+0.3 to +0.5) |
| Ku band | -9.56 | detection ratio, user data only, 10 dBi | +0.8 (+0.6 to +1.0) | -1.1 (-1.2 to -1.0) | +0.3 (+0.2 to +0.4) ‡ | +0.4 (+0.3 to +0.5) | +0.4 (+0.3 to +0.5) |
| Ku band | -9.56 | illumination, matched | +0.4 (+0.3 to +0.6) | -1.1 (-1.2 to -1.0) | +0.3 (+0.2 to +0.4) ‡ | +0.4 (+0.3 to +0.5) | +0.4 (+0.3 to +0.5) |
| Ku band | 5.94 | detection ratio, user data only, 0 dBi | -0.6 (-0.7 to -0.5) | -1.6 (-1.7 to -1.6) ‡ | -0.7 (-0.7 to -0.7) | -0.6 (-0.6 to -0.5) | -0.6 (-0.6 to -0.5) |
| Ku band | 5.94 | detection ratio, user data only, 10 dBi | -0.5 (-0.6 to -0.5) | -1.6 (-1.7 to -1.6) ‡ | -0.7 (-0.7 to -0.7) | -0.6 (-0.6 to -0.5) | -0.6 (-0.6 to -0.5) |
| Ku band | 5.94 | illumination, matched | -1.0 (-1.1 to -1.0) | -1.6 (-1.7 to -1.6) ‡ | -0.7 (-0.7 to -0.7) | -0.5 (-0.5 to -0.5) | -0.5 (-0.5 to -0.5) |
| Ku band | 10.24 | detection ratio, user data only, 0 dBi | -1.3 (-1.3 to -1.2) | -2.6 (-2.7 to -2.6) ‡ | -0.7 (-0.7 to -0.7) | -0.7 (-0.7 to -0.6) | -0.7 (-0.7 to -0.6) |
| Ku band | 10.24 | detection ratio, user data only, 10 dBi | -1.3 (-1.3 to -1.2) | -2.6 (-2.6 to -2.6) ‡ | -0.7 (-0.7 to -0.7) | -0.7 (-0.7 to -0.6) | -0.7 (-0.7 to -0.6) |
| Ku band | 10.24 | illumination, matched | -2.0 (-2.0 to -1.9) | -2.7 (-2.7 to -2.7) ‡ | -0.7 (-0.8 to -0.7) | -0.7 (-0.7 to -0.7) | -0.7 (-0.7 to -0.7) |

## What was computed

- **D4.** `satisac.study.point`, the function behind the stored fronts, with the same aim, rules, amplitude ladder, calibration and starting precoder, and 3 × 256 symbols. Three things differ with QPSK. All streams of the starting precoder, its sensing streams included, are QPSK. The streams of a block are not made exactly orthogonal, because that would change the alphabet; the table has a control for this. The amplitude caps still come from the test signal of the study, a constant envelope with uniform phases.
- **D2 and D3.** The precoders are made again as for the stored fronts (they are not stored) and driven by streams of either alphabet; these precoders are not calibrated again. In a second run the same search and calibration measure a QPSK block instead of the Gaussian one (marked calibrated again); the model inside the designs and the drive cap per element stay those for Gaussian signals. At Ku band 5.94 dB this calibration alternated between designs above the error-vector rule and designs below the SINDR target and left D3 without one of its own; there it was repeated without the step that raises the limit of a design far below the rule. Where this calibration was repeated, or ended further above the target than the detection report ranks, D3 was searched once more for QPSK (marked searched again) over 8 limits of the error-vector magnitude of the design, and of the admissible designs the one that illuminates most was kept. First seed, against the design calibrated again: Ku band -9.56 dB (error-vector magnitude 17.4 instead of 16.1 %, SINDR +0.00 instead of +0.24 dB from the target, illumination after pulse shaping +0.10 dB); Ku band 5.94 dB (error-vector magnitude 17.3 instead of 12.9 %, SINDR +0.02 instead of +0.03 dB from the target, illumination after pulse shaping +0.19 dB). Leakage ratio, mask margin and detection values are read on a block of 2048 symbols per seed, as in the study; SINDR and error-vector magnitude on a block of 16384 symbols, which here is not normalised (neither alphabet).
- **Largest common drive.** For the linear designs the drive of all elements is changed together up to the point where a rule or the SINDR target, measured on the 16384-symbol block of the first seed, stops it. The cap per element, which the study takes from a Gaussian test signal, is not applied here, so this is an upper estimate of what a new calibration of the drive alone could gain, for both alphabets. Changes up to 6 dB are searched; where nothing stops the drive below that, the value is a lower limit and is marked ≥.
- **Variants of D3 for QPSK.** The stored precoder, the one calibrated again and, where there is one, the one searched again, each as it is and at its largest common drive; a variant counts if it meets the target and the rule on the block of the first seed. These are the designs that were tried, not a search for the best D3 for QPSK.
- **Seeds.** 20261222, 20261301, 20261302; the first is the stored one. A seed draws the symbols of D4 and the blocks on which the linear designs are read. The precoders of D2 and D3 are those of the stored seed.
- **Admissible** means that the SINDR target and the error-vector rule are met as measured. The leakage ratio and the mask are enforced by the drive caps, and the readings of the short blocks are listed, as in the study.

## Control: Gaussian symbols and the stored seed

The same route with Gaussian symbols reproduces the stored illuminations and detection ratios within the accepted 0.05 dB. Largest deviation of an illumination and of a detection ratio: D4 1.3e-05 and 1.3e-05 dB; D2 5.9e-06 and 6.1e-06 dB; D3 1.0e-05 and 1.0e-05 dB.

| Case | Target [dB] | Design | Illumination, symbol rate [dB] | Illumination, matched [dB] | SINDR [dB] | EVM [% points] | Share explained by data | Detection ratio, data only, 0 dBi [dB] |
|---|---|---|---|---|---|---|---|---|
| S band | -14.79 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +8.2e-08 | -3.8e-06 |
| S band | -14.79 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +2.2e-08 | +4.6e-06 |
| S band | -14.79 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -1.4e-08 | -4.0e-06 |
| S band | 1.71 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.1e-07 | +7.5e-08 |
| S band | 1.71 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.6e-08 | +6.1e-06 |
| S band | 1.71 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +1.3e-09 | -1.0e-05 |
| S band | 6.61 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.2e-07 | -2.7e-06 |
| S band | 6.61 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.6e-08 | -3.4e-06 |
| S band | 6.61 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.0e-08 | -1.7e-06 |
| Ku band | -9.56 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.8e-07 | +9.9e-07 |
| Ku band | -9.56 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.9e-09 | -5.1e-06 |
| Ku band | -9.56 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.6e-08 | -6.6e-07 |
| Ku band | 5.94 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +3.3e-07 | +9.8e-06 |
| Ku band | 5.94 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -7.1e-10 | -2.5e-07 |
| Ku band | 5.94 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.6e-08 | +8.2e-06 |
| Ku band | 10.24 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -1.7e-07 | +1.2e-05 |
| Ku band | 10.24 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -8.1e-09 | -1.4e-06 |
| Ku band | 10.24 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.7e-08 | -3.3e-07 |

D4 with Gaussian streams that are not made orthogonal, against the control (one seed each): S band, 1.71 dB: illumination -0.03 dB, explained share 0.848 instead of 0.854, detection ratio at 0 dBi -0.15 dB; Ku band, 5.94 dB: illumination -0.07 dB, explained share 0.854 instead of 0.859, detection ratio at 0 dBi -0.10 dB. QPSK symbols change that detection ratio by +1.76 to +5.44 dB with the same seed. Dropping the orthogonality moves it the other way, so it does not explain the difference between the alphabets.

## D4, every design

| Case | Target [dB] | Symbols | Seed | Admissible | Amplitude factor | SINDR [dB] | EVM [%] | Leakage ratio [dB] | Mask margin [dB] | Illumination, symbol rate [dB] | after pulse shaping, all frequencies [dB] | after pulse shaping, matched [dB] | Share explained by user data |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S band | -14.79 | Gaussian | 20261222 | yes | 0.95 | -14.76 | 17.2 | 25.79 | 8.92 | -3.17 | -3.58 | -3.61 | 0.869 |
| S band | -14.79 | Gaussian | 20261301 | yes | 0.95 | -14.78 | 17.2 | 25.72 | 7.76 | -3.00 | -3.42 | -3.45 | 0.873 |
| S band | -14.79 | Gaussian | 20261302 | yes | 0.975 | -14.75 | 17.5 | 25.06 | 7.59 | -2.84 | -3.24 | -3.27 | 0.884 |
| S band | -14.79 | QPSK | 20261222 | yes | 1 | -14.75 | 17.4 | 23.78 | 6.03 | -1.01 | -1.44 | -1.49 | 0.988 |
| S band | -14.79 | QPSK | 20261301 | yes | 1 | -14.75 | 17.2 | 24.26 | 6.35 | -1.01 | -1.39 | -1.44 | 0.990 |
| S band | -14.79 | QPSK | 20261302 | yes | 1 | -14.75 | 17.2 | 24.37 | 7.16 | -1.01 | -1.38 | -1.43 | 0.989 |
| S band | 1.71 | Gaussian | 20261222 | yes | 1 | 1.75 | 17.2 | 23.96 | 7.03 | -2.97 | -3.41 | -3.44 | 0.854 |
| S band | 1.71 | Gaussian | 20261301 | yes | 1 | 1.75 | 17.2 | 23.97 | 6.12 | -2.87 | -3.32 | -3.35 | 0.862 |
| S band | 1.71 | Gaussian | 20261302 | yes | 1 | 1.75 | 17.2 | 24.04 | 7.04 | -2.83 | -3.25 | -3.28 | 0.866 |
| S band | 1.71 | QPSK | 20261222 | yes | 1 | 1.75 | 17.5 | 23.87 | 6.73 | -2.12 | -2.57 | -2.61 | 0.985 |
| S band | 1.71 | QPSK | 20261301 | yes | 1 | 1.75 | 17.4 | 24.13 | 6.64 | -2.13 | -2.54 | -2.57 | 0.986 |
| S band | 1.71 | QPSK | 20261302 | yes | 1 | 1.75 | 17.4 | 24.15 | 7.14 | -2.12 | -2.53 | -2.56 | 0.986 |
| S band | 1.71 | Gaussian, not orthogonal | 20261222 | yes | 1 | 1.75 | 17.2 | 23.95 | 7.27 | -3.00 | -3.45 | -3.48 | 0.848 |
| S band | 6.61 | Gaussian | 20261222 | yes | 1 | 6.65 | 17.2 | 24.00 | 7.17 | -6.43 | -6.88 | -6.90 | 0.820 |
| S band | 6.61 | Gaussian | 20261301 | yes | 1 | 6.65 | 17.2 | 23.98 | 6.79 | -6.32 | -6.77 | -6.80 | 0.832 |
| S band | 6.61 | Gaussian | 20261302 | yes | 1 | 6.63 | 17.1 | 24.05 | 7.31 | -6.50 | -6.94 | -6.96 | 0.822 |
| S band | 6.61 | QPSK | 20261222 | yes | 1 | 6.65 | 17.2 | 24.01 | 6.92 | -5.05 | -5.50 | -5.53 | 0.977 |
| S band | 6.61 | QPSK | 20261301 | yes | 1 | 6.65 | 17.2 | 24.08 | 6.99 | -5.02 | -5.45 | -5.47 | 0.977 |
| S band | 6.61 | QPSK | 20261302 | yes | 1 | 6.65 | 17.2 | 24.02 | 7.09 | -5.02 | -5.45 | -5.47 | 0.977 |
| Ku band | -9.56 | Gaussian | 20261222 | yes | 0.9 | -9.52 | 17.0 | 23.66 | 7.13 | -3.15 | -3.56 | -3.61 | 0.874 |
| Ku band | -9.56 | Gaussian | 20261301 | yes | 0.875 | -9.53 | 17.0 | 24.64 | 5.78 | -2.87 | -3.30 | -3.33 | 0.873 |
| Ku band | -9.56 | Gaussian | 20261302 | yes | 0.9 | -9.53 | 17.4 | 23.91 | 6.29 | -2.77 | -3.17 | -3.21 | 0.886 |
| Ku band | -9.56 | QPSK | 20261222 | yes | 0.95 | -9.52 | 17.4 | 21.32 | 3.13 | -0.60 | -1.01 | -1.09 | 0.991 |
| Ku band | -9.56 | QPSK | 20261301 | yes | 0.925 | -9.52 | 17.2 | 22.94 | 5.79 | -0.83 | -1.21 | -1.26 | 0.991 |
| Ku band | -9.56 | QPSK | 20261302 | yes | 0.925 | -9.52 | 17.2 | 23.07 | 5.81 | -0.82 | -1.19 | -1.25 | 0.990 |
| Ku band | 5.94 | Gaussian | 20261222 | yes | 1 | 5.98 | 17.3 | 17.57 | -0.29 | -2.33 | -2.57 | -2.68 | 0.859 |
| Ku band | 5.94 | Gaussian | 20261301 | yes | 1 | 5.95 | 17.2 | 17.66 | -1.63 | -2.23 | -2.48 | -2.59 | 0.859 |
| Ku band | 5.94 | Gaussian | 20261302 | yes | 1 | 5.98 | 17.2 | 17.78 | -0.86 | -2.17 | -2.41 | -2.51 | 0.871 |
| Ku band | 5.94 | QPSK | 20261222 | yes | 1 | 5.98 | 17.5 | 17.62 | -0.77 | -1.15 | -1.41 | -1.53 | 0.990 |
| Ku band | 5.94 | QPSK | 20261301 | yes | 1 | 5.98 | 17.1 | 17.83 | -0.24 | -1.17 | -1.39 | -1.50 | 0.991 |
| Ku band | 5.94 | QPSK | 20261302 | yes | 1 | 5.98 | 17.1 | 17.86 | -0.13 | -1.18 | -1.39 | -1.50 | 0.991 |
| Ku band | 5.94 | Gaussian, not orthogonal | 20261222 | yes | 1 | 5.99 | 17.1 | 17.61 | -0.06 | -2.40 | -2.64 | -2.75 | 0.854 |
| Ku band | 10.24 | Gaussian | 20261222 | yes | 1 | 10.28 | 17.2 | 17.65 | -0.20 | -3.95 | -4.22 | -4.31 | 0.829 |
| Ku band | 10.24 | Gaussian | 20261301 | yes | 1 | 10.28 | 17.2 | 17.71 | -0.95 | -3.89 | -4.17 | -4.26 | 0.840 |
| Ku band | 10.24 | Gaussian | 20261302 | yes | 1 | 10.28 | 17.2 | 17.75 | -0.48 | -3.94 | -4.19 | -4.28 | 0.838 |
| Ku band | 10.24 | QPSK | 20261222 | yes | 1 | 10.28 | 17.2 | 17.72 | -0.36 | -3.03 | -3.31 | -3.41 | 0.978 |
| Ku band | 10.24 | QPSK | 20261301 | yes | 1 | 10.28 | 17.2 | 17.80 | -0.12 | -3.02 | -3.27 | -3.35 | 0.978 |
| Ku band | 10.24 | QPSK | 20261302 | yes | 1 | 10.28 | 17.2 | 17.72 | -0.12 | -3.03 | -3.27 | -3.35 | 0.978 |

Gaussian symbols: 18 of 18 searches end with an admissible design. Readings of the leakage ratio and the mask: leakage ratio short in 3, by up to 0.04 dB; mask short in 6, by up to 1.63 dB; removing the largest one would cost 0.23 dB of output power, estimated as in the detection report.

QPSK symbols: 18 of 18 searches end with an admissible design. Readings of the leakage ratio and the mask: leakage ratio short in 2, by up to 0.22 dB; mask short in 6, by up to 0.77 dB; removing the largest one would cost 0.11 dB of output power, estimated as in the detection report.

## D2 and D3 with either alphabet

Mean and range over the seeds. Leakage ratio and mask margin are those of the long block. Admissible: in how many of the blocks the SINDR target and the error-vector rule are met; the calibration ends close to both, so that the blocks scatter around them. Unless named otherwise, the precoders are those of the stored fronts. ‡ marks a design that measures more than 0.15 dB from the target, § one that misses the target or a rule on the block of the first seed (Gaussian: the stored record).

| Case | Target [dB] | Design | Symbols | Admissible | SINDR [dB] | EVM [%] | Leakage ratio [dB] | Mask margin [dB] | Illumination, symbol rate [dB] | after pulse shaping, all frequencies [dB] | after pulse shaping, matched [dB] | Share explained by user data |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S band | -14.79 | D2 | Gaussian | 2 of 3 | -0.68 (-0.69 to -0.67) ‡ | 17.48 (17.26 to 17.78) | 25.58 (25.47 to 25.65) | 12.49 (12.42 to 12.62) | -4.35 (-4.36 to -4.34) | -4.34 (-4.39 to -4.26) | -4.37 (-4.42 to -4.30) | 0.984 (0.984 to 0.984) |
| S band | -14.79 | D2 | QPSK | 3 of 3 | -0.70 (-0.71 to -0.69) ‡ | 15.52 (15.47 to 15.57) | 26.80 (26.72 to 26.87) | 13.19 (13.13 to 13.25) | -4.05 (-4.05 to -4.04) | -4.13 (-4.22 to -4.06) | -4.15 (-4.24 to -4.08) | 0.994 (0.994 to 0.995) |
| S band | -14.79 | D2 | QPSK, calibrated again | 3 of 3 | -1.15 (-1.16 to -1.14) ‡ | 17.17 (17.11 to 17.22) | 26.20 (26.12 to 26.26) | 12.57 (12.53 to 12.64) | -3.75 (-3.76 to -3.74) | -3.84 (-3.92 to -3.77) | -3.86 (-3.95 to -3.80) | 0.993 (0.993 to 0.993) |
| S band | -14.79 | D3 | Gaussian | 2 of 3 | -14.78 (-14.79 to -14.78) | 17.46 (17.29 to 17.75) | 24.12 (24.00 to 24.25) | 10.91 (10.75 to 11.03) | -3.29 (-3.29 to -3.27) | -3.28 (-3.35 to -3.23) | -3.33 (-3.40 to -3.29) | 0.972 (0.970 to 0.973) |
| S band | -14.79 | D3 | QPSK | 0 of 3 | -14.82 (-14.82 to -14.81) § | 14.40 (14.32 to 14.46) | 26.56 (26.47 to 26.64) | 12.25 (12.20 to 12.27) | -2.58 (-2.58 to -2.57) | -2.78 (-2.83 to -2.74) | -2.81 (-2.85 to -2.77) | 0.993 (0.993 to 0.993) |
| S band | -14.79 | D3 | QPSK, calibrated again | 3 of 3 | -14.73 (-14.74 to -14.73) | 17.41 (17.34 to 17.47) | 25.61 (25.50 to 25.69) | 11.65 (11.61 to 11.70) | -2.77 (-2.78 to -2.77) | -2.91 (-2.97 to -2.85) | -2.94 (-3.00 to -2.89) | 0.990 (0.989 to 0.990) |
| S band | 1.71 | D2 | Gaussian | 2 of 3 | 1.88 (1.88 to 1.89) ‡ | 17.38 (17.15 to 17.71) | 24.56 (24.46 to 24.62) | 11.54 (11.49 to 11.65) | -4.51 (-4.51 to -4.49) | -4.49 (-4.53 to -4.42) | -4.52 (-4.57 to -4.46) | 0.984 (0.983 to 0.984) |
| S band | 1.71 | D2 | QPSK | 3 of 3 | 1.91 (1.89 to 1.91) ‡ | 14.80 (14.75 to 14.85) | 25.54 (25.47 to 25.59) | 12.03 (11.98 to 12.09) | -4.16 (-4.17 to -4.16) | -4.26 (-4.34 to -4.18) | -4.28 (-4.36 to -4.20) | 0.995 (0.995 to 0.995) |
| S band | 1.71 | D2 | QPSK, calibrated again | 3 of 3 | 1.74 (1.72 to 1.75) | 16.45 (16.39 to 16.51) | 24.93 (24.86 to 24.99) | 11.41 (11.37 to 11.47) | -3.87 (-3.88 to -3.86) | -3.97 (-4.05 to -3.90) | -3.99 (-4.07 to -3.92) | 0.994 (0.994 to 0.994) |
| S band | 1.71 | D3 | Gaussian | 0 of 3 | 1.68 (1.67 to 1.69) | 17.44 (17.30 to 17.66) | 24.05 (23.96 to 24.10) | 11.02 (10.95 to 11.13) | -4.31 (-4.31 to -4.29) | -4.30 (-4.34 to -4.23) | -4.33 (-4.38 to -4.27) | 0.981 (0.980 to 0.981) |
| S band | 1.71 | D3 | QPSK | 3 of 3 | 1.72 (1.71 to 1.73) | 14.91 (14.84 to 14.95) | 24.91 (24.84 to 24.96) | 11.40 (11.37 to 11.44) | -3.98 (-3.99 to -3.98) | -4.07 (-4.15 to -4.00) | -4.10 (-4.18 to -4.03) | 0.994 (0.993 to 0.994) |
| S band | 1.71 | D3 | QPSK, calibrated again | 3 of 3 | 1.74 (1.72 to 1.75) | 16.54 (16.47 to 16.59) | 24.92 (24.86 to 24.98) | 11.41 (11.37 to 11.46) | -3.87 (-3.88 to -3.86) | -3.96 (-4.04 to -3.89) | -3.99 (-4.07 to -3.92) | 0.994 (0.994 to 0.994) |
| S band | 6.61 | D2 | Gaussian | 3 of 3 | 6.62 (6.61 to 6.65) | 11.25 (11.20 to 11.31) | 24.06 (24.03 to 24.08) | 11.16 (11.09 to 11.21) | -9.53 (-9.55 to -9.51) | -9.48 (-9.58 to -9.38) | -9.50 (-9.61 to -9.40) | 0.987 (0.987 to 0.988) |
| S band | 6.61 | D2 | QPSK | 3 of 3 | 6.98 (6.98 to 6.99) ‡ | 4.96 (4.93 to 5.00) | 24.54 (24.52 to 24.56) | 11.36 (11.34 to 11.38) | -9.36 (-9.36 to -9.36) | -9.41 (-9.44 to -9.38) | -9.42 (-9.45 to -9.39) | 0.998 (0.998 to 0.998) |
| S band | 6.61 | D2 | QPSK, calibrated again | 3 of 3 | 6.65 (6.64 to 6.65) | 4.97 (4.95 to 5.01) | 24.56 (24.54 to 24.57) | 11.36 (11.34 to 11.38) | -7.73 (-7.73 to -7.72) | -7.79 (-7.83 to -7.75) | -7.80 (-7.84 to -7.76) | 0.998 (0.998 to 0.998) |
| S band | 6.61 | D3 | Gaussian | 1 of 3 | 6.61 (6.60 to 6.62) | 11.20 (11.15 to 11.27) | 24.06 (24.03 to 24.08) | 11.16 (11.09 to 11.21) | -9.37 (-9.38 to -9.35) | -9.32 (-9.42 to -9.21) | -9.34 (-9.44 to -9.24) | 0.987 (0.987 to 0.988) |
| S band | 6.61 | D3 | QPSK | 3 of 3 | 7.00 (6.99 to 7.00) ‡ | 4.81 (4.79 to 4.85) | 24.54 (24.52 to 24.56) | 11.35 (11.34 to 11.37) | -9.20 (-9.20 to -9.19) | -9.24 (-9.27 to -9.21) | -9.26 (-9.29 to -9.23) | 0.998 (0.998 to 0.998) |
| S band | 6.61 | D3 | QPSK, calibrated again | 3 of 3 | 6.66 (6.66 to 6.67) | 4.86 (4.84 to 4.90) | 24.56 (24.53 to 24.57) | 11.36 (11.34 to 11.38) | -7.72 (-7.72 to -7.72) | -7.78 (-7.82 to -7.74) | -7.79 (-7.83 to -7.75) | 0.998 (0.998 to 0.998) |
| Ku band | -9.56 | D2 | Gaussian | 2 of 3 | 0.27 (0.27 to 0.28) ‡ | 17.34 (17.13 to 17.65) | 25.70 (25.57 to 25.78) | 12.74 (12.62 to 12.90) | -4.27 (-4.28 to -4.26) | -4.26 (-4.31 to -4.18) | -4.29 (-4.34 to -4.21) | 0.984 (0.984 to 0.985) |
| Ku band | -9.56 | D2 | QPSK | 3 of 3 | 0.25 (0.23 to 0.26) ‡ | 15.31 (15.26 to 15.37) | 27.37 (27.27 to 27.43) | 13.73 (13.64 to 13.81) | -3.96 (-3.96 to -3.95) | -4.05 (-4.13 to -3.97) | -4.07 (-4.15 to -3.99) | 0.994 (0.994 to 0.995) |
| Ku band | -9.56 | D2 | QPSK, calibrated again | 3 of 3 | -0.15 (-0.16 to -0.14) ‡ | 17.39 (17.32 to 17.45) | 26.39 (26.30 to 26.45) | 12.76 (12.68 to 12.84) | -3.62 (-3.62 to -3.61) | -3.71 (-3.79 to -3.64) | -3.73 (-3.82 to -3.67) | 0.993 (0.993 to 0.993) |
| Ku band | -9.56 | D3 | Gaussian | 1 of 3 | -9.59 (-9.60 to -9.56) | 17.14 (17.01 to 17.25) | 19.18 (19.13 to 19.29) | 5.99 (5.90 to 6.05) | -2.87 (-2.88 to -2.86) | -2.86 (-2.92 to -2.81) | -2.95 (-3.02 to -2.90) | 0.954 (0.952 to 0.956) |
| Ku band | -9.56 | D3 | QPSK | 3 of 3 | -9.49 (-9.50 to -9.49) | 8.20 (8.18 to 8.21) | 21.29 (21.24 to 21.32) | 3.53 (3.45 to 3.67) | -1.97 (-1.97 to -1.97) | -2.25 (-2.26 to -2.25) | -2.30 (-2.31 to -2.29) | 0.995 (0.994 to 0.995) |
| Ku band | -9.56 | D3 | QPSK, calibrated again | 3 of 3 | -9.32 (-9.32 to -9.31) ‡ | 16.06 (16.01 to 16.09) | 19.13 (19.07 to 19.17) | 1.35 (1.27 to 1.49) | -0.48 (-0.48 to -0.48) | -0.75 (-0.76 to -0.75) | -0.87 (-0.87 to -0.86) | 0.989 (0.989 to 0.989) |
| Ku band | -9.56 | D3 | QPSK, searched again | 3 of 3 | -9.56 (-9.57 to -9.56) | 17.39 (17.31 to 17.43) | 18.75 (18.69 to 18.79) | 0.92 (0.84 to 1.06) | -0.39 (-0.39 to -0.39) | -0.64 (-0.65 to -0.64) | -0.77 (-0.77 to -0.76) | 0.988 (0.987 to 0.988) |
| Ku band | 5.94 | D2 | Gaussian | 2 of 3 | 5.94 (5.92 to 5.95) | 17.20 (17.03 to 17.45) | 23.92 (23.82 to 23.98) | 11.09 (11.02 to 11.18) | -4.54 (-4.55 to -4.52) | -4.52 (-4.58 to -4.47) | -4.55 (-4.61 to -4.50) | 0.984 (0.982 to 0.985) |
| Ku band | 5.94 | D2 | QPSK | 3 of 3 | 6.12 (6.11 to 6.13) ‡ | 12.68 (12.63 to 12.72) | 25.24 (25.18 to 25.28) | 11.81 (11.78 to 11.86) | -4.06 (-4.06 to -4.05) | -4.19 (-4.25 to -4.13) | -4.20 (-4.27 to -4.14) | 0.997 (0.996 to 0.997) |
| Ku band | 5.94 | D2 | QPSK, calibrated again | 3 of 3 | 6.00 (5.99 to 6.01) | 17.00 (16.91 to 17.06) | 23.08 (23.02 to 23.12) | 9.62 (9.55 to 9.68) | -3.17 (-3.17 to -3.16) | -3.32 (-3.38 to -3.27) | -3.35 (-3.41 to -3.30) | 0.994 (0.994 to 0.994) |
| Ku band | 5.94 | D3 | Gaussian | 2 of 3 | 5.93 (5.92 to 5.94) | 17.37 (17.21 to 17.56) | 18.80 (18.76 to 18.88) | 5.79 (5.68 to 5.89) | -3.54 (-3.55 to -3.52) | -3.52 (-3.59 to -3.47) | -3.61 (-3.68 to -3.56) | 0.958 (0.956 to 0.960) |
| Ku band | 5.94 | D3 | QPSK | 3 of 3 | 6.33 (6.33 to 6.33) ‡ | 8.68 (8.67 to 8.70) | 19.91 (19.88 to 19.93) | 3.71 (3.63 to 3.82) | -2.90 (-2.91 to -2.90) | -3.10 (-3.13 to -3.08) | -3.15 (-3.18 to -3.13) | 0.994 (0.993 to 0.994) |
| Ku band | 5.94 | D3 | QPSK, calibrated again | 3 of 3 | 5.97 (5.96 to 5.97) | 12.84 (12.79 to 12.89) | 18.14 (18.11 to 18.16) | 2.13 (2.04 to 2.24) | -1.95 (-1.96 to -1.95) | -2.15 (-2.17 to -2.13) | -2.23 (-2.25 to -2.21) | 0.990 (0.989 to 0.990) |
| Ku band | 5.94 | D3 | QPSK, searched again | 3 of 3 | 5.97 (5.95 to 5.98) | 17.27 (17.19 to 17.34) | 17.10 (17.07 to 17.11) | 1.93 (1.83 to 2.04) | -1.77 (-1.77 to -1.77) | -1.93 (-1.95 to -1.90) | -2.04 (-2.06 to -2.01) | 0.982 (0.982 to 0.983) |
| Ku band | 10.24 | D2 | Gaussian | 3 of 3 | 10.25 (10.25 to 10.25) | 17.16 (17.06 to 17.21) | 19.76 (19.73 to 19.78) | 6.99 (6.96 to 7.03) | -6.24 (-6.25 to -6.22) | -6.19 (-6.27 to -6.10) | -6.24 (-6.33 to -6.15) | 0.975 (0.974 to 0.976) |
| Ku band | 10.24 | D2 | QPSK | 3 of 3 | 11.49 (11.49 to 11.50) ‡ | 8.34 (8.32 to 8.38) | 20.00 (19.99 to 20.01) | 6.95 (6.92 to 6.97) | -5.97 (-5.98 to -5.97) | -6.04 (-6.08 to -6.01) | -6.07 (-6.11 to -6.04) | 0.995 (0.995 to 0.996) |
| Ku band | 10.24 | D2 | QPSK, calibrated again | 3 of 3 | 10.90 (10.89 to 10.90) ‡ | 10.12 (10.10 to 10.15) | 19.34 (19.33 to 19.35) | 6.24 (6.23 to 6.26) | -4.80 (-4.80 to -4.80) | -4.90 (-4.95 to -4.86) | -4.94 (-4.98 to -4.90) | 0.995 (0.995 to 0.995) |
| Ku band | 10.24 | D3 | Gaussian | 2 of 3 | 10.26 (10.22 to 10.29) | 17.15 (17.03 to 17.21) | 19.48 (19.46 to 19.50) | 6.71 (6.69 to 6.75) | -6.23 (-6.25 to -6.21) | -6.18 (-6.27 to -6.09) | -6.24 (-6.32 to -6.15) | 0.974 (0.973 to 0.975) |
| Ku band | 10.24 | D3 | QPSK | 3 of 3 | 11.54 (11.54 to 11.55) ‡ | 7.51 (7.48 to 7.54) | 19.70 (19.69 to 19.71) | 6.65 (6.64 to 6.67) | -5.99 (-5.99 to -5.99) | -6.05 (-6.09 to -6.02) | -6.08 (-6.12 to -6.05) | 0.995 (0.995 to 0.995) |
| Ku band | 10.24 | D3 | QPSK, calibrated again | 3 of 3 | 10.27 (10.27 to 10.28) | 10.87 (10.85 to 10.88) | 17.84 (17.82 to 17.85) | 3.93 (3.91 to 3.97) | -3.94 (-3.95 to -3.94) | -4.06 (-4.10 to -4.03) | -4.11 (-4.15 to -4.08) | 0.993 (0.992 to 0.993) |

Gaussian streams: 14 of 36 blocks miss the target or the rule. Largest shortfall of the SINDR: 0.04 dB. Largest excess of the SINDR over the target, D3 only: 0.06 dB. Highest error-vector magnitude minus the rule: +0.28 percentage points.

QPSK streams: 3 of 36 blocks miss the target or the rule. Largest shortfall of the SINDR: 0.04 dB. Largest excess of the SINDR over the target, D3 only: 1.31 dB. Highest error-vector magnitude minus the rule: -1.93 percentage points.

QPSK streams, designs calibrated again: 0 of 36 blocks miss the target or the rule. Largest excess of the SINDR over the target, D3 only: 0.25 dB. Highest error-vector magnitude minus the rule: -0.03 percentage points.

QPSK streams, D3 searched again: 0 of 6 blocks miss the target or the rule. Largest shortfall of the SINDR: 0.01 dB. Largest excess of the SINDR over the target, D3 only: 0.04 dB. Highest error-vector magnitude minus the rule: -0.07 percentage points.

Change of D2 from Gaussian to QPSK streams, same seed. S band: error-vector magnitude -6.4 to -1.7 percentage points, leakage ratio +0.47 to +1.25 dB, illumination (matched) +0.01 to +0.34 dB. Ku band: error-vector magnitude -8.9 to -1.8 percentage points, leakage ratio +0.23 to +1.71 dB, illumination (matched) +0.11 to +0.39 dB.

Change of D3 from Gaussian to QPSK streams, same seed. S band: error-vector magnitude -6.5 to -2.3 percentage points, leakage ratio +0.47 to +2.47 dB, illumination (matched) +0.01 to +0.55 dB. Ku band: error-vector magnitude -9.7 to -8.5 percentage points, leakage ratio +0.21 to +2.17 dB, illumination (matched) +0.10 to +0.71 dB.

Largest common change of the drive at which the rules and the target are still met, what stops it, and what it brings (against the unchanged precoder with the same symbols). With Gaussian streams the change shows the scatter of the calibration and, where the cap per element binds, the part of the drive that this cap holds back.

| Case | Target [dB] | Design | Symbols | Change of drive [dB] | Stopped by | Illumination, matched [dB] | Detection ratio, data only, 0 dBi [dB] |
|---|---|---|---|---|---|---|---|
| S band | -14.79 | D2 | Gaussian | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.02 (+0.02 to +0.02) |
| S band | -14.79 | D2 | QPSK | +0.55 | error-vector magnitude | +0.30 (+0.29 to +0.30) | +0.21 (+0.20 to +0.21) |
| S band | -14.79 | D2 | QPSK, calibrated again | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.03 (+0.03 to +0.03) |
| S band | -14.79 | D3 | Gaussian | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | 0.00 (0.00 to 0.00) |
| S band | -14.79 | D3 | QPSK | +1.04 | error-vector magnitude | +0.50 (+0.49 to +0.50) | +0.24 (+0.23 to +0.25) |
| S band | -14.79 | D3 | QPSK, calibrated again | +0.01 | error-vector magnitude | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
| S band | 1.71 | D2 | Gaussian | +0.13 | error-vector magnitude | +0.06 (+0.06 to +0.07) | +0.03 (+0.03 to +0.03) |
| S band | 1.71 | D2 | QPSK | +0.88 | error-vector magnitude | +0.43 (+0.42 to +0.43) | +0.31 (+0.30 to +0.32) |
| S band | 1.71 | D2 | QPSK, calibrated again | +0.32 | error-vector magnitude | +0.15 (+0.15 to +0.15) | +0.11 (+0.10 to +0.11) |
| S band | 1.71 | D3 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.01 (+0.01 to +0.01) |
| S band | 1.71 | D3 | QPSK | +0.60 | leakage ratio | +0.28 (+0.27 to +0.28) | +0.19 (+0.18 to +0.19) |
| S band | 1.71 | D3 | QPSK, calibrated again | +0.29 | error-vector magnitude | +0.14 (+0.13 to +0.14) | +0.09 (+0.09 to +0.10) |
| S band | 6.61 | D2 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.02 (+0.02 to +0.02) |
| S band | 6.61 | D2 | QPSK | +0.39 | leakage ratio | +0.18 (+0.18 to +0.18) | +0.17 (+0.17 to +0.17) |
| S band | 6.61 | D2 | QPSK, calibrated again | +0.41 | leakage ratio | +0.19 (+0.19 to +0.19) | +0.18 (+0.18 to +0.18) |
| S band | 6.61 | D3 | Gaussian | +0.04 | leakage ratio | +0.02 (+0.02 to +0.02) | +0.02 (+0.02 to +0.02) |
| S band | 6.61 | D3 | QPSK | +0.39 | leakage ratio | +0.18 (+0.18 to +0.18) | +0.17 (+0.17 to +0.17) |
| S band | 6.61 | D3 | QPSK, calibrated again | +0.39 | leakage ratio | +0.18 (+0.18 to +0.18) | +0.18 (+0.17 to +0.18) |
| Ku band | -9.56 | D2 | Gaussian | +0.11 | error-vector magnitude | +0.07 (+0.07 to +0.07) | +0.06 (+0.06 to +0.06) |
| Ku band | -9.56 | D2 | QPSK | +0.59 | error-vector magnitude | +0.34 (+0.33 to +0.34) | +0.33 (+0.33 to +0.33) |
| Ku band | -9.56 | D2 | QPSK, calibrated again | +0.01 | error-vector magnitude | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
| Ku band | -9.56 | D3 | Gaussian | +0.18 | error-vector magnitude | +0.07 (+0.07 to +0.07) | +0.06 (+0.06 to +0.06) |
| Ku band | -9.56 | D3 | QPSK | +0.16 | 10 dB element drive | +0.06 (+0.06 to +0.06) | +0.06 (+0.06 to +0.06) |
| Ku band | -9.56 | D3 | QPSK, calibrated again | +0.18 | 10 dB element drive | +0.02 (+0.02 to +0.02) | +0.02 (+0.02 to +0.02) |
| Ku band | -9.56 | D3 | QPSK, searched again | +0.02 | error-vector magnitude | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
| Ku band | 5.94 | D2 | Gaussian | +0.18 | error-vector magnitude | +0.09 (+0.09 to +0.09) | +0.09 (+0.09 to +0.09) |
| Ku band | 5.94 | D2 | QPSK | +1.89 | error-vector magnitude | +0.86 (+0.85 to +0.86) | +0.85 (+0.84 to +0.85) |
| Ku band | 5.94 | D2 | QPSK, calibrated again | +0.16 | error-vector magnitude | +0.07 (+0.07 to +0.07) | +0.07 (+0.06 to +0.07) |
| Ku band | 5.94 | D3 | Gaussian | +0.15 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.03 (+0.03 to +0.03) |
| Ku band | 5.94 | D3 | QPSK | +0.16 | 10 dB element drive | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | 5.94 | D3 | QPSK, calibrated again | +0.16 | 10 dB element drive | +0.02 (+0.02 to +0.02) | +0.02 (+0.02 to +0.02) |
| Ku band | 5.94 | D3 | QPSK, searched again | +0.15 | 10 dB element drive | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| Ku band | 10.24 | D2 | Gaussian | +0.34 | error-vector magnitude | +0.08 (+0.08 to +0.08) | +0.08 (+0.08 to +0.08) |
| Ku band | 10.24 | D2 | QPSK | ≥ +5.98 | nothing up to the end of the searched range | +0.82 (+0.81 to +0.82) | +0.81 (+0.80 to +0.81) |
| Ku band | 10.24 | D2 | QPSK, calibrated again | ≥ +5.98 | nothing up to the end of the searched range | +0.68 (+0.68 to +0.69) | +0.67 (+0.67 to +0.68) |
| Ku band | 10.24 | D3 | Gaussian | +0.38 | error-vector magnitude | +0.09 (+0.09 to +0.09) | +0.08 (+0.08 to +0.08) |
| Ku band | 10.24 | D3 | QPSK | +5.77 | 10 dB element drive | +0.76 (+0.76 to +0.77) | +0.75 (+0.75 to +0.76) |
| Ku band | 10.24 | D3 | QPSK, calibrated again | +0.15 | 10 dB element drive | +0.02 (+0.02 to +0.02) | +0.02 (+0.02 to +0.02) |

## Detection ratio

Detection ratio [dB], mean and range over the seeds. ‡ and § mark a D3 that the detection report would not rank, as above.

**S band**

| Target [dB] | Receiver | D4, Gaussian | D3, Gaussian | D3 − D4, Gaussian | D4, QPSK | D3, QPSK | D3 − D4, QPSK | D3, QPSK, calibrated again | D3 − D4, QPSK, calibrated again |
|---|---|---|---|---|---|---|---|---|---|
| -14.79 | perfect reference | 14.3 (14.1 to 14.5) | 14.4 (14.3 to 14.4) | +0.1 (0.0 to +0.2) | 16.3 (16.2 to 16.3) | 14.9 (14.9 to 15.0) § | -1.4 (-1.4 to -1.3) | 14.8 (14.7 to 14.8) | -1.5 (-1.5 to -1.5) |
| -14.79 | user data only, 0 dBi towards the satellite | 9.2 (9.0 to 9.5) | 12.9 (12.8 to 12.9) | +3.6 (+3.4 to +3.9) | 15.3 (15.2 to 15.4) | 14.5 (14.4 to 14.5) § | -0.9 (-0.9 to -0.8) | 14.1 (14.1 to 14.2) | -1.2 (-1.3 to -1.1) |
| -14.79 | user data only, 10 dBi towards the satellite | 0.9 (0.6 to 1.2) | 7.4 (7.2 to 7.6) | +6.5 (+6.2 to +7.0) | 11.1 (10.8 to 11.3) | 11.9 (11.8 to 11.9) § | +0.7 (+0.5 to +1.1) | 10.7 (10.7 to 10.8) | -0.4 (-0.6 to 0.0) |
| -14.79 | user data and a reference antenna of 0 dBi, 0 dBi | 11.1 (10.9 to 11.2) | 12.9 (12.8 to 12.9) | +1.8 (+1.7 to +2.0) | 15.3 (15.2 to 15.4) | 14.5 (14.4 to 14.5) § | -0.9 (-0.9 to -0.8) | 14.1 (14.1 to 14.2) | -1.2 (-1.3 to -1.1) |
| -14.79 | user data and a reference antenna of 10 dBi, 0 dBi | 13.8 (13.7 to 14.0) | 14.0 (13.9 to 14.0) | +0.1 (0.0 to +0.2) | 15.8 (15.8 to 15.9) | 14.5 (14.4 to 14.5) § | -1.4 (-1.4 to -1.3) | 14.3 (14.3 to 14.4) | -1.5 (-1.5 to -1.5) |
| -14.79 | amplifier inputs known, 0 dBi | 14.0 (13.9 to 14.2) | 12.9 (12.8 to 12.9) | -1.2 (-1.3 to -1.0) | 15.8 (15.7 to 15.8) | 14.4 (14.3 to 14.4) § | -1.4 (-1.4 to -1.4) | 14.1 (14.0 to 14.1) | -1.7 (-1.7 to -1.7) |
| 1.71 | perfect reference | 14.4 (14.3 to 14.4) | 13.4 (13.4 to 13.5) | -1.0 (-1.0 to -0.9) | 15.1 (15.1 to 15.2) | 13.6 (13.5 to 13.7) | -1.5 (-1.6 to -1.5) | 13.7 (13.7 to 13.8) | -1.4 (-1.5 to -1.4) |
| 1.71 | user data only, 0 dBi towards the satellite | 8.8 (8.6 to 9.0) | 12.5 (12.4 to 12.5) | +3.7 (+3.5 to +3.9) | 14.1 (14.1 to 14.2) | 13.3 (13.2 to 13.4) | -0.8 (-0.9 to -0.8) | 13.4 (13.4 to 13.5) | -0.7 (-0.8 to -0.7) |
| 1.71 | user data only, 10 dBi towards the satellite | 0.3 (0.1 to 0.5) | 8.4 (8.3 to 8.5) | +8.1 (+7.9 to +8.4) | 9.7 (9.5 to 9.9) | 11.3 (11.3 to 11.3) | +1.6 (+1.4 to +1.8) | 11.4 (11.4 to 11.5) | +1.7 (+1.5 to +1.9) |
| 1.71 | user data and a reference antenna of 0 dBi, 0 dBi | 11.2 (11.1 to 11.2) | 12.5 (12.4 to 12.5) | +1.3 (+1.3 to +1.4) | 14.1 (14.1 to 14.2) | 13.3 (13.2 to 13.4) | -0.8 (-0.9 to -0.8) | 13.4 (13.4 to 13.5) | -0.7 (-0.8 to -0.7) |
| 1.71 | user data and a reference antenna of 10 dBi, 0 dBi | 13.9 (13.8 to 14.0) | 12.9 (12.9 to 13.0) | -1.0 (-1.0 to -0.9) | 14.7 (14.7 to 14.7) | 13.3 (13.2 to 13.4) | -1.4 (-1.4 to -1.4) | 13.4 (13.4 to 13.5) | -1.3 (-1.3 to -1.2) |
| 1.71 | amplifier inputs known, 0 dBi | 14.2 (14.1 to 14.3) | 12.5 (12.4 to 12.5) | -1.7 (-1.7 to -1.6) | 14.9 (14.9 to 14.9) | 13.3 (13.2 to 13.4) | -1.6 (-1.7 to -1.6) | 13.4 (13.3 to 13.5) | -1.5 (-1.5 to -1.5) |
| 6.61 | perfect reference | 10.8 (10.8 to 10.9) | 8.4 (8.3 to 8.5) | -2.5 (-2.5 to -2.4) | 12.2 (12.2 to 12.3) | 8.5 (8.4 to 8.5) ‡ | -3.8 (-3.8 to -3.8) | 9.9 (9.9 to 10.0) | -2.3 (-2.3 to -2.3) |
| 6.61 | user data only, 0 dBi towards the satellite | 6.6 (6.5 to 6.8) | 8.1 (8.1 to 8.2) | +1.5 (+1.4 to +1.6) | 11.3 (11.3 to 11.4) | 8.4 (8.4 to 8.5) ‡ | -2.9 (-2.9 to -2.9) | 9.9 (9.8 to 9.9) | -1.4 (-1.5 to -1.4) |
| 6.61 | user data only, 10 dBi towards the satellite | -1.0 (-1.2 to -0.8) | 6.8 (6.7 to 6.8) | +7.8 (+7.5 to +8.0) | 7.3 (7.3 to 7.3) | 8.2 (8.1 to 8.2) ‡ | +0.9 (+0.8 to +0.9) | 9.6 (9.5 to 9.6) | +2.3 (+2.2 to +2.3) |
| 6.61 | user data and a reference antenna of 0 dBi, 0 dBi | 7.4 (7.3 to 7.5) | 8.1 (8.1 to 8.2) | +0.7 (+0.7 to +0.8) | 11.3 (11.3 to 11.4) | 8.4 (8.4 to 8.5) ‡ | -2.9 (-2.9 to -2.9) | 9.9 (9.8 to 9.9) | -1.4 (-1.5 to -1.4) |
| 6.61 | user data and a reference antenna of 10 dBi, 0 dBi | 10.4 (10.3 to 10.4) | 8.1 (8.1 to 8.2) | -2.2 (-2.3 to -2.1) | 11.8 (11.7 to 11.8) | 8.4 (8.4 to 8.5) ‡ | -3.3 (-3.4 to -3.3) | 9.9 (9.8 to 9.9) | -1.9 (-1.9 to -1.9) |
| 6.61 | amplifier inputs known, 0 dBi | 10.8 (10.7 to 10.9) | 8.1 (8.1 to 8.2) | -2.6 (-2.7 to -2.6) | 12.2 (12.1 to 12.2) | 8.4 (8.4 to 8.5) ‡ | -3.7 (-3.7 to -3.7) | 9.9 (9.8 to 9.9) | -2.3 (-2.3 to -2.3) |

**Ku band**

| Target [dB] | Receiver | D4, Gaussian | D3, Gaussian | D3 − D4, Gaussian | D4, QPSK | D3, QPSK | D3 − D4, QPSK | D3, QPSK, calibrated again | D3 − D4, QPSK, calibrated again |
|---|---|---|---|---|---|---|---|---|---|
| -9.56 | perfect reference | -2.6 (-2.8 to -2.4) | -2.2 (-2.2 to -2.1) | +0.4 (+0.3 to +0.6) | -0.4 (-0.5 to -0.3) | -1.5 (-1.5 to -1.5) | -1.1 (-1.2 to -1.0) | -0.1 (-0.1 to -0.1) ‡ | +0.3 (+0.2 to +0.4) |
| -9.56 | user data only, 0 dBi towards the satellite | -3.2 (-3.4 to -3.0) | -2.4 (-2.4 to -2.3) | +0.8 (+0.6 to +1.0) | -0.5 (-0.5 to -0.3) | -1.5 (-1.5 to -1.5) | -1.1 (-1.2 to -1.0) | -0.1 (-0.1 to -0.1) ‡ | +0.3 (+0.2 to +0.4) |
| -9.56 | user data only, 10 dBi towards the satellite | -3.2 (-3.4 to -3.0) | -2.4 (-2.4 to -2.3) | +0.8 (+0.6 to +1.0) | -0.5 (-0.5 to -0.3) | -1.5 (-1.5 to -1.5) | -1.1 (-1.2 to -1.0) | -0.1 (-0.1 to -0.1) ‡ | +0.3 (+0.2 to +0.4) |
| -9.56 | user data and a reference antenna of 0 dBi, 0 dBi | -3.2 (-3.4 to -3.0) | -2.4 (-2.4 to -2.3) | +0.8 (+0.6 to +1.0) | -0.5 (-0.5 to -0.3) | -1.5 (-1.5 to -1.5) | -1.1 (-1.2 to -1.0) | -0.1 (-0.1 to -0.1) ‡ | +0.3 (+0.2 to +0.4) |
| -9.56 | user data and a reference antenna of 10 dBi, 0 dBi | -3.2 (-3.4 to -3.0) | -2.4 (-2.4 to -2.3) | +0.8 (+0.6 to +1.0) | -0.5 (-0.5 to -0.3) | -1.5 (-1.5 to -1.5) | -1.1 (-1.2 to -1.0) | -0.1 (-0.1 to -0.1) ‡ | +0.3 (+0.2 to +0.4) |
| -9.56 | amplifier inputs known, 0 dBi | -2.6 (-2.8 to -2.5) | -2.4 (-2.4 to -2.3) | +0.3 (+0.1 to +0.4) | -0.4 (-0.5 to -0.3) | -1.5 (-1.5 to -1.5) | -1.1 (-1.2 to -1.0) | -0.1 (-0.1 to -0.1) ‡ | +0.3 (+0.2 to +0.4) |
| 5.94 | perfect reference | -1.8 (-1.9 to -1.7) | -2.8 (-2.9 to -2.8) | -1.0 (-1.1 to -1.0) | -0.7 (-0.7 to -0.7) | -2.4 (-2.4 to -2.3) ‡ | -1.6 (-1.7 to -1.6) | -1.4 (-1.5 to -1.4) | -0.7 (-0.7 to -0.7) |
| 5.94 | user data only, 0 dBi towards the satellite | -2.4 (-2.5 to -2.3) | -3.0 (-3.1 to -3.0) | -0.6 (-0.7 to -0.5) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 5.94 | user data only, 10 dBi towards the satellite | -2.5 (-2.6 to -2.4) | -3.0 (-3.1 to -3.0) | -0.5 (-0.6 to -0.5) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 5.94 | user data and a reference antenna of 0 dBi, 0 dBi | -2.4 (-2.5 to -2.3) | -3.0 (-3.1 to -3.0) | -0.6 (-0.7 to -0.5) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 5.94 | user data and a reference antenna of 10 dBi, 0 dBi | -2.4 (-2.5 to -2.3) | -3.0 (-3.1 to -3.0) | -0.6 (-0.7 to -0.5) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 5.94 | amplifier inputs known, 0 dBi | -1.8 (-1.9 to -1.8) | -3.0 (-3.1 to -3.0) | -1.2 (-1.2 to -1.1) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 10.24 | perfect reference | -3.5 (-3.5 to -3.5) | -5.4 (-5.5 to -5.4) | -2.0 (-2.0 to -1.9) | -2.6 (-2.6 to -2.6) | -5.3 (-5.3 to -5.3) ‡ | -2.7 (-2.7 to -2.7) | -3.3 (-3.4 to -3.3) | -0.7 (-0.8 to -0.7) |
| 10.24 | user data only, 0 dBi towards the satellite | -4.3 (-4.3 to -4.2) | -5.6 (-5.6 to -5.5) | -1.3 (-1.3 to -1.2) | -2.7 (-2.7 to -2.7) | -5.3 (-5.4 to -5.3) ‡ | -2.6 (-2.7 to -2.6) | -3.4 (-3.4 to -3.3) | -0.7 (-0.7 to -0.7) |
| 10.24 | user data only, 10 dBi towards the satellite | -4.3 (-4.4 to -4.3) | -5.6 (-5.6 to -5.5) | -1.3 (-1.3 to -1.2) | -2.7 (-2.7 to -2.7) | -5.3 (-5.4 to -5.3) ‡ | -2.6 (-2.6 to -2.6) | -3.4 (-3.4 to -3.3) | -0.7 (-0.7 to -0.7) |
| 10.24 | user data and a reference antenna of 0 dBi, 0 dBi | -4.3 (-4.3 to -4.2) | -5.6 (-5.6 to -5.5) | -1.3 (-1.3 to -1.2) | -2.7 (-2.7 to -2.7) | -5.3 (-5.4 to -5.3) ‡ | -2.6 (-2.7 to -2.6) | -3.4 (-3.4 to -3.3) | -0.7 (-0.7 to -0.7) |
| 10.24 | user data and a reference antenna of 10 dBi, 0 dBi | -4.3 (-4.3 to -4.2) | -5.6 (-5.6 to -5.5) | -1.3 (-1.3 to -1.2) | -2.7 (-2.7 to -2.7) | -5.3 (-5.4 to -5.3) ‡ | -2.6 (-2.7 to -2.6) | -3.4 (-3.4 to -3.3) | -0.7 (-0.7 to -0.7) |
| 10.24 | amplifier inputs known, 0 dBi | -3.5 (-3.6 to -3.5) | -5.6 (-5.6 to -5.5) | -2.0 (-2.1 to -2.0) | -2.6 (-2.6 to -2.6) | -5.3 (-5.4 to -5.3) ‡ | -2.7 (-2.7 to -2.7) | -3.4 (-3.4 to -3.3) | -0.8 (-0.8 to -0.7) |

D3 minus D4 over all targets and seeds of a case [dB]. In brackets: the combinations that the detection report would rank.

| Case | Receiver | Symbols | Combinations | D3 leads by 0.5 dB or more | D4 leads by 0.5 dB or more | lowest | median | highest |
|---|---|---|---|---|---|---|---|---|
| S band | user data only, 0 dBi towards the satellite | Gaussian in both | 9 (9) | 9 (9) | 0 (0) | +1.4 | +3.5 | +3.9 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 unchanged | 9 (3) | 0 (0) | 9 (3) | -2.9 | -0.9 | -0.8 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its largest common drive | 9 (0) | 0 (0) | 9 (0) | -2.7 | -0.7 | -0.5 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 calibrated again | 9 (9) | 0 (0) | 9 (9) | -1.5 | -1.3 | -0.7 |
| S band | user data only, 0 dBi towards the satellite | QPSK in D4, Gaussian in D3 | 9 (9) | 0 (0) | 9 (9) | -3.2 | -2.5 | -1.6 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its best variant | 9 (3) | 0 (0) | 9 (3) | -1.3 | -0.7 | -0.5 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its best variant that would be ranked | 9 (9) | 0 (0) | 9 (9) | -1.5 | -1.3 | -0.6 |
| S band | user data only, 10 dBi towards the satellite | Gaussian in both | 9 (9) | 9 (9) | 0 (0) | +6.2 | +7.9 | +8.4 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 unchanged | 9 (3) | 9 (3) | 0 (0) | +0.5 | +0.9 | +1.8 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its largest common drive | 9 (0) | 6 (0) | 0 (0) | -0.2 | +1.0 | +1.6 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 calibrated again | 9 (9) | 6 (6) | 1 (1) | -0.6 | +1.7 | +2.3 |
| S band | user data only, 10 dBi towards the satellite | QPSK in D4, Gaussian in D3 | 9 (9) | 0 (0) | 9 (9) | -4.1 | -1.4 | -0.5 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its best variant | 9 (3) | 6 (3) | 0 (0) | -0.2 | +1.7 | +2.4 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its best variant that would be ranked | 9 (9) | 6 (6) | 1 (1) | -0.6 | +1.7 | +2.3 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | Gaussian in both | 9 (9) | 0 (0) | 6 (6) | -2.3 | -1.0 | +0.2 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 unchanged | 9 (3) | 0 (0) | 9 (3) | -3.4 | -1.4 | -1.3 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its largest common drive | 9 (0) | 0 (0) | 9 (0) | -3.2 | -1.2 | -0.8 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 calibrated again | 9 (9) | 0 (0) | 9 (9) | -1.9 | -1.5 | -1.2 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in D4, Gaussian in D3 | 9 (9) | 0 (0) | 9 (9) | -3.7 | -1.9 | -1.7 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its best variant | 9 (3) | 0 (0) | 9 (3) | -1.7 | -1.2 | -0.8 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its best variant that would be ranked | 9 (9) | 0 (0) | 9 (9) | -1.9 | -1.5 | -1.1 |
| S band | perfect reference | Gaussian in both | 9 (9) | 0 (0) | 6 (6) | -2.5 | -1.0 | +0.2 |
| S band | perfect reference | QPSK in both, D3 unchanged | 9 (3) | 0 (0) | 9 (3) | -3.8 | -1.5 | -1.3 |
| S band | perfect reference | QPSK in both, D3 at its largest common drive | 9 (0) | 0 (0) | 9 (0) | -3.6 | -1.3 | -0.8 |
| S band | perfect reference | QPSK in both, D3 calibrated again | 9 (9) | 0 (0) | 9 (9) | -2.3 | -1.5 | -1.4 |
| S band | perfect reference | QPSK in D4, Gaussian in D3 | 9 (9) | 0 (0) | 9 (9) | -3.9 | -1.9 | -1.7 |
| S band | perfect reference | QPSK in both, D3 at its best variant | 9 (0) | 0 (0) | 9 (0) | -2.1 | -1.3 | -0.8 |
| S band | perfect reference | QPSK in both, D3 at its best variant that would be ranked | 9 (9) | 0 (0) | 9 (9) | -2.3 | -1.5 | -1.2 |
| Ku band | user data only, 0 dBi towards the satellite | Gaussian in both | 9 (9) | 3 (3) | 5 (5) | -1.3 | -0.5 | +1.0 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 unchanged | 9 (3) | 0 (0) | 9 (3) | -2.7 | -1.6 | -1.0 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its largest common drive | 9 (3) | 0 (0) | 9 (3) | -1.9 | -1.6 | -1.0 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 calibrated again | 9 (6) | 0 (0) | 6 (6) | -0.7 | -0.7 | +0.4 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in D4, Gaussian in D3 | 9 (9) | 0 (0) | 9 (9) | -2.9 | -2.2 | -1.8 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its best variant | 9 (9) | 0 (0) | 6 (6) | -0.7 | -0.6 | +0.5 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its best variant that would be ranked | 9 (9) | 0 (0) | 6 (6) | -0.7 | -0.6 | +0.5 |
| Ku band | user data only, 10 dBi towards the satellite | Gaussian in both | 9 (9) | 3 (3) | 4 (4) | -1.3 | -0.5 | +1.0 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 unchanged | 9 (3) | 0 (0) | 9 (3) | -2.6 | -1.6 | -1.0 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its largest common drive | 9 (3) | 0 (0) | 9 (3) | -1.9 | -1.6 | -1.0 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 calibrated again | 9 (6) | 0 (0) | 6 (6) | -0.7 | -0.7 | +0.4 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in D4, Gaussian in D3 | 9 (9) | 0 (0) | 9 (9) | -2.9 | -2.3 | -1.8 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its best variant | 9 (9) | 0 (0) | 6 (6) | -0.7 | -0.6 | +0.5 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its best variant that would be ranked | 9 (9) | 0 (0) | 6 (6) | -0.7 | -0.6 | +0.5 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | Gaussian in both | 9 (9) | 3 (3) | 5 (5) | -1.3 | -0.5 | +1.0 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 unchanged | 9 (3) | 0 (0) | 9 (3) | -2.7 | -1.6 | -1.0 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its largest common drive | 9 (3) | 0 (0) | 9 (3) | -1.9 | -1.6 | -1.0 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 calibrated again | 9 (6) | 0 (0) | 6 (6) | -0.7 | -0.7 | +0.4 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in D4, Gaussian in D3 | 9 (9) | 0 (0) | 9 (9) | -2.9 | -2.2 | -1.8 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its best variant | 9 (9) | 0 (0) | 6 (6) | -0.7 | -0.6 | +0.5 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its best variant that would be ranked | 9 (9) | 0 (0) | 6 (6) | -0.7 | -0.6 | +0.5 |
| Ku band | perfect reference | Gaussian in both | 9 (9) | 1 (1) | 6 (6) | -2.0 | -1.0 | +0.6 |
| Ku band | perfect reference | QPSK in both, D3 unchanged | 9 (3) | 0 (0) | 9 (3) | -2.7 | -1.7 | -1.0 |
| Ku band | perfect reference | QPSK in both, D3 at its largest common drive | 9 (3) | 0 (0) | 9 (3) | -2.0 | -1.6 | -1.0 |
| Ku band | perfect reference | QPSK in both, D3 calibrated again | 9 (6) | 0 (0) | 6 (6) | -0.8 | -0.7 | +0.4 |
| Ku band | perfect reference | QPSK in D4, Gaussian in D3 | 9 (9) | 0 (0) | 9 (9) | -2.9 | -2.1 | -1.6 |
| Ku band | perfect reference | QPSK in both, D3 at its best variant | 9 (9) | 1 (1) | 5 (5) | -0.7 | -0.5 | +0.5 |
| Ku band | perfect reference | QPSK in both, D3 at its best variant that would be ranked | 9 (9) | 1 (1) | 5 (5) | -0.7 | -0.5 | +0.5 |

## What the check does not cover

- Other user layouts. In the layout of both cases one user lies close to the sensing direction (beam correlation 0.66). An earlier single run over 6 layouts with QPSK symbols in D4 only, which is not repeated here, left D4 behind in 2 of them.
- 16QAM symbols and their own limit of 12.5 %, and any other alphabet.
- D3 designed for QPSK: the model of the amplifier distortion inside the design and the drive cap per element hold for Gaussian signals; only the calibration against measured values was repeated, with the further search named above. A better design for QPSK may exist.
- Multi-carrier transmission. The streams here are single-carrier. The time samples of many QPSK subcarriers are close to Gaussian, so the QPSK values cannot be carried over to an OFDM downlink without a run of their own.
- D2c, the clipped and filtered variant.
- The scatter beyond the seeds used (3): the ranges are those of these seeds.
- The comparison is at equal SINDR, not at equal rate. The rate of QPSK symbols is below the log2(1 + SINDR) of the study at every target, by little at the lowest ones. QPSK carries at most 2 bit per symbol, so that it cannot reach that rate at all where it is higher: 2.48 bit/s/Hz at 6.61 dB, 2.30 bit/s/Hz at 5.94 dB, 3.53 bit/s/Hz at 10.24 dB.

## Code state

Commit d6fc51cd0212a71796be2d18682bea589857c6ed, package sources 017415c61774799d (the same as those of the stored fronts), computing functions of this script 31e53340fc77797f; Python 3.13.18, numpy 2.5.5, scipy 1.18.1, jax 0.12.2. Processor time 3.8 h. Command: `scripts/c3_alphabet_check.py`.
