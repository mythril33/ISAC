# C3 bench measurement: dry run on simulated captures

Produced by `scripts/c3_bench_dryrun.py`.
No hardware was used: every number below comes from a simulated chain. The radio
imperfections called "typical" are assumptions, not measured values of any device:
receiver noise 50 dB below the saturation output, transmitter noise floor 55 dB below the saturation drive, radio alone leaking at 45 dB, 12-bit converters, phase noise 0.5° rms, image -45 dB, offset -45 dB, gain drift 0.2 dB rms and arbitrary phase between captures.
Output powers are in dB relative to the saturation output power of the amplifier.

## A. Values to expect: permitted output power at a leakage limit

Noise-free memoryless amplifier, 16384 symbols, root-raised-cosine pulse
(roll-off 0.25), leakage ratio as in the study's main case: worse adjacent channel, occupied
band 95.4 % of the channel bandwidth. The study's other rules (emission mask,
error-vector magnitude) are not applied to the probes. `SDR` is the
in-band signal-to-distortion ratio after the matched filter at the permitted power.
Peak-to-average power ratio of the probes: gaussian 10.8 dB, ce 4.9 dB, clip-6 2.1 dB, clip-3 2.4 dB, clip+0 3.0 dB, clip+3 4.3 dB.

| amplifier | limit [dB] | Gaussian [dB] | const. envelope [dB] | CE − Gaussian [dB] | drive Gaussian [dB] | drive CE [dB] | SDR Gaussian / CE [dB] |
|---|---|---|---|---|---|---|---|
| Rapp s = 1 | 24 | -4.44 | -2.48 | +1.96 | -0.98 | +1.87 | 15.8 / 23.9 |
| Rapp s = 1 | 30 | -7.83 | -5.21 | +2.62 | -6.35 | -3.32 | 21.6 / 29.2 |
| Rapp s = 1 | 36 | -11.15 | -8.13 | +3.02 | -10.47 | -7.24 | 27.5 / 34.8 |
| Rapp s = 2 | 24 | -3.14 | -1.29 | +1.85 | -0.90 | +1.49 | 15.6 / 23.3 |
| Rapp s = 2 | 30 | -5.46 | -2.78 | +2.68 | -4.60 | -1.63 | 21.5 / 28.2 |
| Rapp s = 2 | 36 | -7.60 | -4.36 | +3.24 | -7.24 | -3.84 | 27.7 / 33.7 |
| Rapp s = 3 | 24 | -2.86 | -0.98 | +1.88 | -1.02 | +1.27 | 15.6 / 22.9 |
| Rapp s = 3 | 30 | -4.91 | -2.10 | +2.81 | -4.27 | -1.22 | 21.7 / 27.7 |
| Rapp s = 3 | 36 | -6.74 | -3.28 | +3.46 | -6.50 | -2.90 | 28.0 / 33.1 |
| Rapp s = 5 | 24 | -2.73 | -0.79 | +1.93 | -1.19 | +1.04 | 15.7 / 22.6 |
| Rapp s = 5 | 30 | -4.64 | -1.66 | +2.98 | -4.16 | -1.01 | 21.9 / 27.1 |
| Rapp s = 5 | 36 | -6.29 | -2.58 | +3.72 | -6.13 | -2.32 | 28.5 / 32.6 |
| soft limiter | 24 | -2.71 | -0.69 | +2.01 | -1.44 | +0.73 | 15.9 / 22.1 |
| soft limiter | 30 | -4.59 | -1.39 | +3.20 | -4.26 | -1.00 | 22.5 / 26.5 |
| soft limiter | 36 | -6.16 | -2.17 | +3.99 | -6.07 | -2.06 | 29.5 / 32.8 |
| Rapp s = 2, phase 10° | 24 | -3.19 | -1.32 | +1.88 | -1.00 | +1.42 | 15.6 / 23.3 |
| Rapp s = 2, phase 10° | 30 | -5.59 | -2.86 | +2.73 | -4.78 | -1.76 | 21.6 / 28.3 |
| Rapp s = 2, phase 10° | 36 | -7.88 | -4.59 | +3.29 | -7.57 | -4.13 | 27.7 / 34.0 |
| Rapp s = 2, phase 20° | 24 | -3.34 | -1.39 | +1.96 | -1.29 | +1.22 | 15.7 / 23.3 |
| Rapp s = 2, phase 20° | 30 | -5.99 | -3.12 | +2.87 | -5.30 | -2.16 | 21.7 / 28.5 |
| Rapp s = 2, phase 20° | 36 | -8.79 | -5.38 | +3.40 | -8.57 | -5.07 | 27.7 / 34.5 |
| Rapp s = 2, phase 40° | 24 | -4.03 | -1.72 | +2.31 | -2.48 | +0.38 | 15.9 / 23.4 |
| Rapp s = 2, phase 40° | 30 | -7.67 | -4.44 | +3.23 | -7.32 | -3.94 | 21.7 / 29.0 |
| Rapp s = 2, phase 40° | 36 | -11.65 | -8.27 | +3.38 | -11.59 | -8.19 | 27.6 / 34.8 |
| Rapp s = 2, phase 60° | 24 | -5.32 | -2.49 | +2.83 | -4.40 | -1.15 | 15.9 / 23.4 |
| Rapp s = 2, phase 60° | 30 | -9.84 | -6.52 | +3.31 | -9.70 | -6.34 | 21.6 / 29.0 |
| Rapp s = 2, phase 60° | 36 | -13.85 | -10.44 | +3.41 | -13.82 | -10.41 | 27.5 / 34.7 |

Reading. For the amplifier model of the study (Rapp s = 2) and the limit of 24 dB the shaped
constant-envelope probe may radiate 1.85 dB more than the Gaussian probe. Over the amplifier shapes of the table with a phase shift of at most 20° the ratio lies between 1.85 and 2.01 dB at 24 dB; 2.62 and 3.20 dB at 30 dB; 3.02 and 3.99 dB at 36 dB. It is larger for the rows with 40° and 60°.

Clipped and filtered Gaussian probe (clip level in dB relative to its root-mean-square
amplitude): permitted output power / in-band SDR, both in dB. The SDR includes the clipping
noise, which is why a hard clip buys output power at the price of in-band quality.

| amplifier | limit [dB] | clip -6 dB | clip -3 dB | clip +0 dB | clip +3 dB | const. envelope |
|---|---|---|---|---|---|---|
| Rapp s = 1 | 24 | -2.06 / 7.6 | -2.40 / 8.5 | -2.94 / 10.0 | -3.65 / 12.5 | -2.48 / 23.9 |
| Rapp s = 2 | 24 | -1.05 / 7.6 | -1.30 / 8.4 | -1.73 / 10.0 | -2.37 / 12.5 | -1.29 / 23.3 |
| Rapp s = 2 | 30 | -2.33 / 8.0 | -2.63 / 9.0 | -3.19 / 11.0 | -4.06 / 14.4 | -2.78 / 28.2 |
| Rapp s = 2 | 36 | -3.74 / 8.2 | -4.06 / 9.3 | -4.67 / 11.4 | -5.66 / 15.3 | -4.36 / 33.7 |
| Rapp s = 3 | 24 | -0.80 / 7.6 | -1.03 / 8.4 | -1.45 / 10.0 | -2.08 / 12.5 | -0.98 / 22.9 |
| Rapp s = 5 | 24 | -0.67 / 7.6 | -0.89 / 8.5 | -1.30 / 10.0 | -1.94 / 12.5 | -0.79 / 22.6 |
| soft limiter | 24 | -0.62 / 7.6 | -0.84 / 8.5 | -1.26 / 10.1 | -1.91 / 12.6 | -0.69 / 22.1 |
| Rapp s = 2, phase 10° | 24 | -1.06 / 7.6 | -1.32 / 8.5 | -1.76 / 10.0 | -2.41 / 12.5 | -1.32 / 23.3 |
| Rapp s = 2, phase 20° | 24 | -1.11 / 7.6 | -1.38 / 8.5 | -1.84 / 10.1 | -2.52 / 12.5 | -1.39 / 23.3 |
| Rapp s = 2, phase 40° | 24 | -1.36 / 7.7 | -1.67 / 8.6 | -2.22 / 10.3 | -3.02 / 12.8 | -1.72 / 23.4 |
| Rapp s = 2, phase 60° | 24 | -1.90 / 7.8 | -2.32 / 8.8 | -3.03 / 10.6 | -4.03 / 13.3 | -2.49 / 23.4 |

## B. Precision from the record length

Rapp s = 2, limit 24 dB. Each row: 16 independent probes of that length;
bias against the mean of 8 records of 65536 symbols (Gaussian -3.111 dB, constant envelope -1.297 dB; standard errors 0.009 and 0.002 dB).

| symbols | Gaussian bias / std [dB] | CE bias / std [dB] | ratio mean / std [dB] |
|---|---|---|---|
| 1024 | -0.050 / 0.141 | -0.027 / 0.057 | 1.837 / 0.159 |
| 4096 | -0.025 / 0.051 | +0.008 / 0.029 | 1.846 / 0.056 |
| 16384 | -0.022 / 0.028 | +0.005 / 0.013 | 1.842 / 0.025 |

Error of a stepped drive sweep with linear interpolation against bisection on the same probe:

| probe | step [dB] | error of the permitted output power [dB] |
|---|---|---|
| gaussian | 2.00 | -0.000 |
| gaussian | 1.00 | -0.000 |
| gaussian | 0.50 | -0.000 |
| gaussian | 0.25 | -0.000 |
| ce | 2.00 | -0.006 |
| ce | 1.00 | -0.002 |
| ce | 0.50 | -0.000 |
| ce | 0.25 | -0.000 |

## C. What the radio must deliver

Rapp s = 2, 4096 symbols, 4 periods per capture, sweep step 0.5 dB, saturation
drive at -16 dB full scale, every level sent as a frame with a pilot at -36 dB full scale.
Each row changes one property of the chain; the entries are the errors of the measured
permitted output power against the ideal chain (same probes), and of their ratio. One sweep
per signal covers both limits: from 2 dB below the level expected at 30 dB to 2 dB above the
one expected at 24 dB. The error of a direct leak depends on its phase and changes sign: the
rows give the largest error over the phases 0°, 90° and 180°, for a leak with the delay of the
path (another delay was not simulated).
"Radio alone leaks at X dB" is the leakage ratio of a Gaussian probe that the radio shows
without amplifier at the mean level of the saturation drive (a compression that is cubic to
first order and saturates).

Limit 24 dB (ideal chain: Gaussian -3.20 dB, constant envelope -1.32 dB):

| chain | Gaussian [dB] | CE [dB] | ratio [dB] |
|---|---|---|---|
| receiver noise 20 dB below saturation output | -0.38 | -0.09 | +0.29 |
| receiver noise 20 dB below saturation output, floor subtracted | -0.09 | +0.04 | +0.13 |
| receiver noise 30 dB below saturation output | -0.06 | -0.03 | +0.03 |
| receiver noise 30 dB below saturation output, floor subtracted | +0.01 | +0.01 | -0.01 |
| receiver noise 40 dB below saturation output | -0.01 | -0.01 | -0.00 |
| receiver noise 40 dB below saturation output, floor subtracted | +0.00 | -0.01 | -0.01 |
| receiver noise 50 dB below saturation output | +0.00 | +0.00 | +0.00 |
| receiver noise 50 dB below saturation output, floor subtracted | -0.00 | +0.00 | +0.00 |
| radio alone leaks at 28 dB | -0.69 | -0.69 | +0.00 |
| radio alone leaks at 30 dB | -0.45 | -0.45 | -0.00 |
| radio alone leaks at 34 dB | -0.21 | -0.22 | -0.00 |
| radio alone leaks at 40 dB | -0.08 | -0.09 | -0.00 |
| radio alone leaks at 50 dB | -0.02 | -0.02 | -0.00 |
| direct leak transmitter to receiver, 30 dB below the path, worst phase | +0.21 | +0.19 | +0.03 |
| direct leak transmitter to receiver, 36 dB below the path, worst phase | +0.11 | +0.09 | +0.01 |
| direct leak transmitter to receiver, 40 dB below the path, worst phase | +0.07 | +0.06 | +0.01 |
| direct leak transmitter to receiver, 50 dB below the path, worst phase | +0.02 | +0.02 | +0.00 |
| transmitter noise floor 40 dB below the saturation drive | -0.01 | -0.00 | +0.01 |
| transmitter noise floor 50 dB below the saturation drive | -0.00 | -0.00 | +0.00 |
| transmitter noise floor 60 dB below the saturation drive | -0.00 | -0.00 | +0.00 |
| 12-bit transmit converter | -0.00 | -0.00 | +0.00 |
| 10-bit transmit converter | +0.01 | +0.01 | +0.00 |
| 8-bit transmit converter | -0.02 | +0.01 | +0.03 |
| 12-bit receive converter, saturation output at -6 dB full scale | -0.00 | -0.00 | -0.00 |
| 12-bit receive converter, saturation output at -20 dB full scale | -0.00 | -0.00 | -0.00 |
| 12-bit receive converter, saturation output at -40 dB full scale | -0.03 | +0.01 | +0.04 |
| phase noise 0.3° rms | -0.00 | +0.00 | +0.00 |
| phase noise 1.0° rms | +0.00 | +0.00 | +0.00 |
| phase noise 3.0° rms | +0.01 | +0.00 | -0.01 |
| image 40 dB below the signal | -0.00 | -0.00 | +0.00 |
| image 30 dB below the signal | +0.00 | +0.00 | +0.00 |
| offset 40 dB below saturation output | +0.03 | +0.02 | -0.00 |
| gain drift 0.5 dB rms between captures | +0.00 | -0.00 | -0.00 |
| typical radio (all assumed imperfections together) | -0.05 | -0.03 | +0.02 |

Gaussian error for a leak at the phases 0° / 90° / 180°: 30 dB +0.21 / +0.01 / -0.21; 36 dB +0.11 / +0.00 / -0.11; 40 dB +0.07 / +0.00 / -0.07; 50 dB +0.02 / +0.00 / -0.02 dB.

Limit 30 dB (ideal chain: Gaussian -5.50 dB, constant envelope -2.82 dB):

| chain | Gaussian [dB] | CE [dB] | ratio [dB] |
|---|---|---|---|
| receiver noise 20 dB below saturation output | – | – | – |
| receiver noise 20 dB below saturation output, floor subtracted | -0.18 | -0.00 | +0.18 |
| receiver noise 30 dB below saturation output | -0.25 | -0.09 | +0.16 |
| receiver noise 30 dB below saturation output, floor subtracted | +0.03 | +0.02 | -0.01 |
| receiver noise 40 dB below saturation output | -0.04 | -0.01 | +0.02 |
| receiver noise 40 dB below saturation output, floor subtracted | -0.00 | -0.00 | +0.00 |
| receiver noise 50 dB below saturation output | -0.00 | +0.00 | +0.01 |
| receiver noise 50 dB below saturation output, floor subtracted | +0.00 | +0.00 | -0.00 |
| radio alone leaks at 28 dB | -1.03 | -1.09 | -0.06 |
| radio alone leaks at 30 dB | -0.69 | -0.74 | -0.05 |
| radio alone leaks at 34 dB | -0.34 | -0.37 | -0.03 |
| radio alone leaks at 40 dB | -0.14 | -0.15 | -0.01 |
| radio alone leaks at 50 dB | -0.04 | -0.04 | -0.00 |
| direct leak transmitter to receiver, 30 dB below the path, worst phase | -0.14 | -0.12 | -0.02 |
| direct leak transmitter to receiver, 36 dB below the path, worst phase | +0.07 | -0.06 | -0.01 |
| direct leak transmitter to receiver, 40 dB below the path, worst phase | +0.04 | -0.04 | -0.01 |
| direct leak transmitter to receiver, 50 dB below the path, worst phase | +0.01 | -0.01 | -0.00 |
| transmitter noise floor 40 dB below the saturation drive | -0.01 | -0.01 | +0.00 |
| transmitter noise floor 50 dB below the saturation drive | -0.01 | -0.00 | +0.00 |
| transmitter noise floor 60 dB below the saturation drive | -0.00 | -0.00 | +0.00 |
| 12-bit transmit converter | -0.00 | -0.00 | -0.00 |
| 10-bit transmit converter | -0.01 | -0.00 | +0.01 |
| 8-bit transmit converter | -0.36 | -0.07 | +0.28 |
| 12-bit receive converter, saturation output at -6 dB full scale | -0.00 | -0.00 | -0.00 |
| 12-bit receive converter, saturation output at -20 dB full scale | -0.00 | -0.00 | +0.00 |
| 12-bit receive converter, saturation output at -40 dB full scale | -0.41 | -0.12 | +0.29 |
| phase noise 0.3° rms | -0.00 | -0.00 | -0.00 |
| phase noise 1.0° rms | -0.00 | +0.00 | +0.00 |
| phase noise 3.0° rms | +0.00 | -0.00 | -0.00 |
| image 40 dB below the signal | -0.00 | +0.00 | +0.00 |
| image 30 dB below the signal | -0.00 | +0.00 | +0.00 |
| offset 40 dB below saturation output | +0.03 | +0.03 | -0.00 |
| gain drift 0.5 dB rms between captures | -0.00 | +0.00 | +0.00 |
| typical radio (all assumed imperfections together) | -0.08 | -0.08 | -0.00 |

Gaussian error for a leak at the phases 0° / 90° / 180°: 30 dB +0.14 / +0.00 / -0.14; 36 dB +0.07 / +0.00 / -0.07; 40 dB +0.04 / +0.00 / -0.04; 50 dB +0.01 / +0.00 / -0.01 dB.

A dash means that the sweep did not bracket the limit exactly once: no level met it, every
level met it, or noise at the low levels produced more than one crossing.

## D. Recovering the amplifier characteristic and predicting the sweeps

Typical radio. Characterisation probe: Gaussian, 8192 symbols, mean drive 1 dB above
saturation, 4 periods, sent as a frame with the pilot of the sweeps, so that curve and
sweep refer to the same small-signal gain. The fitted law is a Rapp amplitude curve with a phase
term; the 1 dB compression point is read from the measured curve without a model. `largest
error` is the largest error of the fitted law in any amplitude bin above the pilot level; the law
is rejected beyond 0.2 dB or 1°.

| true amplifier | fitted s | fitted saturation drive, error [dB] | fitted phase [°] | 1 dB compression, input: read / closed form [dB rel. saturation drive] | largest drive in data [dB] | largest error [dB] / [°] | law accepted |
|---|---|---|---|---|---|---|---|
| Rapp s = 2 | 1.94 | -0.01 | +0.0 | -1.29 / -1.16 | +7.9 | 0.01 / 0.1 | yes |
| Rapp s = 1.2, phase 10° | 1.19 | -0.08 | +9.7 | -3.96 / -4.14 | +8.0 | 0.01 / 0.1 | yes |
| Rapp s = 3, phase -5° | 2.87 | +0.03 | -4.9 | -0.12 / -0.01 | +7.9 | 0.03 / 0.1 | yes |
| soft limiter (limit of the Rapp law) | 41.55 | +0.07 | +0.0 | +1.00 / – | +7.9 | 0.07 / 0.1 | yes |
| Rapp s = 3 with 2 dB gain expansion | 2.89 | +0.03 | -0.0 | +0.71 / – | +7.9 | 0.90 / 0.0 | no |
| Rapp s = 2, phase 10° turning at small drive | 1.94 | -0.00 | +2.1 | -1.29 / – | +7.9 | 0.01 / 5.7 | no |
| Rapp s = 2, echo 0.1 one sample after the amplifier | 1.93 | +0.03 | +0.0 | -1.31 / – | +7.9 | 0.02 / 0.1 | yes |
| Rapp s = 2, echo 0.1 one sample before the amplifier | 1.95 | -0.81 | -0.0 | -2.08 / – | +8.8 | 0.02 / 0.1 | yes |
| Rapp s = 2, echo 0.2 one symbol after the amplifier | 1.92 | +0.18 | +0.7 | -0.89 / – | +7.8 | 0.14 / 3.7 | no |
| Rapp s = 2, echo 0.2 one symbol before the amplifier | 1.89 | +0.04 | +0.7 | -1.16 / – | +7.9 | 0.26 / 4.7 | no |
| Rapp s = 2, direct leak 30 dB below the path, phase 0° | 1.74 | +0.25 | -0.1 | -1.21 / – | +7.7 | 0.08 / 0.1 | yes |
| Rapp s = 2, direct leak 30 dB below the path, phase 180° | 2.20 | -0.24 | +0.1 | -1.37 / – | +8.2 | 0.10 / 0.1 | yes |
| Rapp s = 2, direct leak 40 dB below the path, phase 0° | 1.87 | +0.08 | +0.0 | -1.28 / – | +7.9 | 0.04 / 0.1 | yes |

Permitted output power predicted from the amplifier characteristic minus the one measured by
a pilot-referenced drive sweep on the same chain (floor subtracted), in dB. `fit` uses the
fitted Rapp law with phase term, `table` the measured gain curve itself (no law assumed;
beyond the largest measured amplitude the output is held, which concerns at most 0.10 % of the samples).
`truth` is the measured value minus the one computed for the bare amplifier with a separate
leakage function; prediction and sweep share the leakage definition, so their difference is a
self-consistency check only.
With an echo of one symbol before the amplifier the gain is no longer a function of the
instantaneous amplitude, and the predictions depart from the measurement by several tenths
of a dB: that departure is what the measurement looks for when it asks whether a memoryless
model is adequate. A dash in a `fit` or `table` entry means that the model or the sweep did not
cross the limit exactly once; in a `truth` entry, that the chain is not a bare amplifier.

| true amplifier | Gaussian, 24 dB: fit / table / truth | CE, 24 dB: fit / table / truth | Gaussian, 30 dB: fit / table / truth | CE, 30 dB: fit / table / truth |
|---|---|---|---|---|
| Rapp s = 2 | +0.00 / +0.00 / -0.04 | +0.01 / +0.01 / -0.05 | +0.03 / +0.03 / -0.09 | +0.01 / +0.01 / -0.08 |
| Rapp s = 1.2, phase 10° | +0.01 / +0.01 / -0.09 | -0.01 / -0.01 / -0.07 | -0.01 / -0.01 / -0.09 | +0.00 / +0.01 / -0.10 |
| Rapp s = 3, phase -5° | -0.01 / -0.01 / -0.01 | -0.02 / -0.02 / -0.01 | -0.03 / -0.03 / -0.02 | -0.02 / -0.02 / -0.05 |
| soft limiter (limit of the Rapp law) | -0.01 / -0.01 / +0.01 | -0.01 / -0.01 / +0.01 | -0.01 / +0.01 / +0.01 | -0.02 / -0.02 / +0.01 |
| Rapp s = 3 with 2 dB gain expansion | +0.01 / +0.01 / -0.03 | +0.00 / +0.00 / -0.03 | -0.00 / -0.01 / -0.02 | +0.00 / +0.00 / -0.06 |
| Rapp s = 2, phase 10° turning at small drive | +0.01 / +0.00 / -0.06 | +0.00 / +0.00 / -0.06 | +0.07 / +0.01 / -0.09 | +0.01 / -0.00 / -0.09 |
| Rapp s = 2, echo 0.1 one sample after the amplifier | -0.04 / -0.04 / – | -0.02 / -0.02 / – | -0.04 / -0.04 / – | -0.04 / -0.03 / – |
| Rapp s = 2, echo 0.1 one sample before the amplifier | -0.03 / -0.03 / – | -0.03 / -0.03 / – | -0.04 / -0.03 / – | -0.04 / -0.04 / – |
| Rapp s = 2, echo 0.2 one symbol after the amplifier | +0.18 / +0.17 / – | +0.01 / +0.01 / – | +0.19 / +0.19 / – | +0.06 / +0.06 / – |
| Rapp s = 2, echo 0.2 one symbol before the amplifier | -0.67 / -0.67 / – | -0.37 / -0.37 / – | -0.76 / -0.77 / – | -0.49 / -0.49 / – |
| Rapp s = 2, direct leak 30 dB below the path, phase 0° | -0.01 / -0.02 / – | +0.00 / -0.02 / – | -0.05 / -0.02 / – | -0.06 / -0.02 / – |
| Rapp s = 2, direct leak 30 dB below the path, phase 180° | -0.01 / +0.00 / – | -0.00 / +0.03 / – | +0.04 / +0.02 / – | +0.07 / +0.02 / – |
| Rapp s = 2, direct leak 40 dB below the path, phase 0° | -0.02 / -0.02 / – | -0.02 / -0.02 / – | -0.01 / +0.00 / – | -0.03 / -0.01 / – |

In-band SDR predicted from the measured curve minus the one measured at the permitted power, in
dB (descriptive; ripple and echoes count as distortion in the measured value, see Section F):

| true amplifier | Gaussian, 24 dB | CE, 24 dB | Gaussian, 30 dB | CE, 30 dB |
|---|---|---|---|---|
| Rapp s = 2 | +0.03 | +0.09 | +0.08 | +0.33 |
| Rapp s = 1.2, phase 10° | +0.03 | +0.10 | +0.13 | +0.50 |
| Rapp s = 3, phase -5° | +0.01 | +0.06 | +0.06 | +0.28 |
| soft limiter (limit of the Rapp law) | +0.02 | +0.05 | +0.08 | +0.17 |
| Rapp s = 3 with 2 dB gain expansion | +0.01 | +0.08 | +0.03 | +0.21 |
| Rapp s = 2, phase 10° turning at small drive | +0.02 | +0.10 | +0.08 | +0.36 |
| Rapp s = 2, echo 0.1 one sample after the amplifier | +0.19 | +0.33 | +0.24 | +0.60 |
| Rapp s = 2, echo 0.1 one sample before the amplifier | +0.06 | +0.15 | +0.11 | +0.45 |
| Rapp s = 2, echo 0.2 one symbol after the amplifier | +2.63 | +8.74 | +6.58 | +12.87 |
| Rapp s = 2, echo 0.2 one symbol before the amplifier | +3.90 | +7.46 | +7.21 | +12.06 |
| Rapp s = 2, direct leak 30 dB below the path, phase 0° | +0.00 | +0.09 | +0.08 | +0.27 |
| Rapp s = 2, direct leak 30 dB below the path, phase 180° | +0.01 | +0.10 | +0.13 | +0.35 |
| Rapp s = 2, direct leak 40 dB below the path, phase 0° | +0.01 | +0.08 | +0.08 | +0.28 |

## E. An array from one chain: elements played one after another

Scenario of the study's main case (64 elements, 4 users), SINDR target 3 dB, 1024 symbols; 64 captures per signal family.
`direct` applies the amplifier of the chain to all elements in software; `emulated` plays each
element through the simulated chain, removes path, delay and drift with the pilot, and combines.
The emulation uses the saturation amplitude fitted on the same chain. `direct` comes from the
study's own evaluation; for the amplifier with a phase shift, which that evaluation does not
know, it comes from the evaluation code of the bench (self-consistency only).
The three families stand for the designs; they are not the tuned designs of the study, and
these numbers are not results of the study.

| chain | family | min SINDR direct / emulated [dB] | illumination direct / emulated [dB] | leakage ratio direct / emulated [dB] | waveform error [dB] | fitted saturation, error [dB] |
|---|---|---|---|---|---|---|
| ideal chain | linear | 2.31 / 2.31 | -4.41 / -4.41 | 23.9 / 23.9 | -92.6 | +0.00 |
| ideal chain | clipped | 2.28 / 2.28 | -2.70 / -2.70 | 24.0 / 24.0 | -91.9 | +0.00 |
| ideal chain | ce | 2.49 / 2.49 | -2.67 / -2.67 | 23.9 / 23.9 | -93.8 | +0.00 |
| typical radio | linear | 2.31 / 2.27 | -4.41 / -4.46 | 23.9 / 23.9 | -36.8 | -0.00 |
| typical radio | clipped | 2.28 / 2.25 | -2.70 / -2.75 | 24.0 / 24.0 | -37.4 | -0.00 |
| typical radio | ce | 2.49 / 2.44 | -2.67 / -2.72 | 23.9 / 23.9 | -37.8 | -0.00 |
| typical radio, phase noise 2° rms | linear | 2.31 / 2.28 | -4.41 / -4.45 | 23.9 / 23.9 | -30.6 | -0.00 |
| typical radio, phase noise 2° rms | clipped | 2.28 / 2.25 | -2.70 / -2.74 | 24.0 / 24.0 | -30.6 | -0.00 |
| typical radio, phase noise 2° rms | ce | 2.49 / 2.45 | -2.67 / -2.71 | 23.9 / 23.9 | -30.8 | -0.00 |
| typical radio, receiver noise 30 dB below saturation | linear | 2.31 / 2.29 | -4.41 / -4.44 | 23.9 / 23.7 | -29.1 | -0.01 |
| typical radio, receiver noise 30 dB below saturation | clipped | 2.28 / 2.27 | -2.70 / -2.73 | 24.0 / 23.9 | -30.8 | -0.01 |
| typical radio, receiver noise 30 dB below saturation | ce | 2.49 / 2.46 | -2.67 / -2.70 | 23.9 / 23.8 | -30.7 | -0.01 |
| typical radio, other amplifier (Rapp s = 1.2, phase 10°) | linear | 1.54 / 1.54 | -5.24 / -5.24 | 23.8 / 23.8 | -36.8 | -0.07 |
| typical radio, other amplifier (Rapp s = 1.2, phase 10°) | clipped | 1.74 / 1.74 | -3.52 / -3.52 | 24.5 / 24.5 | -37.6 | -0.07 |
| typical radio, other amplifier (Rapp s = 1.2, phase 10°) | ce | 1.64 / 1.64 | -3.54 / -3.55 | 24.1 / 24.1 | -37.9 | -0.07 |

## F. Acceptance statistics of the plan on simulated records

The planned evaluation from capture to verdict: 8 records of 4096 symbols per
signal, 5 periods, typical radio, one sweep per record covering both limits, prediction
from the measured curve (`table`). Thresholds: `EXPERIMENT_PLAN.md`, Section 2, version 0.3.

| true amplifier | E1: ratio ± SE, minus predicted [dB] (24 dB) | E1a / E1b | ratio ± SE [dB] (30 dB, descriptive) | E2a: clip − CE ± SE, minus predicted [dB] | E2a agrees / at least CE | E2b: SDR, CE − clip [dB], chain check | E3: largest difference of the record means [dB], where | E3 adequate |
|---|---|---|---|---|---|---|---|---|
| Rapp s = 2 | 1.80 ± 0.02, +0.01 | supported / yes | 2.62 ± 0.03 | +0.27 ± 0.01, +0.00 | yes / yes | 15.7, passed | 0.02, clip-6@24 | yes |
| Rapp s = 2, echo 0.2 one symbol before the amplifier | 1.49 ± 0.02, -0.32 | repeat / no | 2.33 ± 0.04 | +0.20 ± 0.02, -0.08 | yes / yes | 9.2, failed | 0.81, gaussian@30 | no |

In-band SDR at the permitted power, measured / predicted, in dB. E2b (the clipped probe at least
10 dB below the constant envelope) is set by the clipping in software if the amplifier has no
memory: it checks the chain, not the amplifier. An echo lowers the SDR of the constant envelope
and with it this difference, so its result in the row with the echo is not judged. No threshold is set for the in-band part of E3.

| true amplifier | gaussian@24 | gaussian@30 | ce@24 | ce@30 | clip-6@24 | clip-6@30 |
|---|---|---|---|---|---|---|
| Rapp s = 2 | 15.7 / 15.7 | 21.7 / 21.8 | 23.4 / 23.4 | 28.1 / 28.4 | 7.7 / 7.7 | 8.1 / 8.1 |
| Rapp s = 2, echo 0.2 one symbol before the amplifier | 11.7 / 15.8 | 14.4 / 21.8 | 15.9 / 23.5 | 16.2 / 28.6 | 6.8 / 7.7 | 7.1 / 8.1 |

Probability of each verdict of E1a for a given true ratio: 8 pairs with a standard deviation of
0.056 dB per pair, the standard error estimated from the 8 pairs, one repetition with
both runs pooled if the interval straddles a threshold (Monte Carlo, record noise only).

| true ratio [dB] | supported | partial | refuted | undecided | repeated |
|---|---|---|---|---|---|
| 1.25 | 0.000 | 1.000 | 0.000 | 0.000 | 0.000 |
| 1.50 | 0.061 | 0.060 | 0.000 | 0.879 | 0.916 |
| 1.60 | 1.000 | 0.000 | 0.000 | 0.000 | 0.003 |
| 1.80 | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 2.00 | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 |

## G. Captures that must be refused

The analysis corrects neither a sample-clock offset nor a carrier offset beyond half a cycle per
period, and sees neither in a single period. It must refuse such captures, lost samples and
receiver overload, in the sweeps and in the characterisation (an overloaded receiver looks like
a compressing amplifier, which the fitted law does not reveal).

| capture | result |
|---|---|
| undamaged capture | accepted |
| one lost sample | successive periods differ (correlation 0.9825, time shift -1.01 samples): samples were lost, or the sample clocks of the two radios differ |
| 40 lost samples | successive periods differ (correlation 0.3629, time shift -0.17 samples): samples were lost, or the sample clocks of the two radios differ |
| sample clocks 0.9 samples per period apart | the time base drifts by -3.74 samples over the capture (about 26.5 ppm): transmitter and receiver do not share a sample clock, which is not corrected |
| carrier offset 0.6 cycles per period | the aligned capture does not resemble its reference (correlation 0.06): carrier offset beyond half a cycle per period, which the estimate cannot resolve, a wrong reference, or no signal |
| carrier offset 1.6 cycles per period | the aligned capture does not resemble its reference (correlation 0.05): carrier offset beyond half a cycle per period, which the estimate cannot resolve, a wrong reference, or no signal |
| one period only | the capture holds fewer than two periods of the frame: frequency offset and lost samples cannot be checked |
| saturation output 1.1 times receiver full scale | receiver overload: 5.39% of the samples are at full scale |
| undamaged characterisation | accepted |
| characterisation, saturation output 1.1 times receiver full scale | receiver overload: 11.97% of the samples are at full scale |

## Checks of this run

Tolerances: fitted smoothness 5%, saturation amplitude 2%, phase 1°, 1 dB compression point 0.3 dB; sweep against truth 0.2 dB; prediction against sweep 0.2 dB; array 0.2 dB (SINDR) and 0.1 dB (illumination); F: thresholds of the plan.

| kind | passed | meaning |
|---|---|---|
| against known truth | 46 of 46 | the estimate is compared with a value computed by other code or in closed form: fitted law and 1 dB compression point of the Rapp amplifiers, measured permitted power of every memoryless amplifier (D), emulated array with an amplitude-only amplifier (E), E1a (F) |
| self-consistency | 45 of 45 | both sides share code (the leakage definition, the evaluation of the array), so a common error would not show: predictions against sweeps (D), array with a phase shift (E), E1b, E2 and E3 (F), undamaged captures (G) |
| must be refused | 11 of 11 | a wrong law, a memory effect or a damaged capture must be recognised (D, F, G) |

Descriptive, without a pass criterion: Sections A, B and C; in D the rows with an echo or a
leak and every SDR; in E the rows "phase noise 2° rms" and "receiver noise 30 dB below
saturation"; in F the 30 dB ratio, every SDR, E2b with the echo and the table of probabilities.

Result: all 102 checks of the table passed. The descriptive rows were not judged.
