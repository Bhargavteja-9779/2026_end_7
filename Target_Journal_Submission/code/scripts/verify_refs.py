"""Resolve each intended reference against Crossref by bibliographic query and keep it only if the returned title matches closely.
Writes supplementary/references_verified.json (title, authors, year, venue, DOI as returned by Crossref)."""
import json, sys, time, difflib, urllib.parse, urllib.request
WANT = [
 ("Strodthoff", "Deep Learning for ECG Analysis: Benchmarks and Insights from PTB-XL"),
 ("Wagner", "PTB-XL, a large publicly available electrocardiography dataset"),
 ("Zheng", "A 12-lead electrocardiogram database for arrhythmia research covering more than 10,000 patients"),
 ("Zheng", "Optimal multi-stage arrhythmia classification approach"),
 ("Saerens", "Adjusting the Outputs of a Classifier to New a Priori Probabilities: A Simple Procedure"),
 ("Gonzalez-Castro", "Class distribution estimation based on the Hellinger distance"),
 ("Li", "Adaptive Batch Normalization for practical domain adaptation"),
 ("Ismail Fawaz", "InceptionTime: Finding AlexNet for time series classification"),
 ("Vickers", "Decision curve analysis: a novel method for evaluating prediction models"),
 ("Perez Alday", "Classification of 12-lead ECGs: the PhysioNet/Computing in Cardiology Challenge 2020"),
 ("Hannun", "Cardiologist-level arrhythmia detection and classification in ambulatory electrocardiograms using a deep neural network"),
 ("Attia", "An artificial intelligence-enabled ECG algorithm for the identification of patients with atrial fibrillation during sinus rhythm"),
 ("Ribeiro", "Automatic diagnosis of the 12-lead ECG using a deep neural network"),
 ("Finlayson", "The Clinician and Dataset Shift in Artificial Intelligence"),
 ("Goldberger", "PhysioBank, PhysioToolkit, and PhysioNet: components of a new research resource for complex physiologic signals"),
 ("Hindricks", "2020 ESC Guidelines for the diagnosis and management of atrial fibrillation"),
 ("Van Calster", "Calibration: the Achilles heel of predictive analytics"),
 ("Naderi", "Deep learning to predict left ventricular hypertrophy from the electrocardiogram"),
 ("Kingma", "Adam: a method for stochastic optimization"),
 ("Loshchilov", "Decoupled weight decay regularization"),
 ("Efron", "Bootstrap methods: another look at the jackknife"),
 ("Holm", "A simple sequentially rejective multiple test procedure"),
 ("Guo", "On calibration of modern neural networks"),
 ("Lipton", "Detecting and Correcting for Label Shift with Black Box Predictors"),
 ("Alexandari", "Maximum Likelihood with Bias-Corrected Calibration is Hard-To-Beat at Label Shift Adaptation"),
]
def q(author, title):
    u = "https://api.crossref.org/works?" + urllib.parse.urlencode({"query.bibliographic": f"{title} {author}", "rows": 5})
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ecg-transport-study/1.0"}), timeout=60))["message"]["items"]
        except Exception: time.sleep(3 * (i + 1))
    return []
out = []
for a, t in WANT:
    best, bs = None, 0
    for it in q(a, t):
        tt = (it.get("title") or [""])[0]; r = difflib.SequenceMatcher(None, tt.lower(), t.lower()).ratio()
        if r > bs: best, bs = it, r
    ok = best is not None and bs >= 0.85
    rec = dict(query_author=a, query_title=t, match_ratio=round(bs, 3), verified=ok)
    if best:
        rec.update(title=(best.get("title") or [""])[0], doi=best.get("DOI"), year=(best.get("issued", {}).get("date-parts") or [[None]])[0][0],
                   venue=(best.get("container-title") or [""])[0], type=best.get("type"),
                   authors=[f'{x.get("family","")}, {x.get("given","")}' for x in best.get("author", [])][:8], volume=best.get("volume"), pages=best.get("page"))
    out.append(rec); print(("OK  " if ok else "FAIL"), round(bs, 2), a, "|", t[:70], "->", rec.get("doi"), rec.get("year"), rec.get("venue","")[:30], flush=True)
    time.sleep(0.6)
json.dump(out, open(sys.argv[1], "w"), indent=1)
