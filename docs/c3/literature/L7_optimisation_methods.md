# L7 — Optimisation methods for the designs D0 to D4

Literature cluster L7 of the C3 study (payload-aware ISAC transmit design for LEO satellites).
Written 2026-12-22 against `docs/c3/FORMULATION.md` v0.1. BibTeX: `docs/c3/literature/L7.bib`.

Reading guide. Section 0 is the short version. Sections 1 to 3 are the evidence (search log, table of works,
per-work notes with verbatim quotes). Section 4 writes the equations the thesis needs in the notation of the
formulation. Section 5 gives one implementable algorithm per design. Sections 6 to 10 cover solver limits,
the position against RQ1 to RQ3, implications for the formulation, the numerical checks made for this note,
and what could not be reached.

Three kinds of statement appear and are kept apart:

- **[SOURCE]** a statement taken from a work, with read level and location;
- **[DERIVED]** a statement derived in this note from the formulation and standard duality; every such
  statement says whether it was checked numerically (Section 9);
- **[PROPOSAL]** a design or algorithm choice recommended for the thesis.

## 0. Short version

1. D0 of the formulation is, up to unit weights, problem (P4)/(SDR4) of Hua, Xu and Han (2023): maximise the
   minimum beampattern gain subject to per-user SINR and a sum-power constraint, with dedicated sensing signals
   that the users do not cancel. D1 is the same problem with the per-antenna constraint of X. Liu et al. (2020).
   Both are convex after semidefinite relaxation and the relaxation is tight by an explicit rank-one
   construction (X. Liu et al. 2020, Theorem 1; Hua et al. 2023, Propositions 1, 2 and 5). D0 and D1 are
   therefore benchmarks with a global optimum, not contributions.
2. The rank-one construction needs only that the objective and the power constraint depend on the total
   covariance R. It therefore holds for total power, for per-element inequality and for per-element equality.
3. Under total power an optimal solution lies in the span of the user channels and the sensing steering
   vectors, so D0 reduces from N x N to r x r matrices with r <= K + T. Under per-element power this is false
   (1.04 dB loss in a 4 x 4 example). The correct statement is that the optimum lies in that span after an
   unknown per-element amplitude taper, the taper being the inverse of the per-element Lagrange multipliers
   (Yu and Lan 2007; Björnson, Bengtsson, Ottersten 2014, eq. (21)).
4. D1 can still be solved with r x r matrices only: minimise over N per-element prices; for fixed prices the
   problem is a total-power problem after rescaling. Each price vector gives an upper bound; a restricted
   problem in the tapered subspace gives a feasible point. In the 4 x 4 example 60 price updates closed the gap
   to below 10^-4 dB. This avoids the 64 x 64 generic semidefinite program (80 s with SCS, out of memory with
   Clarabel).
5. D3 and D4 are non-convex. The methods with a convergence statement give stationary (KKT) points only:
   augmented Lagrangian with a first-order inner solver (Liu and Boumal 2020, Proposition 3.2) and successive
   convex approximation (Scutari et al. 2017, Theorem 2). No work read here gives a global method for either.
6. A provable upper bound for D2, D3 and D4 is available at no extra cost: the D1 optimum with per-element
   limit P_sat is an upper bound on the sensing gain of every design that sends through amplifiers saturating
   at P_sat, at the same SINR targets (Section 4.10, derived here). The equality version bounds D4.
7. D4 needs a rate metric compatible with Section 3.3 of the formulation. The multi-user-interference-energy
   objective of Mohammed and Larsson, with a free symbol energy, overstates the SINR of Section 3.3 by exactly
   one (Section 4.11). A block-level definition is proposed under which D4 is the D1 problem restricted to
   constant-modulus blocks.
8. The algorithm for constant-modulus symbol-level ISAC with inequality constraints already exists
   (R. Liu et al. 2021: Riemannian augmented Lagrangian with a quasi-Newton inner solver). The algorithm for
   distortion-aware precoding under a Bussgang model also exists (Aghdam et al. 2020: projected gradient,
   20 starting points). The thesis cannot claim either algorithm as new.

## 1. Scope, method and search log

### 1.1 Scope

Covered: downlink beamforming with SINR constraints; per-antenna power constraints; rank of semidefinite
relaxations and rank-one constructions for ISAC with dedicated sensing signals; optimisation on the complex
circle manifold and constant-envelope precoding; augmented Lagrangian and penalty methods; successive convex
approximation; max-min fairness by bisection; first-order alternatives to generic conic solvers.

Not covered here (other clusters): amplifier models and Bussgang theory as such, ISAC metrics, LEO channel and
link budget, satellite payload hardware.

### 1.2 Method

- Existence of every work was checked through an API record (Crossref, OpenAlex or arXiv) or a downloaded file.
- Full texts were obtained only from arXiv (the only reachable full-text host). Each PDF was converted to text
  with page markers; page numbers below refer to the arXiv version named in the table.
- Read levels. **A** = full text held and the listed sections read in full; the remaining sections were not
  read, and nothing is said about them. **B** = abstract only (from OpenAlex, or from the arXiv file when held).
  **C** = title and metadata only. No work was read cover to cover; "A" never means that.
- Quotes are verbatim; only spacing broken by PDF text extraction was normalised.

### 1.3 Search log (all on 2026-12-22)

OpenAlex, `https://api.openalex.org/works?search=<query>&per-page=2..8`, title or topic queries:

| # | Query | Use |
|---|---|---|
| 1 | Optimal and suboptimal transmit beamforming Bengtsson Ottersten | found the 2014 lecture note and the 1999 record |
| 2 | Solution of the multiuser downlink beamforming problem with individual SINR constraints | Schubert, Boche |
| 3 | Linear precoding via conic optimization for fixed MIMO receivers | Wiesel, Eldar, Shamai |
| 4 | Transmitter optimization for the multi-antenna downlink with per-antenna power constraints | Yu, Lan |
| 5 | Rank-constrained separable semidefinite programming with applications to optimal beamforming | Huang, Palomar |
| 6 | Joint transmit beamforming for multiuser MIMO communications and MIMO radar | X. Liu et al. |
| 7 | Optimal transmit beamforming for integrated sensing and communication | Hua et al. |
| 8 | Optimization Algorithms on Matrix Manifolds Absil Mahony Sepulchre | only book reviews; book verified by Crossref |
| 9 | Transmit MIMO radar beampattern design via optimization on the complex circle manifold | Alhujaili et al. |
| 10 | Per-antenna constant envelope precoding for large multi-user MIMO systems | Mohammed, Larsson |
| 11 | Single-user beamforming in large-scale MISO systems with per-antenna constant-envelope constraints doughnut channel | Mohammed, Larsson |
| 12 | Low-PAPR precoding design for massive multiuser MIMO systems via Riemannian manifold optimization | J.-C. Chen |
| 13 | efficient manifold algorithm for constructive interference based constant envelope precoding | F. Liu et al. 2017 |
| 14 | Improved constant envelope multiuser precoding for massive MIMO systems | Chen, Wen, Wong; also Shao et al. |
| 15 | Constant envelope precoding by interference exploitation in phase shift keying-modulated multiuser transmission | Amadori, Masouros |
| 16 | Simple algorithms for optimization on Riemannian manifolds with constraints | Liu, Boumal |
| 17 | Parallel and distributed methods for constrained nonconvex optimization Part I theory | Scutari et al. |
| 18 | A general inner approximation algorithm for nonconvex mathematical programs | Marks, Wright |
| 19 | A unified convergence analysis of block successive minimization methods for nonsmooth optimization | Razaviyayn et al. |
| 20 | Optimal resource allocation in coordinated multi-cell systems Bjornson Jorswieck | monograph (verified by Crossref) |
| 21 | Semidefinite relaxation of quadratic optimization problems (two phrasings) | Luo et al. |
| 22 | On the rank of extreme matrices in semidefinite programs and the multiplicity of optimal eigenvalues | Pataki |
| 23 | Linear multiuser MIMO transceiver design with quality of service and per-antenna power constraints | Tölli et al. |
| 24 | Duality of max-min beamforming with per-antenna power constraints | Dartmann et al. |
| 25 | Distortion-aware linear precoding for massive MIMO downlink systems with nonlinear power amplifiers | Aghdam et al. |
| 26 | Dual-functional radar-communication waveform design: a symbol-level precoding approach | R. Liu et al. |
| 27 | Toward dual-functional radar-communication systems: optimal waveform design | F. Liu et al. 2018 |
| 28 | On probing signal design for MIMO radar Stoica Li Xie | not found by search; verified by Crossref DOI |
| 29 | The non-convex Burer-Monteiro approach works on smooth semidefinite programs | Boumal et al. |
| 30 | Manopt, a Matlab toolbox ...; Pymanopt: a Python toolbox ... | toolboxes |
| 31 | Fractional programming for communication systems Part I power control and beamforming | Shen, Yu |
| 32 | Cramér-Rao bound optimization for joint radar-communication beamforming | F. Liu et al. 2022 |
| 33 | Weighted fair multicast multigroup beamforming under per-antenna power constraints | Christopoulos et al. |
| 34 | Coordinated beamforming for the multicell multi-antenna wireless system Dahrouj Yu | not found by search; not used |
| 35 | Conic optimization via operator splitting and homogeneous self-dual embedding | SCS |
| 36 | Majorization-minimization algorithms in signal processing, communications, and machine learning | Sun et al. |
| 37 | Optimal coordinated beamforming in the multicell downlink with transceiver impairments | Björnson et al. 2012 |
| 38 | An Introduction to Optimization on Smooth Manifolds Boumal | not found by search; verified by Crossref DOI |
| 39 | On augmented Lagrangian methods with general lower-level constraints | Andreani et al. |
| 40 | Clarabel interior-point solver for conic programs with quadratic objectives | Goulart, Chen |
| 41 | integrated sensing and communication nonlinear power amplifier beamforming Bussgang distortion-aware | Zhang et al. |
| 42 | constant modulus waveform ISAC Riemannian manifold SINR constraints augmented Lagrangian | nothing new used |
| 43 | Optimal and Suboptimal Transmit Beamforming (title only) | chapter not indexed by OpenAlex under this title |
| 44 | rank-two beamforming, rank-one solutions, per-antenna power constraint, uplink downlink duality (one long query) | nothing used |

arXiv API, `https://export.arxiv.org/api/query?search_query=...`: `ti:"Distortion-aware linear precoding"`;
`ti:"constructive interference based constant envelope precoding"`;
`ti:"Toward dual-functional radar-communication systems"`; `ti:"constant envelope" AND ti:manifold`;
`ti:"constant modulus" AND ti:"integrated sensing" AND abs:manifold` (no hit); `id_list` look-ups for
2012.13337, 1606.04970, 1603.03236.

Crossref, `https://api.crossref.org/works/<doi>` for every DOI in the table, and two bibliographic searches
(Bengtsson and Ottersten chapter; Björnson and Jorswieck monograph).

arXiv PDFs downloaded (19): 1404.0408, 1912.03420, 2104.11871, 1904.07329, 1201.1634, 1111.3752, 1901.10000,
1410.4754, 1209.2385, 2012.13337, 2108.05043, 1606.04970, 1406.7557, 2101.12530, 1810.03159, 1209.0741,
1802.10192, 1711.05220, 1706.02900.

## 2. Table of works

"CR" = Crossref record for the DOI; "OA" = OpenAlex record; "AX" = arXiv API record; "PDF" = arXiv file
downloaded and its title page read. Keys are those of `L7.bib`.

| Key | Citation | Identifier | Read level | Verified by |
|---|---|---|---|---|
| bengtsson2001optimum | Ottersten, Bengtsson, "Optimum and Suboptimum Transmit Beamforming", Handbook of Antennas in Wireless Communications, CRC Press, 2001 | doi:10.1201/9781420042146.ch18 | C | CR. Cited as "Optimal and suboptimal transmit beamforming" in the reference lists of two downloaded papers (1404.0408 ref. [4], 1209.0741 ref. [6]) |
| bengtsson1999optimal | Bengtsson, Ottersten, "Optimal Downlink Beamforming Using Semidefinite Optimization", 1999, pp. 987–996 | OpenAlex W1642407538 (no DOI) | C | OA (record does not name the conference) |
| schubert2004solution | Schubert, Boche, IEEE Trans. Veh. Technol. 53(1):18–28, 2004 | doi:10.1109/TVT.2003.819629 | B | CR, OA |
| wiesel2006linear | Wiesel, Eldar, Shamai, IEEE Trans. Signal Process. 54(1):161–176, 2006 | doi:10.1109/TSP.2005.861073 | B | CR, OA |
| yu2007transmitter | Yu, Lan, IEEE Trans. Signal Process. 55(6):2646–2660, 2007 | doi:10.1109/TSP.2006.890905 | B | CR, OA |
| huang2010rank | Huang, Palomar, IEEE Trans. Signal Process. 58(2):664–678, 2010 | doi:10.1109/TSP.2009.2031732 | B | CR, OA |
| luo2010semidefinite | Luo, Ma, So, Ye, Zhang, IEEE Signal Process. Mag. 27(3):20–34, 2010 | doi:10.1109/MSP.2010.936019 | B | CR, OA |
| pataki1998rank | Pataki, Math. Oper. Res. 23(2):339–358, 1998 | doi:10.1287/moor.23.2.339 | B | CR, OA |
| bjornson2014optimal | Björnson, Bengtsson, Ottersten, IEEE Signal Process. Mag. 31(4):142–148, 2014 | doi:10.1109/MSP.2014.2312183; arXiv:1404.0408v2 | A (pp. 3–5, 10) | CR, OA, PDF |
| bjornson2013optimal | Björnson, Jorswieck, Found. Trends Commun. Inf. Theory 9(2-3):113–381, 2013 | doi:10.1561/0100000069 | C | CR |
| tolli2008linear | Tölli, Codreanu, Juntti, IEEE Trans. Signal Process. 56(7):3049–3055, 2008 | doi:10.1109/TSP.2008.917034 | B | CR, OA |
| dartmann2013duality | Dartmann, Gong, Afzal, Ascheid, IEEE Trans. Veh. Technol. 62(2):606–619, 2013 | doi:10.1109/TVT.2012.2222946 | B | CR, OA |
| christopoulos2014weighted | Christopoulos, Chatzinotas, Ottersten, IEEE Trans. Signal Process. 62(19):5132–5142, 2014 | doi:10.1109/TSP.2014.2345340; arXiv:1406.7557v1 | A (pp. 2–3, 6–7, 10, 19) | CR, OA, PDF |
| liu2020joint | X. Liu, Huang, Shlezinger, Y. Liu, Zhou, Eldar, IEEE Trans. Signal Process. 68:3929–3944, 2020 | doi:10.1109/TSP.2020.3004739; arXiv:1912.03420v2 | A (pp. 4–8, 14) | CR, OA, PDF |
| hua2023optimal | Hua, Xu, Han, IEEE Trans. Veh. Technol. 72(8):10588–10603, 2023 | doi:10.1109/TVT.2023.3262513; arXiv:2104.11871v4 | A (pp. 5–9, 13–14) | CR, OA, PDF |
| liu2022cramer | F. Liu, Y.-F. Liu, Li, Masouros, Eldar, IEEE Trans. Signal Process. 70:240–253, 2022 | doi:10.1109/TSP.2021.3135692; arXiv:2101.12530v1 | B (file held; theorem headings seen) | CR, OA, PDF |
| stoica2007probing | Stoica, Li, Xie, IEEE Trans. Signal Process. 55(8):4151–4161, 2007 | doi:10.1109/TSP.2007.894398 | C | CR |
| absil2008optimization | Absil, Mahony, Sepulchre, Optimization Algorithms on Matrix Manifolds, Princeton Univ. Press, 2008 | doi:10.1515/9781400830244 | C | CR |
| boumal2023introduction | Boumal, An Introduction to Optimization on Smooth Manifolds, Cambridge Univ. Press, 2023 | doi:10.1017/9781009166164 | C | CR |
| alhujaili2019transmit | Alhujaili, Monga, Rangaswamy, IEEE Trans. Signal Process. 67(13):3561–3575, 2019 | doi:10.1109/TSP.2019.2914884; arXiv:1904.07329v1 | A (pp. 1–2, 4–7) | CR, OA, PDF |
| mohammed2013perantenna | Mohammed, Larsson, IEEE Trans. Commun. 61(3):1059–1071, 2013 | doi:10.1109/TCOMM.2013.012913.110827; arXiv:1201.1634v2 | A (pp. 1, 4, 8–9, 13) | CR, OA, PDF |
| mohammed2012singleuser | Mohammed, Larsson, IEEE Trans. Wireless Commun. 11(11):3992–4005, 2012 | doi:10.1109/TWC.2012.090312.111998; arXiv:1111.3752v2 | B (file held) | CR, OA, PDF |
| chen2014improved | Chen, Wen, Wong, IEEE Commun. Lett. 18(8):1311–1314, 2014 | doi:10.1109/LCOMM.2014.2332346 | B | CR, OA |
| chen2017lowpapr | J.-C. Chen, IEEE Commun. Lett. 21(4):945–948, 2017 | doi:10.1109/LCOMM.2017.2650218 | B | CR, OA |
| liu2017efficient | F. Liu, Masouros, Amadori, Sun, IEEE Signal Process. Lett. 24(10):1542–1546, 2017 | doi:10.1109/LSP.2017.2748230; arXiv:1706.02900v1 | B (file held; abstract and section headings) | CR, OA, PDF |
| amadori2017constant | Amadori, Masouros, IEEE Trans. Wireless Commun. 16(1):538–550, 2017 | doi:10.1109/TWC.2016.2626279 | B | CR, OA |
| shao2019framework | Shao, Li, Ma, So, IEEE Trans. Signal Process. 67(20):5309–5324, 2019 | doi:10.1109/TSP.2019.2937280; arXiv:1810.03159v2 | B+ (abstract; Theorems 1–2, pp. 10–11) | CR, OA, PDF |
| liu2021dualfunctional | R. Liu, M. Li, Q. Liu, Swindlehurst, IEEE J. Sel. Topics Signal Process. 15(6):1316–1331, 2021 | doi:10.1109/JSTSP.2021.3111438; arXiv:2108.05043v1 | A (pp. 1, 5, 8–9) | CR, OA, PDF |
| liu2018toward | F. Liu, Zhou, Masouros, Li, Luo, Petropulu, IEEE Trans. Signal Process. 66(16):4264–4279, 2018 | doi:10.1109/TSP.2018.2847648; arXiv:1711.05220v1 | A (pp. 1, 6–7) | CR, OA, PDF |
| liu2020simple | C. Liu, Boumal, Appl. Math. Optim. 82(3):949–981, 2020 | doi:10.1007/s00245-019-09564-3; arXiv:1901.10000v2 | A (pp. 5–7) | CR, OA, PDF |
| andreani2008augmented | Andreani, Birgin, Martínez, Schuverdt, SIAM J. Optim. 18(4):1286–1309 (online 2007) | doi:10.1137/060654797 | B | CR, OA |
| scutari2017parallel | Scutari, Facchinei, Lampariello, IEEE Trans. Signal Process. 65(8):1929–1944, 2017 | doi:10.1109/TSP.2016.2637317; arXiv:1410.4754v2 | A (pp. 2–4) | CR, OA, PDF |
| marks1978general | Marks, Wright, Oper. Res. 26(4):681–683, 1978 | doi:10.1287/opre.26.4.681 | B | CR, OA |
| razaviyayn2013unified | Razaviyayn, Hong, Luo, SIAM J. Optim. 23(2):1126–1153, 2013 | doi:10.1137/120891009; arXiv:1209.2385v1 | B (file held) | CR, OA, PDF |
| sun2017majorization | Sun, Babu, Palomar, IEEE Trans. Signal Process. 65(3):794–816, 2017 | doi:10.1109/TSP.2016.2601299 | B | CR, OA |
| shen2018fractional | Shen, Yu, IEEE Trans. Signal Process. 66(10):2616–2630, 2018 | doi:10.1109/TSP.2018.2812733; arXiv:1802.10192 | B (file held) | CR, OA, PDF |
| aghdam2020distortionaware | Aghdam, Jacobsson, Gustavsson, Durisi, Studer, Eriksson, arXiv preprint, 2020 | arXiv:2012.13337v2 | A (pp. 7–8, 15–18, 21) | AX, OA, PDF. A journal version was not found through Crossref; none is claimed |
| bjornson2012optimal | Björnson, Zetterberg, Bengtsson, IEEE GLOBECOM 2012, pp. 4775–4780 | doi:10.1109/GLOCOM.2012.6503874; arXiv:1209.0741 | A (pp. 2–4) | CR, OA, PDF |
| zhang2026distortionaware | Zhang, Xiu, Yeoh, Liu, Wu, Wei, IEEE Commun. Lett. 30:682–686, 2026 | doi:10.1109/LCOMM.2025.3649126; arXiv:2507.14018 | B | CR, OA |
| boumal2016nonconvex | Boumal, Voroninski, Bandeira, arXiv 2016 (arXiv record: "In proceedings of NIPS 2016") | arXiv:1606.04970v3 | B+ (abstract; p. 2; Theorem 2, p. 4) | AX, OA, PDF |
| odonoghue2016conic | O'Donoghue, Chu, Parikh, Boyd, J. Optim. Theory Appl. 169(3):1042–1068, 2016 | doi:10.1007/s10957-016-0892-3 | C | CR, OA |
| goulart2026clarabel | Goulart, Chen, Math. Program. Comput. 18(4):1279–1361, 2026 | doi:10.1007/s12532-026-00320-7 | C | CR, OA |
| townsend2016pymanopt | Townsend, Koep, Weichwald, arXiv 2016 (arXiv record: JMLR 17(137):1–5, 2016) | arXiv:1603.03236v4 | C | AX, OA |

Totals: 43 works; 12 at level A (sections listed), 7 further full texts held but used at level B or B+.

## 3. Per-work notes

### 3.1 Downlink beamforming with SINR constraints

**bengtsson2001optimum, bengtsson1999optimal (C).** Not read. Their existence and titles are verified; nothing
is claimed about their content beyond the titles. The semidefinite-relaxation origin usually attributed to
them is used below only through the works that were read (bjornson2014optimal, liu2020joint, hua2023optimal).
Note the title: Crossref has "Optimum and Suboptimum Transmit Beamforming"; reference lists cite it as
"Optimal and suboptimal transmit beamforming". Crossref lists the authors as Ottersten, Bengtsson.

**schubert2004solution (B).** Model: multi-antenna base station, single-antenna users, total transmit power,
individual SINR requirements. Two problems, quoted from the abstract: "P1: maximize the jointly achievable SINR
margin under a total power constraint. P2: minimize the total transmission power while satisfying a set of SINR
constraints." Method, from the abstract: "Problem P1 is solved by minimizing the maximal eigenvalue of an
extended crosstalk matrix", and "the global optimum of the downlink beamforming problem is equivalently
obtained from solving a dual uplink problem". Result claimed: "The optimality and global convergence of the
algorithm is proven and stopping criteria are given." Total power only.

**wiesel2006linear (B).** From the abstract: two criteria, "the transmitted power is minimized subject to
signal-to-interference-plus-noise-ratio (SINR) constraints" and "the worst case SINR is maximized subject to a
power constraint. It is shown that both problems can be solved using standard conic optimization packages."
Also "two simple fixed-point iterations". The second-order-cone form used in Section 4.6 below is taken from
bjornson2014optimal (level A), which cites this paper for it.

**bjornson2014optimal (A, arXiv v2, pp. 3–5 and 10).**
- Model: N antennas, K single-antenna users, w_k beamformers, noise sigma^2. (P1) power minimisation under
  SINR constraints; (P2) a general utility maximisation under total power.
- Convexity (p. 3): "The reformulated SINR constraint in (3) is a second-order cone constraint, which is a
  convex type of constraint [4]–[6], and it is easy to show that Slater's constraint qualification is
  fulfilled [7]." Strong duality and KKT sufficiency follow for (P1).
- Structure (p. 4, eq. (8)): the optimal beamformer of user k is parallel to
  `(I_N + sum_i (lambda_i/sigma^2) h_i h_i^H)^{-1} h_k`, and the multipliers satisfy the fixed-point equations
  `lambda_k = sigma^2 / ((1 + 1/gamma_k) h_k^H (I_N + sum_i (lambda_i/sigma^2) h_i h_i^H)^{-1} h_k)`.
- General power constraints (p. 10, eqs. (20)–(21)): for L constraints `sum_k w_k^H Q_{l,k} w_k <= P_l`,
  "per-antenna constraints are given by L = N and Q_{l,k} being non-zero only at the l-th diagonal element",
  and "it is proved in [6], [7] that the optimal beamforming is
  `W* = (sum_l mu_l Q_{l,k} + (1/sigma^2) H Lambda H^H)^{-1} H P^{1/2}`", with "inactive power constraints have
  mu_l = 0". ([6] is Yu and Lan; [7] is the Björnson–Jorswieck monograph.)
- Consequence used here: with per-antenna constraints the inverse contains diag(mu), so the optimal beamformers
  are not in the span of the channels unless all mu_l are equal.
- The paper has no sensing objective.

**bjornson2013optimal (C).** Not read. It is reference [7] of the lecture note for the proofs of the structure
with general power constraints.

**luo2010semidefinite (B).** Tutorial on semidefinite relaxation; the OpenAlex abstract is the article's closing
summary and names downlink transmit beamforming only as an application "described in [1]". Not used for any
specific claim.

### 3.2 Per-antenna power constraints

**yu2007transmitter (B).** Motivation, from the abstract: "in practical implementations each antenna is equipped
with its own power amplifier and is limited individually by the linearity of the amplifier." Problems: "a
minimum-power beamforming design for downlink channels with a single antenna at each remote user and a
capacity-achieving transmitter design". Result: "the per-antenna downlink transmitter optimization problem may
be transformed into a dual uplink problem with an uncertain noise. This generalizes previous uplink-downlink
duality results and transforms the per-antenna transmitter optimization problem into an equivalent minimax
optimization problem." Not read beyond the abstract; the explicit dual in Section 4.4 is derived in this note
and was checked numerically, it is not copied from the paper.

**tolli2008linear (B).** SINR balancing and rate balancing "with per-antenna or antenna group power
constraints"; for the multi-antenna-receiver transceiver problem the abstract states that "the optimization
problems employed in the linear multiuser MIMO transceiver design are not convex in general" and "the global
optimum cannot be guaranteed". (The single-antenna-user case of the formulation is convex; see Section 4.)

**dartmann2013duality (B).** Max-min beamforming with per-antenna constraints. From the abstract: "if
instantaneous channel-state information (CSI) is available, the MBP has an equivalent quasiconvex form and can
optimally be solved with an efficient algorithm based on a convex solver", and "The surrogate dual problem
combines multiple power constraints to a single power constraint ... Strong duality is proved for
instantaneous and long-term CSI in the form of higher rank spatial correlation matrices." This is the same
device as the price decomposition of Section 4.5; the paper has no sensing term.

**christopoulos2014weighted (A, arXiv v1, pp. 2–3, 6–7, 10, 19).**
- Model: multigroup multicast, N_t antennas, per-antenna constraints `[sum_k w_k w_k^H]_nn <= P_n`, weighted
  max-min SINR. Satellite motivation (p. 2): "Typical per antenna power limited systems can be found in
  multibeam satellite communications [6], where flexible on board payloads are difficult to implement".
- Key structural remark (p. 6): "the per-antenna constraints are not necessarily met with equality ...
  Therefore, the fairness problem is no longer equivalent to the sum power minimization under QoS constraints
  problem." They introduce a min-max per-antenna power problem Q (their eqs. (5)–(6)) and prove
  `1 = Q(F(g,p) g, p)` (Claim 1, p. 7) so that bisection applies.
- Bisection (p. 10): interval [L, U] over the SINR level with L = 0 and U from the best interference-free
  user; at each step the relaxed problem is solved and "If r* < 1, then the lower bound of the interval is
  updated with this value. Otherwise the value is assigned to the upper bound of the interval."
- Rank (p. 19): for Vandermonde (line-of-sight, uniform linear array) channels under a sum-power constraint a
  rank-one solution exists by the Riesz–Fejér theorem; with per-antenna constraints "a rank-1 matrix is
  equivalent in terms of per user received power [22] but not necessarily in terms of per-antenna consumed
  power". Their multicast problem needs Gaussian randomisation; the unicast problem of this thesis does not
  (Section 3.3).
- No sensing objective, no amplifier model.

### 3.3 Rank results for semidefinite relaxation; ISAC with dedicated sensing signals

**huang2010rank (B).** From the abstract: the downlink beamforming problem with SINR, interference and
"individual shaping constraints" is "a separable homogeneous quadratically constrained quadratic program"; "we
study rank-constrained solutions of general separable semidefinite programs (SDPs) and propose rank reduction
procedures to achieve a lower rank solution. Then we show that the SDP relaxation of three classes of optimal
beamforming problem always has a rank-one solution, which can be obtained by invoking the rank reduction
procedures." The explicit rank bound of the paper was not read and is not quoted. Neither liu2020joint nor
hua2023optimal relies on it in the passages read; both use the direct construction below.

**pataki1998rank (B).** The abstract states "upper bounds on the rank of extreme matrices in SDPs". The explicit
bound is quoted here from boumal2016nonconvex (p. 2): "If (SDP) has a compact search space, then it admits a
global optimum of rank at most r, where r(r+1)/2 <= m [Pataki, 1998, Barvinok, 1995]" (m = number of equality
constraints, real symmetric case).

**liu2020joint (A, arXiv v2, pp. 4–8 and 14).** The closest formulation to D1.
- Model: M transmit antennas (their M is the antenna count), K users, transmit signal with K communication
  precoders and M dedicated radar precoders, covariance `R = W_r W_r^H + W_c W_c^H` (eq. (6)).
- Power (p. 4): "we require that the transmit waveform satisfies a per-antenna power constraint, namely, that
  the transmit power of each antenna is identical", `[R]_{m,m} = P_t/M` (eq. (7)); justified by "the common
  practice that radar waveforms should be transmitted with their maximal available power [50]". Equality, not
  inequality. No amplifier model.
- Sensing metric: beampattern `P(theta; R) = a^H(theta) R a(theta)` (eq. (10)) and cross-correlation; loss
  = weighted beampattern matching error plus cross-correlation, a convex quadratic in R.
- Communication: SINR with radar streams counted as interference (eq. (29)); rewritten as the linear constraint
  `(1 + 1/Gamma) h_k^H R_k h_k >= h_k^H R h_k + sigma^2` (eq. (30e)).
- Relaxation (32): variables R, R_1..R_K, constraints `R - sum_k R_k >= 0`, `R_k >= 0`, (30c), (30e).
- **Theorem 1 (p. 7):** "There exists a global optimum for (32), denoted by R~, R~_1, ..., R~_K, satisfying
  rank(R~_k) = 1, k = 1, ..., K." Construction (eq. (33)): `R~ = R^`, `w~_k = (h_k^H R^_k h_k)^{-1/2} R^_k h_k`,
  `R~_k = w~_k w~_k^H`; the radar precoders follow from a Cholesky factor of `R~ - sum_k w~_k w~_k^H` (eq. (34)).
  Proof (Appendix A, p. 14): `h_k^H R~_k h_k = h_k^H R^_k h_k`, and `R^_k - R~_k >= 0` by the Cauchy–Schwarz
  inequality, so the constraints still hold and R is unchanged.
- Caveat (p. 7): "Generally, the global optimum to (32) may not be unique and convex optimization software may
  not give a rank-one solution." The construction must be applied; inspecting the solver output is not enough.
- Complexity (p. 7): "the worst case complexity to solve the QSDP (32) with the primal-dual interior-point
  algorithm in [67], [68] is O(K^6.5 M^6.5 log(1/eps))". A zero-forcing variant reduces it "by a factor of
  K^6.5" (p. 8).

**hua2023optimal (A, arXiv v4, pp. 5–9, 13–14).** The closest formulation to D0.
- Model: N antennas, K users, information beams t_k and a dedicated radar covariance R_d; Type-I receivers
  cannot cancel the radar signal, Type-II can. Sum power: footnote 5 (p. 5) "this paper considers the sum-power
  constraint at the BS versus the per-antenna power constraints in [13]" ([13] = liu2020joint).
- **Problem (P4), p. 7, is D0:** maximise t subject to
  `a^H(theta)(R_d + sum_k t_k t_k^H) a(theta) >= eta_theta t` for theta in a set of angles, Type-I SINR
  constraints, `sum_k ||t_k||^2 + tr(R_d) <= P_0`, `R_d >= 0`. With eta = 1 and the angle set equal to the
  sensing directions this is "max G_s s.t. SINR_k >= gamma_k, tr(R) <= P" of the formulation.
- Rank: Proposition 1 (p. 6) "There always exists a globally optimal solution to problem (SDR1) ... such that
  rank(T~_k) = 1", proved "similarly as in [13, Theorem 1]"; Proposition 5 (p. 8) states the same for (SDR4)
  and (SDR5), the relaxations of (P4) and (P5).
- **Dedicated signals and line of sight.** Proposition 6 (p. 8): the relaxation without radar signal, (SDR6),
  has the same optimal value as (SDR4) (lump R_d into the T_k). Proposition 7 (p. 8): "When the wireless
  channels from the BS to the communication users are LOS (i.e., h_i is given in the form of
  h_i = [1, e^{j phi_i}, ..., e^{j(N-1) phi_i}]^T ...), the SDR of problem (P6.1) (or equivalent (P6)) is tight".
  Their conclusion: "with Type-I receivers, the dedicated radar signals are not needed in this special case
  with LOS communication channels". The proof (Appendix C, pp. 13–14) uses the Riesz–Fejér theorem for a
  uniform linear array and then checks the sum-power constraint by integrating over the angle. It is therefore
  a statement for a uniform linear array and sum power. It was not shown for a planar array (the formulation's
  array) or for per-element power.
- Complexity (p. 9): for the gain-maximisation relaxations, "the worst-case complexity to solve the SSDP with
  the primal-dual interior-point method is O(max{KN+N+1, Q+K+1}^4 (KN+N+1)^{1/2} log(1/eps))
  ≈ O(K^4.5 N^4.5 log(1/eps))", against O(K^6.5 N^6.5 log(1/eps)) for beampattern matching.
- No per-element constraint, no amplifier model.

**liu2022cramer (B; file held).** Cramér–Rao-bound minimisation under SINR constraints. Only the abstract, the
section headings and the opening lines of the theorems were seen; they indicate rank-one results (Theorem 2;
Section "Rank-One Optimal Solution of (35) in the Multi-User Case" with Theorem 4). Relevant if the thesis optimises S2 instead of S1; not read at a level that supports more.

**stoica2007probing (C).** Not read. It is reference [50] of liu2020joint for the equal-per-antenna-power
practice and the beampattern loss.

### 3.4 Constant-modulus designs, the complex circle manifold, constant-envelope precoding

**absil2008optimization, boumal2023introduction (C).** Standard references for Riemannian optimisation
(tangent space, retraction, Riemannian gradient, convergence of line-search and trust-region methods on
manifolds). Not read here. The circle-manifold formulas used in Section 4.7 are quoted from
alhujaili2019transmit and liu2021dualfunctional, which were read.

**alhujaili2019transmit (A, arXiv v1, pp. 1–2, 4–7).**
- Problem: MIMO radar beampattern matching, a quadratic `x^H P x - q^H x - x^H q + r` in the stacked waveform
  x of length L = MN, subject to `|x| = 1` entry-wise ("complex circle manifold").
- Projection onto the tangent space (eq. (19), p. 5): `P_{T_z S^L}(w) = w - Re{w* ⊙ z} ⊙ z`.
  Retraction (eq. (20), p. 5): `R(w) = w ⊙ 1/|w|`.
- Algorithm (pp. 5–6): project the negative gradient, take a step beta on the tangent space, retract.
- Guarantee (Lemmas 3.1–3.3, p. 6): with a regularised cost `x^H (P + gamma I) x ...`,
  `0 < beta < 1/lambda_{P+gamma I}` and `gamma >= (L/8) lambda_P + ||q||_2` (as read from the extracted text of
  eq. (25)), the cost sequence "is
  non-increasing ... and converges to a finite value f*". The abstract says "convergence to a local minima";
  the lemmas read establish monotone decrease and convergence of the cost value for a quadratic cost.
- Limitation stated by the authors (p. 7): "the guarantees provided here may not necessarily generalize to
  other non-convex manifolds." A second constraint (orthogonality) is handled by a penalty term added to the
  cost (eq. (26), p. 7), not by a second manifold.
- Radar only; no users.

**mohammed2013perantenna (A, arXiv v2, pp. 1, 4, 8–9, 13).**
- Model (eq. (1), p. 4): `x_i = sqrt(P_T/N) e^{j theta_i}`, user k receives
  `y_k = sqrt(P_T/N) sum_i h_{k,i} e^{j theta_i} + w_k`. The constant envelope holds per symbol.
- Design problem (eq. (12), p. 8): choose the phases to minimise the multi-user-interference energy
  `g(Theta, u) = sum_k | (1/sqrt(N)) sum_i h_{k,i} e^{j theta_i} - sqrt(E_k) u_k |^2`.
- Nature (p. 8): "This NLS problem is non-convex and has multiple local minima. However, as the ratio N/M
  becomes large ... the value of the objective function g(Theta, u) at most local minima has been observed to
  be small" (their M = number of users).
- Algorithm (eq. (13), p. 9): cyclic exact minimisation over one phase at a time, closed form
  `theta_{q+1} = pi + arg( sum_k (h*_{k,q+1}/sqrt(N)) [ (1/sqrt(N)) sum_{i != q+1} h_{k,i} e^{j theta_i} - sqrt(E_k) u_k ] )`,
  all angles initialised to 0, "terminated after a pre-defined number of iterations". Complexity O(MN) per
  the abstract.
- Result (p. 13, i.i.d. Rayleigh channel, 2 bit per channel use per user): "the extra total transmit power
  (power gap) required under the more stringent per-antenna CE constraint is small (1.7 dB)" against the
  sum-capacity bound under an average total power constraint.
- All quantitative results are for i.i.d. Rayleigh fading. Nothing in the pages read addresses a line-of-sight
  channel with a few closely spaced users, which is the formulation's case.

**mohammed2012singleuser (B; file held).** Single user. From the abstract: with per-antenna constant envelope
"the effective channel seen by the receiver is a SISO AWGN channel with its input constrained to lie in a
doughnut-shaped region", "an O(N) array power gain is achievable", and constant-envelope inputs with efficient
amplifiers "would require significantly less total TX power when compared to using highly linear
(power-inefficient) amplifiers with high PAPR inputs". This is the single-user form of RQ3.

**chen2014improved (B).** Same least-squares problem as Mohammed and Larsson, solved by cross-entropy
optimisation; the abstract states the problem "is non-convex and has multiple local minima" and that the
method "significantly outperforms the conventional gradient descent (GD) based constant envelope precoding".

**chen2017lowpapr (B).** Riemannian manifold optimisation for the same problem; the abstract claims "nearly the
same performance of the conventional sequential gradient descent-based solver, but the complexity is
considerably reduced". No optimality claim.

**liu2017efficient (B; file held).** Constant-envelope precoding with constructive interference. Abstract: the
non-differentiable objective is smoothed and mapped "onto a Riemannian manifold. By using the Riemmanian
conjugate gradient (RCG) algorithm, a local minimizer can be efficiently found". Section headings show an
oblique-manifold formulation with an Armijo step. Local solution only.

**amadori2017constant (B).** Constant-envelope precoding for PSK with interference exploitation; two variants in
the abstract: per-antenna power "fixed to a specific value", and a "two-step approach, where we first relax the
power constraints to be lower than a defined parameter and then enforce CEP transmission". The second is the
relax-then-project heuristic used below as an initialisation.

**shao2019framework (B+, arXiv v2, abstract and pp. 10–11).** One-bit and constant-envelope precoding, symbol
error probability metric. Method: relax the modulus set to its convex hull and add a negative square penalty
`-lambda ||u||^2`. Theorem 1 (p. 10): if f is Lipschitz, "there exists a constant lambda_bar > 0 such that for
any lambda > lambda_bar, any (globally) optimal solution to Problem (20) is also a (globally) optimal solution
to Problem (19); the converse is also true", with "lambda_bar = L for the CE case". Theorem 2 (p. 11): if the
gradient of f is Lipschitz, for lambda > L/2 "any locally optimal solution to Problem (20) must be a feasible
solution to Problem (19)". An alternative to manifold methods that keeps a convex constraint set.

**liu2018toward (A, arXiv v1, pp. 1, 6–7).** Dual-functional waveform design by minimising multi-user
interference under radar constraints. Constant-modulus version (eq. (31), p. 6):
`min ||H~ x - s||^2 s.t. arg x(n) in [l_n, u_n], |x(n)| = 1`, which they call "non-convex, and NP-hard in
general". Method: branch and bound with a convex-hull relaxation for the lower bound (p. 7). Abstract: "we
propose a branch-and-bound algorithm that obtains a globally optimal solution and derive its worst-case
complexity". This is the only global method for a constant-modulus design among the works read. It is for the
least-squares objective, one symbol vector at a time; its cost at N = 64 was not assessed.

**liu2021dualfunctional (A, arXiv v1, pp. 1, 5, 8–9).** The closest algorithm to D4.
- Constraint (eq. (9), p. 5): `|x_m[n]| = sqrt(P_tot/M)` for every antenna and time slot; "this
  constant-modulus power constraint holds at the symbol level (i.e., for each time slot), and thus guarantees
  an extraordinarily low peak-to-average power ratio (PARR), which is earnestly pursued in commercial radar
  systems employing low-cost and non-linear amplifiers" (p. 5; "PARR" as printed).
- Problem (eq. (10)): minimise the squared beampattern matching error subject to constructive-interference
  constraints for PSK users (10b) and (10c). Reformulated (eq. (15)) as a quartic objective
  `sum_l |x^H A_l x|^2` with linear inequality constraints `Re{h~_i^H x} >= gamma_i` and the modulus constraint.
- Algorithm 2 (pp. 8–9): complex circle manifold with tangent space
  `T_x M_cc = { z : Re{z ⊙ x*} = 0 }` (eq. (39)); augmented Lagrangian
  `L(x, rho, mu) = sum_l |x^H A_l x|^2 + (rho/2) sum_i max{0, mu_i/rho + gamma_i - Re{h~_i^H x}}^2` (eq. (41));
  inner solver Riemannian BFGS.
- From the abstract: the manifold algorithm "provides a much faster solution at the price of a slight
  performance loss" against their penalty-dual-decomposition algorithm. No optimality guarantee is claimed in
  the pages read.
- Differences from D4: the amplifier is not modelled (constant modulus is assumed sufficient), the
  communication metric is a constructive-interference margin for PSK, not a rate, and no linear-precoding
  design under a non-linear amplifier is compared.

### 3.5 Augmented Lagrangian and penalty methods

**liu2020simple (A, arXiv v2, pp. 5–7).**
- Problem: minimise f over a manifold M subject to `g_i(x) <= 0`, `h_j(x) = 0`.
- Augmented Lagrangian (eq. (9), p. 5):
  `L_rho(x, lambda, gamma) = f(x) + (rho/2) [ sum_j (h_j(x) + gamma_j/rho)^2 + sum_i max{0, lambda_i/rho + g_i(x)}^2 ]`.
- Algorithm 1 (p. 6): approximately minimise L_rho on M to tolerance eps_k; update
  `lambda_i <- clip(lambda_i + rho g_i(x))`; shrink eps_k by a factor; increase rho by theta_rho unless the
  constraint violation shrank by the factor theta_sigma. Their experiments use theta_sigma = 0.8.
- Guarantees (p. 7). Proposition 3.1: if every subproblem is solved to global optimality within eps_k, every
  limit point "is a global minimizer". Proposition 3.2: if the subsolver returns points with
  `||grad L|| <= eps_k` "and if the sequence {x_k} has a limit point x in Omega where LICQ is satisfied, then x
  satisfies KKT conditions". The authors add: "most Riemannian optimization methods only return approximately
  first- or second-order approximate stationary points."
- The Euclidean space is a manifold, so the same statements cover D3 with no manifold.

**andreani2008augmented (B).** The Euclidean source of the safeguarded method: "Global convergence is proved
using the constant positive linear dependence constraint qualification", with "the spectral projected gradient
method for solving the subproblems". Cited by liu2020simple as [5].

### 3.6 Successive convex approximation, majorisation, fractional programming

**scutari2017parallel (A, arXiv v2, pp. 2–4).**
- Problem P: minimise a smooth non-convex U over a convex set K subject to non-convex smooth constraints
  `g_j(x) <= 0`.
- Requirements on the constraint surrogates (Assumption 3, p. 2): "C1) g~_j(•; y) is convex ... C2)
  g~_j(y; y) = g_j(y) ... C3) g_j(x) <= g~_j(x; y) ... C5) ∇g_j(y) = ∇g~_j(y; y)". The objective surrogate
  must be strongly convex with the right gradient (B1–B3) but "need not be a tight global upper bound".
- Theorem 2 (p. 3): (a) iterates stay feasible; (b) with a step size bounded away from zero and the stated
  condition, "{x^nu} is bounded and each of its limit points is a stationary point of problem P".
- Generic surrogate (Example 1, p. 4): if the gradient of g_j is Lipschitz with constant L,
  `g~_j(x; y) = g_j(y) + ∇g_j(y)^T (x - y) + (L/2) ||x - y||^2 >= g_j(x)`. Example 3: for a
  difference-of-convex g_j, linearise the concave part.
- A feasible starting point is required.

**marks1978general (B).** The original inner-approximation scheme: "A sequence of approximating convex programs
are solved" to locate Kuhn–Tucker points of non-convex programs.

**razaviyayn2013unified (B; file held).** Block successive upper-bound minimisation; abstract: convergence
conditions for inexact block coordinate descent with "locally tight upper bounds", unifying "the difference of
convex functions (DC) method" and others. Objective-only (no non-convex constraints in the abstract).

**sun2017majorization (B).** Tutorial on majorisation–minimisation with a catalogue of upper bounds.

**shen2018fractional (B; file held).** Quadratic transform for sums of ratios: "recasting the original nonconvex
problem as a sequence of convex problems ... with provable convergence to a stationary point". Useful only if a
sum-rate objective is introduced; the formulation uses SINR constraints.

### 3.7 Distortion in the optimisation problem

**aghdam2020distortionaware (A, arXiv v2, pp. 7–8, 15–18, 21).** The closest algorithm to D3.
- Model: B antennas, U users, polynomial amplifier of order 2K+1 per antenna, Gaussian symbols. Bussgang
  decomposition `f(x) = G x + e` (eq. (6)), `G(P) = sum_k (k+1)! A_{2k+1} diag(C_x)^k` (eq. (9)), distortion
  covariance `C_e(P) = sum_{k=1}^K L_k (C_x ⊙ |C_x|^{2k}) L_k^H` (eq. (12)), `C_x = P P^H`. Remark (p. 8):
  "if the channel input x has correlated entries, then the distortion will be spatially correlated."
  This is the polynomial special case of Section 3.2 of the formulation.
- Problem (29), p. 15: maximise the sum rate over the precoder P at fixed total radiated power; a second
  problem adds per-antenna limits `E|f_b(x_b)|^2 <= rho_max,b` (eq. (34), p. 18).
- Algorithm 1 (p. 16): projected gradient ascent, `P~ = [P + mu ∇_P R_sum(P)]^+`, where the projection is a
  rescaling to the power constraint; accept the step if the rate increases, otherwise halve the step. For
  per-antenna limits the rescaling is per row, "carried out only if the per-antenna power constraint is
  violated" (p. 18).
- Guarantee (p. 17): "Due to the non-convexity of the problem, Algorithm 1 does not provide global optimality
  guarantees, i.e., it can return a local maximum. To increase the likelihood of Algorithm 1 to converge to
  the global maximum, we repeat it with multiple initializations ... Including the conventional precoding
  matrices, i.e., MRT and ZF, among the set of initializations ... guarantees that the DAB precoder does not
  perform worse than these precoders." Simulations use "20 initializations" (p. 21).
- No sensing objective; sum rate rather than SINR constraints; no bound on the optimum.

**bjornson2012optimal (A, arXiv, pp. 2–4).** The convex special case.
- Distortion model (eq. (2), p. 2): transmit distortion uncorrelated between antennas, with standard deviation
  `c_{m,n} = eta(||T_n W_m||_F)` at antenna n, eta increasing; no gain compression term.
- Theorem 1 (p. 3): "If eta(·) and nu(·) are monotonic increasing convex functions, then (P1) can be
  reformulated into the following convex optimization problem", with second-order-cone SINR constraints
  (eq. (11)) and `eta(||T_n W_m||_F) <= t_{m,n}` (eq. (12)).
- Corollary 1 (p. 4): the max-min problem "can be solved by bisection"; "Since each subproblem is convex and
  bisection has linear convergence, we conclude that the FPO problem with transceiver impairments is
  quasi-convex".
- Theorem 2 (p. 4): the optimal beamforming direction keeps the structure
  `(sum_k lambda Q + sum mu h h^H + sum_n tau_n T_n)^{-1} h`.
- The convexity rests on the distortion being spatially white. In the formulation the distortion covariance
  C_d is beamformed, so this theorem does not apply to D3. It gives a convex intermediate design if C_d is
  replaced by its diagonal.

**zhang2026distortionaware (B).** ISAC with amplifier distortion and hybrid beamforming; from the abstract: a
rate and sensing-mutual-information problem, solved "by alternatively solving three sub-problems using manifold
optimization (MO) and our derived closed-form solutions". Evidence that distortion-aware ISAC beamforming exists
as a topic; details belong to the cluster on amplifier-aware ISAC. Not read beyond the abstract.

### 3.8 Solvers and low-rank factorisation

**boumal2016nonconvex (B+, arXiv v3, abstract, p. 2, Theorem 2 on p. 4).** Burer–Monteiro factorisation
`X = Y Y^T` with Y of size n x p. Theorem 2: for a semidefinite program with m equality constraints,
`p(p+1)/2 > m`, a compact search space and a smooth manifold of feasible factors, "for almost all cost matrices
C ..., any second-order critical point of (P) is globally optimal." Stated for equality-constrained programs
with a linear cost; D1 has inequality SINR constraints and a max-min objective, so the theorem does not apply
directly. It motivates the factorised first-order route, whose optimality is certified here by the dual test of
Section 4.4 instead.

**odonoghue2016conic, goulart2026clarabel (C).** The two generic conic solvers available in the project
environment (SCS, Clarabel). Cited for identification only.

**townsend2016pymanopt (C).** Python toolbox for manifold optimisation with automatic differentiation. Not
needed: the circle manifold reduces to unconstrained phases (Section 4.7).

## 4. Equations in the notation of FORMULATION.md

Symbols as in the formulation: N elements, K users, T sensing directions, `h_k = sqrt(beta_k) a(u_k)`,
`a_t = a(u_t)`, `W = [w_1 ... w_K, W_s]` with `W_s` in C^{N x M}, `R_x = W W^H`, `p_n = [R_x]_nn`,
`R_y = B R_x B^H + C_d`. Additional symbols: `R_k = w_k w_k^H`, `R_s = W_s W_s^H`,
`V = [h_1 ... h_K, a_1 ... a_T]` (N x (K+T)), `r = rank(V)`, `D(mu) = diag(mu_1..mu_N)`,
`A(nu) = sum_t nu_t a_t a_t^H`.

### 4.1 Two identities used throughout [DERIVED, elementary]

    interference + distortion at user k  =  h_k^H R_y h_k - |h_k^H B w_k|^2 ,

    SINDR_k = |h_k^H B w_k|^2 / ( h_k^H R_y h_k - |h_k^H B w_k|^2 + sigma_k^2 ) ,

because `R_y = sum_j B w_j w_j^H B^H + B R_s B^H + C_d`. With a linear amplifier (B = I, C_d = 0) this is the
SINR of liu2020joint, eq. (29). The SINR constraint `SINR_k >= gamma_k` is equivalent to

    (1 + 1/gamma_k) h_k^H R_k h_k  >=  h_k^H R h_k + sigma_k^2 ,      R = sum_j R_j + R_s ,       (C-k)

which is linear in (R, R_k) (liu2020joint, eq. (30e)).

### 4.2 D0 and D1 as semidefinite programs, and the rank-one recovery [SOURCE: liu2020joint, hua2023optimal]

    maximise    tau
    over        R, R_1..R_K (Hermitian N x N), tau
    subject to  a_t^H R a_t >= tau,                    t = 1..T
                (C-k),                                 k = 1..K
                R - sum_k R_k >= 0,   R_k >= 0
    D0:         tr(R) <= P
    D1:         [R]_nn <= P/N for all n     (D1-ineq)      or      [R]_nn = P/N for all n     (D1-eq)

Recovery (liu2020joint, eq. (33)–(34)): from any optimal (R, R_k),

    w_k = R_k h_k / sqrt(h_k^H R_k h_k),      R_s = R - sum_k w_k w_k^H >= 0,      W_s = any factor of R_s .

The point (R, w_k w_k^H) is feasible with the same R, hence optimal. [DERIVED] The proof uses only that the
objective and the power constraint are functions of R, so it holds for D0, D1-ineq and D1-eq alike, and for any
sensing objective that depends on R only (S1, and S2 as a function of R).

The number of sensing streams is not a design parameter: M = rank(R_s) is an output. In the two-user 4 x 4
checks of Section 9, `tr(R_s)/P` was about 10^-5 for both D0 and D1, i.e. no dedicated stream was used.

### 4.3 Exact reduction of D0 to r x r matrices [DERIVED; checked numerically]

Let `U` in C^{N x r} be an orthonormal basis of span(V) and `Pi = U U^H`. If (R, R_k) is feasible for D0 then
(Pi R Pi, Pi R_k Pi) is feasible with the same objective: `Pi h_k = h_k` and `Pi a_t = a_t` leave every
quadratic form in (C-k) and in the objective unchanged; `Pi (R - sum R_k) Pi >= 0`; and
`tr(Pi R Pi) <= tr(R)`. Hence D0 has an optimal solution of the form `R = U Z U^H`, `R_k = U Z_k U^H`, and D0
is equivalent to the same program in (Z, Z_k) of size r <= K + T with channels `U^H h_k`, steering vectors
`U^H a_t` and `tr(Z) <= P`.

The argument fails for D1 because `[Pi R Pi]_nn <= [R]_nn` does not hold element by element. Section 9 shows a
1.04 dB loss when D1 is restricted to span(V).

### 4.4 Dual of D1, structure of its optimum, and an optimality certificate [DERIVED; checked numerically]

Multipliers: `nu_t >= 0` for the T gain constraints, `lambda_k >= 0` for (C-k) written as
`h_k^H R_k h_k / gamma_k - sum_{j != k} h_k^H R_j h_k - h_k^H R_s h_k - sigma_k^2 >= 0`, `mu_n >= 0` for the
per-element constraints (free sign for D1-eq). Maximising the Lagrangian over tau, R_k >= 0, R_s >= 0 gives

    minimise    (P/N) sum_n mu_n - sum_k lambda_k sigma_k^2
    subject to  sum_t nu_t = 1,
                M_k := D(mu) - A(nu) + sum_{j != k} lambda_j h_j h_j^H - (lambda_k/gamma_k) h_k h_k^H  >= 0,   k = 1..K.

(The condition from R_s, `D(mu) - A(nu) + sum_j lambda_j h_j h_j^H >= 0`, is implied by any one M_k >= 0.)
For D0 replace D(mu) by `mu_0 I` and the first term of the objective by `mu_0 P`. Slater's condition holds
whenever the SINR targets are strictly feasible, so the optimal values coincide.

Consequences.

1. *Tapered span.* Complementary slackness `M_k w_k = 0` gives `D(mu) w_k` in span(V): for mu > 0,
   `w_k = D(mu)^{-1} V c_k`. With line-of-sight channels, each optimal beam is a combination of the K + T
   steering vectors multiplied by one common real amplitude taper `1/mu_n`. This is eq. (21) of
   bjornson2014optimal specialised to per-element constraints, extended by the sensing term A(nu).
2. *Sensing streams are zero-forced at the users.* Complementary slackness for R_s reads
   `R_s (D(mu) - A(nu) + sum_j lambda_j h_j h_j^H) = 0`, and that matrix is
   `>= lambda_k (1 + 1/gamma_k) h_k h_k^H` for every k. Hence `h_k^H R_s h_k = 0` for every user with
   `lambda_k > 0`: at the optimum of D0 or D1 a dedicated sensing stream causes no interference to any user
   whose SINR constraint is active.
3. *Certificate for a first-order solution.* Given a primal feasible W with multiplier estimates
   (lambda, mu, nu) (for example from an augmented Lagrangian run), normalise nu to sum 1 and compute
   `eps = max_k max(0, -lambda_min(M_k))`. Then `mu' = mu + eps` is dual feasible, and

       G_s(W)  <=  optimum of D1  <=  (P/N) sum_n (mu_n + eps) - sum_k lambda_k sigma_k^2 .

   The gap between the two ends is a rigorous optimality certificate that needs K eigenvalue computations of
   N x N matrices and no semidefinite solver. It works at N = 256.

### 4.5 Solving D1 with r x r matrices: per-element prices [DERIVED; checked numerically]

For mu in R^N with mu > 0 define the single-constraint relaxation

    g(mu) = max { tau : gain constraints, (C-k), R >= sum R_k, R_k >= 0, sum_n mu_n [R]_nn <= (P/N) sum_n mu_n } .

- `g(mu) >= optimum of D1-ineq` for every mu (the per-element constraints imply the weighted one).
- `inf_{mu > 0} g(mu) = optimum of D1-ineq` (Lagrangian duality on the per-element constraints; this is the
  "surrogate dual" of dartmann2013duality and the minimax form of yu2007transmitter, here with a sensing
  objective). g is invariant to scaling of mu; its sublevel sets are convex cones.
- For fixed mu the substitution `R' = D^{1/2} R D^{1/2}`, `h'_k = D^{-1/2} h_k`, `a'_t = D^{-1/2} a_t` turns
  the weighted constraint into `tr(R') <= (P/N) sum mu_n`. That is D0 for the scaled vectors, so Section 4.3
  applies: g(mu) costs one r x r program.
- Price update: raise mu_n where `[R(mu)]_nn > P/N`, lower it elsewhere, renormalise. The update used in the
  check was `mu_n <- mu_n exp( s_i ([R]_nn N/P - 1) )`, `s_i = 0.5/sqrt(i+1)`, then `sum mu_n = N`.
- Feasible point: solve D1 restricted to the tapered subspace `orth(D(mu)^{-1} V)` (r x r variables, N linear
  diagonal constraints). Its value is a lower bound; g(mu) is an upper bound.

D1-eq: if the D1-ineq solution has every element at P/N (it did in the 4 x 4 checks), it is also the D1-eq
solution. Otherwise D1-eq has a lower optimum and free-sign prices; use the full program at N = 64 or the
factorised method with the certificate of Section 4.4.

### 4.6 Second-order-cone form and max-min fairness by bisection [SOURCE: bjornson2014optimal p. 3; bjornson2012optimal Cor. 1; christopoulos2014weighted p. 10]

In terms of W, with the phase of each w_k chosen so that `h_k^H w_k` is real and non-negative, (C-k) is

    sqrt(1 + 1/gamma_k) h_k^H w_k  >=  || [ h_k^H W , sigma_k ] ||_2 ,

a second-order-cone constraint. It makes the feasibility of a given SINR vector a convex question in W, with no
semidefinite variable. It does not make D0 convex in W, because the objective `min_t ||W^H a_t||^2` is a convex
function being maximised; that is why Section 4.2 uses the lifted form.

Pareto front (minimum rate against G_s). [PROPOSAL] Set `gamma_k = gamma` for all k and sweep gamma on a grid
from 0 to `gamma_max`. Each grid point is one convex problem and gives one point `(log2(1 + gamma), G_s*(gamma))`.
`gamma_max` is the max-min SINR without sensing; it comes from bisection on gamma with the second-order-cone
feasibility problem under the same power constraint:

    lo = 0,  hi = min_k beta_k N P / sigma_k^2   (one user, whole array)
    repeat:  gamma = (lo + hi)/2;  if feasible then lo = gamma else hi = gamma
    until (hi - lo) <= eps_rel * lo .

The number of steps is `ceil(log2((hi - lo)/tolerance))`. Bisection is needed only for this end point and for
the inverse question (largest gamma at a required sensing gain); the front itself needs no bisection.
Note from christopoulos2014weighted (p. 6): under per-antenna constraints the constraints "are not necessarily
met with equality", so the max-min problem must be posed directly and not through a sum-power minimisation.

### 4.7 Constant-modulus set [SOURCE: alhujaili2019transmit eqs. (19)–(20); liu2021dualfunctional eq. (39)]

For a block X in C^{N x L} with `|X_nl| = A`:

    tangent space        T_X = { Z : Re{ Z ⊙ conj(X) } = 0 }
    projection           P_X(G) = G - Re{ G ⊙ conj(X) } ⊙ X / A^2
    retraction           Retr_X(Z) = A (X + Z) ⊘ |X + Z|
    Riemannian gradient  grad f(X) = P_X( ∇f(X) ),   ∇f = Euclidean gradient with respect to conj(X).

Equivalent unconstrained form: `X = A exp(j Theta)`, Theta in R^{N x L}; then
`∂f/∂Theta = 2 Im{ conj(X) ⊙ ∂f/∂conj(X) }` up to the convention used for the complex gradient, and any
unconstrained quasi-Newton method applies. The sign and conjugation convention of an automatic-differentiation
library must be confirmed by a finite-difference test before use.

### 4.8 Augmented Lagrangian for D3 and D4 [SOURCE: liu2020simple eq. (9), Algorithm 1]

Write the problem as `min f(z) s.t. c_i(z) <= 0`, z = (W, tau) for D3 or (Theta, tau) for D4, with
`f = -tau`,

    c_t(z) = ( tau - a_t^H R(z) a_t ) / (N P_ref),                                              t = 1..T
    c_k(z) = ( gamma_k ( h_k^H R(z) h_k - S_k(z) + sigma_k^2 ) - S_k(z) ) / sigma_k^2 ,          k = 1..K

where S_k is the useful power (`|h_k^H B w_k|^2` in D3) and R is the covariance used for sensing. The
cross-multiplied form avoids ratios; the scalings make the constraints dimensionless. Then

    L_rho(z, lambda) = f(z) + (rho/2) sum_i max{0, lambda_i/rho + c_i(z)}^2 ,
    lambda_i <- min( lambda_max, max(0, lambda_i + rho c_i(z)) ) ,
    rho <- theta_rho rho   unless   max_i |max(c_i, -lambda_i/rho)|  fell by the factor theta_sigma .

### 4.9 What successive convex approximation would need for D3 [SOURCE: scutari2017parallel; DERIVED remark]

A surrogate of each c_k that is convex, tight at the current point, and a global upper bound (C1–C3). The
linear-amplifier part of c_k has one (Section 4.6). The distortion part `h_k^H C_d(W) h_k` is a polynomial of
degree 2(2q+1) in W for the order-q term; with a third-order term it equals the squared norm of a cubic map of
W. No convex upper bound in closed form was found in the works read. The generic choice is Example 1 of
scutari2017parallel (linearisation plus `(L/2)||x - y||^2`), which needs a Lipschitz constant of the gradient
and turns the method into a sequence of proximal quadratically constrained problems. That offers no advantage
over the augmented Lagrangian with a quasi-Newton inner solver, and it needs a strictly feasible start.

### 4.10 Upper bounds for D2, D3 and D4 [DERIVED; not checked numerically, the argument is three lines]

Let every element have a memoryless amplifier with `|y_n| <= A_sat`, so `[R_y]_nn <= P_sat`. Take any design
that produces amplifier outputs with covariance R_y and Bussgang useful beams `v_k = B w_k`. Then

    R~ := R_y  >= 0,    [R~]_nn <= P_sat,
    R~_k := v_k v_k^H,    R~ - sum_k R~_k = B R_s B^H + C_d  >= 0,
    SINDR_k = h_k^H R~_k h_k / ( h_k^H R~ h_k - h_k^H R~_k h_k + sigma_k^2 )            (Section 4.1).

So (R~, R~_k) is feasible for D1-ineq with per-element limit P_sat and the same SINR targets, and its
objective `min_t a_t^H R~ a_t` equals the sensing gain S1 computed with R = R_y (and is no smaller than S1
computed with R = B R_x B^H). Therefore

    G_s(D2), G_s(D3)  <=  G_s*( D1-ineq with per-element limit P_sat )  <=  G_s*( D0 with P = N P_sat ) .

For D4 with output amplitude A_out and the block-level metric of Section 4.11, the sample covariance has
`[R^]_nn = A_out^2` exactly, so `G_s(D4) <= G_s*( D1-eq with per-element power A_out^2 )`.

These bounds cost one convex solve per SINR target and are the "ideal payload at saturation" reference curve.
They are loose for Gaussian signalling because a Gaussian drive cannot reach `E|y_n|^2 = P_sat` without heavy
clipping. A tighter convex bound [PROPOSAL, untested]: keep two covariances, R_lin (useful) and C (distortion),
with `R~ = R_lin + C`, `R_lin >= sum_k R~_k`, and require each pair `([R_lin]_nn, [C]_nn)` to lie in the convex
hull of the curve `{ (|alpha_0(p)|^2, sum_{q>=1} |alpha_q(p)|^2) : p >= 0 }` of the amplifier; the spatial
shape of C is left free. This caps the useful power per element below P_sat (for a hard limiter the Bussgang
useful share tends to a fixed fraction of P_sat).

### 4.11 A rate metric for D4 that matches Section 3.3 [DERIVED; PROPOSAL]

For a block X (N x L) and unit-energy user symbols S (K x L) with `S S^H = L I_K`, define

    W^(X) = X S^H / L,        R^(X) = X X^H / L,        X = W^ S + E,   E S^H = 0,   R^ = W^ W^^H + E E^H / L .

User k receives `h_k^H X = (h_k^H w^_k) s_k + (everything uncorrelated with s_k over the block) + noise`, so

    SINR_k(X) = |h_k^H w^_k|^2 / ( h_k^H R^ h_k - |h_k^H w^_k|^2 + sigma_k^2 ) ,

the formula of Section 3.3 with the block quantities in place of (B W, R_y). Under a memoryless amplifier a
constant-modulus input stays constant-modulus (common gain g(A)/A and common phase phi(A)), so D4 has no
distortion term and this expression is exact.

Relation to the interference-energy objective of mohammed2013perantenna. With target amplitude sqrt(E_k) the
interference energy is `MUI_k = |g - sqrt(E_k)|^2 + T - |g|^2`, where `g = h_k^H w^_k` and `T = h_k^H R^ h_k`.
Maximising `E_k / (MUI_k + sigma_k^2)` over E_k gives `sqrt(E_k) = (T + sigma_k^2)/g` (g real, positive) and
the value `(T + sigma_k^2)/(T + sigma_k^2 - g^2) = 1 + SINR_k(X)`. The interference-energy "SINR" with a free
symbol energy is the biased (MMSE-type) one and exceeds the formulation's SINR by exactly one. A comparison of D4 with D0–D3 must use
SINR_k(X) above, or it favours D4 (by 3 dB at an SINR of 0 dB, less at high SINR).

With this metric D4 is: maximise `min_t a_t^H R^(X) a_t` subject to `SINR_k(X) >= gamma_k` over constant-modulus
X. D1-eq is its convex relaxation (drop the modulus constraint, keep `[R^]_nn = A^2` and `R^ >= W^ W^^H`).
The loss of D4 against D1-eq then has three identifiable causes: covariances with constant diagonal that
constant-modulus sequences cannot realise, finite block length L, and the non-convex search.

## 5. Algorithms

### 5.1 Summary

| Design | Problem class | Proposed algorithm | Proven | Not proven | Upper bound |
|---|---|---|---|---|---|
| D0 | convex (SDP), exact rank-one recovery | reduced r x r SDP (4.3) + recovery (4.2) | global optimum | — | is itself the bound for all others |
| D1 | convex (SDP), exact rank-one recovery | N = 64: price decomposition (4.5) or full SDP; N = 256: factorised first-order + dual certificate (4.4) | global optimum (within the reported gap) | convergence rate of the price update | D0 with P; dual value for any prices |
| D2 | evaluation + scalar search | grid + golden section over back-off | none needed (1-D) | unimodality in back-off | D1-ineq at P_sat (4.10) |
| D3 | smooth non-convex, K + T inequality constraints | augmented Lagrangian + L-BFGS, warm start from D2, multi-start | limit points are KKT under LICQ (liu2020simple Prop. 3.2) | global optimality | D1-ineq at P_sat (4.10) |
| D4 | non-convex set (torus), K + T inequality constraints | phase parametrisation + augmented Lagrangian + L-BFGS, start from phase-projected D1 | limit points are KKT under LICQ | global optimality; the least-squares version is called "NP-hard in general" by liu2018toward | D1-eq at A_out^2 (4.10) |

### 5.2 D0

    Input: H = [h_k], A = [a_t], sigma_k^2, gamma_k, P.
    1. V = [H, A]; U = orthonormal basis of span(V) (QR with column pivoting; r = numerical rank).
    2. G = U^H H, C = U^H A.
    3. Solve the r x r SDP of 4.2 with (G, C) and tr(Z) <= P (variables Z_1..Z_K, Z_s >= 0, Z = sum Z_k + Z_s).
       Solver: Clarabel (interior point) at this size; SCS as a cross-check.
    4. R = U Z U^H, R_k = U Z_k U^H. Recovery: w_k = R_k h_k / sqrt(h_k^H R_k h_k); R_s = R - sum w_k w_k^H;
       W_s = eigenvectors of R_s with eigenvalue > 1e-7 tr(R), scaled.
    5. Checks: solver status optimal; duality gap <= 1e-7 relative; min eig(R_s) >= -1e-7 tr(R);
       SINR_k(W) >= gamma_k (1 - 1e-6); tr(W W^H) <= P (1 + 1e-6); G_s(W) equals the solver objective.

Initialisation: none (convex). Infeasibility: if step 3 is infeasible, gamma exceeds gamma_max of 4.6; report
"infeasible" as the result, do not relax silently. Optimality: global, certified by the solver's primal–dual
gap on a problem of size r <= K + T.

### 5.3 D1

Route B (reference at N = 64, exact, small matrices):

    Input: as D0, per-element limit p = P/N.
    0. mu = 1 (then step 2 is exactly D0: the first upper bound is the D0 optimum).
    1. Scaled vectors H' = D(mu)^{-1/2} H, A' = D(mu)^{-1/2} A; U' = orth([H', A']).
    2. Solve the r x r SDP with (U'^H H', U'^H A') and tr(Z') <= p sum_n mu_n  ->  upper bound UB_i = g(mu).
       R = D^{-1/2} U' Z' U'^H D^{-1/2}.
    3. Every few iterations: solve D1 restricted to orth(D(mu)^{-1} [H, A]) with the N diagonal constraints
       -> feasible point, lower bound LB_i.
    4. Stop when (min UB - max LB) / max LB <= 1e-4 (0.0004 dB) or after 300 iterations.
    5. mu_n <- max(mu_min, mu_n exp(s_i ([R]_nn / p - 1))), s_i = 0.5 / sqrt(i + 1), mu_min = 1e-6;
       rescale to sum mu_n = N.
    6. Output: the best feasible point of step 3, recovered to W as in D0; the certified gap.

Route A (cross-check at N <= 64): the full N x N program in SCS with K + 1 Hermitian variables; about 80 s at
N = 64, K = 4 on this machine. Use it once per scenario family to validate Route B, not in sweeps.

Route C (N = 256, and the test of the D3 solver): the D3 algorithm of 5.5 with a linear amplifier, rows of W
projected onto the ball `||row_n|| <= sqrt(p)` after each step (or the row-norm constraint handled exactly by
normalisation for D1-eq), followed by the dual certificate of 4.4. Only stationarity is guaranteed a priori;
the certificate turns a successful run into a proof of optimality within the reported gap.

What is proven: Routes A and B converge to the global optimum of a convex program; the rank-one recovery is
exact. What is not: a rate for the price update (it is a subgradient-type method; 60 iterations sufficed in
the 16-element check, the 64- and 256-element behaviour is untested).

### 5.4 D2

    Input: W from D0 or D1 (unit drive), amplifier coefficients alpha_q(p).
    1. For c on a grid of input back-off values (0 to 12 dB in 0.25 dB steps): evaluate R_y(c W), SINDR_k,
       G_s with the evaluator of Section 3.2 of the formulation.
    2. Select by a stated rule (see Section 8, item 7): the c that maximises min_k SINDR_k, or the c that
       maximises G_s among those with SINDR_k >= gamma_k.
    3. Refine around the best grid point by golden-section search (tolerance 0.01 dB).

If W comes from D1-eq (all p_n equal), then B = b(c^2 p) I and
`C_d = sum_{q>=1} |alpha_q(c^2 p)|^2 E_q` with fixed matrices `E_q = rho ⊙ |rho|^{2q}`, `rho = R_x / p`.
Precompute `h_k^H E_q h_k` and `a_t^H E_q a_t` once; each back-off value then costs O((K + T) q_max).
No optimality question arises beyond the scalar search; unimodality in c is not guaranteed, hence the grid.

### 5.5 D3

    Variables: W in C^{N x (K+M)} (M from the D1 solution, at least 1), tau.
    Objective and constraints: Section 4.8 with R = R_y(W) (or B R_x B^H), S_k = |h_k^H B(W) w_k|^2.
    Gradients: automatic differentiation of the truncated series of Section 3.2 (real and imaginary parts as
    separate real variables); verified against finite differences on a 4 x 4 case.

    Initialisation (multi-start, at least 8 starts):
      s1: the D2 point (D1 solution at its best back-off)   -> D3 >= D2 by construction if the best feasible
          iterate is kept;
      s2: the D0 solution at its best back-off;
      s3: zero-forcing and matched-filter beams plus one sensing beam, scaled to 3 dB back-off;
      s4..: s1 with random phase perturbations of 0.1 to 0.5 rad per entry.
      lambda = 0, rho = 10, tau = G_s of the start.

    Outer loop (at most 40 iterations):
      inner: L-BFGS on L_rho(W, tau; lambda) until ||grad|| <= eps_j (eps_0 = 1e-2, eps_{j+1} = max(1e-6, 0.5 eps_j))
             or 500 inner iterations;
      lambda_i <- min(1e6, max(0, lambda_i + rho c_i));
      v_j = max_i |max(c_i, -lambda_i/rho)|;  if j > 0 and v_j > 0.8 v_{j-1}: rho <- 3 rho;
      stop if max_i c_i <= 1e-5 and eps_j <= 1e-6 and |tau_j - tau_{j-1}| <= 1e-6 |tau_j|.

    Output: best feasible iterate over all starts; number of starts that reached it within 0.05 dB
    (a reproducibility indicator, not a proof); the bound of 4.10 and the gap to it.

Proven: limit points with LICQ are KKT points (liu2020simple, Proposition 3.2, Euclidean case;
andreani2008augmented). Not proven: global optimality. Aghdam et al. state the same limitation for their
projected-gradient method and use 20 starts. Certification available: (i) on D0 and D1 the same code must
reproduce the convex optimum (verification ladder, step (i)), with the dual certificate of 4.4;
(ii) for D3 itself only the bracket `G_s(D2) <= G_s(D3) <= bound of 4.10`.

Optional convex intermediate design [PROPOSAL]: replace C_d by its diagonal and B by a constant; with a convex
increasing per-element distortion law the SINR feasibility problem is a second-order-cone program and max-min
SINR follows by bisection (bjornson2012optimal, Theorem 1 and Corollary 1). It ignores the beamforming of the
distortion, which is the effect RQ2 asks about, so it is a baseline to beat, not a substitute for D3.

### 5.6 D4

    Variables: Theta in R^{N x L} (X = A exp(j Theta)), tau. Data: user symbols S (K x L) with S S^H = L I.
    Objective and constraints: Section 4.8 with R = R^(X), S_k = |h_k^H w^_k(X)|^2 (Section 4.11),
    scaled by the amplifier output amplitude g(A).
    Gradient with respect to Theta: Section 4.7 (closed form; R^ and W^ are quadratic and linear in X).

    Initialisation:
      s1: phase projection of the D1-eq block: X0 = A exp(j arg(W_D1 [S; S_s])), S_s = sensing waveforms
          orthogonal to S (relax-then-project, as in the two-step scheme of amadori2017constant);
      s2..: random phases; s1 with phase noise.
    Outer and inner loops, stopping rule and outputs: as D3.
    Block length: L >= K + M so that S S^H = L I is possible; sweep L (for example 16, 64, 256) because the
    loss against D1-eq depends on it.

Proven: KKT limit points under LICQ (liu2020simple, Proposition 3.2, with M the torus; liu2021dualfunctional
uses the same construction with a Riemannian BFGS inner solver). Not proven: global optimality. The monotone
decrease result of alhujaili2019transmit is for an unconstrained quadratic cost and does not cover the
constrained problem. Upper bound: D1-eq at per-element power A_out^2 (4.10). A global reference for the
least-squares variant exists (branch and bound, liu2018toward) but was not assessed for N = 64.

## 6. Solver limits and how to stay below them

Measured on this machine (reported by the project, not re-measured here): a cvxpy program with five 64 x 64
Hermitian variables takes about 80 s with SCS and runs out of memory with Clarabel.

Why: a Hermitian n x n semidefinite constraint is passed to these solvers as a real symmetric 2n x 2n block.
Five 64 x 64 Hermitian variables are five 128 x 128 real blocks, about 5 x 8256 = 41 280 scalar cone
variables; an interior-point method factorises a system whose dense part grows with the square of that. The
interior-point complexity quoted by hua2023optimal for this problem class is O(K^4.5 N^4.5 log(1/eps)).

Measures, in order of preference:

1. D0: reduce to r <= K + T (Section 4.3). Five 64 x 64 variables become five matrices of size at most 12.
   Exact.
2. D1: price decomposition (Section 4.5). Same small matrices, N scalar prices outside. Exact at convergence,
   with a certified gap at every iteration.
3. D1 at N = 256 and all non-convex designs: no semidefinite solver at all; factorised first-order method with
   the dual certificate (Section 4.4), whose cost is K eigenvalue decompositions of N x N matrices.
4. If a full-size program is still wanted: write it with K + 1 semidefinite variables (R_1..R_K, R_s) and
   R = sum as an expression, not as an extra variable with an extra constraint `R - sum R_k >= 0`; use SCS
   with a loose tolerance (1e-4) as a cross-check only.
5. Do not restrict D1 to span(V). It is wrong by about 1 dB in the example and the error will depend on
   geometry, which would bias exactly the RQ1 comparison.

## 7. Position against RQ1 to RQ3

Based only on the works in the table and their read levels.

**RQ1 (per-element power).**
- Done: optimal ISAC beamforming under per-antenna equality constraints with a tight relaxation
  (liu2020joint); under sum power with a tight relaxation and the gain-maximisation criterion that the
  formulation calls S1 (hua2023optimal); structure of per-antenna-optimal beamformers without sensing
  (yu2007transmitter, bjornson2014optimal); per-antenna max-min in a satellite setting without sensing
  (christopoulos2014weighted).
- Not found in the works read: a quantified comparison of the sensing–communication region under total power
  against per-element power for the same scenario. hua2023optimal states the difference in a footnote and does
  not evaluate it; liu2020joint uses per-antenna equality throughout. This supports RQ1 as a measurement
  question; it is not evidence that no such comparison exists elsewhere (the search here was on methods).
- New material in this note that RQ1 can use: the tapered-span structure with a sensing term, the
  zero-forcing property of sensing streams, the price decomposition (Section 4.4–4.5). These are short
  consequences of known duality; they should be presented as tools, not as contributions, until the cluster on
  ISAC beamforming confirms they are not already published.

**RQ2 (non-linearity).**
- Done: distortion-aware linear precoding for communication only, Bussgang model with spatially correlated
  distortion, projected gradient, local optimum, multi-start (aghdam2020distortionaware); convex design with
  spatially white distortion (bjornson2012optimal); distortion-aware hybrid beamforming for ISAC with a rate
  plus mutual-information objective (zhang2026distortionaware, abstract only).
- Not found in the works read: SINR-constrained sensing-gain maximisation with beamformed distortion; an upper
  bound on what a distortion-aware design can reach. Section 4.10 gives such a bound.

**RQ3 (constant envelope against backed-off linear precoding).**
- Done: constant-envelope multi-user precoding and its power penalty against an ideal total-power system in
  i.i.d. Rayleigh fading (mohammed2013perantenna: 1.7 dB at 2 bit per channel use); the single-user argument
  that constant envelope with efficient amplifiers beats linear amplifiers with back-off
  (mohammed2012singleuser, abstract); constant-modulus symbol-level ISAC waveforms with a Riemannian
  augmented Lagrangian (liu2021dualfunctional); global solution of a constant-modulus least-squares design
  (liu2018toward).
- Not found in the works read: a comparison, under one amplifier model and one metric, of a constant-envelope
  ISAC design with a backed-off distortion-aware linear ISAC design; results for line-of-sight channels with
  users a fraction of a beamwidth apart. liu2021dualfunctional motivates the constraint by "non-linear
  amplifiers" but does not model the amplifier or the back-off of the alternative.

## 8. Implications for the formulation

1. **State D0 and D1 as known problems.** D0 = (P4) of hua2023optimal with unit weights; D1 = the same with
   the per-antenna constraint of liu2020joint. Cite both, and cite Theorem 1 of liu2020joint for the rank-one
   recovery. The method column of the design table should read "semidefinite relaxation, tight by the
   construction of liu2020joint eq. (33)" instead of "semidefinite relaxation (convex in R)".
2. **Split D1 into D1-ineq and D1-eq.** "[R]_nn <= P/N (or = P/N)" hides two different problems with different
   roles: D1-ineq is the physical constraint and the upper bound for D2 and D3; D1-eq makes B a scalar,
   is the relaxation of D4, and matches liu2020joint. Report both.
3. **M is an output.** Do not fix the number of sensing streams. Report `tr(R_s)/P`. For line-of-sight users
   on a uniform linear array with sum power, hua2023optimal (Proposition 7) proves that dedicated streams are
   not needed; in the 4 x 4 planar checks here they were not used either with one target, and were used
   (35 % of the power) with one user and two targets. Whether they matter is scenario dependent and worth one
   figure.
4. **Add the identity of Section 4.1 to Section 3.3** of the formulation. It simplifies the evaluator
   (one quadratic form in R_y per user) and is the basis of the upper bound.
5. **Add the upper bound of Section 4.10 as a named reference curve** ("ideal payload at saturation"), next to
   D0. It answers the request for a bound on the non-convex designs and frames RQ2 and RQ3 as "how much of the
   gap between D2 and this curve is recovered".
6. **Define the D4 metric at block level (Section 4.11)** and state it in Section 3.3. Without it the D4
   objective "multi-user interference energy" is not on the same scale as SINDR (bias of exactly one in
   linear SINR), and RQ3 would be decided by a definition.
7. **Define what D2 optimises.** "One-dimensional search over the common back-off" needs an objective. With
   distortion there may be no back-off at which D2 meets SINDR_k >= gamma_k. Recommended: for each design
   report the achieved pair (min_k rate, G_s) and build the front from achieved pairs; for D2 choose the
   back-off that maximises min_k SINDR_k and report G_s there, plus the alternative rule as a sensitivity.
8. **Drop the claim that D3 is solved by "a first-order method with automatic differentiation" without
   constraint handling.** Specify the augmented Lagrangian of Section 4.8, the stopping rule and the
   multi-start protocol, and state that the result is a KKT point with a bracket, not an optimum.
9. **Verification ladder, step (i):** add the dual certificate (Section 4.4) as the acceptance test of the
   first-order solver on D0 and D1; it is stronger than comparing objective values with a second solver and it
   scales to 16 x 16.
10. **Scenario note for D4.** The constant-envelope results in the literature read are for rich scattering.
    With line-of-sight channels and K much smaller than N the interference can still be driven down, but the
    1.7 dB figure must not be quoted as an expectation for the LEO case.
11. **Pareto front by sweeping gamma**, not by bisection; bisection only for gamma_max (Section 4.6).

## 9. Numerical checks made for this note

Purpose: test the derived statements before recommending them. Small problems only (N = 16, 4 x 4 planar
array, half-wavelength spacing, unit path gains, P = 1, sigma^2 = 0.05), cvxpy 1.10 with Clarabel from the
project environment. The two scripts are scratch files and are not part of the repository:
`/tmp/claude-0/s/956804330469/scratchpad/L7_scripts/check_reduction.py` and
`/tmp/claude-0/s/956804330469/scratchpad/L7_scripts/check_dual.py` (the scratch area can be cleared; the
checks are short and should be re-implemented as unit tests of the D0 and D1 solvers).

Instance 1: users at u = (0.10, 0.05) and (-0.22, 0.15), one sensing direction (0.02, -0.12), gamma = 10 dB.

| Quantity | Value |
|---|---|
| D0, full 16 x 16 program | G_s = 13.794078 (1.06 s) |
| D0, reduced r = 3 program (4.3) | G_s = 13.794038 (0.06 s) |
| D1-ineq, full program | G_s = 13.139689; every element at P/N |
| D1-ineq restricted to span(V) | G_s = 10.340496, a loss of 1.040 dB |
| g(mu) at mu = 1 | 13.794038 (equals D0, as it must) |
| g(mu) at the multipliers of the full program | 13.139675 |
| price update of 4.5, 60 steps: best upper bound | 13.139673 |
| restricted D1 in the tapered subspace after 60 steps (feasible) | 13.139673; gap to the full program below 10^-4 dB |
| recovery of 4.2 on the D1 solution | solver returned rank(R_1) = 2; after recovery min eig(R - sum w w^H) = -1e-6, both SINR = 10.0000 dB |
| tapered-span test, `‖P_perp D(mu) w_k‖/‖D(mu) w_k‖` | 4e-4 and 2e-4 with the taper; 0.18 and 0.15 without |
| share of power in dedicated sensing streams, tr(R_s)/P | 1.2e-5 (D1), 8.7e-6 (D0) |

The differences in the sixth decimal are solver tolerance.

Dual of 4.4 (primal value, dual value from the solver's multipliers, smallest eigenvalue of the K matrices M_k):

| Instance | Primal | Dual | min eig(M_k) | Note |
|---|---|---|---|---|
| K = 2, T = 1, 10 dB, per-element | 13.139674 | 13.139674 | -4e-6, -2e-6 | |
| K = 1, T = 2, 10 dB, per-element | 8.013362 | 8.013362 | -9e-7 | lambda_1 = 0; tr(R_s)/P = 0.35 |
| K = 1, T = 2, 10 dB, total power | 8.177275 | 8.177275 | -2e-6 | lambda_1 = 1.42; R_s gain towards the user = -4e-8 of the array gain (zero-forced); tr(R_s)/P = 0.36 |
| K = 2, T = 3, 5 dB, per-element | 5.972082 | 5.972082 | -9e-7, 0 | tr(R_s)/P below 1e-4 |

Not checked numerically: Sections 4.10 and 4.11 (short algebraic arguments), anything at N = 64 or 256, the
D3 and D4 algorithms (not implemented here), the tighter bound proposed in 4.10.

## 10. What could not be reached

Only arxiv.org, the API hosts and github.com answered. Consequences:

- **Read at abstract level only, full text not reachable:** schubert2004solution, wiesel2006linear,
  yu2007transmitter, huang2010rank, luo2010semidefinite, pataki1998rank, tolli2008linear, dartmann2013duality,
  chen2014improved, chen2017lowpapr, amadori2017constant, andreani2008augmented, marks1978general,
  sun2017majorization. In particular the exact theorem statements of Yu and Lan (the uncertain-noise dual) and
  of Huang and Palomar (the rank bound for separable semidefinite programs) are **not** quoted in this note;
  the dual in Section 4.4 is an independent derivation that was checked numerically.
- **Metadata only:** bengtsson2001optimum, bengtsson1999optimal, bjornson2013optimal, stoica2007probing,
  absil2008optimization, boumal2023introduction, odonoghue2016conic, goulart2026clarabel, townsend2016pymanopt.
  The two manifold books are the standard references for Section 4.7 but the formulas there are quoted from
  papers that were read.
- **Held but not read beyond the abstract or headings:** mohammed2012singleuser, razaviyayn2013unified,
  shen2018fractional, liu2022cramer, liu2017efficient; partly shao2019framework and boumal2016nonconvex.
- **"Chen, Zhang et al. manifold approaches for constant-envelope precoding"** in the task description could
  not be matched to a single work with those author names. The works found and listed are J.-C. Chen (2017),
  Chen, Wen, Wong (2014) and F. Liu, Masouros, Amadori, Sun (2017). If a specific paper was meant, its
  identifier is needed.
- **Published version of aghdam2020distortionaware:** not found through Crossref; the arXiv version v2 is cited.
- **Conference of bengtsson1999optimal:** not present in the OpenAlex record; left blank in the BibTeX entry.
- **Not searched:** whether the derived statements of Sections 4.4, 4.5 and 4.10 already appear in the ISAC
  literature after 2023. The cluster covering ISAC beamforming and amplifier-aware ISAC should check before
  any of them is presented as new.
