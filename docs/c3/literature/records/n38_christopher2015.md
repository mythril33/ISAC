# n38_christopher2015 - reading record

Verdict in one line: ABSTRACT ONLY. Relevant to claim D as the opposing power cost of constant envelope (about 3 dB at 4 users, 40 antennas, about 1 bpcu); whether the paper itself overlaps claims A to F beyond that cannot be decided without the full text.

## 1. Citation as verified
- Christopher Mollén, Erik G. Larsson, "Multiuser MIMO precoding with per-antenna continuous-time constant-envelope constraints", 2015 IEEE 16th International Workshop on Signal Processing Advances in Wireless Communications (SPAWC), June 2015, pp. 261-265 (5 pages). DOI 10.1109/spawc.2015.7227040. (The key uses the first author's given name.)
- Verified through the Crossref record of the DOI (authors, title, venue, pages, date) and OpenAlex W1479930797 (same title, pages).
- arXiv: no version found. Exact-title query on the arXiv API: 0 results; query au:Mollen AND au:Larsson: 7 entries, none is this paper.

## 2. What was read
- Read level: abstract. Source: the abstract in the OpenAlex record (oa.json in <scratch>/c3read/papers/n38_christopher2015/). The Crossref record has no abstract.
- Also seen: the reference list in the Crossref record (cr.json), 10 entries.
- NOT read: the paper (all sections, equations, figures). OpenAlex lists an open-access submitted version at Linköping University DiVA, http://urn.kb.se/resolve?urn=urn:nbn:se:liu:diva-120251, on a host not permitted in this session.
- Full abstract, verbatim: "A transmission scheme for the multiuser MIMO downlink, where the transmit signal from each antenna has constant envelope and a limited bandwidth, is proposed in order to enable the use of highly efficient, nonlinear amplifiers at the base station. To evaluate its performance, an achievable rate is derived and the necessary transmit power of the proposed scheme is computed for a system with 40 antennas that serves 4 users at data rates around 1 bpcu. For this system and 40% excess 30 dB-bandwidth, approximately 3 dB more transmit power is required to achieve the same sum-rate as without the constant-envelope constraints."

## 3. System model (abstract only)
- Multiuser MIMO downlink, base station with 40 antennas, 4 users, data rates around 1 bpcu. The abstract does not say whether 1 bpcu is per user or in total.
- Waveform: continuous-time constant envelope at each antenna (title) with limited bandwidth (abstract).
- Sensing: not mentioned in the abstract.
- Unknown: array geometry, channel model, block or symbol level, modulation, pulse shape.

## 4. Constraints and hardware (abstract only)
- Power constraint: constant envelope per antenna, in continuous time (title; abstract). Exact form and equation number unknown.
- Amplifier: "highly efficient, nonlinear amplifiers" are the motivation. The abstract names no amplifier model; whether the paper has one is unknown.
- Back-off: not mentioned in the abstract.
- Emission: the abstract gives a bandwidth criterion, "40% excess 30 dB-bandwidth". It mentions no adjacent-channel leakage ratio. The definition of the 30 dB-bandwidth is unknown (a level relative to the in-band spectrum is a plausible reading, not a verified one).
- DC power or efficiency model: none in the abstract.

## 5. Metrics and design method (abstract only)
- Communication: achievable rate, sum-rate; result expressed as transmit power needed for the same sum-rate.
- Sensing metric: none in the abstract.
- Design method, treatment of distortion, guarantees: unknown.

## 6. Baselines and main numerical results
- Constant envelope with limited bandwidth needs "approximately 3 dB more transmit power" for the same sum-rate "as without the constant-envelope constraints" (abstract; 40 antennas, 4 users, around 1 bpcu, 40% excess 30 dB-bandwidth).
- The abstract does not define the baseline further (precoder, total or per-antenna power limit, amplifier back-off). No back-off is mentioned, so the 3 dB must not be read as a comparison after amplifier back-off.

## 7. Claim by claim (from the abstract only; "none" means "nothing in the abstract", NOT "absent from the paper")
- A: none visible. The abstract has neither sensing nor an amplifier law nor a leakage-derived drive limit. Its combination of per-antenna constant envelope and a bandwidth criterion is a neighbouring ingredient.
- B: none visible.
- C: none visible.
- D: partial. The abstract quantifies the radiated-power penalty of constant envelope at equal rate under a bandwidth criterion with 4 users. It is the opposite side of the comparison: claim D is about the higher output power permitted to constant envelope under a leakage limit. Nothing in the abstract gives a permitted-output-power ratio or an amplifier-curve dependence.
  Quote (abstract): "For this system and 40% excess 30 dB-bandwidth, approximately 3 dB more transmit power is required to achieve the same sum-rate as without the constant-envelope constraints."
- E: none visible (no clipping or filtering of a linear precoder in the abstract).
- F: none visible (efficient amplifiers are only the motivation, no DC-power comparison in the abstract).
- G: none visible.
- H: none visible.

## 8. Specific questions
- Power constraint: per-antenna constant envelope in continuous time (title, abstract); exact form not accessible.
- Amplifier model: none named in the abstract; full text needed.
- Emission or back-off rule: a 30 dB-bandwidth criterion with 40% excess; no back-off rule in the abstract.
- Sensing metric: none in the abstract.
- Bound on the gain of distortion-aware design; emission-derived drive limit; constant envelope against backed-off or clipped linear transmission through an amplifier model: none of these in the abstract. NOT decidable for the paper.
- Is the search-stage flag (claim D, risk high) justified? The quoted sentence is correct, word for word. On the abstract alone the risk is that the study's result must be reconciled with this cost, not that the paper already states claim D. If the paper's 3 dB penalty carried over, it would exceed the study's 2.0 to 2.4 dB output-power gain. It does not carry over directly: 40 antennas instead of 64, communication only (no illumination metric), constant envelope in continuous time (the study's constant-envelope signal is constant at symbol rate and pulse-shaped afterwards), and an unknown baseline. A comparison at equal rate and one at equal illumination are different statements.
- Irrelevant? No, but its confirmed relevance is limited to claim D.

## 9. What the authors leave open
Not accessible (abstract states none).

## 10. What the study can reuse
- As a citation: a published figure for the power cost of band-limited constant envelope at 4 users (about 3 dB, 40 antennas, about 1 bpcu, 40% excess 30 dB-bandwidth), to be placed next to the output-power gain in claim D. Cite the full text, not this record, once obtained.
- A possible extra test case: rate-only corner, 40 antennas, 4 users, same rate, power needed with and without constant envelope. Channel model must be taken from the paper.
- The distinction between continuous-time and symbol-rate constant envelope, which matters for the study's step from 2.4 dB to about 2.0 dB after pulse shaping.

## 11. Keyword scans
No full-text scan was possible. Scan of the abstract only, case-insensitive substring count: sensing 0, radar 0, ISAC 0, satellite 0, back-off 0, backoff 0, ACLR 0, leakage 0, out-of-band 0, distortion 0, Rapp 0, saturat 0, clip 0, Gaussian 0, bound 0, covariance 0, fading 0; envelope 2, bandwidth 2, nonlinear 1. These counts support no "does not" statement about the paper.
- Reference titles resolved through Crossref (8 of 10 entries have a title there or in the reference entry; the two not resolved are 10.1007/978-1-4899-2031-7 and 10.1109/GLOCOM.2004.1377983). They include "Coherent and Noncoherent Detection CPFSK" and "Symmetric information rate for continuous phase channel and BLAST architecture with CPM MIMO system", which hints at continuous-phase modulation as background, and "Constant-Envelope Multi-User Precoding for Frequency-Selective Massive MIMO Systems" and "PAR-Aware Large-Scale Multi-User MIMO-OFDM Downlink". Inference from titles only.
- Second-hand caution: arXiv 1612.04016v2, Sec. I, cites this paper as [6] within the group [3]-[8] and says "these works guarantee the CE property only at the discrete symbol time". That disagrees with this paper's title ("continuous-time"). Do not adopt that sentence for this paper without checking the full text.

## 12. To obtain through a library
C. Mollén, E. G. Larsson, "Multiuser MIMO precoding with per-antenna continuous-time constant-envelope constraints", IEEE SPAWC 2015, pp. 261-265, DOI 10.1109/spawc.2015.7227040; or the free submitted version in DiVA, urn:nbn:se:liu:diva-120251. Check first: definition of the 30 dB-bandwidth, baseline behind the 3 dB, amplifier model or back-off if any, channel model, rate per user or sum.
