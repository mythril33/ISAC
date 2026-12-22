# n39_christopher2018 - reading record

Verdict in one line: ABSTRACT ONLY. The thesis is on topic (background for claims A, D, F), but its full text is not on a reachable host, so whether it contains any claim beyond the author's papers is UNDETERMINED. No statement below may be used as "the thesis does not contain X".

## 1. Citation as verified
- Christopher Mollén, "High-End Performance with Low-End Hardware: Analysis of Massive MIMO Base Station Transceivers", PhD thesis, Linköping University, Department of Electrical Engineering, Communication Systems. Linköping University Electronic Press. DOI 10.3384/diss-diva-143455. ISBN (print) 978-91-7685-388-7.
- Crossref: author, title, "Ph.D.", publisher, ISBN; "approved" date 2018-01-03; the field "issued" is empty. OpenAlex W2781641819: 2018-01-03, dissertation. The year 2018 rests on these two dates. (The key uses the first name; the family name is Mollén.)
- arXiv: no version found (exact title in ti: and all: gave 0 results; the author search returned only papers).
- Number of pages: not given by Crossref or OpenAlex; unknown.

## 2. What was read
- Read level: abstract (database record in OpenAlex; Crossref carries no abstract). Text: <scratch>/c3read/papers/n39_christopher2018/abstract.txt.
- Not read: the whole thesis, including its introduction, its list of included papers and any material not published elsewhere.
- Open-access locations listed by OpenAlex and Crossref are all on the DiVA repository (diva2:1163832, FULLTEXT01/FULLTEXT02), outside the permitted hosts; not tried. One web search found nothing relevant.
- To obtain: the PDF is openly available at DiVA under urn:nbn:se:liu:diva-143455 (link in Crossref: http://liu.diva-portal.org/smash/get/diva2:1163832/FULLTEXT01.pdf). No library loan should be needed; a person with ordinary web access can download it.

## 3. System model (abstract only)
- "Massive MIMO" base station, spatial multiplexing of users; downlink (transmit) and uplink (receive). "isotropic fading" is named for the one-bit converter result. "users" and "channel taps" appear, without numbers.
- Array geometry, number of antennas, users and streams, waveform and block or symbol level: not stated in the abstract.
- Sensing: not mentioned in the abstract.

## 4. Constraints and hardware (abstract only)
- Components named: power amplifiers, analog-to-digital converters, low-noise amplifiers.
- Power constraint, amplifier model, back-off rule, emission limit, DC power model: not stated in the abstract; undetermined for the thesis. The abstract says only that performance is judged "with respect to data rate, power consumption and out-of-band radiation".

## 5. Metrics and design method (abstract only)
- Metrics named: data rate, power consumption, out-of-band radiation, effective signal-to-interference-and-noise ratio (uplink), radiation pattern of the distortion. No sensing metric named.
- Optimisation method and guarantees: not stated. The one general statement on distortion is that its (beamforming) gain "never is greater than that of the desired signal".

## 6. Baselines and numerical results (abstract only)
- Peak-to-average ratio (PAR) of downlink signals down to "0B" (sic in the database record; presumably 0 dB) by spatial processing.
- One-bit converters: 4 dB lower effective SINR in the uplink with isotropic fading; four-bit converters close to unquantised.
- No number is given for back-off, leakage ratio, efficiency or consumed power.

## 7. Claim by claim
Levels are those the ABSTRACT supports. "none" here means "not visible in the abstract; undetermined for the thesis".
- A: PARTIAL. Amplifier non-linearity, rate, power consumption and out-of-band radiation are treated together. A drive limit derived from a leakage limit is not visible. Quote (abstract): "affects the performance of the system, with respect to data rate, power consumption and out-of-band radiation"
- B: none visible. The nearest statement bounds the spatial gain of distortion, not a rate-illumination trade-off or the gain of distortion-aware design: (abstract) "its gain never is greater than that of the desired signal".
- C: none visible. No amplifier-aware precoder is named.
- D: PARTIAL. Transmit signals of very low PAR are considered, and the abstract warns that this does not by itself save power. No permitted-output-power ratio is stated. Quote (abstract): "Spatial processing can reduce PAR (peak-to-average ratio) of the transmit signals in the downlink to as low as 0B"
- E: none visible. No clipping or filtering is named.
- F: PARTIAL. Low PAR is weighed against consumed power, with the outcome that it need not help; dependence on the definition of "equal DC power" is not visible. Quote (abstract): "this, however, does not necessarily reduce power consumption"
- G: none visible.
- H: none visible.

### Related papers by the same author that were read in full
These are arXiv or journal papers; the thesis's own list of included papers was not seen, so their inclusion is likely but NOT verified. Use these records, not this one, for technical statements.
- records/mollen2016.md with mollen2016.check.md ("Waveforms for the Massive MIMO Downlink", arXiv 1510.01397v1): covers the PAR / power-consumption sentence of the abstract. Levels there: A substantial, D substantial, F substantial, C and E partial, B, G, H none. Rapp p = 2; ACLR limit -45 dB (leaked over useful); back-off 8 dB (constant envelope) against 11 dB (linear); efficiency 34 % against 27 %; roughly equal consumed power.
- records/mollen2018.md ("Spatial Characteristics of Distortion ...", arXiv 1711.02439v2): covers the radiation-pattern sentence. Highest level partial.
- records/n20_christopher2018.md ("Out-of-Band Radiation from Large Antenna Arrays", arXiv 1611.01359v2): A partial, the rest none.
Titles seen on arXiv and not read here: 1510.05513 (Out-of-Band Radiation Measure for MIMO Arrays with Beamformed Transmission), 1712.09612 (low-noise amplifiers), 1602.07364 and 1611.05723 (converters, uplink).

## 8. Answers to the specific questions
- Power constraint, amplifier model, emission or back-off rule: cannot be answered from the abstract. Sensing metric: none named in the abstract.
- Bound on the gain of distortion-aware design; emission-derived drive limit; comparison of constant envelope with backed-off or clipped linear transmission through an amplifier model: none is stated in the abstract. The PAR sentence shows that a low-PAR comparison exists in the thesis; the paper 1510.01397, which has that conclusion, contains the emission-derived limit and the constant-envelope against backed-off comparison, but no clipped linear comparator and no such bound (see its record).
- Did the search stage's "risk high" hold? Not decidable. The overlap known today is the one already recorded for mollen2016. The remaining risk is unpublished introductory material on back-off, leakage and consumed power.
- Relevance: relevant, not a false hit.

## 9. What the author leaves open
Not accessible. The abstract ends with a condition, not an open problem: "As long as proper attention is paid to the few sources of coherent distortion, the hardware complexity can be reduced".

## 10. What the study can reuse
- As a citation only: independent statement that low PAR does not automatically reduce power consumption, as context for claim F.
- When the PDF is obtained, look for: (1) introductory chapters on amplifier back-off, ACLR and efficiency; (2) a limit other than -45 dB, in particular near 24 dB; (3) back-off or output-power ratio of low-PAR against Gaussian signals; (4) whether the amplifier size is held fixed in the power comparison; (5) any clipping or crest-factor reduction; (6) any general bound on distortion; (7) corrections to the included papers, for instance the 27 % against Fig. 8 mismatch noted in records/mollen2016.md.

## 11. Keyword scans
No full-text scan was possible. Scan of the ABSTRACT only (case-insensitive substrings; script scripts/n39_christopher2018/scan.py):
- Zero hits: sensing, radar, illuminat, satellite, line of sight, line-of-sight, planar, constant envelope, constant-envelope, clip, crest, back-off, backoff, Rapp, polynomial, saturat, ACLR, leakage, adjacent, bound, semidefinite, precod, measure, experiment, per-antenna, Bussgang, Hermite, distortion-aware, optimi.
- Non-zero: out-of-band 1, power consumption 2, efficien 1 (spectral efficiency), dual 1 (inside "individually").
These counts say nothing about the thesis text.
