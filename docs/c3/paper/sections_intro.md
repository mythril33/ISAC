# 1. Introduction

Low-Earth-orbit (LEO) satellites with direct-radiating arrays are expected to serve handheld terminals
directly, and the same downlink signal is a candidate illuminator for sensing: a receiver on or near the
ground can use the echo of a known communication waveform. Whatever the receiver, the transmit side of such
an integrated sensing and communication (ISAC) payload has to answer one question first: how much power can
the array put on a sensing direction while it serves its users?

Published satellite ISAC precoder designs answer this for an idealised transmitter. Of fourteen satellite
ISAC precoder optimisations whose constraints were checked in full text for this study, twelve use one total
power budget and all fourteen assume ideal amplifiers [@yin2022; @you2022 and the works listed in the
literature summary of the repository]. A direct-radiating array is different in three ways:

1. every element has its own solid-state amplifier, so the power limit is per element;
2. an amplifier is efficient only near saturation, where it is non-linear;
3. how hard it may be driven is limited by the out-of-band emission it then creates.

For communication alone, each of the three has been modelled and designed for: per-antenna constraints are
standard in satellite precoding, distortion-aware precoders exist for terrestrial arrays [@aghdam2020] and
for LEO arrays [@you2022; @qureshi2026], and constant-envelope precoding, which lets an amplifier work close
to saturation, has been compared with linear precoding in consumed power for terrestrial massive MIMO
[@mollen2016]. For terrestrial ISAC, distortion-aware beamforming with a third-order amplifier model has
appeared recently [@zhang2026; @chukkapalli2025]. We did not find the ISAC case for a LEO downlink array with
a saturating amplifier per element and an emission limit. This statement is provisional: it rests on two
search interfaces and on works that were read partly or at abstract level (Section 8).

This paper studies that case by numerical experiment under one hardware model. It asks:

- **Q1.** With a saturating amplifier per element and Gaussian signalling, how far is a design that ignores
  the distortion, but uses the best back-off, from an upper bound, and how much of the distance does a design
  with the amplifier model in the optimisation recover?
- **Q2.** Does constant-envelope transmission near saturation give a larger rate–illumination region than
  backed-off linear precoding through the same amplifiers, at equal hardware and at equal DC power, after
  pulse shaping, and when the linear design is allowed crest-factor reduction?

The answers are less favourable to elaborate precoder designs than we expected, and we report them as
found.

**Contributions.**

1. A common model and metric for linear and constant-envelope ISAC transmission through per-element
   saturating amplifiers, with drive caps derived from the adjacent-channel leakage ratio and the out-of-band
   emission mask, a rule on the error-vector magnitude at every user, and an open, tested implementation.
2. An upper bound (Proposition 1) that holds for any transmission scheme with a given per-element output
   power, with a dual certificate that needs no semidefinite solver. Applied to the output power that the
   emission limit permits to a Gaussian signal, it bounds the gain of *any* amplifier-aware linear precoder.
3. Numerical findings for a 600 km S-band scenario anchored on 3GPP parameters (Section 5): the size of that
   gain, the comparison of constant-envelope and linear transmission at symbol rate and after pulse shaping,
   against a clipping-and-filtering baseline, and at equal DC power, with given amplifiers and with amplifiers
   resized for the waveform. A second case in Ku band, and the main case at other saturation powers, are reported
   apart from it.
