# Review of `docs/c3/FORMULATION.md` (v0.2) and `src/satisac` — lens: payload realism and thesis value

Reviewer role: sceptical thesis advisor with satellite payload experience. Date: 22 Dec 2026.
This file replaces any earlier partial report at this path.

## 0. What was reviewed, and how

- Document: `docs/c3/FORMULATION.md` v0.2 (md5 `5f188ad9…`), read in full. Literature notes L4, L5, L6 consulted
  (sections named where used); L8 headings only.
- Code: the working tree changed while this review ran (uncommitted edits at 04:50–05:05 UTC on top of commit
  `73c9398`). All numerical checks were run against one frozen copy taken at 04:52 UTC
  (`/tmp/claude-0/s/956804330469/scratchpad/c3review/payload_v02/snap`, sha256 over the sorted `*.py` list
  `750cb938…`). The later live edits were diffed at 05:05 UTC: lint changes, an `orthogonal=True` option in
  `solve_constant_envelope`, a corrected `equivalent_linear`. `designs/backoff.py`, `evaluate.py`, `pa.py`,
  `link.py` are identical in snapshot and live tree. No finding below depends on a line that changed, except
  item C12 in section 8 and one bullet of section 6.2, which say so.
- Tests: `tests/test_satisac_{array,evaluate,link,pa}.py` pass (33 tests, 12 s). `tests/test_satisac_designs.py`:
  12 of 13 pass on the snapshot, 13 of 13 on the live tree at 05:05 UTC.
- Evidence. Every number in this report comes from a script in
  `/tmp/claude-0/s/956804330469/scratchpad/c3review/payload_v02/scripts/` with its output in
  `/tmp/claude-0/s/956804330469/scratchpad/c3review/payload_v02/out/` (index in section 14). The scratchpad is
  not durable; copy the directory if the numbers are to be kept. Four of the scripts (`bandlimited_pa.py`,
  `rq_checks.py`, `compliance.py`, `sensing_budget.py`) come from the interrupted earlier run of this review; they
  were re-run here and reproduce their earlier output byte for byte.
- All experiments are small: one amplifier, one beam, or a 4 x 4 array with three users. They show sizes and
  directions of effects. They are not thesis results.
- Read levels of the sources are in section 13. Statements marked "reviewer's experience" are not sourced.

## 1. Verdict

1. As posed, the differences between designs that the thesis sets out to measure are of the same size as, or
   smaller than, what the model leaves out. The one-sample-per-symbol amplifier model (1 to 2 dB of SINDR, 3 to
   8.5 dB of leakage ratio), the definition of the D2 baseline (1.6 to 5.8 dB) and the DC-power law (up to
   0.95 dB) each move the answer to RQ2 or RQ3. Numbers in sections 3 and 6.
2. B1 is textbook. In eight 4 x 4 cases, including two users 0.6 beamwidths apart, the per-element limit costs
   0.00 to 0.11 dB (`code_checks.out`). One paragraph and one small figure, not a chapter.
3. RQ2(b), the recovery by the amplifier-in-the-loop design, is mostly an artefact of how D2 is coded. Against D2
   as coded D3 gains 1.6 dB to "D2 has no feasible point". Against a still distortion-unaware baseline that
   refers the back-off to the amplifier output, D3 gains 0.08, 0.38 and 0.41 dB in three noise-limited cases and
   2.6 dB in one distortion-limited case (`d2_fair.out`). The honest headline of RQ2 is the distortion-limited
   case only.
4. RQ3 at one sample per symbol is close to predetermined. A constant-envelope block radiates all of
   `N P_sat`; a Gaussian design must back off. In the 4 x 4 cases D4 beats D3 by 0.5 to 6.0 dB of illumination
   (`code_checks.out`). When the same designs are sent as root-raised-cosine waveforms through the same
   amplifiers, D4 misses its SINDR target by 1.0 to 2.1 dB, D3 exceeds its target by up to 0.9 dB, and both
   operating points have an adjacent-channel leakage ratio of 15.5 to 21 dB against the 24 dB that TS 38.108
   requires of the LEO class (`shaped_e5.out`). The pulse-shaped comparison is the result; in v0.2 it is listed
   last, as a robustness check (E5).
5. "Sensing" in this thesis is the EIRP towards a direction that is not a user. That is defensible as
   illuminator design. It is not defensible as monostatic radar from the payload: with every element at
   saturation on one target, an 8 x 8 array gets -0.1 dB echo signal-to-noise ratio from a 30 dBsm target at nadir
   after 10 ms of coherent integration, and -14.5 dB at 30 degrees elevation, with no losses, no clutter and a
   receiver that an FDD payload does not have (`link_checks.out`). The document says most of this; the title
   and the question wording do not.
6. It is a feasible master's thesis in six months part-time, because the solvers already run. It becomes a
   thesis worth defending only if the oversampled, mask-constrained comparison is made the core and the
   baselines are repaired. Section 12 lists the changes in priority order.

## 2. Are RQ1–RQ3 worth a thesis, and answerable in six months of part-time simulation?

Feasibility is not the problem. D0–D4, the evaluator and a dual certificate exist; a D4 block of 16 x 1024
phases solves in about 10 s and one of 16 x 128 in 1 to 2 s (4 x 4, one thread). The 8 x 8 and 16 x 16 cases
will cost more, by an amount that was not measured here; nothing seen suggests months.

The problem is the content of the answers.

| Question | What the present model will deliver | Worth |
|---|---|---|
| B1 | Loss of 0 to 0.1 dB except for sub-beamwidth separations. | Baseline only. The document already says so. |
| RQ2(a) loss of a distortion-unaware design | A number that depends on the D2 grid and on whether back-off is input- or output-referred (section 6.1). | Not reportable until D2 is defined as an engineer would run it. |
| RQ2(b) recovery by D3, drive level | 0.1 to 0.4 dB where noise limits; the mean drive is within 1 dB of the 10 dB cap in 6 of 7 cases (+9.1 to +10.0 dB), so the "drive-level rule" is the cap, an arbitrary modelling number. In the distortion-limited case the gain is real (2.6 dB in one case). | Thin in the 3GPP handheld scenario; informative only where distortion binds. |
| RQ2(c) where the distortion goes | Third-order directions `u_i + u_j - u_k`: known structure (L4 section 5.7 derived it already). New only if tied to a consequence: users desensitised by a strong sensing stream, adjacent-band flux on the ground. | Moderate, if S3 is defined properly (section 4, item 11). |
| RQ3 symbol-rate | D4 wins at equal `P_sat` by roughly D3's output back-off. Under the document's DC law, equal DC means equal radiated power for both, so the equal-DC answer is decided by the law, not by the design (section 6.3). | Predictable from three scalar curves. |
| RQ3 pulse-shaped, with emission limit | Not known. The preview in section 3.4 shows the ordering partly survives and the size does not. | This is the question a payload engineer would pay for. |

Proposed re-scope for six months: (1) repair baselines and the DC accounting, two weeks; (2) oversampled,
differentiable evaluation with adjacent-channel leakage and in-band error for every reported point, three
weeks; (3) redesign D3 and D4 under the emission limit, six to eight weeks, with a fallback (symbol-rate
designs re-tuned by a margin and a drive sweep, evaluated oversampled) that takes one week; (4) experiments on
8 x 8 and 16 x 16, four weeks; (5) robustness and writing. Drop S2 to one table. Drop B1 to one figure.

## 3. Size of the prize (numbers)

### 3.1 One beam, one user in the beam (closed forms plus quadrature, `prize.out` section B, Rapp `p = 2`)

`SNR_sat = N^2 g` is the signal-to-noise ratio with every element at `P_sat` and an ideal amplifier (the D1
bound). "D2 = D3": one Gaussian stream, best common drive up to the 10 dB cap; in one beam the common drive is
the only free variable, so the aware and the unaware design coincide. "CE-G": constant envelope with Gaussian
user symbols; the best a constant-envelope array can do for one user is to deliver the symbol clipped at the
coherent amplitude `N a_out`, i.e. an array-level soft limiter (proof: for fixed correlation with the symbol,
the clip minimises the received power). "CE-PM": constant envelope carrying unit-modulus symbols, mutual
information of a uniform-phase input computed by numerical integration.

| `SNR_sat` [dB] | D1 rate | D2 = D3: drive [dB], OBO [dB], rate (SINDR loss to D1) | CE-G rate | CE-PM rate |
|---|---|---|---|---|
| 0.0 | 1.000 | +10.0 (cap), 0.39, 0.731 (1.80 dB) | 0.733 | 0.978 |
| 5.6 | 2.211 | +4.25, 1.24, 1.536 (2.81 dB) | 1.562 | 1.969 |
| 11.6 | 3.950 | -0.25, 2.80, 2.676 (4.28 dB) | 2.774 | 3.014 |
| 15.0 | 5.028 | -2.00, 3.72, 3.404 (5.18 dB) | 3.561 | 3.586 |
| 19.0 | 6.330 | -3.75, 4.83, 4.310 (6.25 dB) | 4.552 | 4.254 |
| 22.0 | 7.317 | -5.00, 5.75, 5.016 (7.04 dB) | 5.331 | 4.754 |

Rates in bit/s/Hz. Three consequences.

- The gap between D1 and D2 is 1.8 to 7.0 dB of SINDR, and in this case no design recovers it: D3 equals D2,
  and a constant envelope with Gaussian symbols recovers 0.01 to 0.98 dB. The sentence under Proposition 1,
  "The gap between D2 and D1 is what a better design could recover", is false. The D1 bound ignores the
  envelope limit; most of the gap is not available to any scheme whose received signal must vary in amplitude.
- With the Gaussian-symbol metric of Section 3.4, D4 is worth at most 1 dB of SINDR on the communication side
  here. With phase-only signalling a constant envelope carries 0.25 to 0.43 bit/s/Hz more than D2 = D3 for
  `SNR_sat` from 0 to 11.6 dB, the range of the document's main scenario, and less above about 19 dB. The answer
  to RQ3 changes sign with the signalling assumption at the two ends of the SNR range.
- For Rapp `p = 3` the same table gives a CE-G advantage of 0.01 to 0.49 dB. A soft limiter gives zero by
  construction. D4's communication-side advantage over D3 in one beam is the knee of the Rapp curve, i.e. what
  predistortion removes.

### 3.2 Pure illumination, no users (`prize.out` section C)

In units of `N^2 P_sat`: Gaussian beam at the 10 dB drive cap, -0.39 dB with `R = R_y` and -1.18 dB with
`R = B R_x B^H`; constant envelope, -0.02 dB (Rapp `p = 2`). The whole sensing-only difference between D3 and
D4 is 0.4 dB or 1.2 dB depending on which variant of S1 is taken.

### 3.3 4 x 4 array, three users, one sensing direction (snapshot code, `code_checks.out`)

Illumination in dB relative to `N^2 P_sat`. `SNR_sat` is per user with the whole array; "close" puts two
users 0.6 beamwidths apart. D2 uses the grid of the package's own test style (IBO -10 to +8 dB, margins 0 to 3 dB).

| `SNR_sat`, geometry, target SINDR | D0 | D1 | D2 as coded | D3 (mean drive) | D4, L = 128 |
|---|---|---|---|---|---|
| 10 dB, separated, -3 dB | -0.32 | -0.34 | -4.99 | -1.24 (+10.0 dB) | -0.68 |
| 10 dB, separated, 2 dB | -1.70 | -1.75 | none feasible | -4.96 (+10.0 dB) | -3.23 |
| 10 dB, close, -3 dB | -0.26 | -0.27 | -5.06 | -1.15 (+10.0 dB) | -0.63 |
| 10 dB, close, 2 dB | -2.29 | -2.40 | none feasible | -9.24 (+9.6 dB) | -4.99 |
| 20 dB, separated, 5 dB | -0.23 | -0.23 | -4.66 | -1.87 (+9.4 dB) | -0.55 |
| 20 dB, separated, 10 dB | -0.91 | -0.91 | -12.64 | -7.90 (+0.6 dB) | -1.86 |
| 20 dB, close, 5 dB | -0.41 | -0.43 | -5.43 | -2.22 (+9.1 dB) | -0.89 |
| 20 dB, close, 10 dB | -1.66 | -1.76 | none feasible | solver returned no feasible point | -3.20 |

- D0 to D1: 0.00 to 0.11 dB.
- D4 is 0.3 to 2.6 dB below the D1 bound; D3 is 0.9 to 7.0 dB below it.
- Time sharing (pure-sensing constant-envelope slots mixed with communication-only D3 slots) is 0.4 to 3.1 dB
  worse than D3 at the same minimum rate in this symbol-rate model, for separated users at `SNR_sat` 10 and
  20 dB (`code_checks.out`, second block). With mask-limited back-offs a single-beam estimate reverses this at
  `SNR_sat` of 0 to 5 dB (ratio of time-shared to simultaneous rate 1.01 to 1.26, `rq_checks.out` section 3).
  The chord must therefore be on every front.

### 3.4 The same D3 and D4 designs as pulse-shaped waveforms (`shaped_e5.out`)

Root-raised-cosine, roll-off 0.2, 8 samples per symbol, Rapp `p = 2` per element, matched filter at the user,
SINDR by regression on the user's symbols. Leakage ratio on total radiated power, adjacent channel of the same
width directly next to the channel. The designs are not re-optimised; only the common drive changes.

| Case (4 x 4, `SNR_sat` 20 dB, separated) | Symbol-rate model | Shaped, at the design drive | Shaped, highest drive with leakage ratio >= 24 dB |
|---|---|---|---|
| D3, target 5 dB | illum. -1.87 dB, SINDR 5.00 dB, drive +9.4 dB | SINDR 5.88 dB, illum. -1.82 dB, leakage ratio 15.5 dB (+10 dB drive) | drive -2 dB: OBO 3.77 dB, SINDR 4.74 dB, illum. -4.91 dB |
| D4, target 5 dB | illum. -0.53 dB, SINDR 5.00 dB | SINDR 4.03 dB, illum. -0.73 dB, leakage ratio 17.0 dB | drive 0 dB: OBO 1.92 dB, SINDR 2.97 dB, illum. -2.45 dB |
| D3, target 10 dB | illum. -7.90 dB, SINDR 10.00 dB, drive +0.6 dB | at +1 dB: SINDR 10.50 dB, illum. -7.76 dB, leakage ratio 20.9 dB | drive -2 dB: SINDR 10.05 dB, illum. -9.14 dB |
| D4, target 10 dB | illum. -1.82 dB, SINDR 10.00 dB | SINDR 8.88 dB, illum. -2.08 dB, leakage ratio 17.1 dB | drive 0 dB: SINDR 7.94 dB, illum. -3.74 dB |

- The symbol-rate model is pessimistic for linear precoding: part of the distortion falls outside the matched
  filter (in-band SDR of one amplifier is 14.7 dB against 12.9 dB in the symbol-rate model at 0 dB drive,
  `bandlimited_pa.out`). It is optimistic for the constant envelope: the element waveform has a 99.9 % peak-to-
  average ratio of 4.4 dB after shaping (roll-off 0.2), so the amplifier does distort it.
- At a compliant drive D4 still illuminates 2.5 to 5.4 dB more than D3, but it is 2.0 to 2.1 dB short of its
  rate target, while D3 is within 0.3 dB of its own (4.74 against 5 dB, 10.05 against 10 dB). A redesign of D4
  has to pay for that out of the illumination. The 6.0 dB symbol-rate advantage in the 10 dB case is not a
  number that can be reported.
- Neither design's symbol-rate operating point is compliant. The single-amplifier sweep gives the compliant
  back-offs: leakage ratio 24 dB needs OBO 2.9 to 3.6 dB for a Gaussian element signal and 0.7 to 1.6 dB for
  shaped unit-modulus symbols (Rapp `p = 2, 3` and limiter, roll-off 0.2 and 0.35; `bandlimited_pa.out`,
  `compliance.out`). In the noise-limited scenario the emission limit, not the SINDR trade-off, sets the drive.

## 4. Is the system model credible for a LEO digital-beamforming payload?

| # | Item | In v0.2 | Assessment |
|---|---|---|---|
| 1 | One solid-state amplifier per element, no output multiplexer | yes | Credible for a direct-radiating array. |
| 2 | Memoryless Rapp, `p = 2` or `3` | yes, `p = 2` unsourced | The `p = 3` precedent is a base-station model that "considers DPD and CFR", fitted for 46 dBm output at 57.6 dBm saturation (11.6 dB back-off) with "ACLR 45 dB" (R1-167297, Proposal 2 and the note below the table). Using it at 0 to 3 dB back-off is extrapolation. |
| 3 | Predistortion and crest-factor reduction | absent | The practical baseline is a linearised amplifier (close to a soft limiter) with clipping and filtering. Section 3.1 shows D4's one-beam advantage over D3 is the Rapp knee. A soft-limiter run of every experiment is mandatory. Per-element predistortion in a tight array is itself hard (no per-element observation path, load variation with scan angle; reviewer's experience, not sourced here), so both ends, Rapp and limiter, must be shown. |
| 4 | Single carrier, one sample per symbol | yes, stated as a limitation | Decisive omission, section 3.4. Also: the handheld of TR 38.821 expects the NR downlink, which is CP-OFDM. Gaussian `s_k` is then the right model of a time sample, and D4 must be read as constant-envelope precoding of OFDM time samples, block length tied to the OFDM symbol. The document does not say which waveform the "symbols" belong to. |
| 5 | Emission limits | absent (S3 is spatial, in-band) | TS 38.108 V20.0.0: leakage ratio 24 dB for the LEO class below 10 GHz (Table 6.6.3.2-2), measured on total radiated power ("The measured power is TRP", clause 9.7.3.1); EVM 17.5 % QPSK, 12.5 % 16QAM (Table 6.5.2.2-1), i.e. SDR of at least 15.1 and 18.1 dB if all error is distortion. At the drive cap the symbol-rate SDR is 6.95 dB (EVM 45 %); at 3 dB overdrive the in-band SDR is 12.0 dB (EVM 25 %). The operating points v0.2 will report are outside the standard the scenario is taken from. |
| 6 | Drive cap of 10 dB; `a_out = 0.9975` | yes | For a constant envelope this is 10 dB of gain compression. At 3 dB compression Rapp `p = 2` gives -0.63 dB, `p = 3` gives -0.19 dB (`prize.out` F). Space amplifiers in the L5 notes are specified at 1 to 3 dB compression (L5 section 3.5, abstracts only). 0.6 dB is the size of several effects under study. |
| 7 | `P_sat` from the 3GPP EIRP for one beam, times 5 dB | yes | NOTE 5 exists only in the Set-1 table of TR 38.821 (Table 6.1.1.1-1); the Set-2 table has notes 1 to 4. The value is in brackets and the note does not say input or output back-off. The document applies it to the 8 x 8 array, which is anchored on Set-2. More important: "All these satellite parameters are applied per beam" (NOTE 3). With `K` users and a sensing stream on the same amplifiers each user has `10 log10 K` less. Recomputed (`link_checks.out`, 3GPP peak gain assumed towards the user): 8 x 8, 30 degrees elevation, per-user SNR at saturation 10.9 dB for one user, 4.9 dB for four; at the 5 dB reference back-off with the 3GPP margins 0.6 dB and -5.4 dB. |
| 8 | Nadir-fixed array, element gain `pi cos(theta)` | yes | A user at 30 degrees elevation is 52.3 degrees off boresight: 2.14 dB scan loss. The "0.6 to 6.6 dB" of Section 7 is reproduced only if the 3GPP peak gain is assumed towards the user (0.58 and 6.58 dB); with the document's own element pattern it is 2.1 dB lower. State which. |
| 9 | DC power, class-B law on mean output power | yes | Biased on exactly the axis RQ3 compares (section 6.3). |
| 10 | Thermal limit | absent | Under the document's law with `eta_max = 0.55` (an L5 assumption) the 8 x 8 array dissipates 244 W at saturation and 210 W at 5 dB back-off, 678 and 585 W/m^2 of aperture; a grey body at 300 to 330 K rejects 390 to 572 W/m^2 per face (`misc_numbers.out`). Heat is nearly flat from 5 dB back-off to saturation; DC supply is not (304 W against 541 W). So a thermal cap does not separate D3 from D4, a DC cap does, and neither design is thermally comfortable at full duty. Say that duty cycle is assumed 100 %. |
| 11 | S3, "outside the coverage" | undefined coverage | At 600 km the Earth disc is `\|u\| <= 0.914`, 84 % of the visible disc (`link_checks.out`). Almost all radiated distortion lands on the Earth. Since the standard's leakage limit is on total radiated power, the spatial pattern does not help compliance. The useful S3 is the adjacent-band flux density on the ground, which needs the oversampled model. |
| 12 | Beam hopping | absent | A beam-hopping payload gives time sharing for free. It is the first alternative an operator would name (section 3.3). |
| 13 | Calibration residuals | absent, listed | 0.5 dB and 5 degrees rms on 8 x 8: beam gain -0.016 dB, leakage into a zero-forced null -37.5 dB below the beam peak (`link_checks.out`). Not decisive for linear designs at SINDR up to 15 dB. Unknown for D4, whose interference shaping relies on element-level accuracy; one Monte Carlo run is needed. |
| 14 | Element failures | absent, listed | One of 64: -0.14 dB of beam gain. Not decisive. A failed amplifier in D4 removes a row of the phase block; one run. |
| 15 | Memory effects at 30 MHz | absent, listed | Not checked here. TR 38.803 Annex A (as quoted in L5) warns that memoryless models miss memory; at 1.5 % fractional bandwidth this is a second-order omission compared with items 3 to 5. |
| 16 | Regulatory flux density | "reported" | With every element at `P_sat` on one beam: -93.6 (8 x 8) and -87.6 (16 x 16) dBW/m^2/MHz at nadir (`link_checks.out`). Limit values were not reachable (ITU site blocked; L5 section 3.6 says the same). If a flux limit binds, "maximise illumination" is the wrong problem and "meet an illumination target at least DC power" is the right one. |

Omitted effect that would most change the conclusions: band-limited (pulse-shaped) transmission together with
the emission limit, items 4 and 5. Second: the linearised-amplifier baseline, item 3. Third: the DC law,
item 9. Calibration, failures and memory are not in the same class.

## 5. Is "sensing from a LEO communications payload" defensible as posed?

Numbers from `link.echo_element_snr` of the package (`link_checks.out`), all elements at `P_sat` on the target,
reception on the same `N` elements, system temperature 776 K (assumption: the 3GPP uplink G/T reused at the
downlink frequency), no losses, no clutter, coherent integration:

| Array | Elevation | 10 dBsm, 10 ms / 1 s | 30 dBsm, 10 ms / 1 s | 50 dBsm, 10 ms / 1 s |
|---|---|---|---|---|
| 8 x 8, 4.65 W | 90 deg | -20.1 / -0.1 dB | -0.1 / 19.9 dB | 19.9 / 39.9 dB |
| 8 x 8, 4.65 W | 30 deg | -34.5 / -14.5 dB | -14.5 / 5.5 dB | 5.5 / 25.5 dB |
| 16 x 16, 1.16 W | 90 deg | -8.1 / 11.9 dB | 11.9 / 31.9 dB | 31.9 / 51.9 dB |
| 16 x 16, 1.16 W | 30 deg | -22.5 / -2.5 dB | -2.5 / 17.5 dB | 17.5 / 37.5 dB |

- These rows already give sensing the whole payload. Any user traffic lowers them.
- Per sample (30 MHz) the 30 dBsm echo is at -54.9 dB (8 x 8) and -42.8 dB (16 x 16). The transmitter is
  continuous; the echo is 192 to 205 dB below the transmit power. The payload receives at 1980–2010 MHz and
  transmits at 2170–2200 MHz (L6 section 6), so the echo receiver is an added payload with that isolation.
- One second of coherent integration on a non-cooperative target from a platform at 7.56 km/s is not shown in
  any work the notes list (L6 section 5.2).
- Surface targets sit in clutter: one 5.8 m range cell across a 119 to 238 km beam footprint has 33 to 46 dBsm
  of clutter for an assumed reflectivity of -25 to -15 dB (`sensing_budget.out` (c); the reflectivity is an
  assumption). Detection is then clutter-limited and needs Doppler or synthetic-aperture processing that the
  formulation excludes.
- Angle from an 8 x 8 array at 13 dB is 1.3 degrees, 24 km on the ground at 30 degrees elevation
  (`sensing_budget.out` (b)). S2 is not a positioning figure.

What is defensible:

- S1 as transmit-side illumination, with the satellite as illuminator for a receiver near the target. For the
  Set-1 EIRP a 30 dBsm target seen by a 1 m^2 receiver 10 km away has 55 dB after 100 ms, 61 dB below the
  direct path (`sensing_budget.out` (d); receiver values are assumptions). Passive radar with LEO downlinks
  exists as a research line (two titles verified, section 13, not read).
- For that receiver the `R = R_y` variant is the natural one only if its reference channel sees the same
  waveform as the target. With several streams the waveform radiated towards the receiver differs from the one
  radiated towards the target unless both are in the same beam. State this next to the two variants.

What the document must change: the phrase "sensing–communication trade-off" should read "illumination–rate
trade-off" wherever no receiver is modelled; the sentence in Section 7 that the monostatic echo "is not
credible" at Ka-band implies it is credible at S-band, and the table above says it is not, outside 16 x 16 at
nadir against ship-size targets with no clutter. The jury will ask what makes the work ISAC rather than
multi-beam power allocation with one beam that has no user (question 1, section 11).

## 6. Are the comparisons fair?

### 6.1 D2 is a strawman as coded

`designs/backoff.py::design_with_backoff` sets `p_elem = 10**(-ibo_db/10)` as the power limit of an
ideal-amplifier design and feeds the result to the amplifiers unchanged. The back-off is therefore referred to
the amplifier input, and the designer is assumed to believe that an element driven 6 dB into saturation
radiates `4 P_sat`. Only the margin grid (at most 5 dB by default) can absorb the compression, so overdrive
points almost never meet the target, although the document says "The back-off grid includes overdrive".

`d2_fair.out` (4 x 4, separated users; D2 as coded on IBO -10…+6 dB in 2 dB steps and margins 0…5 dB; D2' designs
for the per-element power `|b(p)|^2 p`, one data-sheet scalar, and scales the input to drive `p`; still no
distortion model):

| Case | D1 | D2 as coded | D2' output-referred | D3 | D3 - D2 | D3 - D2' |
|---|---|---|---|---|---|---|
| `SNR_sat` 10 dB, target -3 dB | -0.34 | -2.88 (IBO -2 dB); 9 of 54 grid points feasible, 1 in overdrive | -1.32 (IBO -10 dB, margin 1 dB) | -1.24 | 1.64 dB | 0.08 dB |
| `SNR_sat` 10 dB, target 2 dB | -1.75 | -10.76; 1 of 54 feasible | -5.34 | -4.96 | 5.80 dB | 0.38 dB |
| `SNR_sat` 20 dB, target 5 dB | -0.23 | -3.67; 9 of 54, none in overdrive | -2.28 (margin at the edge of its grid) | -1.87 | 1.80 dB | 0.41 dB |
| `SNR_sat` 20 dB, target 10 dB | -0.91 | -11.67; 2 of 54 | -10.54 | -7.90 | 3.77 dB | 2.64 dB |

With the coarser grid of section 3.3 the first row of D2 is -4.99 dB instead of -2.88 dB: the baseline moves by
2.1 dB with the grid. RQ2(a) and RQ2(b) cannot be answered with this D2.

### 6.2 D4 against D3

- Symbol-rate bias, section 3.4: at the design drive the shaped waveform costs D4 1.0 to 1.1 dB of SINDR and
  gives D3 0.5 to 0.9 dB, in the two cases run.
- Signalling, section 3.1: the Gaussian-codebook metric handicaps a constant-envelope transmitter at low SNR
  and flatters nothing at high SNR. Report D4 both with Gaussian symbols and with unit-modulus symbols scored
  by mutual information, or state that the Gaussian choice models OFDM time samples.
- Compression, section 4 item 6: `a_out` at 10 dB compression against a 3 dB limit is 0.6 dB (`p = 2`).
- Knowledge and computation. D4 uses all user symbols of the block non-causally and solves a non-convex problem
  in `N L` variables per block: 9 to 10 s for 16 x 1024 on this machine, 2.8e5 times slower than real time at
  30 Msym/s (`shaped_e5.out`, `misc_numbers.out`). D3 is one matrix per coherence interval. The fronts must carry
  this asymmetry in the caption, and the thesis must say where D4 would be computed (regenerative payload).
- Block gain. `c_k` is fitted per block and per user after the fact. The receiver has to learn a new complex
  gain every block. Either fix `c_k` across blocks in the design or charge the pilot overhead.
- After the snapshot, `solve_constant_envelope` orthogonalises the symbol streams of the block by default
  (`orthogonal=True`). The block then has exactly zero cross-correlation between users, which a real block of
  `L` independent symbols has only to order `K / L`. Small, but it is one more idealisation on D4's side only.
- Failure against infeasibility. In the last row of section 3.3 D3 returns no feasible point, D4 does, and D1
  is feasible at -1.76 dB. A solver failure must not be plotted as a D4 win. Multi-start statistics are needed.

### 6.3 Equal DC power

The document's law is `P_dc,n = sqrt(P_sat E|y_n|^2) / eta_max`; the snapshot implements it as a constraint on
`mean(sqrt(p_out))` in `solve_first_order` only. The same law is used in the LEO literature (You et al. 2022,
equation (12): "P_n = (sqrt(P_max)/xi_max) sqrt(P_rad,n)", cached text). It is exact for a constant envelope.
For a varying envelope the class-B relation holds per instant: supply current is proportional to the output
amplitude, so `P_dc = sqrt(P_sat) E|y| / eta_max`, and `E|y| <= sqrt(E|y|^2)` (own derivation from the ideal
class-B current waveform).

`prize.out` section D, Rapp `p = 2`, Gaussian input:

| Drive [dB] | OBO [dB] | Document law / envelope law |
|---|---|---|
| -10 | 10.12 | 1.123 (0.50 dB) |
| -5 | 5.75 | 1.100 (0.41 dB) |
| 0 | 2.69 | 1.058 (0.25 dB) |
| +5 | 1.07 | 1.025 (0.11 dB) |
| +10 | 0.39 | 1.009 (0.04 dB) |

Equal-DC, one beam, radiated power in units of `P_sat`:

| DC budget [`P_sat / eta_max`] | Constant envelope | Gaussian, document law | Gaussian, envelope law |
|---|---|---|---|
| 0.30 | 0.090 | 0.090 (0.00 dB) | 0.112 (+0.95 dB) |
| 0.50 | 0.250 | 0.250 (0.00 dB) | 0.298 (+0.76 dB) |
| 0.70 | 0.490 | 0.490 (0.00 dB) | 0.547 (+0.48 dB) |
| 0.90 | 0.810 | 0.810 (0.00 dB) | 0.838 (+0.15 dB) |

- Under the document's law DC power is a function of mean output power alone, so "equal DC" is "equal radiated
  power per element" and the equal-DC form of RQ3 adds nothing to an equal-output-power comparison.
- Under the envelope law a Gaussian signal radiates 0.15 to 0.95 dB more than a constant envelope at the same
  DC power below saturation. The sign of the equal-DC comparison is set by the law.
- Neither is a measurement. Class AB with quiescent current, Doherty, and switch-mode stages that only a
  constant envelope can use move it again, in both directions. Report at least three laws.
- D4 and D2 have no DC accounting in the snapshot (`ConstantEnvelopeResult` has no DC figure; `a_out` is fixed
  at the cap unless passed by hand), so "all designs ... additionally under a DC-power cap" is not implemented.

### 6.4 Baselines that are missing

Linearised amplifier (soft limiter) for D2 and D3; clipping-and-filtering before the amplifier; time sharing;
a symbol-level design with a bounded, not constant, envelope (the one-parameter continuum L4 section 8 item 10
proposed; v0.2 did not take it up); for the bound, a peak-limited reference in addition to D1.

## 7. Which results are trivial, which could be informative

Trivial or textbook, to be stated in one line each:

1. Per-element power costs nothing for superposed steered beams, and little for close beams (0.00 to 0.11 dB here).
2. In one beam all distortion follows the beam; the aware and the unaware design coincide (section 3.1).
3. In a noise-limited link the best drive is as high as the model allows (within 1 dB of the cap in 6 of 7 cases).
4. For a rank-one covariance the angle bound is a constant over S1 (the document says so).
5. At equal `P_sat` and one sample per symbol a constant envelope radiates more than a backed-off Gaussian signal.
6. Under a DC law that depends on mean output power only, equal DC is equal radiated power.
7. Third-order products point at `u_i + u_j - u_k`.

Could be informative, in this order:

1. The illumination–rate front of D3 and D4 with pulse shaping and a leakage-ratio and EVM limit, after
   redesign, against the time-sharing chord. Nobody can predict it from section 3.
2. What a strong sensing stream does to the users through the amplifiers: with orthogonal beams and ideal
   amplifiers it costs them only power; through a saturating amplifier it also sets a SINDR ceiling. A curve
   of user SINDR ceiling against the sensing-to-user power ratio and the separation is ISAC-specific and new
   relative to the communication-only works of Section 9.
3. D3 against a competent unaware baseline where distortion binds (2.6 dB in one case): how the gain depends
   on the number of users, on separation and on the Rapp knee, down to zero for the limiter.
4. The split of illumination into linear part and distortion (the distortion adds 0.1 to 0.6 dB in the D3
   points of section 3.3, `code_checks.out`) and
   when a receiver can use the second part (section 5).
5. The equal-DC ranking as a function of the efficiency law.

## 8. Document against code, and demonstrated defects

Snapshot of 04:52 UTC unless marked.

| # | Document (v0.2) | Code | Evidence | Severity |
|---|---|---|---|---|
| C1 | D2: "D1 at a reduced power limit"; "The back-off grid includes overdrive" | Limit applied to the amplifier input; overdrive points infeasible except by margin | `d2_fair.out`: 0 or 1 of 54 grid points feasible in overdrive; baseline moves 1.6 to 5.8 dB against D2' | high |
| C2 | Section 4: "All designs are compared at equal hardware ..., and additionally under a DC-power cap" | `dc_cap` exists only in `solve_first_order`; `Evaluation.dc_load` only for linear precoders; nothing for D4 | reading of `firstorder.py`, `evaluate.py`, `constant_envelope.py` | high |
| C3 | DC law on mean output power | same law in code (`mean(sqrt(p_out))`) | bias 0.04 to 0.50 dB against the envelope form; changes the equal-DC ranking by up to 0.95 dB (`prize.out` D) | high |
| C4 | Section 7: "Scenarios tied to the 3GPP link budget"; `P_sat` 4.65 W and 1.16 W | Snapshot: no scenario builder (see 8.1). `Scenario` takes `g_k` as numbers; tests use `g = 100 / N^2`. `link.element_snr` exists and reproduces the values (4.652 W, 1.157 W; 0.58 and 6.58 dB), but nothing calls it | `link_checks.out`; grep of `src/satisac` | medium |
| C5 | S1 "Reported normalised by `N^2 P_sat` and in physical units (EIRP towards the direction, power flux density)" | Only normalised values. `element_gain` is never applied to a sensing direction; with several directions the max-min is over `a^H R a` without element gain or slant range | reading of `evaluate.py`, `metrics.py` | medium |
| C6 | D1 "(D1-ineq) or `= P_sat` (D1-eq)" | Only the inequality form (`sdr.py`, `firstorder.py`) | reading | low |
| C7 | D3 "started from the best D2 point and from scaled D1 solutions; the best feasible result is kept" | One start per call (`w0`); the multi-start is left to the caller. D4 "started from the phases of a D1 solution": default start is the conjugate beams of the users only, without the sensing direction | reading of `solve_first_order`, `solve_constant_envelope` | medium |
| C8 | "The number of sensing streams `M` is an output" | True for `solve_sdr`. In `solve_first_order` `M = Scenario.n_sense` is an input (default 1) | reading | low |
| C9 | S3; isotropic-distortion model (E2); finite-alphabet and pulse-shaped checks (ladder step 6); ladder step 3 at N = 36 and 64 | None in the snapshot. Design tests use 4 x 4 only | grep; `tests/test_satisac_designs.py` | medium (as a statement of status) |
| C10 | D2 accepted if the evaluated SINDR is within 1e-4 of the target | D3 accepted on its own model (`qmax = 12`, `order = 64`); `evaluate` uses `qmax = 16`, `order = 96` | `consistency.out`: a D3 point accepted with violation 2.9e-8 has SINDR/target - 1 = -2.8e-4 in `evaluate()` and -4.0e-4 at `qmax = 40`; it fails the D2 rule. The design test accepts D3 at 1e-3 and D2 at 1e-4 | low (0.002 dB), but the acceptance rules differ between designs |
| C11 | "powers in units of `P_sat`" | Not enforced. `Evaluation.ibo_db`, `obo_db`, `dc_load`, the drive cap `p_drive_max = 10` and `saturated_amplitude(amp, 10)` assume `gain = a_sat = 1` | `consistency.out`: `Rapp(a_sat=2)` at true IBO 0 dB and OBO 2.69 dB reports `ibo_db = -6.02`, `obo_db = -3.34`, `dc_load = 1.47` | low |
| C12 | Proposition 1 for D4 | Snapshot: `test_constant_envelope_block_metrics_and_bound` failed; the equivalent linear model had per-element power 0.964 to 1.031 instead of 0.995, because a finite block of independent symbols is not uncorrelated. Live tree at 05:05 UTC: fixed by orthogonalising the symbols; all 13 tests pass | `designs_tests.out` | fixed during the review; consequence in section 6.2 |
| C13 | "It is a KKT point, bracketed from below by D2" | D3 returned no feasible point in one case where D1 and D4 are feasible; D2 has no feasible point on a 32-point grid in three of eight cases | `code_checks.out` | medium |

### 8.1 Live tree at the end of the review (05:11 UTC) against the snapshot

Two commits (`fe8c7e4`, `83bfabd`) and further uncommitted edits landed after the snapshot. Read, not re-tested
beyond the two runs named.

- C4 is overtaken in part: `src/satisac/scenarios.py` now builds Set-1 and Set-2 scenarios from `link.py` with
  the `cos(theta)` element pattern. Remaining differences from Section 7 of the document: the cell centres are
  at 50 and 85 degrees elevation, where the document quotes "0.6 to 6.6 dB at 30 degrees elevation"; the
  high-SNR case is a 10 dBi "fixed terminal (assumption)", where the document names a "VSAT-class terminal or
  nadir without margins"; the 5 dB reference back-off is applied to both payloads. With the default four
  users the per-user SNR with every element at saturation is 1.0 dB (`s8_mid`), 7.5 dB (`s16_mid`), 9.3 dB
  (`s8_nadir`), 15.7 dB (`s16_nadir`) and 19.3 dB (`s8_fixed`); at the reference back-off `s8_mid` is at -4.0 dB
  (`live_scenarios.out`). Four of five reference scenarios are in the range where section 3.1 shows that
  phase-only signalling beats the Gaussian designs and where the drive sits on the cap.
- C2 is overtaken in part: `best_backoff` now screens D2 points by `dc_load` (uncommitted). The law is the same
  mean-power law; D4 still has no DC accounting.
- C9 is overtaken in part: `src/satisac/waveform.py` (uncommitted) evaluates a pulse-shaped block (SINDR,
  illumination, input peak-to-average ratio) and `symbols.py` draws finite alphabets. There is no leakage
  ratio, no in-band error figure against a limit, and the shaped model is a check after the design, not part
  of it. Sections 3.4 and 4 (items 4, 5) stand.
- C1 stands: `design_with_backoff` is unchanged. C12: all 13 design tests pass on the live tree (run at 05:05 UTC).

Checked and found sound:

- Series truncation with the tail on the diagonal: for a single beam at the 10 dB cap the distortion towards
  the beam is underestimated by at most 0.06 dB (limiter, `qmax = 12`), 0.03 dB for Rapp `p = 2` (`prize.out` E).
- `link.py` geometry and budgets against hand calculations (`link_checks.out`).
- `pa.output_power` and `pa.bussgang_gain` against an independent 150-node quadrature, within 0.3 %.

## 9. Limitations that must be stated with the results

Section 8 of the document lists the right family. Missing or too weak:

1. Every operating point is outside the leakage-ratio and EVM limits of the standard the scenario comes from,
   unless shown otherwise by an oversampled evaluation. State the leakage ratio and in-band SDR of each point.
2. "Constant envelope" holds at the symbol instants only. After shaping the element waveform has a peak-to-
   average ratio of 3.3 to 4.4 dB (roll-off 0.35 to 0.2).
3. No predistortion, no crest-factor reduction; results for Rapp `p = 2` overstate what a linearised payload
   would gain from D3 and D4.
4. The drive cap is a modelling choice; where the optimum sits on it, the result is the cap.
5. `P_sat` is sized for one 3GPP beam and shared by all streams; the link margins of TR 38.821 are not kept
   when `K > 1` or when a sensing stream is added. Give the per-user SNR next to every front.
6. The DC figure is one of several possible laws; rankings at equal DC are reported per law.
7. Thermal limits and duty cycle are not modelled.
8. D4 needs block-wise non-causal knowledge of all user symbols, an on-board or gateway solve per block that
   is five to six orders of magnitude from real time in this implementation, and a per-block gain at the
   receiver.
9. No receiver is modelled for sensing. The monostatic echo budget is negative for all but ship-class targets
   at nadir; the echo receiver, its isolation of about 200 dB, clutter, range and Doppler processing are absent.
10. The rate is a Gaussian-codebook bound with distortion treated as noise; for D4 it is an in-block figure.
11. D3 and D4 are local solutions; the upper bound (D1) is not tight for envelope-limited schemes.
12. The mapping from 3GPP parameters to an array (element gain `pi`, 5 dB note, 8 x 8 for 24 dBi) is the
    author's; the 8 x 8 array has 23.0 dBi, not 24.

## 10. Three figures that would carry the thesis

1. **Fronts under one hardware and one emission limit.** Minimum user rate against illumination (dB relative
   to `N^2 P_sat`, second axis in dBW/m^2/MHz on the ground) for the D1 bound, D2', D3, D4 and the
   time-sharing chord. Two panels: the 3GPP handheld link with `K` users (noise-limited) and the high-SNR case.
   Every marker evaluated oversampled; hollow markers for points that violate the leakage ratio or the EVM.
2. **What survives the amplifier's real input.** For one representative target: illumination loss to D1,
   achieved SINDR, leakage ratio and in-band SDR against output back-off, for D3 and D4, symbol-rate model
   (dashed) and pulse-shaped model (solid), Rapp `p = 2` and limiter. Section 3.4 is the two-case preview.
3. **Where the distortion lands.** Map in the `u` plane with the Earth disc, users, sensing direction and the
   third-order directions marked; in-band and adjacent-band radiated power, for D2' and D3 at the same targets,
   plus the user SINDR ceiling against the sensing-to-user power ratio as an inset.

The crossover table of RQ3 (rate target x number of users x separation, at equal `P_sat` and at equal DC for
three efficiency laws) is a table, not a figure.

## 11. The ten hardest questions, and what the work must contain to answer them

1. **"Where is the sensing? Your metric is EIRP in a direction without a user."**
   Needed: the illumination framing in the title of the metric; the echo table of section 5 for both arrays
   with losses; the statement that the payload has no receiver in the downlink band and would need about
   200 dB of isolation; one receiver-side quantity that S1 drives (bistatic SNR for a stated receiver); the
   reason the two S1 variants exist and when each applies.
2. **"The operating points you call optimal break the emission mask. Why should I care about them?"**
   Needed: oversampled evaluation of every reported point; leakage ratio on total radiated power and in-band
   SDR in every table; fronts recomputed with the limit as a constraint.
3. **"Constant envelope at the symbol instants is not constant envelope at the amplifier. What is the
   peak-to-average ratio of your D4 waveform after the pulse filter, and what is left of the gain?"**
   Needed: figure 2; a D4 designed for the shaped waveform, or the symbol-rate design with a margin and its
   measured loss; the roll-off as a parameter.
4. **"Payloads use predistortion and clipping. Why is your baseline an unaware design on a soft amplifier?"**
   Needed: D2' (output-referred, fine grid or a one-dimensional search); every experiment repeated with the
   limiter; a clipping-and-filtering baseline; D3's gain reported against D2', per amplifier model.
5. **"Equal DC power under which efficiency law? Does the ranking survive another one?"**
   Needed: envelope-based class B, the mean-power law, one law with quiescent current; DC accounting for D2 and
   D4; the statement that a saturated constant-envelope stage may use a more efficient amplifier class and a
   sensitivity to `eta_max` of each side.
6. **"`P_sat` comes from one 3GPP beam. With `K` users and a sensing beam on the same amplifiers, is the link
   still closed, and what does one dB of illumination cost in rate?"**
   Needed: link budget table with `K`, scan loss and margins (section 4, items 7 and 8); the slope of each front
   in bit/s/Hz per dB at the 3GPP operating point.
7. **"A beam-hopping payload can dwell a saturated beam on the sensing direction for a fraction of the time.
   Show that simultaneous transmission beats that."**
   Needed: the time-sharing chord on every front, with the mask-compliant back-off of each mode.
8. **"What is new against Qureshi et al. 2026 and You et al. 2022 (same series, communication only) and against
   the terrestrial distortion-aware ISAC papers? Is this their problem with one more linear constraint?"**
   Needed: the nearest works read in full (the document says they are not, DEC-25); a table of differences; at
   least one result that exists only because of the sensing direction (item 2 of the informative list in
   section 7).
9. **"D4 needs all symbols in advance, a non-convex solve per block, a gain the terminal must learn each
   block, and your terminal expects CP-OFDM. Who computes it, where, and for which waveform? And why Gaussian
   symbols on a constant-envelope transmitter?"**
   Needed: complexity table (variables, run time, ratio to real time); the block gain fixed or its overhead
   charged; the waveform named; D4 also with unit-modulus symbols and a mutual-information score; D4 positioned
   as an achievability reference if it is not implementable.
10. **"How do you know the gaps are properties of the designs and not of the solvers or of ideal hardware?"**
    Needed: multi-start spread for D3 and D4; a certificate or bound for 'infeasible'; the gap to a bound that
    respects the envelope limit; Monte Carlo over per-element saturation power (for example +-0.5 dB), gain and
    phase residuals (0.5 dB, 5 degrees) and one failed element, for D3 and D4 at one operating point.

## 12. Required changes, in priority order

1. Make the pulse-shaped model the model: differentiable oversampled evaluation (shaping filter, amplifier,
   matched filter), leakage ratio on total radiated power and in-band SDR as outputs and as constraints.
2. Redefine D2 as output-referred with a proper search; keep the coded variant only as a documented worst case.
3. Fix the DC accounting: envelope-based, for all designs, with at least two alternative laws.
4. Add the limiter amplifier, clipping-and-filtering, and the time-sharing chord as baselines.
5. Correct the sentence after Proposition 1; add a peak-limited reference (phase-only mutual information for
   one user is a start).
6. Write the scenario builder from `link.py`; state scan loss, `K`, and that NOTE 5 is taken from the Set-1
   table only.
7. Rename the trade-off; put the echo table in the thesis; tie the `R_y` variant to a receiver.
8. Limit the constant-envelope compression (for example 3 dB) or justify 10 dB.
9. Decide the D4 signalling and the block-gain convention.
10. Use one statistics setting (`qmax`, `order`) and one acceptance rule for all designs; enforce or remove
    the `P_sat = 1` assumption.
11. Bring Section 4 and Section 5 of the document in line with what the code does (table in section 8).

## 13. Sources and read levels

A = full text read by this reviewer (which part is stated); B = abstract only; C = title and metadata only.
Files under `/tmp/claude-0/s/956804330469/scratchpad/c3lit/` were downloaded by the literature clusters; the
lines quoted were read there by this reviewer.

| Source | Level | What was read, and where |
|---|---|---|
| 3GPP TR 38.821 V16.2.0 | A, two tables' notes only | Notes of Table 6.1.1.1-1 ("NOTE 3: All these satellite parameters are applied per beam."; "NOTE 5: The EIRP density values are provided assuming the satellite HPA is operated with a back-off of [5] dB.") and of Table 6.1.1.1-2 (notes 1 to 4 only). `c3lit/L5/txt/38821-g20.txt`, lines 1330 and 1376. Other values from L5 section 3.1 |
| 3GPP TS 38.108 V20.0.0 | A, three items only | Table 6.6.3.2-2 "SAN ACLR limit for LEO class" (24 dB, channel bandwidths 3 to 20 MHz); clause 9.7.3.1 ("The measured power is TRP."); Table 6.5.2.2-1 (EVM 17.5 %, 12.5 %, 8 %). `c3lit/L5/txt/38108-k00.txt`. Whether a 30 MHz channel is covered was not checked |
| 3GPP R1-167297 | A, Proposal 2 and the note after its table | "(this model considers DPD and CFR)"; "The expected output for LTE10 DL 64-QAM signal is 46 dBm, with ACLR 45 dB". `c3lit/L5/dl_r4/R1-167297/R1-167297.md`, lines 41 to 53 |
| You et al. 2022, arXiv:2206.04250 | A, one passage | Equation (12) and the sentence before it ("The power consumption of the nth NPA is given by [42]"). `c3lit/L5/pdf/2206.04250.txt`, line 744. Nothing else read |
| Persson, Eriksson, Larsson, "Amplifier-Aware Multiple-Input Multiple-Output Power Allocation", IEEE Commun. Lett. 2013, doi:10.1109/lcomm.2013.043013.130050 | C | Crossref record. Probable origin of the mean-power DC law; not read |
| Mohammed and Larsson, "Per-antenna Constant Envelope Precoding for Large Multi-User MIMO Systems", arXiv:1201.1634; "Constant Envelope Precoding for Power-Efficient Downlink Wireless Communication in Multi-User MIMO Systems Using Large Antenna Arrays", arXiv:1111.1191 | C | arXiv API records. Pointers for D4 with Gaussian symbols; not read |
| Mezghani and Heath, "Massive MIMO Precoding and Spectral Shaping With Low Resolution Phase-Only DACs and Active Constellation Extension", IEEE TWC 2022, doi:10.1109/twc.2021.3139034 | C | OpenAlex record. Pointer for spectral shaping of phase-only transmission; not read |
| Jacobsson, Durisi, Coldrey et al., "On out-of-band emissions of quantized precoding in massive MU-MIMO-OFDM", 2017, doi:10.1109/acssc.2017.8335128 | C | OpenAlex record; not read |
| Zhang, "A General Framework for Transmission with Transceiver Distortion and Some Applications", IEEE Trans. Commun. 2012, doi:10.1109/tcomm.2011.121211.110222 | C | Crossref record. Pointer for the rate metric with distortion; not read |
| Shamai and Bar-David, "The capacity of average and peak-power-limited quadrature Gaussian channels", IEEE Trans. Inf. Theory 1995, doi:10.1109/18.391243 | C | Crossref record. Pointer for a peak-limited bound; not read |
| "Starlink-Based Passive Radar for Earth's Surface Imaging: First Experimental Results", IEEE JSTARS 2024, doi:10.1109/jstars.2024.3437179; "Capabilities and challenges of passive radar systems based on broadband low-Earth orbit communication satellites", IET RSN 2023, doi:10.1049/rsn2.12446 | C | Crossref and OpenAlex records. Evidence only that the bistatic line exists; not read |
| Literature notes L4, L5, L6 of this project | secondary | Used where named. Their read levels apply, not mine |

Not reachable: ITU Radio Regulations (flux-density limits). Two arXiv API queries on band-limited
constant-envelope precoding and on array predistortion returned "Rate exceeded" and were not repeated; the
statements about predistortion in arrays in section 4 item 3 are the reviewer's experience and are marked so.

## 14. Scripts and outputs

Directory `/tmp/claude-0/s/956804330469/scratchpad/c3review/payload_v02/`; run with the repository's `.venv`
and `PYTHONPATH` set to `snap`.

| Script (`scripts/`) | Output (`out/`) | Content |
|---|---|---|
| `prize.py` | `prize.out` | Amplifier table; one-beam rates for D1, D2 = D3, CE-G, CE-PM; pure illumination; DC laws; truncation; compression; dissipation |
| `code_checks.py` | `code_checks.out` | D0–D4 on 4 x 4, eight cases; time-sharing chord against D3 |
| `d2_fair.py` | `d2_fair.out` | D2 as coded against output-referred D2' and D3 |
| `shaped_e5.py` | `shaped_e5.out` | D3 and D4 designs as root-raised-cosine waveforms through the amplifiers |
| `consistency.py` | `consistency.out` | D3 acceptance against `evaluate()`; back-off properties with `a_sat = 2` |
| `link_checks.py` | `link_checks.out` | `P_sat`, link budgets with scan loss and `K`, flux density, echo budget, Earth disc, calibration Monte Carlo |
| `misc_numbers.py` | `misc_numbers.out` | Thermal density, EVM conversions, real-time factor |
| `live_scenarios.py` (run on the live tree, not the snapshot) | `live_scenarios.out` | Full-beam and per-user SNR of the reference scenarios of `scenarios.py` |
| `bandlimited_pa.py`, `compliance.py`, `rq_checks.py`, `sensing_budget.py` | same names `.out` | Single-amplifier oversampled sweeps and compliant back-offs; time-sharing estimate under a mask; echo, clutter and bistatic budgets (from the earlier run, re-run unchanged) |
| snapshot design tests | `designs_tests.out` | 12 passed, 1 failed on the snapshot |
