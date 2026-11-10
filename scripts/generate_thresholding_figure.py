"""
generate_thresholding_figure.py — Generate publication-quality Hard vs Soft Thresholding figure.

Generates:
    figures/hard_soft_thresholding.png

Description:
    Mathematical comparison of Hard Thresholding vs Soft Thresholding functions:
    (a) Hard Thresholding: eta_H(w, lambda) = w * 1(|w| >= lambda)
    (b) Soft Thresholding: eta_S(w, lambda) = sign(w) * max(|w| - lambda, 0)

Usage:
    python scripts/generate_thresholding_figure.py
"""

from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np

# Ensure project root in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.thresholding import apply_hard_threshold, apply_soft_threshold


def generate_thresholding_figure(
    output_path: str = "figures/hard_soft_thresholding.png",
    threshold_lambda: float = 1.0,
) -> None:
    """Generate and save publication figure for hard and soft thresholding functions."""
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    w = np.linspace(-3.0, 3.0, 1000)
    lam = threshold_lambda

    w_hard = apply_hard_threshold(w, lam)
    w_soft = apply_soft_threshold(w, lam)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.5, 3.8), dpi=300)

    # (a) Hard Thresholding
    ax1.plot(w, w, 'k--', alpha=0.35, linewidth=1.2, label=r'Identity ($y=w$)')
    ax1.plot(w, w_hard, color='#1f77b4', linewidth=2.2, label=r'Hard: $\eta_H(w,\lambda)$')
    ax1.axvline(x=lam, color='gray', linestyle=':', alpha=0.6)
    ax1.axvline(x=-lam, color='gray', linestyle=':', alpha=0.6)
    ax1.axhline(y=0, color='black', linewidth=0.6, alpha=0.5)
    ax1.axvline(x=0, color='black', linewidth=0.6, alpha=0.5)
    ax1.set_xticks([-3, -2, -lam, 0, lam, 2, 3])
    ax1.set_xticklabels(['-3', '-2', r'$-\lambda$', '0', r'$\lambda$', '2', '3'], fontsize=9)
    ax1.set_yticks([-3, -2, -1, 0, 1, 2, 3])
    ax1.set_yticklabels(['-3', '-2', '-1', '0', '1', '2', '3'], fontsize=9)
    ax1.set_xlabel(r'Input Wavelet Coefficient ($w$)', fontsize=10)
    ax1.set_ylabel(r'Thresholded Coefficient ($\hat{w}$)', fontsize=10)
    ax1.set_title('(a) Hard Thresholding Function', fontsize=11, fontweight='bold', pad=8)
    ax1.grid(True, linestyle='--', alpha=0.35)
    ax1.legend(loc='upper left', framealpha=0.9, fontsize=9)

    # (b) Soft Thresholding
    ax2.plot(w, w, 'k--', alpha=0.35, linewidth=1.2, label=r'Identity ($y=w$)')
    ax2.plot(w, w_soft, color='#d62728', linewidth=2.2, label=r'Soft: $\eta_S(w,\lambda)$')
    ax2.axvline(x=lam, color='gray', linestyle=':', alpha=0.6)
    ax2.axvline(x=-lam, color='gray', linestyle=':', alpha=0.6)
    ax2.axhline(y=0, color='black', linewidth=0.6, alpha=0.5)
    ax2.axvline(x=0, color='black', linewidth=0.6, alpha=0.5)
    ax2.set_xticks([-3, -2, -lam, 0, lam, 2, 3])
    ax2.set_xticklabels(['-3', '-2', r'$-\lambda$', '0', r'$\lambda$', '2', '3'], fontsize=9)
    ax2.set_yticks([-3, -2, -1, 0, 1, 2, 3])
    ax2.set_yticklabels(['-3', '-2', '-1', '0', '1', '2', '3'], fontsize=9)
    ax2.set_xlabel(r'Input Wavelet Coefficient ($w$)', fontsize=10)
    ax2.set_ylabel(r'Thresholded Coefficient ($\hat{w}$)', fontsize=10)
    ax2.set_title('(b) Soft Thresholding Function', fontsize=11, fontweight='bold', pad=8)
    ax2.grid(True, linestyle='--', alpha=0.35)
    ax2.legend(loc='upper left', framealpha=0.9, fontsize=9)

    plt.tight_layout()
    fig.savefig(str(out_file), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"Generated {out_file}")


if __name__ == "__main__":
    generate_thresholding_figure()
