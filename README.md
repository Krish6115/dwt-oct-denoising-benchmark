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

### Additional databases (extended evaluation)

Two further public databases are used to check whether the Duke conclusions hold on larger data. Neither has an averaged reference image, so only Track B (with the original image as pseudo-reference) and Track C (CNR/ENL, no reference) are run on them. The images are not stored in this repository; download them into `extra_datasets/` (git-ignored).

| Database | Content | Images used | Source |
|---|---|---|---|
| Duke Srinivasan 2014 | 45 Spectralis volumes (15 normal, 15 AMD, 15 DME) | 585 B-scans (13 per volume, central 60 %) | https://people.duke.edu/~sf59/Srinivasan_BOE_2014_dataset.htm (research use only, no redistribution) |
| OCTDL | 2,064 Optovue images (7 classes) | 820 (one random image per patient, seed 42) | https://zenodo.org/records/10839556 (CC BY 4.0) |

Expected layout after download and extraction:

```
extra_datasets/srinivasan2014/extracted/Publication_Dataset/<AMD|DME|NORMAL><n>/TIFFs/8bitTIFFs/*.tif
extra_datasets/octdl/extracted/OCTDL/<class>/*.jpg
extra_datasets/octdl/OCTDL_labels.csv
```

## Methodology

### Two Experimental Tracks

**Track A — Real OCT Denoising**
Uses the native raw/test OCT image as input and the averaged image as the high-SNR reference for evaluation.

**Track B — Synthetic Noise Experiments**
Applies controlled synthetic noise to the averaged reference, denoises, and evaluates against the original clean reference.

**Track B on the additional databases (pseudo-reference)**
The image itself is the reference, so the metrics measure removal of the added noise, not of the real speckle already in the image.

**Track C — Native noise, no reference (additional databases only)**
The image is denoised as it is and only CNR and ENL are measured, on the default heuristic regions of `src/roi_tools.py`. These values mainly reflect smoothing and do not rank methods by image quality.

Aggregation everywhere: average inside each group first (Duke: dataset, Srinivasan: volume, OCTDL: patient), then mean and sample SD (ddof = 1) across groups.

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
├── scripts/
│   ├── generate_*_figure*.py         # Methodology figures (dataset pair, noise models, thresholding, ROI)
│   ├── make_extra_dataset_manifests.py # Reproducible image sampling for the two extra databases
│   ├── run_extra_datasets.py         # Track B / Track C sweep on the extra databases
│   └── extra_results.py              # Tables and figures of the extended evaluation
│
├── configs/extra_dataset_manifests/  # Lists of the sampled images (filenames only)
│
├── results/
│   ├── dataset_inventory.csv         # Machine-readable dataset inventory
│   ├── demo/                         # Single-pair demo outputs
│   ├── tables/                       # Experiment result CSVs (large raw CSVs are git-ignored)
│   ├── figures/                      # Saved visualizations
│   ├── paper/tables, paper/figures   # Every table and graph of the paper (src/paper_results.py, scripts/extra_results.py)
│   └── extra_datasets/               # Raw per-image results of the extra databases (git-ignored, regenerable)
│
├── report_workspace/                 # Paper sources (paper_with_results/), report draft, analysis scripts A01-A09
├── extra_datasets/                   # Downloaded extra databases (git-ignored)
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

# Paper tables and graphs for the Duke database (needs the Track A/B CSVs in results/tables/)
py -3 src/paper_results.py
```

Extended evaluation on the two additional databases (after downloading them into `extra_datasets/`):

```bash
# 1. sampling manifests (585 Srinivasan B-scans, 820 OCTDL images, plus 150-image subsets)
py -3 scripts/make_extra_dataset_manifests.py

# 2. sym8 on all images, db8 on all images, all six families on the 150-image subsets
py -3 scripts/run_extra_datasets.py --dataset srinivasan2014 --wavelets sym8
py -3 scripts/run_extra_datasets.py --dataset srinivasan2014 --wavelets db8 --tag _db8_all
py -3 scripts/run_extra_datasets.py --dataset srinivasan2014 --manifest _sub150 --tag _sub150_6wavelets
# (repeat the three commands with --dataset octdl)

# 3. keep the sym8 files separate from the other runs, then aggregate and plot
mkdir results/extra_datasets/sym8_all_images
move results/extra_datasets/srinivasan2014_results.csv results/extra_datasets/sym8_all_images/
move results/extra_datasets/octdl_results.csv results/extra_datasets/sym8_all_images/
py -3 scripts/extra_results.py
```

The runner appends one image at a time and skips finished images when it is started again. The full 144-configuration grid on all 1,405 images was not run (estimated 22 hours on the development laptop), which is why two families are run on all images and six on the subsets.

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

> **Note**: Findings below are from experiments run with this code. All paper numbers are produced by `src/paper_results.py` (Duke) and `scripts/extra_results.py` (extra databases).

### Duke 2012, Track A (mean over 17 datasets)

| Method | PSNR (dB) | SSIM |
|---|---|---|
| Noisy input | 17.74 | 0.081 |
| Gaussian filter, sigma = 2 (best baseline) | 26.91 | 0.603 |
| DWT sym8 / level 4 / soft / SureShrink (best fixed) | 27.33 | 0.662 |
| DWT db4 / level 3 / soft / BayesShrink | 25.35 | 0.444 |

The gain of the best fixed DWT configuration over the best baseline is 0.42 dB. The configuration was chosen using the reference. The decomposition level has the largest effect (about 21.8 dB at level 1 to 26.0 dB at level 4); the six wavelet families differ by 0.06 dB or less.

### Extended evaluation (Track B on all three databases)

- Per noise type, the wavelet method is higher than the best baseline filter for Gaussian and Poisson noise, and the Gaussian or median filter is higher for speckle and salt-and-pepper noise, on all three databases.
- db8 is slightly ahead of sym8 on all three databases (mean PSNR difference 0.12 to 0.21 dB, mostly from salt-and-pepper noise); Haar is the weakest family.
- On the new databases the PSNR is almost independent of the decomposition level, unlike on the Duke raw images.
- Limits: no averaged reference on the new databases, configurations chosen with the reference, six-family comparison on 150-image subsets only.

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
3. Differences between wavelet families are small compared with the spread across images; the family ranking differs between Track A and Track B
4. Real OCT speckle and synthetic noise have fundamentally different statistical properties
5. All preprocessing transformations are explicitly recorded and documented

## License

Dataset (Duke 2012): COPYRIGHT 2012, DUKE UNIVERSITY AND HUNAN UNIVERSITY
Dataset (Srinivasan 2014): research and educational use only, redistribution prohibited (see the Duke page above)
Dataset (OCTDL): CC BY 4.0
Code: Academic use only — contact the dataset authors for commercial licensing
