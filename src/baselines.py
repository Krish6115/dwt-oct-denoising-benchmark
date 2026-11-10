"""
baselines.py — Simple baseline denoising methods for comparison.

These are NOT the main contribution of the project.  They serve as
control/baseline methods to contextualize wavelet denoising performance.

Methods
-------
- Gaussian filter (low-pass smoothing)
- Median filter (non-linear, edge-preserving)
"""

from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter, median_filter

from src.preprocessing import validate_image


def gaussian_filter_denoise(
    img: np.ndarray,
    sigma: float = 1.0,
) -> np.ndarray:
    """
    Denoise using a Gaussian low-pass filter.

    Parameters
    ----------
    img : np.ndarray
        Input image, float64 in [0, 1].
    sigma : float
        Standard deviation of the Gaussian kernel (in pixels).
        Larger values produce stronger smoothing.

    Returns
    -------
    np.ndarray
        Smoothed image, clipped to [0, 1].
    """
    validate_image(img, "gaussian_filter_denoise input")
    result = gaussian_filter(img.astype(np.float64), sigma=sigma)
    return np.clip(result, 0.0, 1.0)


def median_filter_denoise(
    img: np.ndarray,
    size: int = 3,
) -> np.ndarray:
    """
    Denoise using a median filter.

    Parameters
    ----------
    img : np.ndarray
        Input image, float64 in [0, 1].
    size : int
        Size of the median filter kernel (size × size).
        Must be odd.

    Returns
    -------
    np.ndarray
        Filtered image, clipped to [0, 1].
    """
    validate_image(img, "median_filter_denoise input")
    if size % 2 == 0:
        raise ValueError(f"Median filter size must be odd, got {size}")
    result = median_filter(img.astype(np.float64), size=size)
    return np.clip(result, 0.0, 1.0)
