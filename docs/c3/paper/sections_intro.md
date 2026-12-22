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
search interfaces and on works that were read partly or at abstract level (Section 7).

This paper studies that case by numerical experiment under one hardware model. It asks:

- **Q1.** With a saturating amplifier per element and Gaussian signalling, how far is a design that ignores
  the distortion, but uses the best back-off, from an upper bound, and how much of the distance does a design
  with the amplifier model in the optimisation recover?
- **Q2.** Does constant-envelope transmission near saturation give a larger rate–illumination region than
  backed-off linear precoding through the same amplifiers, at equal hardware and at equal DC power, after
  pulse shaping, and when the linear design is allowed crest-factor reduction?

The answers are less favourable to elaborate designs than we expected, and we report them as found.

**Contributions.**

1. A common model and metric for linear and constant-envelope ISAC transmission through per-element
   saturating amplifiers, with drive limits derived from an adjacent-channel leakage requirement, and an open,
   tested implementation.
2. An upper bound (Proposition 1) that holds for any transmission scheme with a given per-element output
   power, with a dual certificate that needs no semidefinite solver. Applied to the output power that the
   emission limit permits to a Gaussian signal, it bounds the gain of *any* amplifier-aware linear precoder.
3. Numerical findings for a 600 km S-band scenario anchored on 3GPP parameters (Section 5): the size of that
   gain, the comparison of constant-envelope and linear transmission at symbol rate and after pulse shaping,
   against a clipping-and-filtering baseline, and at equal DC power in two senses that give opposite signs.

# 7. Related work

*Per-element power.* Per-antenna ISAC beamforming with a tight semidefinite relaxation is due to
@liu2020joint; the max-min beampattern-gain objective that we call illumination is used by @hua2023. For LEO
ISAC, @yin2022 impose equal per-feed power. The loss of a per-element limit against a total budget for a
planar line-of-sight array is a baseline of this paper, not a contribution.

*Amplifier non-linearity.* The Bussgang decomposition for arrays and the spatial structure of the distortion
are established [@demir2021; @mollen2018]: in line of sight the distortion of steered beams is itself
beamformed, towards a small set of directions. Distortion-aware precoding for communication uses polynomial
models and gradient methods [@aghdam2020]; for LEO satellites @you2022 use a third-order polynomial and
@qureshi2026 a modified Rapp model per antenna with a covariance series close to ours. In terrestrial ISAC,
@zhang2026 design distortion-aware beamformers with a third-order polynomial and compare with a
distortion-unaware version; @chukkapalli2025 maximise target illumination under SINDR constraints. None of
these, as far as they were read, combines a saturating model, a per-element drive limit derived from an
emission requirement, and a certified bound on what amplifier awareness can gain.

*Constant envelope.* Constant-envelope multi-user precoding was introduced by @mohammed2013. The study closest
to our second question is @mollen2016: with a Rapp amplifier, a class-B consumption law and an emission limit
of $-45$ dB they find the consumed power of constant-envelope and linear precoding about equal in terrestrial
massive MIMO. Our limit (24 dB), geometry (line of sight, few users) and sensing objective differ; our
finding at equal DC power is consistent with theirs in kind. Symbol-level and constant-envelope precoding
have been proposed for satellite forward links [@spano2018; @tsinos2020] and constant-modulus waveforms for
ISAC [@liu2021cm; @wu2025]; in the parts read, the comparison with linear precoding uses ideal amplifiers on
the linear side.

*Distortion as illumination.* @dong2026wcl point out for a single antenna that amplifier distortion known to
the sensing receiver is signal, not noise. Our illumination metric counts the whole output for that reason
and reports the linear part separately.
