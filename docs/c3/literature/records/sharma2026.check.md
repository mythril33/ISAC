# sharma2026 - independent check (ABSTRACT LEVEL)
Accessibility: confirmed closed. OpenAlex W7224449097: is_oa false, no repository full text, only location is the DOI. Crossref gives only a publisher-host PDF link (similarity checking; host not reachable, not tried). arXiv: title queries (graph neural network + beamforming + sensing; "real-time hybrid beamforming"; graph neural + Bussgang), author queries (Pandey_O, Trivedi_A) and all-field queries (graph neural network + distortion-aware; distortion + GNN + integrated sensing): no version of this letter.
Citation (authors, title, vol. 15, pp. 6218-6222, 2026, 15 references, created 2026-10-29): confirmed at Crossref.
Quotes: the abstract (whole) and the claim A quote match OpenAlex verbatim. All keyword counts of section 11 reproduce on title + abstract.
Errors of fact about this work: none found. Body unread by both readers.

## Context the record should add
- Record section 7, claim C treats a distortion-unaware baseline only as "possible". Its ref. 3 (zhang2026, arXiv 2507.14018v1; Secs. IV-V, Fig. 2 and eq. 17b read by this checker) compares the same algorithm with "known" and "unknown PA model" and reports that the aware design is ahead, by more at higher nonlinearity and SNR. That preprint uses a TOTAL power constraint (17b), a third-order polynomial (beta1, beta3), and counts distortion as noise in the sensing term too (Ds in eq. 17a). Sec. IV states no back-off for the unaware design. If this letter inherits that model (INFERENCE), it is likely opposite-direction context for claim C.
- Ref. 12 (10.1109/TWC.2025.3550315, "Learning to Beamform for ISAC: A GNN With Implicit Projection Approach") and refs. 10, 11 are GNN-ISAC works.

## Overlap (provisional)
A partial; C partial (precautionary: distortion-aware ISAC design with the amplifier model in the objective; the abstract gives neither the study's null result nor an unaware comparison); B, D, E, F, G, H none in the abstract, body unverified.
