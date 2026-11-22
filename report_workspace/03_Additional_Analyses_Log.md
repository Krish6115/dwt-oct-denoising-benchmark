# Additional analyses completed

All scripts: `analysis/scripts/`. All outputs: `analysis/outputs/` (CSV). The original CSVs/results were only read.

| ID | Analysis | Output files |
|---|---|---|
| A01 | Noisy-input baseline (raw vs averaged; Track B noisy vs clean) for all 17 datasets | A01_trackA_noisy_input_per_dataset/summary.csv; A01_trackB_noisy_input_per_condition/summary.csv |
| A02 | Dataset-wise aggregation (mean +/- SD across datasets); factor tables; best-value reproduction | A02_trackA_factor_tables, A02_trackB_factor_tables, A02_trackA_config_means, A02_trackB_config_means, A02_trackA_oracle_best_per_dataset, A02_best_value_reproduction |
| A03 | Baselines vs DWT under four selection protocols (oracle, fixed best, leave-one-dataset-out, paper default); paired differences | A03_trackA_protocol_per_dataset/summary, A03_trackA_paired_differences, A03_trackA_selected_configs, A03_trackB_protocol_summary, A03_trackB_paired_vs_best_fixed_baseline |
| A04 | MSBTD coverage and comparison (original MATLAB outputs; not re-run) | A04_msbtd_mat_inventory, A04_msbtd_main_coverage, A04_msbtd_metrics_per_dataset, A04_msbtd_vs_others_summary, A04_msbtd_subfolder_files |
| A05 | Homomorphic branch diagnostics (implementation behaviour + diagnostic variants, NOT experiments) | A05_homomorphic_diagnostics, A05_homomorphic_summary, A05_homomorphic_vs_standard_from_csv |
| A06 | CNR / ENL ROI audit | A06_roi_boxes_and_stats, A06_row_band_profile, A06_metric_correlations |
| A07 | Count reconciliation, CSV integrity, validation-subset recompute, runtime | A07_count_reconciliation, A07_csv_integrity, A07_validation_subset_recompute, A07_runtime_summary |
| A08 | Reproducibility spot-check (project code re-run on sampled stored rows) | A08_reproducibility_spotcheck, A08_reproducibility_summary |
| A09 | Source manifest with SHA-256 of every source file used | A09_source_manifest |
| - | Citation map and reference verification table | citation_map.csv, reference_verification.csv |

## Things these analyses did NOT do
- MSBTD was not re-run; only the supplied outputs were read.
- Homomorphic code was not changed; A05 diagnostic variants are not results.
- No full texts of the cited papers were read; only bibliographic records were checked.
- The `.tif` MSBTD outputs are cropped (280 px height) and were not used. Distant/Unregistered sub-folders contain extra files not evaluated (A04_msbtd_subfolder_files.csv lists only the staged `.mat` files).