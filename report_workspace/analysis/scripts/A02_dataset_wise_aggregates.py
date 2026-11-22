"""
A02 - Dataset-wise aggregation.

Rule: configurations are NOT treated as independent samples. For every factor
level, metrics are first averaged over all other factors WITHIN each dataset
(giving one number per dataset), then mean and sample SD (ddof=1) are taken
ACROSS the 17 datasets.

Reads (read-only): results/tables/full_track_a_results.csv, full_track_b_results.csv
Outputs: A02_trackA_factor_tables.csv, A02_trackB_factor_tables.csv,
         A02_trackA_config_means.csv, A02_trackB_config_means.csv,
         A02_trackA_oracle_best_per_dataset.csv, A02_best_value_reproduction.csv
"""
import numpy as np, pandas as pd
from common import *

a = pd.read_csv(TRACK_A_CSV); b = pd.read_csv(TRACK_B_CSV)
wa = a[a.method == "wavelet"].copy(); wb = b[b.method == "wavelet"].copy()
for d in (wa, wb):
    d["homomorphic"] = d["homomorphic"].astype(bool); d["level"] = d["level"].astype(int)

def across_datasets(df, by):
    """per-dataset mean over everything else -> mean/sd across datasets."""
    per_ds = df.groupby(by + ["dataset_id"])[METRICS].mean().reset_index()
    g = per_ds.groupby(by)
    mean = g[METRICS].mean().add_suffix("_mean")
    sdv = g[METRICS].agg(lambda x: sd(x)).add_suffix("_sd")
    n = g["dataset_id"].nunique().rename("n_datasets")
    return pd.concat([n, mean, sdv], axis=1).reset_index()

FACTORS = ["wavelet", "level", "threshold_mode", "threshold_strategy"]

# ---- Track A: factor tables, standard and homomorphic scopes separately
rows = []
for scope, flag in (("standard_dwt", False), ("homomorphic_dwt", True)):
    sub = wa[wa.homomorphic == flag]
    for f in FACTORS:
        t = across_datasets(sub, [f]); t.insert(0, "factor", f); t = t.rename(columns={f: "value"})
        t.insert(0, "scope", scope)
        t["evals_per_dataset_per_value"] = sub.groupby(["dataset_id", f]).size().groupby(f).first().reindex(t["value"]).values
        rows.append(t)
# homomorphic vs standard overall
t = across_datasets(wa, ["homomorphic"]).rename(columns={"homomorphic": "value"}); t.insert(0, "factor", "homomorphic"); t.insert(0, "scope", "both")
t["evals_per_dataset_per_value"] = 144
rows.append(t)
pd.concat(rows, ignore_index=True).to_csv(OUT / "A02_trackA_factor_tables.csv", index=False)

# ---- Track B: factor tables per noise type (and overall per noise type x level)
rows = []
for nt, sub in wb.groupby("noise_type"):
    for f in FACTORS:
        t = across_datasets(sub, [f]); t.insert(0, "factor", f); t = t.rename(columns={f: "value"}); t.insert(0, "noise_type", nt)
        rows.append(t)
    t = across_datasets(sub, ["noise_level"]); t.insert(0, "factor", "noise_level"); t = t.rename(columns={"noise_level": "value"}); t.insert(0, "noise_type", nt)
    rows.append(t)
pd.concat(rows, ignore_index=True).to_csv(OUT / "A02_trackB_factor_tables.csv", index=False)

# ---- per-configuration means across datasets
ca = across_datasets(wa, CONFIG_KEYS); ca.to_csv(OUT / "A02_trackA_config_means.csv", index=False)
cb = across_datasets(wb, ["noise_type", "noise_level"] + CONFIG_KEYS); cb.to_csv(OUT / "A02_trackB_config_means.csv", index=False)

# ---- oracle best per dataset (selected using the reference -> optimistic)
rows = []
for scope, flag in (("standard_dwt", False), ("homomorphic_dwt", True)):
    sub = wa[wa.homomorphic == flag]
    for ds, g in sub.groupby("dataset_id"):
        for m, asc in (("PSNR", False), ("SSIM", False), ("MSE", True)):
            r = g.sort_values(m, ascending=asc).iloc[0]
            rows.append({"scope": scope, "dataset_id": ds, "selected_by": m, "wavelet": r.wavelet, "level": r.level,
                         "threshold_mode": r.threshold_mode, "threshold_strategy": r.threshold_strategy,
                         **{k: r[k] for k in METRICS}})
pd.DataFrame(rows).to_csv(OUT / "A02_trackA_oracle_best_per_dataset.csv", index=False)

# ---- reproduce the project's own "best value" claims (summary_best.csv) from the CSVs
stored = pd.read_csv(TABLES / "summary_best.csv")
rep = []
for track, df in (("track_a", a), ("track_b", b)):
    for metric, asc in (("PSNR", False), ("SSIM", False), ("MSE", True), ("CNR", False), ("ENL", False)):
        d = df[df.method == "wavelet"]
        r = d.sort_values(metric, ascending=asc).iloc[0]
        s = stored[(stored.track == track) & (stored.best_metric == metric)]
        rep.append({"track": track, "metric": metric, "recomputed_value": r[metric], "recomputed_dataset": r.dataset_id,
                    "recomputed_cfg": f"{r.wavelet}/L{int(r.level)}/{r.threshold_mode}/{r.threshold_strategy}/homo={r.homomorphic}/{r.noise_type}/{r.noise_level}",
                    "stored_value": s.best_value.iloc[0] if len(s) else np.nan,
                    "stored_dataset": s.dataset_id.iloc[0] if len(s) else np.nan,
                    "matches_stored": bool(len(s) and np.isclose(r[metric], s.best_value.iloc[0]))})
rep = pd.DataFrame(rep); rep.to_csv(OUT / "A02_best_value_reproduction.csv", index=False)
print(rep[["track", "metric", "recomputed_value", "stored_value", "matches_stored"]])
print(pd.read_csv(OUT / "A02_trackA_factor_tables.csv").query("scope=='standard_dwt'")[["factor", "value", "PSNR_mean", "PSNR_sd", "SSIM_mean", "SSIM_sd"]].round(3).to_string())
