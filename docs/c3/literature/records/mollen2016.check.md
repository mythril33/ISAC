# mollen2016 - independent check

Read: arXiv 1510.01397v1, full extracted text pp. 1-12; pages 7-10 as images; Figs. 1, 5(c), 7, 8 enlarged. The journal version was not read.
Citation: matches the stored Crossref and arXiv records.
Quotes: 22 checked with whitespace, hyphen and case normalised; all found. (The paper title in the record is the journal form, one comma more than the preprint.)
Keyword counts: re-run, all reproduced. Figure readings: agree with mine. sim.py: re-run, table reproduced.

## Corrections
1. Sec. 5 and Sec. 7-C, "None of the precoders contains the amplifier model" / "no precoder with the amplifier model inside is tested": too strong. The precoder matrices (52)-(54) and the DTCE problem (56) are amplifier-free, but the user powers (58)-(62) contain D_k, c_k, rho_k, and (70) chooses the operating point and theta (rho of RZF, gamma of DTCE) on a rate whose SINR (45) contains the distortion. The linear design is thus partly distortion-aware (scalar parameters and user powers).
2. Sec. 7-F: the quote stops before its qualifier "at least for low to medium rate requirements" (p. 9).
3. Sec. 7-D, "uses one limit": true of the rate/power results only. Fig. 5(c) plots ACLR against efficiency with marked back-offs from about -90 to -20 dB for both signal types, so the saving at -24 dB can be read from published data (the record does this in Sec. 8.5).
4. Sec. 8.5, the 2 dB back-off offset "leaves the gaps unaffected": not shown. The offset is 1.6 dB (Gaussian) and 2.2 dB (constant envelope) at -45 dB; the simulated gap is 3.6 dB against 3 dB in the paper.

## Overlap (own judgement)
A substantial, B none, C partial, D substantial, E partial, F substantial, G none, H none.

## Missed
- Sec. V p. 10: the uncorrelated distortion "drowns in the thermal noise in representative cases": the mechanism behind claim C.
- Sec. IV-B p. 10 / Fig. 8: without a limit, linear precoders must back off at higher rates to lower in-band distortion; so the rate-dependence of C is also anticipated.
- Fig. 5(b) p. 8: at equal efficiency DTCE has lower in-band distortion than the linear precoders (relevant to E).
- Sec. IV-A p. 8: out-of-band radiation and in-band distortion are named as "the main factors to determine the operating point of the amplifiers"; efficiency depends on signal type, not on back-off alone.
- Sec. I p. 1: [17] already argued that total consumption should fall because of the higher efficiency despite 1-2 dB extra radiated power; this paper finds a tie instead (relevant to F).
