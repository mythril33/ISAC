# n25_zhuoran2026 - independent check

Read by the checker: whole extracted text q.txt (pp. 1-13); pp. 10-12 and eq. (30) as images; Fig. 10 enlarged. Citation confirmed (stored arXiv API answer; OpenAlex W7234202369 queried again).
Verdict: record sound. Read level "full" is credible. Two corrections, both about how the gains are summarised for claim C.

## Quotes
24 quotes checked, all found. One is split by the first-page footer in the extraction ("exploiting the ... spatial redundancy", Sec. I); eq. (43e) is a transcription; "precoder-guided correlation proxy" is "proxies" in the text (Sec. V-A, p. 5).
Keyword counts of section 11 re-run: same counts. Own calculations re-run: c_pc 0.874, 0.0415, 14.8 dB; PA error -19.6 / -16.3 dB: reproduced.

## Corrections
1. Claim C (sec. 7): "a clear gain is reported at high Es/N0". By eye in Fig. 10 (p. 12) Proposed Full is above lambda Sweep and Outer Placement at every point: about 5.8 vs 4.9 at 30 dB (17 %), 8.6 vs 8.0 at 40 dB, 11.3 vs 10.4 at 50 dB, 13.4 vs 11.5 at 60 dB. The gain with the partition optimised is not confined to high Es/N0; only the lambda-only gain vanishes at 30-40 dB.
2. Claim C: "gain is small" holds for rate only. The same lambda-only step lowers the BER at 60 dB from 3.1e-3 to 5.8e-4 (Table III, p. 12), about five times. The number is in sec. 6 of the record but not weighed under C.

## Overlap (own levels)
A partial; B none; C partial; D none; E partial; F none; G none; H none.

## Missed
- Sec. IV, p. 4: "the data-branch PA distortion is mitigated without distortion-aware data precoding", because PC limits the peaks. The most direct statement of the work on claim C (assertion, reference [7] concerns the compensation precoder; not tested by a comparison here).
- Fig. 10: at 30 dB Random Partition (about 5.5) is above lambda Sweep and Outer Placement (about 4.9).
- Ref. [2], Ochiai, IEEE Trans. Commun. 61(4), 1460-1472, 2013, amplifier efficiency and distortion of band-limited systems: source of the Gaussian-input PA analysis (Sec. V-C, p. 6); not named in the record, a lead for D and F.
