"""One-time migration for Amendment 2: recompute adaptation-pool scores and AdaBN-dependent scores of existing B>A (neural) logits from saved checkpoints
with the amended adaptation pool. Training, val and test scores are untouched. Classical models are simply re-run (cheap)."""
import glob, json, os, shutil, sys, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data.datasets import Bundle, direction_parts
from src.models.nets import build
from src.training.train import predict, adabn, get_device

def main(mode, cache="data/cache"):
    if os.environ.get("ALLOW_REFRESH") != "1": sys.exit("One-off migration for protocol Amendment 2 (already applied to the released logits; running it again overwrites the archived preliminary logits). Set ALLOW_REFRESH=1 only if you know why.")
    out = os.path.join("results", mode); dev = get_device(); bundles = {}
    keep = os.path.join(out, "prelim_adapt_folds1to8"); os.makedirs(keep, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(out, "logits", "B2A_*.npz"))):
        d = np.load(p, allow_pickle=True); out_d = {k: d[k] for k in d.files}; meta = json.loads(str(d["meta"]))
        shutil.copy(p, os.path.join(keep, os.path.basename(p)))
        label = "af" if meta["tag"] == "_af" else "afafl"
        if label not in bundles: bundles[label] = Bundle(cache, label=label)
        b = bundles[label]; parts = direction_parts(b, "B>A"); norm = meta["norm"]
        if meta["model"] in ("hrv_lr", "hrv_hgb"):
            os.remove(p); continue          # re-created by run_training (classical, seconds)
        name = os.path.basename(p)[:-4]; model = build(meta["model"]); model.load_state_dict(torch.load(os.path.join(out, "checkpoints", name + ".pt"))); model.to(dev)
        Xa, ya, ia = b.get(*parts["adapt"], norm=norm); Xt, yt, it = b.get(*parts["test"], norm=norm); Xi, _, _ = b.get(*parts["internal_test"], norm=norm); Xv, yv, _ = b.get(*parts["val"], norm=norm)
        assert (it == out_d["test_idx"]).all()
        out_d.update(adapt_y=ya, adapt_idx=ia, adapt_z=predict(model, Xa, dev)); m2 = adabn(model, Xa, dev)
        out_d.update(adapt_z_abn=predict(m2, Xa, dev), test_z_abn=predict(m2, Xt, dev), val_z_abn=predict(m2, Xv, dev), internal_test_z_abn=predict(m2, Xi, dev))
        np.savez_compressed(p, **out_d); print("refreshed", name, flush=True)
if __name__ == "__main__": main(sys.argv[1])
