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

## Update 2026-12-24 — Europace General Instructions page read (via a fetch sub-agent)
Source: https://academic.oup.com/europace/pages/General_Instructions (HTTP 200; the first ≈40,000 of ≈68,000 characters were read verbatim, the rest only as a model-made summary), https://www.escardio.org/Journals/ESC-Journal-Family/EP-Europace, https://www.zotero.org/styles/europace. Items marked VERBATIM were quoted from the page text by the sub-agent; items marked SUMMARY were not and must be checked by the authors.

| Item | Finding | Status |
|---|---|---|
| Article category used | Clinical Research Article: 5,000 words excluding references, legends and tables; text abstract with headings; graphical abstract; keywords; references up to 100; figures/tables no maximum; supplementary data permitted | VERBATIM |
| Abstract headings | (1) Background and Aims, (2) Methods, (3) Results, (4) Conclusion; 3–6 keywords | VERBATIM (abstract word limit not found) |
| "What's New?" | 2–6 bullet points, ≤150 words, at the start of Clinical Research papers | VERBATIM |
| References | Vancouver, numbered in order of citation, first six authors then "et al.", Index Medicus journal abbreviations | VERBATIM |
| Layout | Double spaced, 2.5 cm margins; order: title page, abstract and keywords, introduction, methods, results, discussion, acknowledgements, references, appendices, tables, figure legends; do not submit as PDF | VERBATIM |
| Alt text | Required for all figures ("Alt text:" under the caption) | VERBATIM |
| Conflict-of-interest wording | "Conflict of Interest: none declared" if none | VERBATIM |
| Supplementary files | ≤ 15 MB each; ORCID iDs required; three referees to be suggested; Editorial Manager | VERBATIM/SUMMARY mixed |
| AI-use disclosure; EHRA AI checklist for AI-based studies | Reported by the summary only | SUMMARY — unverified |
| APC for original research articles | **Not found** (a "Savings on EP Europace APC" benefit exists for EHRA members; amount not given) | still unverified |
| Impact factor | "Impact Factor 10.2 (2025)" on the ESC journal page | confirms JIF; quartile still derived |
| Study-design/trial papers, case reports | Not accepted — not applicable to this study | VERBATIM |

Manuscript changes made in response: four-heading abstract, "What's New?" box, six-author Vancouver references with abbreviated journal names (abbreviations unverified), double spacing, visible alt text, keywords reduced to six, main text reduced to 4,911 words (counted excluding headings, captions, declarations and references), Figure 8 designated the representative figure (no graphical abstract was produced).
