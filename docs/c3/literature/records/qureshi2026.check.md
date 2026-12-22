# qureshi2026 - independent check

Read level confirmed: FULL (raw.txt first line to last; PDF pages 2-6 as images; figures on fig-5.png). Citation confirmed with the arXiv API (v1 only, 19 Oct 2026, comment "Accepted at IEEE GLOBECOM 2026 Workshops (GC Wkshps)").

## Quotes
16 passages searched, all present. Two (the URA sentence in Sec. II; the "Ito-Hermite" sentence in Sec. I-B) miss an automatic string match only because of a figure break and the accent; confirmed by reading. The keyword scan of Sec. 11 was repeated: all listed zero hits confirmed.

## Corrections
1. Record 8.4 (and 6, 7-C): the 8.3-52 % is treated as a design gain and converted to 0.35-1.8 dB DC / 0.7-3.6 dB radiated power. The figures show that it is almost certainly an outage average. Model: baseline power = f * P_proposed + (1-f) * P_full-saturation, with f = fraction of fully served instances (Figs. 2b, 3b, 4b) and P_full = 100 p_sat/0.785 W from eq. (12). It reproduces all 15 plotted baseline points within 3.4 % (M = 4: 52.5 against 52 W; M = 6: 84.7 against 84.5; M = 8: 106.7 against 106; gamma = 2 dB: 108.7 against 108.5). Script: scripts/qureshi2026/check_mix.py. So on instances that it can serve, the unaware scaled precoder uses about the same DC power as the aware one; the aware advantage is feasibility (outage). Checker's inference from figure readings; the paper does not state how it averages. The record raised the possibility (8.2 b/c) but did not test it. The dB conversion should be withdrawn.
2. Record 6, OBO table: for the same reason the baseline "OBO at most" column is a mixture of instances at full saturation and backed-off instances, not an operating point of the baseline.

## Overlap (own judgement)
A partial; B none; C partial (closest point of contact); D none; E none; F partial; G none; H none.

## Missed
- The outage-average reading above, and that M = 2 (curves coincide, both 100 % served, Fig. 2) is an aware = unaware result at light load.
- Sec. III-C, p. 4: qualitative statement that saturation imposes a maximum SINDR, making targets "unreachable for a given set at any precoder design"; no bound is derived.
- Sec. I-A, p. 1: leads for claims C and F: [7], [8] (distortion-aware satellite precoding, energy efficiency), [3] (consumed PA power at fixed sum rate), [11], [12] (PA consumption with QoS, distortion not in the QoS constraint; [12] is satellite).
- Sec. I-A, p. 1: the authors argue that the HPA must work in saturation for efficiency, opposite to an emission-limited drive.
- The aware 100 % served figures are for admitted users, after admission control (Sec. IV, p. 5).
