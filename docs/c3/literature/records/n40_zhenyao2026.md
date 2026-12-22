# n40_zhenyao2026 - reading record (ABSTRACT ONLY; no full text accessible)

## 1. Citation as verified
Zhenyao He, Wei Xu, Zhaohui Yang, Chongwen Huang, Jianfeng Wang, Chau Yuen, "Beamforming Optimization for Multiuser and Multi-Target ISAC With Transceiver Hardware Impairments", IEEE Transactions on Wireless Communications, vol. 25, pp. 10824-10840 (17 pages), 2026. DOI 10.1109/twc.2026.3655924. IEEE Xplore document 11367260. 53 references. arXiv number: none found.
Verified through Crossref (live, HTTP 200 on a retry after HTTP 429; authors, title, volume, pages, DOI) and OpenAlex W7125970976 (title, DOI, volume, pages, abstract).

## 2. What was read
Read level: **abstract**. Source: abstract in the OpenAlex record (abstract_inverted_index, 235 words), saved in papers/n40_zhenyao2026/abstract.txt. Crossref holds no abstract. Nothing of the body, equations, figures, tables or conclusions was read.
Search for full text:
- arXiv API: author query for the first author (17 hits, none is this paper); title words; abstract words "hardware impairments" + "matched filter" + "beampattern gain"; second author + "hardware impairments" + sensing: no match.
- OpenAlex: oa_status "closed", is_oa false. A second location is listed: repository record of Nanyang Technological University, https://hdl.handle.net/10356/211451 (version "submittedVersion", is_oa false, no PDF link). Its host is not reachable under the rules of this session; it was not tried.
- Web search (discovery only): no other copy seen.

To obtain through a library: the IEEE article by title and DOI above, or the DR-NTU repository record 10356/211451, which may hold an author manuscript (now or after an embargo; not verified).

## 3. System model (abstract only)
Multiuser, multi-target ISAC; "non-ideal hardware at both the base station (BS) and the users"; the BS has transmit and receive beamforming (sensing receiver at the BS). Single-target special case, then general multi-target case. Array type and size, channel, number of users and streams, carrier scheme: not in the abstract, unknown.

## 4. Constraints and hardware (abstract only)
- Power constraint: "transmit power limit". Total or per antenna, equality or inequality: unknown.
- Impairment model: "general additive Gaussian distortions caused by transceiver hardware impairments"; an extension to "cases involving more realistic hardware impairments" whose model the abstract does not name. No amplifier law is named in the abstract.
- Back-off, emission or adjacent-channel constraint, DC power model: no mention in the abstract; unknown for the full text.

## 5. Metrics and design method (abstract only)
- Sensing metric: minimum over targets of the radar output SINR, maximised.
- Communication: "multiuser communication requirements" as constraints; exact metric unknown.
- Distortion: enters as additive Gaussian distortion. Whether transmit distortion reflected by the target counts as useful or as interference: unknown.
- Method: single target: an optimal solution, with the proof that a matched-filter receiver and a transmit beamforming from the beampattern-gain-maximisation criterion are optimal, "which follow the same strategies as an ideal scenario with perfect hardware". Multi-target: closed-form optimal receive beamforming, substitution, iterative algorithm for the transmit beamforming (guarantee of the iterative algorithm not stated in the abstract).

## 6. Baselines and numerical results
Only: "notable advantages compared to existing approaches through simulation results". No numbers, no baseline named. Unknown.

## 7. Claim by claim (provisional; judged on the abstract only)
"none" below means "nothing in the abstract"; it is NOT a finding about the full text.
- **A: none (provisional).** The abstract has impairment-aware ISAC beamforming, but names no saturating amplifier, no constant-envelope transmission and no leakage requirement.
- **B: none (provisional).** The abstract states an optimality result for one target. It states no bound on the gain of distortion-aware design, no per-element output-power argument and no dual certificate. The proof itself must be checked in the full text.
- **C: partial.** Structural counterpart: with one target and additive Gaussian distortion, the optimal transmit criterion equals that of ideal hardware. Different from C: distortion model (additive Gaussian, not a saturating amplifier with chosen back-off), metric (radar output SINR), no emission limit in the abstract. Also, the same criterion does not by itself mean the same beamformer: if the users' constraints contain the distortion terms, the solution can still depend on the hardware (reader's inference, not a statement of the paper). And for several targets the abstract announces a dedicated algorithm with advantages over existing approaches, so it does not state "no gain from awareness" in general.
  Quote (abstract): "a matched filter (MF) radar receiver and a transmit beamforming determined through beampattern gain maximization criterion are optimal, which follow the same strategies as an ideal scenario with perfect hardware"
- **D: none (provisional).** Nothing on constant envelope or permitted output power in the abstract.
- **E: none (provisional).** Nothing on clipping or crest-factor reduction in the abstract.
- **F: none (provisional).** Nothing on DC power in the abstract.
- **G: none (provisional).** Only "transmit power limit"; no per-element against total comparison in the abstract.
- **H: none (provisional).** Evaluation by "simulation results"; no measurement mentioned in the abstract.

## 8. Answers to the specific questions
- Power constraint: "transmit power limit" (abstract); form unknown.
- Amplifier model: none named in the abstract; "general additive Gaussian distortions", plus an unspecified "more realistic" extension. The extension is the part most likely to matter (it could contain an amplifier nonlinearity); unknown until read.
- Emission or back-off rule: not mentioned in the abstract; unknown for the full text.
- Sensing metric: minimum radar output SINR over the targets (abstract). Beampattern gain, close to the study's illumination, appears as the optimal transmit criterion for one target.
- Bound on the gain of distortion-aware design: not stated in the abstract; the single-target theorem is a related optimality statement (see C).
- Emission-derived drive limit: not in the abstract.
- Constant envelope against backed-off or clipped linear transmission through an amplifier model: not in the abstract.
- Relevance: relevant, not irrelevant. It should be cited as related work for C. The high-risk flag cannot be confirmed or cleared for B and C without the full text.

Check in the full text: (i) distortion covariance and whether it depends on the transmit beamformer per antenna; (ii) whether the users' SINR constraint includes distortion; (iii) whether target-reflected transmit distortion is signal or interference; (iv) form of the power constraint; (v) the "more realistic" impairment model; (vi) comparison with an impairment-unaware design and its numbers.

## 9. What the authors leave open
Unknown (conclusion not read).

## 10. What the study can reuse
- A citation, limited to what the abstract says: for a single target and additive Gaussian distortion, beampattern-gain maximisation remains the optimal transmit criterion. This supports the choice of illumination as a sensing metric only under that model, and only after the theorem's conditions are checked.
- No parameter values or benchmarks available.

## 11. Keyword scans (case-insensitive, ABSTRACT TEXT ONLY, 235 words)
Zero hits: amplifier, saturat, nonlinear, rapp, back-off, backoff, adjacent, leakage, aclr, emission, out-of-band, constant envelope, constant-envelope, constant modulus, clipping, crest, papr, peak-to-average, symbol-level, per-antenna, per-element, bussgang, bound, dual, certificate, semidefinite, efficiency, dc power, consumption, satellite, leo, planar, ofdm, pulse, measurement, software-defined.
Hits: impairment 3, distortion 1, transmit power limit 1, beampattern 1, optimal 3.
These counts support no "does not" statement about the full paper.
