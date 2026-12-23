"""Fetch abstracts (OpenAlex / arXiv) for the prior-art set so the literature matrix only contains facts stated in abstracts."""
import json, sys, time, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET
DOIS = {
 "Strodthoff2021": "10.1109/jbhi.2020.3022989", "Naderi2026": "10.1093/europace/euag015", "QTcNet2025": "10.1093/europace/euaf274",
 "CrossDatasetFlutter2026": "10.3390/s26247979", "CrossLeadKD2026": "10.1016/j.bspc.2026.111520", "MultiSourceCV2024": "10.1016/j.compbiomed.2024.109271",
 "DatasetShiftHeartbeat2022": "10.32604/jimh.2022.036624", "TTA_ECG_SQI2026": "10.1007/978-3-032-38260-3_55", "UnifiedMultiDataset2026": "10.3390/s26061830",
 "SourceFreeHolter2026": None, "LaSCal2024": "10.52202/079017-2088", "CalibQuantification2025": None, "CLAAF2024": "10.1093/ehjdh/ztae092", "AFsamplingRate2026": None,
 "Hannun2019": "10.1038/s41591-018-0268-3", "Attia2019": "10.1016/s0140-6736(19)31721-0", "Ribeiro2020": "10.1038/s41467-020-15432-4",
}
ARX = {"Xu2026_CMK": "2612.31938", "Lipton2018": "1802.03916", "Alexandari2020": "1901.06852", "RLSbench2023": "2302.03020", "ECG_RAMBA2025": "2512.23347", "SourceFreeSPD2026": "2610.24430", "CalibQuant2025": "2505.11380"}
def inv(idx):
    if not idx: return ""
    w = sorted([(p, k) for k, v in idx.items() for p in v]); return " ".join(k for _, k in w)
out = {}
for k, d in DOIS.items():
    if not d: continue
    try:
        r = json.load(urllib.request.urlopen("https://api.openalex.org/works/https://doi.org/" + d, timeout=60))
        out[k] = dict(doi=d, title=r["title"], year=r["publication_year"], venue=((r.get("primary_location") or {}).get("source") or {}).get("display_name"), abstract=inv(r.get("abstract_inverted_index")))
    except Exception as e: out[k] = dict(doi=d, error=str(e)[:60])
    time.sleep(0.3)
ns = "{http://www.w3.org/2005/Atom}"
for k, a in ARX.items():
    try:
        e = ET.fromstring(urllib.request.urlopen(f"https://export.arxiv.org/api/query?id_list={a}", timeout=60).read()).find(ns + "entry")
        out[k] = dict(arxiv=a, title=re.sub(r"\s+", " ", e.find(ns + "title").text.strip()), year=int(e.find(ns + "published").text[:4]), venue="arXiv", abstract=re.sub(r"\s+", " ", e.find(ns + "summary").text.strip()))
    except Exception as ex: out[k] = dict(arxiv=a, error=str(ex)[:60])
    time.sleep(3)
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, v in out.items(): print("##", k, "|", v.get("title"), "|", v.get("year"), v.get("venue"), "\n   ", (v.get("abstract") or v.get("error") or "")[:700], "\n")
