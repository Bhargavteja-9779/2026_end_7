"""Build 100 Hz, 10 s, 12-lead caches for PTB-XL (site A) and Chapman-Shaoxing/Ningbo (site B).

Label definition (identical for both sites): positive = atrial fibrillation OR atrial flutter
  PTB-XL : SCP statements AFIB / AFLT present in `scp_codes` (rhythm statements carry likelihood 0.0,
           so *presence* of the key is used, not a positive likelihood). Only records that carry at least
           one rhythm statement are kept, because a record without any rhythm statement has no defined rhythm label.
  Chapman: SNOMED-CT 164889003 (AF) or 164890007 (AFL) in the `#Dx` header field. All records carry a rhythm Dx.
Everything else (sinus rhythm, tachy/brady, other arrhythmias, paced, ...) is negative.
"""
import ast, hashlib, os, re, sys
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.io import loadmat
from scipy.signal import resample_poly

LEADS = ["I", "II", "III", "AVR", "AVL", "AVF", "V1", "V2", "V3", "V4", "V5", "V6"]
AF_SNOMED = {"164889003", "164890007"}
T = 1000  # samples at 100 Hz

def prepare_ptbxl(raw_root, out_path):
    root = os.path.join(raw_root, "ptbxl")
    st = pd.read_csv(os.path.join(root, "scp_statements.csv"), index_col=0)
    rhythm = set(st[st.rhythm == 1].index)
    db = pd.read_csv(os.path.join(root, "ptbxl_database.csv"), index_col="ecg_id")
    db["codes"] = db.scp_codes.apply(ast.literal_eval)
    db = db[db.codes.apply(lambda c: any(k in rhythm for k in c))].copy()
    db["y"] = db.codes.apply(lambda c: int("AFIB" in c or "AFLT" in c))
    db["y_af"] = db.codes.apply(lambda c: int("AFIB" in c)); db["y_fl"] = db.codes.apply(lambda c: int("AFLT" in c))
    X = np.zeros((len(db), 12, T), np.float16)
    from src.data import wfdb_lite
    for i, f in enumerate(db.filename_lr):
        X[i] = wfdb_lite.read_dat(os.path.join(root, f))
    meta = pd.DataFrame({"ecg_id": db.index, "patient_id": db.patient_id.astype(int).values, "fold": db.strat_fold.values,
                         "y": db.y.values, "y_af": db.y_af.values, "y_fl": db.y_fl.values, "age": db.age.values, "sex": db.sex.values, "device": db.device.values,
                         "site_code": db.site.values})
    np.savez_compressed(out_path, X=X, **{c: meta[c].values for c in meta.columns})
    return meta

def _load_chapman(args):
    try:
        return _load_chapman_unsafe(args)
    except Exception:      # malformed header (one known record has a corrupt sample-count field) -> excluded and counted
        return None

def _load_chapman_unsafe(args):
    hea, mat = args
    txt = open(hea).read()
    dx = re.search(r"#Dx:\s*([^\n]*)", txt).group(1).strip().split(",")
    age = re.search(r"#Age:\s*([^\n]*)", txt).group(1).strip()
    sex = re.search(r"#Sex:\s*([^\n]*)", txt).group(1).strip()
    fs = int(txt.split("\n")[0].split()[2]); n = int(txt.split("\n")[0].split()[3])
    gains = [float(l.split()[2].split("/")[0]) for l in txt.split("\n")[1:13]]
    lead_names = [l.split()[-1].upper() for l in txt.split("\n")[1:13]]
    x = loadmat(mat)["val"].astype(np.float32)
    x = x / np.array(gains, np.float32)[:, None]            # -> mV
    ok = bool(np.isfinite(x).all()) and x.shape[1] == n and fs == 500 and lead_names == LEADS
    if not ok:
        return None
    xr = resample_poly(x, 1, 5, axis=1)[:, :T]               # 500 Hz -> 100 Hz with anti-alias FIR
    if xr.shape[1] != T:
        return None
    return (os.path.basename(hea)[:-4], xr.astype(np.float16), int(any(d in AF_SNOMED for d in dx)), age, sex, ",".join(dx),
            int("164889003" in dx), int("164890007" in dx))

def prepare_chapman(raw_root, out_path, workers=4):
    root = os.path.join(raw_root, "chapman", "WFDBRecords")
    jobs = []
    for dp, _, fs in os.walk(root):
        for f in sorted(fs):
            if f.endswith(".hea"):
                jobs.append((os.path.join(dp, f), os.path.join(dp, f[:-4] + ".mat")))
    jobs.sort()
    ids, Xs, ys, ages, sexes, dxs, yaf, yfl = [], [], [], [], [], [], [], []
    dropped_ids = []
    dropped = 0
    with ProcessPoolExecutor(workers) as ex:
        for j, r in zip(jobs, ex.map(_load_chapman, jobs, chunksize=64)):
            if r is None:
                dropped += 1; dropped_ids.append(os.path.basename(j[0])[:-4]); continue
            ids.append(r[0]); Xs.append(r[1]); ys.append(r[2]); ages.append(r[3]); sexes.append(r[4]); dxs.append(r[5]); yaf.append(r[6]); yfl.append(r[7])
    X = np.stack(Xs)
    np.savez_compressed(out_path, X=X, record=np.array(ids), y=np.array(ys), y_af=np.array(yaf), y_fl=np.array(yfl), age=np.array(ages), sex=np.array(sexes), dx=np.array(dxs))
    print(f"chapman: kept {len(ids)} dropped {dropped} {dropped_ids}")

if __name__ == "__main__":
    raw, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    which = sys.argv[3:] or ["ptbxl", "chapman"]
    if "ptbxl" in which: prepare_ptbxl(raw, os.path.join(out, "ptbxl_100hz.npz"))
    if "chapman" in which: prepare_chapman(raw, os.path.join(out, "chapman_100hz.npz"))
