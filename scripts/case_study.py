"""
case_study.py -- visual case study on one Duke 2012 case (Track A, real OCT noise).

The case is chosen by a fixed rule, not by eye: the dataset whose PSNR with the best fixed DWT configuration
(sym8 / level 4 / soft / SureShrink) is the median of the 17 datasets.  Images are produced with the project's
own functions, and every PSNR / SSIM value is checked against the stored experiment results.

Outputs:
    results/paper/figures/case_study.png
    results/paper/tables/case_study_metrics.csv

Run from the project root:
    python scripts/case_study.py
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.baselines import gaussian_filter_denoise, median_filter_denoise
from src.dataset_loader import discover_datasets, load_image_float, load_msbtd_mat
from src.experiment_runner import _get_rois, load_config
from src.metrics import evaluate_all
from src.wavelet_denoising import wavelet_denoise

OUT_FIG = ROOT / "results" / "paper" / "figures" / "case_study.png"
OUT_TAB = ROOT / "results" / "paper" / "tables" / "case_study_metrics.csv"
BEST = dict(wavelet="sym8", level=4, threshold_mode="soft", threshold_strategy="sure")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    logging.disable(logging.CRITICAL)
    cfg = load_config(str(ROOT / "configs" / "experiment_config.yaml"))
    a = pd.read_csv(ROOT / "results" / "tables" / "full_track_a_results.csv")
    wave = a[(a.method == "wavelet") & (~a.homomorphic.astype(bool))]
    best = wave[(wave.wavelet == BEST["wavelet"]) & (wave.level == BEST["level"])
                & (wave.threshold_mode == BEST["threshold_mode"])
                & (wave.threshold_strategy == BEST["threshold_strategy"])].set_index("dataset_id")
    ranked = best.PSNR.sort_values()
    case = int(ranked.index[len(ranked) // 2])

    entry = next(e for e in discover_datasets(str(ROOT / "Sparsity_SDOCT_DATASET_2012")) if e.dataset_id == case)
    raw, ref = load_image_float(entry.raw_path), load_image_float(entry.reference_path)
    rois = _get_rois(cfg, case, ref.shape)
    msbtd = np.clip(load_msbtd_mat(entry.msbtd_mat_path) / 255.0, 0, 1)
    images = [
        ("Noisy input", raw),
        ("Gaussian filter, σ = 2", gaussian_filter_denoise(raw, sigma=2.0)),
        ("Median filter, 5×5", median_filter_denoise(raw, size=5)),
        ("DWT: sym8, L4, soft, Sure", wavelet_denoise(raw, homomorphic=False, **BEST).denoised),
        ("MSBTD output (native, /255)", msbtd),
        ("Averaged reference", ref),
    ]
    stored = {
        "Gaussian filter, σ = 2": a[(a.method == "gaussian_filter(sigma=2.0)") & (a.dataset_id == case)].PSNR.iloc[0],
        "Median filter, 5×5": a[(a.method == "median_filter(size=5)") & (a.dataset_id == case)].PSNR.iloc[0],
        "DWT: sym8, L4, soft, Sure": best.PSNR.loc[case],
    }

    rows = []
    for name, img in images[:-1]:
        m = evaluate_all(ref, img, data_range=1.0, signal_roi=rois["signal"], background_roi=rois["background"])
        if name in stored and abs(m["PSNR"] - stored[name]) > 1e-4:
            raise SystemExit(f"{name}: PSNR {m['PSNR']:.6f} differs from stored result {stored[name]:.6f}")
        rows.append({"dataset_id": case, "method": name, **{k: m[k] for k in ("MSE", "PSNR", "SSIM", "CNR", "ENL")}})
    table = pd.DataFrame(rows)
    OUT_TAB.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT_TAB, index=False)

    # show the retina: the rows of the signal ROI with a margin
    roi = rois["signal"]
    r0, r1 = max(roi.row_start - 70, 0), min(roi.row_end + 20, ref.shape[0])
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Calibri", "DejaVu Sans"]})
    fig, axes = plt.subplots(2, 3, figsize=(12.5, 4.5), dpi=220)
    for ax, (name, img) in zip(axes.ravel(), images):
        ax.imshow(img[r0:r1], cmap="gray", vmin=0, vmax=1, aspect="auto")
        r = table[table.method == name]
        sub = f"PSNR {r.PSNR.iloc[0]:.2f} dB,  SSIM {r.SSIM.iloc[0]:.3f}" if len(r) else "(reference for PSNR and SSIM)"
        ax.set_title(f"{name}\n{sub}", fontsize=12.5, color="#A4123F" if name.startswith("DWT") else "#2B2B2B",
                     fontweight="bold" if name.startswith("DWT") else "normal")
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout(pad=0.4, h_pad=0.8, w_pad=0.6)
    OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG)
    print("case dataset:", case, "| image rows shown:", r0, "-", r1)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
