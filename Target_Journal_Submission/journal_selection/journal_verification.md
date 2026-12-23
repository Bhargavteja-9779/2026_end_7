# What was verified and what was not

## Verified (source in parentheses)
* EP Europace, publisher OUP / ESC; 2025 JIF 10.2, 5-yr JIF 8.2, rank 17/237 in Cardiac & Cardiovascular Systems — journal About page and ESC "EP Europace" page, **as quoted in a web-search result**. Direct fetch of academic.oup.com/europace returned HTTP 403 twice, so the pages were not read in full.
* A quartile label "Q1" was not printed in any source I could read; Q1 follows from rank 17/237.
* Scope fit: OpenAlex query (ISSN 1099-5129, since 2025-06, ECG + deep-learning terms) returned 41 records, including full articles (euag015, euag024, euaf274), an editorial and a state-of-the-art review (euag349). Most of the 41 are conference abstracts.
* Measured acceptance timeline: PubMed history dates, script `evidence/pubmed_acceptance_times.py`.
* JCDE comparison: journal's own citation-metrics page (JIF 6.8; first-decision median 11 d) and 8 article-history blocks read by a fetch agent (66–118 d received→accepted).

## Not verified
* Europace APC, article types, word limits, structured-abstract format, reference style, code/data policies, median first-decision time, any official acceptance time, acceptance rate.
* JIF/quartile of every journal other than Europace and JCDE.
* Whether the 2025 JIF of 10.2 reflects the latest JCR release (the ACC page "2025 Journal Impact Factor Scores Announced", June 2026, was only seen as a title).

## Consequence
Before submission a human must read the live Instructions to Authors and the JCR record, and re-format the manuscript if they differ from the assumptions in `manuscript/`.
