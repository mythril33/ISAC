# mohammed2013 - reading record

Notation of the work: N = base station antennas, M = users, P_T = total average transmit power, sigma^2 = receiver noise variance, E_k = information symbol energy, CE = constant envelope, APC = average-only total power constraint, GBC = Gaussian broadcast channel, MUI = multi-user interference.
Page numbers are those of arXiv v2 (27 pages, double-spaced manuscript), not of the journal.

## 1. Citation as verified
- Saif Khan Mohammed, Erik G. Larsson, "Per-Antenna Constant Envelope Precoding for Large Multi-User MIMO Systems", IEEE Transactions on Communications, vol. 61, no. 3, pp. 1059-1071, March 2013. DOI 10.1109/tcomm.2013.012913.110827.
- arXiv 1201.1634v2, 13 June 2012, 27 pages; arXiv comment "Submitted to IEEE Transactions on Communications".
- Verified with Crossref (title, authors, venue, volume, issue, pages, year, from the DOI) and the arXiv API (title, second author, version, date). The two titles match.

## 2. What was read
- Read level: full, of arXiv v2. The whole extracted text, pages 1-27 (Sections I-VI, references, Appendices A and B, Table I, Figures 1-7), was read. Pages 3, 4, 8, 9, 12, 16 and 24-27 were also viewed as page images, for equations (1), (2), (12)-(15), (18)-(20), the table and the figures.
- Source: <scratch>/c3read/papers/mohammed2013/p.pdf (text: out.txt in the same directory).
- Not read: the published journal version (13 pages). It is later than v2 and may differ in wording or numbers; quote from the journal only after comparing. The companion papers [15] (ICASSP 2012) and [16] (single user, "Doughnut channel") were not read.
- Appendices A and B prove convergence in distribution and the box-event probability; read, not re-derived.

## 3. System model
- Downlink GBC, N-antenna base station, M single-antenna users, one information symbol per user and channel use (Section II, pp. 3-4, eq. (1)).
- Channel: narrowband matrix H, M x N, generic in the analysis under conditions As.1-As.3, eq. (6), p. 6 (asymptotic orthogonality; vanishing fourth-order term; norm growing with N). All numerical results: i.i.d. CN(0,1) Rayleigh fading (Section V, p. 13). No array geometry is specified (Section 11 scan).
- Waveform: symbol level. For each information vector u the N transmit phases are computed anew (eq. (12), p. 8). Discrete-time complex baseband only (footnote 4, p. 2): no pulse shaping. OFDM and single carrier are not mentioned.
- Alphabets: 16-QAM and Gaussian in Figs. 1-2; Gaussian only for all rate results (footnote 11, p. 11).
- No sensing model.

## 4. Constraints and hardware
- Power constraints, unnumbered, in the text of pp. 3-4 (page images checked):
  - APC: E[sum_{i=1..N} |x_i|^2] = P_T (equality, total, average).
  - Per-antenna CE: |x_i|^2 = P_T/N, i = 1..N (equality, per antenna, every channel use), so x_i = sqrt(P_T/N) exp(j theta_i).
- An average-only per-antenna limit (the study's ideal-amplifier bound) is mentioned only as other people's work: "average-only or a peak-only power constraint (see [6], [7])", Section I, p. 2. It is not computed.
- Amplifier model: none. Amplifiers enter only through one efficiency ratio in the conclusion, taken from Cripps 1999 [11] with no page: a non-linear power-efficient amplifier is "about 4 - 6 times more power-efficient" than a highly linear one (Section VI, p. 16). No amplifier class, back-off, PAPR value or efficiency curve is given.
- Back-off: not mentioned. Emission or adjacent-channel constraint: none.
- DC power model: none beyond that constant ratio.
- Footnote 4, p. 2: a constant-modulus discrete-time input does not give an exactly constant-envelope continuous-time signal; only a "significantly improved" PAPR is expected. No PAPR is computed.

## 5. Metrics and design method
- Communication metric: SINR of user k, gamma_k = E_k / (E_u[|s_k|^2] + sigma^2/P_T), eq. (15), p. 9, with s_k the residual (MUI) term of eq. (14). s_k is the full deviation from sqrt(E_k) u_k, so it contains self-interference too. Achievable rate R_k = log2(gamma_k), eq. (18), p. 12 (not log2(1 + gamma_k); the page image confirms it). Ergodic sum rate eq. (19), maximised over a common E, eq. (20).
- Reader's note, own check: log2(gamma) is not loose by itself, because E is optimised. For a noise-only link with received amplitude g and SNR = P_T g^2/sigma^2, the best E gives gamma = 1 + SNR.
- No sensing metric. No amplifier distortion term anywhere.
- Design: per symbol vector, minimise the sum of |s_k|^2 over the N phases, eq. (12), non-convex non-linear least squares. Method: cyclic coordinate descent, closed-form update of one phase at a time, eq. (13), start at all phases zero, fixed number L of sweeps, complexity O(MN) (footnote 8, p. 9).
- Guarantees: no optimality guarantee for the algorithm. "non-convex and has multiple local minima", with small objective at most local minima "observed" for large N/M (Section III-B, p. 8). Theorem 1 (p. 6) is an existence result: for fixed M and a finite alphabet, for any Delta > 0 and N large enough there are phases with MUI energy at most 2 Delta^2 for each user.

## 6. Baselines and main numerical results
Baselines:
1. Cooperative upper bound on the GBC sum capacity under APC [10]. This is a lower bound on the power of ANY scheme under a total average power constraint (footnote 14, p. 13).
2. "ZF phase-only precoder": compute x = H^dagger u, then set every element to modulus sqrt(P_T/N), keeping its phase (p. 13).
No linear precoder with its natural (non-constant) envelope is simulated: every reported curve is one of the CE precoder, the ZF phase-only precoder or the capacity bound (Figs. 1-7, Table I).

Table I (p. 24), minimum P_T/sigma^2 in dB for 2 bpcu per user:

| N | 60 | 80 | 100 | 120 | 160 | 200 | 240 | 320 | 400 |
|---|---|---|---|---|---|---|---|---|---|
| bound, M=10 | -2.8 | -4.0 | -5.1 | -5.8 | -7.2 | -8.2 | -8.9 | -10.2 | -11.2 |
| CE, M=10 | -0.8 | -2.1 | -3.3 | -4.1 | -5.5 | -6.5 | -7.2 | -8.6 | -9.6 |
| gap, M=10 | 2.0 | 1.9 | 1.8 | 1.7 | 1.7 | 1.7 | 1.7 | 1.6 | 1.6 |
| bound, M=40 | 3.8 | 2.4 | 1.3 | 0.6 | -0.9 | -2.0 | -2.7 | -4.1 | -5.1 |
| CE, M=40 | 9.2 | 6.0 | 4.1 | 3.2 | 1.4 | -0.1 | -0.9 | -2.3 | -3.5 |
| gap, M=40 | 5.4 | 3.6 | 2.8 | 2.6 | 2.3 | 1.9 | 1.8 | 1.8 | 1.6 |

- Fig. 3 (p. 25): text quotes a gap of 1.7 dB for large N at 2 bpcu (p. 13). Small inconsistency: the figure marks 1.7 dB at N=200, M=40, where Table I gives 1.9 dB.
- Fig. 4 (p. 26; N=48, M=12), extra power over the capacity bound, read from the plot (about +-0.1 dB): CE precoder 2.4 dB at 0.25 bpcu, 1.9 at 1, 2.15 at 2, 2.55 at 3; ZF phase-only 3.6, 2.9, 3.7, 8.6 dB at the same rates. Text: ZF phase-only needs 1-1.5 dB more than CE below 2 bpcu and roughly 6 dB more at 3 bpcu (p. 14).
- Fig. 5 (p. 26; N=480, M=12), read from the plot: CE 1.4 dB at 0.25 bpcu, 1.7 at 2, 2.4 at 5; ZF phase-only the same up to 2 bpcu, about 2.1 at 3, 3.5 at 4, 10.3 at 5.
- N=100, M=40, 2 bpcu: CE needs roughly 3 dB less than ZF phase-only (p. 13).
- O(N) array gain: about 3 dB less P_T per doubling of N at large N (p. 13). 95 percent of the limiting rate needs N = 96 for M = 12 and N = 192 for M = 24, about 8 antennas per user (p. 15, Figs. 6-7).
- Conclusion (p. 16): 10 log10(4) - 2.0 = 4.0 dB less power for the base station with CE inputs.

## 7. Claim by claim
**A - partial.** The CE signal model and the symbol-level least-squares phase design are here; the common framework with real amplifiers, a leakage-based drive limit and sensing is not. Quote: "we therefore consider a GBC, where the signal transmitted from each BS antenna has a constant amplitude for every channel-use" (Section I, p. 2).

**B - partial (weak).** The CE scheme is benchmarked against a bound for a relaxed constraint set, but the relaxation is a TOTAL average power, not a per-element limit equal to the amplifier output, and there is no distortion covariance argument, no illumination and no dual certificate. Quote: "we have used the cooperative upper bound on the GBC sum-capacity" (Section V, p. 13).

**C - none.** No amplifier model, distortion-aware precoder or back-off exists in the work (Section 11: "distortion", "back-off", "backoff", "saturat", "Bussgang" zero hits).

**D - partial.** The same bookkeeping (CE advantage = amplifier benefit minus the loss of the CE constraint) is used to a net 4.0 dB. The benefit is an assumed efficiency ratio at fixed RADIATED power, not a larger output power permitted by a leakage limit. The study's 2.4 / 2.0 dB and this 4.0 dB are different quantities and must not be compared directly. Quote: "a base station having power-efficient amplifiers with CE inputs would require 10 log10(4) - 2.0 = 4.0 dB lesser total transmit power" (Section VI, p. 16).

**E - partial.** The ZF phase-only precoder is a linear precoder followed by a memoryless per-element envelope limiter in the extreme case where every sample is limited. It matches the optimised CE precoder at large N/M and low rate and falls behind at high rate, the same qualitative rate dependence as claim E, for communication only and without a clipping threshold, filtering or illumination. This is the closest finding in the work and should be cited beside claim E. Quote: "for very large N/M both precoders have similar performance when the desired per-user ergodic information rate is below a certain threshold" (Section V, p. 14).

**F - partial.** It supplies one side: with amplifiers of a different (more efficient) kind chosen for the CE signal, CE is ahead per unit of consumed power. The dependence of the sign on the definition is not discussed. Quote: "Typically, a non-linear power-efficient amplifier is about 4 - 6 times more power-efficient than a highly linear amplifier" (Section VI, p. 16).

**G - partial (weak).** It quantifies the loss of a per-element constraint against a total power budget, but for the CE constraint, i.i.d. Rayleigh fading and communication only; no angular separation and no sensing direction. Quote: "the extra total transmit power (power gap) required under the more stringent per-antenna CE constraint is small (1.7 dB)" (Section V, p. 13).

**H - none.** Simulation and analysis only ("testbed", "software" zero hits; the four "measure" hits concern cited channel measurements and titles of probability books, pp. 6 and 16).

## 8. Answer to the specific question
*What gain over linear precoding is claimed and on which amplifier argument (numbers)?*
- Claimed: 4.0 dB less "total transmit power" for a base station with power-efficient amplifiers and CE inputs, against one with highly linear amplifiers and high-PAPR inputs, for the same sum rate and sufficiently large N (Section VI, p. 16).
- Argument: (i) a non-linear power-efficient amplifier is about 4-6 times more power-efficient than a highly linear one, from Cripps [11], no page; the low end is used: 10 log10(4) = 6.0 dB. (ii) CE signals need about 2 dB more radiated power than the APC sum-capacity bound at equal rate (Table I, Figs. 3-5). Net 6.0 - 2.0 = 4.0 dB. With the upper end 6 the same arithmetic gives 7.8 - 2.0 = 5.8 dB (reader's calculation, not in the paper).
- Qualifications for citing it:
  1. The saving is in power CONSUMED by the amplifiers, although the paper writes "total transmit power". In radiated power the CE scheme needs about 2 dB MORE.
  2. The reference is an upper bound on sum capacity, not a linear precoder. The 2 dB is therefore an upper bound on the extra power relative to the best scheme (footnote 17, p. 14); against an actual linear precoder it would be no larger, and the net gain no smaller, on this argument.
  3. No amplifier is modelled: no back-off, no PAPR, no spectral regrowth, and pulse shaping is explicitly left out (footnote 4, p. 2).
  4. The 2 dB holds for enough antennas per user. For N/M = 1.5 (N=60, M=40) the gap is 5.4 dB (Table I).

## 9. Left open by the authors
- Footnote 4, p. 2: "Generation of perfectly constant envelope continuous-time transmit signals has not been covered in this paper, and constitutes future work for us." Suggested route: constrain the phase variation between consecutive symbols.
- Footnote 12, p. 11: "Gaussian information alphabets need not be optimal" for the CE constrained channel; for one user the optimum is discrete in amplitude and uniform in phase [16]; the multi-user optimum is not derived.
- Section V, p. 13: the sum rate (20) is "difficult to analyze"; it is studied numerically only.
- Non-convexity of (12), no global guarantee (p. 8).

## 10. What the study can reuse
- Benchmark algorithm: closed-form cyclic phase update, eq. (13), O(MN) per sweep; a cheap initialisation or cross-check for a constant-envelope solver without the sensing term.
- Test case: i.i.d. Rayleigh, N=100, M=10, 2 bpcu per user: CE needs P_T/sigma^2 = -3.3 dB, bound -5.1 dB (Table I). Also MUI against N in Fig. 1.
- Baseline: the ZF phase-only precoder as the hard-limited end of clipped linear precoding (claim E).
- The scaling E (eq. (20)) as a free variable of the CE design at a given power.
- Literature value for motivation or for claim F: "4-6 times more power-efficient" [11] and the resulting 4.0 dB; cite as the usual argument, with the qualifications in Section 8. Cripps should be checked at source before the factor is relied on.
- Support for the pulse-shaping step: footnote 4 states that discrete-time CE does not mean continuous-time CE.

## 11. Keyword scans
Case-insensitive, over the full text of all 27 pages, including references. Run twice: plain, and with all spaces, line breaks and hyphens removed, because the extraction splits some words. Script: scripts/mohammed2013/scan.py. Text inside figures is included as extracted.
- Zero hits in both: Rapp, Saleh, polynomial, soft limiter, AM/AM, saturat*, back-off / backoff, Bussgang, distortion, SINDR, out-of-band, adjacent, ACLR, leakage, emission, spectral mask, sensing, illuminat*, beampattern, satellite, line-of-sight, planar, uniform linear, OFDM, single-carrier, pulse, root-raised, clip*, crest, linear precod*, MMSE, semidefinite, covariance, correlat*, drain, DC power, testbed, software(-defined).
- Hits that are not about the topic: "radar" 1 (inside the author name Varadarajan, ref. [12]); "ISAC" 0 plain, 2 only after joining (strings such as "is achievable"); "spectr*" 0 plain, 1 joined (title of ref. [8]); "dual" 1 (title of ref. [10]); "filter" 1 ("matched-filter precoder", p. 1); "measure" 4 (see claim H).
- Relevant hits: PAPR 2 (footnote 4, p. 2; Section VI, p. 16), amplifier 7 joined (abstract, Section I, Section VI, ref. [11]), future work 1 (footnote 4), continuous-time 4 (footnote 4), peak-only 1 (p. 2).
