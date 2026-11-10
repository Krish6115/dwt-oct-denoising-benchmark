"""
noise_models.py — Synthetic noise generation for OCT denoising experiments.

Provides four noise models used in Track B (synthetic noise experiments).
Each function adds controlled noise to a clean image for quantitative
evaluation of denoising methods.

All noise generators:
    - Accept float64 images in [0, 1]
    - Accept a ``numpy.random.Generator`` for reproducibility
    - Return noisy images clipped to [0, 1]
    - Document the exact mathematical model

Noise Models
------------
1. **Gaussian** (additive):  ``y = x + N(0, sigma)``
2. **Speckle** (multiplicative): ``y = x + x * N(0, sqrt(var))``
3. **Poisson** (shot noise): ``y = Poisson(x * peak) / peak``
4. **Salt-and-pepper** (impulse): random pixels set to 0 or 1

Important
---------
These are *synthetic* noise models for controlled experiments.
They are NOT the same as real OCT speckle noise, which has different
statistical properties.  Real OCT speckle is handled separately in
Track A via the homomorphic pipeline.
"""

from __future__ import annotations

from typing import Optional

import numpy as np

from src.preprocessing import validate_image


# ==============================================================================
# Gaussian additive noise
# ==============================================================================

def add_gaussian_noise(
    img: np.ndarray,
    sigma: float = 0.05,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    """
    Add Gaussian noise to an image.

    Model::

        y = x + N(0, sigma)

    Parameters
    ----------
    img : np.ndarray
        Clean image, float64 in [0, 1].
    sigma : float
        Standard deviation of the Gaussian noise.
        Suggested values: 0.01, 0.03, 0.05, 0.10.
        A sigma of 0.05 adds noise with amplitude ≈ 5% of the full
        intensity range.
    rng : np.random.Generator, optional
        Random number generator for reproducibility.  If None, a new
        default generator is used (non-reproducible).

    Returns
    -------
    np.ndarray
        Noisy image, clipped to [0, 1].
    """
    validate_image(img, "add_gaussian_noise input")
    if sigma < 0:
        raise ValueError(f"sigma must be >= 0, got {sigma}")
    if rng is None:
        rng = np.random.default_rng()
    noise = rng.normal(0.0, sigma, size=img.shape)
    noisy = img.astype(np.float64) + noise
    return np.clip(noisy, 0.0, 1.0)


# ==============================================================================
# Speckle / multiplicative noise
# ==============================================================================

def add_speckle_noise(
    img: np.ndarray,
    variance: float = 0.05,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    """
    Add multiplicative speckle noise to an image.

    Model::

        y = x + x * N(0, sqrt(variance))

    This is equivalent to::

        y = x * (1 + N(0, sqrt(variance)))

    Parameters
    ----------
    img : np.ndarray
        Clean image, float64 in [0, 1].
    variance : float
        Variance of the multiplicative noise factor.
        Suggested values: 0.01, 0.03, 0.05, 0.10.
        Higher values produce stronger speckle.
    rng : np.random.Generator, optional
        Random number generator for reproducibility.

    Returns
    -------
    np.ndarray
        Noisy image, clipped to [0, 1].

    Notes
    -----
    This synthetic speckle model is a simplified approximation.
    Real OCT speckle arises from coherent interference and follows
    different statistics (e.g., Rayleigh or Rician distributions).
    """
    validate_image(img, "add_speckle_noise input")
    if variance < 0:
        raise ValueError(f"variance must be >= 0, got {variance}")
    if rng is None:
        rng = np.random.default_rng()
    noise = rng.normal(0.0, np.sqrt(variance), size=img.shape)
    noisy = img.astype(np.float64) * (1.0 + noise)
    return np.clip(noisy, 0.0, 1.0)


# ==============================================================================
# Poisson / shot noise
# ==============================================================================

def add_poisson_noise(
    img: np.ndarray,
    peak: float = 1.0,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    """
    Add Poisson (shot) noise to an image.

    Model::

        y = Poisson(x * peak) / peak

    Parameters
    ----------
    img : np.ndarray
        Clean image, float64 in [0, 1].
    peak : float
        Scaling factor that controls the noise level.  Higher values
        mean *less* noise (more photons).  Typical values:

        - ``peak = 1.0`` → very noisy (each pixel ≈ 0 or 1 photon)
        - ``peak = 10.0`` → moderate noise
        - ``peak = 100.0`` → mild noise
        - ``peak = 1000.0`` → very mild noise

        The interpretation is: ``peak`` is the maximum expected photon
        count.  The image is scaled to this range, Poisson-sampled, and
        scaled back.
    rng : np.random.Generator, optional
        Random number generator for reproducibility.

    Returns
    -------
    np.ndarray
        Noisy image, clipped to [0, 1].

    Notes
    -----
    Poisson noise is signal-dependent: brighter regions have higher
    absolute noise but lower relative noise.  This is physically
    meaningful for photon-counting detectors.
    """
    validate_image(img, "add_poisson_noise input")
    if peak <= 0:
        raise ValueError(f"peak must be > 0, got {peak}")
    if rng is None:
        rng = np.random.default_rng()
    scaled = img.astype(np.float64) * peak
    # Poisson sampling — each pixel drawn from Poisson(lambda = scaled_value)
    noisy = rng.poisson(lam=np.clip(scaled, 0, None)).astype(np.float64) / peak
    return np.clip(noisy, 0.0, 1.0)


# ==============================================================================
# Salt-and-pepper (impulse) noise
# ==============================================================================

def add_salt_and_pepper_noise(
    img: np.ndarray,
    amount: float = 0.05,
    salt_ratio: float = 0.5,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    """
    Add salt-and-pepper (impulse) noise to an image.

    Model:
        A fraction ``amount`` of pixels are randomly set to either
        0.0 (pepper) or 1.0 (salt).  The ``salt_ratio`` controls the
        proportion of salt vs pepper among corrupted pixels.

    Parameters
    ----------
    img : np.ndarray
        Clean image, float64 in [0, 1].
    amount : float
        Fraction of pixels to corrupt.  Suggested values: 0.01, 0.03,
        0.05, 0.10.
    salt_ratio : float
        Fraction of corrupted pixels that become salt (1.0).
        Default: 0.5 (equal salt and pepper).
    rng : np.random.Generator, optional
        Random number generator for reproducibility.

    Returns
    -------
    np.ndarray
        Noisy image with impulse noise.
    """
    validate_image(img, "add_salt_and_pepper_noise input")
    if not 0 <= amount <= 1:
        raise ValueError(f"amount must be in [0, 1], got {amount}")
    if not 0 <= salt_ratio <= 1:
        raise ValueError(f"salt_ratio must be in [0, 1], got {salt_ratio}")
    if rng is None:
        rng = np.random.default_rng()

    noisy = img.astype(np.float64).copy()
    n_pixels = img.size

    # Number of corrupted pixels
    n_corrupt = int(np.round(amount * n_pixels))

    # Random pixel indices (flat)
    corrupt_indices = rng.choice(n_pixels, size=n_corrupt, replace=False)

    # Split into salt and pepper
    n_salt = int(np.round(salt_ratio * n_corrupt))
    salt_indices = corrupt_indices[:n_salt]
    pepper_indices = corrupt_indices[n_salt:]

    # Apply in flat view
    flat = noisy.ravel()
    flat[salt_indices] = 1.0
    flat[pepper_indices] = 0.0

    return noisy


# ==============================================================================
# Convenience dispatcher
# ==============================================================================

NOISE_FUNCTIONS = {
    "gaussian": add_gaussian_noise,
    "speckle": add_speckle_noise,
    "poisson": add_poisson_noise,
    "salt_and_pepper": add_salt_and_pepper_noise,
}

# Default severity levels for each noise type
DEFAULT_LEVELS = {
    "gaussian": {"sigma": [0.01, 0.03, 0.05, 0.10]},
    "speckle": {"variance": [0.01, 0.03, 0.05, 0.10]},
    "poisson": {"peak": [1.0, 10.0, 100.0, 1000.0]},
    "salt_and_pepper": {"amount": [0.01, 0.03, 0.05, 0.10]},
}


def add_noise(
    img: np.ndarray,
    noise_type: str,
    rng: Optional[np.random.Generator] = None,
    **kwargs,
) -> np.ndarray:
    """
    Add noise using a named noise model.

    Parameters
    ----------
    img : np.ndarray
        Clean image, float64 in [0, 1].
    noise_type : str
        One of: ``'gaussian'``, ``'speckle'``, ``'poisson'``,
        ``'salt_and_pepper'``.
    rng : np.random.Generator, optional
        Random number generator.
    **kwargs
        Additional keyword arguments passed to the noise function
        (e.g., ``sigma=0.05``).

    Returns
    -------
    np.ndarray
        Noisy image.

    Raises
    ------
    ValueError
        If ``noise_type`` is not recognized.
    """
    if noise_type not in NOISE_FUNCTIONS:
        raise ValueError(
            f"Unknown noise type '{noise_type}'. "
            f"Available: {list(NOISE_FUNCTIONS.keys())}"
        )
    return NOISE_FUNCTIONS[noise_type](img, rng=rng, **kwargs)
