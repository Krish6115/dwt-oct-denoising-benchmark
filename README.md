# OCT Image Noise Modelling and Wavelet-Based Denoising

## Project Objective

This project implements a Python-based Computer Vision pipeline for studying noise characteristics in Optical Coherence Tomography (OCT) images and evaluating wavelet-based denoising techniques.  The work uses the Duke MSBTD SDOCT Dataset (2012) and explores the effectiveness of 2-D Discrete Wavelet Transform (DWT) denoising across multiple wavelet families, decomposition levels, thresholding strategies, and noise models.

## Dataset

**Source**: Duke MSBTD SDOCT Dataset (2012)
**Citation**: Fang, L., Li, S., Nie, Q., Izatt, J.A., Toth, C.A., Farsiu, S. "Sparsity Based Denoising of Spectral Domain Optical Coherence Tomography Images." *Biomedical Optics Express*, Vol. 3, Issue 5, pp. 927–942 (2012).

| Property | Value |
|---|---|
| Total datasets | 17 |
| Image format | TIFF, grayscale, uint8 |
| Dimensions | 940–990 × 508–552 px (varies) |
| Raw images | 17 (noisy OCT B-scans) |
| Averaged references | 17 (high-SNR pseudo-ground-truth) |
| MSBTD results (.mat) | 17 (original method outputs) |

> **Note**: The averaged images are high-SNR references, not perfectly noise-free ground truth.

## Methodology

### Two Experimental Tracks

**Track A — Real OCT Denoising**
Uses the native raw/test OCT image as input and the averaged image as the high-SNR reference for evaluation.

**Track B — Synthetic Noise Experiments**
Applies controlled synthetic noise to the averaged reference, denoises, and evaluates against the original clean reference.

### Wavelet Denoising Framework

| Component | Options |
|---|---|
| Wavelet families | Haar, db2, db4, db8, sym4, sym8 |
| Decomposition levels | 1, 2, 3, 4 |
| Threshold modes | Hard, Soft |
| Threshold strategies | VisuShrink, SureShrink, BayesShrink |
| Homomorphic pipeline | Optional log/exp transform for OCT speckle |

### Noise Models (Track B)

| Noise Type | Model | Parameters |
|---|---|---|
| Gaussian | Additive: y = x + N(0,σ) | σ ∈ {0.01, 0.03, 0.05, 0.10} |
| Speckle | Multiplicative: y = x(1 + N(0,√v)) | v ∈ {0.01, 0.03, 0.05, 0.10} |
| Poisson | Shot noise | peak ∈ {1, 10, 100, 1000} |
| Salt-and-pepper | Impulse noise | amount ∈ {0.01, 0.03, 0.05, 0.10} |

### Baseline Methods

- Gaussian filter (σ = 1.0, 2.0)
- Median filter (3×3, 5×5)

### Evaluation Metrics

| Metric | Description |
|---|---|
| MSE | Mean Squared Error |
| PSNR | Peak Signal-to-Noise Ratio (dB) |
| SSIM | Structural Similarity Index |
| CNR | Contrast-to-Noise Ratio |
| ENL | Equivalent Number of Looks |
| Edge preservation | Sobel gradient correlation |

## Project Structure

```
Computer Vision/
├── Sparsity_SDOCT_DATASET_2012/     # Original dataset (READ-ONLY)
├── P_code_Final_Code for publication/ # Original MSBTD software (READ-ONLY)
│
├── src/
│   ├── dataset_loader.py             # Dataset discovery and image loading
│   ├── dataset_inspection.py         # Dataset inventory generation
│   ├── preprocessing.py              # Normalization, log/exp transforms
│   ├── noise_models.py               # Synthetic noise generation
│   ├── wavelet_denoising.py          # Core DWT denoising engine
│   ├── thresholding.py               # VisuShrink, SureShrink, BayesShrink
│   ├── metrics.py                    # MSE, PSNR, SSIM, CNR, ENL
│   ├── baselines.py                  # Gaussian/median filter baselines
│   ├── visualization.py              # Publication-quality figure generation
│   ├── roi_tools.py                  # Region of Interest management
│   ├── experiment_runner.py          # Batch experiment orchestration
│   └── utils.py                      # Shared utilities
│
├── configs/
│   ├── experiment_config.yaml        # Full experiment configuration
│   └── validation_config.yaml        # Reduced config for validation
│
├── results/
│   ├── dataset_inventory.csv         # Machine-readable dataset inventory
│   ├── demo/                         # Single-pair demo outputs
│   ├── tables/                       # Experiment result CSVs
│   └── figures/                      # Saved visualizations
│
├── main.py                           # CLI entry point
├── requirements.txt                  # Python dependencies
└── README.md                         # This file
```

## Reproducibility

### Prerequisites

- Python 3.10+
- Dependencies listed in `requirements.txt`

### Installation

```bash
pip install -r requirements.txt
```

### Running Experiments

```bash
# Generate dataset inventory
py -3 main.py --inspect

# Run single-pair demo pipeline
py -3 main.py --single

# Run Track A (real OCT denoising) — all 17 datasets
py -3 main.py --track-a

# Run Track B (synthetic noise experiments)
py -3 main.py --track-b

# Run everything
py -3 main.py --full

# Generate summary tables
py -3 main.py --summary

# Use a custom configuration
py -3 main.py --track-a --config configs/validation_config.yaml
```

### Configuration

Experiments are configured via YAML files in `configs/`.  Key parameters:

- `dataset.subset`: Restrict to specific dataset IDs (null = all)
- `wavelets`, `levels`, `threshold_modes`, `threshold_strategies`: Parameter grid
- `track_a.homomorphic_modes`: Whether to test homomorphic pipeline
- `track_b.noise_models`: Synthetic noise types and severity levels
- `seed`: Random seed for reproducibility (default: 42)

### Random Seeds

All synthetic noise experiments use a fixed random seed (default: 42) for reproducibility.

## Current Findings

> **Note**: Findings below are from actual experiments run on the Duke dataset and will be updated as additional experiments are completed.

### Single-Pair Demo (Dataset 1)

| Method | PSNR (dB) | SSIM | CNR | ENL |
|---|---|---|---|---|
| Wavelet (db4, L3, soft, BayesShrink) | 25.87 | 0.477 | 0.570 | 29.20 |
| Original MSBTD result | 20.43 | 0.535 | 0.573 | 39.59 |

### Observations

- The wavelet method achieves higher PSNR (noise suppression) but the MSBTD method shows better SSIM (structural preservation) and ENL (speckle suppression)
- This is a common trade-off: aggressive noise removal can improve PSNR at the cost of structural detail
- Results should not be interpreted as one method being universally "better" — different metrics capture different quality aspects
- Full cross-dataset and cross-configuration results will be populated after completing the full experiment sweep

## MSBTD Comparison Notes

- The original MSBTD `.mat` files contain full-resolution denoised images (variable name: `DA`)
- The `.tif` MSBTD results are cropped to the retinal region (280 px height) and are not suitable for full-image comparison
- The `.p` files are obfuscated MATLAB P-code and cannot be re-executed without the original MATLAB environment
- Our comparison loads the pre-computed MSBTD results and evaluates them against the same averaged reference — we do NOT claim to have reproduced the MSBTD algorithm

## Scientific Caveats

1. The averaged OCT image is a high-SNR reference, not a perfectly noise-free ground truth
2. PSNR/SSIM alone do not prove clinical quality
3. No claims about "best" wavelet are made before experiments are complete
4. Real OCT speckle and synthetic noise have fundamentally different statistical properties
5. All preprocessing transformations are explicitly recorded and documented

## License

Dataset: COPYRIGHT 2012, DUKE UNIVERSITY AND HUNAN UNIVERSITY
Code: Academic use only — contact the dataset authors for commercial licensing
