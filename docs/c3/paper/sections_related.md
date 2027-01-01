# 8. Related work

*Per-element power.* @liu2020joint solve ISAC beamforming with equal per-antenna power by a semidefinite relaxation
that they prove tight; the max-min beampattern-gain objective that we call illumination is used by @hua2023. For LEO
ISAC, @yin2022 impose equal per-feed power. The loss of a per-element limit against a total budget for a planar
line-of-sight array is a baseline of this paper, not a contribution.

*Amplifier non-linearity.* The Bussgang decomposition for arrays and the spatial structure of the distortion are
established [@demir2021; @mollen2018]: in line of sight the distortion of steered beams is itself beamformed,
towards a small set of directions. Distortion-aware precoding for communication uses polynomial models and
gradient methods [@aghdam2020]; for LEO satellites @you2022 use a third-order polynomial and @qureshi2026 a
modified Rapp model per antenna with a covariance series close to ours. In terrestrial ISAC, @zhang2026 design
distortion-aware beamformers with a third-order polynomial and compare with a distortion-unaware version;
@chukkapalli2025, read as an abstract only, maximise target illumination under SINDR constraints, and @salman2025
compare a distortion-aware with a distortion-unaware ISAC precoder for an additive distortion without an amplifier
curve. None of these,
as far as they were read, combines a saturating model, a per-element drive limit derived from an emission
requirement, and a certified bound on what amplifier awareness can gain.

*Dependence on the amplifier curve and on consumed power.* That a design which knows the distortion gains more when
the amplifier is less linear is published: @zhang2026 report it for a growing third-order coefficient, and
@liu2025sigmadelta (read in part, as a preprint) find that the advantage of their spatial sigma-delta precoding over
a backed-off precoder shrinks as the smoothness of a modified Rapp amplifier grows. Our Ku-band results point in the
same direction and claim nothing beyond that; in S band, where one layout was run, no such trend is seen
(Section 5.10). Advantages of distortion-aware linear precoding at equal consumed power or equal rate are reported by
@aghdam2020, @aghdam2021 (text read almost in full, without the figures) and @feys2025 (read in full as a preprint)
for terrestrial arrays and by @qureshi2026 for a LEO array. Our Ku-band case leaves little of the gain under a DC cap;
the discussion lists how the settings differ.

*Constant envelope.* Per-antenna constant-envelope precoding for many users is studied by @mohammed2013. The study
closest to our second question is @mollen2016: with a Rapp amplifier, a class-B consumption law and an emission limit
of $-45$ dB they find the consumed power of constant-envelope and linear precoding about equal in terrestrial massive
MIMO. Our limits (a leakage ratio of 24 dB in S band and 16 dB in Ku band, an emission mask and an error-vector
magnitude), geometry (line of sight, few users) and sensing objective differ; we did not reproduce their setting, so
our comparisons at equal DC power, in either meaning of Section 2.2, neither confirm nor contradict theirs.
Symbol-level and constant-envelope precoding have been proposed for satellite forward links [@spano2018; @tsinos2020]
(the former read as an abstract only; the latter, whose text was read in the author version, without the curves of
its figure, compares constant-envelope with linear MMSE precoding through a memoryless Saleh amplifier model at the
same 10 dB input back-off, by uncoded symbol error rate, without an emission limit and without sensing) and
constant-modulus waveforms for ISAC [@liu2021cm; @wu2025]. The two ISAC works, read as preprints in full text,
have no amplifier model and no back-off in their comparisons with other designs.

*Distortion as illumination.* @dong2026wcl point out for a single antenna that amplifier distortion known to
the sensing receiver is signal, not noise. Our illumination metric counts the whole output for that reason; the
results file lists the linear part of D2 and D3 separately.
