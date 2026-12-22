# sharma2026 - reading record (ABSTRACT ONLY)

WARNING: no full text was accessible. Everything below rests on the title, the abstract and database metadata. Nothing here may be cited as a statement about the body of the letter.

## 1. Citation as verified
P. Sharma, A. Singh, M. K. Shukla, A. Trivedi, O. J. Pandey, "Graph Neural Network-Based Real-Time Hybrid Beamforming for Distortion-Aware Integrated Sensing and Communication," IEEE Wireless Communications Letters, vol. 15, pp. 6218-6222, 2026, doi 10.1109/lwc.2026.3748523. 5 pages (from the page range).
Verified: Crossref record (title, authors, volume, pages; record created 2026-10-29; 15 references) and OpenAlex W7224449097.
arXiv: no version found. Queries on 2026-12-22, 0 hits for this work: exact title; ti:graph+beamforming+distortion; abstract queries (graph neural network + beamforming + nonlinearity + sensing; distortion-aware + sensing + beamforming; graph + Bussgang + beamforming; graph neural + power amplifier); author pairs/topics (Shukla_M and Trivedi_A; Pandey_O with sensing and beamforming).

## 2. What was read
Read level: abstract. Source: OpenAlex abstract (the Crossref record has none), saved as <scratch>/c3read/papers/sharma2026/abstract.txt; the Crossref reference list was also read. OpenAlex: is_oa false, no repository full text, only location is the DOI page. One web search (discovery only) found no other copy.
Not read: the entire letter body (system model, equations, figures, tables, conclusion).

Abstract, verbatim:
> Sixth-generation (6G) integrated sensing and communication (ISAC) requires beamforming that jointly optimizes communication and sensing. Power-amplifier (PA) nonlinearity makes distortion-aware beamforming highly non-convex and computationally demanding. This letter proposes a heterogeneous graph neural network (GNN) for real-time distortion-aware ISAC beamforming, modeling users and the sensing target as graph nodes to capture interference and communication-sensing coupling through attention-based message passing. A maximum-ratio transmission (MRT)-guided residual and multi-SNR unsupervised training improve learning across channel conditions. Using a differentiable Bussgang-based objective, the proposed GNN achieves 96% of the weighted sum-rate (WSR) of the alternating optimization and manifold optimization (AO+MO) benchmark with millisecond-level inference latency.

## 3. System model
Title/abstract: hybrid beamforming; multiple users and one "sensing target", modelled as graph nodes. Number of antennas, RF chains, users and streams, channel, waveform, sensing receiver: UNKNOWN (not in the abstract).
The reference list contains Saleh and Valenzuela, "A Statistical Model for Indoor Multipath Propagation" (ref. 14). This is the indoor MULTIPATH channel paper, not the Saleh amplifier model; it must not be taken as evidence of a Saleh amplifier.

## 4. Constraints and hardware
- Power constraint: UNKNOWN.
- Amplifier model: a "Power-amplifier (PA) nonlinearity" treated through a "differentiable Bussgang-based objective" (abstract). Polynomial order / Rapp / other: UNKNOWN.
- Back-off, emission or adjacent-channel constraint, DC-power model: not mentioned in the abstract; UNKNOWN for the body.

## 5. Metrics and design method
- Metric named in the abstract: weighted sum-rate (WSR). Whether WSR includes a sensing term (for example a sensing rate or mutual information) is UNKNOWN. Sensing metric: UNKNOWN.
- How distortion enters communication and sensing: UNKNOWN beyond "Bussgang-based objective".
- Method: heterogeneous graph neural network, attention-based message passing, maximum-ratio-transmission-guided residual, multi-SNR unsupervised training (abstract). No optimality guarantee is mentioned in the abstract.

## 6. Baselines and results
Only number for performance: 96% of the WSR of an alternating-optimisation plus manifold-optimisation (AO+MO) benchmark, "with millisecond-level inference latency" (abstract). Figures and tables not seen.
Pointer, INFERENCE not fact: ref. 3 is Zhang, Xiu, Yeoh, Liu, Wu et al., "Distortion-Aware Hybrid Beamforming for Integrated Sensing and Communication" (10.1109/LCOMM.2025.3649126; preprint arXiv 2507.14018v1, abstract read only). Its abstract states a rate and sensing-mutual-information objective solved by alternating sub-problems with manifold optimisation, which makes it the probable AO+MO benchmark and a probable source of the system model.

## 7. Claim by claim (provisional; abstract evidence only)
- A: partial. Bussgang-based amplifier-aware linear ISAC beamforming is an ingredient of the study's model. Neither constant-envelope transmission nor a leakage-derived drive limit is mentioned in the abstract. Quote (abstract): "Using a differentiable Bussgang-based objective, the proposed GNN achieves 96% of the weighted sum-rate (WSR) of the alternating optimization and manifold optimization (AO+MO) benchmark"
- B: none found in the abstract; body unverified. The benchmark is another algorithm, not a stated bound.
- C: none found in the abstract; body unverified. The letter is on the topic (distortion-aware beamforming), but the abstract gives no gain over a distortion-unaware design and names no emission limit. A distortion-unaware baseline in the figures is possible and must be checked.
- D: none found in the abstract; body unverified.
- E: none found in the abstract; body unverified.
- F: none found in the abstract; body unverified.
- G: none found in the abstract; body unverified.
- H: none found in the abstract; body unverified (no measurement mentioned).

## 8. Specific questions
- Power constraint, exact amplifier model, emission/back-off rule, sensing metric: cannot be answered; full text needed. Known: amplifier nonlinearity with a Bussgang-based objective.
- Claims A to F: the abstract states no bound on the gain of distortion-aware design, no emission-derived drive limit and no comparison of constant envelope with backed-off or clipped linear transmission. Whether the body contains any of these is unverified.

## 9. Left open by the authors
Unknown; no future work or limitation is stated in the abstract.

## 10. Reusable
- As a citation (at abstract level) that distortion-aware ISAC beamforming with a Bussgang objective is an active topic, with learning-based designs measured against an AO+MO benchmark.
- No parameter value, derivation or test case can be taken before the full text is read.

## 11. Keyword scans
Scope: TITLE AND ABSTRACT ONLY, case-insensitive substring counts. A zero says nothing about the body.
- "bussgang": 1
- "distortion": 3
- "power-amplifier": 1
- "nonlinear": 1
- "hybrid": 1
- "power constraint": 0
- "per-antenna": 0
- "per antenna": 0
- "total power": 0
- "rapp": 0
- "saleh": 0
- "polynomial": 0
- "limiter": 0
- "back-off": 0
- "backoff": 0
- "saturation": 0
- "adjacent": 0
- "aclr": 0
- "leakage": 0
- "out-of-band": 0
- "emission": 0
- "spectral": 0
- "constant envelope": 0
- "constant-envelope": 0
- "constant modulus": 0
- "symbol-level": 0
- "clipping": 0
- "crest": 0
- "papr": 0
- "bound": 0
- "dual": 1 (inside "residual"; not duality)
- "semidefinite": 0
- "satellite": 0
- "efficiency": 0
- "dc power": 0
- "mutual information": 0
- "beampattern": 0
- "illumination": 0
- "cram": 0
- "radar": 0
- "measure": 0
- "ofdm": 0
- "sum-rate": 1
- "96%": 1

## To obtain through a library
IEEE Wireless Communications Letters, vol. 15, pp. 6218-6222, 2026, doi 10.1109/lwc.2026.3748523 (IEEE Xplore document 11763625). Check: power constraint equation, amplifier model and its parameters, back-off or input power, sensing term in the objective, any distortion-unaware baseline and the gain over it.
