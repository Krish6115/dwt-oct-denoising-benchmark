"""
wavelet_denoising.py — Configurable 2-D DWT-based image denoising.

Provides the core wavelet denoising function that:
    1. Decomposes an image using PyWavelets' 2-D DWT
    2. Thresholds detail coefficients using a configurable strategy
    3. Reconstructs the denoised image via inverse DWT

Supports an optional **homomorphic pipeline** for real OCT speckle::

    linear OCT → log → DWT → threshold → IDWT → exp → denoised

Wavelet families supported:
    haar, db2, db4, db8, sym4, sym8

Decomposition levels:
    1, 2, 3, 4 (capped at maximum valid level for the image dimensions)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
import pywt

from src.preprocessing import (
    validate_image,
    log_transform,
    exp_transform,
)
from src.thresholding import (
    estimate_noise_sigma,
    threshold_detail_coefficients,
)

# Supported wavelet families
SUPPORTED_WAVELETS = ["haar", "db2", "db4", "db8", "sym4", "sym8"]

# Supported decomposition levels
SUPPORTED_LEVELS = [1, 2, 3, 4]


# ==============================================================================
# Decomposition level validation
# ==============================================================================

def get_max_level(image_shape: Tuple[int, int], wavelet: str) -> int:
    """
    Compute the maximum valid decomposition level for given image and wavelet.

    Parameters
    ----------
    image_shape : tuple of int
        (height, width) of the image.
    wavelet : str
        Wavelet name (e.g., 'db4').

    Returns
    -------
    int
        Maximum decomposition level.
    """
    return pywt.dwt_max_level(min(image_shape), pywt.Wavelet(wavelet).dec_len)


def validate_level(
    level: int,
    image_shape: Tuple[int, int],
    wavelet: str,
) -> int:
    """
    Validate and possibly cap the decomposition level.

    Parameters
    ----------
    level : int
        Requested decomposition level.
    image_shape : tuple of int
        (height, width).
    wavelet : str
        Wavelet name.

    Returns
    -------
    int
        Valid decomposition level (capped if necessary).
    """
    max_lvl = get_max_level(image_shape, wavelet)
    if level > max_lvl:
        import logging
        logging.getLogger("wavelet_denoising").warning(
            "Requested level %d exceeds max %d for shape %s with %s — capping",
            level, max_lvl, image_shape, wavelet,
        )
        return max_lvl
    return max(level, 1)


# ==============================================================================
# Result container
# ==============================================================================

@dataclass
class DenoiseResult:
    """
    Container for wavelet denoising output.

    Attributes
    ----------
    denoised : np.ndarray
        Denoised image (float64, same shape as input).
    coefficients : list
        Wavelet decomposition coefficients (before thresholding).
    thresholded_coefficients : list
        Coefficients after thresholding.
    sigma_est : float
        Estimated noise standard deviation.
    actual_level : int
        Actual decomposition level used (may differ from requested
        if capped).
    config : dict
        Configuration used for this denoising run.
    """
    denoised: np.ndarray
    coefficients: list
    thresholded_coefficients: list
    sigma_est: float
    actual_level: int
    config: Dict


# ==============================================================================
# Core denoising function
# ==============================================================================

def wavelet_denoise(
    image: np.ndarray,
    wavelet: str = "db4",
    level: int = 3,
    threshold_mode: str = "soft",
    threshold_strategy: str = "bayes",
    homomorphic: bool = False,
    log_epsilon: float = 1e-7,
    exp_clip_max: float = 50.0,
) -> DenoiseResult:
    """
    Denoise an image using 2-D Discrete Wavelet Transform.

    Pipeline::

        [optional: log transform]
            ↓
        2-D DWT decomposition (pywt.wavedec2)
            ↓
        Noise estimation via MAD of finest HH subband
            ↓
        Threshold detail coefficients at each level
            ↓
        Inverse 2-D DWT (pywt.waverec2)
            ↓
        [optional: exp transform]
            ↓
        Clip to valid range

    Parameters
    ----------
    image : np.ndarray
        Input image, float64 in [0, 1].
    wavelet : str
        Wavelet family name.  Must be one of:
        ``'haar'``, ``'db2'``, ``'db4'``, ``'db8'``, ``'sym4'``, ``'sym8'``.
    level : int
        Number of decomposition levels (1–4).  Automatically capped at
        the maximum valid level for the image dimensions.
    threshold_mode : str
        ``'hard'`` or ``'soft'`` thresholding.
    threshold_strategy : str
        ``'visu'`` (VisuShrink), ``'sure'`` (SureShrink), or
        ``'bayes'`` (BayesShrink).
    homomorphic : bool
        If True, apply log/exp transforms around the DWT for
        multiplicative noise (OCT speckle).
    log_epsilon : float
        Epsilon for the log transform (default: 1e-7).
    exp_clip_max : float
        Clip maximum for the exp transform (default: 50.0).

    Returns
    -------
    DenoiseResult
        Container with denoised image, coefficients, and metadata.

    Raises
    ------
    ValueError
        If wavelet or threshold parameters are invalid.
    """
    validate_image(image, "wavelet_denoise input")

    if wavelet not in SUPPORTED_WAVELETS:
        raise ValueError(
            f"Unsupported wavelet '{wavelet}'. "
            f"Supported: {SUPPORTED_WAVELETS}"
        )

    config = {
        "wavelet": wavelet,
        "level": level,
        "threshold_mode": threshold_mode,
        "threshold_strategy": threshold_strategy,
        "homomorphic": homomorphic,
    }

    # --- Optional homomorphic log transform ---
    working = image.astype(np.float64).copy()
    if homomorphic:
        working = log_transform(working, epsilon=log_epsilon)

    # --- Validate and cap decomposition level ---
    actual_level = validate_level(level, working.shape, wavelet)
    config["actual_level"] = actual_level

    # --- Forward 2-D DWT ---
    coeffs = pywt.wavedec2(working, wavelet, level=actual_level)
    # coeffs = [cA_n, (cH_n, cV_n, cD_n), ..., (cH_1, cV_1, cD_1)]

    # --- Noise estimation from finest HH subband ---
    # The last tuple in coeffs is level 1 (finest), index [2] is diagonal (HH)
    finest_detail = coeffs[-1]  # (cH, cV, cD) at level 1
    sigma_est = estimate_noise_sigma(finest_detail[2])  # HH subband

    n_total = image.size  # total number of pixels

    # --- Threshold detail coefficients at each level ---
    thresholded_coeffs = [coeffs[0].copy()]  # keep approximation untouched
    for i in range(1, len(coeffs)):
        detail_tuple = coeffs[i]
        thresholded_detail = threshold_detail_coefficients(
            detail_tuple,
            sigma=sigma_est,
            n_total=n_total,
            strategy=threshold_strategy,
            mode=threshold_mode,
        )
        thresholded_coeffs.append(thresholded_detail)

    # --- Inverse 2-D DWT ---
    reconstructed = pywt.waverec2(thresholded_coeffs, wavelet)

    # --- Trim to original size (waverec2 may pad by 1 pixel) ---
    reconstructed = reconstructed[:image.shape[0], :image.shape[1]]

    # --- Optional homomorphic exp transform ---
    if homomorphic:
        reconstructed = exp_transform(reconstructed, clip_max=exp_clip_max)

    # --- Clip to valid range ---
    if homomorphic:
        # After exp, normalize back to [0, 1]
        r_min, r_max = reconstructed.min(), reconstructed.max()
        if r_max > r_min:
            reconstructed = (reconstructed - r_min) / (r_max - r_min)
        else:
            reconstructed = np.zeros_like(reconstructed)
    else:
        reconstructed = np.clip(reconstructed, 0.0, 1.0)

    return DenoiseResult(
        denoised=reconstructed,
        coefficients=coeffs,
        thresholded_coefficients=thresholded_coeffs,
        sigma_est=sigma_est,
        actual_level=actual_level,
        config=config,
    )


# ==============================================================================
# Batch utility
# ==============================================================================

def denoise_with_configs(
    image: np.ndarray,
    wavelets: Optional[List[str]] = None,
    levels: Optional[List[int]] = None,
    threshold_modes: Optional[List[str]] = None,
    threshold_strategies: Optional[List[str]] = None,
    homomorphic: bool = False,
) -> List[DenoiseResult]:
    """
    Run wavelet denoising with multiple configurations.

    Parameters
    ----------
    image : np.ndarray
        Input image.
    wavelets : list of str, optional
        Wavelet families to test (default: all supported).
    levels : list of int, optional
        Decomposition levels to test (default: [1, 2, 3, 4]).
    threshold_modes : list of str, optional
        Threshold modes (default: ['hard', 'soft']).
    threshold_strategies : list of str, optional
        Threshold strategies (default: ['visu', 'sure', 'bayes']).
    homomorphic : bool
        Whether to use homomorphic pipeline.

    Returns
    -------
    list of DenoiseResult
        Results for all valid configurations.
    """
    if wavelets is None:
        wavelets = SUPPORTED_WAVELETS
    if levels is None:
        levels = SUPPORTED_LEVELS
    if threshold_modes is None:
        threshold_modes = ["hard", "soft"]
    if threshold_strategies is None:
        threshold_strategies = ["visu", "sure", "bayes"]

    results = []
    for w in wavelets:
        for lvl in levels:
            for tm in threshold_modes:
                for ts in threshold_strategies:
                    try:
                        result = wavelet_denoise(
                            image, wavelet=w, level=lvl,
                            threshold_mode=tm, threshold_strategy=ts,
                            homomorphic=homomorphic,
                        )
                        results.append(result)
                    except Exception as e:
                        import logging
                        logging.getLogger("wavelet_denoising").error(
                            "Failed: %s level=%d %s %s — %s",
                            w, lvl, tm, ts, e,
                        )
    return results
