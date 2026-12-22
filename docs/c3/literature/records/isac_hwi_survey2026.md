# Reading record: isac_hwi_survey2026

**READ LEVEL: ABSTRACT ONLY. The full text was not accessible. Nothing below may be cited as a statement about the body of the survey.**

## 1. Citation as verified
B. Li, J. Yang, L. Liang, H. Zhang, Y. Huang, T. Du, Y. Li, H. Que, S. Jin, G. Y. Li, "Hardware Impairments in ISAC Systems: A Comprehensive Survey," IEEE Communications Surveys & Tutorials, vol. 28, pp. 7315-7353 (39 pages), 2026. DOI 10.1109/comst.2026.3733082. IEEE Xplore document 11687746. No arXiv version found.
- Verified on 2026-12-22 by Crossref (HTTP 200; title, ten authors, volume, pages, 220 references) and OpenAlex W7212295116 (same authors, volume, pages; abstract).
- "Que" is Hang Que (Southeast University).

## 2. What was read
- Read: the abstract (OpenAlex) and the titles behind the Crossref reference list. NOT read: every section, table, figure and equation of the paper.
- Access attempts: OpenAlex gives oa_status "closed", one location (the DOI), no repository full text. arXiv API: title phrase "Hardware Impairments in ISAC Systems" 0 hits; ti:hardware+impairments+survey 0 hits; ti:hardware+impairments+ISAC 4 hits, all other works; ti:impairments+integrated+sensing 1 hit, another work; author queries (Li_Bingqing + sensing; Yang_Jie + Liang_Le + Jin_Shi) 0 hits; abstract phrases "hardware impairments" + "EM entities" 0 hits, and "hardware impairments" + ISAC + overview 1 hit, another work. One WebSearch by exact title: no copy reported (discovery only).
- To obtain through a library: the published PDF, title, venue and DOI as in section 1.

### Reference-list evidence (weaker than reading; shows what is cited, not what is said)
Reference numbers are positions in the Crossref list (keys ref1-ref220). Of 220 entries, 216 have a title (from OpenAlex/Crossref by DOI, or in the Crossref entry). Refs 42, 43 and 210 have only a 3GPP document name (NR repeater; network-controlled repeaters; 6G Radio RAN1 study). Ref 69 (10.1109/TCOMM.2020.3001125) could not be resolved.
- Amplifier entries closest to the study: [102] Robustness of ISAC Waveforms to Power Amplifier Distortion; [125] Hardware Distortion Aware Precoding for ISAC Systems (has its own record, salman2025.md); [44] Network-Controlled Repeaters under Power Amplifier Non-Linearities; [59] Bussgang 1952; [63] Modelling of nonlinear power amplifiers (2004); [82] clipping distortion in multicarrier systems; [187] joint PAPR reduction and predistortion for OFDM.
- Predistortion and behavioural modelling: [100], [172]-[179], [181]-[184], [186]; [185] DPD for massive MIMO.
- Constant envelope: [164] Quantized Constant-Envelope Waveform Design for Massive MIMO DFRC Systems (the title concerns quantised signals; whether an amplifier is modelled was not checked).
- One-bit/low-resolution DAC ISAC: [75], [77], [85], [163], [167].
- Overview papers: [28] Cross-Layer ISAC: A Joint Industrial and Academic Perspective; [35] Multicarrier ISAC under nonidealities; [17] RF Front-End Challenges for Joint Communication and Radar Sensing.
- 3GPP base-station and user-equipment radio and conformance specifications are cited: [197]-[203].

## 3. System model
Not accessible. The abstract covers "transceivers and EM entities within ISAC systems"; it is a survey, so no single system model is stated there.

## 4. Constraints and hardware
Not accessible: power constraint, amplifier models, back-off, emission constraint, efficiency model. The abstract states only "non-ideal radio-frequency components" and "commonly used models for characterization".

## 5. Metrics and design method
Not accessible. The abstract states that effects on communication and on sensing are compared, and that "signal-processing-based compensation and utilization approaches" are reviewed.

## 6. Baselines and numerical results
None in the abstract; the body was not accessible.

## 7. Claim by claim
"None" here means NO OVERLAP EVIDENCED IN THE ABSTRACT. It does not mean the survey was found not to contain the claim.
- A: partial. The survey reviews impairment models and compares both functions; a common linear/constant-envelope model or an emission-derived drive limit is not mentioned in the abstract. Quote (abstract): "We further compare their effects on communication and sensing performance, highlighting the similarities, differences, and resulting trade-offs between the two functions."
- B: none evidenced; not assessable.
- C: none evidenced; not assessable. The survey cites distortion-aware ISAC precoding [125], so its discussion of that work must be checked.
- D: none evidenced; not assessable. Check the text around [102] and [164].
- E: none evidenced; not assessable. Check the text around [82] and [187].
- F: none evidenced; not assessable.
- G: none evidenced; not assessable.
- H: none evidenced; not assessable.

## 8. Specific questions
1. Satellite ISAC design with amplifier non-linearity: UNANSWERED. Abstract: no mention. Titles: zero hits for satellite, LEO, non-terrestrial, NTN; a satellite work with an uninformative title, or discussion without a citation, is not excluded.
2. Constant envelope against linear through an amplifier: UNANSWERED. Abstract: no mention. Candidates by title: [102], [164].
3. Emission-derived drive limit: UNANSWERED. Abstract: no mention. Titles: zero hits for leakage, ACLR, emission, out-of-band, 38.108. The cited 3GPP radio specifications [197]-[203] may bring emission limits into the standards section.
4. Bound on distortion-aware gain: UNANSWERED. Abstract: no mention. Eight titles matched bound/Cram/limit; judged by title they concern estimation or localisation bounds, massive-MIMO capacity limits, and one Wi-Fi sensing range paper.
5. Open problems about power amplifiers, verbatim: UNAVAILABLE. The abstract says only: "Finally, we discuss open challenges and emerging opportunities in addressing HWIs for ISAC systems, providing a roadmap for future research."

## 9. What the authors leave open
Not accessible (see question 5).

## 10. What the study can reuse
- Only as a pointer: a 2026 survey of hardware impairments in ISAC exists and, by its abstract, treats models, joint effects, compensation, standards and guidelines.
- Reading leads: [102], [125], [164], [44], [28], [35].
- On obtaining the PDF, read first: the amplifier subsection, the standardisation section, the design guidelines, the open challenges.

## 11. Keyword scans
No full text, so NO full-text scan was possible and no "does not" statement about the survey is supported.
Scan A, abstract (read in full): satellite, amplifier, constant envelope, leakage/emission, back-off, precoding, bound: 0 each.
Scan B, 216 reference titles, case-insensitive:
- satellite|LEO|non-terrestrial|NTN: 0
- amplif|PAPR|peak-to-average|predistort|nonlinear|non-linear|distort: 23
- constant envelope|constant modulus|unimodular: 1 [164]
- leakage|ACLR|emission|out-of-band: 0
- bound|Cram|limit: 8
- back-off: 0
- symbol-level: 0
- clipping|crest: 1 [82]
- 38.108: 0
