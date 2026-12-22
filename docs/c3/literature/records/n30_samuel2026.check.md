# n30_samuel2026 - independent check

## Basis
- Whole extracted text p.txt read, pages 1-17; PDF pages 7-9, 13, 14 viewed as images.
- Citation re-verified: arXiv API (2612.28256v1, title, six authors, 2026-12-17), OpenAlex W7252901080 (title, DOI agree), Crossref "Resource not found".
- 19 quoted passages searched (script scripts/n30_samuel2026/check_scan.py): all found. The keyword scan reproduces the record's zero hits and counts.
- Read level "full" is consistent with the record's content.

## Corrections
1. Record Sec. 3: "Antennas enter only as a scalar linear gain G_a ... in the link budget". Not correct. The street-canyon channel uses directional patterns: path amplitudes "account for the transmit and receive antenna gains in the corresponding path directions", with Gaussian main lobes, a sidelobe floor and a random pointing error (Sec. II-B, p. 5; Table II, p. 10: isotropic or 25 dBi). The conclusion (no array, no spatial precoding) stands. The G reason "antennas are scalar gains in Eq. (6)" needs the same limit.
2. Record Sec. 7 D: at equal radiated power the advantage "vanishes". The text says "nearly the same" range; in Table III (25 dBi, P_avg) DFT-s-OFDM is 24 m and OFDM 25 m, and at 35 dBi ODDM/AFDM are 73 m against 76 m.
3. Record Sec. 8: "The first quoted phrase is verbatim in the abstract" does not say which phrase, so it cannot be checked.
4. Record Sec. 8: "peripheral ... threatens none of the claims A-H" is too weak beside its own D partial, F partial and Sec. 7 D ("not present the general principle as its own").

## Missed
- Ranking reversal, relevant to F: at equal P_avg OFDM has 11-13 % higher spectral efficiency than the other CP waveforms at 24 m; at equal P_sat DFT-s-OFDM has both longer range and higher spectral efficiency than the other CP waveforms (Sec. III-E, p. 14, Fig. 15). Table III, 25 dBi: OFDM 25 / DFT-s-OFDM 24 m at P_avg, 22 / 24 m at P_sat.
- The TD advantage (2.2 dB) equals the OBO difference (5.1 - 2.9 dB) because the distortion SNR penalty is a common 1.4 dB (Sec. III-D, p. 13). This is the same identity as in D, for communication too, and the text says it "can be translated into additional radiated power at equal PA saturation power".
- OBO uses the mean total output power P_out (p. 7), so distortion power is implicitly inside the radiated power that sets the sensing range, while the sensing reference X is formed from s before the amplifier (Sec. II-C, p. 6; Fig. 1). This differs from the study, whose sensing receiver knows the amplified signal.
- PAPR and OBO are explained by the fourth moment of the time-domain samples (Eq. (14) with P for V, p. 13).
- Leads: refs. [12], [13] (THz waveforms under hardware limits; [13] recommends single carrier for power-limited links), [35] (total degradation).

## Own overlap
A partial; B none; C none; D partial (upper end: principle and sensing consequence present; constant envelope, emission limit, precoding and curve dependence absent); E none; F partial (reversal shown, but radiated/saturation power, not DC power); G none; H none.
