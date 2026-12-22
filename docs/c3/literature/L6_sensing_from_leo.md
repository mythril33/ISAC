# L6 — Sensing from a LEO communications payload: what it can mean, and the estimation theory

Cluster id: L6 (sensing_from_leo). Written 2026-12-22 against `docs/c3/FORMULATION.md` v0.1.
Companion file: `docs/c3/literature/L6.bib` (40 entries, one per row of the table in section 2).

Read levels used throughout: **A** = full text read (version and sections stated; "A-part" = only the named
sections were read), **B** = abstract only, **C** = title and metadata only. Nothing is said about a work beyond its
read level. Text marked *own derivation* or *own arithmetic* is mine, not taken from a source.

---

## 0. Answer in brief

1. **Section 3.4 is defensible if S1 is the primary sensing metric and S2 is demoted to a relative, secondary
   metric.** S1 (power radiated towards the sensing direction) is the one quantity on which every sensing
   configuration depends linearly: monostatic echo SNR, bistatic echo SNR, and the power flux density on the
   ground. It needs no assumption about where the receiver is.
2. **S2 as written (monostatic, receive array = transmit array) is a model, not a system that the literature shows
   to be feasible from LEO with communications-class EIRP.** With the 3GPP TR 38.821 Set-1 LEO-600 parameters the
   echo of a 100 m² target is 57 dB (S-band) to 95 dB (Ka-band) below thermal noise per sample (section 5). The
   satellite ISAC papers that report angle CRBs set the "radar SNR" as a free parameter (28 dB, 40 dB) or do not
   state the reflection coefficient; in the sections read, none derives it from a link budget for a monostatic LEO
   geometry. The papers that do work a link budget move the receiver (Park et al.) or the transmitter (Geng et al.)
   to the ground.
3. **For one sensing direction, S2 carries almost no information beyond S1.** For any rank-one transmit covariance
   the angle CRB is exactly proportional to 1/S1 (Liu et al. 2022, eq. (23); re-derived for the planar array in
   section 4). Under a total-power constraint the conventional beam minimises the CRB of both direction cosines,
   and that beam already has equal element powers and constant modulus (own derivation, numerically checked). So a
   per-element or constant-envelope constraint costs nothing for single-direction sensing alone; every loss the
   thesis will measure comes from serving users at the same time.
4. **3GPP gives no non-terrestrial sensing use case to lean on.** TR 22.837 (Rel-19) has 32 use cases, all
   terrestrial; TS 22.137 has no mention of satellite or NTN; the sensing chapter of TR 22.870 (6G, V20.0.0) uses
   land base stations even for ship detection; the TR 38.901 sensing channel model defines no NTN scenario.
5. **None of the 17 full texts read in this cluster models amplifier non-linearity, and none uses a
   constant-envelope design.** A per-feed power constraint with a CRB objective already exists for a satellite
   (Yin and Clerckx 2022), so RQ1 cannot be claimed as "first per-element constraint"; its contribution has to be
   the quantified loss.

---

## 1. Scope and search log

Scope: (i) monostatic MIMO radar model and the Cramér–Rao bound for target direction with a general transmit
covariance; (ii) radar link budget from 600 km with communications-class EIRP; (iii) how satellite ISAC papers
justify and model their sensing task, including bistatic and passive variants; (iv) 3GPP use cases involving
non-terrestrial networks.

All searches were run on 2026-12-22. Reachable hosts: api.openalex.org, api.crossref.org, export.arxiv.org,
arxiv.org, www.3gpp.org. Raw responses, PDFs and extracted text are in the session scratchpad under
`c3lit/L6/` (not in the repository).

OpenAlex `works?search=` queries (25 results each; the number is the total hit count returned):

| Tag | Query | Hits |
|---|---|---|
| q01 | Target detection and localization using MIMO radars and sonars | 3140 |
| q02 | Range compression and waveform optimization for MIMO radar: a Cramér-Rao bound based study | 593 |
| q03 | On parameter identifiability of MIMO radar | 1832 |
| q04 | Cramér-Rao bound optimization for joint radar-communication beamforming | 2970 |
| q05 | On probing signal design for MIMO radar | 5964 |
| q10 | integrated sensing and communication LEO satellite (from 2021) | 10235 |
| q11 | integrated sensing and communication LEO satellite synthetic aperture radar (from 2022) | 747 |
| q12 | Beam squint-aware integrated sensing and communications for hybrid massive MIMO LEO satellite systems | 166 |
| q20 | passive radar Starlink OneWeb illuminator of opportunity | 54 |
| q21 | Air target detection via bistatic radar based on LEOS communication signals | 332 |
| q22 | passive bistatic radar LEO communication satellite signals maritime ship detection link budget (from 2015) | 32 |
| q30 | Experimental study of the radar cross-section of maritime targets | 10081 |
| q31 | A tutorial on synthetic aperture radar Moreira | 1767 |
| q32 | GMES Sentinel-1 mission | 9200 |
| q33 | Scattering of GPS signals from the ocean with wind remote sensing application | 7586 |
| q34 | Max-min fair energy-efficient beam design for quantized ISAC LEO satellite systems: a rate-splitting approach | 87 |
| q35 | Rate-splitting multiple access for dual-functional radar-communication satellite systems | 1682 |
| q36 | ISAC-empowered LEO constellation networked sensing: challenges and opportunities | 218 |
| q37 | LEO satellite-enabled ISAC: bistatic framework and beamforming design | 131 |
| q38 | Design and validation of a passive radar concept for ship detection using communication satellite signals | 2540 |

arXiv API queries: `all:bistatic AND all:"LEO" AND (all:"integrated sensing and communication" OR all:ISAC)`
(4 results, 3 used); `all:"passive radar" AND all:Starlink`, `all:"passive" AND all:radar AND all:"LEO" AND
all:illuminator`, `all:Starlink AND all:radar`, `abs:"LEO" AND abs:ISAC AND abs:"link budget"`,
`all:"LEO" AND all:ISAC AND all:"radar cross section"`, `ti:satellite AND ti:"integrated sensing and communication"
AND abs:radar` (0 to 3 results each, none used). Two `id_list` calls returned version, DOI and journal reference
for the 17 arXiv items downloaded.

Crossref: one `works/{doi}` call for each of the 32 DOIs in the table; one bibliographic query for the ship
radar-cross-section reference cited by TR 22.870.

3GPP (www.3gpp.org/ftp): directory listings of `Specs/archive/38_series/38.821`, `38_series/38.901`, `22_series/22.870`; downloaded
`38821-g20.zip`, `38901-j60.zip`, `22870-k00.zip`. TR 22.837 V19.4.0, TS 22.137 V21.0.0 and TS 38.101-5 V19.6.0 were
read from copies already in the scratchpad (downloaded from the same archive on 2026-12-09).

Known weakness of the search: the arXiv full-text search returned very little for passive-radar queries, so the
passive and bistatic radar lineage rests on OpenAlex abstracts (read level B). Radar textbooks and ITU-R
recommendations are not reachable (section 9).

---

## 2. Table of works

Counts: 40 works; 19 with full text in hand and read at level A or A-part (14 papers, of which 3 end to end, [10],
[11], [19], and the others in the sections named in the table; and 5 3GPP documents, read in the named clauses); 19 at
level B; 2 at level C ([34], [37]). "Verified by" names the API or file that proves the work exists. CR = Crossref record of the DOI, OA = OpenAlex
record, AX = arXiv API record, PDF = arXiv PDF downloaded and text extracted, 3GPP = file downloaded from the 3GPP
archive.

### 2.1 Estimation theory

| # | Work (BibTeX key) | Identifier | Read | Verified by |
|---|---|---|---|---|
| 1 | Bekkerman, Tabrikian, "Target detection and localization using MIMO radars and sonars", IEEE TSP 54(10), 2006 (`bekkerman2006target`) | 10.1109/TSP.2006.879267 | B | CR, OA |
| 2 | Li, Xu, Stoica, Forsythe, Bliss, "Range compression and waveform optimization for MIMO radar: a Cramér–Rao bound based study", IEEE TSP 56(1), 2008 (`li2008range`) | 10.1109/TSP.2007.901653 | B | CR, OA |
| 3 | Li, Stoica, Xu, Roberts, "On parameter identifiability of MIMO radar", IEEE **Signal Processing Letters** 14(12), 2007 (`li2007parameter`) | 10.1109/LSP.2007.905051 | B | CR, OA |
| 4 | Stoica, Li, Xie, "On probing signal design for MIMO radar", IEEE TSP 55(8), 2007 (`stoica2007probing`) | 10.1109/TSP.2007.894398 | B | CR, OA |
| 5 | F. Liu, Y.-F. Liu, Li, Masouros, Eldar, "Cramér-Rao bound optimization for joint radar-communication beamforming", IEEE TSP 70, 2022 (`liu2022cramer`) | 10.1109/TSP.2021.3135692; arXiv:2101.12530 | A (arXiv v1, 13 pp., Sections I–III and V; v1 title ends "…Design") | CR, AX, PDF |
| 6 | X. Liu, Huang, Shlezinger, Y. Liu, Zhou, Eldar, "Joint transmit beamforming for multiuser MIMO communications and MIMO radar", IEEE TSP 68, 2020 (`liu2020joint`) | 10.1109/TSP.2020.3004739; arXiv:1912.03420 | A-part (arXiv v2, Sections II and III-A) | CR, AX, PDF |

Note on row 3: the task brief places this paper in IEEE TSP; the Crossref record says IEEE Signal Processing Letters.

### 2.2 Satellite ISAC

| # | Work (BibTeX key) | Identifier | Read | Verified by |
|---|---|---|---|---|
| 7 | You, Qiang, Tsinos, F. Liu, Wang, Gao, Ottersten, "Beam squint-aware ISAC for hybrid massive MIMO LEO satellite systems", IEEE JSAC 40(10), 2022 (`you2022beam`) | 10.1109/JSAC.2022.3196114; arXiv:2203.00235 | A (arXiv v1, 15 pp.; Sections I, II, VI in full, III–V skimmed) | CR, AX, PDF |
| 8 | You, Zhu, Qiang, Tsinos, Wang, Gao, Ottersten, "Ubiquitous ISAC for massive MIMO LEO satellite systems", IEEE IoT Magazine 7(4), 2024 (`you2024ubiquitous`) | 10.1109/IOTM.001.2300201; arXiv:2407.05029 | A-part (arXiv v1, pp. 1–3) | CR, AX, PDF |
| 9 | You, Qiang, Zhu, Jiang, Tsinos, Wang, Wymeersch, Gao, Ottersten, "Integrated communications and localization for massive MIMO LEO satellite systems", IEEE TWC 23(9), 2024 (`you2024integrated`) | 10.1109/TWC.2024.3378305; arXiv:2403.07305 | B (abstract, from the arXiv v1 PDF) | CR, AX, PDF |
| 10 | Yin, Clerckx, "Rate-splitting multiple access for dual-functional radar-communication satellite systems", IEEE WCNC 2022 (`yin2022rate`) | 10.1109/WCNC51071.2022.9771644; arXiv:2203.14067 | A (arXiv v1, 6 pp.) | CR, AX, PDF |
| 11 | Yin, Z. Liu, Shankar, Alaee-Kerahroodi, Clerckx, "ISAC enabled low Earth orbit satellite systems", IEEE Network 38(6), 2024 (`yin2024integrated`) | 10.1109/MNET.2024.3371172; arXiv:2304.00941 | A (arXiv v2, 7 pp.) | CR, AX, PDF |
| 12 | Z. Liu, Yin, Shin, Clerckx, "Rate-splitting multiple access for quantized ISAC LEO satellite systems: a max-min fair energy-efficient beam design", IEEE TWC 23(10), 2024 (`liu2024rate`) | 10.1109/TWC.2024.3429229; arXiv:2402.09253 | A-part (arXiv v2; Sections I, II, III-B, VI setup) | CR, AX, PDF |
| 13 | Park, Seong, Mao, Shin, Ottersten, "A bistatic ISAC framework for LEO satellite systems: a rate-splitting approach", IEEE TAES 61(6), 2025 (`park2025bistatic`) | 10.1109/TAES.2025.3603500; arXiv:2407.08923 | A-part (arXiv v1, 33 pp.; Sections I, II, V setup and V-A). The arXiv v1 author list is Park, Seong, Ryu, Mao, Shin | CR, AX, PDF |
| 14 | Xu, Chen, Ying, Zhang, "Integrated communication and remote sensing in LEO satellite systems: protocol, architecture, and prototype", IEEE TWC 25, 2026 (early access 2025; the "Xu and Chen 2025" of the task brief) (`xu2026integrated`) | 10.1109/TWC.2025.3591886; arXiv:2508.10317 | A-part (arXiv v1, 15 pp.; Sections I, II, V; III–IV skimmed) | CR, AX, PDF |
| 15 | Wang, Chen, Qi, Li, Gerstacker, "Multiple-satellite cooperative information communication and location sensing in LEO satellite constellations", IEEE TWC 24(4), 2025 (`wang2025multiple`) | 10.1109/TWC.2025.3530083; arXiv:2501.07220 | A-part (arXiv v1; Sections I, II, simulation tables) | CR, AX, PDF |
| 16 | Yang, Chen, Wang, "Robust design of ISAC in LEO satellite systems", IEEE IoT Journal 13(13), 2026 (`yang2026robust`) | 10.1109/JIOT.2026.3687912; arXiv:2607.12337 | A-part (arXiv v1; abstract, Section II-B, parameter table) | CR, AX, PDF |
| 17 | Zhang, Soualle, Keskin, Liu, Wu, del Peral-Rosado, Shankar, Seco-Granados, Wymeersch, Al-Naffouri, "Distributed integrated sensing, localization, and communications over LEO satellite constellations", IEEE Wireless Communications 33(3), 2026 (`zhang2026distributed`) | 10.1109/MWC.2026.3653839; arXiv:2508.11029 | A-part (arXiv v2, 9 pp.; sensing section and Table) | CR, AX, PDF |
| 18 | Sheng, Guo, Huang, "Integrated communication, navigation, and remote sensing in LEO networks with vehicular applications", IEEE Wireless Communications 32(3), 2025 (`sheng2025integrated`) | 10.1109/MWC.007.2400140; arXiv:2404.10969 | B (abstract and one paragraph on remote sensing, from the arXiv PDF) | CR, PDF |
| 19 | Geng, Fan, Xu, Zhao, "3GPP-compatible long-range sensing for LEO-ISAC: a window-grid processing framework", arXiv preprint, 2026 (`geng2026window`) | arXiv:2609.30653 | A (v5, 6 pp.) | AX, OA, PDF |
| 20 | Li, Meng, Alsusa, You, "Cooperative LEO-terrestrial multistatic ISAC: CRLB analysis, scaling laws, and satellite selection", arXiv preprint, 2026 (`li2026cooperative`) | arXiv:2609.09784 | B (abstract; Section II skimmed only for who transmits and who receives) | AX, PDF |
| 21 | Zhang, Gang, Mao, Liu, Hua, Wu, "LEO satellite-enabled ISAC: bistatic framework and beamforming design", IEEE TVT 75(9), 2026 (`zhang2026leo`) | 10.1109/TVT.2026.3686270 | B | CR, OA |
| 22 | Wei, Liu, Geng, Feng, Gui, Zheng, "ISAC-empowered LEO constellation networked sensing: challenges and opportunities", IEEE Wireless Communications 33(3), 2026 (`wei2026isac`) | 10.1109/MWC.2026.3654488 | B | CR, OA |
| 23 | Hui, Zhai, Wang, Hui, Wang, Du, Gong, "A review of LEO-satellite communication payloads for integrated communication, navigation, and remote sensing", IEEE IoT Journal 12(12), 2025 (`hui2025review`) | 10.1109/JIOT.2025.3553942 | B | CR, OA |
| 24 | Kurnia, Al-Hourani, "Integrated spaceborne sensing and communication for synthetic aperture radar", IGARSS 2025 (`kurnia2025integrated`) | 10.1109/IGARSS55030.2025.11244027 | B | CR, OA |

### 2.3 Passive and bistatic radar with satellite illuminators; spaceborne surveillance

| # | Work (BibTeX key) | Identifier | Read | Verified by |
|---|---|---|---|---|
| 25 | Cherniakov, Nezlin, Kubik, "Air target detection via bistatic radar based on LEOS communication signals", IEE Proc. Radar Sonar Navig. 149(1), 2002 (`cherniakov2002air`) | 10.1049/ip-rsn:20020129 | B | CR, OA |
| 26 | Sayin, Cherniakov, Antoniou, "Passive radar using Starlink transmissions: a theoretical study", IRS 2019 (`sayin2019passive`) | 10.23919/IRS.2019.8768105 | B | CR, OA |
| 27 | Blázquez-García, Cristallini, Ummenhofer, Seidel, Heckenbach, O'Hagan, "Capabilities and challenges of passive radar systems based on broadband LEO communication satellites", IET RSN 18(1), 2023/2024 (`blazquez2023capabilities`) | 10.1049/rsn2.12446 | B | CR, OA |
| 28 | Gomez-del-Hoyo, Samczynski, "Starlink-based passive radar for Earth's surface imaging: first experimental results", IEEE JSTARS 17, 2024 (`gomez2024starlink`) | 10.1109/JSTARS.2024.3437179 | B | CR, OA |
| 29 | Stove, Gashinova, Hristov, Cherniakov, "Passive maritime surveillance using satellite communication signals", IEEE TAES 53(6), 2017 (`stove2017passive`) | 10.1109/TAES.2017.2722598 | B | CR, OA |
| 30 | Daniel, Hristov, Lyu, Stove, Cherniakov, Gashinova, "Design and validation of a passive radar concept for ship detection using communication satellite signals", IEEE TAES 53(6), 2017 (`daniel2017design`) | 10.1109/TAES.2017.2728978 | B | CR, OA |
| 31 | Soldi et al. (14 authors), "Space-based global maritime surveillance. Part I: satellite technologies", IEEE AES Magazine 36(9), 2021 (`soldi2021space`) | 10.1109/MAES.2021.3070862; arXiv:2011.11304 | A-part (arXiv v1, 26 pp.; Sections IV and VII) | CR, AX, PDF |
| 32 | Zavorotny, Voronovich, "Scattering of GPS signals from the ocean with wind remote sensing application", IEEE TGRS 38(2), 2000 (`zavorotny2000scattering`) | 10.1109/36.841977 | B | CR, OA |
| 33 | Williams, Cramp, Curtis, "Experimental study of the radar cross-section of maritime targets", IEE J. Electronic Circuits and Systems 2(4), 1978 (`williams1978experimental`) | 10.1049/ij-ecs.1978.0026 | B | CR, OA; cited as [191] by TR 22.870 |
| 34 | Moreira, Prats-Iraola, Younis, Krieger, Hajnsek, Papathanassiou, "A tutorial on synthetic aperture radar", IEEE GRS Magazine 1(1), 2013 (`moreira2013tutorial`) | 10.1109/MGRS.2013.2248301 | C | CR |

### 2.4 3GPP documents

| # | Document (BibTeX key) | Identifier | Read | Verified by |
|---|---|---|---|---|
| 35 | TR 22.837, "Feasibility study on integrated sensing and communication" (`3gpp2024tr22837`) | V19.4.0 (2024-06), Release 19 | A-part (scope, clause 3.1 definitions, list of use cases 5.1–5.32, use case 5.3; whole text keyword-searched) | 3GPP (scratchpad copy) |
| 36 | TR 22.870, "Study on 6G use cases and service requirements; Stage 1" (`3gpp2026tr22870`) | V20.0.0 (2026-03), Release 20 | A-part (clauses 7.1, 7.9, 8.15, Table 7.9.6-1; chapters 7 and 8 keyword-searched) | 3GPP |
| 37 | TS 22.137, "Service requirements for integrated sensing and communication; Stage 1" (`3gpp2026ts22137`) | V21.0.0 (2026-09), Release 21 | C plus keyword search of the whole text | 3GPP (scratchpad copy) |
| 38 | TR 38.821, "Solutions for NR to support non-terrestrial networks (NTN)" (`3gpp2023tr38821`) | V16.2.0 (2023-03), Release 16 | A-part (Tables 6.1.1.1-1, -2, -3, -5, read from a raw string dump of the .doc; some table cells did not extract, see section 9) | 3GPP |
| 39 | TR 38.901, "Study on channel model for frequencies from 0.5 to 100 GHz" (`3gpp2026tr38901`) | V19.6.0 (2026-12), Release 19 | A-part (clauses 7.9.1 and 7.9.2.1) | 3GPP |
| 40 | TS 38.101-5, "NR; UE radio transmission and reception; Part 5: Satellite access RF and performance requirements" (`3gpp2026ts381015`) | V19.6.0 (2026-09), Release 19 | A-part (Table 5.2.2-1 only) | 3GPP (scratchpad copy) |

---

## 3. Per-work notes

Page numbers are those of the PDF version named in the table.

### 3.1 Estimation theory

**[1] Bekkerman and Tabrikian 2006 (B).** Abstract: space-time coded (MIMO) transmission for co-located radar/sonar
arrays; "The generalized likelihood ratio test for target detection and the maximum likelihood and Cramer-Rao bound
for target direction estimation are derived for an arbitrary signal coherence matrix. It is shown that the optimal
performance is achieved for orthogonal transmitted signals." This is the origin of the CRB with a general transmit
covariance that Liu et al. 2022 use (their reference [33]). The abstract does not say under which prior knowledge of
the target direction "optimal" holds; I could not read the body. Section 4 shows (own derivation) that for a
*known* direction the conventional beam, not orthogonal signals, minimises the bound, and that orthogonal signals
are a factor N/2 worse in Fisher information at that direction while being uniform over all directions.

**[2] Li, Xu, Stoica, Forsythe, Bliss 2008 (B).** Abstract: CRB-based waveform (covariance) optimisation for "the
general case of multiple targets in the presence of spatially colored interference and noise", with criteria
"minimizing the trace, determinant, and the largest eigenvalue of the CRB matrix", and "minimizing the CRB of one
of the target angles only or one of the target amplitudes only". Not read beyond the abstract; the formulas in
section 4 are derived here and checked against Liu et al. 2022, not against this paper.

**[3] Li, Stoica, Xu, Roberts 2007 (B).** Abstract: with linearly independent probing signals "the maximum number
of targets that can be uniquely identified by the MIMO radar is up to M_t times that of its phased-array
counterpart". Relevance: a rank-one transmit covariance (single beam) is the phased-array case; identifiability of
several targets needs rank(R) > 1. For the thesis this matters only if T > 1 targets are to be *resolved* rather
than illuminated.

**[4] Stoica, Li, Xie 2007 (B).** Abstract: design "the covariance matrix of the probing signal vector" to
"maximize the power around the locations of the targets of interest, or more generally to approximate a given
transmit beampattern". This is the lineage of metric S1 (a^H R a as the transmit beampattern).

**[5] F. Liu et al. 2022 (A, arXiv v1).**
- Model (Sec. II-A, p. 3): echo `Y_R = G X + Z_R`, point target `G = α b(θ) a^H(θ)`, where α "contains both the
  round-trip path-loss and the radar cross-section (RCS) of the target"; uniform linear arrays, N_t transmit and
  N_r receive antennas, L snapshots, sample covariance `R_X = (1/L) X X^H`.
- CRB (eq. (4), p. 3), with `A = b a^H`, `Ȧ = ∂A/∂θ`:

      CRB(θ) = σ_R² tr(A^H A R_X) / ( 2|α|² L [ tr(Ȧ^H Ȧ R_X) tr(A^H A R_X) − |tr(Ȧ^H A R_X)|² ] )

  attributed to Kay's textbook and to Bekkerman and Tabrikian ("the CRBs for θ and α were derived in [28], [33]").
- Design: minimise CRB(θ) subject to per-user SINR and a **total** power constraint `‖W_D‖_F² ≤ P_T` (eq. (18)).
  "we assume α is known, and incorporate it into the radar receive SNR" (p. 4).
- Single user: with the array centre as phase reference, `a^H ȧ = 0, b^H ḃ = 0` (eq. (21)) and
  `CRB(θ) = σ_R² / ( 2|α|² L ‖ḃ‖² |a^H w_1|² )` (eq. (23), p. 5). Verbatim: "Note that in the single-user case, the
  CRB minimization problem reduces to maximizing the radiation power at angle θ." (p. 5). Optimal `w_1 ∈ span{a, h_1}`
  (Lemma 1).
- Multi-user: CRB minimisation is an SDP in R_X (Proposition 1, eq. (29)); semidefinite relaxation is shown tight.
- Numbers (Sec. V, p. 7): N_t = 16, N_r = 20, "The power budget is P_T = 30 dBm, the noise variances are set as
  σ_C² = σ_R² = 0 dBm", L = 30. With α absorbed into the SNR this is a per-sample echo SNR of the order of +30 dB.
  The LEO link budget in section 5 gives −57 dB or less: a gap of roughly 90 dB between the operating point of the
  terrestrial CRB literature and a LEO monostatic geometry.
- Not in the paper: per-antenna power, amplifier non-linearity, planar arrays, constant envelope.

**[6] X. Liu et al. 2020 (A-part, arXiv v2, Sec. II and III-A).**
- Sensing metric is the transmit beampattern (S1 lineage), with a **per-antenna equality** power constraint:
  `[R]_{m,m} = P_t / M` (eq. (7), p. 4). Verbatim (p. 4): "The per-antenna power constraint settles with the common
  practice that radar waveforms should be transmitted with their maximal available power".
- On power levels (p. 3): "to achieve radar detection, the transmit power of the dual function platform is usually
  much higher than that of a typical communication transmitter, because the echos reflected from the targets are
  attenuated with a two-way propagation loss."
- Communication symbols are used for sensing because "the radar receiver has complete knowledge of the transmitted
  communication waveform" (p. 4). This is the assumption behind counting all radiated power in S1.

### 3.2 Satellite ISAC: how the sensing task is justified and modelled

**[7] You et al. 2022 (A, arXiv v1).**
- Justification (p. 1): spectrum reuse; "we propose to operate the ISAC in the LEO satellite systems, which has
  great potential in providing wide coverage for wireless communications and sensing". No sensing application or
  target class is named in the sections read.
- Model: UPA at the satellite, hybrid precoding, statistical CSI. Sensing metric = transmit beampattern
  `Q_m(ϑ) = v_m^H(ϑ) X[m] v_m(ϑ)` (eq. (18), p. 5) matched to a reference sensing precoder. Echo model
  `y_r[m] = Σ_p β_p v_m(ϑ_p) v_m^T(ϑ_p) x_r[m] + z[m]` (eq. (21), p. 5): monostatic, same array for transmit and
  receive, "β_p denotes the reflection coefficient of the pth target". Detection probability from a non-central
  chi-squared law (eq. (23)–(24)).
- Parameters (Table I, p. 11): altitude 1000 km, 20 GHz, up to 800 MHz, N_t = 400 to 2304, antenna gains 3 dB,
  noise temperature 300 K, 4 targets. Fig. 9 (p. 13–14) plots detection probability against a power budget axis
  from −18 to −6 dBW at P_FA = 10⁻⁷.
- Gap: I found no numerical value for β_p and no radar cross-section anywhere in the arXiv v1 text; the only path
  gain defined is the one-way downlink channel power, eq. (64). The detection curve therefore cannot be traced to
  a two-way link budget from the stated numbers.
- Power model: a constant amplifier efficiency ("Efficiency of power amplifier 1/ξ = 0.5", Table I) and a total
  power budget. No amplifier non-linearity, no per-element limit.

**[8] You et al. 2024, magazine (A-part).** Overview. States the role of sensing as "detecting targets or
estimating quantities associated with targets in the sensing area of interest, e.g., angle-of-departure, velocity"
(p. 2) and points to spaceborne SAR as the existing LEO sensing practice: "LEO satellite synthetic aperture radar
has found extensive applications for earth remote sensing for more than 30 years" (p. 1). Gives a round-trip
delay figure: "When the LEO satellite is at an altitude of 1000 km, and with UT's elevation angle set at 45°, the
round-trip propagation delay can reach the value of 17.7 ms" (p. 2).

**[9] You et al. 2024, TWC (B).** Downlink communication plus *localisation of user terminals* with a "squared
position error bound". This is device-based positioning over a one-way link, not radar. It is one credible meaning
of "sensing from LEO" that avoids the two-way loss, but it is not what section 3.4 of the formulation models.

**[10] Yin and Clerckx 2022 (A).** The closest prior work to RQ1 found in this cluster.
- Multibeam satellite, N_t = 9 feeds (single feed per beam), rate-splitting. Objective: "The beamforming is
  optimized to minimize the CRB subject to quality of service (QoS) constraints of SUs and a per-feed transmit power
  budget." (abstract).
- Per-feed power as an **equality** on the diagonal of the covariance, eq. (5) (p. 2), justified by "the lack of
  flexibility in sharing energy resources amongst satellite feeds".
- Sensing geometry: "detecting ground/sea objects in a bistatic mode" (abstract); "we assume the receiver is mounted
  on a buoy or a balloon locating exactly below the satellite" (p. 2).
- Echo strength: "The radar receive SNR is defined as SNR_radar = |α|² P_t / σ_m²" (p. 5) and set to 28 dB in the
  figures. It is a free parameter, not derived from range and radar cross-section. Table I (p. 4): 1000 km, 20 GHz;
  satellite antenna gain 17 dBi, system noise temperature 517 K; "total transmit power budget is P_t = 30 dBm" (p. 4).
- Not done: comparison of per-feed against total power; any amplifier model.

**[11] Yin et al. 2024, IEEE Network (A).** Overview. Application list (p. 6): maritime surveillance, border
management, air traffic management, space situational awareness. States the duplex problem (p. 7): "Echo-miss:
Typically, communication frames are much longer than the radar echo round-trip times (RTTs). Thus, for a mono-static
setup, the strong self interference (SI) from the transmitter can drown out the radar echo. To resolve this issue,
SI cancellation techniques for LEO-ISAC system can be explored. Additionally, adjacent LEO satellites can form a
bistatic radar to prevent SI." Its numerical example uses N_t = 8 feeds and the root CRB of target parameters.
No link budget.

**[12] Z. Liu et al. 2024 (A-part).** The only LEO ISAC paper in this cluster with a transmit *hardware*
impairment: low-resolution DACs under the additive quantisation noise model.
- "co-located N_t transmit antennas and N_r receive antennas (i.e. monostatic setup). This system operates in
  full-duplex mode to prevent echo-miss problem" (p. 3). Uniform linear arrays. **Total** transmit power constraint
  (eq. (25b)); CRB(θ) ≤ ρ as a constraint.
- The attenuation factor is written from the radar range equation (eq. (5), p. 4), but the evaluation fixes the
  echo SNR: "SNR of received radar echo SNR_radar = P_t L |α|² / σ_r²" (p. 6), figures at "40 dB radar SNR" (p. 11).
  Setup (p. 10): N_t = N_r = 4, "the target is located at θ = 0° with distance r = 2000 m", P_t = 20 dBm, 20 GHz,
  "satellite height d_sat = 600 km".
- Gap: a 2000 m target distance and a 40 dB radar SNR are stated side by side with a 600 km orbit; the paper does
  not connect them.

**[13] Park et al. 2025 (A-part, arXiv v1).** The clearest statement of the link-budget problem.
- "both studies assumed a monostatic structure, which results in significant echo path loss primarily due to the
  high round-trip propagation distance, especially for relatively low-altitude radar targets such as drones,
  aircraft, etc. This necessitates the use of very high transmit power at the satellite, which is a critical
  challenge given the limited power resources of the satellite." (p. 5; "both studies" are [7] and [12]).
- Remedy: "a bistatic integrated sensing and communication (ISAC) framework with a radar receiver separated from
  the satellite" (abstract); ground receiver with a 32×32 UPA.
- Bistatic radar equation, eq. (11) (p. 10): `|α|² = G_sat G_R c² σ_bi / ((4π)³ R_Tx² R_Rx² f_c²)`, with
  `σ_bi = σ_mono cos(β/2)`.
- Parameters (Table I, p. 25): 2 GHz, 10 MHz, satellite **8×8 UPA**, element gain 6 dBi, satellite at 340 km,
  monostatic RCS 100 m², target at 5 km altitude, noise temperature 150 K, L = 4096 samples, power budget 20 to
  30 dBW. Sec. V-A (p. 25–26): the bistatic structure "exhibits significantly lower loss compared to the monostatic
  configuration", and "the gap between the two structures widens as the target altitude decreases".
- Passive-radar lineage acknowledged (p. 4): earlier work "treated the satellites as non-cooperative sources of
  illumination in passive radar systems".
- Not done: per-element power, amplifier non-linearity (total power budget, linear model).

**[14] Xu, Chen et al. 2026 (A-part, arXiv v1).** SAR-style integration.
- Justification (p. 1): "increasing demand for timely remote sensing in applications such as emergency rescue and
  weather monitoring"; standalone remote sensing satellites "suffer from significant response latency".
- Model: "the integrated system employs monostatic broadside stripmap SAR geometry" (p. 3); one ODDM waveform and
  one RF front end for communication and imaging; downlink pilots are used "for joint channel estimation and SAR
  imaging" (abstract). Range-cell gain from "basic radar equation", eq. (7) (p. 4).
- Parameters (Table II, p. 10): 5 GHz, 122.88 MHz, altitude 550 km, satellite antenna gain 30 dBi, "Noise variance
  σ² −106 dBm", "Power amplifier gain P_0 10 dBw", swath 1.2 km, aperture length 3.6 km.
- Sensing results are shape results: point-spread functions and a range line with "normalized RCS coefficients"
  (p. 12). No absolute echo SNR and no noise-equivalent backscatter are reported in the sections read.
- Own arithmetic from Table II: for a 1 m² scatterer (my assumption) at a slant range of 587 km (550 km altitude at
  the stated grazing angle of 69.5°), eq. (7) gives a two-way gain of
  −228 dB, an echo of −188 dBm against the stated −106 dBm noise, that is −82 dB per sample before range and
  azimuth compression. Also k·290 K·122.88 MHz = −93.1 dBm, so the stated noise is 12.9 dB below thermal noise at
  290 K.
- Prototype (p. 12–13): USRP X410 and 8×8 millimetre-wave arrays at 28 GHz in a laboratory lined with absorber;
  the target is a UAV; the satellite-to-ground channel for the communication branch is simulated. It validates the
  waveform and processing chain, not the space link.
- Envelope: "We utilize the ZC sequence as pilot symbols to ensure low PAPR of the pilot signal" (p. 11). No amplifier model.

**[15] Wang, Chen et al. 2025 (A-part).** K = 5 satellites, each "a uniform planar array (UPA) with N full-duplex
antennas" (p. 3), 4×4, 35 GHz; all satellites receive the echo; CRB of target *position*. "we assume that clutters
are randomly distributed in the environment, treating clutter reflected interference with random phases and
magnitudes as a special type of noise absorbed into Gaussian noise" (p. 4). Simulation table (p. 11): "P_max = 30 dBm",
noise −110 dBm, antenna gain 16 dBi; root-CRB values of metres are plotted. The
numerical value of the sensing channel gain β_{k,u} was not found in the parts read.

**[16] Yang, Chen, Wang 2026 (A-part).** Single satellite senses "I blocks" of an area and "employs a dedicated
sensing receiver to estimate the target's reflection coefficient" (p. 4); applications named: soil moisture and
surface roughness for agriculture, target classification for surveillance. 5 GHz, satellite antenna gain 53 dBi,
target distance 1000 km (table, p. 11). Total transmit power minimised; no amplifier model.

**[17] Zhang et al. 2026, magazine (A-part).** "Unlike traditional single-satellite monostatic radars, distributed
multi-LEO satellite sensing naturally supports bistatic and multistatic radar operations" (p. 3). Its requirements
table lists for sensing antennas "Full-Duplex (monostatic) or asymmetric Tx/Rx (multistatic)" with the challenge
"Duplex mismatch; isolation" (p. 7). One of its six listed use cases is "Multi-static space debris sensing" (Fig. 1 caption, p. 2).

**[18] Sheng et al. 2025 (B).** Overview of integrated communication, navigation and remote sensing; treats SAR as
the active remote-sensing mode. Not used further.

**[19] Geng et al. 2026 (A, arXiv v5).** The only paper read that closes a LEO sensing link with stated numbers,
and it does so with a **ground transmitter**.
- "a gateway (GW) acts as the sensing transmitter (TX); low-altitude targets, such as aircraft, reflect the signal;
  and the echoes are received by a satellite (RX) at an altitude of 600 km. To compensate for the high path loss,
  the GW and the satellite employ narrow beams of 0.2° and 2°" (p. 1).
- Table I (p. 5): 24 GHz, 103.2 MHz, "TX peak power P_tx 1000 W", "TX/RX gain 55/38 dBi", noise figure 2.9 dB,
  "Target RCS σ 100 m²", coherent processing interval 6.25 ms (700 symbols × 860 subcarriers).
- Own arithmetic from Table I and the stated coordinates (gateway at the origin, target at (60, 0, 9) km,
  satellite at (0, 100, 600) km, hence R_t ≈ 60.7 km and R_r ≈ 602 km; their sum matches the paper's bistatic range
  of 663.07 km): received echo −139 dBW,
  noise −121 dBW, per-sample SNR −18 dB, processing gain 10·log10(700·860) = 57.8 dB, hence about +39 dB.
  The transmitter EIRP is 85 dBW; the satellite downlinks of TR 38.821 Set-1 are 49 dBW (S-band) and 30 dBW
  (Ka-band).
- Coherence: satellite motion costs 1.9 to 3.9 dB within 6.25 ms for the favourable geometry and 14 dB for the
  unfavourable one (p. 5); "Ephemeris-aided compensation of the satellite-induced Doppler shift and delay
  variation, which would allow longer CPIs, is left for future work." (p. 6). Long coherent integration from LEO
  on non-cooperative targets is therefore not yet demonstrated in this literature.

**[20] Li et al. 2026 (B).** "multiple LEO satellites act as cooperative sensing illuminators and provide
additional bistatic observations to distributed terrestrial radar receivers" (abstract). Satellite transmits,
ground receives.

**[21] Zhang et al. 2026, TVT (B).** "the LEO satellite performs both communication and sensing tasks, while a
terrestrial gateway is responsible for receiving the echo signals"; names "significant attenuation of long-link
sensing echoes" as a challenge; derives "the Cramér-Rao bound (CRB) for two-dimensional angle of arrival
estimation"; reports that "Compared with the monostatic framework, the bistatic framework significantly improves
CRB performance". Its hybrid design has a unit-modulus constraint on the analogue beamformer (abstract); whether
any amplifier model is included cannot be told from the abstract.

**[22] Wei et al. 2026 (B)**, **[23] Hui et al. 2025 (B)**: overviews. Hui et al. frame the remote-sensing
opportunity for LEO communication payloads as "environmental monitoring via passive radar (PR)".

**[24] Kurnia and Al-Hourani 2025 (B).** Communication-satellite OFDM signal as SAR illuminator, with "The reflected
signal is captured using a flying uncrewed aerial vehicle (UAV) at a much lower altitude than the satellite".
Bistatic, receiver near the scene.

### 3.3 Passive and bistatic radar with communication satellites (all read level B unless stated)

- **[25] Cherniakov et al. 2002:** bistatic radar with "an Iridium-like low earth orbiting satellite system" as
  transmitter; "maximum detection range, when thermal noise-limited", compared with experiment.
- **[26] Sayin et al. 2019:** Starlink emissions "as an illuminating source for bistatic real and synthetic aperture
  radars, assuming a receiver on or near the earth surface".
- **[27] Blázquez-García et al. 2023:** broadband LEO constellations as "space-based transmitters of opportunity"
  with "high received power on Earth surface (i.e. increased maximum range)"; challenges: "the necessity to track
  the satellites with a narrow beam reference antenna, their fast-relative dynamics which induce range and Doppler
  migration"; first prototypes.
- **[28] Gomez-del-Hoyo and Samczynski 2024:** "The first Starlink-based passive SAR images are obtained"
  with a ground demonstrator; "high power flux at ground level" is named as the enabling property.
- **[29] Stove et al. 2017, [30] Daniel et al. 2017:** Inmarsat (geostationary) signals with a stationary passive
  receiver; "detection and preliminary bistatic range-Doppler tracking are presented for a representative maritime
  target"; "The detected maritime targets ranged in size from a large passenger ferry to a small boat."
- **[31] Soldi et al. 2021 (A-part):** "SAR systems typically operate in a monostatic geometry" with "a dedicated
  transmitter" (p. 8). On reflected navigation signals received in orbit (p. 20): applicability "is mainly impaired
  by the poor spatial resolution - on the order of few kilometers close to the specular reflection point - and by
  the very low SNR of the signal reflected from even large ships. However, structures as large as oil platforms can
  still be detected"; "GNSSs provide a power density as low as 3 × 10⁻¹⁴ W/m² at the Earth' surface".
- **[32] Zavorotny and Voronovich 2000:** bistatic radar equation for sea-scattered GPS signals; at "satellite
  altitudes … the peak power reduction and the Doppler spreading effect [are] a significant problem".
- **[33] Williams et al. 1978:** measured radar cross-sections of surface targets "range from −40 dBm² to +70 dBm²",
  mostly at "a wavelength of 3.2 cm". This is the only sourced bracket for ship radar cross-section I could reach;
  it is at X-band, not at 2 or 20 GHz.
- **[34] Moreira et al. 2013 (C):** standard SAR tutorial; existence verified only. Not used for any number.

Pattern across 3.2 and 3.3: every experimentally demonstrated use of a communication satellite's signal for radar
sensing found here has the **receiver on or near the ground** ([28], [29], [30], and prototypes in [27]). No work
found demonstrates, or closes a link budget for, a monostatic echo received at a LEO communication payload from its
own downlink.

### 3.4 3GPP

**[35] TR 22.837 V19.4.0 (Rel-19).** Scope (clause 1): "Use cases focus on NR-based sensing". Clause 3.1: "A
Sensing transmitter is an NR RAN node or a UE." The 32 use cases (5.1–5.32) are terrestrial: home, highway, railway,
factory, UAV near base stations, automotive, health. A keyword search of the whole text for "satellite", "NTN",
"non-terrestrial" returns only satellite navigation as a vehicle sensor in 5.28.1. A use case whose *physics*
could transfer to a satellite downlink is rainfall monitoring through path attenuation (5.3; "The rain attenuation
depends on the size and distribution of the water droplets"); the document itself does not make that transfer.
The consolidated KPI tables of clause 7 were not used.

**[36] TR 22.870 V20.0.0 (Rel-20, 6G).** Chapter 7 (ISAC, use cases 7.2–7.27) names base stations and UEs as sensing
nodes; a keyword search of chapter 7 for satellite, NTN, non-terrestrial, HAPS returns only GNSS mentions.
Use case 7.9, ship detection: "Since base stations are primarily land-based, large sensing coverage is required to
ensure effective ship detecting at nearshore areas"; "The radar cross section (RCS) of ships differs a lot among
different types and sizes of ships [191]"; Table 7.9.6-1 asks for horizontal accuracy ≤ 100 m (near-shore and
offshore), ≤ 10 m (harbour), 2–10 m (inland waterways), refresh 1 s, typical ship 270 m × 30 m × 30 m. Chapter 8
(ubiquitous connectivity) links satellites and sensing only through on-board computing: "processing and analysis of
massive datasets generated by space-based sensors sharing the same platform as the telecom mission e.g. telescopes,
radars or other spaceborne units" (8.15.1). That is a separate radar on the same bus, not sensing with the
communication waveform.

**[37] TS 22.137 V21.0.0.** No occurrence of "satellite", "NTN" or "non-terrestrial" in the text.

**[38] TR 38.821 V16.2.0.** Table 6.1.1.1-1 (Set-1), LEO-600: S-band (2 GHz) "Satellite EIRP density 34 dBW/MHz",
"Satellite Tx max Gain 30 dBi", "3dB beamwidth 4.4127 deg", G/T 1.1 dB/K, Rx max gain 30 dBi; Ka-band (20 GHz
downlink) 4 dBW/MHz, 38.5 dBi, 1.7647 deg; Ka-band uplink (30 GHz) G/T 13 dB/K, 38.5 dBi. Set-2, LEO-600: S-band
28 dBW/MHz, 24 dBi; Ka-band −4 dBW/MHz, 30.5 dBi. Table 6.1.1.1-5: "S-band: DL 30 MHz and UL 30 MHz", "Ka-band: DL
400 MHz and UL 400 MHz". **Note 5 of Table 6.1.1.1-1: "The EIRP density values are provided assuming the satellite
HPA is operated with a back-off of [5] dB."** This is a 3GPP-sourced anchor for the back-off axis of RQ2 and RQ3.

**[39] TR 38.901 V19.6.0, clause 7.9 (ISAC channel model).** Clause 7.9.1: sensing scenarios are
"UMi/UMa/RMa/InH/InF/UMi-AV/UMa-AV/RMa-AV/Urban grid/Highway/High Speed Train"; no NTN scenario. Table 7.9.2.1-1:
mean monostatic radar cross-section σ_M = −12.81 dBsm for "UAV with small size", −1.37 dBsm for a human; the
vehicle tables of clause 7.9 list 11.25 dBsm. No values for ships or manned aircraft.

**[40] TS 38.101-5 V19.6.0.** Table 5.2.2-1: band n256 uplink ("Satellite Access Node receive") 1980–2010 MHz,
downlink ("Satellite Access Node transmit") 2170–2200 MHz, FDD. The payload receiver is therefore not tuned to its
own downlink band; a monostatic radar on the downlink waveform needs an additional receive chain.

---

## 4. Equations the thesis needs, in the notation of FORMULATION.md

Everything in this section is an *own derivation* from the standard Gaussian Fisher information formula. It was
checked (i) against Liu et al. 2022 eq. (4) and (23), which it reproduces for a linear array, and (ii) numerically:
the closed-form 4×4 matrix below agrees with a finite-difference Jacobian of the signal model to a relative error
of 3·10⁻¹¹ for an 8×8 array and a random rank-5 covariance (script `fim_check.py` in the scratchpad; small numpy).

### 4.1 Signal model

Array of N = Nx·Ny elements at positions (x_n, y_n) in the array plane, spacing d, **phase reference at the array
centroid** (Σ x_n = Σ y_n = 0). Wavenumber k = 2π/λ. Formulation convention: user k receives r_k = h_k^H y with
h_k = sqrt(β_k) a(u_k), so the field radiated towards u is proportional to a(u)^H y and

    [a(u)]_n = exp( −j k (x_n ux + y_n uy) ),    |[a(u)]_n| = 1.

By reciprocity the receive response of the same array is b(u) = conj(a(u)). Let Y = [y[1] … y[L]] be the block of
L amplifier-output vectors and R = (1/L) Y Y^H its sample covariance (R → R_y for long blocks). The echo block at
the N receive elements is

    E = α b(u) a(u)^H Y + Z,        Z i.i.d. CN(0, σ_s²),    σ_s² = k_B T_s B,

    |α|² = g_e(u)² λ² σ_rcs / ( (4π)³ r⁴ L_a ),

with g_e the element gain (carried in the channel gain, as in the formulation), r the slant range, σ_rcs the radar
cross-section and L_a all other losses. Unknown parameters: ξ = (ux, uy, Re α, Im α). Range and Doppler are
assumed compensated, as for the users.

Define D_x = diag(x_n), D_y = diag(y_n) and, for i, j ∈ {x, y},

    g    = a^H R a                      (real, ≥ 0; this is S1 for one direction)
    q_i  = a^H D_i R a                  (complex)
    Q_ij = a^H D_i R D_j a              (2×2 Hermitian, positive semidefinite)
    κ_i² = (k²/N) Σ_n (p_n)_i²  =  (k d)² (N_i² − 1) / 12        (= π² (N_i² − 1)/12 for d = λ/2).

Link to the wording of FORMULATION.md 3.4: ȧ_i = ∂a/∂u_i = −j k D_i a, hence a^H R ȧ_i = −j k conj(q_i),
ȧ_i^H R ȧ_j = k² Q_ij, ‖ȧ_i‖² = N κ_i², and a^H ȧ_i = 0 because of the centroid reference.

### 4.2 Fisher information matrix for (ux, uy, Re α, Im α)

    J = (2L/σ_s²) · [ |α|² N ( g K + k² Re Q )      N k c      ]
                    [ N k c^T                        N g I_2    ]

    K = diag(κ_x², κ_y²),      c = [ −Im(α q_x)   Re(α q_x) ]
                                   [ −Im(α q_y)   Re(α q_y) ]

Entry by entry:

    J[u_i, u_j]   = (2L |α|² N / σ_s²) ( δ_ij κ_i² g + k² Re Q_ij )
    J[u_i, Re α]  = −(2L N k / σ_s²) Im(α q_i)
    J[u_i, Im α]  = +(2L N k / σ_s²) Re(α q_i)
    J[α, α]       = (2L N g / σ_s²) I_2

The term κ_i² g comes from the receive aperture and depends on R only through the illumination g. The term k² Q_ij
comes from the transmit aperture.

### 4.3 Equivalent information for the direction, and the bound

Eliminating α (Schur complement):

    J_u = (2L |α|² N / σ_s²) [ g K + k² Re( Q − q q^H / g ) ],      CRB(u) = J_u^{-1}.

With the post-integration echo SNR

    ρ = L N |α|² g / σ_s²

(the energy of α b a^H Y over the noise variance, i.e. the matched-filter output SNR), this is

    J_u = 2ρ [ K + (k²/g) Re( Q − q q^H / g ) ].

Properties (all checked numerically):

- **P1.** Q − q q^H/g is positive semidefinite (it is a Gram matrix of R^{1/2} D_i a after projecting out
  R^{1/2} a). Therefore `CRB(u_i) ≤ 1 / (2 ρ κ_i²)` for every R: the bound can only be *better* than the value
  computed from S1 alone.
- **P2.** For any rank-one R = w w^H the transmit term is exactly zero and

      CRB(u_i) = 1 / (2 ρ κ_i²) = σ_s² / ( 2 L N |α|² κ_i² |a^H w|² ),

  which is Liu et al. 2022 eq. (23) with ‖ḃ‖² = N κ². For rank-one designs S2 is a monotone function of S1.
- **P3.** Under tr(R) ≤ P: `[J_u]_ii ≤ 2 L |α|² N² κ_i² P / σ_s²`, with equality for the conventional beam
  R = (P/N) a a^H. Proof: κ_i² g + k² Q_ii = N κ_i² ( e_0^H R e_0 + e_i^H R e_i ) with e_0 = a/√N and
  e_i = D_i a/‖D_i a‖ orthonormal, so it is at most N κ_i² tr(R). The beam attains this for i = x and i = y at
  once. The beam has [R]_nn = P/N and unit-modulus weights, so it also satisfies the per-element constraint of D1
  and the constant-envelope constraint of D4. **Consequence: for a single direction and sensing alone, D0, D1 and
  D4 have the same optimum; S2 differences between designs come only from the communication constraints.**
- **P4.** Orthogonal waveforms R = (P/N) I give g = P, q = 0, k² Q = P K, hence J_u = 2·(2L|α|²N/σ_s²)·P K: a
  factor N/2 below the beam (15 dB for N = 64), in exchange for uniform coverage. This is the price of not knowing
  the direction.
- **P5.** J_u does not depend on the choice of phase reference (a u-dependent phase factor moves information between
  the blocks of J but lies in the span of the α-derivatives, which the Schur complement removes). The simple block
  form in 4.2 does require the centroid reference.

### 4.4 From direction cosines to something physical

Standard deviation of the direction cosine at SNR ρ, rank-one design: σ_u = 1 / (κ sqrt(2ρ)). At nadir a direction
cosine error δu is a ground displacement h·δu.

| Array (d = λ/2) | κ | σ_u at ρ = 13 dB | ground error at h = 600 km | ρ needed for 100 m |
|---|---|---|---|---|
| 8 × 8 | 7.20 | 0.0220 | 13 km | 55.4 dB |
| 16 × 16 | 14.48 | 0.0109 | 6.6 km | 49.3 dB |

(100 m is the offshore ship requirement of TR 22.870 Table 7.9.6-1.) Angle is the weakest observable from orbit;
range and Doppler (SAR-type processing) are what give metre-scale resolution in the works read ([14], [19]).

### 4.5 S1 in physical units, and the echo SNR

With G_s = a(u_t)^H R a(u_t) in watts:

    EIRP(u_t)  = g_e(u_t) · G_s                                   [W]
    PFD(u_t)   = EIRP(u_t) / (4π r²)                              [W/m²]   (ground or target illumination)
    ρ_mono     = T_int · EIRP · (N g_e) · λ² σ_rcs / ( (4π)³ r⁴ L_a k_B T_s )
    ρ_bi       = T_int · EIRP · σ_bi · G_r λ² / ( (4π)³ r_t² r_r² L_a k_B T_r )

using L = B·T_int and σ_s² = k_B T_s B. ρ_mono is the radar equation with receive gain N g_e; ρ_bi is the form used
by Park et al. (eq. (11)) and Geng et al. All three sensing quantities are linear in G_s.

### 4.6 Which covariance enters under the non-linear amplifiers

- Receiver knows the radiated block Y (it knows s, W and the amplifier model, or measures the amplifier outputs):
  use R = R_y in 4.2. Distortion is known signal and counts.
- Receiver knows only the linear part B W s: the echo of the distortion, α b a^H d, is an unknown random term with
  per-sample power |α|² a^H C_d a at each element. Relative to thermal noise after receive beamforming it is
  N |α|² a^H C_d a / σ_s², which is smaller than the per-sample echo SNR, i.e. below 10⁻³ in every case of
  section 5 (below 10⁻⁵ for targets of 100 m² and smaller). It can be neglected; use R = B R_x B^H. The FIM then needs no colored-noise correction.
- A passive receiver that takes its reference from a direct-path antenna sees a(u_ref)^H y, not a(u_t)^H y. With
  multi-stream precoding and direction-dependent distortion these differ. The useful correlation is governed by
  |a(u_t)^H R a(u_ref)|² / (a(u_ref)^H R a(u_ref)), not by S1. This case is outside the formulation and should stay
  outside; it is recorded so that S1 is not over-claimed for non-cooperative receivers.

---

## 5. Worked link budget (own arithmetic; script `linkbudget.py` in the scratchpad)

### 5.1 Inputs

| Quantity | Value | Source or status |
|---|---|---|
| Altitude, nadir range r | 600 km | FORMULATION.md section 5; TR 38.821 Table 6.1.1.1-1 (LEO-600) |
| Round-trip delay at nadir | 4.00 ms | 2r/c |
| Case A EIRP | 34 dBW/MHz × 30 MHz = 48.77 dBW | TR 38.821 Table 6.1.1.1-1 Set-1 S-band; bandwidth from Table 6.1.1.1-5; value assumes HPA back-off of [5] dB (Note 5) |
| Case A receive gain, system temperature | 30 dBi; G/T = 1.1 dB/K → T_s = 28.9 dBK (776 K) | same table (uplink rows). **Assumption:** the same antenna and noise temperature are available at the downlink frequency |
| Case A wavelength | 0.150 m (2 GHz) | same table |
| Case B EIRP | 4 dBW/MHz × 400 MHz = 30.02 dBW | Set-1 Ka-band downlink (20 GHz) |
| Case B receive gain, system temperature | 38.5 dBi; G/T = 13 dB/K → 25.5 dBK (355 K) | Set-1 Ka-band uplink row, defined at 30 GHz. **Assumption:** reused at 20 GHz |
| Case C array | 8×8, 2 GHz, d = λ/2 | FORMULATION.md section 5 |
| Case C element gain, power per element | 5 dBi; 1 W radiated per element | **Assumptions** (the formulation has no P_sat value yet) |
| Case C EIRP, receive gain | N² P_el g_e = 41.12 dBW; N g_e = 23.06 dBi | derived; T_s as in case A (assumption) |
| Radar cross-sections | −12.81 dBsm small UAV; 11.25 dBsm vehicle | TR 38.901 Table 7.9.2.1-1 and the vehicle tables of clause 7.9 |
|  | 10 m², 100 m² (aircraft class) | **Assumptions.** 100 m² is the value assumed by Park et al. and by Geng et al. |
|  | 10⁴ m² (ship) | **Assumption**, inside the −40 to +70 dBm² bracket of Williams et al. (X-band) |
| Losses L_a | 0 dB | **Assumption** (optimistic: no atmospheric, pointing, scan, polarisation or processing loss) |
| Detection reference | 13 dB after integration | **Assumption** (rule of thumb for a single non-fluctuating cell; Geng et al. use 11.8 dB) |
| Boltzmann constant | −228.60 dBW/K/Hz | CODATA value |

Fixed terms: 30·log10(4π) = 32.98 dB; 40·log10(600 km) = 231.13 dB; 20·log10(λ) = −16.48 dB (2 GHz), −36.48 dB (20 GHz).

### 5.2 Monostatic, satellite transmits and receives, nadir

Received power for 0 dBsm: P_r = EIRP + G_r + 20log λ − 30log(4π) − 40log r.

| | Case A (S-band, TR 38.821) | Case B (Ka-band, TR 38.821) | Case C (8×8, 1 W/element) |
|---|---|---|---|
| P_r for 0 dBsm | −201.82 dBW | −232.07 dBW | −216.40 dBW |
| N_0 = k_B T_s | −199.70 dBW/Hz | −203.10 dBW/Hz | −199.70 dBW/Hz |
| Noise in B | −124.93 dBW (30 MHz) | −117.08 dBW (400 MHz) | −124.93 dBW |
| P_r/N_0 for 0 dBsm | −2.12 dB-Hz | −28.97 dB-Hz | −16.70 dB-Hz |

Per-sample SNR (before any integration) / coherent integration time needed for 13 dB:

| Target | Case A | Case B | Case C |
|---|---|---|---|
| small UAV, −12.81 dBsm | −89.7 dB / 620 s | −127.8 dB / 3·10⁵ s | −104.3 dB / 1.8·10⁴ s |
| 10 m² | −66.9 dB / 3.3 s | −105.0 dB / 1.6·10³ s | −81.5 dB / 93 s |
| 100 m² | −56.9 dB / 0.33 s | −95.0 dB / 157 s | −71.5 dB / 9.3 s |
| ship, 10⁴ m² | −36.9 dB / 3.3 ms | −75.0 dB / 1.6 s | −51.5 dB / 93 ms |

SNR after a 6.25 ms coherent interval (the interval Geng et al. use): case A, 100 m²: −4.2 dB; case C, 100 m²:
−18.7 dB; case A, ship: +15.8 dB; case B, ship: −11.0 dB.

Reading the table:

- Thermal-noise-limited detection of an aircraft-class target needs 0.3 s (case A) to minutes (case B) of coherent
  integration with zero losses. The beam dwell of case A is about 6 s (46 km footprint at 7.56 km/s), so the time
  exists, but coherent integration over hundreds of milliseconds on a non-cooperative moving target from a platform
  moving at 7.5 km/s is not demonstrated in any work read; Geng et al. leave it to future work.
- Small UAVs are out of reach by 30 dB or more in every case.
- Only large ships have thermal margin, and ships sit in sea clutter. Illustration with **assumed** σ⁰ = −20 dB
  (not sourced): at 30° incidence case A has a real-beam clutter cell of 10 m (ground-range resolution c/(2B sin 30°)) × 53 km
  (beam footprint) = 5.3·10⁵ m², i.e. a clutter
  cross-section of 37 dBsm, comparable to the ship and 17 dB above a 100 m² aircraft. Doppler or synthetic-aperture
  processing is then mandatory, and that is receive processing the formulation excludes.
- Case C shows the cost of the small array: to reach the case-A EIRP the 8×8 array needs 5.8 W per element, and it
  still has 7 dB less receive gain.
- Off nadir it gets worse: at a 30° nadir angle the slant range is 704 km (spherical Earth), 2.8 dB more two-way
  loss, plus the element-pattern roll-off twice.
- Not included and all unfavourable: transmit/receive isolation for a continuous downlink (the "echo-miss" problem
  of Yin et al.), the absence of a receiver in the downlink band (TS 38.101-5 band n256), losses.

### 5.3 Same illumination, receiver near the target (bistatic)

Target 100 m², receiver 10 km from the target, T_r = 580 K (assumption: 290 K with 3 dB noise figure).

| Illuminator | Receiver gain (assumption) | P_r/N_0 | Time for 13 dB |
|---|---|---|---|
| Case A | 20 dBi | 44.7 dB-Hz | 0.7 ms |
| Case C | 20 dBi | 37.1 dB-Hz | 3.9 ms |
| Case B | 35 dBi | 21.0 dB-Hz | 0.16 s |

Against the monostatic rows this is 27 to 34 dB better for cases A and C with a receive antenna 3 to 10 dB smaller.
The gain is the path ratio (10 km / 600 km)² = −35.6 dB, as Park et al. argue qualitatively.

### 5.4 Illumination on the ground

Power flux density at nadir: case A −77.8 dBW/m², case B −96.5 dBW/m², case C −85.4 dBW/m². The GNSS figure
quoted by Soldi et al., 3·10⁻¹⁴ W/m² = −135.2 dBW/m², is 57, 39 and 50 dB lower. Reflected GNSS signals are an
operational spaceborne sensing modality for sea state, with ship detection limited by "very low SNR" and
kilometre-scale resolution (Soldi et al., p. 20). A LEO downlink illuminates the surface four to six orders of
magnitude more strongly; this is the physical basis of the passive-radar literature [26]–[28] and the strongest
argument that S1 is a meaningful sensing metric.

### 5.5 Cross-checks of published parameter sets (own arithmetic from the papers' tables)

| Paper | Stated parameters | Result |
|---|---|---|
| Geng et al. [19] | 1 kW, 55/38 dBi, 24 GHz, 100 m², R_t ≈ 60.7 km, R_r ≈ 602 km, NF 2.9 dB, 103.2 MHz | per-sample SNR −18.4 dB; +57.8 dB processing gain → +39 dB. The link closes because the transmitter is an 85 dBW ground gateway 60 km from the target |
| Xu, Chen et al. [14] | 10 dBW, 30 dBi, 5 GHz, slant range 587 km (from 550 km and 69.5° grazing), noise −106 dBm | −82 dB per sample for an assumed 1 m² scatterer; absolute SNR not reported in the paper |
| You et al. [7] | 1000 km, 20 GHz, 3 dB antenna gains | one-way gain per antenna pair, eq. (64): −172.5 dB; no two-way gain or β_p value is given |

---

## 6. Is section 3.4 of the formulation defensible?

| Item | Verdict | Reason |
|---|---|---|
| S1, illumination gain | **Defensible; make it the primary metric.** | It is the transmit beampattern of Stoica et al. 2007, X. Liu et al. 2020 and You et al. 2022. Echo SNR (monostatic or bistatic) and ground power flux density are linear in it (4.5). It makes no claim about the receiver. |
| S1 with R = R_y vs R = B R_x B^H | Defensible as two labelled cases. | 4.6. State which receiver knowledge each corresponds to. |
| S2, angle CRB, monostatic, receive array = transmit array | **Defensible only as a relative metric.** Not defensible as a statement of achievable accuracy. | The formula is standard (section 4, Liu et al. 2022). But (a) for rank-one R it equals a constant over S1 (P2), and for a single direction it is optimised by the same beam as S1 (P3), so it rarely ranks designs differently from S1; (b) the receiver it assumes does not exist on a communication payload and its echo SNR is 57–95 dB below noise per sample (5.2); (c) even at 13 dB the ground error is 13 km for an 8×8 array (4.4). |
| S3, out-of-coverage radiation | Outside this cluster. | The same quantity a(u)^H R_y a(u) in physical units (4.5) serves S1 and S3; define both through EIRP(u). |
| Link budget "reported, not optimised" | **Keep, and make it mandatory.** | It is the element that separates this thesis from the papers in 3.2 that set the radar SNR freely. Use section 5 as the template; report monostatic and bistatic rows. |

### Limitations that must be stated in the thesis

1. **No demonstrated monostatic receiver.** A communication payload receives in the uplink band (n256: 1980–2010 MHz)
   and transmits in the downlink band (2170–2200 MHz); Ka-band is 30/20 GHz. A monostatic echo receiver in the
   downlink band, with enough isolation from a continuous downlink, is an added payload. Yin et al. call this
   "echo-miss"; Zhang et al. list "Duplex mismatch; isolation".
2. **Echo SNR.** With TR 38.821 EIRP the per-sample echo SNR of a 100 m² target is −57 dB (S-band) to −95 dB
   (Ka-band); useful SNR needs coherent integration of 0.3 s to minutes, which no work read demonstrates from LEO
   on a non-cooperative target. S2 values must be reported as functions of ρ or relative to the benchmark design,
   never as accuracies in degrees or metres without the accompanying ρ and integration time.
3. **Angle is the wrong observable for geolocation from orbit.** State 4.4. The thesis designs the *transmit* side;
   it does not claim a positioning service.
4. **Clutter is ignored.** For surface targets the real-beam clutter cell is of the order of 10⁵–10⁶ m². The
   formulation already excludes clutter and receive processing; say that this makes S2 a thermal-noise bound.
5. **Known direction.** S1 and S2 are evaluated at given directions u_t. Search over an uncertainty region needs a
   widened beam and costs up to N/2 in Fisher information (P4). State whether u_t is a tracked target or a cell
   centre; for a cell wider than a beam use the minimum over the cell.
6. **Range and Doppler assumed known**, block-static target, L independent snapshots with known waveform.
7. **Radar cross-sections for aircraft and ships are assumptions.** 3GPP provides values only for small UAVs,
   humans, vehicles and AGVs (TR 38.901); the ship bracket found is a 1978 X-band measurement abstract.
8. **No 3GPP NTN sensing use case exists** (3.4). The motivation has to rest on the passive/bistatic radar
   literature and on the satellite ISAC papers, not on a standardised requirement.
9. **Cooperative receiver assumed** for bistatic use of S1 (4.6, third bullet).

---

## 7. What is done and not done relative to RQ1–RQ3 (within the works read here)

| | Done in the literature read | Not found |
|---|---|---|
| **RQ1** per-element power | Per-feed **equality** power constraint with a CRB objective for a multibeam satellite (Yin and Clerckx 2022, 9 feeds, bistatic receiver, radar SNR as a free parameter). Per-antenna equality constraint with a beampattern objective, terrestrial (X. Liu et al. 2020). The other satellite ISAC papers read use a total (per-satellite) power budget ([7], [12], [13], [15], [16]). | A comparison of total-power against per-element designs; the loss as a function of user–target angular separation in beamwidths; a direct-radiating array with one amplifier per element. Own result P3 predicts zero loss for sensing alone on one direction, so the loss to be measured is a coupling effect with the users. |
| **RQ2** amplifier non-linearity | None of the 17 full texts contains an amplifier non-linearity model (keyword search for nonlinear, Bussgang, back-off, saturation, PAPR, constant envelope in all extracted texts; the hits are unrelated uses). The nearest hardware impairment is DAC quantisation with a linear additive-noise model (Z. Liu et al. 2024). You et al. 2022 use a constant amplifier efficiency. TR 38.821 states its EIRP at an HPA back-off of [5] dB. | Where the distortion goes relative to users and sensing direction; back-off optimisation; distortion-aware LEO ISAC design. (Terrestrial distortion-aware ISAC is covered by other clusters.) |
| **RQ3** constant envelope | Low-PAPR pilots for a SAR-type waveform (Xu, Chen et al.); unit-modulus analogue beamformers in hybrid designs ([7], [21] abstract). Neither is symbol-level constant-envelope precoding. | Constant-envelope symbol-level transmission in satellite ISAC. P3 shows the sensing-only optimum is already constant-envelope, which gives RQ3 a clean limiting case (one direction, no users). |

Cluster-level caveat: this cluster searched for sensing models and link budgets, not for hardware-constrained
precoding. The "not found" column is evidence only for the works in section 2.

---

## 8. Implications for the formulation

1. **Reorder 3.4: S1 primary, S2 secondary, and say why** (section 6). Report S1 in physical units, EIRP towards
   u_t in dBW and ground power flux density in dBW/m², next to the dimensionless gain.
2. **Write the model behind S2 explicitly**: echo equation of 4.1, b(u) = conj(a(u)), centroid phase reference, the
   unknown vector, and the matrix of 4.2. Add the reduced form J_u = 2ρ[K + (k²/g) Re(Q − q q^H/g)] so that S2 is
   visibly "S1 term plus a non-negative transmit-diversity term".
3. **Add P2 and P3 to the verification ladder**: (a) for every rank-one design, CRB(u_i)·2ρκ_i² = 1; (b) with no
   users and one direction, D0, D1 and D4 must return the conventional beam and identical S1 and S2; (c) R = (P/N) I
   must give exactly N/2 less Fisher information than the beam. These are cheap exact tests of the sensing code.
4. **Expect S2 to add little for T = 1.** If S2 is to earn its place, use it where it differs from S1: several
   directions (min over t), or directions within about one beamwidth of a user, where the term Q − q q^H/g is
   non-zero because user beams put power on the difference patterns D_x a, D_y a. Otherwise present S2 as a
   consistency check and save the optimisation effort for S1.
5. **Fix P_sat and the element gain in section 5 of the formulation**, because S1 in dBW and every row of the link
   budget scale with them. TR 38.821 Set-1 S-band (48.8 dBW in 30 MHz, stated at about 5 dB back-off) is a sourced
   target: an 8×8 array with 5 dBi elements needs 5.8 W radiated per element to match it (own arithmetic).
6. **Use the TR 38.821 back-off note** ("[5] dB") as the reference operating point for D2 and for the equal-DC-power
   comparison in 3.5.
7. **Add a bistatic row to the link budget** (5.3). The bistatic and passive configurations are the ones with
   experimental support ([27]–[30]) and the ones recent LEO ISAC papers move to ([13], [19]–[21]). The transmit
   design problem of the thesis is unchanged by the receiver location, which is an argument for the S1-first
   framing.
8. **Positioning statement for the introduction** (supported by section 3): satellite ISAC papers either set the
   radar SNR freely or relocate one end of the radar link to the ground; none of those read here treats the payload
   amplifiers. The thesis should not claim monostatic LEO radar feasibility; it should claim a transmit-side design
   that is valid for any receiver placement and state the link budget honestly.
9. **Scenario wording.** "Sensing direction u_t (a point target or the centre of a surveillance cell)" should say
   that the direction is known to the transmitter (tracking or cell-centre mode, as in X. Liu et al. 2020, p. 4),
   and that a cell wider than the beam is handled by several u_t.

---

## 9. What I could not reach or verify

- Full texts of Bekkerman and Tabrikian 2006, Li et al. 2008, Li et al. 2007, Stoica et al. 2007 (IEEE Xplore not
  reachable, no open copy found). The planar-array FIM in section 4 is therefore validated against Liu et al. 2022
  and numerically, not against the original derivations. Whether Li et al. 2008 already contains property P3 is
  unknown to me; do not present P3 as new without checking.
- Full texts of the passive-radar papers [25]–[30] and of Zhang et al. 2026 (TVT), Wei et al. 2026, Hui et al. 2025,
  Kurnia and Al-Hourani 2025. Their link budgets (received power, detection ranges) are not in the abstracts.
- Radar textbooks (radar range equation conventions, detection thresholds, ship cross-section rules of thumb, sea
  clutter σ⁰). The 13 dB threshold and σ⁰ = −20 dB in section 5 are unsourced assumptions and are labelled so.
- ITU Radio Regulations and ITU-R recommendations (power flux density limits, radar cross-section of ships and
  aircraft). The regulatory side of S3 is not checked here.
- Parameters of dedicated spaceborne SARs (transmit power, antenna size, noise-equivalent backscatter). No
  comparison with a dedicated SAR is made for that reason. Moreira et al. 2013 is verified to exist only.
- TR 38.821: the .doc file was read through a raw string dump. The EIRP, gain, beamwidth and G/T cells quoted in
  3.4 extracted cleanly and in order; the antenna-aperture cells for S-band and the LEO beam-diameter cells did not
  extract and are not quoted. The Set-1/Set-2 values should be re-read from a rendered copy before they enter the
  thesis tables.
- TR 22.870 Table 7.9.6-1 was read cell by cell from the .docx with a table extractor; TR 22.837 KPI tables were
  not used. TR 38.901 RCS values were read from a text conversion and the .docx tables.
- Later versions of the arXiv papers' published forms: for [5], [7], [10]–[17] I read the arXiv version named in
  the table, not the journal version. Equation and page numbers refer to the arXiv version.
- The arXiv search API returned almost nothing for passive-radar queries; coverage of that literature is partial.
