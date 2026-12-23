"""Minimal WFDB format-16 reader (PTB-XL .hea/.dat), no external dependency."""
import numpy as np

def read_dat(path_no_ext):
    hdr = open(path_no_ext + ".hea").read().strip().split("\n")
    h = hdr[0].split(); nsig, n = int(h[1]), int(h[3])
    gains, fmts = [], []
    for l in hdr[1:1 + nsig]:
        p = l.split(); fmts.append(p[1]); gains.append(float(p[2].split("/")[0].split("(")[0]))
    assert all(f.startswith("16") for f in fmts), fmts
    raw = np.fromfile(path_no_ext + ".dat", dtype="<i2").reshape(n, nsig).T.astype(np.float32)
    return (raw / np.array(gains, np.float32)[:, None]).astype(np.float16)
