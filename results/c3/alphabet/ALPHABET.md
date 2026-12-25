# QPSK in place of Gaussian user symbols

The stored fronts draw Gaussian user symbols, while their limit on the error-vector magnitude (17.5 %) is the value TS 38.108 gives for QPSK. Here D4 is made again with QPSK symbols, and D2 and D3 are driven by QPSK streams. The question is whether a ground receiver that knows only the user data still does worse with D4 than with D3, and whether D4 keeps its advantage in illumination.

Targets are user SINDRs after pulse shaping. The detection ratio is the one of `results/c3/detection/DETECTION.md`, with the same receivers and link budget. A lead below 0.5 dB is not told apart there, and it is not here. Two further rules of that report are not applied to the counts over all combinations below. A design that measures more than 0.15 dB from the target is not ranked there; here it is counted, marked with ‡, and the number of combinations that would be ranked is given next to each count. The margin of that report grows where the difference of the two measured SINDRs times the local slope of the detection ratio exceeds 0.5 dB; here it is 0.5 dB throughout. At the levels and gains of the tables there that product is at most 0.33 dB between two ranked designs; it was not computed for the designs made here.

## Answer

Counts are over the combinations of target and seed. A design is ahead if it leads by 0.5 dB or more. In brackets: D3 minus D4, lowest to highest. The best variant of D3 is, for each receiver and target, the one with the largest detection ratio among the admissible ones that were tried for QPSK (see below). That favours D3 among them, but none of them is shown to be the best D3 for QPSK. A combination would be ranked if the detection report ranks both designs, that is if they measure at most 0.15 dB from the target and miss neither the target nor a rule by more than it allows.

**S band** (`s8_nadir_p2_k4`)

- Receiver with user data only, 0 dBi towards the satellite: at 3.21 and 4.21 dB the lead of D3 falls below the margin with QPSK (+3.00 to +3.64 dB with Gaussian symbols, -0.31 to -0.18 dB with QPSK and the best variant); at -14.79, -9.79, -5.79, -2.79, -0.29, 1.71, 5.21, 6.01 and 6.61 dB D3 loses its lead with QPSK, and D4 leads by the margin or more (+1.38 to +3.98 dB with Gaussian symbols, -1.27 to -0.42 dB with QPSK and the best variant).
  - Gaussian symbols: D3 ahead in 33, D4 ahead in 0 of 33 (+1.4 to +4.0 dB); all of them would be ranked.
  - QPSK symbols, stored D3: D3 ahead in 0, D4 ahead in 32, not told apart in 1 of 33 (-2.9 to -0.4 dB); 9 would be ranked: D3 ahead in 0, D4 ahead in 8, not told apart in 1 of 9 (-1.3 to -0.4 dB).
  - QPSK symbols, best variant of D3: D3 ahead in 0, D4 ahead in 25, not told apart in 8 of 33 (-1.3 to -0.2 dB); 3 would be ranked: D3 ahead in 0, D4 ahead in 3 of 3 (-0.7 to -0.6 dB).
  - QPSK symbols, best variant of D3 among those that would be ranked: D3 ahead in 0, D4 ahead in 30, not told apart in 3 of 33 (-1.5 to -0.4 dB).
- Receiver with user data only, 10 dBi towards the satellite: at 1.71, 3.21, 4.21, 5.21, 6.01 and 6.61 dB D3 stays ahead with QPSK (+7.54 to +8.94 dB with Gaussian symbols, +1.55 to +3.29 dB with QPSK and the best variant); at -14.79 and -0.29 dB the lead of D3 falls below the margin with QPSK (+6.24 to +8.20 dB with Gaussian symbols, -0.19 to +0.37 dB with QPSK and the best variant); at -9.79, -5.79 and -2.79 dB D3 loses its lead with QPSK, and D4 leads by the margin or more (+6.75 to +7.92 dB with Gaussian symbols, -1.02 to -0.16 dB with QPSK and the best variant).
  - Gaussian symbols: D3 ahead in 33, D4 ahead in 0 of 33 (+6.2 to +8.9 dB); all of them would be ranked.
  - QPSK symbols, stored D3: D3 ahead in 22, D4 ahead in 0, not told apart in 11 of 33 (-0.2 to +3.2 dB); 9 would be ranked: D3 ahead in 6, D4 ahead in 0, not told apart in 3 of 9 (0.0 to +3.1 dB).
  - QPSK symbols, best variant of D3: D3 ahead in 18, D4 ahead in 5, not told apart in 10 of 33 (-1.0 to +3.3 dB); 12 would be ranked: D3 ahead in 6, D4 ahead in 2, not told apart in 4 of 12 (-0.8 to +3.1 dB).
  - QPSK symbols, best variant of D3 among those that would be ranked: D3 ahead in 18, D4 ahead in 9, not told apart in 6 of 33 (-1.2 to +3.3 dB).
- At -14.79, -9.79, 1.71, 5.21 and 6.01 dB the lead of D4 over the best variant at 0 dBi, 0.42 to 0.83 dB, is close to the margin of 0.5 dB. For this receiver one D4 design moves by up to 0.34 dB between sets of symbols (S band, Gaussian symbols, detection report). The firm statement there is that D3 does not lead, not that D4 does.
- With QPSK streams the stored D3 measures more than its target: 0.20 dB at 4.21 dB, 0.30 dB at 5.21 dB, 0.38 dB at 6.01 dB, 0.38 dB at 6.61 dB. This excess is illumination given away, so it is part of the deficit of the stored design there.
- Illumination of D4 minus that of D3 after pulse shaping (matched filter): -0.21 to +2.54 dB with Gaussian symbols, +1.33 to +3.79 dB with QPSK symbols and the stored D3, +0.84 to +2.14 dB with QPSK symbols and the variant of D3 that illuminates most. The median goes from +1.01 to +1.57 and +1.23 dB.
- Share of the D4 waveform in the sensing direction that the user data explain: 0.820 to 0.884 with Gaussian and 0.977 to 0.991 with QPSK symbols.

At -14.79 dB, -9.79 dB, -5.79 dB, -2.79 dB the stored D3 misses the target or the rule with QPSK streams (marked §), by the shortfall listed below; unchanged it is not one of the variants there, although it is in the counts of the stored design.

**Ku band** (`k8_vsat_p2_k4`)

- Receiver with user data only, 0 dBi towards the satellite: at -9.56 dB the lead of D3 falls below the margin with QPSK (+0.61 to +0.99 dB with Gaussian symbols, +0.32 to +0.49 dB with QPSK and the best variant); at -4.56, -0.56, 2.44, 4.44, 5.94, 7.44, 8.44, 9.44 and 10.24 dB D3 has no lead with Gaussian symbols that could be lost (-1.31 to +0.42 dB; -0.67 to +0.44 dB with QPSK and the best variant).
  - Gaussian symbols: D3 ahead in 3, D4 ahead in 14, not told apart in 13 of 30 (-1.3 to +1.0 dB); all of them would be ranked.
  - QPSK symbols, stored D3: D3 ahead in 0, D4 ahead in 30 of 30 (-2.7 to -1.0 dB); 12 would be ranked: D3 ahead in 0, D4 ahead in 12 of 12 (-1.4 to -1.0 dB).
  - QPSK symbols, best variant of D3: D3 ahead in 0, D4 ahead in 15, not told apart in 15 of 30 (-0.7 to +0.5 dB); 27 would be ranked: D3 ahead in 0, D4 ahead in 12, not told apart in 15 of 27 (-0.7 to +0.5 dB).
  - QPSK symbols, best variant of D3 among those that would be ranked: D3 ahead in 0, D4 ahead in 12, not told apart in 15 of 27 (-0.7 to +0.5 dB).
- Receiver with user data only, 10 dBi towards the satellite: at -9.56 dB the lead of D3 falls below the margin with QPSK (+0.63 to +1.01 dB with Gaussian symbols, +0.32 to +0.49 dB with QPSK and the best variant); at -4.56, -0.56, 2.44, 4.44, 5.94, 7.44, 8.44, 9.44 and 10.24 dB D3 has no lead with Gaussian symbols that could be lost (-1.28 to +0.44 dB; -0.67 to +0.44 dB with QPSK and the best variant).
  - Gaussian symbols: D3 ahead in 3, D4 ahead in 13, not told apart in 14 of 30 (-1.3 to +1.0 dB); all of them would be ranked.
  - QPSK symbols, stored D3: D3 ahead in 0, D4 ahead in 30 of 30 (-2.6 to -1.0 dB); 12 would be ranked: D3 ahead in 0, D4 ahead in 12 of 12 (-1.4 to -1.0 dB).
  - QPSK symbols, best variant of D3: D3 ahead in 0, D4 ahead in 15, not told apart in 15 of 30 (-0.7 to +0.5 dB); 27 would be ranked: D3 ahead in 0, D4 ahead in 12, not told apart in 15 of 27 (-0.7 to +0.5 dB).
  - QPSK symbols, best variant of D3 among those that would be ranked: D3 ahead in 0, D4 ahead in 12, not told apart in 15 of 27 (-0.7 to +0.5 dB).
- At 5.94, 7.44, 8.44, 9.44 and 10.24 dB the lead of D4 over the best variant at 0 dBi, 0.52 to 0.67 dB, is close to the margin of 0.5 dB. For this receiver one D4 design moves by up to 0.34 dB between sets of symbols (S band, Gaussian symbols, detection report). The firm statement there is that D3 does not lead, not that D4 does.
- With QPSK streams the stored D3 measures more than its target: 0.24 dB at 4.44 dB, 0.39 dB at 5.94 dB, 0.60 dB at 7.44 dB, 0.78 dB at 8.44 dB, 1.03 dB at 9.44 dB, 1.30 dB at 10.24 dB. This excess is illumination given away, so it is part of the deficit of the stored design there.
- Illumination of D4 minus that of D3 after pulse shaping (matched filter): -0.59 to +2.01 dB with Gaussian symbols, +0.99 to +2.73 dB with QPSK symbols and the stored D3, -0.49 to +0.74 dB with QPSK symbols and the variant of D3 that illuminates most. The median goes from +0.89 to +1.52 and +0.36 dB.
- Share of the D4 waveform in the sensing direction that the user data explain: 0.829 to 0.886 with Gaussian and 0.978 to 0.992 with QPSK symbols.

The observation that led to this check was D3 minus D4 = +3.8 dB with Gaussian symbols and -1.6 dB with QPSK symbols in D4 only (S band, 1.71 dB, user data only, 0 dBi). The same comparison gives here +3.7 (+3.5 to +3.9) dB and -1.6 (-1.7 to -1.6) dB. With QPSK streams in D3 as well it is -0.8 (-0.9 to -0.8) dB, and with the best variant of D3 -0.6 (-0.7 to -0.6) dB.

D3 minus D4 by target, mean and range over the seeds [dB]. ‡: this D3 measures more than 0.15 dB from the target; §: it misses the target or a rule. The detection report ranks neither.

| Case | Target [dB] | Quantity | Gaussian symbols | QPSK, stored D3 | QPSK, D3 calibrated again | QPSK, best variant of D3 | QPSK, best variant that would be ranked |
|---|---|---|---|---|---|---|---|
| S band | -14.79 | detection ratio, user data only, 0 dBi | +3.6 (+3.4 to +3.9) | -0.9 (-0.9 to -0.8) § | -1.2 (-1.3 to -1.1) | -0.6 (-0.7 to -0.5) ‡ | -1.2 (-1.3 to -1.1) |
| S band | -14.79 | detection ratio, user data only, 10 dBi | +6.5 (+6.2 to +7.0) | +0.7 (+0.5 to +1.1) § | -0.4 (-0.6 to 0.0) | 0.0 (-0.2 to +0.4) ‡ | -0.4 (-0.6 to 0.0) |
| S band | -14.79 | illumination, matched | +0.1 (0.0 to +0.2) | -1.4 (-1.4 to -1.3) § | -1.5 (-1.5 to -1.5) | -0.9 (-0.9 to -0.8) ‡ | -1.5 (-1.5 to -1.5) |
| S band | -9.79 | detection ratio, user data only, 0 dBi | +3.7 (+3.5 to +3.8) | -1.0 (-1.1 to -1.0) § | -1.4 (-1.4 to -1.3) | -0.8 (-0.8 to -0.7) ‡ | -1.4 (-1.4 to -1.3) |
| S band | -9.79 | detection ratio, user data only, 10 dBi | +6.9 (+6.8 to +7.2) | +0.4 (+0.2 to +0.7) § | -0.9 (-1.2 to -0.6) | -0.4 (-0.7 to -0.2) ‡ | -0.9 (-1.2 to -0.6) |
| S band | -9.79 | illumination, matched | -0.5 (-0.6 to -0.5) | -1.4 (-1.5 to -1.4) § | -1.5 (-1.6 to -1.5) | -0.9 (-0.9 to -0.9) ‡ | -1.5 (-1.5 to -1.4) |
| S band | -5.79 | detection ratio, user data only, 0 dBi | +3.7 (+3.6 to +4.0) | -1.2 (-1.2 to -1.1) § | -1.4 (-1.5 to -1.3) | -0.9 (-1.0 to -0.9) ‡ | -1.4 (-1.4 to -1.3) |
| S band | -5.79 | detection ratio, user data only, 10 dBi | +7.2 (+7.0 to +7.6) | +0.1 (-0.2 to +0.4) § | -0.9 (-1.2 to -0.6) | -0.7 (-1.0 to -0.4) ‡ | -0.9 (-1.2 to -0.6) |
| S band | -5.79 | illumination, matched | -0.8 (-0.9 to -0.8) | -1.5 (-1.6 to -1.5) § | -1.6 (-1.6 to -1.5) | -1.0 (-1.0 to -1.0) ‡ | -1.5 (-1.5 to -1.5) |
| S band | -2.79 | detection ratio, user data only, 0 dBi | +3.7 (+3.6 to +4.0) | -1.3 (-1.3 to -1.2) § | -1.4 (-1.4 to -1.3) | -1.1 (-1.1 to -1.0) ‡ | -1.4 (-1.4 to -1.3) |
| S band | -2.79 | detection ratio, user data only, 10 dBi | +7.5 (+7.2 to +7.9) | -0.1 (-0.2 to +0.2) § | -0.7 (-0.8 to -0.5) | -0.7 (-0.8 to -0.5) | -0.7 (-0.8 to -0.5) |
| S band | -2.79 | illumination, matched | -0.9 (-1.0 to -0.9) | -1.6 (-1.6 to -1.6) § | -1.6 (-1.6 to -1.5) | -1.2 (-1.2 to -1.2) ‡ | -1.6 (-1.6 to -1.5) |
| S band | -0.29 | detection ratio, user data only, 0 dBi | +3.7 (+3.6 to +3.9) | -1.2 (-1.3 to -1.2) | -1.2 (-1.2 to -1.1) | -1.1 (-1.1 to -1.1) ‡ | -1.2 (-1.2 to -1.1) |
| S band | -0.29 | detection ratio, user data only, 10 dBi | +7.8 (+7.6 to +8.2) | +0.2 (0.0 to +0.4) | +0.1 (-0.1 to +0.2) | +0.2 (0.0 to +0.4) | +0.2 (0.0 to +0.4) |
| S band | -0.29 | illumination, matched | -1.0 (-1.0 to -1.0) | -1.6 (-1.7 to -1.6) | -1.5 (-1.6 to -1.5) | -1.3 (-1.4 to -1.3) ‡ | -1.5 (-1.6 to -1.5) |
| S band | 1.71 | detection ratio, user data only, 0 dBi | +3.7 (+3.5 to +3.9) | -0.8 (-0.9 to -0.8) | -0.7 (-0.8 to -0.7) | -0.6 (-0.7 to -0.6) | -0.6 (-0.7 to -0.6) |
| S band | 1.71 | detection ratio, user data only, 10 dBi | +8.1 (+7.9 to +8.4) | +1.6 (+1.4 to +1.8) | +1.7 (+1.5 to +1.9) | +1.7 (+1.5 to +1.9) | +1.7 (+1.5 to +1.9) |
| S band | 1.71 | illumination, matched | -1.0 (-1.0 to -0.9) | -1.5 (-1.6 to -1.5) | -1.4 (-1.5 to -1.4) | -1.2 (-1.3 to -1.2) ‡ | -1.3 (-1.3 to -1.2) |
| S band | 3.21 | detection ratio, user data only, 0 dBi | +3.4 (+3.3 to +3.6) | -0.5 (-0.5 to -0.4) | -0.5 (-0.5 to -0.4) | -0.2 (-0.3 to -0.2) ‡ | -0.5 (-0.5 to -0.4) |
| S band | 3.21 | detection ratio, user data only, 10 dBi | +8.3 (+8.1 to +8.7) | +3.0 (+2.9 to +3.1) | +3.0 (+2.9 to +3.1) | +3.0 (+2.9 to +3.1) | +3.0 (+2.9 to +3.1) |
| S band | 3.21 | illumination, matched | -1.0 (-1.1 to -1.0) | -1.5 (-1.5 to -1.4) | -1.4 (-1.5 to -1.4) | -1.2 (-1.2 to -1.1) ‡ | -1.4 (-1.5 to -1.4) |
| S band | 4.21 | detection ratio, user data only, 0 dBi | +3.1 (+3.0 to +3.3) | -0.6 (-0.6 to -0.6) ‡ | -0.5 (-0.5 to -0.5) | -0.3 (-0.3 to -0.2) ‡ | -0.5 (-0.5 to -0.5) |
| S band | 4.21 | detection ratio, user data only, 10 dBi | +8.4 (+8.1 to +8.8) | +3.2 (+3.1 to +3.2) ‡ | +3.2 (+3.2 to +3.3) | +3.3 (+3.2 to +3.3) ‡ | +3.2 (+3.2 to +3.3) |
| S band | 4.21 | illumination, matched | -1.2 (-1.2 to -1.2) | -1.6 (-1.7 to -1.6) ‡ | -1.5 (-1.5 to -1.4) | -1.2 (-1.3 to -1.2) ‡ | -1.5 (-1.5 to -1.4) |
| S band | 5.21 | detection ratio, user data only, 0 dBi | +2.8 (+2.7 to +3.0) | -1.0 (-1.0 to -0.9) ‡ | -0.7 (-0.7 to -0.6) | -0.5 (-0.5 to -0.4) ‡ | -0.7 (-0.7 to -0.6) |
| S band | 5.21 | detection ratio, user data only, 10 dBi | +8.5 (+8.2 to +8.9) | +2.9 (+2.9 to +2.9) ‡ | +3.1 (+3.1 to +3.1) | +3.2 (+3.2 to +3.2) ‡ | +3.1 (+3.1 to +3.1) |
| S band | 5.21 | illumination, matched | -1.5 (-1.5 to -1.4) | -1.9 (-1.9 to -1.9) ‡ | -1.6 (-1.7 to -1.6) | -1.4 (-1.4 to -1.3) ‡ | -1.6 (-1.7 to -1.6) |
| S band | 6.01 | detection ratio, user data only, 0 dBi | +2.3 (+2.2 to +2.4) | -1.5 (-1.6 to -1.5) ‡ | -1.0 (-1.0 to -0.9) | -0.8 (-0.8 to -0.7) ‡ | -1.0 (-1.0 to -0.9) |
| S band | 6.01 | detection ratio, user data only, 10 dBi | +8.3 (+8.0 to +8.7) | +2.2 (+2.2 to +2.3) ‡ | +2.8 (+2.7 to +2.8) | +2.9 (+2.8 to +2.9) ‡ | +2.8 (+2.7 to +2.8) |
| S band | 6.01 | illumination, matched | -1.8 (-1.8 to -1.8) | -2.4 (-2.4 to -2.4) ‡ | -1.8 (-1.9 to -1.8) | -1.6 (-1.6 to -1.6) ‡ | -1.8 (-1.9 to -1.8) |
| S band | 6.61 | detection ratio, user data only, 0 dBi | +1.5 (+1.4 to +1.6) | -2.9 (-2.9 to -2.9) ‡ | -1.4 (-1.5 to -1.4) | -1.3 (-1.3 to -1.3) ‡ | -1.4 (-1.5 to -1.4) |
| S band | 6.61 | detection ratio, user data only, 10 dBi | +7.8 (+7.5 to +8.0) | +0.9 (+0.8 to +0.9) ‡ | +2.3 (+2.2 to +2.3) | +2.4 (+2.4 to +2.4) ‡ | +2.3 (+2.2 to +2.3) |
| S band | 6.61 | illumination, matched | -2.5 (-2.5 to -2.4) | -3.8 (-3.8 to -3.8) ‡ | -2.3 (-2.3 to -2.3) | -2.1 (-2.1 to -2.1) ‡ | -2.3 (-2.3 to -2.3) |
| Ku band | -9.56 | detection ratio, user data only, 0 dBi | +0.8 (+0.6 to +1.0) | -1.1 (-1.2 to -1.0) | +0.3 (+0.2 to +0.4) ‡ | +0.4 (+0.3 to +0.5) | +0.4 (+0.3 to +0.5) |
| Ku band | -9.56 | detection ratio, user data only, 10 dBi | +0.8 (+0.6 to +1.0) | -1.1 (-1.2 to -1.0) | +0.3 (+0.2 to +0.4) ‡ | +0.4 (+0.3 to +0.5) | +0.4 (+0.3 to +0.5) |
| Ku band | -9.56 | illumination, matched | +0.4 (+0.3 to +0.6) | -1.1 (-1.2 to -1.0) | +0.3 (+0.2 to +0.4) ‡ | +0.4 (+0.3 to +0.5) | +0.4 (+0.3 to +0.5) |
| Ku band | -4.56 | detection ratio, user data only, 0 dBi | +0.3 (+0.2 to +0.4) | -1.1 (-1.2 to -1.0) | 0.0 (-0.1 to +0.2) ‡ | +0.3 (+0.2 to +0.4) | +0.3 (+0.2 to +0.4) |
| Ku band | -4.56 | detection ratio, user data only, 10 dBi | +0.4 (+0.2 to +0.4) | -1.1 (-1.2 to -1.0) | 0.0 (-0.1 to +0.2) ‡ | +0.3 (+0.2 to +0.4) | +0.3 (+0.2 to +0.4) |
| Ku band | -4.56 | illumination, matched | -0.1 (-0.2 to 0.0) | -1.1 (-1.2 to -1.0) | 0.0 (-0.1 to +0.2) ‡ | +0.3 (+0.2 to +0.4) | +0.3 (+0.2 to +0.4) |
| Ku band | -0.56 | detection ratio, user data only, 0 dBi | 0.0 (-0.2 to +0.1) | -1.2 (-1.2 to -1.1) | +0.2 (+0.1 to +0.2) | +0.2 (+0.2 to +0.2) | +0.2 (+0.2 to +0.2) |
| Ku band | -0.56 | detection ratio, user data only, 10 dBi | 0.0 (-0.1 to +0.1) | -1.2 (-1.2 to -1.1) | +0.2 (+0.1 to +0.2) | +0.2 (+0.2 to +0.2) | +0.2 (+0.2 to +0.2) |
| Ku band | -0.56 | illumination, matched | -0.5 (-0.6 to -0.4) | -1.2 (-1.2 to -1.2) | +0.2 (+0.2 to +0.2) | +0.2 (+0.2 to +0.2) | +0.2 (+0.2 to +0.2) |
| Ku band | 2.44 | detection ratio, user data only, 0 dBi | -0.2 (-0.4 to -0.1) | -1.4 (-1.4 to -1.4) | -0.1 (-0.2 to -0.1) | -0.1 (-0.2 to -0.1) | -0.1 (-0.2 to -0.1) |
| Ku band | 2.44 | detection ratio, user data only, 10 dBi | -0.2 (-0.3 to -0.1) | -1.4 (-1.4 to -1.4) | -0.1 (-0.2 to -0.1) | -0.1 (-0.2 to -0.1) | -0.1 (-0.2 to -0.1) |
| Ku band | 2.44 | illumination, matched | -0.7 (-0.7 to -0.6) | -1.4 (-1.4 to -1.4) | -0.1 (-0.1 to -0.1) | -0.1 (-0.1 to -0.1) | -0.1 (-0.1 to -0.1) |
| Ku band | 4.44 | detection ratio, user data only, 0 dBi | -0.3 (-0.4 to -0.1) | -1.4 (-1.4 to -1.4) ‡ | -0.9 (-0.9 to -0.8) | -0.2 (-0.2 to -0.2) | -0.2 (-0.2 to -0.2) |
| Ku band | 4.44 | detection ratio, user data only, 10 dBi | -0.2 (-0.4 to -0.1) | -1.4 (-1.4 to -1.4) ‡ | -0.9 (-0.9 to -0.8) | -0.2 (-0.2 to -0.2) | -0.2 (-0.2 to -0.2) |
| Ku band | 4.44 | illumination, matched | -0.7 (-0.8 to -0.6) | -1.4 (-1.4 to -1.4) ‡ | -0.9 (-0.9 to -0.9) | -0.2 (-0.2 to -0.2) | -0.2 (-0.2 to -0.2) |
| Ku band | 5.94 | detection ratio, user data only, 0 dBi | -0.6 (-0.7 to -0.5) | -1.6 (-1.7 to -1.6) ‡ | -0.7 (-0.7 to -0.7) | -0.6 (-0.6 to -0.5) | -0.6 (-0.6 to -0.5) |
| Ku band | 5.94 | detection ratio, user data only, 10 dBi | -0.5 (-0.6 to -0.5) | -1.6 (-1.7 to -1.6) ‡ | -0.7 (-0.7 to -0.7) | -0.6 (-0.6 to -0.5) | -0.6 (-0.6 to -0.5) |
| Ku band | 5.94 | illumination, matched | -1.0 (-1.1 to -1.0) | -1.6 (-1.7 to -1.6) ‡ | -0.7 (-0.7 to -0.7) | -0.5 (-0.5 to -0.5) | -0.5 (-0.5 to -0.5) |
| Ku band | 7.44 | detection ratio, user data only, 0 dBi | -0.8 (-0.9 to -0.7) | -1.7 (-1.7 to -1.6) ‡ | -1.4 (-1.4 to -1.3) ‡ | -0.7 (-0.7 to -0.6) ‡ | – |
| Ku band | 7.44 | detection ratio, user data only, 10 dBi | -0.8 (-0.9 to -0.7) | -1.7 (-1.7 to -1.6) ‡ | -1.3 (-1.4 to -1.3) ‡ | -0.7 (-0.7 to -0.6) ‡ | – |
| Ku band | 7.44 | illumination, matched | -1.3 (-1.4 to -1.3) | -1.7 (-1.7 to -1.7) ‡ | -1.4 (-1.4 to -1.4) ‡ | -0.7 (-0.7 to -0.6) ‡ | – |
| Ku band | 8.44 | detection ratio, user data only, 0 dBi | -0.8 (-0.9 to -0.7) | -1.7 (-1.7 to -1.7) ‡ | -0.6 (-0.6 to -0.5) | -0.5 (-0.6 to -0.5) | -0.5 (-0.6 to -0.5) |
| Ku band | 8.44 | detection ratio, user data only, 10 dBi | -0.8 (-0.8 to -0.7) | -1.7 (-1.7 to -1.7) ‡ | -0.6 (-0.6 to -0.5) | -0.5 (-0.6 to -0.5) | -0.5 (-0.6 to -0.5) |
| Ku band | 8.44 | illumination, matched | -1.4 (-1.4 to -1.3) | -1.8 (-1.8 to -1.8) ‡ | -0.6 (-0.6 to -0.6) | -0.6 (-0.6 to -0.6) | -0.6 (-0.6 to -0.6) |
| Ku band | 9.44 | detection ratio, user data only, 0 dBi | -0.9 (-0.9 to -0.8) | -2.0 (-2.0 to -1.9) ‡ | -0.6 (-0.6 to -0.6) | -0.6 (-0.6 to -0.5) | -0.6 (-0.6 to -0.5) |
| Ku band | 9.44 | detection ratio, user data only, 10 dBi | -0.8 (-0.9 to -0.8) | -2.0 (-2.0 to -1.9) ‡ | -0.6 (-0.6 to -0.6) | -0.6 (-0.6 to -0.5) | -0.6 (-0.6 to -0.5) |
| Ku band | 9.44 | illumination, matched | -1.5 (-1.5 to -1.4) | -2.0 (-2.0 to -2.0) ‡ | -0.6 (-0.6 to -0.6) | -0.6 (-0.6 to -0.6) | -0.6 (-0.6 to -0.6) |
| Ku band | 10.24 | detection ratio, user data only, 0 dBi | -1.3 (-1.3 to -1.2) | -2.6 (-2.7 to -2.6) ‡ | -0.7 (-0.7 to -0.7) | -0.7 (-0.7 to -0.6) | -0.7 (-0.7 to -0.6) |
| Ku band | 10.24 | detection ratio, user data only, 10 dBi | -1.3 (-1.3 to -1.2) | -2.6 (-2.6 to -2.6) ‡ | -0.7 (-0.7 to -0.7) | -0.7 (-0.7 to -0.6) | -0.7 (-0.7 to -0.6) |
| Ku band | 10.24 | illumination, matched | -2.0 (-2.0 to -1.9) | -2.7 (-2.7 to -2.7) ‡ | -0.7 (-0.8 to -0.7) | -0.7 (-0.7 to -0.7) | -0.7 (-0.7 to -0.7) |

Targets that are left out of every count and of the other tables, because the stored front lacks D2, D3 or D4 there. The table says which designs meet the target and the rules.

| Case | Target [dB] | D2, stored front | D3, stored front | D4, stored front | D4, Gaussian symbols, seeds with a design | D4, QPSK symbols, seeds with a design | D2, calibrated for QPSK | D3, calibrated for QPSK |
|---|---|---|---|---|---|---|---|---|
| S band | 7.01 | no | no | no | 0 of 3 | 3 of 3 | yes | yes |
| Ku band | 10.94 | no | no | yes | 2 of 3 | 3 of 3 | yes | yes |
| Ku band | 11.44 | no | no | no | 0 of 3 | 3 of 3 | no | no |

## What was computed

- **D4.** `satisac.study.point`, the function behind the stored fronts, with the same aim, rules, amplitude ladder, calibration and starting precoder, and 3 × 256 symbols. Three things differ with QPSK. All streams of the starting precoder, its sensing streams included, are QPSK. The streams of a block are not made exactly orthogonal, because that would change the alphabet; the table has a control for this. The amplitude caps still come from the test signal of the study, a constant envelope with uniform phases.
- **D2 and D3.** The precoders are made again as for the stored fronts (they are not stored) and driven by streams of either alphabet; these precoders are not calibrated again. In a second run the same search and calibration measure a QPSK block instead of the Gaussian one (marked calibrated again); the model inside the designs and the drive cap per element stay those for Gaussian signals. At Ku band 4.44 dB, Ku band 5.94 dB this calibration alternated between designs above the error-vector rule and designs below the SINDR target and left D3 without one of its own; there it was repeated without the step that raises the limit of a design far below the rule. Where this calibration was repeated, or ended further above the target than the detection report ranks, D3 was searched once more for QPSK (marked searched again) over 8 limits of the error-vector magnitude of the design, and of the admissible designs the one that illuminates most was kept. First seed, against the design calibrated again: Ku band -9.56 dB (error-vector magnitude 17.4 instead of 16.1 %, SINDR +0.00 instead of +0.24 dB from the target, illumination after pulse shaping +0.10 dB); Ku band -4.56 dB (error-vector magnitude 17.5 instead of 13.8 %, SINDR +0.03 instead of +0.25 dB from the target, illumination after pulse shaping +0.28 dB); Ku band 4.44 dB (error-vector magnitude 17.2 instead of 10.8 %, SINDR +0.09 instead of +0.03 dB from the target, illumination after pulse shaping +0.67 dB); Ku band 5.94 dB (error-vector magnitude 17.3 instead of 12.9 %, SINDR +0.02 instead of +0.03 dB from the target, illumination after pulse shaping +0.19 dB); Ku band 7.44 dB (error-vector magnitude 17.5 instead of 14.5 %, SINDR +0.16 instead of +1.77 dB from the target, illumination after pulse shaping +0.72 dB). Leakage ratio, mask margin and detection values are read on a block of 2048 symbols per seed, as in the study; SINDR and error-vector magnitude on a block of 16384 symbols, which here is not normalised (neither alphabet).
- **Largest common drive.** For the linear designs the drive of all elements is changed together up to the point where a rule or the SINDR target, measured on the 16384-symbol block of the first seed, stops it. The cap per element, which the study takes from a Gaussian test signal, is not applied here, so this is an upper estimate of what a new calibration of the drive alone could gain, for both alphabets. Changes up to 6 dB are searched; where nothing stops the drive below that, the value is a lower limit and is marked ≥.
- **Variants of D3 for QPSK.** The stored precoder, the one calibrated again and, where there is one, the one searched again, each as it is and at its largest common drive; a variant counts if it meets the target and the rule on the block of the first seed. These are the designs that were tried, not a search for the best D3 for QPSK.
- **Seeds.** 20261222, 20261301, 20261302; the first is the stored one. A seed draws the symbols of D4 and the blocks on which the linear designs are read. The precoders of D2 and D3 are those of the stored seed.
- **Admissible** means that the SINDR target and the error-vector rule are met as measured. The leakage ratio and the mask are enforced by the drive caps, and the readings of the short blocks are listed, as in the study.

## Control: Gaussian symbols and the stored seed

The same route with Gaussian symbols reproduces the stored illuminations and detection ratios within the accepted 0.05 dB. Largest deviation of an illumination and of a detection ratio: D4 1.3e-05 and 1.3e-05 dB; D2 1.6e-05 and 1.6e-05 dB; D3 1.1e-05 and 1.2e-05 dB.

| Case | Target [dB] | Design | Illumination, symbol rate [dB] | Illumination, matched [dB] | SINDR [dB] | EVM [% points] | Share explained by data | Detection ratio, data only, 0 dBi [dB] |
|---|---|---|---|---|---|---|---|---|
| S band | -14.79 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +8.2e-08 | -3.8e-06 |
| S band | -14.79 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +2.2e-08 | +4.6e-06 |
| S band | -14.79 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -1.4e-08 | -4.0e-06 |
| S band | -9.79 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.3e-07 | +3.4e-06 |
| S band | -9.79 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +3.1e-08 | -5.1e-07 |
| S band | -9.79 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +6.5e-09 | -9.8e-07 |
| S band | -5.79 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +3.1e-07 | +1.2e-06 |
| S band | -5.79 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.0e-08 | -1.2e-05 |
| S band | -5.79 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -1.3e-08 | +1.1e-06 |
| S band | -2.79 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +2.5e-07 | -2.9e-06 |
| S band | -2.79 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +1.6e-08 | -1.3e-05 |
| S band | -2.79 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +2.1e-08 | -3.4e-06 |
| S band | -0.29 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +5.9e-08 | -5.7e-06 |
| S band | -0.29 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +2.4e-08 | -1.1e-05 |
| S band | -0.29 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +2.6e-08 | -3.7e-06 |
| S band | 1.71 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.1e-07 | +7.5e-08 |
| S band | 1.71 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.6e-08 | +6.1e-06 |
| S band | 1.71 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +1.3e-09 | -1.0e-05 |
| S band | 3.21 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +1.8e-07 | +6.0e-06 |
| S band | 3.21 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.8e-10 | +1.6e-05 |
| S band | 3.21 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.9e-08 | +1.0e-05 |
| S band | 4.21 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -1.9e-08 | +1.7e-06 |
| S band | 4.21 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.6e-09 | +2.8e-06 |
| S band | 4.21 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.5e-08 | +8.0e-06 |
| S band | 5.21 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +1.1e-07 | +4.3e-07 |
| S band | 5.21 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.9e-08 | +6.3e-07 |
| S band | 5.21 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +1.4e-09 | +1.6e-06 |
| S band | 6.01 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.4e-07 | -1.2e-06 |
| S band | 6.01 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +3.3e-08 | -1.5e-06 |
| S band | 6.01 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.2e-08 | +1.4e-06 |
| S band | 6.61 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.2e-07 | -2.7e-06 |
| S band | 6.61 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.6e-08 | -3.4e-06 |
| S band | 6.61 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.0e-08 | -1.7e-06 |
| Ku band | -9.56 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.8e-07 | +9.9e-07 |
| Ku band | -9.56 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.9e-09 | -5.1e-06 |
| Ku band | -9.56 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.6e-08 | -6.6e-07 |
| Ku band | -4.56 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.0e-07 | -4.4e-06 |
| Ku band | -4.56 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -1.3e-09 | -2.2e-06 |
| Ku band | -4.56 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -1.7e-08 | +6.9e-06 |
| Ku band | -0.56 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.6e-08 | +6.0e-06 |
| Ku band | -0.56 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.3e-08 | -7.2e-06 |
| Ku band | -0.56 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.6e-08 | +3.7e-06 |
| Ku band | 2.44 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -2.4e-07 | +6.4e-06 |
| Ku band | 2.44 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +1.6e-08 | -5.6e-06 |
| Ku band | 2.44 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.9e-08 | -2.7e-06 |
| Ku band | 4.44 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +2.5e-07 | +4.1e-06 |
| Ku band | 4.44 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +2.8e-08 | -1.0e-05 |
| Ku band | 4.44 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.5e-08 | +1.4e-06 |
| Ku band | 5.94 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +3.3e-07 | +9.8e-06 |
| Ku band | 5.94 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -7.1e-10 | -2.5e-07 |
| Ku band | 5.94 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -3.6e-08 | +8.2e-06 |
| Ku band | 7.44 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.5e-07 | +2.2e-06 |
| Ku band | 7.44 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -5.9e-09 | -9.5e-06 |
| Ku band | 7.44 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +1.2e-08 | -1.1e-05 |
| Ku band | 8.44 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +5.3e-08 | -6.2e-06 |
| Ku band | 8.44 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -1.6e-08 | -9.7e-06 |
| Ku band | 8.44 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +3.5e-08 | -1.1e-05 |
| Ku band | 9.44 | D4 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +3.7e-07 | +1.1e-05 |
| Ku band | 9.44 | D2 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | -4.6e-08 | -8.1e-06 |
| Ku band | 9.44 | D3 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +0.0e+00 | +4.1e-08 | -6.9e-06 |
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
| S band | -9.79 | Gaussian | 20261222 | yes | 1 | -9.75 | 17.3 | 23.98 | 6.86 | -2.52 | -2.95 | -2.99 | 0.863 |
| S band | -9.79 | Gaussian | 20261301 | yes | 1 | -9.78 | 17.3 | 23.90 | 5.59 | -2.38 | -2.82 | -2.86 | 0.863 |
| S band | -9.79 | Gaussian | 20261302 | yes | 1 | -9.75 | 17.3 | 24.10 | 6.52 | -2.29 | -2.69 | -2.73 | 0.872 |
| S band | -9.79 | QPSK | 20261222 | yes | 1 | -9.75 | 17.1 | 23.78 | 6.08 | -1.06 | -1.49 | -1.54 | 0.989 |
| S band | -9.79 | QPSK | 20261301 | yes | 1 | -9.75 | 17.1 | 24.23 | 6.35 | -1.06 | -1.44 | -1.49 | 0.990 |
| S band | -9.79 | QPSK | 20261302 | yes | 1 | -9.75 | 17.2 | 24.34 | 7.14 | -1.05 | -1.43 | -1.48 | 0.990 |
| S band | -5.79 | Gaussian | 20261222 | yes | 1 | -5.75 | 17.2 | 23.96 | 6.95 | -2.40 | -2.83 | -2.87 | 0.855 |
| S band | -5.79 | Gaussian | 20261301 | yes | 1 | -5.75 | 17.2 | 23.95 | 5.67 | -2.29 | -2.73 | -2.77 | 0.858 |
| S band | -5.79 | Gaussian | 20261302 | yes | 1 | -5.75 | 17.2 | 24.07 | 6.58 | -2.21 | -2.62 | -2.65 | 0.866 |
| S band | -5.79 | QPSK | 20261222 | yes | 1 | -5.75 | 17.2 | 23.78 | 6.21 | -1.17 | -1.61 | -1.66 | 0.989 |
| S band | -5.79 | QPSK | 20261301 | yes | 1 | -5.74 | 17.0 | 24.20 | 6.37 | -1.18 | -1.57 | -1.61 | 0.991 |
| S band | -5.79 | QPSK | 20261302 | yes | 1 | -5.75 | 17.3 | 24.29 | 7.13 | -1.17 | -1.55 | -1.59 | 0.990 |
| S band | -2.79 | Gaussian | 20261222 | yes | 1 | -2.75 | 17.2 | 23.95 | 6.95 | -2.46 | -2.89 | -2.93 | 0.853 |
| S band | -2.79 | Gaussian | 20261301 | yes | 1 | -2.74 | 17.1 | 23.96 | 5.81 | -2.36 | -2.81 | -2.84 | 0.858 |
| S band | -2.79 | Gaussian | 20261302 | yes | 1 | -2.75 | 17.2 | 24.06 | 6.71 | -2.29 | -2.70 | -2.74 | 0.864 |
| S band | -2.79 | QPSK | 20261222 | yes | 1 | -2.75 | 17.3 | 23.80 | 6.39 | -1.37 | -1.81 | -1.85 | 0.989 |
| S band | -2.79 | QPSK | 20261301 | yes | 1 | -2.75 | 17.2 | 24.18 | 6.40 | -1.37 | -1.77 | -1.80 | 0.989 |
| S band | -2.79 | QPSK | 20261302 | yes | 1 | -2.75 | 17.3 | 24.23 | 7.12 | -1.37 | -1.76 | -1.79 | 0.990 |
| S band | -0.29 | Gaussian | 20261222 | yes | 1 | -0.25 | 17.2 | 23.96 | 6.95 | -2.65 | -3.08 | -3.12 | 0.852 |
| S band | -0.29 | Gaussian | 20261301 | yes | 1 | -0.24 | 17.3 | 23.98 | 5.88 | -2.55 | -2.99 | -3.03 | 0.858 |
| S band | -0.29 | Gaussian | 20261302 | yes | 1 | -0.25 | 17.2 | 24.05 | 6.89 | -2.49 | -2.92 | -2.95 | 0.864 |
| S band | -0.29 | QPSK | 20261222 | yes | 1 | -0.26 | 16.9 | 23.83 | 6.55 | -1.68 | -2.13 | -2.17 | 0.988 |
| S band | -0.29 | QPSK | 20261301 | yes | 1 | -0.25 | 17.2 | 24.16 | 6.46 | -1.69 | -2.09 | -2.13 | 0.989 |
| S band | -0.29 | QPSK | 20261302 | yes | 1 | -0.25 | 17.2 | 24.18 | 7.13 | -1.68 | -2.08 | -2.12 | 0.989 |
| S band | 1.71 | Gaussian | 20261222 | yes | 1 | 1.75 | 17.2 | 23.96 | 7.03 | -2.97 | -3.41 | -3.44 | 0.854 |
| S band | 1.71 | Gaussian | 20261301 | yes | 1 | 1.75 | 17.2 | 23.97 | 6.12 | -2.87 | -3.32 | -3.35 | 0.862 |
| S band | 1.71 | Gaussian | 20261302 | yes | 1 | 1.75 | 17.2 | 24.04 | 7.04 | -2.83 | -3.25 | -3.28 | 0.866 |
| S band | 1.71 | QPSK | 20261222 | yes | 1 | 1.75 | 17.5 | 23.87 | 6.73 | -2.12 | -2.57 | -2.61 | 0.985 |
| S band | 1.71 | QPSK | 20261301 | yes | 1 | 1.75 | 17.4 | 24.13 | 6.64 | -2.13 | -2.54 | -2.57 | 0.986 |
| S band | 1.71 | QPSK | 20261302 | yes | 1 | 1.75 | 17.4 | 24.15 | 7.14 | -2.12 | -2.53 | -2.56 | 0.986 |
| S band | 1.71 | Gaussian, not orthogonal | 20261222 | yes | 1 | 1.75 | 17.2 | 23.95 | 7.27 | -3.00 | -3.45 | -3.48 | 0.848 |
| S band | 3.21 | Gaussian | 20261222 | yes | 1 | 3.25 | 17.2 | 23.98 | 7.07 | -3.39 | -3.83 | -3.86 | 0.856 |
| S band | 3.21 | Gaussian | 20261301 | yes | 1 | 3.25 | 17.2 | 24.00 | 6.27 | -3.29 | -3.74 | -3.77 | 0.866 |
| S band | 3.21 | Gaussian | 20261302 | yes | 1 | 3.25 | 17.2 | 24.05 | 7.25 | -3.26 | -3.69 | -3.72 | 0.868 |
| S band | 3.21 | QPSK | 20261222 | yes | 1 | 3.25 | 17.2 | 23.92 | 6.94 | -2.63 | -3.08 | -3.11 | 0.981 |
| S band | 3.21 | QPSK | 20261301 | yes | 1 | 3.25 | 17.2 | 24.10 | 6.67 | -2.62 | -3.04 | -3.07 | 0.982 |
| S band | 3.21 | QPSK | 20261302 | yes | 1 | 3.25 | 17.2 | 24.12 | 7.20 | -2.62 | -3.03 | -3.06 | 0.982 |
| S band | 4.21 | Gaussian | 20261222 | yes | 1 | 4.25 | 17.2 | 23.98 | 7.06 | -3.81 | -4.26 | -4.28 | 0.857 |
| S band | 4.21 | Gaussian | 20261301 | yes | 1 | 4.25 | 17.2 | 23.99 | 6.33 | -3.71 | -4.17 | -4.19 | 0.868 |
| S band | 4.21 | Gaussian | 20261302 | yes | 1 | 4.25 | 17.4 | 24.07 | 7.33 | -3.70 | -4.13 | -4.16 | 0.867 |
| S band | 4.21 | QPSK | 20261222 | yes | 1 | 4.25 | 17.2 | 23.96 | 7.06 | -3.09 | -3.54 | -3.57 | 0.980 |
| S band | 4.21 | QPSK | 20261301 | yes | 1 | 4.25 | 17.2 | 24.07 | 6.72 | -3.08 | -3.51 | -3.53 | 0.981 |
| S band | 4.21 | QPSK | 20261302 | yes | 1 | 4.25 | 17.2 | 24.10 | 7.19 | -3.08 | -3.49 | -3.52 | 0.981 |
| S band | 5.21 | Gaussian | 20261222 | yes | 1 | 5.25 | 17.4 | 23.97 | 7.14 | -4.42 | -4.87 | -4.90 | 0.850 |
| S band | 5.21 | Gaussian | 20261301 | yes | 1 | 5.25 | 17.4 | 24.00 | 6.44 | -4.33 | -4.79 | -4.81 | 0.863 |
| S band | 5.21 | Gaussian | 20261302 | yes | 1 | 5.26 | 17.2 | 24.06 | 7.27 | -4.35 | -4.78 | -4.80 | 0.859 |
| S band | 5.21 | QPSK | 20261222 | yes | 1 | 5.25 | 17.2 | 23.99 | 7.09 | -3.71 | -4.16 | -4.19 | 0.980 |
| S band | 5.21 | QPSK | 20261301 | yes | 1 | 5.25 | 17.2 | 24.07 | 6.88 | -3.70 | -4.12 | -4.15 | 0.980 |
| S band | 5.21 | QPSK | 20261302 | yes | 1 | 5.25 | 17.2 | 24.06 | 7.23 | -3.69 | -4.11 | -4.14 | 0.980 |
| S band | 6.01 | Gaussian | 20261222 | yes | 1 | 6.05 | 17.2 | 23.98 | 7.11 | -5.18 | -5.63 | -5.65 | 0.841 |
| S band | 6.01 | Gaussian | 20261301 | yes | 1 | 6.05 | 17.2 | 24.00 | 6.55 | -5.10 | -5.56 | -5.58 | 0.855 |
| S band | 6.01 | Gaussian | 20261302 | yes | 1 | 6.05 | 17.2 | 24.05 | 7.16 | -5.16 | -5.59 | -5.61 | 0.847 |
| S band | 6.01 | QPSK | 20261222 | yes | 1 | 6.05 | 17.2 | 24.01 | 6.99 | -4.39 | -4.84 | -4.86 | 0.980 |
| S band | 6.01 | QPSK | 20261301 | yes | 1 | 6.05 | 17.2 | 24.07 | 6.95 | -4.36 | -4.79 | -4.82 | 0.980 |
| S band | 6.01 | QPSK | 20261302 | yes | 1 | 6.05 | 17.2 | 24.03 | 7.14 | -4.35 | -4.78 | -4.80 | 0.979 |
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
| Ku band | -4.56 | Gaussian | 20261222 | yes | 0.9 | -4.52 | 17.3 | 23.67 | 7.13 | -2.49 | -2.91 | -2.95 | 0.859 |
| Ku band | -4.56 | Gaussian | 20261301 | yes | 0.9 | -4.54 | 17.2 | 23.64 | 4.65 | -2.39 | -2.82 | -2.86 | 0.860 |
| Ku band | -4.56 | Gaussian | 20261302 | yes | 0.9 | -4.52 | 17.5 | 23.91 | 6.31 | -2.25 | -2.66 | -2.70 | 0.869 |
| Ku band | -4.56 | QPSK | 20261222 | yes | 0.95 | -4.52 | 17.3 | 21.31 | 3.18 | -0.66 | -1.07 | -1.15 | 0.991 |
| Ku band | -4.56 | QPSK | 20261301 | yes | 0.925 | -4.52 | 17.2 | 22.92 | 5.80 | -0.89 | -1.27 | -1.33 | 0.991 |
| Ku band | -4.56 | QPSK | 20261302 | yes | 0.95 | -4.52 | 17.4 | 21.87 | 4.42 | -0.66 | -1.01 | -1.08 | 0.991 |
| Ku band | -0.56 | Gaussian | 20261222 | yes | 0.95 | -0.52 | 17.2 | 21.41 | 4.21 | -2.23 | -2.64 | -2.70 | 0.862 |
| Ku band | -0.56 | Gaussian | 20261301 | yes | 0.95 | -0.55 | 17.1 | 21.45 | 2.06 | -2.07 | -2.49 | -2.55 | 0.861 |
| Ku band | -0.56 | Gaussian | 20261302 | yes | 0.95 | -0.52 | 17.2 | 21.64 | 3.47 | -2.01 | -2.40 | -2.46 | 0.872 |
| Ku band | -0.56 | QPSK | 20261222 | yes | 0.95 | -0.53 | 17.4 | 21.31 | 3.17 | -0.79 | -1.21 | -1.28 | 0.990 |
| Ku band | -0.56 | QPSK | 20261301 | yes | 0.95 | -0.52 | 17.2 | 21.69 | 4.31 | -0.80 | -1.17 | -1.24 | 0.992 |
| Ku band | -0.56 | QPSK | 20261302 | yes | 0.95 | -0.53 | 17.4 | 21.81 | 4.39 | -0.79 | -1.15 | -1.22 | 0.991 |
| Ku band | 2.44 | Gaussian | 20261222 | yes | 0.975 | 2.48 | 17.2 | 19.98 | 2.48 | -2.17 | -2.54 | -2.61 | 0.861 |
| Ku band | 2.44 | Gaussian | 20261301 | yes | 0.975 | 2.45 | 17.2 | 20.06 | 0.60 | -2.01 | -2.39 | -2.47 | 0.861 |
| Ku band | 2.44 | Gaussian | 20261302 | yes | 0.975 | 2.48 | 17.2 | 20.20 | 1.83 | -1.97 | -2.32 | -2.40 | 0.872 |
| Ku band | 2.44 | QPSK | 20261222 | yes | 0.975 | 2.48 | 17.2 | 19.92 | 1.66 | -0.80 | -1.18 | -1.27 | 0.991 |
| Ku band | 2.44 | QPSK | 20261301 | yes | 0.975 | 2.48 | 17.4 | 20.24 | 2.49 | -0.81 | -1.15 | -1.23 | 0.992 |
| Ku band | 2.44 | QPSK | 20261302 | yes | 0.975 | 2.48 | 17.3 | 20.34 | 2.68 | -0.81 | -1.13 | -1.21 | 0.992 |
| Ku band | 4.44 | Gaussian | 20261222 | yes | 1 | 4.47 | 17.5 | 17.56 | -0.35 | -2.51 | -2.73 | -2.85 | 0.867 |
| Ku band | 4.44 | Gaussian | 20261301 | yes | 1 | 4.45 | 17.4 | 17.66 | -1.87 | -2.12 | -2.36 | -2.48 | 0.864 |
| Ku band | 4.44 | Gaussian | 20261302 | yes | 1 | 4.47 | 17.3 | 17.79 | -0.87 | -2.38 | -2.60 | -2.72 | 0.881 |
| Ku band | 4.44 | QPSK | 20261222 | yes | 0.975 | 4.48 | 17.2 | 19.95 | 1.77 | -1.07 | -1.46 | -1.54 | 0.989 |
| Ku band | 4.44 | QPSK | 20261301 | yes | 0.975 | 4.48 | 17.2 | 20.27 | 2.59 | -1.08 | -1.42 | -1.49 | 0.990 |
| Ku band | 4.44 | QPSK | 20261302 | yes | 0.975 | 4.48 | 17.2 | 20.28 | 2.67 | -1.08 | -1.41 | -1.48 | 0.991 |
| Ku band | 5.94 | Gaussian | 20261222 | yes | 1 | 5.98 | 17.3 | 17.57 | -0.29 | -2.33 | -2.57 | -2.68 | 0.859 |
| Ku band | 5.94 | Gaussian | 20261301 | yes | 1 | 5.95 | 17.2 | 17.66 | -1.63 | -2.23 | -2.48 | -2.59 | 0.859 |
| Ku band | 5.94 | Gaussian | 20261302 | yes | 1 | 5.98 | 17.2 | 17.78 | -0.86 | -2.17 | -2.41 | -2.51 | 0.871 |
| Ku band | 5.94 | QPSK | 20261222 | yes | 1 | 5.98 | 17.5 | 17.62 | -0.77 | -1.15 | -1.41 | -1.53 | 0.990 |
| Ku band | 5.94 | QPSK | 20261301 | yes | 1 | 5.98 | 17.1 | 17.83 | -0.24 | -1.17 | -1.39 | -1.50 | 0.991 |
| Ku band | 5.94 | QPSK | 20261302 | yes | 1 | 5.98 | 17.1 | 17.86 | -0.13 | -1.18 | -1.39 | -1.50 | 0.991 |
| Ku band | 5.94 | Gaussian, not orthogonal | 20261222 | yes | 1 | 5.99 | 17.1 | 17.61 | -0.06 | -2.40 | -2.64 | -2.75 | 0.854 |
| Ku band | 7.44 | Gaussian | 20261222 | yes | 1 | 7.47 | 17.3 | 17.60 | -0.24 | -2.43 | -2.68 | -2.78 | 0.846 |
| Ku band | 7.44 | Gaussian | 20261301 | yes | 1 | 7.48 | 17.3 | 17.69 | -1.42 | -2.31 | -2.57 | -2.68 | 0.854 |
| Ku band | 7.44 | Gaussian | 20261302 | yes | 1 | 7.48 | 17.4 | 17.77 | -0.75 | -2.27 | -2.51 | -2.61 | 0.856 |
| Ku band | 7.44 | QPSK | 20261222 | yes | 1 | 7.44 | 15.6 | 17.66 | -0.51 | -1.57 | -1.84 | -1.95 | 0.982 |
| Ku band | 7.44 | QPSK | 20261301 | yes | 1 | 7.48 | 17.2 | 17.84 | -0.04 | -1.59 | -1.81 | -1.91 | 0.980 |
| Ku band | 7.44 | QPSK | 20261302 | yes | 1 | 7.45 | 15.3 | 17.82 | -0.12 | -1.58 | -1.81 | -1.90 | 0.983 |
| Ku band | 8.44 | Gaussian | 20261222 | yes | 1 | 8.48 | 17.2 | 17.61 | -0.27 | -2.82 | -3.08 | -3.18 | 0.843 |
| Ku band | 8.44 | Gaussian | 20261301 | yes | 1 | 8.48 | 17.2 | 17.71 | -1.27 | -2.71 | -2.98 | -3.07 | 0.852 |
| Ku band | 8.44 | Gaussian | 20261302 | yes | 1 | 8.48 | 17.2 | 17.77 | -0.67 | -2.68 | -2.93 | -3.02 | 0.853 |
| Ku band | 8.44 | QPSK | 20261222 | yes | 1 | 8.46 | 15.4 | 17.70 | -0.45 | -1.98 | -2.25 | -2.36 | 0.982 |
| Ku band | 8.44 | QPSK | 20261301 | yes | 1 | 8.48 | 17.2 | 17.79 | -0.03 | -1.98 | -2.21 | -2.31 | 0.979 |
| Ku band | 8.44 | QPSK | 20261302 | yes | 1 | 8.48 | 17.2 | 17.79 | -0.07 | -1.98 | -2.21 | -2.31 | 0.979 |
| Ku band | 9.44 | Gaussian | 20261222 | yes | 1 | 9.48 | 17.2 | 17.63 | -0.11 | -3.35 | -3.62 | -3.71 | 0.837 |
| Ku band | 9.44 | Gaussian | 20261301 | yes | 1 | 9.48 | 17.2 | 17.72 | -1.06 | -3.25 | -3.52 | -3.62 | 0.847 |
| Ku band | 9.44 | Gaussian | 20261302 | yes | 1 | 9.48 | 17.2 | 17.75 | -0.53 | -3.25 | -3.50 | -3.59 | 0.848 |
| Ku band | 9.44 | QPSK | 20261222 | yes | 1 | 9.48 | 17.2 | 17.72 | -0.38 | -2.50 | -2.78 | -2.87 | 0.978 |
| Ku band | 9.44 | QPSK | 20261301 | yes | 1 | 9.48 | 17.2 | 17.78 | -0.06 | -2.49 | -2.73 | -2.82 | 0.979 |
| Ku band | 9.44 | QPSK | 20261302 | yes | 1 | 9.48 | 17.2 | 17.75 | -0.09 | -2.49 | -2.73 | -2.82 | 0.978 |
| Ku band | 10.24 | Gaussian | 20261222 | yes | 1 | 10.28 | 17.2 | 17.65 | -0.20 | -3.95 | -4.22 | -4.31 | 0.829 |
| Ku band | 10.24 | Gaussian | 20261301 | yes | 1 | 10.28 | 17.2 | 17.71 | -0.95 | -3.89 | -4.17 | -4.26 | 0.840 |
| Ku band | 10.24 | Gaussian | 20261302 | yes | 1 | 10.28 | 17.2 | 17.75 | -0.48 | -3.94 | -4.19 | -4.28 | 0.838 |
| Ku band | 10.24 | QPSK | 20261222 | yes | 1 | 10.28 | 17.2 | 17.72 | -0.36 | -3.03 | -3.31 | -3.41 | 0.978 |
| Ku band | 10.24 | QPSK | 20261301 | yes | 1 | 10.28 | 17.2 | 17.80 | -0.12 | -3.02 | -3.27 | -3.35 | 0.978 |
| Ku band | 10.24 | QPSK | 20261302 | yes | 1 | 10.28 | 17.2 | 17.72 | -0.12 | -3.03 | -3.27 | -3.35 | 0.978 |

Gaussian symbols: 63 of 63 searches end with an admissible design. Readings of the leakage ratio and the mask: leakage ratio short in 18, by up to 0.10 dB; mask short in 18, by up to 1.87 dB; removing the largest one would cost 0.26 dB of output power, estimated as in the detection report.

QPSK symbols: 63 of 63 searches end with an admissible design. Readings of the leakage ratio and the mask: leakage ratio short in 9, by up to 0.22 dB; mask short in 15, by up to 0.77 dB; removing the largest one would cost 0.11 dB of output power, estimated as in the detection report.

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
| S band | -9.79 | D2 | Gaussian | 2 of 3 | -0.68 (-0.69 to -0.68) ‡ | 17.48 (17.27 to 17.79) | 25.58 (25.47 to 25.65) | 12.49 (12.42 to 12.62) | -4.35 (-4.36 to -4.34) | -4.34 (-4.39 to -4.26) | -4.37 (-4.42 to -4.29) | 0.984 (0.984 to 0.984) |
| S band | -9.79 | D2 | QPSK | 3 of 3 | -0.70 (-0.71 to -0.69) ‡ | 15.52 (15.47 to 15.57) | 26.80 (26.72 to 26.87) | 13.19 (13.13 to 13.25) | -4.04 (-4.05 to -4.04) | -4.13 (-4.22 to -4.06) | -4.15 (-4.23 to -4.08) | 0.994 (0.994 to 0.995) |
| S band | -9.79 | D2 | QPSK, calibrated again | 3 of 3 | -1.07 (-1.09 to -1.06) ‡ | 17.11 (17.06 to 17.17) | 26.19 (26.11 to 26.26) | 12.57 (12.53 to 12.64) | -3.76 (-3.77 to -3.76) | -3.85 (-3.93 to -3.78) | -3.87 (-3.96 to -3.81) | 0.993 (0.993 to 0.993) |
| S band | -9.79 | D3 | Gaussian | 1 of 3 | -9.80 (-9.80 to -9.79) | 17.45 (17.29 to 17.69) | 24.08 (23.96 to 24.19) | 10.88 (10.72 to 10.99) | -3.37 (-3.38 to -3.36) | -3.36 (-3.43 to -3.31) | -3.41 (-3.48 to -3.36) | 0.973 (0.971 to 0.974) |
| S band | -9.79 | D3 | QPSK | 0 of 3 | -9.81 (-9.82 to -9.80) § | 14.32 (14.24 to 14.37) | 26.18 (26.10 to 26.26) | 12.06 (12.06 to 12.08) | -2.73 (-2.73 to -2.72) | -2.92 (-2.96 to -2.87) | -2.94 (-2.99 to -2.90) | 0.993 (0.993 to 0.993) |
| S band | -9.79 | D3 | QPSK, calibrated again | 3 of 3 | -9.71 (-9.72 to -9.71) | 17.20 (17.12 to 17.25) | 25.34 (25.23 to 25.44) | 11.60 (11.55 to 11.62) | -2.87 (-2.88 to -2.87) | -2.98 (-3.04 to -2.92) | -3.02 (-3.07 to -2.96) | 0.988 (0.988 to 0.988) |
| S band | -5.79 | D2 | Gaussian | 2 of 3 | -0.62 (-0.63 to -0.61) ‡ | 17.44 (17.22 to 17.74) | 25.58 (25.47 to 25.65) | 12.49 (12.42 to 12.62) | -4.36 (-4.37 to -4.35) | -4.35 (-4.40 to -4.27) | -4.38 (-4.43 to -4.31) | 0.984 (0.984 to 0.984) |
| S band | -5.79 | D2 | QPSK | 3 of 3 | -0.63 (-0.65 to -0.62) ‡ | 15.47 (15.42 to 15.52) | 26.80 (26.72 to 26.87) | 13.19 (13.13 to 13.25) | -4.06 (-4.06 to -4.05) | -4.14 (-4.23 to -4.07) | -4.16 (-4.25 to -4.09) | 0.994 (0.994 to 0.995) |
| S band | -5.79 | D2 | QPSK, calibrated again | 3 of 3 | -1.26 (-1.27 to -1.25) ‡ | 17.24 (17.18 to 17.30) | 26.20 (26.12 to 26.27) | 12.57 (12.53 to 12.65) | -3.73 (-3.74 to -3.73) | -3.82 (-3.91 to -3.76) | -3.85 (-3.93 to -3.78) | 0.993 (0.993 to 0.993) |
| S band | -5.79 | D3 | Gaussian | 0 of 3 | -5.81 (-5.81 to -5.80) | 17.39 (17.28 to 17.58) | 24.05 (23.95 to 24.16) | 10.88 (10.73 to 11.07) | -3.52 (-3.53 to -3.51) | -3.52 (-3.59 to -3.47) | -3.57 (-3.64 to -3.52) | 0.974 (0.972 to 0.975) |
| S band | -5.79 | D3 | QPSK | 0 of 3 | -5.81 (-5.82 to -5.80) § | 14.40 (14.33 to 14.44) | 25.78 (25.69 to 25.85) | 11.85 (11.82 to 11.90) | -2.97 (-2.97 to -2.96) | -3.13 (-3.18 to -3.07) | -3.16 (-3.21 to -3.10) | 0.992 (0.992 to 0.992) |
| S band | -5.79 | D3 | QPSK, calibrated again | 3 of 3 | -5.74 (-5.75 to -5.72) | 17.08 (16.96 to 17.16) | 25.19 (25.10 to 25.28) | 11.56 (11.46 to 11.63) | -3.05 (-3.05 to -3.04) | -3.14 (-3.20 to -3.08) | -3.18 (-3.24 to -3.12) | 0.988 (0.988 to 0.989) |
| S band | -2.79 | D2 | Gaussian | 2 of 3 | -0.65 (-0.66 to -0.64) ‡ | 17.46 (17.24 to 17.76) | 25.58 (25.47 to 25.65) | 12.49 (12.42 to 12.62) | -4.35 (-4.36 to -4.34) | -4.34 (-4.39 to -4.27) | -4.37 (-4.42 to -4.30) | 0.984 (0.984 to 0.984) |
| S band | -2.79 | D2 | QPSK | 3 of 3 | -0.67 (-0.68 to -0.65) ‡ | 15.49 (15.45 to 15.55) | 26.80 (26.72 to 26.87) | 13.19 (13.13 to 13.25) | -4.05 (-4.06 to -4.04) | -4.14 (-4.22 to -4.06) | -4.16 (-4.24 to -4.08) | 0.994 (0.994 to 0.995) |
| S band | -2.79 | D2 | QPSK, calibrated again | 3 of 3 | -0.87 (-0.89 to -0.86) ‡ | 16.97 (16.91 to 17.03) | 26.19 (26.11 to 26.25) | 12.57 (12.53 to 12.63) | -3.79 (-3.80 to -3.79) | -3.88 (-3.96 to -3.81) | -3.90 (-3.99 to -3.84) | 0.993 (0.993 to 0.993) |
| S band | -2.79 | D3 | Gaussian | 0 of 3 | -2.81 (-2.82 to -2.81) | 17.42 (17.32 to 17.60) | 24.06 (23.95 to 24.15) | 10.91 (10.80 to 11.10) | -3.72 (-3.72 to -3.70) | -3.72 (-3.78 to -3.67) | -3.77 (-3.83 to -3.72) | 0.975 (0.974 to 0.977) |
| S band | -2.79 | D3 | QPSK | 2 of 3 | -2.79 (-2.80 to -2.78) § | 14.80 (14.72 to 14.85) | 25.35 (25.26 to 25.42) | 11.67 (11.61 to 11.77) | -3.28 (-3.29 to -3.28) | -3.40 (-3.47 to -3.34) | -3.43 (-3.50 to -3.37) | 0.991 (0.991 to 0.991) |
| S band | -2.79 | D3 | QPSK, calibrated again | 3 of 3 | -2.75 (-2.77 to -2.75) | 17.22 (17.13 to 17.28) | 25.00 (24.91 to 25.09) | 11.42 (11.38 to 11.51) | -3.29 (-3.29 to -3.28) | -3.37 (-3.43 to -3.30) | -3.40 (-3.47 to -3.34) | 0.989 (0.988 to 0.989) |
| S band | -0.29 | D2 | Gaussian | 2 of 3 | 0.17 (0.16 to 0.17) ‡ | 17.41 (17.18 to 17.72) | 25.33 (25.22 to 25.39) | 12.26 (12.19 to 12.38) | -4.40 (-4.41 to -4.39) | -4.39 (-4.43 to -4.31) | -4.42 (-4.46 to -4.35) | 0.984 (0.984 to 0.984) |
| S band | -0.29 | D2 | QPSK | 3 of 3 | 0.16 (0.15 to 0.17) ‡ | 15.37 (15.32 to 15.42) | 26.47 (26.40 to 26.54) | 12.89 (12.83 to 12.92) | -4.09 (-4.10 to -4.08) | -4.18 (-4.26 to -4.10) | -4.20 (-4.28 to -4.12) | 0.995 (0.994 to 0.995) |
| S band | -0.29 | D2 | QPSK, calibrated again | 3 of 3 | 0.20 (0.19 to 0.21) ‡ | 17.35 (17.29 to 17.41) | 25.55 (25.47 to 25.61) | 11.96 (11.92 to 12.00) | -3.75 (-3.76 to -3.75) | -3.84 (-3.93 to -3.77) | -3.87 (-3.95 to -3.80) | 0.993 (0.993 to 0.993) |
| S band | -0.29 | D3 | Gaussian | 0 of 3 | -0.31 (-0.32 to -0.31) | 17.40 (17.28 to 17.59) | 24.05 (23.96 to 24.12) | 10.96 (10.85 to 11.11) | -3.98 (-3.99 to -3.97) | -3.99 (-4.04 to -3.93) | -4.03 (-4.08 to -3.98) | 0.978 (0.977 to 0.979) |
| S band | -0.29 | D3 | QPSK | 3 of 3 | -0.28 (-0.29 to -0.27) | 15.26 (15.19 to 15.30) | 24.98 (24.90 to 25.05) | 11.44 (11.38 to 11.50) | -3.66 (-3.67 to -3.65) | -3.75 (-3.82 to -3.68) | -3.78 (-3.85 to -3.71) | 0.991 (0.991 to 0.991) |
| S band | -0.29 | D3 | QPSK, calibrated again | 3 of 3 | -0.25 (-0.26 to -0.24) | 17.26 (17.18 to 17.32) | 24.89 (24.81 to 24.96) | 11.35 (11.33 to 11.37) | -3.57 (-3.58 to -3.56) | -3.65 (-3.72 to -3.58) | -3.68 (-3.75 to -3.61) | 0.991 (0.990 to 0.991) |
| S band | 1.71 | D2 | Gaussian | 2 of 3 | 1.88 (1.88 to 1.89) ‡ | 17.38 (17.15 to 17.71) | 24.56 (24.46 to 24.62) | 11.54 (11.49 to 11.65) | -4.51 (-4.51 to -4.49) | -4.49 (-4.53 to -4.42) | -4.52 (-4.57 to -4.46) | 0.984 (0.983 to 0.984) |
| S band | 1.71 | D2 | QPSK | 3 of 3 | 1.91 (1.89 to 1.91) ‡ | 14.80 (14.75 to 14.85) | 25.54 (25.47 to 25.59) | 12.03 (11.98 to 12.09) | -4.16 (-4.17 to -4.16) | -4.26 (-4.34 to -4.18) | -4.28 (-4.36 to -4.20) | 0.995 (0.995 to 0.995) |
| S band | 1.71 | D2 | QPSK, calibrated again | 3 of 3 | 1.74 (1.72 to 1.75) | 16.45 (16.39 to 16.51) | 24.93 (24.86 to 24.99) | 11.41 (11.37 to 11.47) | -3.87 (-3.88 to -3.86) | -3.97 (-4.05 to -3.90) | -3.99 (-4.07 to -3.92) | 0.994 (0.994 to 0.994) |
| S band | 1.71 | D3 | Gaussian | 0 of 3 | 1.68 (1.67 to 1.69) | 17.44 (17.30 to 17.66) | 24.05 (23.96 to 24.10) | 11.02 (10.95 to 11.13) | -4.31 (-4.31 to -4.29) | -4.30 (-4.34 to -4.23) | -4.33 (-4.38 to -4.27) | 0.981 (0.980 to 0.981) |
| S band | 1.71 | D3 | QPSK | 3 of 3 | 1.72 (1.71 to 1.73) | 14.91 (14.84 to 14.95) | 24.91 (24.84 to 24.96) | 11.40 (11.37 to 11.44) | -3.98 (-3.99 to -3.98) | -4.07 (-4.15 to -4.00) | -4.10 (-4.18 to -4.03) | 0.994 (0.993 to 0.994) |
| S band | 1.71 | D3 | QPSK, calibrated again | 3 of 3 | 1.74 (1.72 to 1.75) | 16.54 (16.47 to 16.59) | 24.92 (24.86 to 24.98) | 11.41 (11.37 to 11.46) | -3.87 (-3.88 to -3.86) | -3.96 (-4.04 to -3.89) | -3.99 (-4.07 to -3.92) | 0.994 (0.994 to 0.994) |
| S band | 3.21 | D2 | Gaussian | 3 of 3 | 3.26 (3.25 to 3.26) | 16.62 (16.42 to 16.91) | 24.05 (23.96 to 24.09) | 11.09 (11.03 to 11.18) | -4.82 (-4.83 to -4.80) | -4.79 (-4.85 to -4.74) | -4.83 (-4.88 to -4.77) | 0.984 (0.983 to 0.985) |
| S band | 3.21 | D2 | QPSK | 3 of 3 | 3.34 (3.33 to 3.35) | 13.06 (13.01 to 13.10) | 24.88 (24.83 to 24.92) | 11.45 (11.41 to 11.53) | -4.44 (-4.45 to -4.44) | -4.54 (-4.62 to -4.47) | -4.56 (-4.64 to -4.49) | 0.996 (0.996 to 0.996) |
| S band | 3.21 | D2 | QPSK, calibrated again | 3 of 3 | 3.25 (3.24 to 3.26) | 13.27 (13.22 to 13.31) | 24.89 (24.83 to 24.93) | 11.45 (11.41 to 11.53) | -4.40 (-4.41 to -4.40) | -4.50 (-4.58 to -4.43) | -4.52 (-4.60 to -4.45) | 0.996 (0.996 to 0.996) |
| S band | 3.21 | D3 | Gaussian | 3 of 3 | 3.24 (3.21 to 3.26) | 16.63 (16.43 to 16.91) | 24.05 (23.96 to 24.09) | 11.09 (11.03 to 11.18) | -4.81 (-4.82 to -4.80) | -4.79 (-4.85 to -4.74) | -4.82 (-4.88 to -4.77) | 0.984 (0.983 to 0.985) |
| S band | 3.21 | D3 | QPSK | 3 of 3 | 3.34 (3.33 to 3.35) | 13.14 (13.09 to 13.18) | 24.87 (24.82 to 24.92) | 11.44 (11.40 to 11.52) | -4.44 (-4.45 to -4.44) | -4.54 (-4.62 to -4.47) | -4.56 (-4.64 to -4.49) | 0.996 (0.996 to 0.996) |
| S band | 3.21 | D3 | QPSK, calibrated again | 3 of 3 | 3.25 (3.24 to 3.26) | 13.35 (13.30 to 13.39) | 24.88 (24.83 to 24.92) | 11.44 (11.40 to 11.52) | -4.40 (-4.41 to -4.40) | -4.50 (-4.58 to -4.43) | -4.52 (-4.60 to -4.45) | 0.996 (0.996 to 0.996) |
| S band | 4.21 | D2 | Gaussian | 3 of 3 | 4.26 (4.26 to 4.26) | 14.90 (14.73 to 15.15) | 24.05 (23.98 to 24.08) | 11.12 (11.07 to 11.19) | -5.42 (-5.43 to -5.40) | -5.39 (-5.46 to -5.35) | -5.42 (-5.48 to -5.38) | 0.986 (0.985 to 0.987) |
| S band | 4.21 | D2 | QPSK | 3 of 3 | 4.42 (4.41 to 4.43) ‡ | 10.41 (10.37 to 10.44) | 24.79 (24.75 to 24.83) | 11.43 (11.39 to 11.49) | -5.05 (-5.05 to -5.04) | -5.15 (-5.22 to -5.08) | -5.16 (-5.23 to -5.09) | 0.997 (0.997 to 0.997) |
| S band | 4.21 | D2 | QPSK, calibrated again | 3 of 3 | 4.24 (4.23 to 4.25) | 10.88 (10.84 to 10.90) | 24.81 (24.77 to 24.85) | 11.43 (11.39 to 11.50) | -4.93 (-4.93 to -4.92) | -5.03 (-5.10 to -4.96) | -5.04 (-5.11 to -4.97) | 0.997 (0.997 to 0.997) |
| S band | 4.21 | D3 | Gaussian | 3 of 3 | 4.24 (4.22 to 4.26) | 14.90 (14.73 to 15.14) | 24.05 (23.98 to 24.09) | 11.12 (11.07 to 11.20) | -5.42 (-5.43 to -5.40) | -5.39 (-5.45 to -5.35) | -5.42 (-5.48 to -5.38) | 0.986 (0.985 to 0.987) |
| S band | 4.21 | D3 | QPSK | 3 of 3 | 4.42 (4.41 to 4.43) ‡ | 10.45 (10.42 to 10.48) | 24.79 (24.75 to 24.82) | 11.42 (11.38 to 11.49) | -5.05 (-5.06 to -5.05) | -5.15 (-5.22 to -5.08) | -5.16 (-5.23 to -5.09) | 0.997 (0.997 to 0.997) |
| S band | 4.21 | D3 | QPSK, calibrated again | 3 of 3 | 4.24 (4.23 to 4.25) | 10.92 (10.88 to 10.95) | 24.81 (24.76 to 24.84) | 11.43 (11.39 to 11.49) | -4.93 (-4.94 to -4.93) | -5.03 (-5.10 to -4.96) | -5.04 (-5.12 to -4.97) | 0.997 (0.997 to 0.997) |
| S band | 5.21 | D2 | Gaussian | 3 of 3 | 5.26 (5.26 to 5.27) | 13.05 (12.88 to 13.25) | 24.05 (24.00 to 24.08) | 11.14 (11.10 to 11.18) | -6.31 (-6.33 to -6.30) | -6.28 (-6.35 to -6.24) | -6.30 (-6.38 to -6.26) | 0.988 (0.987 to 0.989) |
| S band | 5.21 | D2 | QPSK | 3 of 3 | 5.52 (5.51 to 5.52) ‡ | 7.56 (7.54 to 7.57) | 24.68 (24.65 to 24.70) | 11.39 (11.36 to 11.43) | -5.98 (-5.98 to -5.97) | -6.06 (-6.13 to -6.00) | -6.08 (-6.14 to -6.01) | 0.998 (0.998 to 0.998) |
| S band | 5.21 | D2 | QPSK, calibrated again | 3 of 3 | 5.22 (5.22 to 5.23) | 8.33 (8.31 to 8.35) | 24.71 (24.68 to 24.73) | 11.40 (11.36 to 11.45) | -5.69 (-5.69 to -5.68) | -5.78 (-5.84 to -5.71) | -5.79 (-5.86 to -5.72) | 0.998 (0.998 to 0.998) |
| S band | 5.21 | D3 | Gaussian | 3 of 3 | 5.25 (5.23 to 5.26) | 13.05 (12.88 to 13.24) | 24.05 (24.00 to 24.08) | 11.13 (11.10 to 11.18) | -6.31 (-6.32 to -6.29) | -6.27 (-6.34 to -6.23) | -6.30 (-6.37 to -6.25) | 0.988 (0.987 to 0.988) |
| S band | 5.21 | D3 | QPSK | 3 of 3 | 5.51 (5.51 to 5.52) ‡ | 7.57 (7.55 to 7.58) | 24.68 (24.65 to 24.70) | 11.39 (11.36 to 11.43) | -5.97 (-5.98 to -5.97) | -6.06 (-6.12 to -5.99) | -6.07 (-6.14 to -6.01) | 0.998 (0.998 to 0.998) |
| S band | 5.21 | D3 | QPSK, calibrated again | 3 of 3 | 5.23 (5.22 to 5.23) | 8.34 (8.31 to 8.35) | 24.71 (24.68 to 24.73) | 11.40 (11.36 to 11.45) | -5.69 (-5.69 to -5.68) | -5.78 (-5.85 to -5.71) | -5.79 (-5.86 to -5.72) | 0.998 (0.998 to 0.998) |
| S band | 6.01 | D2 | Gaussian | 3 of 3 | 6.07 (6.06 to 6.08) | 11.74 (11.66 to 11.79) | 24.06 (24.02 to 24.08) | 11.14 (11.10 to 11.18) | -7.46 (-7.47 to -7.44) | -7.41 (-7.50 to -7.34) | -7.44 (-7.53 to -7.36) | 0.988 (0.987 to 0.989) |
| S band | 6.01 | D2 | QPSK | 3 of 3 | 6.41 (6.40 to 6.41) ‡ | 5.25 (5.23 to 5.29) | 24.58 (24.56 to 24.59) | 11.37 (11.35 to 11.40) | -7.19 (-7.19 to -7.19) | -7.26 (-7.31 to -7.21) | -7.27 (-7.32 to -7.22) | 0.998 (0.998 to 0.998) |
| S band | 6.01 | D2 | QPSK, calibrated again | 3 of 3 | 6.01 (6.00 to 6.01) | 6.23 (6.23 to 6.24) | 24.62 (24.60 to 24.64) | 11.38 (11.35 to 11.41) | -6.57 (-6.57 to -6.56) | -6.65 (-6.70 to -6.59) | -6.66 (-6.72 to -6.60) | 0.998 (0.998 to 0.998) |
| S band | 6.01 | D3 | Gaussian | 3 of 3 | 6.05 (6.05 to 6.06) | 11.73 (11.64 to 11.78) | 24.06 (24.02 to 24.08) | 11.14 (11.10 to 11.18) | -7.43 (-7.45 to -7.41) | -7.39 (-7.47 to -7.31) | -7.41 (-7.50 to -7.34) | 0.988 (0.987 to 0.989) |
| S band | 6.01 | D3 | QPSK | 3 of 3 | 6.39 (6.39 to 6.40) ‡ | 5.19 (5.16 to 5.22) | 24.58 (24.56 to 24.60) | 11.37 (11.35 to 11.40) | -7.16 (-7.17 to -7.16) | -7.23 (-7.28 to -7.18) | -7.24 (-7.29 to -7.19) | 0.998 (0.998 to 0.998) |
| S band | 6.01 | D3 | QPSK, calibrated again | 3 of 3 | 6.01 (6.00 to 6.01) | 6.23 (6.23 to 6.24) | 24.62 (24.60 to 24.64) | 11.38 (11.35 to 11.41) | -6.57 (-6.57 to -6.56) | -6.65 (-6.70 to -6.59) | -6.66 (-6.72 to -6.60) | 0.998 (0.998 to 0.998) |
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
| Ku band | -4.56 | D2 | Gaussian | 2 of 3 | 0.26 (0.25 to 0.26) ‡ | 17.35 (17.14 to 17.66) | 25.70 (25.57 to 25.78) | 12.74 (12.62 to 12.90) | -4.27 (-4.28 to -4.26) | -4.26 (-4.31 to -4.18) | -4.29 (-4.33 to -4.21) | 0.984 (0.984 to 0.985) |
| Ku band | -4.56 | D2 | QPSK | 3 of 3 | 0.23 (0.22 to 0.24) ‡ | 15.32 (15.27 to 15.37) | 27.37 (27.27 to 27.43) | 13.73 (13.64 to 13.81) | -3.96 (-3.96 to -3.95) | -4.05 (-4.13 to -3.97) | -4.06 (-4.15 to -3.99) | 0.994 (0.994 to 0.995) |
| Ku band | -4.56 | D2 | QPSK, calibrated again | 3 of 3 | 0.36 (0.35 to 0.37) ‡ | 17.14 (17.07 to 17.20) | 26.41 (26.32 to 26.47) | 12.79 (12.70 to 12.86) | -3.65 (-3.65 to -3.64) | -3.74 (-3.82 to -3.67) | -3.77 (-3.85 to -3.70) | 0.993 (0.993 to 0.993) |
| Ku band | -4.56 | D3 | Gaussian | 0 of 3 | -4.60 (-4.61 to -4.59) | 17.27 (17.16 to 17.39) | 18.94 (18.88 to 19.05) | 5.75 (5.66 to 5.80) | -2.86 (-2.87 to -2.85) | -2.85 (-2.92 to -2.80) | -2.95 (-3.02 to -2.90) | 0.953 (0.951 to 0.955) |
| Ku band | -4.56 | D3 | QPSK | 3 of 3 | -4.51 (-4.51 to -4.50) | 8.46 (8.45 to 8.47) | 20.88 (20.83 to 20.91) | 3.27 (3.18 to 3.41) | -2.01 (-2.01 to -2.01) | -2.28 (-2.29 to -2.27) | -2.33 (-2.34 to -2.32) | 0.994 (0.994 to 0.994) |
| Ku band | -4.56 | D3 | QPSK, calibrated again | 3 of 3 | -4.32 (-4.32 to -4.31) ‡ | 13.81 (13.78 to 13.83) | 19.43 (19.37 to 19.46) | 1.93 (1.86 to 2.06) | -0.78 (-0.78 to -0.78) | -1.07 (-1.07 to -1.07) | -1.16 (-1.17 to -1.16) | 0.991 (0.990 to 0.991) |
| Ku band | -4.56 | D3 | QPSK, searched again | 2 of 3 | -4.54 (-4.55 to -4.53) | 17.47 (17.43 to 17.51) | 18.41 (18.35 to 18.44) | 0.77 (0.70 to 0.90) | -0.52 (-0.52 to -0.52) | -0.76 (-0.77 to -0.76) | -0.88 (-0.89 to -0.88) | 0.988 (0.988 to 0.988) |
| Ku band | -0.56 | D2 | Gaussian | 2 of 3 | 0.20 (0.20 to 0.21) ‡ | 17.36 (17.16 to 17.67) | 25.70 (25.57 to 25.78) | 12.74 (12.62 to 12.90) | -4.27 (-4.28 to -4.25) | -4.26 (-4.30 to -4.18) | -4.28 (-4.33 to -4.21) | 0.984 (0.984 to 0.985) |
| Ku band | -0.56 | D2 | QPSK | 3 of 3 | 0.17 (0.16 to 0.18) ‡ | 15.35 (15.29 to 15.40) | 27.37 (27.27 to 27.43) | 13.73 (13.64 to 13.81) | -3.95 (-3.96 to -3.95) | -4.04 (-4.13 to -3.97) | -4.06 (-4.15 to -3.99) | 0.994 (0.994 to 0.995) |
| Ku band | -0.56 | D2 | QPSK, calibrated again | 3 of 3 | 0.10 (0.08 to 0.11) ‡ | 17.28 (17.21 to 17.34) | 26.40 (26.31 to 26.46) | 12.77 (12.69 to 12.85) | -3.63 (-3.64 to -3.63) | -3.73 (-3.81 to -3.66) | -3.75 (-3.83 to -3.68) | 0.993 (0.993 to 0.993) |
| Ku band | -0.56 | D3 | Gaussian | 0 of 3 | -0.60 (-0.60 to -0.59) | 17.35 (17.22 to 17.55) | 18.80 (18.74 to 18.90) | 5.63 (5.53 to 5.68) | -2.93 (-2.93 to -2.92) | -2.92 (-2.99 to -2.87) | -3.02 (-3.09 to -2.97) | 0.953 (0.951 to 0.955) |
| Ku band | -0.56 | D3 | QPSK | 3 of 3 | -0.49 (-0.50 to -0.49) | 8.53 (8.53 to 8.53) | 20.52 (20.48 to 20.55) | 3.19 (3.10 to 3.31) | -2.13 (-2.13 to -2.13) | -2.38 (-2.39 to -2.37) | -2.43 (-2.45 to -2.42) | 0.994 (0.994 to 0.994) |
| Ku band | -0.56 | D3 | QPSK, calibrated again | 3 of 3 | -0.53 (-0.53 to -0.53) | 17.14 (17.06 to 17.23) | 17.99 (17.94 to 18.01) | 0.66 (0.59 to 0.77) | -0.72 (-0.72 to -0.72) | -0.95 (-0.96 to -0.94) | -1.07 (-1.08 to -1.07) | 0.988 (0.987 to 0.988) |
| Ku band | 2.44 | D2 | Gaussian | 2 of 3 | 2.58 (2.58 to 2.58) ‡ | 17.39 (17.17 to 17.72) | 25.19 (25.06 to 25.27) | 12.28 (12.15 to 12.43) | -4.31 (-4.32 to -4.30) | -4.29 (-4.34 to -4.22) | -4.32 (-4.37 to -4.25) | 0.984 (0.983 to 0.984) |
| Ku band | 2.44 | D2 | QPSK | 3 of 3 | 2.59 (2.58 to 2.60) | 14.85 (14.79 to 14.90) | 26.83 (26.75 to 26.89) | 13.26 (13.15 to 13.35) | -3.94 (-3.95 to -3.94) | -4.04 (-4.12 to -3.97) | -4.06 (-4.14 to -3.99) | 0.995 (0.995 to 0.995) |
| Ku band | 2.44 | D2 | QPSK, calibrated again | 3 of 3 | 3.15 (3.14 to 3.16) ‡ | 17.40 (17.32 to 17.47) | 25.29 (25.21 to 25.34) | 11.73 (11.64 to 11.80) | -3.44 (-3.45 to -3.44) | -3.56 (-3.64 to -3.50) | -3.59 (-3.66 to -3.52) | 0.994 (0.993 to 0.994) |
| Ku band | 2.44 | D3 | Gaussian | 0 of 3 | 2.41 (2.41 to 2.41) | 17.44 (17.25 to 17.69) | 18.66 (18.61 to 18.76) | 5.54 (5.44 to 5.61) | -3.06 (-3.07 to -3.05) | -3.06 (-3.12 to -3.00) | -3.16 (-3.22 to -3.10) | 0.953 (0.951 to 0.955) |
| Ku band | 2.44 | D3 | QPSK | 3 of 3 | 2.58 (2.58 to 2.59) | 8.87 (8.86 to 8.89) | 20.12 (20.09 to 20.15) | 3.18 (3.10 to 3.30) | -2.34 (-2.35 to -2.34) | -2.57 (-2.59 to -2.55) | -2.63 (-2.64 to -2.61) | 0.993 (0.993 to 0.993) |
| Ku band | 2.44 | D3 | QPSK, calibrated again | 3 of 3 | 2.52 (2.51 to 2.52) | 17.13 (17.06 to 17.20) | 17.55 (17.50 to 17.57) | 0.84 (0.75 to 0.96) | -1.04 (-1.04 to -1.04) | -1.24 (-1.25 to -1.22) | -1.36 (-1.37 to -1.35) | 0.986 (0.985 to 0.986) |
| Ku band | 4.44 | D2 | Gaussian | 2 of 3 | 4.81 (4.80 to 4.82) ‡ | 17.36 (17.18 to 17.64) | 24.43 (24.32 to 24.50) | 11.58 (11.47 to 11.70) | -4.42 (-4.43 to -4.40) | -4.40 (-4.46 to -4.34) | -4.43 (-4.49 to -4.37) | 0.984 (0.983 to 0.984) |
| Ku band | 4.44 | D2 | QPSK | 3 of 3 | 4.91 (4.90 to 4.92) ‡ | 13.64 (13.58 to 13.68) | 25.93 (25.86 to 25.98) | 12.43 (12.38 to 12.49) | -3.97 (-3.98 to -3.97) | -4.09 (-4.16 to -4.03) | -4.11 (-4.18 to -4.04) | 0.996 (0.996 to 0.996) |
| Ku band | 4.44 | D2 | QPSK, calibrated again | 3 of 3 | 4.56 (4.55 to 4.57) | 17.28 (17.20 to 17.34) | 24.38 (24.32 to 24.43) | 10.87 (10.83 to 10.93) | -3.31 (-3.31 to -3.30) | -3.45 (-3.51 to -3.39) | -3.47 (-3.54 to -3.41) | 0.994 (0.994 to 0.994) |
| Ku band | 4.44 | D3 | Gaussian | 0 of 3 | 4.42 (4.42 to 4.43) | 17.45 (17.24 to 17.70) | 18.57 (18.51 to 18.65) | 5.48 (5.38 to 5.58) | -3.26 (-3.27 to -3.25) | -3.26 (-3.32 to -3.20) | -3.36 (-3.42 to -3.30) | 0.953 (0.951 to 0.955) |
| Ku band | 4.44 | D3 | QPSK | 3 of 3 | 4.68 (4.67 to 4.68) ‡ | 9.13 (9.11 to 9.16) | 19.81 (19.78 to 19.83) | 3.24 (3.15 to 3.36) | -2.62 (-2.62 to -2.62) | -2.83 (-2.85 to -2.80) | -2.88 (-2.91 to -2.86) | 0.992 (0.992 to 0.993) |
| Ku band | 4.44 | D3 | QPSK, calibrated again | 3 of 3 | 4.47 (4.47 to 4.48) | 10.74 (10.70 to 10.78) | 19.31 (19.27 to 19.33) | 2.71 (2.63 to 2.82) | -2.09 (-2.09 to -2.09) | -2.31 (-2.33 to -2.29) | -2.38 (-2.39 to -2.36) | 0.992 (0.991 to 0.992) |
| Ku band | 4.44 | D3 | QPSK, searched again | 3 of 3 | 4.54 (4.52 to 4.55) | 17.11 (17.01 to 17.21) | 17.36 (17.33 to 17.38) | 1.40 (1.30 to 1.52) | -1.42 (-1.42 to -1.42) | -1.59 (-1.61 to -1.57) | -1.71 (-1.73 to -1.69) | 0.984 (0.983 to 0.984) |
| Ku band | 5.94 | D2 | Gaussian | 2 of 3 | 5.94 (5.92 to 5.95) | 17.20 (17.03 to 17.45) | 23.92 (23.82 to 23.98) | 11.09 (11.02 to 11.18) | -4.54 (-4.55 to -4.52) | -4.52 (-4.58 to -4.47) | -4.55 (-4.61 to -4.50) | 0.984 (0.982 to 0.985) |
| Ku band | 5.94 | D2 | QPSK | 3 of 3 | 6.12 (6.11 to 6.13) ‡ | 12.68 (12.63 to 12.72) | 25.24 (25.18 to 25.28) | 11.81 (11.78 to 11.86) | -4.06 (-4.06 to -4.05) | -4.19 (-4.25 to -4.13) | -4.20 (-4.27 to -4.14) | 0.997 (0.996 to 0.997) |
| Ku band | 5.94 | D2 | QPSK, calibrated again | 3 of 3 | 6.00 (5.99 to 6.01) | 17.00 (16.91 to 17.06) | 23.08 (23.02 to 23.12) | 9.62 (9.55 to 9.68) | -3.17 (-3.17 to -3.16) | -3.32 (-3.38 to -3.27) | -3.35 (-3.41 to -3.30) | 0.994 (0.994 to 0.994) |
| Ku band | 5.94 | D3 | Gaussian | 2 of 3 | 5.93 (5.92 to 5.94) | 17.37 (17.21 to 17.56) | 18.80 (18.76 to 18.88) | 5.79 (5.68 to 5.89) | -3.54 (-3.55 to -3.52) | -3.52 (-3.59 to -3.47) | -3.61 (-3.68 to -3.56) | 0.958 (0.956 to 0.960) |
| Ku band | 5.94 | D3 | QPSK | 3 of 3 | 6.33 (6.33 to 6.33) ‡ | 8.68 (8.67 to 8.70) | 19.91 (19.88 to 19.93) | 3.71 (3.63 to 3.82) | -2.90 (-2.91 to -2.90) | -3.10 (-3.13 to -3.08) | -3.15 (-3.18 to -3.13) | 0.994 (0.993 to 0.994) |
| Ku band | 5.94 | D3 | QPSK, calibrated again | 3 of 3 | 5.97 (5.96 to 5.97) | 12.84 (12.79 to 12.89) | 18.14 (18.11 to 18.16) | 2.13 (2.04 to 2.24) | -1.95 (-1.96 to -1.95) | -2.15 (-2.17 to -2.13) | -2.23 (-2.25 to -2.21) | 0.990 (0.989 to 0.990) |
| Ku band | 5.94 | D3 | QPSK, searched again | 3 of 3 | 5.97 (5.95 to 5.98) | 17.27 (17.19 to 17.34) | 17.10 (17.07 to 17.11) | 1.93 (1.83 to 2.04) | -1.77 (-1.77 to -1.77) | -1.93 (-1.95 to -1.90) | -2.04 (-2.06 to -2.01) | 0.982 (0.982 to 0.983) |
| Ku band | 7.44 | D2 | Gaussian | 2 of 3 | 7.43 (7.41 to 7.44) | 17.15 (16.99 to 17.37) | 22.88 (22.80 to 22.93) | 10.08 (10.03 to 10.13) | -4.74 (-4.75 to -4.72) | -4.71 (-4.78 to -4.67) | -4.74 (-4.82 to -4.71) | 0.983 (0.981 to 0.984) |
| Ku band | 7.44 | D2 | QPSK | 3 of 3 | 7.79 (7.78 to 7.80) ‡ | 11.42 (11.37 to 11.45) | 23.82 (23.78 to 23.85) | 10.52 (10.50 to 10.54) | -4.23 (-4.23 to -4.22) | -4.37 (-4.42 to -4.31) | -4.38 (-4.44 to -4.33) | 0.997 (0.997 to 0.997) |
| Ku band | 7.44 | D2 | QPSK, calibrated again | 3 of 3 | 9.37 (9.36 to 9.39) ‡ | 16.25 (16.16 to 16.32) | 17.85 (17.83 to 17.87) | 4.47 (4.31 to 4.56) | -3.10 (-3.10 to -3.10) | -3.27 (-3.31 to -3.24) | -3.32 (-3.36 to -3.28) | 0.993 (0.993 to 0.993) |
| Ku band | 7.44 | D3 | Gaussian | 2 of 3 | 7.45 (7.44 to 7.46) | 17.35 (17.20 to 17.51) | 18.77 (18.73 to 18.83) | 5.80 (5.73 to 5.90) | -3.95 (-3.96 to -3.94) | -3.93 (-4.00 to -3.88) | -4.02 (-4.09 to -3.96) | 0.961 (0.960 to 0.963) |
| Ku band | 7.44 | D3 | QPSK | 3 of 3 | 8.04 (8.04 to 8.05) ‡ | 8.63 (8.61 to 8.64) | 19.63 (19.60 to 19.65) | 4.09 (4.02 to 4.19) | -3.42 (-3.43 to -3.42) | -3.59 (-3.62 to -3.56) | -3.64 (-3.67 to -3.61) | 0.993 (0.993 to 0.994) |
| Ku band | 7.44 | D3 | QPSK, calibrated again | 3 of 3 | 9.21 (9.20 to 9.23) ‡ | 14.46 (14.39 to 14.50) | 17.10 (17.07 to 17.11) | 3.05 (3.02 to 3.09) | -3.12 (-3.12 to -3.12) | -3.24 (-3.28 to -3.20) | -3.31 (-3.35 to -3.27) | 0.989 (0.988 to 0.989) |
| Ku band | 7.44 | D3 | QPSK, searched again | 3 of 3 | 7.61 (7.60 to 7.62) ‡ | 17.41 (17.33 to 17.48) | 16.75 (16.73 to 16.77) | 2.45 (2.39 to 2.52) | -2.38 (-2.38 to -2.37) | -2.49 (-2.53 to -2.46) | -2.59 (-2.63 to -2.55) | 0.982 (0.982 to 0.983) |
| Ku band | 8.44 | D2 | Gaussian | 2 of 3 | 8.45 (8.44 to 8.47) | 17.34 (17.17 to 17.54) | 21.80 (21.75 to 21.84) | 9.02 (8.97 to 9.06) | -4.93 (-4.94 to -4.91) | -4.90 (-4.97 to -4.85) | -4.94 (-5.01 to -4.89) | 0.981 (0.980 to 0.982) |
| Ku band | 8.44 | D2 | QPSK | 3 of 3 | 9.03 (9.03 to 9.04) ‡ | 10.58 (10.53 to 10.61) | 22.44 (22.41 to 22.46) | 9.23 (9.22 to 9.25) | -4.43 (-4.44 to -4.43) | -4.57 (-4.62 to -4.52) | -4.59 (-4.64 to -4.54) | 0.997 (0.997 to 0.997) |
| Ku band | 8.44 | D2 | QPSK, calibrated again | 3 of 3 | 8.80 (8.79 to 8.81) ‡ | 15.72 (15.64 to 15.80) | 19.49 (19.46 to 19.51) | 6.18 (6.07 to 6.26) | -3.17 (-3.17 to -3.16) | -3.34 (-3.39 to -3.30) | -3.38 (-3.42 to -3.34) | 0.994 (0.994 to 0.994) |
| Ku band | 8.44 | D3 | Gaussian | 3 of 3 | 8.43 (8.43 to 8.44) | 17.33 (17.18 to 17.48) | 18.76 (18.72 to 18.81) | 5.83 (5.76 to 5.91) | -4.40 (-4.41 to -4.38) | -4.37 (-4.44 to -4.31) | -4.45 (-4.52 to -4.39) | 0.965 (0.963 to 0.966) |
| Ku band | 8.44 | D3 | QPSK | 3 of 3 | 9.22 (9.21 to 9.22) ‡ | 8.24 (8.23 to 8.26) | 19.48 (19.45 to 19.49) | 4.38 (4.32 to 4.47) | -3.93 (-3.93 to -3.93) | -4.07 (-4.11 to -4.04) | -4.12 (-4.15 to -4.09) | 0.994 (0.994 to 0.994) |
| Ku band | 8.44 | D3 | QPSK, calibrated again | 3 of 3 | 8.48 (8.47 to 8.50) | 16.31 (16.26 to 16.35) | 16.68 (16.65 to 16.69) | 2.52 (2.48 to 2.59) | -2.71 (-2.71 to -2.71) | -2.82 (-2.86 to -2.79) | -2.91 (-2.95 to -2.87) | 0.985 (0.985 to 0.986) |
| Ku band | 9.44 | D2 | Gaussian | 0 of 3 | 9.41 (9.40 to 9.42) | 17.32 (17.15 to 17.50) | 20.67 (20.63 to 20.70) | 7.90 (7.86 to 7.95) | -5.35 (-5.36 to -5.33) | -5.31 (-5.39 to -5.24) | -5.35 (-5.43 to -5.28) | 0.978 (0.977 to 0.980) |
| Ku band | 9.44 | D2 | QPSK | 3 of 3 | 10.31 (10.30 to 10.32) ‡ | 9.38 (9.35 to 9.41) | 21.06 (21.04 to 21.07) | 7.94 (7.91 to 7.97) | -4.92 (-4.92 to -4.92) | -5.04 (-5.08 to -4.99) | -5.06 (-5.10 to -5.01) | 0.996 (0.996 to 0.997) |
| Ku band | 9.44 | D2 | QPSK, calibrated again | 3 of 3 | 9.46 (9.44 to 9.47) | 16.00 (15.92 to 16.08) | 17.85 (17.83 to 17.86) | 4.48 (4.32 to 4.57) | -3.15 (-3.16 to -3.15) | -3.32 (-3.36 to -3.29) | -3.37 (-3.41 to -3.33) | 0.993 (0.993 to 0.993) |
| Ku band | 9.44 | D3 | Gaussian | 1 of 3 | 9.43 (9.42 to 9.43) | 17.56 (17.44 to 17.68) | 18.92 (18.88 to 18.95) | 6.07 (6.03 to 6.13) | -5.09 (-5.11 to -5.08) | -5.06 (-5.13 to -5.00) | -5.12 (-5.19 to -5.06) | 0.970 (0.969 to 0.971) |
| Ku band | 9.44 | D3 | QPSK | 3 of 3 | 10.47 (10.47 to 10.48) ‡ | 8.42 (8.40 to 8.43) | 19.39 (19.37 to 19.40) | 5.44 (5.39 to 5.48) | -4.72 (-4.73 to -4.72) | -4.84 (-4.88 to -4.80) | -4.87 (-4.91 to -4.83) | 0.995 (0.995 to 0.995) |
| Ku band | 9.44 | D3 | QPSK, calibrated again | 3 of 3 | 9.45 (9.44 to 9.46) | 13.45 (13.39 to 13.49) | 17.24 (17.22 to 17.25) | 3.16 (3.12 to 3.19) | -3.29 (-3.29 to -3.28) | -3.40 (-3.45 to -3.37) | -3.47 (-3.51 to -3.43) | 0.989 (0.989 to 0.990) |
| Ku band | 10.24 | D2 | Gaussian | 3 of 3 | 10.25 (10.25 to 10.25) | 17.16 (17.06 to 17.21) | 19.76 (19.73 to 19.78) | 6.99 (6.96 to 7.03) | -6.24 (-6.25 to -6.22) | -6.19 (-6.27 to -6.10) | -6.24 (-6.33 to -6.15) | 0.975 (0.974 to 0.976) |
| Ku band | 10.24 | D2 | QPSK | 3 of 3 | 11.49 (11.49 to 11.50) ‡ | 8.34 (8.32 to 8.38) | 20.00 (19.99 to 20.01) | 6.95 (6.92 to 6.97) | -5.97 (-5.98 to -5.97) | -6.04 (-6.08 to -6.01) | -6.07 (-6.11 to -6.04) | 0.995 (0.995 to 0.996) |
| Ku band | 10.24 | D2 | QPSK, calibrated again | 3 of 3 | 10.90 (10.89 to 10.90) ‡ | 10.12 (10.10 to 10.15) | 19.34 (19.33 to 19.35) | 6.24 (6.23 to 6.26) | -4.80 (-4.80 to -4.80) | -4.90 (-4.95 to -4.86) | -4.94 (-4.98 to -4.90) | 0.995 (0.995 to 0.995) |
| Ku band | 10.24 | D3 | Gaussian | 2 of 3 | 10.26 (10.22 to 10.29) | 17.15 (17.03 to 17.21) | 19.48 (19.46 to 19.50) | 6.71 (6.69 to 6.75) | -6.23 (-6.25 to -6.21) | -6.18 (-6.27 to -6.09) | -6.24 (-6.32 to -6.15) | 0.974 (0.973 to 0.975) |
| Ku band | 10.24 | D3 | QPSK | 3 of 3 | 11.54 (11.54 to 11.55) ‡ | 7.51 (7.48 to 7.54) | 19.70 (19.69 to 19.71) | 6.65 (6.64 to 6.67) | -5.99 (-5.99 to -5.99) | -6.05 (-6.09 to -6.02) | -6.08 (-6.12 to -6.05) | 0.995 (0.995 to 0.995) |
| Ku band | 10.24 | D3 | QPSK, calibrated again | 3 of 3 | 10.27 (10.27 to 10.28) | 10.87 (10.85 to 10.88) | 17.84 (17.82 to 17.85) | 3.93 (3.91 to 3.97) | -3.94 (-3.95 to -3.94) | -4.06 (-4.10 to -4.03) | -4.11 (-4.15 to -4.08) | 0.993 (0.992 to 0.993) |

Gaussian streams: 53 of 126 blocks miss the target or the rule. Largest shortfall of the SINDR: 0.04 dB. Largest excess of the SINDR over the target, D3 only: 0.06 dB. Highest error-vector magnitude minus the rule: +0.29 percentage points.

QPSK streams: 10 of 126 blocks miss the target or the rule. Largest shortfall of the SINDR: 0.04 dB. Largest excess of the SINDR over the target, D3 only: 1.31 dB. Highest error-vector magnitude minus the rule: -1.93 percentage points.

QPSK streams, designs calibrated again: 0 of 126 blocks miss the target or the rule. Largest shortfall of the SINDR: 0.01 dB. Largest excess of the SINDR over the target, D3 only: 1.79 dB. Highest error-vector magnitude minus the rule: -0.03 percentage points.

QPSK streams, D3 searched again: 1 of 15 blocks miss the target or the rule. Largest shortfall of the SINDR: 0.01 dB. Largest excess of the SINDR over the target, D3 only: 0.19 dB. Highest error-vector magnitude minus the rule: +0.01 percentage points.

Change of D2 from Gaussian to QPSK streams, same seed. S band: error-vector magnitude -6.6 to -1.7 percentage points, leakage ratio +0.47 to +1.25 dB, illumination (matched) +0.01 to +0.34 dB. Ku band: error-vector magnitude -8.9 to -1.8 percentage points, leakage ratio +0.23 to +1.71 dB, illumination (matched) +0.11 to +0.39 dB.

Change of D3 from Gaussian to QPSK streams, same seed. S band: error-vector magnitude -6.6 to -2.0 percentage points, leakage ratio +0.47 to +2.47 dB, illumination (matched) +0.01 to +0.55 dB. Ku band: error-vector magnitude -9.7 to -8.1 percentage points, leakage ratio +0.21 to +2.17 dB, illumination (matched) +0.10 to +0.71 dB.

Largest common change of the drive at which the rules and the target are still met, what stops it, and what it brings (against the unchanged precoder with the same symbols). With Gaussian streams the change shows the scatter of the calibration and, where the cap per element binds, the part of the drive that this cap holds back.

| Case | Target [dB] | Design | Symbols | Change of drive [dB] | Stopped by | Illumination, matched [dB] | Detection ratio, data only, 0 dBi [dB] |
|---|---|---|---|---|---|---|---|
| S band | -14.79 | D2 | Gaussian | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.02 (+0.02 to +0.02) |
| S band | -14.79 | D2 | QPSK | +0.55 | error-vector magnitude | +0.30 (+0.29 to +0.30) | +0.21 (+0.20 to +0.21) |
| S band | -14.79 | D2 | QPSK, calibrated again | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.03 (+0.03 to +0.03) |
| S band | -14.79 | D3 | Gaussian | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | 0.00 (0.00 to 0.00) |
| S band | -14.79 | D3 | QPSK | +1.04 | error-vector magnitude | +0.50 (+0.49 to +0.50) | +0.24 (+0.23 to +0.25) |
| S band | -14.79 | D3 | QPSK, calibrated again | +0.01 | error-vector magnitude | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
| S band | -9.79 | D2 | Gaussian | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.02 (+0.02 to +0.02) |
| S band | -9.79 | D2 | QPSK | +0.55 | error-vector magnitude | +0.30 (+0.29 to +0.30) | +0.21 (+0.20 to +0.21) |
| S band | -9.79 | D2 | QPSK, calibrated again | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.03 (+0.03 to +0.03) |
| S band | -9.79 | D3 | Gaussian | +0.04 | leakage ratio | +0.02 (+0.02 to +0.02) | 0.00 (0.00 to 0.00) |
| S band | -9.79 | D3 | QPSK | +1.18 | error-vector magnitude | +0.55 (+0.54 to +0.55) | +0.25 (+0.24 to +0.26) |
| S band | -9.79 | D3 | QPSK, calibrated again | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.01 (+0.01 to +0.01) |
| S band | -5.79 | D2 | Gaussian | +0.09 | error-vector magnitude | +0.05 (+0.05 to +0.05) | +0.02 (+0.02 to +0.02) |
| S band | -5.79 | D2 | QPSK | +0.57 | error-vector magnitude | +0.31 (+0.30 to +0.31) | +0.22 (+0.21 to +0.22) |
| S band | -5.79 | D2 | QPSK, calibrated again | +0.04 | error-vector magnitude | +0.02 (+0.02 to +0.02) | +0.01 (+0.01 to +0.01) |
| S band | -5.79 | D3 | Gaussian | +0.02 | leakage ratio | +0.01 (+0.01 to +0.01) | 0.00 (0.00 to 0.00) |
| S band | -5.79 | D3 | QPSK | +1.17 | leakage ratio | +0.53 (+0.52 to +0.54) | +0.24 (+0.22 to +0.25) |
| S band | -5.79 | D3 | QPSK, calibrated again | +0.11 | error-vector magnitude | +0.05 (+0.05 to +0.05) | +0.02 (+0.02 to +0.02) |
| S band | -2.79 | D2 | Gaussian | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.02 (+0.02 to +0.02) |
| S band | -2.79 | D2 | QPSK | +0.55 | error-vector magnitude | +0.30 (+0.29 to +0.30) | +0.21 (+0.20 to +0.21) |
| S band | -2.79 | D2 | QPSK, calibrated again | +0.13 | error-vector magnitude | +0.07 (+0.07 to +0.07) | +0.05 (+0.04 to +0.05) |
| S band | -2.79 | D3 | Gaussian | +0.04 | leakage ratio | +0.02 (+0.02 to +0.02) | 0.00 (0.00 to 0.00) |
| S band | -2.79 | D3 | QPSK | +0.90 | leakage ratio | +0.41 (+0.41 to +0.42) | +0.19 (+0.17 to +0.19) |
| S band | -2.79 | D3 | QPSK, calibrated again | +0.06 | error-vector magnitude | +0.03 (+0.03 to +0.03) | +0.01 (+0.01 to +0.01) |
| S band | -0.29 | D2 | Gaussian | +0.09 | error-vector magnitude | +0.05 (+0.05 to +0.05) | +0.02 (+0.02 to +0.02) |
| S band | -0.29 | D2 | QPSK | +0.62 | error-vector magnitude | +0.33 (+0.32 to +0.33) | +0.23 (+0.23 to +0.24) |
| S band | -0.29 | D2 | QPSK, calibrated again | +0.02 | error-vector magnitude | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| S band | -0.29 | D3 | Gaussian | +0.04 | leakage ratio | +0.02 (+0.02 to +0.02) | 0.00 (0.00 to +0.01) |
| S band | -0.29 | D3 | QPSK | +0.66 | leakage ratio | +0.30 (+0.30 to +0.30) | +0.15 (+0.15 to +0.16) |
| S band | -0.29 | D3 | QPSK, calibrated again | +0.06 | error-vector magnitude | +0.03 (+0.03 to +0.03) | +0.01 (+0.01 to +0.02) |
| S band | 1.71 | D2 | Gaussian | +0.13 | error-vector magnitude | +0.06 (+0.06 to +0.07) | +0.03 (+0.03 to +0.03) |
| S band | 1.71 | D2 | QPSK | +0.88 | error-vector magnitude | +0.43 (+0.42 to +0.43) | +0.31 (+0.30 to +0.32) |
| S band | 1.71 | D2 | QPSK, calibrated again | +0.32 | error-vector magnitude | +0.15 (+0.15 to +0.15) | +0.11 (+0.10 to +0.11) |
| S band | 1.71 | D3 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.01 (+0.01 to +0.01) |
| S band | 1.71 | D3 | QPSK | +0.60 | leakage ratio | +0.28 (+0.27 to +0.28) | +0.19 (+0.18 to +0.19) |
| S band | 1.71 | D3 | QPSK, calibrated again | +0.29 | error-vector magnitude | +0.14 (+0.13 to +0.14) | +0.09 (+0.09 to +0.10) |
| S band | 3.21 | D2 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.01 (+0.01 to +0.01) |
| S band | 3.21 | D2 | QPSK | +0.60 | leakage ratio | +0.28 (+0.28 to +0.28) | +0.23 (+0.23 to +0.23) |
| S band | 3.21 | D2 | QPSK, calibrated again | +0.60 | leakage ratio | +0.28 (+0.28 to +0.28) | +0.23 (+0.22 to +0.23) |
| S band | 3.21 | D3 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.01 (+0.01 to +0.01) |
| S band | 3.21 | D3 | QPSK | +0.60 | leakage ratio | +0.28 (+0.28 to +0.28) | +0.23 (+0.22 to +0.23) |
| S band | 3.21 | D3 | QPSK, calibrated again | +0.60 | leakage ratio | +0.28 (+0.28 to +0.28) | +0.23 (+0.22 to +0.23) |
| S band | 4.21 | D2 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.02 (+0.02 to +0.02) |
| S band | 4.21 | D2 | QPSK | +0.55 | leakage ratio | +0.26 (+0.26 to +0.26) | +0.23 (+0.23 to +0.23) |
| S band | 4.21 | D2 | QPSK, calibrated again | +0.57 | leakage ratio | +0.27 (+0.26 to +0.27) | +0.23 (+0.23 to +0.24) |
| S band | 4.21 | D3 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.02 (+0.02 to +0.02) |
| S band | 4.21 | D3 | QPSK | +0.55 | leakage ratio | +0.26 (+0.26 to +0.26) | +0.23 (+0.23 to +0.23) |
| S band | 4.21 | D3 | QPSK, calibrated again | +0.55 | leakage ratio | +0.26 (+0.26 to +0.26) | +0.23 (+0.22 to +0.23) |
| S band | 5.21 | D2 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.02 (+0.02 to +0.02) |
| S band | 5.21 | D2 | QPSK | +0.48 | leakage ratio | +0.23 (+0.22 to +0.23) | +0.21 (+0.21 to +0.21) |
| S band | 5.21 | D2 | QPSK, calibrated again | +0.50 | leakage ratio | +0.23 (+0.23 to +0.24) | +0.22 (+0.22 to +0.22) |
| S band | 5.21 | D3 | Gaussian | +0.06 | leakage ratio | +0.03 (+0.03 to +0.03) | +0.02 (+0.02 to +0.02) |
| S band | 5.21 | D3 | QPSK | +0.48 | leakage ratio | +0.23 (+0.22 to +0.23) | +0.21 (+0.21 to +0.21) |
| S band | 5.21 | D3 | QPSK, calibrated again | +0.50 | leakage ratio | +0.23 (+0.23 to +0.24) | +0.22 (+0.22 to +0.22) |
| S band | 6.01 | D2 | Gaussian | +0.04 | leakage ratio | +0.02 (+0.02 to +0.02) | +0.01 (+0.01 to +0.02) |
| S band | 6.01 | D2 | QPSK | +0.41 | leakage ratio | +0.19 (+0.19 to +0.19) | +0.18 (+0.18 to +0.18) |
| S band | 6.01 | D2 | QPSK, calibrated again | +0.45 | leakage ratio | +0.21 (+0.21 to +0.21) | +0.20 (+0.20 to +0.20) |
| S band | 6.01 | D3 | Gaussian | +0.04 | leakage ratio | +0.02 (+0.02 to +0.02) | +0.01 (+0.01 to +0.02) |
| S band | 6.01 | D3 | QPSK | +0.41 | leakage ratio | +0.19 (+0.19 to +0.19) | +0.18 (+0.18 to +0.18) |
| S band | 6.01 | D3 | QPSK, calibrated again | +0.45 | leakage ratio | +0.21 (+0.21 to +0.21) | +0.20 (+0.20 to +0.20) |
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
| Ku band | -4.56 | D2 | Gaussian | +0.11 | error-vector magnitude | +0.07 (+0.07 to +0.07) | +0.06 (+0.06 to +0.06) |
| Ku band | -4.56 | D2 | QPSK | +0.57 | error-vector magnitude | +0.33 (+0.32 to +0.33) | +0.32 (+0.32 to +0.32) |
| Ku band | -4.56 | D2 | QPSK, calibrated again | +0.08 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | -4.56 | D3 | Gaussian | +0.13 | error-vector magnitude | +0.04 (+0.04 to +0.05) | +0.04 (+0.04 to +0.04) |
| Ku band | -4.56 | D3 | QPSK | +0.16 | 10 dB element drive | +0.06 (+0.06 to +0.06) | +0.06 (+0.06 to +0.06) |
| Ku band | -4.56 | D3 | QPSK, calibrated again | +0.16 | 10 dB element drive | +0.03 (+0.03 to +0.03) | +0.03 (+0.03 to +0.03) |
| Ku band | -4.56 | D3 | QPSK, searched again | +0.01 | error-vector magnitude | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
| Ku band | -0.56 | D2 | Gaussian | +0.09 | error-vector magnitude | +0.06 (+0.06 to +0.06) | +0.05 (+0.05 to +0.05) |
| Ku band | -0.56 | D2 | QPSK | +0.57 | error-vector magnitude | +0.33 (+0.32 to +0.33) | +0.32 (+0.32 to +0.32) |
| Ku band | -0.56 | D2 | QPSK, calibrated again | +0.04 | error-vector magnitude | +0.02 (+0.02 to +0.02) | +0.02 (+0.02 to +0.02) |
| Ku band | -0.56 | D3 | Gaussian | +0.13 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | -0.56 | D3 | QPSK | +0.16 | 10 dB element drive | +0.05 (+0.05 to +0.05) | +0.05 (+0.05 to +0.05) |
| Ku band | -0.56 | D3 | QPSK, calibrated again | +0.18 | 10 dB element drive | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| Ku band | 2.44 | D2 | Gaussian | +0.11 | error-vector magnitude | +0.06 (+0.06 to +0.06) | +0.06 (+0.06 to +0.06) |
| Ku band | 2.44 | D2 | QPSK | +0.74 | error-vector magnitude | +0.41 (+0.40 to +0.41) | +0.40 (+0.40 to +0.41) |
| Ku band | 2.44 | D2 | QPSK, calibrated again | +0.01 | error-vector magnitude | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
| Ku band | 2.44 | D3 | Gaussian | +0.11 | error-vector magnitude | +0.03 (+0.03 to +0.03) | +0.03 (+0.03 to +0.03) |
| Ku band | 2.44 | D3 | QPSK | +0.16 | 10 dB element drive | +0.05 (+0.05 to +0.05) | +0.05 (+0.05 to +0.05) |
| Ku band | 2.44 | D3 | QPSK, calibrated again | +0.16 | 10 dB element drive | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| Ku band | 4.44 | D2 | Gaussian | +0.11 | error-vector magnitude | +0.06 (+0.06 to +0.06) | +0.06 (+0.06 to +0.06) |
| Ku band | 4.44 | D2 | QPSK | +1.31 | error-vector magnitude | +0.65 (+0.64 to +0.66) | +0.65 (+0.64 to +0.65) |
| Ku band | 4.44 | D2 | QPSK, calibrated again | +0.04 | error-vector magnitude | +0.02 (+0.02 to +0.02) | +0.02 (+0.02 to +0.02) |
| Ku band | 4.44 | D3 | Gaussian | +0.11 | error-vector magnitude | +0.03 (+0.03 to +0.03) | +0.03 (+0.03 to +0.03) |
| Ku band | 4.44 | D3 | QPSK | +0.16 | 10 dB element drive | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | 4.44 | D3 | QPSK, calibrated again | +0.16 | 10 dB element drive | +0.03 (+0.03 to +0.03) | +0.03 (+0.03 to +0.03) |
| Ku band | 4.44 | D3 | QPSK, searched again | +0.16 | 10 dB element drive | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| Ku band | 5.94 | D2 | Gaussian | +0.18 | error-vector magnitude | +0.09 (+0.09 to +0.09) | +0.09 (+0.09 to +0.09) |
| Ku band | 5.94 | D2 | QPSK | +1.89 | error-vector magnitude | +0.86 (+0.85 to +0.86) | +0.85 (+0.84 to +0.85) |
| Ku band | 5.94 | D2 | QPSK, calibrated again | +0.16 | error-vector magnitude | +0.07 (+0.07 to +0.07) | +0.07 (+0.06 to +0.07) |
| Ku band | 5.94 | D3 | Gaussian | +0.15 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.03 (+0.03 to +0.03) |
| Ku band | 5.94 | D3 | QPSK | +0.16 | 10 dB element drive | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | 5.94 | D3 | QPSK, calibrated again | +0.16 | 10 dB element drive | +0.02 (+0.02 to +0.02) | +0.02 (+0.02 to +0.02) |
| Ku band | 5.94 | D3 | QPSK, searched again | +0.15 | 10 dB element drive | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| Ku band | 7.44 | D2 | Gaussian | +0.22 | error-vector magnitude | +0.09 (+0.09 to +0.09) | +0.09 (+0.09 to +0.09) |
| Ku band | 7.44 | D2 | QPSK | +3.26 | error-vector magnitude | +1.15 (+1.14 to +1.16) | +1.14 (+1.13 to +1.15) |
| Ku band | 7.44 | D2 | QPSK, calibrated again | +1.66 | error-vector magnitude | +0.17 (+0.17 to +0.17) | +0.17 (+0.17 to +0.17) |
| Ku band | 7.44 | D3 | Gaussian | +0.18 | error-vector magnitude | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | 7.44 | D3 | QPSK | +0.16 | 10 dB element drive | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | 7.44 | D3 | QPSK, calibrated again | +0.15 | 10 dB element drive | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| Ku band | 7.44 | D3 | QPSK, searched again | +0.04 | error-vector magnitude | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) |
| Ku band | 8.44 | D2 | Gaussian | +0.16 | error-vector magnitude | +0.06 (+0.06 to +0.06) | +0.06 (+0.06 to +0.06) |
| Ku band | 8.44 | D2 | QPSK | +5.67 | error-vector magnitude | +1.35 (+1.33 to +1.35) | +1.33 (+1.32 to +1.34) |
| Ku band | 8.44 | D2 | QPSK, calibrated again | +1.41 | error-vector magnitude | +0.27 (+0.26 to +0.27) | +0.26 (+0.26 to +0.26) |
| Ku band | 8.44 | D3 | Gaussian | +0.20 | 10 dB element drive | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | 8.44 | D3 | QPSK | +0.16 | 10 dB element drive | +0.03 (+0.03 to +0.03) | +0.03 (+0.03 to +0.03) |
| Ku band | 8.44 | D3 | QPSK, calibrated again | +0.15 | 10 dB element drive | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| Ku band | 9.44 | D2 | Gaussian | +0.22 | error-vector magnitude | +0.07 (+0.07 to +0.07) | +0.06 (+0.06 to +0.06) |
| Ku band | 9.44 | D2 | QPSK | ≥ +5.98 | nothing up to the end of the searched range | +1.07 (+1.06 to +1.07) | +1.06 (+1.05 to +1.06) |
| Ku band | 9.44 | D2 | QPSK, calibrated again | +0.32 | SINDR target | +0.04 (+0.04 to +0.04) | +0.04 (+0.04 to +0.04) |
| Ku band | 9.44 | D3 | Gaussian | +0.04 | error-vector magnitude | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
| Ku band | 9.44 | D3 | QPSK | +0.16 | 10 dB element drive | +0.03 (+0.03 to +0.03) | +0.03 (+0.03 to +0.03) |
| Ku band | 9.44 | D3 | QPSK, calibrated again | +0.15 | 10 dB element drive | +0.01 (+0.01 to +0.01) | +0.01 (+0.01 to +0.01) |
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
| -9.79 | perfect reference | 14.9 (14.7 to 15.0) | 14.3 (14.3 to 14.4) | -0.5 (-0.6 to -0.5) | 16.2 (16.2 to 16.3) | 14.8 (14.7 to 14.8) § | -1.4 (-1.5 to -1.4) | 14.7 (14.7 to 14.8) | -1.5 (-1.6 to -1.5) |
| -9.79 | user data only, 0 dBi towards the satellite | 9.2 (9.0 to 9.4) | 12.8 (12.8 to 12.9) | +3.7 (+3.5 to +3.8) | 15.4 (15.3 to 15.4) | 14.3 (14.3 to 14.4) § | -1.0 (-1.1 to -1.0) | 14.0 (13.9 to 14.0) | -1.4 (-1.4 to -1.3) |
| -9.79 | user data only, 10 dBi towards the satellite | 0.6 (0.4 to 0.8) | 7.5 (7.3 to 7.7) | +6.9 (+6.8 to +7.2) | 11.3 (11.0 to 11.5) | 11.6 (11.6 to 11.7) § | +0.4 (+0.2 to +0.7) | 10.4 (10.3 to 10.4) | -0.9 (-1.2 to -0.6) |
| -9.79 | user data and a reference antenna of 0 dBi, 0 dBi | 11.7 (11.5 to 11.8) | 12.8 (12.8 to 12.9) | +1.2 (+1.1 to +1.3) | 15.4 (15.3 to 15.4) | 14.3 (14.3 to 14.4) § | -1.0 (-1.1 to -1.0) | 14.0 (13.9 to 14.0) | -1.4 (-1.4 to -1.3) |
| -9.79 | user data and a reference antenna of 10 dBi, 0 dBi | 14.4 (14.3 to 14.6) | 13.9 (13.8 to 13.9) | -0.5 (-0.6 to -0.5) | 15.8 (15.8 to 15.8) | 14.3 (14.3 to 14.4) § | -1.5 (-1.5 to -1.4) | 14.3 (14.2 to 14.3) | -1.5 (-1.6 to -1.5) |
| -9.79 | amplifier inputs known, 0 dBi | 14.5 (14.4 to 14.7) | 12.8 (12.8 to 12.9) | -1.7 (-1.8 to -1.5) | 15.7 (15.7 to 15.8) | 14.2 (14.2 to 14.2) § | -1.5 (-1.5 to -1.5) | 13.9 (13.9 to 13.9) | -1.8 (-1.9 to -1.8) |
| -5.79 | perfect reference | 15.0 (14.9 to 15.1) | 14.2 (14.1 to 14.2) | -0.8 (-0.9 to -0.8) | 16.1 (16.1 to 16.1) | 14.6 (14.5 to 14.6) § | -1.5 (-1.6 to -1.5) | 14.5 (14.5 to 14.6) | -1.6 (-1.6 to -1.5) |
| -5.79 | user data only, 0 dBi towards the satellite | 9.0 (8.8 to 9.2) | 12.8 (12.7 to 12.8) | +3.7 (+3.6 to +4.0) | 15.3 (15.2 to 15.3) | 14.1 (14.0 to 14.1) § | -1.2 (-1.2 to -1.1) | 13.8 (13.8 to 13.9) | -1.4 (-1.5 to -1.3) |
| -5.79 | user data only, 10 dBi towards the satellite | 0.4 (0.2 to 0.6) | 7.6 (7.3 to 7.8) | +7.2 (+7.0 to +7.6) | 11.3 (10.9 to 11.5) | 11.3 (11.3 to 11.4) § | +0.1 (-0.2 to +0.4) | 10.3 (10.3 to 10.4) | -0.9 (-1.2 to -0.6) |
| -5.79 | user data and a reference antenna of 0 dBi, 0 dBi | 11.8 (11.7 to 11.9) | 12.8 (12.7 to 12.8) | +1.0 (+0.9 to +1.1) | 15.3 (15.2 to 15.3) | 14.1 (14.0 to 14.1) § | -1.2 (-1.2 to -1.1) | 13.8 (13.8 to 13.9) | -1.4 (-1.5 to -1.3) |
| -5.79 | user data and a reference antenna of 10 dBi, 0 dBi | 14.5 (14.4 to 14.6) | 13.7 (13.6 to 13.8) | -0.8 (-0.9 to -0.8) | 15.7 (15.6 to 15.7) | 14.1 (14.1 to 14.2) § | -1.5 (-1.6 to -1.5) | 14.1 (14.0 to 14.2) | -1.6 (-1.6 to -1.5) |
| -5.79 | amplifier inputs known, 0 dBi | 14.6 (14.5 to 14.8) | 12.8 (12.7 to 12.8) | -1.9 (-2.0 to -1.7) | 15.7 (15.6 to 15.7) | 14.0 (14.0 to 14.0) § | -1.7 (-1.7 to -1.7) | 13.8 (13.8 to 13.8) | -1.9 (-1.9 to -1.9) |
| -2.79 | perfect reference | 14.9 (14.8 to 15.0) | 14.0 (13.9 to 14.0) | -0.9 (-1.0 to -0.9) | 15.9 (15.9 to 15.9) | 14.3 (14.2 to 14.4) § | -1.6 (-1.6 to -1.6) | 14.3 (14.3 to 14.4) | -1.6 (-1.6 to -1.5) |
| -2.79 | user data only, 0 dBi towards the satellite | 8.9 (8.8 to 9.1) | 12.7 (12.6 to 12.7) | +3.7 (+3.6 to +4.0) | 15.0 (15.0 to 15.1) | 13.8 (13.7 to 13.8) § | -1.3 (-1.3 to -1.2) | 13.7 (13.6 to 13.7) | -1.4 (-1.4 to -1.3) |
| -2.79 | user data only, 10 dBi towards the satellite | 0.3 (0.1 to 0.5) | 7.8 (7.5 to 8.0) | +7.5 (+7.2 to +7.9) | 11.0 (10.8 to 11.1) | 10.9 (10.9 to 11.0) § | -0.1 (-0.2 to +0.2) | 10.3 (10.2 to 10.4) | -0.7 (-0.8 to -0.5) |
| -2.79 | user data and a reference antenna of 0 dBi, 0 dBi | 11.7 (11.6 to 11.8) | 12.7 (12.6 to 12.7) | +1.0 (+0.9 to +1.1) | 15.0 (15.0 to 15.1) | 13.8 (13.7 to 13.8) § | -1.3 (-1.3 to -1.2) | 13.7 (13.6 to 13.7) | -1.4 (-1.4 to -1.3) |
| -2.79 | user data and a reference antenna of 10 dBi, 0 dBi | 14.4 (14.4 to 14.5) | 13.5 (13.5 to 13.6) | -0.9 (-1.0 to -0.9) | 15.5 (15.4 to 15.5) | 13.8 (13.8 to 13.9) § | -1.6 (-1.7 to -1.6) | 13.9 (13.8 to 13.9) | -1.6 (-1.6 to -1.5) |
| -2.79 | amplifier inputs known, 0 dBi | 14.6 (14.5 to 14.7) | 12.7 (12.6 to 12.7) | -1.9 (-2.0 to -1.8) | 15.5 (15.5 to 15.6) | 13.7 (13.7 to 13.8) § | -1.8 (-1.8 to -1.8) | 13.6 (13.6 to 13.7) | -1.9 (-1.9 to -1.9) |
| -0.29 | perfect reference | 14.7 (14.6 to 14.8) | 13.7 (13.7 to 13.8) | -1.0 (-1.0 to -1.0) | 15.6 (15.6 to 15.6) | 13.9 (13.9 to 14.0) | -1.6 (-1.7 to -1.6) | 14.0 (14.0 to 14.1) | -1.5 (-1.6 to -1.5) |
| -0.29 | user data only, 0 dBi towards the satellite | 8.9 (8.7 to 9.1) | 12.6 (12.6 to 12.6) | +3.7 (+3.6 to +3.9) | 14.7 (14.6 to 14.8) | 13.5 (13.4 to 13.5) | -1.2 (-1.3 to -1.2) | 13.5 (13.5 to 13.6) | -1.2 (-1.2 to -1.1) |
| -0.29 | user data only, 10 dBi towards the satellite | 0.3 (0.0 to 0.5) | 8.1 (7.9 to 8.2) | +7.8 (+7.6 to +8.2) | 10.6 (10.5 to 10.8) | 10.8 (10.7 to 10.8) | +0.2 (0.0 to +0.4) | 10.7 (10.7 to 10.7) | +0.1 (-0.1 to +0.2) |
| -0.29 | user data and a reference antenna of 0 dBi, 0 dBi | 11.5 (11.4 to 11.6) | 12.6 (12.6 to 12.6) | +1.1 (+1.0 to +1.2) | 14.7 (14.6 to 14.8) | 13.5 (13.4 to 13.5) | -1.2 (-1.3 to -1.2) | 13.5 (13.5 to 13.6) | -1.2 (-1.2 to -1.1) |
| -0.29 | user data and a reference antenna of 10 dBi, 0 dBi | 14.3 (14.2 to 14.3) | 13.2 (13.2 to 13.3) | -1.0 (-1.0 to -1.0) | 15.2 (15.1 to 15.2) | 13.5 (13.4 to 13.6) | -1.6 (-1.7 to -1.6) | 13.6 (13.5 to 13.7) | -1.5 (-1.6 to -1.5) |
| -0.29 | amplifier inputs known, 0 dBi | 14.5 (14.4 to 14.6) | 12.6 (12.5 to 12.6) | -1.9 (-1.9 to -1.7) | 15.3 (15.2 to 15.3) | 13.5 (13.4 to 13.5) | -1.8 (-1.9 to -1.8) | 13.5 (13.5 to 13.6) | -1.8 (-1.8 to -1.7) |
| 1.71 | perfect reference | 14.4 (14.3 to 14.4) | 13.4 (13.4 to 13.5) | -1.0 (-1.0 to -0.9) | 15.1 (15.1 to 15.2) | 13.6 (13.5 to 13.7) | -1.5 (-1.6 to -1.5) | 13.7 (13.7 to 13.8) | -1.4 (-1.5 to -1.4) |
| 1.71 | user data only, 0 dBi towards the satellite | 8.8 (8.6 to 9.0) | 12.5 (12.4 to 12.5) | +3.7 (+3.5 to +3.9) | 14.1 (14.1 to 14.2) | 13.3 (13.2 to 13.4) | -0.8 (-0.9 to -0.8) | 13.4 (13.4 to 13.5) | -0.7 (-0.8 to -0.7) |
| 1.71 | user data only, 10 dBi towards the satellite | 0.3 (0.1 to 0.5) | 8.4 (8.3 to 8.5) | +8.1 (+7.9 to +8.4) | 9.7 (9.5 to 9.9) | 11.3 (11.3 to 11.3) | +1.6 (+1.4 to +1.8) | 11.4 (11.4 to 11.5) | +1.7 (+1.5 to +1.9) |
| 1.71 | user data and a reference antenna of 0 dBi, 0 dBi | 11.2 (11.1 to 11.2) | 12.5 (12.4 to 12.5) | +1.3 (+1.3 to +1.4) | 14.1 (14.1 to 14.2) | 13.3 (13.2 to 13.4) | -0.8 (-0.9 to -0.8) | 13.4 (13.4 to 13.5) | -0.7 (-0.8 to -0.7) |
| 1.71 | user data and a reference antenna of 10 dBi, 0 dBi | 13.9 (13.8 to 14.0) | 12.9 (12.9 to 13.0) | -1.0 (-1.0 to -0.9) | 14.7 (14.7 to 14.7) | 13.3 (13.2 to 13.4) | -1.4 (-1.4 to -1.4) | 13.4 (13.4 to 13.5) | -1.3 (-1.3 to -1.2) |
| 1.71 | amplifier inputs known, 0 dBi | 14.2 (14.1 to 14.3) | 12.5 (12.4 to 12.5) | -1.7 (-1.7 to -1.6) | 14.9 (14.9 to 14.9) | 13.3 (13.2 to 13.4) | -1.6 (-1.7 to -1.6) | 13.4 (13.3 to 13.5) | -1.5 (-1.5 to -1.5) |
| 3.21 | perfect reference | 13.9 (13.9 to 14.0) | 12.9 (12.9 to 13.0) | -1.0 (-1.0 to -1.0) | 14.6 (14.6 to 14.7) | 13.2 (13.1 to 13.2) | -1.5 (-1.5 to -1.4) | 13.2 (13.1 to 13.3) | -1.4 (-1.5 to -1.4) |
| 3.21 | user data only, 0 dBi towards the satellite | 8.8 (8.5 to 8.9) | 12.2 (12.2 to 12.3) | +3.4 (+3.3 to +3.6) | 13.5 (13.4 to 13.5) | 13.0 (12.9 to 13.0) | -0.5 (-0.5 to -0.4) | 13.0 (12.9 to 13.1) | -0.5 (-0.5 to -0.4) |
| 3.21 | user data only, 10 dBi towards the satellite | 0.4 (0.1 to 0.6) | 8.8 (8.6 to 8.9) | +8.3 (+8.1 to +8.7) | 8.7 (8.6 to 8.8) | 11.7 (11.7 to 11.8) | +3.0 (+2.9 to +3.1) | 11.7 (11.7 to 11.7) | +3.0 (+2.9 to +3.1) |
| 3.21 | user data and a reference antenna of 0 dBi, 0 dBi | 10.7 (10.6 to 10.8) | 12.2 (12.2 to 12.3) | +1.5 (+1.4 to +1.6) | 13.5 (13.4 to 13.5) | 13.0 (12.9 to 13.0) | -0.5 (-0.5 to -0.4) | 13.0 (12.9 to 13.1) | -0.5 (-0.5 to -0.4) |
| 3.21 | user data and a reference antenna of 10 dBi, 0 dBi | 13.5 (13.4 to 13.6) | 12.4 (12.4 to 12.5) | -1.0 (-1.1 to -1.0) | 14.2 (14.2 to 14.2) | 13.0 (12.9 to 13.0) | -1.2 (-1.3 to -1.2) | 13.0 (12.9 to 13.1) | -1.2 (-1.2 to -1.1) |
| 3.21 | amplifier inputs known, 0 dBi | 13.8 (13.7 to 13.9) | 12.2 (12.2 to 12.3) | -1.6 (-1.6 to -1.5) | 14.5 (14.4 to 14.5) | 13.0 (12.9 to 13.0) | -1.5 (-1.5 to -1.5) | 13.0 (12.9 to 13.1) | -1.5 (-1.5 to -1.4) |
| 4.21 | perfect reference | 13.5 (13.4 to 13.6) | 12.3 (12.2 to 12.4) | -1.2 (-1.2 to -1.2) | 14.2 (14.2 to 14.2) | 12.6 (12.5 to 12.6) ‡ | -1.6 (-1.7 to -1.6) | 12.7 (12.6 to 12.8) | -1.5 (-1.5 to -1.4) |
| 4.21 | user data only, 0 dBi towards the satellite | 8.6 (8.4 to 8.7) | 11.8 (11.7 to 11.8) | +3.1 (+3.0 to +3.3) | 13.1 (13.0 to 13.1) | 12.4 (12.4 to 12.5) ‡ | -0.6 (-0.6 to -0.6) | 12.6 (12.5 to 12.6) | -0.5 (-0.5 to -0.5) |
| 4.21 | user data only, 10 dBi towards the satellite | 0.4 (0.1 to 0.6) | 8.9 (8.7 to 9.0) | +8.4 (+8.1 to +8.8) | 8.4 (8.4 to 8.5) | 11.6 (11.6 to 11.7) ‡ | +3.2 (+3.1 to +3.2) | 11.7 (11.6 to 11.7) | +3.2 (+3.2 to +3.3) |
| 4.21 | user data and a reference antenna of 0 dBi, 0 dBi | 10.3 (10.2 to 10.3) | 11.8 (11.7 to 11.8) | +1.5 (+1.5 to +1.6) | 13.1 (13.0 to 13.1) | 12.4 (12.4 to 12.5) ‡ | -0.6 (-0.6 to -0.6) | 12.6 (12.5 to 12.6) | -0.5 (-0.5 to -0.5) |
| 4.21 | user data and a reference antenna of 10 dBi, 0 dBi | 13.1 (13.0 to 13.1) | 11.8 (11.8 to 11.9) | -1.2 (-1.2 to -1.2) | 13.7 (13.7 to 13.8) | 12.4 (12.4 to 12.5) ‡ | -1.3 (-1.3 to -1.2) | 12.6 (12.5 to 12.6) | -1.2 (-1.2 to -1.1) |
| 4.21 | amplifier inputs known, 0 dBi | 13.4 (13.3 to 13.5) | 11.8 (11.7 to 11.8) | -1.6 (-1.7 to -1.6) | 14.0 (14.0 to 14.1) | 12.4 (12.4 to 12.5) ‡ | -1.6 (-1.6 to -1.5) | 12.5 (12.5 to 12.6) | -1.5 (-1.5 to -1.4) |
| 5.21 | perfect reference | 12.9 (12.8 to 12.9) | 11.4 (11.4 to 11.5) | -1.5 (-1.5 to -1.4) | 13.6 (13.5 to 13.6) | 11.6 (11.6 to 11.7) ‡ | -1.9 (-1.9 to -1.9) | 11.9 (11.9 to 12.0) | -1.6 (-1.7 to -1.6) |
| 5.21 | user data only, 0 dBi towards the satellite | 8.2 (8.0 to 8.4) | 11.0 (11.0 to 11.0) | +2.8 (+2.7 to +3.0) | 12.5 (12.5 to 12.6) | 11.6 (11.5 to 11.6) ‡ | -1.0 (-1.0 to -0.9) | 11.9 (11.8 to 11.9) | -0.7 (-0.7 to -0.6) |
| 5.21 | user data only, 10 dBi towards the satellite | 0.1 (-0.1 to 0.4) | 8.7 (8.6 to 8.8) | +8.5 (+8.2 to +8.9) | 8.2 (8.1 to 8.2) | 11.1 (11.0 to 11.1) ‡ | +2.9 (+2.9 to +2.9) | 11.3 (11.2 to 11.3) | +3.1 (+3.1 to +3.1) |
| 5.21 | user data and a reference antenna of 0 dBi, 0 dBi | 9.6 (9.5 to 9.6) | 11.0 (11.0 to 11.0) | +1.4 (+1.4 to +1.4) | 12.5 (12.5 to 12.6) | 11.6 (11.5 to 11.6) ‡ | -1.0 (-1.0 to -0.9) | 11.9 (11.8 to 11.9) | -0.7 (-0.7 to -0.6) |
| 5.21 | user data and a reference antenna of 10 dBi, 0 dBi | 12.4 (12.4 to 12.5) | 11.0 (11.0 to 11.0) | -1.4 (-1.4 to -1.4) | 13.1 (13.1 to 13.1) | 11.6 (11.5 to 11.6) ‡ | -1.5 (-1.6 to -1.5) | 11.9 (11.8 to 11.9) | -1.3 (-1.3 to -1.2) |
| 5.21 | amplifier inputs known, 0 dBi | 12.8 (12.7 to 12.8) | 11.0 (11.0 to 11.0) | -1.8 (-1.8 to -1.7) | 13.5 (13.4 to 13.5) | 11.6 (11.5 to 11.6) ‡ | -1.9 (-1.9 to -1.8) | 11.9 (11.8 to 11.9) | -1.6 (-1.6 to -1.6) |
| 6.01 | perfect reference | 12.1 (12.1 to 12.1) | 10.3 (10.2 to 10.4) | -1.8 (-1.8 to -1.8) | 12.9 (12.9 to 12.9) | 10.5 (10.4 to 10.5) ‡ | -2.4 (-2.4 to -2.4) | 11.1 (11.0 to 11.1) | -1.8 (-1.9 to -1.8) |
| 6.01 | user data only, 0 dBi towards the satellite | 7.7 (7.5 to 7.9) | 10.0 (9.9 to 10.0) | +2.3 (+2.2 to +2.4) | 12.0 (11.9 to 12.0) | 10.4 (10.4 to 10.5) ‡ | -1.5 (-1.6 to -1.5) | 11.0 (11.0 to 11.1) | -1.0 (-1.0 to -0.9) |
| 6.01 | user data only, 10 dBi towards the satellite | -0.2 (-0.5 to 0.1) | 8.1 (8.1 to 8.2) | +8.3 (+8.0 to +8.7) | 7.9 (7.8 to 7.9) | 10.1 (10.1 to 10.1) ‡ | +2.2 (+2.2 to +2.3) | 10.6 (10.6 to 10.7) | +2.8 (+2.7 to +2.8) |
| 6.01 | user data and a reference antenna of 0 dBi, 0 dBi | 8.8 (8.7 to 8.8) | 10.0 (9.9 to 10.0) | +1.2 (+1.2 to +1.2) | 12.0 (11.9 to 12.0) | 10.4 (10.4 to 10.5) ‡ | -1.5 (-1.6 to -1.5) | 11.0 (11.0 to 11.1) | -1.0 (-1.0 to -0.9) |
| 6.01 | user data and a reference antenna of 10 dBi, 0 dBi | 11.6 (11.6 to 11.7) | 10.0 (9.9 to 10.0) | -1.6 (-1.7 to -1.6) | 12.4 (12.4 to 12.5) | 10.4 (10.4 to 10.5) ‡ | -2.0 (-2.0 to -2.0) | 11.0 (11.0 to 11.1) | -1.4 (-1.5 to -1.4) |
| 6.01 | amplifier inputs known, 0 dBi | 12.0 (12.0 to 12.1) | 10.0 (9.9 to 10.0) | -2.0 (-2.0 to -2.0) | 12.8 (12.8 to 12.8) | 10.4 (10.4 to 10.5) ‡ | -2.4 (-2.4 to -2.3) | 11.0 (11.0 to 11.1) | -1.8 (-1.8 to -1.8) |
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
| -4.56 | perfect reference | -2.1 (-2.2 to -1.9) | -2.2 (-2.2 to -2.1) | -0.1 (-0.2 to 0.0) | -0.4 (-0.5 to -0.3) | -1.5 (-1.6 to -1.5) | -1.1 (-1.3 to -1.0) | -0.4 (-0.4 to -0.4) ‡ | 0.0 (-0.1 to +0.2) |
| -4.56 | user data only, 0 dBi towards the satellite | -2.7 (-2.8 to -2.5) | -2.4 (-2.4 to -2.3) | +0.3 (+0.2 to +0.4) | -0.4 (-0.6 to -0.3) | -1.6 (-1.6 to -1.6) | -1.1 (-1.2 to -1.0) | -0.4 (-0.4 to -0.4) ‡ | 0.0 (-0.1 to +0.2) |
| -4.56 | user data only, 10 dBi towards the satellite | -2.7 (-2.9 to -2.6) | -2.4 (-2.4 to -2.3) | +0.4 (+0.2 to +0.4) | -0.4 (-0.6 to -0.3) | -1.6 (-1.6 to -1.6) | -1.1 (-1.2 to -1.0) | -0.4 (-0.4 to -0.4) ‡ | 0.0 (-0.1 to +0.2) |
| -4.56 | user data and a reference antenna of 0 dBi, 0 dBi | -2.7 (-2.8 to -2.5) | -2.4 (-2.4 to -2.3) | +0.3 (+0.2 to +0.4) | -0.4 (-0.6 to -0.3) | -1.6 (-1.6 to -1.6) | -1.1 (-1.2 to -1.0) | -0.4 (-0.4 to -0.4) ‡ | 0.0 (-0.1 to +0.2) |
| -4.56 | user data and a reference antenna of 10 dBi, 0 dBi | -2.7 (-2.8 to -2.5) | -2.4 (-2.4 to -2.3) | +0.3 (+0.2 to +0.4) | -0.4 (-0.6 to -0.3) | -1.6 (-1.6 to -1.6) | -1.1 (-1.2 to -1.0) | -0.4 (-0.4 to -0.4) ‡ | 0.0 (-0.1 to +0.2) |
| -4.56 | amplifier inputs known, 0 dBi | -2.1 (-2.2 to -1.9) | -2.4 (-2.4 to -2.3) | -0.3 (-0.4 to -0.2) | -0.4 (-0.6 to -0.3) | -1.6 (-1.6 to -1.6) | -1.1 (-1.2 to -1.0) | -0.4 (-0.4 to -0.4) ‡ | 0.0 (-0.1 to +0.2) |
| -0.56 | perfect reference | -1.8 (-1.9 to -1.7) | -2.2 (-2.3 to -2.2) | -0.4 (-0.5 to -0.4) | -0.5 (-0.5 to -0.4) | -1.6 (-1.7 to -1.6) | -1.2 (-1.2 to -1.2) | -0.3 (-0.3 to -0.3) | +0.2 (+0.2 to +0.2) |
| -0.56 | user data only, 0 dBi towards the satellite | -2.4 (-2.6 to -2.3) | -2.4 (-2.5 to -2.4) | 0.0 (-0.2 to +0.1) | -0.5 (-0.5 to -0.5) | -1.7 (-1.7 to -1.7) | -1.2 (-1.2 to -1.1) | -0.3 (-0.3 to -0.3) | +0.2 (+0.1 to +0.2) |
| -0.56 | user data only, 10 dBi towards the satellite | -2.5 (-2.6 to -2.3) | -2.4 (-2.5 to -2.4) | 0.0 (-0.1 to +0.1) | -0.5 (-0.5 to -0.5) | -1.7 (-1.7 to -1.7) | -1.2 (-1.2 to -1.1) | -0.3 (-0.3 to -0.3) | +0.2 (+0.1 to +0.2) |
| -0.56 | user data and a reference antenna of 0 dBi, 0 dBi | -2.4 (-2.6 to -2.3) | -2.4 (-2.5 to -2.4) | 0.0 (-0.2 to +0.1) | -0.5 (-0.5 to -0.5) | -1.7 (-1.7 to -1.7) | -1.2 (-1.2 to -1.1) | -0.3 (-0.3 to -0.3) | +0.2 (+0.1 to +0.2) |
| -0.56 | user data and a reference antenna of 10 dBi, 0 dBi | -2.4 (-2.6 to -2.3) | -2.4 (-2.5 to -2.4) | 0.0 (-0.2 to +0.1) | -0.5 (-0.5 to -0.5) | -1.7 (-1.7 to -1.7) | -1.2 (-1.2 to -1.1) | -0.3 (-0.3 to -0.3) | +0.2 (+0.1 to +0.2) |
| -0.56 | amplifier inputs known, 0 dBi | -1.8 (-1.9 to -1.7) | -2.4 (-2.5 to -2.4) | -0.6 (-0.7 to -0.5) | -0.5 (-0.5 to -0.5) | -1.7 (-1.7 to -1.7) | -1.2 (-1.2 to -1.2) | -0.3 (-0.3 to -0.3) | +0.2 (+0.1 to +0.2) |
| 2.44 | perfect reference | -1.7 (-1.8 to -1.6) | -2.4 (-2.4 to -2.3) | -0.7 (-0.7 to -0.6) | -0.4 (-0.5 to -0.4) | -1.8 (-1.9 to -1.8) | -1.4 (-1.4 to -1.4) | -0.6 (-0.6 to -0.6) | -0.1 (-0.1 to -0.1) |
| 2.44 | user data only, 0 dBi towards the satellite | -2.3 (-2.5 to -2.2) | -2.6 (-2.6 to -2.5) | -0.2 (-0.4 to -0.1) | -0.5 (-0.5 to -0.5) | -1.9 (-1.9 to -1.9) | -1.4 (-1.4 to -1.4) | -0.6 (-0.6 to -0.6) | -0.1 (-0.2 to -0.1) |
| 2.44 | user data only, 10 dBi towards the satellite | -2.4 (-2.5 to -2.2) | -2.6 (-2.6 to -2.5) | -0.2 (-0.3 to -0.1) | -0.5 (-0.5 to -0.5) | -1.9 (-1.9 to -1.9) | -1.4 (-1.4 to -1.4) | -0.6 (-0.6 to -0.6) | -0.1 (-0.2 to -0.1) |
| 2.44 | user data and a reference antenna of 0 dBi, 0 dBi | -2.3 (-2.5 to -2.2) | -2.6 (-2.6 to -2.5) | -0.2 (-0.4 to -0.1) | -0.5 (-0.5 to -0.5) | -1.9 (-1.9 to -1.9) | -1.4 (-1.4 to -1.4) | -0.6 (-0.6 to -0.6) | -0.1 (-0.2 to -0.1) |
| 2.44 | user data and a reference antenna of 10 dBi, 0 dBi | -2.3 (-2.5 to -2.2) | -2.6 (-2.6 to -2.5) | -0.2 (-0.4 to -0.1) | -0.5 (-0.5 to -0.5) | -1.9 (-1.9 to -1.9) | -1.4 (-1.4 to -1.4) | -0.6 (-0.6 to -0.6) | -0.1 (-0.2 to -0.1) |
| 2.44 | amplifier inputs known, 0 dBi | -1.7 (-1.9 to -1.6) | -2.6 (-2.6 to -2.5) | -0.8 (-0.9 to -0.8) | -0.5 (-0.5 to -0.5) | -1.9 (-1.9 to -1.9) | -1.4 (-1.4 to -1.4) | -0.6 (-0.6 to -0.6) | -0.2 (-0.2 to -0.1) |
| 4.44 | perfect reference | -1.9 (-2.1 to -1.7) | -2.6 (-2.6 to -2.5) | -0.7 (-0.8 to -0.6) | -0.7 (-0.7 to -0.7) | -2.1 (-2.1 to -2.1) ‡ | -1.4 (-1.4 to -1.4) | -1.6 (-1.6 to -1.6) | -0.9 (-0.9 to -0.9) |
| 4.44 | user data only, 0 dBi towards the satellite | -2.5 (-2.7 to -2.3) | -2.8 (-2.8 to -2.7) | -0.3 (-0.4 to -0.1) | -0.8 (-0.8 to -0.7) | -2.1 (-2.2 to -2.1) ‡ | -1.4 (-1.4 to -1.4) | -1.6 (-1.6 to -1.6) | -0.9 (-0.9 to -0.8) |
| 4.44 | user data only, 10 dBi towards the satellite | -2.5 (-2.7 to -2.4) | -2.8 (-2.8 to -2.7) | -0.2 (-0.4 to -0.1) | -0.8 (-0.8 to -0.7) | -2.1 (-2.2 to -2.1) ‡ | -1.4 (-1.4 to -1.4) | -1.6 (-1.6 to -1.6) | -0.9 (-0.9 to -0.8) |
| 4.44 | user data and a reference antenna of 0 dBi, 0 dBi | -2.5 (-2.7 to -2.3) | -2.8 (-2.8 to -2.7) | -0.3 (-0.4 to -0.1) | -0.8 (-0.8 to -0.7) | -2.1 (-2.2 to -2.1) ‡ | -1.4 (-1.4 to -1.4) | -1.6 (-1.6 to -1.6) | -0.9 (-0.9 to -0.8) |
| 4.44 | user data and a reference antenna of 10 dBi, 0 dBi | -2.5 (-2.7 to -2.3) | -2.8 (-2.8 to -2.7) | -0.3 (-0.4 to -0.1) | -0.8 (-0.8 to -0.7) | -2.1 (-2.2 to -2.1) ‡ | -1.4 (-1.4 to -1.4) | -1.6 (-1.6 to -1.6) | -0.9 (-0.9 to -0.8) |
| 4.44 | amplifier inputs known, 0 dBi | -1.9 (-2.1 to -1.7) | -2.8 (-2.8 to -2.7) | -0.8 (-1.0 to -0.7) | -0.7 (-0.8 to -0.7) | -2.1 (-2.2 to -2.1) ‡ | -1.4 (-1.4 to -1.4) | -1.6 (-1.6 to -1.6) | -0.9 (-0.9 to -0.9) |
| 5.94 | perfect reference | -1.8 (-1.9 to -1.7) | -2.8 (-2.9 to -2.8) | -1.0 (-1.1 to -1.0) | -0.7 (-0.7 to -0.7) | -2.4 (-2.4 to -2.3) ‡ | -1.6 (-1.7 to -1.6) | -1.4 (-1.5 to -1.4) | -0.7 (-0.7 to -0.7) |
| 5.94 | user data only, 0 dBi towards the satellite | -2.4 (-2.5 to -2.3) | -3.0 (-3.1 to -3.0) | -0.6 (-0.7 to -0.5) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 5.94 | user data only, 10 dBi towards the satellite | -2.5 (-2.6 to -2.4) | -3.0 (-3.1 to -3.0) | -0.5 (-0.6 to -0.5) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 5.94 | user data and a reference antenna of 0 dBi, 0 dBi | -2.4 (-2.5 to -2.3) | -3.0 (-3.1 to -3.0) | -0.6 (-0.7 to -0.5) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 5.94 | user data and a reference antenna of 10 dBi, 0 dBi | -2.4 (-2.5 to -2.3) | -3.0 (-3.1 to -3.0) | -0.6 (-0.7 to -0.5) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 5.94 | amplifier inputs known, 0 dBi | -1.8 (-1.9 to -1.8) | -3.0 (-3.1 to -3.0) | -1.2 (-1.2 to -1.1) | -0.8 (-0.8 to -0.7) | -2.4 (-2.4 to -2.4) ‡ | -1.6 (-1.7 to -1.6) | -1.5 (-1.5 to -1.5) | -0.7 (-0.7 to -0.7) |
| 7.44 | perfect reference | -1.9 (-2.0 to -1.8) | -3.2 (-3.3 to -3.2) | -1.3 (-1.4 to -1.3) | -1.1 (-1.2 to -1.1) | -2.9 (-2.9 to -2.8) ‡ | -1.7 (-1.7 to -1.7) | -2.5 (-2.6 to -2.5) ‡ | -1.4 (-1.4 to -1.4) |
| 7.44 | user data only, 0 dBi towards the satellite | -2.6 (-2.7 to -2.5) | -3.4 (-3.5 to -3.3) | -0.8 (-0.9 to -0.7) | -1.2 (-1.2 to -1.2) | -2.9 (-2.9 to -2.9) ‡ | -1.7 (-1.7 to -1.6) | -2.6 (-2.6 to -2.5) ‡ | -1.4 (-1.4 to -1.3) |
| 7.44 | user data only, 10 dBi towards the satellite | -2.6 (-2.8 to -2.5) | -3.4 (-3.5 to -3.3) | -0.8 (-0.9 to -0.7) | -1.2 (-1.2 to -1.2) | -2.9 (-2.9 to -2.9) ‡ | -1.7 (-1.7 to -1.6) | -2.6 (-2.6 to -2.5) ‡ | -1.3 (-1.4 to -1.3) |
| 7.44 | user data and a reference antenna of 0 dBi, 0 dBi | -2.6 (-2.7 to -2.5) | -3.4 (-3.5 to -3.3) | -0.8 (-0.9 to -0.7) | -1.2 (-1.2 to -1.2) | -2.9 (-2.9 to -2.9) ‡ | -1.7 (-1.7 to -1.6) | -2.6 (-2.6 to -2.5) ‡ | -1.4 (-1.4 to -1.3) |
| 7.44 | user data and a reference antenna of 10 dBi, 0 dBi | -2.6 (-2.7 to -2.5) | -3.4 (-3.5 to -3.3) | -0.8 (-0.9 to -0.7) | -1.2 (-1.2 to -1.2) | -2.9 (-2.9 to -2.9) ‡ | -1.7 (-1.7 to -1.6) | -2.6 (-2.6 to -2.5) ‡ | -1.4 (-1.4 to -1.3) |
| 7.44 | amplifier inputs known, 0 dBi | -1.9 (-2.0 to -1.8) | -3.4 (-3.5 to -3.3) | -1.5 (-1.5 to -1.4) | -1.2 (-1.2 to -1.1) | -2.9 (-2.9 to -2.9) ‡ | -1.7 (-1.7 to -1.7) | -2.6 (-2.6 to -2.5) ‡ | -1.4 (-1.4 to -1.4) |
| 8.44 | perfect reference | -2.3 (-2.4 to -2.2) | -3.7 (-3.7 to -3.6) | -1.4 (-1.4 to -1.3) | -1.5 (-1.6 to -1.5) | -3.3 (-3.4 to -3.3) ‡ | -1.8 (-1.8 to -1.8) | -2.1 (-2.2 to -2.1) | -0.6 (-0.6 to -0.6) |
| 8.44 | user data only, 0 dBi towards the satellite | -3.0 (-3.1 to -2.9) | -3.8 (-3.9 to -3.8) | -0.8 (-0.9 to -0.7) | -1.6 (-1.6 to -1.6) | -3.4 (-3.4 to -3.3) ‡ | -1.7 (-1.7 to -1.7) | -2.2 (-2.2 to -2.1) | -0.6 (-0.6 to -0.5) |
| 8.44 | user data only, 10 dBi towards the satellite | -3.1 (-3.2 to -3.0) | -3.8 (-3.9 to -3.8) | -0.8 (-0.8 to -0.7) | -1.6 (-1.7 to -1.6) | -3.4 (-3.4 to -3.3) ‡ | -1.7 (-1.7 to -1.7) | -2.2 (-2.2 to -2.1) | -0.6 (-0.6 to -0.5) |
| 8.44 | user data and a reference antenna of 0 dBi, 0 dBi | -3.0 (-3.1 to -2.9) | -3.8 (-3.9 to -3.8) | -0.8 (-0.9 to -0.7) | -1.6 (-1.6 to -1.6) | -3.4 (-3.4 to -3.3) ‡ | -1.7 (-1.7 to -1.7) | -2.2 (-2.2 to -2.1) | -0.6 (-0.6 to -0.5) |
| 8.44 | user data and a reference antenna of 10 dBi, 0 dBi | -3.0 (-3.1 to -2.9) | -3.8 (-3.9 to -3.8) | -0.8 (-0.9 to -0.7) | -1.6 (-1.6 to -1.6) | -3.4 (-3.4 to -3.3) ‡ | -1.7 (-1.7 to -1.7) | -2.2 (-2.2 to -2.1) | -0.6 (-0.6 to -0.5) |
| 8.44 | amplifier inputs known, 0 dBi | -2.3 (-2.4 to -2.3) | -3.8 (-3.9 to -3.8) | -1.5 (-1.5 to -1.4) | -1.6 (-1.6 to -1.5) | -3.4 (-3.4 to -3.3) ‡ | -1.8 (-1.8 to -1.8) | -2.2 (-2.2 to -2.1) | -0.6 (-0.6 to -0.6) |
| 9.44 | perfect reference | -2.9 (-2.9 to -2.8) | -4.3 (-4.4 to -4.3) | -1.5 (-1.5 to -1.4) | -2.1 (-2.1 to -2.0) | -4.1 (-4.1 to -4.0) ‡ | -2.0 (-2.1 to -2.0) | -2.7 (-2.7 to -2.6) | -0.6 (-0.6 to -0.6) |
| 9.44 | user data only, 0 dBi towards the satellite | -3.6 (-3.7 to -3.5) | -4.5 (-4.5 to -4.4) | -0.9 (-0.9 to -0.8) | -2.1 (-2.2 to -2.1) | -4.1 (-4.2 to -4.1) ‡ | -2.0 (-2.0 to -1.9) | -2.7 (-2.8 to -2.7) | -0.6 (-0.6 to -0.6) |
| 9.44 | user data only, 10 dBi towards the satellite | -3.6 (-3.7 to -3.6) | -4.5 (-4.5 to -4.4) | -0.8 (-0.9 to -0.8) | -2.2 (-2.2 to -2.1) | -4.1 (-4.2 to -4.1) ‡ | -2.0 (-2.0 to -1.9) | -2.7 (-2.8 to -2.7) | -0.6 (-0.6 to -0.6) |
| 9.44 | user data and a reference antenna of 0 dBi, 0 dBi | -3.6 (-3.7 to -3.5) | -4.5 (-4.5 to -4.4) | -0.9 (-0.9 to -0.8) | -2.1 (-2.2 to -2.1) | -4.1 (-4.2 to -4.1) ‡ | -2.0 (-2.0 to -1.9) | -2.7 (-2.8 to -2.7) | -0.6 (-0.6 to -0.6) |
| 9.44 | user data and a reference antenna of 10 dBi, 0 dBi | -3.6 (-3.7 to -3.5) | -4.5 (-4.5 to -4.4) | -0.9 (-0.9 to -0.8) | -2.1 (-2.2 to -2.1) | -4.1 (-4.2 to -4.1) ‡ | -2.0 (-2.0 to -1.9) | -2.7 (-2.8 to -2.7) | -0.6 (-0.6 to -0.6) |
| 9.44 | amplifier inputs known, 0 dBi | -2.9 (-3.0 to -2.8) | -4.5 (-4.5 to -4.4) | -1.6 (-1.6 to -1.5) | -2.1 (-2.1 to -2.1) | -4.1 (-4.2 to -4.1) ‡ | -2.0 (-2.0 to -2.0) | -2.7 (-2.8 to -2.7) | -0.7 (-0.7 to -0.6) |
| 10.24 | perfect reference | -3.5 (-3.5 to -3.5) | -5.4 (-5.5 to -5.4) | -2.0 (-2.0 to -1.9) | -2.6 (-2.6 to -2.6) | -5.3 (-5.3 to -5.3) ‡ | -2.7 (-2.7 to -2.7) | -3.3 (-3.4 to -3.3) | -0.7 (-0.8 to -0.7) |
| 10.24 | user data only, 0 dBi towards the satellite | -4.3 (-4.3 to -4.2) | -5.6 (-5.6 to -5.5) | -1.3 (-1.3 to -1.2) | -2.7 (-2.7 to -2.7) | -5.3 (-5.4 to -5.3) ‡ | -2.6 (-2.7 to -2.6) | -3.4 (-3.4 to -3.3) | -0.7 (-0.7 to -0.7) |
| 10.24 | user data only, 10 dBi towards the satellite | -4.3 (-4.4 to -4.3) | -5.6 (-5.6 to -5.5) | -1.3 (-1.3 to -1.2) | -2.7 (-2.7 to -2.7) | -5.3 (-5.4 to -5.3) ‡ | -2.6 (-2.6 to -2.6) | -3.4 (-3.4 to -3.3) | -0.7 (-0.7 to -0.7) |
| 10.24 | user data and a reference antenna of 0 dBi, 0 dBi | -4.3 (-4.3 to -4.2) | -5.6 (-5.6 to -5.5) | -1.3 (-1.3 to -1.2) | -2.7 (-2.7 to -2.7) | -5.3 (-5.4 to -5.3) ‡ | -2.6 (-2.7 to -2.6) | -3.4 (-3.4 to -3.3) | -0.7 (-0.7 to -0.7) |
| 10.24 | user data and a reference antenna of 10 dBi, 0 dBi | -4.3 (-4.3 to -4.2) | -5.6 (-5.6 to -5.5) | -1.3 (-1.3 to -1.2) | -2.7 (-2.7 to -2.7) | -5.3 (-5.4 to -5.3) ‡ | -2.6 (-2.7 to -2.6) | -3.4 (-3.4 to -3.3) | -0.7 (-0.7 to -0.7) |
| 10.24 | amplifier inputs known, 0 dBi | -3.5 (-3.6 to -3.5) | -5.6 (-5.6 to -5.5) | -2.0 (-2.1 to -2.0) | -2.6 (-2.6 to -2.6) | -5.3 (-5.4 to -5.3) ‡ | -2.7 (-2.7 to -2.7) | -3.4 (-3.4 to -3.3) | -0.8 (-0.8 to -0.7) |

D3 minus D4 over all targets and seeds of a case [dB]. In brackets: the combinations that the detection report would rank.

| Case | Receiver | Symbols | Combinations | D3 leads by 0.5 dB or more | D4 leads by 0.5 dB or more | lowest | median | highest |
|---|---|---|---|---|---|---|---|---|
| S band | user data only, 0 dBi towards the satellite | Gaussian in both | 33 (33) | 33 (33) | 0 (0) | +1.4 | +3.5 | +4.0 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 unchanged | 33 (9) | 0 (0) | 32 (8) | -2.9 | -1.1 | -0.4 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its largest common drive | 33 (0) | 0 (0) | 27 (0) | -2.7 | -0.8 | -0.2 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 calibrated again | 33 (33) | 0 (0) | 30 (30) | -1.5 | -1.1 | -0.4 |
| S band | user data only, 0 dBi towards the satellite | QPSK in D4, Gaussian in D3 | 33 (33) | 0 (0) | 33 (33) | -3.2 | -2.1 | -1.2 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its best variant | 33 (3) | 0 (0) | 25 (3) | -1.3 | -0.7 | -0.2 |
| S band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its best variant that would be ranked | 33 (33) | 0 (0) | 30 (30) | -1.5 | -1.1 | -0.4 |
| S band | user data only, 10 dBi towards the satellite | Gaussian in both | 33 (33) | 33 (33) | 0 (0) | +6.2 | +7.9 | +8.9 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 unchanged | 33 (9) | 22 (6) | 0 (0) | -0.2 | +0.9 | +3.2 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its largest common drive | 33 (0) | 18 (0) | 5 (0) | -1.0 | +1.0 | +3.3 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 calibrated again | 33 (33) | 18 (18) | 9 (9) | -1.2 | +1.7 | +3.3 |
| S band | user data only, 10 dBi towards the satellite | QPSK in D4, Gaussian in D3 | 33 (33) | 2 (2) | 21 (21) | -4.2 | -1.4 | +0.7 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its best variant | 33 (12) | 18 (6) | 5 (2) | -1.0 | +1.7 | +3.3 |
| S band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its best variant that would be ranked | 33 (33) | 18 (18) | 9 (9) | -1.2 | +1.7 | +3.3 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | Gaussian in both | 33 (33) | 0 (0) | 29 (29) | -2.3 | -1.0 | +0.2 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 unchanged | 33 (9) | 0 (0) | 33 (9) | -3.4 | -1.5 | -1.2 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its largest common drive | 33 (0) | 0 (0) | 33 (0) | -3.2 | -1.2 | -0.8 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 calibrated again | 33 (33) | 0 (0) | 33 (33) | -1.9 | -1.5 | -1.1 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in D4, Gaussian in D3 | 33 (33) | 0 (0) | 33 (33) | -3.7 | -1.9 | -1.7 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its best variant | 33 (3) | 0 (0) | 33 (3) | -1.7 | -1.1 | -0.8 |
| S band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its best variant that would be ranked | 33 (33) | 0 (0) | 33 (33) | -1.9 | -1.5 | -1.1 |
| S band | perfect reference | Gaussian in both | 33 (33) | 0 (0) | 29 (29) | -2.5 | -1.0 | +0.2 |
| S band | perfect reference | QPSK in both, D3 unchanged | 33 (9) | 0 (0) | 33 (9) | -3.8 | -1.6 | -1.3 |
| S band | perfect reference | QPSK in both, D3 at its largest common drive | 33 (0) | 0 (0) | 33 (0) | -3.6 | -1.3 | -0.8 |
| S band | perfect reference | QPSK in both, D3 calibrated again | 33 (33) | 0 (0) | 33 (33) | -2.3 | -1.5 | -1.4 |
| S band | perfect reference | QPSK in D4, Gaussian in D3 | 33 (33) | 0 (0) | 33 (33) | -3.9 | -1.9 | -1.7 |
| S band | perfect reference | QPSK in both, D3 at its best variant | 33 (0) | 0 (0) | 33 (0) | -2.1 | -1.2 | -0.8 |
| S band | perfect reference | QPSK in both, D3 at its best variant that would be ranked | 33 (33) | 0 (0) | 33 (33) | -2.3 | -1.5 | -1.2 |
| Ku band | user data only, 0 dBi towards the satellite | Gaussian in both | 30 (30) | 3 (3) | 14 (14) | -1.3 | -0.4 | +1.0 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 unchanged | 30 (12) | 0 (0) | 30 (12) | -2.7 | -1.5 | -1.0 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its largest common drive | 30 (9) | 0 (0) | 30 (9) | -1.9 | -1.5 | -0.9 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 calibrated again | 30 (21) | 0 (0) | 18 (15) | -1.4 | -0.6 | +0.4 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in D4, Gaussian in D3 | 30 (30) | 0 (0) | 30 (30) | -2.9 | -2.1 | -1.7 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its best variant | 30 (27) | 0 (0) | 15 (12) | -0.7 | -0.4 | +0.5 |
| Ku band | user data only, 0 dBi towards the satellite | QPSK in both, D3 at its best variant that would be ranked | 27 (27) | 0 (0) | 12 (12) | -0.7 | -0.2 | +0.5 |
| Ku band | user data only, 10 dBi towards the satellite | Gaussian in both | 30 (30) | 3 (3) | 13 (13) | -1.3 | -0.4 | +1.0 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 unchanged | 30 (12) | 0 (0) | 30 (12) | -2.6 | -1.5 | -1.0 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its largest common drive | 30 (9) | 0 (0) | 30 (9) | -1.9 | -1.5 | -0.9 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 calibrated again | 30 (21) | 0 (0) | 18 (15) | -1.4 | -0.6 | +0.4 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in D4, Gaussian in D3 | 30 (30) | 0 (0) | 30 (30) | -2.9 | -2.1 | -1.7 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its best variant | 30 (27) | 0 (0) | 15 (12) | -0.7 | -0.4 | +0.5 |
| Ku band | user data only, 10 dBi towards the satellite | QPSK in both, D3 at its best variant that would be ranked | 27 (27) | 0 (0) | 12 (12) | -0.7 | -0.2 | +0.5 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | Gaussian in both | 30 (30) | 3 (3) | 14 (14) | -1.3 | -0.4 | +1.0 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 unchanged | 30 (12) | 0 (0) | 30 (12) | -2.7 | -1.5 | -1.0 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its largest common drive | 30 (9) | 0 (0) | 30 (9) | -1.9 | -1.5 | -0.9 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 calibrated again | 30 (21) | 0 (0) | 18 (15) | -1.4 | -0.6 | +0.4 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in D4, Gaussian in D3 | 30 (30) | 0 (0) | 30 (30) | -2.9 | -2.1 | -1.7 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its best variant | 30 (27) | 0 (0) | 15 (12) | -0.7 | -0.4 | +0.5 |
| Ku band | user data and a reference antenna of 10 dBi, 0 dBi | QPSK in both, D3 at its best variant that would be ranked | 27 (27) | 0 (0) | 12 (12) | -0.7 | -0.2 | +0.5 |
| Ku band | perfect reference | Gaussian in both | 30 (30) | 1 (1) | 22 (22) | -2.0 | -0.9 | +0.6 |
| Ku band | perfect reference | QPSK in both, D3 unchanged | 30 (12) | 0 (0) | 30 (12) | -2.7 | -1.5 | -1.0 |
| Ku band | perfect reference | QPSK in both, D3 at its largest common drive | 30 (9) | 0 (0) | 30 (9) | -2.0 | -1.5 | -0.9 |
| Ku band | perfect reference | QPSK in both, D3 calibrated again | 30 (21) | 0 (0) | 18 (15) | -1.4 | -0.6 | +0.4 |
| Ku band | perfect reference | QPSK in D4, Gaussian in D3 | 30 (30) | 0 (0) | 30 (30) | -2.9 | -2.0 | -1.6 |
| Ku band | perfect reference | QPSK in both, D3 at its best variant | 30 (27) | 1 (1) | 14 (11) | -0.7 | -0.4 | +0.5 |
| Ku band | perfect reference | QPSK in both, D3 at its best variant that would be ranked | 27 (27) | 1 (1) | 11 (11) | -0.7 | -0.2 | +0.5 |

## What the check does not cover

- Other user layouts. In the layout of both cases one user lies close to the sensing direction (beam correlation 0.65). An earlier single run over 6 layouts with QPSK symbols in D4 only, which is not repeated here, left D4 behind in 2 of them.
- 16QAM symbols and their own limit of 12.5 %, and any other alphabet.
- D3 designed for QPSK: the model of the amplifier distortion inside the design and the drive cap per element hold for Gaussian signals; only the calibration against measured values was repeated, with the further search named above. A better design for QPSK may exist.
- Multi-carrier transmission. The streams here are single-carrier. The time samples of many QPSK subcarriers are close to Gaussian, so the QPSK values cannot be carried over to an OFDM downlink without a run of their own.
- D2c, the clipped and filtered variant.
- The scatter beyond the seeds used (3): the ranges are those of these seeds.
- The comparison is at equal SINDR, not at equal rate. The rate of QPSK symbols is below the log2(1 + SINDR) of the study at every target, by little at the lowest ones. QPSK carries at most 2 bit per symbol, so that it cannot reach that rate at all where it is higher: 2.11 bit/s/Hz at 5.21 dB, 2.32 bit/s/Hz at 6.01 dB, 2.48 bit/s/Hz at 6.61 dB, 2.30 bit/s/Hz at 5.94 dB, 2.71 bit/s/Hz at 7.44 dB, 3.00 bit/s/Hz at 8.44 dB, 3.29 bit/s/Hz at 9.44 dB, 3.53 bit/s/Hz at 10.24 dB.

## Code state

Commit c5cc7881451d312ac56451285201cbfb37d2f726, package sources 017415c61774799d (the same as those of the stored fronts), computing functions of this script 31e53340fc77797f; Python 3.13.18, numpy 2.5.5, scipy 1.18.1, jax 0.12.2. Processor time 10.3 h. Command: `scripts/c3_alphabet_check.py --all-targets`.
