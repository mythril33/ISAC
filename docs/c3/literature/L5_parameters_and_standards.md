# L5 — Parameters and standards for the C3 scenarios

Cluster L5 of the C3 literature review. Purpose: replace the placeholders of `docs/c3/FORMULATION.md` section 5
with numbers that have a document, version, clause and table behind them, and say plainly which numbers could
not be sourced.

Read levels used throughout: **A** = full text of the stated version read (for long standards: the stated clauses
were read in full, the rest was not); **B** = abstract only; **C** = title and metadata only.
Confidence labels in the parameter tables: **high** = read in the primary document and reproduced by an
independent calculation here; **medium** = read in the primary document, not cross-checked, or read in a
secondary source that names its primary source; **low** = abstract-level or indirect; **assumption** = not
sourced, proposed here.

---

## 1. Scope and search log

Date of all searches and downloads: 2026-12-22. Client string `isac-lit-check/0.1`. Reachable hosts only:
`www.3gpp.org`, `export.arxiv.org`, `arxiv.org`, `api.openalex.org`, `api.crossref.org`.

### 1.1 3GPP archive (primary documents, downloaded and converted to text)

| Document | File | Listing date on the 3GPP server | How it was read |
|---|---|---|---|
| TR 38.821 V16.2.0 (2023-03) | `Specs/archive/38_series/38.821/38821-g20.zip` (.doc) | 2023/04/03 | LibreOffice to .docx, pandoc to text; clauses 4.2, 5.1.1, 6.1.1.1, 6.1.2 (end), 6.1.3, Annex C read; equation images 6.1.3.1-2 and 6.1.3.1-3 viewed |
| TR 38.811 V15.4.0 (2020-09) | `38.811/38811-f40.zip` (.doc) | 2020/10/08 | same; clauses 6.4.1, 6.4.2, 6.6.2 (start), 7.3.7.2 and the "Power limited link budget" row of the clause 7 summary table read; equation images of 6.4.1, 6.6-2, 6.6-3 viewed |
| TR 38.803 V14.5.0 (2026-09) | `38.803/38803-e50.zip` (.docx) | 2026/09/27 | Annex A (Rapp, Saleh, Ghorbani part) read; whole document searched for numeric Rapp parameters (none) |
| TS 38.108 V20.0.0 (2026-09) | `38.108/38108-k00.zip` (.docx) | latest in listing | clauses 3 (definitions of SAN types), 5.2, 6.2, 6.5.2, 6.6.3, 6.6.4, 9.3.1, 9.6.2.3, 9.7.3 read |
| TR 38.863 V20.0.0 (2026-09) | `38.863/38863-k00.zip` (.docx) | latest in listing | clauses 5.2.1, 5.2.3 (allocation tables), 6.2.2.1, 6a.2.2.1, 6c.2.2.1, 6c.4.1 read; whole document searched for "flux", "pfd", "Article 21", "phased array" |
| R4-163314 (Nokia, RAN4 #79, May 2016) | `tsg_ran/WG4_Radio/TSGR4_79/Docs/R4-163314.zip` | — | full text read; the two equation images viewed |
| R1-167297 (Nokia, Alcatel-Lucent Shanghai Bell, RAN1 #86, Aug 2016) | `tsg_ran/WG1_RL1/TSGR1_86/Docs/R1-167297.zip` | — | full text read |
| R4-164168 (Ericsson, RAN4 #79) | `tsg_ran/WG4_Radio/TSGR4_79/Docs/R4-164168.zip` | — | introduction, Rapp section, conclusion and reference list read |

TR 38.821 and TR 38.811 are distributed as binary `.doc`, not `.docx`; equations are embedded images (WMF/PNG)
and do not survive text conversion. Every equation quoted below from these two reports was read from the
rendered image, and where possible checked numerically against a table of the same report (section 4).

### 1.2 arXiv API (`export.arxiv.org/api/query`, relevance order, 8–25 results each)

| Query (`search_query=`) | Hits | Kept |
|---|---|---|
| `all:"power flux density" AND all:LEO` | 1 | 0 |
| `abs:"power flux" AND abs:satellite AND abs:beamforming` | 0 | 0 |
| `abs:"equivalent power flux"` | 7 | 2610.14336 |
| `abs:"flux density" AND abs:satellite AND (abs:downlink OR abs:NGSO OR abs:regulatory)` | 8 | (same) |
| `abs:"PFD" AND abs:satellite`; `all:"Article 21" AND all:satellite AND all:"flux"`; `abs:"power flux" AND (abs:LEO OR abs:NGSO OR abs:non-geostationary)` | 1 / 0 / 5 | 0 |
| `abs:"direct radiating array"` | 5 | 2502.16592 |
| `abs:"direct-to-cell" AND abs:satellite` | 25 | 2511.18455 |
| `ti:"Massive MIMO Transmission for LEO Satellite Communications"` | 1 | 2002.08148 |
| `abs:"power amplifier" AND abs:"efficiency" AND abs:satellite AND abs:LEO` | 4 | 2206.04250 |
| `abs:"phased array" AND abs:LEO AND abs:satellite AND abs:payload` | 2 | 2205.10721 |
| `abs:"output back-off" AND abs:satellite`; `abs:"solid state power amplifier" AND abs:satellite`; `abs:GaN AND abs:SSPA`; `abs:"active antenna" AND abs:satellite AND abs:LEO AND abs:payload`; `abs:Starlink AND abs:"phased array"` | 0 each | 0 |
| `abs:"BlueWalker 3"` | 5 | 0 (optical brightness papers; no RF array data in the abstracts) |

Opened in full text and discarded for this cluster (no usable number found): arXiv:2609.36122 (spectrum sharing
among LEO constellations; names Article 22 EPFD but gives no numeric PFD limit), arXiv:2608.11659 (radio astronomy
protection; no Article 21 values), arXiv:2612.00709 and arXiv:2610.20296 (Starlink direct-to-cell; no array
size). arXiv:2403.07435 was first discarded as "nothing new" for parameters; the verification pass found
that it bears on RQ3 (constant-modulus array weights for a LEO array) and it is now listed as work 25 at level B.

### 1.3 OpenAlex (`api.openalex.org/works?search=...`) and Crossref (`api.crossref.org/works/<doi>`)

OpenAlex searches: the exact titles of Rapp (1991), Saleh (1981), Honkanen and Häggman (1997), Maltsev et al.
(2010), Angeletti and De Gaudenzi (2020), Persson et al. (2014); and the keyword searches
"Ka-band GaN MMIC power amplifier LEO satellite downlink power-added efficiency back-off",
"GaN solid-state power amplifier S-band space satellite efficiency linearity NPR",
"L-band S-band GaN SSPA mobile satellite active antenna multicarrier efficiency",
"GaN SSPA satellite payload efficiency output back-off active antenna".
Crossref was used only to fetch bibliographic fields for DOIs already found.

---

## 2. Table of works

| # | Citation | Identifier | Read level | Existence verified by | BibTeX key |
|---|---|---|---|---|---|
| 1 | 3GPP TR 38.821 V16.2.0, "Solutions for NR to support non-terrestrial networks (NTN) (Release 16)", 2023-03 | 3GPP TR 38.821 | A (clauses listed in 1.1) | file downloaded from www.3gpp.org | `3gpp2023solutions` |
| 2 | 3GPP TR 38.811 V15.4.0, "Study on New Radio (NR) to support non-terrestrial networks (Release 15)", 2020-09 | 3GPP TR 38.811 | A (clauses listed in 1.1) | file downloaded | `3gpp2020study` |
| 3 | 3GPP TR 38.803 V14.5.0, "Study on new radio access technology: Radio Frequency (RF) and co-existence aspects (Release 14)", 2026-09 | 3GPP TR 38.803 | A (Annex A, first part) | file downloaded | `3gpp2026radio` |
| 4 | 3GPP TS 38.108 V20.0.0, "NR; Satellite Access Node radio transmission and reception (Release 20)", 2026-09 | 3GPP TS 38.108 | A (clauses listed in 1.1) | file downloaded | `3gpp2026satellite` |
| 5 | 3GPP TR 38.863 V20.0.0, "Solutions for NR to support non-terrestrial networks (NTN): Non-terrestrial networks (NTN) related RF and co-existence aspects (Release 20)", 2026-09 | 3GPP TR 38.863 | A (clauses listed in 1.1) | file downloaded | `3gpp2026ntnrf` |
| 6 | Nokia, "Realistic power amplifier model for the New Radio evaluation", 3GPP TSG-RAN WG4 #79, Nanjing, 23–27 May 2016 | R4-163314 | A | file downloaded | `nokia2016realistic` |
| 7 | Nokia, Alcatel-Lucent Shanghai Bell, "[85-18] PA assumptions for NR; Email discussion summary", 3GPP TSG-RAN WG1 #86, Gothenburg, 22–26 Aug 2016 | R1-167297 | A | file downloaded | `nokia2016assumptions` |
| 8 | Ericsson, "On PA models", 3GPP TSG-RAN WG4 #79, Nanjing, May 2016 | R4-164168 | A (parts listed in 1.1) | file downloaded | `ericsson2016models` |
| 9 | L. You, K.-X. Li, J. Wang, X. Gao, X.-G. Xia, B. Ottersten, "Massive MIMO Transmission for LEO Satellite Communications", IEEE JSAC 38(8), 2020 | arXiv:2002.08148; doi:10.1109/JSAC.2020.3000803 | A (arXiv v1; sections II and V only) | arXiv API, PDF, Crossref | `you2020massive` |
| 10 | L. You, X. Qiang, K.-X. Li, C. G. Tsinos, W. Wang, X. Gao, B. Ottersten, "Massive MIMO Hybrid Precoding for LEO Satellite Communications With Twin-Resolution Phase Shifters and Nonlinear Power Amplifiers", IEEE Trans. Commun. 70(8), 2022 | arXiv:2206.04250; doi:10.1109/TCOMM.2022.3182757 | A (arXiv v1; sections II-C, II-D, V only) | arXiv API, PDF, Crossref | `you2022massive` |
| 11 | J. Joung, C. K. Ho, S. Sun, "Spectral Efficiency and Energy Efficiency of OFDM Systems: Impact of Power Amplifiers and Countermeasures", IEEE JSAC 32(2), 2014 | arXiv:1305.3959; doi:10.1109/JSAC.2014.141203 | A (arXiv v1; sections II and IV-B only) | arXiv API, PDF, Crossref | `joung2014spectral` |
| 12 | B. Indermuehle, B. Winkel, F. Di Vruno, G. Józsa, L. Lourenço, "Harmonic and intermodulation emission from direct-to-device satellites — Harmonics of the Starlink 2.6 GHz downlink and the products around them", preprint, 2026 | arXiv:2610.14336 | A (v1; abstract, sections 4.3, 5, 5.1, start of 6, conclusions) | arXiv API, PDF | `indermuehle2026harmonic` |
| 13 | D. Tuzi, T. Delamotte, A. Knopp, "6G Satellite Direct-to-Cell Connectivity: 'To distribute, or not to distribute, that is the question'", preprint, 2025 | arXiv:2511.18455 | A (v1; sections I and II) | arXiv API, PDF | `tuzi2025satellite` |
| 14 | J. Zhang, D. Qin, C. Kong, F. Zhao, R. Li, J. Wang, Y. Wang, "System-Level Evaluation of Beam Hopping in NR-Based LEO Satellite Communication System", preprint, 2022 | arXiv:2205.10721 | A (v3; section II only) | arXiv API, PDF | `zhang2022system` |
| 15 | J. A. Vasquez-Peralvo et al., "Optimizing Antenna Activation for Even Power Distribution in Multi-Beam Satellite Systems Using Genetic Algorithm", preprint, 2025 | arXiv:2502.16592 | A (v1; sections II-A and IV only) | arXiv API, PDF | `vasquezperalvo2025optimizing` |
| 16 | C. Rapp, "Effects of HPA-Nonlinearity on a 4-DPSK/OFDM-Signal for a Digital Sound Broadcasting System", Proc. 2nd European Conf. on Satellite Communications, Liège, 1991, pp. 179–184 | OpenAlex W1659484121 (no DOI) | C | OpenAlex record; cited as [2] in R4-164168 and as [8] in arXiv:1305.3959 | `rapp1991effects` |
| 17 | A. A. M. Saleh, "Frequency-Independent and Frequency-Dependent Nonlinear Models of TWT Amplifiers", IEEE Trans. Commun. 29(11), 1981 | doi:10.1109/TCOM.1981.1094911 | C | Crossref, OpenAlex | `saleh1981frequency` |
| 18 | M. Honkanen, S.-G. Häggman, "New aspects on nonlinear power amplifier modeling in radio communication system simulations", PIMRC '97, vol. 3, pp. 844–848 | doi:10.1109/PIMRC.1997.627005 | C | Crossref, OpenAlex; cited as [9] in R4-163314 | `honkanen1997new` |
| 19 | A. Maltsev, A. Lomayev, A. Khoryaev, A. Sevastyanov, R. Maslennikov, "Comparison of Power Amplifier Non-Linearity Impact on 60 GHz Single Carrier and OFDM Systems", IEEE CCNC 2010 | doi:10.1109/CCNC.2010.5421601 | C | Crossref, OpenAlex; cited as [5] in R4-163314 | `maltsev2010comparison` |
| 20 | D. Persson, T. Eriksson, E. G. Larsson, "Amplifier-Aware Multiple-Input Single-Output Capacity", IEEE Trans. Commun. 62(3), 2014 | doi:10.1109/TCOMM.2014.011114.130337 | B | Crossref, OpenAlex; cited as [42] in arXiv:2206.04250 | `persson2014amplifier` |
| 21 | A. Piacibello et al., "A 5-W GaN Doherty Amplifier for Ka-Band Satellite Downlink With 4-GHz Bandwidth and 17-dB NPR", IEEE Microw. Wireless Compon. Lett. 32(8), 2022 | doi:10.1109/LMWC.2022.3160227 | B | Crossref, OpenAlex | `piacibello2022gan` |
| 22 | A. Piacibello et al., "High-Gain and High-Linearity MMIC GaN Doherty Power Amplifier With 3-GHz Bandwidth for Ka-Band Satellite Communications", IEEE Microw. Wireless Technol. Lett. 34(6), 2024 | doi:10.1109/LMWT.2024.3384306 | B | Crossref, OpenAlex | `piacibello2024high` |
| 23 | A. Piacibello et al., "A Power-Reflection Tolerant 4-W Ka-band Power Amplifier for Satellite Communications", EuMIC 2026, pp. 77–80 | doi:10.23919/EuMIC69231.2026.11748477 | B | Crossref, OpenAlex | `piacibello2026power` |
| 24 | R. Giofrè, L. Cabrìa, M. Lòpez, R. Leblanc, F. Vitobello, P. Colantonio, "Design Realization and Tests of a GaN Solid State Power Amplifier with 51dBm Output Power for 17.3-20.2 GHz SatCom Applications", preprint on Zenodo, 2023 | doi:10.5281/zenodo.7866778 | B | OpenAlex W4367061531 | `giofre2023design` |
| 25 | W. Lin, Y. Wu, B. Su, "Broadened-beam Uniform Rectangular Array Coefficient Design in LEO SatComs Under Quality of Service and Constant Modulus Constraints", preprint, 2024 | arXiv:2403.07435 | B (v3; abstract read; the body was only searched for parameters) | arXiv API, PDF | `lin2024broadened` |

Counts: 25 works, 15 at level A (8 of them 3GPP documents), 6 at level B, 4 at level C. Work 25 was added by
the verification pass (section 10).

---

## 3. Parameter tables

Notation of `FORMULATION.md`: altitude h, N = Nx·Ny elements, spacing d, K users, beta_k, sigma_k^2 = k_B T_sys B,
Rapp parameters G, A_sat, p, P_sat = A_sat^2, IBO_n, OBO_n.

### 3.1 Satellite, LEO at 600 km (3GPP)

Source for all rows unless stated: TR 38.821 V16.2.0, clause 6.1.1.1, Table 6.1.1.1-1 ("Set-1 satellite
parameters for system level simulator calibration") and Table 6.1.1.1-2 ("Set-2 ..."), column "LEO-600".

| Name | Set-1 | Set-2 | Unit | Verbatim (row label; value) | Confidence |
|---|---|---|---|---|---|
| Satellite altitude h | 600 | 600 | km | "Satellite altitude \| 35786 km \| 1200 km \| 600 km" | high |
| Antenna pattern | Bessel, circular aperture | same | — | "Satellite antenna pattern \| Section 6.4.1 in [2]"; Table 6.1.1.1-5: "See section 6.4.1 in [2]: Bessel function" | high |
| S-band DL (2 GHz): equivalent aperture | 2 | 1 | m | "Equivalent satellite antenna aperture (Note 1) \| S-band (i.e. 2 GHz) \| 22 m \| 2 m \| 2 m"; Set-2: "12 m \| 1 m \| 1 m" | high |
| S-band DL: EIRP density | 34 | 28 | dBW/MHz | "Satellite EIRP density \| 59 dBW/MHz \| 40 dBW/MHz \| 34 dBW/MHz"; Set-2: "53.5 dBW/MHz \| 34 dBW/MHz \| 28 dBW/MHz" | high |
| S-band DL: Tx max gain | 30 | 24 | dBi | "Satellite Tx max Gain \| 51 dBi \| 30 dBi \| 30 dBi"; Set-2: "45.5 dBi \| 24 dBi \| 24 dBi" | high |
| S-band DL: 3 dB beamwidth | 4.4127 | 8.8320 | deg | "3dB beamwidth \| 0.4011 deg \| 4.4127 deg \| 4.4127 deg"; Set-2: "0.7353 deg \| 8.8320 deg \| 8.8320 deg" | high (see 4.1 for a 0.2 % discrepancy) |
| S-band DL: beam diameter at nadir | 50 | 90 | km | "Satellite beam diameter (Note 2) \| 250 km \| 90 km \| 50 km"; Set-2: "450 km \| 190 km \| 90 km"; "NOTE 2: This beam size refers to the Nadir pointing of the satellite" | high (rounded; 4.1 gives 46.2 and 92.7 km) |
| Ka-band DL (20 GHz): equivalent aperture | 0.5 | 0.2 | m | "Ka-band (i.e. 20 GHz for DL) \| 5 m \| 0.5 m \| 0.5 m"; Set-2: "2 m \| 0.2 m \| 0.2 m" | high |
| Ka-band DL: EIRP density | 4 | −4 | dBW/MHz | "Satellite EIRP density \| 40 dBW/MHz \| 10 dBW/MHz \| 4 dBW/MHz"; Set-2: "32 dBW/MHz \| 2 dBW/MHz \| -4 dBW/MHz" | high |
| Ka-band DL: Tx max gain | 38.5 | 30.5 | dBi | "Satellite Tx max Gain \| 58.5 dBi \| 38.5 dBi \| 38.5 dBi"; Set-2: "50.5 dBi \| 30.5 dBi \| 30.5 dBi" | high |
| Ka-band DL: 3 dB beamwidth | 1.7647 | 4.4127 | deg | "3dB beamwidth \| 0.1765 deg \| 1.7647 deg \| 1.7647 deg"; Set-2: "0.4412 deg \| 4.4127 deg \| 4.4127 deg" | high |
| Ka-band DL: beam diameter at nadir | 20 | 50 | km | "Satellite beam diameter (Note 2) \| 110 km \| 40 km \| 20 km"; Set-2: "280 km \| 90 km \| 50 km" | high (rounded) |
| S-band UL (2 GHz): G/T, Rx max gain | 1.1; 30 | −4.9; 24 | dB/K; dBi | "G/T \| 19 dB K -1 \| 1.1 dB K -1 \| 1.1 dB K -1"; Set-2: "14 dB K -1 \| -4.9 dB K -1 \| -4.9 dB K -1" | high |
| Ka-band UL (30 GHz): aperture; G/T; Rx gain | 0.33; 13; 38.5 | 0.13; 5; 30.5 | m; dB/K; dBi | "Ka-band (i.e. 30 GHz for UL) \| 3.33 m \| 0.33 m \| 0.33 m"; "G/T \| 28 dB K -1 \| 13 dB K -1 \| 13 dB K -1" | high |
| Scope of the values | per beam | per beam | — | "NOTE 3: All these satellite parameters are applied per beam." | high |
| HPA back-off behind the EIRP density | 5 (in square brackets) | not stated | dB | Set-1 only: "NOTE 5: The EIRP density values are provided assuming the satellite HPA is operated with a back-off of [5] dB." | medium (bracketed = not finally agreed; input or output back-off not stated) |
| Max bandwidth per beam | S: 30; Ka: 400 | same | MHz | Table 6.1.1.1-5: "S-band: DL 30 MHz and UL 30 MHz Ka-band: DL 400 MHz and UL 400 MHz" | high |
| Frequency re-use factor | 1, 3, or 2 with polarisation re-use | same | — | Table 6.1.1.1-5: "Option 1: 1 Option 2: 3 Option 3: 2 if polarization re-use is enabled" | high |
| Satellite polarisation | circular | same | — | Table 6.1.1.1-5: "Satellite polarization configuration \| Circular" | high |
| Adjacent beam spacing in the UV plane, LEO | S: 0.0668; Ka: 0.0267 | S: 0.1334; Ka: 0.0667 | direction cosine | Table 6.1.1.1-6: "S-band: Set 1: ABS = 0.0668 Set 2: ABS = 0.1334 Ka-band: Set 1: ABS = 0.0267 Set 2: ABS = 0.0667"; Table 6.1.1.1-4: "ABS = sqrt(3) x sin(HPBW/2 [rad])" | high (reproduced, 4.1) |
| Beam layout | 19 beams, hexagonal in UV | same | — | Table 6.1.1.1-4: "Baseline: 19-beam layout considering wrap-around mechanism" | high |
| Minimum elevation | 10 | 10 | deg | Table 4.2-2: "10° for service link and 10° for feeder link" | high |
| Max slant range at 10 deg | 1932 | 1932 | km | Table 4.2-2: "1,932 km (600 km altitude)" | high |
| Max beam footprint | 1000 | 1000 | km | Table 4.2-2: "Max beam foot print size (edge to edge) regardless of the elevation angle \| 3500 km (Note 5) \| 1000 km" | high |
| Max Doppler shift, rate (600 km) | 24; 0.27 | same | ppm; ppm/s | Table 4.2-2: "24 ppm (600km)"; "0.27ppm/s (600km)" | high |

The same Set-1 and Set-2 S-band values are repeated in TR 38.863 V20.0.0, Table 6.2.2.1-2 and Table 6.2.2.1-3,
which also converts EIRP density into conducted power:

| Name | Value | Unit | Source | Verbatim | Confidence |
|---|---|---|---|---|---|
| Rule for the satellite transmit power | P = EIRP density + 10 log10(occupied bandwidth) − max gain | dBm | TR 38.863 V20.0.0, clause 6.2.2.1 | "max Tx power[dBm] = EIRP density[dBW/MHz] + 30 + 10 log10(N_RB*SCS[MHz]*12) − Max Gain[dBi]" (equation rendered from TeX in the source) | high |
| Satellite max Tx power, LEO-600, S-band Set-1, SCS 15 kHz, 5/10/15/20 MHz | 40.53 / 43.71 / 45.53 / 46.81 | dBm | TR 38.863 V20.0.0, Table 6.2.2.1-2 | "SCS 15kHz \| ... \| 40.53 \| 43.71 \| 45.53 \| 46.81" (LEO-600 columns) | high (first value reproduced: 34 + 30 + 10 log10(4.5) − 30 = 40.53) |
| Ka-band co-existence set, LEO-600 (17 GHz DL) | aperture 0.6 m; EIRP density 4 dBW/MHz; gain 38.5 dBi; HPBW 1.7647 deg | — | TR 38.863 V20.0.0, Table 6a.2.2.1-2 | "Satellite EIRP density \| 17GHz \| 40 dBW/MHz \| 10 dBW/MHz \| 4 dBW/MHz"; "Equivalent satellite antenna aperture \| \| 5.9m \| 0.6m \| 0.6m" | high |
| Ku-band co-existence set, LEO-600 (11 GHz DL) | aperture 0.91 m; EIRP density 7 dBW/MHz; gain 38.5 dBi; HPBW 1.768 deg; beam diameter 19 km | — | TR 38.863 V20.0.0, Table 6c.2.2.1-2 | "Satellite EIRP density \| \| 43 dBW/MHz \| 7 dBW/MHz" | medium (not needed for the thesis bands) |
| Status of a satellite phased-array antenna-pattern model in 3GPP | none agreed (statement made for the 17/27 GHz co-existence study) | — | TR 38.863 V20.0.0, clause 6a.2.3.1 | "In Rel-18, antenna pattern in section 6.4.1 of TR38.811 is reused for NTN SAN and NTN UE. Use of phased array antenna model needs further discussion." | high |

### 3.2 User terminals (3GPP)

Source: TR 38.821 V16.2.0, clause 6.1.1.1, Table 6.1.1.1-3 ("UE characteristics for system level simulations").

| Name | VSAT | Handheld | Unit | Verbatim | Confidence |
|---|---|---|---|---|---|
| Band | Ka (30 GHz UL, 20 GHz DL) | S (2 GHz) | — | "Ka band(i.e. 30 GHz UL and 20 GHz DL) \| S band (i.e. 2 GHz)" | high |
| Antenna | 60 cm equivalent aperture, directional | (1,1,2), omnidirectional elements | — | "Directional Section 6.4.1 of [2] with 60 cm equivalent aperture diameter \| (1, 1, 2) with omni-directional antenna element" | high |
| Polarisation | circular | linear ±45° cross-polarised | — | "circular \| Linear: +/-45°X-pol" | high |
| Rx antenna gain | 39.7 | 0 per element | dBi | "Rx Antenna gain \| 39.7 dBi \| 0 dBi per element" | high |
| Antenna temperature T_a | 150 | 290 | K | "Antenna temperature \| 150 K \| 290 K" | high |
| Noise figure | 1.2 | 7 | dB | "Noise figure \| 1.2 dB \| 7 dB" | high |
| Tx power | 2 W (33 dBm) | 200 mW (23 dBm) | — | "Tx transmit power \| 2 W (33 dBm) \| 200 mW (23 dBm)" | high |
| Tx antenna gain | 43.2 | 0 per element | dBi | "Tx antenna gain \| 43.2 dBi \| 0 dBi per element" | high |
| G/T (as used in the link budget table) | 15.9 | −31.6 | dB/K | Table 6.1.3.3-1, column "RX: G/T [dB/T]": 15.9 (Ka DL rows), −31.6 (S DL rows) | high (reproduced, 4.2) |
| System noise temperature implied (T_sys = G divided by G/T) | 242.3 | 1453.4 | K | computed here from equation (6.1.3.1-3) | high (derived) |
| Handheld receive combining | two Rx branches, no depolarisation loss in DL | — | — | "For downlink transmission, a combination of the two Rx branches allows to prevent depolarization loss." | high |

### 3.3 Link budget (3GPP)

Source: TR 38.821 V16.2.0, clause 6.1.3; parameters in Table 6.1.3.2-1, results in Table 6.1.3.3-1.

| Name | Value | Unit | Verbatim | Confidence |
|---|---|---|---|---|
| Carrier frequency | 2 (S, DL and UL); 20 DL / 30 UL (Ka) | GHz | "2 GHz for DL and UL (S-band), 20 GHz for DL and 30 GHz for UL (Ka-band)" | high |
| System bandwidth | 30 (S); 400 (Ka) | MHz | "30 MHz (S-band), 400 MHz (Ka-band)" | high |
| DL channel bandwidth | system bandwidth / frequency reuse factor | — | "DL: system bandwidth/ frequency reuse factor" | high |
| Target elevation, LEO | 30 | deg | "30 (LEO), 12.5 (GEO-Set 1) , 20° (GEO –Set 2)" | high |
| Shadowing margin | 0 (VSAT); 3 (others) | dB | "0 dB for VSAT as terminal and 3 dB for others" | high |
| Ionospheric scintillation loss (S-band) | 2.2 | dB | "Ionospheric loss: = 2.2 dB (note 1)" | high |
| Additional loss | 0 | dB | "Additional loss \| 0 dB" | high |
| Boltzmann constant | −228.6 | dBW/K/Hz | "Boltzmann constant and equals to -228.6 dBW/K/Hz" | high |
| Aperture efficiency (typical) | 0.55 to 0.70 | — | "the antenna aperture efficiency (a dimensionless parameter with typical values for parabolic antennas from 0.55 to 0.70)" | high |

Link budget rows for LEO at 600 km (Table 6.1.3.3-1; DL rows only; study cases as in Table 6.1.1.1-9):

| Case | Set, band, terminal, reuse | f [GHz] | EIRP [dBm] | G/T [dB/K] | B [MHz] | FSPL [dB] | Atm. [dB] | Shadow margin [dB] | Scint. [dB] | CNR [dB] |
|---|---|---|---|---|---|---|---|---|---|---|
| SC6 | Set-1, Ka, VSAT, FRF 1 | 20.0 | 60.0 | 15.9 | 400.0 | 179.1 | 0.5 | 0.0 | 0.3 | 8.5 |
| SC7 | Set-1, Ka, VSAT, FRF 3 | 20.0 | 55.2 | 15.9 | 133.3 | 179.1 | 0.5 | 0.0 | 0.3 | 8.5 |
| SC8 | Set-1, Ka, VSAT, FRF 2 | 20.0 | 57.0 | 15.9 | 200.0 | 179.1 | 0.5 | 0.0 | 0.3 | 8.5 |
| SC9 | Set-1, S, handheld, FRF 1 | 2.0 | 78.8 | −31.6 | 30.0 | 159.1 | 0.1 | 3.0 | 2.2 | 6.6 |
| SC10 | Set-1, S, handheld, FRF 3 | 2.0 | 74.0 | −31.6 | 10.0 | 159.1 | 0.1 | 3.0 | 2.2 | 6.6 |
| SC21 | Set-2, Ka, VSAT, FRF 1 | 20.0 | 52.0 | 15.9 | 400.0 | 179.1 | 0.5 | 0.0 | 0.3 | 0.5 |
| SC24 | Set-2, S, handheld, FRF 1 | 2.0 | 72.8 | −31.6 | 30.0 | 159.1 | 0.1 | 3.0 | 2.2 | 0.6 |
| SC25 | Set-2, S, handheld, FRF 3 | 2.0 | 68.0 | −31.6 | 10.0 | 159.1 | 0.1 | 3.0 | 2.2 | 0.6 |

Confidence: high. SC6, SC9, SC21 and SC24 were recomputed here from the equations of clause 6.1.3.1 and the
terminal parameters: 8.58, 6.63, 0.58, 0.63 dB (section 4.2). The corresponding UL rows are in the same table
(for example SC9 UL: EIRP 23.0 dBm, G/T 1.1 dB/K, 0.4 MHz, CNR 2.8 dB). The link budget table reports CNR
only; its interference part (CIR, CINR) is in a contribution referenced by the note of the table
("NOTE: The link budget calculations including CIR and CINR results contributed by the companies are available
in [24]."), which was not retrieved.

Interference is, however, reported in the TR itself, in the system-level calibration results of clause 6.1.1.2
(added by the verification pass; this clause was not read when the note was first written).
TR 38.821 V16.2.0, Table 6.1.1.2-1 ("Calibration results on DL transmissions"), 19-beam layout, central beam
at 90° elevation (Table 6.1.1.1-9), values at the 5 % / 50 % / 95 % points of the distribution:

| Case | Set, band, terminal, reuse | DL geometry SIR [dB] | DL geometry SINR [dB] |
|---|---|---|---|
| SC6 | Set-1, Ka, VSAT, FRF 1 | −3.0 / −1.1 / 1.1 | −3.2 / −1.2 / 0.8 |
| SC7 | Set-1, Ka, VSAT, FRF 3 | 8.3 / 9.0 / 9.2 | 6.6 / 7.6 / 7.8 |
| SC8 | Set-1, Ka, VSAT, FRF 2 with polarisation re-use | 9.7 / 9.9 / 10.1 | 7.5 / 8.1 / 8.5 |
| SC9 | Set-1, S, handheld, FRF 1 | −3.0 / −1.1 / 1.1 | −3.1 / −1.1 / 1.0 |
| SC10 | Set-1, S, handheld, FRF 3 | 8.3 / 9.0 / 9.2 | 7.3 / 8.2 / 8.5 |
| SC21 | Set-2, Ka, VSAT, FRF 1 | −3.0 / −1.1 / 1.1 | −4.5 / −2.3 / −0.1 |
| SC24 | Set-2, S, handheld, FRF 1 | −3.0 / −1.0 / 1.2 | −3.3 / −1.4 / 0.7 |
| SC25 | Set-2, S, handheld, FRF 3 | 8.3 / 8.9 / 9.3 | 5.0 / 6.2 / 6.9 |

Verbatim: "NOTE: Geometry SINR = -10log10(I/C + N/C), where C, I and N equals the carrier, interferer and noise
power levels measured over the configured signal bandwidth." Confidence: high as a quotation (the TR says the
values are "representative of the average performance reported by the different companies"). Reading: with
unprecoded fixed beams and full frequency re-use the 3GPP multi-beam downlink is interference-limited (median
SIR about −1 dB); with re-use 3 the median SIR is about 9 dB. The noise-only SNR implied by the medians of the
re-use 3 rows, 1/(1/SINR − 1/SIR), is about 15.9 dB (SC10), 13.2 dB (SC7) and 9.5 dB (SC25); this is a rough
figure because percentiles of different distributions are combined, and it agrees within about 1 dB with the
nadir values derived in 3.8 from the link budget.

### 3.4 Antenna pattern and propagation (3GPP)

| Name | Value | Source | Verbatim | Confidence |
|---|---|---|---|---|
| Satellite antenna pattern | normalised gain 1 at θ = 0 and 4·\|J1(ka·sin θ)/(ka·sin θ)\|^2 for 0 < \|θ\| ≤ 90° | TR 38.811 V15.4.0, clause 6.4.1 (equation read from the embedded images) | "The following normalized antenna gain pattern, corresponding to a typical reflector antenna with a circular aperture, is considered"; "J1(x) is the Bessel function of the first kind and first order with argument x, [a] is the radius of the antenna's circular aperture, k = 2[π]f/c is the wave number" | high (reproduces the 3 dB beamwidths of Table 6.1.1.1-1 within 0.2 %, section 4.1) |
| Free-space path loss | FSPL(d, f_c) = 32.45 + 20 log10(f_c) + 20 log10(d), d in metres, f_c in GHz | TR 38.811 V15.4.0, clause 6.6.2, equation (6.6-2) (image) | "The free space path loss (FSPL) in dB for a separation distance d in meter and frequency [f_c] in GHz is given by" | high (reproduces 159.1 and 179.1 dB) |
| Slant range | d = sqrt(R_E^2 sin^2 α + h_0^2 + 2 h_0 R_E) − R_E sin α | TR 38.811 V15.4.0, equation (6.6-3) (image) | "the distance d (a.k.a. slant range) ... can be determined by the satellite/HAPS altitude [h_0] and elevation angle α" | high (1075.1 km at 600 km and 30°) |
| UE antenna patterns | quasi-isotropic linear; co-phased array dual linear; VSAT circular | TR 38.811 V15.4.0, clause 6.4.2 | "Quasi Isotropic - Linear polarisation"; "\"VSAT type - circular polarization: fixed or tracking\" UE antenna pattern (only in deployment scenarios featuring flat fading conditions)" | high |
| Propagation baseline for calibration | clear sky, line of sight, rural | TR 38.821 V16.2.0, Table 6.1.1.1-5 | "Base-line: Clear Sky Line of sight"; "Base-line: Rural" | high |

### 3.5 Amplifier models

| Name | Value | Unit | Source | Verbatim | Confidence |
|---|---|---|---|---|---|
| Rapp AM/AM, basic form | V_out = V_in / (1 + (\|V_in\|/V_sat)^{2P})^{1/(2P)} | — | TR 38.803 V14.5.0, Annex A, "Rapp Model" | "lets the designer set a smoothness of the transition by a P-factor. By extending this also to model phase distortion, one has in total 6 parameters available." | high |
| Modified Rapp AM/AM | F_AM-AM = G x / (1 + \|G x / V_sat\|^{2P})^{1/(2P)} | — | TR 38.803 V14.5.0, Annex A; identical in R4-163314, clause 2.2 | "\"x\" is the envelop of the complex input signal." | high |
| Modified Rapp AM/PM | F_AM-PM = A x^q / (1 + (x/B)^q) | unit not stated | TR 38.803 V14.5.0, Annex A; identical in R4-163314 | (equation) | high for the form; the unit of F_AM-PM is stated in neither document |
| Numeric Rapp coefficients in TR 38.803 | none | — | TR 38.803 V14.5.0 (whole text searched) | Annex A gives the functional forms only; numeric values appear only for the memory-polynomial models | high (negative result) |
| Modified Rapp, carriers above 6 GHz (proposed for 30 and 70 GHz) | G = 16; V_SAT = 1.9 V; p = 1.1; A = −345; B = 0.17; q = 4 | — | R4-163314, clause 2.3.1 and Proposal 1 | "x is an amplitude of the input signal in voltages"; "G = 16"; "V SAT = 1.9 V"; "p = 1.1"; "A = -345"; "B = 0.17"; "q = 4" | high as a quotation (a company proposal to RAN4; the RAN1 summary R1-167297 only says "For above 6GHz DL, consider as a starting point a suitable Rapp model parametrization" and does not adopt these numbers; terrestrial, not satellite) |
| Rapp, below 6 GHz downlink (base station, with DPD and CFR) | p = 3; q = 5; A = −0.14; B = 1.2; saturation output power 57.6 dBm; target output power 46 dBm (11.6 dB below saturation) | — | R1-167297, clause 3, Proposal 2 | "For below 6 GHz DL, consider as a starting point the below Rapp model parametrization assuming 46 dBm total output power and 57.6 dBm saturation power (this model considers DPD and CFR)."; "Smoothness factor p \| 3" | high (terrestrial macro base station) |
| Clipping limit of the Rapp model | p = 100 is "in practice" a clipping model | — | R4-163314, clause 2.2 | "\"Rapp's p=100\" in practice is simple clipping model and \"IEEE p=1.1\" is modified Rapp including both AM/AM and AM/PM distortions." | high |
| Limits of memoryless models | no memory, not valid for Doherty | — | TR 38.803 V14.5.0, Annex A | "It also lacks the ability to model memory effects of an amplifier."; "Amplifiers such as the high efficiency Doherty amplifier can in general not be modelled by one of these simple models." | high |
| Saleh model | g(r) = α_a r / (1 + β_a r^2); f(r) = α_φ r^2 / (1 + β_φ r^2) | — | TR 38.803 V14.5.0, Annex A, "Saleh Model" | "α/β are real-valued parameters that can be used to tune the model to fit a particular amplifier." | high for the form; no numeric values in the 3GPP text |
| Third-order polynomial used in a LEO massive-MIMO paper | ρ_n = β1 + β3 \|u_n\|^2 with β1 = 2.96, β3 = 0.1418·exp{−j2.816} (the symbol before 2.816 is an unmapped glyph in the PDF text layer, read here as j); P_max = 6 dBm; ξ_max = 0.3 | — | arXiv:2206.04250 v1, section V | "The maximum output power and efficiency of the NPAs are set as Pmax = 6 dBm and ξmax = 0.3. The values for the NPA model's parameters are set as β1 = 2.96 and β3 = 0.1418 exp{−[glyph]2.816} [49]." | medium (values taken by that paper from its reference [49], a 1992 paper on quadrature modulator misalignment, not from a satellite amplifier) |
| Rapp smoothness for a satellite GaN SSPA | not sourced | — | — | — | assumption (section 3.9) |
| Amplifier efficiency, class B and ℓ-way Doherty | P_PA(ξ) = (4 P_out^max / (ℓ π))·sqrt(ξ) for 0 < ξ ≤ 1/ℓ^2, and (4 P_out^max / (ℓ π))·((ℓ+1) sqrt(ξ) − 1) for 1/ℓ^2 < ξ ≤ 1, with ξ the power loading factor (IBO = 10 log10(1/ξ)); class B is ℓ = 1 | — | arXiv:1305.3959 v1, section IV-B, equation (18) | "The Doherty PA includes the special case of the class B PA with ℓ = 1." | high for the formula as a published model; it is an idealised circuit model |
| Amplifier power consumption used in the LEO literature | P_n = (sqrt(P_max)/ξ_max)·sqrt(P_rad,n), i.e. efficiency η = ξ_max·sqrt(P_rad,n/P_max) | — | arXiv:2206.04250 v1, equation (12), attributed there to Persson et al. (2014) | "The power consumption of the nth NPA is given by [42]" | high as a quoted model |
| Ka-band downlink GaN MMIC Doherty amplifier (16.3–20.3 GHz) | output 36.6–37.7 dBm; PAE 23–31 % at saturation; about 20 % at 6 dB OBO; NPR > 17 dB at 18.8 GHz | — | Piacibello et al. 2022, abstract | "36.6–37.7-dBm output power, 23%–31% power-added efficiency, 18–22-dB gain at saturation, and around 20% power-added efficiency at 6-dB output back-off"; "suitable for satellite applications where additional linearization is usually unfeasible" | low (abstract only) |
| Ka-band downlink GaN MMIC Doherty amplifier (17.3–20.3 GHz) | NPR > 25 dB and PAE 30 % at 36 dBm with a 100 MHz signal | — | Piacibello et al. 2024, abstract | "maintain a noise-to-power ratio (NPR) higher than 25 dB and power-added efficiency (PAE) of 30% while providing 36 dBm of output power" | low (abstract only) |
| Ka-band GaN MMIC amplifier (17.7–20.2 GHz) | 4 W saturated; 2 W nominal at 3 dB OBO; 28–36 % peak PAE | — | Piacibello et al. 2026, abstract | "designed for 4-W saturated output power and 2-W nominal operation at 3-dB output back-off"; "28–36% peak power-added efficiency over 17.7–20.7 GHz" | low (abstract only) |
| Ka-band GaN SSPA unit (17.3–20.2 GHz), engineering model | > 125 W at 3 dB compression; overall efficiency > 24 % including power supply; > 100 W at 1 dB compression with NPR better than 13 dB | — | Giofrè et al. 2023, abstract | "more than 125W output power at only 3dB of compression. Gain and overall efficiency are respectively better than 70 dB and 24% (including the power consumption of the EPC and PSU)"; "Noise-to-Power Ratio (NPR) better than 13dB" | low (abstract only; a single high-power unit, not a per-element amplifier) |
| S-band GaN SSPA efficiency against back-off for a space payload | not found in reachable sources | — | — | — | not sourced |

Qualitative statements of the standards that bear on the amplifier operating point:

- TR 38.821 V16.2.0, clause 6.1.2 (end): "HPA non-linearity modelling is not considered as part of the baseline
  for link level simulations." and "PAPR optimizations for downlink channels are not necessary to be specified
  for NTN at least for Rel-17."
- TR 38.811 V15.4.0, clause 7.3.7.2.1: "A key component in the satellite payload architecture is a PA. It
  exhibits nonlinear behavior when driven near saturation in an effort to increase power efficiency."
  and "Tradeoffs are often made between the amplifier OBO and the nonlinear signal distortion, such that the
  total degradation of output power and signal distortion is minimized."
- Same clause: "the total degradation of CP-OFDM with over a typical satellite transponder is about 6 dB for
  QPSK modulation and 7.6 dB for 16-QAM, whereas that for DFT-spread-OFDM is about 4 dB for QPSK and 6 dB for
  16-QAM" (values taken by the TR from ETSI TR 103 297, which was not reachable), and "The additional 2 dB
  output backoff may represent 20 to 40 percent reduction of link capacity compared to State of the art satellite
  radio interface, depending on whether the satellite is bandwidth limited or power limited."
- TR 38.811 V15.4.0, clause 7.3.7.2.2: "In second and much more common case for communicating to small UEs,
  the satellite amplifier is used to send only one NR CP-OFDM downlink. It is highly desirable to operate the
  amplifier with as small OBO as possible."
- TR 38.811 V15.4.0, clause 7 summary table, row "Power limited link budget": "To maximise the throughput /
  power ratio, the operation point in the power amplifier at satellite or at the UE shall be set as close as
  possible to the saturation point, when needed."

### 3.6 Emission requirements and power flux density

| Name | Value | Unit | Source | Verbatim | Confidence |
|---|---|---|---|---|---|
| ACLR, SAN type 1-H and 1-O below 10 GHz, LEO class | 24 | dB | TS 38.108 V20.0.0, Table 6.6.3.2-2 ("SAN ACLR limit for LEO class"); clause 9.7.3.2 applies it to type 1-O | "3, 5, 10, 15, 20 \| BW Channel \| NR of same BW (NOTE 2) \| Square (BW Config ) (NOTE 1) \| 24" | high |
| ACLR, same, GEO class | 14 | dB | TS 38.108 V20.0.0, Table 6.6.3.2-1 | "... \| 14" | high |
| ACLR, SAN type 1-O above 10 GHz (bands n248, n247), LEO class | 16 | dB | TS 38.108 V20.0.0, Table 9.7.3.2a-2 | "n248, n247 \| 10, 15, 20, 25, 35, 50, 70,100 \| BW Channel \| ... \| 16" | high |
| ACLR, SAN type 2-O (Ka), LEO class | 12 (n512, n511, n510); 16 (n509, n508) | dB | TS 38.108 V20.0.0, Table 9.7.3.3-2 | "n512, n511, n510 \| 50, 100, 200, 400 \| BW Channel \| ... \| 12" | high |
| EVM limits (PDSCH) | QPSK 17.5; 16QAM 12.5; 64QAM 8 (optional for type 1-H) | % | TS 38.108 V20.0.0, Table 6.5.2.2-1 and Table 9.6.2.3.1-1 | "QPSK \| 17.5 %"; "16QAM \| 12.5 %"; "64QAM (NOTE) \| 8 %" | high |
| Out-of-band emission mask, FR1-NTN | max(SE limit, P_rated,t,sys − 10 log10(BW_SAN) − 24 − Δ_Sat_Class − 40 log10(2 (f_offset − 0.002)/BW_SAN + 1)) dBm in 4 kHz, Δ = 0 dB (GEO), 3 dB (LEO) | dBm / 4 kHz | TS 38.108 V20.0.0, Table 6.6.4.2-1 | "in line with Annex 5 of ITU recommendation SM.1541-6 [9]"; "=0 dB for GEO class and ... =3 dB for LEO class" | high |
| Rated output power of a SAN | manufacturer declaration, subject to regulation | — | TS 38.108 V20.0.0, Table 6.2.1-2, note | "P rated,c,sys or P rated,c,TABC of SAN shall be based on manufacturer declaration and comply with regulation requirement." | high |
| S-band NTN band n256 | UL 1980–2010; DL 2170–2200 | MHz | TS 38.108 V20.0.0, Table 5.2-1 | "n256 \| 1980 MHz – 2010 MHz \| 2170 MHz – 2200 MHz \| FDD" | high |
| Ka-band NTN band n512 | UL 27500–30000; DL 17300–20200 | MHz | TS 38.108 V20.0.0, clause 5.2 (FR2-NTN table) | "n512 1 \| 27500 - 30000 MHz \| 17300 - 20200 MHz \| FDD" | high |
| ITU Radio Regulations Article 21 PFD limits for 2170–2200 MHz and 17.7–20.2 GHz | **not sourced** | — | the ITU site is not reachable; TR 38.821, TR 38.811, TR 38.863 and TS 38.108 do not quote them | TR 38.821 Annex C is qualitative: "(ITU, 2016) limits the maximum equivalent power flux densities (EPFD) of the NGSO system" | not sourced |
| Example of a PFD coordination threshold quoted in a 3GPP document (L-band, Japan) | −150 | dB(W/m^2) in any 4 kHz | TR 38.863 V20.0.0, clause 5.2 (quotation of RR No. 5.348A) | "shall be –150 dB(W/m2) in any 4 kHz band for all angles of arrival, instead of those given in Table 5-2 of Appendix 5" | medium (other band; shows the form of the limit only) |
| Maximum in-band PFD declared for an operating direct-to-device LEO system (about 2 GHz and 2.6 GHz) | −80 | dB(W m^-2 MHz^-1) | arXiv:2610.14336 v1, section 4.3, citing the operator's FCC Schedule S filing (SpaceX 2023) | "This is 54 dB below the maximum pfd of −80 dB(W m−2 MHz−1) in the operator's Schedule S (SpaceX 2023)." | medium (secondary source; the filing itself was not reachable) |
| Aggregate out-of-band PFD limits for direct-to-device space stations | −108 (UK, 2.6 GHz band); −120 (US, bands below 2 GHz) | dB(W m^-2 MHz^-1) | arXiv:2610.14336 v1, section 5, citing Ofcom (2025) and FCC 24-28 | "the aggregate out-of-band limits for all D2D space stations of −108 dB(W m−2 MHz−1) in the UK 2.6 GHz band (Ofcom 2025b) and −120 dB(W m−2 MHz−1) in the US rules for the bands below 2 GHz (FCC 24-28)" | medium (secondary source) |
| Space-station spurious-domain limit (ITU-R SM.329) | attenuation of 43 + 10 log10 P or 60 dBc, whichever is less stringent, in 4 kHz; −40 dBW in 4 kHz for P = 20 dBW | — | arXiv:2610.14336 v1, section 5, citing ITU-R SM.329 Table 2 | "SM.329 Table 2 limits space-station spurious emissions to an attenuation of 43+10 log10 P or 60 dBc, whichever is less stringent, in 4 kHz, with P the power supplied to the antenna transmission line" | medium (secondary source) |

### 3.7 Array sizes and payload power in open papers

No reachable document gives the element count of an operational LEO direct-radiating-array payload. What open
papers state:

| Name | Value | Source | Verbatim | Confidence |
|---|---|---|---|---|
| Per-beam EIRP, peak gain and port power of an operating direct-to-device LEO payload (Starlink, filing for 1990–1995 MHz) | EIRP 49–58 dBW; peak gain 29–38 dBi; P = 20 dBW per beam | arXiv:2610.14336 v1, section 5 (from the operator's Schedule S) | "The Schedule S beams combine EIRP of 49–58 dBW with peak gains of 29–38 dBi (SpaceX 2023), so P=20 dBW per beam (a 2023 filing for 1990–1995 MHz, taken to hold at 2.6 GHz)" | medium (secondary source; the element count is not given) |
| Satellite size of two direct-to-cell operators | about 4 m^2 (Lynk Global); about 128 m^2 (AST SpaceMobile) | arXiv:2511.18455 v1, section I, citing a magazine article | "a satellite size of around 4 m 2 while the latter is planning a constellation of around 170 satellites with a massive satellite with a size of around 128 m 2 [1]" | low (tertiary; satellite size, not array size) |
| Direct-to-cell sizing rule of thumb at 500 km | hundreds of elements (N ≈ 100, A_e ≈ 2 m^2, d ≈ λ) for handheld power; thousands (N ≈ 2000, A_e ≈ 50 m^2) for a cell radius below 5 km | arXiv:2511.18455 v1, section II and Figure 2 | "a mid-size satellite at LEO altitude of 500 km with hundreds of radiating elements can fulfill the power requirements (P rx) of a common handheld terminal. On the other hand, a satellite requires thousands of elements" | medium (a design study, not a flown payload) |
| Array assumed in a system-level NR-NTN study whose satellite gains equal the TR 38.821 Set-2 values | 28 × 28 elements, spacing 0.46 λ; G_T = 24 dBi (S) and 30.5 dBi (Ka) | arXiv:2205.10721 v3, section II-B | "placing 28 elements along both the x-axis and y-axis with equal spacing of 0.46λ"; "The satellite transmit gain GT is 24 dBi and 30.5 dBi for S band and Ka band, respectively." | high as a quotation (simulation assumption) |
| Array assumed in the LEO massive-MIMO line of work | 16 × 16, half-wavelength | arXiv:2002.08148 v1, section V | "Mx = My = 16 with half-wavelength antenna spacing in both the x- and y-axes" | high as a quotation (simulation assumption) |
| Array and amplifier assumed in a LEO paper with non-linear amplifiers | 12 × 12, half-wavelength, Ku band 11.45 GHz, B_w = 0.25 GHz, K = 9, T_n = 300 K, P_max = 6 dBm per amplifier, ξ_max = 0.3 | arXiv:2206.04250 v1, section V | "equipped with N x t = N y t = 12 antennas separated by half of the wavelength at both the x- and y- axes serving K = 9 single antenna UTs" | high as a quotation (simulation assumption) |
| Array assumed in a multi-beam direct-radiating-array study | 16 × 16, 28 GHz, element spacing 0.6 λ, 500 km, 40 dBm total power | arXiv:2502.16592 v1, sections II-A and IV | "Antenna Array: 16 x 16 lattice planar array."; "an inter element space between antennas of 0.6 λ"; "We consider 40 dBm total power." | high as a quotation (simulation assumption) |

### 3.8 Derived values (computed in this note from the sourced numbers; not quotations)

Speed of light 299 792 458 m/s; half-wavelength spacing; ideal element gain π (4.97 dBi, an element of area
λ^2/4); uniform weights. Script: section 4.

| Name | Value | Basis | Confidence |
|---|---|---|---|
| Aperture efficiency implied by the 3GPP gains | S Set-1 0.57; S Set-2 0.57; Ka Set-1 0.65; Ka Set-2 0.64 | G_max / (π D/λ)^2 | high (arithmetic) |
| Broadside gain of an 8 × 8 array | 23.0 dBi | 10 log10(π N) | high (ideal array) |
| Broadside gain of a 16 × 16 array | 29.1 dBi | same | high (ideal array) |
| Array size that matches a 3GPP gain | 24 dBi: 9 × 9 (8 × 8 is 1 dB short); 30 dBi and 30.5 dBi: 18 × 18 to 19 × 19 (16 × 16 is 1 to 1.5 dB short); 38.5 dBi: 47 × 47 | same | high (ideal array) |
| 3 dB beamwidth of a uniformly weighted array at broadside | 8 × 8: 0.2215 in direction cosine (12.7°); 16 × 16: 0.1108 (6.35°) | 0.886·λ/(Nx·d) | high (standard result) |
| Array size that matches a 3GPP beamwidth | 4.41°: 23 × 23; 8.83°: 11.5 per side; 1.76°: 57 per side | same | high |
| RF power per beam at the antenna | S Set-1, 30 MHz: EIRP 48.77 dBW, P = 18.77 dBW = 75.4 W. S Set-2, 30 MHz: EIRP 42.77 dBW, P = 75.4 W. Ka Set-1 and Set-2, 400 MHz: EIRP 30.02 and 22.02 dBW, P = −8.48 dBW = 0.14 W | rule of TR 38.863, clause 6.2.2.1 | high |
| Total and per-element RF power needed to reach the 3GPP EIRP with an ideal array (one beam) | S Set-1 EIRP with 16 × 16: 93.7 W total, 0.37 W (25.6 dBm) per element. S Set-2 EIRP with 8 × 8: 94.1 W total, 1.47 W (31.7 dBm) per element. S Set-1 EIRP with 8 × 8: 375 W total, 5.9 W per element. Ka Set-2 EIRP with 16 × 16: 0.20 W total, 0.8 mW per element. Ka Set-1 EIRP with 16 × 16: 1.25 W total, 4.9 mW per element | EIRP − 10 log10(π N) | high (arithmetic), the mapping itself is an assumption |
| Power flux density on the ground produced by the 3GPP EIRP densities (free space) | S Set-1: −92.6 at nadir, −97.6 at 30° elevation. S Set-2: −98.6, −103.6. Ka Set-1: −122.6, −127.6. Ka Set-2: −130.6, −135.6, all in dB(W/m^2) per MHz (subtract 24.0 dB for a 4 kHz reference bandwidth) | EIRP density − 10 log10(4π d^2), d = 600 km and 1075.1 km | high (arithmetic) |
| Beam-centre SNR without margins at nadir | S Set-1 handheld, 30 MHz: about 16.9 dB (6.63 dB + 5.07 dB shorter path + 3.0 dB shadow margin + 2.2 dB scintillation). Ka Set-1 VSAT: about 14.0 dB (8.58 + 5.07 + 0.3) | Table 6.1.3.3-1 rows SC9, SC6 and FSPL difference between 1075 km and 600 km | medium (atmospheric loss at 90° not recomputed) |
| Rapp amplifier, Gaussian input: output back-off and signal-to-distortion ratio against input back-off (IBO as defined in FORMULATION 3.1) | p = 2: IBO 0/3/5/8/10 dB gives OBO 2.69/4.33/5.75/8.26/10.12 dB and SDR 13.0/17.1/21.0/28.5/34.7 dB. p = 3: OBO 2.35/4.00/5.46/8.10/10.03 dB and SDR 12.7/17.5/22.2/32.3/41.3 dB. p = 1.1: OBO 3.70/5.33/6.64/8.91/10.59 dB and SDR 13.3/16.3/18.7/23.1/26.4 dB. Soft limiter: OBO 1.99/3.63/5.19/8.01/10.00 dB and SDR 12.1/17.5/23.5/39.3/57.0 dB | Gauss–Laguerre quadrature of b = E[y x*]/E\|x\|^2 and E\|y\|^2; SDR = \|b\|^2 p_n / (E\|y\|^2 − \|b\|^2 p_n); all distortion counted, in-band and out-of-band | high for the arithmetic (the verification pass reproduced every entry with a dense trapezoidal integration, and the soft-limiter entries with the closed form E\|y\|^2 = P(1 − e^{−1/P}), b = 1 − e^{−1/P} + (1/2)·sqrt(π/P)·erfc(1/sqrt(P)), P the input power relative to saturation); the Gaussian-input assumption is the modelling limit |
| Rapp gain compression at G·r = A_sat | p = 1.1: 2.74 dB; p = 2: 1.51 dB; p = 3: 1.00 dB | 2^{−1/(2p)} | high |
| Class-B efficiency against output back-off | 78.5 % at 0 dB; 55.6 % at 3 dB; 44.2 % at 5 dB; 39.4 % at 6 dB; 24.8 % at 10 dB | η = (π/4)·10^{−OBO/20}, from arXiv:1305.3959 equation (18) with ℓ = 1 | high for the model |
| Monostatic echo carrier-to-noise density for a point target, receive through the same aperture | S Set-1 (EIRP 48.77 dBW, G/T 1.1 dB/K): 27.9 dBHz at 600 km and 17.8 dBHz at 1075 km for σ = 30 dBsm; 7.9 and −2.2 dBHz for σ = 10 dBsm. S Set-2: 15.9 dBHz at 600 km for 30 dBsm. Ka Set-1 (G/T 13 dB/K of the 30 GHz uplink assumed at 20 GHz): 1.0 dBHz at 600 km for 30 dBsm | C/N0 = EIRP + G/T + 20 log10 λ + σ − 30 log10(4π) − 40 log10 R + 228.6 | medium (free space, no processing or pattern losses) |

### 3.9 Values that could not be sourced, with proposed assumptions

| Quantity | Status | Proposed assumption (to be labelled as such in the thesis) |
|---|---|---|
| Rapp smoothness p of a space-qualified GaN SSPA | not sourced. The only sourced values are terrestrial: p = 1.1 (above 6 GHz, R4-163314) and p = 3 (below 6 GHz base station with DPD and CFR, R1-167297) | Keep p ∈ {2, 3} as the main cases, state that p = 3 has a 3GPP precedent and p = 2 does not, and add p = 1.1 with AM/PM as a sourced "soft" stress case |
| Unit of the modified-Rapp AM/PM output | not stated in TR 38.803 or R4-163314. With A = −345, B = 0.17, q = 4 the function tends to A·B^q = −0.288 for large x: −16.5° if read as radians, −0.29° if read as degrees | Read it as radians (the only reading with a non-negligible effect), state the choice, and treat AM/PM as an optional sensitivity case |
| Saturation power per element P_sat | not sourced | Derive from the 3GPP EIRP: P_sat = OBO_ref × (EIRP / (π N)) / N, with OBO_ref = 5 dB following NOTE 5 of Table 6.1.1.1-1. For the S-band, 16 × 16, Set-1, 30 MHz: 0.37 W average, P_sat ≈ 1.16 W (30.6 dBm). For S-band, 8 × 8, Set-2: 1.47 W average, P_sat ≈ 4.65 W (36.7 dBm). The Rel-18 remark that a phased-array model "needs further discussion" is the evidence that no standard value exists |
| Number of simultaneous beams sharing the array | not sourced (3GPP values are "per beam") | One composite beam set in the model: the K user streams and the sensing streams together use the per-beam power of 3.8; a multi-beam load factor can be added as a scalar later |
| DC efficiency of the per-element SSPA against back-off | no S-band value found; Ka-band abstracts give 23–36 % peak PAE and about 20 % at 6 dB OBO (Doherty) | Use η(OBO) = η_max·10^{−OBO/20} (class-B law, sourced as a model) with η_max = 0.55 for S-band and 0.30 for Ka-band, both labelled as assumptions; report results at equal P_sat first and at equal DC power second |
| Article 21 PFD limit values for 2170–2200 MHz and 17.7–20.2 GHz | not sourced | Do not quote limit values. Report S3 in absolute dB(W/m^2/MHz) computed from the scenario EIRP, and compare with the secondary-source figures of 3.6 (−80 in-band declared maximum; −108 and −120 out-of-band aggregate), each cited as "as quoted by" |
| Element pattern g_e(u) of a satellite array element | not sourced for satellites (the array and element patterns found in TR 38.863 are for terrestrial base stations, e.g. Table 6c.2.3.2-2, and for the phased-array user terminal) | cos^q(θ) with peak gain π (4.97 dBi) for half-wavelength spacing; q = 1 as default |
| Radar cross-sections and integration time for the S1 reality check | not sourced in this cluster | σ ∈ {10, 30, 50} dBsm and coherent integration 10 ms to 1 s, labelled as assumptions |

---

## 4. Cross-checks performed here

Small numpy scripts (no heavy computation), kept outside the repository at
`/tmp/claude-0/s/956804330469/scratchpad/c3lit/L5_scripts/checks.py` and `.../radar.py`.

### 4.1 Antenna pattern against Table 6.1.1.1-1

The half-power point of 4·(J1(x)/x)^2 is x = 1.61634. With ka = π D/λ:

| Set | D/λ | HPBW from the Bessel pattern | HPBW in the table | Beam diameter 2 h tan(HPBW/2) | Table |
|---|---|---|---|---|---|
| S Set-1 (2 m, 2 GHz) | 13.34 | 4.4198° | 4.4127° | 46.2 km | 50 km |
| S Set-2 (1 m) | 6.67 | 8.8462° | 8.8320° | 92.7 km | 90 km |
| Ka Set-1 (0.5 m, 20 GHz) | 33.36 | 1.7676° | 1.7647° | 18.5 km | 20 km |
| Ka Set-2 (0.2 m) | 13.34 | 4.4198° | 4.4127° | 46.2 km | 50 km |

The table beamwidths are 0.16 % smaller than the exact half-power width of the stated pattern (cause not
identified; rounding of c does not explain it). The beam diameters of the table are rounded values, which the
table itself anticipates ("The beam diameter and beam spacing values can be computed directly from the 3 dB beam
width assumptions and should be considered as informative", Table 6.1.1.1-4). The adjacent beam spacing
sqrt(3)·sin(HPBW/2) gives 0.06668, 0.13336, 0.02667, 0.06668, equal to the Table 6.1.1.1-6 values.

### 4.2 Terminal G/T and link budget

G/T = G_R − N_f − 10 log10(T_0 + (T_a − T_0)·10^{−0.1 N_f}) (equation (6.1.3.1-3), read from the image) gives
−31.62 dB/K for the handheld terminal and 15.86 dB/K for the VSAT; the table lists −31.6 and 15.9.
CNR = EIRP + G/T − k − PL_FS − PL_A − PL_SM − PL_SL − PL_AD − B (equation (6.1.3.1-2), read from the image)
gives SC9 6.63, SC6 8.58, SC24 0.63, SC21 0.58 dB; the table lists 6.6, 8.5, 0.6, 0.5.
FSPL at 600 km altitude and 30° elevation (slant range 1075.1 km): 159.10 dB at 2 GHz and 179.10 dB at 20 GHz.

---

## 5. Per-work notes

**[1] TR 38.821 V16.2.0.** System-level calibration assumptions for NR over satellite. Model: single satellite,
19 beams on a hexagonal UV grid, reflector-equivalent Bessel beam, clear-sky line of sight. Two parameter sets
per orbit and band. Result used here: Tables 6.1.1.1-1 to -6, Table 6.1.3.2-1, Table 6.1.3.3-1. The report
excludes amplifier non-linearity from its baseline (quotation in 3.5) and states its EIRP for a bracketed 5 dB
back-off (Set-1 only). Annex C describes NGSO–GSO in-line interference qualitatively and gives no limit values.
The architecture clause describes the transparent payload as "an analogue RF repeater". The report defines no
array geometry, element count or per-element amplifier for the satellite; the only array-related satellite
statement found is the generic gain rule of equation (6.1.3.1-6) (read from the image), G_T = G_T,e +
10 log10(N_T,a) for an "array antenna" against 10 log10(η π^2 D^2/λ^2) for a "parabolic antenna", with
"transmit antenna element gain" and "the number of transmit antenna elements". This is the same rule as (E3).
Clause 6.1.1.2 gives calibration results with inter-beam interference (table in 3.3).

**[2] TR 38.811 V15.4.0.** Channel and antenna models. Clause 6.4.1 gives the circular-aperture pattern
(equation in 3.4) and, for HAPS only, allows "a uniform rectangular panel array with dual linear polarization".
Clause 7.3.7.2 is the only 3GPP NTN text found on the amplifier trade-off; it argues in terms of total
degradation against OBO and concludes: "PAPR reduction techniques of CP-OFDM signal on the downlink would be
beneficial to optimize the capacity of non-terrestrial networks and therefore could be considered in future
studies." It states that for HAPS "SSPA is likely to be used instead of traveling wave tube"; it does not give
an amplifier model or parameters.

**[3] TR 38.803 V14.5.0, Annex A.** Catalogue of amplifier models (Rapp, Saleh, Ghorbani, polynomial,
Hammerstein, generalised memory polynomial). Gives the Rapp and modified Rapp forms without numbers. The numeric
content of the annex is the set of memory-polynomial coefficient tables (2.1 GHz GaAs, 2 GHz GaN, 28 GHz CMOS,
28 GHz GaN), which are not memoryless Rapp parameters and were not transcribed.

**[4] TS 38.108 V20.0.0.** Normative RF requirements for satellite access nodes. Three types: "SAN type 1-H"
(FR1-NTN, conducted requirements at "TAB connectors" plus over-the-air requirements), "SAN type 1-O" (FR1-NTN,
over-the-air only), "SAN type 2-O" (FR2-NTN, over-the-air only). Output power is a manufacturer declaration.
Clause 4.3.1 (read in the verification pass) does describe an array architecture in general terms: "The RF
part of the satellite payload is composed of a transceiver unit array and a composite antenna array. The
transceiver unit array contains an implementation specific number of transmitter units and an implementation
specific number of receiver units." The rated carrier output power P_rated,c,TABC is defined per TAB connector
and declared by the manufacturer (clause 6.2); no number of units, geometry or power value is given. The
ACLR requirement for the LEO class is 24 dB below 10 GHz and 12 to 16 dB in Ka band. These values are far below
the 45 dB of terrestrial base stations quoted in R1-167297 ("ACLR for BS => 45 dB"), which is consistent with
satellites being operated close to saturation (an interpretation made in this note, not a statement of the
TS).

**[5] TR 38.863 V20.0.0.** Co-existence study. Re-uses the TR 38.821 sets, converts EIRP density to conducted
power, and records that a satellite phased-array model was left for further discussion. Its "Phased array -
45x45" and "78x78" entries are antennas of the Ku-band user terminal ("The antenna assumptions for VSAT UE
include Parabolic, Phase array 45x45 and Phase array 78x78"), not of the satellite.

**[6] R4-163314.** Source of the widely used modified-Rapp numbers (3.5). It argues that a clipping model is
too optimistic ("clipping model has ideal AM/AM curve up to PA's saturation level and no AM/PM distortion on any
input signal levels") and proposes the modified Rapp model for 30 and 70 GHz. It attributes the model to an
IEEE 802.15.3c document and to Honkanen and Häggman (1997) (its references [8] and [9]); neither was read.

**[7] R1-167297.** Summary of the RAN1 e-mail discussion; gives the Rapp parametrisation for the downlink below
6 GHz (p = 3) and notes "the gain of the model can be chosen freely, as it depends on the input signal reference
level".

**[8] R4-164168.** Text that became Annex A of TR 38.803. Conclusion on memoryless models: "In particular for
larger bandwidths, simple memoryless models such as Rapp are insufficient, and memory models are necessary."

**[9] You et al. 2020 (arXiv v1).** Read for the simulation set-up only: 16 × 16 half-wavelength planar array,
Rician factor 10 dB, normalised channel power. No link budget, no amplifier model. Not read: the precoder
derivations.

**[10] You et al. 2022 (arXiv v1).** Read for the amplifier and power models only: third-order memoryless
polynomial per antenna, power consumption proportional to the square root of the radiated power per amplifier
(equation (12)), Ku-band 12 × 12 array, P_max = 6 dBm per amplifier. Communication only, hybrid precoding,
energy-efficiency objective. Not read: the optimisation method and the results.

**[11] Joung et al. 2014 (arXiv v1).** Read for the amplifier models: Rapp and soft limiter (section II) and the
class-B/Doherty power consumption model (equation (18)). Rapp definition in the paper (equation transcribed, not a text quotation):
L_PA(a_t) = sqrt(g) a_t (1 + (sqrt(g) a_t / b_sat)^{2p})^{−1/(2p)}, with "p controls the smoothness of the
transition from the linear region to the saturation region". Single-antenna OFDM; no array.

**[12] Indermuehle et al. 2026 (arXiv v1).** Radio astronomy measurements of an operating direct-to-device LEO
constellation. Relevant statements: harmonics of the 2.6 GHz downlink are generated on the satellite and are
received far outside the serving beams — "The carrier gains 29–38 dBi from the array, whereas the harmonics are
received at these levels well outside the serving beams. Studies that model harmonics as a fixed number of dB
below the carrier, using the carrier's antenna pattern, therefore underestimate them outside the serving beam."
On back-off: "each dB of back-off lowers the carrier by 1 dB and an order-N product by N dB." Limits of use for
this thesis: the measured products are harmonics at 2f to 4f and wide intermodulation skirts around them, not
the in-band and adjacent-band distortion that a baseband Bussgang model describes; next to the carriers the
authors detect nothing ("Next to the carriers no satellite emission is detected to 33 dB below the carriers").
The paper is a preprint; its regulatory figures are secondary quotations.

**[13] Tuzi et al. 2025 (arXiv v1).** Position paper on swarms for direct-to-cell. Used only for orders of
magnitude of element counts and aperture sizes (3.7).

**[14] Zhang et al. 2022 (arXiv v3).** System-level simulation with the TR 38.821 Set-2 gains and a 28 × 28
array at 0.46 λ. Note the inconsistency inside that set-up: an ideal 28 × 28 array at 0.46 λ has about 33.2 dBi
(4π·(28·0.46)^2), well above the 24 dBi it is assigned for S-band; the paper does not say how G_T relates to the array (its reference [3] is TR 38.821 V16.1.0); the reading that the gain is taken from 3GPP and the array is used only for steering is an inference of this note.

**[15] Vasquez-Peralvo et al. 2025 (arXiv v1).** Multi-beam direct radiating array at 28 GHz, 16 × 16, 0.6 λ,
40 dBm total power; studies how evenly the activation is spread over elements. Read for parameters only.

**[16]–[19] Rapp 1991, Saleh 1981, Honkanen and Häggman 1997, Maltsev et al. 2010.** Not read. Listed because
the 3GPP contributions name them as the origin of the Rapp model, the Saleh model and the modified-Rapp
parametrisation. Nothing is claimed about their content beyond what the citing 3GPP documents say.

**[20] Persson et al. 2014.** Abstract only: "We investigate multiple-input single-output channel capacity
taking dissipation in the power amplifiers into account." Listed as the origin, according to [10], of the
square-root power consumption law.

**[21]–[24] Piacibello et al. 2022, 2024, 2026; Giofrè et al. 2023.** Abstracts only; the efficiency and
linearity figures of 3.5 are the abstract statements. They indicate that Ka-band space GaN amplifiers have
peak efficiencies near 30 % and are specified with a noise-power ratio at a few dB of back-off. They are single
devices, not characterised per-element array amplifiers, and no AM/AM curve or Rapp fit was available.

---

## 6. Equations the thesis needs, in the notation of FORMULATION.md

**(E1) Channel gain beta_k from the 3GPP link budget.** For user k at slant range d_k and off-boresight
direction u_k, with h_k = sqrt(beta_k) a(u_k):

    beta_k = g_e(u_k) · G_UT,k · (λ / (4π d_k))^2 / (L_atm,k · L_sm,k · L_sc,k),
    d_k = sqrt(R_E^2 sin^2 α_k + h^2 + 2 h R_E) − R_E sin α_k,
    FSPL_dB = 32.45 + 20 log10(f_c[GHz]) + 20 log10(d_k[m]).

G_UT = 0 dBi (handheld) or 39.7 dBi (VSAT); L_atm = 0.1 dB (S) or 0.5 dB (Ka) at 30° elevation; L_sm = 3 dB
(handheld) or 0 dB (VSAT); L_sc = 2.2 dB (S) or 0.3 dB (Ka), all from Table 6.1.3.3-1. With half-wavelength
spacing the lossless element gain at broadside is g_e(0) = π.

**(E2) Noise power.** sigma_k^2 = k_B T_sys,k B with

    T_sys,k = T_a,k + T_0 (10^{N_f,k/10} − 1),   T_0 = 290 K,

which is equation (6.1.3.1-3) of TR 38.821 rewritten (G/T = G_R / T_sys with T_sys referred to the antenna
port). Handheld: T_sys = 1453 K; VSAT: 242 K. B = 30 MHz (S) or 400 MHz (Ka) divided by the reuse factor.

**(E3) Total power from EIRP density.** For a reference beam with EIRP density e (W/MHz) over bandwidth B:

    P_ref = e·B / G_max,          per-element average  p_bar = e·B / (g_e(0)·N^2)   for an ideal array,

because the broadside EIRP of N elements each radiating p_bar with coherent combining is g_e(0)·N^2·p_bar.
In dB the array gain used here is the rule of TR 38.821 equation (6.1.3.1-6), G_T = G_T,e + 10 log10(N_T,a)
(N is the number of elements in both expressions; the N^2 above comes from total power N·p_bar times gain
g_e(0)·N).

**(E4) Rapp amplifier (identical to FORMULATION 3.1 and to TR 38.803 Annex A).**

    g(r) = G r / (1 + (G r / A_sat)^{2p})^{1/(2p)},     P_sat = A_sat^2,
    phi(r) = A_pm r^q / (1 + (r / B_pm)^q)   (modified Rapp; unit to be fixed by the thesis, see 3.9),
    IBO_n = A_sat^2 / (G^2 p_n),     OBO_n = P_sat / E|y_n|^2.

Sourced parameter sets: (p, A_pm, B_pm, q) = (1.1, −345, 0.17, 4) with G = 16 and A_sat = 1.9 V (r in volts),
and (3, −0.14, 1.2, 5) with a 57.6 dBm saturation power. Because A_pm and B_pm are tied to the absolute input
scale, the AM/PM term must be rescaled when G and A_sat are normalised: with r' = r/c, B'_pm = B_pm/c and
A'_pm = A_pm·c^q.

**(E5) Reference-beam pattern for comparison plots (3GPP reflector model).**

    G_ref(θ) = G_max · 4 |J1(k a sin θ) / (k a sin θ)|^2,   G_ref(0) = G_max,   k a = π D / λ.

The array designs of the thesis should be plotted against this curve for the matching 3GPP set.

**(E6) Beamwidth unit for the separation sweep.** In direction-cosine space the 3 dB width of a uniformly
weighted Nx-element line at spacing d is Δu_3dB = 0.886 λ / (Nx d): 0.2215 for 8 elements and 0.1108 for 16 at
half-wavelength spacing. The 3GPP adjacent beam spacing sqrt(3)·sin(HPBW/2) equals 0.0668 (S Set-1), 0.1334
(S Set-2), 0.0267 (Ka Set-1), 0.0667 (Ka Set-2).

**(E7) Power flux density for metric S3.** For a ground point at range d in direction u:

    PFD(u) = a(u)^H R_y a(u) · g_e(u) / (4π d(u)^2 · B)        [W/m^2 per Hz],

reported in dB(W/m^2) per MHz. For the 3GPP sets this is −92.6 (S Set-1, nadir) to −135.6 (Ka Set-2, 30°).

**(E8) Efficiency model (assumption built on a sourced law).**

    eta(OBO) = eta_max · sqrt(E|y_n|^2 / P_sat) = eta_max · OBO^{-1/2},      P_DC = sum_n E|y_n|^2 / eta(OBO_n),

the class-B law of arXiv:1305.3959 equation (18) with eta_max = π/4 replaced by a technology value. In that paper
the argument is the power loading factor ξ of a soft limiter; identifying ξ with 1/OBO is exact only while
clipping is negligible, so (E8) is an approximation near saturation.

**(E9) Echo link budget for the S1 reality check (monostatic, same aperture).**

    C/N0 = EIRP · (G/T) · λ^2 · σ / ((4π)^3 R^4 k_B).

---

## 7. What is done and not done relative to RQ1–RQ3

- **RQ1 (per-element power).** The standards contain no per-element value for satellites. TS 38.108 has the
  concept (a transceiver unit array, and a rated carrier power per TAB connector for type 1-H) but leaves the
  number of units and the power to the manufacturer; TR 38.821 has a generic array gain rule (equation
  (6.1.3.1-6)) but no array. TR 38.821 and
  TR 38.863 specify per-beam EIRP density and a reflector-equivalent pattern; TS 38.108 leaves output power to
  manufacturer declaration, defined per "TAB connector" for type 1-H; TR 38.863 (clause 6a.2.3.1, 17/27 GHz
  study) records that a phased-array antenna model "needs further discussion". Open papers assume arrays (12 × 12 to 28 × 28) with a total-power budget or
  a per-amplifier maximum, without a sourced value. Not done anywhere in this cluster: a sourced per-element
  saturation power for a LEO array.
- **RQ2 (non-linearity).** 3GPP NTN work explicitly leaves amplifier non-linearity out of its baseline and
  assumes a bracketed 5 dB back-off. The sourced amplifier models are terrestrial (p = 1.1 above 6 GHz, p = 3
  below 6 GHz with predistortion). The one measurement paper on an operating LEO array [12] shows that
  non-linear products are received outside the serving beams, for harmonics; it does not measure in-band
  distortion patterns. Not done: any standard or measured spatial model of in-band distortion from a satellite
  array.
- **RQ3 (constant envelope).** No work read in full in this cluster addresses constant-envelope symbol-level
  transmission. One preprint found by the searches is adjacent: arXiv:2403.07435 (work 25, abstract only)
  designs broadened-beam weights for a LEO rectangular array under "constant modulus constraints (CMCs) favored
  for maximizing power amplifier (PA) efficiency". That is a constant modulus of the beamforming weights (every
  element at the same power), not of the transmitted symbols, and it is a single broadcast beam without sensing;
  it belongs to the per-element-power neighbourhood (RQ1) and should be read in full by the cluster that covers
  constant-envelope precoding. The standards
  give the two quantities needed to make the comparison fair: the back-off the reference EIRP assumes (5 dB,
  bracketed) and the emission requirements (ACLR 24 dB for the LEO class below 10 GHz, EVM 17.5 % for QPSK), which a
  backed-off linear design has to meet and a constant-envelope design changes the meaning of.

---

## 8. Implications for the formulation

1. **Section 5 must say how a reflector-equivalent 3GPP set maps to an array.** Recommended pairs: S-band,
   8 × 8 with Set-2 (24 dBi against 23.0 dBi ideal); S-band, 16 × 16 with Set-1 (30 dBi against 29.1 dBi);
   Ka-band, 16 × 16 with Set-2 (30.5 dBi against 29.1 dBi). Ka Set-1 (38.5 dBi) needs about 47 × 47 and is
   outside the planned sizes. The EIRP density, not the transmit power, should be the anchored quantity; the
   per-element power follows from (E3).
2. **The SINR thresholds {0, 5, 10, 15} dB should be tied to the link budget.** The 3GPP beam-centre downlink
   CNR at 30° elevation is 6.6 dB (S Set-1), 0.6 dB (S Set-2), 8.5 dB (Ka Set-1), 0.5 dB (Ka Set-2) with the full
   EIRP on one beam. At nadir without margins it is about 17 dB (S Set-1) and 14 dB (Ka Set-1). A threshold of
   15 dB is beyond the single-user value of every set at 30° elevation, and reachable only for S Set-1 at nadir
   without margins (by about 2 dB, before the K users share the power and before the 1 dB gain shortfall of a
   16 × 16 array). Either express the
   targets relative to the single-user SNR of the scenario, or shift the grid to about {−5, 0, 5, 10} dB for the
   S-band handheld case.
3. **The single-beam 3GPP link is noise-limited; the first-order cost of the amplifier is back-off, not
   distortion.** (Qualification added by the verification pass: this holds for the single-beam link budget of
   Table 6.1.3.3-1. The multi-beam calibration of Table 6.1.1.2-1 is interference-limited with full re-use,
   median SIR about −1 dB, and has a median SIR of about 9 dB with re-use 3, at an implied SNR of 13 to 16 dB
   for Set-1 at 90° elevation. In the thesis the inter-user interference is set by the precoder, so the
   single-user SNR is the relevant anchor, but the 3GPP numbers must not be cited as showing that the multi-beam
   downlink is noise-limited.)
   For a Rapp amplifier with Gaussian input the signal-to-distortion ratio is 13 dB at 0 dB input back-off and
   21 to 22 dB at 5 dB (p = 2, 3), against user SNRs of 0 to 9 dB at 30° elevation. Distortion at the user
   becomes comparable to noise only below roughly 2 to 3 dB of back-off or in the high-SNR (nadir, VSAT) cases.
   RQ2 should therefore report the communication loss split into a back-off term and a distortion term, and put
   weight on where the distortion is radiated (S3) and on the equal-DC-power comparison. A high-SNR scenario
   should be defined explicitly so that the distortion-aware design D3 has a regime in which it can matter.
4. **Back-off definitions.** FORMULATION 3.1 defines IBO and OBO; the 3GPP note does not say which one its
   5 dB is, and TR 38.811 argues in OBO. For Rapp with p = 2 an IBO of 5 dB is an OBO of 5.75 dB. Results should
   be indexed by OBO (the quantity that sets radiated power and efficiency), with IBO as the internal variable.
5. **Amplifier parameter sets.** Keep p ∈ {2, 3}; cite R1-167297 for p = 3; state that p = 2 is unsourced;
   add (p = 1.1 with AM/PM, R4-163314) as an optional sourced stress case, with the unit of the AM/PM function
   fixed explicitly and the rescaling of (E4) applied.
6. **Section 3.5 needs an efficiency law.** Use (E8); the class-B square-root law is sourced as a model, the
   peak efficiencies are assumptions (S-band) or abstract-level figures (Ka-band, about 0.3).
7. **Metric S3 can be made absolute.** With (E7) the out-of-coverage radiation is a power flux density that can
   be compared with the secondary-source figures of 3.6. The Article 21 values themselves must not be quoted
   until a primary or 3GPP-quoted source is found.
8. **Sensing reality check.** With the 3GPP per-beam EIRP and the satellite's own G/T, a monostatic point target
   of 30 dBsm at 600 km gives a carrier-to-noise density of 27.9 dBHz in S-band Set-1 and 1.0 dBHz in Ka-band
   Set-1. Monostatic detection is plausible only for large targets with long integration in S-band, and is not
   plausible in Ka-band at these power levels. The thesis should present S1 as illumination power (useful also
   for bistatic or ground receivers), run the S-band case as the main sensing scenario, and report the echo
   budget as stated in FORMULATION 3.4 without optimising it.
9. **Noise temperature.** sigma_k^2 = k_B T_sys B needs T_sys = T_a + T_0 (10^{N_f/10} − 1): 1453 K for the
   handheld terminal and 242 K for the VSAT, not 290 K.
10. **Out-of-scope list.** TR 38.803 and R4-164168 state that memoryless models are insufficient for large
    bandwidths. Section 6 of the formulation already excludes amplifier memory; the 400 MHz Ka-band case is where
    that exclusion is weakest and this should be said next to the Ka-band results.

---

## 9. What could not be reached or found

- ITU Radio Regulations (Article 21, Table 21-4; Article 22; Appendix 5) and ITU-R Recommendations SM.329,
  SM.1541, S.1528: `itu.int` is not reachable. No Article 21 limit value for 2170–2200 MHz or 17.7–20.2 GHz was
  found in TR 38.821, TR 38.811, TR 38.863, TS 38.108 or in the arXiv papers opened.
- ETSI TR 103 297 (source of the total-degradation figures quoted in TR 38.811): not reachable.
- IEEE 802.15.3c document 15-06-0477 and IEEE 802.11ad evaluation methodology (origin of the modified-Rapp
  parameters): not reachable; the unit of the AM/PM function could not be confirmed.
- Rapp (1991), Saleh (1981), Honkanen and Häggman (1997), Maltsev et al. (2010), Persson et al. (2014):
  metadata or abstract only; no open full text on a reachable host.
- Angeletti and De Gaudenzi, "A Pragmatic Approach to Massive MIMO for Broadband Communication Satellites",
  IEEE Access 2020 (doi:10.1109/ACCESS.2020.3009850): open access, but only on `ieeexplore.ieee.org`, which is
  not reachable; no arXiv copy found. Its abstract contains no array size, so it is not in the table of works.
- FCC filings (Schedule S of the direct-to-device operator), FCC 24-28, Ofcom licence documents: not reachable;
  used only through arXiv:2610.14336.
- The link budget companion contribution with CIR and CINR ("[24]" of TR 38.821): not retrieved.
- Full texts of the GaN amplifier papers [21]–[24] (`iris.polito.it`, `zenodo.org`, `ieeexplore.ieee.org`): not
  reachable; abstracts only. No S-band space SSPA efficiency-against-back-off curve was found.
- Element counts, element spacing and per-element amplifier ratings of operational LEO direct-radiating-array
  payloads: not found in any reachable open document.
- TR 38.803 memory-polynomial coefficient tables and R4-165901: opened, not transcribed (outside the memoryless
  model of the thesis).

---

## 10. Verification

Adversarial check of this note and of `L5.bib`, done on 2026-12-22 by a second agent against the files under
`/tmp/claude-0/s/956804330469/scratchpad/c3lit/L5/` (API answers in `verify/`, scripts in
`.../c3lit/L5_scripts/vquotes.py`, `vrapp.py`, `vfix.py`).

### 10.1 What was checked

- **Bibliography, all 24 entries.** Ten DOIs against `api.crossref.org/works/<doi>` (title, authors, journal or
  proceedings, volume, issue, pages, date): all fields of the .bib agree. Seven arXiv entries against the
  `export.arxiv.org` API (`id_list`): titles, author lists, versions, primary classes and, where present,
  journal references agree. Rapp (1991) and Giofrè et al. (2023) against OpenAlex records W1659484121 and
  W4367061531: agree (Crossref has no record for the Zenodo DOI, as the .bib says; the venue string of the Rapp
  entry comes from reference [2] of R4-164168, as the .bib says). Honkanen and Häggman: Crossref has no date;
  the year 1997 is confirmed by reference [9] of R4-163314 ("Helsinki, Finland, Sep.1-4, 1997"). Five 3GPP
  reports and three TDocs against the cover page or header of the downloaded file: number, version, date,
  title, source company and meeting agree; the TR 38.803 V14.5.0 cover does carry the date 2026-09, and the
  TR 38.811 cover is lost in the text conversion, so its date rests on the 3GPP directory listing. No entry had
  to be removed. One entry was added (work 25).
- **Read level A, all 15 works.** The full text of each is on disk (3GPP: `txt/*.txt`, `dl_r4/*/*.txt`; arXiv:
  `pdf/<id>.pdf` and `.txt`). No downgrade was needed. Level A means the stated clauses or sections, as the
  table says; the verification found two places where a clause outside the stated ones changes a statement of
  the note (10.2, items 1 and 2).
- **Verbatim quotations.** All quoted strings of the note (183 before the edits) were searched in the
  extracted texts after removing whitespace, markup and dash variants: 147 were found as written. The other 36
  were checked by hand: 19 are search strings, titles or fragments of the note's own prose; 7 are abstract
  quotations and match the OpenAlex abstracts of the four amplifier papers; 10 are source text that the script
  cannot match because of ligatures, hyphenation, TeX or table layout, and each was found in the source
  (TR 38.863 transmit-power equation; TR 38.821 "12 m | 1 m | 1 m" and "RX: G/T [dB/T]"; R1-167297 "Smoothness
  factor p | 3" and "ACLR for BS => 45 dB"; arXiv:1305.3959 "The Doherty PA includes ..."; arXiv:2610.14336
  aggregate-limit sentence; arXiv:2002.08148 "Mx = My = 16 ..."; arXiv:2206.04250 "equipped with ... 12
  antennas ..." and the β1, β3 sentence). The β3 quotation contains the editorial mark "[glyph]"; the text
  layer has a private-use character (U+F6BE) at that place, so the reading "j" remains an assumption.
- **Equations read from images.** TR 38.821 (6.1.3.1-2), (6.1.3.1-3) and (6.1.3.1-6), and the two R4-163314
  model equations were viewed again; they are as transcribed. TR 38.803 Annex A equations are TeX in the
  source and match (E4). The TR 38.811 equations (pattern, (6.6-2), (6.6-3)) were not viewed again; they are
  confirmed only through the numbers they reproduce (159.10 dB, 179.10 dB, 1075.1 km, beamwidths within 0.2 %).
- **Specific claims checked against the text (all confirmed unless listed in 10.2).**
  1. NOTE 5 with the bracketed 5 dB back-off is in Table 6.1.1.1-1 only; the note row of Table 6.1.1.1-2 ends
     at NOTE 4.
  2. "HPA non-linearity modelling is not considered ..." closes clause 6.1.2 of TR 38.821.
  3. TR 38.821 contains no numeric PFD or EPFD limit ("flux", "EPFD", "Article 21", "Article 22" searched);
     the same for TR 38.811 and TS 38.108; TR 38.863 has "flux" only in the L-band footnotes 5.348A and 5.379C.
  4. Link budget rows SC6, SC7, SC8, SC9, SC10, SC21, SC24, SC25 and the SC9 uplink row of Table 6.1.3.3-1.
  5. TR 38.863 Table 6.2.2.1-2 powers (40.53 / 43.71 / 45.53 / 46.81 dBm), Table 6a.2.2.1-2 and
     Table 6c.2.2.1-2 values.
  6. TR 38.803 has no numeric Rapp parameter ("Rapp" occurs only in Annex A, forms only).
  7. R4-163314 values (G = 16, V_SAT = 1.9 V, p = 1.1, A = −345, B = 0.17, q = 4), given twice (clause 2.3.1
     and Proposal 1); neither R4-163314 nor TR 38.803 states a unit for the AM/PM output.
  8. R1-167297 Proposal 2 values (46 dBm, 57.6 dBm, p = 3, q = 5, A = −0.14, B = 1.2).
  9. TS 38.108 ACLR values and table numbers (6.6.3.2-1/-2, 9.7.3.2a-2, 9.7.3.3-2), EVM tables, OOBE mask,
     bands n256 and n512, SAN type definitions. TS 38.108 contains no amplifier or back-off
     requirement ("amplifier" and "back-off" searched: no hit; "non-linearity" occurs only in the definition
     of out-of-band emissions).
  10. arXiv:1305.3959: Rapp definition, equation (18), IBO = 10 log10(1/ξ) with ξ the input power loading factor.
  11. arXiv:2206.04250: equations (6) and (12), references [42] and [49], Ku band 11.45 GHz, 12 × 12, K = 9,
      300 K, 6 dBm, 0.3.
  12. arXiv:2002.08148 has no amplifier model and no link budget ("ampli", "nonlinear", "back-off", "link
      budget", "path loss", "dBm", "dBW" searched in the whole text: no relevant hit).
  13. arXiv:2610.14336: section numbers of the quoted sentences (4.3, 5, 5.1), P = 20 dBW per beam, no emission
      next to the carriers down to 33 dB.
  14. arXiv:2511.18455 Figure 2 values; arXiv:2205.10721 section II-B; arXiv:2502.16592 section IV parameters.
  15. TR 38.811 contains no amplifier model ("AM/AM", "Saleh", "Rapp", "TWTA", "IBO" searched: no hit); the
      array pattern in clause 6.4.1 is for HAPS only.
  16. Arithmetic of 3.8, 3.9, 4.1 and 4.2 recomputed by hand or with a short script: aperture efficiencies,
      ideal array gains and matching sizes, beamwidths, per-beam and per-element powers, P_sat proposals, PFD,
      nadir SNR, G/T, T_sys (242.3 K and 1453.4 K), CNR of four cases, Rapp compression, class-B efficiencies,
      the AM/PM limit A·B^q = −0.288, the rescaling rule of (E4), the 33.2 dBi of [14], echo C/N0 (27.9 dBHz).
      The Rapp back-off and SDR table was reproduced entry by entry.

### 10.2 What was wrong and was changed

1. **Section 3.3 and implication 3: interference in the 3GPP report.** The note said the report gives CNR only
   and called the 3GPP regime noise-limited. TR 38.821 clause 6.1.1.2 (not among the clauses first read)
   reports downlink geometry SIR and SINR for the same study cases; with full re-use the median SIR is about
   −1 dB. The table was added to 3.3 and implication 3 was qualified.
2. **"3GPP defines no satellite array".** Too strong as worded. TS 38.108 clause 4.3.1 describes the payload
   as a transceiver unit array plus a composite antenna array with implementation-specific numbers, and defines
   a declared rated power per TAB connector; TR 38.821 equation (6.1.3.1-6) has a generic array gain rule.
   What is absent is any geometry, element count, element pattern or power value. Per-work notes [1] and [4],
   the RQ1 paragraph and (E3) were changed accordingly. The sentence "Use of phased array antenna model needs
   further discussion" is in clause 6a.2.3.1 (17/27 GHz study), now stated.
3. **R4-163314 "adopted as RAN1 starting point".** Not supported: R1-167297 Proposal 3 only asks for "a
   suitable Rapp model parametrization" above 6 GHz. The confidence cell was corrected.
4. **Implication 2.** "15 dB is at or beyond the single-user limit of every set" contradicted the 17 dB nadir
   value two sentences earlier; reworded.
5. **RQ3 "nothing addresses constant envelope".** arXiv:2403.07435, opened and discarded by the first pass,
   treats constant-modulus weights for a LEO array to keep amplifiers efficient. It was added as work 25
   (level B) with the limits of that statement, and the RQ3 paragraph was changed.
6. **Rapp table.** Soft limiter at 3 dB input back-off: 17.5 dB, not 17.4 dB (17.46). The confidence of the
   row was raised after an independent reproduction.
7. **Smaller wording changes.** arXiv:2205.10721: that the gain is "taken from 3GPP" is an inference, now
   labelled. "ACLR 24 dB for LEO in FR1-NTN" now reads "below 10 GHz" (bands n248 and n247 are also FR1-NTN
   and have 16 dB). Row 3.9 on element patterns names what TR 38.863 actually contains.

### 10.3 Not verified

- The hit counts of the search log (1.2, 1.3) were not re-run.
- Content statements about the five papers opened and discarded in 1.2 were checked only by keyword search.
- Level B and C works: only titles, metadata and abstracts were compared; nothing about their bodies is known.
- The identity "R4-164168 became Annex A of TR 38.803" rests on one identical sentence and on the TR listing
  R4-164168 as reference [23]; the two texts were not compared in full.
- Rows of the 3.1 to 3.4 tables were verified by string search of the whole quoted row; column alignment
  (which value belongs to LEO-600) was inspected for the EIRP, gain, aperture and G/T rows only.
- The unit of the modified-Rapp AM/PM function, and the letter hidden by the unmapped glyph in the β3 value of
  arXiv:2206.04250, remain open.
