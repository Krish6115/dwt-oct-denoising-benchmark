"""
A01 - Noisy-input baseline ("do nothing" reference row).

Track A: raw/test image vs averaged reference, all 17 datasets, using the SAME
          evaluate_all() call, data_range=1.0 and ROIs as src/experiment_runner.run_track_a.
Track B: noisy image (regenerated with the project's seed rule: get_rng(42) per
          dataset x noise x level, then add_noise) vs averaged reference.
Outputs: A01_trackA_noisy_input_per_dataset.csv, A01_trackA_noisy_input_summary.csv,
         A01_trackB_noisy_input_per_condition.csv, A01_trackB_noisy_input_summary.csv
"""
import numpy as np, pandas as pd
from common import *
from src.dataset_loader import load_image_float
from src.metrics import evaluate_all
from src.noise_models import add_noise
from src.utils import get_rng

cfg = load_config()
entries = load_entries()
rows = []
for e in entries:
    raw = load_image_float(e.raw_path); ref = load_image_float(e.reference_path)
    assert raw.shape == ref.shape
    r = get_roi_dict(cfg, e.dataset_id, ref.shape)
    m = evaluate_all(ref, raw, data_range=1.0, signal_roi=r["signal"], background_roi=r["background"])
    rows.append({"dataset_id": e.dataset_id, "height": ref.shape[0], "width": ref.shape[1], **m})
a = pd.DataFrame(rows)
a.to_csv(OUT / "A01_trackA_noisy_input_per_dataset.csv", index=False)
summ = a[METRICS].agg(["mean", lambda x: sd(x), "min", "max"]); summ.index = ["mean", "sd_across_datasets", "min", "max"]
summ.to_csv(OUT / "A01_trackA_noisy_input_summary.csv")

# Track B
rows = []
nm = cfg["track_b"]["noise_models"]; seed = cfg.get("seed", 42)
for e in entries:
    ref = load_image_float(e.reference_path)
    r = get_roi_dict(cfg, e.dataset_id, ref.shape)
    for ntype, params in nm.items():
        pname = list(params.keys())[0]
        for pv in params[pname]:
            noisy = add_noise(ref, ntype, rng=get_rng(seed), **{pname: pv})
            m = evaluate_all(ref, noisy, data_range=1.0, signal_roi=r["signal"], background_roi=r["background"])
            rows.append({"dataset_id": e.dataset_id, "noise_type": ntype, "noise_level": pv, **m})
b = pd.DataFrame(rows)
b.to_csv(OUT / "A01_trackB_noisy_input_per_condition.csv", index=False)
g = b.groupby(["noise_type", "noise_level"])
s = g[METRICS].mean().add_suffix("_mean").join(g[METRICS].agg(lambda x: sd(x)).add_suffix("_sd"))
s.reset_index().to_csv(OUT / "A01_trackB_noisy_input_summary.csv", index=False)
print(summ.round(4)); print(s[["PSNR_mean", "PSNR_sd", "SSIM_mean"]].round(3))
