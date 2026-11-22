"""
run_extra_datasets.py -- run the wavelet / baseline sweep on the two additional OCT datasets
(Duke Srinivasan 2014, OCTDL) listed in configs/extra_dataset_manifests/.

These datasets have NO clean (averaged) reference, so only two kinds of experiment are possible:

  Track B (synthetic noise, "pseudo-reference"):
      the image itself is used as the reference, synthetic noise (same 16 conditions and seed 42 as the
      Duke-2012 Track B, from configs/experiment_config.yaml) is added, the result is denoised, and
      MSE/PSNR/SSIM/CNR/ENL are measured against the un-noised image (edge_preservation is skipped).
      LIMITATION: the reference still contains its own real speckle, so the metrics measure how well the
      added noise is removed, not how well real speckle is removed.

  Track C (real noise, no reference):
      the image is denoised as is and only the no-reference metrics CNR and ENL are measured (on the
      heuristic default ROIs of src.roi_tools.get_default_rois), together with the same metrics of the
      noisy input. MSE/PSNR/SSIM are not defined here and are left empty.

Existing project files are not modified; the src/ functions are imported unchanged.

Run from the project root, e.g.
    python scripts/run_extra_datasets.py --dataset srinivasan2014 --smoke
    python scripts/run_extra_datasets.py --dataset octdl --workers 6
"""
from __future__ import annotations

import argparse
import csv
import itertools
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.baselines import gaussian_filter_denoise, median_filter_denoise  # noqa: E402
from src.metrics import compute_cnr, compute_enl, compute_mse, compute_psnr, compute_ssim  # noqa: E402
from src.noise_models import add_noise  # noqa: E402
from src.roi_tools import get_default_rois  # noqa: E402
from src.utils import get_rng  # noqa: E402
from src.wavelet_denoising import wavelet_denoise  # noqa: E402

EXTRA = ROOT / "extra_datasets"
MANIFESTS = ROOT / "configs" / "extra_dataset_manifests"
OUT_DIR = ROOT / "results" / "extra_datasets"

FIELDS = [
    "dataset", "image_id", "group_id", "label", "height", "width", "track",
    "noise_type", "noise_level", "wavelet", "level", "threshold_mode", "threshold_strategy",
    "method", "MSE", "PSNR", "SSIM", "CNR", "ENL", "edge_preservation", "runtime_sec", "error",
]


def load_gray(path: Path) -> np.ndarray:
    """Load any image as grayscale float64 in [0, 1] (RGBA is flattened by .convert('L'))."""
    return np.asarray(Image.open(path).convert("L"), dtype=np.float64) / 255.0


def paper_metrics(ref, out, sig, bg) -> dict:
    """The five metrics used in the paper (MSE, PSNR, SSIM, CNR, ENL), computed with src.metrics.
    edge_preservation is skipped: it is not reported in the paper and costs ~30 % of the run time."""
    return {
        "MSE": compute_mse(ref, out),
        "PSNR": compute_psnr(ref, out, data_range=1.0),
        "SSIM": compute_ssim(ref, out, data_range=1.0),
        "CNR": compute_cnr(out, sig, bg),
        "ENL": compute_enl(out, sig),
    }


def load_cfg() -> dict:
    with open(ROOT / "configs" / "experiment_config.yaml", "r") as f:
        return yaml.safe_load(f)


def baseline_list(cfg: dict):
    b = cfg.get("baselines", {})
    out = []
    for s in b.get("gaussian_filter", {}).get("sigma", []):
        out.append((f"gaussian_filter(sigma={s})", lambda x, s=s: gaussian_filter_denoise(x, sigma=s)))
    for k in b.get("median_filter", {}).get("size", []):
        out.append((f"median_filter(size={k})", lambda x, k=k: median_filter_denoise(x, size=k)))
    return out


def process_image(task: dict) -> list[dict]:
    """All work for ONE image (runs in a worker process). Returns result rows."""
    cfg = task["cfg"]
    wavelets, levels = task["wavelets"], task["levels"]
    modes, strategies = task["modes"], task["strategies"]
    seed = cfg.get("seed", 42)
    img = load_gray(Path(task["path"]))
    h, w = img.shape
    rois = get_default_rois(img.shape)
    sig, bg = rois["signal"], rois["background"]
    base = {
        "dataset": task["dataset"], "image_id": task["image_id"], "group_id": task["group_id"],
        "label": task["label"], "height": h, "width": w,
    }
    rows: list[dict] = []
    baselines = baseline_list(cfg)

    def run(row_extra: dict, fn, ref, inp):
        row = {**base, **row_extra}
        t0 = time.time()
        try:
            out = fn(inp)
            if ref is not None:
                row.update(paper_metrics(ref, out, sig, bg))
            else:  # Track C: no reference
                row["CNR"] = compute_cnr(out, sig, bg)
                row["ENL"] = compute_enl(out, sig)
        except Exception as e:  # keep the batch going
            row["error"] = str(e)
        row["runtime_sec"] = f"{time.time() - t0:.3f}"
        rows.append(row)

    def sweep(track, ref, inp, extra):
        # noisy input itself
        row = {**base, **extra, "track": track, "method": "noisy_input"}
        try:
            if ref is not None:
                row.update(paper_metrics(ref, inp, sig, bg))
            else:
                row["CNR"] = compute_cnr(inp, sig, bg)
                row["ENL"] = compute_enl(inp, sig)
        except Exception as e:
            row["error"] = str(e)
        rows.append(row)
        for wav, lvl, tm, ts in itertools.product(wavelets, levels, modes, strategies):
            def fn(x, wav=wav, lvl=lvl, tm=tm, ts=ts):
                r = wavelet_denoise(x, wavelet=wav, level=lvl, threshold_mode=tm,
                                    threshold_strategy=ts, homomorphic=False)
                fn.actual = r.actual_level
                return r.denoised
            fn.actual = lvl
            run({**extra, "track": track, "method": "wavelet", "wavelet": wav, "level": lvl,
                 "threshold_mode": tm, "threshold_strategy": ts}, fn, ref, inp)
            rows[-1]["level"] = fn.actual  # actual level after capping
        for name, bfn in baselines:
            run({**extra, "track": track, "method": name}, bfn, ref, inp)

    if "B" in task["tracks"]:
        for ntype, params in cfg["track_b"]["noise_models"].items():
            pname = list(params)[0]
            for val in params[pname]:
                noisy = add_noise(img, ntype, rng=get_rng(seed), **{pname: val})
                sweep("B", img, noisy, {"noise_type": ntype, "noise_level": val})
    if "C" in task["tracks"]:
        sweep("C", None, img, {"noise_type": "real_oct", "noise_level": ""})
    return rows


def read_done(csv_path: Path) -> set[str]:
    if not csv_path.exists():
        return set()
    with open(csv_path, newline="", encoding="utf-8") as f:
        return {r["image_id"] for r in csv.DictReader(f)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=["srinivasan2014", "octdl"])
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--tracks", default="BC", help="B, C or BC")
    ap.add_argument("--limit", type=int, default=None, help="only first N images")
    ap.add_argument("--smoke", action="store_true", help="2 images, writes to a _smoke CSV, prints timing")
    ap.add_argument("--wavelets", default=None, help="comma list overriding the YAML wavelets")
    ap.add_argument("--levels", default=None, help="comma list overriding the YAML levels")
    ap.add_argument("--manifest", default="", help="manifest suffix, e.g. _sub150 for <dataset>_sub150_manifest.csv")
    ap.add_argument("--tag", default="", help="suffix for the output CSV name")
    args = ap.parse_args()

    cfg = load_cfg()
    wavelets = args.wavelets.split(",") if args.wavelets else cfg["wavelets"]
    levels = [int(x) for x in args.levels.split(",")] if args.levels else cfg["levels"]
    modes, strategies = cfg["threshold_modes"], cfg["threshold_strategies"]

    with open(MANIFESTS / f"{args.dataset}{args.manifest}_manifest.csv", newline="", encoding="utf-8") as f:
        manifest = list(csv.DictReader(f))
    if args.smoke:
        manifest, args.workers, tag = manifest[:2], 2, "_smoke"
    else:
        tag = args.tag
        if args.limit:
            manifest = manifest[: args.limit]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / f"{args.dataset}_results{tag}.csv"
    if args.smoke and csv_path.exists():
        csv_path.unlink()
    done = read_done(csv_path)

    tasks = []
    for r in manifest:
        image_id = Path(r["relative_path"]).as_posix()
        if image_id in done:
            continue
        tasks.append({
            "cfg": cfg, "dataset": args.dataset, "image_id": image_id, "group_id": r["group_id"],
            "label": r["label"], "path": str(EXTRA / r["relative_path"]), "tracks": args.tracks,
            "wavelets": wavelets, "levels": levels, "modes": modes, "strategies": strategies,
        })
    print(f"{args.dataset}: {len(manifest)} images in manifest, {len(done)} already done, "
          f"{len(tasks)} to run, workers={args.workers}, wavelets={wavelets}, levels={levels}, tracks={args.tracks}")
    if not tasks:
        return

    new_file = not csv_path.exists()
    t_start = time.time()
    with open(csv_path, "a", newline="", encoding="utf-8") as f, \
            ProcessPoolExecutor(max_workers=args.workers) as ex:
        wr = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            wr.writeheader()
        futs = {ex.submit(process_image, t): t for t in tasks}
        n_done = 0
        for fut in as_completed(futs):
            rows = fut.result()
            wr.writerows({k: r.get(k, "") for k in FIELDS} for r in rows)
            f.flush()
            n_done += 1
            el = time.time() - t_start
            print(f"[{n_done}/{len(tasks)}] {futs[fut]['image_id']}  rows={len(rows)}  "
                  f"elapsed={el/60:.1f} min  eta={(el/n_done)*(len(tasks)-n_done)/60:.1f} min", flush=True)
    print(f"done -> {csv_path}")


if __name__ == "__main__":
    main()
