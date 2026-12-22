# Reading record: tvt2026satisac

**READ LEVEL: ABSTRACT ONLY. The full text was not accessible. Nothing below about constraints, amplifier or numbers is established beyond the abstract. Do not cite this record for a "does not" statement about the paper.**

## 1. Citation as verified
Y. Zhang, Y. Gang, T. Mao, R. Liu, M. Hua, Q. Wu, "LEO Satellite-Enabled ISAC: Bistatic Framework and Beamforming Design," IEEE Transactions on Vehicular Technology, vol. 75, no. 9, pp. 20104-20119 (16 pages), Sept. 2026 (Crossref record created 21 Apr. 2026), doi 10.1109/TVT.2026.3686270. arXiv number: none found.

Verified on 2026-12-22 through Crossref (/works/10.1109/TVT.2026.3686270: title, six authors, volume, issue, pages, 55 references) and OpenAlex (W7155053702; same data).

Conference paper by two of the authors, ref. [1] of the journal paper: Y. Gang, Y. Zhang, "Beamforming Design for LEO Satellite-Enabled Bistatic ISAC System," IEEE PIMRC 2025, pp. 1-6, doi 10.1109/PIMRC62392.2025.11275359 (Crossref). That the journal paper extends it is an inference from the abstracts; it was not confirmed in the text.

## 2. What was read
- Read level: abstract. Source: OpenAlex abstract of the journal paper (Crossref has none), whole. Also the OpenAlex abstract of the PIMRC paper. Local copy: papers/tvt2026satisac/abstracts.txt.
- Not read: the whole body of both papers (system model, constraints, algorithms, figures, tables, conclusion).
- Search for a full text: OpenAlex lists one location only, the publisher, for each paper; is_oa false, oa_status closed, any_repository_has_fulltext false. arXiv API queries: exact title phrase (0 results); author Zhang Yuexia with "satellite" (0); author Gang Yuanshuo (6, none is this work); author Mao Tianqi with "LEO" (1, a different paper, 2207.11896); author Liu Ruiqi with "LEO" and bistatic (0); LEO + bistatic + "penalty dual decomposition" (0); title LEO + ISAC + beamforming with bistatic (0); title satellite + bistatic + beamforming (0). One web search by exact title: no copy found.
- Not to be confused with arXiv 2407.08923 (Park et al., "A Bistatic ISAC Framework for LEO Satellite Systems: A Rate-Splitting Approach", IEEE TAES 2025), a different work; it has the DOI of ref. [22] in the Crossref reference list.

## 3. System model (from the abstract only)
- LEO satellite transmits for communication and sensing; a terrestrial gateway receives the echoes (bistatic); airborne target; ground users.
- Channel knowledge: "statistical channel state information".
- Two transmit architectures: hybrid beamformer (HBF) with a unit-modulus constraint, and fully digital beamformer (FDBF).
- Sensing: two-dimensional angle-of-arrival estimation.
- Not stated in the abstract: array size, number of users and streams, carrier, orbit height, waveform, single carrier or OFDM, block or symbol level.
- Note: "unit-modulus constraint" is attached to the hybrid beamformer, where it normally means the analogue phase shifters. It is not evidence of a constant-envelope transmit signal.

## 4. Constraints and hardware
- Power constraint: NOT STATED in the abstract (the word "power" does not occur). Total or per element: unknown.
- Amplifier model: not stated. Back-off: not stated. Emission or adjacent-channel constraint: not stated. DC power or efficiency model: not stated.
- The only hardware statements: "limited onboard payloads", the unit-modulus constraint of the HBF, and fewer radio-frequency chains for the HBF.

## 5. Metrics and design method (from the abstract)
- Communication: achievable rate expression based on statistical channel state information; enters as "communication constraints". (PIMRC abstract: an "upper bound of the achievable communication rate".)
- Sensing: Cramer-Rao bound (CRB) for two-dimensional angle of arrival; it is the objective (minimised). It is not illumination power.
- Distortion: not mentioned in either metric in the abstract.
- HBF: penalty dual decomposition with a two-layer iterative algorithm; no guarantee stated in the abstract.
- FDBF: "a globally optimal solution is derived using the semidefinite relaxation technique, and a closed-form solution is obtained to reduce computational complexity". (PIMRC abstract: "a closed-form rank-one solution is constructed to satisfy the rank constraint".) What the closed form covers cannot be told from the abstract.

## 6. Baselines and main results
- Baselines named in the abstract: monostatic framework; HBF against FDBF.
- Results are qualitative: bistatic "significantly improves CRB performance"; HBF "approaches the performance of the FDBF design while requiring fewer radio frequency chains". No number is given in the abstract; figures and tables were not seen.

## 7. Claim by claim
"None" means: no overlap visible in the abstract. It is provisional until the full text is read.

| Claim | Level | Why |
|---|---|---|
| A model | none (provisional) | Same setting (LEO satellite ISAC, multi-user downlink beamforming), but the abstract mentions no amplifier, no leakage requirement and no constant-envelope signal. |
| B bound | none (provisional) | The abstract claims global optimality for its own CRB problem by semidefinite relaxation, not a bound on distortion-aware design. |
| C distortion-aware gain | none (provisional) | No distortion-aware or back-off comparison is mentioned. |
| D constant-envelope advantage | none (provisional) | No constant-envelope transmission is mentioned; "unit-modulus" refers to the hybrid beamformer. |
| E clipping | none (provisional) | Clipping and crest-factor reduction are not mentioned. |
| F DC power | none (provisional) | DC power and efficiency are not mentioned. |
| G per-element loss | none (provisional) | The power constraint is not stated and no per-element against total-power comparison is mentioned. |
| H measurement | none (provisional) | The abstract mentions simulation only: "Simulation results demonstrate that". |

## 8. Answers to the specific questions
1. Power constraint: not determinable from the abstract.
2. Amplifier model: none mentioned in the abstract; the body was not checked.
3. Emission or back-off rule: none mentioned in the abstract; the body was not checked.
4. Sensing metric: CRB of two-dimensional angle-of-arrival estimation, received at a terrestrial gateway (abstract).
5. Claims A to F: the abstract shows none of them: no bound on the gain of distortion-aware design, no emission-derived drive limit, no comparison of constant envelope with backed-off or clipped linear transmission. Not confirmed on the full text.

## 9. What the authors leave open
Not available: the abstract states no limitation or future work, and the conclusion was not read.

## 10. What the study can reuse
- As related work only: an example of LEO satellite ISAC beamforming that minimises a CRB under communication constraints, with a bistatic gateway receiver. Safe wording: "Zhang et al. (2026) minimise the CRB of two-dimensional angle estimation in a bistatic LEO ISAC system for hybrid and fully digital beamformers."
- The bistatic receiver on the ground is a setting in which the study must justify its assumption that the sensing receiver knows the transmit signal including distortion. This remark is the reader's, not the paper's.
- No parameter value or benchmark can be taken before the full text is read.

**To obtain through a library:** the article in section 1 (IEEE Xplore, DOI 10.1109/TVT.2026.3686270). Check there: (a) power constraint and its equation number; (b) any amplifier, peak-to-average, back-off or emission text; (c) definition of the rate and whether it is an upper bound; (d) what the closed-form FDBF solution covers; (e) simulation table (array, height, carrier, power); (f) future work. If unavailable, the PIMRC 2025 paper (DOI 10.1109/PIMRC62392.2025.11275359) also needs library access.

## 11. Keyword scans
Scope: title + ABSTRACT only (case-insensitive substring counts). These are not full-text scans and support no "does not" statement about the paper. "rate" also matches inside other words.

| Term | TVT 2026 abstract | PIMRC 2025 abstract |
|---|---|---|
| power | 0 | 0 |
| amplifier | 0 | 0 |
| nonlinear | 0 | 0 |
| non-linear | 0 | 0 |
| distortion | 0 | 0 |
| back-off | 0 | 0 |
| backoff | 0 | 0 |
| saturat | 0 | 0 |
| Rapp | 0 | 0 |
| clipping | 0 | 0 |
| crest | 0 | 0 |
| PAPR | 0 | 0 |
| peak-to-average | 0 | 0 |
| leakage | 0 | 0 |
| ACLR | 0 | 0 |
| adjacent | 0 | 0 |
| out-of-band | 0 | 0 |
| emission | 0 | 0 |
| constant envelope | 0 | 0 |
| constant-envelope | 0 | 0 |
| constant modulus | 0 | 0 |
| unit-modulus | 1 | 0 |
| per-antenna | 0 | 0 |
| SINDR | 0 | 0 |
| SINR | 0 | 0 |
| illumination | 0 | 0 |
| beampattern | 0 | 0 |
| CRB | 3 | 2 |
| achievable | 1 | 1 |
| rate | 4 | 3 |
| efficiency | 0 | 0 |
| DC  | 0 | 0 |
| globally optimal | 1 | 0 |
| closed-form | 1 | 1 |
| dual | 1 | 0 |
| bound | 1 | 2 |
| OFDM | 0 | 0 |
| array | 0 | 0 |
| users | 1 | 0 |
| radio frequency chains | 1 | 0 |
