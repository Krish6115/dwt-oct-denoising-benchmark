# Figure Status Report (IEEE Paper Draft)

This report details the audit and status of the 9 required figures referenced in the IEEE paper draft.

---

## Status Summary of Required Figures

| # | LaTeX Reference Filename | Exists? | Valid Image? | Scientific Correctness | Real Data Source | Publication Quality? | Needs Regen? | Manual Drawing Required? | Status |
|---|--------------------------|:-------:|:------------:|:----------------------:|:----------------:|:--------------------:|:------------:|:------------------------:|:-------|
| 1 | `figures/overall_architecture.png` | No | N/A | N/A | N/A | N/A | No | **Yes** | Manual drawing required |
| 2 | `figures/dataset_pair.png` | **Yes** | Yes (PNG, 300 DPI) | Verified | Authentic Duke Dataset 1 | Yes | No | No | **Ready** (Programmatically generated) |
| 3 | `figures/noise_models.png` | **Yes** | Yes (PNG, 300 DPI) | Verified | Duke Dataset 1 Reference + Noise Models | Yes | No | No | **Ready** (Programmatically generated) |
| 4 | `figures/homomorphic_pipeline.png` | No | N/A | N/A | N/A | N/A | No | **Yes** | Manual drawing required |
| 5 | `figures/dwt_decomposition.png` | No | N/A | N/A | N/A | N/A | No | **Yes** | Manual drawing required |
| 6 | `figures/hard_soft_thresholding.png` | **Yes** | Yes (PNG, 300 DPI) | Verified | Exact Mathematical Formulations | Yes | No | No | **Ready** (Programmatically generated) |
| 7 | `figures/cnr_roi.png` | No | N/A | N/A | N/A | N/A | No | **Yes** | **Manual ROI selection required** |
| 8 | `figures/track_a_track_b.png` | No | N/A | N/A | N/A | N/A | No | **Yes** | Manual drawing required |
| 9 | `figures/dataset_experimental_tracks.png` | No | N/A | N/A | N/A | N/A | No | **Yes** | Manual drawing required |

---

## Detailed Evaluation per Figure

### 1. `figures/overall_architecture.png`
- **Category:** Conceptual Architecture Diagram
- **Exists:** No
- **Status:** **Manual Drawing Required**
- **Notes:** Must depict the end-to-end framework: Duke MSBTD Dataset ingestion, bifurcated Track A (Real OCT) and Track B (Synthetic Noise), Preprocessing, 2D Discrete Wavelet Transform, Thresholding shrinkage stage, Inverse DWT reconstruction, and quantitative evaluation (MSE, PSNR, SSIM, CNR, ENL, Edge Preservation).

### 2. `figures/dataset_pair.png`
- **Category:** Real OCT Data Figure
- **Exists:** Yes (`figures/dataset_pair.png`)
- **Generation Script:** `scripts/generate_dataset_pair_figure.py`
- **Source Data:** Duke MSBTD Dataset 1 (`1_Raw Image.tif` & `1_Averaged Image.tif`)
- **Dimensions:** 2883 x 1284 pixels @ 300 DPI
- **Scientific Correctness:** Verified. Identical spatial framing ($970 \times 520$), natural 8-bit grayscale mapping, authentic single-frame noisy B-scan vs multi-frame registered averaged ground truth.
- **Status:** **Ready for LaTeX embedding**.

### 3. `figures/noise_models.png`
- **Category:** Real Data + Mathematical Noise Models
- **Exists:** Yes (`figures/noise_models.png`)
- **Generation Script:** `scripts/generate_noise_models_figure.py`
- **Source Data:** Duke MSBTD Dataset 1 Averaged Reference + `src/noise_models.py`
- **Panels:**
  - (a) Averaged Reference (Clean Ground Truth)
  - (b) Gaussian additive noise ($\sigma = 0.05$)
  - (c) Speckle multiplicative noise ($\sigma_v^2 = 0.05$)
  - (d) Poisson shot noise ($\text{Peak} = 10.0$)
  - (e) Salt-and-Pepper impulse noise ($p = 0.05$)
- **Reproducibility:** Seed fixed to `42` matching `configs/experiment_config.yaml`.
- **Dimensions:** 5282 x 1033 pixels @ 300 DPI
- **Status:** **Ready for LaTeX embedding**.

### 4. `figures/homomorphic_pipeline.png`
- **Category:** Conceptual Signal Processing Diagram
- **Exists:** No
- **Status:** **Manual Drawing Required**
- **Notes:** Must illustrate multiplicative speckle model ($I = R \cdot S$), logarithmic transformation to additive domain ($\ln I = \ln R + \ln S$), DWT decomposition, subband thresholding, IDWT synthesis, and exponential reconstruction ($\exp(\hat{x})$).

### 5. `figures/dwt_decomposition.png`
- **Category:** Conceptual Subband Structure Diagram
- **Exists:** No
- **Status:** **Manual Drawing Required**
- **Notes:** Standard pyramidal 2D DWT subband layout showing LL, LH, HL, HH across levels (e.g., Level 1 to Level 3) with row/column filter bank operations ($h[n]$ lowpass, $g[n]$ highpass, downsampling $\downarrow 2$).

### 6. `figures/hard_soft_thresholding.png`
- **Category:** Mathematical Function Plot
- **Exists:** Yes (`figures/hard_soft_thresholding.png`)
- **Generation Script:** `scripts/generate_thresholding_figure.py`
- **Formulations:**
  - Hard Thresholding: $\eta_H(w, \lambda) = w \cdot \mathbf{1}_{|w| \ge \lambda}$
  - Soft Thresholding: $\eta_S(w, \lambda) = \text{sign}(w) \max(|w| - \lambda, 0)$
- **Visual Design:** High contrast, clear labels for $\pm\lambda$, identity reference line, no clutter.
- **Dimensions:** 2445 x 1092 pixels @ 300 DPI
- **Status:** **Ready for LaTeX embedding**.

### 7. `figures/cnr_roi.png`
- **Category:** Dataset Overlay / Anatomical Annotation
- **Exists:** No
- **Status:** **Manual ROI Figure Required**
- **Scientific Audit:** The codebase currently uses heuristic geometric bounding boxes (`[156:364, 192:776]` for signal and `[10:78, 192:776]` for vitreous background) rather than clinically segmented anatomical ground-truth masks. Per strict university instructions not to invent or fabricate anatomical ROIs, this figure requires manual coordinate selection by the researcher or clinical expert. Instructions are provided in `results/tables/manual_figure_instructions.md`.

### 8. `figures/track_a_track_b.png`
- **Category:** Conceptual Experimental Methodology Diagram
- **Exists:** No
- **Status:** **Manual Drawing Required**
- **Notes:** Depicts the bifurcated experimental evaluation protocol separating Track A (Real clinical OCT pairs without ground truth noise model) and Track B (Synthetic noise injection on high-SNR references with known ground truth).

### 9. `figures/dataset_experimental_tracks.png`
- **Category:** Conceptual Dataset Breakdown & Track Mapping Diagram
- **Exists:** No
- **Status:** **Manual Drawing Required**
- **Notes:** Illustrates the Duke MSBTD 17-dataset hierarchy, B-scan dimensions, and distribution across Track A, Track B, and baseline comparative analysis.
