# lukito2025 - reading record

**STATUS: ABSTRACT ONLY. The full text was not accessible. Nothing below about equations, constraints, simulation set-up or numbers of the paper has been read; all such fields are "not determined".**

## 1. Citation as verified
W. D. Lukito, W. Xiang, C. Liu, P. Lai, P. Cheng, G. Mao, "Learning to Design Transceiver for Integrated Sensing and Communications: A Satellite Communications Perspective", IEEE Transactions on Wireless Communications, vol. 24, no. 9, pp. 7409-7423, Sept. 2025. DOI 10.1109/twc.2025.3560619. 15 pages (from the page range).
- Verified: Crossref record of the DOI (authors, title, venue, volume, issue, pages, date); OpenAlex W4409641057 agrees (52 indexed references).
- arXiv: no version found. arXiv API queries: ti:"Learning to Design Transceiver" (0 results); all:"Satellite Communications Perspective" (0); ti:transceiver AND ti:sensing AND ti:satellite (0); au:"Xiang W" AND abs:satellite AND abs:"integrated sensing" (0); au:Lukito (7, none this work). One web search also gave no arXiv copy.
- OpenAlex: oa_status "closed", one location (doi.org, publisher), no repository full text.

## 2. What was read
- Read level: **abstract**. Source: OpenAlex abstract, rebuilt from its inverted index (<scratch>/c3read/papers/lukito2025/abstract.txt). Crossref holds no abstract.
- Also seen: titles of the 52 references indexed by OpenAlex; short mentions of the work in two arXiv papers (arXiv 2509.25937 ref. [144]; arXiv 2602.20908 ref. [21]). These were keyword-located passages, not readings of those papers.
- Not read: the whole body of the paper (all sections, equations, figures, tables).
- To obtain through a library (IEEE Xplore): title, venue and DOI as in section 1.

## 3. System model
From the abstract: "satellite-based ISAC (S-ISAC) systems"; joint design of transmit waveform and receive filter; "predictive" design from historical channel data, without channel estimation.
Not determined: array type and size, channel model, orbit, frequency, number of users and streams, sensing geometry and target model, block-level or symbol-level design, single carrier or OFDM. (The word "waveform" does not settle whether the design is symbol-level.)

## 4. Constraints and hardware
Not determined for every item: power constraint (total / per antenna / equality or inequality), amplifier model, back-off, emission or adjacent-channel constraint, DC power model. The abstract mentions none of them (section 11).
Context only, not evidence for the paper's own constraint: its reference list includes "Symbol-level precoding with per-antenna power constraints for the multi-beam satellite downlink" (2016), "Constant Modulus Waveform Design for RIS-Aided ISAC System" (2024), "Spectrally Constrained MIMO Radar Waveform Design Based on Mutual Information" (2018), "Message Passing-Aided Joint Data Detection and Estimation of Nonlinear Satellite Channels" (2022) and "Penalty functions" (2004). These are reasons to check the constraint section when the paper is obtained.

## 5. Metrics and design method
- Metrics named in the abstract: "communications and sensing rates". The sensing metric is therefore a sensing rate; its formula is not determined. It is not named as illumination power.
- Trade-off: "a versatile weighting mechanism is designed to allow flexible prioritization between communications and sensing" (abstract).
- Method: data-driven deep learning, "predictive optimization network (PONet), leveraging convolutional layers and a Transformer encoder" (abstract).
- Distortion in the metrics: not determined; not mentioned in the abstract. Guarantees or bounds: not determined; not mentioned in the abstract.

## 6. Baselines and numerical results
Not determined. The abstract gives no number and names no baseline ("Numerical results demonstrate the effectiveness of the proposed PONet in terms of communications and sensing rates").

## 7. Claim by claim
**All levels are provisional: "none" means "nothing in the abstract", not "verified absent in the paper".**

| Claim | Level (abstract only) | Why |
|---|---|---|
| A model | none | Same broad setting (transmit design for satellite ISAC), but the abstract mentions no amplifier, drive limit or leakage. |
| B bound | none | A learned design; no bound or certificate mentioned. |
| C finding | none | No amplifier-aware against amplifier-unaware comparison mentioned. |
| D finding | none | No constant-envelope signal mentioned. |
| E finding | none | No clipping or crest-factor reduction mentioned. |
| F finding | none | No DC power or efficiency mentioned. |
| G baseline | none | No per-element against total power comparison mentioned. |
| H experiment | none | "Numerical results" only; no measurement mentioned. |

## 8. Specific questions
- Which power constraint? **Not determined** (body not accessible; "power" has zero hits in the abstract).
- Which amplifier model? **Not determined**; none mentioned in the abstract.
- Which emission or back-off rule? **Not determined**; none mentioned in the abstract.
- Which sensing metric? A **sensing rate** (abstract); definition not determined.
- Claims A to F, including a bound on the gain of distortion-aware design, an emission-derived drive limit, or a comparison of constant envelope with backed-off or clipped linear transmission through an amplifier model? The abstract shows none of these. The full paper has not been checked, so the study must not state that the paper lacks them.

## 9. What the authors leave open
Not determined (conclusion not accessible). The abstract states no limitation or future work.

## 10. Reusable for the study
- Citation as related work on satellite ISAC transmit-waveform and receive-filter design with a weighted communication/sensing-rate trade-off, restricted to what the abstract says.
- No parameter value, benchmark, derivation or test case can be taken from the abstract.
- Second-hand description (arXiv 2509.25937, text on ref. [144]): "a learning-assisted transceiver that jointly optimizes the transmit waveform and receive filter without explicit channel estimation". It agrees with the abstract and adds nothing on constraints.

## 11. Keyword scans
Scope: **abstract only** (case-insensitive substring counts). No full-text scan was possible, so no "does not" statement about the paper is supported.
183 words
amplif=0; nonlinear=0; non-linear=0; distort=0; saturat=0; rapp=0; saleh=0; bussgang=0; back-off=0; backoff=0; leakage=0; aclr=0; emission=0; out-of-band=0; constant=0; envelope=0; modulus=0; papr=0; peak=0; clip=0; crest=0; power=0; per-antenna=0; per-element=0; efficien=0; bound=0; dual=1; semidefinite=0; illuminat=0; beampattern=0; mutual information=0; sinr=0; rate=3; symbol=0; ofdm=0; leo=0; geo=0; measure=0; experiment=0; waveform=3; receive filter=3; satellite=2;
