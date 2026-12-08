# OPEN_ISSUES.md

**Date:** 8 Dec 2026 · Owner codes: **C** candidate, **A** advisor, **S** supervisor-assistant (this audit role)

Priority: **P1** blocks Phase 6. **P2** must be closed before the seminar. **P3** must be closed before results are frozen.

---

## 1. Information the audit did not have

| ID | Issue | Needed for | Action | Owner | Pri. |
|---|---|---|---|---|---|
| OI-01 | Seminar date, thesis submission deadline, weekly hours available | Sizing the roadmap and the minimum viable thesis | State the three values | C | P1 |
| OI-02 | University, department, degree regulations, thesis language, template, seminar format and length | Seminar outline and thesis structure | Provide the regulations or the template | C | P1 |
| OI-03 | Advisor's response to the topic list sent around 27 Sep, and the advisor's field | Topic approval, framing | Report what was said, or schedule the discussion | C, A | P1 |
| OI-04 | Whether the department accepts terminal positioning from communication signals as an ISAC thesis | Primary or fallback direction | Put the question to the advisor (pending decision PD-2) | C, A | P1 |
| OI-05 | Institutional policy on AI assistance in thesis work | Integrity, methods statement | Find and read the policy | C | P1 |

## 2. Artefacts to recover

| ID | Issue | Action | Owner | Pri. |
|---|---|---|---|---|
| OI-06 | `leopnt.zip` and the paper draft of 27 Oct are not in the project store | Upload them. They will be audited with the same method before any reuse | C | P1 |
| OI-07 | `leopnt_harness_v0.zip` of 23 Oct is not in the project store | Upload, or declare it superseded | C | P1 |
| OI-08 | Two code lines exist (harness port and repository). It is unknown which is canonical or whether they agree | Decide (pending decision PD-4) after OI-06 and OI-07 | C, S | P1 |
| OI-09 | The 11 Oct review report with the hybrid-bound derivation is not in the project store | Upload. Its derivation will be checked against `MATHEMATICAL_MODEL_REVIEW.md` Section 5 | C | P2 |
| OI-10 | The 8 Oct waveform design scripts are not in the project store | Upload if supporting analysis S2 is kept | C | P3 |
| OI-11 | Whether anything has been pushed to a remote repository | State the URL or confirm that nothing was pushed | C | P1 |

## 3. Technical issues from the audit

| ID | Issue | Finding | Action | Owner | Pri. |
|---|---|---|---|---|---|
| OI-12 | Receiver clock bias is constant while drift is non-zero | F-05 | Check whether the 27 Oct repository fixed it. If not, fix in Phase 6 with a test | S | P2 |
| OI-13 | Orbit error is one static along-track scalar | F-04 | Replace by the staged model N0 to N5 after approval | S | P2 |
| OI-14 | Measurement noise is assumed | F-03 | Derive from a reference-signal model and link budget | S | P2 |
| OI-15 | EIRP in the sensing budget exceeds the flux-density limit | F-06 | Use a compliant value. Confirm the limit and reference bandwidth against the current Radio Regulations edition | S, C | P2 |
| OI-16 | Closed-loop criterion uses the downlink cyclic prefix | F-09 | Extract the NTN terminal timing and frequency error requirements from TS 38.133 and TS 38.101-5 | S | P2 |
| OI-17 | Unexplained NEES excess for Doppler + delay at 10 s | F-15 | Investigate: step limiting, initialisation of clock states, or non-linearity. Re-test with 2,000 runs | S | P3 |
| OI-18 | Altitude aiding is inert | F-08 | Remove, or keep only in a scenario where it matters | S | P3 |
| OI-19 | Sign convention of the clock-drift term differs between document and code | F-13 | Fix one convention in the thesis notation and state it once | S | P2 |
| OI-20 | `mimo_lesson02` Part B2 at 25 dB does not reproduce | F-11 | Not on the thesis path. Mark the row as unreliable in the lesson. No further work | S | P3 |
| OI-21 | Experiment E4 is missing and E6 has no sourced parameters | F-10 | Close as "will not do" if decision PD-1 is approved | C | P3 |
| OI-22 | The background document's standardisation section predates the Release 20 developments | D08 | Update when Chapter 2 is written | S | P3 |

## 4. Literature

| ID | Issue | Action | Owner | Pri. |
|---|---|---|---|---|
| OI-23 | No paper has been read in full | Execute the reading order in `LITERATURE_REVIEW.md` Section 8. The candidate reads; the assistant prepares extraction tables from the PDFs the candidate supplies | C, S | P1 |
| OI-24 | Co-authors, venues and years missing for several verified entries | Complete from the papers themselves | C | P2 |
| OI-25 | Three references known only from the conversation record (Psiaki 2021, the STAN reference, Kang et al. 2024) | Confirm exact citations | C, S | P2 |
| OI-26 | Outcome of the 3GPP discussion on a Release 20 work item for NTN GNSS resilience | Check the RAN plenary records after June 2026 | S | P2 |
| OI-27 | The joint clock and location paper for NTN (NSF record 10608702) is not identified | Find title and authors | S | P2 |

## 5. Open scientific questions (to be answered by the thesis, listed here so they are not mistaken for known facts)

| ID | Question |
|---|---|
| OQ-1 | Does the augmented problem stay identifiable beyond the single along-track scalar? (Hypotheses H1 to H3) |
| OQ-2 | Which realistic Doppler and delay accuracies apply for NTN reference signals, and which error source dominates at those values? |
| OQ-3 | Does orbit error largely cancel in the uplink timing pre-compensation? (Hypothesis H4) |
| OQ-4 | What orbit-error magnitudes and correlations apply to network-broadcast ephemeris, as opposed to public two-line elements? |
| OQ-5 | How few satellites suffice? The existing results use about 18 visible satellites, which is a megaconstellation case. An NTN terminal may see far fewer usable signals |
