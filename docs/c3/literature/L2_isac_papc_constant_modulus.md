# L2 — ISAC transmit design under per-antenna power and constant-modulus constraints

Literature cluster L2 (`isac_papc_constant_modulus`) for C3, "payload-aware ISAC transmit design for LEO satellites".
Companion file: `L2.bib` (52 entries, same keys as below). Formulation referred to: `docs/c3/FORMULATION.md` v0.1.
Date of all searches and downloads: 2026-12-22.

Read levels used in this note:

- **A** — full text downloaded (arXiv version stated) and the model, problem formulation, main results and the
  proofs relied on were read. Simulation sections were read only where a number is quoted.
- **A\*** — full text downloaded, but only the sections named in the per-work note were read.
- **B** — abstract only (source of the abstract stated).
- **C** — title and metadata only. No work in the final table is at level C; every entry has at least an abstract.

All A/A\* readings are of **arXiv versions**. The published IEEE versions could not be reached (see section 7), so
theorem and equation numbers below are those of the arXiv version named, and may differ in the journal version.

---

## 1. Scope and search log

### 1.1 Scope

In scope: transmit-side ISAC / dual-function radar-communication (DFRC) design theory with (i) a per-antenna power
constraint (PAPC), (ii) a constant-modulus (CM) or constant-envelope (CE) constraint, (iii) symbol-level precoding
(SLP), (iv) low-PAPR waveforms; the semidefinite-relaxation (SDR) tightness results that these designs rely on; the
standard transmit-side sensing metrics (beampattern matching, illumination gain, Cramér–Rao bound). Communication-only
CE precoding is included where it is the only source of a number the thesis needs (power penalty of CE, back-off
comparison). Amplifier-distortion-aware ISAC works found on the way are recorded briefly because they bound the
novelty of RQ2; a full treatment belongs to the amplifier cluster.

Out of scope here: LEO/NTN-specific ISAC (other cluster), amplifier modelling and Bussgang theory (other cluster),
receive processing, RIS, hybrid beamforming as such.

### 1.2 Sources and method

Only `export.arxiv.org` (API), `arxiv.org` (PDF), `api.openalex.org` and `api.crossref.org` were used. IEEE Xplore,
Google Scholar, Semantic Scholar and institutional repositories are not reachable from this environment.
Client string `isac-lit-check/0.1`; at most one arXiv request per second. No names or project identifiers were sent.

PDF text was extracted with `lit_tools/pdf2txt.py` (pypdf). Extracted text loses most mathematical typesetting, so
every equation in section 4 was re-typed by hand from the extracted text and checked for internal consistency; two
derived expressions were checked numerically (section 4.4).

### 1.3 Queries (all on 2026-12-22)

arXiv API (`search_query=`), seed lookups:

- `ti:"Toward dual-functional radar-communication systems"` → 1711.05220
- `ti:"Joint transmit beamforming for multiuser MIMO communications and MIMO radar"` → 1912.03420
- `id_list=2101.12530` (title search with the accented "Cramér" returned nothing) → confirmed
- `ti:"Optimal transmit beamforming for integrated sensing and communication"` → 2104.11871
- `ti:"symbol-level precoding" AND (ti:radar OR ti:sensing OR ti:ISAC OR ti:"dual-functional")` → 2108.05043 and 9 others
- `ti:"MU-MIMO Communications with MIMO Radar"` → 1707.00519

arXiv API, topic searches:

- `ti:"constant modulus" AND (ti:radar OR ti:sensing OR ti:ISAC OR ti:"dual-functional") AND (ti:communication OR ...)`
- `(ti:"constant envelope" OR ti:"constant-envelope" OR ti:"low-PAPR" OR ti:PAPR) AND (ti:ISAC OR ti:"integrated sensing" OR ti:"dual-functional" OR ti:"radar-communication")`
- `abs:"per-antenna power" AND (abs:"sensing and communication" OR abs:"radar-communication" OR abs:ISAC OR abs:DFRC)`
- `abs:"per-antenna power" AND abs:"sensing"`; `ti:"per-antenna" AND (ti:sensing OR ti:radar OR ti:ISAC)`
- `abs:"constant envelope" AND abs:"sensing" AND abs:"precoding"` (no result)
- `all:"constructive interference" AND all:"constant modulus" AND all:radar`
- `all:"one-bit" AND all:"dual-functional radar-communication"`
- `ti:"constant envelope precoding" AND au:Larsson`; `ti:"constant envelope precoding" AND au:Masouros`
- `ti:"Distortion-Aware" AND (ti:ISAC OR ti:"Integrated Sensing")`
- `ti:"nonlinear" AND ti:"power amplifier" AND (ti:ISAC OR ti:sensing OR ti:radar)`
- `au:Attiah AND au:"Wei Yu" AND (ti:sensing OR ti:ISAC)`
- title lookups for: Rate-Splitting DFRC satellite systems; Random ISAC signals; Waveforms for the massive MIMO
  downlink; Spatial characteristics of distortion; Optimal beamforming for MIMO DFRC with covariance constraints;
  Quantized constant-envelope precoding / waveform design; Massive MIMO-ISAC with 1-bit ADCs/DACs.

OpenAlex (`/works?search=`):

- `Cramér-Rao bound optimization for joint radar-communication beamforming`
- `per-antenna power constraint integrated sensing and communication beamforming`
- `per-antenna power constraint dual-functional radar-communication beamforming`
- `"per-antenna" ISAC beamforming semidefinite relaxation rank-one`
- `constant envelope precoding integrated sensing and communication`
- `constant envelope precoding dual-functional radar communication`
- `constant modulus waveform dual-functional radar-communication`
- `power amplifier nonlinearity integrated sensing and communication beamforming distortion-aware`
- `symbol-level precoding nonlinear power amplifier integrated sensing and communication constant envelope back-off`
- `ISAC waveform power amplifier efficiency back-off constant modulus versus linear precoding sensing`
- `per-antenna power constraint MIMO radar communication joint beamforming closed-form optimal structure` (2022 onward)
- title lookups for the classical references (Stoica 2007, Fuhrmann 2008, Yu and Lan 2007, Huang and Palomar 2010,
  Luo et al. 2010).
- forward-citation searches with `filter=cites:<id>`: works citing Liu et al. 2020 (W3038047043) matching
  `power amplifier`, `per-antenna power`, `satellite`; works citing R. Liu et al. 2021 (W3193225878) matching
  `power amplifier`, `constant envelope satellite`; works citing Hua et al. 2023 (W4361801952) matching
  `nonlinear amplifier back-off`.

Crossref (`/works?query.bibliographic=` then `/works/<doi>`): one lookup per table entry with a DOI; the BibTeX
fields come from these responses.

### 1.4 Limits of the search

Keyword search through two APIs is not a systematic review. The arXiv API searches titles, abstracts and metadata
only, not full text. Forward citations were sampled by keyword, not enumerated (Liu et al. 2020 has 1179 citing
works in OpenAlex). A statement below of the form "not found" means: not found by the queries in 1.3.

Titles that appeared in results and were **not examined** (listed so that nobody mistakes them for checked work):
arXiv 2611.06235 "One ISAC Array, Two Worst Cases: Hardware Impairments in Beamforming and AoA Estimation";
arXiv 2405.15553 "Massive MIMO-ISAC System With 1-Bit ADCs/DACs"; arXiv 2306.14702 "Deep Unfolding Enabled Constant
Modulus Waveform Design for Joint Communications and Sensing"; DOI 10.1109/lwc.2026.3748523 "Graph Neural
Network-Based Real-Time Hybrid Beamforming for Distortion-Aware ISAC"; DOI 10.1109/tvt.2026.3686270 "LEO
Satellite-Enabled ISAC: Bistatic Framework and Beamforming Design" (belongs to the LEO cluster).

---

## 2. Table of works

"Verified by" names the API that returned the record: CR = Crossref DOI record, AX = arXiv API record,
OA = OpenAlex record, PDF = file downloaded from arxiv.org and opened.

### 2.1 ISAC beamforming, covariance design and SDR tightness

| Key | Work | Identifier | Read | Verified by |
|---|---|---|---|---|
| `liu2018dualfunctional` | F. Liu, Zhou, Masouros, Li, Luo, Petropulu, "Toward dual-functional radar-communication systems: optimal waveform design", IEEE TSP 66(16), 2018 | doi:10.1109/TSP.2018.2847648; arXiv:1711.05220v1 | A | CR, AX, PDF |
| `liu2018mumimo` | F. Liu, Masouros, Li, Sun, Hanzo, "MU-MIMO communications with MIMO radar: from co-existence to joint transmission", IEEE TWC 17(4), 2018 | doi:10.1109/TWC.2018.2803045; arXiv:1707.00519v1 | A\* | CR, AX, PDF |
| `liu2020joint` | X. Liu, Huang, Shlezinger, Liu, Zhou, Eldar, "Joint transmit beamforming for multiuser MIMO communications and MIMO radar", IEEE TSP 68, 2020 | doi:10.1109/TSP.2020.3004739; arXiv:1912.03420v2 | A | CR, AX, PDF |
| `liu2022cramerrao` | F. Liu, Y.-F. Liu, Li, Masouros, Eldar, "Cramér-Rao bound optimization for joint radar-communication beamforming", IEEE TSP 70, 2022 | doi:10.1109/TSP.2021.3135692; arXiv:2101.12530v1 | A | CR, AX, PDF |
| `hua2023optimal` | Hua, Xu, Han, "Optimal transmit beamforming for integrated sensing and communication", IEEE TVT 72(8), 2023 | doi:10.1109/TVT.2023.3262513; arXiv:2104.11871v4 | A | CR, AX, PDF |
| `attiah2026many` | Attiah, Yu, "How many simultaneous beamformers are needed for integrated sensing and communications?", IEEE TIT 72, 2026 | doi:10.1109/TIT.2026.3704936; arXiv:2507.14982v3 | A\* | CR, AX, PDF |
| `attiah2026uplinkdownlink` | Attiah, Yu, "Uplink-downlink duality for beamforming in integrated sensing and communications", IEEE JSAIT, 2026 | doi:10.1109/JSAIT.2026.3693910; arXiv:2509.13661v2 | B (AX abstract; one introduction paragraph of the PDF) | CR, AX, PDF |
| `attiah2024beamforming` | Attiah, Yu, "Beamforming design for integrated sensing and communications using uplink-downlink duality", IEEE ISIT 2024 | doi:10.1109/ISIT57864.2024.10619361; arXiv:2404.13392v1 | B (AX abstract) | CR, AX |
| `yang2025optimal` | Yang, Wang, Ni, Jiang, "Optimal beamforming for MIMO DFRC systems with transmit covariance constraints", IEEE TSP, 2025 | doi:10.1109/TSP.2025.3529722; arXiv:2303.02888v2 | B (PDF abstract) | CR, AX, PDF |
| `lu2024random` | Lu, Liu, Dong, Xiong, Xu, et al., "Random ISAC signals deserve dedicated precoding", IEEE TSP, 2024 | doi:10.1109/TSP.2024.3427373; arXiv:2311.01822v2 | B (PDF abstract; one introduction paragraph) | CR, AX, PDF |

### 2.2 ISAC with per-antenna (per-feed) power constraints

| Key | Work | Identifier | Read | Verified by |
|---|---|---|---|---|
| `xu2021ratesplitting` | Xu, Clerckx, Chen, Mao, Zhang, "Rate-splitting multiple access for multi-antenna joint radar and communications", IEEE JSTSP 15(6), 2021 | doi:10.1109/JSTSP.2021.3110312; arXiv:2103.07914v1 | B (PDF abstract; constraint line only) | CR, AX, PDF |
| `yin2022ratesplitting` | Yin, Clerckx, "Rate-splitting multiple access for dual-functional radar-communication satellite systems", IEEE WCNC 2022 | doi:10.1109/WCNC51071.2022.9771644; arXiv:2203.14067v1 | A\* | CR, AX, PDF |
| `liu2020range` | F. Liu, Masouros, Ratnarajah, Petropulu, "On range sidelobe reduction for dual-functional radar-communication waveforms", IEEE WCL 9(9), 2020 | doi:10.1109/LWC.2020.2997959; arXiv:1908.04650v1 | B (PDF abstract) | CR, AX, PDF |
| `li2023spatial` | Li, Lin, Wu, Zhu, "Spatial beamforming design for ISAC systems under per antenna power constraint", IEEE SPAWC 2023 | doi:10.1109/SPAWC53906.2023.10304439 | B (OA abstract) | CR, OA |
| `wang2023qosaware` | Wang, Li, Al-Dhahir, Kim, Wong, "QoS-aware precoder optimization for radar sensing and multiuser communications under per-antenna power constraints", IEEE TSP 71, 2023 | doi:10.1109/TSP.2023.3279580 | B (OA abstract) | CR, OA |

### 2.3 Classical references the above build on

| Key | Work | Identifier | Read | Verified by |
|---|---|---|---|---|
| `stoica2007probing` | Stoica, Li, Xie, "On probing signal design for MIMO radar", IEEE TSP 55(8), 2007 | doi:10.1109/TSP.2007.894398 | B (OA abstract) | CR, OA |
| `fuhrmann2008transmit` | Fuhrmann, San Antonio, "Transmit beamforming for MIMO radar systems using signal cross-correlation", IEEE TAES 44(1), 2008 | doi:10.1109/TAES.2008.4516997 | B (OA abstract) | CR, OA |
| `bekkerman2006target` | Bekkerman, Tabrikian, "Target detection and localization using MIMO radars and sonars", IEEE TSP 54(10), 2006 | doi:10.1109/TSP.2006.879267 | B (OA abstract) | CR, OA |
| `li2008range` | Li, Xu, Stoica, Forsythe, Bliss, "Range compression and waveform optimization for MIMO radar: a Cramér-Rao bound based study", IEEE TSP 56(1), 2008 | doi:10.1109/TSP.2007.901653 | B (OA abstract) | CR, OA |
| `yu2007transmitter` | Yu, Lan, "Transmitter optimization for the multi-antenna downlink with per-antenna power constraints", IEEE TSP 55(6), 2007 | doi:10.1109/TSP.2006.890905 | B (OA abstract) | CR, OA |
| `huang2010rankconstrained` | Huang, Palomar, "Rank-constrained separable semidefinite programming with applications to optimal beamforming", IEEE TSP 58(2), 2010 | doi:10.1109/TSP.2009.2031732 | B (OA abstract) | CR, OA |
| `luo2010semidefinite` | Luo, Ma, So, Ye, Zhang, "Semidefinite relaxation of quadratic optimization problems", IEEE SPM 27(3), 2010 | doi:10.1109/MSP.2010.936019 | B (OA abstract) | CR, OA |
| `pataki1998rank` | Pataki, "On the rank of extreme matrices in semidefinite programs and the multiplicity of optimal eigenvalues", Math. Oper. Res. 23(2), 1998 | doi:10.1287/moor.23.2.339 | B (OA abstract) | CR, OA |

### 2.4 Symbol-level precoding, constant-modulus and low-PAPR ISAC waveforms

| Key | Work | Identifier | Read | Verified by |
|---|---|---|---|---|
| `liu2021dualfunctional` | R. Liu, M. Li, Q. Liu, Swindlehurst, "Dual-functional radar-communication waveform design: a symbol-level precoding approach", IEEE JSTSP 15(6), 2021 | doi:10.1109/JSTSP.2021.3111438; arXiv:2108.05043v1 | A | CR, AX, PDF |
| `wang2025symbolscaling` | Wang, Hu, Li, Masouros, Wong, Yang, "Symbol-scaling based interference exploitation in ISAC systems: from symbol level to block level", IEEE TWC 24(3), 2025 | doi:10.1109/TWC.2024.3521584 | B (OA abstract) | CR, OA |
| `liu2019dualfunctional` | F. Liu, Masouros, Griffiths, "Dual-functional radar-communication waveform design under constant-modulus and orthogonality constraints", SSPD 2019 | doi:10.1109/SSPD.2019.8751644; arXiv:1904.05917v1 | B (PDF abstract) | CR, AX, PDF |
| `liu2021constantmodulus` | X. Liu, Huang, Liu, Zhou, "Constant modulus waveform design for joint multiuser MIMO communication and MIMO radar", IEEE WCNC Workshops 2021 | doi:10.1109/WCNCW49093.2021.9420010 | B (OA abstract) | CR, OA |
| `wu2023constantmodulus` | Wu, Tang, Wang, "Constant-modulus waveform design for dual-function radar-communication systems in the presence of clutter", IEEE TAES, 2023 | doi:10.1109/TAES.2023.3234927; arXiv:2302.14263v1 | B (PDF abstract) | CR, AX, PDF |
| `lee2024constant` | Lee, Das, Love, Brinton, Krogmeier, "Constant modulus waveform design with block-level interference exploitation for DFRC systems", IEEE ICC 2024 | doi:10.1109/ICC51166.2024.10622431; arXiv:2310.10804v7 | B (PDF abstract) | CR, AX, PDF |
| `lee2024spacetime` | Lee, Das, Love, Brinton, Krogmeier, "Constant modulus waveform design with space-time sidelobe reduction for DFRC systems", preprint, 2024 | arXiv:2406.18951v5 | B (PDF abstract) | AX, PDF |
| `cui2014mimo` | Cui, Li, Rangaswamy, "MIMO radar waveform design with constant modulus and similarity constraints", IEEE TSP 62(2), 2014 | doi:10.1109/TSP.2013.2288086 | B (OA abstract) | CR, OA |
| `bazzi2023integrated` | Bazzi, Chafii, "On integrated sensing and communication waveforms with tunable PAPR", IEEE TWC, 2023 | doi:10.1109/TWC.2023.3250263; arXiv:2210.02892v2 | B (PDF abstract) | CR, AX, PDF |
| `hu2021mimoofdm` | Hu, Masouros, Liu, Nissel, "MIMO-OFDM dual-functional radar-communication systems: low-PAPR waveform design", preprint, 2021 | arXiv:2109.13148v1 | B (PDF abstract) | AX, PDF |
| `chen2024joint` | Chen, Wen, Huang, Liang, Li, Zhang, Hong, "Joint design of ISAC waveform under PAPR constraints", China Communications 21(7), 2024 | doi:10.23919/jcc.fa.2023-0156.202407; arXiv:2311.11594v3 | B (PDF abstract) | CR, AX, PDF |
| `cheng2021transmit` | Cheng, Shi, He, Liao, "Transmit sequence design for dual-function radar-communication system with one-bit DACs", IEEE TWC 20(9), 2021 | doi:10.1109/TWC.2021.3070586 | B (OA abstract) | CR, OA |
| `keung2025onebit` | Keung, Cheng, Ma, "One-bit sigma-delta DFRC waveform design: using quantization noise for radar probing", IEEE ICC 2025 | doi:10.1109/ICC52391.2025.11160769; arXiv:2501.15868v1 | B (PDF abstract) | CR, AX, PDF |
| `wu2025quantized` | Wu, Liu, Chen, Masouros, "Quantized constant-envelope waveform design for massive MIMO DFRC systems", IEEE JSAC 43(4), 2025 | doi:10.1109/JSAC.2025.3531562; arXiv:2403.06185v1 | B (OA abstract) | CR, AX, OA |

### 2.5 Communication-only constant-envelope precoding and amplifier-aware comparisons

| Key | Work | Identifier | Read | Verified by |
|---|---|---|---|---|
| `mohammed2012constant` | Mohammed, Larsson, "Constant envelope precoding for power-efficient downlink wireless communication in multi-user MIMO systems using large antenna arrays", IEEE ICASSP 2012 | doi:10.1109/ICASSP.2012.6288534; arXiv:1111.1191v1 | B (PDF abstract) | CR, AX, PDF |
| `mohammed2013perantenna` | Mohammed, Larsson, "Per-antenna constant envelope precoding for large multi-user MIMO systems", IEEE TCOM 61(3), 2013 | doi:10.1109/TCOMM.2013.012913.110827; arXiv:1201.1634v2 | A\* | CR, AX, PDF |
| `masouros2015exploiting` | Masouros, Zheng, "Exploiting known interference as green signal power for downlink beamforming optimization", IEEE TSP 63(14), 2015 | doi:10.1109/TSP.2015.2430839 | B (OA abstract) | CR, OA |
| `amadori2017constant` | Amadori, Masouros, "Constant envelope precoding by interference exploitation in phase shift keying-modulated multiuser transmission", IEEE TWC 16(1), 2017 | doi:10.1109/TWC.2016.2626279 | B (OA abstract) | CR, OA |
| `liu2017efficient` | F. Liu, Masouros, Amadori, Sun, "An efficient manifold algorithm for constructive interference based constant envelope precoding", IEEE SPL 24(10), 2017 | doi:10.1109/LSP.2017.2748230; arXiv:1706.02900v1 | B (PDF abstract) | CR, AX, PDF |
| `jedda2018quantized` | Jedda, Mezghani, Swindlehurst, Nossek, "Quantized constant envelope precoding with PSK and QAM signaling", IEEE TWC 17(12), 2018 | doi:10.1109/TWC.2018.2873386; arXiv:1801.09542v1 | B (AX abstract) | CR, AX |
| `mollen2016waveforms` | Mollén, Larsson, Eriksson, "Waveforms for the massive MIMO downlink: amplifier efficiency, distortion and performance", IEEE TCOM 64(12), 2016 | doi:10.1109/TCOMM.2016.2557781; arXiv:1510.01397v1 | A\* | CR, AX, PDF |
| `mollen2018spatial` | Mollén, Gustavsson, Eriksson, Larsson, "Spatial characteristics of distortion radiated from antenna arrays with transceiver nonlinearities", IEEE TWC 17(10), 2018 | doi:10.1109/TWC.2018.2861872; arXiv:1711.02439v2 | B (AX abstract; PDF text extraction failed) | CR, AX |

### 2.6 ISAC with amplifier distortion or hardware impairments (pointers; bound the novelty of RQ2)

| Key | Work | Identifier | Read | Verified by |
|---|---|---|---|---|
| `zhang2026distortionaware` | Zhang, Xiu, Yeoh, Liu, Wu, Wei, "Distortion-aware hybrid beamforming for integrated sensing and communication", IEEE Commun. Lett., 2026 | doi:10.1109/LCOMM.2025.3649126; arXiv:2507.14018v1 | A\* | CR, AX, PDF |
| `salman2025hardware` | Salman, Björnson, Demir, "Hardware distortion aware precoding for ISAC systems", Asilomar 2025 | doi:10.1109/IEEECONF67917.2025.11443693; arXiv:2512.02153v1 | A\* | CR, AX, PDF |
| `he2024beamforming` | He, Yang, Xu, Huang, Wang, You, "Beamforming optimization for multiuser ISAC with transceiver hardware impairments", IEEE WCNC 2024 | doi:10.1109/WCNC57260.2024.10571197 | B (OA abstract) | CR, OA |
| `he2026beamforming` | He, Xu, Yang, Huang, Wang, Yuen, "Beamforming optimization for multiuser and multi-target ISAC with transceiver hardware impairments", IEEE TWC 25, 2026 | doi:10.1109/TWC.2026.3655924 | B (OA abstract) | CR, OA |
| `dai2026multiuser` | Dai, Dai, Yang, Huang, Chen, Zhang, Gui, "Multi-user ISAC beamforming considering hardware impairments of linear power amplifiers", IEEE WCNC Workshops 2026 | doi:10.1109/WCNCW67598.2026.11555318 | B (OA abstract) | CR, OA |
| `zhang2026paaware` | Zhang, Huang, Reissland, Maiwald, Franchi, Weigel, "PA-aware partially-connected hybrid beamforming design for wideband integrated sensing and communication", IEEE J. Microwaves 6(5), 2026 | doi:10.1109/JMW.2026.3728101 | B (OA abstract) | CR, OA |
| `akca2024integrated` | Akca, Memişoğlu, Çırpan, Arslan, "Integrated sensing and communication with power amplifier impairment", ICCSPA 2024 | doi:10.1109/ICCSPA61559.2024.10794378 | B (OA abstract) | CR, OA |

Totals: 52 works; 5 at level A, 7 at level A\*, 40 at level B, 0 at level C.

---

## 3. Per-work notes

Page numbers are PDF pages of the arXiv version named in section 2. Quotes are verbatim; line-break hyphenation and
the spacing artefacts of text extraction were removed, nothing else.

### 3.1 `liu2020joint` — X. Liu et al., TSP 2020 (A; arXiv v2: Sections I–IV-B, V setup, V-A, Appendix A)

**Model.** Uniform linear array, M antennas (thesis: N), K single-antenna users, narrowband. Transmit signal
x[n] = W_r s[n] + W_c c[n] (eq. 1) with M dedicated radar streams (W_r is M×M) and K data streams, all uncorrelated
and unit power, so R = W_r W_r^H + W_c W_c^H (eq. 6). Users do not cancel the radar streams: the SINR (eq. 21) has
the radar streams in the denominator. Simulations use M = 10, P_t = 1 and "a Rayleigh fading model, i.e., the entries
of H are i.i.d. standard complex normal" (p. 8–9).

**Constraint.** Per-antenna power as an equality, [R]_mm = P_t/M for all m (eq. 7). Motivation (p. 4): "we require
that the transmit waveform satisfies a per-antenna power constraint, namely, that the transmit power of each antenna
is identical. The per-antenna power constraint settles with the common practice that radar waveforms should be
transmitted with their maximal available power [50]". No amplifier model. The introduction notes (p. 1) that "the
requirements of radar and communications may be quite distinct in terms of, e.g., power amplifiers operation mode".

**Sensing metric.** Beampattern loss of Stoica et al.: mean-square matching error to a desired pattern with a free
scaling factor (eq. 12) plus weighted mean-square cross-correlation between target directions (eq. 13); convex
quadratic in (R, scaling).

**Problem.** Minimise the loss over W subject to R = W W^H, per-antenna equality, SINR_k ≥ Γ (eq. 26). Convex
relaxation in the variables (R, R_1, …, R_K) with R − Σ_k R_k ⪰ 0 (eq. 32).

**Result (tightness).** Theorem 1 (p. 7): "There exists a global optimum for (32), denoted by R̃, R̃_1, …, R̃_K,
satisfying rank(R̃_k) = 1, k = 1, …, K." The proof (Appendix A, p. 14) is constructive: keep R, replace each R_k by
w_k w_k^H with w_k = (h_k^H R_k h_k)^{-1/2} R_k h_k (eq. 33/48). This preserves h_k^H R_k h_k, and R_k − w_k w_k^H ⪰ 0
by Cauchy–Schwarz, so the residual R − Σ_k w_k w_k^H stays positive semidefinite and is given to the radar streams by
a Cholesky factorisation (eq. 34). Caveat stated by the authors (p. 7): "Theorem 1 only states that the rank-one
global optimum exists. Generally, the global optimum to (32) may not be unique and convex optimization software may
not give a rank-one solution."

**Other results.** Stated worst-case complexity of the relaxed problem: O(K^6.5 M^6.5 log(1/ε)) (p. 7). A
zero-forcing variant with lower cost (Section IV-C, not read in detail). Degrees of freedom (p. 9–10): without
dedicated streams "the rank of covariance matrix cannot exceed K"; for their three-beam pattern "rank of the optimal
radar-only covariance R_0 is 4".

**Relevance.** This is the direct ancestor of D1: per-element power, dedicated sensing streams, SINR constraints,
tight relaxation. Differences from the thesis: equality rather than inequality, ULA, Rayleigh channels, beampattern
matching rather than illumination gain, no amplifier.

### 3.2 `hua2023optimal` — Hua, Xu, Han, TVT 2023 (A; arXiv v4: abstract, Sections III-B/C, IV-A/B/C, Appendix C)

**Model.** ULA with N antennas, K users, x = Σ_k t_k s_k + s_0 with a dedicated radar signal of covariance R_d.
Two receiver types: Type-I cannot cancel the radar signal, Type-II can.

**Constraint.** Sum power: tr(Σ_k T_k + R_d) = P_0 for matching (eq. 13c), ≤ P_0 for max-min (eq. 23d). Footnote 5
(p. 5): "this paper considers the sum-power constraint at the BS versus the per-antenna power constraints in [13]
since it has been widely adopted in wireless communication networks" ([13] is `liu2020joint`).

**Sensing metrics.** (a) Beampattern matching error (eq. 12). (b) "Minimum weighted beampattern gain": maximise t
subject to a(θ)^H (R_d + Σ_k t_k t_k^H) a(θ) ≥ η_θ t for all θ in a set Θ of sensing angles (P4, eq. 23). Metric (b)
is exactly S1 of the formulation with weights.

**Results (tightness with dedicated signal).** Propositions 1, 2 and 5: the relaxations of the matching and max-min
problems, for both receiver types, always have an optimal solution with rank-one T_k. Authors (p. 6): "with the
addition of dedicated radar signal, there always exist optimal rank-one solutions to (SDR1) and (SDR2), and thus the
Gaussian randomization is not needed." Proposition 1 is proved by reference to `liu2020joint`, Theorem 1.

**Results (is the dedicated signal needed?).** Proposition 3: for Type-I receivers the relaxation without radar
signal has the same optimal value as the relaxation with it (move R_d into the T_k). Propositions 4 and 7: if the user
channels are line of sight on a ULA, h_i = [1, e^{jφ_i}, …, e^{j(N−1)φ_i}]^T, the relaxation without radar signal is
tight. Conclusion (p. 7): "with Type-I receivers, the radar signals are not needed in this special case with LOS
communication channels, i.e., the DoFs provided by information signals are sufficient".

**How Proposition 4 is proved (Appendix C, p. 13–14).** Each high-rank T_k is replaced by a rank-one matrix that
produces the same beampattern at every angle, using spectral factorisation: "According to the Riesz-Fejer theorem
[64], there exists a vector … that is independent of φ_i such that for all φ_i …" the two patterns coincide (eq. 45).
The sum-power constraint is then shown to be preserved by integrating the pattern over φ (eq. 46): "we show that the
aforementioned reconstructed rank-one solution meets the sum-power constraint at the BS."

**Relevance and limit.** The thesis has line-of-sight users and Type-I receivers, so this result looks applicable,
but the proof uses two things the thesis does not have: a one-dimensional (Vandermonde) array, and a sum-power
constraint. See section 6, item 2.

**Numerical statement in the abstract:** the max-min design "significantly outperforms the beampattern matching
design, in terms of much higher beampattern gains at the worst-case sensing angles and much lower computational
complexity".

### 3.3 `liu2022cramerrao` — F. Liu et al., TSP 2022 (A; arXiv v1, title there ends "…Design": Sections II, III-A, III-C, IV-C, Appendix D opening)

**Model.** Monostatic, N_t transmit and N_r receive antennas (ULA, half wavelength), echo Y_R = G X + Z_R (eq. 1),
point target G = α b(θ) a^H(θ) (eq. 2), or extended target with unstructured G. X = W_D S_C carries only the K data
streams in the point-target case; sample covariance R_X = (1/L) X X^H = W_D W_D^H under the assumption
(1/L) S_C S_C^H = I_K (eq. 5, 8). Channels in the analysis are random with independent entries.

**Constraint.** Total power ‖W_D‖_F² ≤ P_T. No per-antenna constraint anywhere in the paper.

**Metric.** CRB of the angle with unknown complex amplitude (eq. 4), written out in section 4.3 below.

**Results.** Proposition 1 (p. 5): minimising CRB(θ) is equivalent to a semidefinite program with a 2×2 linear
matrix inequality in R_X (eq. 29). Theorem 2 (p. 5–6): for the multi-user point-target relaxation (eq. 32),
"Under the condition that H Ā is of full column rank, the optimal solution {W_k}_{k=1}^K always satisfies
rank(W_k) = 1, ∀k", with Ā = [a, ȧ] (W_k there is the relaxed covariance of user k, R_k in section 4.1). Remark (p. 6): "as we consider a random channel H whose entries are independently distributed, the
condition that H Ā is of full column rank almost always holds for K ≥ 2." Extended target: dedicated probing streams
are added to make R_X full rank, and Theorem 4 (p. 7) recovers rank-one communication beamformers by the construction
of `liu2020joint` ("Proof. See [10]").

**Relevance.** Source of S2 and of its convex form. Limits: one angle (ULA), total power, sample covariance treated
as equal to W W^H, random channels in the rank condition. For line-of-sight users the condition "H Ā full column
rank" becomes a statement about the steering vectors of the users against [a(u_t), ȧ(u_t)]; it holds for distinct
directions but degrades as a user approaches the target direction. This last sentence is an inference, not a
statement of the paper.

### 3.4 `liu2018dualfunctional` — F. Liu et al., TSP 2018 (A; arXiv v1: Sections II, III-A/B, IV-A, V-A)

**Model.** N antennas, K users, block of L symbols, X ∈ C^{N×L} designed directly from the desired symbol matrix S
(a symbol-level/block waveform design, not a linear precoder). Flat Rayleigh fading. Communication metric: multi-user
interference energy ‖H X − S‖_F² (eq. 3), linked to a per-user SINR (eq. 4) and a sum rate (eq. 5): "the sum-rate can
be maximized by minimizing the MUI energy" (p. 3).

**Designs.** (i) Omnidirectional: min ‖HX − S‖_F² s.t. (1/L) X X^H = (P_T/N) I (eq. 8), closed form by orthogonal
Procrustes (eq. 9). (ii) Directional: (1/L) X X^H = R_d for a given covariance (closed form, eq. 15). (iii) Trade-off:
min ρ‖HX − S‖_F² + (1−ρ)‖X − X_0‖_F² s.t. (1/L)‖X‖_F² = P_T (eq. 16), solved as a trust-region problem.
(iv) Constant modulus with similarity: min ‖HX − S‖_F² s.t. ‖vec(X − X_0)‖_∞ ≤ η, |x_{i,j}| = sqrt(P_T/N) (eq. 26),
separable per column (eq. 28), solved to global optimality by branch and bound.

**Quote (p. 5).** "the dual-functional RadCom waveform is designed under total power constraints, which is not
guaranteed to generate constant modulus signals."

**Relevance.** Source of the "multi-user interference energy" objective named for D4, and of the definition of the
constant-modulus constraint per element and per symbol. No amplifier model; the benefit of constant modulus is
asserted, not quantified.

### 3.5 `liu2018mumimo` — F. Liu et al., TWC 2018 (A\*; arXiv v1: abstract, problems (19)–(20), Observations 1–2, discussion of Fig. 7)

Shared deployment: all antennas transmit K precoded data streams, **no dedicated radar stream**. Beampattern matching
under SINR constraints with either a total-power or a per-antenna equality constraint (eq. 20c), N = 20 ULA, Rayleigh.

Two statements that matter here:

- Observation 1 (p. 6): the problem "can be relaxed as SDP by omitting the rank-1 constraints. However, it is
  difficult to employ eigenvalue decomposition or Gaussian randomization to yield a solution that satisfies the strict
  equality of per-antenna power constraint."
- Numerical (p. 12, K = 10, discussion of Fig. 7): "the beamforming methods under total power constraints outperform
  the methods that employ per-antenna power constraints with a 1.7dB SINR gain".

The 1.7 dB figure is the only quantified total-versus-per-antenna gap found in this cluster. It is one operating point
(Rayleigh, N = 20, K = 10, no dedicated streams, peak-sidelobe-ratio trade-off), not a region.

### 3.6 `attiah2026many` — Attiah and Yu, TIT 2026 (A\*; arXiv v3: abstract, Theorems 1–3, Corollary 1)

Question: how many beamformers are needed to reach every achievable pair (sensing metric, SINR vector). Sensing metric:
Bayesian Fisher information matrix for L real parameters; total power constraint ("Hereafter, a total power constraint
is imposed", p. 5).

- Theorem 1 (p. 7–8): with cancellation of sensing beams at the users, at most ⌊K + sqrt(L(L+1)/2)⌋ beamformers.
- Theorem 2 (p. 10): without cancellation, at most ⌊sqrt(K² + L(L+1)/2)⌋.
- Corollary 1 (p. 10): without cancellation, if K ≥ L(L+1)/4 then exactly K beamformers suffice, that is, no sensing
  beam is needed.
- Theorem 3 (p. 12): for a sensing metric that depends on the beamformers through d quadratic terms, the bounds are
  ⌊K + sqrt(d)⌋ and ⌊sqrt(K² + d)⌋.
- Abstract, single target without cancellation: "when K = 0 or 1, two beamformers should be used; when K ≥ 2, exactly
  K beamformers should be used, i.e., communication beamformers alone are already sufficient."

Method: rank reduction for semidefinite programs after Pataki. All results are for a total power constraint.

### 3.7 `liu2021dualfunctional` — R. Liu et al., JSTSP 2021 (A; arXiv v1: abstract, Sections II-B/C/D, results summary, conclusions)

**Model.** M antennas (thesis: N), K users, Ω-PSK symbols, one transmit vector x[n] designed per symbol slot.
"h_k ∈ C^M is the Rayleigh fading channel" (p. 3).

**Communication constraint.** Constructive-interference region for PSK (eq. 3):
Re{h_k^H x e^{−j∠s_k}} sin Φ − |Im{h_k^H x e^{−j∠s_k}}| cos Φ ≥ β_k with Φ = π/Ω, where β_k is a required distance to
the decision boundary. The metric is tied to symbol error rate, not to a rate with Gaussian signalling.

**Sensing metric.** Squared error between the *instantaneous* pattern x^H a(θ) a(θ)^H x and a desired pattern, per
symbol (eq. 8).

**Power constraint.** |x_m[n]| = sqrt(P_tot/M) for every antenna and every slot (eq. 9). Quote (p. 5): "this
constant-modulus power constraint holds at the symbol level (i.e., for each time slot), and thus guarantees an
extraordinarily low peak-to-average power ratio (PARR), which is earnestly pursued in commercial radar systems
employing low-cost and non-linear amplifiers."

**Method.** Two algorithms: penalty dual decomposition with majorisation-minimisation and block coordinate descent;
and an augmented Lagrangian on the complex-circle manifold solved by Riemannian BFGS.

**Result (conclusions, p. 15).** "the proposed symbol-level precoding approach provides more accurate angle
estimation and better target detection performance with limited collected signals, as well as lower SER for
multi-user communications compared with conventional block-level precoding methods."

**Relevance.** Closest published form of D4. No amplifier model, no comparison against a backed-off linear design
under equal hardware, Rayleigh channels, ULA.

### 3.8 `mohammed2013perantenna` — Mohammed and Larsson, TCOM 2013 (A\*; arXiv v2: abstract, contributions p. 2–3, system model opening, conclusions p. 16)

Communication only. Per-antenna constant envelope, arbitrary user constellations (the received signals need not be
constant envelope). i.i.d. Rayleigh fading, N much larger than the number of users.

- p. 3: "the extra total transmit power required by the proposed CE precoding scheme is small (roughly 2.0 dB for
  sufficiently large N)."
- p. 16: "Typically, a non-linear power-efficient amplifier is about 4−6 times more power-efficient than a highly
  linear amplifier [11]. Combining this fact with the fact that per-antenna CE signals require an extra 2 dB transmit
  power, we arrive at the conclusion that … a base station having power-efficient amplifiers with CE inputs would
  require 10 log10(4) − 2.0 = 4.0 dB lesser total transmit power".

The 4 dB conclusion uses an assumed efficiency ratio, not an amplifier model. No line-of-sight result was found in
the sections read.

### 3.9 `mollen2016waveforms` — Mollén, Larsson, Eriksson, TCOM 2016 (A\*; arXiv v1: abstract, introduction, Section III-C, Section IV, conclusions)

Communication only; the one work in this cluster that does what RQ3 asks, for massive MIMO without sensing.
100 antennas, 10 or 50 users, 4-tap Rayleigh, pulse shaping (root-raised cosine, roll-off 0.22), signals oversampled
by 7. Amplifier: "modeled by the Rapp model [15], where the phase distortion is neglected" (p. 7), with p = 2 (caption
of Fig. 5), class-B efficiency model (eq. 69): η = (π/4) E[g²(|u|)] / (A_max E[g(|u|)]).

Method: achievable rate with the distortion treated as noise; for each consumed power maximise the sum rate over the
amplifier operating point and a precoder parameter (eq. 70), optionally with an adjacent-channel-leakage limit.

Statements:

- p. 1, on the work of Mohammed and Larsson: "1–2 dB extra radiated power is required to achieve the same sum-rate as
  without an envelope constraint."
- p. 8: "Note that η ≤ π/4, with equality only if the continuous-time input signal u_m(t) has perfectly constant
  envelope and the amplifier operates in saturation."
- p. 10, with ACLR limited to −45 dB: the optimal efficiency is "34 % for discrete-time constant-envelope precoding
  and 27 % for maximum-ratio and zero-forcing precoding … This corresponds to a backoff of 8 dB and 11 dB
  respectively."
- p. 9–10: discrete-time CE precoding "seems to consume roughly the same amount of power as the conventional
  precoding schemes, both when the ACLR is constrained and when it is not, at least for low to medium rate
  requirements."
- Conclusions (p. 10): "For the simplistic power amplifier model used, simulations have shown that the amplifiers of
  the base station consume the same amount of power when using low-PAR precoding as when using the optimal
  conventional precoder."

Two consequences for the thesis: a signal that is constant envelope at symbol-rate samples is not constant envelope
after pulse shaping and still needs back-off; and in this (Rayleigh, communication-only) setting the outcome of the
comparison was a tie in consumed power, not a win for constant envelope.

### 3.10 `yin2022ratesplitting` — Yin and Clerckx, WCNC 2022 (A\*; arXiv v1: abstract, introduction paragraph p. 1–2, constraint and problem (17) p. 2–3)

Multibeam satellite DFRC with rate splitting; minimise the trace of the CRB matrix subject to user rate constraints
and diag(P P^H) = (P_t/N_t) 1 (eq. 17b). Quote (p. 2): "Due to the lack of flexibility in sharing energy resources
amongst satellite feeds, we consider a per-feed available power constraint". No amplifier model was seen in the
sections read. This shows that a per-feed equality constraint is already the convention in satellite DFRC; a detailed
reading belongs to the LEO cluster.

### 3.11 `zhang2026distortionaware` — Zhang et al., IEEE Commun. Lett. 2026 (A\*; arXiv v1: Sections I–II, opening of III, simulation parameters)

Partially connected hybrid array (ULA), K users, one point target, multipath user channels. Amplifier: "we consider a
third-order polynomial to model the PA nonlinearity" (p. 2) with Bussgang decomposition φ(x) = B x + e,
B = β_1 I + 2β_3 (F F^H ∘ I) (eq. 6), C_e = 2|β_3|² F F^H ∘ |F F^H|² (eq. 7). User metric: signal-to-interference-noise-
and-distortion ratio (eq. 9). Sensing metric: log2(1 + γ_s) with the distortion **in the denominator** of γ_s
(eq. 11). Objective: weighted sum of user rates and the sensing term (eq. 14); constraint: total amplified power
E‖φ(F s)‖² = P_tot (eq. 14c). No dedicated sensing stream ("the BS can sense the target via the communication signals",
p. 1). Simulation coefficients β_1 = 1.14 − 0.08j, β_3 = −0.08 + 0.1j (p. 4).

Gap statement by the authors (p. 1): "we note that existing ISAC-related references usually assume perfect linear
amplification."

Not in this paper (in the sections read): per-element saturation, a saturating amplifier model, back-off as a
variable, dedicated sensing streams, a trade-off front, line-of-sight planar array.

### 3.12 `salman2025hardware` — Salman, Björnson, Demir, Asilomar 2025 (A\*; arXiv v1: Sections I–III)

Monostatic ISAC with clutter, K users (correlated Rayleigh), one dedicated sensing stream. Distortion model (p. 2):
"we adopt the uncorrelated additive distortion model", R_t = κ_t (ρ_tot/M) I_M, justified by the remark that "the
uncorrelated distortion model becomes practical if the number of transmitted streams increases, since the distortion
is radiated in approximately (K + 1)² directions". Receiver distortion proportional to received power. Metric: sensing
signal-to-clutter-plus-noise ratio in closed form; design: stay close to a communication precoder subject to a
sensing constraint and total power; alternative power-allocation design. Abstract: hardware impairments' "effect on
sensing performance remains unexplored".

The isotropic distortion model is the opposite regime from a line-of-sight payload with few beams; compare the
abstract of `mollen2018spatial`: "if the input signal to the amplifiers has a dominant beam, the distortion is
beamformed in the same way as that beam. When there are multiple beams without any one being dominant, it is shown
that the distortion is practically isotropic."

### 3.13 Works at level B (abstract only) — one line each, nothing beyond the abstract

- `xu2021ratesplitting`: rate splitting DFRC with an additional radar sequence; weighted sum rate and beampattern
  error "subject to the per antenna power constraint"; ADMM. The constraint in the PDF is diag(P P^H) = (P_t/N_t) 1.
- `liu2020range`: weighted communication and radar metrics with range-sidelobe control "under per-antenna power
  budget"; manifold first-order algorithm.
- `li2023spatial`: precoding under PAPC with signal-dependent clutter; fractional programming with block coordinate
  descent, and a manifold algorithm for large arrays. Abstract: "the per antenna power constraint (PAPC) is actually
  more realistic than the sum power antenna constraint".
- `wang2023qosaware`: maximise radar SINR under user SINR and "per-antenna power budget"; distance-majorisation
  algorithm with closed-form steps and "a much lower computational complexity than the widely-adopted semidefinite
  relaxation (SDR)-based algorithm".
- `yang2025optimal`: maximise weighted sum rate under a prescribed transmit covariance; closed form for one user,
  block coordinate descent with orthogonal Procrustes steps for several users.
- `attiah2026uplinkdownlink`, `attiah2024beamforming`: Bayesian CRB minimisation under SINR constraints by an
  uplink-downlink duality with possibly negative dual noise; total power. The introduction of the first cites the
  classical per-antenna duality of `yu2007transmitter` as background, not as a result of the paper.
- `lu2024random`: with random data the sample covariance is random; defines an ergodic sensing error and designs
  precoders for it. Introduction (p. 2): "many previous studies treat the sample covariance matrix of ISAC signals as
  deterministic [22], [34], [35], i.e., as equivalent to the statistical covariance matrix, under the assumption that
  the data frame is sufficiently long."
- `stoica2007probing`: design of the probing-signal covariance for power at target locations, beampattern matching
  and low cross-correlation; includes "a beampattern matching design and a minimum sidelobe beampattern design".
- `fuhrmann2008transmit`: choose the signal cross-correlation matrix to approximate a desired pattern by convex
  optimisation; also the synthesis of constant-modulus waveforms with a given correlation matrix.
- `bekkerman2006target`: likelihood-ratio detector, maximum likelihood and CRB for direction estimation "for an
  arbitrary signal coherence matrix".
- `li2008range`: waveform optimisation by "minimizing the trace, determinant, and the largest eigenvalue of the CRB
  matrix".
- `yu2007transmitter`: downlink beamforming under PAPC, motivated by "each antenna is equipped with its own power
  amplifier and is limited individually by the linearity of the amplifier"; dual uplink with uncertain noise.
- `huang2010rankconstrained`: rank reduction for separable semidefinite programs; "the SDP relaxation of three classes
  of optimal beamforming problem always has a rank-one solution". The three classes are not named in the abstract.
- `luo2010semidefinite`: tutorial on the relaxation technique.
- `pataki1998rank`: "upper bounds on the rank of extreme matrices in SDPs".
- `wang2025symbolscaling`: constructive-interference SLP for ISAC maximising the minimum scaling factor under a radar
  constraint and a power constraint; extension from symbol level to block level.
- `liu2019dualfunctional`: constant-modulus waveform, minimise interference energy and non-orthogonality; alternating
  minimisation with a Riemannian conjugate gradient step.
- `liu2021constantmodulus`: constant-modulus waveform with user SINR and beampattern. Abstract: "the performance gap
  between the constant modulus constraint and the more relaxed per-antenna power constraint, is not significant."
- `wu2023constantmodulus`: constant-modulus waveform, radar SINR in clutter, bounded synthesis error per user.
- `lee2024constant`, `lee2024spacetime`: constant-modulus waveform with block-level constructive interference;
  correlation or space-time sidelobes plus beampattern; majorisation-minimisation and linearised ADMM.
- `cui2014mimo`: radar-only constant modulus with similarity constraint, SINR maximisation.
- `bazzi2023integrated`: waveform with adjustable PAPR, interference energy plus chirp similarity, ADMM.
- `hu2021mimoofdm`: MIMO-OFDM waveform under power and PAPR constraints; relaxation "where we prove that globally
  optimal rank-1 solution can be obtained in general"; oversampling "has a significant effect on the resulting PAPR
  levels".
- `chen2024joint`: interference energy plus distance to a reference radar waveform under PAPR constraints, ADMM.
- `cheng2021transmit`, `keung2025onebit`, `wu2025quantized`, `jedda2018quantized`: one-bit or quantised
  constant-envelope transmit design (DFRC for the first three, communication for the last); `cheng2021transmit`
  analyses CRB and symbol error probability "using the Bussgang theorem".
- `mohammed2012constant`: conference version of `mohammed2013perantenna`.
- `masouros2015exploiting`, `amadori2017constant`, `liu2017efficient`: constructive-interference precoding for PSK;
  the last two under a constant-envelope constraint.
- `mollen2018spatial`: spatial correlation of amplifier distortion by a Hermite expansion; quoted in 3.12.
- `he2024beamforming`, `he2026beamforming`: transmit and receive beamforming maximising radar SINR with additive
  Gaussian transceiver impairments. Abstract of the second: for a single target "a matched filter (MF) radar receiver
  and a transmit beamforming determined through beampattern gain maximization criterion are optimal, which follow the
  same strategies as an ideal scenario with perfect hardware."
- `dai2026multiuser`: CRB minimisation with "hardware imperfections in linear power amplifiers"; Schur complement,
  relaxation, Gaussian randomisation.
- `zhang2026paaware`: hybrid beamforming for wideband OFDM ISAC with "a soft operating-region constraint, derived from
  the statistical distribution of the OFDM input power, … to regulate the excitation level of each RF chain".
- `akca2024integrated`: OFDM sensing with a travelling-wave-tube amplifier model; the sensing reference signal is
  passed through the known amplifier model. Not a beamforming design.

---

## 4. Equations the thesis needs, in the notation of FORMULATION.md

Notation as in the formulation: N elements, K users, M dedicated sensing streams, T sensing directions u_t,
W = [w_1 … w_K, W_s] ∈ C^{N×(K+M)}, R_x = W W^H, p_n = [R_x]_nn, h_k = sqrt(β_k) a(u_k), noise σ_k², SINR thresholds
γ_k, total power P. Symbols introduced here to avoid clashes with the formulation: c (beampattern scaling factor,
"α" in the papers), ζ (complex target amplitude, "α" in the papers and "a" in the formulation), δ_k
(constructive-interference margin, "β_k" in `liu2021dualfunctional`), J (symbols per block, "L" in the papers).

### 4.1 Convex form of D0 and D1 with dedicated sensing streams

Variables: R ⪰ 0 (total covariance), R_k ⪰ 0 for k = 1..K (covariance of the stream of user k), scalar t.

    maximise   t
    subject to a(u_t)^H R a(u_t) >= eta_t * t,                         t = 1..T     (illumination, S1)
               (1 + 1/gamma_k) h_k^H R_k h_k >= h_k^H R h_k + sigma_k^2, k = 1..K     (SINR, sensing not cancelled)
               R - sum_k R_k  >= 0   (positive semidefinite)                           (residual = sensing streams)
               D0:  tr(R) <= P
               D1:  [R]_nn <= P/N  for all n      (or  = P/N)

Sources: illumination constraint and max-min objective from `hua2023optimal` (P4.1, eq. 25); SINR constraint in the
"total covariance" form and the residual constraint from `liu2020joint` (eq. 32b, 32e); per-element equality from
`liu2020joint` (eq. 32c). With h_k = sqrt(β_k) a(u_k) the SINR constraint reads
(1 + 1/γ_k) β_k a(u_k)^H R_k a(u_k) ≥ β_k a(u_k)^H R a(u_k) + σ_k².

Recovery of the precoder (`liu2020joint`, eq. 33–34):

    w_k = R_k h_k / sqrt(h_k^H R_k h_k),   k = 1..K
    W_s W_s^H = R - sum_k w_k w_k^H        (Cholesky or eigen-decomposition; M = rank of the right-hand side)

Tightness: guaranteed by `liu2020joint`, Theorem 1. The proof keeps R unchanged, so it uses nothing about the
objective or the power constraint except that both depend on (R_k) only through R. **Inference of this note, not a
statement of the paper:** the same construction therefore covers the per-element inequality, the total-power
constraint, any concave sensing objective of R (illumination gain, the CRB forms of 4.3) and any additional convex
constraint on R (for example a cap on radiated power outside the coverage, S3). This should be confirmed in code by
checking that the recovered W reproduces the optimal value and all constraints to solver tolerance.

For the beampattern-matching alternative, the objective of `liu2020joint` (eq. 12–14), after `stoica2007probing`:

    L_r(R, c) = (1/G) sum_g | c d(u_g) - a(u_g)^H R a(u_g) |^2
                + w_c * 2/(T^2 - T) * sum_{p<q} | a(u_q)^H R a(u_p) |^2

with d(·) the desired pattern on a grid of G directions and w_c a weight.

### 4.2 What is known about tightness — summary

| Setting | Result | Source (read level) |
|---|---|---|
| Dedicated sensing streams (residual covariance free), per-antenna **equality**, beampattern loss, sensing not cancelled | Rank-one optimum always exists; explicit construction | `liu2020joint` Thm 1 (A) |
| Dedicated sensing signal, **sum power**, matching or max-min gain, Type-I or Type-II receivers | Rank-one optimum always exists | `hua2023optimal` Props 1, 2, 5 (A) |
| Dedicated probing streams, sum power, extended-target CRB | Rank-one optimum by the same construction | `liu2022cramerrao` Thm 4 (A) |
| **No** dedicated stream, sum power, point-target CRB | Rank-one if H [a, ȧ] has full column rank | `liu2022cramerrao` Thm 2 (A) |
| **No** dedicated stream, sum power, Type-I, **line-of-sight ULA** users, matching or max-min gain | Relaxation tight; dedicated signal not needed | `hua2023optimal` Props 4, 7 (A) |
| **No** dedicated stream, per-antenna equality | Relaxation can be solved but "it is difficult … to yield a solution that satisfies the strict equality of per-antenna power constraint" | `liu2018mumimo` Obs. 1 (A\*) |
| Number of beamformers needed, sum power, Fisher-information metric with L parameters | ≤ ⌊sqrt(K² + L(L+1)/2)⌋ without cancellation; ≤ ⌊K + sqrt(L(L+1)/2)⌋ with cancellation; d-quadratic metric: ⌊sqrt(K² + d)⌋ and ⌊K + sqrt(d)⌋ | `attiah2026many` Thms 1–3 (A\*) |
| **No** dedicated stream, per-antenna constraint, any metric | No tightness result found in the works read | — |
| Planar array (two angles), any constraint, **no** dedicated stream | No result found; the line-of-sight proof of Hua et al. is one-dimensional | — |

### 4.3 Cramér–Rao bound for the angle (S2)

From `liu2022cramerrao`, eq. (4), for the echo Y = ζ A(θ) X + Z with A = b(θ) a(θ)^H, Ȧ = ∂A/∂θ, noise variance σ_R²
per entry, J snapshots and R = (1/J) X X^H:

    CRB(theta) = sigma_R^2 tr(A^H A R)
                 / ( 2 |zeta|^2 J [ tr(Adot^H Adot R) tr(A^H A R) - | tr(Adot^H A R) |^2 ] )

With the phase reference at the array centre (a^H ȧ = 0, b^H ḃ = 0), eq. (57) of the same paper gives

    tr(A^H A R)       = ||b||^2 a^H R a
    tr(Adot^H A R)    = ||b||^2 a^H R adot
    tr(Adot^H Adot R) = ||bdot||^2 a^H R a + ||b||^2 adot^H R adot

For the thesis (receive array = transmit array, receive steering b = conj(a) as in `liu2020joint` eq. 9, so
‖b‖² = N and ‖ḃ‖² = ‖ȧ‖²):

    CRB(theta) = sigma_R^2 g
                 / ( 2 |zeta|^2 J [ (||adot||^2 g + N adot^H R adot) g - N | a^H R adot |^2 ] ),     g = a^H R a

This confirms the statement in FORMULATION 3.4 that the bound depends on R only through a^H R a, ȧ^H R a and
ȧ^H R ȧ. Convex form (`liu2022cramerrao`, Proposition 1): minimising CRB(θ) is equivalent to

    maximise t   subject to   [ ||adot||^2 g + N adot^H R adot - t      N a^H R adot ]
                              [ N adot^H R a                            N g          ]   >= 0  (positive semidefinite)

which is linear in R and can replace the illumination constraint in 4.1.

### 4.4 Extension to two angles (ux, uy) — derived for this note, not taken from a cited work

The cited works treat one angle on a ULA. For a planar array with a(u) = exp(j 2π (d/λ)(m_x u_x + m_y u_y)), centred
indices (Σ m_x = Σ m_y = 0, so a^H ȧ_i = 0 and ȧ_x^H ȧ_y = 0), unknowns (u_x, u_y, Re ζ, Im ζ), the Fisher
information of the two angles after eliminating ζ (Schur complement) is

    F_ij = (2 J |zeta|^2 / sigma_R^2) * [ delta_ij ||adot_i||^2 g  +  N Re( adot_j^H R adot_i )
                                          -  N Re( (a^H R adot_i) conj(a^H R adot_j) ) / g ],      i, j in {x, y}

with ȧ_i = ∂a/∂u_i and g = a^H R a; the angle CRB matrix is F^{-1}. For one angle this reduces to the expression in
4.3. Check performed: the closed form was compared with a brute-force Fisher matrix (central-difference Jacobian of
the mean, 3×4 array, random X with 6 snapshots, Schur complement over the amplitude); maximum relative difference
1.2e-11. The script is in the scratch area and is not part of the repository; the test should be re-implemented in
the thesis test suite. Because F is a Schur complement of a matrix that is linear in R, a constraint F(R) ⪰ F_min is a
linear matrix inequality in R, so scalar criteria such as λ_min(F) or −tr(F^{-1}) can be optimised in the framework
of 4.1. `li2008range` lists trace, determinant and largest eigenvalue of the CRB matrix as criteria (abstract only).

### 4.5 Constant-envelope symbol-level design (D4)

Per-symbol transmit vector x[l] ∈ C^N, l = 1..J, with |x_n[l]| = A for all n, l (`liu2018dualfunctional` eq. 26c,
`liu2021dualfunctional` eq. 9; A = sqrt(P/N) before the amplifier).

Communication, option (a), interference energy (`liu2018dualfunctional`, eq. 3–5): with desired symbols s_k[l],

    E_MUI = sum_l sum_k | h_k^H x[l] - s_k[l] |^2,
    SINR_k = E|s_k|^2 / ( E| h_k^H x[l] - s_k[l] |^2 + sigma_k^2 )

Communication, option (b), constructive-interference margin for Ω-PSK (`liu2021dualfunctional`, eq. 3), Φ = π/Ω:

    Re{ h_k^H x[l] e^{-j arg s_k[l]} } sin(Phi) - | Im{ h_k^H x[l] e^{-j arg s_k[l]} } | cos(Phi) >= delta_k

Sensing: instantaneous pattern |a(u)^H x[l]|² (`liu2021dualfunctional`, eq. 7); block-average illumination
(1/J) Σ_l |a(u_t)^H x[l]|², which is a(u_t)^H R̂ a(u_t) with the sample covariance R̂ = (1/J) Σ_l x[l] x[l]^H. The
published SLP design matches the instantaneous pattern per symbol (eq. 8, 10); a design on the block average is the
"block-level" variant (`lee2024constant`, `wang2025symbolscaling`, abstracts only).

### 4.6 Equal-hardware and equal-consumed-power comparison (RQ3)

From `mollen2016waveforms`: class-B efficiency (eq. 69) η = (π/4) E[g²(|u|)] / (A_max E[g(|u|)]), with η ≤ π/4 and
equality only for a continuous-time constant envelope at saturation; comparison rule (eq. 70)

    R(P_cons) = max over (eta, theta) of  sum_k R_k(eta * P_cons, theta)

where η parametrises the operating point (back-off) and θ the precoder parameter. FORMULATION 3.5 ("equal hardware …
and also at equal DC power") is the same rule applied to the pair (user rate, sensing metric).

---

## 5. What is done and what is not, against RQ1–RQ3

### RQ1 — per-element power

Done in the literature:

- Formulation and global solution of ISAC beamforming under a per-antenna **equality** with dedicated sensing streams
  (`liu2020joint`); the same constraint in rate-splitting DFRC (`xu2021ratesplitting`), in satellite DFRC as a
  per-feed constraint (`yin2022ratesplitting`), with clutter (`li2023spatial`, `wang2023qosaware`), with range
  sidelobes (`liu2020range`), and without dedicated streams (`liu2018mumimo`).
- One quantified gap between total and per-antenna power: 1.7 dB in average user SINR at one operating point
  (`liu2018mumimo`, Rayleigh, N = 20, K = 10, no dedicated streams).

Not found by the searches of 1.3:

- The loss of the sensing–communication **region** caused by the per-element constraint, as a function of geometry.
- Any per-element study for line-of-sight users on a planar array with users and sensing direction within a fraction
  of a beamwidth. All quantitative results read use Rayleigh channels and a ULA, except the line-of-sight ULA case in
  `hua2023optimal` (sum power).
- A tightness result for the per-element constraint without dedicated streams.

Consequence: RQ1 is a quantification on top of a known formulation. The formulation itself is not new and must not be
presented as such; the geometry-resolved loss is the contribution.

### RQ2 — amplifier non-linearity

Done in the literature (this cluster only saw the ISAC side):

- Distortion-aware ISAC beamforming with a Bussgang model and a third-order polynomial, total output power, hybrid
  array, weighted-sum objective (`zhang2026distortionaware`).
- Distortion-aware precoding with an isotropic additive distortion model, clutter and receiver distortion
  (`salman2025hardware`); additive Gaussian transceiver impairments (`he2024beamforming`, `he2026beamforming`,
  `dai2026multiuser`); a per-RF-chain operating-region constraint in wideband hybrid beamforming (`zhang2026paaware`,
  abstract only).

Not found:

- Per-element saturation with a saturating (Rapp) model, back-off as a design variable, dedicated sensing streams and
  a rate-versus-sensing front in one formulation.
- Where the distortion is radiated relative to users and sensing direction for an ISAC transmit covariance. The
  general array result exists for communication (`mollen2018spatial`, abstract only).
- Distortion counted as useful illumination. `zhang2026distortionaware` puts the distortion in the denominator of the
  sensing ratio (eq. 11); FORMULATION 3.4 proposes the opposite when the amplifier outputs are monitored.

Consequence: "distortion-aware ISAC beamforming" is published (2025–2026). The claim of RQ2 has to be narrowed to the
payload-specific elements listed under "not found", and `zhang2026distortionaware` and `zhang2026paaware` have to be
read in full (published versions) before any novelty sentence is written.

### RQ3 — constant envelope versus backed-off linear precoding

Done in the literature:

- Constant-modulus and symbol-level ISAC waveform design (`liu2018dualfunctional`, `liu2021dualfunctional`,
  `liu2019dualfunctional`, `liu2021constantmodulus`, `wu2023constantmodulus`, `lee2024constant`,
  `wu2025quantized`), motivated by amplifier efficiency but evaluated without an amplifier model in every work read.
- One abstract-level statement that the gap between constant modulus and a per-antenna power constraint "is not
  significant" (`liu2021constantmodulus`).
- For communication only: constant envelope costs about 2 dB of radiated power in large Rayleigh systems
  (`mohammed2013perantenna`); with a Rapp amplifier, pulse shaping and a leakage limit, constant-envelope and linear
  precoders end up at about the same consumed power (`mollen2016waveforms`).

Not found:

- A comparison of constant-envelope symbol-level ISAC transmission against backed-off linear ISAC precoding under one
  amplifier model, at equal hardware or equal consumed power, with a sensing metric.
- Any constant-envelope precoding result for line-of-sight channels with few users (the published penalty figures are
  for i.i.d. Rayleigh with many more antennas than users).

Consequence: RQ3 is open as posed, with two published reference points that the thesis should reproduce or bracket:
the roughly 2 dB radiated-power penalty and the consumed-power tie.

---

## 6. Implications for the formulation

1. **Write D0 and D1 as the program of 4.1 and state the recovery rule.** The formulation says "semidefinite
   relaxation" without saying in which variables. With the residual covariance left free, tightness is a theorem
   (`liu2020joint`) and no randomisation step is needed. The number of sensing streams is then an output,
   M = rank(R − Σ_k w_k w_k^H) ≤ N, not a design input.

2. **Do not assume that dedicated sensing streams are unnecessary because the users are line of sight.** The result
   of `hua2023optimal` (Propositions 4, 7) is proved with a spectral factorisation that exists for a one-dimensional
   array and with a sum-power constraint that the rank-one replacement preserves. A planar array needs a
   two-dimensional factorisation, which is not available in general for non-negative trigonometric polynomials, and
   the replacement preserves the beampattern, hence tr(R), but not the individual diagonal entries of R. (These two
   reasons are this note's reading of the proof, not statements of the paper.) Keep M > 0 in D1 and D3, and report
   the rank of the residual as a result: whether sensing streams are needed under per-element power on a planar
   array is itself a small open question that the thesis can answer numerically.

3. **State the receiver type.** FORMULATION 3.3 assumes sensing streams "not cancelled at the user", which is the
   Type-I receiver of `hua2023optimal`. The Type-II case (known sensing sequence cancelled) gives an equal or better
   front and removes the sensing streams from the SINR constraint. Either exclude it explicitly or add it as a
   variant; in both cases cite the distinction.

4. **Decide equality or inequality for the per-element constraint, and say why.** The radar-derived literature uses
   the equality [R]_nn = P/N (`liu2020joint`, `yin2022ratesplitting`) with the argument that radar transmits at
   maximum power. With an amplifier model the hardware constraint is the inequality; the equality additionally forces
   every amplifier to the same back-off. D1 lists both; D2 and D3 depend on the choice (a common back-off search in D2
   presumes equal drive levels). Recommended: solve the inequality, report which elements are at the bound, and keep
   the equality as the literature baseline.

5. **Initial number of streams for the first-order solver (D3).** `attiah2026many` bounds the number of beamformers
   by ⌊sqrt(K² + d)⌋ for a metric with d quadratic terms under total power. A count of the same kind with N
   per-element constraints added suggests roughly sqrt(K² + T + N) columns (9 for K = 4, T = 1, N = 64). This is a
   heuristic extrapolation, not a result of that paper; use it only as a starting size and verify by comparing with
   the optimum of 4.1 on D1.

6. **Define the communication metric for D4 before any comparison.** Published symbol-level designs constrain a
   decision-region margin for PSK and report symbol error rate; D1–D3 use a rate with Gaussian signalling. The Pareto
   axis "minimum user rate" is not defined for D4 as written. Options: (a) the interference-energy SINR of
   `liu2018dualfunctional` (eq. 4) used in log2(1 + SINR) for all designs evaluated by Monte Carlo; (b) finite-alphabet
   mutual information for all designs. The choice changes the outcome of RQ3 and belongs in the formulation.

7. **State what "constant envelope" means in the signal chain.** `mollen2016waveforms`: a signal that is constant
   envelope at symbol-rate samples still needed 8 dB of back-off after pulse shaping under a −45 dB leakage limit
   (11 dB for linear precoders), and the consumed power came out equal. FORMULATION RQ3 describes D4 as "no back-off,
   no distortion". That holds only in a symbol-spaced model without pulse shaping. Either state this as an assumption
   and list it as a limitation, or add an oversampled, pulse-shaped evaluation of D4 to the verification ladder.
   Without one of the two, RQ3 is biased towards D4.

8. **Define the sensing metric for D4.** Per-symbol gain |a^H x[l]|² and block-average gain differ; the published
   advantage of symbol-level precoding is for short observation blocks (`liu2021dualfunctional`). S1 for D4 should be
   the block average over the same number of symbols J that the CRB of S2 uses, and J must be stated.

9. **State the covariance used in S2.** The CRB of `liu2022cramerrao` is written with the sample covariance and the
   assumption (1/J) S S^H = I. With Gaussian streams and finite J the sample covariance is random
   (`lu2024random`). For D1–D3 say that S2 uses the statistical covariance (long block), or average the bound over
   blocks in the Monte Carlo evaluation.

10. **S2 on a planar array needs the two-angle bound of 4.4.** It is not in the works read. Add its derivation to the
    model document and its numerical check to the tests.

11. **Justify counting distortion as illumination.** The one published distortion-aware ISAC design with a Bussgang
    model treats the distortion as noise at the sensing receiver. The formulation's alternative (R = R_y in S1 when
    the amplifier outputs are monitored) is defensible for a deterministic memoryless amplifier, because the radiated
    waveform is then a known function of the known input, but it is a modelling choice that needs a sentence and both
    variants in the results.

12. **Scalable solver for the 16×16 case.** The stated complexity of the relaxed program is O(K^6.5 N^6.5 log(1/ε))
    (`liu2020joint`). For N = 256 the program of 4.1 is out of reach; `wang2023qosaware` (closed-form
    distance-majorisation steps under per-antenna power, abstract only) and the per-antenna duality of
    `yu2007transmitter` (abstract only) are the candidates to read if the first-order method needs a convex reference
    at that size.

13. **Symbol clashes to remove from the formulation.** "a" is used for the steering vector and for the target
    amplitude (3.4); α_q are Bussgang coefficients while the ISAC papers use α for the beampattern scaling and the
    target amplitude; β_k is path gain in the formulation and the constructive-interference margin in the SLP papers.

14. **Reference points to reproduce.** (i) Total versus per-antenna: 1.7 dB SINR at one Rayleigh operating point
    (`liu2018mumimo`). (ii) Constant envelope: about 2 dB radiated-power penalty for N ≫ K Rayleigh
    (`mohammed2013perantenna`). Reproducing both orders of magnitude in the thesis code, with the thesis's own
    Rayleigh test channel, is a cheap check of D1 and D4 before moving to line-of-sight geometry.

---

## 7. What could not be reached

- **Published versions.** IEEE Xplore is not reachable. Every A and A\* reading is of an arXiv version, named in
  section 2. Known differences: the arXiv title of `liu2022cramerrao` ends in "Design", the journal title in
  "Beamforming"; v1 is dated January 2021, the journal paper 2022. Equation and theorem numbers may have changed.
  Anything that will be quoted in the thesis should be checked against the published PDF.
- **Abstract-only works that matter most and should be read in full:** `wang2023qosaware` (per-antenna ISAC precoding
  without relaxation; an open-access copy is listed by OpenAlex at a university repository that this environment
  cannot reach), `zhang2026paaware` (per-chain amplifier operating-region constraint in ISAC),
  `liu2021constantmodulus` (the "not significant" gap between constant modulus and per-antenna power),
  `mollen2018spatial` (direction of radiated distortion; the arXiv PDF was downloaded but text extraction failed with
  an encoding error), `stoica2007probing`, `li2008range`, `bekkerman2006target`, `huang2010rankconstrained`,
  `yu2007transmitter`, `he2026beamforming`, `dai2026multiuser`, `li2023spatial`, `wang2025symbolscaling`.
- **Partially read (A\*).** `liu2018mumimo`, `attiah2026many` (proofs not read), `mohammed2013perantenna` (analysis
  not read), `mollen2016waveforms` (rate derivation of Section II not read), `yin2022ratesplitting`,
  `zhang2026distortionaware` (algorithm section not read), `salman2025hardware` (results section not read).
- **Not done.** Systematic forward-citation screening; search of IEEE Xplore, Scopus or Google Scholar; books
  (for example the MIMO radar signal processing volume that contains a chapter by Tabrikian, seen in a Crossref result
  and not examined). Simulation sections of the A-level papers were read only around the numbers quoted.
- **Equations.** pypdf output does not preserve mathematical layout. The equations of section 4 were reconstructed by
  hand from the extracted text; those of 4.3 were cross-checked against eq. (57) of the same paper, and 4.4 was
  checked numerically. Equations of 4.1, 4.5 and 4.6 were not checked against a rendered PDF.

---

## 8. Reproducibility

- Downloads (untrusted, not in the repository): `/tmp/claude-0/s/956804330469/scratchpad/c3lit/L2/` with `pdf/` (29
  arXiv PDFs), `txt/` (extracted text), `cr/` (Crossref JSON), `oa_*.json`, `oadoi_*.json` (OpenAlex JSON),
  `arx_*.xml` and `arx_meta.json` (arXiv API). This location is session scratch space and may be cleared.
- Helper scripts (same caveat): `/tmp/claude-0/s/956804330469/scratchpad/c3lit_scripts_L2/` — `arx.py`, `oa.py`,
  `oa_doi.py`, `crq.py`, `mkbib.py` (generates `L2.bib` from `list.tsv`), `crb_check.py` (the numerical check of 4.4).
- `L2.bib`: fields are copied from Crossref (DOI entries) or the arXiv API (the two preprint-only entries
  `lee2024spacetime`, `hu2021mimoofdm`). Three Crossref records had a malformed author name split
  (`li2008range`, `huang2010rankconstrained`, `chen2024joint`); these were repaired and carry a `note` field. The
  author order of `chen2024joint` was confirmed against the arXiv API record.
