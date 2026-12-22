# n36_neeraj2026 - Varshney, "ISAC in 3GPP: Evolution Toward 6G"

**Verdict in one line.** A standards survey without any transmit-design model, amplifier model, optimisation or numerical performance result for precoding. It does not overlap the technical claims B to H (D touched in one qualitative sentence); it is usable only as a motivation citation (Sec. IV-A, IV-C, VII-A, VII-B, VIII-D).

## 1. Citation as verified
- Author: Neeraj Varshney (single author; affiliation NIST Communications Technology Laboratory and Prometheus Computing LLC, p. 1 footnote).
- Title: "ISAC in 3GPP: Evolution Toward 6G". arXiv:2608.15283v1 [cs.NI, cross-list cs.IT], 15 Aug 2026. DOI 10.48550/arXiv.2608.15283. 27 pages (PDF metadata), 115 references.
- Venue status: preprint. Page header: "Submitted for possible publication in IEEE Internet of Things Journal"; arXiv comment: "submitted for possible publication in IEEE Journal". No journal reference in the arXiv record.
- Verified: arXiv API (id_list=2608.15283; only v1 returned as latest, on 2026-12-22) and OpenAlex (same title, author, date, DOI). Crossref: direct DOI lookup gives HTTP 404 (expected for a DataCite DOI); Crossref title search was refused with HTTP 429, so whether a journal version exists in Crossref was NOT checked.

## 2. What was read
- Read level: full. Source: <scratch>/c3read/papers/n36_neeraj2026/p.pdf (arXiv v1), extracted to p.txt. Whole text pp. 1-27 read, Sections I to IX, Tables I to V, captions, reference list.
- PDF pages viewed as images: 9, 11, 18, 19, 24 (Figs. 5, 8, 9). Not viewed as images: Figs. 1, 2, 3, 4, 6, 7 (captions read only). Equations (1)-(7) are simple and were readable in the extraction.

## 3. System model
None of its own. It is a survey.
- Topologies: gNB/UE monostatic, bistatic, multistatic by STx/SRx roles (Sec. II-C, pp. 4-5, Fig. 2).
- Channel: 3GPP TR 38.901 sensing extension, H_ISAC = H_bg + H_tg, Eq. (6), p. 5; RCS factorisation sigma_RCS = sigma_M sigma_D sigma_S (Sec. III-B, p. 6); radar-equation scaling 1/d^4 (unnumbered, p. 5).
- Number of antennas, users, streams: not specified (no design problem is posed).
- Waveforms: discussed qualitatively: CP-OFDM as reference, DFT-s-OFDM, constant-envelope/constant-modulus, OTFS, AFDM (Sec. IV-A, p. 9). No symbol-level precoding ("symbol-level": 0 hits).
- Satellite: Sec. VIII-D (p. 23), qualitative only: Doppler, delay, payload limits, bistatic LEO, multi-satellite cooperation, handover.

## 4. Constraints and hardware
- Power constraint: none written ("power constraint", "per-antenna", "per antenna", "per-element", "power budget": 0 hits). The only optimisation problem is the illustrative scheduler Eq. (7), p. 13: max_s (w_c R_c + w_s P_d) s.t. L_c <= L_max, f_s >= f_min - latency and refresh-rate constraints, no power.
- Amplifier model: none. Amplifiers are named in words: Sec. IV-A p. 9 (backoff), Sec. IV-C p. 11 (nonlinear power amplifiers as an impairment, citing [84]), Sec. VII-A p. 18 (saturation). "rapp", "saleh", "limiter", "soft limit", "bussgang": 0 hits.
- Back-off: named twice in words (p. 9 for DFT-s-OFDM; p. 19 as a compliance measure). No value, rule or optimisation.
- Emission: qualitative. Sec. IV-A p. 9 lists "out-of-band emissions or adjacent-channel leakage" as a waveform assessment criterion; Sec. VII-B p. 19 cites ITU-R SM.1541 [97] for out-of-band limits. No limit value; "ACLR" and "38.108": 0 hits.
- DC power / efficiency: no model ("dc power": 0 hits). Sec. VIII-E p. 23 asks for end-to-end energy measures in words.

## 5. Metrics and design method
- Communication metrics named: throughput, latency, reliability (Table II, p. 4); SINR, achievable rate, fairness for precoders (Sec. IV-C, p. 10).
- Sensing metrics named: missed detection, false alarm, positioning/velocity accuracy, resolution, refresh rate (Table II); for precoders "beampattern matching, target illumination gain, estimation error, or the Cramer-Rao bound" (Sec. IV-C, p. 10). None is defined by an equation for a transmit design.
- Distortion: treated in words as harmful to sensing: it "may violate emission limits or obscure weak echoes" (p. 18); residual self-interference may contain nonlinear distortion (Sec. IV-D, p. 12). Never counted as useful illumination.
- Optimisation method and guarantees: none.

## 6. Baselines and numerical results
- No baseline comparison and no transmit-design result.
- Numbers quoted from 3GPP: 5% reference missed-detection/false-alarm probability; 10 m horizontal, 10 m vertical, 5 m/s velocity accuracy at 90% confidence for UAV (Table II, p. 4, from draft TR 38.765 [2] and TR 22.837 [3]); 32 use cases in TR 22.837 (Sec. II-A, p. 3).
- Only computed illustration relevant to signals: Fig. 5 (p. 11), pilot overhead against ambiguity sidelobes (read off the plot: dense about 6%, sparse about 1.6%, nonuniform about 4% overhead; peak sidelobe about 0, 0, -9 dB). Not related to the study.

## 7. Claim by claim
- **A. partial (weak).** The ingredient "amplifier saturation and emission limits restrict transmit power, trading sensing range" is stated in words, for ISAC. No model, no metric, no derivation of a drive limit, no common treatment of linear and constant-envelope signals.
  Quote (Sec. VII-A, p. 18): "Higher transmit power can extend range, but amplifier saturation introduces nonlinear distortion, spectral regrowth, and in-band intermodulation that may violate emission limits or obscure weak echoes."
  Second passage (Sec. VII-B, p. 19): "Practical deployments may need guard bands, spectral shaping, tighter filtering, amplifier backoff, reduced duty cycle, or lower transmit power, trading sensing range, update rate, or resolution against regulatory compliance".
- **B. none.** No bound on a rate-illumination trade-off ("semidefinite", "convex", "covariance": 0 hits; "bound" only in "Cramer-Rao bound", "bound to contextual metadata", "boundary").
- **C. none.** No distortion-aware/unaware comparison. The survey states the opposite expectation without evidence of its own (Sec. IV-C, p. 11): "Hardware-aware precoder design is therefore necessary to ensure that theoretical gains remain achievable in practical implementations." It follows a sentence citing [84] about impairments in general (phase shifters, RF chains, amplifiers, phase noise, coupling), not amplifiers under an emission limit. Useful as the expectation that C qualifies, not as a contradiction.
- **D. partial (weak).** Only the qualitative idea that low-PAPR and constant-envelope signals need less backoff; for user-equipment transmitters. No gain in dB, no leakage limit, no comparison with backed-off linear precoding.
  Quote (Sec. IV-A, p. 9): "Constant-envelope and constant-modulus waveform designs pursue similar hardware-efficiency objectives and may be useful for power-constrained IoT and UE-based sensing applications [58]."
  Preceding sentence (about DFT-s-OFDM): its lower PAPR "can reduce power-amplifier backoff and energy consumption when a UE acts as the STx".
- **E. none.** "clipping", "clip", "crest": 0 hits.
- **F. none.** No DC-power comparison. Related remark only (Sec. VIII-E, p. 23): "Sustainability evaluation should therefore use end-to-end energy measures rather than transmit power alone."
- **G. none.** No per-element against total power comparison, no angular-separation study.
- **H. none.** No amplifier measurement ("testbed", "software-defined", "conducted", "experiment": 0 hits).

## 8. Answers to the specific questions
1. Power constraint: none formulated. Amplifier model: none. Emission/back-off rule: none quantitative; ITU-R SM.1541 cited and backoff listed as one possible measure (Sec. VII-B, p. 19). Sensing metric: none adopted; candidate metrics listed (Sec. IV-C, p. 10; Table II, p. 4), among them "target illumination gain".
2. Claims A to F: none is contained. No bound on the gain of distortion-aware design, no emission-derived drive limit, no comparison of constant envelope with backed-off or clipped linear transmission through an amplifier model.
3. The flag of the search stage: both quotations are correct (p. 18 = Sec. VII-A; the spectrum passage is Sec. VII-B, p. 19). "States the study's question in words" is somewhat strong: the survey names the trade-off (power against saturation against emission limits against range); it does not ask which transmission scheme or precoder is best under the limit. "For terrestrial ISAC" is right for these two passages (gNB), but the survey also has a satellite section (VIII-D, p. 23) that names payload power as a constraint; amplifiers and emission limits are not mentioned there.
4. Relevance: technically irrelevant as prior art for the claims; relevant only as a recent standards-side motivation source.

## 9. What the author leaves open
- Sec. IV-A, p. 9: waveform assessment "requires consideration of the peak-to-sidelobe ratio, integrated sidelobe ratio, PAPR, out-of-band emissions or adjacent-channel leakage, sensing overhead, computational complexity, hardware feasibility, and communication performance."
- Sec. VII-A, p. 18: "Hardware calibration and impairment compensation must therefore be part of the sensing model."
- Sec. VII-D, p. 20: gaps "cluster around hardware/RF feasibility, protocol and architecture procedures, spectrum/coexistence compliance, and privacy/security governance"; "stronger sensing improves range but increases self-interference, emissions, and coexistence risk."
- Sec. VIII-D, p. 23: "Payload power, processing capacity, antenna aperture, feeder-link capacity, and onboard storage also constrain the amount of sensing data that can be collected and transported."
- Table V, p. 21: non-terrestrial and aerial sensing status "Exploratory in TR 22.870 [6], TR 38.914 [4], and existing literature".
- Sec. IX, p. 24: open challenges include "sensing-aware waveform and reference-signal design, practical self-interference suppression".

## 10. What the study can reuse
- Motivation sentences: p. 18 (saturation, regrowth, emission limits) and p. 19 (backoff against sensing range); p. 9 (adjacent-channel leakage and PAPR as waveform criteria). Cite as an arXiv preprint and as a qualitative statement.
- p. 11 "Hardware-aware precoder design is therefore necessary": the common expectation against which finding C is stated.
- Pointers, taken from its reference list and not read here: [84] He et al., beamforming for multiuser multi-target ISAC with transceiver hardware impairments (IEEE TWC vol. 25, pp. 10824-10840, 2026); [58] Han et al., constant modulus waveforms for IoT-centric ISAC (IEEE Commun. Standards Mag. 2026); [111] Zhang et al., LEO satellite-enabled bistatic ISAC beamforming (IEEE TVT 2026); [113] Jamshed et al., ISAC-enabled NTN (arXiv 2604.11593); [97] ITU-R SM.1541-7 (2024).
- No parameter value or benchmark for the study.

## 11. Keyword scans
Script: <scratch>/c3read/scripts/n36_neeraj2026/scan.py; case-insensitive, whole text including references and page headers, line-break hyphens handled, ligatures repaired for the "efficiency" group. Text inside raster figures is not covered.
- Zero hits: non-linear, back-off, rapp, saleh, limiter, soft limit, bussgang, hermite, ACLR, ACPR, OOB, DPD, predistort, EVM, clipping, clip, crest, symbol-level, SINDR, per-antenna, per antenna, per-element, power constraint, power budget, CRLB, semidefinite, convex, solver, closed-form, covariance, 38.108, dc power, EIRP, software-defined, testbed, experiment, conducted, gaussian, root-raised, dB (as a word).
- Hits: amplifier 5 (p. 9, 11, 18 twice, 19); satur* 3 (p. 12 and one on p. 18 receiver, one on p. 18 amplifier); nonlinear 3 (p. 11, 12, 18); backoff 2 (p. 9, 19); adjacent-channel 1 (p. 9); regrowth 1 (p. 18); out-of-band 3 (p. 9, 19, 27); emission 7 (p. 9, 18, 19 x3, 20, 27); constant-envelope 1 (p. 9); constant-modulus 2 (p. 9, 26); PAPR 3 (p. 9); precod* 4 (p. 10, 11, 17); SINR 2 (p. 10, 11); illuminat* 15; beampattern 2 (p. 10, 18); distortion 6 (p. 8, 11, 12, 18 x3); satellite 15 (p. 23, 27); LEO 4 (p. 23, 27); efficiency 13 (none as an amplifier efficiency model).
