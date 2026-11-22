# Figure and table inventory

## Existing figures and screenshots

| ID | File | Type | Source | Recommended placement | Note |
|---|---|---|---|---|---|
| F01 | figures/overall_architecture.png | Conceptual diagram (script-drawn in generate_figures*.py? provenance to confirm) | Paper Fig.1 | Ch4 4.14 only as reference; redraw yourselves | Provenance vs instructor rule unresolved |
| F02 | figures/dataset_pair.png | Real data figure | scripts/generate_dataset_pair_figure.py | Ch4 4.1 (dataset organisation) | Dataset 1 raw/reference; image content real |
| F03 | figures/noise_models.png | Real data + synthetic noise | scripts/generate_noise_models_figure.py | Ch4 4.3 | Check that the parameters shown match YAML levels |
| F04 | figures/hard_soft_thresholding.png | Plot of formulas | scripts/generate_thresholding_figure.py | Ch4 4.8 | Generated from src/thresholding.py |
| F05 | figures/track_a_track_b.png | Conceptual diagram (script-drawn) | generate_figures_8_9.py | Ch4 4.2 - redraw yourselves | Provenance to confirm |
| F06 | figures/dataset_experimental_tracks.png | Conceptual diagram (script-drawn) | generate_figures_8_9.py | Ch4 4.2 - redraw yourselves | Provenance to confirm |
| F07 | figures/cnr_roi.png | Mock ROI illustration | generate_figures.py create_figure_7_mock | Do NOT use as evidence of ROI placement | Boxes shown differ from the experiment ROIs; ENL label formula differs from code |
| F08 | results/demo/demo_result.png | Real run output (single demo) | main.py --single | Ch7 qualitative example (state config) | Name of dataset/config must be stated |
| F09 | results/demo/method_comparison.png | Real run output | main.py --single | Ch7 qualitative example |  |
| F10 | results/demo/wavelet_decomposition.png | Real run output | main.py --single | Ch4 4.5 |  |
| F11 | results/demo/denoised.tif, residual.tif | Real run output (images) | main.py --single | Appendix |  |
| F12 | results/figures/analysis/psnr_by_level_trackB.png | Plot from CSV | src/visualization.py / analyze_results | Ch7 7.5 (check how aggregated) | Aggregation unit unknown - recompute from A02 before using |
| F13 | results/figures/analysis/psnr_by_mode_trackB.png | Plot from CSV | same | Ch7 | same |
| F14 | results/figures/analysis/psnr_by_noisetype_trackB.png | Plot from CSV | same | Ch7 7.10 | same |
| F15 | results/figures/analysis/psnr_by_strategy_trackB.png | Plot from CSV | same | Ch7 7.9 | same |
| F16 | results/figures/analysis/psnr_by_wavelet_trackB.png | Plot from CSV | same | Ch7 7.6 | same |
| F17 | results/figures/analysis/psnr_trackA_vs_trackB.png | Plot from CSV | same | Ch7 | same |
| F18 | results/figures/analysis/ssim_by_wavelet_trackB.png | Plot from CSV | same | Ch7 7.6 | same |
| F19 | results/figures/track_a/ds*_haar_L1_hard_visu.png (17) + ds1/5/10 L2 (3) | Real result panels (20 files) | experiment_runner | Appendix / one example in Ch7 | All haar hard visu: they show one configuration, not the best |
| F20 | results/figures/track_b/ds1_<noise>_<level>.png (16) | Real result panels | experiment_runner | Ch7 7.5 example (dataset 1 only) |  |
| F21 | P_code_Final_Code for publication/ (MATLAB GUI) | Original dataset software (not our UI) | Duke/Hunan MSBTD authors | Ch3 3.1 as existing approach only; do not call it our UI | Any screenshot must be labelled as the original software |
| F-new | (to be made by you) ROI overlay on a real image | Placeholder | - | Ch4 4.12 / Ch7 7.13 | D6 |
| F-new | (to be made by you) metric-vs-level plots from A02 tables | Placeholder | - | Ch7 | Draw with your own plotting code |
| F-new | (to be provided) screenshots / presentation material | Placeholder | - | Appendix | None supplied |

## Tables generated for the report (from CSV)

| Key | Title | Source | Suggested placement |
|---|---|---|---|
| counts | Experiment counts: YAML vs CSV vs paper | A07_count_reconciliation.csv | Ch4 4.13 / Ch5 5.6 |
| noisy_A | Track A noisy-input baseline (raw image vs averaged reference), 17 datasets | A01_trackA_noisy_input_per_dataset.csv / _summary.csv | Ch7 7.2 |
| methods_A | Track A: noisy input vs fixed filters vs DWT selection protocols (standard branch, mean ± SD across 17 datasets) | A03_trackA_protocol_summary.csv | Ch7 7.3 |
| paired_A | Track A paired differences across datasets (x minus y) | A03_trackA_paired_differences.csv | Ch7 7.3 |
| A_wavelet | Track A standard DWT by wavelet family (per-dataset mean over the other factors, then mean ± SD across 17 datasets) | A02_trackA_factor_tables.csv | Ch7 7.6 |
| A_level | Track A standard DWT by decomposition level (per-dataset mean over the other factors, then mean ± SD across 17 datasets) | A02_trackA_factor_tables.csv | Ch7 7.7 |
| A_threshold_mode | Track A standard DWT by thresholding mode (per-dataset mean over the other factors, then mean ± SD across 17 datasets) | A02_trackA_factor_tables.csv | Ch7 7.8 |
| A_threshold_strategy | Track A standard DWT by threshold-selection method (per-dataset mean over the other factors, then mean ± SD across 17 datasets) | A02_trackA_factor_tables.csv | Ch7 7.9 |
| A_homo | Track A standard vs homomorphic DWT (mean over all 144 configs per dataset, then mean ± SD across datasets) | A02_trackA_factor_tables.csv | Ch7 7.11 |
| hom_diag | Homomorphic branch: pipeline PSNR and DIAGNOSTIC variants (4 configs x 17 datasets; means) | A05_homomorphic_diagnostics.csv / _summary.csv | Ch7 7.11 (diagnostic - label as such) |
| hom_csv | Homomorphic minus standard, all 144 configs x 17 datasets (stored CSV) | A05_homomorphic_vs_standard_from_csv.csv | Ch7 7.11 |
| roi | CNR/ENL region audit across 17 datasets (fixed boxes: signal rows 156:364 cols 192:776; background rows 10:78 cols 192:776) | A06_roi_boxes_and_stats.csv | Ch4 4.12 / Ch7 7.13 |
| roi_corr | How CNR / ENL move with other metrics across the 144 standard Track A configs (Spearman, per dataset, then mean) | A06_metric_correlations.csv | Ch7 7.13 |
| msbtd | Pre-computed original MSBTD outputs vs others (same 17 datasets; mean ± SD) | A04_msbtd_vs_others_summary.csv | Ch7 7.12 |
| B_cond | Track B per noise condition: noisy input vs best fixed filter vs best fixed DWT config (means over 17 datasets) | A03_trackB_protocol_summary.csv, A02_trackB_config_means.csv | Ch7 7.5 |
| B_factors | Track B factor effects by noise type (mean over noise levels and other factors per dataset, then mean ± SD across datasets) | A02_trackB_factor_tables.csv | Ch7 7.10 / Appendix |
| best_vs_mean | Single best value vs dataset-mean performance (Track A) | A02_best_value_reproduction.csv, A03_trackA_protocol_summary.csv | Ch7 7.4 |
| integrity | Result-file integrity checks | A07_csv_integrity.csv | Ch6 6.6 |
| repro | Recompute spot-check (project code re-run on randomly sampled stored rows) | A08_reproducibility_summary.csv | Ch6 / Ch5 5.7 |
| runtime | Recorded per-evaluation runtime (runtime_sec in the CSVs; machine specs not recorded) | A07_runtime_summary.csv | Ch3 3.6 / Ch5 5.5 |
| dims | Image sizes (from loader) | A01_trackA_noisy_input_per_dataset.csv | Ch4 4.1 |
| roi_peak | Brightest 5%-height band of the reference (column span of the signal box) and its overlap with the two boxes | A06_row_band_profile.csv | Appendix (ROI audit) |

No screenshots or presentation slides were found in the folder. No custom UI exists; the MATLAB GUI is the dataset authors' software.