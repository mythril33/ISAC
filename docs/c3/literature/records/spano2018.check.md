# spano2018: independent check

**Outcome.** The citation is right and the read level "abstract" is right. All quotes were found. The record is usable as an abstract-level record, but some statements need correcting or completing (section 3). Neither full text is reachable on the allowed hosts, so overlaps below are lower-confidence judgements, not findings about the papers' bodies.

## 1. Access
- arXiv: queries by author (Spano, Alodeh, Chatzinotas) with "symbol-level", by title phrase and by topic return neither the TSP paper nor the companion. Of Spano's works on symbol-level precoding, only 1703.03617 (survey) and 1907.05530 (tutorial) are there.
- OpenAlex locations: the only PDFs are on orbilu.uni.lu (10993/33904; 10993/35363), a host that is not allowed; not tried. KTH DiVA (kth-258979, kth-258964) is listed without a PDF.
- What I read: both abstracts, the thesis abstract and the abstracts of the five related conference papers; both Crossref reference lists; 1907.05530v1 Section V-E (pp. 23-24, p. 24 also as an image); 1703.03617v1 p. 11 (paragraph on [111]) and pp. 12-13.

## 2. Confirmed
- Bibliographic data and reference counts (41 and 46; checked in the reader's saved Crossref files, because my live Crossref query returned no JSON), Saleh 1981 in both lists.
- Eqs. (67) and (68) as restated in the tutorial, checked against the page image.
- All keyword counts of section 11 (title plus abstract).
- The verbatim quotes.

## 3. Corrections
1. **Section 4, back-off.** "The two abstracts mention none of them" is right for the word, not for the topic. The companion abstract says "the nonlinear amplifiers should be properly driven to reduce the detrimental saturation effect". Drive level is therefore a stated concern.
2. **Sections 4, 5 and 8, amplifier in the design.** The record says that the amplifier is not in the design problems (tutorial eqs. (67), (68)). The survey, p. 11, says that the paper "proposes to design the antenna weights taking into the account the amplifier characteristics by limiting the amount of power variation". The record quotes only the second half of that sentence. The two are compatible (indirect, through power dynamics), but the omitted half raises the overlap with A and C and must be shown.
3. **Section 3, modulation.** The record gives APSK from the tutorial. The survey, p. 11, says that the schemes of [106], [109], [111] "are generalized to any generic modulation". This difference between the secondary sources is not reported.
4. **Header, title of [T].** The record cites arXiv:1907.05530v1 as "A Tutorial on Interference Exploitation via Symbol-Level Precoding". The arXiv v1 file, p. 1, is titled "Interference Exploitation via Symbol-Level Precoding: Overview, State-of-the-Art and Future Directions". The "Tutorial" title belongs to the journal version (as given in the saved OpenAlex/Crossref data), which was not read; page and equation numbers refer to v1.

## 4. Overlap, own judgement
- A partial: per-antenna nonlinear amplifiers and symbol-level multiuser design. No sensing or leakage in the abstracts.
- B none: no bound seen (abstract level only).
- C partial: amplifier-motivated design is reported to pay off in symbol error rate against other symbol-level schemes. This is a neighbouring positive result that the study must discuss.
- D partial: reduced power variation gives less distortion; the tutorial places the scheme beside constant envelope. No permitted-power ratio seen.
- E none, F none, G none, H none: abstract level only. For G, per-antenna power is the design variable, but no angle-dependent loss is seen.

## 5. Missed
- Reference 17 of the TSP paper (companion: Crossref key e_1_2_7_35_1) is the authors' own "Total degradation analysis of precoded signals onto non-linear satellite channels" (Ka and Broadband Communications Conference 2015). By its title it concerns precoded signals through a nonlinear satellite amplifier; total degradation is normally a back-off trade-off (my inference from the title; not read). It bears on C (best back-off) and should be obtained.
- Companion, Crossref key e_1_2_7_39_1: Mengali, Shankar, Ottersten, "Joint predistortion and PAPR reduction in multibeam satellite systems", ICC 2016, 10.1109/ICC.2016.7510944. It bears on E.
- Tutorial, p. 23: constant-envelope schemes "achieve the best possible PAPR (unit) at the symbol level", and the schemes of the TSP paper aim "not to attain a CE transmission, but rather to optimize the power dynamics". This is the direct positioning against constant envelope (A, D).
- ASMS/SPSC 2016 abstract (10.1109/asms-spsc.2016.7601542): max-min fair symbol-level precoding under per-antenna power constraints for a multibeam satellite. The record lists it as read but reports nothing. It is closer to the study's fixed per-element limit than the TSP power minimisation.
- ICASSP 2018 abstract and tutorial p. 24: the spatio-temporal extension lowers the waveform-level PAPR and is evaluated by symbol error rate over nonlinear channels. It is closer than the TSP paper to pulse-shaped low-PAPR precoding (D).

## 6. To do before citing
Obtain the author copies from orbilu.uni.lu and check the amplifier model, back-off, the normalisation of the error-rate curves and the MMSE comparison of the companion. Until then cite the TSP paper only for what its abstract states.
