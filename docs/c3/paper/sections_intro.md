# 1. Introduction

Low-Earth-orbit (LEO) satellites with direct-radiating arrays are expected to serve handheld terminals
directly, and the same downlink signal is a candidate illuminator for sensing: a receiver on or near the
ground can use the echo of a known communication waveform. Whatever the receiver, the transmit side of such
an integrated sensing and communication (ISAC) payload has to answer one question first: how much power can
the array put on a sensing direction while it serves its users?

Published satellite ISAC precoder designs answer this for an idealised transmitter. Of fourteen satellite
ISAC precoder optimisations whose constraints were checked in full text for this study, twelve use one total
power budget (for example @you2022beam; the two others, among them @yin2022, set an equal power per feed or
antenna) and all fourteen assume ideal amplifiers [@you2022beam; @yin2022 and the works listed in the
literature summary of the repository]. A direct-radiating array is different in three ways:

1. every element has its own solid-state amplifier, so the power limit is per element;
2. an amplifier is efficient only near saturation, where it is non-linear;
3. how hard it may be driven is limited by the out-of-band emission it then creates, and the distortion that
   stays inside the channel is limited by a rule on the signal quality at the users.

For communication alone, the power limit per element, the non-linear amplifier and transmission close to
saturation have each been modelled and designed for: per-antenna constraints are standard in satellite
precoding, distortion-aware precoders exist for terrestrial arrays [@aghdam2020] and for LEO arrays [@you2022;
@qureshi2026], and constant-envelope precoding, which lets an amplifier work close to saturation, has been
compared with linear precoding in consumed power for terrestrial massive MIMO [@mollen2016]. For terrestrial
ISAC, distortion-aware beamforming with a third-order amplifier model [@zhang2026] and distortion-aware
precoding under residual hardware impairments (@chukkapalli2025, read as an abstract only) have appeared
recently. We did not find the ISAC case for a LEO downlink array with a saturating amplifier per
element and an emission limit. This statement is provisional: it rests on two search interfaces and on works
of which some were read only as abstracts (Sections 7 and 8).

This paper studies that case by numerical experiment under one hardware model. It asks:

- **Q1.** With a saturating amplifier per element and Gaussian signalling, how far is a design that ignores
  the distortion, but uses the best back-off, from an upper bound, and how much of the distance does a design
  with the amplifier model in the optimisation recover?
- **Q2.** Does constant-envelope transmission near saturation give a larger rate–illumination region than
  backed-off linear precoding under the same emission rules, at equal hardware and at equal DC power, after
  pulse shaping, and when the linear design is allowed crest-factor reduction?

In S band the answers are less favourable to elaborate precoder designs than we expected. In Ku band the design
with the amplifier model gains more over the baseline at low and middle rates than in the main S-band case, but it
draws more DC power for it, and most of the gain is gone when the DC load is held to at most 0.60. At equal DC load,
the one that the baseline draws under this cap, nothing is left with the main amplifier curve at SINDR targets of 2.4,
4.4 and 5.9 dB (medians over five arrangements of the users: 0.02, 0.00 and 0.00 dB); at the lowest common rate 0.2 dB
is left, for one arrangement. We report both as found.

**Contributions.** The list says what the paper contains. No item is claimed to be new on its own: the
ingredients are largely known, the bound is a small step from known results, and every statement about what is
missing in the literature is provisional.

1. A common model and metric for linear and constant-envelope ISAC transmission through per-element saturating
   amplifiers, with drive caps derived from the adjacent-channel leakage ratio and the out-of-band emission
   mask, a rule on the error-vector magnitude at every user, designs that are held to the user SINDR and to
   this rule as measured on their pulse-shaped signals, and an open, tested implementation.
2. An upper bound (Proposition 1) that holds for any transmission scheme with a given per-element output power,
   with a dual certificate that needs no semidefinite solver. Applied to the output power that the drive cap
   permits to a Gaussian signal, it bounds the gain of *any* amplifier-aware linear precoder at the rates that
   the baseline reaches.
3. Numerical findings for a satellite at 600 km in two cases anchored on 3GPP parameters (Sections 2.7 and 5),
   each with the emission rules of its band: S band (20 MHz, leakage ratio of 24 dB) and Ku band (100 MHz,
   16 dB). For both: the size of that gain and its DC cost, and the comparison of constant-envelope and linear
   transmission after pulse shaping and against a clipping-and-filtering baseline. For S band also the comparison
   at equal DC power, with given amplifiers and with amplifiers resized for the waveform, a sweep of the leakage
   limit, and the main case at other saturation powers. For Ku band also stronger baselines and four further
   arrangements of the users. For both, designs on softer amplifier curves (S band with one arrangement only). The
   two bands are reported apart from each other.
