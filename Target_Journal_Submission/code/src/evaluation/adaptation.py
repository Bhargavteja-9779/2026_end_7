"""Label-free (and label-budgeted) deployment strategies for a source-trained detector. All functions work on logits."""
import numpy as np
from scipy.optimize import minimize_scalar
from src.evaluation.metrics import sigmoid, threshold_for_sens

def fit_temperature(y, z):
    """Temperature scaling on source validation (Guo et al. 2017): minimise NLL of sigmoid(z/T)."""
    def nll(logT):
        p = np.clip(sigmoid(z / np.exp(logT)), 1e-7, 1 - 1e-7)
        return -(y * np.log(p) + (1 - y) * np.log(1 - p)).mean()
    r = minimize_scalar(nll, bounds=(-3, 3), method="bounded")
    return float(np.exp(r.x))

def em_prevalence(p_t, pi_s, iters=200, tol=1e-7):
    """Saerens et al. (2002) EM prior update. p_t: calibrated source-model posteriors on target samples; pi_s: source prevalence."""
    pi = pi_s
    for _ in range(iters):
        a = p_t * pi / pi_s; b = (1 - p_t) * (1 - pi) / (1 - pi_s)
        post = a / (a + b + 1e-12)
        new = post.mean()
        if abs(new - pi) < tol: pi = new; break
        pi = new
    return float(pi)

def hdy_prevalence(p_t, p_pos, p_neg, bin_counts=(10, 20, 30, 40, 50)):
    """HDy (Gonzalez-Castro et al. 2013): choose pi minimising the Hellinger distance between the target score histogram and
    pi*H_pos + (1-pi)*H_neg; histograms of source-validation class-conditional scores (probability scale); averaged over bin counts."""
    grid = np.linspace(0, 1, 2001); ests = []
    for nb in bin_counts:
        e = np.linspace(0, 1, nb + 1)
        ht = np.histogram(p_t, e)[0] / len(p_t); hp = np.histogram(p_pos, e)[0] / len(p_pos); hn = np.histogram(p_neg, e)[0] / len(p_neg)
        mix = grid[:, None] * hp[None] + (1 - grid[:, None]) * hn[None]
        d = np.sqrt(((np.sqrt(mix) - np.sqrt(ht)[None]) ** 2).sum(1))
        ests.append(grid[np.argmin(d)])
    return float(np.mean(ests))

def bbse_prevalence(flag_rate_t, sens_s, fpr_s):
    """Lipton et al. (2018) black-box shift estimation for a binary hard classifier: q = pi*sens + (1-pi)*fpr."""
    if sens_s - fpr_s <= 1e-6: return float("nan")
    return float(np.clip((flag_rate_t - fpr_s) / (sens_s - fpr_s), 0, 1))

def frm_threshold(z_t, pi_hat, sens_s, fpr_s):
    """Flag-rate matching: threshold at which the target flag-rate equals the rate implied by prior shift,
    r = pi_hat*sens_s + (1-pi_hat)*fpr_s (source sensitivity/false-positive rate at the source threshold)."""
    r = float(np.clip(pi_hat * sens_s + (1 - pi_hat) * fpr_s, 1e-4, 1 - 1e-4))
    return float(np.quantile(z_t, 1 - r)), r

def labelled_threshold(y_k, z_k, target, fallback):
    return threshold_for_sens(y_k, z_k, target) if y_k.sum() >= 1 else fallback

def label_shift_ppv(pi_t, sens, fpr):
    """PPV that a pure prior (label) shift would produce for fixed class-conditional behaviour."""
    den = pi_t * sens + (1 - pi_t) * fpr
    return pi_t * sens / den if den > 0 else float("nan")
