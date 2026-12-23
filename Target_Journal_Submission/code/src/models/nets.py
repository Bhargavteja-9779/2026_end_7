import torch, torch.nn as nn

def conv_bn(ci, co, k, s=1):
    return nn.Sequential(nn.Conv1d(ci, co, k, s, k // 2, bias=False), nn.BatchNorm1d(co))

class ResBlock(nn.Module):
    def __init__(self, ci, co, s):
        super().__init__()
        self.c1 = conv_bn(ci, co, 7, s); self.c2 = conv_bn(co, co, 7)
        self.sc = nn.Identity() if (ci == co and s == 1) else conv_bn(ci, co, 1, s)
        self.act = nn.ReLU(inplace=True)
    def forward(self, x):
        h = self.act(self.c1(x)); h = self.c2(h)
        return self.act(h + self.sc(x))

class ResNet1D(nn.Module):
    """Main backbone. Stem conv(k15,s2) + 4 residual stages (24,48,64,96 ch; stride 1,2,2,2) + avg||max pooling + linear."""
    def __init__(self, in_ch=12, widths=(24, 48, 64, 96), p=0.2):
        super().__init__()
        self.stem = nn.Sequential(nn.Conv1d(in_ch, widths[0], 15, 2, 7, bias=False), nn.BatchNorm1d(widths[0]), nn.ReLU(inplace=True))
        blocks, ci = [], widths[0]
        for i, w in enumerate(widths):
            blocks.append(ResBlock(ci, w, 1 if i == 0 else 2)); ci = w
        self.blocks = nn.Sequential(*blocks)
        self.drop = nn.Dropout(p); self.fc = nn.Linear(2 * ci, 1)
    def forward(self, x):
        h = self.blocks(self.stem(x))
        return self.fc(self.drop(torch.cat([h.mean(-1), h.amax(-1)], 1))).squeeze(-1)

class TinyCNN(nn.Module):
    def __init__(self, in_ch=12, w=(16, 24, 32, 32)):
        super().__init__()
        L, ci = [], in_ch
        for i, c in enumerate(w):
            L += [nn.Conv1d(ci, c, 9, 2 if i == 0 else 1, 4, bias=False), nn.BatchNorm1d(c), nn.ReLU(inplace=True), nn.MaxPool1d(2)]; ci = c
        self.f = nn.Sequential(*L); self.fc = nn.Linear(2 * ci, 1)
    def forward(self, x):
        h = self.f(x); return self.fc(torch.cat([h.mean(-1), h.amax(-1)], 1)).squeeze(-1)

class InceptionModule(nn.Module):
    def __init__(self, ci, nf=8, bott=8, ks=(9, 19, 39)):
        super().__init__()
        self.b = nn.Conv1d(ci, bott, 1, bias=False) if ci > 1 else nn.Identity()
        bi = bott if ci > 1 else ci
        self.convs = nn.ModuleList([nn.Conv1d(bi, nf, k, 1, k // 2, bias=False) for k in ks])
        self.mp = nn.Sequential(nn.MaxPool1d(3, 1, 1), nn.Conv1d(ci, nf, 1, bias=False))
        self.bn = nn.BatchNorm1d(nf * (len(ks) + 1)); self.act = nn.ReLU(inplace=True)
    def forward(self, x):
        z = self.b(x)
        return self.act(self.bn(torch.cat([c(z) for c in self.convs] + [self.mp(x)], 1)))

class InceptionLite(nn.Module):
    """InceptionTime-style (Ismail Fawaz et al. 2020), reduced: 2 residual blocks x 2 inception modules, input stride-2 pooling."""
    def __init__(self, in_ch=12, nf=8):
        super().__init__()
        self.pool0 = nn.AvgPool1d(2)
        o = nf * 4
        self.m1 = nn.Sequential(InceptionModule(in_ch, nf, nf), InceptionModule(o, nf, nf))
        self.m2 = nn.Sequential(InceptionModule(o, nf, nf), InceptionModule(o, nf, nf))
        self.s1 = conv_bn(in_ch, o, 1); self.s2 = nn.Identity(); self.act = nn.ReLU(inplace=True)
        self.fc = nn.Linear(2 * o, 1)
    def forward(self, x):
        x = self.pool0(x)
        h = self.act(self.m1(x) + self.s1(x)); h = self.act(self.m2(h) + h)
        return self.fc(torch.cat([h.mean(-1), h.amax(-1)], 1)).squeeze(-1)

REGISTRY = {"resnet1d": ResNet1D, "tinycnn": TinyCNN, "inception": InceptionLite}

def build(name):
    return REGISTRY[name]()

def n_params(m):
    return sum(p.numel() for p in m.parameters())

def count_macs(model, x):
    """Multiply-accumulate count for Conv1d/Linear via forward hooks (single input x of shape (1,C,T))."""
    macs = [0]
    def hook(mod, inp, out):
        if isinstance(mod, nn.Conv1d):
            macs[0] += out.numel() * (mod.in_channels // mod.groups) * mod.kernel_size[0]
        elif isinstance(mod, nn.Linear):
            macs[0] += mod.in_features * mod.out_features
    hs = [m.register_forward_hook(hook) for m in model.modules() if isinstance(m, (nn.Conv1d, nn.Linear))]
    model.eval()
    with torch.no_grad(): model(x)
    for h in hs: h.remove()
    return macs[0]
