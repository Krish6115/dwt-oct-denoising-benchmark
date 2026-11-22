"""
A04 - Which datasets actually have original MSBTD outputs, and what can legitimately be compared.

Steps
 1. Inventory every .mat under Sparsity_SDOCT_DATASET_2012 (variable name, shape, dtype, range).
 2. For the 17 main datasets, check shape against the averaged reference and correlation with raw / reference.
 3. Evaluate the PRE-COMPUTED MSBTD output (variable DA) with the project's own evaluate_all() against the
    averaged reference. The MSBTD algorithm is NOT re-run (the .p files are obfuscated MATLAB P-code).
    Two intensity protocols are reported because they give different numbers:
      minmax        - DA min-max rescaled to [0,1]; this is what main.py cmd_single does (reproduces results/demo/msbtd_metrics.json)
      native_255    - DA / 255 (no rescaling), same treatment as the DWT/baseline outputs (clipped, not rescaled)
 4. Distant / Unregistered sub-folders: list contents; they are not evaluated (no matched raw+reference pair is used by the project).
Outputs: A04_msbtd_mat_inventory.csv, A04_msbtd_main_coverage.csv, A04_msbtd_metrics_per_dataset.csv,
         A04_msbtd_vs_others_summary.csv, A04_msbtd_subfolder_files.csv
"""
import json, numpy as np, pandas as pd, scipy.io as sio
from common import *
from src.dataset_loader import load_image_float, load_msbtd_mat
from src.metrics import evaluate_all

cfg = load_config(); entries = load_entries()

# 1 inventory
inv = []
for p in sorted(DATASET_DIR.rglob("*.mat")):
    rel = p.relative_to(DATASET_DIR); parts = rel.parts
    role = "main" if len(parts) == 2 else parts[1]
    m = sio.loadmat(str(p)); vars_ = {k: v for k, v in m.items() if not k.startswith("__")}
    for k, v in vars_.items():
        inv.append({"file": str(rel).replace("\\", "/"), "role": role, "dataset_folder": parts[0], "variable": k, "shape": str(v.shape),
                    "dtype": str(v.dtype), "min": float(v.min()), "max": float(v.max())})
pd.DataFrame(inv).to_csv(OUT / "A04_msbtd_mat_inventory.csv", index=False)

# 2/3 main coverage and metrics
cov, rows = [], []
for e in entries:
    raw = load_image_float(e.raw_path); ref = load_image_float(e.reference_path)
    da = load_msbtd_mat(e.msbtd_mat_path) if e.msbtd_mat_path else None
    c = {"dataset_id": e.dataset_id, "mat_file": e.msbtd_mat_path.name if e.msbtd_mat_path else "", "mat_found": da is not None}
    if da is not None:
        c.update({"mat_shape": str(da.shape), "ref_shape": str(ref.shape), "shape_matches_reference": da.shape == ref.shape,
                  "corr_with_raw": float(np.corrcoef(da.ravel(), raw.ravel())[0, 1]) if da.shape == ref.shape else np.nan,
                  "corr_with_reference": float(np.corrcoef(da.ravel(), ref.ravel())[0, 1]) if da.shape == ref.shape else np.nan,
                  "da_min": da.min(), "da_max": da.max()})
        if da.shape == ref.shape:
            r = get_roi_dict(cfg, e.dataset_id, ref.shape)
            mm = (da - da.min()) / (da.max() - da.min())
            for proto, img in (("minmax", mm), ("native_255", np.clip(da / 255.0, 0, 1))):
                m = evaluate_all(ref, img, data_range=1.0, signal_roi=r["signal"], background_roi=r["background"])
                rows.append({"dataset_id": e.dataset_id, "protocol": proto, **m})
    cov.append(c)
pd.DataFrame(cov).to_csv(OUT / "A04_msbtd_main_coverage.csv", index=False)
M = pd.DataFrame(rows); M.to_csv(OUT / "A04_msbtd_metrics_per_dataset.csv", index=False)

# reproduce stored demo (dataset 1, minmax)
stored = json.load(open(ROOT / "results" / "demo" / "msbtd_metrics.json"))
rep = M[(M.dataset_id == 1) & (M.protocol == "minmax")].iloc[0]
print("repro demo PSNR:", round(rep.PSNR, 6), "stored:", round(stored["PSNR"], 6), "| SSIM", round(rep.SSIM, 6), round(stored["SSIM"], 6))

# compare with others (per-dataset, from A03 outputs)
L = pd.read_csv(OUT / "A03_trackA_protocol_per_dataset.csv")
sel = ["noisy_input", "gaussian_filter(sigma=2.0)", "median_filter(size=5)", "DWT_fixed_PSNR", "DWT_oracle_PSNR", "DWT_default_db4_L3_soft_bayes"]
out = []
for proto in ("minmax", "native_255"):
    sub = M[M.protocol == proto].set_index("dataset_id")
    r = {"method": f"MSBTD_precomputed[{proto}]", "n_datasets": len(sub)}
    for m in METRICS: r[m + "_mean"] = sub[m].mean(); r[m + "_sd"] = sd(sub[m])
    out.append(r)
    for s in sel:
        x = L[L.method == s].set_index("dataset_id").loc[sub.index]
        r = {"method": s + f" (same {len(sub)} datasets)", "n_datasets": len(sub)}
        for m in METRICS: r[m + "_mean"] = x[m].mean(); r[m + "_sd"] = sd(x[m])
        out.append(r)
    out.append({"method": "---"})
pd.DataFrame(out).to_csv(OUT / "A04_msbtd_vs_others_summary.csv", index=False)

# 4 sub-folders
fl = []
for p in sorted(DATASET_DIR.rglob("*")):
    if p.is_file() and p.suffix.lower() in (".tif", ".mat") and len(p.relative_to(DATASET_DIR).parts) > 2:
        fl.append({"file": str(p.relative_to(DATASET_DIR)).replace("\\", "/")})
pd.DataFrame(fl).to_csv(OUT / "A04_msbtd_subfolder_files.csv", index=False)

print(pd.DataFrame(cov)[["dataset_id", "mat_found", "shape_matches_reference", "corr_with_raw", "corr_with_reference"]].round(3).to_string())
print(pd.DataFrame(out)[["method", "PSNR_mean", "PSNR_sd", "SSIM_mean", "SSIM_sd"]].round(3).to_string())
print(len(inv), "mat variables;", pd.DataFrame(inv).role.value_counts().to_dict())
