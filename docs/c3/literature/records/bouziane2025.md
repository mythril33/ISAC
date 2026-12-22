# Reading record: bouziane2025

## 1. Citation as verified
- Authors: Amir Bouziane, Hüseyin Arslan (Istanbul Medipol University).
- Title (current version, v2): "Constant-Envelope ISAC via FM-OFDM: Analytical Framework and Receiver Design".
- Venue: arXiv preprint, eess.SP, arXiv:2508.16107v2; v1 dated 22 Aug 2025, v2 dated 11 Mar 2026. 10 pages. The first page says "This work has been submitted for publication."
- DOI of a published version: none found. arXiv API record gives no DOI and no journal reference; a Crossref title search (top 3 results) and an OpenAlex title search (0 results) returned no published version.
- Verified through the arXiv API (id_list=2508.16107) and the PDF itself.
- WARNING on versions: v1 has a different title ("FM OFDM Unifying High Mobility Communications and Sensing", 12 pages) and the word "Saleh" has 0 hits in v1. The Saleh amplifier comparison exists only in v2. Cite v2 explicitly, with year 2025 (v1) / 2026 (v2).

## 2. What was read
- Read level: full, for v2. Source: https://arxiv.org/pdf/2508.16107 (v2), local copy c3read/papers/bouziane2025/p.pdf. The whole extracted text, pages 1-10 (all sections, Appendix A, reference list), was read; pages 2-9 were also viewed as page images, and Figs. 4, 5, 7, 8 enlarged.
- Not read: v1 (only its title, page count and keyword counts were taken).
- Values marked "read from the figure" are approximate visual readings by the reader, not numbers printed by the authors.

## 3. System model
- One base station, monostatic ISAC: it sends data to communication users and receives the echoes; self-interference assumed suppressed below the noise floor (Sec. II, p. 2).
- Signal model is scalar (single transmit stream, no array index): s[n] = A exp(j phi[n]), with phi the running sum of a real OFDM baseband signal (Sec. II-A, p. 3; also eq. (19), p. 5). No array, no precoding, no spatial multiplexing of users. Fig. 1 shows one communication user and one mobile target.
- Channel: P-path delay-Doppler channel with AWGN, eqs. (1)-(2), p. 3. Receiver: limiter and frequency discriminator, eqs. (3)-(6).
- Sensing: L point targets, matched filter with the known transmit symbol, eqs. (24)-(25), p. 6; velocity from slow-time phase differences, eqs. (28)-(30), pp. 6-7. Three targets in the simulations (Sec. V-B, p. 8).
- Waveforms compared: FM-OFDM and CE-OFDM (both constant envelope) and CP-OFDM. All block level (OFDM), 64-QAM, N_FFT = 512, subcarrier spacing 15 kHz; carrier 77 GHz (automotive) and 2.4 GHz (Wi-Fi sensing) (Sec. V, p. 7).

## 4. Constraints and hardware
- Power constraint: none written. The transmit amplitude is the constant A (Sec. II-A). There is no total, per-antenna or per-chain power constraint and no optimisation problem.
- Amplifier model: "Saleh model for the PA [34]" (Sec. V, p. 7). [34] is the paper by O'Droma et al. on *modified* Saleh models (2009). The amplifier equation and its parameters are NOT given, and whether AM/PM is included is not stated ("AM/PM" 0 hits; the text speaks only of "warping"). The result is therefore not reproducible from the paper alone. The amplifier is used only for Fig. 4 (AWGN BER).
- Back-off: input back-off, fixed values 0, 6 and 12 dB for CP-OFDM (Fig. 4, p. 6). "IBO = 0 dB corresponds to fully saturated operation" (Sec. V, p. 7). Output back-off, or the output power lost, is not reported. The drive level of FM-OFDM and CE-OFDM in Fig. 4 is not labelled in the figure; the text says "fully saturated PA conditions" only in the abstract and conclusion.
- Emission constraint: none. The only spectral constraint is a normalisation of the 99 % occupied bandwidth by a Carson-type rule: B99 ~ 2(Bx + eta m f_Delta) (unnumbered, Sec. II-D, p. 4) and 2(m f_Delta + Bx) ~ Bref (eq. (23), p. 6). It is a rule for the ideal waveform, not evaluated after the amplifier. "Spectral-mask violation" is mentioned once (Sec. III-C, p. 5) without naming a mask or giving a value. No spectrum plot.
- DC power or efficiency model: none. Efficiency is claimed in words only.

## 5. Metrics and design method
- Communication: BER against Eb/N0. Sensing: RMSE of range and velocity against Eb/N0, range-Doppler maps at 0 dB SNR.
- Distortion: enters BER by simulation only (Fig. 4). No analytical distortion model. Distortion is not included in the sensing results: Sec. V assigns the nonlinear PA analysis to Fig. 4 and does not mention the PA for Figs. 7-9.
- Method: closed-form input-output derivation (eqs. (6)-(18), Appendix A), modulation-index discussion, Monte-Carlo-type simulation. No optimisation, no bound on a trade-off, no optimality guarantee.

## 6. Baselines and main numerical results
Baselines: CP-OFDM (with 2D-FFT periodogram), CE-OFDM.
- Fig. 4 (p. 6), BER in AWGN through the Saleh PA. Read from the figure:
  - CP-OFDM, no equaliser: BER about 0.3 flat (its IBO is not labelled).
  - CP-OFDM, zero-forcing equaliser, IBO 0 dB: floor about 0.16; IBO 6 dB: floor about 0.055; IBO 12 dB: BER 1e-2 at about 14 dB, 1e-3 at about 21 dB, about 3.6e-4 at 30 dB.
  - FM-OFDM without equaliser: 1e-3 at about 13 dB, 1e-4 at about 15 dB. CE-OFDM without equaliser: 1e-3 at about 16.5 dB, 1e-4 at about 18 dB.
  - Eb/N0 needed for BER 1e-3 therefore differs by about 8 dB between FM-OFDM and CP-OFDM at IBO 12 dB (reader's subtraction, not an authors' number).
- Fig. 3 (p. 6), BER in AWGN without PA: FM-OFDM (m = 0.0955) reaches 1e-4 at about 15 dB, CP-OFDM at about 17 dB, CE-OFDM (m = 0.3979) at about 18 dB.
- Fig. 5 (p. 7), 5-tap Rayleigh, 200 km/h: FM-OFDM (m = 0.0955) reaches 1e-4 at about 27 dB.
- Fig. 7 (p. 8), range RMSE: FM-OFDM (m = 0.0955), CE-OFDM (m = 0.3979) and CP-OFDM (Na = 128) all near 2e-3 m at 10 dB; low-index cases stop near 1.4e-1 m.
- Fig. 8 (p. 8), velocity RMSE: three waveforms flatten at about 1.2 m/s.
- m = 0.0955 is 0.6/(2 pi); m = 0.0159 is 0.1/(2 pi).

Inconsistencies seen by the reader (use the numbers with caution):
1. Fig. 8 against text: text p. 8 says FM-OFDM descends "to ~1e-3 m/s" and CE-OFDM floors at "~1e-1 m/s"; the plotted curves flatten at about 1.2 m/s and (CE-OFDM, m = 0.0955) about 23 m/s.
2. Fig. 5 against text: text p. 8 claims "lowest BER across the entire SNR range"; in the figure CP-OFDM is lower below about 16 dB.
3. Fig. 6 against text: text speaks of 300 to 800 km/h, the legend shows 100, 200, 500 km/h.
4. "Strict" bandwidth normalisation "in all subsequent comparisons" (Sec. III-D), but for the BER figures 3-6 Na = 64 for all waveforms under "identical subcarrier spacing" (Sec. V, p. 7), so the BER comparison, including Fig. 4 with the PA, is not at equal B99.

## 7. Claim by claim
- A: partial. Compares constant-envelope with linear (OFDM) ISAC waveforms and passes the communication signal through one common nonlinear amplifier. No array, no per-element model, no drive limit from leakage, no joint metric; sensing is not evaluated through the amplifier. Quote: "For the nonlinear PA analysis (Fig. 4), we use Saleh model for the PA [34]." (Sec. V, p. 7)
- B: none. No power-constrained trade-off, no covariance argument, no certificate.
- C: none. No precoder and no amplifier-aware optimisation; CP-OFDM only has three fixed back-offs.
- D: partial. States qualitatively that constant envelope avoids back-off and so gives more power for sensing; it never quantifies the output-power gain and no emission limit sets the back-off. Quote: "ensuring that ISAC transceivers can maximize detection range by utilizing the full saturated power of the PA." (Sec. V-A, p. 8)
- E: none. No clipping, filtering or crest-factor reduction baseline.
- F: none. Energy efficiency is asserted in the conclusion (p. 9), without a DC power model or an equal-DC comparison.
- G: none. No array.
- H: none. Simulation only.

## 8. Answers to the specific questions
1. At equal what? By declaration at equal 99 % occupied bandwidth, eq. (23) (Sec. III-D, p. 6). In practice: sensing figures 7-8 use CP-OFDM with Na = 128 against Na = 64 to match the bandwidth; BER figures 3-6 (including the PA figure) use equal Na = 64, equal subcarrier spacing, equal 64-QAM. The horizontal axis is Eb/N0, so output power is removed from the comparison: neither equal saturation power, nor equal mean output power, nor equal DC power is stated or evaluated. The extra radiated power of the constant-envelope signal is not credited anywhere in a figure.
2. Emission limit? No. Only the B99 rule for the ideal waveform and one passing mention of a spectral mask. Reader's note: 99 % containment alone allows 1 % of the power outside (20 dB below total), so it is not equivalent to an adjacent-channel leakage requirement of 24 dB.
3. Which numbers? IBO 0, 6, 12 dB for CP-OFDM through a Saleh model of unstated parameters; the BER values listed in section 6. No dB figure for a power advantage of constant envelope.

## 9. What the authors leave open
- No future-work section ("future" 0 hits). Closest statements: "These findings support adaptive modulation strategies that dynamically balance sensing resolution and spectral containment based on real-time requirements." (Sec. V-D, p. 8).
- Stated assumptions: self-interference is assumed below the noise floor (Sec. II, p. 2); slow variation of the path weights within a symbol, violated in "extremely high mobility or rapidly time-varying channels" (Sec. II-C1, p. 4); phase wrapping for m above about 2-3 (Sec. III-B, p. 5).

## 10. What the study can reuse
- As an example of the common argument "constant envelope permits saturation, hence more sensing range" made without converting it to dB of output power under an emission limit. The study supplies that conversion for its own setting.
- Eq. (23) as an example of comparing waveforms at equal occupied bandwidth, a complementary fairness rule: the study should state the occupied bandwidth of its constant-envelope and Gaussian signals next to the leakage ratio.
- The Eb/N0 and IBO reporting as an example of why output power, not only input back-off, should be stated.
- Not reusable: the amplifier parameters (not given).

## 11. Keyword scans
Case-insensitive, v2 body before the reference list, line-break hyphens joined and hyphens removed.
- Zero hits: ACLR, ACPR, adjacent, out-of-band, emission, satellite, "Rapp model", AM/AM, AM/PM, Bussgang, covariance, precod*, array, MIMO, semidefinite, convex, "upper bound", clipping, crest, predistort*, "transmit power", "total power", "DC power", "power consum*", drain, "output back-off", OBO, measurement, experiment, testbed, software-defined, "raised cos*", "pulse shaping", illuminat*, future, "link budget", CFAR.
- Non-zero and checked in context: mask 1 (Sec. III-C); leakage 3 (one self-interference, two inter-carrier leakage; none adjacent-channel); Saleh 1 (Sec. V); IBO 2 (both in the same sentence of Sec. V, plus the labels in Fig. 4, which are graphics); beamform* 1 (introduction, 3GPP history).
