# mzhang2026jmw - reading record (ABSTRACT ONLY; full text not reachable)

WARNING: nothing below comes from the body of the paper. Every statement rests on the abstract (OpenAlex record), the Crossref metadata and the reference list. No equation, figure, table or section was seen. Overlap levels are PROVISIONAL.

## 1. Citation as verified
M. Zhang, T. Huang, T. Reissland, T. Maiwald, N. Franchi, R. Weigel, "PA-Aware Partially-Connected Hybrid Beamforming Design for Wideband Integrated Sensing and Communication," IEEE Journal of Microwaves, vol. 6, no. 5, pp. 1285-1298, Sept. 2026, doi 10.1109/jmw.2026.3728101. 14 pages, 33 references, IEEE Xplore document 11683956, licence CC BY 4.0 (gold open access).
Affiliations: Friedrich-Alexander-Universitaet Erlangen-Nuernberg; Wolf Radar GmbH (Reissland).
Verified: Crossref and OpenAlex records for the DOI (2026-12-22). arXiv number: none found.

## 2. What was read
- Read level: abstract. Files: papers/mzhang2026jmw/cr.json (Crossref), oa.json and abstract.txt (OpenAlex abstract).
- Not read: the entire 14-page body.
- Search for a full text: arXiv API by exact title, by "PA-Aware" + beamforming in title, by the authors Mengyu Zhang, Tianzhu Huang, Franchi + Weigel, and by constraint wording: no version of this work. OpenAlex lists only the publisher DOI and DOAJ, neither on a permitted host; any_repository_has_fulltext = false. One web search: no arXiv version returned.
- To obtain: the open-access PDF through the DOI / IEEE Xplore document 11683956 (no subscription should be needed; only this session's network blocks it).

## 3. System model (from title and abstract)
Millimetre-wave ISAC, partially-connected hybrid beamforming, wideband OFDM. Array size, channel, number of users and streams, sensing model: NOT STATED in the abstract. Block level versus symbol level: not stated ("precoder design", "digital precoding domain").
Reference titles include partially connected ISAC hybrid beamforming (ref 4, 5) and outdoor millimetre-wave channel modelling (ref 28).

## 4. Constraints and hardware
- Constraint (abstract, sentence 5): "A soft operating-region constraint, derived from the statistical distribution of the OFDM input power, is introduced to regulate the excitation level of each RF chain." Exact form and equation number: UNKNOWN.
- Total power constraint: not stated in the abstract. The abstract criticises designs that "impose simple transmit power constraints, which do not explicitly regulate the PA's operating region" (sentence 3).
- Amplifier model: "both parameterized PA models and measurement-based PA characteristics" (last sentence). The models are not named. Hint only, from the reference list: Rapp 1991 (ref 30), Saleh 1981 (ref 31), generalized memory polynomial 2006 (ref 32), and a 3-stacked D-band amplifier in 22 nm FDSOI, 2023 (ref 33). That these are the models used is an INFERENCE.
- Back-off: the word does not occur in the abstract; whether it is fixed, swept or optimised is UNKNOWN.
- Emission / adjacent-channel constraint: not mentioned in the abstract; UNKNOWN for the body.
- DC power / efficiency: only "an optimal trade-off between power efficiency and linearity" (sentence 6); model unknown.
- Also: "a lightweight frequency-domain compensation mechanism" for frequency-selective amplitude distortion; no extra RF hardware.

## 5. Metrics and design method
Not stated in the abstract: communication metric, sensing metric, how distortion enters each, solver, guarantees. Known only: precoder design with the PA characteristics incorporated, evaluated by "system-level simulations".

## 6. Baselines and numerical results
The abstract gives no number and names no baseline. Neighbouring works in the reference list: distortion-aware hybrid beamforming for ISAC (ref 24, 10.1109/LCOMM.2025.3649126, arXiv 2507.14018); per-RF-chain power constraints (ref 25, 10.1109/TWC.2022.3142959; ref 26, 10.1109/TVT.2025.3574475); hybrid beamforming with nonlinear amplifiers (ref 20, 10.1109/TWC.2018.2865786). Whether they are simulated baselines is unknown.

## 7. Claim by claim (PROVISIONAL, abstract only)
- A: partial. ISAC precoding with amplifier characteristics and a per-RF-chain drive constraint; the stated origin is the OFDM input-power distribution, not an emission limit, and constant envelope is not mentioned. Quote (abstract, sentence 5): "A soft operating-region constraint, derived from the statistical distribution of the OFDM input power, is introduced to regulate the excitation level of each RF chain."
- B: none visible in the abstract; the body must be checked.
- C: partial. It concerns the same question (is a PA-aware precoder worthwhile in ISAC), and the abstract points the other way by reporting effectiveness; the baseline and its back-off are unknown, so it neither anticipates nor contradicts C. Quote (abstract, last sentence): "demonstrating robust distortion-aware performance under realistic hardware conditions."
- D: none visible in the abstract.
- E: none visible in the abstract.
- F: none visible in the abstract ("power efficiency" is mentioned only in general).
- G: none visible in the abstract.
- H: none visible in the abstract. "Measurement-based PA characteristics" feed a simulation; no measured ratio of permitted output powers is mentioned.

## 8. Specific questions
1. Is the operating-region constraint a per-chain drive cap? Partly answered: it regulates "the excitation level of each RF chain", so it acts per RF chain (not per antenna). It is called "soft"; whether that means a penalty, a probabilistic limit or a hard inequality on mean power is not determinable from the abstract.
2. Which amplifier model? "Parameterized PA models" and "measurement-based PA characteristics"; not named. References to Rapp, Saleh and generalized memory polynomial suggest, but do not show, their use.
3. Is back-off a variable? Not determinable. The word is absent from the abstract; the constraint on excitation controls the operating point in effect.
4. Is the cap derived from an emission or linearity requirement? The abstract states derivation "from the statistical distribution of the OFDM input power", with the aim of "mitigating excessive distortion caused by compression". So: a linearity motive, no emission requirement mentioned. The body must be checked before the thesis says that no emission limit is used.

## 9. What the authors leave open
Not available (conclusion not read).

## 10. Reusable
- A citation for the motivation that simple transmit power constraints do not regulate the amplifier operating region (abstract, sentence 3).
- A contrast case: per-RF-chain drive limit from input-power statistics versus the study's limit from an adjacent-channel leakage requirement (safe only after the full text is checked).
- Pointer: refs 25 and 26 for per-RF-chain power constraints. Related longer work with the same author name in OpenAlex: "From ideal optimization to practical design hybrid beamforming for ISAC systems", thesis, 2026, doi 10.61061/isbn_9783689526344 (closed; that it contains this material is an inference from its abstract, which mentions amplifier nonlinearity).

## 11. Keyword scans
Scope: the ABSTRACT ONLY (abstract.txt, case-insensitive substring). These counts do NOT support any "does not" statement about the paper.
Zero hits: adjacent, ACLR, leakage, emission, spectral mask, out-of-band, back-off, backoff, Rapp, Saleh, polynomial, satellite, LEO, constant envelope, constant-envelope, symbol-level, bound, clipping, crest, DC power, illumination, beampattern, per-antenna.
Hits: distortion 6, efficiency 1, RF chain 1, linearity 1, measurement 1.

To check in the full text: constraint equation and its threshold; PA model and parameters; whether back-off is swept for the baselines; any ACLR / mask / EVM figure; communication and sensing metrics; whether distortion counts in the sensing metric.
