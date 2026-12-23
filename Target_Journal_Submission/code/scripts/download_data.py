"""Download public ECG datasets from the PhysioNet open S3 mirror (resumable, parallel).

PTB-XL v1.0.3 (CC BY 4.0): metadata + 100 Hz records.
Chapman-Shaoxing/Ningbo "ecg-arrhythmia" v1.0.0 (CC BY 4.0): all WFDB records (.hea/.mat).
"""
import argparse, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://physionet-open.s3.amazonaws.com/"

def fetch(key, dest, retries=6):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for i in range(retries):
        try:
            data = urllib.request.urlopen(BASE + key, timeout=90).read()
            with open(dest + ".part", "wb") as f:
                f.write(data)
            os.replace(dest + ".part", dest)
            return True
        except Exception:
            time.sleep(1.5 * (i + 1))
    return False

def list_keys(prefix):
    keys, tok = [], None
    while True:
        q = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if tok:
            q["continuation-token"] = tok
        x = urllib.request.urlopen(BASE + "?" + urllib.parse.urlencode(q), timeout=90).read().decode()
        keys += re.findall(r"<Key>([^<]+)</Key>", x)
        m = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", x)
        if not m:
            return keys
        tok = m.group(1)

def run(prefix, outdir, filt, workers):
    keys = [k for k in list_keys(prefix) if filt(k)]
    print(f"{prefix}: {len(keys)} files", flush=True)
    t = time.time(); bad = 0
    with ThreadPoolExecutor(workers) as ex:
        for i, ok in enumerate(ex.map(lambda k: fetch(k, os.path.join(outdir, k[len(prefix):])), keys)):
            bad += (not ok)
            if i % 5000 == 0:
                print(f"  {i}/{len(keys)} failed={bad} {time.time()-t:.0f}s", flush=True)
    print(f"done {prefix} failed={bad}", flush=True)
    return bad

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--which", nargs="+", default=["ptbxl", "chapman"])
    a = ap.parse_args()
    bad = 0
    if "ptbxl" in a.which:
        p = "ptb-xl/1.0.3/"
        bad += run(p, os.path.join(a.root, "ptbxl"),
                   lambda k: k.startswith(p + "records100/") or k.endswith(("ptbxl_database.csv", "scp_statements.csv", "LICENSE.txt", "SHA256SUMS.txt")), a.workers)
    if "chapman" in a.which:
        p = "ecg-arrhythmia/1.0.0/"
        bad += run(p, os.path.join(a.root, "chapman"),
                   lambda k: k.startswith(p + "WFDBRecords/") or k.endswith(("ConditionNames_SNOMED-CT.csv", "LICENSE.txt", "RECORDS", "SHA256SUMS.txt")), a.workers)
    sys.exit(1 if bad else 0)
