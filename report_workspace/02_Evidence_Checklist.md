# Chapter-wise evidence checklist

Evidence = where to look. `[ ]` = you confirm you have checked it.

## Chapter 1 - Introduction

### 1.1 OCT background
- [ ] paper intro p1 (starting point only)
- [ ] refs [1],[2],[4] (verified bibliographic records)

### 1.2 OCT image noise and the denoising problem
- [ ] refs [3],[7],[8],[9]
- [ ] figures/noise_models.png (Fig. candidate)

### 1.3 Motivation
- [ ] paper Section I

### 1.4 Problem statement
- [ ] configs/experiment_config.yaml

### 1.5 Objectives
- [ ] analysis/outputs/A02..A03

### 1.6 Scope
- [ ] README.md
- [ ] A07_count_reconciliation.csv

### 1.7 Project contributions
- [ ] Chapter 7 tables

### 1.8 Report organisation
- (no specific evidence file; written from your own understanding)

## Chapter 2 - Literature Review

### 2.1 Classical wavelet-based approaches
- [ ] refs [8],[13] (read before use; [13] partly verified)

### 2.2 Deep-learning and self-supervised approaches
- [ ] refs [3],[5]-[7],[9]-[12],[15]-[20]

### 2.3 Comparison table (20 papers)
- [ ] reference_verification table (Appendix A)

### 2.4 Research gap
- [ ] your completed comparison table

## Chapter 3 - System Analysis and Requirements

### 3.1 Existing approaches
- [ ] P_code_Final_Code for publication/README.txt

### 3.2 Proposed approach
- [ ] src/wavelet_denoising.py
- [ ] src/thresholding.py

### 3.3 Functional requirements
- [ ] main.py
- [ ] README.md

### 3.4 Non-functional requirements
- [ ] A07_runtime_summary.csv
- [ ] A08_reproducibility_summary.csv

### 3.5 Software and hardware requirements
- [ ] requirements.txt

### 3.6 Feasibility analysis
- [ ] A07_runtime_summary.csv

## Chapter 4 - System Design and Methodology

### 4.1 Dataset organisation
- [ ] Sparsity_SDOCT_DATASET_2012/Readme.txt
- [ ] results/dataset_inventory.csv
- [ ] src/dataset_loader.py

### 4.2 Track A and Track B
- [ ] src/experiment_runner.py run_track_a / run_track_b

### 4.3 Noise models
- [ ] src/noise_models.py
- [ ] configs/experiment_config.yaml

### 4.4 Preprocessing
- [ ] src/preprocessing.py

### 4.5 2-D DWT
- [ ] src/wavelet_denoising.py wavelet_denoise

### 4.6 Wavelet-family choices
- [ ] configs/experiment_config.yaml

### 4.7 Decomposition levels
- [ ] src/wavelet_denoising.py
- [ ] A07_csv_integrity.csv

### 4.8 Hard and soft thresholding
- [ ] src/thresholding.py
- [ ] figures/hard_soft_thresholding.png

### 4.9 VisuShrink, SureShrink, BayesShrink
- [ ] src/thresholding.py

### 4.10 Homomorphic transformation
- [ ] src/wavelet_denoising.py
- [ ] src/preprocessing.py log_transform / exp_transform
- [ ] A05_*.csv

### 4.11 Image reconstruction
- [ ] src/wavelet_denoising.py

### 4.12 Evaluation metrics
- [ ] src/metrics.py
- [ ] src/roi_tools.py
- [ ] A06_*.csv

### 4.13 Experimental design
- [ ] A07_count_reconciliation.csv
- [ ] A03_*.csv

### 4.14 Diagram placeholders
- [ ] module import graph (below)

## Chapter 5 - Implementation

### 5.1 Python environment and dependencies
- [ ] requirements.txt

### 5.2 Main program
- [ ] main.py (cmd_inspect, cmd_single, cmd_track_a, cmd_track_b, cmd_full, cmd_summary, main)

### 5.3 Source-code modules
- [ ] src/*.py

### 5.4 YAML configuration files
- [ ] configs/*.yaml

### 5.5 Experiment execution
- [ ] experiment_runner.py
- [ ] A07_runtime_summary.csv

### 5.6 Result storage
- [ ] results/tables/*.csv
- [ ] src/experiment_runner.py ResultWriter

### 5.7 Reproducibility
- [ ] A08_*.csv
- [ ] A09_source_manifest.csv

## Chapter 6 - Testing and Validation

### 6.1 Validation setup
- [ ] configs/validation_config.yaml
- [ ] results/tables/validation_review.md

### 6.2 Validation dataset
- [ ] results/dataset_inventory.csv

### 6.3 Test-case table
- [ ] table below

### 6.4 Image-pair validation
- [ ] src/dataset_loader.py
- [ ] src/metrics.py _validate_pair

### 6.5 Image-shape and intensity-range checks
- [ ] validation_review.md section 3

### 6.6 NaN and error checks
- [ ] A07_csv_integrity.csv

### 6.7 Full experiment execution
- [ ] A07_count_reconciliation.csv
- [ ] final_experiment_summary.md

### 6.8 Testing limitations
- [ ] folder audit

## Chapter 7 - Results and Discussion

### 7.1 Dataset-wise results
- [ ] A02_*.csv

### 7.2 Noisy-input baseline
- [ ] A01_*.csv

### 7.3 Gaussian and median comparison
- [ ] A03_*.csv

### 7.4 Track A results
- [ ] A02_trackA_*.csv

### 7.5 Track B results
- [ ] A03_trackB_*.csv
- [ ] A02_trackB_*.csv

### 7.6 Results by wavelet family
- [ ] A02_trackA_factor_tables.csv

### 7.7 Results by decomposition level
- [ ] A02_trackA_factor_tables.csv

### 7.8 Results by thresholding mode
- [ ] A02_trackA_factor_tables.csv

### 7.9 Results by threshold-selection method
- [ ] A02_trackA_factor_tables.csv

### 7.10 Results by synthetic noise type
- [ ] A02_trackB_factor_tables.csv

### 7.11 Homomorphic versus standard DWT
- [ ] A05_*.csv

### 7.12 MSBTD comparison
- [ ] A04_*.csv

### 7.13 Metric-specific findings
- [ ] A06_*.csv

### 7.14 Discussion of limitations
- [ ] all of the above

## Chapter 8 - Conclusion and Future Work (checklist only)

### 8.1 Points the conclusion should address
- (no specific evidence file; written from your own understanding)

### 8.2 Future-work directions supported by the project
- (no specific evidence file; written from your own understanding)
