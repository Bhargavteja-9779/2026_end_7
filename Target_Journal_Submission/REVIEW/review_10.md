# Review 10 — Reviewer #10 (final adversarial, hostile read)

I tried to break the paper.

1. **"Numbers typed by hand."** I grep-checked: all results come from `manuscript_numbers.py`/result files via f-strings. Hard-coded qualitative claims were verified by script against the data (AUROC changes under noise ≤ 0.013; EM/BBSE over-estimate A→B prevalence by 6.5/6.2 pp, HDy by 3.1; observed PPV below prediction at all five prevalences; small models within 0.01 AUROC; no sex/age differences > 0.5 pp). Residual hard-coded phrases: "82 % of B positives are flutter" (computed in other places; it is data-derived) — acceptable.
2. **"H1 supported?"** Point estimate yes (9.3 pp below), CI upper bound 90.8 % crosses the 5 pp line, fold swap 3.8 pp. The text says exactly that. I would call H1 *partially supported*; the text says "supported by the point estimate", which is accurate but I recommend making the table of hypotheses explicit.
3. **Selection of the headline.** B→A is the direction that "fails"; A→B does not. A critic could say the story picks the bad direction. The paper reports both and says the shortfall is direction-dependent; fine.
4. **Pre-specification claim.** Git history shows the protocol was first *committed* at 06:12, after training began (05:23). The manuscript originally said "committed before any network was trained"; that was false in the sense of version control. It has been changed to say the ordering rests on the authors' record. I cannot prove from files when protocol.md was first written.
5. **Fabrication/verification audit.** References: 22, each resolved by DOI or arXiv id with title check (`references_verified*.json`); Holm 1979 and Efron 1979 were dropped because Crossref returned the wrong records; the preprint (arXiv:2612.31938) is cited only for its abstract-level claim.
6. **Overlooked flaw:** the abstract's CI for the PPV-prediction error is computed with true target prevalence resampled in the bootstrap while Se_s/FPR_s are fixed — correct for test-set uncertainty but ignores source-validation uncertainty (156 positives for A). Disclosed in Methods ("CIs do not include variance from re-training"), add "or source-validation threshold estimation".
7. **Journal claims.** Europace JIF 10.2 / rank 17 of 237 / "Q1" are from search snippets, not from a Clarivate page; APC and guidelines unverified; median 76 d measured by me from PubMed dates is not a journal-published number and is above the user's 72-day limit.

## Recommendation
Not blocking *scientifically* once changes below are made; submission readiness is limited by unverifiable journal requirements and human-only declarations.

## Author response / changes made
* (2) Added a hypotheses-and-verdicts table (Table 5) generated from the data. (6) Methods sentence extended. (4),(7) remain stated plainly in the final audit and the risk report.
