# chukkapalli2025: reading record (ABSTRACT ONLY; full text not accessible)

Nothing below about equations, constraints or numbers comes from the paper body. "Unknown" means unknown, not absent.

## 1. Citation as verified
Sree Harsha Chukkapalli, R. S. Prasobh Sankar, Sundeep Prabhakar Chepuri, "Distortion-Aware Transmit Precoding for Integrated Sensing and Communication Systems," IEEE Wireless Communications Letters, vol. 14, no. 5, pp. 1336-1340 (5 pages), May 2025. DOI 10.1109/LWC.2025.3541966 (IEEE article number 10884782; OpenAlex publication date 2025-02-13).
- Verified through Crossref (title, authors, volume, issue, pages) and OpenAlex (W4407450157), 2026-12-22.
- arXiv: no version found. Exact-title query: 0 results; author query Chukkapalli AND Chepuri: 0 results; further topic queries returned only a different work (2512.02153, Salman, Björnson, Demir, "Hardware Distortion Aware Precoding for ISAC Systems", which has no hit for "chukka" in its text).
- OpenAlex: is_oa = false, one location only (the DOI), any_repository_has_fulltext = false.

## 2. What was read
- Read level: ABSTRACT, as rebuilt from the OpenAlex abstract index (Crossref holds no abstract). Also the reference DOIs in Crossref (12 entries).
- Not read: all sections, equations, figures and tables.
- To obtain through a library: the 5-page letter, DOI above.
- Possible second source, NOT read (seen only as a search summary, host not allowed in this session): a 2025 master's thesis attributed to the same first author, "Distortion-Aware Beamforming for Integrated Sensing and Communication Systems", Indian Institute of Science, etd.iisc.ac.in/handle/2005/8758. The search summary says it covers transmit precoding and joint transmitter-receiver design with residual hardware impairments, and that at equal transmit power the distortion-aware design improves communication "with a slight degradation in sensing performance" (summary wording, not verified). It may contain the letter's derivations; open-access status not checked.

Abstract, full text:
> In this letter, we focus on precoding in integrated sensing and communication (ISAC) systems with residual hardware impairments. Specifically, we design transmit precoders at a dual-function radar communication base station (DFBS) to maximize the useful target illumination power (TIP) while guaranteeing the desired signal-to-interference-distortion-plus-noise ratio for the users and limiting the TIP arising from distortions. The underlying problem is non-convex. We propose convex relaxations to transform the precoder design problem to a semidefinite transmit covariance design problem that can be solved by off-the-shelf solvers. We also present a method to extract the required transmit precoders from the corresponding covariances. Through numerical simulations, we demonstrate that the proposed distortion-aware precoding implemented at the DFBS outperforms the case where the distortion statistics are not considered while precoding at the DFBS.

## 3. System model
- Dual-function radar-communication base station; several users ("the users"); transmit precoding (abstract).
- Unknown: array geometry and size, channel, number of users and of targets, extra sensing streams, single carrier or OFDM, frequency.

## 4. Constraints and hardware
- Hardware: "residual hardware impairments", described through "distortion statistics" (abstract). The abstract names no amplifier law. Inference only: a statistical residual-impairment model is commonly additive Gaussian with variance proportional to the antenna power; whether this letter uses it must be checked.
- Power constraint (total or per antenna, equality or inequality): unknown.
- Back-off, emission or adjacent-channel constraint, DC power: not mentioned in the abstract; unknown for the body.
- There is a constraint that limits the target illumination power arising from distortion (abstract).

## 5. Metrics and design method
- Communication: signal-to-interference-distortion-plus-noise ratio, guaranteed per user; distortion counts as disturbance (abstract).
- Sensing: "useful target illumination power", maximised; the illumination from distortion is kept separate and limited (abstract).
- Method: convex relaxation of a non-convex problem to a semidefinite transmit covariance design, off-the-shelf solver, then extraction of precoders from the covariances (abstract).
- Tightness of the relaxation or any optimality guarantee: not stated in the abstract; unknown.

## 6. Baselines and numerical results
- Baseline: precoding that does not consider the distortion statistics; the abstract says the proposed design "outperforms" it. No number is given. In which metric it outperforms, and whether the baseline back-off or power was optimised, is unknown.

## 7. Claim by claim (from the abstract only; every level is provisional)
- A. PARTIAL. Linear ISAC precoding with a distortion-including user ratio and target illumination power is already here. No constant envelope, amplifier law or leakage-derived drive limit is mentioned in the abstract. The sensing convention is opposite: distortion illumination is limited, not used. Quote: "maximize the useful target illumination power (TIP) while guaranteeing the desired signal-to-interference-distortion-plus-noise ratio for the users and limiting the TIP arising from distortions" (abstract).
- B. NONE visible in the abstract (only a relaxation used for design is mentioned); body unknown.
- C. PARTIAL, and in apparent tension. The same comparison (aware against unaware) is made, with the conclusion that aware is better. Conditions differ or are unknown (statistical impairment, no emission limit mentioned, baseline back-off unknown), so it is neither a contradiction nor a confirmation until the body is read. Quote: "the proposed distortion-aware precoding implemented at the DFBS outperforms the case where the distortion statistics are not considered while precoding at the DFBS" (abstract).
- D. NONE visible in the abstract; body unknown.
- E. NONE visible in the abstract; body unknown.
- F. NONE visible in the abstract; body unknown.
- G. NONE visible in the abstract; body unknown.
- H. NONE: the abstract mentions only "numerical simulations"; body unknown.

## 8. Answers to the specific questions
1. Additive with fixed level, or from an amplifier law; spatially correlated? NOT ANSWERABLE without the full text. The abstract says only "residual hardware impairments" and "distortion statistics"; it names no amplifier law and does not mention spatial correlation.
2. Is the illumination from distortion limited or used? LIMITED. "limiting the TIP arising from distortions" (abstract). The objective is the "useful" illumination, so distortion illumination is not credited there. How the limit is set is unknown.
3. Any per-antenna limit? NOT ANSWERABLE. The abstract states no transmit power constraint at all.

## 9. What the authors leave open
Unknown (body not read; the abstract states no limitation or future work).

## 10. What the study can reuse
- A contrast case for the sensing convention: distortion illumination limited here, counted as useful in the study. The study should justify its convention (receiver knows the transmitted signal) and may report the useful part separately.
- A comparison point for claim C, after the body has been checked for the distortion level, the power constraint and how the unaware baseline is scaled.
- Related work in its reference list on transceiver impairments in ISAC (verified by DOI in Crossref): 10.1109/LWC.2024.3395503 (Dai et al., Joint Radar-Communication Beamforming Considering Both Transceiver Hardware Impairments and Imperfect CSI); 10.1109/WCNC57260.2024.10571197 (He et al., Beamforming Optimization for Multiuser ISAC With Transceiver Hardware Impairments); 10.1109/TVT.2023.3290155 (Wang et al., Transmit Beamforming for MIMO Dual Functional Radar-Communication With IQI).

## 11. Keyword scans
Title and abstract only, case-insensitive; NOT a full-text scan, so no "does not" statement about the paper is supported.
Zero hits: amplifier, rapp, saturat, back-off, backoff, per-antenna, per antenna, antenna, adjacent, leakage, out-of-band, emission, constant, envelope, clipping, satellite, bound, upper, correlat, dc power, efficiency, measure.
Hits: power 1 (in "target illumination power"), covariance 2, residual 1.
