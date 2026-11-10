"""
main.py — Entry point for the OCT Wavelet Denoising project.

Usage::

    py -3 main.py --inspect            # Generate dataset inventory
    py -3 main.py --single             # Run single-pair demo pipeline
    py -3 main.py --track-a            # Run Track A (real OCT denoising)
    py -3 main.py --track-b            # Run Track B (synthetic noise)
    py -3 main.py --full               # Run all experiments
    py -3 main.py --summary            # Generate summary tables
    py -3 main.py --config path.yaml   # Specify custom config

All results are saved under ``results/``.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

# Ensure project root is on the path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.utils import ensure_dir, get_project_root, setup_logging, get_rng, timestamp_str
from src.dataset_loader import discover_datasets, load_image_float, load_msbtd_mat
from src.dataset_inspection import generate_inventory
from src.preprocessing import normalize_to_float, float_to_uint8
from src.wavelet_denoising import wavelet_denoise
from src.metrics import evaluate_all, compute_residual
from src.visualization import (
    plot_denoising_result,
    plot_wavelet_decomposition,
    plot_method_comparison,
)
from src.baselines import gaussian_filter_denoise, median_filter_denoise
from src.noise_models import add_noise
from src.experiment_runner import load_config, run_track_a, run_track_b, generate_summary


logger = setup_logging("main")


def cmd_inspect(args):
    """Generate dataset inventory."""
    logger.info("Generating dataset inventory...")
    csv_path = generate_inventory()
    logger.info("Done. Inventory at: %s", csv_path)


def cmd_single(args):
    """Run a single-pair demo pipeline on dataset 1."""
    logger.info("=" * 60)
    logger.info("SINGLE-PAIR DEMO PIPELINE")
    logger.info("=" * 60)

    config = load_config(args.config)
    output_dir = get_project_root() / config.get("output_dir", "results")

    entries = discover_datasets(config["dataset"]["root"])
    if not entries:
        logger.error("No datasets found!")
        return

    entry = entries[0]
    logger.info("Using dataset %d: %s", entry.dataset_id, entry.raw_path.name)

    # Load images
    raw = load_image_float(entry.raw_path)
    ref = load_image_float(entry.reference_path)
    logger.info("Raw shape: %s  Reference shape: %s", raw.shape, ref.shape)

    if raw.shape != ref.shape:
        logger.error("Shape mismatch — cannot proceed")
        return

    # Run wavelet denoising with default config
    wavelet = "db4"
    level = 3
    threshold_mode = "soft"
    threshold_strategy = "bayes"

    logger.info("Denoising: %s, level=%d, %s, %s", wavelet, level, threshold_mode, threshold_strategy)
    t0 = time.time()
    result = wavelet_denoise(
        raw, wavelet=wavelet, level=level,
        threshold_mode=threshold_mode,
        threshold_strategy=threshold_strategy,
        homomorphic=False,
    )
    elapsed = time.time() - t0
    logger.info("Denoising completed in %.3f seconds", elapsed)
    logger.info("Estimated noise sigma: %.6f", result.sigma_est)
    logger.info("Actual decomposition level: %d", result.actual_level)

    # Evaluate
    metrics = evaluate_all(ref, result.denoised, data_range=1.0)
    logger.info("Metrics:")
    for k, v in metrics.items():
        logger.info("  %-20s = %.6f", k, v)

    # Save results
    demo_dir = output_dir / "demo"
    ensure_dir(demo_dir)

    # Save denoised image
    from PIL import Image
    denoised_uint8 = float_to_uint8(result.denoised)
    Image.fromarray(denoised_uint8).save(str(demo_dir / "denoised.tif"))
    logger.info("Saved denoised image")

    # Save residual
    residual = compute_residual(ref, result.denoised)
    residual_vis = (residual - residual.min()) / (residual.max() - residual.min() + 1e-10)
    Image.fromarray(float_to_uint8(residual_vis)).save(str(demo_dir / "residual.tif"))
    logger.info("Saved residual image")

    # Save metrics JSON
    metrics_out = {**metrics, "runtime_sec": elapsed, "wavelet": wavelet,
                   "level": result.actual_level, "threshold_mode": threshold_mode,
                   "threshold_strategy": threshold_strategy, "dataset_id": entry.dataset_id}
    with open(demo_dir / "metrics.json", "w") as f:
        json.dump(metrics_out, f, indent=2, default=str)
    logger.info("Saved metrics.json")

    # Save visualization
    fig_path = str(demo_dir / "demo_result.png")
    plot_denoising_result(
        ref, raw, result.denoised, residual,
        metrics=metrics, save_path=fig_path,
        dataset_id=entry.dataset_id, wavelet=wavelet,
        level=result.actual_level, threshold_mode=threshold_mode,
        threshold_strategy=threshold_strategy,
    )
    logger.info("Saved demo figure: %s", fig_path)

    # Wavelet decomposition visualization
    decomp_path = str(demo_dir / "wavelet_decomposition.png")
    plot_wavelet_decomposition(
        result.coefficients, wavelet, result.actual_level,
        save_path=decomp_path, dataset_id=entry.dataset_id,
    )
    logger.info("Saved wavelet decomposition: %s", decomp_path)

    # Method comparison (wavelet vs baselines)
    gauss_den = gaussian_filter_denoise(raw, sigma=1.0)
    median_den = median_filter_denoise(raw, size=3)

    comp_results = {
        "Gaussian σ=1": gauss_den,
        "Median 3×3": median_den,
        f"Wavelet {wavelet}": result.denoised,
    }
    comp_metrics = {
        name: evaluate_all(ref, img, data_range=1.0)
        for name, img in comp_results.items()
    }
    comp_path = str(demo_dir / "method_comparison.png")
    plot_method_comparison(
        ref, raw, comp_results, metrics=comp_metrics,
        save_path=comp_path, dataset_id=entry.dataset_id,
        extra="Method comparison",
    )
    logger.info("Saved method comparison: %s", comp_path)

    # MSBTD comparison (if available)
    if entry.msbtd_mat_path is not None:
        logger.info("Loading MSBTD result from %s ...", entry.msbtd_mat_path.name)
        msbtd_img = load_msbtd_mat(entry.msbtd_mat_path)
        if msbtd_img is not None:
            logger.info("MSBTD result shape: %s, dtype: %s", msbtd_img.shape, msbtd_img.dtype)
            # Normalize MSBTD to [0, 1]
            msbtd_min, msbtd_max = msbtd_img.min(), msbtd_img.max()
            if msbtd_max > msbtd_min:
                msbtd_norm = (msbtd_img - msbtd_min) / (msbtd_max - msbtd_min)
            else:
                msbtd_norm = np.zeros_like(msbtd_img)

            if msbtd_norm.shape == ref.shape:
                msbtd_metrics = evaluate_all(ref, msbtd_norm, data_range=1.0)
                logger.info("MSBTD Metrics:")
                for k, v in msbtd_metrics.items():
                    logger.info("  %-20s = %.6f", k, v)

                msbtd_out = {**msbtd_metrics, "method": "MSBTD_original",
                             "dataset_id": entry.dataset_id}
                with open(demo_dir / "msbtd_metrics.json", "w") as f:
                    json.dump(msbtd_out, f, indent=2, default=str)
            else:
                logger.warning(
                    "MSBTD shape %s != reference shape %s — cannot compare",
                    msbtd_norm.shape, ref.shape,
                )

    logger.info("=" * 60)
    logger.info("SINGLE-PAIR DEMO COMPLETE")
    logger.info("Results saved to: %s", demo_dir)
    logger.info("=" * 60)


def cmd_track_a(args):
    """Run Track A experiments."""
    config = load_config(args.config)
    output_dir = get_project_root() / config.get("output_dir", "results")
    entries = discover_datasets(config["dataset"]["root"])

    subset = config.get("dataset", {}).get("subset")
    if subset:
        entries = [e for e in entries if e.dataset_id in subset]

    run_track_a(entries, config, output_dir)


def cmd_track_b(args):
    """Run Track B experiments."""
    config = load_config(args.config)
    output_dir = get_project_root() / config.get("output_dir", "results")
    entries = discover_datasets(config["dataset"]["root"])

    subset = config.get("dataset", {}).get("subset")
    if subset:
        entries = [e for e in entries if e.dataset_id in subset]

    run_track_b(entries, config, output_dir)


def cmd_full(args):
    """Run full experiment pipeline."""
    cmd_inspect(args)
    cmd_single(args)
    cmd_track_a(args)
    cmd_track_b(args)
    cmd_summary(args)


def cmd_summary(args):
    """Generate summary tables."""
    config = load_config(args.config)
    output_dir = get_project_root() / config.get("output_dir", "results")
    generate_summary(output_dir)


def main():
    parser = argparse.ArgumentParser(
        description="OCT Image Noise Modelling and Wavelet-Based Denoising",
    )
    parser.add_argument("--config", type=str, default=None,
                        help="Path to experiment config YAML")
    parser.add_argument("--inspect", action="store_true",
                        help="Generate dataset inventory")
    parser.add_argument("--single", action="store_true",
                        help="Run single-pair demo pipeline")
    parser.add_argument("--track-a", action="store_true",
                        help="Run Track A (real OCT denoising)")
    parser.add_argument("--track-b", action="store_true",
                        help="Run Track B (synthetic noise)")
    parser.add_argument("--full", action="store_true",
                        help="Run all experiments")
    parser.add_argument("--summary", action="store_true",
                        help="Generate summary tables")

    args = parser.parse_args()

    # Default to inspect + single if no flag provided
    if not any([args.inspect, args.single, args.track_a, args.track_b, args.full, args.summary]):
        logger.info("No command specified — running --inspect and --single")
        cmd_inspect(args)
        cmd_single(args)
        return

    if args.full:
        cmd_full(args)
        return

    if args.inspect:
        cmd_inspect(args)
    if args.single:
        cmd_single(args)
    if args.track_a:
        cmd_track_a(args)
    if args.track_b:
        cmd_track_b(args)
    if args.summary:
        cmd_summary(args)


if __name__ == "__main__":
    main()
