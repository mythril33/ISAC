# demir2021 - independent check

Read: arXiv 2005.01597v1, whole extracted text (Sections I-VI, references); pages 8-9 also viewed as page images.
Citation: confirmed with Crossref (38(1), 131-136, Jan. 2021) and the arXiv API (v1, 10 pages, 3 figures).
Quotes: 13 checked (12 distinct body quotes and the title variant); all present. The Example 2 quote is broken by a superscript in the extraction but is contiguous in the sentence.
Keyword scan repeated on text with joined hyphenation: every "zero hits" word has zero hits; the non-zero counts agree.

## Correction (minor)
- Sec. 5 table, row 1 puts "η uncorrelated with x and y" under "needs Gaussian input: yes". Only the statement about y (and C_zy = B C_xy) needs it. η uncorrelated with x holds for any input, Sec. V-C, (26), pp. 9-10, as the record's last row says.

## Overlap
A partial; B partial; C-H none. B: (25) is the identity, but no semidefinite ordering, power limit, trade-off or dual certificate.

## Missed
- (8), p. 3: E|η|^2 = C_z - |B|^2 C_x is used explicitly as distortion power, so "output power = useful + distortion" per element is already in the paper, not only matrix form (25).
- Sec. V-B, pp. 8-9: "If two (almost) identical signals are sent through identical hardware components, then the distortion should also be (almost) identical." This is the mechanism by which distortion adds coherently in space; relevant to counting distortion as illumination (A). The paper draws no radiation consequence.
- Sec. V-C, p. 10: the non-Gaussian decomposition is called suitable for quantifying SDR and analysing non-linear communication systems, with [10] as an example using practically modulated signals. So a common SDR/SINDR metric for Gaussian and non-Gaussian signals is known (A).
- Sec. V-B, p. 9: [3] derives conditions under which the distortion correlation can be neglected; follow up for A.
