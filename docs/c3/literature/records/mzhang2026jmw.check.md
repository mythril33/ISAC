# mzhang2026jmw - check of the reading record (abstract level only)

Full text: not reachable on the allowed hosts. OpenAlex lists only the publisher DOI and DOAJ (any_repository_has_fulltext = false); seven arXiv API queries (title words, constraint wording, authors, topic) and one web search returned no version of this work. The checker did not read the body either.

Citation: agrees with Crossref and OpenAlex (title, 6 authors, vol. 6, no. 5, pp. 1285-1298, Sept. 2026, CC BY 4.0, 33 references). Described references 4, 5, 20, 24, 25, 26, 28, 30-33 resolve to works matching the record.
Quotes: all found in the abstract (see script scripts/mzhang2026jmw/quotes.py). Keyword counts reproduced.

## Corrections
1. Section 8 Q1, "(not per antenna)": the abstract only says "each RF chain". It does not say where the amplifiers sit or whether a per-antenna limit also exists. Should read: per antenna not mentioned, unknown.
2. Section 7 C, "the abstract points the other way": the abstract reports effectiveness and names no baseline or back-off, so it shows no direction relative to C. This also conflicts with "neither anticipates nor contradicts C" in the same item.
3. Section 10, 'thesis': the text calls itself a thesis, the OpenAlex type is "book". Its abstract names power amplifier nonlinearity, mutual coupling and finite-resolution phase shifters.

## Overlap (provisional; body unread)
A partial, C partial; B, D, E, F, G, H none visible in the abstract. "None" is absence of evidence only.

## Missed
- Abstract, sentence 2: high PAPR and frequency-dependent amplifier response are the stated motivation.
- Abstract, sentence 3: predistortion is named as the other existing approach.
- The abstract claims an "optimal" efficiency/linearity trade-off from the drive constraint (quoted in section 4, not weighed for C): a baseline comparison in the body could bear directly on C. Read the PDF before C is stated.
