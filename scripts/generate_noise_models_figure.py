"""
generate_noise_models_figure.py — Generate publication-quality Synthetic Noise Models figure.

Generates:
    figures/noise_models.png

Description:
    Demonstrates controlled synthetic noise models on a single authentic Duke OCT reference image (Dataset 1):
    (a) Clean Reference (Averaged B-scan)
    (b) Gaussian Additive Noise (sigma = 0.05)
    (c) Speckle Multiplicative Noise (variance = 0.05)
    (d) Poisson Shot Noise (peak = 10.0)
    (e) Salt-and-Pepper Impulse Noise (amount = 0.05)

Usage:
    python scripts/generate_noise_models_figure.py
"""

from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

# Ensure project root in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.noise_models import (
    add_gaussian_noise,
    add_speckle_noise,
    add_poisson_noise,
    add_salt_and_pepper_noise,
)


def generate_noise_models_figure(
    ref_path: str = "Sparsity_SDOCT_DATASET_2012/1/1_Averaged Image.tif",
    output_path: str = "figures/noise_models.png",
    seed: int = 42,
) -> None:
    """Generate and save publication figure for synthetic noise models."""
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    # Load normalized float64 reference image in [0, 1]
    ref_img = np.array(Image.open(ref_path).convert("L")).astype(np.float64) / 255.0

    # Add noise with reproducible seed
    rng = np.random.default_rng(seed)
    img_gauss = add_gaussian_noise(ref_img, sigma=0.05, rng=rng)

    rng = np.random.default_rng(seed)
    img_speckle = add_speckle_noise(ref_img, variance=0.05, rng=rng)

    rng = np.random.default_rng(seed)
    img_poisson = add_poisson_noise(ref_img, peak=10.0, rng=rng)

    rng = np.random.default_rng(seed)
    img_sp = add_salt_and_pepper_noise(ref_img, amount=0.05, rng=rng)

    # 1x5 panel layout
    fig, axes = plt.subplots(1, 5, figsize=(18, 3.6), dpi=300)

    panels = [
        (ref_img, "(a) Averaged Reference"),
        (img_gauss, r"(b) Gaussian ($\sigma = 0.05$)"),
        (img_speckle, r"(c) Speckle ($\sigma_v^2 = 0.05$)"),
        (img_poisson, r"(d) Poisson (Peak = 10.0)"),
        (img_sp, r"(e) Salt & Pepper ($p = 0.05$)"),
    ]

    for ax, (img, title) in zip(axes, panels):
        ax.imshow(img, cmap="gray", vmin=0, vmax=1, aspect="auto")
        ax.set_title(title, fontsize=10, pad=6)
        ax.axis("off")

    plt.tight_layout()
    fig.savefig(str(out_file), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Generated {out_file}")


if __name__ == "__main__":
    generate_noise_models_figure()
