import numpy as np, torch, pytest
from src.evaluation.metrics import threshold_for_sens, op_metrics, ece, net_benefit, sigmoid
from src.evaluation.adaptation import em_prevalence, hdy_prevalence, bbse_prevalence, frm_threshold, fit_temperature, label_shift_ppv
from src.preprocessing.signal import zscore_records, rr_features
from src.models.nets import build, count_macs

rng = np.random.RandomState(0)

def test_threshold_reaches_target_sens():
    y = rng.rand(2000) < .1; s = rng.randn(2000) + 2 * y
    t = threshold_for_sens(y.astype(int), s, .95)
    assert op_metrics(y.astype(int), s, t)["sens"] >= .95

def test_em_recovers_pure_prior_shift():
    # source: pi_s=.1; construct calibrated posteriors from gaussians, then sample a target with pi_t=.3
    def post(x, pi): 
        l1 = np.exp(-(x - 1.5) ** 2 / 2); l0 = np.exp(-(x) ** 2 / 2); return pi * l1 / (pi * l1 + (1 - pi) * l0)
    n = 20000; y = rng.rand(n) < .3; x = rng.randn(n) + 1.5 * y
    p = post(x, .1)
    assert abs(em_prevalence(p, .1) - .3) < .02

def test_hdy_and_bbse_pure_prior_shift():
    n = 40000; y = rng.rand(n) < .25; x = rng.randn(n) + 2 * y
    p = sigmoid(x - 1)
    ys = rng.rand(n) < .05; xs = rng.randn(n) + 2 * ys; ps = sigmoid(xs - 1)
    assert abs(hdy_prevalence(p, ps[ys], ps[~ys]) - .25) < .03
    t = 1.0; sens = (xs[ys] >= t).mean(); fpr = (xs[~ys] >= t).mean()
    assert abs(bbse_prevalence((x >= t).mean(), sens, fpr) - .25) < .03

def test_frm_identity_when_prior_known_and_no_conditional_shift():
    ys = rng.rand(50000) < .05; zs = rng.randn(50000) + 2 * ys
    t_s = threshold_for_sens(ys.astype(int), zs, .95); m = op_metrics(ys.astype(int), zs, t_s)
    yt = rng.rand(50000) < .2; zt = rng.randn(50000) + 2 * yt
    t, r = frm_threshold(zt, .2, m["sens"], 1 - m["spec"])
    assert abs(t - t_s) < .1

def test_label_shift_ppv_formula():
    assert abs(label_shift_ppv(.1, .9, .1) - .1 * .9 / (.1 * .9 + .9 * .1)) < 1e-12

def test_temperature_positive():
    y = (rng.rand(5000) < .2).astype(float); z = (rng.randn(5000) + 3 * y) * 4
    assert fit_temperature(y, z) > 1

def test_zscore_uses_record_only():
    X = rng.randn(5, 12, 100) * 3 + 7; Z = zscore_records(X)
    assert np.allclose(Z.mean(2), 0, atol=1e-4) and np.allclose(Z.std(2), 1, atol=1e-3)
    Z2 = zscore_records(X[:2]); assert np.allclose(Z[:2], Z2, atol=1e-5)

def test_rr_features_regular_vs_irregular():
    fs = 100; T = 1000
    def ecg(rr):
        x = np.zeros((12, T)); t = 50
        for r in rr:
            if t < T - 5: x[:, t:t + 3] = [1, 3, 1]
            t += int(r * fs)
        return x + .01 * rng.randn(12, T)
    reg = ecg([0.8] * 15); irr = ecg(rng.uniform(.4, 1.3, 20))
    f = rr_features(np.stack([reg, irr]))
    assert f[1, 3] > 3 * f[0, 3]          # RMSSD

@pytest.mark.parametrize("name", ["resnet1d", "tinycnn", "inception"])
def test_models_forward(name):
    m = build(name); out = m(torch.randn(3, 12, 1000)); assert out.shape == (3,) and count_macs(m, torch.randn(1, 12, 1000)) > 0


def test_georgia_parser_rejects_missing_file():
    from src.data.georgia import _one
    assert _one(("/nonexistent/E0.hea", "/nonexistent/E0.mat")) is None
