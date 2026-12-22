# demir2021 - reading record

## 1. Citation as verified
Ö. T. Demir and E. Björnson, "The Bussgang Decomposition of Nonlinear Systems: Basic Theory and MIMO Extensions [Lecture Notes]," IEEE Signal Processing Magazine, vol. 38, no. 1, pp. 131-136, Jan. 2021. DOI 10.1109/MSP.2020.3025538. arXiv 2005.01597v1 (4 May 2020; the only version the arXiv API lists; 10 pages, 3 figures; arXiv title says "Non-Linear").
Verified: Crossref record of the DOI (title, venue, volume, issue, pages, year, authors); arXiv API (title, authors, v1, comment); OpenAlex links the DOI and the arXiv number as one work.

## 2. What was read
Read level: full, of the arXiv v1 preprint. Source file: <scratch>/c3read/papers/demir2021/p.pdf (10 pages; text in l.txt). All of Sections I-VI and the reference list were read in the extracted text, and all 10 pages were also viewed as page images, so the equations below come from the pages.
Not read: the published magazine version (6 pages, IEEE). Its equation numbers, section layout and wording may differ from the preprint; all locations below refer to arXiv v1.

## 3. System model
- Tutorial (lecture note), not a system study. Setting: a deterministic memoryless non-linearity U(.) with Gaussian input; real scalar (Sec. III), complex scalar (Sec. IV), vector C^M -> C^M (Sec. V).
- The hardware is on the RECEIVE side: Fig. 1 (p. 4) shows LNA, I/Q demodulator, ADC in a receiver; in Sec. V-A (p. 7) "M is the number of receive antennas". The theorems themselves do not depend on that.
- Numerical example (Sec. V-B, p. 9): x = Hs, H 4 x 4 Rayleigh, independent NC(0,1) entries, s ~ NC(0, I_4), b-bit ADC per real dimension.
- No users/streams model, no array geometry, no sensing, no waveform or pulse shape (scans in Sec. 11).

## 4. Constraints and hardware
- Power constraint: none ("constraint", "power limit", "per-antenna": 0 hits).
- Non-linearity models: arbitrary U; examples are one-bit quantiser sgn(x) (Example 1, p. 5), pure third-order term U(x) = |x|^2 x "which might model a non-linear amplifier" (Example 2, p. 5), scalar quantiser with E{x|Q(x)} = Q(x) (Sec. IV-B, p. 6), b-bit ADC (Sec. V-B, p. 9). No Rapp, Saleh or soft limiter model (0 hits each); clipping appears once, as a description of the LNA curve (p. 4).
- Back-off: none (0 hits). Emission or adjacent-channel limit: none (0 hits; the single hit of "leakage" is mirror-subcarrier leakage from I/Q imbalance, p. 4). DC power or efficiency model: none ("efficiency" occurs only in reference titles).

## 5. Metrics and design method
- SDR = |B|^2 C_x / (C_z - |B|^2 C_x), Eq. (8), p. 3.
- Achievable rate log2(1 + |B|^2 C_x / (C_z - |B|^2 C_x + sigma^2)), Eq. (10), p. 4: distortion counted as noise, justified by the worst-case uncorrelated additive noise theorem (Hassibi-Hochwald, their [7]). It is a LOWER bound on what is achievable: "One can possibly achieve a larger rate than (10), by somehow making use of the information content in η" (p. 4).
- No sensing metric, no optimisation, no design. Guarantees: exact identities with proofs (Theorems 2 and 3); uniqueness of the decomposition (Sec. IV-B, p. 5).

Core statements:
| Statement | Location | Needs Gaussian input? |
|---|---|---|
| C_zy = B C_xy, z = Bx + η, η uncorrelated with x and y | (2)-(4), Sec. III-IV | yes, x and y jointly Gaussian |
| B = E{U'(x)} | (11) real, (13) complex | yes |
| C_zy = C_zx C_x^-1 C_xy; B = C_zx C_x^-1; z = Bx + η | (17), (21), (22), pp. 6-7 | (17) yes |
| Element-wise U: B = D diagonal, d_m = E{U_m(x_m) x_m^*}/E{abs(x_m)^2} | (23)-(24), pp. 7-8 | yes |
| C_η = C_z - B C_x B^H; generally NOT diagonal | (25), p. 8 | the paper derives it from "η is uncorrelated with x" only |
| For any input law, B x = linear MMSE estimate of z from x, and E{η x^H} = 0; B in general not diagonal | Sec. V-C, (26), pp. 9-10 | no |
Rank-deficient C_x: inverse replaced by pseudo-inverse (p. 7, refers to their [3, Sec. II.A]). This matters for K < M streams.

## 6. Baselines and numerical results
- AQNM (1-β)x + η is shown to equal the Bussgang decomposition for quantisers with E{x|Q(x)} = Q(x): (14)-(16), p. 6.
- Example values (p. 5): sgn: B = sqrt(2/(π C_x)); |x|^2 x: B = 2 C_x.
- Fig. 3 (p. 9): CDF of the absolute correlation coefficient between elements of η, for b = 1, 2, 4, 8 bits. Text: at low resolution most coefficients are non-zero and some rather large; at high resolution almost zero. No numbers are tabulated. From the plot (axis 0 to 0.5) the b = 1 curve is close to 1 at about 0.2 (visual reading, approximate).

## 7. Claim by claim
- A: partial. Supplies the exact linear-plus-uncorrelated-distortion model for per-element non-linearities with Gaussian input, and its generalisation to non-Gaussian input; no saturating amplifier model, no sensing, no emission limit, no constant-envelope waveform. Quote: "when an element-wise distortion function affects the Gaussian signal x, the output z is an element-wise scaled version of x plus a distortion vector η that is uncorrelated with x" (Sec. V-A, after (24), p. 8).
- B: partial. Eq. (25) is the matrix identity from which the key step follows at once: C_z - B C_x B^H is a correlation matrix, hence positive semidefinite. The paper does not say this consequence, and has no power limit, trade-off, optimisation or dual certificate. The key lemma of B must therefore be cited to known theory, not presented as a result; what is left for the study is its use as a bound. Quote: "Using the fact that η is uncorrelated with x, it can be computed as C_η = C_z − BC_xB^H" (Sec. V-B, (25), p. 8).
- C: none. No precoder and no optimisation in the work.
- D: none. No constant-envelope signal, no leakage limit.
- E: none. Clipping mentioned once, as an LNA characteristic.
- F: none. No DC power model.
- G: none. No array geometry or power constraint.
- H: none. No measurement.

## 8. Specific question: does it already contain claim B?
Statements about the output covariance:
1. (25), p. 8: C_η = C_z - B C_x B^H with C_η := E{ηη^H}. So C_z = B C_x B^H + C_η. The scalar form C_z - |B|^2 C_x = E{|η|^2} is in (8) and (10).
2. (24), p. 8: for element-wise U and Gaussian x, B = D is diagonal, so the useful part D C_x D^H is a linear-precoder covariance with rescaled rows.
3. (26), pp. 9-10: E{ηx^H} = 0 for any input distribution (B x is the linear MMSE estimate).
4. Sec. V-B: C_η is generally non-diagonal, i.e. distortion has spatial structure.
What it does NOT state: that C_η is positive semidefinite or that B C_x B^H is bounded by C_z in the semidefinite order ("semidefinite", "definite", "psd": 0 hits); any upper bound ("upper bound": 0 hits; the two hits of "bound" are lower bounds on performance); any consequence for transmit power, per-element limits, beampattern or a trade-off.

Reader's derivation (NOT in the paper), one line: C_η = E{ηη^H} >= 0 by definition, so B C_x B^H <= C_z, and on the diagonal |d_m|^2 [C_x]_mm <= [C_z]_mm (useful power per element is at most output power per element).
Conclusion: the mathematical ingredient of claim B is textbook material available here; the bound itself (feasibility of the ideal-amplifier problem at the output power, applied to rate against illumination, with dual certificate) is not in this work.

Reader's caution for claim B's "any transmission scheme": Theorem 3 and the diagonal B need a Gaussian x. For symbol-level constant-envelope signals the argument should be made between the transmitted vector z and the data symbols s with the linear MMSE decomposition z = W s + η, W = C_zs C_s^-1. The algebra of (26) carries over unchanged (it never uses z = U(x)), and gives C_z - W C_s W^H >= 0 without any Gaussian assumption or amplifier model. The bound then holds for a metric that counts everything uncorrelated with s as noise. The paper itself warns that treating η as noise gives only a lower bound on rate (p. 4, p. 10), so the resulting trade-off bound is a bound on the SINDR metric, not on capacity. If the receiver scaling or W depends on the symbols (symbol-level detection metrics), this argument does not apply directly.

## 9. What the authors leave open
No future-work section ("future": 0 hits). Stated limits:
- "The main result cannot be generalized to non-Gaussian signals." (Sec. V-C, p. 9)
- "it generally won't be a diagonal matrix, even if an element-wise distortion of the type in (23) is used" (non-Gaussian input, p. 9)
- "One can possibly achieve a larger rate than (10), by somehow making use of the information content in η." (p. 4)
- Neglecting distortion correlation "might lead to substantial approximation errors" (p. 9).

## 10. Reusable
- Citation for the lemma behind claim B: (25) plus (26).
- Citation for diagonal Bussgang gain under element-wise amplifiers and Gaussian streams: (24); pseudo-inverse remark for K < M streams (p. 7).
- Justification of SINDR with distortion as noise: (9)-(10) and their [7]; wording "lower bound on the communication performance" (Sec. VI).
- Unit tests for a Bussgang/Hermite code: |x|^2 x gives B = 2 C_x (Example 2); real sgn(x) gives B = sqrt(2/(π C_x)) (Example 1); gain by (13) must equal gain by (4).
- Warning to cite when the distortion covariance is kept full, not diagonal: Sec. V-B, Fig. 3.
- McGee 1969 (their [9]) as the source for the complex derivative form of the gain (and, by its title, a Mehler expansion).

## 11. Keyword scans
Case-insensitive, on the full extracted text (l.txt, including references), hyphenated line breaks joined, whitespace normalised. Script: <scratch>/c3read/scripts/demir2021/scan.py
Zero hits: semidefinite, definite, psd, loewner, upper bound, trace, dual, duality, certificate, precod, beamform, power constraint, per-antenna, power limit, constraint, radar, sensing, isac, illumination, satellite, orbit, aclr, acpr, adjacent, out-of-band, emission, spectrum, back-off, backoff, rapp, saleh, soft limiter, saturat, constant envelope, constant-envelope, envelope, crest, peak-to-average, papr, dc power, ofdm, pulse, filter, measure, hermite, output power, angular, array, line-of-sight, future, nyquist, root-raised, software-defined, testbed.
Non-zero: bound 2 (both "lower bound"); optimi 2 (reference titles only); convex 1 (reference title); leakage 1 (I/Q imbalance); clip 1 (LNA curve); efficiency 2 (reference titles); spectral 1 (reference title); mehler 1 (reference title); amplifier 3; transmitter 1; unique 3; useful 1.
