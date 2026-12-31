# michev2023 - reading record

Page numbers are missing on purpose: the text was read as a web extraction without page breaks. Places are given by
section, equation, figure and table; the article covers pp. 614-624. The student adds the page numbers while reading.

## 1. Citation as verified
- R. Michev, R. N. Sridhar, J. Hasch, C. Waldschmidt, "Enhancing the Dynamic Range of OFDM Radars Using Non-Linear Operation and Symbol-Based Equalization," IEEE Journal of Microwaves, vol. 3, no. 2, pp. 614-624, Apr. 2023 (online 8 Mar. 2023), doi 10.1109/jmw.2023.3247128. Open access, CC BY-NC-ND 4.0.
- Verified: Crossref and OpenAlex (title, authors, volume, issue, pages agree).

## 2. What was read
- Read level: PARTIAL: the whole text; tables and pictures not seen. Source: text extraction of the open article, <scratch>/reading-records/michev/. Read: abstract, Sections I to VI, figure captions, reference list. The equations came out garbled; they were read by their structure and by the sentences around them.
- **Not seen:** the contents of Tables 1 to 4 (waveform, transmitter, targets, signal-to-noise ratios), all figures as pictures, page breaks. Numbers below come from the running text only, also where the text refers to a table.
- One reading; there is no second reading (no check file). The quotes were compared with the extracted text by script.

## 3. System model
- Monostatic digitally modulated radar at 78 GHz, one transmit and one receive channel; CP-OFDM (Sec. II-A, eqs. (1)-(3)). One compressing transmitter, no array.
- Received signal: sum over targets of delayed copies of the DISTORTED transmit signal plus noise, eq. (12). The receiver is assumed ideal in the analysis (Sec. III-C).
- Transmit signal split into a scaled copy of the ideal signal and an error, eq. (10) (Bussgang). After division by the ideal codes the result is H_channel + H_distortion + H_noise, eq. (15); after division by the distorted codes, H_channel + H_noise, eq. (16).
- The distortion term is a sum over all echoes, so the strongest path sets the floor: "the largest contribution is coming from the strongest target, typically the cross-talk" (Sec. III-C).
- Reader's note: in the terms of this study, eq. (15) is reference R1 (ideal waveform) and eq. (16) is close to R3 (recorded transmitter output). The cross-talk has the part that the direct path has in `../../DETECTION_MODEL.md`. A difference: their distorted codes are not recorded together with the echo (Section 5).

## 4. Constraints and hardware
- No emission constraint, no mask and no leakage value anywhere. The band edge is left out on purpose: "the emphasis here is on the in-band performance, rather than out-of-band metrics such as adjacent channel power ratio (ACPR), spectral masks, etc." (Sec. IV, post-processing steps).
- Back-off is an INPUT quantity: input-referred 1 dB compression point over average input power, eq. (4). It is swept in two values only, 10 dB and 0 dB.
- Amplifier model for the simulation: polar Saleh model, eqs. (5)-(8), fitted to a single-tone power sweep; input-referred 1 dB compression point -9 dBm (Sec. III-A, Fig. 2).
- Device under test: a complete 77 GHz IQ transmitter in 22 nm CMOS (mixer, amplifier, frequency multiplier), run at 78 GHz (Sec. IV). The compression is that of the whole chain, not of an amplifier alone.
- DC power: discussed in words, not measured.

### 4b. Measurement precautions (for comparison with `../../EXPERIMENT_PLAN.md`)
1. Receiver kept linear: receiver compression point -37 dBm known, attenuator set to 47 dB from it.
2. IQ image separated: offset between transmitter and receiver local oscillators, intermediate frequency 500 MHz, so that the image band does not fall on the signal; it is then filtered out.
3. Timing in two steps: hardware trigger from the signal source, then correlation.
4. Averaging against drift: "a compromise was made by averaging over 100 iterations with a two-step timing synchronization" (Sec. IV, challenges); the reason given is temperature variation on the chip during long records.
5. Everything outside the device under test (receiver module, board and adapter losses, attenuators) measured with a network analyser and removed over the band of interest.
6. Amplitude and phase curve from a separate signal (single-tone power sweep), not from the OFDM signal.
7. The noise floor of the set-up stays the same at both drive levels (Sec. IV, results).
8. The same raw record is processed with both references.
9. The noise floor of the radar image is estimated from range bins without targets.
10. Result shown per subcarrier, so that a frequency response (they call the roll-off a memory effect) is visible.

## 5. Metrics and design method
- Metrics: in-band signal-to-noise ratio of the constellation; standard deviation of magnitude and phase of received over ideal codes; noise floor and target signal-to-noise ratio in the range-Doppler map. No probability of detection, no false-alarm rate.
- Method: characterise 8 fixed OFDM symbols once in a separate cabled set-up; send a radar frame that is a random order of these 8 symbols; divide the echo by the stored distorted codes.
- **Held equal between the two references at 0 dB back-off:** hardware, scene, waveform and the raw data themselves. **Not held equal between 10 dB and 0 dB back-off:** the average input power, which differs by 10 dB. Leakage is not reported; it is the same for the two references at 0 dB, because the transmitted signal is the same, and it is not held equal between the two drives.

## 6. Baselines compared and main numerical results
- Characterisation (Sec. IV, Fig. 7): in-band signal-to-noise ratio 15.84 dB at 10 dB back-off, 11.82 dB at 0 dB, a drop of 4.02 dB. The authors attribute the low first value to the set-up (weak received signal), not to the transmitter.
- Fig. 8: standard deviation of the magnitude 0.129 to 0.19 (+47 %), of the phase 5.6 to 10.1 degrees (+80 %).
- Radar set-up (Sec. V-A, Fig. 9): anechoic chamber; a direct connection of about 20 cm through 20 dB stands in for the cross-talk, total cross-talk attenuation 35 dB; echo generator at 2 m, corner reflector at 6.1 m, one emulated static target (25 m) and one moving target (13.5 m/s).
- 10 dB back-off, ideal reference: target at 2 m 22.47 dB, emulated static target 12.97 dB (text of Sec. V-B). These are the only two detected; the conclusion says of the four targets "two of which remain undetected with state-of-the-art operation" (Sec. VI).
- 0 dB back-off, ideal reference: floor 13 dB higher in the zero-velocity slice, where only the 2 m target is left; about 6 dB higher at 13.5 m/s, moving target 14.02 dB (Fig. 10).
- 0 dB back-off, distorted reference: floor back at the level of the 10 dB case and all targets visible: "All target peaks after processing, however, are visible above the noise floor due to the increased transmit power and the successful equalization" (Sec. V-B).
- **Same drive (0 dB), same raw data, only the reference changes:** the moving target goes from 14.02 dB with the ideal reference (Sec. V-B) to above 19 dB with the distorted one (Sec. V-C), so about 5 dB (reader's subtraction). For the static targets the text gives no pair of numbers at 0 dB; with the ideal reference only the target at 2 m is left.
- Gain over the 10 dB case (text of Sec. V-C; Table 4 itself not seen): at least about 5.8 dB for static targets; the moving target stands above 19 dB. Reader's note: this is less than the 10 dB by which the input power was raised; how much of the gap is compression is not said in the text.
- How to read Table 4 (rule from Sec. V-B): an entry with an asterisk is not a gain. It is given where the target was not detected at 10 dB back-off, and is then the signal-to-noise ratio reached at 0 dB with the distorted reference.
- The effect is larger at zero velocity because only 8 symbols repeat and because all symbols share one frequency response (Sec. V-B). It is therefore partly a property of this frame.

## 7. Claim by claim
- A partial. Same physics (compressing transmitter, sensing receiver, distortion that depends on the reference), but the drive is not limited by an emission rule; the paper contrasts itself with communication on this point: "a communications transmitter (TX) must fulfill harsh requirements on its emission and obey a spectral mask" (Sec. I). No satellite, no array, no users.
- B none. No bound.
- C none. No precoding.
- D none. One signal family; no constant envelope.
- E none. Clipping appears only for the analogue-to-digital converter.
- F none. No DC power comparison.
- G none. One element.
- H partial. A cabled measurement of a compressed transmitter, analysed in band. Not measured there: leakage, signal families, permitted power.

## 8. Answers to the specific questions
- **Is the measured gain given at equal leakage or only at higher power?** The stated gain (at least about 5.8 dB) is at higher power: 0 dB is compared with 10 dB input back-off, and the reference that contains the distortion makes the higher drive usable. There is also a comparison at one drive: at 0 dB the same raw data are processed with both references, and the moving target goes from 14.02 dB to above 19 dB. The transmitted signal is the same there, so the leakage is the same too, but it is not measured. Different signals are not compared. Leakage is not reported at either drive and is declared outside the focus.
- **What do we share?** The statement that detection behind a compressed amplifier depends on whether the reference contains the distortion, that a strong direct or leaked path turns distortion into a floor, and a measured comparison of an ideal with a measured reference on the same raw data. **The study must cite this paper for these points and must not present them as its own.**
- **What does it lack that the study has?** Different signals at equal measured leakage, constant-envelope and clipped signals, probability of detection, an array, a separate receiver, the communication user.
- **How does their reference differ from ours?** Theirs: 8 known symbols, measured in advance in another set-up, averaged 100 times. In `../../EXPERIMENT_PLAN.md`, E6, reference K: the first frames of the same record. Theirs has to survive the change of set-up; ours does not and therefore cannot show that.

### 8b. Questions for the student while reading (add the page numbers)
1. Eq. (4) and Table 1: is the back-off defined at the input or at the output, and against which point? How does it convert to the drive "relative to saturation" of our plan? (page: __)
2. Eqs. (15) and (16): which term disappears, and which assumption about the channel and the receiver does that need? (page: __)
3. Sec. IV and Fig. 7: what limits 15.84 dB, and why does this matter for the difference of 4.02 dB? (page: __)
4. Fig. 8: which part is amplitude compression, which part is the frequency response of the whole chain? (page: __)
5. Sec. V-A: how strong is the direct connection against the targets? Compare with the 12 and 22 dB in E6. (page: __)
6. Table 4: write down all signal-to-noise ratios and mark the entries with an asterisk (they are not gains). Does "at least ca. 5.8 dB" follow from the others? (page: __)
7. Fig. 10: why is the floor higher by 13 dB at zero velocity but only by 6 dB at 13.5 m/s? (page: __)
8. Sec. V-C: which part of the gain comes from more power and which from the reference? Is there a row with 10 dB back-off AND the measured reference? (page: __)

## 9. What the authors leave open
- Data: "the equalization codes are obtained directly via characterization, which limits the possibility to transmit information to a pre-defined subset of symbols" (Sec. VI). A model that predicts the distortion of any symbol is future work.
- Negative back-off is only expected to work ("theoretically", Sec. V-C); not measured.
- Not discussed: what the higher drive does to the neighbouring band.

## 10. What the study can reuse
- Citation for the reference statement (Section 8) and for cross-talk as the source of the floor.
- The list in Section 4b as a check list for Steps 1 to 4 of the plan.
- The way of showing the result: same raw data, two references, one figure.

## 11. Keyword scans
By script over the extracted text (case-insensitive substrings; the extraction holds some sections more than once, so only zero and non-zero mean something).
- 0 hits: rapp, volterra, leakage, aclr, constant envelope, constant-envelope, false alarm, detection probability, bound, dc power, isac.
- Present: saleh, back-off, ibo, adjacent and acpr (only in the sentence quoted in Section 4), spectral mask, emission, memory, temperature, papr.
