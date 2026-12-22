# n20_christopher2018 - reading record

Verdict in one line: relevant to the emission rule (part of claim A) as context and as a counter-argument the study must answer; it contains none of claims B to F, no sensing and no transmit optimisation.

## 1. Citation as verified
- Christopher Mollén, Erik G. Larsson, Ulf Gustavsson, Thomas Eriksson, Robert W. Heath (Jr.), "Out-of-Band Radiation from Large Antenna Arrays", IEEE Communications Magazine, vol. 56, no. 4, pp. 196-203, April 2018. DOI 10.1109/mcom.2018.1601063. (The key uses the first author's given name; the family name is Mollén.)
- arXiv:1611.01359v2 [cs.IT], updated 5 Apr 2017 (v1: 4 Nov 2016). The PDF has 15 pages (body pp. 2-14, references pp. 14-15).
- Verified through the Crossref record of the DOI (authors, title, volume, issue, pages, date), OpenAlex W2949457549 (same volume, issue, pages) and the arXiv API entry (title, authors, version).

## 2. What was read
- Read level: full, of the arXiv v2 manuscript. Whole extracted text, page 1 to 15, read with the Read tool; PDF pages 2 to 14 also viewed as images (figures).
- Source: <scratch>/c3read/papers/n20_christopher2018/p.pdf and p.txt.
- NOT read: the published IEEE version (8 pages). It is not identical to arXiv v2: the Crossref reference list of the published version contains Pozar, "Microwave Engineering", which is not in the reference list of arXiv v2. Quotes and page numbers below are those of arXiv v2; check them against the published text before quoting the magazine. The source code of ref. [12] was not opened.
- The work has no numbered equations; it is a magazine article.

## 3. System model
- Array: uniform linear array, half-wavelength spacing; 300 antennas (Fig. 2, p. 6), 100 antennas (Figs. 3 and 4, pp. 9-10). Other geometries are only discussed verbally (Sec. 3, pp. 5-7: "have the same basic appearance for any array type").
- Channels: line of sight, static; isotropic scattering, static and mobile (Table 1, p. 5). Fig. 3: IID Rayleigh, delay spread 15 symbol periods. Fig. 4: 20 scatterers.
- Users: 1, 4, 15, 30 (Fig. 2); 1 and 10 (Fig. 3); 3 (Fig. 4). A "victim" receiver in the adjacent band is the third party.
- Precoding: maximum ratio (Fig. 2 caption). Beam powers equal, or inversely proportional to path loss (Fig. 2, bottom).
- Sensing: none. "Radar stations" appear once, as a possible victim (Sec. 1, p. 2).
- Waveform: 20 MHz baud rate, root-raised cosine, roll-off 0.22, "No narrowband assumption is made" (Fig. 2 caption, p. 6). Signals "with Gaussian amplitude distributions and high peak-to-average ratio", said to cover single carrier and OFDM (Sec. 2, p. 4). Block-level linear; no symbol-level design.

## 4. Constraints and hardware
- Power constraint: none is formulated. The radiated power is SET, not constrained: the total array power is scaled so that all users receive the same in-band power as from the single-antenna (SISO) system: P_array = P_SISO/300, /75, /20, /10 for 1, 4, 15, 30 users (Fig. 2). Assumption: "The array gain is therefore assumed to be used to lower the transmit power" (Sec. 2, p. 2).
- Amplifier model: "a third-order polynomial, whose coefficients are fitted to measured data from a class AB amplifier" (Sec. 2, p. 3). Coefficients are not given in the text.
- Back-off: not stated, neither fixed nor swept (back-off/backoff: 0 hits).
- Emission rule: ACLR, defined as in-band power over the power in the stronger of the two adjacent bands, equal bandwidths, allocated band including the excess bandwidth; "When there are multiple antennas, each power is measured as the total power summed over all antennas" (Sec. 1, p. 2). It is thus an ARRAY-SUM conducted ratio, not a per-element one. In the examples the ACLR is an equal operating condition for array and SISO (23 dB in Fig. 2), not a constraint from which a drive level is derived. LTE example: 45 dBc or -13 dBm/MHz, whichever is less stringent (Sec. 6, pp. 11-12).
- Proposals for a rule: relax the ACLR by the in-band array gain when OOB is isotropic (Sec. 6, p. 12); regulate total radiated OOB power relative to in-band power (p. 12); an over-the-air "array ACLR" = in-band power at a served user over OOB power at a reference victim (p. 13).
- DC power/efficiency: no model; "Power efficiency" is mentioned once in the conclusion (p. 14).

## 5. Metrics and design method
- Metrics: received/radiated in-band power and OOB power as a function of angle (Fig. 2) or position (Fig. 4); complementary distribution of OOB power at a victim (Fig. 3); power spectral densities (Fig. 5). No rate or SINDR is computed. In-band distortion at the served users is not evaluated.
- Sensing metric: none.
- Method: analytical tools of its ref. [8] (Mollén et al., ICC 2016) plus numerical illustration; the text gives verbal arguments, no derivations. No optimisation, no optimality guarantee.
- One bound-like statement: "Since the in-band signal is beamformed to maximize its array gain, the OOB radiation can at most obtain the same array gain as the in-band signal" (Sec. 3, p. 7). It bounds OOB array gain, not communication or illumination performance. It relies on beams that maximise the in-band array gain; no proof is given.

## 6. Baselines and main numerical results
- Baseline: omnidirectional SISO transmitter with the same ACLR, delivering the same received in-band power.
- Fig. 2 (300-element ULA, ACLR 23 dB): 1 user, OOB beam towards the user equals the SISO level; 4 users, many OOB lobes, all below SISO; 15 users, much flatter; 30 users, close to flat. With strongly unequal path loss, 4 users look like the 1-user case.
- Fig. 3 (100 antennas, Rayleigh): mean OOB power at the victim about -34.7 dB (1 user), -24.7 dB (10 users), -14.7 dB (SISO) relative to noise (read off the vertical lines, approximate). Probability of 3 dB more than the average is 0.001 for one user (Sec. 4, p. 8).
- Fig. 5: illustration in which the array radiates 20 dB less with a visibly worse ACLR, yet the victim receives little OOB power.
- No comparison between precoders, amplifiers, waveforms or back-off values.

## 7. Claim by claim
- A: PARTIAL. Same ingredients: root-raised-cosine Gaussian precoded signals through a nonlinearity at every antenna with ACLR as emission measure, for a line-of-sight multi-user array. Missing: ISAC, constant-envelope transmission, saturating amplifier, and a drive limit computed from the ACLR. It also argues that a legacy ACLR should not be carried over to arrays unchanged. Quote (Sec. 5, p. 11): "This example shows that the ACLR constraint of SISO systems cannot directly be applied to arrays." Quote (Sec. 1, p. 2): "When there are multiple antennas, each power is measured as the total power summed over all antennas."
- B: NONE. No rate-illumination trade-off, no bound on distortion-aware design; the only "at most" statement concerns OOB array gain (p. 7).
- C: NONE. No precoder is optimised, with or without an amplifier model.
- D: NONE as a result. Low-PAR/constant-envelope precoding is only pointed to (its ref. [9]): "There are low-PAR precoders that produce signals with lower amplitude variations, e.g. [9], to allow for less linear hardware" (Sec. 2, p. 4). No dB value, no comparison.
- E: NONE. "PAR reduction" is named once as a possibility (Sec. 7, p. 14); no clipping or filtering is studied.
- F: NONE. No DC power model.
- G: NONE. No per-antenna power limit, no comparison with a total budget. (The spatial intermodulation remark in Sec. 3, p. 5, concerns distortion directions, not power-limit loss.)
- H: NONE as an experiment. Only a proposal for an over-the-air "array ACLR" set-up (Sec. 6, pp. 12-13) and use of measured class AB data for the polynomial. It describes the conducted ACLR measurement at the antenna reference point as common practice (Sec. 1, p. 2).

## 8. Answers to the specific questions
1. Power constraint: none formulated; total radiated power is scaled for equal received in-band power (Fig. 2, p. 6; Fig. 3, p. 9).
2. Amplifier model: third-order polynomial fitted to measured class AB data (Sec. 2, p. 3).
3. Emission/back-off rule: equal ACLR for array and SISO reference (23 dB in Fig. 2), summed over antennas; no back-off rule. Recommendation to relax the ACLR for arrays.
4. Sensing metric: none.
5. Claims A to F: none is anticipated. No bound on the gain of distortion-aware design; no emission-derived drive limit; no comparison of constant envelope with backed-off or clipped linear transmission.
6. Does it question the study's 24 dB per element? In part, and the study should answer it:
   - The search stage quotes are correct (abstract, p. 1). "24 dB" and "38.108" do not occur (0 hits). The paper addresses terrestrial cellular base stations; satellites appear only in "phased arrays for satellite communication" (ref. [5], p. 3) and as drawings.
   - The relaxation argument assumes that the array gain is used to LOWER the transmit power at a fixed received power (Sec. 2, p. 2). The paper states the opposite case itself: "If the same transmitted power is used as in legacy systems, the OOB constraint cannot necessarily be relaxed as compared to legacy systems" (Sec. 6, p. 13). [Reader's inference:] a study that uses the power permitted by the limit to increase illumination does not reduce power, so the paper's relaxation does not transfer automatically.
   - The paper's ACLR is a ratio of array-summed powers. [Reader's inference:] with identical amplifiers, a 24 dB limit at every element implies at least 24 dB for the sum, but the converse is not true; with unequal element powers a sum rule permits some elements to be driven harder. A per-element rule is therefore sufficient and conservative. If all elements work at the same drive and statistics, both rules coincide. The study should state which reading of the requirement it uses, and, if element powers differ, test the sum rule.
   - Isotropy of OOB radiation: the paper gives a condition, distortion becomes "increasingly isotropic" when the number of spatial intermodulation products exceeds the number of antennas (Sec. 3, p. 5). [Reader's own count, not in the paper:] K = 4 line-of-sight users give at most 4 + 4*6 = 28 distinct third-order directions, below 64 elements, so near-isotropy should not be assumed for the study's 8 x 8 case; higher-order products of a Rapp amplifier add more directions. In Fig. 2 the 4-user pattern is still lobed. This sits uneasily with the paper's own observation (ii) (p. 7) that with multiple users "the OOB radiation can be treated as isotropic".
   - For a constant-envelope signal the paper offers no evidence: it explicitly leaves the spatial behaviour open (p. 4).

## 9. What the authors leave open
- Low-PAR signals: "While there is no reason to believe that the spatial characteristics of the OOB radiation from such signals are any different, this remains to be shown in future research." (Sec. 2, p. 4)
- Victims with large arrays rejecting OOB by directive reception: "This possibility, however, is left for future research." (Sec. 2, p. 3)
- The ACLR requirement "has to be specified in terms of these system parameters or set according to the worst scenario" (Sec. 5, p. 11); no formula is given.
- The conclusion "relies on the assumption that the channel to the victim is uncorrelated to the channel of the served users" (Sec. 7, p. 13).
- In line of sight the safety margin "can be substantial" (Sec. 6, p. 12); not quantified.

## 10. What the study can reuse
- Definition of array ACLR as a ratio of powers summed over antennas (Sec. 1, p. 2), as the reference for a sensitivity case "sum rule against per-element rule".
- The over-the-air "array ACLR" (Sec. 6, pp. 12-13) as an alternative rule to discuss in the limitations section.
- Citable justification for not relaxing: worst-direction argument, observation (i), p. 7, and the equal-transmit-power sentence, p. 13.
- Pulse and signal reference: root-raised cosine, roll-off 0.22, ACLR 23 dB, half-wavelength ULA in line of sight, 4 users (Fig. 2); a test case for radiated OOB patterns. Note 300 elements and a third-order polynomial, whose coefficients would have to come from the code cited as ref. [12] (not reachable here).
- Way of presenting: polar plot of in-band and OOB pattern together. The study could add the radiated adjacent-band pattern of constant envelope and of the linear design; the authors list the low-PAR case as open.
- Condition on the number of spatial intermodulation products against the number of antennas (Sec. 3, p. 5).
- Pointers: ref. [5] Sandrin 1973 (intermodulation directions in active phased arrays), ref. [8] Mollén et al. ICC 2016 (analysis tools), ref. [9] Mohammed and Larsson 2013 (constant-envelope precoding).

## 11. Keyword scans
Full text of arXiv v2 (15 pages, references included), case-insensitive, ligatures and line-break hyphens normalised. Script: <scratch>/c3read/scripts/n20_christopher2018/scan.py
- Sensing: sensing 0, ISAC 0, joint communication 0, illuminat 0, target 0; radar 1 (victim example, p. 2).
- Satellite: LEO 0, low-earth 0, 38.108 0, 24 dB 0; satellite 1 (p. 3, about ref. [5]).
- Drive limit: back-off / backoff / back off 0, input power 0, saturat 0, power constraint 0, per-antenna / per antenna / per-element 0.
- Amplifier: Rapp 0, Saleh 0, limiter 0; polynomial 1, class AB 1 (both p. 3).
- Constant envelope and clipping: "constant-envelope" 1 (title of ref. [9] only), "constant envelope" 0, clip 0, crest 0, CFR 0, filter 0; PAR reduction 1 (p. 14); low-PAR 2 (p. 4 and p. 14; extracted as "low- PAR").
- Optimisation and bounds: optimi 0, convex 0, semidefinite 0, bound 0, Pareto 0, trade-off / tradeoff 0; dual only inside "individual" (2); maximiz 1 (p. 7, array gain).
- Metrics: SINDR 0, SINR 0 (spelled "signal-to-interference-and-noise ratio", p. 2), capacity 0, spectral efficiency 0, Bussgang 0, Hermite 0, covariance 0; "rate" hits are words such as "generate", "baud rate", "outage rate", "ergodic rate", no computed rate.
- DC power: DC power 0, consum 0; efficien 2 in the body ("Power efficiency", p. 14, and "coefficients", p. 3).
- Array baseline: planar 0, angular 0, separation 0, zero-forcing 0.
- Measurement: software-defined 0, USRP 0; conducted 2 (pp. 2-3); over-the-air 2 (hyphenated form).
