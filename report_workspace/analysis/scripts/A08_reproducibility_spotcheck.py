"""
A08 - Re-compute a random sample of stored CSV rows with the project's own code and compare.
Sample (fixed seed 0): 40 DWT + 8 baseline rows from each track. Tolerance reported as max |recomputed - stored|.
Outputs: A08_reproducibility_spotcheck.csv, A08_reproducibility_summary.csv
NOTE: runs the project's functions only; the project's results are not modified.
"""
import numpy as np, pandas as pd
from common import *
from src.dataset_loader import load_image_float
from src.metrics import evaluate_all
from src.noise_models import add_noise
from src.utils import get_rng
from src.wavelet_denoising import wavelet_denoise
from src.baselines import gaussian_filter_denoise, median_filter_denoise

cfg = load_config(); entries = {e.dataset_id: e for e in load_entries()}
a = pd.read_csv(TRACK_A_CSV); b = pd.read_csv(TRACK_B_CSV)
for d in (a, b): d["homomorphic"] = d["homomorphic"].astype(bool)
rs = np.random.RandomState(0); out = []
def base(name, img):
    k, v = name.rstrip(")").split("("); p, val = v.split("=")
    return (gaussian_filter_denoise if k == "gaussian_filter" else median_filter_denoise)(img, **{p: float(val) if p == "sigma" else int(float(val))})
for track, df in (("track_a", a), ("track_b", b)):
    sample = pd.concat([df[df.method == "wavelet"].sample(40, random_state=rs), df[df.method != "wavelet"].sample(8, random_state=rs)])
    for r in sample.itertuples():
        e = entries[r.dataset_id]; ref = load_image_float(e.reference_path)
        rois = get_roi_dict(cfg, r.dataset_id, ref.shape)
        if track == "track_a": inp = load_image_float(e.raw_path)
        else:
            nt, nl = r.noise_type, r.noise_level
            pname = list(cfg["track_b"]["noise_models"][nt].keys())[0]
            inp = add_noise(ref, nt, rng=get_rng(cfg.get("seed", 42)), **{pname: float(nl)})
        den = (wavelet_denoise(inp, wavelet=r.wavelet, level=int(r.level), threshold_mode=r.threshold_mode,
                               threshold_strategy=r.threshold_strategy, homomorphic=bool(r.homomorphic)).denoised
               if r.method == "wavelet" else base(r.method, inp))
        m = evaluate_all(ref, den, data_range=1.0, signal_roi=rois["signal"], background_roi=rois["background"])
        diffs = {k: abs(m[k] - getattr(r, k)) for k in METRICS}
        out.append({"track": track, "dataset_id": r.dataset_id, "method": r.method, "noise_type": r.noise_type, "noise_level": r.noise_level, "wavelet": r.wavelet,
                    "level": r.level, "mode": r.threshold_mode, "strategy": r.threshold_strategy, "homomorphic": r.homomorphic,
                    "max_abs_diff_all_metrics": max(diffs.values()), "PSNR_stored": r.PSNR, "PSNR_recomputed": m["PSNR"]})
O = pd.DataFrame(out); O.to_csv(OUT / "A08_reproducibility_spotcheck.csv", index=False)
S = O.groupby("track").agg(rows=("max_abs_diff_all_metrics", "size"), max_abs_diff=("max_abs_diff_all_metrics", "max"),
                           rows_over_1e6=("max_abs_diff_all_metrics", lambda x: int((x > 1e-6).sum()))).reset_index()
S.to_csv(OUT / "A08_reproducibility_summary.csv", index=False); print(S)
