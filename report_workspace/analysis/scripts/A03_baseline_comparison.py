"""
A03 - Fair comparison of DWT configurations against fixed Gaussian / median filters.

Same images, same references, same evaluate_all() procedure (taken from the existing CSVs,
whose rows were produced by src/experiment_runner.py). STANDARD (non-homomorphic) DWT branch only;
the homomorphic branch is treated in A05.

Selection protocols (they are NOT equivalent - report them separately):
  oracle_PSNR / oracle_SSIM   best config chosen PER DATASET using the reference  -> optimistic upper bound
  fixed_PSNR / fixed_SSIM     ONE config chosen by 17-dataset mean (selection uses all datasets) -> mildly optimistic
  LOO_PSNR / LOO_SSIM         ONE config chosen on 16 datasets, applied to the held-out dataset  -> least biased
  default_db4_L3_soft_bayes   the configuration highlighted in README / validation_review.md
  mean_all_144                mean over all 144 standard configs (what an arbitrary choice gives on average)
Baselines are fixed filters: gaussian sigma 1, 2; median 3, 5.

Outputs: A03_trackA_protocol_per_dataset.csv, A03_trackA_protocol_summary.csv,
         A03_trackA_paired_differences.csv, A03_trackA_selected_configs.csv,
         A03_trackB_protocol_summary.csv, A03_trackB_paired_vs_best_fixed_baseline.csv
"""
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
from common import *

a = pd.read_csv(TRACK_A_CSV); b = pd.read_csv(TRACK_B_CSV)
for d in (a, b):
    d["homomorphic"] = d["homomorphic"].astype(bool)
DEFAULT = "db4|3|soft|bayes"
BASE_NAMES = ["gaussian_filter(sigma=1.0)", "gaussian_filter(sigma=2.0)", "median_filter(size=3)", "median_filter(size=5)"]

def cfg_label(t): return t.replace("|", "/")

def pivots(df):
    """metric -> DataFrame[dataset x config]"""
    d = df.copy(); d["cfg"] = d.wavelet + "|" + d.level.astype(int).astype(str) + "|" + d.threshold_mode + "|" + d.threshold_strategy
    return {m: d.pivot(index="dataset_id", columns="cfg", values=m) for m in METRICS}

def protocols(P):
    """returns dict protocol -> (DataFrame[dataset x metric], selected cfg per dataset)"""
    ds = P["PSNR"].index; out = {}; sel = {}
    def take(cfgs, name):
        out[name] = pd.DataFrame({m: [P[m].loc[d, cfgs[d]] for d in ds] for m in METRICS}, index=ds)
        sel[name] = cfgs
    take({d: P["PSNR"].loc[d].idxmax() for d in ds}, "oracle_PSNR")
    take({d: P["SSIM"].loc[d].idxmax() for d in ds}, "oracle_SSIM")
    take({d: P["PSNR"].mean().idxmax() for d in ds}, "fixed_PSNR")
    take({d: P["SSIM"].mean().idxmax() for d in ds}, "fixed_SSIM")
    take({d: P["PSNR"].drop(index=d).mean().idxmax() for d in ds}, "LOO_PSNR")
    take({d: P["SSIM"].drop(index=d).mean().idxmax() for d in ds}, "LOO_SSIM")
    take({d: DEFAULT for d in ds}, "default_db4_L3_soft_bayes")
    out["mean_all_144"] = pd.DataFrame({m: P[m].mean(axis=1) for m in METRICS}); sel["mean_all_144"] = {d: "all 144" for d in ds}
    return out, sel

def base_frame(df, method):
    x = df[df.method == method].set_index("dataset_id")[METRICS]
    return x

def paired(x, y):
    d = (x - y)
    try: p = wilcoxon(d).pvalue
    except Exception: p = np.nan
    return {"mean_diff": d.mean(), "sd_diff": sd(d), "n_datasets_x_better": int((d > 0).sum()), "n_datasets": len(d), "wilcoxon_p_exploratory": p}

# ================= Track A =================
wa = a[(a.method == "wavelet") & (~a.homomorphic)]
P = pivots(wa); prot, sel = protocols(P)
noisy = pd.read_csv(OUT / "A01_trackA_noisy_input_per_dataset.csv").set_index("dataset_id")[METRICS]
allm = {"noisy_input": noisy}
for n in BASE_NAMES: allm[n] = base_frame(a, n)
for k, v in prot.items(): allm["DWT_" + k] = v
long = pd.concat({k: v for k, v in allm.items()}, names=["method", "dataset_id"]).reset_index()
long.to_csv(OUT / "A03_trackA_protocol_per_dataset.csv", index=False)
summ = long.groupby("method")[METRICS].agg(["mean", lambda x: sd(x)])
summ.columns = [f"{m}_{'mean' if s == 'mean' else 'sd'}" for m, s in summ.columns]
summ.reset_index().to_csv(OUT / "A03_trackA_protocol_summary.csv", index=False)

pairs = []
ref_methods = ["noisy_input", "gaussian_filter(sigma=2.0)", "gaussian_filter(sigma=1.0)", "median_filter(size=5)"]
for k in prot:
    for rm in ref_methods:
        for m in ("PSNR", "SSIM", "MSE", "edge_preservation"):
            r = paired(allm["DWT_" + k][m], allm[rm][m]); r.update({"x": "DWT_" + k, "y": rm, "metric": m}); pairs.append(r)
for bn in BASE_NAMES:
    for m in ("PSNR", "SSIM", "MSE", "edge_preservation"):
        r = paired(allm[bn][m], allm["noisy_input"][m]); r.update({"x": bn, "y": "noisy_input", "metric": m}); pairs.append(r)
pd.DataFrame(pairs)[["x", "y", "metric", "mean_diff", "sd_diff", "n_datasets_x_better", "n_datasets", "wilcoxon_p_exploratory"]].to_csv(OUT / "A03_trackA_paired_differences.csv", index=False)
print("NOTE: for MSE, 'x_better' counts datasets where x has HIGHER MSE (worse); interpret sign accordingly.")

rows = []
for k, s in sel.items():
    for d, c in s.items(): rows.append({"protocol": k, "dataset_id": d, "config": cfg_label(c)})
pd.DataFrame(rows).to_csv(OUT / "A03_trackA_selected_configs.csv", index=False)
print(summ[["PSNR_mean", "PSNR_sd", "SSIM_mean", "SSIM_sd"]].round(3).to_string())

# ================= Track B =================
wb = b[(b.method == "wavelet") & (~b.homomorphic)]
nb = pd.read_csv(OUT / "A01_trackB_noisy_input_per_condition.csv")
rows = []; prow = []
for (nt, nl), g in wb.groupby(["noise_type", "noise_level"]):
    P = pivots(g); prot, sel = protocols(P)
    ni = nb[(nb.noise_type == nt) & (nb.noise_level == nl)].set_index("dataset_id")[METRICS]
    allm = {"noisy_input": ni}
    for n in BASE_NAMES:
        gb = b[(b.method == n) & (b.noise_type == nt) & (b.noise_level == nl)]
        allm[n] = base_frame(gb, n)
    for k, v in prot.items(): allm["DWT_" + k] = v
    # best FIXED baseline for this condition (by mean PSNR; pool of only 4 fixed filters)
    best_base = max(BASE_NAMES, key=lambda n: allm[n]["PSNR"].mean())
    for k, v in allm.items():
        r = {"noise_type": nt, "noise_level": nl, "method": k}
        for m in METRICS: r[m + "_mean"] = v[m].mean(); r[m + "_sd"] = sd(v[m])
        rows.append(r)
    for k in prot:
        for m in ("PSNR", "SSIM"):
            r = paired(allm["DWT_" + k][m], allm[best_base][m]); r.update({"noise_type": nt, "noise_level": nl, "x": "DWT_" + k, "y": best_base, "metric": m}); prow.append(r)
            r = paired(allm["DWT_" + k][m], allm["noisy_input"][m]); r.update({"noise_type": nt, "noise_level": nl, "x": "DWT_" + k, "y": "noisy_input", "metric": m}); prow.append(r)
pd.DataFrame(rows).to_csv(OUT / "A03_trackB_protocol_summary.csv", index=False)
pd.DataFrame(prow)[["noise_type", "noise_level", "x", "y", "metric", "mean_diff", "sd_diff", "n_datasets_x_better", "n_datasets", "wilcoxon_p_exploratory"]].to_csv(OUT / "A03_trackB_paired_vs_best_fixed_baseline.csv", index=False)
t = pd.DataFrame(rows)
print(t[t.method.isin(["noisy_input", "gaussian_filter(sigma=2.0)", "DWT_LOO_PSNR", "DWT_fixed_PSNR", "DWT_oracle_PSNR"])].pivot_table(index=["noise_type", "noise_level"], columns="method", values="PSNR_mean").round(2).to_string())
