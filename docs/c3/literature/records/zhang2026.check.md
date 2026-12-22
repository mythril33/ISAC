# Check of zhang2026 (independent)

Text checked: arXiv:2507.14018v1, all 5 pages read (text and page images; Figs. 2 and 4 re-rendered). Published IEEE version not read.
Record OK: yes, with small corrections. 13 distinct quotes checked, all found. All listed zero-hit words confirmed zero (three extractions, hyphenated breaks joined both ways).
Verified independently: eqs. 5-7, 9, 11, 14a-c, 17b; Fig. 2 and 4 readings; coefficients 1.306 / -0.1984 / 0.0164 and monotonicity; Crossref metadata (vol. 30, pp. 682-686, 13 references).

## Corrections
1. Sec. 3 "Terrestrial-type" base station: not stated in the paper (zero hits for "terrestrial"); an unmarked reader inference. The paper says "monostatic ISAC base station" (Sec. II, p. 1).
2. Sec. 6 "The paper gives no numerical gain in the text": true only of the rate gain. The text gives 7 dB lower linear and 42 dB lower nonlinear power at the user against MRT (Sec. IV, p. 5), as the record itself reports later.
3. Sec. 7 claim C, "At SNR <= 10 dB ... consistent in tendency with C": reader inference, unmarked. The SNR is P_tot/N0 at fixed P_tot, so it is a noise sweep at one drive level, not a rate axis under an emission limit. The paper cannot be cited as support for C.

## Missed
1. The hybrid factorisation P2 (eq. 16) is constrained by 14b only; the power equality 14c is not re-imposed on F_A F_D and no rescaling is described. In P3 the power is written with penalty copies U, V. So "the aware design is held to the same equality" is certain for the problem statement, not for the final precoders.
2. Fig. 4: away from user and target the distortion pattern of the aware design is above that of MRT over wide angular ranges. The mechanism stated is spatial: it "tends to suppress the nonlinear distortion in the beamformed directions" (p. 5). Distortion is moved, including away from the target, which is only of value because sensing distortion is counted as noise.
3. Conclusion (Sec. V, p. 5) states the opposite-looking result in general form: the stronger the nonlinearity, the more advantageous the algorithm against conventional schemes. C should be contrasted with this sentence too.
4. Refs. [7]-[9] are named (Sec. I) as distortion-aware power allocation, beamforming and energy-efficiency work in MU-MISO; [8] and [9] are direct leads for claim C (and [7] for F), not listed in the record.
5. The published version cites works absent from arXiv v1, among them Isaksson et al. (behavioural amplifier models, 10.1109/TMTT.2005.860500) and Mollen et al. (massive MIMO waveforms: amplifier efficiency, distortion, 10.1109/TCOMM.2016.2557781). Amplifier modelling or discussion may have changed; the "none" verdicts hold for v1 only.

## Overlap
A partial; B none; C partial (same question, opposite-looking result, different conditions); D none; E none; F none (energy efficiency is motivation only); G none; H none.

Addition to Missed 5: the published reference list (Crossref) also has Wei, Li, Masouros, "Exploiting Power Amplifier Nonlinearities Through Symbol-Level Interference Exploitation Precoding in the MU-MIMO Downlink" (10.1109/TWC.2024.3349772) and Elbir et al., "Hybrid Beamforming for Integrated Sensing and Communications With Low Resolution DACs" (10.1109/LWC.2024.3489632). Both are leads for claims A and C. Titles only seen; works not read. Three of the 13 published references did not resolve in my lookup (MSP.2020.3025538, EuCNC 2025 11036925, TWC.2025.3525631).
