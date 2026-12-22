# n14_siddarth2025 - independent check

Read: v2 (t.txt) first page to last; pages 3, 4, 8-12 as page images; v1 text for Secs. I-III, V, VI and App. B. Citation confirmed (arXiv API, OpenAlex W4417127466).
Quotes: 13 checked, 13 found ("traffic-aware ..." only after resolving an ff ligature). "distortion-neglecting" is v1 only, as the record says. Zero-hit keyword list of the record confirmed.

## Corrections
1. Record Sec. 6 repeats "about 50% EE gain over REF-E at 80 dB (Class B)". The v2 text says so (Sec. IV-A, pp. 8-9), but the paper's own Fig. 3 (about 1.4 against 0.12 Mbit/J) and Fig. 6 (about 10 at the point (80, 80) dB) show about one order of magnitude. v1 Sec. V-A words the 50% as the ADDITIONAL gain from optimising the antenna count, i.e. over DEEP. Checker's recomputation from Eqs. (2)-(8) with Table III (scripts/n14_siddarth2025/fig3.py): 11.4x over REF-E, 2.1x over DEEP. The recomputation reproduces Fig. 4 end points (DEEP 33.7 / -5.3 dB, DEEP-DEAL 20.0 / 3.1 dB). Do not cite the 50%.
2. Record Sec. 7 C, "the gains mix back-off, user split and antenna count": true for Figs. 6, 10, 11, not for the equal-path-loss case (Figs. 3, 4). There omega = 1/K is optimal (Sec. IV-A, p. 9) and M = 32 for both DEEP and REF-E, so DEEP against REF-E is back-off alone.

Minor: radiated power at 2.4 dB IBO is 3.24 dB below saturation, not 3.3. Other check values reproduced.

## Overlap (own)
A partial, B none, C partial, D none, E none, F partial, G none, H none.

## Missed
- See correction 2: in the homogeneous case the distortion-aware scheme DEEP is zero forcing at its best back-off; its advantage over the 6 dB reference is back-off choice only and nearly vanishes near 160-170 dB. In line with C, but in bit/J and without an emission limit.
- v1 and v2 disagree on where REF-E is near-optimal: about 135 dB (v1 Sec. V-A) against 160-170 dB (v2 Sec. IV-A). No explanation in v2.
- FixedSDR (Sec. IV, p. 8; Fig. 10) is the nearest thing to a "simple model with optimised back-off" baseline: IBO optimised in 3-9 dB, equal power, M = 32. Described inconsistently (IBO "equal 6 dB is assumed" and optimised).
- Conclusion (Sec. V, p. 12): near-saturation operation is EE-optimal for high path loss when paired with antenna scaling. Contrast for F and for an emission-limited drive.
- Exhaustive check covers only M <= 500 and P <= 15000 W (Sec. IV-A, p. 9), while DEEP-DEAL reaches M near 1000 at 200 dB (Fig. 5).
- Companion arXiv 2509.06491 (doi 10.1109/TWC.2025.3632114; abstract only): median sum-rate gains of 4x (64 antennas) and 50% (512) over "distortion-neglecting" solutions. The stronger possible objection to C; read it.
