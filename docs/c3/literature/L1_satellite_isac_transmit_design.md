# L1 — Satellite and LEO ISAC transmit design (beamforming, precoding, waveform)

Literature cluster L1 for the thesis candidate C3 (payload-aware ISAC transmit design for LEO satellites).
Written against `docs/c3/FORMULATION.md` v0.1. Search and reading date: 2026-12-22.
Companion file: `docs/c3/literature/L1.bib` (45 entries: 42 generated from API responses, 3 added in the
verification pass). An independent verification pass was run on the same day; its findings are in Section 9 and
the corrections are made in place.

FORMULATION.md is now at v0.2 and its sections were renumbered. Section numbers of FORMULATION quoted in this
note are those of v0.1: v0.1 "3.1" (amplifier, back-off) is v0.2 3.2; "3.2" (statistics after the amplifiers)
is v0.2 3.3; "3.3" (SINDR) is v0.2 3.4; "3.4" (sensing metrics) is v0.2 3.5; "3.5" (DC power) is in v0.2 3.2.
RQ1 of v0.1 is baseline B1 in v0.2. Several implications of Section 6 are already adopted in v0.2.

## 0. Result in five lines

1. Of the 14 satellite ISAC *precoder optimisations* whose constraint set was checked in the full text, 12 use a
   total-power budget (per satellite, per node or per spot beam) and all 14 an ideal linear amplifier. The two
   exceptions on the power constraint are by the same authors: Yin and Clerckx (2022) impose an equal per-feed
   power constraint (one paper with a bistatic model, one letter with a co-located monostatic model). No work
   found quantifies what it costs.
2. No satellite ISAC transmit design found puts a per-element amplifier non-linearity into the design. The two
   works that model amplifier distortion (Dong and Akan, 2025 and 2026) are THz inter-satellite links with a single
   stream, a scalar distortion ratio, and no precoder optimisation.
3. No work found compares constant-envelope symbol-level transmission with backed-off linear precoding for satellite
   ISAC. Dong and Akan *assume* constant envelope is mandatory; they do not test the assumption.
4. The communication-only building blocks exist and must be cited, not claimed: distortion-aware LEO precoding with a
   third-order polynomial amplifier (You et al., IEEE Trans. Commun. 2022) uses the same SINDR as FORMULATION 3.3;
   a LEO precoder design with a modified-Rapp amplifier per antenna, an Itô–Hermite distortion covariance series
   and a per-antenna cap is on arXiv (Qureshi et al., 2026, communication-only; found in the verification pass).
5. The satellite ISAC literature has moved to bistatic sensing because of the two-way path loss. For a bistatic
   receiver that estimates its own arrival angles (Park et al., 2025) the bound depends on the transmitter only
   through `a(u_t)^H R a(u_t)`, which is metric S1.

Verdict per research question: RQ1 partly open (constraint used in two papers of one group, cost never measured),
RQ2 open on the sensing side, partly done on the communication side (third-order polynomial: You et al. 2022;
per-antenna modified Rapp: Qureshi et al. 2026), RQ3 open.

## 1. Scope and search log

Scope: works in which a satellite (mostly LEO) transmits a signal that serves communication users and a sensing
function, and that design or analyse the transmit side (beamforming, precoding, waveform). Included as context:
surveys of satellite ISAC 2024–2026, and a small set of adjacent communication-only LEO works that model the
payload constraints of RQ1–RQ3 (they belong to other clusters; they are listed here because the searches of this
cluster found them and they bound the novelty claims). Excluded: terrestrial ISAC with hardware constraints, the
general Bussgang and constant-envelope precoding literature, opportunistic or passive sensing with satellite
signals, positioning-only works.

Sources: arXiv API, OpenAlex API, Crossref API. No other host was reachable. All queries were run on 2026-12-22
with user agent `isac-lit-check/0.1`. Raw responses, PDFs and extracted texts are outside the repository under
`/tmp/claude-0/s/956804330469/scratchpad/c3lit/L1/` (`api/`, `pdf/`, `txt/`); helper scripts are in
`/tmp/claude-0/s/956804330469/scratchpad/c3lit_tools_L1/`.

arXiv API queries (`export.arxiv.org/api/query`, sorted by submission date; number of hits in brackets):

| # | Query | Hits |
|---|---|---|
| a1 | `id_list=2407.05029,2607.12337,2508.10317,2512.13652` (seeds) | 4 |
| a2 | `all:"integrated sensing and communication" AND (all:"LEO satellite" OR all:"low earth orbit")` | 28 |
| a3 | same with `"integrated sensing and communications"` | 28 |
| a4 | `ti:satellite AND (ti:ISAC OR ti:"integrated sensing")` | 18 |
| a5 | `(abs:satellite OR abs:"non-terrestrial") AND (abs:ISAC OR ... OR abs:"dual-functional radar") AND (abs:beamforming OR abs:precoding OR abs:waveform)` | 23 |
| a6 | `(abs:satellite OR abs:"non-terrestrial" OR abs:LEO) AND (abs:ISAC OR abs:"integrated sensing") AND (abs:"power amplifier" OR abs:nonlinear OR abs:"non-linear" OR abs:"constant modulus" OR abs:"constant envelope" OR abs:"per-antenna" OR abs:"hardware impairments" OR abs:"low-resolution" OR abs:"phase noise")` | 5 |
| a7 | `(abs:satellite OR abs:LEO) AND (abs:ISAC OR abs:"integrated sensing") AND (abs:secure OR abs:"physical layer security" OR abs:eavesdrop OR abs:covert)` | 6, none on topic |
| a8 | authors `"Li You"` or `"Xiaoyu Qiang"` with sensing/localization and satellite | 8 |
| a9 | `(abs:"joint communication and sensing" OR ... OR abs:"dual-function") AND (abs:LEO OR abs:satellite) AND (abs:beamforming OR abs:precoding OR abs:waveform OR abs:MIMO)` | 15 |
| a10 | multi-satellite / cell-free / cooperative with ISAC and LEO or satellite | 11 |
| a11 | survey / overview / tutorial titles with ISAC and satellite or NTN | 8 |
| a12 | `au:Sheemar AND (abs:satellite OR abs:LEO)` | 11 |
| a13 | `(abs:"symbol-level precoding" OR abs:"constant envelope precoding" OR abs:"constant-envelope precoding") AND (abs:satellite OR abs:LEO) AND (abs:sensing OR abs:radar OR abs:ISAC)` | **0** |
| a14 | `(abs:"power amplifier" OR abs:"amplifier nonlinearity" OR abs:"nonlinear distortion" OR abs:"high power amplifier" OR abs:TWTA OR abs:SSPA) AND (abs:satellite OR abs:LEO OR abs:"non-terrestrial") AND (abs:sensing OR abs:radar OR abs:ISAC)` | 6; on topic: 2512.13652, 2509.15902 only |
| a15 | `abs:Bussgang AND (abs:satellite OR abs:LEO OR abs:"non-terrestrial")` | **0** (the arXiv API searches metadata, not full text: the same query on `all:` also returns 0, yet the full texts of 2206.04250, 2509.15902, 2512.13652 and 2610.26153 all use the Bussgang decomposition, so this zero says little) |
| a16 | `(abs:"constant envelope" OR abs:"constant-envelope" OR abs:"constant modulus") AND (abs:satellite OR abs:LEO) AND (abs:precoding OR abs:beamforming)` | 3, all communication-only |
| a17 | amplifier / nonlinear with satellite precoding or beamforming and massive MIMO / phased array / multibeam | 4; on topic: 2206.04250 (communication-only) |
| a18 | `(abs:"per-antenna power" OR abs:"per-antenna" OR abs:"per-feed" OR abs:"per-element") AND (abs:satellite OR abs:LEO) AND (abs:sensing OR abs:ISAC OR abs:radar)` | 4; on topic: 2203.14067, 2205.02462, 2512.13652 |
| v1 | verification pass: `(abs:satellite OR abs:LEO) AND (abs:"distortion-aware" OR abs:Bussgang OR abs:"nonlinear power amplifier(s)" OR abs:"non-linear PA" OR abs:"nonlinear PA" OR abs:"amplifier nonlinearity" OR abs:"PA nonlinearity") AND (abs:precoding OR abs:precoder OR abs:beamforming OR abs:"massive MIMO")` | 3, all communication-only: 2206.04250, 2610.26153, 1905.01654 (the last two were missing from this note) |
| v2 | verification pass: satellite/LEO/NTN AND ISAC terms AND (nonlinear, power amplifier, distortion, hardware impairments, Bussgang, back-off, PAPR, constant modulus, constant envelope, symbol-level, per-antenna, per-element, per-feed), abstracts | 8; on topic: 2512.13652, 2509.15902, 2205.02462, 2203.14067 (nothing new) |
| v3 | verification pass: a13 and a15 re-run | 0 and 0, as reported |

OpenAlex queries (`api.openalex.org/works?search=...`, 25–40 results each, from 2020 or 2021):
"LEO satellite integrated sensing and communication beamforming"; "satellite integrated sensing and communications
precoding"; "massive MIMO LEO satellite integrated sensing and communications"; "satellite integrated sensing and
communication nonlinear power amplifier"; "satellite ISAC constant modulus waveform"; "LEO satellite ISAC per-antenna
power constraint"; "satellite integrated sensing communication symbol-level precoding constant envelope"; "ISAC
satellite Bussgang distortion-aware beamforming" (9 hits, none satellite ISAC); "satellite integrated sensing and
communication survey non-terrestrial networks".

OpenAlex forward-citation walks (`filter=cites:<id>,title_and_abstract.search:<terms>`), terms = amplifier,
nonlinear, nonlinearity, distortion, "constant envelope", "constant modulus", "per-antenna", "hardware impairments",
PAPR:

- works citing You et al. 2022 (JSAC, 161 citations): 6 hits, none is a satellite ISAC design with amplifier
  non-linearity; one communication-only hit (Xiao et al. 2024);
- works citing Liu et al. 2024 (TWC, 63 citations): 5 hits, none on topic;
- all works citing Dong and Akan 2026 (TCOM, 6 citations): one relevant (Dong and Akan, WCL 2026, not satellite);
- works citing You et al. 2022 (TCOM, non-linear amplifiers, 53 citations) that mention sensing, radar or ISAC:
  5 hits; one LEO ISAC paper (Liu et al., TVT 2025), whose abstract does not mention amplifier non-linearity.

Limits of the search: only arXiv, OpenAlex and Crossref were searchable. IEEE Xplore, Google Scholar and Scopus
were not. A conference paper without an arXiv version and without an OpenAlex abstract can be missed. The negative
statements in this note mean "not found by the queries above", not "does not exist".

## 2. Table of works

Read levels used here:

- **A−** = full text obtained (version stated); the sections named in the per-work note were read, the remainder
  was keyword-scanned for the constraint set (terms: per-antenna, per-element, constant modulus/envelope, amplifier,
  non-linear, Bussgang, back-off, PAPR, quantisation, phase noise, symbol-level, total power). **No work was read
  cover to cover in this pass**, so no work is marked plain A.
- **B+** = abstract read, and the full text (version stated) keyword-scanned with the same terms; only the
  lines around the hits were read.
- **B** = abstract only (from arXiv, OpenAlex or Crossref).
- **C** = title and metadata only.

Verification: "arXiv" = record returned by the arXiv API for that identifier; "Crossref" = record returned by
`api.crossref.org/works/<doi>` with matching title and first author; "OpenAlex" = record returned by an OpenAlex
search with that DOI. Year and pages are those of Crossref (`issued`).

Caveat on DOI–arXiv pairs: only two arXiv records in the original table carry the DOI themselves (2203.00235,
2206.04250). For every other row with both identifiers the pairing rests on matching title and authors. The
text read is always the arXiv version; the journal version can differ (for park2025bistatic even the author
list differs).

### 2.1 Satellite ISAC transmit design and analysis

| Key | Citation | Identifier | Read | Verified by |
|---|---|---|---|---|
| you2022beam | You, Qiang, Tsinos, Liu, Wang, Gao, Ottersten, "Beam squint-aware ISAC for hybrid massive MIMO LEO satellite systems", IEEE JSAC 40(10), 2022 | doi 10.1109/JSAC.2022.3196114; arXiv 2203.00235 | A− (arXiv v1) | arXiv, Crossref, OpenAlex |
| you2024ubiquitous | You, Zhu, Qiang, Tsinos, Wang, Gao, Ottersten, "Ubiquitous ISAC for massive MIMO LEO satellite systems", IEEE IoT Magazine 7(4), 2024 | doi 10.1109/IOTM.001.2300201; arXiv 2407.05029 | A− (arXiv v1) | arXiv, Crossref, OpenAlex |
| you2024integrated | You, Qiang, Zhu, Jiang, Tsinos, Wang, Wymeersch, Gao, Ottersten, "Integrated communications and localization for massive MIMO LEO satellite systems", IEEE TWC 23(9), 2024 | doi 10.1109/TWC.2024.3378305; arXiv 2403.07305 | B+ (arXiv v1) | arXiv, Crossref, OpenAlex |
| liu2024rate | Liu, Yin, Shin, Clerckx, "Rate-splitting multiple access for quantized ISAC LEO satellite systems: a max-min fair energy-efficient beam design", IEEE TWC 23(10), 2024 | doi 10.1109/TWC.2024.3429229; arXiv 2402.09253 | A− (arXiv v2) | arXiv, Crossref, OpenAlex |
| yin2022rate | Yin, Clerckx, "Rate-splitting multiple access for dual-functional radar-communication satellite systems", IEEE WCNC 2022 | doi 10.1109/WCNC51071.2022.9771644; arXiv 2203.14067 | A− (arXiv v1, most of the paper) | arXiv, Crossref |
| yin2022interplay | Yin, Mao, Dizdar, Clerckx, "Rate-splitting multiple access for 6G — Part II: interplay with ISAC", IEEE Commun. Lett. 26(10), 2022 | doi 10.1109/LCOMM.2022.3192032; arXiv 2205.02462 | B+ (arXiv v1) | arXiv, Crossref, OpenAlex |
| yin2024integrated | Yin, Liu, Bhavani Shankar, Alaee-Kerahroodi, Clerckx, "ISAC enabled LEO satellite systems", IEEE Network 38(6), 2024 | doi 10.1109/MNET.2024.3371172; arXiv 2304.00941 | A− (arXiv v2) | arXiv, Crossref, OpenAlex |
| park2025bistatic | Park, Seong, Mao, Shin, Ottersten (journal author list, Crossref; arXiv v1 lists Park, Seong, Ryu, Mao, Shin), "A bistatic ISAC framework for LEO satellite systems: a rate-splitting approach", IEEE TAES 61(6), 2025 | doi 10.1109/TAES.2025.3603500; arXiv 2407.08923 | A− (arXiv v1) | arXiv, Crossref, OpenAlex |
| yang2026robust | Yang, Chen, Wang, "Robust design of ISAC in LEO satellite systems", IEEE IoT J. 13(13), 2026 | doi 10.1109/JIOT.2026.3687912; arXiv 2607.12337 | A− (arXiv v1) | arXiv, Crossref, OpenAlex |
| wang2025multiple | Wang, Chen, Qi, Li, Gerstacker, "Multiple-satellite cooperative information communication and location sensing in LEO satellite constellations", IEEE TWC 24(4), 2025 | doi 10.1109/TWC.2025.3530083; arXiv 2501.07220 | B+ (arXiv v1) | arXiv, Crossref, OpenAlex |
| xu2026integrated | Xu, Chen, Ying, Zhang, "Integrated communication and remote sensing in LEO satellite systems: protocol, architecture, and prototype", IEEE TWC 25, 2026 (online 2025) | doi 10.1109/TWC.2025.3591886; arXiv 2508.10317 | A− (arXiv v1) | arXiv, Crossref, OpenAlex |
| dong2026performance | Dong, Akan, "Performance limits of hardware-constrained THz inter-satellite MIMO-ISAC systems", IEEE Trans. Commun. 74, 2026 | doi 10.1109/TCOMM.2026.3686700; arXiv 2512.13652 | A− (arXiv v1) | arXiv, Crossref, OpenAlex |
| dong2025fundamental | Dong, Akan, "Fundamental limits of THz inter-satellite ISAC under hardware impairments", arXiv, 2025 | arXiv 2509.15902 | A− (arXiv v1) | arXiv, OpenAlex |
| dong2025cooperative | Dong, Wang, Cai, Akan, "Fundamental limits of cooperative ISAC over LEO THz satellite channels", arXiv, 2025 | arXiv 2510.19007 | B+ (arXiv v1) | arXiv |
| sheemar2026fundamental | Sheemar, Iacovelli, Querol, Chatzinotas, "Fundamental limits and joint design for monostatic joint communications and sensing in LEO satellites", arXiv, 2026 | arXiv 2611.01164 | A− (arXiv v1) | arXiv, OpenAlex |
| kim2026cooperative | Kim, Jo, Jeon, Jeon, Shin, Poor, "Cooperative multi-satellite ISAC networks: centralized versus distributed sensing", IEEE TWC 25, 2026 | doi 10.1109/TWC.2026.3730049; arXiv 2603.07622 | B+ (arXiv v2) | arXiv, Crossref, OpenAlex |
| zhang2025joint | Zhang, Liu, "Joint beamforming and position design for movable antenna assisted LEO ISAC systems", arXiv, 2025 | arXiv 2511.03984 | B+ (arXiv v1) | arXiv, OpenAlex |
| thu2026energy | Thu, Duc, Duc, Quan, Chien, Le, "Energy efficiency maximization for ISAC in satellite-UAV MIMO systems", IEEE INFOCOM 2026 | doi 10.1109/INFOCOM59046.2026.11571445; arXiv 2603.01717 | B+ (arXiv v1) | arXiv, Crossref, OpenAlex |
| jee2026integrated | Jee, Andrews, "Integrated coexistence for satellite-terrestrial networks: cooperative strategy and beamforming design for multistatic ISAC", IEEE TVT, 2026 (early access) | doi 10.1109/TVT.2026.3735189; arXiv 2511.15947 | B+ (arXiv v1) | arXiv, Crossref, OpenAlex |
| xiong2026joint | Xiong, Chen, Ying, "Joint communication and sensing design for integrated satellite–terrestrial maritime systems", IEEE IoT J. 13(15), 2026 | doi 10.1109/JIOT.2026.3695897; arXiv 2607.11164 | B+ (arXiv v1) | arXiv, Crossref, OpenAlex |
| khan2026performance | Khan, Sheemar, Adil, Chatzinotas, "Performance analysis of RSMA-enabled bistatic ISAC in LEO networks with holographic apertures and fluid-antenna users", arXiv, 2026 | arXiv 2609.08006 | B+ (arXiv v1) | arXiv, OpenAlex |
| costa2025refined | Costa, Abrão, "Refined metrics, sensing limits, and resource allocation in OTFS-RSMA LEO ISAC", arXiv, 2025 | arXiv 2506.02624 | B+ (arXiv v1) | arXiv |
| lee2026imaging | Lee, Han, "Imaging-communication trade-off in VLEO ISAC-SAR using CP-OFDM", arXiv, 2026 | arXiv 2609.18301 | B+ (arXiv v2) | arXiv, OpenAlex |
| zhang2026leo | Zhang, Gang, Mao, Liu, Hua, Wu, "LEO satellite-enabled ISAC: bistatic framework and beamforming design", IEEE TVT 75(9), 2026 | doi 10.1109/TVT.2026.3686270 | B | Crossref, OpenAlex |
| liu2025hybrid | Liu, Wang, Du, Geng, Zhao, "Hybrid precoding design for RSMA-enabled LEO–ISAC satellite system in PIoT", IEEE TVT 74(10), 2025 | doi 10.1109/TVT.2025.3567281 | B | Crossref, OpenAlex |
| huang2024secure | Huang, Gong, Li, Zhang, Pham, "Secure precoding for satellite NOMA-aided ISAC", IEEE IoT J. 11(18), 2024 | doi 10.1109/JIOT.2024.3370831 | B | Crossref, OpenAlex |
| zhang2026secure | Zhang, Ni, Yang, Miao, Wang, Pan, An, Niyato, "Secure multi-satellite collaborations with ISAC", IEEE TWC 25, 2026 | doi 10.1109/TWC.2026.3661101 | B | Crossref, OpenAlex |
| qu2026joint | Qu, Zhao, "Joint secure beamforming and sensing strategy for ISAC-enabled LEO satellite system", Digital Commun. Netw. 12(8), 2026 | doi 10.1016/j.dcan.2026.04.007 | B | Crossref, OpenAlex |
| su2026robust | Su, Wei, Jing, Shi, Yuan, Zhang, Chan, "Robust secure ISAC beamforming for integrated HAPS-LEO maritime networks", IEEE TMC 25(11), 2026 | doi 10.1109/TMC.2026.3716590 | B | Crossref, OpenAlex |
| jiang2026stacked | Jiang, Yuan, Zhang, An, Huang, Yuen, "Stacked intelligent metasurface-enabled satellite ISAC systems", IEEE WCL 15, 2026 (online 2025) | doi 10.1109/LWC.2025.3639287 | B | Crossref, OpenAlex |
| samir2026manifold | Samir, Ibrahim, Ismail, Elsayed, "Manifold-based robust beamforming design for RIS-assisted LEO satellite in SAGIN-ISAC systems", IEEE OJ-COMS 7, 2026 | doi 10.1109/OJCOMS.2026.3732604 | B | Crossref, OpenAlex |
| kim2026joint | Kim, Choi, "Joint beamforming and space-time filtering for cell-free LEO satellite ISAC networks with non-uniform ISAC demands", IEEE ICC Workshops 2026 | doi 10.1109/ICCWorkshops63917.2026.11586577 | B | Crossref, OpenAlex |
| zhang2026distributed | Zhang, Soualle, Keskin, Liu, Wu, del Peral-Rosado, Bhavani Shankar, Seco-Granados, et al., "Distributed integrated sensing, localization, and communications over LEO satellite constellations", IEEE Wireless Commun. 33(3), 2026 | doi 10.1109/MWC.2026.3653839; arXiv 2508.11029 | B+ (arXiv v2) | arXiv, Crossref, OpenAlex |

### 2.2 Surveys of satellite ISAC

| Key | Citation | Identifier | Read | Verified by |
|---|---|---|---|---|
| sheemar2025joint | Sheemar, Querol, Khan, Thiruvasagam, Solanki, Edjekouane, Gonzalez-Garrido, Al-Ansi, Garcia, Chatzinotas, "Joint communications, sensing, and positioning in 6G multi-functional satellite systems: survey and open challenges", arXiv, 2025 | arXiv 2509.25937 | B+ (arXiv v2, 30 pages) | arXiv |
| sheemar2025usecases | Sheemar, Thiruvasagam, Khan, Solanki, Alexandropoulos, Querol, Plachy, Holschke, Chatzinotas, "Joint communications and sensing for 6G satellite networks: use cases and challenges", arXiv, 2025 | arXiv 2501.05243 | B+ (arXiv v2) | arXiv |
| gu2024isac | Gu, Xu, Feng, Ouyang, Du, Tian, Lei, "ISAC towards 6G satellite–terrestrial communications: principles, status, and prospects", Electronics 13(7), 2024 | doi 10.3390/electronics13071369 | B | Crossref, OpenAlex |

(you2024ubiquitous and yin2024integrated in 2.1 are also overview articles.)

### 2.3 Adjacent, communication-only or non-satellite (cross-references to other clusters)

| Key | Citation | Identifier | Read | Verified by |
|---|---|---|---|---|
| you2022massive | You, Qiang, Li, Tsinos, Wang, Gao, Ottersten, "Massive MIMO hybrid precoding for LEO satellite communications with twin-resolution phase shifters and nonlinear power amplifiers", IEEE Trans. Commun. 70(8), 2022 | doi 10.1109/TCOMM.2022.3182757; arXiv 2206.04250 | A− (arXiv v1) | arXiv, Crossref, OpenAlex |
| xiao2024distortion | Xiao, You, Wang, Gao, "Distortion-aware beamforming design for multi-beam satellite communications with nonlinear power amplifiers", Sci. China Inf. Sci. 67(6), 2024 | doi 10.1007/s11432-023-3969-4 | C | Crossref, OpenAlex |
| tsinos2020constant | Tsinos, Arora, Ottersten, "Constant-envelope precoding for satellite systems", IEEE ICASSP 2020 | doi 10.1109/ICASSP40776.2020.9053717 | B (OpenAlex abstract) | Crossref, OpenAlex |
| lin2024broadened | Lin, Wu, Su, "Broadened-beam uniform rectangular array coefficient design in LEO SatComs under quality of service and constant modulus constraints", arXiv, 2024 | arXiv 2403.07435 | B | arXiv |
| papanikolaou2026joint | Papanikolaou, Bozanis, Tegos, Masouros, Karagiannidis, "Joint probabilistic shaping and symbol-level precoding for covert LEO satellite downlinks", arXiv, 2026 | arXiv 2610.24800 | B+ (arXiv v1) | arXiv, OpenAlex |
| dong2026distortion | Dong, Akan, "Distortion is not noise: on the limits of the kappa model for monostatic ISAC", IEEE WCL 15, 2026 | doi 10.1109/LWC.2026.3697114; arXiv 2603.10958 (found in the verification pass) | B+ (arXiv v1, 5 pages) | arXiv, Crossref, OpenAlex |
| qureshi2026physics | Qureshi, Adam, Ha, Ntontin, Chatzinotas, "Physics-driven framework for QoS-constrained satellite system with non-linear PA distortion", arXiv, 2026 | arXiv 2610.26153 | B+ (arXiv v1, 6 pages) | arXiv |
| liu2020optimal | Liu, Feng, Chen, Wang, Ge, "Optimal beamforming for hybrid satellite terrestrial networks with nonlinear PA and imperfect CSIT", IEEE WCL 9(3), 2020 | doi 10.1109/LWC.2019.2952124; arXiv 1905.01654 | B+ (arXiv v4) | arXiv (record carries the DOI), Crossref |
| spano2019per | Spano, Chatzinotas, Andrenacci, Krause, Ottersten, "Per-antenna power minimization in symbol-level precoding for the multibeam satellite downlink", Int. J. Satell. Commun. Netw. 37(1), 2019 (online 2018) | doi 10.1002/sat.1244 | C | Crossref |

## 3. Per-work notes

Quotes are verbatim from the stated version. PDF text extraction breaks ligatures and inserts stray spaces
("efﬁ ciency", "re ducing"); these were repaired, nothing else was changed. "p." is the PDF page of the arXiv
version.

### 3.1 The closest works

**you2022beam (A−; read: Sec. I, Sec. II complete including problem P1, Table I; Sec. III–IV not read).**
Model: one LEO satellite, uniform planar array, hybrid analog/digital precoder with `M_t` RF chains, OFDM, K
single-antenna users, `P_r` targets, statistical channel knowledge, beam squint across subcarriers.
Constraints: total power, eq. (25b), `sum_k sum_m ||W_RF[m] w_BB,k[m]||^2 <= P`; unit-modulus analog precoder
entries, eq. (26)–(27) (phase shifters, a constraint on the analog network, not on the signal envelope).
Amplifier: a constant efficiency only. p. 5: "where 1/ξ is the efficiency of the power amplifier"; Table I,
p. 11: efficiency 0.5. Sensing metric: beampattern matching to a block-diagonal radar precoder,
eq. (25d), `||W_RF W_BB − B_ss U||_F^2 <= ε`; a detection probability is defined in eq. (23). Objective:
communication energy efficiency. Method: an equivalent fully digital problem, then the hybrid precoders (Sec. III–IV,
not read).
Scenario (Table I): 20 GHz, 1000 km, bandwidth up to 800 MHz, `N_t` = 400 to 2304, 16 RF chains, K = 16,
4 targets. p. 2: "To the authors' best knowledge, this is the first work that investigates the adoption of ISAC
in satellite systems." RQ1: no. RQ2: no. RQ3: no.

**liu2024rate (A−; read: abstract, parts of Sec. I, Sec. II quantisation model (p. 5 read in full as a page
image), Sec. III metrics and problem (25), start of Sec. V; Sec. IV not read).**
Model: LEO satellite with `N_t` feeds (multibeam Bessel beam-gain channel with rain fading, uniform linear array
for sensing), K users, one target, rate splitting with a common stream and an optional radar sequence.
Hardware: low-resolution DACs through the additive quantisation noise model. p. 4–5: "The quantization is a
non-linear mapping, thus the additive quantization noise model (AQNM) [17], [38], [39] is adopted to approximate
the quantization to a linear form." Eq. (8)–(11): `x_q = Δ x + ε`, `δ_m = 1 − (π√3/2) 2^{−2 b_m}`,
`Σ = Δ (I − Δ) E[x x^H]` (as printed), sensing covariance `R_q = Δ P P^H Δ^H`. The quantisation noise enters the
user SINR as `h_k^H Σ h_k`, eq. (15), and the echo as an extra term, eq. (14). Amplifier: constant efficiency,
p. 6: "where κ is the power amplifier (PA) efficiency". Power constraint: total, p. 6: "Constraint (25b) limits
the total transmit power of the ISAC satellite." Sensing metric: Cramér–Rao bound of the angle of arrival,
constraint (25f). Objective: max-min user energy efficiency. Method: semidefinite formulation, successive convex
approximation, Dinkelbach. Scenario: p. 10: "the LEO satellite is equipped N_t = 4 transmit antennas and
N_r = 4 receive antennas", K = 5. RQ1: no. RQ2: partly, in structure only (a per-chain memoryless non-linearity
linearised into gain plus uncorrelated noise, but for converters, with a spatially unstructured noise covariance,
and with no back-off). RQ3: no.

**yin2022rate (A−; read: abstract, Sec. II in full, Sec. III formulation, Sec. IV through Fig. 3; the convex
reformulation steps (18)–(34) were skimmed).**
Model: p. 2: "We consider a downlink bistatic DFRC satellite system"; LEO transmitter with `N_t` feeds; the radar
receiver with `N_r` antennas "is assumed to be mounted on a buoy or on a balloon". Power constraint: per feed,
with equality. p. 2: "Due to the lack of flexibility in sharing energy resources amongst satellite feeds, we
consider a per-feed available power constraint", `diag(P P^H) = (P_t / N_t) 1`, constraint (17b). Sensing metric:
trace of the Cramér–Rao bound matrix of the two target angles, eq. (10)–(16), written in `R_X = P P^H`.
Method: semidefinite relaxation with a rank penalty and successive convex approximation. Scenario (Table I and
Sec. IV): 20 GHz, 1000 km, 25 MHz, `N_t = K = 9` (single feed per beam, uniform circular array), `N_r` = 10,
`P_t` = 30 dBm, L = 256. Result: RSMA gives a lower bound than SDMA at the same rate threshold; no comparison with a
total-power constraint anywhere in the paper (keyword scan: no occurrence of "total power" or "sum power" as a
benchmark). RQ1: partly (the constraint is imposed; its cost is not measured; nine feeds, not an element-level
direct-radiating array). RQ2: no. RQ3: no.

**yin2022interplay (B+).** Letter with a terrestrial and a satellite example of the same design. Unlike
yin2022rate, the model is not bistatic: p. 1, "the antenna array is shared by a co-located monostatic
multiple-input multiple-output (MIMO) radar system and a communication system". The satellite example (p. 4) is
a single-feed-per-beam LEO satellite with "K = ρN_t = 16" users and ρ = 2, i.e. 8 feeds. p. 3: "The
constraint (14) ensures the transmit power of each antenna to be the same, which is commonly used for MIMO radar
to avoid saturation of transmit power amplifiers in practical systems." This is the only place found in the
cluster where an imposed per-antenna constraint is motivated by amplifier saturation. (dong2026performance,
p. 1, names a "Per-PA Power Constraint (PAPC)" in its argument for constant envelope, see below.) RQ1: partly,
as above.

**dong2026performance (A−; read: abstract, Sec. I, Sec. II-A to II-C (through the distortion budget), the start
of Sec. III-A, the scaling paragraph of Sec. III-A, Table I, the "Directional Distortion" remark in Sec. IV-C,
Sec. V; the sensing bounds of Sec. III-B and most of Sec. IV were not read).**
Model: THz link between two LEO satellites, uniform linear arrays at both ends, rank-one line-of-sight channel,
one stream, phase-only precoding; sensing of range and Doppler of the link or of debris in the beam. Not a
multi-user downlink. Hardware: p. 1: "These constraints impose a "Constant Envelope (CE) Firewall," mandating High
Power Amplifiers (HPAs) to operate near saturation to maximize DC-to-RF conversion efficiency [8]. Consequently,
conventional linear MIMO precoding schemes, such as Singular Value Decomposition (SVD) or Zero-Forcing (ZF),
become practically infeasible due to their inherently high Peak-to-Average Power Ratio (PAPR) [9]." The amplifier
The introduction continues, p. 1: "Under the stringent Per-PA Power Constraint (PAPC) [10], high PAPR signals
necessitate large Input Back-Off (IBO), resulting in either unacceptable power efficiency degradation [11], [12]
or severe signal distortion when IBO is reduced [13]." This is the trade-off of RQ3 stated in words; the paper
does not evaluate it. The amplifier
is not modelled by a characteristic: its distortion is one number in a sum, eq. (10),
`Γ_eff,total = Γ_PA + Γ_ADC + Γ_IQ + Γ_LO`; p. 4: "Γ_PA: PA nonlinearity (EVM floor), typically −30 to −20 dB for
class-AB amplifiers at mmWave frequencies under CE operation." (Table I, p. 8, uses −8 dB for the low-cost
tier and −22 dB with predistortion.) The Bussgang decomposition is applied to the
residual phase noise (Sec. III-A, eq. (18) onwards), not to an amplifier curve. Constant-envelope transmit
vector, p. 5: `x = sqrt(P_tx/N_t) [e^{jθ_1}, ..., e^{jθ_Nt}]^T`; "demonstrating that the CE loss vanishes
asymptotically for large arrays" (eq. (17), single beam). Spatial behaviour of the distortion, p. 9: "A memoryless
PA nonlinearity produces distortion d_n = g(|x_n|)x_n ∝ x_n, implying that the distortion vector d is proportional
to the beamforming vector a_t." Results: a rate ceiling set by `Γ_eff` (about 7.4 bit/s/Hz with predistortion,
2.8 without, Table I), sensing bounds, a pilot-overhead threshold. No optimisation of a precoder, no back-off
variable, no comparison of constant envelope against backed-off linear precoding, no per-element saturation power.
RQ1: no (per-amplifier power is fixed by the constant-envelope premise). RQ2: partly (states that distortion is
radiated along the beam for one beam with identical amplifiers; scalar model; not a design). RQ3: no (constant
envelope is the premise, the alternative is dismissed by argument, not evaluated).

**dong2025fundamental (A−; read: abstract, the amplifier and Bussgang part of Sec. II on p. 3–4, the keyword
contexts on p. 5–7).** Single-aperture THz inter-satellite link (one directive antenna per end, 0.5 m to 1.2 m in the text; the
words "array" and "MIMO" occur only in the reference list). p. 3: "The
PA nonlinearity follows the Saleh model [22]"; a Bussgang gain is stated for a soft limiter with Gaussian input
(Proposition 1). The input back-off is defined as `κ = P_in / A_sat^2` (p. 3 and p. 7), the inverse of the
convention in FORMULATION 3.1. p. 7: "This analysis treats Γeff as constant, which holds when the PA operates with
controlled input back-off avoiding deep saturation." Abstract: "Power Amplifier (PA) nonlinearity emerges as the
dominant performance bottleneck, exceeding other impairments by one to two orders of magnitude." RQ2: partly
(scalar Bussgang model, no array, no spatial analysis). RQ1, RQ3: no.

**sheemar2026fundamental (A−; read: abstract, Sec. I, Sec. II-A to II-C, the constraint set of problem (31),
Sec. VI-A and Table II; Sec. III–V not read).**
Model: one LEO satellite at 300 km, full duplex, `N_t` transmit and `N_r` receive ports of a sub-arrayed panel,
K users, Q monostatic targets, single-carrier with root-raised-cosine pulse; `x[n] = sum_k w_k s_k[n] + v[n]`,
`R_x = sum_k w_k w_k^H + R_s` (eq. (1)–(2)), the same structure as FORMULATION Sec. 3 with dedicated sensing
streams. Power constraint: total, eq. (31b), `tr(R_x) <= P_max`. Amplifier: not modelled; p. 2: "A single-carrier
waveform is shared by the communication and sensing functions; it is preferred for its low peak-to-average power
ratio at the power-limited satellite amplifier and because the delay separation is explicit at the symbol rate."
Amplifier distortion appears only inside a white self-interference floor proportional to `tr(R_x)`; p. 3–4: "What
limits the cancellation is the part of the SI that no linear canceller over D_SI can reconstruct: transmitter
noise, power-amplifier distortion, phase noise, and coupling drift between estimation and use [16]." Sensing
metric: radar SINR after range compression. Method: alternating optimisation with closed-form blocks over
beamformers, sensing covariance, combiners and cancellers. Monostatic feasibility numbers (abstract and Table II):
self-interference "80–100 dB stronger than the ground echo"; 20 GHz, 43 dBm, ports of 25 dBi at 7λ spacing,
N = 8 or 16, target cross-section 40 dBsm, 5 ms integration (10^5 symbols) give a sensing SNR of 3.1 or 9.2 dB.
RQ1: no. RQ2: no (the distortion is a white floor, not radiated through the array). RQ3: no.

**park2025bistatic (A−; read: abstract, the bound derivation and problem (27) on p. 15–16, parts of the results
on p. 28–31).** One LEO satellite transmits, a separate radar receiver observes the echo; rate splitting.
Power constraint: total, eq. (27e), `tr(P P^H) <= P_t`. Sensing metric: bounds of the two arrival angles,
eq. (26), `CRB_θ = Q ||ḃ_φ||^2 / ||P^H a_tar||^2`. p. 16: "the denominator of (26) represents the beamforming gain
corresponding to the radar target. Thus, constraining the CRB of the AOA is equivalent to ensuring that a certain
amount of power is directed toward the radar target." No hardware constraint (keyword scan: none of the terms).
RQ1–RQ3: no. Relevance: it proves that for a bistatic receiver the transmit side enters the angle bound only
through the illumination gain (Sec. 4.2 below).

**yang2026robust (A−; read: abstract, contributions, problem (26) and its relaxation (31)–(32), the penalty step;
the derivations were not read).** One LEO satellite with K antennas, N users, a sensing area split into blocks,
monostatic echo with an MMSE receive beamformer. Abstract: "a novel robust beamforming design algorithm is
developed with the goal of minimizing total transmit power while satisfying the mean squared error (MSE)
requirements for sensing and signal-to-interference-plus-noise ratio (SINR) requirements for communication in
presence of channel phase uncertainty". Objective `min sum tr(B_n)` (total power); constraints: sensing MSE,
SINR outage probability. Method: semidefinite relaxation, a rank-one penalty, iteration. Hardware: none
("quantization" occurs only as a cause of channel estimation error). RQ1–RQ3: no.

**xu2026integrated (A−; read: abstract, keyword contexts on p. 7 and p. 9–11).** Waveform, protocol and receiver
processing for communication plus synthetic-aperture imaging with ODDM, and a software-defined-radio prototype.
No precoder optimisation. The amplifier appears as an argument for low-PAPR pilots; p. 10: "the high PAPR signal
structure will inevitably degrading the performance of the power amplifier" [sic]. Constant-modulus Zadoff–Chu
pilots are chosen for that reason (p. 7). RQ1–RQ3: no. It is evidence that the amplifier is treated as a waveform
PAPR concern, not as an array design constraint.

### 3.2 Other satellite ISAC designs (constraint set checked)

| Key | System | Power constraint | Hardware modelled | Sensing metric | Method (from abstract unless noted) | RQ1 / RQ2 / RQ3 |
|---|---|---|---|---|---|---|
| you2024integrated (B+) | massive MIMO LEO, hybrid precoder, communication plus user localisation, statistical CSI | total, eq. (15b) | analog precoder restricted to a fully or partially connected set, eq. (15c); no amplifier term at all (no occurrence of "amplifier" in the body) | squared position error bound | WMMSE, MM, ADMM (scan) | no / no / no |
| wang2025multiple (B+) | several LEO satellites, 4×4 planar arrays, cooperative | per satellite total, eq. (33b) `<= P_k^max`, 30 dBm | none | trace of location CRB | DC programming, successive convex approximation | no / no / no |
| kim2026cooperative (B+) | several satellites, planar arrays, sensing through gateways | per satellite, power allocation between closed-form beams | hybrid: `U_i + 1` RF chains with phase shifters (p. 5) | position CRLB | closed-form beams plus power allocation | no / no / no |
| zhang2025joint (B+) | LEO with movable antennas | total, eq. (26b) `Tr{W_c + R_s} <= P_max`, 20 dBW | antenna position limits | squared position error bound | semidefinite relaxation, alternating optimisation | no / no / no |
| thu2026energy (B+) | LEO satellite plus UAV, planar arrays | per platform maximum power | none | beampattern gain constraints | abstract: non-convex energy-efficiency problem | no / no / no |
| jee2026integrated (B+) | terrestrial multistatic ISAC sharing spectrum with LEO | sum over spot beams and per spot beam (p. 6, p. 8) | none | sensing SCNR | WMMSE | no / no / no |
| xiong2026joint (B+) | terrestrial base station plus LEO, maritime users | per node maximum power | none | localisation accuracy | not read | no / no / no |
| khan2026performance (B+) | LEO with reconfigurable holographic surface, bistatic, RSMA | total nominal budget (p. 4) | amplitude-constrained holographic surface | average bistatic sensing SNR | performance analysis | no / no / no |
| costa2025refined (B+) | OTFS-RSMA LEO ISAC | total, eq. (17f) | none found | CRB | genetic algorithm | no / no / no |
| lee2026imaging (B+) | VLEO imaging with CP-OFDM | not a precoder design | none found | effective noise-equivalent sigma zero | analysis | no / no / no |
| dong2025cooperative (B+) | THz LEO constellation, cooperative sensing | not a precoder design | scalar `Γ_eff` ("PA nonlinearity, I/Q imbalance, and DAC quantization are captured by an effective" factor, p. 3) | network CRLB | analysis | no / scalar only / no |
| zhang2026leo (B) | LEO transmitter, ground gateway receives echoes | not stated in abstract | hybrid beamformer with "the unit-modulus constraint" | CRB of two-dimensional angle of arrival | penalty dual decomposition; semidefinite relaxation | unknown / no / no |
| liu2025hybrid (B) | RSMA LEO ISAC, partially connected hybrid precoder, separate assisting receiver | not stated in abstract | hybrid structure | CRB | penalty dual decomposition, WMMSE | unknown / no / no |
| huang2024secure (B) | LEO, NOMA, eavesdropper | not stated in abstract | none stated | "ensuring the sensing performance" | SCA, semidefinite relaxation | unknown / no / no |
| zhang2026secure (B) | several LEO satellites, secrecy | not stated | none stated | target sensing SNR | particle swarm plus beamforming iterations | unknown / no / no |
| qu2026joint (B) | LEO, targets as eavesdroppers, artificial noise | not stated | none stated | CRB of eavesdropper estimate | weighted optimisation | unknown / no / no |
| su2026robust (B) | HAPS and LEO, maritime, clutter | not stated | none stated | Bayesian CRB | alternating optimisation | unknown / no / no |
| jiang2026stacked (B) | satellite with stacked metasurface, wave-domain precoding | not stated | metasurface phases | sensing constraint | gradient ascent with penalty | unknown / no / no |
| samir2026manifold (B) | LEO plus RIS on HAPs, separate radar receiver | "radar and communication power constraints" | none stated | radar SINR | Riemannian manifold optimisation | unknown / no / no |
| kim2026joint (B) | cell-free LEO, dedicated sensing satellite | not stated | none stated | demand matching | joint beamforming and space-time filter | unknown / no / no |
| zhang2026distributed (B+) | magazine article on distributed LEO sensing, localisation, communication | — | — | — | overview | no / no / no |

"unknown" for RQ1 means the abstract does not state the power constraint and the full text was not reachable.

### 3.3 Overview articles and surveys

- **you2024ubiquitous (A−; read: challenges and key technologies, p. 3–4).** p. 3: "the power consumption and
  hardware complexity should be given more consideration in massive MIMO LEO satellite ISAC systems". The remedy
  proposed is hybrid beamforming and software-defined payloads; amplifier non-linearity is not named.
- **yin2024integrated (A−; read: open-issues part, p. 6–7).** p. 6: "The LEO satellites are normally power limited,
  thus their power needs to be used with high efficiency." Remedies named: hybrid beamforming and low-resolution
  components. Amplifier back-off is not named.
- **sheemar2025joint (B+; 30 pages; hits read on p. 14 and in the challenge tables).** Names the problem and stops
  there. p. 14: "In the satellite context the waveform must also cope with Doppler dynamics, long propagation delay,
  atmospheric effects, beam squint, nonlinear high-power amplifiers, and limited onboard processing." The keyword
  scan found no occurrence of per-antenna, per-element, constant envelope, back-off or Bussgang.
- **sheemar2025usecases (B+)** and **gu2024isac (B)**: use cases and architecture; no transmit-design results on
  the constraints of RQ1–RQ3 in the scanned text or abstract.

### 3.4 Adjacent works found by the searches (owned by other clusters)

- **you2022massive (A−; read: Sec. I contributions, Sec. II-B end, II-C, II-D, II-E in full, the simulation
  parameters on p. 10).** Communication-only LEO massive MIMO downlink with hybrid precoding and non-linear
  amplifiers. p. 2: "Hence, the design of the hybrid precoding scheme should take the distortion brought by the
  nonlinear PAs (NPAs) into account." Memoryless odd polynomial, truncated to third order, identical amplifiers;
  eq. (10) and (11) give the linear gain and the distortion covariance (Sec. 4.4 below); eq. (17) is a SINDR with
  `h_k^H D h_k` in the denominator; eq. (12) is the amplifier power consumption. p. 10: "The maximum output power
  and efficiency of the NPAs are set as P_max = 6 dBm and ξ_max = 0.3." The constraint is on the *total* amplifier
  power consumption, eq. (19b), `P_PA(V, W) <= P` with `P_PA = sum_n P_n`; `P_max` enters only the consumption
  model (12). There is no per-element limit, no saturating characteristic, no back-off variable and no sensing. This is the direct communication-side
  predecessor of design D3. The same group's ISAC papers (you2022beam, you2024integrated) do not carry the
  amplifier model over.
- **xiao2024distortion (C).** Title only: distortion-aware beamforming for multibeam satellite communications with
  non-linear amplifiers. Not reachable (no abstract in OpenAlex or Crossref, no arXiv version found). The title
  shows that "distortion-aware beamforming for satellites with non-linear amplifiers" is a taken phrase.
- **tsinos2020constant (B, OpenAlex abstract; upgraded from C in the verification pass).** Abstract: "the
  signals of the antennas are designed to be of constant amplitude, improving the robustness of the latter to the
  nonlinear distortions on satellite systems, introduced by the employed on-board
  Traveling-Wave-Tube-Amplifiers." Forward link of a multibeam broadband satellite; the gateway signals are
  designed, with a fixed or a jointly designed on-board beamformer. Communication-only; no sensing; no comparison
  with backed-off linear precoding is mentioned in the abstract. Cited by Dong and Akan (dong2026performance) as
  reference [16] for the single-stream constant-envelope architecture.
- **lin2024broadened (B).** Abstract: "constant modulus constraints (CMCs) favored for maximizing power amplifier
  (PA) efficiency"; beam broadening for LEO, communication-only.
- **papanikolaou2026joint (B+).** Symbol-level precoding for LEO downlinks with, p. 4, "a peak limit P^pk_n per RF
  chain, which reflects amplifier saturation"; covert communication, no sensing. p. 2: "SLP has been applied to
  satellite downlinks under per-antenna power constraints [22]". Its reference [22] is spano2019per.
- **spano2019per (C).** Seen in that reference list; existence, title, authors and venue confirmed through
  Crossref in the verification pass (doi 10.1002/sat.1244). Not read. Per-antenna symbol-level precoding for the
  multibeam satellite downlink, communication-only by its title.
- **qureshi2026physics (B+, arXiv v1; added in the verification pass; read: abstract, Sec. I-B, the amplifier
  model on p. 2).** Communication-only LEO downlink (index terms: "Low Earth Orbit (LEO) satellite, Nonlinear
  Power Amplifier (PA)"). p. 2: "each antenna has an associated PA"; modified Rapp AM/AM and AM/PM with smoothness
  S = 2 and output saturation power `p_sat`, eq. (3); complex Itô–Hermite expansion for Gaussian inputs, Bussgang
  gain as the first coefficient, eq. (6), and the distortion covariance as a series in
  `r_kk' |r_kk'|^{n−1}`, eq. (8). p. 1: "we minimize nonlinear PA power consumption with a per-user QoS constraint
  that models nonlinear distortion, called SINDR, with a per-antenna cap as well." Method: a graph neural network
  trained through the differentiable amplifier model, then an SINDR tracking algorithm; benchmark is successive
  convex approximation. No sensing (no occurrence of sensing, radar or ISAC). This is the amplifier model and the
  covariance series of FORMULATION (v0.2 Sec. 3.3) in a satellite communication design; FORMULATION v0.2 Sec. 9
  already lists it. Details of the problem and of the results were not read.
- **liu2020optimal (B+, arXiv v4; added in the verification pass; read: abstract, start of Sec. II).** Spectrum
  sharing between a satellite and a terrestrial network. Abstract: "Based on the Saleh model of PA nonlinearity and
  the large-scale multi-beam satellite channel parameters, we formulate a beamforming optimization problem to
  maximize the achievable rate of the satellite system while ensuring that the inter-satellite-terrestrial
  interference is below a given threshold." One satellite user, satellite with M antennas, one symbol stream;
  communication-only. An early satellite beamforming design with a non-linear amplifier model; no Bussgang
  decomposition (keyword scan), no sensing.
- **dong2026distortion (B+, arXiv v1 2603.10958, found in the verification pass; read: abstract, Sec. II
  model on p. 1, conclusion).** Journal abstract (OpenAlex): "the transmitter can monitor its own distorted
  waveform for sensing, whereas the remote communication receiver cannot." This is the idea behind the option
  `R = R_y` in metric S1 of FORMULATION 3.4. Model, p. 1: a monostatic OFDM link; "The transmitter communicates
  with a single-antenna user and senses a point target"; "We adopt the Rapp model [11]"; "The input back-off is
  IBO = 10 log10(A_sat^2 / P_X) dB" (the same direction as FORMULATION). The paper is not specific to satellites
  or to terrestrial systems (neither word occurs outside the references), and it has no array: p. 5, "Extension
  to MIMO, memory PA effects, I/Q imbalance, and multi-target scenarios is left for future work." Results are
  amplifier-aware and phase-noise-aware Cramér–Rao bounds; e.g. p. 2, for Rapp p = 3 and 16-QAM the sensing
  degradation "remains below 1.1 dB for IBO ≥ 3 dB". The option must cite it; the array (spatial) version of the
  idea is not in this paper.

## 4. Equations the thesis needs, in the notation of FORMULATION.md

Notation: `R_x = W W^H`, `p_n = [R_x]_nn`, `a(u)` with unit-modulus entries, `∘` entry-wise product,
`|R|^{∘2}` entry-wise squared modulus.

### 4.1 Constraint sets that the literature uses (the baselines for D0 and D1)

- Total power (you2022beam (25b), liu2024rate (25b), park2025bistatic (27e), sheemar2026fundamental (31b),
  zhang2025joint (26b)): `tr(R_x) <= P`.
- Per feed with equality (yin2022rate (17b), yin2022interplay (14)): `diag(R_x) = (P/N) 1`.
- Per satellite in cooperative designs (wang2025multiple (33b)): `tr(R_x^(k)) <= P_k^max`.

No work in the cluster uses the inequality form `[R_x]_nn <= P/N`, and none reports the same design under both
the total and the per-element constraint.

### 4.2 Bistatic angle bound reduces to metric S1 (park2025bistatic eq. (24)–(26), yin2022rate eq. (12)–(16))

Echo at a separate receive array with steering vector `b`: `z[l] = α b a(u_t)^H y[l] + n[l]`, noise variance
`σ_r^2`, L snapshots, `(1/L) sum_l y y^H -> R`. The receiver estimates its two arrival angles (θ, φ). Then

    F_θθ = (2 L |α|^2 / σ_r^2) (a^H R a) ||ḃ_θ||^2,   F_φφ likewise,   F_θφ = (2 L |α|^2 / σ_r^2) (a^H R a) Re(ḃ_θ^H ḃ_φ),

    CRB_θ = σ_r^2 ||ḃ_φ||^2 / ( 2 L |α|^2 (a^H R a) ( ||ḃ_θ||^2 ||ḃ_φ||^2 − Re(ḃ_θ^H ḃ_φ)^2 ) ).

The transmit design enters only through `G_s = a(u_t)^H R a(u_t)`. In this parametrisation (the unknowns are the
arrival angles at the separate receiver; the departure direction is not differentiated) S1 is the exact
transmit-side figure of merit, not a proxy. It is not general: yin2022rate, also bistatic, takes the target angles
seen from the satellite as the unknowns (the receiver sits below the satellite), and its eq. (15)–(16) keep the
terms `b ȧ^H`, so `ȧ^H R a` and `ȧ^H R ȧ` appear as in the monostatic bound S2.

### 4.3 Quantised transmitter (liu2024rate eq. (8)–(11), (15))

    y = Δ x + ε,   Δ = diag(δ_n),   δ_n = 1 − (π√3/2) 2^{−2 b_n},   C_ε = Δ (I − Δ) R_x   (as printed),

    SINR_k = |h_k^H Δ w_k|^2 / ( sum_{j≠k} |h_k^H Δ w_j|^2 + h_k^H C_ε h_k + σ_k^2 ),   sensing covariance Δ R_x Δ^H.

This is the `y = B x + d` structure of FORMULATION 3.2 with `B = Δ` independent of the drive level. It is the
precedent for two modelling choices of the thesis: distortion counted as noise at the user, and distortion left
out of the sensing covariance (the "does not monitor" branch of S1).

### 4.4 Third-order polynomial amplifier (you2022massive eq. (5)–(14), (17)): the closed-form special case of 3.2

Amplifier `f(x) = β_1 x + β_3 |x|^2 x`, Gaussian input:

    b_n = β_1 + 2 β_3 p_n,                               (their (10):  Ḡ = β_1 I + 2 β_3 diag(U))
    C_d = 2 |β_3|^2 R_x ∘ |R_x|^{∘2},                    (their (11):  D = 2 |β_3|^2 U ∘ U ∘ U^T)
    [R_y]_nn = |β_1|^2 p_n + 4 Re(β_1 β_3^*) p_n^2 + 6 |β_3|^2 p_n^3,          (their (14))
    SINDR_k = |h_k^H B w_k|^2 / ( sum_{j≠k} |h_k^H B w_j|^2 + h_k^H C_d h_k + σ_k^2 ),   (their (17))
    P_DC,n = ( sqrt(P_max) / ξ_max ) sqrt([R_y]_nn),   i.e.  η_n = ξ_max sqrt([R_y]_nn / P_max).   (their (12))

In the expansion of FORMULATION 3.2 this is the series cut after q = 1 with `α_0(p) = (β_1 + 2 β_3 p) sqrt(p)`
and `α_1(p) = −sqrt(2) β_3 p^{3/2}` (derived here from `|x|^2 x = 2 p x − p x L_1^{(1)}(|x|^2/p)`). Checked here by
Monte Carlo (N = 4, three streams, 4·10^5 samples; script `c3lit_tools_L1/chk_poly.py` in the scratchpad):
relative error of `C_d` 1.6 %, of `R_y` 0.3 %, closed form and q = 1 Laguerre term equal to machine precision.
The SINDR of FORMULATION 3.3 is the same expression as their (17). It is not new and must be cited.

### 4.5 Where the distortion goes for line-of-sight beams (derivation in this note from 4.4; attribution of the
general result belongs to the cluster on array non-linearity)

Because the steering vectors have unit-modulus entries, `a(u_i) ∘ a(u_j)^* ∘ a(u_k) = a(u_i − u_j + u_k)`.
For `R_x = sum_i q_i a(u_i) a(u_i)^H` (matched beams with stream powers `q_i`):

    R_x ∘ |R_x|^{∘2} = sum_{i,j,k} q_i q_j q_k a(u_i − u_j + u_k) a(u_i − u_j + u_k)^H.

- One beam: `C_d ∝ a(u_1) a(u_1)^H` at every order (|ρ_mn| = 1). All distortion is radiated in the beam
  direction with full array gain. This is the "directional distortion" of dong2026performance, p. 9.
- Several beams: third-order distortion is radiated towards the beams themselves and towards the intermodulation
  directions `2 u_i − u_j` and `u_i + u_k − u_j`. A sensing direction (or a user) sitting on one of these points
  receives coherent distortion; one off the grid receives only sidelobe-level distortion.

Consequence for RQ2: "where is the distortion radiated" has a closed-form answer for the polynomial model before
any optimisation is run, and the scenario sweep of FORMULATION Sec. 5 must contain geometries on and off the
intermodulation points (e.g. three collinear equispaced directions against a non-collinear triple).

### 4.6 Constant-envelope transmit vector and the scalar ceiling (dong2026performance eq. (17), dong2025fundamental)

    x_n = sqrt(P/N) e^{jθ_n};   single beam, θ_n = arg a_n(u):   |a(u)^H x|^2 = P N   (no loss for one beam);
    C_sat = log2( 1 + e^{−σ_φ^2} / Γ_eff )     (abstract of dong2025fundamental; scalar distortion ratio Γ_eff).

For one line-of-sight beam the constant-envelope constraint costs nothing. The cost appears only when several
beams are superposed, which is the case RQ3 must study. The scalar ceiling is the coarse counterpart of the SINDR
of FORMULATION 3.3: in the thesis the equivalent of `Γ_eff` depends on back-off and geometry.

### 4.7 Monostatic echo link budget for the reality check of FORMULATION 3.4 (sheemar2026fundamental eq. (5), Table II)

    |β|^2 = ψ_p^2 G_e^2 λ^2 / ( (4π)^3 R^4 L_a^2 ),     echo SNR after N_p symbols ≈ N_p σ_rcs |β|^2 (a^H R a) N_r / (k_B T_sys B).

Their numbers: 20 GHz, R = 343.9 km, 43 dBm, port gain 25 dBi, N = 8 or 16, 40 dBsm, 500 K, 20 MBd,
N_p = 10^5, L_a = 2 dB give −55.9 / −52.9 dB per sample and branch and 3.1 / 9.2 dB after processing.
Recomputed here with ψ_p = 1 and all power on the target: −54.3 / −51.3 dB and 4.7 / 10.8 dB (the −54.3 dB was
re-derived by hand in the verification pass). The paper states a straddle loss "of at most about 4 dB and about
1.2 dB on average" (p. 4), which explains 1.2 dB of the constant 1.6 dB difference; the remaining 0.4 dB was
not traced.

## 5. What is done and what is not, relative to RQ1–RQ3

| | Done in satellite ISAC | Done nearby (communication-only satellite, or non-satellite ISAC) | Not found |
|---|---|---|---|
| **RQ1** per-element power | Equal per-feed power imposed as a constraint in a bistatic LEO design with 9 feeds (yin2022rate) and in a co-located monostatic design with a satellite example of 8 feeds (yin2022interplay). Motivation by amplifier saturation stated once (yin2022interplay, p. 3). | Per-antenna constraints in satellite symbol-level precoding exist (spano2019per, title only). A per-antenna cap in a distortion-aware LEO communication design (qureshi2026physics). | Any measurement of the sensing–communication region lost against the total-power design; any element-level direct-radiating array; the inequality form; dependence on angular separation. |
| **RQ2** amplifier non-linearity | Scalar distortion ratio and the statement that single-beam constant-envelope distortion follows the beam (dong2026performance, THz inter-satellite, one stream). Scalar Bussgang gain for a soft limiter (dong2025fundamental, single aperture). Converter quantisation through AQNM (liu2024rate). Amplifier distortion as a white self-interference floor (sheemar2026fundamental). | Distortion-aware hybrid precoding for LEO communication with a third-order polynomial amplifier, closed-form distortion covariance and SINDR (you2022massive). Distortion-aware LEO precoding with a per-antenna modified-Rapp amplifier, Itô–Hermite covariance series and a per-antenna cap (qureshi2026physics, arXiv). Satellite beamforming with a Saleh amplifier model, one user (liu2020optimal). A satellite paper titled "distortion-aware beamforming" (xiao2024distortion, not read). "Distortion known at the monostatic transmitter" (dong2026distortion, single transmit chain, no array). | A satellite ISAC design with a per-element memoryless amplifier; the direction of the radiated distortion relative to users and sensing direction in a multi-user downlink; loss of a distortion-unaware ISAC design; optimal back-off for ISAC; a distortion-aware ISAC design. (The Rapp model with per-element saturation power is not new by itself: qureshi2026physics uses it for communication.) |
| **RQ3** constant envelope | Constant envelope taken as a premise for a single-stream THz link (dong2026performance); constant-modulus pilots for PAPR (xu2026integrated); unit-modulus analog precoders (you2022beam, zhang2026leo), which constrain the phase-shifter network, not the per-element signal envelope. | Constant-envelope precoding for satellite communication, motivated by on-board amplifier non-linearity (tsinos2020constant, abstract only); symbol-level precoding for LEO with per-chain peak limits (papanikolaou2026joint); constant-modulus beam broadening (lin2024broadened). | Any constant-envelope or symbol-level multi-user ISAC design for a satellite; any comparison of constant envelope against backed-off linear precoding under one amplifier model. arXiv query a13 returned zero records. |

Which research question each closest work answers:

| Work | RQ1 | RQ2 | RQ3 |
|---|---|---|---|
| yin2022rate, yin2022interplay | partly: constraint imposed, cost not quantified | no | no |
| liu2024rate | no | partly: gain-plus-noise linearisation, for DACs only | no |
| dong2026performance | no | partly: scalar model, single beam, no design | no: premise, not a comparison |
| dong2025fundamental | no | partly: scalar Bussgang, no array | no |
| you2022beam, park2025bistatic, yang2026robust, sheemar2026fundamental, wang2025multiple, kim2026cooperative, zhang2025joint | no | no | no |
| you2022massive (communication-only) | no | partly: distortion-aware design, polynomial model, total power, no sensing | no |
| qureshi2026physics (communication-only) | no (a per-antenna cap is imposed, not compared) | partly: distortion-aware design, per-antenna modified Rapp, no sensing | no |

None answers any of the three fully.

## 6. Implications for the formulation

1. **Narrow the opening claim (FORMULATION Sec. 1).** "ISAC beamforming papers assume an ideal array with one
   total-power budget and linear amplifiers" is too broad. Supported by this cluster: no satellite ISAC precoder
   design found models a per-element amplifier non-linearity, and only two papers of one group (yin2022rate,
   yin2022interplay) impose per-feed power. Name the exceptions (yin2022rate, yin2022interplay, liu2024rate,
   dong2026performance, sheemar2026fundamental) in the text. FORMULATION v0.2 Sec. 1 already does this for the
   first, third and fourth.
2. **RQ1 is the weakest novelty and is small for well-separated users.** Matched beams to unit-modulus steering
   vectors give exactly equal per-element average power, `[R_x]_nn = sum_k q_k / N`, so the per-element constraint
   is inactive for them. It binds only when interference suppression tapers the amplitudes. Indicative check here
   (8×8 array, zero-forcing, script `c3lit_tools_L1/chk_papc.py`, one geometry line, not a result): the ratio of
   the largest to the mean per-element power is 4.0–5.5 dB at 0.25–0.5 beamwidth separation (K = 2 and 4),
   1.0–2.1 dB at 1 beamwidth, 0.7–1.5 dB at 2 beamwidths and 0.1–0.8 dB at 4 beamwidths (script re-run in the
   verification pass; the first range was misreported as 4.6–5.5 dB). This ratio is the loss of scaling a
   zero-forcing precoder uniformly, an upper bound on the cost of the constraint, not the cost itself. State RQ1
   as "at which separations and loads does the constraint bind"; the check suggests the largest effect below one
   beamwidth, with 1–2 dB still present at one to two beamwidths for four users. Present D1 as the necessary baseline for RQ2 and RQ3, not as a contribution.
   Decide between the equality form used in the literature and the inequality form; run both once.
3. **RQ2: cite the communication side and move the claim to the sensing side.** The SINDR of FORMULATION 3.3 and
   the third-order closed forms are published for LEO communication (you2022massive). A per-antenna
   modified-Rapp amplifier with the Itô–Hermite covariance series and a per-antenna cap is on arXiv for LEO
   communication (qureshi2026physics), so the amplifier model itself is not a contribution. What was not found:
   the sensing direction as a second receiver of the distortion, the back-off trade-off for ISAC, and any of
   this inside an ISAC design. Add the third-order polynomial as a mandatory verification case (Sec. 4.4 gives
   the reference formulas) rather than an option in FORMULATION 3.1.
4. **Use the intermodulation geometry (Sec. 4.5) to design the scenarios.** With line-of-sight beams the
   third-order distortion lands on `2 u_i − u_j` and `u_i + u_k − u_j`. Include geometries on and off these points;
   otherwise the answer to "where is the distortion radiated" depends on an accident of the chosen angles.
5. **S1 option `R = R_y` needs a citation and a justification.** The idea that a monostatic transmitter knows its
   own distortion is published (dong2026distortion; single transmit chain, OFDM, Rapp model; arXiv version
   scanned in the verification pass). For a bistatic receiver that does not
   know the distortion waveform the option is not available; keep both branches and say which sensing
   architecture each assumes.
6. **Make S1 the primary sensing metric and justify it with Sec. 4.2 (stating the parametrisation); demote S2.**
   The satellite ISAC literature
   has moved to bistatic reception because of the two-way path loss (yin2022rate, park2025bistatic, zhang2026leo,
   samir2026manifold, kim2026cooperative; khan2026performance reports in its abstract a "17.7–25.7 dB mean SNR
   advantage over a favorable monostatic LEO reference"). Monostatic operation needs full duplex with
   self-interference 80–100 dB above the echo and a 40 dBsm target for single-digit SNR
   (sheemar2026fundamental). S2 as written (receive array equal to transmit array) is the hardest and least
   representative case. Keep it as an appendix result or drop it.
7. **State the pulse-shaping assumption behind D4.** "No back-off, no distortion" holds for the symbol-rate
   samples of a memoryless amplifier. After pulse shaping the envelope is not constant between symbol instants.
   sheemar2026fundamental models a root-raised-cosine single-carrier signal and assumes a PAPR of 10 dB for the
   complex envelope at its receive converters, whose input is dominated by the coupled transmit signal
   (Sec. II-C and Table II); the superposed pulse-shaped signal is not treated as constant envelope there.
   Either evaluate D4 with an oversampled, pulse-shaped signal in the
   time-domain Monte Carlo of the verification ladder, or state the symbol-rate idealisation as a limitation.
8. **RQ3 must include the trivial case.** For one beam, constant envelope costs nothing (Sec. 4.6) and the
   distortion of a saturated linear precoder is itself beamformed (Sec. 4.5), so the two designs coincide. The
   comparison is meaningful only with several superposed beams; report the crossover as a function of the number
   of beams and their separation.
9. **Fix the back-off convention in writing.** FORMULATION 3.1 uses `IBO = A_sat^2 / (G^2 p_n)` (>= 1 when backed
   off). dong2025fundamental calls `κ = P_in / A_sat^2` the back-off ratio (the inverse). Any number taken from
   that paper must be inverted. The same authors' dong2026distortion uses `IBO = 10 log10(A_sat^2 / P_X)`, the
   FORMULATION direction, so the convention is not uniform even within one group.
10. **Adopt a published amplifier efficiency model for FORMULATION 3.5.** The satellite ISAC papers use a constant
    efficiency (0.5 in you2022beam). you2022massive uses `P_DC,n = sqrt(P_max)/ξ_max · sqrt(P_rad,n)` with
    `P_max` = 6 dBm and `ξ_max` = 0.3. Using the latter makes the equal-DC-power comparison traceable.
11. **Say that the sensing streams are not cancelled at the users.** The rate-splitting works evaluate both
    cases (liu2024rate, switch ψ in eq. (15) and (25b)). FORMULATION 3.3 takes the conservative one; state it.
12. **Scenario sizes are inside the published range but at its small end.** Published: 4 feeds (liu2024rate),
    9 feeds (yin2022rate), 8–16 sub-array ports of 25 dBi (sheemar2026fundamental), 4×4 (wang2025multiple),
    400–2304 elements with 16 RF chains (you2022beam). Altitudes 300–1000 km, 20 GHz dominant. An 8×8 and a
    16×16 fully digital array at 600 km are defensible; say that the per-element amplifier question is specific
    to the direct-radiating array and does not arise in the single-feed-per-beam models.

## 7. What could not be reached

- Publisher full texts: IEEE Xplore, ScienceDirect, MDPI and SpringerLink are blocked. For fourteen works only
  the abstract (B) or the title (C) is known: zhang2026leo, liu2025hybrid, huang2024secure, zhang2026secure,
  qu2026joint, su2026robust, jiang2026stacked, samir2026manifold, kim2026joint, gu2024isac, lin2024broadened and
  tsinos2020constant (abstract), xiao2024distortion and spano2019per (title). The power constraints of the
  satellite ISAC designs among them are marked "unknown".
  The two that matter most for the novelty claims are xiao2024distortion (the nearest title to design D3; no
  abstract in OpenAlex or Crossref) and tsinos2020constant (the nearest title to design D4; abstract only).
  dong2026distortion (the S1 option) turned out to have an arXiv version (2603.10958) and is now B+.
- Published versions: all full-text reading used arXiv versions. Differences from the journal versions were not
  checked (dong2026performance, liu2024rate, park2025bistatic, yang2026robust, xu2026integrated in particular).
- No work was read cover to cover. For the A− works the algorithm sections and most of the numerical-results
  sections were not read. A statement of the form "X is not in the paper" rests on the keyword scan of the
  extracted text; formulas set as images or symbols lost in extraction can escape it.
- Four further arXiv texts were downloaded during the search and are not in the table because they were only
  keyword-scanned, with no hit for any amplifier, envelope or per-antenna term, and not otherwise read:
  2507.13526 (space-shift-keying ISAC for debris detection in LEO), 2608.25803 (generative-AI radio orchestration
  for RIS-assisted LEO ISAC), 2609.09784 (cooperative LEO–terrestrial multistatic ISAC), 2609.30653
  (3GPP-compatible long-range sensing for LEO ISAC). They are candidates for a later pass, not cited works.
- Search engines: no Google Scholar, IEEE Xplore or Scopus search. Conference papers without arXiv versions are
  the most likely omissions (IEEE ICC, Globecom, WCNC, VTC workshops on NTN ISAC in 2025–2026).
- Spano et al. (2019), per-antenna symbol-level precoding for the multibeam satellite downlink, was seen only in a
  reference list. Its existence and metadata were confirmed through Crossref in the verification pass and it is
  now in the table and the bib file at level C. It was not read.
- 3GPP documents were not needed for this cluster and were not consulted.

## 8. Files

- This note: `docs/c3/literature/L1_satellite_isac_transmit_design.md`
- Bibliography: `docs/c3/literature/L1.bib` (45 entries; 42 from the generator `c3lit_tools_L1/mkbib.py` with
  fields from Crossref and arXiv responses stored under `c3lit/L1/api/`; 3 entries and 3 notes added by hand in
  the verification pass from the responses stored under `c3lit/L1/v2/`, so the generator no longer reproduces
  the file)
- Outside the repository (scratchpad, may be cleared): `/tmp/claude-0/s/956804330469/scratchpad/c3lit/L1/`
  and `/tmp/claude-0/s/956804330469/scratchpad/c3lit_tools_L1/`

## 9. Verification

Independent pass by a second agent on 2026-12-22, with the instruction to assume the note contains errors.
Fresh API responses and the three newly downloaded texts are under
`/tmp/claude-0/s/956804330469/scratchpad/c3lit/L1/v2/`, `.../L1/pdf/` and `.../L1/txt/`; scripts under
`/tmp/claude-0/s/956804330469/scratchpad/c3lit_tools_L1v/`. The pass was a targeted check by text search, not a
re-reading of the papers.

### 9.1 What was checked

Bibliography (42 original entries):

- 31 DOIs re-fetched from Crossref and from OpenAlex; 29 arXiv identifiers re-fetched from the arXiv API.
  Compared by script: normalised title, family names and order of all authors, year, venue, volume, issue, pages
  (Crossref); title and year (OpenAlex); title, authors, primary class, latest version (arXiv).
- Result: every work exists and every bib field agrees with Crossref. No entry was removed. Two OpenAlex
  years differ from the bib (xu2026integrated and jiang2026stacked: OpenAlex 2025, Crossref issue year 2026);
  the bib keeps the Crossref year, as its header says.
- The arXiv version stamped in each of the 28 PDFs that belong to an original table row equals the version
  stated in the table (lin2024broadened has no PDF on disk and is level B).

Read levels:

- All 12 works marked A− have the stated arXiv version on disk as PDF and extracted text. No downgrade was
  needed. "A−" remains a partial read as defined in Section 2; no work in this note is level A.

Verbatim quotes of the original note (36 checked, whitespace- and ligature-insensitive search with page
lookup):

- 31 quotes from 17 arXiv full texts, 1 from the arXiv abstract of lin2024broadened, 4 phrases from OpenAlex
  abstracts (dong2026distortion, zhang2026leo, samir2026manifold, huang2024secure). All are present on the
  stated pages. Two run across a page break (liu2024rate p. 4–5, sheemar2026fundamental p. 3–4), as the note
  states. No quote had to be changed. Where a quote contains a mathematical symbol (N_t = 4, Γ_eff, P_max,
  D_SI, 1/ξ), the words around the symbol were matched, not the symbol itself.
- The quotes added in this pass (yin2022interplay p. 1 and p. 4, dong2026performance p. 1, sheemar2026fundamental
  p. 4, papanikolaou2026joint p. 2, qureshi2026physics, liu2020optimal, dong2026distortion, tsinos2020constant
  abstract) were copied from the extracted text or the API abstract with the same repairs as in Section 3.

Specific claims checked against the texts (all confirmed unless listed in 9.2):

1. you2022beam: total power (25b), beampattern constraint (25d), detection probability (23), Table I on p. 11,
   no occurrence of per-antenna, constant modulus/envelope, PAPR, back-off or non-linear in the body.
2. liu2024rate: eq. (8)–(11) as transcribed, quantisation noise in the SINR (15a)–(15b) and in the echo (14),
   the switch ψ in (15) and (25b), total power (25b), CRB constraint (25f), N_t = N_r = 4, K = 5.
3. yin2022rate: (17b) `diag(P P^H) = P_t 1 / N_t`, N_t = K = 9, N_r = 10, 30 dBm, L = 256, Table I values;
   no benchmark under a total-power constraint ("total transmit power budget" occurs only as the definition
   of P_t); eq. (15)–(16) keep the derivative of the transmit steering vector, as Section 4.2 says.
4. yin2022interplay: constraint (14) and its motivation; see 9.2 for the model.
5. dong2026performance: eq. (10), eq. (17), the Bussgang decomposition applied to phase noise (eq. (18)–(20)),
   Table I ceilings 2.8 and 7.4 bit/s/Hz, uniform linear arrays, rank-one channel, reference [16] = Tsinos et
   al.; no Rapp, Saleh, soft-limiter or polynomial characteristic anywhere; "back-off" occurs only in the
   introduction.
6. dong2025fundamental: Saleh model sentence, Proposition 1 (soft limiter, Gaussian input),
   `κ = P_in / A_sat^2`, the ceiling formula in the abstract, no array ("dish" was the note's word, not the
   paper's; reworded).
7. sheemar2026fundamental: 300 km, total power (31b), Table II numbers (43 dBm, 25 dBi, 7λ, 40 dBsm, 5 ms,
   10^5 symbols, PAPR 10 dB, 3.1/9.2 dB, −55.9/−52.9 dB), eq. (5); no per-port power limit and no non-linear
   amplifier model (back-off occurs only as a uniform power reduction in the initialisation).
8. park2025bistatic: total power (27e), eq. (26); no hardware term in the body.
9. yang2026robust: "quantization" only as a source of channel error; no amplifier term.
10. you2022massive: eq. (10), (11), (12), (14), (17), (19b) as transcribed in Section 4.4; identical
    amplifiers, third-order truncation; no sensing, no back-off.
11. Section 4.4 algebra re-derived by hand from the FORMULATION series: `α_0(p) = (β_1 + 2β_3 p) sqrt(p)`,
    `α_1(p) = −sqrt(2) β_3 p^{3/2}`, `C_d = 2|β_3|^2 R_x ∘ |R_x|^{∘2}`, and `|b_n|^2 p_n + [C_d]_nn` equals
    their (14). The Monte Carlo script was not re-run.
12. Section 4.5 identity checked numerically (32-element line array, two beams): the closed form matches
    `R_x ∘ |R_x|^{∘2}` to 1e-14 and the distortion pattern peaks at the two beams and at `2u_1 − u_2`,
    `2u_2 − u_1`.
13. Section 4.7: the −54.3 dB figure re-derived by hand.
14. Section 6 item 2: `chk_papc.py` re-run; see 9.2.
15. Table 3.2 rows wang2025multiple (33b, 30 dBm), zhang2025joint (26b, 20 dBW), kim2026cooperative
    (U_i + 1 RF chains, p. 5), xiong2026joint (per-node limits (53d)–(53e)), khan2026performance (total
    nominal budget, p. 4), you2024integrated and costa2025refined (see 9.2).
16. sheemar2025joint: no occurrence of per-antenna, per-element, constant envelope/modulus, back-off or
    Bussgang (ligature-safe search of the body).
17. arXiv queries a13 and a15 re-run: 0 and 0. OpenAlex citation counts quoted in Section 1 (161, 63, 6, 53)
    match the current records.

### 9.2 What was wrong and was changed

1. **yin2022interplay was described as a bistatic design with 9 feeds** (Section 5 table and the summary of the
   cluster). Its model is co-located monostatic (p. 1) and its satellite example has 8 feeds (K = ρN_t = 16,
   ρ = 2). Corrected in Sections 0, 3.1 and 5.
2. **"Rapp model with per-element saturation power" was listed as not found, and Section 6 item 3 called it
   unpublished.** qureshi2026physics (arXiv 2610.26153, October 2026) designs a LEO communication precoder with a
   modified-Rapp amplifier per antenna, an Itô–Hermite covariance series and a per-antenna cap. The original
   queries missed it because its abstract has neither "Bussgang" nor "sensing". Added to the table, the bib,
   Sections 0, 3.4, 5 and 6. The ISAC gap is unaffected (the paper has no sensing); the amplifier-model novelty
   is gone.
3. **liu2020optimal** (IEEE WCL 2020, arXiv 1905.01654; satellite beamforming with a Saleh amplifier, one user)
   was also missed. Added as adjacent work.
4. **dong2026distortion was called "terrestrial" and "not reachable".** An arXiv version exists (2603.10958);
   the paper is a generic single-chain monostatic OFDM analysis with a Rapp model, not tied to terrestrial
   systems, with MIMO left for future work. Read level raised from B to B+, description corrected, eprint added
   to the bib. Its back-off convention is the FORMULATION one, unlike dong2025fundamental.
5. **tsinos2020constant was marked C (title only).** OpenAlex has its abstract. Raised to B; a description from
   the abstract was added.
6. **park2025bistatic author list.** The table gave the arXiv v1 authors (Park, Seong, Ryu, Mao, Shin) with the
   journal venue; Crossref gives Park, Seong, Mao, Shin, Ottersten. The bib already had the Crossref list. Table
   corrected, bib note added.
7. **Section 6 item 2 misreported the numerical check.** The script gives 4.0–5.5 dB at 0.25–0.5 beamwidth (not
   4.6–5.5 dB) and 1–2 dB at one to two beamwidths for four users, which the text had not mentioned. Corrected,
   and the statement that the ratio is an upper bound on the cost was added.
8. **"Only place where the per-antenna constraint is motivated by amplifier saturation".** dong2026performance
   (p. 1) also invokes a "Per-PA Power Constraint (PAPC)" together with back-off. The claim was narrowed to
   imposed constraints and the sentence was quoted.
9. **you2024integrated row.** "unit-modulus analog precoder" is not a phrase of the paper and "total (scan)" had
   no equation; replaced by eq. (15b) and (15c). The paper has no amplifier term at all, so a constant amplifier
   efficiency must not be attributed to it (the first agent's summary did; the note body did not).
10. **costa2025refined row.** Power constraint filled in: total, eq. (17f).
11. **Section 4.7.** The 1.6 dB gap was attributed to the straddle factor without a number; the paper gives
    1.2 dB on average, leaving 0.4 dB unexplained. Stated.
12. **Section 7** counted twelve works and listed thirteen; recounted (fourteen with the additions).
13. **Search log.** The meaning of the zero of query a15 was qualified: arXiv searches metadata only, and four
    full texts in this cluster use the Bussgang decomposition.
14. **spano2019per** was cited in the text as unverified; verified through Crossref and added at level C.
15. A note was added that FORMULATION.md is at v0.2 with renumbered sections, and a caveat that most DOI–arXiv
    pairs rest on title and author matching.

### 9.3 Not verified

- OpenAlex forward-citation walks of Section 1 (hit counts and the statement about Liu et al., TVT 2025).
- The OpenAlex keyword queries of Section 1 and the hit counts of arXiv queries a1–a12, a14, a16–a18.
- Table 3.2 rows thu2026energy and jee2026integrated (power-constraint type), and all rows at level B beyond
  the quoted phrases (the method and metric columns were checked against the OpenAlex abstracts by keyword
  only).
- The Monte Carlo figures of Section 4.4 (1.6 % and 0.3 %).
- Whether the journal versions differ from the arXiv versions read.
- xiao2024distortion remains unread (no abstract available); it is the nearest title to design D3.
- "Not found" statements still mean not found by text search in the extracted text of the arXiv version;
  equations lost in extraction can escape them.
