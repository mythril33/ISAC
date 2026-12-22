# L4 — Satellite precoding under payload constraints (per-antenna power, non-linear HPA, constant envelope)

Cluster id: L4 (`satellite_payload_precoding_nonlinear_hpa`). Communications only; sensing is out of scope here.
Date of all searches and downloads: 2026-12-22. Notation and section numbers follow `docs/c3/FORMULATION.md`
**v0.1**. The formulation is now v0.2 and its sections were renumbered: v0.1 §3.1 amplifier → v0.2 §3.2;
v0.1 §3.2 covariance series → v0.2 §3.3; v0.1 §3.3 SINDR → v0.2 §3.4; v0.1 §3.5 efficiency model → v0.2 §3.2;
v0.1 §5 scenarios → v0.2 §7. v0.1 "RQ1" is "B1" in v0.2.
BibTeX: `docs/c3/literature/L4.bib` (49 entries, same keys as below; 46 from the first pass, 3 added by the
verifier, see §11).

## 0. Result in ten lines

1. Per-antenna power constraints (PAC) in satellite precoding are a solved design problem since 2012–2015
   (`zheng2012generic`, `christopoulos2014weighted`, `christopoulos2015multicast`), and an MMSE-PAC
   precoder (regularised inverse; the diagonal loading is found by an iterative method, it is not closed-form)
   has been run over a live GEO satellite with two beams (`krivochiza2023end`) and on a 16x16 laboratory
   emulator (`eappen2025optimal`).
2. None of the works read quantifies the PAC loss for a line-of-sight planar array as a function of the
   angular separation in beamwidths. The LEO massive-MIMO line (`li2022downlink`, `you2022massive`) uses a
   total-power constraint.
3. The communications half of RQ2 is published for LEO. `you2022massive` (third-order polynomial, Bussgang,
   closed-form distortion covariance) and `qureshi2026physics` (arXiv, 19 Oct 2026: modified Rapp, full
   Itô–Hermite series, correlated distortion covariance, SINDR constraints, per-antenna cap) use the same
   second-order model as FORMULATION §3.2–3.3. `xiao2024distortion` has a matching title; its text was not reachable.
4. Symbol-level precoding (SLP) with per-antenna power and spatial peak-to-average constraints
   (`spano2018symbol` and five companion papers) and constant-envelope precoding for satellites
   (`tsinos2020constant`) exist. They are scored by symbol error rate over a non-linear channel.
5. No work was found that compares constant-envelope SLP at saturation with backed-off, distortion-aware
   block-level linear precoding at equal hardware or equal DC power. The nearest thing found is a
   back-of-envelope argument in `mohammed2013per` (terrestrial, Rayleigh fading): about 2 dB extra transmit
   power for constant envelope against the Gaussian sum-capacity scheme, set against an assumed 4–6 times
   better amplifier efficiency, with no amplifier model and no distortion-aware comparator. With that
   qualification RQ3 is open even without sensing.
6. The satellite literature models the payload amplifier in three ways: (a) no amplifier, only a per-feed power
   limit and a fixed output back-off in the link budget; (b) a third-order memoryless polynomial / Volterra model;
   (c) Saleh (TWTA) or Rapp (SSPA) with Bussgang linearisation. The geostationary line is TWTA-centred.
7. Back-off values actually used: OBO 2 dB (`arapoglou2016dvb`), OBO 5 dB (`christopoulos2015multicast`),
   IBO 25 dB by default, 10 and 20 dB in the BER figures (`zedini2020performance`), free per-element
   back-off (`qureshi2026physics`).
8. No verified source in this cluster gives measured Rapp parameters for a Ka- or S-band space SSPA.
9. Two closed forms were derived and checked numerically while writing this note (§5.6, §5.7); they are
   labelled as own work, not as literature.
10. One printed closed form in `zedini2020performance` could not be reproduced for the Rapp model (§4, entry 18).

## 1. Scope and search log

Scope: precoding for satellite forward links where the payload enters the design: one amplifier per feed or per
element, non-linear TWTA/SSPA, back-off, predistortion, symbol-level and constant-envelope precoding; LEO direct
radiating arrays with one SSPA per element. Terrestrial massive-MIMO distortion work is cited only where a
satellite paper builds on it (`mollen2018spatial`, `aghdam2020distortion`).

Tools: OpenAlex `works?search=` (51 queries, 8 results printed per query; the main ones are listed below), OpenAlex `works/doi` (abstracts),
Crossref `works/<doi>` (bibliographic fields), arXiv API `search_query=` (19 queries), arXiv PDF download
(20 files), one 3GPP document. User agent `isac-lit-check/0.1`. Files are in
`/tmp/claude-0/s/956804330469/scratchpad/c3lit/L4/` (`oa/` API responses, `pdf/` PDFs and extracted text, `3gpp/`).

OpenAlex queries (all 2026-12-22): the five named SnT titles; "precoding multibeam satellite non-linear high power
amplifier distortion"; "direct radiating array LEO satellite precoding per-antenna power amplifier"; "active antenna
satellite payload SSPA non-linearity precoding massive MIMO"; "constant envelope precoding satellite symbol-level";
"joint precoding and predistortion multibeam satellite"; "LEO satellite precoding nonlinear power amplifier Bussgang";
"LEO satellite integrated sensing and communication nonlinear power amplifier"; "distortion-aware precoding satellite
nonlinear power amplifiers per-antenna"; "multibeam satellite precoding per-feed power constraints TWTA output
back-off"; "on-board predistortion multicarrier satellite high power amplifier ..."; "active array satellite payload
power amplifier efficiency back-off multibeam intermodulation radiated"; "Spatial distribution of intermodulation
products in active phased array antennas"; "per-antenna power constraint LEO satellite massive MIMO downlink
precoding"; "phase-only beam synthesis active direct radiating array uniform amplitude amplifier efficiency
satellite"; "symbol-level precoding LEO satellite per-antenna power nonlinear"; "constant envelope precoding versus
linear precoding power amplifier back-off efficiency comparison massive MIMO"; plus title look-ups for every lead
found in reference lists.

arXiv queries (all 2026-12-22): `all:satellite AND all:precoding AND all:"nonlinear power amplifier"`;
`all:satellite AND all:precoding AND (all:"non-linear" OR all:nonlinear) AND (all:amplifier OR all:HPA)`;
`all:LEO AND all:"power amplifier" AND (all:beamforming OR all:precoding) AND (...distortion)`;
`all:satellite AND all:"per-antenna" AND all:precoding`; `all:satellite AND all:"constant envelope" AND all:precoding`
(0 hits); `all:"direct radiating array" AND (all:precoding OR all:beamforming)`; `all:satellite AND all:Bussgang`
(0 hits); `all:"symbol-level precoding" AND all:satellite`; `all:satellite AND all:precoding AND (all:PAPR OR ...)`
(0 hits); `ti:"distortion-aware" AND all:satellite` (0 hits); `all:"per-antenna power" AND all:LEO AND all:satellite`
(0 hits); `all:satellite AND all:"integrated sensing and communication" AND (all:amplifier OR all:"per-antenna" OR
all:hardware)`.

Zero-hit arXiv queries do not prove absence: the arXiv API matches exact tokens, and several key papers of this
cluster are not on arXiv at all (the whole Spano series, `tsinos2020constant`, `xiao2024distortion`).

## 2. Read levels

- **A** = full text obtained and read. "A (full)" = read end to end. "A (part: …)" = only the named sections were
  read; statements below are limited to those sections.
- **B** = abstract only (from OpenAlex unless stated).
- **C** = title and bibliographic record only.

Quotes are verbatim; line-break hyphenation, ligatures and split words from PDF text extraction were repaired.
Two quotes from `qureshi2026physics` also have the source's misspellings corrected ("wihtin", "cross-corrlation
of atennas").

## 3. Table of works

| # | Key | Citation (short) | Identifier | Level | Existence verified by |
|---|---|---|---|---|---|
| 1 | `christopoulos2014weighted` | Christopoulos, Chatzinotas, Ottersten, IEEE TSP 62(19), 2014 | 10.1109/TSP.2014.2345340; arXiv 1406.7557 | A (part: Sec. I–IV-D, v1) | Crossref, arXiv PDF |
| 2 | `christopoulos2015multicast` | Christopoulos et al., IEEE TWC 14(9), 2015 | 10.1109/TWC.2015.2424961; arXiv 1406.7699 | A (part: Sec. I, II, Tables I–II, v2) | Crossref, arXiv PDF |
| 3 | `christopoulos2015large` | Christopoulos et al., SPAWC 2015 | 10.1109/SPAWC.2015.7227042; arXiv 1503.06966 | A (part: abstract, Sec. IV, v1) | Crossref, arXiv PDF |
| 4 | `zheng2012generic` | Zheng, Chatzinotas, Ottersten, IEEE TWC 11(6), 2012 | 10.1109/TWC.2012.040412.111629; arXiv 1109.0681 | A (part: Sec. I-B, II-C/D, Table I, v1) | Crossref, arXiv PDF |
| 5 | `shankar2021precoding` | Shankar, Lagunas, Chatzinotas, Ottersten, IEEE CL 25(8), 2021 | 10.1109/LCOMM.2021.3058359; arXiv 2011.01293 | A (part: Sec. III, IV, v1) | Crossref, arXiv PDF |
| 6 | `vazquez2016precoding` | Vázquez et al., IEEE Wireless Commun. 23(6), 2016 | 10.1109/MWC.2016.1500047WC; arXiv 1506.08018 | B (PDF downloaded; keyword search found no amplifier content) | Crossref, arXiv PDF |
| 7 | `arapoglou2016dvb` | Arapoglou et al., IJSCN 34(3), 2016 | 10.1002/sat.1122; arXiv 1504.03109 | A (part: payload paragraph, Table 1) | Crossref, arXiv PDF |
| 8 | `eappen2025optimal` | Eappen et al., IEEE OJVT 6, 2025 | 10.1109/OJVT.2024.3509646; arXiv 2408.08621 | A (part: Sec. I, III, V, v1) | Crossref, arXiv PDF |
| 9 | `krivochiza2023end` | Krivochiza et al., IEEE Access 11 (Crossref: 2023; OpenAlex: 2021) | 10.1109/ACCESS.2021.3064980; arXiv 2103.11760 | A (part: precoder section, v1) | Crossref, arXiv PDF |
| 10 | `li2022downlink` | Li, You, et al., IEEE TCOM 70(2), 2022 | 10.1109/TCOMM.2021.3131573; arXiv 2008.05343 | A (part: system-model power constraint, v2) | Crossref, arXiv PDF |
| 11 | `vasquez2025optimizing` | Vásquez-Peralvo et al., arXiv 2025 | arXiv 2502.16592 | A (part: abstract, Sec. II, v1) | arXiv API and PDF |
| 12 | `angeletti2020pragmatic` | Angeletti, De Gaudenzi, IEEE Access 8, 2020 | 10.1109/ACCESS.2020.3009850 | B | Crossref, OpenAlex |
| 13 | `you2022massive` | You, Qiang, Li, Tsinos, Wang, Gao, Ottersten, IEEE TCOM 70(8), 2022 | 10.1109/TCOMM.2022.3182757; arXiv 2206.04250 | A (part: Sec. I, II, V, VI; algorithm Sec. III–IV skimmed, v1) | Crossref, arXiv PDF |
| 14 | `qureshi2026physics` | Qureshi, Adam, Ha, Ntontin, Chatzinotas, arXiv Oct 2026 (IEEE copyright notice on page 1; arXiv comment: "Accepted at IEEE GLOBECOM 2026 Workshops (GC Wkshps)") | arXiv 2610.26153 | A (full, v1) | arXiv API and PDF |
| 15 | `xiao2024distortion` | Xiao, You, Wang, Gao, Sci. China Inf. Sci. 67(6), 162302, 2024 | 10.1007/s11432-023-3969-4 | C | Crossref, OpenAlex |
| 16 | `liou2024minimizing` | Liou, He, Tsai, Wu, VTC2024-Spring | 10.1109/VTC2024-Spring62846.2024.10683256 | B | Crossref, OpenAlex |
| 17 | `miao2025serving` | Miao, Zhang, Liu, Zhang, Electronics 14(7), 2025 | 10.3390/electronics14071317 | B | Crossref, OpenAlex |
| 18 | `zedini2020performance` | Zedini, Kammoun, Alouini, IEEE TWC 19(9), 2020 | 10.1109/TWC.2020.2998139; arXiv 2005.14218 | A (part: HPA model section, start of numerical section, v1) | Crossref, arXiv PDF |
| 19 | `mengali2016joint` | Mengali, Shankar, Ottersten, ICC 2016 | 10.1109/ICC.2016.7510944 | B | Crossref, OpenAlex |
| 20 | `mengali2016low` | Mengali, Kayhan, Shankar, Ottersten, ASMS/SPSC 2016 | 10.1109/ASMS-SPSC.2016.7601551 | B | Crossref, OpenAlex |
| 21 | `spano2015total` | Spano, Christopoulos, Andrenacci, Chatzinotas, Ottersten, Krause, 2015 | OpenAlex W2134833890 (no DOI) | B | OpenAlex |
| 22 | `piazza2014data` | Piazza, Shankar, Ottersten, IEEE TSP 62(22), 2014 | 10.1109/TSP.2014.2358958 | B | Crossref, OpenAlex |
| 23 | `mazzali2015board` | Mazzali, Shankar, Ottersten, SPAWC 2015 | 10.1109/SPAWC.2015.7227095 | B | Crossref, OpenAlex |
| 24 | `usman2021digital` | Usman, Knopp, IEEE Access 9, 2021 | 10.1109/ACCESS.2021.3065745 | B | Crossref, OpenAlex |
| 25 | `lohmeyer2016communication` | Lohmeyer, Aniceto, Cahoy, IJSCN 34(2), 2016 | 10.1002/sat.1098 | B | Crossref, OpenAlex |
| 26 | `cailleux2026spatial` | Cailleux, Conti, Mazzali, Ginesi, Zenodo 2026 | 10.5281/zenodo.23942522 | B | OpenAlex only (W7225270599); the DOI is a DataCite DOI and is not in Crossref |
| 27 | `sandrin1973spatial` | Sandrin, IEEE TAP 21(6), 1973 | 10.1109/TAP.1973.1140612 | B | Crossref, OpenAlex |
| 28 | `mollen2018spatial` | Mollén, Gustavsson, Eriksson, Larsson, IEEE TWC 17(10), 2018 | 10.1109/TWC.2018.2861872; arXiv 1711.02439 | B (abstract read in the PDF, v2) | Crossref, arXiv PDF |
| 29 | `aghdam2020distortion` | Aghdam, Jacobsson, Gustavsson, Durisi, Studer, Eriksson, arXiv 2020 | arXiv 2012.13337 | B | arXiv API, OpenAlex |
| 30 | `nokia2016realistic` | Nokia, 3GPP R4-163314, RAN4 #79, May 2016 | 3GPP tdoc R4-163314 | A (full text; the two model equations are images and were not extracted) | downloaded from www.3gpp.org |
| 31 | `khammassi2024precoding` | Khammassi, Kammoun, Alouini, IEEE COMST 26(1), 2024 | 10.1109/COMST.2023.3316283; arXiv 2208.08542 | A (part: Sec. III-B antenna paragraph, V-A, V-D, v2) | Crossref, arXiv PDF |
| 32 | `chen2026multibeam` | Chen et al., IEEE COMST 28, 2026 | 10.1109/COMST.2026.3673850; arXiv 2508.00800 | B (PDF downloaded; keyword search only) | Crossref, arXiv PDF |
| 33 | `spano2018symbol` | Spano, Alodeh, Chatzinotas, Ottersten, IEEE TSP 66(5), 2018 | 10.1109/TSP.2017.2781647 | B (problem statements read second-hand in #43) | Crossref, OpenAlex |
| 34 | `spano2016per` | Spano et al., GLOBECOM 2016 | 10.1109/GLOCOM.2016.7842126 | B | Crossref, OpenAlex |
| 35 | `spano2019per` | Spano, Chatzinotas, Andrenacci, Krause, Ottersten, IJSCN 37(1), 2019 | 10.1002/sat.1244 | B | Crossref, OpenAlex |
| 36 | `spano2016symbol` | Spano, Chatzinotas, Krause, Ottersten, ASMS/SPSC 2016 | 10.1109/ASMS-SPSC.2016.7601542 | B | Crossref, OpenAlex |
| 37 | `spano2017spatial` | Spano et al., SPAWC 2017 | 10.1109/SPAWC.2017.8227800 | B | Crossref, OpenAlex |
| 38 | `spano2018papr` | Spano et al., ICASSP 2018 | 10.1109/ICASSP.2018.8461295 | B | Crossref, OpenAlex |
| 39 | `tsinos2020constant` | Tsinos, Arora, Ottersten, ICASSP 2020 | 10.1109/ICASSP40776.2020.9053717 | B | Crossref, OpenAlex |
| 40 | `domouchtsidis2019symbol` | Domouchtsidis, Tsinos, Chatzinotas, Ottersten, IEEE TWC 18(2), 2019 | 10.1109/TWC.2018.2885525 | B | Crossref, OpenAlex |
| 41 | `domouchtsidis2020constant` | Domouchtsidis et al., IEEE TWC 19(12), 2020 | 10.1109/TWC.2020.3018431 | B | Crossref, OpenAlex |
| 42 | `alodeh2018symbol` | Alodeh, Spano, Kalantari, Tsinos, Christopoulos, Chatzinotas, Ottersten, IEEE COMST 20(3), 2018 | 10.1109/COMST.2018.2837001; arXiv 1703.03617 | A (part: Sec. II-A power metrics, per-antenna paragraph of the SLP section, v1) | Crossref, arXiv PDF |
| 43 | `li2020tutorial` | Li, Spano, Krivochiza, Domouchtsidis, Tsinos, Masouros, Chatzinotas, Li, Vucetic, Ottersten, IEEE COMST 22(2), 2020 | 10.1109/COMST.2020.2980570; arXiv 1907.05530 | A (part: Sec. V-A, V-E, v1) | Crossref, arXiv PDF |
| 44 | `haqiqatnejad2018symbol` | Haqiqatnejad, Kayhan, Ottersten, IEEE TSP 66(22), 2018 | 10.1109/TSP.2018.2872823; arXiv 1804.00930 | B | Crossref, OpenAlex |
| 45 | `krivochiza2019fpga` | Krivochiza et al., IEEE Access 7, 2019 | 10.1109/ACCESS.2019.2894181 | B | Crossref, OpenAlex |
| 46 | `sheemar2026fundamental` | Sheemar, Iacovelli, Querol, Chatzinotas, arXiv Nov 2026 | arXiv 2611.01164 | A (part: Sec. II model, power constraint, impairment model, v1) | arXiv API and PDF |
| 47 | `mohammed2013per` | Mohammed, Larsson, IEEE TCOM 61(3), 2013 (added by the verifier) | 10.1109/TCOMM.2013.012913.110827; arXiv 1201.1634 | A (part: abstract, end of Sec. I, conclusion, v2) | Crossref, arXiv PDF |
| 48 | `wei2024exploiting` | Wei, Li, Masouros, IEEE TWC 23(8), 2024 (added by the verifier) | 10.1109/TWC.2024.3349772 | B | Crossref, OpenAlex |
| 49 | `liu2020optimal` | Liu, Feng, Chen, Wang, Ge, IEEE WCL 9(3), 2020 (added by the verifier) | 10.1109/LWC.2019.2952124; arXiv 1905.01654 | B | Crossref, arXiv API |

Counts: 49 works; 19 at level A (2 read end to end, 17 in part); 29 at level B; 1 at level C.

## 4. Per-work notes

### 4.1 Per-antenna power in satellite precoding (RQ1)

**1. `christopoulos2014weighted`** — Model: multi-user MISO, multigroup multicast, linear precoders w_k, flat
channel; no amplifier model. Constraint (eq. 2–4): `[sum_k w_k w_k^H]_nn <= P_n` for every antenna n. Method:
semidefinite relaxation, Gaussian randomisation, bisection. Results as stated in the paper:
- Motivation (Sec. I): "a common practice in multi-antenna systems is the use of individual amplifiers per antenna
  ... Typical per antenna power limited systems can be found in multibeam satellite communications [6], where
  flexible on board payloads are difficult to implement".
- Comparison convention (Sec. IV-A): "the total power constraint Ptot [Watts] is equally distributed amongst the
  transmit antennas when PACs are considered, hence each antenna can radiate at most Ptot/Nt".
- Baseline (Sec. IV-A): the sum-power solution is "re-scaled to respect the PACs ... by multiplying each line of the
  precoding matrix with the square root of the inverse level of power over satisfaction of the corresponding antenna";
  "more than 1 dB of gain can be obtained by the proposed method over the suboptimal re-scaling approach"
  (Fig. 1: Nt = 5, 2 groups, 4 users, Rayleigh fading).
- Power use (Sec. III-B, IV-B): "the per-antenna constraints are not necessarily met with equality"; "the PAC problem
  is highly relevant for power-over-noise limited systems. Otherwise, in the high power regime, the solution of the
  SPC problem with less constraints could be also used as an accurate approximation."
- Line of sight (Sec. IV-D): a uniform linear array with Vandermonde channels, 4 users in 2 groups, co-group
  angular separation swept from 0° to 45°. "Remark 4: The semidefinite relaxation of the per-antenna power
  minimization problem in ULA transmitters is not always tight."
Not in the paper: planar arrays, separations expressed in beamwidths, unicast-only results, any amplifier.

**2. `christopoulos2015multicast`** — Same constraint for the sum-rate objective, applied to a multibeam GEO
satellite with one feed per beam. Sec. I: "non-flexible on-board payloads prevent power sharing between beams";
"Individual per-antenna amplifiers prevent power sharing amongst the antennas of the future full frequency reuse
compatible satellites. On board flexible amplifiers, such as multi-port amplifiers and flexible traveling wave tube
amplifiers [9], come at high costs." Table I: per-antenna constraints `Ptot/Nt · 1`. Table II (link budget): Ka band
20 GHz, "Output Back Off, OBO 5 dB", "On board Power, Ptot 50 dBW". The amplifier enters only through this fixed
back-off in the link budget.

**3. `christopoulos2015large`** — PAC max–min multigroup multicasting for large arrays by feasible-point pursuit and
successive convex approximation instead of semidefinite relaxation. Abstract: "multicast multigroup beamforming for
large-scale array transmitters with per-antenna dedicated amplifiers is rendered computationally efficient and
accurate." Relevant to the 16x16 case of FORMULATION §5 as a scalable alternative to the relaxation.

**4. `zheng2012generic`** — Multibeam GEO, single feed per beam, K = 7. General linear constraints
`sum_k t_k^H Q_l t_k <= q_l` (eq. 8) covering total, per-beam and group ("flexible") limits, and non-linear
constraints (eq. 9) `sum_k g_{k,j}^{-1}(t_k^H D_k t_k) <= P_j` that limit DC power through the inverse of the
amplifier power characteristic: "the radio frequency (RF) output power of the high power amplifier (HPA) on board
the satellite is a nonlinear function of the available direct current (DC) power". Finding (Sec. I-B): "To improve
the performance, the flexible transmit power enabled by TWTAs and MPAs is even more important than the nonlinear
precoding." Table I: "TWTA RF power @ saturation 80W" (the running text of the arXiv version says "80 dBW";
the two disagree). Signal distortion is not modelled.

**5. `shankar2021precoding`** — Short review by the SnT group. Sec. III: "satellite systems also need a per-feed
power constraint since each feed typically has its own power source." Sec. IV-B gives the instantaneous third-order
model (eq. 9) `y_i = g_{1,i} h_i^H x + g_{3,i} h_i^H (x ∘ x ∘ x^*) + n_i` and states the two remedies: crest-factor
reduction "to ensure that the HPA can be operated in its linear regime", or joint signal predistortion
(`mengali2016joint`). "large back-off naturally reduces power amplification efficiency and the useful signal power."

**7. `arapoglou2016dvb`** — ESA system study of DVB-S2X precoding. Table 1: saturated RF power 100 W (four-colour
benchmark) and 50 W (precoding) per beam and polarisation, "OBO 2 dB" in both. Section "Payload mass implications": "when using an architecture with active or semi-active antennas with one
HPA per feed, the payload mass is not impacted by the choice of the number of colours in the network and thus
precoding can be easily deployed. These architectures will also become more appealing as the power and efficiency of
Ka-band Solid State Power Amplifiers (SSPA) improves." The outlook mentions "less conventional payload architectures
with semi-active antennas and SSPA technologies".

**8. `eappen2025optimal`, 9. `krivochiza2023end`** — Hardware demonstrations: #8 a 16x16 laboratory channel
emulator (16 beams of SES-14); #9 a live GEO link over SES-14 with "a setup of two user-terminal (UT)", i.e. a
2x2 system. MMSE-PAC precoder (eq. 4–5 in #8, eq. 2–3 in #9): `W = H^H (H H^H + Λ)^{-1}` with Λ real diagonal
and `Λ (diag(W W^H) − φ I) = 0`, φ the per-antenna power. Λ is not closed-form: #8 finds it with "a
low-complexity iterative method", #9 cites "an iterative method to find Λ". #8, Sec. III-C: "To address the requirements of the GW
feeder link, we have to ensure a unit output signal power for each transmit antenna"; Sec. V explains that the
transponder's automatic level control normalises each line, so every precoder is in effect row-normalised
("per-antenna power re-scaling"). Results are plotted against "Psat − OBO [dBW]" from 2 to 7 dBW with operating
point 4.5 dBW; no OBO value is listed in the sections read.

**10. `li2022downlink`** — LEO massive MIMO downlink with statistical channel knowledge. System model: "we assume
that the DL transmission satisfies a constraint on the total transmit power ... although per-antenna power
constraint may be more relevant for practice [33]." The reference LEO massive-MIMO design therefore does not treat
RQ1.

**11. `vasquez2025optimizing`** — 16x16 direct radiating array at 28 GHz, CubeSat at 500 km. Abstract: multibeam
synthesis "can result in uneven power distribution, leading to over-saturation in centrally located antenna elements
due to frequent activations"; a genetic algorithm limits "activation instances per element to avoid over-saturation
in the Radio Frequency (RF) chain." Antenna-synthesis view of the same per-element limit; no user rates.

**12. `angeletti2020pragmatic`** (B) — Abstract: fixed multi-beam scheme that approximates matched-filter,
zero-forcing and MMSE performance "with a much simpler active antenna-based payload architecture". Cited by
`qureshi2026physics` as the source of its LEO channel model. Body not reachable.

### 4.2 Amplifier non-linearity (RQ2)

**13. `you2022massive`** — The first LEO design found with per-element amplifier distortion in the optimisation.
- System: 12x12 planar array, Ku band 11.45 GHz, 250 MHz, K = 9 single-antenna users, altitude 1000 km, Rician
  factor 18 dB, statistical channel knowledge, hybrid analogue/digital precoder.
- Amplifier (Sec. II-B/C): "each antenna is equipped with a PA and each PA has the same input-output relationship";
  memoryless odd-order polynomial truncated at third order, `x_n = (β1 + β3 |u_n|^2) u_n`; Bussgang decomposition
  with gain `β1 I + 2 β3 diag(U)` (eq. 10) and distortion covariance `2 |β3|^2 U ∘ U ∘ U^T` (eq. 11), U the input
  covariance. Numerical values: `P_max = 6 dBm`, maximum efficiency 0.3, `β1 = 2.96`,
  `β3 = 0.1418 exp{−2.816}` as extracted (probably `exp(−j 2.816)`; the extraction may have dropped the `j`).
- Power model (eq. 12): `P_n = sqrt(P_max) sqrt(P_rad,n) / ξ_max`.
- Problem (eq. 19): maximise energy efficiency "subject to a total transmission power constraint" on the summed
  amplifier consumption. No per-element constraint.
- Stated result (Sec. V, Fig. 5): the design that "takes the nonlinear distortion into account, performs better than
  the conventional hybrid precoding one that assumes the linear operation of the PAs ... especially for higher
  transmit power values".
- Not in the paper: Rapp or saturating model, back-off sweep, radiated distortion pattern, per-element limit.

**14. `qureshi2026physics`** — The closest communications-only work to FORMULATION §3 and to design D3.
- System (Sec. II, IV): LEO, uniform rectangular array of K = 100 elements (their K is our N), M ≤ 10 users
  (their M is our K), 19 GHz, user antenna gain 16 dBi, linear precoder `x = W s`, `s ~ CN(0, I)`, one amplifier per
  element.
- Amplifier (eq. 3): modified Rapp, smoothness 2, with Rapp-type AM/PM (`q = 4, A = −0.315, B = 1.137`), unit
  small-signal gain, output saturation power `p_sat`. They note: "the distortion of AM/AM ... depends on the
  input-backoff (IBO) ψ_k = p_sat/σ²_xk and the distortion of AM/PM depends on the raw input drive".
- Statistics (eq. 4–8): Itô–Hermite expansion, Bussgang gain per element, and "a complete structured distortion
  matrix that captures cross-correlation of antennas as well". Coefficients by numerical integration, tabulated over
  IBO from −35 to +30 dB and over `p_sat` from −4 to +3 dB; series truncated at 21 odd terms (order 41).
- Metric (eq. 11): the same SINDR as FORMULATION §3.3.
- Problem (eq. 15): minimise total DC power `sum_n ζ sqrt(P_rad,n)`, `ζ = sqrt(p_sat)/η_max`, `η_max = 0.785`
  (class B), subject to per-user rate targets computed from the SINDR and a per-element input power cap.
- Method: graph neural network trained without labels through the differentiable model, then a heuristic power
  update and greedy admission control; benchmark by successive convex approximation.
- Stated results (Sec. IV–V): the learned pipeline is "within 7.2% consumed power penalty" of the convex-approximation
  benchmark; "The PA ignorant baseline unable to manage nonlinear distortion consumes 8.3−52% higher power while
  still suffering from significant outage of per-user QoS."
- Sec. I-A, on where the distortion goes: "This nonlinearity degrades the energy and spectral efficiency of the
  system by beamforming distortion towards the user direction [2]."
- Not in the paper: any sensing function, radiated distortion pattern or out-of-coverage emission, back-off as a
  reported design rule, symbol-level or constant-envelope alternative, verification of the expansion against a
  time-domain simulation (not reported; the only accuracy figure is the look-up-table interpolation error).
  Fig. 3 does sweep the saturation power `p_sat` from −4 to +3 dB at fixed load and target, which is a sweep of
  the operating point; it reports consumed power and served instances, not the chosen back-off.
- Printed definition `r_{x_k x_k'} = sum_m w_{k'm} w_{km}^*` is `[R_x]_{k'k}`, the conjugate of `E[x_k x_k'^*]`;
  together with (i) below, check the conjugation convention of eq. (8) before reusing it.
- Two details to check before reuse: (i) eq. (8) is printed without a conjugate on the second coefficient, which
  matters once AM/PM makes the coefficients complex; (ii) the AM/PM parameters are attributed to 3GPP R4-163314, but
  the downloaded document proposes `G = 16, V_SAT = 1.9 V, p = 1.1, A = −345, B = 0.17, q = 4` (entry 30). The values
  differ; a unit conversion may explain it, but this was not verified.

**15. `xiao2024distortion`** (C) — Title and record only. `qureshi2026physics` describes it and `you2022massive`
together as works that "designed a distortion-aware precoder for a downlink satellite system that maximizes energy
efficiency". Nothing else is known here. This is the most important unread paper of the cluster.

**49. `liu2020optimal`** (B, added by the verifier) — Hybrid satellite-terrestrial network. Abstract: "Based on
the Saleh model of PA nonlinearity and the large-scale multi-beam satellite channel parameters, we formulate a
beamforming optimization problem to maximize the achievable rate of the satellite system while ensuring that the
inter-satellite-terrestrial interference is below a given threshold." An earlier satellite beamforming design
with an amplifier model in the loop (2019–2020, multibeam, Saleh); how the distortion enters the rate is not
known at level B.

**16. `liou2024minimizing`** (B) — LEO, analogue beamforming, "non-ideal power amplifier (PA) models under the
constraints of a per-PA maximum power and a user target rate". Abstract result: the optimum "tends to either pull
the PAs on the antenna array to the maximum power level or directly turn off the PAs instead of staying in the
middle power levels". `qureshi2026physics` states that in this work "nonlinear distortion is not modeled in the QoS
constraint".

**17. `miao2025serving`** (B) — Cell-free LEO, hybrid precoding, "distortion-aware precoding design" by weighted
MMSE with accelerated gradient descent, energy-efficiency objective. Amplifier model not stated in the abstract.

**18. `zedini2020performance`** — GEO multibeam with optical feeder link, zero-forcing precoding, memoryless
on-board amplifiers. Uses Saleh-type AM/AM and AM/PM for the TWTA (eq. 12) and the Rapp AM/AM for the SSPA (eq. 13,
smoothness v), then Bussgang: `y = K x + n_NL` with scalar K and distortion variance, both functions of
`IBO = A_sat^2 / P_r` (eq. 17). Sec. II: "in practice, the satellite transponders are not operated at saturation but
backed off in order to reduce the nonlinearity." Numerical section: "For both nonlinear HPA models, IBO is set to
25 dB." Distortion is spatially white; no per-element structure.
Check made here: the closed form printed for the SSPA gain K (eq. 16, with an exponential integral) was evaluated
and compared with numerically integrated Bussgang gains. It equals the gain of the AM/AM curve
`A_sat^2 r / (r^2 + A_sat^2)` (0.404, 0.652, 0.844 at IBO 0, 5, 10 dB) and does not equal the Rapp gain for
v = 0.5, 1, 2 or 3 (for v = 2: 0.716, 0.914, 0.987). Do not use eq. (15)–(16) of the arXiv version as a test oracle
for the Rapp model. Verifier's addition: the gain K printed in eq. (15) under the TWTA label equals the Rapp gain
for v = 1 (0.621, 0.802, 0.917 at IBO 0, 5, 10 dB, numerical integration). The two printed K expressions are
therefore attached to the opposite amplifier models in the arXiv version. The BER figures also use IBO 10 and
20 dB.

**19–20. `mengali2016joint`, `mengali2016low`** (B) — Gateway processing for multibeam satellites: crest-factor
reduction followed by multistream signal predistortion, parameters optimised jointly with interference mitigation.
Abstract of #19: high-PAPR signals "necessitate large back-off to have manageable distortion levels". This is the
"linearise, then precode" route: the amplifier is compensated, not exploited.

**21. `spano2015total`** (B) — Studies "the impact of linear precoding on the peak-to-average power ratio (PAPR) of
precoded waveforms in multibeam satellite systems using a finite alphabet" and the "total degradation (TD) of the
channel"; counter-measures are automatic gain control and a non-linear equaliser at the receiver. Total degradation
(OBO plus the signal-to-noise loss at a target error rate) is the satellite community's way of choosing a back-off.

**22–24. `piazza2014data`, `mazzali2015board`, `usman2021digital`** (B) — Predistortion practice: on-ground data
predistortion for multicarrier transponders; on-board signal predistortion in a digital transparent processor;
on-board band-limited memory-polynomial predistortion. #24: "the transponder HPAs are often operated close to
saturation and in multicarrier mode". None concerns arrays.

**25. `lohmeyer2016communication`** (B) — Survey of 18,902 amplifiers on 565 communication satellites (1982–2016):
6428 TWTAs, 2158 SSPAs, the rest unspecified. Useful as the citation for "what amplifiers fly"; the abstract gives
no back-off or linearity numbers. `qureshi2026physics` cites it for "the HPA consumes 80-90% of the satellite bus'
energy"; that figure was not checked against the source.

**26. `cailleux2026spatial`** (B) — ESA authors. Abstract: intermodulation "patterns are highly dependent on beam
configuration for a limited number of beams but progressively converge towards an omnidirectional distribution as
number of beam increases"; also studies frequency-reuse schemes and "the resulting impact on amplifier input back-off
requirements" under "iso-power-flux-density (iso-PFD) operating conditions". Same question as the first part of RQ2, for multibeam communications.

**27. `sandrin1973spatial`** (B) — The original observation for satellite active arrays: with one amplifier per
element and several beams, "the intermodulation products generated by the amplifier amplitude nonlinearities form
beams that, in general, radiate in directions different from the principal beam directions"; third- and fifth-order
product directions are given and an experiment is described.

**28. `mollen2018spatial`** (B) — Terrestrial counterpart. The body (not read beyond a keyword search) uses the
complex Itô generalisation of the Hermite polynomials; `qureshi2026physics` takes its expansion from Mollén's
2018 PhD thesis (its ref. [14]), not from this article. Abstract:
"if the input signal to the amplifiers has a dominant beam, the distortion is beamformed in the same way as that
beam. When there are multiple beams without any one being dominant, it is shown that the distortion is practically
isotropic."

**29. `aghdam2020distortion`** (B) — Terrestrial distortion-aware linear precoding: "conventional linear precoding
techniques steer nonlinear distortions towards the users"; distortion-aware precoders can "reduce, and in single-user
scenarios, even completely remove the distortion transmitted in the direction of the users. This, however, is
achieved at the price of a reduced array gain." Algorithmic ancestor of #13 and #14.

**30. `nokia2016realistic`** — 3GPP RAN4 contribution. Proposes for carrier frequencies above 6 GHz a modified Rapp
model with `G = 16, V_SAT = 1.9 V, p = 1.1, A = −345, B = 0.17, q = 4`, and a measured ninth-order polynomial model
below 6 GHz (from "a commercial 3.5 GHz LTE UE PA"). The request it answers concerns "both UE and BS"; the model
serves New Radio link-level waveform studies and is not a space amplifier. The AM/AM and AM/PM formulas are
embedded as images; only the parameter values were extracted.

**31. `khammassi2024precoding`** — Survey. Sec. V-D: "Most precoding literature for satellites assumes a linear
channel and assesses precoding performance without accounting for non-linearity effects introduced by HPAs."
Sec. V-A: "most of HPAs for satellites utilize the traveling-wave tube amplifier (TWTA) technology". Sec. III-B:
"An active antenna is based on integrated amplifiers within the radiating elements ... an active antenna allows for
a spatially distributed amplification of the signal." The survey's non-linearity section lists predistortion,
symbol-level peak control and constant-envelope precoding; it lists no Bussgang-based distortion-aware design.

**32. `chen2026multibeam`** (B) — Survey of multibeam GEO hardware, resource allocation and precoding. A keyword
search of the full text found TWTA non-linearity named as an implementation limit and per-antenna power constraints
in the optimisation overview; no Rapp, Saleh or Bussgang model appears by name.

### 4.3 Symbol-level and constant-envelope precoding (RQ3)

**33–38. Spano series** (B; problem statements read in `li2020tutorial`, Sec. V-E).
- `spano2016symbol`: max–min fair constructive-interference SLP under per-antenna power constraints for the
  multibeam downlink; motivation: "the non-linear amplifiers should be properly driven in order to reduce the
  detrimental saturation effect".
- `spano2016per`, `spano2019per`: per-antenna power minimisation under quality-of-service constraints; the
  instantaneous per-antenna power peaks are limited. #35 compares "with the conventional minimum mean square error
  precoding approach".
- `spano2017spatial`, `spano2018symbol`: minimisation of the spatial peak-to-average power ratio (across antennas,
  per symbol), and weighted per-antenna power minimisation with a lower bound on per-antenna power. Abstract of #33:
  the schemes "outperform the state-of-the-art symbol-level precoding schemes in terms of spatial peak-to-average
  power ratio, spatial dynamic range, and symbol error rate over nonlinear channels."
- `spano2018papr`: spatio-temporal SLP. Abstract: "previous works have not exploited SLP to improve the dynamic
  properties of the waveforms in the temporal dimension, which are fundamental for non-linear systems."
These works shape the signal so that the amplifier distorts less. They do not model the distortion statistically,
do not optimise the back-off, and (from abstracts and the tutorial) are evaluated by symbol error rate with a
non-linear amplifier characteristic in the loop.

**39. `tsinos2020constant`** (B) — Constant-envelope precoding for a multibeam satellite: "the signals of the
antennas are designed to be of constant amplitude, improving the robustness ... to the nonlinear distortions ...
introduced by the employed on-board Traveling-Wave-Tube-Amplifiers"; fixed or jointly designed on-board beamformer;
saddle-point algorithms. `khammassi2024precoding` reports that it is "compared with linear MMSE precoding". Whether
the comparison is at equal saturation power with a backed-off linear precoder is not known at level B.

**40–41. `domouchtsidis2019symbol`, `domouchtsidis2020constant`** (B) — Constant-envelope and RF-domain SLP by
coordinate descent and Gauss–Newton for large arrays (terrestrial setting): constant envelope "facilitates the use
of power-efficient components, such as phase shifters (PS) and nonlinear power amplifiers".

**47. `mohammed2013per`** (added by the verifier; cited by `khammassi2024precoding` as its ref. [262]) —
Terrestrial multi-user downlink, i.i.d. Rayleigh fading, per-antenna constant envelope, achievable rates.
Conclusion: "the extra total transmit power required by the proposed CE precoder to achieve a given per-user
ergodic information rate is small (usually less than 2 dB for scenarios of interest). Typically, a non-linear
power-efficient amplifier is about 4 − 6 times more power-efficient than a highly linear amplifier"; hence a
base station with constant-envelope inputs "would require 10 log10(4) − 2.0 = 4.0 dB lesser total transmit power
compared to a base station having highly linear power-inefficient amplifiers with high PAPR inputs." This is a
rate-based comparison of constant envelope against Gaussian signalling with an amplifier-efficiency argument.
It has no amplifier model, no back-off optimisation, no distortion-aware linear comparator and no line-of-sight
array; the efficiency ratio is an assumption taken from a reference.

**48. `wei2024exploiting`** (B, added by the verifier) — Terrestrial MU-MISO. Abstract: "the memoryless polynomial
model of nonlinear PAs ... is incorporated into the symbol-level precoding (SLP) design"; evaluated "in terms of
the error-rate performance". An amplifier-aware SLP design, i.e. a third option between D3 and D4. Whether it
compares with distortion-aware block-level precoding is not known at level B.

**42. `alodeh2018symbol`** — Defines the four power metrics used in this literature (Sec. II-A): instantaneous
per-antenna `|x_n[t]|^2`, instantaneous sum, average sum, average per-antenna `[E x x^H]_nn`. "each RF chain usually
has its own amplifier with individual impairments and limitations." Block-level precoding can only constrain the
averages; SLP can constrain the instantaneous values.

**43. `li2020tutorial`** — Sec. V-A: constant-envelope precoding "has to operate on a symbol level, since the phases
of the CE signals are dependent on the information of the data symbols". Sec. V-E: constant-envelope schemes
"achieve the best possible PAPR (unit) at the symbol level"; the Spano schemes aim "not to attain a CE transmission,
but rather to optimize the power dynamics". Gives the three problem statements reproduced in §5.8.

**44–45. `haqiqatnejad2018symbol`, `krivochiza2019fpga`** (B) — SLP for arbitrary constellations with
distance-preserving constructive-interference regions (power minimisation as a quadratic programme), and a
real-time FPGA implementation of SLP as a non-negative least-squares problem per symbol vector. Evidence that SLP
at symbol rate is implementable; no amplifier model in the abstracts.

### 4.4 Nearest sensing-and-communication neighbour inside the same group

**46. `sheemar2026fundamental`** — Monostatic LEO joint communication and sensing (SnT, arXiv Nov 2026). Sections
read: total-power constraint `tr(R_x) <= P_max` (eq. 31b); a single-carrier waveform is chosen "for its low
peak-to-average power ratio at the power-limited satellite amplifier"; amplifier distortion appears only inside a
self-interference residual that is "spatially white at the receiver and proportional to tr(R_x)" (eq. 14). No
per-element constraint and no amplifier model at the transmitter. The detailed assessment belongs to the sensing
clusters; it is listed here because it shows that the same group's sensing paper and its amplifier-aware
communications paper (#14) are still separate.

## 5. Equations the thesis needs, in FORMULATION notation

N elements, K users, `x = W s`, `R_x = W W^H`, `p_n = [R_x]_nn`, amplifier `y_n = f(x_n)`, `R_y = B R_x B^H + C_d`.

### 5.1 Per-element power constraint and the three row-scaling baselines

    D1 constraint:   p_n = [W W^H]_nn <= P/N   for n = 1..N        (christopoulos2014weighted eq. 2–4; shankar2021precoding Sec. III)

Baselines that turn a total-power design W into a per-element-feasible one, with `c_n = (P/N)/p_n`:

    (a) global scaling:     W' = sqrt(min_n c_n) W                 (keeps the beam pattern; "MPC" in eappen2025optimal)
    (b) row clipping:       W' = diag(sqrt(min(1, c_n))) W         (the "re-scaled SPC" of christopoulos2014weighted)
    (c) row normalisation:  W' = diag(sqrt(c_n)) W                 (every element at P/N; "PAR" in eappen2025optimal; what a
                                                                    level-controlled transponder does)

The loss of (a) relative to the total-power design is `10 log10(max_n p_n / mean_n p_n)` dB. It is an upper bound on
the loss of the optimal per-element design D1.

### 5.2 MMSE-PAC precoder (benchmark for D1; diagonal loading found iteratively)

    W = H^H (H H^H + Λ)^{-1},   Λ real diagonal,   Λ (diag(W W^H) − φ I) = 0        (eappen2025optimal eq. 4–5; krivochiza2023end eq. 2–3)

Both papers use square systems (#8: 16x16; #9: 2x2), where the user-side and antenna-side forms coincide in
size. Λ is found iteratively in both. For N ≠ K a per-element dual variable has to sit on the antenna side,
`W = (H^H H + Λ)^{-1} H^H` with Λ of size N. This last sentence is our reading, not a statement found in the
papers; verify it numerically before use. Verifier's remark: even for N = K the two forms are equal only when Λ
is a multiple of the identity, so the printed form with the antenna-side condition is not obviously the
stationarity condition of the per-antenna MMSE problem; check the convention of the cited source (ref. [17] of
#9, ref. [5] of #8, not read) before using it as a benchmark.

### 5.3 Third-order polynomial amplifier (closed-form test case for §3.2)

`f(x) = β1 x + β3 |x|^2 x`. From `you2022massive` eq. (5)–(13), rewritten:

    B   = β1 I + 2 β3 diag(p_1, ..., p_N)
    C_d = 2 |β3|^2 R_x ∘ |R_x|^2                                   (entry-wise; their "U ∘ U ∘ U^T")
    [R_y]_nn = |β1|^2 p_n + 4 Re(β1 β3^*) p_n^2 + 6 |β3|^2 p_n^3

In the series of FORMULATION §3.2 this is `α_0(p) = sqrt(p) (β1 + 2 β3 p)`, `α_1(p) = sqrt(2) β3 p^{3/2}`, `α_q = 0`
for q >= 2. Checked here by a 400,000-sample Monte Carlo run on a 2x2 correlated example: `C_d` agrees with the
closed form to the fourth decimal and `E[d x^H]` is below 3e-4.

### 5.4 General series as written in the nearest paper

`qureshi2026physics` eq. (4)–(8), with odd order n = 2q + 1, their per-element coefficient `a_n^k`, covariance entry
`r_{kk'} = [R_x]_{kk'}` (not normalised; the paper prints the conjugate, see §4.2 entry 14) and `F_n = ((n+1)/2)! ((n−1)/2)! = (q+1)! q!`:

    [C_d]_{kk'} = sum_{n = 3, 5, ...} a_n^k (a_n^{k'})^* F_n r_{kk'} |r_{kk'}|^{n−1}

The conjugate is ours (see §4.2, entry 14). With `r = sqrt(p_k p_k') ρ`, this is FORMULATION §3.2 with
`|α_q(p)| = |a_{2q+1}| p^{q+1/2} sqrt(q! (q+1)!)`; a possible sign `(−1)^q` between the Itô–Hermite and Laguerre
conventions cancels in `α_q α_q^*`. The correspondence of magnitudes is our algebra; confirm it in the unit test
that compares the two forms. Their truncation: 21 odd terms.

### 5.5 Rate metric and DC power model used by the nearest papers

    SINDR_k = |h_k^H B w_k|^2 / ( sum_{j != k} |h_k^H B w_j|^2 + h_k^H C_d h_k + σ_k^2 )      (qureshi2026physics eq. 11; identical to §3.3)

    P_dc,n = sqrt(P_sat) sqrt([R_y]_nn) / η_max,   i.e.   η_n = η_max / sqrt(OBO_n)             (you2022massive eq. 12; qureshi2026physics eq. 12–14)

with `η_max = 0.785` (class B, #14) or 0.3 (#13). The DC-limited alternative of `zheng2012generic` eq. (9) is
`sum_n g^{-1}([R_y]_nn) <= P_dc`.

### 5.6 Soft limiter (own derivation, checked by numerical integration at IBO 0, 3, 6, 10 dB)

Unit gain, `f(x) = x` for `|x| <= A_sat`, else `A_sat x/|x|`; `γ = IBO = A_sat^2 / p` (linear):

    b(γ)       = 1 − e^{−γ} + (sqrt(π γ)/2) erfc(sqrt(γ))
    E|y|^2 / p = 1 − e^{−γ},        OBO = γ / (1 − e^{−γ})

Values: b = 0.7715, 0.9213, 0.9898, 1.0000 at 0, 3, 6, 10 dB. IBO 0 dB corresponds to OBO 2.0 dB. This is the
p → ∞ limit of the Rapp model and a second closed-form test case for the quadrature of §3.2.

### 5.7 Where third-order distortion is radiated for line-of-sight beams (own derivation, checked numerically on 8x8)

Take `R_x = sum_i P_i a(u_i) a(u_i)^H` (independent streams, each a scaled steering vector; per-element power is
then exactly flat, `p_n = sum_i P_i`). Because `a(u) ∘ a(v) ∘ a(w)^* = a(u + v − w)`, the q = 1 term of §3.2 is

    R_x ∘ |R_x|^2 = sum_{i,j,l} P_i P_j P_l a(u_i + u_j − u_l) a(u_i + u_j − u_l)^H.

For one communication beam (P_c, u_c) and one sensing beam (P_s, u_s) the third-order distortion consists of four
beams with weights

    u_c: P_c (P_c^2 + 2 P_s^2),   u_s: P_s (P_s^2 + 2 P_c^2),   2u_c − u_s: P_c^2 P_s,   2u_s − u_c: P_s^2 P_c,

total `(P_c + P_s)^3`. The fraction radiated away from both wanted directions is `P_c P_s / (P_c + P_s)^2`, at most
one quarter (equal powers). The other three quarters or more fall on the user and on the target. This is the
array-factor form of the effect described in `sandrin1973spatial` and it is consistent with the single-dominant-beam
statement of `mollen2018spatial`. It gives RQ2 a prediction to test, and it tells S3 where to look
(`2u_c − u_s`, `2u_s − u_c`, which can leave the service area).

### 5.8 Symbol-level problems (from `li2020tutorial`, per symbol vector x in C^N)

    Constant envelope, interference suppression (eq. 58):   min_θ sum_k | sum_n h_{k,n} e^{jθ_n} − sqrt(E_k) s_k |^2
    Constant envelope, constructive interference, PSK (eq. 59):
        max_{x,t} t   s.t.  h_k^T x = λ_k s_k,   [Re(λ_k) − t] tan θ_th >= |Im(λ_k)|,   |x_n| = sqrt(P_0/N)
    Spano bounded-dynamics SLP (eq. 67):   min_{x,r} r   s.t.  α r^2 <= |x_n|^2 / p_n <= r^2,   |h_k^T x|^2 >= κ_k^2 γ_k σ^2,   arg(h_k^T x) = arg(s_k)
    Spano spatial PAPR (eq. 68):           min_x ||x||_∞^2 / ||x||_2^2   s.t. the same two user constraints

`α` in [0, 1]: "The closer α is to 1, the more the power variations will be limited. Nonetheless, the choice of a
higher value for α also results in a reduction of the degrees of freedom". Design D4 is the case α = 1.

## 6. Payload modelling practice found in this cluster

| Work | Orbit, antenna | Amplifier model | Power constraint | Back-off |
|---|---|---|---|---|
| `zheng2012generic` | GEO, 7 feeds | none for the signal; inverse power characteristic for DC | per-beam, group, DC | not stated; TWTA 80 W saturated |
| `christopoulos2015multicast` | GEO, feed per beam | none | per-antenna, Ptot/Nt | OBO 5 dB in link budget |
| `arapoglou2016dvb` | GEO | none | per beam | OBO 2 dB; 50–100 W saturated per beam |
| `eappen2025optimal`, `krivochiza2023end` | GEO; #8 16 beams on an emulator, #9 two beams live | real or emulated transponder with level control | per-antenna (rows normalised) | #8: results against Psat − OBO, operating point 4.5 dBW; #9: not checked |
| `shankar2021precoding`, `khammassi2024precoding` | GEO reviews | third-order memoryless Volterra, per user | total and per-feed | "large back-off" discussed, no number |
| `zedini2020performance` | GEO | Saleh (TWTA), Rapp (SSPA), scalar Bussgang | total | IBO 25 dB |
| `you2022massive` | LEO, 12x12 | third-order polynomial per element, Bussgang, correlated distortion | total amplifier power | implicit; P_max 6 dBm per amplifier |
| `qureshi2026physics` | LEO, 100 elements, 19 GHz | modified Rapp S = 2 with AM/PM, Hermite series, correlated distortion | per-element input cap | free per element; table from −35 to +30 dB |
| `spano2018symbol` series, `tsinos2020constant` | GEO multibeam | amplifier characteristic in the evaluation loop only | per-antenna instantaneous | not known at level B |
| `sheemar2026fundamental` | LEO, sensing and communication | white residual proportional to tr(R_x) | total | none |

## 7. Done and not done relative to RQ1–RQ3 (communications only)

**RQ1, per-element power.**
Done: problem statement, convex and non-convex solvers for unicast and multicast, MMSE-PAC with iteratively
found diagonal loading, hardware demonstration; the convention "each element may use at most P/N"; the observation that the relaxation is not always
tight for multicast on a line-of-sight linear array; the observation that the constraint matters most when the link
is power-limited.
Not found: the size of the loss for a planar line-of-sight array against angular separation in beamwidths; any LEO
direct-radiating-array study with a per-element constraint as the object of study (the LEO works use total power or
only cap the input).

**RQ2, non-linearity.**
Done for communications: the second-order model of FORMULATION §3.2–3.3 applied to a LEO array with one amplifier
per element (#13 third order; #14 full series with modified Rapp); distortion-aware precoding for energy efficiency
(#13, #15, #17) and for DC-power minimisation under SINDR targets with a per-element cap (#14); the statement that a
distortion-unaware design loses 8–52 % DC power and suffers outage in the scenario of #14; the qualitative rule
that distortion follows a dominant beam and spreads when many beams are active (#26, #27, #28).
Not found: a common back-off optimised as a design variable and reported as a rule for LEO arrays; the distortion
radiated towards a direction that is not a user; out-of-coverage distortion as a metric; verification of the
analytical statistics against a time-domain simulation in the satellite papers read.

**RQ3, constant envelope.**
Done: SLP with instantaneous per-antenna limits and spatial peak-to-average minimisation for multibeam satellites;
constant-envelope precoding for a satellite forward link; real-time SLP hardware.
Not found: a comparison of constant-envelope SLP at saturation with backed-off distortion-aware linear precoding at
equal saturation power, equal array and equal DC power; any such comparison for satellites or for LEO direct
radiating arrays. An achievable-rate comparison of constant envelope against Gaussian signalling does exist for
terrestrial Rayleigh channels (`mohammed2013per`, #47), with an assumed efficiency ratio in place of an
amplifier model; amplifier-aware SLP also exists (`wei2024exploiting`, #48, abstract only).

## 8. Implications for the formulation

1. **Reposition D3.** Its communications core is `qureshi2026physics` (and probably `xiao2024distortion`). The
   thesis must cite both, reproduce the SINDR model as known, and place the contribution in what they lack: the
   sensing direction as a second destination of signal and distortion, the common back-off as a design variable,
   out-of-coverage distortion (S3), and the comparison with D4.
2. **Add a distortion-aware power-minimisation baseline** (problem (15) of #14: minimise DC power subject to SINDR
   targets and a per-element cap). It is the published reference a reviewer will ask for.
3. **RQ1 is likely a small effect except below about one beamwidth.** Independent steering-vector beams give exactly
   flat per-element power (zero loss). A small check made here (8x8, two users, zero-forcing, global scaling (a) of
   §5.1) gives a peak-to-mean per-element power of 3.6, 3.1, 0.9, 0.9, 0.9 dB at separations of 0.25, 0.5, 1, 2,
   4 half-power beamwidths (beamwidth taken as 0.886·2/N in direction cosine, second user displaced along one
   array axis; reproduced by the verifier). The constant 0.9 dB is a property of that grid: with separations
   that are multiples of the null spacing 2/N the same computation gives 3.5, 2.9, 0, 0, 0 dB. These are upper
   bounds for one naive precoder, not results. Plan RQ1 as a baseline
   chapter with a clear threshold statement, not as the headline.
4. **Define both variants of D1 and tie them to hardware.** Inequality `p_n <= P/N` is the optimisation literature;
   equality (row normalisation) is what a level-controlled payload does (#8). Under the class-B model an element
   below P/N is less efficient, so the two variants differ at equal DC power.
5. **Adopt the DC model of §5.5** so that equal-DC-power comparisons use the same formula as #13 and #14.
6. **Use §5.3 and §5.6 as closed-form oracles** in verification step (ii), before the Rapp quadrature. Do not use
   the printed SSPA closed form of `zedini2020performance`.
7. **Use §5.7 as the first analytical result of RQ2** and test it: with two beams at most a quarter of the
   third-order distortion leaves both wanted directions; the intermodulation beams at `2u_c − u_s` and `2u_s − u_c`
   are the natural S3 test points.
8. **State the amplifier parameter source honestly.** Rapp smoothness 2 without AM/PM is in line with #14
   (S = 2) and with the SSPA model of #18, but no measured space-SSPA parameters were found. The 3GPP modified Rapp
   (p = 1.1 with AM/PM) is a terrestrial handset and base-station model. If AM/PM is switched on, the statistics
   depend on the absolute drive level, not on IBO alone (#14); the gain normalisation must then be fixed explicitly.
9. **Fix a back-off reporting convention.** The literature mixes IBO defined on input power (#14, #18) and OBO in
   link budgets (#2, #7). Report both for every operating point; §5.6 gives the conversion for the limiter.
10. **Give D4 a continuum.** Replace the strict constant-envelope constraint by the bounded-dynamics constraint of
    §5.8 with parameter α; α = 1 is D4, α = 0 is unconstrained SLP with a peak limit. This reuses the Spano
    formulation and makes the RQ3 trade-off a curve instead of two points.
11. **Record that RQ3 remains open** in the communications-only literature read here; this is the cleanest novelty
    claim available from this cluster, subject to reading `tsinos2020constant` and `spano2018symbol` in full,
    and it must cite `mohammed2013per` as the existing rate-based constant-envelope comparison (#47) and
    `wei2024exploiting` as amplifier-aware SLP (#48).

## 9. Formulation issues raised by this cluster

These issues were raised against FORMULATION v0.1. Status in v0.2 (checked by the verifier): 1, 2, 3, 5, 6, 7
and 8 are addressed there (one block-level metric in §3.4; pulse-shaping and finite-alphabet checks in §5; D0/D1
tightness argument in §4; class-B DC law and removal of AM/PM in §3.2; reworded §1). Issue 4 is partly
addressed (D2 selection rule in §4; which per-element back-off is reported is still not stated).

1. §3.3 scores every design by `log2(1 + SINDR)` with Gaussian symbols. D4 transmits finite-alphabet symbols and
   uses constructive interference; its literature reports symbol error rate. A common metric for D3 and D4 is
   missing (candidates: mutual information of the chosen constellation estimated by Monte Carlo; or target error rate
   at equal DC power, as in total-degradation studies).
2. RQ3 says constant envelope means "no back-off, no distortion". That holds only at one sample per symbol. After
   pulse shaping the envelope is not constant (`spano2018papr` exists for this reason). Either state the
   symbol-rate assumption, or add an oversampled check.
3. §3.2 assumes Gaussian amplifier inputs. That is exact for `x = W s` with Gaussian s, but the physical signal with
   K = 2 users and PSK/APSK symbols is not Gaussian (#18 invokes the central limit theorem). Verification step (iii)
   should also run finite-alphabet symbols and report the deviation.
4. D2's "one-dimensional search over the common back-off" needs a definition when `p_n` is not flat: a scalar on W
   gives every element a different IBO_n. Say which quantity is reported (mean, worst element).
5. D1 does not say whether the semidefinite relaxation is tight. It is known to fail for multicast on a
   line-of-sight linear array (#1, Remark 4). D1 is unicast plus sensing streams; tightness must be shown or the
   rank reported.
6. §3.5 says "efficiency model η(OBO)" without choosing one; see implication 5.
7. §3.1 lists "modified Rapp with AM/PM" as optional without a parameter source; see implication 8.
8. §1 states that ISAC papers assume linear amplifiers and a total budget. For the communications side this is no
   longer true for LEO (#13, #14). Reword to "satellite ISAC papers".

## 10. Could not reach

- Full texts of the Spano series (#33–#38, #21) and of `tsinos2020constant`: open copies exist only in the
  University of Luxembourg repository (orbilu.uni.lu), which the proxy refuses. Consequence: the evaluation
  conditions of the symbol-level and constant-envelope satellite papers (amplifier model, back-off, baselines) are
  known only from abstracts and from the tutorial #43.
- `xiao2024distortion` (Springer/Science China): no abstract in OpenAlex or Crossref, no arXiv copy found.
- `liou2024minimizing`, `mengali2016joint`, `mengali2016low`, `piazza2014data`, `usman2021digital`,
  `angeletti2020pragmatic`, `domouchtsidis2019symbol`, `domouchtsidis2020constant`, `krivochiza2019fpga`: IEEE Xplore
  not reachable (two of them are open access there).
- `miao2025serving` (mdpi.com), `cailleux2026spatial` (zenodo.org), `lohmeyer2016communication` (Wiley): hosts not
  reachable.
- `sandrin1973spatial`: no open copy.
- Not searched for lack of an index: ESA and industry conference papers on active-array payload linearity
  (noise-power-ratio practice for multicarrier SSPAs), patents, and vendor data sheets. A measured AM/AM and AM/PM
  curve for a Ka-band or S-band space SSPA therefore remains an open input.
- 3GPP TR 38.811 and TR 38.821 were not opened in this cluster (payload parameters are assigned to another cluster).

## 11. Verification

Adversarial check of this note and of `L4.bib`, 2026-12-22, by a second agent. Verifier files:
`/tmp/claude-0/s/956804330469/scratchpad/c3lit/L4/verify/` (API responses, extracted 3GPP text) and
`/tmp/claude-0/s/956804330469/scratchpad/c3lit/L4v/` (scripts).

**Bibliography (46 original entries).**
- 40 entries with a DOI: Crossref record fetched for each; title, authors, venue, volume, issue, pages and year
  compared field by field. 39 match. 1 (`cailleux2026spatial`) has a Zenodo (DataCite) DOI that Crossref does
  not hold; it is verified through OpenAlex only (title, four authors, 2026, abstract).
- 22 arXiv identifiers: arXiv API record fetched; title and authors match the paired DOI entry (preprint titles
  of #7, #31, #42, #43 differ slightly from the published titles). Version numbers in §3 match the latest
  versions, which are the ones on disk.
- `spano2015total`: OpenAlex W2134833890 confirmed (conference paper, no DOI, six authors, abstract present).
- `nokia2016realistic`: header fields confirmed in the downloaded document.
- No entry was removed. No wrong title, author list, year, venue or identifier was found. Oddities that are in
  the sources themselves and are kept: Crossref gives volume 11 (2023) for the 2021 DOI of `krivochiza2023end`;
  Crossref spells "Haqiqtnejad" in `eappen2025optimal`.
- Three entries added (#47–#49), each verified through Crossref and arXiv or OpenAlex.

**Read levels.** All 18 works marked A have their full text on disk (17 arXiv PDFs with extracted text; the 3GPP
document as zip and extracted docx). No downgrade. Entry 31's section label was wrong (see below).

**Quotes.** All quoted passages (about 100 fragments) were searched in the extracted texts and in the API
abstracts after removing whitespace, hyphens and ligatures. All were found in the source the note names. Two
quotes from #14 silently corrected misspellings of the source; §2 now says so.

**Claims checked against the texts and found correct** (numbers are entries of §3): #1 constraint eq. (2)–(4),
Fig. 1 set-up, line-of-sight linear-array example with 0°–45° sweep, Remark 4, and absence of "planar",
"beamwidth", "unicast" and of any amplifier model; #2 Table I/II values; #4 K = 7, eq. (8)–(9), 80 W against
80 dBW, absence of "distortion"; #5 eq. (9) and per-feed constraint; #7 Table 1; #8 eq. (4)–(5), MPC/PAR
definitions, 2–7 dBW axis, 4.5 dBW; #10 total-power sentence and its ref. [33]; #11 array, frequency, orbit, no
user rates; #13 system parameters, eq. (6), (10), (11), (12), numerical values, absence of "Rapp", "back-off",
"per-antenna", "sensing"; #14 every statement of the entry (array, Rapp parameters, eq. (3)–(15), table range,
truncation, DC law, results, reference attributions, absence of any sensing term and of a time-domain check);
#18 eq. (12)–(17), IBO 25 dB; #30 parameters and scope; #31 quotes and the absence of "Bussgang" and
"distortion-aware"; #32 keyword statement; #43 eq. (58), (59), (67), (68) and section labels; #46 eq. (14),
(31b), absence of a per-element constraint; level-B statements for #12, #16, #17, #19–#27, #33–#41, #44, #45
against the abstracts.

**Equations of §5 checked.** §5.3: algebra re-derived and a 400,000-sample Monte Carlo run repeated (agreement to
1e-4 in `C_d`). §5.4: mapping to the formulation's coefficients re-derived. §5.5: SINDR and DC law match the
printed equations. §5.6: closed forms re-derived and integrated numerically (0.7715, 0.9213, 0.9898, 1.0000;
OBO 1.99 dB at IBO 0 dB). §5.7: identity and weights re-derived and checked on an 8x8 array. §5.8: matches the
printed problems. The Zedini check of entry 18 was repeated and holds. The RQ1 numbers of §8 item 3 were
reproduced.

**Wrong or imprecise, now fixed in place.**
1. "Closed-form MMSE-PAC" (§0, §4.1, §5.2, §7): the diagonal loading is found iteratively in both papers.
2. "Both papers use square systems (N = K = 16)" (§5.2) and "GEO, 16 beams" (§6): `krivochiza2023end` is a
   two-terminal 2x2 live test; only `eappen2025optimal` is 16x16, and it is a laboratory emulator.
3. RQ3 gap statement (§0 item 5, §7, §8 item 11): "any achievable-rate comparison" was too strong.
   `mohammed2013per` compares constant envelope with Gaussian signalling by rate and argues with amplifier
   efficiency; it is now cited and the claim is narrowed. `wei2024exploiting` (amplifier-aware SLP) is added.
4. Entry 31: the active-antenna quote is in Sec. III-B, not Sec. II-B.
5. Entry 14: the paper does sweep `p_sat` (Fig. 3); "no back-off sweep" is reworded. The printed definition of
   the covariance entry is the conjugate of the one assumed in §5.4; noted. arXiv comment (accepted at GLOBECOM
   2026 Workshops) added.
6. Entry 28: `qureshi2026physics` cites Mollén's thesis, not this article, for the expansion.
7. Entry 26: "iso-flux" replaced by the abstract's wording.
8. Entry 18 and §0 item 7: IBO 10 and 20 dB are also used; eq. (15) observation added.
9. §8 item 3: the grid behind the RQ1 numbers is stated; the flat 0.9 dB is grid-dependent.
10. Header and §9: the note refers to FORMULATION v0.1; section mapping to v0.2 and the status of the nine
    issues added.
11. `liu2020optimal` added as an earlier satellite beamforming work with an amplifier model that the first pass
    missed.

**Not verified.**
- The search log of §1 (number of queries, zero-hit statements) was not re-run.
- Level-B and level-C works were not read beyond abstracts; the statements "not known at level B" stand.
  `xiao2024distortion`, `tsinos2020constant` and `spano2018symbol` remain unread and remain the three works
  that can change the novelty statements on RQ2 and RQ3.
- The `exp{−2.816}` against `exp(−j2.816)` question in #13 and the missing conjugate in eq. (8) of #14 rest on
  PDF text extraction; the PDFs' typeset equations were not inspected visually.
- The mismatch between the AM/PM parameters of #14 and of the 3GPP document was confirmed as a mismatch; no
  simple rescaling tried by the verifier (input normalised by `V_SAT/G` or by `B`) reproduces −0.315 and 1.137.
- The antenna-side MMSE-PAC form of §5.2 was not tested numerically.
- Negative statements ("no work found") are limited to OpenAlex and arXiv searches; IEEE Xplore, Google Scholar
  and publisher sites were not reachable.

