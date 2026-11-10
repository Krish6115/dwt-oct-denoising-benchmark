"""
generate_dataset_pair_figure.py — Generate publication-quality Dataset Pair figure.

Generates:
    figures/dataset_pair.png

Description:
    Shows a representative real OCT B-scan pair from the Duke MSBTD Dataset (Dataset 1):
    (a) Raw / Test OCT (single noisy B-scan acquisition)
    (b) Averaged Reference (high-SNR reference acquired from repeated B-scan registration/averaging).

Usage:
    python scripts/generate_dataset_pair_figure.py
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


def generate_dataset_pair_figure(
    raw_path: str = "Sparsity_SDOCT_DATASET_2012/1/1_Raw Image.tif",
    ref_path: str = "Sparsity_SDOCT_DATASET_2012/1/1_Averaged Image.tif",
    output_path: str = "figures/dataset_pair.png",
) -> None:
    """Generate and save publication figure for raw/reference OCT pair."""
    # Ensure output directory exists
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    # Load authentic Duke MSBTD images
    raw_img = np.array(Image.open(raw_path).convert("L"))
    ref_img = np.array(Image.open(ref_path).convert("L"))

    # Create publication-ready 1x2 panel
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), dpi=300)

    axes[0].imshow(raw_img, cmap="gray", vmin=0, vmax=255, aspect="auto")
    axes[0].set_title("(a) Raw / Test OCT (Single B-scan)", fontsize=11, pad=8)
    axes[0].axis("off")

    axes[1].imshow(ref_img, cmap="gray", vmin=0, vmax=255, aspect="auto")
    axes[1].set_title("(b) Averaged Reference (High-SNR Ground Truth)", fontsize=11, pad=8)
    axes[1].axis("off")

    plt.tight_layout()
    fig.savefig(str(out_file), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Generated {out_file} (Dimensions: {raw_img.shape[1]}x{raw_img.shape[0]})")


if __name__ == "__main__":
    generate_dataset_pair_figure()
