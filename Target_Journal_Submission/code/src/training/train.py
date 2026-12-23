"""Training of source-only neural detectors, checkpointing and score export."""
import os, time, json, numpy as np, torch, torch.nn as nn
from sklearn.metrics import average_precision_score
from src.models.nets import build, n_params

def get_device():
    if torch.cuda.is_available(): return torch.device("cuda")
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available(): return torch.device("mps")
    return torch.device("cpu")

def set_seed(seed):
    import random
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    torch.use_deterministic_algorithms(False)  # conv1d CPU kernels are deterministic in practice; GPU nondeterminism noted in README

@torch.no_grad()
def predict(model, X, device, bs=512):
    model.eval(); out = []
    for i in range(0, len(X), bs):
        out.append(model(torch.from_numpy(X[i:i + bs]).to(device)).float().cpu().numpy())
    return np.concatenate(out)

def train_model(name, Xtr, ytr, Xva, yva, seed, epochs, lr=2e-3, bs=128, log=None, out_ckpt=None, noise=0.05, max_shift=100):
    dev = get_device(); set_seed(seed)
    model = build(name).to(dev)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-2)
    steps = epochs * int(np.ceil(len(Xtr) / bs))
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps, pct_start=0.2)
    lossf = nn.BCEWithLogitsLoss()
    g = torch.Generator().manual_seed(seed)
    best, best_state, hist = -1, None, []
    Xt = torch.from_numpy(Xtr); yt = torch.from_numpy(ytr.astype(np.float32))
    for ep in range(epochs):
        model.train(); t0 = time.time(); perm = torch.randperm(len(Xt), generator=g); tot = 0
        for i in range(0, len(perm), bs):
            idx = perm[i:i + bs]
            if len(idx) < 8: continue
            xb = Xt[idx]; yb = yt[idx]
            sh = int(torch.randint(-max_shift, max_shift + 1, (1,), generator=g))   # random cyclic time shift (rhythm preserved)
            xb = torch.roll(xb, sh, dims=-1) + noise * torch.randn(xb.shape, generator=g)
            xb, yb = xb.to(dev), yb.to(dev)
            loss = lossf(model(xb), yb)
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 5.0); opt.step(); sched.step()
            tot += loss.item() * len(idx)
        sv = predict(model, Xva, dev)
        ap = average_precision_score(yva, sv) if yva.sum() > 0 else 0.0
        hist.append(dict(epoch=ep + 1, train_loss=tot / len(Xt), val_auprc=float(ap), sec=time.time() - t0))
        if log: log(f"[{name} s{seed}] ep{ep+1}/{epochs} loss={tot/len(Xt):.4f} val_AUPRC={ap:.4f} {time.time()-t0:.0f}s")
        if ap > best:
            best = ap; best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_state)
    if out_ckpt:
        os.makedirs(os.path.dirname(out_ckpt), exist_ok=True); torch.save(best_state, out_ckpt)
    return model, hist, n_params(model)

@torch.no_grad()
def adabn(model, Xadapt, device, bs=256):
    """Return a copy of `model` whose BatchNorm running statistics are re-estimated on unlabeled data (Li et al. 2018, AdaBN)."""
    import copy
    m = copy.deepcopy(model).to(device)
    for mod in m.modules():
        if isinstance(mod, nn.modules.batchnorm._BatchNorm):
            mod.reset_running_stats(); mod.momentum = None   # cumulative average
    m.train()
    for i in range(0, len(Xadapt), bs):
        m(torch.from_numpy(Xadapt[i:i + bs]).to(device))
    m.eval()
    return m
