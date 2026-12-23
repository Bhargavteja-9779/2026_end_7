"""Second pass: resolve references by explicit DOI (Crossref) or arXiv id (arXiv API) and check the returned title against an expected phrase."""
import json, re, sys, time, urllib.request, xml.etree.ElementTree as ET
DOI = [
 ("Attia2019", "10.1016/S0140-6736(19)31721-0", "atrial fibrillation during sinus rhythm"),
 ("Ribeiro2020", "10.1038/s41467-020-15432-4", "Automatic diagnosis of the 12-lead ECG"),
 ("Hindricks2021", "10.1093/eurheartj/ehaa612", "Guidelines for the diagnosis and management of atrial fibrillation"),
 ("Efron1979", "10.1214/aos/1176344552", "Bootstrap methods"),
 ("Holm1979", "10.2307/4615733", "sequentially rejective"),
 ("Goldberger2000", "10.1161/01.CIR.101.23.e215", "PhysioBank"),
 ("Saerens2002", "10.1162/089976602753284446", "Adjusting the outputs of a classifier"),
]
ARXIV = [("Kingma2015", "1412.6980", "Adam"), ("Loshchilov2019", "1711.05101", "Decoupled Weight Decay"), ("Guo2017", "1706.04599", "On Calibration of Modern Neural Networks"),
         ("Lipton2018", "1802.03916", "Label Shift"), ("Alexandari2020", "1901.06852", "Bias-Corrected Calibration"),
         ("Xu2026", "2612.31938", "Cross-Hospital Adaptation")]
out = []
for key, doi, frag in DOI:
    try:
        m = json.load(urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/" + doi, headers={"User-Agent": "ecg-transport-study/1.0"}), timeout=60))["message"]
        t = (m.get("title") or [""])[0]
        out.append(dict(key=key, doi=doi, title=t, year=(m.get("issued", {}).get("date-parts") or [[None]])[0][0], venue=(m.get("container-title") or [""])[0],
                        volume=m.get("volume"), pages=m.get("page"), authors=[f'{x.get("family","")}, {x.get("given","")}' for x in m.get("author", [])][:8],
                        verified=frag.lower() in t.lower()))
    except Exception as e:
        out.append(dict(key=key, doi=doi, verified=False, error=str(e)[:80]))
    print(out[-1]["key"], out[-1].get("verified"), out[-1].get("title", "")[:90], out[-1].get("year"), out[-1].get("venue", "")[:30], flush=True); time.sleep(0.7)
for key, aid, frag in ARXIV:
    try:
        x = urllib.request.urlopen(f"https://export.arxiv.org/api/query?id_list={aid}", timeout=60).read()
        e = ET.fromstring(x).find("{http://www.w3.org/2005/Atom}entry"); ns = "{http://www.w3.org/2005/Atom}"
        t = re.sub(r"\s+", " ", e.find(ns + "title").text.strip()); au = [a.find(ns + "name").text for a in e.findall(ns + "author")][:8]
        out.append(dict(key=key, arxiv=aid, title=t, year=int(e.find(ns + "published").text[:4]), authors=au, verified=frag.lower() in t.lower()))
    except Exception as ex:
        out.append(dict(key=key, arxiv=aid, verified=False, error=str(ex)[:80]))
    print(out[-1]["key"], out[-1].get("verified"), out[-1].get("title", "")[:90], out[-1].get("year"), flush=True); time.sleep(3)
json.dump(out, open(sys.argv[1], "w"), indent=1)
