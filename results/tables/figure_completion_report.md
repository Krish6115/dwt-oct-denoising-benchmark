# Figure Completion Report (IEEE Paper Draft)

This report summarizes the figure audit, generation of data-based figures, manual drawing specifications, and verification of LaTeX image references for the IEEE Paper.

---

## 1. Existing Usable Figures

The following figure assets exist in the project and are ready for use:

### A. Core Methodology Figures (Newly Programmatically Generated)
1. **`figures/dataset_pair.png`**:
   - High-resolution (300 DPI, $2883 \times 1284$ px) 1x2 panel comparing raw single-frame OCT B-scan vs. averaged high-SNR reference from Duke Dataset 1.
   - Script: `scripts/generate_dataset_pair_figure.py`.
2. **`figures/noise_models.png`**:
   - High-resolution (300 DPI, $5282 \times 1033$ px) 1x5 panel illustrating Reference, Gaussian, Speckle, Poisson, and Salt-and-Pepper noise on Duke Dataset 1 with fixed RNG seed (42).
   - Script: `scripts/generate_noise_models_figure.py`.
3. **`figures/hard_soft_thresholding.png`**:
   - Publication-quality mathematical function plot (300 DPI, $2445 \times 1092$ px) contrasting Hard vs. Soft thresholding functions against the identity line.
   - Script: `scripts/generate_thresholding_figure.py`.

### B. Results & Experimental Analysis Figures (Under `results/figures/analysis/`)
The following aggregate sweep plots exist and are ready for the paper's Results section:
- `results/figures/analysis/psnr_by_wavelet_trackB.png`: Wavelet family PSNR comparison across noise models.
- `results/figures/analysis/ssim_by_wavelet_trackB.png`: Wavelet family SSIM comparison.
- `results/figures/analysis/psnr_by_level_trackB.png`: Decomposition levels (L1 to L4) comparison.
- `results/figures/analysis/psnr_by_mode_trackB.png`: Hard vs. Soft thresholding performance.
- `results/figures/analysis/psnr_by_strategy_trackB.png`: VisuShrink, SureShrink, BayesShrink comparison.
- `results/figures/analysis/psnr_by_noisetype_trackB.png`: Degradation breakdown across noise types.
- `results/figures/analysis/psnr_trackA_vs_trackB.png`: Track A vs. Track B distribution and performance comparison.

### C. Qualitative Visual Panels (Under `results/figures/track_a/` & `track_b/`)
- 20 panel figures in `results/figures/track_a/` (e.g., `ds1_haar_L1_hard_visu.png` to `ds17_haar_L1_hard_visu.png`)
- 16 panel figures in `results/figures/track_b/` (e.g., `ds1_gaussian_0.01.png`, `ds1_speckle_0.05.png`, `ds1_poisson_10.0.png`, `ds1_salt_and_pepper_0.05.png`)

---

## 2. Figures Successfully Regenerated / Generated

| Filename | Script | Data Source | Resolution / Quality |
|---|---|---|---|
| `figures/dataset_pair.png` | `scripts/generate_dataset_pair_figure.py` | Real Duke SDOCT Dataset 1 | 300 DPI, Publication Grayscale |
| `figures/noise_models.png` | `scripts/generate_noise_models_figure.py` | Real Duke SDOCT DS-1 + Project Noise Models | 300 DPI, 5-panel layout |
| `figures/hard_soft_thresholding.png` | `scripts/generate_thresholding_figure.py` | Exact threshold mathematical equations | 300 DPI, Clean dual-panel plot |

---

## 3. Figures Requiring Manual Drawing

Per university guidelines strictly prohibiting AI-generated diagram creation, the following conceptual figures require manual drafting in PowerPoint, draw.io, Visio, or Figma. Complete engineering specifications (boxes, hierarchy, arrows, equations) have been saved to `results/tables/manual_figure_instructions.md`:

1. **`figures/overall_architecture.png`**: Overall end-to-end framework, dataset bifurcation, DWT/IDWT shrinkage pipeline, baselines, and evaluation metrics.
2. **`figures/homomorphic_pipeline.png`**: Multiplicative speckle model, log-transform, wavelet thresholding, exponential reconstruction.
3. **`figures/dwt_decomposition.png`**: 2D DWT subband filter banks and pyramidal subband structure ($\text{LL}_3, \text{LH}, \text{HL}, \text{HH}$).
4. **`figures/track_a_track_b.png`**: Bifurcated experimental protocol comparing real clinical OCT vs synthetic noise sweeps.
5. **`figures/dataset_experimental_tracks.png`**: Duke MSBTD dataset volume structure and experimental track mapping ($45,220$ total evaluations).

---

## 4. Figures Requiring Manual ROI Selection

- **`figures/cnr_roi.png`**: **Manual ROI Figure Required**
- **Rationale:** The pipeline currently calculates CNR using geometric bounding boxes rather than segmented anatomical masks. Fabricating anatomical boundaries programmatically without verified clinical ground truth would be scientifically unsound.
- **Action Required:** Follow the step-by-step instructions in `results/tables/manual_figure_instructions.md` (Section 6) to overlay bounding boxes $\text{ROI}_s$ (retinal layer) and $\text{ROI}_b$ (vitreous background) on `Sparsity_SDOCT_DATASET_2012/1/1_Averaged Image.tif` and save as `figures/cnr_roi.png`.

---

## 5. Recommended Final Figure Filenames & Locations

| Paper Reference Filename | Physical File Location | Status |
|---|---|---|
| `figures/overall_architecture.png` | `figures/overall_architecture.png` | Pending manual drawing |
| `figures/dataset_pair.png` | `figures/dataset_pair.png` | **Present and verified** |
| `figures/noise_models.png` | `figures/noise_models.png` | **Present and verified** |
| `figures/homomorphic_pipeline.png` | `figures/homomorphic_pipeline.png` | Pending manual drawing |
| `figures/dwt_decomposition.png` | `figures/dwt_decomposition.png` | Pending manual drawing |
| `figures/hard_soft_thresholding.png` | `figures/hard_soft_thresholding.png` | **Present and verified** |
| `figures/cnr_roi.png` | `figures/cnr_roi.png` | Pending manual ROI annotation |
| `figures/track_a_track_b.png` | `figures/track_a_track_b.png` | Pending manual drawing |
| `figures/dataset_experimental_tracks.png` | `figures/dataset_experimental_tracks.png` | Pending manual drawing |

---

## 6. Audit of LaTeX Image References & Recommendations

1. **Path Consistency:** The LaTeX draft references images relative to `figures/`. All generated and pending figures are mapped to the top-level `figures/` directory.
2. **Missing Files:** The 5 conceptual diagrams and 1 manual ROI figure are currently missing from `figures/`. The LaTeX document will compile cleanly once the manual diagrams are placed into `figures/`.
3. **No Unintended Renaming:** All filenames strictly match the 9 filenames requested in the LaTeX draft.
