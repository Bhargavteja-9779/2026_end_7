"""Download the Georgia (Emory) 12-lead ECG database from the PhysioNet/CinC Challenge 2020 release (CC BY 4.0; public).
Third, independent site used only for a pre-specified no-retraining generalisation check (protocol Amendment 3)."""
import os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
BASE = "https://physionet.org/files/challenge-2020/1.0.2/training/georgia/"
root = sys.argv[1] if len(sys.argv) > 1 else "../../data_raw/georgia"
def get(url, retries=6):
    for i in range(retries):
        try: return urllib.request.urlopen(url, timeout=90).read()
        except Exception: time.sleep(1.5 * (i + 1))
def fetch(rel):
    dest = os.path.join(root, rel)
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return True
    os.makedirs(os.path.dirname(dest), exist_ok=True); b = get(BASE + rel)
    if b is None: return False
    open(dest + ".part", "wb").write(b); os.replace(dest + ".part", dest); return True
files = []
for g in re.findall(r'href="(g\d+/)"', get(BASE).decode()):
    files += [g + f for f in re.findall(r'href="([^"/]+\.(?:hea|mat))"', get(BASE + g).decode())]
print(len(files), "files", flush=True); t = time.time(); bad = 0
with ThreadPoolExecutor(24) as ex:
    for i, ok in enumerate(ex.map(fetch, files)):
        bad += (not ok)
        if i % 2000 == 0: print(i, bad, f"{time.time()-t:.0f}s", flush=True)
print("done failed =", bad)
