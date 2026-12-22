# spano2018: reading record

**READ LEVEL: ABSTRACT ONLY. The full text of the TSP paper and of its companion was not accessible. Nothing below is a statement about the body of either paper unless it is marked [T] or [S] (secondary source) or [ABS] (abstract).**

Source tags used below
- [ABS] = abstract of the TSP paper (OpenAlex W2771808324; Crossref holds no abstract).
- [ABS-SAT] = abstract of the companion, 10.1002/sat.1244 (OpenAlex).
- [REF] = the reference list deposited at Crossref. It shows what is cited, not how it is used.
- [T] = SECONDARY: Li, Spano, Krivochiza et al., "A Tutorial on Interference Exploitation via Symbol-Level Precoding", arXiv:1907.05530v1 (journal: 10.1109/COMST.2020.2980570). Spano is a co-author. Section V-E "Non Linearities" (pp. 23-24) describes the TSP paper as its ref. [135].
- [S] = SECONDARY: Alodeh, Spano et al., survey, arXiv:1703.03617v1 (journal: 10.1109/COMST.2018.2837001). p. 11 describes the TSP paper as its ref. [111], in the state "submitted, 2016", so possibly an earlier version.

## 1. Citation as verified
- D. Spano, M. Alodeh, S. Chatzinotas, B. Ottersten, "Symbol-Level Precoding for the Nonlinear Multiuser MISO Downlink Channel", IEEE Transactions on Signal Processing, vol. 66, no. 5, pp. 1331-1345 (15 pages), 1 March 2018 (DOI registered in 2017), DOI 10.1109/TSP.2017.2781647, 41 references. Verified through Crossref and OpenAlex.
- Companion: D. Spano, S. Chatzinotas, S. Andrenacci, J. Krause, B. Ottersten, "Per-antenna power minimization in symbol-level precoding for the multibeam satellite downlink", International Journal of Satellite Communications and Networking, vol. 37, no. 1, pp. 15-30, online 11 May 2018, DOI 10.1002/sat.1244, 46 references. Verified through a Crossref record saved earlier in the literature check (the live query answered HTTP 429 at first and HTTP 200 later) and OpenAlex.
- arXiv number: none found for either. Queries: exact title phrase of the TSP paper (0 results); title phrase "per-antenna power minimization" (1 unrelated result, 2208.04349); authors Spano and Alodeh; "symbol-level precoding" AND "peak-to-average" (1 unrelated result, 2112.08849). OpenAlex lists no arXiv location for either.
- Open copies listed by OpenAlex are on orbilu.uni.lu (University of Luxembourg repository), which is outside the hosts allowed for this task and was not tried.

## 2. What was read
- TSP paper: abstract, bibliographic record, deposited reference list. NOT read: any section, equation, figure or table.
- Companion: abstract, bibliographic record, deposited reference list. NOT read: any section.
- Secondary, read in part: [T] Section V-E on pp. 23-24 (page 24 also viewed as an image for eqs. (67), (68) and Fig. 10) and Table I on p. 5; [S] the paragraph on p. 11, the comparative study on pp. 12-13 in part, and Table II on p. 12.
- Also read, abstracts only: Globecom 2016 (10.1109/glocom.2016.7842126), ASMS/SPSC 2016 (10.1109/asms-spsc.2016.7601542), SPAWC 2017 (10.1109/spawc.2017.8227800), DSP 2016 (10.1109/icdsp.2016.7868553), ICASSP 2018 (10.1109/icassp.2018.8461295), and the PhD thesis (OpenAlex W2889643430).

## 3. System model
- Multi-antenna downlink with multiuser interference; symbol-level precoding from data information and channel state information [ABS].
- One amplifier per antenna, with nonlinear amplitude and phase distortion [ABS].
- Companion: forward downlink of a multibeam satellite, multilevel modulation [ABS-SAT].
- Modulation of the first scheme: APSK, constructive-interference metric "strict phase rotation" [T, Table I and eq. (67)].
- The optimisation runs symbol by symbol; it shapes power across antennas, not over time [T, p. 24].
- Sensing: not mentioned in either abstract (section 11).
- Numbers of antennas and users, channel model, pulse shaping, single or multi-carrier: NOT KNOWN from what was read.

## 4. Constraints and hardware
- Power. [ABS]: objective is a weighted per-antenna power minimisation "under quality-of-service constraints and under a lower bound constraint on the per-antenna transmit power". Power is therefore the objective, not a fixed budget.
- As restated in [T] eq. (67) (the original equation numbers are not known): min over x of r, subject to alpha r^2 <= |x_i|^2 / p_i <= r^2 for every antenna i; |h_k^T x|^2 >= kappa_k^2 gamma_k sigma^2; angle(h_k^T x) = angle(s_k); 0 <= alpha <= 1. This is an inequality pair per antenna on instantaneous power.
- As restated in [T] eq. (68): min over x of ||x||_inf^2 / ||x||_2^2 (spatial PAPR) subject to the same two user constraints.
- Reading of (67) by this reader: alpha = 1 forces |x_i|^2 = p_i r^2, so equal weights give a constant modulus across antennas within one symbol; r may still differ from symbol to symbol. [T] says only that the closer alpha is to 1, the more the power variations are limited.
- Amplifier: the design problems (67) and (68) contain no amplifier characteristic; they contain only power-dynamics terms [T]. The amplifier appears in the evaluation ("symbol error rate over nonlinear channels") [ABS].
- Amplifier model used in that evaluation: NOT ESTABLISHED. Indications only: both reference lists contain Saleh 1981, "Frequency-Independent and Frequency-Dependent Nonlinear Models of TWT Amplifiers" (ref29 at Crossref; 10.1109/TCOM.1981.1094911) [REF]; [T] Fig. 10 shows an AM/AM and AM/PM example (output falling past saturation, phase shift up to about 60 degrees) attributed to ETSI EN 302 307-1 (DVB-S2), not to the TSP paper.
- Back-off (fixed, swept or optimised), emission constraint, DC power model: NOT KNOWN. The two abstracts mention none of them (section 11).

## 5. Metrics and design method
- Communication constraint: quality of service, i.e. target SNR per user ([ABS-SAT] "specific target signal-to-noise ratios"; [T] gamma_k).
- Evaluation metrics: spatial peak-to-average power ratio, spatial dynamic range, symbol error rate over nonlinear channels [ABS].
- Sensing metric: none mentioned in the abstracts.
- Distortion is limited indirectly, through lower power peaks and imbalance; it does not enter (67) or (68) as a term [T].
- Methods: (67) by an iterative successive convex approximation; (68) by parametric (fractional) programming with successive convex approximation [T, p. 24]. [T] states no global-optimality guarantee in that passage; what the paper itself proves is not known.

## 6. Baselines and results
- TSP: the baselines named in the abstract are "state-of-the-art symbol-level precoding schemes" [ABS]. No number is given in the abstract.
- [T, p. 24]: the lower-bound scheme is more flexible; the spatial-PAPR scheme reaches "a slightly lower SER". No numbers.
- Companion: compared with the state of the art in symbol-level precoding and with "the conventional minimum mean square error precoding approach" [ABS-SAT]. No numbers.
- No figure or table of either paper was seen.

## 7. Claim by claim (provisional; limited to abstract and secondary evidence)
- **A: partial.** Symbol-level downlink precoding with one nonlinear amplifier per antenna is an ingredient of the model. The abstract mentions neither sensing nor a leakage-derived drive limit. Quote (abstract): "nonlinear amplitude and phase distortions induced by the per-antenna amplifiers, which are important sources of performance degradation in practical systems".
- **B: none seen.** No performance bound in the abstract or in the secondary descriptions; "bound" occurs once in the abstract, for the lower-bound power constraint. To be checked in the full text.
- **C: partial (weak).** A related question, whether shaping the design for the amplifier pays off, is answered positively for symbol-level precoding and symbol error rate, against other symbol-level schemes. It is not a test of amplifier-aware linear precoding under an emission limit, so it neither contains nor contradicts C. Quote (abstract): "outperform the state-of-the-art symbol-level precoding schemes in terms of spatial peak-to-average power ratio, spatial dynamic range, and symbol error rate over nonlinear channels".
- **D: partial (weak).** The qualitative mechanism, lower power dynamics leading to less distortion, is there; no permitted-output-power comparison at a leakage limit was seen. Quote (secondary, [S] p. 11, about this paper): "limiting the amount of power variation across the antennas amplifier, which leads to less deviation across the antennas and hence, less distortion".
- **E: none seen.** The abstracts mention no clipping or crest-factor reduction of a linear precoder.
- **F: none seen.** The abstracts mention no DC power or efficiency.
- **G: none seen.** Per-antenna power is minimised; no loss against a total power budget as a function of angle is mentioned.
- **H: none seen.** The abstracts speak of "numerical results"; no measurement is mentioned.

## 8. Answers to the specific questions
1. *How does the nonlinear amplifier enter (model, back-off)?* Partly answered. It motivates the design and is used in the evaluation, but it is not a term in the two optimisation problems as restated in [T] eqs. (67), (68). Model: not established; Saleh 1981 is in the reference list, which is an indication, not proof. Back-off: unknown.
2. *Comparison at equal saturation power with block-level linear precoding?* Not answerable. The TSP abstract names only symbol-level baselines. The companion abstract names an MMSE baseline but does not state the normalisation (equal saturation power, equal mean power or equal SNR target).
3. *Which metric?* Spatial peak-to-average power ratio, spatial dynamic range and symbol error rate over nonlinear channels [ABS]. No rate, SINDR or leakage metric is mentioned in the abstract.

## 9. What the authors leave open
- The TSP paper's own future-work statement was not accessible.
- Limitation in [T, p. 24]: "this scheme optimizes the power dynamics in the spatial dimension (across different antenna elements) only, while not in the temporal one, as the optimization is performed symbol by symbol".
- The later ICASSP 2018 abstract (first author the same): "previous works have not exploited SLP to improve the dynamic properties of the waveforms in the temporal dimension, which are fundamental for non-linear systems".

## 10. What the study can reuse
- The constraint pair alpha r^2 <= |x_i|^2/p_i <= r^2 as a one-parameter family between peak-limited and equal-modulus symbol-level precoding (cite the TSP paper after checking it; the form here is from [T] eq. (67)). It could serve as an intermediate test case between linear precoding and constant envelope.
- The distinction between spatial variation (across antennas in one symbol) and temporal variation (over time at one antenna) of instantaneous power. Adjacent-channel leakage of one amplifier depends on the temporal one, so a spatial-PAPR gain does not by itself imply a leakage gain (this reader's inference).
- Symbol error rate over the nonlinear channel as an alternative metric to SINDR.

## 11. Keyword scans
Scope: title plus abstract only, case-insensitive substring counts (TSP | companion). These say nothing about the full papers.
back-off 0|0; backoff 0|0; saturation 0|1; saleh 0|0; rapp 0|0; am-am 0|0; bussgang 0|0; covariance 0|0; sensing 0|0; radar 0|0; constant envelope 0|0; constant-envelope 0|0; adjacent 0|0; out-of-band 0|0; leakage 0|0; spectral 0|0; block-level 0|0; linear precoding 0|0; minimum mean square 0|1; clipping 0|0; crest 0|0; efficiency 0|0; dc power 0|0; bound 1|0; measure 0|0; experiment 0|0; pulse 0|0; sum rate 0|0; symbol error rate 1|0; signal-to-noise 0|1; satellite 0|3; nonlinear 3|2; amplifier 1|2.

## To obtain (library or a browser with access)
1. IEEE TSP 66(5), 1331-1345, DOI 10.1109/TSP.2017.2781647; open author copy listed at https://orbilu.uni.lu/handle/10993/33904. Check: amplifier model and its parameters, input/output back-off and whether it is optimised, abscissa and normalisation of the SER plots, any block-level baseline, pulse shaping.
2. IJSCN 37(1), 15-30, DOI 10.1002/sat.1244; open author copy listed at https://orbilu.uni.lu/handle/10993/35363. Check: normalisation of the MMSE comparison, total-degradation or back-off curves.
3. Optional: Spano, PhD thesis, University of Luxembourg, 2018 (orbilu.uni.lu 10993/36227), which by its abstract covers both schemes and the spatio-temporal extension.
