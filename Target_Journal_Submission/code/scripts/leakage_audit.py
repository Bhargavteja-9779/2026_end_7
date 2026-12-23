"""Machine-generated data-leakage audit (written to results/<mode>/leakage_audit.json)."""
import json, os, sys, numpy as np, hashlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data.datasets import Bundle, load_site, duplicate_audit

def audit(cache, out):
    A, B = load_site(cache, "A"), load_site(cache, "B")
    res = {}
    res["exact_duplicate_signals"] = duplicate_audit({"A": A["X"], "B": B["X"]})
    pf = {}
    for p, f in zip(A["patient_id"], A["fold"]): pf.setdefault(int(p), set()).add(int(f))
    res["A_patients"] = len(pf); res["A_patients_spanning_multiple_folds"] = int(sum(len(v) > 1 for v in pf.values()))
    res["B_patient_ids_available"] = False; res["B_note"] = "Dataset documentation: 45,152 ECGs of 45,152 patients (one ECG per patient is the documented design); patient overlap cannot be verified from released files."
    for lab in ("afafl", "af"):
        b = Bundle(cache, label=lab); r = {}
        for site in "AB":
            S = b.split[site]; names = ["train", "val", "adapt", "test"]
            ov = {}
            for i, n1 in enumerate(names):
                for n2 in names[i + 1:]:
                    if site == "A" and "adapt" in (n1, n2) and "val" in (n1, n2): continue    # by design: A adapt pool = fold 9 = A source-validation fold (A is the target only in B>A, where val is B's)
                    ov[f"{n1}&{n2}"] = int(len(set(S[n1]) & set(S[n2])))
            r[site] = dict(sizes={n: int(len(S[n])) for n in names}, prevalence={n: round(float(b.y(site)[S[n]].mean()), 4) for n in names}, pairwise_index_overlap=ov)
            if site == "A":
                P = A["patient_id"]; r[site]["patient_overlap_train_test"] = int(len(set(P[S["train"]]) & set(P[S["test"]]))); r[site]["patient_overlap_val_test"] = int(len(set(P[S["val"]]) & set(P[S["test"]])))
        res[f"splits_{lab}"] = r
    # cross-split exact duplicates inside B (signals identical across partitions = test contamination)
    b = Bundle(cache, label="afafl"); hb = [hashlib.md5(x.tobytes()).hexdigest() for x in B["X"]]; S = b.split["B"]
    from src.data.datasets import duplicate_mask
    res["B_duplicate_records_removed_before_splitting"] = int(duplicate_mask(B["X"]).sum())
    sets = {n: {hb[i] for i in S[n]} for n in ("train", "val", "adapt", "test")}
    res["B_exact_duplicate_signals_shared_between_partitions_AFTER_dedup"] = {f"{a}&{c}": len(sets[a] & sets[c]) for a in sets for c in sets if a < c}
    # label-correlated artefacts in B
    flat = (B["X"].astype(np.float32).std(2) < 1e-6); nopre = flat[:, 6:].all(1)
    res["B_records_without_precordial_leads"] = dict(n=int(nopre.sum()), af_afl_prevalence=float(B["y"][nopre].mean()), prevalence_rest=float(B["y"][~nopre].mean()))
    dec = [float(B["y"][i * len(B["y"]) // 10:(i + 1) * len(B["y"]) // 10].mean()) for i in range(10)]
    res["B_prevalence_by_record_id_decile"] = dec
    res["composition"] = dict(A_n=int(len(A["y"])), A_af=int(A["y_af"].sum()), A_flutter=int(A["y_fl"].sum()), A_both=int(((A["y_af"] == 1) & (A["y_fl"] == 1)).sum()), A_pos=int(A["y"].sum()),
                              B_n=int(len(B["y"])), B_af=int(B["y_af"].sum()), B_flutter=int(B["y_fl"].sum()), B_pos=int(B["y"].sum()),
                              A_prev_af=float(A["y_af"].mean()), A_prev_fl=float(((A["y_fl"] == 1) & (A["y_af"] == 0)).mean()), B_prev_af=float(B["y_af"].mean()), B_prev_fl=float(((B["y_fl"] == 1) & (B["y_af"] == 0)).mean()))
    res["preprocessing_leakage"] = "Per-record per-lead z-score uses only the record itself; no dataset-level statistics; thresholds from source validation only; AdaBN/prevalence statistics from adaptation pool only; test sets used for evaluation only."
    res["augmentation_leakage"] = "Augmentation (cyclic shift, noise) is applied to training minibatches only."
    json.dump(res, open(out, "w"), indent=1); return res

if __name__ == "__main__":
    r = audit(sys.argv[1], sys.argv[2]); print(json.dumps({k: r[k] for k in ("exact_duplicate_signals", "A_patients_spanning_multiple_folds", "B_exact_duplicate_signals_shared_between_partitions_AFTER_dedup")}, indent=1))
