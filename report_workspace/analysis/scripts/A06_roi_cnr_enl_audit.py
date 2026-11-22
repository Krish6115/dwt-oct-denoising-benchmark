"""
A06 - Are the CNR / ENL regions and formulas appropriate?

Facts established by this script (numbers only, no figures):
  * which ROIs experiment_runner._get_rois actually returns for each dataset (YAML 'default' => same pixel box for all 17)
  * intensity statistics of the ROIs on the averaged REFERENCE and on the RAW image
  * row-band intensity profile (how the box relates to tissue / dark background)
  * how CNR and ENL move relative to SSIM / edge preservation across the stored Track A results
Formulas in src/metrics.py:  CNR = |mu_s - mu_b| / sqrt(var_s + var_b) ;  ENL = mu_s^2 / var_s  (both computed on the DENOISED image only).
Outputs: A06_roi_boxes_and_stats.csv, A06_row_band_profile.csv, A06_metric_correlations.csv
"""
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from common import *
from src.dataset_loader import load_image_float
from src.metrics import compute_cnr, compute_enl

cfg = load_config(); entries = load_entries()
rows, prof = [], []
for e in entries:
    ref = load_image_float(e.reference_path); raw = load_image_float(e.raw_path)
    r = get_roi_dict(cfg, e.dataset_id, ref.shape); s, b = r["signal"], r["background"]
    h, w = ref.shape
    row = {"dataset_id": e.dataset_id, "height": h, "width": w,
           "signal_box_rows": f"{s.row_start}:{s.row_end}", "signal_box_cols": f"{s.col_start}:{s.col_end}",
           "bg_box_rows": f"{b.row_start}:{b.row_end}", "bg_box_cols": f"{b.col_start}:{b.col_end}",
           "signal_box_pct_height": f"{100*s.row_start/h:.0f}-{100*s.row_end/h:.0f}%", "bg_box_pct_height": f"{100*b.row_start/h:.0f}-{100*b.row_end/h:.0f}%"}
    for nm, img in (("ref", ref), ("raw", raw)):
        S = s.extract(img); B = b.extract(img)
        row.update({f"{nm}_sig_mean": S.mean(), f"{nm}_sig_sd": S.std(), f"{nm}_sig_CV": S.std() / S.mean(),
                    f"{nm}_sig_p5": np.percentile(S, 5), f"{nm}_sig_p95": np.percentile(S, 95),
                    f"{nm}_bg_mean": B.mean(), f"{nm}_bg_sd": B.std(), f"{nm}_bg_p95": np.percentile(B, 95),
                    f"{nm}_ENL_signal_box": compute_enl(img, s), f"{nm}_CNR": compute_cnr(img, s, b)})
    # share of signal-box pixels that are as dark as the background box (p95 of bg) -> box contains non-tissue pixels
    row["ref_frac_signal_box_below_bg_p95"] = float((s.extract(ref) <= np.percentile(b.extract(ref), 95)).mean())
    rows.append(row)
    rb = ref[:, s.col_start:s.col_end]; nb = 20; edges = np.linspace(0, h, nb + 1).astype(int)
    for i in range(nb):
        prof.append({"dataset_id": e.dataset_id, "band": i + 1, "row_start": edges[i], "row_end": edges[i + 1],
                     "ref_mean_intensity": rb[edges[i]:edges[i + 1]].mean(),
                     "in_signal_box_fraction": max(0, min(edges[i + 1], s.row_end) - max(edges[i], s.row_start)) / (edges[i + 1] - edges[i]),
                     "in_bg_box_fraction": max(0, min(edges[i + 1], b.row_end) - max(edges[i], b.row_start)) / (edges[i + 1] - edges[i])})
R = pd.DataFrame(rows); R.to_csv(OUT / "A06_roi_boxes_and_stats.csv", index=False)
pd.DataFrame(prof).to_csv(OUT / "A06_row_band_profile.csv", index=False)

# metric behaviour in stored Track A results (standard DWT branch): per-dataset Spearman, then mean across datasets
a = pd.read_csv(TRACK_A_CSV); a["homomorphic"] = a["homomorphic"].astype(bool)
w = a[(a.method == "wavelet") & (~a.homomorphic)]
out = []
for x, y in (("ENL", "SSIM"), ("ENL", "edge_preservation"), ("ENL", "PSNR"), ("CNR", "SSIM"), ("CNR", "edge_preservation"), ("CNR", "PSNR"), ("PSNR", "SSIM")):
    cs = [spearmanr(g[x], g[y])[0] for _, g in w.groupby("dataset_id")]
    out.append({"metric_x": x, "metric_y": y, "mean_spearman_over_datasets": np.mean(cs), "sd": sd(cs), "min": np.min(cs), "max": np.max(cs)})
# ENL of reference (target) vs denoised
out.append({"metric_x": "ENL(denoised) > ENL(reference) in signal box", "metric_y": "share of standard-DWT rows",
            "mean_spearman_over_datasets": float((w.merge(R[["dataset_id", "ref_ENL_signal_box"]], on="dataset_id").eval("ENL > ref_ENL_signal_box")).mean())})
out.append({"metric_x": "CNR(denoised) > CNR(reference)", "metric_y": "share of standard-DWT rows",
            "mean_spearman_over_datasets": float((w.merge(R[["dataset_id", "ref_CNR"]], on="dataset_id").eval("CNR > ref_CNR")).mean())})
pd.DataFrame(out).to_csv(OUT / "A06_metric_correlations.csv", index=False)
cols = ["ref_sig_mean", "ref_sig_sd", "ref_sig_CV", "ref_sig_p5", "ref_sig_p95", "ref_bg_mean", "ref_bg_p95", "ref_ENL_signal_box", "ref_CNR", "raw_ENL_signal_box", "ref_frac_signal_box_below_bg_p95"]
print(R[["signal_box_pct_height", "bg_box_pct_height"]].drop_duplicates().to_string()); print(R[cols].agg(["mean", "min", "max"]).round(3).T.to_string())
print(pd.DataFrame(out).round(3).to_string())
