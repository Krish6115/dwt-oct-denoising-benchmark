# Verified results summary

Generated programmatically from `analysis/outputs/*.csv` by `_build/tables.py`. Means are across the 17 datasets unless stated; SD is across datasets (ddof=1).

**Reading rules:** (1) 'best observed' = one row; 'fixed best' / 'mean' = across datasets. (2) Parameter combinations are not completed evaluations. (3) Synthetic-noise results are not clinical performance. (4) Reference = high-SNR averaged image (pseudo-ground-truth).

### Experiment counts: YAML vs CSV vs paper

| Item | From YAML/code | Observed / paper | Note |
|---|---|---|---|
| n_dwt_param_combinations | 144 | - |  |
| homomorphic_modes | 2 | - |  |
| n_baseline_filters | 4 | - |  |
| noise_conditions | 16 | - |  |
| trackA_dwt | 4896 | 4896 | match |
| trackA_baseline | 68 | 68 | match |
| trackA_total | 4964 | 4964 | match |
| trackB_dwt | 39168 | 39168 | match |
| trackB_baseline | 1088 | 1088 | match |
| trackB_total | 40256 | 40256 | match |
| all_total | 45220 | 45220 | match |
| paper Fig.5 'configurations/dataset' Track A | 144 (YAML) | 144 (paper figure) | paper counts 144 = 6x4x2x3 only; actual Track A has 144 x 2 homomorphic modes = 288 DWT runs + 4 baseline runs per dataset (=292) |
| paper Fig.5 'configurations/dataset' Track B | 2304 (YAML) | 2304 (paper figure) | paper counts 16 x 144 = 2,304 DWT runs; actual Track B has 2,304 DWT + 16 x 4 = 64 baseline runs = 2,368 per dataset (Track B has no homomorphic runs) |

_Source: `A07_count_reconciliation.csv`._ One evaluation = one CSV row. Baseline filters are counted as evaluations. Track B has no homomorphic runs.

### Result-file integrity checks

| Track | Check | Value |
|---|---|---|
| track_a | rows | 4964 |
| track_a | duplicate (dataset,noise,level,config,method) keys | 0 |
| track_a | rows with non-empty 'error' | 0 |
| track_a | NaN in PSNR/SSIM/MSE/CNR/ENL/edge | 0 |
| track_a | inf values in metrics | 0 |
| track_a | distinct datasets | 17 |
| track_a | rows per dataset (min..max) | 292..292 |
| track_a | level values present (DWT rows) | [1, 2, 3, 4] |
| track_b | rows | 40256 |
| track_b | duplicate (dataset,noise,level,config,method) keys | 0 |
| track_b | rows with non-empty 'error' | 0 |
| track_b | NaN in PSNR/SSIM/MSE/CNR/ENL/edge | 0 |
| track_b | inf values in metrics | 0 |
| track_b | distinct datasets | 17 |
| track_b | rows per dataset (min..max) | 2368..2368 |
| track_b | level values present (DWT rows) | [1, 2, 3, 4] |
| both | (dataset, wavelet) pairs where requested level 4 would be capped | 0 |

_Source: `A07_csv_integrity.csv`._

### Recompute spot-check (project code re-run on randomly sampled stored rows)

| Track | Rows recomputed | Max |recomputed - stored| over all metrics | Rows with diff > 1e-6 |
|---|---|---|---|
| track_a | 48 | 3.55e-15 | 0 |
| track_b | 48 | 1.17e-14 | 0 |

_Source: `A08_reproducibility_summary.csv`._

### Image sizes (from loader)

| Quantity | Min | Max |
|---|---|---|
| Height (px) | 508 | 552 |
| Width (px) | 940 | 990 |

_Source: `A01_trackA_noisy_input_per_dataset.csv`._

### Track A noisy-input baseline (raw image vs averaged reference), 17 datasets

| Metric | Mean ± SD across datasets | Min | Max |
|---|---|---|---|
| MSE | 0.0169 ± 0.0015 | 0.0148 | 0.0199 |
| PSNR | 17.744 ± 0.381 | 17.001 | 18.287 |
| SSIM | 0.081 ± 0.008 | 0.068 | 0.092 |
| edge_preservation | 0.125 ± 0.055 | 0.026 | 0.206 |
| CNR | 0.433 ± 0.255 | 0.064 | 0.988 |
| ENL | 4.724 ± 0.632 | 3.676 | 5.943 |

_Source: `A01_trackA_noisy_input_per_dataset.csv / _summary.csv`._

### Track A: noisy input vs fixed filters vs DWT selection protocols (standard branch, mean ± SD across 17 datasets)

| Method | Selection | PSNR (dB) | SSIM | MSE | Edge pres. | CNR | ENL |
|---|---|---|---|---|---|---|---|
| Noisy input (no denoising) | - | 17.74 ± 0.38 | 0.081 ± 0.008 | 0.0169 ± 0.0015 | 0.125 ± 0.055 | 0.433 ± 0.255 | 4.72 ± 0.63 |
| Gaussian filter sigma=1 | fixed filter | 24.97 ± 1.24 | 0.399 ± 0.028 | 0.0033 ± 0.0010 | 0.324 ± 0.117 | 0.655 ± 0.335 | 11.46 ± 4.88 |
| Gaussian filter sigma=2 | fixed filter | 26.91 ± 1.69 | 0.603 ± 0.046 | 0.0022 ± 0.0009 | 0.481 ± 0.108 | 0.711 ± 0.357 | 13.64 ± 6.95 |
| Median filter 3x3 | fixed filter | 22.91 ± 0.88 | 0.276 ± 0.017 | 0.0052 ± 0.0011 | 0.212 ± 0.100 | 0.623 ± 0.323 | 10.59 ± 3.67 |
| Median filter 5x5 | fixed filter | 24.93 ± 1.22 | 0.455 ± 0.030 | 0.0033 ± 0.0010 | 0.306 ± 0.114 | 0.684 ± 0.341 | 13.27 ± 5.98 |
| DWT, mean over all 144 standard configs | arbitrary choice (expected value) | 24.48 ± 1.38 | 0.417 ± 0.039 | 0.0043 ± 0.0013 | 0.324 ± 0.090 | 0.640 ± 0.325 | 11.16 ± 4.97 |
| DWT db4 / L3 / soft / Bayes | fixed; config named in README & validation_review | 25.35 ± 1.92 | 0.444 ± 0.090 | 0.0032 ± 0.0015 | 0.357 ± 0.124 | 0.659 ± 0.324 | 12.01 ± 6.02 |
| DWT best single fixed config by mean PSNR | fixed; chosen using all 17 datasets | 27.33 ± 1.79 | 0.662 ± 0.052 | 0.0020 ± 0.0009 | 0.531 ± 0.090 | 0.734 ± 0.363 | 14.58 ± 7.90 |
| DWT leave-one-dataset-out (PSNR) | fixed; chosen on other 16 datasets | 27.33 ± 1.79 | 0.662 ± 0.052 | 0.0020 ± 0.0009 | 0.531 ± 0.090 | 0.734 ± 0.363 | 14.58 ± 7.90 |
| DWT best config per dataset by PSNR | ORACLE: chosen per image using the reference | 27.35 ± 1.79 | 0.662 ± 0.052 | 0.0020 ± 0.0009 | 0.533 ± 0.096 | 0.728 ± 0.360 | 14.52 ± 7.87 |
| DWT best config per dataset by SSIM | ORACLE: chosen per image using the reference | 27.34 ± 1.79 | 0.662 ± 0.052 | 0.0020 ± 0.0009 | 0.536 ± 0.095 | 0.728 ± 0.360 | 14.51 ± 7.90 |

_Source: `A03_trackA_protocol_summary.csv`._ Best single fixed DWT configuration = sym8/4/soft/sure (sym8, level 4 = maximum level tested). The same configuration was selected in every leave-one-out fold (A03_trackA_selected_configs.csv). Gaussian sigma=2 is also the largest sigma tested.

### Track A paired differences across datasets (x minus y)

| x | y | Metric | Mean diff ± SD | Datasets x better | Wilcoxon p (exploratory) |
|---|---|---|---|---|---|
| DWT_fixed_PSNR | gaussian_filter(sigma=2.0) | PSNR | 0.418 ± 0.210 | 17/17 | 1.5e-05 |
| DWT_fixed_PSNR | gaussian_filter(sigma=2.0) | SSIM | 0.059 ± 0.011 | 17/17 | 1.5e-05 |
| DWT_fixed_PSNR | noisy_input | PSNR | 9.587 ± 1.475 | 17/17 | 1.5e-05 |
| DWT_fixed_PSNR | noisy_input | SSIM | 0.581 ± 0.051 | 17/17 | 1.5e-05 |
| DWT_LOO_PSNR | gaussian_filter(sigma=2.0) | PSNR | 0.418 ± 0.210 | 17/17 | 1.5e-05 |
| DWT_LOO_PSNR | gaussian_filter(sigma=2.0) | SSIM | 0.059 ± 0.011 | 17/17 | 1.5e-05 |
| DWT_LOO_PSNR | noisy_input | PSNR | 9.587 ± 1.475 | 17/17 | 1.5e-05 |
| DWT_LOO_PSNR | noisy_input | SSIM | 0.581 ± 0.051 | 17/17 | 1.5e-05 |
| DWT_oracle_PSNR | gaussian_filter(sigma=2.0) | PSNR | 0.439 ± 0.208 | 17/17 | 1.5e-05 |
| DWT_oracle_PSNR | gaussian_filter(sigma=2.0) | SSIM | 0.059 ± 0.011 | 17/17 | 1.5e-05 |
| DWT_oracle_PSNR | noisy_input | PSNR | 9.607 ± 1.482 | 17/17 | 1.5e-05 |
| DWT_oracle_PSNR | noisy_input | SSIM | 0.580 ± 0.051 | 17/17 | 1.5e-05 |
| DWT_default_db4_L3_soft_bayes | gaussian_filter(sigma=2.0) | PSNR | -1.560 ± 0.588 | 0/17 | 1.5e-05 |
| DWT_default_db4_L3_soft_bayes | gaussian_filter(sigma=2.0) | SSIM | -0.159 ± 0.066 | 0/17 | 1.5e-05 |
| DWT_default_db4_L3_soft_bayes | noisy_input | PSNR | 7.609 ± 1.631 | 17/17 | 1.5e-05 |
| DWT_default_db4_L3_soft_bayes | noisy_input | SSIM | 0.362 ± 0.090 | 17/17 | 1.5e-05 |
| DWT_mean_all_144 | gaussian_filter(sigma=2.0) | PSNR | -2.428 ± 0.413 | 0/17 | 1.5e-05 |
| DWT_mean_all_144 | gaussian_filter(sigma=2.0) | SSIM | -0.186 ± 0.017 | 0/17 | 1.5e-05 |
| DWT_mean_all_144 | noisy_input | PSNR | 6.740 ± 1.064 | 17/17 | 1.5e-05 |
| DWT_mean_all_144 | noisy_input | SSIM | 0.335 ± 0.038 | 17/17 | 1.5e-05 |
| gaussian_filter(sigma=2.0) | noisy_input | PSNR | 9.168 ± 1.389 | 17/17 | 1.5e-05 |
| gaussian_filter(sigma=2.0) | noisy_input | SSIM | 0.521 ± 0.044 | 17/17 | 1.5e-05 |
| median_filter(size=5) | noisy_input | PSNR | 7.186 ± 0.900 | 17/17 | 1.5e-05 |
| median_filter(size=5) | noisy_input | SSIM | 0.373 ± 0.027 | 17/17 | 1.5e-05 |

_Source: `A03_trackA_paired_differences.csv`._ Paired by dataset (n=17). p-values are exploratory descriptives, not corrected for multiple comparisons.

### Single best value vs dataset-mean performance (Track A)

| Quantity | Value | What it is |
|---|---|---|
| Track A best PSNR | 30.3628 | single row: dataset 7, db4/L4/soft/sure/homo=False |
| Track A best SSIM | 0.7783 | single row: dataset 8, sym8/L4/soft/sure/homo=False |
| Track A fixed best DWT, mean over 17 datasets: PSNR | 27.3305 | mean across datasets, one fixed config |
| Track A fixed best DWT, mean over 17 datasets: SSIM | 0.6622 | mean across datasets, one fixed config |

_Source: `A02_best_value_reproduction.csv, A03_trackA_protocol_summary.csv`._

### Track A standard DWT by wavelet family (per-dataset mean over the other factors, then mean ± SD across 17 datasets)

| wavelet | PSNR (dB) | SSIM | Edge pres. | CNR | ENL |
|---|---|---|---|---|---|
| db2 | 24.49 ± 1.38 | 0.418 ± 0.039 | 0.320 ± 0.088 | 0.640 ± 0.325 | 11.17 ± 5.00 |
| db4 | 24.44 ± 1.38 | 0.415 ± 0.039 | 0.336 ± 0.093 | 0.637 ± 0.324 | 11.09 ± 4.96 |
| db8 | 24.50 ± 1.39 | 0.418 ± 0.039 | 0.343 ± 0.092 | 0.639 ± 0.324 | 11.14 ± 4.97 |
| haar | 24.48 ± 1.36 | 0.413 ± 0.038 | 0.260 ± 0.081 | 0.646 ± 0.328 | 11.32 ± 4.94 |
| sym4 | 24.50 ± 1.40 | 0.418 ± 0.040 | 0.339 ± 0.093 | 0.638 ± 0.324 | 11.13 ± 4.99 |
| sym8 | 24.49 ± 1.40 | 0.418 ± 0.040 | 0.344 ± 0.093 | 0.638 ± 0.323 | 11.11 ± 4.97 |

_Source: `A02_trackA_factor_tables.csv`._

### Track A standard DWT by decomposition level (per-dataset mean over the other factors, then mean ± SD across 17 datasets)

| level | PSNR (dB) | SSIM | Edge pres. | CNR | ENL |
|---|---|---|---|---|---|
| 1 | 21.83 ± 0.86 | 0.204 ± 0.018 | 0.184 ± 0.075 | 0.564 ± 0.302 | 8.27 ± 2.27 |
| 2 | 24.47 ± 1.34 | 0.395 ± 0.036 | 0.309 ± 0.096 | 0.638 ± 0.324 | 11.01 ± 4.75 |
| 3 | 25.66 ± 1.64 | 0.521 ± 0.051 | 0.389 ± 0.097 | 0.671 ± 0.334 | 12.39 ± 6.20 |
| 4 | 25.98 ± 1.72 | 0.547 ± 0.054 | 0.413 ± 0.095 | 0.686 ± 0.339 | 12.97 ± 6.70 |

_Source: `A02_trackA_factor_tables.csv`._

### Track A standard DWT by thresholding mode (per-dataset mean over the other factors, then mean ± SD across 17 datasets)

| threshold_mode | PSNR (dB) | SSIM | Edge pres. | CNR | ENL |
|---|---|---|---|---|---|
| hard | 23.94 ± 1.33 | 0.384 ± 0.035 | 0.310 ± 0.090 | 0.621 ± 0.316 | 10.54 ± 4.52 |
| soft | 25.03 ± 1.44 | 0.449 ± 0.043 | 0.338 ± 0.090 | 0.659 ± 0.333 | 11.79 ± 5.42 |

_Source: `A02_trackA_factor_tables.csv`._

### Track A standard DWT by threshold-selection method (per-dataset mean over the other factors, then mean ± SD across 17 datasets)

| threshold_strategy | PSNR (dB) | SSIM | Edge pres. | CNR | ENL |
|---|---|---|---|---|---|
| bayes | 22.84 ± 1.42 | 0.283 ± 0.052 | 0.244 ± 0.086 | 0.588 ± 0.300 | 9.37 ± 3.53 |
| sure | 25.31 ± 1.40 | 0.483 ± 0.037 | 0.366 ± 0.095 | 0.664 ± 0.336 | 12.03 ± 5.70 |
| visu | 25.31 ± 1.38 | 0.484 ± 0.036 | 0.360 ± 0.091 | 0.666 ± 0.338 | 12.08 ± 5.70 |

_Source: `A02_trackA_factor_tables.csv`._

### Track A standard vs homomorphic DWT (mean over all 144 configs per dataset, then mean ± SD across datasets)

| homomorphic | PSNR (dB) | SSIM | Edge pres. | CNR | ENL |
|---|---|---|---|---|---|
| False | 24.48 ± 1.38 | 0.417 ± 0.039 | 0.324 ± 0.090 | 0.640 ± 0.325 | 11.16 ± 4.97 |
| True | 14.52 ± 0.70 | 0.111 ± 0.010 | 0.036 ± 0.029 | 0.362 ± 0.228 | 3.56 ± 0.68 |

_Source: `A02_trackA_factor_tables.csv`._

### Homomorphic minus standard, all 144 configs x 17 datasets (stored CSV)

| Metric | Mean diff ± SD across datasets | % of 2,448 paired runs where homomorphic is better |
|---|---|---|
| MSE | 0.045 ± 0.007 | 0.00 |
| PSNR | -9.962 ± 1.120 | 0.00 |
| SSIM | -0.306 ± 0.037 | 1.06 |
| edge_preservation | -0.287 ± 0.072 | 0.00 |
| CNR | -0.277 ± 0.108 | 0.00 |
| ENL | -7.600 ± 4.782 | 0.00 |

_Source: `A05_homomorphic_vs_standard_from_csv.csv`._

### Homomorphic branch: pipeline PSNR and DIAGNOSTIC variants (4 configs x 17 datasets; means)

| Config | PSNR standard | PSNR homomorphic (as implemented) | Max of exp output before min-max rescale | Mean of exp output | DIAG: exp output clipped, no rescale | DIAG: best affine intensity fit (oracle) |
|---|---|---|---|---|---|---|
| db4/L3/soft/bayes | 25.35 | 16.86 | 1.56 | 0.298 | 18.49 | 21.28 |
| db4/L4/soft/sure | 27.30 | 14.22 | 2.21 | 0.291 | 18.06 | 21.13 |
| haar/L1/hard/visu | 22.15 | 16.87 | 1.51 | 0.298 | 19.75 | 21.95 |
| haar/L4/soft/visu | 26.81 | 11.47 | 4.25 | 0.262 | 16.40 | 20.22 |

_Source: `A05_homomorphic_diagnostics.csv / _summary.csv`._ DIAG columns are diagnostics to locate error sources; they are NOT project results and must not be reported as experiments. Raw images contain exact-zero pixels (mean 5.5% of pixels) -> log(0+1e-7) = -16.1.

### Track B per noise condition: noisy input vs best fixed filter vs best fixed DWT config (means over 17 datasets)

| Noise | Level | Noisy PSNR | Noisy SSIM | Best fixed filter: PSNR | its SSIM | Best fixed DWT config (by PSNR) | PSNR | SSIM | DWT oracle PSNR |
|---|---|---|---|---|---|---|---|---|---|
| gaussian | 0.01 | 39.99 | 0.949 | gaussian(sigma=1.0): 35.03 | 0.803 | haar/L1/hard/bayes | 36.30 | 0.860 | 36.40 |
| gaussian | 0.03 | 30.45 | 0.684 | gaussian(sigma=1.0): 34.20 | 0.775 | sym8/L4/soft/bayes | 33.88 | 0.743 | 33.89 |
| gaussian | 0.05 | 26.02 | 0.449 | gaussian(sigma=1.0): 32.91 | 0.727 | sym8/L4/soft/bayes | 33.25 | 0.721 | 33.25 |
| gaussian | 0.1 | 20.09 | 0.185 | gaussian(sigma=2.0): 31.49 | 0.683 | sym8/L4/soft/bayes | 32.10 | 0.695 | 32.11 |
| poisson | 1.0 | 7.23 | 0.010 | gaussian(sigma=2.0): 20.78 | 0.332 | db8/L4/soft/bayes | 22.44 | 0.614 | 22.46 |
| poisson | 10.0 | 15.26 | 0.075 | gaussian(sigma=2.0): 29.37 | 0.611 | sym8/L4/soft/bayes | 30.51 | 0.671 | 30.54 |
| poisson | 100.0 | 25.11 | 0.417 | gaussian(sigma=1.0): 32.55 | 0.717 | sym8/L4/soft/bayes | 33.03 | 0.718 | 33.04 |
| poisson | 1000.0 | 35.10 | 0.869 | gaussian(sigma=1.0): 34.80 | 0.796 | db4/L1/soft/bayes | 34.71 | 0.801 | 34.79 |
| salt_and_pepper | 0.01 | 25.20 | 0.739 | median(size=3): 34.53 | 0.769 | db8/L3/soft/visu | 29.61 | 0.620 | 29.62 |
| salt_and_pepper | 0.03 | 20.42 | 0.423 | median(size=3): 34.46 | 0.767 | db8/L4/soft/visu | 28.71 | 0.556 | 28.71 |
| salt_and_pepper | 0.05 | 18.20 | 0.259 | median(size=3): 34.37 | 0.766 | db8/L4/soft/visu | 29.36 | 0.625 | 29.38 |
| salt_and_pepper | 0.1 | 15.19 | 0.106 | median(size=3): 33.86 | 0.759 | db8/L4/soft/sure | 27.99 | 0.656 | 28.01 |
| speckle | 0.01 | 29.57 | 0.692 | gaussian(sigma=1.0): 34.01 | 0.775 | sym8/L4/soft/bayes | 33.44 | 0.752 | 33.48 |
| speckle | 0.03 | 24.83 | 0.449 | gaussian(sigma=2.0): 32.40 | 0.717 | sym8/L3/soft/sure | 32.16 | 0.700 | 32.17 |
| speckle | 0.05 | 22.64 | 0.337 | gaussian(sigma=2.0): 32.04 | 0.707 | sym8/L3/soft/sure | 31.67 | 0.692 | 31.68 |
| speckle | 0.1 | 19.70 | 0.211 | gaussian(sigma=2.0): 31.23 | 0.685 | sym8/L3/soft/sure | 30.81 | 0.675 | 30.85 |

_Source: `A03_trackB_protocol_summary.csv, A02_trackB_config_means.csv`._ 'Best' filter/config is chosen by mean PSNR over the 17 datasets within each condition (pool: 4 filters vs 144 DWT configs). One noise realisation per dataset and condition.

### Track B factor effects by noise type (mean over noise levels and other factors per dataset, then mean ± SD across datasets)

| Noise | Factor | Value | PSNR (dB) | SSIM |
|---|---|---|---|---|
| gaussian | wavelet | db2 | 32.11 ± 0.85 | 0.683 ± 0.036 |
| gaussian | wavelet | db4 | 32.21 ± 0.85 | 0.686 ± 0.035 |
| gaussian | wavelet | db8 | 32.23 ± 0.87 | 0.686 ± 0.036 |
| gaussian | wavelet | haar | 31.76 ± 0.82 | 0.673 ± 0.035 |
| gaussian | wavelet | sym4 | 32.23 ± 0.86 | 0.686 ± 0.036 |
| gaussian | wavelet | sym8 | 32.26 ± 0.87 | 0.687 ± 0.036 |
| gaussian | level | 1 | 31.01 ± 0.66 | 0.629 ± 0.021 |
| gaussian | level | 2 | 32.33 ± 0.87 | 0.689 ± 0.037 |
| gaussian | level | 3 | 32.63 ± 0.95 | 0.708 ± 0.044 |
| gaussian | level | 4 | 32.56 ± 0.96 | 0.709 ± 0.045 |
| gaussian | threshold_mode | hard | 32.20 ± 0.82 | 0.684 ± 0.034 |
| gaussian | threshold_mode | soft | 32.07 ± 0.88 | 0.683 ± 0.038 |
| gaussian | threshold_strategy | bayes | 32.54 ± 0.86 | 0.697 ± 0.030 |
| gaussian | threshold_strategy | sure | 31.98 ± 0.86 | 0.678 ± 0.039 |
| gaussian | threshold_strategy | visu | 31.88 ± 0.86 | 0.676 ± 0.039 |
| poisson | wavelet | db2 | 27.45 ± 0.68 | 0.540 ± 0.026 |
| poisson | wavelet | db4 | 27.49 ± 0.71 | 0.544 ± 0.027 |
| poisson | wavelet | db8 | 27.60 ± 0.75 | 0.547 ± 0.029 |
| poisson | wavelet | haar | 26.16 ± 0.59 | 0.492 ± 0.021 |
| poisson | wavelet | sym4 | 27.56 ± 0.70 | 0.545 ± 0.027 |
| poisson | wavelet | sym8 | 27.61 ± 0.73 | 0.548 ± 0.028 |
| poisson | level | 1 | 24.53 ± 0.48 | 0.400 ± 0.016 |
| poisson | level | 2 | 27.19 ± 0.60 | 0.492 ± 0.024 |
| poisson | level | 3 | 28.59 ± 0.77 | 0.603 ± 0.033 |
| poisson | level | 4 | 28.94 ± 0.89 | 0.650 ± 0.038 |
| poisson | threshold_mode | hard | 27.07 ± 0.62 | 0.527 ± 0.024 |
| poisson | threshold_mode | soft | 27.55 ± 0.72 | 0.545 ± 0.029 |
| poisson | threshold_strategy | bayes | 27.04 ± 0.57 | 0.525 ± 0.018 |
| poisson | threshold_strategy | sure | 27.42 ± 0.73 | 0.540 ± 0.031 |
| poisson | threshold_strategy | visu | 27.48 ± 0.73 | 0.544 ± 0.030 |
| salt_and_pepper | wavelet | db2 | 21.90 ± 0.29 | 0.376 ± 0.008 |
| salt_and_pepper | wavelet | db4 | 22.68 ± 0.29 | 0.408 ± 0.008 |
| salt_and_pepper | wavelet | db8 | 23.93 ± 0.29 | 0.445 ± 0.009 |
| salt_and_pepper | wavelet | haar | 20.74 ± 0.30 | 0.350 ± 0.007 |
| salt_and_pepper | wavelet | sym4 | 22.40 ± 0.29 | 0.395 ± 0.007 |
| salt_and_pepper | wavelet | sym8 | 23.01 ± 0.27 | 0.416 ± 0.008 |
| salt_and_pepper | level | 1 | 21.46 ± 0.21 | 0.371 ± 0.009 |
| salt_and_pepper | level | 2 | 22.49 ± 0.29 | 0.394 ± 0.008 |
| salt_and_pepper | level | 3 | 22.88 ± 0.32 | 0.413 ± 0.008 |
| salt_and_pepper | level | 4 | 22.94 ± 0.32 | 0.416 ± 0.008 |
| salt_and_pepper | threshold_mode | hard | 21.03 ± 0.19 | 0.359 ± 0.009 |
| salt_and_pepper | threshold_mode | soft | 23.86 ± 0.39 | 0.437 ± 0.007 |
| salt_and_pepper | threshold_strategy | bayes | 20.23 ± 0.14 | 0.381 ± 0.010 |
| salt_and_pepper | threshold_strategy | sure | 23.45 ± 0.35 | 0.403 ± 0.011 |
| salt_and_pepper | threshold_strategy | visu | 23.66 ± 0.37 | 0.410 ± 0.011 |
| speckle | wavelet | db2 | 29.57 ± 0.94 | 0.617 ± 0.034 |
| speckle | wavelet | db4 | 29.59 ± 0.93 | 0.617 ± 0.033 |
| speckle | wavelet | db8 | 29.63 ± 0.94 | 0.618 ± 0.033 |
| speckle | wavelet | haar | 29.29 ± 0.95 | 0.608 ± 0.034 |
| speckle | wavelet | sym4 | 29.68 ± 0.94 | 0.620 ± 0.034 |
| speckle | wavelet | sym8 | 29.67 ± 0.94 | 0.620 ± 0.034 |
| speckle | level | 1 | 27.97 ± 0.82 | 0.542 ± 0.029 |
| speckle | level | 2 | 29.84 ± 0.94 | 0.625 ± 0.034 |
| speckle | level | 3 | 30.26 ± 1.02 | 0.650 ± 0.039 |
| speckle | level | 4 | 30.20 ± 1.03 | 0.650 ± 0.040 |
| speckle | threshold_mode | hard | 28.74 ± 0.94 | 0.591 ± 0.031 |
| speckle | threshold_mode | soft | 30.40 ± 0.96 | 0.643 ± 0.037 |
| speckle | threshold_strategy | bayes | 27.73 ± 1.06 | 0.559 ± 0.025 |
| speckle | threshold_strategy | sure | 30.47 ± 0.93 | 0.646 ± 0.041 |
| speckle | threshold_strategy | visu | 30.50 ± 0.93 | 0.646 ± 0.041 |

_Source: `A02_trackB_factor_tables.csv`._

### Pre-computed original MSBTD outputs vs others (same 17 datasets; mean ± SD)

| Method | n | PSNR (dB) | SSIM | Edge pres. | CNR | ENL |
|---|---|---|---|---|---|---|
| MSBTD_precomputed[minmax] | 17 | 23.49 ± 2.34 | 0.532 ± 0.068 | 0.502 ± 0.140 | 0.697 ± 0.328 | 10.57 ± 8.89 |
| noisy_input (same 17 datasets) | 17 | 17.74 ± 0.38 | 0.081 ± 0.008 | 0.125 ± 0.055 | 0.433 ± 0.255 | 4.72 ± 0.63 |
| gaussian_filter(sigma=2.0) (same 17 datasets) | 17 | 26.91 ± 1.69 | 0.603 ± 0.046 | 0.481 ± 0.108 | 0.711 ± 0.357 | 13.64 ± 6.95 |
| median_filter(size=5) (same 17 datasets) | 17 | 24.93 ± 1.22 | 0.455 ± 0.030 | 0.306 ± 0.114 | 0.684 ± 0.341 | 13.27 ± 5.98 |
| DWT_fixed_PSNR (same 17 datasets) | 17 | 27.33 ± 1.79 | 0.662 ± 0.052 | 0.531 ± 0.090 | 0.734 ± 0.363 | 14.58 ± 7.90 |
| DWT_oracle_PSNR (same 17 datasets) | 17 | 27.35 ± 1.79 | 0.662 ± 0.052 | 0.533 ± 0.096 | 0.728 ± 0.360 | 14.52 ± 7.87 |
| DWT_default_db4_L3_soft_bayes (same 17 datasets) | 17 | 25.35 ± 1.92 | 0.444 ± 0.090 | 0.357 ± 0.124 | 0.659 ± 0.324 | 12.01 ± 6.02 |
| MSBTD_precomputed[native_255] | 17 | 26.76 ± 2.00 | 0.570 ± 0.070 | 0.502 ± 0.140 | 0.697 ± 0.328 | 14.31 ± 8.57 |

_Source: `A04_msbtd_vs_others_summary.csv`._ minmax = DA rescaled to [0,1] as in main.py cmd_single (reproduces results/demo/msbtd_metrics.json). native_255 = DA/255 like the DWT outputs. MSBTD was trained with the averaged image of the same dataset (dataset Readme.txt), so this is not a blind comparison. MSBTD was NOT re-run.

### CNR/ENL region audit across 17 datasets (fixed boxes: signal rows 156:364 cols 192:776; background rows 10:78 cols 192:776)

| Quantity | Mean | Min | Max |
|---|---|---|---|
| Signal-box mean intensity (reference) | 0.367 | 0.307 | 0.506 |
| Signal-box coefficient of variation (reference) | 0.288 | 0.171 | 0.360 |
| Background-box mean intensity (reference) | 0.309 | 0.246 | 0.471 |
| Background-box 95th percentile (reference) | 0.400 | 0.290 | 0.663 |
| Share of signal-box pixels <= background-box p95 (reference) | 0.609 | 0.128 | 1.000 |
| CNR of the reference itself | 0.704 | 0.109 | 1.358 |
| ENL of the reference in signal box | 13.852 | 7.737 | 34.244 |
| ENL of the raw image in signal box | 4.724 | 3.676 | 5.943 |

_Source: `A06_roi_boxes_and_stats.csv`._

### How CNR / ENL move with other metrics across the 144 standard Track A configs (Spearman, per dataset, then mean)

| x | y | Mean Spearman (or share) | SD across datasets |
|---|---|---|---|
| ENL | SSIM | 0.965 | 0.013 |
| ENL | edge_preservation | 0.868 | 0.038 |
| ENL | PSNR | 0.979 | 0.010 |
| CNR | SSIM | 0.973 | 0.009 |
| CNR | edge_preservation | 0.876 | 0.033 |
| CNR | PSNR | 0.976 | 0.012 |
| PSNR | SSIM | 0.987 | 0.010 |
| ENL(denoised) > ENL(reference) in signal box | share of standard-DWT rows | 0.234 |  |
| CNR(denoised) > CNR(reference) | share of standard-DWT rows | 0.464 |  |

_Source: `A06_metric_correlations.csv`._

### Brightest 5%-height band of the reference (column span of the signal box) and its overlap with the two boxes

| Dataset | Rows | Mean intensity | Fraction inside signal box | Fraction inside background box |
|---|---|---|---|---|
| 1 | 104-130 | 0.555 | 0.00 | 0.00 |
| 2 | 159-185 | 0.598 | 1.00 | 0.00 |
| 3 | 177-203 | 0.522 | 1.00 | 0.00 |
| 4 | 193-220 | 0.528 | 1.00 | 0.00 |
| 5 | 137-165 | 0.534 | 0.32 | 0.00 |
| 6 | 297-324 | 0.413 | 1.00 | 0.00 |
| 7 | 159-185 | 0.471 | 1.00 | 0.00 |
| 8 | 162-189 | 0.526 | 1.00 | 0.00 |
| 9 | 229-255 | 0.532 | 1.00 | 0.00 |
| 10 | 216-243 | 0.551 | 1.00 | 0.00 |
| 11 | 220-247 | 0.625 | 1.00 | 0.00 |
| 12 | 247-275 | 0.627 | 1.00 | 0.00 |
| 13 | 238-265 | 0.631 | 1.00 | 0.00 |
| 14 | 110-137 | 0.706 | 0.00 | 0.00 |
| 15 | 108-135 | 0.774 | 0.00 | 0.00 |
| 16 | 132-159 | 0.611 | 0.11 | 0.00 |
| 17 | 132-159 | 0.607 | 0.11 | 0.00 |

_Source: `A06_row_band_profile.csv`._ Numeric position check only; whether a band is 'retina' is for the team to judge by viewing the images.

### Recorded per-evaluation runtime (runtime_sec in the CSVs; machine specs not recorded)

| Track | Group | n | Mean s | Median s | Max s | Sum s |
|---|---|---|---|---|---|---|
| track_a | baseline_filter | 68 | 0.432 | 0.357 | 1.040 | 29 |
| track_a | wavelet | 4896 | 0.470 | 0.398 | 1.718 | 2300 |
| track_a | wavelet homomorphic=False | 2448 | 0.345 | 0.364 | 0.582 | 844 |
| track_a | wavelet homomorphic=True | 2448 | 0.595 | 0.440 | 1.718 | 1457 |
| track_a | wavelet strategy=bayes | 1632 | 0.364 | 0.382 | 0.672 | 594 |
| track_a | wavelet strategy=sure | 1632 | 0.684 | 0.498 | 1.718 | 1116 |
| track_a | wavelet strategy=visu | 1632 | 0.361 | 0.378 | 0.715 | 590 |
| track_b | baseline_filter | 1088 | 0.356 | 0.290 | 0.901 | 388 |
| track_b | wavelet | 39168 | 0.284 | 0.287 | 0.636 | 11135 |
| track_b | wavelet homomorphic=False | 39168 | 0.284 | 0.287 | 0.636 | 11135 |
| track_b | wavelet strategy=bayes | 13056 | 0.281 | 0.283 | 0.636 | 3662 |
| track_b | wavelet strategy=sure | 13056 | 0.295 | 0.299 | 0.580 | 3846 |
| track_b | wavelet strategy=visu | 13056 | 0.278 | 0.280 | 0.550 | 3627 |

_Source: `A07_runtime_summary.csv`._

## Flags
- Track B conditions where the best fixed DWT config has LOWER mean PSNR than the noisy input: [('gaussian', 0.01), ('poisson', 1000.0)].
- Best single fixed DWT config sits at the grid edge (level 4); Gaussian sigma=2 is the largest sigma tested.
- The paper default db4/L3/soft/bayes is below Gaussian sigma=2 on all 17 datasets (Track A PSNR; see paired table).
