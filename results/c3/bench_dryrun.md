# C3 bench measurement: dry run on simulated captures

Produced by `scripts/c3_bench_dryrun.py`.
No hardware was used: every number below comes from a simulated chain. The radio
imperfections called "typical" are assumptions, not measured values of any device:
receiver noise 50 dB below the saturation output, transmitter noise -55 dB, radio alone leaking at 45 dB, 12-bit converters, phase noise 0.5° rms, image -45 dB, offset -45 dB, gain drift 0.2 dB rms and arbitrary phase between captures.
Output powers are in dB relative to the saturation output power of the amplifier.

## A. Values to expect: permitted output power at a leakage limit

Noise-free memoryless amplifier, 16384 symbols, root-raised-cosine pulse
(roll-off 0.25), leakage ratio as in the study (worse adjacent channel). `SDR` is the
in-band signal-to-distortion ratio after the matched filter at the permitted power.
Peak-to-average power ratio of the probes: gaussian 10.8 dB, ce 4.9 dB, clip-6 2.1 dB, clip-3 2.4 dB, clip+0 3.0 dB, clip+3 4.3 dB.

| amplifier | limit [dB] | Gaussian [dB] | const. envelope [dB] | CE − Gaussian [dB] | drive Gaussian [dB] | drive CE [dB] | SDR Gaussian / CE [dB] |
|---|---|---|---|---|---|---|---|
| Rapp s = 1 | 24 | -4.90 | -2.77 | +2.13 | -1.83 | +1.16 | 16.6 / 24.5 |
| Rapp s = 1 | 30 | -8.33 | -5.58 | +2.75 | -7.01 | -3.86 | 22.4 / 29.9 |
| Rapp s = 1 | 36 | -11.67 | -8.56 | +3.11 | -11.07 | -7.76 | 28.5 / 35.6 |
| Rapp s = 2 | 24 | -3.47 | -1.47 | +2.01 | -1.53 | +1.00 | 16.4 / 23.9 |
| Rapp s = 2 | 30 | -5.80 | -3.01 | +2.78 | -5.04 | -2.00 | 22.4 / 29.0 |
| Rapp s = 2 | 36 | -7.91 | -4.62 | +3.29 | -7.60 | -4.16 | 28.6 / 34.7 |
| Rapp s = 3 | 24 | -3.15 | -1.12 | +2.04 | -1.58 | +0.85 | 16.4 / 23.5 |
| Rapp s = 3 | 30 | -5.20 | -2.28 | +2.92 | -4.64 | -1.51 | 22.6 / 28.5 |
| Rapp s = 3 | 36 | -6.99 | -3.48 | +3.52 | -6.78 | -3.15 | 28.9 / 34.1 |
| Rapp s = 5 | 24 | -3.01 | -0.91 | +2.10 | -1.71 | +0.67 | 16.5 / 23.1 |
| Rapp s = 5 | 30 | -4.89 | -1.81 | +3.08 | -4.48 | -1.25 | 22.8 / 27.9 |
| Rapp s = 5 | 36 | -6.50 | -2.73 | +3.77 | -6.36 | -2.51 | 29.4 / 33.6 |
| soft limiter | 24 | -2.98 | -0.78 | +2.19 | -1.92 | +0.39 | 16.7 / 22.6 |
| soft limiter | 30 | -4.81 | -1.51 | +3.30 | -4.53 | -1.19 | 23.3 / 27.4 |
| soft limiter | 36 | -6.32 | -2.26 | +4.06 | -6.25 | -2.17 | 30.3 / 33.6 |
| Rapp s = 2, phase 10° | 24 | -3.53 | -1.49 | +2.03 | -1.63 | +0.93 | 16.4 / 23.9 |
| Rapp s = 2, phase 10° | 30 | -5.94 | -3.10 | +2.83 | -5.23 | -2.13 | 22.5 / 29.1 |
| Rapp s = 2, phase 10° | 36 | -8.23 | -4.88 | +3.35 | -7.96 | -4.48 | 28.6 / 34.9 |
| Rapp s = 2, phase 20° | 24 | -3.70 | -1.58 | +2.12 | -1.93 | +0.72 | 16.5 / 23.9 |
| Rapp s = 2, phase 20° | 30 | -6.38 | -3.40 | +2.98 | -5.79 | -2.57 | 22.5 / 29.3 |
| Rapp s = 2, phase 20° | 36 | -9.24 | -5.79 | +3.45 | -9.06 | -5.53 | 28.6 / 35.4 |

Reading. For the amplifier model of the study (Rapp s = 2) and the limit of 24 dB the shaped
constant-envelope probe may radiate 2.01 dB more than the Gaussian probe. Over the amplifier shapes of the table the ratio lies between 2.01 and 2.19 dB at 24 dB; 2.75 and 3.30 dB at 30 dB; 3.11 and 4.06 dB at 36 dB.

Clipped and filtered Gaussian probe (clip level in dB relative to its root-mean-square
amplitude): permitted output power / in-band SDR, both in dB. The SDR includes the clipping
noise, which is why a hard clip buys output power at the price of in-band quality.

| amplifier | limit [dB] | clip -6 dB | clip -3 dB | clip +0 dB | clip +3 dB | const. envelope |
|---|---|---|---|---|---|---|
| Rapp s = 1 | 24 | -2.24 / 7.6 | -2.60 / 8.5 | -3.17 / 10.2 | -3.95 / 12.8 | -2.77 / 24.5 |
| Rapp s = 2 | 24 | -1.14 / 7.6 | -1.40 / 8.5 | -1.86 / 10.1 | -2.55 / 12.7 | -1.47 / 23.9 |
| Rapp s = 2 | 30 | -2.45 / 8.0 | -2.75 / 9.1 | -3.32 / 11.0 | -4.23 / 14.5 | -3.01 / 29.0 |
| Rapp s = 2 | 36 | -3.86 / 8.2 | -4.19 / 9.3 | -4.80 / 11.4 | -5.82 / 15.4 | -4.62 / 34.7 |
| Rapp s = 3 | 24 | -0.87 / 7.6 | -1.10 / 8.5 | -1.54 / 10.1 | -2.23 / 12.7 | -1.12 / 23.5 |
| Rapp s = 5 | 24 | -0.72 / 7.6 | -0.95 / 8.5 | -1.38 / 10.1 | -2.07 / 12.8 | -0.91 / 23.1 |
| soft limiter | 24 | -0.66 / 7.6 | -0.89 / 8.5 | -1.32 / 10.2 | -2.03 / 12.9 | -0.78 / 22.6 |
| Rapp s = 2, phase 10° | 24 | -1.16 / 7.6 | -1.42 / 8.5 | -1.89 / 10.1 | -2.59 / 12.7 | -1.49 / 23.9 |
| Rapp s = 2, phase 20° | 24 | -1.22 / 7.6 | -1.49 / 8.6 | -1.98 / 10.2 | -2.71 / 12.8 | -1.58 / 23.9 |

## B. Precision from the record length

Rapp s = 2, limit 24 dB. Each row: 16 independent probes of that length;
bias against a record of 65536 symbols (Gaussian -3.404 dB, constant envelope -1.466 dB).

| symbols | Gaussian bias / std [dB] | CE bias / std [dB] | ratio mean / std [dB] |
|---|---|---|---|
| 1024 | -0.095 / 0.151 | -0.022 / 0.061 | 2.011 / 0.170 |
| 4096 | -0.069 / 0.053 | +0.008 / 0.030 | 2.015 / 0.054 |
| 16384 | -0.065 / 0.032 | +0.004 / 0.015 | 2.007 / 0.033 |

Error of a stepped drive sweep with linear interpolation against bisection on the same probe:

| probe | step [dB] | error of the permitted output power [dB] |
|---|---|---|
| gaussian | 2.00 | +0.001 |
| gaussian | 1.00 | +0.000 |
| gaussian | 0.50 | +0.000 |
| gaussian | 0.25 | +0.000 |
| ce | 2.00 | -0.005 |
| ce | 1.00 | -0.002 |
| ce | 0.50 | -0.000 |
| ce | 0.25 | -0.000 |

## C. What the radio must deliver

Rapp s = 2, 4096 symbols, 4 periods per capture, sweep step 0.5 dB, saturation
drive at -16 dB full scale, every level sent as a frame with a pilot at -36 dB full scale.
Each row changes one property of the chain; the entries are the errors of the measured
permitted output power against the ideal chain (same probes), and of their ratio.
"Radio alone leaks at X dB" is the leakage ratio of a Gaussian probe that the radio shows
without amplifier at the mean level of the saturation drive (a compression that is cubic to
first order and saturates).

Limit 24 dB (ideal chain: Gaussian -3.50 dB, constant envelope -1.48 dB):

| chain | Gaussian [dB] | CE [dB] | ratio [dB] |
|---|---|---|---|
| receiver noise 20 dB below saturation output | -0.46 | -0.10 | +0.36 |
| receiver noise 20 dB below saturation output, floor subtracted | +0.04 | +0.02 | -0.02 |
| receiver noise 30 dB below saturation output | -0.05 | -0.03 | +0.02 |
| receiver noise 30 dB below saturation output, floor subtracted | -0.04 | +0.01 | +0.05 |
| receiver noise 40 dB below saturation output | -0.01 | -0.01 | +0.00 |
| receiver noise 40 dB below saturation output, floor subtracted | -0.00 | -0.01 | -0.01 |
| receiver noise 50 dB below saturation output | -0.00 | +0.00 | +0.00 |
| receiver noise 50 dB below saturation output, floor subtracted | -0.00 | +0.00 | +0.00 |
| radio alone leaks at 28 dB | -0.59 | -0.59 | +0.00 |
| radio alone leaks at 30 dB | -0.39 | -0.39 | +0.00 |
| radio alone leaks at 34 dB | -0.19 | -0.19 | -0.00 |
| radio alone leaks at 40 dB | -0.08 | -0.08 | -0.00 |
| radio alone leaks at 50 dB | -0.02 | -0.02 | -0.00 |
| direct leak transmitter to receiver, 30 dB below the path | +0.11 | +0.10 | -0.01 |
| direct leak transmitter to receiver, 40 dB below the path | +0.03 | +0.03 | -0.00 |
| direct leak transmitter to receiver, 50 dB below the path | +0.01 | +0.01 | -0.00 |
| transmitter noise -40 dB | -0.00 | +0.02 | +0.02 |
| transmitter noise -50 dB | -0.00 | -0.00 | -0.00 |
| transmitter noise -60 dB | -0.00 | -0.00 | -0.00 |
| 12-bit transmit converter | -0.00 | -0.00 | +0.00 |
| 10-bit transmit converter | +0.01 | +0.01 | +0.00 |
| 8-bit transmit converter | -0.02 | +0.01 | +0.03 |
| 12-bit receive converter, saturation output at -6 dB full scale | -0.00 | -0.00 | -0.00 |
| 12-bit receive converter, saturation output at -20 dB full scale | -0.00 | -0.00 | +0.00 |
| 12-bit receive converter, saturation output at -40 dB full scale | -0.04 | +0.00 | +0.04 |
| phase noise 0.3° rms | -0.00 | +0.00 | +0.00 |
| phase noise 1.0° rms | +0.00 | +0.00 | +0.00 |
| phase noise 3.0° rms | +0.00 | +0.00 | -0.00 |
| image 40 dB below the signal | -0.00 | -0.00 | +0.00 |
| image 30 dB below the signal | +0.00 | +0.00 | +0.00 |
| offset 40 dB below saturation output | +0.03 | +0.02 | -0.00 |
| gain drift 0.5 dB rms between captures | +0.00 | -0.00 | -0.00 |
| typical radio (all assumed imperfections together) | -0.03 | -0.02 | +0.01 |

Limit 30 dB (ideal chain: Gaussian -5.78 dB, constant envelope -3.02 dB):

| chain | Gaussian [dB] | CE [dB] | ratio [dB] |
|---|---|---|---|
| receiver noise 20 dB below saturation output | – | – | – |
| receiver noise 20 dB below saturation output, floor subtracted | +0.02 | +0.01 | -0.00 |
| receiver noise 30 dB below saturation output | -0.27 | -0.11 | +0.17 |
| receiver noise 30 dB below saturation output, floor subtracted | -0.05 | +0.01 | +0.06 |
| receiver noise 40 dB below saturation output | -0.03 | -0.02 | +0.01 |
| receiver noise 40 dB below saturation output, floor subtracted | -0.00 | -0.01 | -0.01 |
| receiver noise 50 dB below saturation output | -0.00 | +0.00 | +0.01 |
| receiver noise 50 dB below saturation output, floor subtracted | -0.00 | +0.00 | +0.00 |
| radio alone leaks at 28 dB | -0.90 | -0.94 | -0.04 |
| radio alone leaks at 30 dB | -0.61 | -0.64 | -0.03 |
| radio alone leaks at 34 dB | -0.31 | -0.33 | -0.02 |
| radio alone leaks at 40 dB | -0.13 | -0.14 | -0.01 |
| radio alone leaks at 50 dB | -0.03 | -0.03 | -0.00 |
| direct leak transmitter to receiver, 30 dB below the path | +0.07 | +0.06 | -0.01 |
| direct leak transmitter to receiver, 40 dB below the path | +0.02 | +0.02 | -0.00 |
| direct leak transmitter to receiver, 50 dB below the path | +0.01 | +0.01 | -0.00 |
| transmitter noise -40 dB | -0.01 | +0.01 | +0.02 |
| transmitter noise -50 dB | -0.00 | -0.00 | -0.00 |
| transmitter noise -60 dB | -0.00 | -0.00 | -0.00 |
| 12-bit transmit converter | -0.00 | -0.00 | +0.00 |
| 10-bit transmit converter | -0.01 | +0.00 | +0.01 |
| 8-bit transmit converter | -0.37 | -0.08 | +0.28 |
| 12-bit receive converter, saturation output at -6 dB full scale | -0.00 | -0.00 | +0.00 |
| 12-bit receive converter, saturation output at -20 dB full scale | -0.00 | -0.00 | -0.00 |
| 12-bit receive converter, saturation output at -40 dB full scale | -0.43 | -0.14 | +0.29 |
| phase noise 0.3° rms | -0.00 | -0.00 | -0.00 |
| phase noise 1.0° rms | -0.00 | -0.00 | +0.00 |
| phase noise 3.0° rms | +0.00 | -0.00 | -0.01 |
| image 40 dB below the signal | -0.00 | +0.00 | +0.00 |
| image 30 dB below the signal | -0.00 | +0.00 | +0.00 |
| offset 40 dB below saturation output | +0.03 | +0.03 | -0.00 |
| gain drift 0.5 dB rms between captures | +0.00 | -0.00 | -0.00 |
| typical radio (all assumed imperfections together) | -0.06 | -0.05 | +0.01 |

A dash means that no level of the sweep met the limit, or that every level met it.

## D. Recovering the amplifier characteristic and predicting the sweeps

Typical radio. Characterisation probe: Gaussian, 8192 symbols, mean drive 1 dB above
saturation, 4 periods. The fitted law is a Rapp amplitude curve with a phase term;
the 1 dB compression point is read from the measured curve without a model
(for a Rapp amplifier with s = 2 it lies 1.16 dB below the saturation drive).

| true amplifier | fitted s | fitted saturation drive, error [dB] | fitted phase [°] | 1 dB compression, input [dB rel. true saturation drive] | largest drive in data [dB] | fit error [dB] / [°] |
|---|---|---|---|---|---|---|
| Rapp s = 2 | 1.95 | +0.00 | +0.1 | -1.26 | +7.9 | 0.002 / 0.02 |
| Rapp s = 1.2, phase 10° | 1.19 | -0.06 | +9.7 | -3.94 | +8.0 | 0.002 / 0.02 |
| Rapp s = 3, phase -5° | 2.90 | +0.02 | -4.9 | -0.10 | +7.9 | 0.003 / 0.02 |
| soft limiter (not a Rapp law) | 46.08 | +0.06 | +0.1 | +1.01 | +7.9 | 0.010 / 0.02 |
| Rapp s = 2, echo 0.1 one sample after the amplifier | 1.94 | +0.03 | +0.1 | -1.28 | +7.9 | 0.002 / 0.02 |
| Rapp s = 2, echo 0.1 one sample before the amplifier | 1.96 | -0.81 | +0.1 | -2.04 | +8.7 | 0.002 / 0.02 |
| Rapp s = 2, echo 0.2 one symbol after the amplifier | 1.92 | +0.21 | +0.8 | -0.87 | +7.7 | 0.043 / 0.25 |
| Rapp s = 2, echo 0.2 one symbol before the amplifier | 1.89 | +0.04 | +0.7 | -1.14 | +7.9 | 0.017 / 0.24 |
| Rapp s = 2, direct leak 30 dB below the path | 1.83 | +0.14 | +2.8 | -1.23 | +7.8 | 0.013 / 0.20 |
| Rapp s = 2, direct leak 40 dB below the path | 1.91 | +0.04 | +0.9 | -1.27 | +7.9 | 0.005 / 0.07 |

Permitted output power predicted from the amplifier characteristic minus the one measured by
a pilot-referenced drive sweep on the same chain (floor subtracted), in dB. `fit` uses the
fitted Rapp law with phase term, `table` the measured gain curve itself (no law assumed;
beyond the largest measured amplitude the output is held, which concerns at most 0.02 % of the samples).
With an echo of one symbol before the amplifier the gain is no longer a function of the
instantaneous amplitude, and the predictions depart from the measurement by several tenths
of a dB: that departure is what the measurement looks for when it asks whether a memoryless
model is adequate. A dash in a `table` entry means that the curve read from the capture was
too rough to serve as a model: its own leakage ratio did not cross the limit at any drive.

| true amplifier | Gaussian, 24 dB: fit / table | CE, 24 dB: fit / table | Gaussian, 30 dB: fit / table | CE, 30 dB: fit / table |
|---|---|---|---|---|
| Rapp s = 2 | +0.03 / +0.03 | +0.02 / +0.02 | +0.03 / +0.03 | +0.01 / +0.01 |
| Rapp s = 1.2, phase 10° | -0.01 / +0.09 | -0.01 / +0.08 | -0.01 / +0.08 | -0.02 / +0.07 |
| Rapp s = 3, phase -5° | +0.03 / +0.01 | +0.03 / +0.01 | +0.02 / +0.01 | +0.01 / -0.01 |
| soft limiter (not a Rapp law) | +0.07 / +0.02 | +0.06 / +0.00 | +0.03 / -0.00 | +0.06 / +0.01 |
| Rapp s = 2, echo 0.1 one sample after the amplifier | -0.03 / -0.03 | -0.01 / -0.02 | -0.03 / -0.03 | -0.02 / -0.03 |
| Rapp s = 2, echo 0.1 one sample before the amplifier | -0.01 / -0.01 | -0.01 / -0.00 | -0.02 / -0.01 | +0.01 / +0.02 |
| Rapp s = 2, echo 0.2 one symbol after the amplifier | +0.09 / +0.15 | -0.02 / +0.05 | +0.08 / +0.15 | +0.00 / +0.09 |
| Rapp s = 2, echo 0.2 one symbol before the amplifier | -0.58 / -0.60 | -0.26 / -0.28 | -0.62 / -0.64 | -0.34 / -0.34 |
| Rapp s = 2, direct leak 30 dB below the path | -0.06 / -0.01 | -0.03 / +0.00 | -0.09 / -0.01 | -0.08 / +0.01 |
| Rapp s = 2, direct leak 40 dB below the path | -0.00 / +0.01 | +0.01 / +0.02 | -0.01 / +0.01 | -0.01 / +0.01 |

## E. An array from one chain: elements played one after another

Scenario of the study's main case (64 elements, 4 users), SINDR target 3 dB, 1024 symbols; 64 captures per signal family.
`direct` applies the amplifier of the chain to all elements in software; `emulated` plays each
element through the simulated chain, removes path, delay and drift with the pilot, and combines.
The three families stand for the designs; they are not the tuned designs of the study, and
these numbers are not results of the study.

| chain | family | min SINDR direct / emulated [dB] | illumination direct / emulated [dB] | leakage ratio direct / emulated [dB] | waveform error [dB] |
|---|---|---|---|---|---|
| ideal chain | linear | 2.73 / 2.73 | -5.60 / -5.60 | 24.0 / 24.0 | -87.2 |
| ideal chain | clipped | 3.18 / 3.18 | -3.73 / -3.73 | 24.0 / 24.0 | -87.7 |
| ideal chain | ce | 2.51 / 2.51 | -3.34 / -3.34 | 24.0 / 24.0 | -87.4 |
| typical radio | linear | 2.73 / 2.70 | -5.60 / -5.64 | 24.0 / 24.0 | -36.9 |
| typical radio | clipped | 3.18 / 3.15 | -3.73 / -3.76 | 24.0 / 24.0 | -37.5 |
| typical radio | ce | 2.51 / 2.47 | -3.34 / -3.39 | 24.0 / 24.0 | -37.9 |
| typical radio, phase noise 2° rms | linear | 2.73 / 2.70 | -5.60 / -5.63 | 24.0 / 24.0 | -30.6 |
| typical radio, phase noise 2° rms | clipped | 3.18 / 3.15 | -3.73 / -3.76 | 24.0 / 24.0 | -30.6 |
| typical radio, phase noise 2° rms | ce | 2.51 / 2.48 | -3.34 / -3.38 | 24.0 / 24.0 | -30.8 |
| typical radio, receiver noise 30 dB below saturation | linear | 2.73 / 2.71 | -5.60 / -5.62 | 24.0 / 23.8 | -28.8 |
| typical radio, receiver noise 30 dB below saturation | clipped | 3.18 / 3.16 | -3.73 / -3.76 | 24.0 / 23.9 | -30.8 |
| typical radio, receiver noise 30 dB below saturation | ce | 2.51 / 2.48 | -3.34 / -3.38 | 24.0 / 23.9 | -30.6 |
| typical radio, other amplifier (Rapp s = 1.2, phase 10°) | linear | 1.93 / 1.90 | -6.42 / -6.45 | 23.8 / 23.7 | -36.6 |
| typical radio, other amplifier (Rapp s = 1.2, phase 10°) | clipped | 2.56 / 2.54 | -4.57 / -4.60 | 24.3 / 24.3 | -37.3 |
| typical radio, other amplifier (Rapp s = 1.2, phase 10°) | ce | 1.63 / 1.60 | -4.25 / -4.28 | 24.0 / 24.0 | -37.8 |

## Checks of this run

Fixed before the run: fitted smoothness within 5% and saturation amplitude within 2% for a memoryless Rapp amplifier; predicted against measured permitted power within 0.2 dB for the same (fit) and for every memoryless amplifier (table); emulated against direct within 0.2 dB (SINDR) and 0.1 dB (illumination) for the ideal chain, the typical radio and the other amplifier.

Result: all checks passed.
