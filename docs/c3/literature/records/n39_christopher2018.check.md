# n39_christopher2018 - independent check

Read level confirmed: ABSTRACT (OpenAlex W2781641819, downloaded again; identical to the reader's abstract.txt). No statement about the content of the thesis itself can be confirmed or refuted.

Reachability: Crossref has no abstract and one link (DiVA FULLTEXT01.pdf). OpenAlex lists two locations, both DiVA (FULLTEXT02 and the urn). The arXiv title search gives 0 results; the arXiv author search gives 9 papers, no thesis. DiVA is not a permitted host and was not tried. So no full text was found on the allowed hosts.

Citation: author, title, Ph.D., publisher, department, ISBN, DOI, "approved" 2018-01-03, empty "issued", no page count: all agree with Crossref/OpenAlex.
Quotes: 13 quoted strings attributed to the abstract (7 passages, 6 short terms), all found. Abstract keyword counts reproduced. The reader's one web search was not repeated.

## Corrections
1. Section 7, "Related papers": the radiation-pattern sentence of the abstract is assigned to mollen2018 only. The part "its gain never is greater than that of the desired signal" matches the abstract of n20 (arXiv 1611.01359v2: "if the OOB radiation is beamformed, its array gain is never larger than that of the in-band signal"). Both papers belong there.
2. Section 7, mollen2016 summary, "roughly equal consumed power": the qualifier "at least for low to medium rate requirements" is missing (see mollen2016.check.md, item 2). At very high rates the linear precoder is ahead.
3. Overlap levels B, C, E, H "none" and A, D, F "partial" are abstract-only levels. They must not be used as levels of the thesis: abstract sentences correspond to papers with higher levels (mollen2016: A, D, F substantial, C, E partial; mollen2018: B, C, G, H partial). The record warns of this in words, but the returned table does not show it.

## Overlap (own judgement; provisional, higher level taken because the text is not available)
Basis: abstract, plus this folder's records of the papers its sentences correspond to. That the thesis includes those papers is an inference, not verified.
A substantial, B partial, C partial, D substantial, E partial, F substantial, G partial (weak), H partial (weak).
From the abstract alone: A, D, F partial; B, C, E, G, H not visible.

## Missed
- The general conclusion "spatial processing with a large number of antennas reduces the impact of hardware distortion in most cases" (abstract): context for claim C (little to gain from amplifier-aware design).
- "the gain of the distortion is reduced with a higher number of served users and a higher number of channel taps" (abstract): the study has few beams and a single-path channel, the unfavourable end of both. The record mentions users and taps only as words that appear.
- Low-noise amplifier result (distortion "partly combines coherently and limits the possible SINR") is not in the results section; minor for the study.
