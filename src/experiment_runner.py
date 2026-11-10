"""
experiment_runner.py — Configurable experiment engine for OCT denoising.

Orchestrates Track A (real OCT denoising) and Track B (synthetic noise)
experiments.  Reads configuration from a YAML file, executes batches of
experiments over datasets × wavelet configurations, and saves all results
to structured CSV files.

Design
------
- Each experiment produces a single result row in the CSV
- Failures are logged and the batch continues
- Results are saved incrementally (flushed per dataset)
- Random seeds ensure reproducibility
"""

from __future__ import annotations

import csv
import json
import logging
import time
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import yaml

from src.dataset_loader import (
    DatasetEntry,
    discover_datasets,
    load_image_float,
    load_image_uint8,
    load_msbtd_mat,
)
from src.preprocessing import normalize_to_float, float_to_uint8
from src.noise_models import add_noise, DEFAULT_LEVELS
from src.wavelet_denoising import wavelet_denoise, SUPPORTED_WAVELETS, SUPPORTED_LEVELS
from src.thresholding import THRESHOLD_STRATEGIES, THRESHOLD_MODES
from src.baselines import gaussian_filter_denoise, median_filter_denoise
from src.metrics import evaluate_all, compute_residual
from src.roi_tools import ROI, get_default_rois, load_rois_from_yaml
from src.visualization import (
    plot_denoising_result,
    plot_wavelet_decomposition,
    plot_method_comparison,
)
from src.utils import ensure_dir, get_project_root, get_rng, setup_logging, timestamp_str

logger = setup_logging("experiment_runner")


# ==============================================================================
# Configuration loading
# ==============================================================================

def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load experiment configuration from YAML.

    Parameters
    ----------
    config_path : str, optional
        Path to config YAML.  Defaults to ``configs/experiment_config.yaml``.

    Returns
    -------
    dict
        Parsed configuration.
    """
    if config_path is None:
        config_path = str(get_project_root() / "configs" / "experiment_config.yaml")

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    return config


# ==============================================================================
# Result CSV management
# ==============================================================================

_RESULT_FIELDS = [
    "dataset_id", "experiment_type", "noise_type", "noise_level",
    "wavelet", "level", "threshold_mode", "threshold_strategy",
    "homomorphic", "method",
    "MSE", "PSNR", "SSIM", "CNR", "ENL", "edge_preservation",
    "runtime_sec", "error",
]


class ResultWriter:
    """Incrementally write experiment results to a CSV file."""

    def __init__(self, csv_path: Path, append: bool = False):
        self.csv_path = csv_path
        ensure_dir(csv_path.parent)
        mode = "a" if append else "w"
        self._file = open(csv_path, mode, newline="", encoding="utf-8")
        self._writer = csv.DictWriter(self._file, fieldnames=_RESULT_FIELDS)
        if not append:
            self._writer.writeheader()
        self._count = 0

    def write(self, row: Dict[str, Any]) -> None:
        """Write a single result row."""
        # Ensure all fields are present
        clean_row = {k: row.get(k, "") for k in _RESULT_FIELDS}
        self._writer.writerow(clean_row)
        self._file.flush()
        self._count += 1

    def close(self) -> None:
        """Close the CSV file."""
        self._file.close()
        logger.info("Results saved: %s (%d rows)", self.csv_path, self._count)


# ==============================================================================
# ROI helper
# ==============================================================================

def _get_rois(config: Dict, dataset_id: int, image_shape) -> Dict[str, ROI]:
    """Get ROIs from config or use defaults."""
    rois_config = config.get("rois", {})
    ds_key = f"dataset_{dataset_id}"

    if ds_key in rois_config:
        section = rois_config[ds_key]
    elif "default" in rois_config:
        section = rois_config["default"]
    else:
        return get_default_rois(image_shape)

    rois = {}
    for name, coords in section.items():
        if isinstance(coords, list) and len(coords) == 4:
            roi = ROI(name, *coords)
            # Validate bounds
            h, w = image_shape
            if roi.row_end > h or roi.col_end > w:
                # Fall back to defaults if ROI doesn't fit
                logger.warning(
                    "ROI '%s' out of bounds for DS-%d (%s). Using defaults.",
                    name, dataset_id, image_shape,
                )
                return get_default_rois(image_shape)
            rois[name] = roi
    return rois if rois else get_default_rois(image_shape)


# ==============================================================================
# Track A — Real OCT denoising
# ==============================================================================

def run_track_a(
    entries: List[DatasetEntry],
    config: Dict[str, Any],
    output_dir: Path,
) -> Path:
    """
    Run Track A: denoise real OCT images using the raw/test image as input
    and the averaged image as the high-SNR reference.

    Parameters
    ----------
    entries : list of DatasetEntry
        Dataset entries to process.
    config : dict
        Experiment configuration.
    output_dir : Path
        Base output directory.

    Returns
    -------
    Path
        Path to the results CSV.
    """
    logger.info("=" * 60)
    logger.info("TRACK A — REAL OCT DENOISING")
    logger.info("=" * 60)

    csv_path = output_dir / "tables" / "track_a_results.csv"
    writer = ResultWriter(csv_path)

    wavelets = config.get("wavelets", SUPPORTED_WAVELETS)
    levels = config.get("levels", SUPPORTED_LEVELS)
    t_modes = config.get("threshold_modes", list(THRESHOLD_MODES.keys()))
    t_strategies = config.get("threshold_strategies", list(THRESHOLD_STRATEGIES.keys()))
    homo_modes = config.get("track_a", {}).get("homomorphic_modes", [False])

    save_images = config.get("save_images", True)
    save_figures = config.get("save_figures", True)

    for entry in entries:
        logger.info("Processing dataset %d ...", entry.dataset_id)
        ds_id = entry.dataset_id

        try:
            raw = load_image_float(entry.raw_path)
            ref = load_image_float(entry.reference_path)
        except Exception as e:
            logger.error("DS-%d: Failed to load images: %s", ds_id, e)
            continue

        if raw.shape != ref.shape:
            logger.error(
                "DS-%d: Shape mismatch raw=%s ref=%s — skipping",
                ds_id, raw.shape, ref.shape,
            )
            continue

        rois = _get_rois(config, ds_id, ref.shape)
        signal_roi = rois.get("signal")
        bg_roi = rois.get("background")

        for homo in homo_modes:
            for wav in wavelets:
                for lvl in levels:
                    for tm in t_modes:
                        for ts in t_strategies:
                            row = {
                                "dataset_id": ds_id,
                                "experiment_type": "track_a",
                                "noise_type": "real_oct",
                                "noise_level": "",
                                "wavelet": wav,
                                "level": lvl,
                                "threshold_mode": tm,
                                "threshold_strategy": ts,
                                "homomorphic": homo,
                                "method": "wavelet",
                            }

                            t0 = time.time()
                            try:
                                result = wavelet_denoise(
                                    raw, wavelet=wav, level=lvl,
                                    threshold_mode=tm, threshold_strategy=ts,
                                    homomorphic=homo,
                                )
                                denoised = result.denoised
                                metrics = evaluate_all(
                                    ref, denoised, data_range=1.0,
                                    signal_roi=signal_roi,
                                    background_roi=bg_roi,
                                )
                                row.update(metrics)
                                row["runtime_sec"] = f"{time.time() - t0:.3f}"
                                row["level"] = result.actual_level

                                # Save images and figures for first wavelet config
                                if save_figures and wav == wavelets[0] and lvl == levels[0] and tm == t_modes[0] and ts == t_strategies[0] and not homo:
                                    residual = compute_residual(ref, denoised)
                                    fig_path = str(output_dir / "figures" / "track_a" / f"ds{ds_id}_{wav}_L{lvl}_{tm}_{ts}.png")
                                    plot_denoising_result(
                                        ref, raw, denoised, residual,
                                        metrics=metrics, save_path=fig_path,
                                        dataset_id=ds_id, wavelet=wav,
                                        level=lvl, threshold_mode=tm,
                                        threshold_strategy=ts,
                                        extra="homomorphic" if homo else None,
                                    )
                            except Exception as e:
                                row["error"] = str(e)
                                row["runtime_sec"] = f"{time.time() - t0:.3f}"
                                logger.error(
                                    "DS-%d %s L%d %s %s: %s",
                                    ds_id, wav, lvl, tm, ts, e,
                                )

                            writer.write(row)

        # Baseline methods
        for base_name, base_fn, base_params in [
            ("gaussian_filter", gaussian_filter_denoise, config.get("baselines", {}).get("gaussian_filter", {"sigma": [1.0]})),
            ("median_filter", median_filter_denoise, config.get("baselines", {}).get("median_filter", {"size": [3]})),
        ]:
            param_name = list(base_params.keys())[0]
            for param_val in base_params[param_name]:
                row = {
                    "dataset_id": ds_id,
                    "experiment_type": "track_a",
                    "noise_type": "real_oct",
                    "noise_level": "",
                    "wavelet": "",
                    "level": "",
                    "threshold_mode": "",
                    "threshold_strategy": "",
                    "homomorphic": False,
                    "method": f"{base_name}({param_name}={param_val})",
                }
                t0 = time.time()
                try:
                    denoised = base_fn(raw, **{param_name: param_val})
                    metrics = evaluate_all(
                        ref, denoised, data_range=1.0,
                        signal_roi=signal_roi, background_roi=bg_roi,
                    )
                    row.update(metrics)
                    row["runtime_sec"] = f"{time.time() - t0:.3f}"
                except Exception as e:
                    row["error"] = str(e)
                    row["runtime_sec"] = f"{time.time() - t0:.3f}"
                writer.write(row)

    writer.close()
    return csv_path


# ==============================================================================
# Track B — Synthetic noise experiments
# ==============================================================================

def run_track_b(
    entries: List[DatasetEntry],
    config: Dict[str, Any],
    output_dir: Path,
) -> Path:
    """
    Run Track B: apply synthetic noise to the averaged reference, denoise,
    and evaluate against the original reference.

    Parameters
    ----------
    entries : list of DatasetEntry
        Dataset entries to process.
    config : dict
        Experiment configuration.
    output_dir : Path
        Base output directory.

    Returns
    -------
    Path
        Path to the results CSV.
    """
    logger.info("=" * 60)
    logger.info("TRACK B — SYNTHETIC NOISE EXPERIMENTS")
    logger.info("=" * 60)

    csv_path = output_dir / "tables" / "track_b_results.csv"
    
    completed_configs = set()
    if csv_path.exists():
        with open(csv_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                key = (
                    str(row.get("dataset_id", "")),
                    str(row.get("noise_type", "")),
                    str(row.get("noise_level", "")),
                    str(row.get("wavelet", "")),
                    str(row.get("level", "")),
                    str(row.get("threshold_mode", "")),
                    str(row.get("threshold_strategy", "")),
                    str(row.get("homomorphic", "")),
                    str(row.get("method", ""))
                )
                completed_configs.add(key)
                
    writer = ResultWriter(csv_path, append=csv_path.exists())

    seed = config.get("seed", 42)
    wavelets = config.get("wavelets", SUPPORTED_WAVELETS)
    levels = config.get("levels", SUPPORTED_LEVELS)
    t_modes = config.get("threshold_modes", list(THRESHOLD_MODES.keys()))
    t_strategies = config.get("threshold_strategies", list(THRESHOLD_STRATEGIES.keys()))
    noise_config = config.get("track_b", {}).get("noise_models", {})

    save_images = config.get("save_images", True)
    save_figures = config.get("save_figures", True)

    for entry in entries:
        logger.info("Processing dataset %d ...", entry.dataset_id)
        ds_id = entry.dataset_id

        try:
            ref = load_image_float(entry.reference_path)
        except Exception as e:
            logger.error("DS-%d: Failed to load reference: %s", ds_id, e)
            continue

        rois = _get_rois(config, ds_id, ref.shape)
        signal_roi = rois.get("signal")
        bg_roi = rois.get("background")

        # Iterate over noise types and levels
        for noise_type, params in noise_config.items():
            param_name = list(params.keys())[0]
            param_values = params[param_name]

            for param_val in param_values:
                # Generate noisy image with reproducible seed
                rng = get_rng(seed)
                noisy = add_noise(ref, noise_type, rng=rng, **{param_name: param_val})

                noise_label = f"{noise_type}_{param_name}={param_val}"

                # Wavelet denoising experiments
                for wav in wavelets:
                    for lvl in levels:
                        for tm in t_modes:
                            for ts in t_strategies:
                                key = (str(ds_id), str(noise_type), str(param_val), str(wav), str(lvl), str(tm), str(ts), str(False), "wavelet")
                                if key in completed_configs:
                                    continue
                                
                                row = {
                                    "dataset_id": ds_id,
                                    "experiment_type": "track_b",
                                    "noise_type": noise_type,
                                    "noise_level": param_val,
                                    "wavelet": wav,
                                    "level": lvl,
                                    "threshold_mode": tm,
                                    "threshold_strategy": ts,
                                    "homomorphic": False,
                                    "method": "wavelet",
                                }

                                t0 = time.time()
                                try:
                                    result = wavelet_denoise(
                                        noisy, wavelet=wav, level=lvl,
                                        threshold_mode=tm, threshold_strategy=ts,
                                        homomorphic=False,
                                    )
                                    denoised = result.denoised
                                    metrics = evaluate_all(
                                        ref, denoised, data_range=1.0,
                                        signal_roi=signal_roi,
                                        background_roi=bg_roi,
                                    )
                                    row.update(metrics)
                                    row["runtime_sec"] = f"{time.time() - t0:.3f}"
                                    row["level"] = result.actual_level
                                except Exception as e:
                                    row["error"] = str(e)
                                    row["runtime_sec"] = f"{time.time() - t0:.3f}"
                                    logger.error(
                                        "DS-%d %s %s L%d %s %s: %s",
                                        ds_id, noise_label, wav, lvl, tm, ts, e,
                                    )
                                writer.write(row)

                # Baseline methods
                for base_name, base_fn, base_params in [
                    ("gaussian_filter", gaussian_filter_denoise,
                     config.get("baselines", {}).get("gaussian_filter", {"sigma": [1.0]})),
                    ("median_filter", median_filter_denoise,
                     config.get("baselines", {}).get("median_filter", {"size": [3]})),
                ]:
                    bp_name = list(base_params.keys())[0]
                    for bp_val in base_params[bp_name]:
                        method_name = f"{base_name}({bp_name}={bp_val})"
                        key = (str(ds_id), str(noise_type), str(param_val), "", "", "", "", str(False), method_name)
                        if key in completed_configs:
                            continue
                            
                        row = {
                            "dataset_id": ds_id,
                            "experiment_type": "track_b",
                            "noise_type": noise_type,
                            "noise_level": param_val,
                            "wavelet": "",
                            "level": "",
                            "threshold_mode": "",
                            "threshold_strategy": "",
                            "homomorphic": False,
                            "method": method_name,
                        }
                        t0 = time.time()
                        try:
                            denoised = base_fn(noisy, **{bp_name: bp_val})
                            metrics = evaluate_all(
                                ref, denoised, data_range=1.0,
                                signal_roi=signal_roi, background_roi=bg_roi,
                            )
                            row.update(metrics)
                            row["runtime_sec"] = f"{time.time() - t0:.3f}"
                        except Exception as e:
                            row["error"] = str(e)
                            row["runtime_sec"] = f"{time.time() - t0:.3f}"
                        writer.write(row)

                # Save a representative figure (first wavelet config only)
                if save_figures and ds_id == entries[0].dataset_id:
                    try:
                        rng_fig = get_rng(seed)
                        noisy_fig = add_noise(ref, noise_type, rng=rng_fig, **{param_name: param_val})
                        res_fig = wavelet_denoise(
                            noisy_fig, wavelet=wavelets[0], level=levels[-1],
                            threshold_mode=t_modes[-1], threshold_strategy=t_strategies[-1],
                        )
                        residual = compute_residual(ref, res_fig.denoised)
                        m = evaluate_all(ref, res_fig.denoised, data_range=1.0)
                        fig_path = str(
                            output_dir / "figures" / "track_b" /
                            f"ds{ds_id}_{noise_type}_{param_val}.png"
                        )
                        plot_denoising_result(
                            ref, noisy_fig, res_fig.denoised, residual,
                            metrics=m, save_path=fig_path,
                            dataset_id=ds_id, noise_type=noise_type,
                            noise_level=param_val, wavelet=wavelets[0],
                            level=levels[-1], threshold_mode=t_modes[-1],
                            threshold_strategy=t_strategies[-1],
                        )
                    except Exception as e:
                        logger.error("Figure generation failed: %s", e)

    writer.close()
    return csv_path


# ==============================================================================
# Summary generation
# ==============================================================================

def generate_summary(
    output_dir: Path,
) -> Optional[Path]:
    """
    Generate summary tables identifying best configurations.

    Reads Track A and Track B CSVs and produces a summary CSV with
    best PSNR, SSIM, MSE, CNR, and ENL configurations.

    Parameters
    ----------
    output_dir : Path
        Base output directory containing ``tables/``.

    Returns
    -------
    Path or None
        Path to summary CSV, or None if no data available.
    """
    import pandas as pd

    summary_rows = []

    for track, csv_name in [("track_a", "track_a_results.csv"), ("track_b", "track_b_results.csv")]:
        csv_path = output_dir / "tables" / csv_name
        if not csv_path.exists():
            continue

        df = pd.read_csv(csv_path)

        # Filter to wavelet methods only for "best" analysis
        df_wav = df[df["method"] == "wavelet"].copy()
        if df_wav.empty:
            continue

        # Convert numeric columns
        for col in ["MSE", "PSNR", "SSIM", "CNR", "ENL"]:
            if col in df_wav.columns:
                df_wav[col] = pd.to_numeric(df_wav[col], errors="coerce")

        # Best configurations
        for metric, ascending in [("PSNR", False), ("SSIM", False), ("MSE", True), ("CNR", False), ("ENL", False)]:
            if metric not in df_wav.columns:
                continue
            valid = df_wav.dropna(subset=[metric])
            if valid.empty:
                continue

            if metric == "MSE":
                best_idx = valid[metric].idxmin()
            else:
                best_idx = valid[metric].idxmax()

            best = valid.loc[best_idx]
            summary_rows.append({
                "track": track,
                "best_metric": metric,
                "best_value": best[metric],
                "dataset_id": best.get("dataset_id", ""),
                "noise_type": best.get("noise_type", ""),
                "noise_level": best.get("noise_level", ""),
                "wavelet": best.get("wavelet", ""),
                "level": best.get("level", ""),
                "threshold_mode": best.get("threshold_mode", ""),
                "threshold_strategy": best.get("threshold_strategy", ""),
                "homomorphic": best.get("homomorphic", ""),
            })

    if not summary_rows:
        return None

    summary_path = output_dir / "tables" / "summary_best.csv"
    pd.DataFrame(summary_rows).to_csv(summary_path, index=False)
    logger.info("Summary written to %s", summary_path)
    return summary_path
