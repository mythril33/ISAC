# n20_christopher2018 - independent check

Read level of the check: full (arXiv 1611.01359v2, all 15 pages of extracted text; PDF pages 3 and 6-12 viewed). Citation confirmed through Crossref and the arXiv API. The published version was not read; its Crossref reference list does contain Pozar, as the record says.

## Quotes
41 quoted strings (keywords included) compared by script; 37 found, and all quotations from the paper are present. Three strings that did not match are not quotations ("24 dB" and "38.108" reported as 0 hits, "sum rule against per-element rule"); "Microwave Engineering" is from the Crossref list.

## Corrections (emphasis, not wrong numbers)
1. Record secs. 8.6 and 10 use the sentence "If the same transmitted power is used ... cannot necessarily be relaxed" (Sec. 6, p. 13) as the opposite case and as justification for not relaxing. The next sentences soften it: a stricter constraint is only necessary if there is a non-negligible risk of large OOB array gain, that risk is increasingly small for large arrays, and using legacy transmit power "is seldom necessary". Observation (i), p. 7, says the legacy ACLR is sufficient, not that it must be kept.
2. Record sec. 8.6 counts 28 third-order directions for K = 4. A design with a separate sensing beam has 5 spatial components: at most 5 + 20 + 30 = 55 (checker's count), still below 64 but close.

## Overlap
A partial (emission measure and per-antenna nonlinearity only); B, C, D, E, F, G, H none.

## Missed
- Sec. 6, p. 13: the array ACLR is proposed "to avoid measuring directly on each of the individual transmit signals in the array" - directly against a per-element rule.
- Sec. 3, p. 5: with one line-of-sight user the envelope is the same at each antenna, so distortion has the same beamforming as the in-band signal. Relevant to distortion counted as useful illumination.
- Abstract, p. 1: with the same total radiated power, OOB radiation from large arrays is never more severe than from a legacy system with the same ACLR. This covers the equal-power case of the study.
- Sec. 5, p. 11: the ACLR requirement should be relaxed by the same amount by which the radiated power is reduced. A quantitative rule, conditional on power reduction.
- Pointer not listed: ref. [7] Zou et al., Globecom Workshops 2015 (amplifier nonlinearity in multi-user massive MIMO downlink), cited in Sec. 2, p. 3.
