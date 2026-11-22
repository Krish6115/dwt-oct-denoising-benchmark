"""
A07 - Reconcile experiment counts (YAML -> code -> CSV -> paper) and re-derive the validation-batch numbers.

Definition used: ONE EVALUATION = ONE ROW of results/tables/full_track_{a,b}_results.csv = one (dataset, noise condition,
method/configuration) pair that produced one set of metrics. Baseline filters (Gaussian, median) ARE rows in the CSV.
Each Track B noise condition uses ONE noise realisation per dataset (rng re-seeded with 42 for every dataset x noise x level),
so there are no repeated noise draws and no replicate-to-replicate variance in the project.
Outputs: A07_count_reconciliation.csv, A07_csv_integrity.csv, A07_validation_subset_recompute.csv, A07_runtime_summary.csv
"""
import itertools, numpy as np, pandas as pd, pywt
from common import *

cfg = load_config(CONFIG_YAML); val = load_config(VALIDATION_YAML)
a = pd.read_csv(TRACK_A_CSV); b = pd.read_csv(TRACK_B_CSV)
for d in (a, b): d["homomorphic"] = d["homomorphic"].astype(bool)

def expected(c, n_ds):
    n_dwt = len(c["wavelets"]) * len(c["levels"]) * len(c["threshold_modes"]) * len(c["threshold_strategies"])
    homo = len(c["track_a"]["homomorphic_modes"])
    n_base = sum(len(list(v.values())[0]) for v in c["baselines"].values())
    cond = sum(len(list(v.values())[0]) for v in c["track_b"]["noise_models"].values())
    A_dwt = n_ds * n_dwt * homo; A_base = n_ds * n_base
    B_dwt = n_ds * cond * n_dwt; B_base = n_ds * cond * n_base
    return dict(n_dwt_param_combinations=n_dwt, homomorphic_modes=homo, n_baseline_filters=n_base, noise_conditions=cond,
                trackA_dwt=A_dwt, trackA_baseline=A_base, trackA_total=A_dwt + A_base,
                trackB_dwt=B_dwt, trackB_baseline=B_base, trackB_total=B_dwt + B_base,
                all_total=A_dwt + A_base + B_dwt + B_base)

full = expected(cfg, 17)
rows = [{"item": k, "from_YAML_experiment_config": v} for k, v in full.items()]
obs = {"trackA_dwt": int((a.method == "wavelet").sum()), "trackA_baseline": int((a.method != "wavelet").sum()), "trackA_total": len(a),
       "trackB_dwt": int((b.method == "wavelet").sum()), "trackB_baseline": int((b.method != "wavelet").sum()), "trackB_total": len(b), "all_total": len(a) + len(b)}
for r in rows:
    r["observed_in_CSV"] = obs.get(r["item"], "")
    r["equal"] = (r["observed_in_CSV"] == r["from_YAML_experiment_config"]) if r["observed_in_CSV"] != "" else ""
paper = {"paper_TrackA_per_dataset": 144, "paper_TrackB_per_dataset": 2304}
rows += [{"item": "paper Fig.5 'configurations/dataset' Track A", "from_YAML_experiment_config": full["n_dwt_param_combinations"], "observed_in_CSV": paper["paper_TrackA_per_dataset"],
          "equal": True, "note": "paper counts 144 = 6x4x2x3 only; actual Track A has 144 x 2 homomorphic modes = 288 DWT runs + 4 baseline runs per dataset (=292)"},
         {"item": "paper Fig.5 'configurations/dataset' Track B", "from_YAML_experiment_config": full["noise_conditions"] * full["n_dwt_param_combinations"], "observed_in_CSV": paper["paper_TrackB_per_dataset"],
          "equal": True, "note": "paper counts 16 x 144 = 2,304 DWT runs; actual Track B has 2,304 DWT + 16 x 4 = 64 baseline runs = 2,368 per dataset (Track B has no homomorphic runs)"}]
pd.DataFrame(rows).to_csv(OUT / "A07_count_reconciliation.csv", index=False)

# integrity
ik = ["dataset_id", "noise_type", "noise_level", "wavelet", "level", "threshold_mode", "threshold_strategy", "homomorphic", "method"]
integ = []
for nm, d in (("track_a", a), ("track_b", b)):
    integ += [{"track": nm, "check": "rows", "value": len(d)},
              {"track": nm, "check": "duplicate (dataset,noise,level,config,method) keys", "value": int(d.duplicated(ik).sum())},
              {"track": nm, "check": "rows with non-empty 'error'", "value": int(d["error"].notna().sum())},
              {"track": nm, "check": "NaN in PSNR/SSIM/MSE/CNR/ENL/edge", "value": int(d[METRICS].isna().sum().sum())},
              {"track": nm, "check": "inf values in metrics", "value": int(np.isinf(d[METRICS].to_numpy(float)).sum())},
              {"track": nm, "check": "distinct datasets", "value": int(d.dataset_id.nunique())},
              {"track": nm, "check": "rows per dataset (min..max)", "value": f"{d.groupby('dataset_id').size().min()}..{d.groupby('dataset_id').size().max()}"},
              {"track": nm, "check": "level values present (DWT rows)", "value": str(sorted(d[d.method == 'wavelet'].level.dropna().astype(int).unique().tolist()))}]
# level capping possible?
entries = load_entries(); cap = []
for e in entries:
    for w in cfg["wavelets"]:
        mx = pywt.dwt_max_level(min(e.raw_shape), pywt.Wavelet(w).dec_len)
        if mx < max(cfg["levels"]): cap.append((e.dataset_id, w, mx))
integ.append({"track": "both", "check": "(dataset, wavelet) pairs where requested level 4 would be capped", "value": len(cap)})
pd.DataFrame(integ).to_csv(OUT / "A07_csv_integrity.csv", index=False)

# validation-batch recompute from the full run
v = expected(val, len(val["dataset"]["subset"]))
subs = val["dataset"]["subset"]; W = val["wavelets"]; L = val["levels"]; S = val["threshold_strategies"]
va = a[(a.dataset_id.isin(subs)) & (a.method == "wavelet") & (a.wavelet.isin(W)) & (a.level.isin(L)) & (a.threshold_strategy.isin(S))]
rec = [{"item": "validation expected counts (from validation_config.yaml)", "value": str(v)},
       {"item": "Track A validation DWT rows re-derived from full run", "value": len(va)}]
st = va[["PSNR", "SSIM", "MSE", "CNR", "ENL"]].describe().T
for m, r in st.iterrows():
    rec.append({"item": f"TrackA validation {m} mean/min/25/50/75/max (recomputed)", "value": " | ".join(f"{r[k]:.4f}" for k in ("mean", "min", "25%", "50%", "75%", "max"))})
rec.append({"item": "validation_review.md Track A table (as written)", "value": "PSNR 19.3785|9.3529|14.6224|19.5678|24.8407|26.9554 ; SSIM 0.2559|0.0027|0.0912|0.1871|0.4335|0.6333 ; MSE 0.0281|0.0020|0.0033|0.0111|0.0345|0.1161 ; CNR 0.4031|0.0121|0.1617|0.3345|0.6123|0.9837 ; ENL 8.6604|0.0037|3.6251|6.1777|9.0699|34.5229"})
vb = b[(b.dataset_id.isin(subs)) & (b.method == "wavelet") & (b.wavelet.isin(W)) & (b.level.isin(L)) & (b.threshold_strategy.isin(S))]
vbc = vb[[((r.noise_type, r.noise_level) in {(nt, lv) for nt, p in val["track_b"]["noise_models"].items() for lv in list(p.values())[0]}) for r in vb.itertuples()]]
rec.append({"item": "Track B validation DWT rows re-derived from full run", "value": len(vbc)})
for nt, g in vbc.groupby("noise_type"):
    for m, asc in (("PSNR", False), ("SSIM", False), ("MSE", True)):
        r = g.sort_values(m, ascending=asc).iloc[0]
        cm = g.groupby(["wavelet", "level", "threshold_mode", "threshold_strategy"])[m].mean()
        cb = cm.idxmin() if asc else cm.idxmax()
        rec.append({"item": f"TrackB validation {nt} best {m}", "value": f"single-row max/min={r[m]:.4f} ({r.wavelet}/L{int(r.level)}/{r.threshold_mode}/{r.threshold_strategy}, ds{r.dataset_id}, level {r.noise_level}); best config-mean={cm[cb]:.4f} {cb}"})
rec.append({"item": "validation_review.md Track B table (as written)", "value": "Gaussian 34.1325|0.7579|0.0004 db4 L3 soft bayes; Speckle 33.3604|0.7177|0.0005 db4 L3 soft visu; S&P 27.9118|0.6055|0.0016 db4 L3 soft visu"})
pd.DataFrame(rec).to_csv(OUT / "A07_validation_subset_recompute.csv", index=False)

# runtime
rt = []
for nm, d in (("track_a", a), ("track_b", b)):
    d = d.copy(); d["rt"] = pd.to_numeric(d.runtime_sec, errors="coerce")
    for meth, g in d.groupby(d.method.where(d.method == "wavelet", "baseline_filter")):
        rt.append({"track": nm, "group": meth, "n": len(g), "mean_s": g.rt.mean(), "median_s": g.rt.median(), "max_s": g.rt.max(), "sum_s": g.rt.sum()})
    for hflag, g in d[d.method == "wavelet"].groupby("homomorphic"):
        rt.append({"track": nm, "group": f"wavelet homomorphic={hflag}", "n": len(g), "mean_s": g.rt.mean(), "median_s": g.rt.median(), "max_s": g.rt.max(), "sum_s": g.rt.sum()})
    for s, g in d[d.method == "wavelet"].groupby("threshold_strategy"):
        rt.append({"track": nm, "group": f"wavelet strategy={s}", "n": len(g), "mean_s": g.rt.mean(), "median_s": g.rt.median(), "max_s": g.rt.max(), "sum_s": g.rt.sum()})
pd.DataFrame(rt).to_csv(OUT / "A07_runtime_summary.csv", index=False)
print(pd.DataFrame(rows).to_string()); print(pd.DataFrame(integ).to_string()); print(pd.DataFrame(rec).to_string(max_colwidth=230)); print(pd.DataFrame(rt).round(3).to_string())
