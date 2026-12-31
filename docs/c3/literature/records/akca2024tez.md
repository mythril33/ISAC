# akca2024tez - reading record

Page numbers are the printed page numbers of the thesis (pp. 1-65). Many pages of the open copy carry the word "DRAFT";
it was not compared with a bound or approved copy.

## 1. Citation as verified
- H. Akca, "Power Amplifier Assisted ISAC" (Turkish title: "Güç Yükselteci Destekli ISAC"), M.Sc. thesis, Istanbul Technical University, Graduate School, Department of Electronics and Communication Engineering, Telecommunication Engineering Programme, 2024; defended 28 Nov. 2024. Supervisor: H. A. Çırpan. hdl.handle.net/11527/27367. No DOI.
- Verified: the front matter of the thesis and the title, author and date of the repository record. No Crossref or OpenAlex record was used.

## 2. What was read
- Read level: PARTIAL: the whole text; figures not seen. Source: text extraction of the open copy, <scratch>/reading-records/akca/. Read: abstract, Turkish and English summaries, Chapters 1 to 5, reference list. Chapter 1 (an ISAC review, pp. 1-22) only for orientation.
- Figures were seen only as the automatic descriptions that came with the extraction, not as pictures. Values read from them are marked "from the figure description".
- One reading; there is no second reading (no check file). The quotes were compared with the extracted text by script.

## 3. System model
Two separate simulation studies.
- **Study 1** (Ch. 2, pp. 23-32; results Sec. 4.1, pp. 43-47): monostatic receiver, one transmit chain, CP-OFDM with 16-QAM, point targets. No clutter (p. 30). The receiver correlates the echo with a reference in delay and Doppler, eq. (2.12), then applies a cell-averaging detector, eqs. (2.13)-(2.15) (p. 32). The classical reference is the ideal OFDM signal; the proposed one is the ideal signal passed through the amplifier model: "the proposed baseband reference signal strives to approximate the baseband equivalent representation of the waveform obtained from the transmitter output" (p. 23).
- **Study 2** (Ch. 3, pp. 33-41; results Sec. 4.2, pp. 48-51): transmitter and ISAC receiver at different places, one antenna each, Rayleigh channel, "fully synchronized" (p. 36). The receiver detects the data, passes them through the amplifier model and re-estimates the channel (called IA-CSI), against a decision-directed estimator without the model (DD-CSI).
- Reader's note: study 1 compares R1x with an exact R2 of `../../DETECTION_MODEL.md`; study 2 is the case where the receiver has to detect the data before it can build that reference.

## 4. Constraints and hardware
- Amplifier: memoryless Saleh model, eqs. (2.2)-(2.4) (p. 26), one amplifier, no memory. Its coefficients are taken as known at the receiver: "assuming knowledge of the PA model" (p. 29). How to learn them is only sketched (adaptive filter, Fig. 2.3).
- Coefficients, study 1: alpha_A 2.0922, beta_A 1.2466, alpha_P 5.5290, beta_P 2.7088, a helix travelling-wave tube (p. 43). Study 2: three sets, Table 4.2 (p. 51). Reader's note: these are tube amplifiers, not the solid-state type of this study.
- **No back-off and no output power is stated for study 1.** The curve in Fig. 4.1 is "normalized against variations in input power" (p. 43); the drive of the simulated signal is not given.
- No emission limit, mask or leakage value. The subject is mentioned only in words, never computed: regrowth in the adjacent channel caused by the amplifier ("nonlinear PAs can cause adjacent channel regrowth", p. 25), and the high out-of-band emission of CP-OFDM, which comes from its pulse shape (p. 13) and can raise the sidelobes in the range-Doppler map (p. 15).
- No array, no per-element power, no DC power model.

## 5. Metrics and design method
- Study 1: signal-to-interference-plus-noise ratio in the range-Doppler map; probability of detection and of false alarm by simulation. Study 2: bit error rate, mean square error of the channel estimate, error vector magnitude; cost in additions and multiplications.
- No transmit design: the transmitted signal is not optimised, only the receiver changes.
- **Held equal, study 1:** transmitted signal, amplifier, targets and detector; only the reference differs. **Held equal, study 2:** OFDM symbols and channels (p. 48) and the output power: "The power of the s_T(t) signal is selected to have unit average power to facilitate a fair comparison" (p. 37). **Leakage:** in study 1 it is the same for both references, because the transmitted signal is the same, but it is not computed; in study 2 it is neither computed nor held equal. There is only one signal family.

## 6. Baselines compared and main numerical results
- Set-up of study 1 (Table 4.1, p. 44): 28 GHz, 122.88 MHz, 50 symbols, FFT 2048 with 1536 used subcarriers, 60 kHz spacing.
- Four targets, classical against proposed reference (p. 44, Fig. 4.2 p. 46):

  | Target | Classical [dB] | Proposed [dB] | Gain [dB] |
  |---|---|---|---|
  | 1 | 34.56 | 35.92 | 1.36 |
  | 2 | 27.11 | 28.19 | 1.08 |
  | 3 | 22.72 | 23.37 | 0.65 |
  | 4 | 15.08 | 15.64 | 0.56 |

- Detection (p. 45, Figs. 4.3 and 4.4 p. 47): 11.4 dB becomes 12.5 dB and 13.4 dB becomes 14.5 dB, about 1.1 dB in both cases.
- Study 2 (pp. 49-50, Figs. 4.5 and 4.6): by BIT ERROR RATE the estimator with the amplifier model is better from about 8 dB signal-to-noise ratio for amplifiers 1 and 2 and from about 5 dB for amplifier 3, and worse below (p. 49). For the mean square error of the channel, the thesis's sensing metric, the text gives no such crossover and calls the method superior (p. 49); the figure description (Fig. 4.6, p. 50) has it worse at 0 and 5 dB for amplifier 1 and at 0 dB for amplifier 3. Error vector magnitude 0.75, 0.52, 0.35 without and 0.45, 0.37, 0.05 with the method (Table 4.2, p. 51); the second set is without receiver noise (p. 48). Extra cost 11848 real additions and 6648 real multiplications (p. 50).
- Points to clear up (reader's notes):
  - p. 45 gives false-alarm rates of 1e-8 and 1e-4, the legend of Fig. 4.4 gives 1e-7 and 0.001 (from the figure description).
  - The range resolution on p. 43 uses 1536 x 60 kHz = 92.16 MHz, Table 4.1 says 122.88 MHz.
  - The Doppler resolution on p. 43 is 979.6 Hz; with 50 symbols of 20.83 microseconds it is 960 Hz.
  - Fig. 2.4 (p. 30) uses another coefficient set (alpha_A 1.6397, beta_A 0.0618, alpha_P 0.2038, beta_P 0.1332), close to amplifier 3 of study 2 and not the set of Sec. 4.1 (p. 43).
  - Tables 4.1 and 4.2 are cited in the text under other numbers (pp. 43, 48).
  - In Fig. 4.4 the two references give different detection probabilities at the same value on the axis, so the axis cannot be the ratio after the improved processing for both. It should be asked what it is.
  - The gain falls from 1.36 to 0.56 dB as the target gets weaker; the text gives no reason. A smaller coherent loss and a lower common floor would each help all targets equally, so neither explains the trend alone.

## 7. Claim by claim
- A partial. ISAC with a saturating amplifier model and a sensing receiver, but no emission-derived drive limit, no array, no satellite.
- B none. The word "bound" is used for a reference curve without the amplifier (p. 49), not for a derived limit.
- C none. No precoding.
- D none. No constant-envelope signal is simulated. Constant envelope appears as background: "Due to their constant envelope characteristic, these signals exhibit low PAPR values" (p. 27, about radar waveforms).
- E none. F none. G none.
- H none. No measurement; the work of others with a testbed is cited (p. 28, its ref. [98]).

## 8. Answers to the specific questions
- **Are signals compared at equal leakage?** No. No leakage is computed, there is one waveform (CP-OFDM), and study 2 equalises the average output power. Study 1 changes only the receiver's reference, so its leakage is the same on both sides, without being given.
- **Is there a measurement?** No. Both studies are simulations, with a Saleh tube model that the receiver knows exactly.
- **What do we share?** An amplifier model put into the reference of the sensing receiver (our R2) and its effect on detection. **The study must cite this line of work for it and must not present it as its own.**
- **What does it lack that the study has?** Different signals at equal leakage, constant-envelope and clipped signals, a strong direct path, a wrong amplifier model, a noisy reference, an array, a planned measurement.
- **Relation to the conference paper by Akca et al. (ICCSPA 2024, doi 10.1109/iccspa61559.2024.10794378):** its ref. [113]; p. 35 describes it as a monostatic system whose reference contains the amplifier distortion, which fits study 1. Reader's inference; the paper itself was not read, and its numbers may differ.

### 8b. Questions for the student while reading
1. p. 23 and p. 29: what exactly must the receiver know to build the proposed reference? Who gives it that? (Compare our R2 and R3.)
2. pp. 26 and 43: at which drive is the amplifier run in Sec. 4.1? Can it be worked out from Table 4.1 and Fig. 4.1? If not, the 1.1 dB cannot be placed on our axis.
3. p. 32: does the reference in eq. (2.12) enter with its own power? Is the gain partly a normalisation?
4. pp. 44-46: why does the gain shrink from 1.36 to 0.56 dB for weaker targets?
5. pp. 45 and 47: which false-alarm rates hold, those of the text or those of the legend? What is on the horizontal axis of Fig. 4.4?
6. p. 37: which quantity is made equal in study 2? What would change if the leakage were equal instead?
7. pp. 49-50: why is the estimator with the amplifier model worse at low signal-to-noise ratio, by bit error rate, and is it also worse by mean square error (Fig. 4.6)? What does this mean for a receiver that does not know the data?
8. pp. 53-54: which statements of the conclusion rest on a simulation in the thesis, and which (for example on energy saving) do not?

## 9. What the authors leave open
- Learning the amplifier model at the receiver (Fig. 2.3, p. 29) and clutter (p. 30).
- Energy: the conclusion expects "potential energy savings" (p. 54); not computed.

## 10. What the study can reuse
- Citation for a reference that contains an amplifier model, together with michev2023 (measured reference).
- A size to compare with: about 1 dB of detection gain without a strong direct path. Our E6 dry run expects 0.03 to 0.13 dB between the ideal and the modelled reference in that case (`../../EXPERIMENT_PLAN.md`, Section 2, E6). Drive, amplifier and waveform differ and their drive is not stated, so this is a question, not a contradiction.
- Pointers from its reference list, not read here: [111] Kang, Han, Hong, "Sensing-Aided Distortion Estimation for OFDM Radar With Nonlinear Transmitter", IEEE Trans. Radar Syst., 2024, where a monostatic receiver estimates the distorted symbols from the received signal (p. 35), so the nearest to a reference made at the receiver; [112] on the robustness of ISAC waveforms (OFDM, OCDM, single carrier) to amplifier distortion; [98] on amplifier impairments of radar waveforms in a testbed.

## 11. Keyword scans
By script over the extracted text (case-insensitive substrings).
- 0 hits: rapp, volterra, back-off, leakage, aclr, acpr, spectral mask, dc power, crest.
- 2 hits each: out-of-band, emission (pp. 13 and 15, about CP-OFDM in general).
- 1 hit: backoff (p. 28, about the work of others), adjacent (p. 25), clipping.
- Present: saleh, papr, isac, false alarm, detection probability; constant envelope (background only).
