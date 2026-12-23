"""Train one source-only detector and export logits for every partition needed downstream."""
import json, os, time, numpy as np, torch
from src.data.datasets import direction_parts
from src.training.train import train_model, predict, adabn, get_device
from src.models.nets import build, count_macs

def run_one(bundle, direction, model_name, seed, epochs, out_dir, norm="zscore", log=print, tag="", frac=1.0):
    name = f"{direction.replace('>', '2')}_{model_name}{tag}_s{seed}"
    path = os.path.join(out_dir, "logits", name + ".npz")
    if os.path.exists(path):
        log(f"skip existing {name}"); return path
    parts = direction_parts(bundle, direction); dev = get_device()
    Xtr, ytr, _ = bundle.get(*parts["train"], norm=norm); Xva, yva, _ = bundle.get(*parts["val"], norm=norm)
    if frac < 1.0:      # reduced-training-data experiment: stratified random subset, seed-dependent but predefined
        rs = np.random.RandomState(seed * 7 + 3); keep = []
        for c in (0, 1):
            ic = np.where(ytr == c)[0]; keep.append(rs.choice(ic, max(int(round(frac * len(ic))), 1), replace=False))
        keep = np.sort(np.concatenate(keep)); Xtr, ytr = Xtr[keep], ytr[keep]
    t0 = time.time()
    model, hist, npar = train_model(model_name, Xtr, ytr, Xva, yva, seed, epochs, log=log,
                                    out_ckpt=os.path.join(out_dir, "checkpoints", name + ".pt"))
    train_sec = time.time() - t0
    out = dict(val_y=yva, val_z=predict(model, Xva, dev))
    for key in ("test", "internal_test", "adapt"):
        if key in parts:
            X, y, idx = bundle.get(*parts[key], norm=norm)
            out[f"{key}_y"] = y; out[f"{key}_z"] = predict(model, X, dev); out[f"{key}_idx"] = idx
            if key == "adapt":
                m2 = adabn(model, X, dev); Xt, _, _ = bundle.get(*parts["test"], norm=norm)
                out["test_z_abn"] = predict(m2, Xt, dev); out["adapt_z_abn"] = predict(m2, X, dev)
                out["val_z_abn"] = predict(m2, Xva, dev)    # NOT used for thresholds (diagnostic only)
                if "internal_test" in parts:
                    Xi, _, _ = bundle.get(*parts["internal_test"], norm=norm); out["internal_test_z_abn"] = predict(m2, Xi, dev)
    # efficiency (batch-1 CPU latency, MACs)
    cpu = build(model_name); cpu.load_state_dict({k: v.cpu() for k, v in model.state_dict().items()}); cpu.eval()
    x1 = torch.from_numpy(Xva[:1]); 
    with torch.no_grad():
        for _ in range(5): cpu(x1)
        t = time.time(); 
        for _ in range(50): cpu(x1)
        lat = (time.time() - t) / 50 * 1000
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, **out, meta=json.dumps(dict(direction=direction, model=model_name, seed=seed, norm=norm, tag=tag, params=int(npar),
                        macs=int(count_macs(cpu, x1)), latency_ms_cpu_b1=lat, train_sec=train_sec, hist=hist, epochs=epochs, device=str(dev))))
    log(f"saved {name}")
    return path
