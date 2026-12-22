# mollen2018

Equation, theorem, figure and page numbers are those of arXiv v2 (16 pages). The journal version (17 pages) was not seen, so numbering there may differ.

## 1. Citation as verified
C. Mollen (Mollén), U. Gustavsson, T. Eriksson, E. G. Larsson, "Spatial Characteristics of Distortion Radiated From Antenna Arrays With Transceiver Nonlinearities," IEEE Transactions on Wireless Communications, vol. 17, no. 10, pp. 6663-6679, Oct. 2018, doi 10.1109/twc.2018.2861872. arXiv 1711.02439, v2 (submitted 7 Nov 2017, updated 2 May 2018), 16 pages.
Verified through: Crossref record of the DOI (title, four authors, volume, issue, pages, 2018-10); OpenAlex (same volume, issue, pages); arXiv API (same title and authors, v2). The arXiv API entry carries no journal reference or DOI; the match is by title and authors.

## 2. What was read
Read level: FULL, of arXiv v2 (author version). Source: <scratch>/c3read/papers/mollen2018/p.pdf; all 16 pages were viewed as page images (equations included) and the whole column-wise extracted text (c.txt in the same directory) was read from beginning to end, references included.
Not read: the published IEEE version (pp. 6663-6679); differences from v2 are unknown.

## 3. System model
- Array: M transmit antennas, one amplifier each (Fig. 1, eq. (1)). Illustrations use a uniform LINEAR array (eq. (62), (71); Fig. 3, 8 captions "uniform linear array with 100 antennas"). M = 100 in most figures, M = 300 in Fig. 4. No planar array (Section 11).
- Channel: general impulse response h_x(tau) with large-scale gain beta_x, eq. (4). Examples: isotropic fading with V = 60 paths; line of sight with V = 1 and delay spread 0.5 ns, "the reciprocal of a carrier frequency of 2 GHz" (Sec. VII-A, p. 8). Narrowband LoS steering vector, eq. (71).
- Thermal noise is neglected: "it has no impact on the distortion" (Sec. II, p. 2).
- Users/streams: K users, one stream each; K = 1, 2, 4, 10 and up to 20 (Fig. 6).
- Precoding: linear, block level: maximum ratio, zero forcing, regularised zero forcing, eqs. (16)-(18). The LoS analysis (Sec. VII-C, VII-E) uses maximum ratio.
- Waveform: continuous time; single carrier (N = 1, root-raised cosine possible) and OFDM (Secs. II-A, II-B). Transmit signals are assumed circularly symmetric Gaussian (Sec. III, p. 4).
- Sensing model: none (zero hits, Section 11). The receiver of interest besides the users is a "victim" in the adjacent band (Sec. VI, p. 6).

## 4. Constraints and hardware
- Power: NORMALISATION, not a constraint of an optimisation. Relative power allocations, eq. (11): sum_{k=1..K} xi_k <= 1 (inequality). Precoder normalisation, eq. (19): sum_{m=1..M} E[|[w(H)]_{m,k}|^2] = 1/N for all k (equality, summed over antennas, per user). No per-antenna or per-chain limit is imposed. In LoS with maximum ratio the power is equal at all antennas anyway (Sec. VII-C, p. 10; footnote 1, p. 12).
- Amplifier: memory polynomial of odd order Pi, eq. (20); illustrations go up to the ninth degree (coefficients (23)-(27), Fig. 10). Identical amplifiers in the LoS analysis. The coefficient values used in the figures are not given in the paper. Not Rapp, not Saleh, not soft limiter (Section 11). One measured amplifier: GaN class AB (Sec. VIII).
- Itô-Hermite expansion, eqs. (21)-(22); output split into linear part and uncorrelated distortion, eqs. (29)-(32), said to be obtainable also by Bussgang's theorem (p. 5).
- Back-off: fixed per figure, from the one-dB compression point: 7 dB (Figs. 6, 10, 12), 8 dB (Figs. 3, 8), 9 dB (Figs. 13, 14), 10 dB (Fig. 9). Neither swept nor optimised. A design hint only (Sec. VII-E, p. 13): "To maximize power efficiency, the back-off should be chosen such that the distortion is level with the sidelobes".
- Emission: ACLR and array ACLR are DEFINED and evaluated as measures (eqs. (58)-(61)); they are not imposed as a constraint, and no drive limit is derived from them. No numerical regulatory limit is quoted in the text; the FCC 16-89 document [34] is cited only as discussing how to measure.
- DC power / efficiency model: none (Section 11).

## 5. Metrics and design method
- Metrics: power spectral density radiated to a location, eqs. (52)-(54); maximum distortion gain Gmax(f) = M rho(Sdd(f)) / Stx(f), eq. (55); adjacent-band distortion picked up by a victim, eq. (56), and its distribution, eq. (57); ACLR, eq. (58); array ACLR, eq. (61).
- Sign convention: ACLR here is leaked over useful power, so it is NEGATIVE in dB (-45 dB good, -35 dB poorer). The study's convention is useful over leaked (at least 24 dB). Convert before comparing.
- Communication: received SINR is discussed qualitatively only (Remarks 3, 4); no rate or SINR curve is computed. Distortion is harmful to users in-band and to victims out of band. It is never counted as useful.
- Sensing metric: none.
- Method: closed-form second-order analysis and counting of directions. No transmit optimisation, no optimality guarantee. The necessary condition for omnidirectionality is Theorem 3, eq. (86).

## 6. Baselines compared and main numerical results
- Theorem 1 (p. 9): third-degree distortion has at most (K^3+K^2)/2 directions; K = 4 gives 40. M = 100: omnidirectional at K >= 6 (p. 9; the inequality (K^3+K^2)/2 > M is called necessary).
- Theorem 2 (p. 11), narrowband LoS and maximum ratio on a uniform array: (K^3-K^2+2K)/2 directions, at phases phi_k + phi_k' - phi_k''. (Evaluated by this reader: K = 2 gives 4, K = 4 gives 28, K = 5 gives 55.)
- Remark 2 (pp. 9-10): distortion received in the strongest direction scales as M/K^2 for equal power allocation and (K^3+K^2)/2 << M, then levels at beta_x Stx(f).
- Fig. 6 (M = 100, LoS, 7 dB back-off, f = B): maximum distortion gain 20 dBi at K = 1; read off the plot by eye, about 16 dBi at K = 2, 9 dBi at K = 5, 5 dBi at K = 10, 2 dBi at K = 20.
- Fig. 3 (M = 100, 8 dB back-off, emitted ACLR -42 dB): array ACLR equals the ACLR only in the beam of a single user; elsewhere it is far lower. Distributions for 1, 2, 10 users.
- Table III / Example 1: one antenna with 40 dBm and ACLR -45 dB, and 100 antennas with 30 dBm, 10 users and ACLR -35 dB, both radiate -5 dBm into the adjacent band.
- Fig. 9 text (p. 13), fading with delay spread 60T, 10 dB back-off: worst direction has 7 dB array gain with one user, 2-3 dB with ten.
- Fig. 10 text (p. 13), 7 dB back-off, 10 users: third-degree term about 30 dB below the linear signal; it dominates the immediately adjacent band.
- Fig. 12 (K = 4, powers -34, -31, -0.022, -24 dB): distortion is directed to the dominant user, in band and out of band.
- Fig. 7: antenna power variation up to 6 dB in isotropic fading with short delay spread; no such variation in LoS (footnote 1, p. 12).
- Sec. VIII / Fig. 15 (measured GaN amplifier, simulated LoS array, two directions): distortion at the two users and at 2phi1-phi2, 2phi2-phi1; in-band distortion at the users about -22 dB.
- Internal inconsistencies to be careful with: the caption of Fig. 10 says N = 512 while Fig. 11 ("the same system") says N = 1024; Fig. 4 compares an LoS pattern with 40 directions (Theorem 1), although Theorem 2 gives 28 for narrowband LoS with maximum ratio.

## 7. Claim by claim
- A (common model with drive limit from leakage): PARTIAL. The ingredients for linear precoding are here: per-element amplifiers, Hermite covariance of the array output in and out of band, ACLR computed from it. Constant envelope, sensing and a drive limit derived from ACLR are absent. The study must cite this work for the covariance model.
  Quote: "The Hermite expansion, however, simplifies the derivation of the cross-correlation of the output signals" (Sec. III, p. 5, after eq. (32)).
- B (bound): PARTIAL. Contains the decomposition the argument starts from (output spectrum = useful part + distortion part, eq. (48), distortion matrix positive semidefinite as used with eq. (55)). It draws no bound on any rate-illumination trade-off and has no dual certificate.
  Quote: "Since the desired signal and distortion terms are uncorrelated, the power spectral density of the amplified transmit signal is naturally partitioned" (Sec. V, p. 6, before eq. (48)).
- C (amplifier-aware precoding gains nothing measurable): PARTIAL, and pointing the OTHER way. Remark 4 discusses amplifier-aware precoding (distortion steering) and states, without numbers, that it would improve user performance, above all when one beam dominates and weak users receive its distortion. That is close to the study's geometry (strong sensing beam, weaker user beams). The stated effect concerns distortion at users, not illumination, and no emission limit is applied. The study should answer this remark explicitly.
  Quote: "such distortion steering would improve performance, especially in a system where most of the transmit power is beamformed towards one user" (Remark 4, p. 10).
- D (constant-envelope advantage equals permitted output power ratio): NONE. Constant envelope does not occur; the analysis is for Gaussian signals.
- E (clipping and filtering reaches constant envelope): NONE. Clipping occurs only in the title of reference [24].
- F (equal DC power): NONE. No DC power model; "power efficiency" occurs once in the body, as a design hint (p. 13).
- G (loss of per-element limit against total power): PARTIAL (weak ingredient). States that LoS channels with maximum ratio load all antennas equally, i.e. the case where a per-element limit costs nothing on average (the inference is this reader's). No comparison of power constraints, no dependence on angular separation.
  Quote: "a line-of-sight channel does not result in variations in transmit power because all channel coefficients have the same modulus" (footnote 1, p. 12).
- H (one-amplifier measurement): PARTIAL. Same experimental idea of measuring a single amplifier and inferring the array, with a root-raised-cosine single carrier, but the measured quantity is the radiation pattern of the distortion. No permitted-power ratio, no leakage limit, no waveform comparison.
  Quote: "we performed measurements on a gallium-nitride (GaN), class AB amplifier" (Sec. VIII, p. 15).

## 8. Answers to the specific questions
**Directions of the distortion in LoS with few beams.**
1. One beam: the distortion has the same pattern as the signal. "the beamforming pattern of the distortion is identical to that of the linearly amplified term" (Remark 5, p. 11). In this case distortion has the full array gain at the served user, in band and in the adjacent band.
2. K beams: third-degree distortion goes to the phases phi_k + phi_k' - phi_k'', at most (K^3-K^2+2K)/2 directions in narrowband LoS with maximum ratio (Theorem 2, p. 11). The signal directions are always among them (p. 11, after the proof). Two beams: the two users plus 2phi1-phi2 and 2phi2-phi1 (measured amplifier, Fig. 15; for two tones, Theorem 5, pp. 14-15, where the products are also separated in frequency).
3. Equal beams: gain at the users scales as M/K^2 while the number of directions is well below M; it becomes omnidirectional only if the number of directions exceeds M (necessary condition; pp. 9-10).
4. One dominant beam: "the distortion behaves as if there were only one served user" (Sec. VII-E, p. 13, Fig. 12); it is directed to the dominant user.
5. "The beamforming gain of the distortion, however, is not larger than that of the desired signal." (Sec. I, p. 1.)
Implication for the study (reader's inference, not the paper's statement): with 4 users plus one sensing beam, Theorem 2 gives at most 55 third-degree directions, below 64 elements, so isotropic distortion must not be assumed. If the sensing beam dominates, most distortion follows it. The theorem is stated for a uniform linear array and maximum ratio; the phase argument carries over to a planar array with two phases per direction, but this is not shown in the paper.

**Out-of-band limits for arrays: per antenna or radiated?**
1. The conventional ACLR, eq. (58), is a ratio of TOTAL transmitted powers, Stx(f) = tr(Syy(f)), i.e. summed over the antennas (eq. (47)). It is neither per antenna nor per direction.
2. The authors argue it "is not a fair measure of out-of-band radiation, because it does not account for the differences in array gain" (Sec. VI, p. 7, after Example 1).
3. They define an array ACLR, eq. (61): worst-side leaked power received at a reference point (eq. (60)) divided by the lowest useful power received among the served users (eq. (59)). It is a RADIATED measure and depends on the reference point; they suggest a percentile over random reference points (p. 7).
4. "Only in the worst case is the array ACLR equal to the ACLR, which happens when a single user is served in a narrow beam towards the served user." (p. 7.) So the conventional ACLR is the conservative one in their LoS example.
5. Measurement: they propose a reverberation chamber (p. 7).
6. No numerical limit and no 3GPP document is given; the choice between per-antenna and radiated limits in a standard is not discussed (zero hits for 3GPP, 38.108; FCC only in reference [34]).
For the study: with identical amplifiers at equal drive the per-element ACLR equals eq. (58) (reader's inference). Limiting drive per element is then the conventional reading; a radiated array ACLR could permit more drive for multi-beam linear precoding. The study should state which of the two it uses and name this as a sensitivity.

## 9. What the authors leave open
- Non-Gaussian signals: "Other distributions may require other polynomial bases." (p. 1); "We conjecture, however, that qualitatively the final results and conclusions will be the same" (two-tone case, p. 8).
- General nonlinearities: "For a general nonlinearity, it might be possible, albeit tedious, to use the method in [9] to generalize our results." (p. 1)
- Distortion steering is described, not designed or evaluated: it "would, however, reduce the array gain of the desired signal and require knowledge of the nonlinearity coefficients." (Remark 4, p. 10)
- Frequency scheduling: "This could potentially be used to schedule users in frequency in such a way that the influence of the distortion is minimized." (Sec. VII-F, p. 14)
- There is no future-work section.

## 10. What the study can reuse
- Derivation/citation for the Hermite covariance model of the array output: eqs. (21)-(40), (45)-(50); Hermite tables I and II up to degree 9.
- Test cases: K = 1 must give a distortion pattern equal to the beam (Remark 5); two beams must show 2phi1-phi2 and 2phi2-phi1; Theorem 2's direction set for K beams; one dominant beam as in Fig. 12.
- Distortion gain Gmax, eq. (55), to report how directive the distortion is.
- Array ACLR, eqs. (59)-(61), as a second (radiated) emission metric next to the per-element one.
- Statement that in LoS with maximum ratio the elements are equally loaded (footnote 1, p. 12).
- Experimental precedent for measuring one amplifier and simulating the array (Sec. VIII).
- Lead to older satellite work: [13] Sandrin 1973 (intermodulation in active phased arrays) and [14] Hemmi 2002 (two-beam arrays), cited on p. 1.

## 11. Keyword scans
Method: case-insensitive substring search on c.txt (column-wise pdftotext extraction, words split at line ends rejoined). Counts are body / reference list.
- Sensing: sensing 0/0; radar 0/0; ISAC 0/0; illuminat 0/0.
- Constant envelope: "constant envelope" 0/0; "constant-envelope" 0/0; "symbol-level" 0/0.
- Clipping: clipping 0/1 (title of [24]); crest 0/0; PAPR 0/0; peak-to-average 0/0.
- Optimisation: optimi 0/0; convex 0/0; SDP 0/0; KKT 0/0; certificate 0/0; dual 8/0 (all inside "individual"); bound 2/0 (eq. (85), Remark 4); semidefinite 1/0 (property of a matrix, eq. (55)).
- Amplifier laws: Rapp 0/0; Saleh 0/1 (author of [32]); "soft limiter" 0/0; "solid-state" 0/0.
- Power and efficiency: "power constraint" 0/0; "per antenna" 0/0; "per-antenna" 2/0 (transmit power, p. 10; distortion power, Fig. 9); "DC power" 0/0; consum 0/0; efficiency 2/2 ("power efficiency", "spectral efficiency", p. 13; titles of [3], [29]).
- Emission: ACLR 23/0; 3GPP 0/0; 38.108 0/0; ETSI 0/0; FCC 0/2 ([34]); regulat 0/0; mask 0/1 ([21]); requirement 3/0 (one on emission, p. 13, without number).
- Rates: "achievable rate" 0/0; bit/s 0/0; SINR 3/0 (qualitative).
- Array/geometry: satellite 1/0 (description of [13], p. 1); planar 1/0 (planar waves, p. 8); "linear array" 5/0; "angular separation" 0/0.
- Experiment: "software-defined" 0/0; USRP 0/0; "web-lab" 1/0; predistort 0/4.
