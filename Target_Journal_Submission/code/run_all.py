#!/usr/bin/env python3
"""One-command reproduction.   python run_all.py --mode quick   |   python run_all.py --mode full
Steps: (0) data (download + cache, skipped if present) -> (1) leakage audit -> (2) training of all models -> (3) robustness ->
(4) tables / statistics / figures -> (5) manuscript numbers file.   All outputs land in results/<mode>/ (+ figures/, tables/ inside)."""
import argparse, os, subprocess, sys, time

def sh(cmd, env=None):
    print(">>", cmd, flush=True); t = time.time()
    r = subprocess.run(cmd, shell=True, env={**os.environ, **(env or {})})
    if r.returncode: sys.exit(f"step failed ({r.returncode}): {cmd}")
    print(f"   ({time.time()-t:.0f}s)", flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", choices=["quick", "full"], default="quick"); ap.add_argument("--raw-root", default="../../data_raw"); a = ap.parse_args()
    os.chdir(os.path.dirname(os.path.abspath(__file__))); py = sys.executable; m = a.mode
    if not os.path.exists("data/cache/ptbxl_100hz.npz") or not os.path.exists("data/cache/chapman_100hz.npz"):
        if not os.path.exists(os.path.join(a.raw_root, "ptbxl", "ptbxl_database.csv")) or not os.path.exists(os.path.join(a.raw_root, "chapman", "RECORDS")):
            sh(f"{py} scripts/download_data.py --root {a.raw_root}")
        sh(f"{py} -m src.data.prepare {a.raw_root} data/cache")
    os.makedirs("data/cache_quick", exist_ok=True); os.makedirs(f"results/{m}", exist_ok=True)
    sh(f"{py} scripts/leakage_audit.py data/cache results/{m}/leakage_audit.json")
    sh(f"{py} -m pytest -q tests")
    sh(f"{py} experiments/run_training.py --mode {m}")
    sh(f"{py} experiments/run_robustness.py --mode {m}")
    sh(f"{py} experiments/make_report.py --mode {m}")
    sh(f"{py} experiments/run_extra_analyses.py --mode {m}")
    sh(f"{py} experiments/make_report.py --mode {m}")      # second pass picks up the extra tables
    if m == "full": sh(f"{py} scripts/build_manuscript.py --res results/full --out ../manuscript && {py} scripts/build_supplement.py --res results/full")
    print(f"\nDone. See results/{m}/ (raw_results.csv, metrics.json, statistics.json, tables/, figures/, logs/).")
