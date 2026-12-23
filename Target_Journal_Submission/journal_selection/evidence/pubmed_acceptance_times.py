import urllib.request, urllib.parse, json, time, re, sys, datetime as dt, xml.etree.ElementTree as ET
BASE="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def get(url):
    for i in range(5):
        try:
            return urllib.request.urlopen(url,timeout=90).read()
        except Exception as e:
            time.sleep(2*(i+1))
    raise RuntimeError(url)
def q(journal, n=300):
    term=f'"{journal}"[Journal] AND ("2025/10/01"[PDAT] : "2026/12/23"[PDAT]) AND hasabstract NOT (review[pt] OR editorial[pt] OR letter[pt] OR comment[pt])'
    r=json.loads(get(BASE+"esearch.fcgi?"+urllib.parse.urlencode(dict(db="pubmed",term=term,retmax=n,retmode="json",sort="pub_date"))))
    ids=r["esearchresult"]["idlist"]; total=int(r["esearchresult"]["count"])
    days=[]
    for i in range(0,len(ids),100):
        x=ET.fromstring(get(BASE+"efetch.fcgi?"+urllib.parse.urlencode(dict(db="pubmed",id=",".join(ids[i:i+100]),retmode="xml"))))
        for a in x.findall(".//PubmedArticle"):
            h={}
            for p in a.findall(".//History/PubMedPubDate"):
                try: h[p.get("PubStatus")]=dt.date(int(p.find("Year").text),int(p.find("Month").text),int(p.find("Day").text))
                except Exception: pass
            if "received" in h and "accepted" in h:
                d=(h["accepted"]-h["received"]).days
                if d>=0: days.append(d)
        time.sleep(0.4)
    return total, days
def qs(v,p):
    v=sorted(v); k=(len(v)-1)*p; f=int(k); c=min(f+1,len(v)-1)
    return v[f]+(v[c]-v[f])*(k-f)
if __name__=="__main__":
    out={}
    for j in sys.argv[1:]:
        try:
            total,d=q(j)
        except Exception as e:
            print(j,"ERR",e); continue
        if len(d)<10: print(f"{j:45s} total={total} n_dates={len(d)} (insufficient)"); out[j]=dict(total=total,n=len(d)); continue
        o=dict(total=total,n=len(d),p25=qs(d,.25),median=qs(d,.5),p75=qs(d,.75),frac_le72=sum(x<=72 for x in d)/len(d))
        out[j]=o
        print(f"{j:45s} n={o['n']:4d} p25={o['p25']:.0f} med={o['median']:.0f} p75={o['p75']:.0f} <=72d={o['frac_le72']:.2f}",flush=True)
    try: prev=json.load(open("acc.json"))
    except Exception: prev={}
    prev.update(out); json.dump(prev,open("acc.json","w"),indent=1)
