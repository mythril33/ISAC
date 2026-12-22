# n24_chandan2025: reading record

Page numbers are PDF pages, which equal the printed page numbers.

## 1. Citation as verified
C. K. Sheemar, J. Querol, W. U. Khan, P. Thiruvasagam, S. Solanki, I. Edjekouane, A. Gonzalez-Garrido, M. Al-Ansi, C. E. Garcia, S. Chatzinotas, "Joint Communications, Sensing, and Positioning in 6G Multi-Functional Satellite Systems: Survey and Open Challenges", arXiv:2509.25937v2 [eess.SP]. First posted 30 Sep 2025, v2 dated 2 Nov 2026. 30 pages, 185 references.

- Verified through the arXiv API (id_list=2509.25937): title and all ten authors match, latest version is v2. The API entry has no DOI, no journal reference and no comment.
- Venue: the running header reads "IEEE COMMUNICATIONS SURVEYS & TUTORIALS, VOL. XX, NO. XX, QUARTER 202X", which is a template placeholder. A Crossref title search (top 4 results) returned no matching record. Cite it as an arXiv preprint; publication in the journal is NOT verified.
- The first author's family name is Sheemar (the key uses a given name).

## 2. What was read
- Read level: FULL. The complete extracted text of v2 (pdftotext, 4078 lines, pages 1-30, Sections I-XI, Tables I-XI, all captions, all 185 references) was read from first page to last.
- Page 16 (Fig. 12) was also viewed as an image. Figs. 1-11 and 13-15 were read through captions and body text only.
- Source: <scratch>/c3read/papers/n24_chandan2025/p.pdf (text: r.txt).
- Not read: v1; the works the survey cites. Numbers attributed below to [145], [152], [153], [171], [173], [183] are as reported by the survey and must be checked in the originals before use.

## 3. System model
The work is a SURVEY. It has no system model of its own: no array model, channel equation, signal model, optimisation problem or simulation. Its only numbered equation is the life-cycle cost model (1), Sec. X-B, p. 24.
- Taxonomy: configuration (JCAS, JCAP, JSAP, JCSAP) against integration depth (cooperative, integrated, joint), Sec. I-B, p. 3; Table IX, p. 12.
- Payload background: "State-of-the-art payloads use direct-radiating phased arrays with analog, digital, or hybrid beamforming" (Sec. II-A5, p. 7). Fig. 2 is a hybrid-beamforming block diagram; the Tx/Rx modules contain the high-power amplifiers.
- Sensing geometry: monostatic, bistatic, multistatic, discussed in words (Sec. VI-A, VI-B, p. 15).
- Waveforms: named only (OFDM, orthogonal delay-Doppler multiplexing, RSMA common stream as radar sequence, DVB-S2X, 5G NTN), Sec. VI-A/B, p. 15. Single-carrier and symbol-level transmission are not discussed (scans in section 11).

## 4. Constraints and hardware
- Power constraint: none formulated. Only descriptive mentions: "power budget" in the summary of [145] (Sec. VI-E, p. 16) and in the self-interference challenge (Sec. VI-F, p. 17), and a "per-satellite power budget" in the summary of [183] (Sec. VIII-E, p. 21). No per-antenna, per-element or per-feed constraint.
- Amplifier model: none. The relevant statements are qualitative:
  - "In the satellite context the waveform must also cope with Doppler dynamics, long propagation delay, atmospheric effects, beam squint, nonlinear high-power amplifiers, and limited onboard processing." (Sec. V-A, p. 14)
  - "RF chains optimized for radar peak power may lack the linearity needed for high-throughput communications" (Sec. III-E, p. 12)
  - "hardware nonlinearities create leakage even when resources are nominally separated" (Sec. IV-E, p. 13). Here leakage is cross-function interference, not adjacent-channel leakage.
  - "nonlinear distortion" appears in a list of receiver difficulties (Sec. V-E, p. 14).
  - Self-interference cancellation "under hardware nonlinearities" (Sec. VI-G, p. 17).
  - Deeper coupling "requires wider-band and higher-linearity RF hardware" (Sec. X-B, p. 25; also Table XI(b), p. 26), as a cost item.
- Back-off: none. Emission or adjacent-channel rule: none. The only regulatory emission remark is "dual-use emissions (active sensing in communication bands, EPFD limits)" (Table XI(b), p. 26).
- DC power or efficiency model: none. Energy efficiency appears only as a metric of cited works.
- The hardware impairment that the survey does treat as a first-order parameter is DAC resolution (Sec. VI-E, p. 16, on [153]; Sec. X-A, p. 24).

## 5. Metrics and design method
- Communication metrics listed: rate or spectral efficiency, outage, energy efficiency, latency, availability (Sec. X-A, p. 24).
- Sensing metrics listed: accuracy and resolution of the estimated parameters ("usually the Cramer-Rao bound"), detection and false-alarm probabilities, SAINR for imaging (Sec. X-A, p. 24). Radiated power towards the target ("illumination") is not listed as a metric, although Sec. VI-E, p. 16 states that at the sensing-priority end "the precoders radiate maximum power toward the target".
- Distortion enters no metric.
- Method: literature review; no optimisation, no guarantee, no bound derived.

## 6. Baselines and numerical results (all reproduced from cited works)
- Fig. 12 (p. 16), from [152, Fig. 3]: LEO, Nt = 8 feeds, K = 16 users, minimum fairness rate against root CRB, RSMA against SDMA. RSMA dominates. Read by eye from Fig. 12(a): about 1.4 against 0.25 bps/Hz at the smallest RCRB, about 2.5 against 2.1 bps/Hz at the loosest. No amplifier in the comparison as described.
- [153, Fig. 6(b)] as summarised, Sec. VI-E, p. 16: 20 GHz, 600 km, 25 MHz, Nt = Nr = 4, K = 5, 2-bit DACs; max-min energy efficiency rises as the CRB threshold is relaxed.
- [145] as summarised, p. 16: 20 GHz, 800 MHz, 1000 km, up to 2304 antennas, 16 RF chains; 90 % detection at false-alarm probability 1e-7 needs more power at weight 0.9 (communication priority) than at 0.4.
- [171, Fig. 14] = Fig. 13, pp. 18-19: LEO-600, 3GPP TR 38.821 Set-2, 16 x 16 planar array, 7 beams, S-band n256; data power fraction about 0.78 for at least 1 bit/s/Hz with about 3.5 cm ranging CRLB (FFR 30/30); 0.54 with 1.9 cm (FR3 15/5).
- [173, Fig. 6] as summarised, p. 19: 2 GHz, 15.36 MHz, 200 km, 24 x 24 array, 36 RF chains, 9 terminals, about 85 bit/s/Hz with position error bound below 5 m at 26 dBW.
- Table X (p. 25) collects these; the caption says the setups "are not directly comparable".

## 7. Claim by claim
- A: PARTIAL (weak). It covers the same application (LEO satellite JCAS with a shared waveform and a rate-sensing trade-off) and names amplifier nonlinearity as something the joint waveform must cope with, but it has no amplifier model, no common metric for linear and constant-envelope transmission, and no emission-derived drive limit. Quote: "In the satellite context the waveform must also cope with Doppler dynamics, long propagation delay, atmospheric effects, beam squint, nonlinear high-power amplifiers, and limited onboard processing." (Sec. V-A, p. 14)
- B: NONE. No bound is derived; the only bounds mentioned are estimation bounds (CRB, position error bound) of cited works.
- C: NONE. Distortion-aware precoding is not discussed.
- D: NONE. Constant-envelope transmission is not mentioned.
- E: NONE. Clipping and crest-factor reduction are not mentioned; PAPR occurs once, as a topic of another survey [43] (Sec. I-D, p. 4).
- F: NONE. No DC power comparison.
- G: NONE. No per-element power limit and no user-target angular separation study. The nearest remark is qualitative, that the price of the second function "is small when spatial degrees of freedom are abundant" (Sec. X-A, p. 24); it concerns degrees of freedom, not a power-constraint loss.
- H: NONE. Prototypes are cited (software-defined-radio [157], RFSoC NavIC receiver [182]) but no amplifier measurement.

## 8. Answers to the specific questions
- Power constraint: none of its own; "power budget" in words only.
- Amplifier model: none; four or five qualitative mentions of nonlinearity or linearity.
- Emission or back-off rule: none; zero hits for back-off, ACLR/ACPR, adjacent channel, out-of-band, regrowth.
- Sensing metric: none of its own; lists CRB-type accuracy, detection/false-alarm probability and SAINR.
- Claims A-F: it contains none of them. In particular there is no bound on the gain of distortion-aware design, no emission-derived drive limit, and no comparison of constant envelope with backed-off or clipped linear transmission.
- The search-stage flag (A and G, medium risk) is too high after the full reading: A is weak-partial, G is none. The search-stage quotations are confirmed at Sec. VI-F (pp. 16-17) and Sec. X-A (p. 24), and "nonlinear high-power amplifiers" at Sec. V-A (p. 14). Amplifier drive under an emission limit is indeed not among the stated challenges or research directions of Sections III-IX.
- Relevance: IRRELEVANT as a competitor to the technical claims; useful only as a motivation and context citation.

## 9. What the authors leave open
- "the flight validation of a unified JCAS payload remains an open step" (Sec. VI-C, p. 15)
- "spectrally efficient waveforms supporting high-rate communications and accurate sensing without mutual interference, while remaining compatible with legacy waveforms such as DVB-S2X, are complex to design" (Sec. VI-F, p. 17)
- "dual-function antennas and beamforming must fit the size, thermal, and mechanical constraints of spacecraft" (Sec. VI-F, p. 16)
- "a common benchmark (orbit, band, bandwidth, array, user and target sets, channel model) and, ultimately, in-orbit demonstrations are needed" (Sec. X-A, p. 24)
- "unified evaluation frameworks are missing" (Sec. V-E, p. 14)
- Limitation: results "were obtained under heterogeneous assumptions" (Sec. X-A, p. 24).
- JCAS research directions (Sec. VI-G, p. 17): compact antennas, self-interference cancellation, security, joint beamforming and scheduling, flexible waveform design, AI onboard processing. Transmit-amplifier efficiency or linearity is not one of them.

## 10. What the study can reuse
- Motivation: "the two-way path loss and the self-interference of monostatic sensing make JCAS power-limited" (Sec. X-A, p. 24): supports illumination, and hence permitted output power, as the quantity of interest.
- Motivation: nonlinear high-power amplifiers named as a satellite-specific waveform constraint (Sec. V-A, p. 14); peak power against linearity conflict of shared RF chains (Sec. III-E, p. 12).
- Direct-radiating arrays as state of the art (Sec. II-A5, p. 7).
- Call for a common benchmark (Sec. X-A, p. 24): the study can state its orbit, band, bandwidth, array, users and target set explicitly in that form.
- Pointers to originals for comparable settings: [152] (LEO ISAC, RSMA/SDMA), [153] (600 km, quantised DACs), [145] (massive MIMO), [171] (600 km, S-band, 16 x 16 planar array, TR 38.821 Set-2), [184] (600 km, 2 GHz).
- Do not cite it for any amplifier, back-off, leakage or power-constraint number: it has none.

## 11. Keyword scans
Case-insensitive (except DAC and Rapp), on the body text up to the reference list, with line-break hyphens both joined and kept; reference list scanned separately. Body hits, with references also zero unless noted:
- ZERO: per-antenna / per antenna; per-element; per-feed; sum power; power constraint; back-off / backoff / back off; IBO, OBO; Rapp; Saleh; polynomial; Bussgang; Hermite; AM/AM; ACLR / ACPR / adjacent-channel / adjacent channel / leakage ratio; out-of-band; regrowth; 38.108; crest; clip; constant envelope / constant modulus / unimodular / envelope; predistort / DPD; symbol-level; SINDR / SNDR / distortion ratio; beampattern; "upper bound" / "bound on"; dual certificate / duality / Lagrang; DC power / power-added / drain efficiency / PAE; solid-state / SSPA / TWTA; single-carrier; line-of-sight.
- NON-ZERO: amplifier 5 (4 are hardware lists, 1 is "nonlinear high-power amplifiers"); nonlinear 4 (references 1); linearity 3; distortion 2; saturat 1 (receivers saturated by radar transmissions); leakage 3 (interference sense); emission 2; PAPR 1; power budget 3; per-satellite 1; "total power" 1 (radiometry, Fig. 5); peak power 3; EIRP 1; semidefinite 1 (summary of [183]); pulse shaping 1 (navigation signals); separation 2 (spectral; antenna); 3GPP 4 (references 2); DAC 8; SAINR 15; CRB/Cramer 14; illuminat 8.
