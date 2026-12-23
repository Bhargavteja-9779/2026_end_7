"""Train every model of the study (sequentially; each job is skipped if its logits already exist)."""
import argparse, os, sys, time, yaml
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch
from src.data.datasets import Bundle
from src.training.run_direction import run_one
from src.models.classical import run_classical

def jobs(cfg, mode):
    m = cfg["modes"][mode]; S1, S2 = m["seeds_main"], m["seeds_secondary"]; cross = ["A>B", "B>A"]; same = ["A>A", "B>B"]; J = []
    J += [dict(kind="classical", direction=d, model=n, seed=s, tag="", label="afafl") for d in cross + same for n in ("hrv_lr", "hrv_hgb") for s in S2]
    J += [dict(kind="nn", direction=d, model="resnet1d", seed=s, tag="", label="afafl") for d in cross for s in S1]
    J += [dict(kind="nn", direction=d, model="resnet1d", seed=s, tag="", label="afafl") for d in same for s in S2]
    J += [dict(kind="nn", direction=d, model=n, seed=s, tag="", label="afafl") for d in cross for n in ("tinycnn", "inception") for s in S2]
    J += [dict(kind="nn", direction=d, model="resnet1d", seed=s, tag="_nonorm", norm="none", label="afafl") for d in cross for s in S2]
    J += [dict(kind="nn", direction=d, model="resnet1d", seed=s, tag="_af", label="af") for d in cross for s in S2]
    J += [dict(kind="nn", direction=d, model="resnet1d", seed=s, tag="_noprec", label="afafl_noprec") for d in cross for s in S2]
    J += [dict(kind="nn", direction=d, model="resnet1d", seed=s, tag=f"_frac{int(f*100)}", frac=f, label="afafl") for d in cross for f in (0.25, 0.5) for s in S2]
    return J

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="quick"); ap.add_argument("--config", default="config/default.yaml")
    ap.add_argument("--only", default=None, help="comma list of tags to run, e.g. ',_af'")
    a = ap.parse_args(); cfg = yaml.safe_load(open(a.config)); m = cfg["modes"][a.mode]
    torch.set_num_threads(int(os.environ.get("NTHREADS", 4)))
    out = os.path.join(cfg["paths"]["results"], a.mode); os.makedirs(os.path.join(out, "logs"), exist_ok=True)
    logf = open(os.path.join(out, "logs", "training.log"), "a")
    def log(msg): line = f"{time.strftime('%H:%M:%S')} {msg}"; print(line, flush=True); logf.write(line + "\n"); logf.flush()
    bundles = {}
    def bundle(label):
        if label not in bundles:
            b = Bundle(cfg["paths"]["cache"], label=label)
            bundles[label] = b.subsample(m["subset"]) if m["subset"] else b
        return bundles[label]
    J = jobs(cfg, a.mode)
    if a.only is not None: J = [j for j in J if j["tag"] in a.only.split(",")]
    log(f"mode={a.mode} jobs={len(J)}")
    for i, j in enumerate(J):
        t = time.time(); b = bundle(j["label"])
        if j["kind"] == "classical":
            run_classical(b, j["direction"], j["model"], j["seed"], out, cfg["paths"]["cache"] + ("_quick" if a.mode == "quick" else ""))
        else:
            run_one(b, j["direction"], j["model"], j["seed"], m["epochs"], out, norm=j.get("norm", "zscore"), log=log, tag=j["tag"], frac=j.get("frac", 1.0))
        log(f"[{i+1}/{len(J)}] {j['direction']} {j['model']}{j['tag']} s{j['seed']} done in {time.time()-t:.0f}s")
