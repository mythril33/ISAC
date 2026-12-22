# n37_alberto2017 - reading record (ABSTRACT ONLY)

## 1. Citation as verified
Alberto Brihuega Garcia, "Constant Envelope Precoding for Large Antenna Arrays", Master's thesis (Diplomityo), Tampere University of Technology, 2017 (record date 2017-08-16). No DOI, no arXiv version. Number of pages: not known.
(The key "alberto2017" uses the given name; the family name is Brihuega Garcia.)
Verified: OpenAlex W2757417092 (title, author, institution, type, date, abstract). Repository handle 123456789/24974, landing page https://trepo.tuni.fi/handle/123456789/24974 (older: http://dspace.cc.tut.fi/dpub/handle/123456789/24974). A WebSearch summary of the repository record gave the same title, author, year and acceptance date (discovery only).
Crossref: bibliographic query, 8 results, thesis not among them. arXiv API: exact-title search, 0 results; the author search lists the related paper 1804.02224 but not the thesis.

## 2. What was read
Read level: ABSTRACT. Source: the abstract in OpenAlex (papers/n37_alberto2017/w.json, rebuilt from the inverted index). NOT read: the thesis itself, no chapter, equation or figure.
Why: OpenAlex lists only the repository (trepo.tuni.fi / dspace.cc.tut.fi), marked closed, no PDF URL, no OpenAlex full text. Those hosts are outside the permitted ones and were not tried. The WebSearch also listed a core.ac.uk entry (works/73070276), likewise not tried.
Consequence: every "not mentioned" below means "not mentioned in the abstract". It is NOT evidence that the thesis lacks the item.
Related, separate work: the WCNC 2018 paper of the same first author (arXiv 1804.02224), read in full in records/n01_alberto2018.md. That the thesis is its "long version" is an inference from author, topic and date; the abstract does not say so. Nothing from that paper is attributed to the thesis here.

## 3. System model (abstract)
Large-scale multiuser MIMO downlink in a 5G base-station context; number of antennas much larger than the number of simultaneously scheduled users. The precoder generates a "symbol-rate constant envelope signal" that is then pulse-shape filtered. Not given in the abstract: channel, array geometry, number of antennas and users, pulse shape, single carrier or OFDM. No sensing mentioned.

## 4. Constraints and hardware (abstract)
- Power constraint: not stated beyond "constant envelope".
- Amplifier model: not stated; the abstract speaks only of the nonlinearities of power amplifiers.
- Back-off: no rule stated; amplifiers are pushed into the "heavily nonlinear regime".
- Emission / adjacent-channel constraint: not mentioned.
- DC power / efficiency: motivation and a qualitative claim; no model mentioned.

## 5. Metrics and design method (abstract)
Communication metrics: "PAPR, BER, multi-user interference and beamforming gain"; larger received SINR and throughput claimed. Sensing metric: none mentioned. Optimisation method and guarantees: not stated.

## 6. Baselines and results (abstract)
Baseline: "currently used precoding techniques" (not named). No numbers. Qualitative result: amplifiers can run heavily nonlinear "without inducing substantial nonlinear distortion", with good multiplexing and beamforming, hence larger received SINR.

## 7. Claim by claim (provisional, abstract only)
- A. PARTIAL. Constant-envelope and existing precoders compared for amplifier nonlinearity; no sensing and no leakage-derived drive limit mentioned. Quote: "different metrics such as PAPR, BER, multi-user interference and beamforming gain are compared to those of currently used precoding techniques" (abstract).
- B. NONE visible. No bound mentioned.
- C. NONE visible. No distortion-aware linear precoder mentioned.
- D. PARTIAL. The qualitative root of D is present: symbol-rate constant envelope keeps a robustness advantage after pulse shaping and allows harder drive. Not mentioned: a leakage limit, a permitted-output-power ratio, any dB value, or independence of the AM/AM shape. Quote: "The precoder is capable of generating a symbol-rate constant envelope signal, which despite pulse-shape filtering yields substantial robustness against the nonlinearities of power amplifiers." (abstract)
- E. NONE visible. No clipping, filtering of a clipped signal, or crest-factor reduction mentioned. A thesis could contain a PAPR-reduction background section; cannot be excluded.
- F. PARTIAL (weak). Energy-efficiency motive only; no comparison at equal DC power and no definition of it. Quote: "This facilitates pushing power amplifiers into heavily nonlinear regime, with the consequent increase in their energy efficiency." (abstract)
- G. NONE visible.
- H. NONE visible. No measurement mentioned.

## 8. Answers to the specific questions
- Power constraint, amplifier model, emission or back-off rule: cannot be answered from the abstract.
- Sensing metric: none mentioned.
- Bound on distortion-aware gain: not mentioned. Emission-derived drive limit: not mentioned. Constant envelope against linear transmission: a comparison with "currently used precoding techniques" is stated; whether at backed-off or clipped linear drive, and through which amplifier model, is not stated.
- Search-stage risk "high" for D and E: the abstract supports PARTIAL for D (qualitative) and nothing for E. The risk is not closed until the full text is read.
- Relevant, not irrelevant: earlier work on constant envelope with pulse shaping through nonlinear amplifiers.

## 9. What the author leaves open
Not available from the abstract.

## 10. Reusable
Citation only: earlier statement that the constant-envelope advantage survives pulse shaping. For numbers use n01_alberto2018, which was read in full.
To check once obtained: (i) amplifier model and back-off reference; (ii) any out-of-band / ACLR / spectrum result; (iii) any comparison at equal distortion or equal emission; (iv) any clipping or crest-factor-reduction reference; (v) DC power or efficiency figures; (vi) PAPR after pulse shaping and roll-off.

## 11. Keyword scans
Scope: ABSTRACT ONLY (case-insensitive); no full-text scan was possible.
Zero hits: ACLR, ACPR, adjacent, leakage, out-of-band, emission, mask, spectrum, clip, crest, back-off, backoff, bound, distortion-aware, predistort, Bussgang, Gaussian, sensing, radar, illuminat, satellite, line-of-sight, planar, per-antenna, sum-power, DC, OFDM, single carrier, Rapp, polynomial, zero-forcing, EVM, dB.
Non-zero (substring counts): measure 1, PAPR 1, SINR 1, efficiency 7, nonlinear 5, pulse-shape 1, envelope 3.
