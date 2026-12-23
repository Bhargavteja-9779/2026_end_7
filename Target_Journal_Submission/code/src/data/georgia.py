"""Georgia (Emory) 12-lead cache for the third-site check (protocol Amendment 3)."""
import os, re, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.io import loadmat
from scipy.signal import resample_poly
LEADS = ["I", "II", "III", "AVR", "AVL", "AVF", "V1", "V2", "V3", "V4", "V5", "V6"]; T = 1000

def _one(args):
    hea, mat = args
    try:
        txt = open(hea).read(); lines = txt.split("\n"); h = lines[0].split()
        fs, n = int(h[2]), int(h[3]); gains = [float(re.match(r"[-\d.]+", l.split()[2]).group(0)) for l in lines[1:13]]
        names = [l.split()[-1].upper() for l in lines[1:13]]
        dx = re.search(r"#\s*Dx:\s*([^\n]*)", txt).group(1).strip().split(",")
        age = re.search(r"#\s*Age:\s*([^\n]*)", txt).group(1).strip(); sex = re.search(r"#\s*Sex:\s*([^\n]*)", txt).group(1).strip()
        x = loadmat(mat)["val"].astype(np.float32) / np.array(gains, np.float32)[:, None]
        if not (np.isfinite(x).all() and x.shape == (12, n) and fs == 500 and n == 5000 and names == LEADS): return None
        xr = resample_poly(x, 1, 5, axis=1)[:, :T]
        if xr.shape[1] != T: return None
        return (os.path.basename(hea)[:-4], xr.astype(np.float16), int("164889003" in dx or "164890007" in dx), int("164889003" in dx), int("164890007" in dx), age, sex, ",".join(dx))
    except Exception:
        return None

def prepare_georgia(raw_dir, out_path, workers=4):
    jobs = sorted((os.path.join(dp, f), os.path.join(dp, f[:-4] + ".mat")) for dp, _, fs in os.walk(raw_dir) for f in fs if f.endswith(".hea"))
    rec = []; dropped = 0
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(_one, jobs, chunksize=64):
            if r is None: dropped += 1
            else: rec.append(r)
    X = np.stack([r[1] for r in rec])
    np.savez_compressed(out_path, X=X, record=np.array([r[0] for r in rec]), y=np.array([r[2] for r in rec]), y_af=np.array([r[3] for r in rec]), y_fl=np.array([r[4] for r in rec]),
                        age=np.array([r[5] for r in rec]), sex=np.array([r[6] for r in rec]), dx=np.array([r[7] for r in rec]))
    print(f"georgia: kept {len(rec)} dropped {dropped}; positives {sum(r[2] for r in rec)} (AF {sum(r[3] for r in rec)}, flutter {sum(r[4] for r in rec)})")

if __name__ == "__main__":
    prepare_georgia(sys.argv[1], sys.argv[2])
