"""
A05 - Homomorphic (log/exp) branch: what the implementation actually does, and where the PSNR drop comes from.

IMPLEMENTATION BEHAVIOUR (src/wavelet_denoising.py::wavelet_denoise, homomorphic=True), in order:
  1 working = log(image + 1e-7)                (src/preprocessing.py::log_transform, epsilon = 1e-7)
  2 pywt.wavedec2 -> noise sigma from MAD of finest HH (LOG-domain values) -> threshold all detail sub-bands
  3 pywt.waverec2
  4 exp_transform(clip_max=50)                 (np.exp of clipped log-domain image, negatives clipped to 0)
  5 MIN-MAX RESCALE of the result to [0,1]     <- paper describes 'exponential transform & range clipping [0,1]';
                                                  the standard branch uses np.clip, the homomorphic branch does NOT clip.
This script (a) re-implements those steps with the project's own helper functions and ASSERTS that the result is
identical to wavelet_denoise(...), (b) records intermediate quantities, and (c) computes DIAGNOSTIC variants
(clip instead of min-max; oracle gain; oracle affine fit). The diagnostic variants are NOT experimental results of the
project and must not be reported as such - they only indicate which part of the pipeline carries the error.

Outputs: A05_homomorphic_diagnostics.csv, A05_homomorphic_summary.csv, A05_homomorphic_vs_standard_from_csv.csv
"""
import numpy as np, pandas as pd, pywt
from common import *
from src.dataset_loader import load_image_float
from src.metrics import evaluate_all, compute_psnr, compute_ssim
from src.preprocessing import log_transform, exp_transform
from src.thresholding import estimate_noise_sigma, threshold_detail_coefficients
from src.wavelet_denoising import wavelet_denoise

CONFIGS = [("haar", 1, "hard", "visu"), ("db4", 3, "soft", "bayes"), ("db4", 4, "soft", "sure"), ("haar", 4, "soft", "visu")]
cfg = load_config(); entries = load_entries()
csvA = pd.read_csv(TRACK_A_CSV); csvA["homomorphic"] = csvA["homomorphic"].astype(bool)

def manual(raw, w, lvl, mode, strat):
    x = log_transform(raw.astype(float), epsilon=1e-7)
    co = pywt.wavedec2(x, w, level=lvl)
    sig = estimate_noise_sigma(co[-1][2])
    th = [co[0].copy()] + [threshold_detail_coefficients(co[i], sigma=sig, n_total=raw.size, strategy=strat, mode=mode) for i in range(1, len(co))]
    rec = pywt.waverec2(th, w)[:raw.shape[0], :raw.shape[1]]
    pre = exp_transform(rec, clip_max=50.0)
    return pre, sig

rows = []
for e in entries:
    raw = load_image_float(e.raw_path); ref = load_image_float(e.reference_path)
    r = get_roi_dict(cfg, e.dataset_id, ref.shape)
    for (w, lvl, mode, strat) in CONFIGS:
        pre, sig_log = manual(raw, w, lvl, mode, strat)
        mm = (pre - pre.min()) / (pre.max() - pre.min())
        actual = wavelet_denoise(raw, wavelet=w, level=lvl, threshold_mode=mode, threshold_strategy=strat, homomorphic=True)
        assert np.allclose(actual.denoised, mm, atol=1e-12), "manual replication differs from wavelet_denoise"
        std = wavelet_denoise(raw, wavelet=w, level=lvl, threshold_mode=mode, threshold_strategy=strat, homomorphic=False)
        m_h = evaluate_all(ref, mm, data_range=1.0, signal_roi=r["signal"], background_roi=r["background"])
        m_s = evaluate_all(ref, std.denoised, data_range=1.0, signal_roi=r["signal"], background_roi=r["background"])
        # CSV cross-check (stored result of the original run)
        q = csvA[(csvA.dataset_id == e.dataset_id) & (csvA.method == "wavelet") & (csvA.wavelet == w) & (csvA.level == lvl) &
                 (csvA.threshold_mode == mode) & (csvA.threshold_strategy == strat) & (csvA.homomorphic)]
        # diagnostic variants
        clip = np.clip(pre, 0, 1)
        g = float((ref * pre).sum() / (pre * pre).sum())
        gain = np.clip(g * pre, 0, 1)
        A = np.vstack([mm.ravel(), np.ones(mm.size)]).T
        (a_, b_), *_ = np.linalg.lstsq(A, ref.ravel(), rcond=None)
        aff = np.clip(a_ * mm + b_, 0, 1)
        rows.append({
            "dataset_id": e.dataset_id, "wavelet": w, "level": lvl, "threshold_mode": mode, "threshold_strategy": strat,
            "raw_zero_pixel_fraction": float((raw == 0).mean()), "raw_mean": raw.mean(), "ref_mean": ref.mean(),
            "log_input_min": float(np.log(raw.min() + 1e-7)), "sigma_est_log_domain": sig_log, "sigma_est_standard_domain": std.sigma_est,
            "pre_rescale_min": pre.min(), "pre_rescale_max": pre.max(), "pre_rescale_mean": pre.mean(),
            "rescale_gain_1_over_range": 1.0 / (pre.max() - pre.min()), "mean_after_rescale": mm.mean(),
            "PSNR_homo_pipeline": m_h["PSNR"], "SSIM_homo_pipeline": m_h["SSIM"],
            "PSNR_homo_from_csv": float(q.PSNR.iloc[0]) if len(q) else np.nan,
            "csv_matches_recompute": bool(len(q) and np.isclose(q.PSNR.iloc[0], m_h["PSNR"], atol=1e-9)),
            "PSNR_standard": m_s["PSNR"], "SSIM_standard": m_s["SSIM"],
            "DIAG_PSNR_exp_clipped_no_minmax": compute_psnr(ref, clip), "DIAG_SSIM_exp_clipped_no_minmax": compute_ssim(ref, clip),
            "DIAG_oracle_gain": g, "DIAG_PSNR_oracle_gain": compute_psnr(ref, gain), "DIAG_SSIM_oracle_gain": compute_ssim(ref, gain),
            "DIAG_oracle_affine_a": a_, "DIAG_oracle_affine_b": b_, "DIAG_PSNR_oracle_affine": compute_psnr(ref, aff), "DIAG_SSIM_oracle_affine": compute_ssim(ref, aff),
        })
D = pd.DataFrame(rows); D.to_csv(OUT / "A05_homomorphic_diagnostics.csv", index=False)
num = [c for c in D.columns if c not in ("dataset_id", "wavelet", "level", "threshold_mode", "threshold_strategy", "csv_matches_recompute")]
g = D.groupby(["wavelet", "level", "threshold_mode", "threshold_strategy"])
S = g[num].mean().add_suffix("_mean").join(g[["PSNR_homo_pipeline", "PSNR_standard", "DIAG_PSNR_oracle_affine"]].agg(lambda x: sd(x)).add_suffix("_sd"))
S.reset_index().to_csv(OUT / "A05_homomorphic_summary.csv", index=False)

# full-grid paired comparison from the stored CSV (all 144 configs x 17 datasets)
w = csvA[csvA.method == "wavelet"]
key = ["dataset_id", "wavelet", "level", "threshold_mode", "threshold_strategy"]
H = w[w.homomorphic].set_index(key)[METRICS]; Sx = w[~w.homomorphic].set_index(key)[METRICS]
d = (H - Sx).reset_index()
per_ds = d.groupby("dataset_id")[METRICS].mean()
res = pd.DataFrame({"metric": METRICS, "mean_diff_homo_minus_standard": [per_ds[m].mean() for m in METRICS],
                    "sd_across_datasets": [sd(per_ds[m]) for m in METRICS],
                    "pct_of_144x17_pairs_homo_better": [float((d[m] > 0).mean() * 100) if m != "MSE" else float((d[m] < 0).mean() * 100) for m in METRICS]})
res.to_csv(OUT / "A05_homomorphic_vs_standard_from_csv.csv", index=False)
print("csv matches recompute:", D.csv_matches_recompute.all(), "| replication asserts passed")
print(S[["PSNR_homo_pipeline_mean", "PSNR_standard_mean", "DIAG_PSNR_exp_clipped_no_minmax_mean", "DIAG_PSNR_oracle_gain_mean", "DIAG_PSNR_oracle_affine_mean", "pre_rescale_min_mean", "pre_rescale_max_mean", "pre_rescale_mean_mean", "raw_zero_pixel_fraction_mean", "DIAG_oracle_gain_mean"]].round(3).T.to_string())
print(res.round(4).to_string())
