import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks

def zscore_records(X, eps=1e-6):
    """Per-record, per-lead z-score. X: (N,12,T) float -> float32. Uses only the record itself (no dataset statistics)."""
    X = X.astype(np.float32)
    m = X.mean(axis=2, keepdims=True); s = X.std(axis=2, keepdims=True)
    return (X - m) / (s + eps)

def rpeaks(sig, fs=100):
    """Simple R-peak detector (band-pass 5-15 Hz, squared derivative energy, adaptive threshold). sig: (T,) one lead."""
    sos = butter(2, [5, 15], btype="band", fs=fs, output="sos")
    f = sosfiltfilt(sos, sig - sig.mean())
    e = np.convolve(np.diff(f, prepend=f[0]) ** 2, np.ones(int(0.12 * fs)) / int(0.12 * fs), mode="same")
    thr = 0.3 * np.percentile(e, 99)
    p, _ = find_peaks(e, height=thr, distance=int(0.25 * fs))
    return p

def rr_features(X, fs=100, leads=(1, 0, 6)):
    """RR-irregularity feature vector per record. Uses the lead (II, then I, then V1) giving the most plausible beat count.
    Features: n_beats, mean_hr, sdnn, rmssd, nrmssd, pnn50(>50ms,>=2 samples at 100Hz=20ms resolution so 50ms=5 samples),
    shannon entropy of dRR histogram, turning point ratio, mean & max |dRR|/mean RR, median abs dev / median."""
    out = np.zeros((len(X), 11), np.float32)
    for i, x in enumerate(X):
        best = None
        for l in leads:
            p = rpeaks(x[l].astype(np.float32), fs)
            if best is None or abs(len(p) - 12) < abs(len(best) - 12):
                best = p
        rr = np.diff(best) / fs
        if len(rr) < 3:
            continue
        d = np.diff(rr); m = rr.mean()
        h, _ = np.histogram(d / m, bins=np.linspace(-1, 1, 21)); h = h / max(h.sum(), 1)
        ent = -(h[h > 0] * np.log(h[h > 0])).sum()
        tp = np.mean(((rr[1:-1] > rr[:-2]) & (rr[1:-1] > rr[2:])) | ((rr[1:-1] < rr[:-2]) & (rr[1:-1] < rr[2:]))) if len(rr) > 2 else 0
        out[i] = [len(best), 60 / m, rr.std(), np.sqrt((d ** 2).mean()), np.sqrt((d ** 2).mean()) / m,
                  np.mean(np.abs(d) > 0.05), ent, tp, np.abs(d).mean() / m, np.abs(d).max() / m, np.median(np.abs(rr - np.median(rr))) / np.median(rr)]
    return out
