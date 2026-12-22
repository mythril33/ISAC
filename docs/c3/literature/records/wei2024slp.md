# wei2024slp - reading record (ABSTRACT ONLY)

**Warning: the full text was not read. Everything below rests on the abstract and database records. No absence statement here applies to the paper itself.**

## 1. Citation as verified
Guorui Wei, Ang Li, Christos Masouros, "Exploiting Power Amplifier Nonlinearities Through Symbol-Level Interference Exploitation Precoding in the MU-MIMO Downlink", IEEE Transactions on Wireless Communications, vol. 23, no. 8, pp. 8432-8446 (15 pages by the page range), August 2024. DOI 10.1109/TWC.2024.3349772. arXiv number: none found.

Verification: Crossref record of the DOI (title, authors, venue, volume, issue, pages, date); OpenAlex record W4390738591 agrees on title and venue. Crossref carries no abstract; the abstract comes from OpenAlex. Crossref lists 47 references.

arXiv API searches, none of which returned the work: title phrase "Power Amplifier Nonlinearities Through Symbol-Level" (0 results); au:Wei_Guorui (0 results); Li + Masouros + "power amplifier"; "symbol-level precoding" + "power amplifier"; "interference exploitation" + nonlinear + amplifier; "PA-aware" + "symbol-level".

Companion conference paper (also abstract only, OpenAlex; bibliographic data Crossref): Wei, Li, Masouros, "Exploiting Constructive Power Amplifier Nonlinearities through Symbol-Level Precoding", IEEE SPAWC 2023, pp. 41-45, DOI 10.1109/SPAWC53906.2023.10304500.

## 2. What was read
- Read level: **abstract** (OpenAlex abstract of the journal paper and of the SPAWC paper).
- Not read: the whole body - introduction, system model, algorithms, simulations, conclusion. No equation, figure or table was seen.
- Full text exists as open access in the UCL Discovery repository (listed by OpenAlex), a host outside the permitted list, so it was not requested:
  https://discovery.ucl.ac.uk/10186029/1/Exploiting_Power_Amplifier_Nonlinearities_through_Symbol-Level_Interference_Exploitation_Precoding_in_the_MU-MIMO_Downlink.pdf
  SPAWC version: https://discovery.ucl.ac.uk/10185482/1/20230821paper%28Guorui_Wei%29.pdf
- Two citing works on arXiv (2309.00289v1, 2507.14018v1) were keyword-searched for a second-hand description ("symbol-level", "interference exploit", "Wei"); these arXiv versions contain no mention of this work. They were not read.

## 3. System model (abstract)
- Multi-user MISO downlink, single-antenna users implied by "MU-MISO". PSK and QAM signalling. Symbol-level precoding (SLP) with constructive interference (CI).
- Array geometry, channel, numbers of antennas and users, single carrier or OFDM, pulse shaping: not stated in the abstract.
- Sensing: not mentioned in the abstract.

## 4. Constraints and hardware (abstract)
- Amplifier model: "memoryless polynomial model of nonlinear PAs". Order, coefficients, origin of coefficients, AM/PM: not stated in the abstract.
- Power constraint: the abstract only says SINR is enhanced "without investing additional transmit signal power". Total or per antenna, equality or inequality, at amplifier input or output: UNKNOWN.
- Back-off, emission or adjacent-channel limit, DC power or efficiency model: not mentioned in the abstract; UNKNOWN for the paper.

## 5. Metrics and design method (abstract)
- Communication: SINR enhancement as design aim; error rate as the reported metric. Sensing metric: none mentioned.
- Distortion enters as a component to be exploited in the CI sense ("to allow the PA nonlinearities in the constructive interference (CI) exploitation").
- Method: non-convex problem; auxiliary variables; alternating optimisation; approximations to semidefinite programmes, semidefinite relaxation "to obtain feasible solutions"; plus a separate low-complexity algorithm. The abstract states no optimality or convergence guarantee.

## 6. Baselines and numerical results
Abstract only: "Numerical results verify the superiority of our proposed PA-aware SLP approach in the presence of nonlinear PAs in the MU-MISO downlink in terms of the error-rate performance over the state-of-the-art." No numbers. The baselines are not named in the abstract.

## 7. Claim by claim (PROVISIONAL, abstract only)
"none" means: nothing in the abstract touches the claim. It does not mean that the paper lacks it.

- **A - partial.** Precoding through a nonlinear amplifier model at symbol level is a related ingredient; the abstract mentions neither sensing, nor constant envelope, nor a leakage-derived drive limit. Quote (abstract): "We consider the memoryless polynomial model of nonlinear PAs, which is incorporated into the symbol-level precoding (SLP) design".
- **B - none.** No performance bound mentioned.
- **C - partial, as contrast.** Reports a gain in error rate from putting the amplifier model in the optimisation, but for SLP, not for a linear precoder, and with no emission limit mentioned. It is not a contradiction of C (different scheme and metric), but C must be worded as limited to linear precoding of Gaussian streams and to illumination. Whether the paper's baselines use an optimised back-off is the decisive point and is unknown. Quote (abstract): "Numerical results verify the superiority of our proposed PA-aware SLP approach in the presence of nonlinear PAs".
- **D - none.** Constant envelope, leakage limit and permitted output power not mentioned.
- **E - none.** Clipping and filtering not mentioned.
- **F - none.** DC power not mentioned.
- **G - none.** Per-element against total power not mentioned.
- **H - none.** Measurement not mentioned.

## 8. Specific questions
1. Amplifier model: memoryless polynomial (abstract). Order and coefficients unknown.
2. Back-off: not answerable; the word is absent from the abstract.
3. Comparison with block-level linear precoding at equal saturation power: not answerable. The abstract claims superiority over an unnamed "state-of-the-art" in error rate.
4. Emission limit: none mentioned in the abstract; not confirmed for the paper.

To check in the full text: power-constraint equation and whether it is before or after the PA; polynomial order and coefficients and validity range; how the operating point is chosen for the baselines; whether baselines include zero forcing/linear precoding and PA-unaware SLP; any spectrum or leakage result; oversampling or symbol-rate processing.

## 9. Open points stated by the authors
Not available (conclusion not read).

## 10. Reusable
- Only a citation for "amplifier nonlinearity put into symbol-level precoding and exploited as constructive interference", limited to what the abstract says.
- No parameter value, benchmark or derivation may be taken from this record.

## 11. Keyword scans
Scope: the 198-word journal ABSTRACT, case-insensitive. No full-text scan was possible.
Zero hits: back-off, backoff, saturation, Rapp, Saleh, clip, limiter, adjacent, leakage, ACLR, emission, out-of-band, spectral, filter, pulse, constant envelope, constant-envelope, linear precod, block-level, sensing, radar, satellite, bound, dual, efficiency, DC power, consumption, measure, per-antenna, OFDM.
One hit each: polynomial, transmit signal power, superiority, state-of-the-art.
