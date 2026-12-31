# tsinos2020 - reading record

This record replaces the abstract-level reading of 22 December 2026. The check file `tsinos2020.check.md` belongs to that
earlier reading; the reading of the whole text below has no second reading yet. Page numbers are missing on purpose: the author
copy was read as a web extraction without page breaks. Places are given by section, equation and figure; the published
pages are 8807-8811. The student adds the page numbers while reading.

## 1. Citation as verified
- C. G. Tsinos, A. Arora, B. Ottersten, "Constant-Envelope Precoding for Satellite Systems," Proc. IEEE ICASSP 2020, Barcelona, 4-8 May 2020, pp. 8807-8811 (5 pages). DOI 10.1109/icassp40776.2020.9053717.
- Verified: Crossref and OpenAlex (title, authors, pages agree). No arXiv version was found in the earlier search.
- Open copy: orbilu.uni.lu, handle 10993/46216 (author version, CC BY-NC-SA). A second open copy is listed at KTH DiVA (diva-286860).

## 2. What was read
- Read level: PARTIAL: the whole text of the author copy; the curves of its figure not seen. Source: text extraction of the open PDF, <scratch>/reading-records/tsinos/. Read: abstract, Sections 1 to 4 (the last one is headed "Numerical results and conclusions"), Algorithms 1 and 2, reference list (27 entries). The equations came out partly garbled.
- **Not seen:** the curves of Fig. 1; only its legend, axes and caption. No error rate can therefore be quoted from it. The published IEEE version was not compared.
- The quotes were compared with the extracted text by script.

## 3. System model
- Forward link of a multi-beam satellite with a transparent payload: one gateway, an array-fed reflector with N feeds, M single-antenna users per symbol time, N >= M; received signal eq. (1) (Sec. 2).
- The feeder link is perfectly calibrated and noiseless; channel knowledge at the gateway is assumed. The channel is "modeled as in [3]"; no orbit or band is stated.
- Two designs: a fixed on-board beamformer B with a symbol-level signal from the gateway (Sec. 2.1), and B designed together with the signal for a block of L symbols (Sec. 2.2).
- Symbol level throughout: no pulse shaping, no oversampling, no spectrum. No sensing.

## 4. Constraints and hardware
- Constant envelope at every feed, as an equality: the feed signal has unit modulus times one common factor q with |q|^2 <= Pmax, problems (P1) and (P2) (Sec. 2.1, 2.2). Reader's note: all feeds radiate the same power; the common level is optimised below Pmax.
- **Amplifier model: yes, in the evaluation, not in the design.** "In order to model the effects of the TWTAs on the signal to be transmitted, the memory less Saleh TWT model was employed" (Sec. 4). The design knows the amplifier only through Pmax.
- Back-off: input quantity, IBO = 10 log10(P0/P), with P0 the input power at which the amplifier saturates and P the mean input power (Sec. 4). Values used: 10, 11 and 12 dB.
- No emission limit, mask or leakage value. No DC power model.

## 5. Metrics and design method
- Design: least-squares distance between the wanted symbols and the noise-free received signal, times q, under the constant-envelope constraint. Solved by a saddle-point (Arrow-Hurwicz) iteration, Algorithms 1 and 2. Theorem 1 states convergence to a point satisfying the KKT conditions; the proof is deferred to a paper "Under Preparation" (their [26]). No global guarantee.
- Metric: uncoded symbol error rate against transmit signal-to-noise ratio, averaged over 1000 channel realisations (Sec. 4).
- **Held equal in the comparison of Fig. 1(a):** input back-off (10 dB for all four schemes), the horizontal axis (transmit power over noise power), channels, constellation. **Not held equal or not reported:** leakage, output power after the amplifier, DC power. The best back-off of the linear design is not searched.

## 6. Baselines compared and main numerical results
- Set-up: N = 30 feeds, M = 10 users, K = 30, 8-PSK (Sec. 4).
- Fig. 1(a): constant-envelope designs against linear MMSE precoding, each with fixed and with adaptive on-board beamformer, all at 10 dB back-off. The constant-envelope designs are "significantly better than the corresponding MMSE-based ones that present floor error even for low SNR values" (Sec. 4). No number is given in the text.
- Fig. 1(b): block length L = 10, 20, 30 at 10, 11 and 12 dB back-off: a longer block is slightly worse, and less so at higher back-off.
- Price: "the required overhead is much higher than that of a linear precoder since now the precoder must be adapted on a symbol time basis" (Sec. 4).
- Reader's note: within one symbol time all feeds have the same level, so an amplifier without memory adds only a gain and a phase common to all feeds. The level q is chosen for each symbol, so this gain and phase can differ between symbols, and Fig. 1(b) shows that the constant-envelope design still depends on the back-off: "the phase and noise corruptions due to the TWTAs are more severe for higher L values" (Sec. 4). That the error floor of the linear design comes from the fixed back-off is the reader's inference; the paper does not test it.

## 7. Claim by claim
- A partial. Satellite, per-feed saturating amplifier, constant envelope and linear precoding in one simulation; no drive limit from an emission rule, no sensing, and the amplifier is not in the design.
- B none. No bound on what any scheme can reach.
- C none. The linear design ignores the amplifier; no amplifier-aware linear precoder is compared.
- D partial. Constant envelope against linear precoding through a satellite amplifier model exists here, at equal input back-off. No permitted output power, no power ratio, no emission limit.
- E none. No clipping or filtering of the linear signal.
- F none. No DC power.
- G none. The equal feed power is a property of the design; its loss against a total power limit is not computed.
- H none. No measurement.

Consequence: the study must not present constant-envelope symbol-level precoding for satellites, nor its comparison with linear precoding through a satellite amplifier model, as its own idea; this paper is to be cited for both.

## 8. Answers to the specific questions
- **Is there an amplifier model?** Yes: a Saleh travelling-wave-tube model without memory (their ref. [27]), used in the simulations only.
- **Is the linear competitor backed off?** Yes, by the same 10 dB input back-off as the constant-envelope design; not to its own best value and not at equal leakage. The linear design may need more back-off than 10 dB; the paper does not test this.
- **Which metric?** Uncoded symbol error rate; no rate, no error vector magnitude, no sensing quantity.
- **What do we share?** Satellite downlink, constant-envelope symbol-level design with a common level, a saturating amplifier without memory, linear precoding as the comparison.
- **What does it lack that the study has?** Emission limit, pulse shaping, sensing, solid-state amplifier model, search of the linear design's drive, amplifier-aware linear design, clipping baseline, upper bound, DC power, LEO geometry.

### 8b. Questions for the student while reading (add the page numbers)
1. Problem (P1): what does q do, and is the power per feed an equality or an inequality? Compare with D4. (page: __)
2. Sec. 4: is the back-off defined at the input or the output? What output power would each scheme then have? (page: __)
3. Fig. 1(a): at which error rate does the MMSE curve level off, and at which signal-to-noise ratio do the curves separate? (page: __)
4. Fig. 1(a): would the linear design do better at 12 dB? Is it shown anywhere? (page: __)
5. Fig. 1(b): why does a longer block need more back-off according to the authors? (page: __)
6. Theorem 1: what exactly is guaranteed, and where is the proof? (page: __)
7. Which statement of our Chapter 5 would this paper contradict, if any? (Expected answer from this record: none; it has no emission rule.)

### 8c. Related works (from the earlier abstract-level record; not searched again)
None has an arXiv version (arXiv author search for Domouchtsidis returns only 1907.05530). Abstracts read through OpenAlex:
- "Constant Envelope MIMO-OFDM Precoding for Low Complexity Large-Scale Antenna Array Systems", IEEE TWC 19(12), pp. 7973-7985, 2020, DOI 10.1109/twc.2020.3018431 (open PDF listed at ieeexplore). Constant envelope with OFDM; least squares with unit modulus; coordinate descent and Gauss-Newton; nonlinear amplifiers as motivation.
- "Symbol Level Precoding With Low Resolution DACs for Constant Envelope OFDM MU-MIMO Systems", IEEE Access 8, pp. 12856-12866, 2020, DOI 10.1109/access.2019.2963857 (open access). Cyclic coordinate descent.
- "Joint Symbol Level Precoding and Combining for MIMO-OFDM Transceiver Architectures Based on One-Bit DACs and ADCs", IEEE TWC 20(7), pp. 4601-4613, 2021, DOI 10.1109/twc.2021.3060627.
- "Symbol-Level Precoding for Low Complexity Transmitter Architectures in Large-Scale Antenna Array Systems", IEEE TWC 18(2), pp. 852-863, 2019 (ref. [17] of this paper and [245] of the tutorial below; not read).
- S. Domouchtsidis, PhD thesis, Univ. Luxembourg, 2020 (orbilu 10993/44188), collects these.
- Correction from the check file: Spano, Alodeh, Chatzinotas, Ottersten, "Symbol-Level Precoding for the Nonlinear Multiuser MISO Downlink Channel", IEEE Trans. Signal Process. (DOI 10.1109/tsp.2017.2781647), treats symbol-level precoding for nonlinear amplifiers. The amplifier appears in the evaluation, not in the design problems, and the model used there is not established; see `spano2018.md` (abstract level).
- Tutorial: A. Li, D. Spano, J. Krivochiza, S. Domouchtsidis, C. G. Tsinos et al., arXiv:1907.05530v1 (38 pp.; IEEE COMST 2020, DOI 10.1109/comst.2020.2980570). Read: Section V-A (constant envelope, pp. 20-21) and V-E (nonlinearities, pp. 23-24) only. Constant envelope: per-antenna equality |x_n| = sqrt(P0/N_T), constraint C3 of eq. (59). V-E reviews symbol-level precoders that limit per-antenna power variation or spatial PAPR (eqs. (67), (68)), compared by spatial PAPR, dynamic range and symbol error rate over nonlinear channels; p. 23 says constant-envelope schemes "achieve the best possible PAPR (unit) at the symbol level".

## 9. What the authors leave open
- The proof of Theorem 1 and the convergence of Algorithm 2, both deferred to "Constant-modulus nonlinear precoding techniques for satellite-based communication systems" ("Under Preparation"); an earlier OpenAlex title search found no published version.
- The authors write "CEP techniques tailored for satellite communication systems have yet to be developed" (Sec. 1); this is their statement of the state in 2020.
- Not discussed: spectrum after pulse shaping, emission limits.

## 10. What the study can reuse
- Citation for constant-envelope precoding on a multi-beam satellite, now from the whole text, including the comparison with linear MMSE precoding through a Saleh amplifier.
- From the tutorial in Section 8c: the remark that unit PAPR holds "at the symbol level" (arXiv:1907.05530v1, Sec. V-E, p. 23), which supports reporting symbol-rate and pulse-shaped results separately.
- Its reference list includes Mollen et al., "Waveforms for the Massive MIMO Downlink" and Mohammed and Larsson on constant envelope, so the authors knew that comparison literature.

## 11. Keyword scans
By script over the extracted text of the author copy (case-insensitive substrings).
- 0 hits: rapp, volterra, adjacent, leakage, aclr, acpr, spectral mask, emission, sensing, radar, isac, clipping, crest, pulse, dc power, bound.
- Present: saleh, ibo, backoff, mmse, constant-envelope, uncoded, memory, floor (once), papr (once, in the title of a reference or the introduction).
