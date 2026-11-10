"""
visualization.py — Publication-quality figure generation for OCT denoising.

Provides functions for:
    1. Single-result panel (reference / noisy / denoised / residual)
    2. Wavelet decomposition visualization
    3. Method comparison figures
    4. Metrics bar charts
    5. Noise severity progression

All figures are saved as PNG at 300 DPI to the specified output directory.
Titles contain full experiment identifiers for traceability.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for batch generation
import matplotlib.pyplot as plt
import numpy as np
import pywt

from src.utils import ensure_dir


# ==============================================================================
# Style configuration
# ==============================================================================

def _setup_style():
    """Apply a clean academic figure style."""
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": False,
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.labelsize": 10,
        "figure.dpi": 100,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.1,
    })

_setup_style()


# ==============================================================================
# Helper: build experiment title
# ==============================================================================

def _build_title(
    dataset_id: Optional[int] = None,
    noise_type: Optional[str] = None,
    noise_level: Optional[float] = None,
    wavelet: Optional[str] = None,
    level: Optional[int] = None,
    threshold_mode: Optional[str] = None,
    threshold_strategy: Optional[str] = None,
    extra: Optional[str] = None,
) -> str:
    """Build a descriptive title string from experiment parameters."""
    parts = []
    if dataset_id is not None:
        parts.append(f"DS-{dataset_id}")
    if noise_type is not None:
        nl_str = f"{noise_type}"
        if noise_level is not None:
            nl_str += f"({noise_level})"
        parts.append(nl_str)
    if wavelet is not None:
        parts.append(wavelet)
    if level is not None:
        parts.append(f"L{level}")
    if threshold_mode is not None:
        parts.append(threshold_mode)
    if threshold_strategy is not None:
        parts.append(threshold_strategy)
    if extra is not None:
        parts.append(extra)
    return " | ".join(parts)


# ==============================================================================
# 1. Single-result panel
# ==============================================================================

def plot_denoising_result(
    reference: np.ndarray,
    noisy: np.ndarray,
    denoised: np.ndarray,
    residual: np.ndarray,
    metrics: Optional[Dict[str, float]] = None,
    save_path: Optional[str] = None,
    **title_kwargs,
) -> None:
    """
    Create a 2×2 panel showing reference, noisy, denoised, and residual.

    Parameters
    ----------
    reference : np.ndarray
        High-SNR reference image.
    noisy : np.ndarray
        Noisy input image.
    denoised : np.ndarray
        Denoised output image.
    residual : np.ndarray
        Residual (reference - denoised).
    metrics : dict, optional
        Metric values to display in the denoised panel title.
    save_path : str, optional
        If provided, save figure to this path.
    **title_kwargs
        Passed to ``_build_title`` for the figure suptitle.
    """
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    axes[0, 0].imshow(reference, cmap="gray", vmin=0, vmax=1)
    axes[0, 0].set_title("Reference (high-SNR)")
    axes[0, 0].axis("off")

    axes[0, 1].imshow(noisy, cmap="gray", vmin=0, vmax=1)
    axes[0, 1].set_title("Noisy input")
    axes[0, 1].axis("off")

    den_title = "Denoised"
    if metrics:
        psnr = metrics.get("PSNR", None)
        ssim = metrics.get("SSIM", None)
        parts = []
        if psnr is not None:
            parts.append(f"PSNR={psnr:.2f}")
        if ssim is not None:
            parts.append(f"SSIM={ssim:.4f}")
        if parts:
            den_title += f"  [{', '.join(parts)}]"
    axes[1, 0].imshow(denoised, cmap="gray", vmin=0, vmax=1)
    axes[1, 0].set_title(den_title)
    axes[1, 0].axis("off")

    # Residual: use diverging colormap centered at 0
    res_abs_max = max(np.abs(residual).max(), 1e-10)
    axes[1, 1].imshow(residual, cmap="RdBu_r", vmin=-res_abs_max, vmax=res_abs_max)
    axes[1, 1].set_title("Residual (reference − denoised)")
    axes[1, 1].axis("off")

    title = _build_title(**title_kwargs)
    if title:
        fig.suptitle(title, fontsize=13, fontweight="bold", y=1.02)

    plt.tight_layout()

    if save_path:
        ensure_dir(Path(save_path).parent)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


# ==============================================================================
# 2. Wavelet decomposition visualization
# ==============================================================================

def plot_wavelet_decomposition(
    coefficients: list,
    wavelet: str,
    level: int,
    save_path: Optional[str] = None,
    dataset_id: Optional[int] = None,
) -> None:
    """
    Visualize wavelet decomposition coefficients.

    Shows the approximation coefficients and detail sub-bands
    (horizontal, vertical, diagonal) at each level.

    Parameters
    ----------
    coefficients : list
        Output of ``pywt.wavedec2``.
    wavelet : str
        Wavelet name (for labeling).
    level : int
        Number of decomposition levels.
    save_path : str, optional
        If provided, save figure to this path.
    dataset_id : int, optional
        Dataset identifier for the title.
    """
    n_levels = len(coefficients) - 1  # first element is approximation

    fig, axes = plt.subplots(n_levels + 1, 3, figsize=(12, 3 * (n_levels + 1)))
    if n_levels == 0:
        axes = axes.reshape(1, -1)

    # Approximation coefficients
    cA = coefficients[0]
    for col in range(3):
        if col == 0:
            axes[0, col].imshow(np.abs(cA), cmap="gray")
            axes[0, col].set_title(f"Approximation (Level {n_levels})")
        else:
            axes[0, col].axis("off")
        axes[0, col].set_xticks([])
        axes[0, col].set_yticks([])

    # Detail coefficients at each level
    labels = ["Horizontal (LH)", "Vertical (HL)", "Diagonal (HH)"]
    for lvl_idx in range(1, n_levels + 1):
        detail = coefficients[lvl_idx]
        actual_level = n_levels - lvl_idx + 1
        for j, (sub, label) in enumerate(zip(detail, labels)):
            axes[lvl_idx, j].imshow(np.abs(sub), cmap="gray")
            axes[lvl_idx, j].set_title(f"L{actual_level} {label}", fontsize=9)
            axes[lvl_idx, j].set_xticks([])
            axes[lvl_idx, j].set_yticks([])

    title = f"Wavelet Decomposition: {wavelet}, {level} levels"
    if dataset_id is not None:
        title = f"DS-{dataset_id} | {title}"
    fig.suptitle(title, fontsize=13, fontweight="bold")
    plt.tight_layout()

    if save_path:
        ensure_dir(Path(save_path).parent)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


# ==============================================================================
# 3. Method comparison figure
# ==============================================================================

def plot_method_comparison(
    reference: np.ndarray,
    noisy: np.ndarray,
    results: Dict[str, np.ndarray],
    metrics: Optional[Dict[str, Dict[str, float]]] = None,
    save_path: Optional[str] = None,
    **title_kwargs,
) -> None:
    """
    Compare multiple denoising methods side-by-side.

    Parameters
    ----------
    reference : np.ndarray
        Reference image.
    noisy : np.ndarray
        Noisy input.
    results : dict
        Mapping method_name → denoised image.
    metrics : dict, optional
        Mapping method_name → {metric_name: value}.
    save_path : str, optional
        Path to save the figure.
    **title_kwargs
        For the figure suptitle.
    """
    n_methods = len(results)
    n_cols = n_methods + 2  # reference + noisy + methods
    fig, axes = plt.subplots(1, n_cols, figsize=(4 * n_cols, 4))

    axes[0].imshow(reference, cmap="gray", vmin=0, vmax=1)
    axes[0].set_title("Reference")
    axes[0].axis("off")

    axes[1].imshow(noisy, cmap="gray", vmin=0, vmax=1)
    axes[1].set_title("Noisy")
    axes[1].axis("off")

    for i, (name, img) in enumerate(results.items()):
        ax = axes[i + 2]
        ax.imshow(img, cmap="gray", vmin=0, vmax=1)
        label = name
        if metrics and name in metrics:
            m = metrics[name]
            psnr = m.get("PSNR", None)
            ssim = m.get("SSIM", None)
            parts = []
            if psnr is not None:
                parts.append(f"PSNR={psnr:.1f}")
            if ssim is not None:
                parts.append(f"SSIM={ssim:.3f}")
            if parts:
                label += f"\n{', '.join(parts)}"
        ax.set_title(label, fontsize=9)
        ax.axis("off")

    title = _build_title(**title_kwargs)
    if title:
        fig.suptitle(title, fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()

    if save_path:
        ensure_dir(Path(save_path).parent)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


# ==============================================================================
# 4. Metrics bar chart
# ==============================================================================

def plot_metrics_bar(
    data: Dict[str, Dict[str, float]],
    metric_name: str,
    save_path: Optional[str] = None,
    title: Optional[str] = None,
) -> None:
    """
    Bar chart comparing a single metric across configurations.

    Parameters
    ----------
    data : dict
        Mapping config_label → {metric_name: value}.
    metric_name : str
        Which metric to plot (e.g., 'PSNR', 'SSIM').
    save_path : str, optional
        Path to save the figure.
    title : str, optional
        Figure title.
    """
    labels = []
    values = []
    for config_label, metrics in data.items():
        if metric_name in metrics:
            labels.append(config_label)
            values.append(metrics[metric_name])

    if not labels:
        return

    fig, ax = plt.subplots(figsize=(max(8, len(labels) * 0.6), 5))
    x = np.arange(len(labels))
    bars = ax.bar(x, values, color="#4A90D9", edgecolor="white", linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=8)
    ax.set_ylabel(metric_name)
    ax.set_title(title or f"{metric_name} Comparison")

    # Value labels on bars
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2, bar.get_height(),
            f"{val:.2f}", ha="center", va="bottom", fontsize=7,
        )

    plt.tight_layout()

    if save_path:
        ensure_dir(Path(save_path).parent)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


# ==============================================================================
# 5. Noise severity progression
# ==============================================================================

def plot_noise_progression(
    reference: np.ndarray,
    noisy_images: Dict[str, np.ndarray],
    save_path: Optional[str] = None,
    noise_type: str = "noise",
    dataset_id: Optional[int] = None,
) -> None:
    """
    Show the same image at increasing noise levels.

    Parameters
    ----------
    reference : np.ndarray
        Clean reference image.
    noisy_images : dict
        Mapping level_label → noisy image (e.g., {'σ=0.01': img, ...}).
    save_path : str, optional
        Path to save.
    noise_type : str
        Noise type name for the title.
    dataset_id : int, optional
        Dataset ID for the title.
    """
    n = len(noisy_images) + 1  # +1 for reference
    fig, axes = plt.subplots(1, n, figsize=(3.5 * n, 4))

    axes[0].imshow(reference, cmap="gray", vmin=0, vmax=1)
    axes[0].set_title("Reference")
    axes[0].axis("off")

    for i, (label, img) in enumerate(noisy_images.items()):
        axes[i + 1].imshow(img, cmap="gray", vmin=0, vmax=1)
        axes[i + 1].set_title(label)
        axes[i + 1].axis("off")

    title = f"{noise_type} noise progression"
    if dataset_id is not None:
        title = f"DS-{dataset_id} | {title}"
    fig.suptitle(title, fontsize=13, fontweight="bold")
    plt.tight_layout()

    if save_path:
        ensure_dir(Path(save_path).parent)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
