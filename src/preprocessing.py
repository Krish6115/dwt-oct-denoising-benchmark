"""
preprocessing.py — Image preprocessing transformations for OCT denoising.

All transformations are explicitly documented and operate on copies of the
input data (never in-place on the source array).

Transformations provided
------------------------
- ``normalize_to_float``: uint8 → float64 [0, 1]
- ``float_to_uint8``: float64 → uint8 with safe clipping
- ``log_transform``: Logarithmic transform for homomorphic filtering
- ``exp_transform``: Inverse of log transform with overflow protection
- ``validate_image``: Input validation helper

Numerical stability
-------------------
- ``log_transform`` uses a configurable epsilon to avoid ``log(0)``.
- ``exp_transform`` clips the input before exponentiation to prevent overflow.
- Both functions document the exact epsilon and clip values used.
"""

from __future__ import annotations

import numpy as np


def validate_image(img: np.ndarray, name: str = "image") -> None:
    """
    Validate that an image is a 2-D numeric array.

    Parameters
    ----------
    img : np.ndarray
        Image to validate.
    name : str
        Descriptive name for error messages.

    Raises
    ------
    TypeError
        If *img* is not a NumPy array.
    ValueError
        If *img* is not 2-D.
    """
    if not isinstance(img, np.ndarray):
        raise TypeError(f"{name} must be a numpy.ndarray, got {type(img).__name__}")
    if img.ndim != 2:
        raise ValueError(f"{name} must be 2-D, got shape {img.shape}")


def normalize_to_float(img: np.ndarray) -> np.ndarray:
    """
    Convert a uint8 image to float64 in [0, 1].

    Parameters
    ----------
    img : np.ndarray
        Input image with dtype uint8.

    Returns
    -------
    np.ndarray
        Float64 image in [0.0, 1.0].

    Notes
    -----
    Division by 255.0 maps 0 → 0.0 and 255 → 1.0.
    If the input is already float, it is returned as-is (with a copy).
    """
    validate_image(img, "normalize_to_float input")
    if np.issubdtype(img.dtype, np.floating):
        return img.copy()
    return img.astype(np.float64) / 255.0


def float_to_uint8(img: np.ndarray) -> np.ndarray:
    """
    Convert a float64 [0, 1] image to uint8.

    Parameters
    ----------
    img : np.ndarray
        Float image. Values outside [0, 1] are clipped.

    Returns
    -------
    np.ndarray
        uint8 image in [0, 255].

    Notes
    -----
    Clipping is applied before conversion to prevent wrap-around artifacts.
    Values are rounded to nearest integer before casting.
    """
    validate_image(img, "float_to_uint8 input")
    clipped = np.clip(img, 0.0, 1.0)
    return np.round(clipped * 255.0).astype(np.uint8)


def log_transform(img: np.ndarray, epsilon: float = 1e-7) -> np.ndarray:
    """
    Apply natural logarithm transform for homomorphic filtering.

    Used in the homomorphic OCT speckle denoising pipeline::

        linear-domain OCT → log → DWT → threshold → IDWT → exp → denoised

    Parameters
    ----------
    img : np.ndarray
        Float64 image with values ≥ 0.  Typically in [0, 1].
    epsilon : float
        Small constant added before taking the log to avoid ``log(0)``.
        Default: 1e-7.  This value is chosen to be negligibly small
        relative to typical OCT intensity values while preventing -inf.

    Returns
    -------
    np.ndarray
        Log-transformed image: ``log(img + epsilon)``.

    Notes
    -----
    - The epsilon value is documented here for reproducibility.
    - For an input in [0, 1], the output range is approximately
      [log(epsilon), log(1 + epsilon)] ≈ [-16.12, 0.0].
    """
    validate_image(img, "log_transform input")
    return np.log(img.astype(np.float64) + epsilon)


def exp_transform(img: np.ndarray, clip_max: float = 50.0) -> np.ndarray:
    """
    Apply exponential transform (inverse of log_transform).

    Parameters
    ----------
    img : np.ndarray
        Log-domain image (output of ``log_transform``).
    clip_max : float
        Maximum value allowed before exponentiation to prevent overflow.
        Default: 50.0 → exp(50) ≈ 5.18e21, safely within float64 range.
        Typical log-domain OCT values are in [-16, 0], so this clip
        only activates on anomalous outliers.

    Returns
    -------
    np.ndarray
        Exponentiated image, clipped to [0, ∞) after transform.

    Notes
    -----
    - The input is clipped to [-clip_max, +clip_max] before exponentiation.
    - After exponentiation, negative values (which should not occur) are
      clipped to 0 for safety.
    """
    validate_image(img, "exp_transform input")
    clipped = np.clip(img.astype(np.float64), -clip_max, clip_max)
    result = np.exp(clipped)
    return np.clip(result, 0.0, None)
