# tsinos2020 - reading record (ABSTRACT LEVEL; full text not reachable)

## 1. Citation as verified
- C. G. Tsinos, A. Arora, B. Ottersten, "Constant-Envelope Precoding for Satellite Systems," Proc. IEEE ICASSP 2020, Barcelona, 4-8 May 2020, pp. 8807-8811 (5 pages). DOI 10.1109/icassp40776.2020.9053717. (The published title does not contain "forward links".)
- Verified: Crossref (title, authors, pages, event, 26 references) and OpenAlex (same title, authors, pages).
- arXiv: no version found (search by exact title; "constant envelope" + satellite in title; author Tsinos + envelope; author Tsinos + nonlinear; authors Chatzinotas or Ottersten + "constant envelope" in abstract).
- Open copy listed by OpenAlex: orbilu.uni.lu, handle 10993/46216 (green, "submittedVersion", CC BY-NC-SA). That host is outside the hosts allowed for this session; no attempt was made to fetch it.

## 2. What was read
- Read level: ABSTRACT. Sources: the OpenAlex abstract (oa.json) and the Crossref record with its reference list (cr.json).
- Secondary source: what one survey says about this paper: Khammassi, Kammoun et al., "Precoding for High Throughput Satellite Communication Systems: A Survey", arXiv:2208.08542v2 (39 pp.), its ref. [226]. Only the passages on [226] (pp. 22-23, the table on p. 25, p. 28) and their surroundings were read, not the whole survey. These are the SURVEY AUTHORS' statements, not a reading of the paper.
- Not read: the body of the paper, equations, figures, numbers. Nothing below may be cited as a finding from the full text.
- Files: <scratch>/c3read/papers/tsinos2020/
- Related group works: see Section 8b; read at abstract level, plus excerpts of one arXiv tutorial.

## 3. System model
- From the abstract: forward link of a multi-beam broadband satellite; signals are designed at the gateway so that desired symbols reach the user terminals and the signals transmitted by the satellite have constant amplitude; on-board beamformer (a) fixed, (b) adaptive and designed jointly with the gateway signals.
- Survey: symbol level, unicast, single gateway, hybrid on-board/on-ground, perfect channel knowledge (table, p. 25, row [226]).
- UNKNOWN: orbit, numbers of antennas/feeds and users, channel model, constellation, single carrier or OFDM, pulse shaping.
- Sensing: the abstract mentions none (abstract scan, Section 11). Whole paper not checked.

## 4. Constraints and hardware
- Constant amplitude of the signals transmitted from the satellite antennas (abstract). Exact form of the constraint (equality, level per antenna, equation number): UNKNOWN.
- Amplifier: the abstract names on-board travelling-wave-tube amplifiers as the source of nonlinear distortion and as motivation. Whether an amplifier model is used in the design or simulations: UNKNOWN.
- Back-off, emission constraint, DC power model: not in the abstract; body UNKNOWN.

## 5. Metrics and design method
- Method: nonconvex problems, "Efficient algorithmic solutions are developed based on the saddle point method" (abstract). Guarantee: UNKNOWN.
- Metric (symbol error rate, multi-user interference, rate): UNKNOWN. The survey's table lists only a check mark in the objective column.
- Sensing metric: none mentioned in the abstract.

## 6. Baselines and results
- Abstract: effectiveness "verified via numerical results"; no number.
- Survey p. 28: compared "with linear MMSE precoding"; no number. Whether the comparison is at equal average power, equal peak power or equal saturation power: UNKNOWN.

## 7. Claim by claim (provisional: abstract + survey only)
"none" below means "nothing in the abstract or the survey passages points to it", NOT "absent from the paper".
- A partial. Constant-envelope transmission through satellite amplifiers is present as the motivation; nothing seen about a common model with linear precoding, ISAC, or a drive limit from a leakage requirement. Quote (abstract): "the signals of the antennas are designed to be of constant amplitude, improving the robustness of the latter to the nonlinear distortions on satellite systems, introduced by the employed on-board Traveling-Wave-Tube-Amplifiers."
- B none. No bound mentioned.
- C none. No amplifier-aware linear precoder mentioned.
- D partial. A constant-envelope against linear (MMSE) comparison for satellites exists, but no output-power ratio at an emission limit is mentioned. Quote (survey arXiv:2208.08542v2, p. 28): "The proposed constant-envelope precoding schemes are compared with linear MMSE precoding, and numerical results show their effectiveness and robustness."
- E none. F none. G none. H none.
Consequence: the study must not present constant-envelope symbol-level precoding for satellites as its own idea; this paper is to be cited for it.

## 8. Specific questions
- Is there an amplifier model? NOT ANSWERABLE from the abstract. TWTAs are named as motivation only; the abstract contains no model name.
- Is linear precoding backed off and compared at equal saturation power? NOT ANSWERABLE. A linear MMSE baseline exists according to the survey (p. 28); its back-off and power normalisation are not stated there.
- Which metric? NOT ANSWERABLE from abstract or survey.

### 8b. Related works searched as asked (Domouchtsidis, Tsinos, Chatzinotas, Ottersten)
None has an arXiv version (arXiv author search for Domouchtsidis returns only 1907.05530). Abstracts read through OpenAlex:
- "Constant Envelope MIMO-OFDM Precoding for Low Complexity Large-Scale Antenna Array Systems", IEEE TWC 19(12), pp. 7973-7985, 2020, DOI 10.1109/twc.2020.3018431 (open PDF listed at ieeexplore). Constant envelope with OFDM; least squares with unit modulus; coordinate descent and Gauss-Newton; nonlinear amplifiers as motivation.
- "Symbol Level Precoding With Low Resolution DACs for Constant Envelope OFDM MU-MIMO Systems", IEEE Access 8, pp. 12856-12866, 2020, DOI 10.1109/access.2019.2963857 (open access). Cyclic coordinate descent.
- "Joint Symbol Level Precoding and Combining for MIMO-OFDM Transceiver Architectures Based on One-Bit DACs and ADCs", IEEE TWC 20(7), pp. 4601-4613, 2021, DOI 10.1109/twc.2021.3060627.
- "Symbol-Level Precoding for Low Complexity Transmitter Architectures in Large-Scale Antenna Array Systems", IEEE TWC 18(2), 2019 (known only through ref. [245] of the tutorial below; not looked up).
- S. Domouchtsidis, PhD thesis, Univ. Luxembourg, 2020 (orbilu 10993/44188), collects these.
- No title by these authors joining symbol-level precoding with an explicit amplifier model turned up in the OpenAlex queries used.
- Tutorial: A. Li, D. Spano, J. Krivochiza, S. Domouchtsidis, C. G. Tsinos et al., arXiv:1907.05530v1 (38 pp.; IEEE COMST 2020, DOI 10.1109/comst.2020.2980570). Read: Section V-A (constant envelope, pp. 20-21) and V-E (nonlinearities, pp. 23-24) only. Constant envelope: per-antenna equality |x_n| = sqrt(P0/N_T), constraint C3 of eq. (59). V-E reviews symbol-level precoders that limit per-antenna power variation or spatial PAPR (eqs. (67), (68)), compared by spatial PAPR, dynamic range and symbol error rate over nonlinear channels; p. 23 says constant-envelope schemes "achieve the best possible PAPR (unit) at the symbol level".

## 9. What the authors leave open
- Unknown at this read level. Their reference list has an entry "Constant-modulus nonlinear precoding techniques for satellite-based communication systems", "under preparation" (Crossref ref26); an OpenAlex title search found no published version.

## 10. What the study can reuse
- Citation for constant-envelope precoding on a multi-beam satellite, motivated by amplifier nonlinearity (abstract level).
- From the tutorial: the remark that unit PAPR holds "at the symbol level" (arXiv:1907.05530v1, Sec. V-E, p. 23), which supports reporting symbol-rate and pulse-shaped results separately.
- Its reference list includes Mollen et al., "Waveforms for the Massive MIMO Downlink: Amplifier Efficiency, Distortion, and Performance" (Crossref ref12), Mohammed-Larsson constant envelope (ref13, ref15) and Spano et al. on spatial PAPR for the multi-beam satellite downlink (ref19), so the authors knew that comparison literature.

## 11. Keyword scans
Scope: the ABSTRACT only (case-insensitive substrings). They say nothing about the body.
- 0 hits: rapp, saleh, volterra, back-off, backoff, adjacent, leakage, emission, sensing, radar, isac, clipping, crest, pulse, efficiency, dc power, low-earth, leo, saturat, mmse, sinr, symbol error, bound, dual, power.
- 1 hit: amplifier; linear (inside "nonlinear").
- No full-text scan was possible.

## To obtain through a library
"Constant-Envelope Precoding for Satellite Systems", IEEE ICASSP 2020, pp. 8807-8811, DOI 10.1109/icassp40776.2020.9053717; or the free author copy, orbilu.uni.lu handle 10993/46216. Check: simulation section (amplifier model, back-off of the MMSE baseline, power normalisation, metric) and the constant-amplitude constraint.
