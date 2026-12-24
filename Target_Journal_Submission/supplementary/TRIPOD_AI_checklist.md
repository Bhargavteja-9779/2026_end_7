# TRIPOD+AI-style reporting checklist (topic-based mapping)

Prepared by the study's automated analysis agent from its recollection of the TRIPOD+AI (2024) topics. **Item numbers are deliberately not reproduced**; the authors must transfer this mapping into the official form and confirm each entry. The study evaluates the transport of an operating point of already trained detectors; it does not propose a new clinical prediction model, so some items are marked "partly" or "not applicable".

| Topic | Where | Status |
|---|---|---|
| Title identifies design and population | Title page | Reported (transport/evaluation study, public 12-lead ECG datasets) |
| Structured abstract | Abstract | Reported (length vs. journal limit unverified) |
| Background, rationale, gap | Introduction | Reported |
| Objectives / research questions | Introduction (RQ1–RQ5), Methods (H1–H4) | Reported |
| Source of data, dates, setting | Methods – Datasets; Table 1; Supplementary S2 | Reported (collection dates and clinical setting only as described by dataset publications) |
| Participants / eligibility | Methods – Datasets; Table 1 | Partly (PTB-XL records without rhythm statement excluded; Chapman/Ningbo and Georgia have no patient IDs and little clinical metadata) |
| Data preparation (resampling, normalisation, duplicates, quality) | Methods; Supplementary S2 | Reported |
| Outcome definition and blinding of outcome assessment | Methods – Datasets and labels | Reported (labels taken from dataset annotations, not independently adjudicated; assessors not blinded) |
| Predictors (signals), acquisition differences | Methods; Results (precordial-lead, lead-subset, 500→100 Hz) | Reported |
| Sample size justification | – | Not done (retrospective fixed datasets; precision reported via CIs; limitation stated) |
| Missing data | Methods | Partly (records failing format checks dropped and counted; no imputation) |
| Analytical methods: model type, hyper-parameters, training, selection | Methods – Models and training | Reported (no hyper-parameter search; single configuration) |
| Class imbalance handling | Methods | Reported (no re-sampling; prevalence shift analysed explicitly) |
| Fairness / subgroups | Results – subgroups (sex, age, AF vs flutter, precordial leads) | Partly (limited subgroups; no ethnicity/ site-level fairness analysis) |
| Model output and decision threshold | Methods – Operating point | Reported (threshold fixed on source validation only) |
| Training vs evaluation differences | Methods – Splits; Amendments 1–3 | Reported |
| Ethical approval / consent | Declarations | Placeholder – public de-identified data; authors must confirm institutional position |
| Open science: protocol, code, data, scores | Declarations; code package; results/logits | Reported (protocol file committed after training began; stated) |
| Patient and public involvement | – | Not done |
| Participant flow / characteristics | Table 1; Results | Reported |
| Model specification (parameters, code) | Methods; code package | Partly (weights not released; training reproducible but not bit-identical) |
| Performance with uncertainty | Results; Tables 2–6; Supplementary | Reported (cluster bootstrap; joint threshold bootstrap; seed SD) |
| Calibration | Results; Table 2 | Reported |
| Model updating / adaptation | Results – label-free repair and labelled thresholds | Reported |
| Interpretation, comparison with prior work | Discussion | Reported (abstract-level literature search; not systematic) |
| Limitations | Discussion – Strengths and limitations (16 items) | Reported |
| Usability / implications for clinical use | Discussion – Implications | Partly (no workflow or outcome data) |
| Funding, competing interests, AI-use disclosure | Declarations | Placeholder – human authors must complete |
