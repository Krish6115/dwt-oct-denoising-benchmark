"""
metrics.py — Quantitative evaluation metrics for image denoising.

Primary metrics:
    - MSE  (Mean Squared Error)
    - PSNR (Peak Signal-to-Noise Ratio)
    - SSIM (Structural Similarity Index)

OCT-oriented metrics:
    - CNR  (Contrast-to-Noise Ratio)
    - ENL  (Equivalent Number of Looks)

Additional:
    - Edge preservation index (Sobel correlation)
    - Residual / difference image

All metrics require reference and test images to have:
    - Identical dimensions
    - Compatible intensity ranges

No silent rescaling or cropping is performed.
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple

import numpy as np
from scipy.ndimage import sobel
from skimage.metrics import (
    mean_squared_error as _skimage_mse,
    peak_signal_noise_ratio as _skimage_psnr,
    structural_similarity as _skimage_ssim,
)

from src.preprocessing import validate_image
from src.roi_tools import ROI, get_default_rois


# ==============================================================================
# Dimension validation
# ==============================================================================

def _validate_pair(
    reference: np.ndarray,
    test: np.ndarray,
    ref_name: str = "reference",
    test_name: str = "test",
) -> None:
    """
    Validate that two images have identical dimensions.

    Raises
    ------
    ValueError
        If shapes differ.
    """
    validate_image(reference, ref_name)
    validate_image(test, test_name)
    if reference.shape != test.shape:
        raise ValueError(
            f"Dimension mismatch: {ref_name} shape {reference.shape} "
            f"!= {test_name} shape {test.shape}. "
            f"Cannot compute metrics on mismatched images."
        )


# ==============================================================================
# Primary metrics
# ==============================================================================

def compute_mse(reference: np.ndarray, test: np.ndarray) -> float:
    """
    Compute Mean Squared Error.

    Formula::

        MSE = (1/N) * sum((reference - test)^2)

    Parameters
    ----------
    reference : np.ndarray
        Reference (ground truth / high-SNR) image.
    test : np.ndarray
        Test (denoised / noisy) image.

    Returns
    -------
    float
        MSE value.  Lower is better.  MSE = 0 means identical images.
    """
    _validate_pair(reference, test)
    return float(np.mean((reference.astype(np.float64) - test.astype(np.float64)) ** 2))


def compute_psnr(
    reference: np.ndarray,
    test: np.ndarray,
    data_range: Optional[float] = None,
) -> float:
    """
    Compute Peak Signal-to-Noise Ratio.

    Formula::

        PSNR = 10 * log10(data_range^2 / MSE)

    Parameters
    ----------
    reference : np.ndarray
        Reference image.
    test : np.ndarray
        Test image.
    data_range : float, optional
        Dynamic range of the images.  If None, inferred as:
        - 255.0 for uint8 images
        - 1.0 for float images

    Returns
    -------
    float
        PSNR in dB.  Higher is better.  Returns inf if MSE = 0.

    Notes
    -----
    The data_range parameter is critical for correct PSNR computation.
    For float images normalized to [0, 1], data_range = 1.0.
    For uint8 images in [0, 255], data_range = 255.0.
    """
    _validate_pair(reference, test)
    if data_range is None:
        if np.issubdtype(reference.dtype, np.integer):
            data_range = 255.0
        else:
            data_range = 1.0
    mse = compute_mse(reference, test)
    if mse == 0:
        return float("inf")
    return float(10.0 * np.log10(data_range ** 2 / mse))


def compute_ssim(
    reference: np.ndarray,
    test: np.ndarray,
    data_range: Optional[float] = None,
) -> float:
    """
    Compute Structural Similarity Index (SSIM).

    Uses the scikit-image implementation (Wang et al., 2004).

    Parameters
    ----------
    reference : np.ndarray
        Reference image.
    test : np.ndarray
        Test image.
    data_range : float, optional
        Dynamic range.  Inferred if not provided.

    Returns
    -------
    float
        SSIM value in [-1, 1].  Higher is better.  SSIM = 1 means
        identical images.
    """
    _validate_pair(reference, test)
    if data_range is None:
        if np.issubdtype(reference.dtype, np.integer):
            data_range = 255.0
        else:
            data_range = 1.0
    return float(_skimage_ssim(reference, test, data_range=data_range))


# ==============================================================================
# OCT-oriented metrics
# ==============================================================================

def compute_cnr(
    image: np.ndarray,
    signal_roi: ROI,
    background_roi: ROI,
) -> float:
    """
    Compute Contrast-to-Noise Ratio.

    Formula::

        CNR = |mean(signal_ROI) - mean(background_ROI)| /
              sqrt(var(signal_ROI) + var(background_ROI))

    Parameters
    ----------
    image : np.ndarray
        Image to evaluate.
    signal_roi : ROI
        Region containing the signal of interest (e.g., retinal layers).
    background_roi : ROI
        Region containing background (e.g., vitreous).

    Returns
    -------
    float
        CNR value.  Higher is better.

    Notes
    -----
    CNR measures the ability to distinguish signal from background.
    It is sensitive to ROI placement.  The ROIs used should be
    documented for reproducibility.
    """
    validate_image(image, "compute_cnr input")
    sig = signal_roi.extract(image).astype(np.float64)
    bg = background_roi.extract(image).astype(np.float64)

    mu_sig = np.mean(sig)
    mu_bg = np.mean(bg)
    var_sig = np.var(sig)
    var_bg = np.var(bg)

    denominator = np.sqrt(var_sig + var_bg)
    if denominator == 0:
        return 0.0
    return float(np.abs(mu_sig - mu_bg) / denominator)


def compute_enl(
    image: np.ndarray,
    roi: ROI,
) -> float:
    """
    Compute Equivalent Number of Looks.

    Formula::

        ENL = mean(ROI)^2 / var(ROI)

    Parameters
    ----------
    image : np.ndarray
        Image to evaluate.
    roi : ROI
        Homogeneous region for ENL estimation.

    Returns
    -------
    float
        ENL value.  Higher is better (indicates less speckle).

    Notes
    -----
    ENL is meaningful in homogeneous regions.  For truly speckle-free
    images, ENL → ∞.  A higher ENL indicates better speckle suppression.
    """
    validate_image(image, "compute_enl input")
    region = roi.extract(image).astype(np.float64)
    mu = np.mean(region)
    var = np.var(region)
    if var == 0:
        return float("inf")
    return float(mu ** 2 / var)


# ==============================================================================
# Edge preservation
# ==============================================================================

def compute_edge_preservation(
    reference: np.ndarray,
    denoised: np.ndarray,
) -> float:
    """
    Compute edge preservation index via Sobel gradient correlation.

    Measures how well edges are preserved after denoising by computing
    the Pearson correlation between Sobel gradient magnitudes of the
    reference and denoised images.

    Parameters
    ----------
    reference : np.ndarray
        Reference image.
    denoised : np.ndarray
        Denoised image.

    Returns
    -------
    float
        Correlation coefficient in [-1, 1].  Values near 1 indicate
        good edge preservation.
    """
    _validate_pair(reference, denoised)

    ref_f = reference.astype(np.float64)
    den_f = denoised.astype(np.float64)

    # Sobel gradient magnitude
    ref_grad = np.sqrt(sobel(ref_f, axis=0) ** 2 + sobel(ref_f, axis=1) ** 2)
    den_grad = np.sqrt(sobel(den_f, axis=0) ** 2 + sobel(den_f, axis=1) ** 2)

    # Pearson correlation
    ref_flat = ref_grad.ravel()
    den_flat = den_grad.ravel()

    ref_mean = np.mean(ref_flat)
    den_mean = np.mean(den_flat)

    numerator = np.sum((ref_flat - ref_mean) * (den_flat - den_mean))
    denominator = np.sqrt(
        np.sum((ref_flat - ref_mean) ** 2) * np.sum((den_flat - den_mean) ** 2)
    )

    if denominator == 0:
        return 0.0
    return float(numerator / denominator)


# ==============================================================================
# Residual image
# ==============================================================================

def compute_residual(
    reference: np.ndarray,
    denoised: np.ndarray,
) -> np.ndarray:
    """
    Compute the residual (difference) image.

    Formula::

        residual = reference - denoised

    Parameters
    ----------
    reference : np.ndarray
        Reference image.
    denoised : np.ndarray
        Denoised image.

    Returns
    -------
    np.ndarray
        Residual image (float64).  Positive values = reference brighter,
        negative values = denoised brighter.
    """
    _validate_pair(reference, denoised)
    return reference.astype(np.float64) - denoised.astype(np.float64)


# ==============================================================================
# Unified evaluation
# ==============================================================================

def evaluate_all(
    reference: np.ndarray,
    denoised: np.ndarray,
    data_range: Optional[float] = None,
    signal_roi: Optional[ROI] = None,
    background_roi: Optional[ROI] = None,
) -> Dict[str, float]:
    """
    Compute all available metrics.

    Parameters
    ----------
    reference : np.ndarray
        Reference image.
    denoised : np.ndarray
        Denoised image.
    data_range : float, optional
        Dynamic range for PSNR/SSIM.
    signal_roi : ROI, optional
        Signal ROI for CNR/ENL.  If None, uses default ROIs.
    background_roi : ROI, optional
        Background ROI for CNR.  If None, uses default ROIs.

    Returns
    -------
    dict
        Mapping metric name → value.
    """
    _validate_pair(reference, denoised)

    results = {
        "MSE": compute_mse(reference, denoised),
        "PSNR": compute_psnr(reference, denoised, data_range=data_range),
        "SSIM": compute_ssim(reference, denoised, data_range=data_range),
        "edge_preservation": compute_edge_preservation(reference, denoised),
    }

    # CNR and ENL (with ROIs)
    if signal_roi is None or background_roi is None:
        default_rois = get_default_rois(reference.shape)
        if signal_roi is None:
            signal_roi = default_rois.get("signal")
        if background_roi is None:
            background_roi = default_rois.get("background")

    if signal_roi is not None and background_roi is not None:
        try:
            results["CNR"] = compute_cnr(denoised, signal_roi, background_roi)
            results["ENL"] = compute_enl(denoised, signal_roi)
        except ValueError as e:
            results["CNR"] = float("nan")
            results["ENL"] = float("nan")

    return results
