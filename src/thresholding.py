"""
thresholding.py — Wavelet coefficient thresholding strategies.

Implements three threshold computation strategies and two application modes
for wavelet-based image denoising.

Threshold Strategies
--------------------
1. **VisuShrink** (Universal Threshold):
   ``t = sigma * sqrt(2 * log(N))``
   where sigma is the noise standard deviation and N is the number of
   coefficients.  Conservative — tends to over-smooth.

2. **SureShrink** (Stein's Unbiased Risk Estimate):
   Minimizes SURE over a range of thresholds.  Adapts to the subband
   content.  Falls back to VisuShrink when the subband is very sparse.

3. **BayesShrink** (Bayesian Adaptive):
   ``t = sigma_noise^2 / sigma_signal``
   per subband, where ``sigma_signal = sqrt(max(sigma_subband^2 - sigma_noise^2, 0))``.
   Adapts the threshold to each subband independently.

Threshold Modes
---------------
- **Hard**: ``x if |x| >= t else 0``
- **Soft**: ``sign(x) * max(|x| - t, 0)``

Noise Estimation
----------------
Noise standard deviation is estimated from the finest-level diagonal
(HH) detail coefficients using the Median Absolute Deviation (MAD)::

    sigma = median(|HH_coefficients|) / 0.6745

This is a robust estimator that is standard in wavelet denoising literature.
"""

from __future__ import annotations

from typing import Literal, Tuple

import numpy as np


# ==============================================================================
# Noise estimation
# ==============================================================================

def estimate_noise_sigma(detail_coeffs: np.ndarray) -> float:
    """
    Estimate noise standard deviation via MAD of detail coefficients.

    Uses the robust Median Absolute Deviation estimator::

        sigma = median(|coefficients|) / 0.6745

    Parameters
    ----------
    detail_coeffs : np.ndarray
        Wavelet detail coefficients (typically the finest-level HH subband).

    Returns
    -------
    float
        Estimated noise standard deviation.

    Notes
    -----
    The constant 0.6745 is the 75th percentile of the standard normal
    distribution, which makes this estimator consistent for Gaussian noise.
    """
    abs_coeffs = np.abs(detail_coeffs.ravel())
    if len(abs_coeffs) == 0:
        return 0.0
    return float(np.median(abs_coeffs) / 0.6745)


# ==============================================================================
# Threshold computation strategies
# ==============================================================================

def compute_visu_threshold(
    sigma: float,
    n_coeffs: int,
) -> float:
    """
    Compute the VisuShrink (universal) threshold.

    Formula::

        t = sigma * sqrt(2 * log(N))

    Parameters
    ----------
    sigma : float
        Estimated noise standard deviation.
    n_coeffs : int
        Total number of wavelet coefficients (typically image size).

    Returns
    -------
    float
        Universal threshold value.

    References
    ----------
    Donoho, D.L. and Johnstone, I.M. (1994). "Ideal spatial adaptation
    by wavelet shrinkage." Biometrika, 81(3), 425-455.
    """
    if n_coeffs <= 1:
        return 0.0
    return sigma * np.sqrt(2.0 * np.log(n_coeffs))


def compute_sure_threshold(
    coeffs: np.ndarray,
    sigma: float,
) -> float:
    """
    Compute the SureShrink threshold for a single subband.

    Minimizes Stein's Unbiased Risk Estimate (SURE) over candidate
    thresholds.  Falls back to VisuShrink if the subband appears
    very sparse (heuristic check).

    Parameters
    ----------
    coeffs : np.ndarray
        Wavelet coefficients of one subband (flattened internally).
    sigma : float
        Estimated noise standard deviation.

    Returns
    -------
    float
        Optimal threshold for this subband.

    References
    ----------
    Donoho, D.L. and Johnstone, I.M. (1995). "Adapting to unknown
    smoothness via wavelet shrinkage." JASA, 90(432), 1200-1224.
    """
    c = np.sort(np.abs(coeffs.ravel()))
    n = len(c)
    if n == 0 or sigma <= 0:
        return 0.0

    sigma2 = sigma ** 2

    # Sparsity check — if very sparse, use universal threshold
    # Heuristic from Donoho & Johnstone (1995)
    s2 = np.sum(c ** 2)
    sparsity_criterion = (s2 - n) / n
    universal_t = compute_visu_threshold(sigma, n)
    if sparsity_criterion <= (np.sqrt(np.log(n)) / n) ** 2 * n:
        # Sparse regime — VisuShrink is near-optimal
        return min(universal_t, c[-1] if len(c) > 0 else universal_t)

    # Compute SURE risk for each candidate threshold
    c2 = c ** 2
    cumsum_c2 = np.cumsum(c2)
    # SURE(t) = n*sigma^2 + sum(min(c_i^2, t^2)) - 2*sigma^2 * #{i : |c_i| <= t}
    # For threshold = c[k], #{i : |c_i| <= t} = k+1
    # sum(min(c_i^2, t^2)) = cumsum_c2[k] + (n - k - 1) * c2[k]
    risks = np.zeros(n)
    for k in range(n):
        t2 = c2[k]
        sum_min = cumsum_c2[k] + (n - k - 1) * t2
        risks[k] = n * sigma2 + sum_min - 2.0 * sigma2 * (k + 1)

    best_idx = np.argmin(risks)
    sure_t = c[best_idx]

    # Use min of SURE threshold and universal threshold
    return min(sure_t, universal_t)


def compute_bayes_threshold(
    coeffs: np.ndarray,
    sigma: float,
) -> float:
    """
    Compute the BayesShrink threshold for a single subband.

    Formula::

        sigma_signal = sqrt(max(sigma_subband^2 - sigma_noise^2, 0))
        t = sigma_noise^2 / sigma_signal

    If the estimated signal variance is zero (noise-dominated subband),
    all coefficients are thresholded out (threshold = max(|coefficients|)).

    Parameters
    ----------
    coeffs : np.ndarray
        Wavelet coefficients of one subband.
    sigma : float
        Estimated noise standard deviation.

    Returns
    -------
    float
        Bayesian adaptive threshold for this subband.

    References
    ----------
    Chang, S.G., Yu, B. and Vetterli, M. (2000). "Adaptive wavelet
    thresholding for image denoising and compression." IEEE Trans.
    Image Processing, 9(9), 1532-1546.
    """
    c = coeffs.ravel()
    n = len(c)
    if n == 0 or sigma <= 0:
        return 0.0

    sigma_noise_sq = sigma ** 2

    # Subband variance (includes both signal and noise)
    sigma_subband_sq = np.mean(c ** 2)

    # Estimate signal variance
    sigma_signal_sq = max(sigma_subband_sq - sigma_noise_sq, 0.0)

    if sigma_signal_sq <= 0.0:
        # Noise-dominated: threshold out everything
        return float(np.max(np.abs(c))) if n > 0 else 0.0

    sigma_signal = np.sqrt(sigma_signal_sq)
    return sigma_noise_sq / sigma_signal


# ==============================================================================
# Threshold application
# ==============================================================================

def apply_hard_threshold(coeffs: np.ndarray, threshold: float) -> np.ndarray:
    """
    Apply hard thresholding: keep coefficients with |x| >= t, zero others.

    Parameters
    ----------
    coeffs : np.ndarray
        Wavelet coefficients.
    threshold : float
        Threshold value.

    Returns
    -------
    np.ndarray
        Thresholded coefficients (same shape).
    """
    result = coeffs.copy()
    result[np.abs(result) < threshold] = 0.0
    return result


def apply_soft_threshold(coeffs: np.ndarray, threshold: float) -> np.ndarray:
    """
    Apply soft thresholding: sign(x) * max(|x| - t, 0).

    Parameters
    ----------
    coeffs : np.ndarray
        Wavelet coefficients.
    threshold : float
        Threshold value.

    Returns
    -------
    np.ndarray
        Thresholded coefficients (same shape).
    """
    return np.sign(coeffs) * np.maximum(np.abs(coeffs) - threshold, 0.0)


# ==============================================================================
# Unified interface
# ==============================================================================

THRESHOLD_STRATEGIES = {
    "visu": compute_visu_threshold,
    "sure": compute_sure_threshold,
    "bayes": compute_bayes_threshold,
}

THRESHOLD_MODES = {
    "hard": apply_hard_threshold,
    "soft": apply_soft_threshold,
}


def threshold_detail_coefficients(
    detail_coeffs: Tuple[np.ndarray, np.ndarray, np.ndarray],
    sigma: float,
    n_total: int,
    strategy: str = "visu",
    mode: str = "soft",
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Threshold a tuple of detail coefficients (LH, HL, HH) from one DWT level.

    Parameters
    ----------
    detail_coeffs : tuple of np.ndarray
        (cH, cV, cD) — horizontal, vertical, diagonal detail coefficients.
    sigma : float
        Estimated noise standard deviation.
    n_total : int
        Total number of image pixels (used by VisuShrink).
    strategy : str
        Threshold strategy: ``'visu'``, ``'sure'``, or ``'bayes'``.
    mode : str
        Threshold mode: ``'hard'`` or ``'soft'``.

    Returns
    -------
    tuple of np.ndarray
        Thresholded (cH, cV, cD).

    Raises
    ------
    ValueError
        If strategy or mode is not recognized.
    """
    if strategy not in THRESHOLD_STRATEGIES:
        raise ValueError(
            f"Unknown strategy '{strategy}'. Available: {list(THRESHOLD_STRATEGIES.keys())}"
        )
    if mode not in THRESHOLD_MODES:
        raise ValueError(
            f"Unknown mode '{mode}'. Available: {list(THRESHOLD_MODES.keys())}"
        )

    apply_fn = THRESHOLD_MODES[mode]
    result = []

    for subband in detail_coeffs:
        # Compute threshold for this subband
        if strategy == "visu":
            t = compute_visu_threshold(sigma, n_total)
        elif strategy == "sure":
            t = compute_sure_threshold(subband, sigma)
        elif strategy == "bayes":
            t = compute_bayes_threshold(subband, sigma)
        else:
            t = 0.0

        result.append(apply_fn(subband, t))

    return tuple(result)
