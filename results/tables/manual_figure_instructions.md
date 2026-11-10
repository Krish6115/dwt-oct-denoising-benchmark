# Manual Figure Specifications & Drawing Instructions

Per university instructions prohibiting AI-generated conceptual illustrations, the following figures must be created manually using drawing tools such as **PowerPoint, draw.io, Visio, Figma, or Inkscape**.

This document provides exact, component-level engineering and scientific specifications (boxes, hierarchy, arrows, labels, mathematical notations) so you can create publication-ready IEEE figures.

---

## 1. Figure 1: `overall_architecture.png`
**Title:** Overall OCT Wavelet Denoising and Benchmarking Framework  
**Target Format:** PNG / Vector PDF, width: 3.5 in (single column) or 7.0 in (double column)

### Hierarchy & Layout (Top-to-Bottom Flow):
1. **Top Header Block (Data Input):**
   - Box: `Duke MSBTD Dataset (17 Clinical Volumes)`
   - Bifurcated outputs from data source:
     - Branch 1: `Raw Single B-Scan (Test Image, Low SNR)`
     - Branch 2: `Averaged Reference B-Scan (Ground Truth, High SNR)`
2. **Track Bifurcation Stage:**
   - **Track A Path:** Direct feed of Raw B-scan $\rightarrow$ `Preprocessing & Normalization [0, 1]`
   - **Track B Path:** Averaged Reference $\rightarrow$ `Controlled Synthetic Noise Injection` (Gaussian, Speckle, Poisson, Salt & Pepper at parameter sweeps) $\rightarrow$ `Preprocessing & Normalization`
3. **Core Wavelet Denoising Engine (Central Container):**
   - Step 1: `Log-Transform (Optional Homomorphic Mode: ln(I + eps))`
   - Step 2: `2D Discrete Wavelet Transform (2D DWT)`
     - Annotate wavelets: $\psi \in \{\text{haar}, \text{db2}, \text{db4}, \text{db8}, \text{sym4}, \text{sym8}\}$
     - Levels: $L \in \{1, 2, 3, 4\}$
   - Step 3: `Detail Subband Thresholding Stage`
     - Estimator: $\hat{\sigma} = \text{median}(|\text{HH}_1|) / 0.6745$ (MAD)
     - Strategies: $\lambda \in \{\text{VisuShrink}, \text{SureShrink}, \text{BayesShrink}\}$
     - Modes: $\eta_H(w, \lambda)$ (Hard) or $\eta_S(w, \lambda)$ (Soft)
   - Step 4: `Inverse 2D DWT (2D IDWT)`
   - Step 5: `Exp-Transform (if Homomorphic) & Range Clipping [0, 1]`
4. **Benchmark Baselines (Parallel Comparison):**
   - Box: `Classical Spatial Filters` (Gaussian Filter $\sigma \in \{1.0, 2.0\}$, Median Filter $3\times3, 5\times5$)
   - Box: `MSBTD Dictionary Benchmark`
5. **Evaluation Stage (Bottom Block):**
   - Quantitative Metrics Grid:
     - Full-Reference: $\text{MSE}, \text{PSNR}, \text{SSIM}, \text{Edge Preservation Metric } (\beta)$
     - Clinical / Contrast: $\text{CNR}, \text{ENL}$

---

## 2. Figure 4: `homomorphic_pipeline.png`
**Title:** Homomorphic Wavelet Denoising Pipeline for Multiplicative Speckle Noise  
**Target Format:** Single column width (3.5 in)

### Block Diagram Flow (Left-to-Right):
1. **Input Signal:**
   - Label: `Input OCT Image` $I(x,y) = f(x,y) \cdot \eta_s(x,y)$
   - Subtitle: *Multiplicative speckle model*
2. **Arrow $\rightarrow$ Block 1:**
   - Label: `Logarithmic Transformation`
   - Equation: $g(x,y) = \ln(I(x,y) + \epsilon)$
   - Subtitle: *Converts multiplicative noise to additive noise* $\ln f + \ln \eta_s$
3. **Arrow $\rightarrow$ Block 2:**
   - Label: `Wavelet Transform & Shrinkage`
   - Sub-steps:
     - Forward 2D DWT: $W = \mathcal{W}\{g\}$
     - Noise MAD estimation on HH subband
     - Adaptive subband shrinkage: $\hat{W} = \text{shrink}(W, \lambda)$
     - Reconstruction via IDWT: $\hat{g}(x,y) = \mathcal{W}^{-1}\{\hat{W}\}$
4. **Arrow $\rightarrow$ Block 3:**
   - Label: `Exponential Transformation`
   - Equation: $\hat{I}(x,y) = \exp(\hat{g}(x,y)) - \epsilon$
   - Subtitle: *Returns signal to natural linear intensity space*
5. **Arrow $\rightarrow$ Output Block:**
   - Label: `Denoised Restored OCT Image` $\hat{I}(x,y) \in [0, 1]$

---

## 3. Figure 5: `dwt_decomposition.png`
**Title:** 2D Discrete Wavelet Transform 3-Level Pyramidal Decomposition Structure  
**Target Format:** Single column square layout

### Diagram Visual Specifications:
1. **Filter Bank Row/Column Operations (Top or Side Schematic):**
   - Input Image $x[n_1, n_2]$
   - Row filtering: $h[n]$ (Lowpass) $\rightarrow \downarrow 2$, $g[n]$ (Highpass) $\rightarrow \downarrow 2$
   - Column filtering: $h[n] \rightarrow \downarrow 2$, $g[n] \rightarrow \downarrow 2$
   - Generates four subbands: $\text{LL}_1, \text{LH}_1, \text{HL}_1, \text{HH}_1$.
2. **Recursive 2D Subband Grid (Nested Square Box):**
   - Outer Box Dimensions: $W \times H$ (represents full spatial frequency domain)
   - **Level 1 details (outer quadrant ring):**
     - Top-Right: $\text{HL}_1$ (*Vertical Details / High-Low*)
     - Bottom-Left: $\text{LH}_1$ (*Horizontal Details / Low-High*)
     - Bottom-Right: $\text{HH}_1$ (*Diagonal Details / High-High*)
   - **Level 2 details (inside top-left quadrant):**
     - Top-Right of quadrant: $\text{HL}_2$
     - Bottom-Left of quadrant: $\text{LH}_2$
     - Bottom-Right of quadrant: $\text{HH}_2$
   - **Level 3 details (inside top-left sub-quadrant):**
     - Top-Left: $\text{LL}_3$ (*Approximation Subband - Coarse Scale*)
     - Top-Right: $\text{HL}_3$
     - Bottom-Left: $\text{LH}_3$
     - Bottom-Right: $\text{HH}_3$
3. **Color Coding Recommendation:**
   - Approximation ($\text{LL}_3$): Light green/blue
   - Horizontal detail ($\text{LH}$): Light yellow/orange
   - Vertical detail ($\text{HL}$): Light purple
   - Diagonal detail ($\text{HH}$): Light red/pink (highlight as noise estimation source for MAD $\hat{\sigma}$)

---

## 4. Figure 8: `track_a_track_b.png`
**Title:** Bifurcated Experimental Evaluation Methodology (Track A vs. Track B)  
**Target Format:** Double column width (6.5 - 7.0 in)

### Two-Column Comparative Flow Layout:
```
+---------------------------------------------------------------------------------------------------+
|                                 DUKE SDOCT 2012 BENCHMARK DATASET                                 |
+-------------------------------------------------+-------------------------------------------------+
                                                  |
                 +--------------------------------+--------------------------------+
                 |                                                                 |
                 v                                                                 v
+-------------------------------------------------+ +-------------------------------------------------+
|          TRACK A: REAL CLINICAL OCT             | |        TRACK B: SYNTHETIC NOISE BENCHMARK       |
+-------------------------------------------------+ +-------------------------------------------------+
| Input: 17 Raw Single-Frame B-Scans              | | Input: 17 Averaged High-SNR Reference B-Scans   |
|   (Naturally corrupted by physical speckle)     | |                                                 |
| Reference: Registered Multi-Frame Averaged B-Scan| | Synthetic Noise Injections (Controlled):        |
|                                                 | |   * Gaussian (sigma in [0.01, 0.10])            |
| Pipeline:                                       | |   * Speckle Multiplicative (var in [0.01, 0.10])|
|   * Standard 2D DWT                             | |   * Poisson Shot Noise (peak in [1.0, 1000.0])  |
|   * Homomorphic Log-DWT Pipeline                | |   * Salt & Pepper Impulse (amt in [0.01, 0.10]) |
|                                                 | |                                                 |
| Parameter Space (144 configurations / dataset):  | | Parameter Space (2,304 configurations / dataset):|
|   * 6 Wavelets x 4 Levels x 2 Modes x 3 Rules   | |   * 16 Noise Conditions x 144 Wavelet Configs   |
|                                                 | |                                                 |
| Primary Objectives:                             | | Primary Objectives:                             |
|   * Assess real in-vivo speckle reduction       | |   * Controlled noise robustness evaluation      |
|   * Contrast & structural layer preservation    | |   * Ground-truth PSNR/SSIM convergence analysis |
|   * Clinical metric validation (CNR, ENL)       | |   * Sensitivity to known noise distributions    |
+-------------------------------------------------+ +-------------------------------------------------+
```

---

## 5. Figure 9: `dataset_experimental_tracks.png`
**Title:** Dataset Organization, Patient Distribution, and Experimental Workflow Mapping  
**Target Format:** Single or double column width

### Diagram Structure:
1. **Dataset Hierarchy Tree:**
   - Root: `Duke University SDOCT Dataset (2012)`
   - Subjects: `17 Subject Datasets (Patients / Eyes)`
   - Volume Specification: `Spectralis SDOCT, ~970 x 520 px per B-scan, 8-bit depth`
2. **Data Structure per Dataset ID:**
   - Raw Acquisition: `[ID]_Raw Image.tif` (1 Single-frame acquisition)
   - High-SNR Acquisition: `[ID]_Averaged Image.tif` (Hardware/software averaged)
   - Benchmark Baseline: `S_MSBTD result.tif` (Duke reference sparse dictionary result)
3. **Mapping to Experiments:**
   - Table / Card Layout showing:
     - Datasets 1 to 17 $\rightarrow$ Full Track A execution ($17 \times 144 \times 2 = 4,964$ total runs including baselines)
     - Datasets 1 to 17 $\rightarrow$ Full Track B execution ($17 \times 2304 + \text{baselines} = 40,256$ total runs)
     - Total Empirical Sweep: **45,220 total validated experiment evaluations**.

---

## 6. Figure 7: `cnr_roi.png` (Manual ROI Placement Guidance)
**Title:** Region-of-Interest (ROI) Selection for Contrast-to-Noise Ratio (CNR) & ENL  
**Target Format:** Single column image overlay

### Why Manual Placement is Required:
The codebase includes default heuristic bounding boxes (`middle 40% height` for retinal signal, `top 15% height` for vitreous background). To ensure high scientific integrity and prevent arbitrary bounding boxes from misrepresenting retinal anatomical layers (e.g., ILM, ONL, RPE), you must annotate a selected Duke B-scan (e.g., Dataset 1 or Dataset 5) with anatomically accurate boxes.

### Step-by-Step Drawing Instructions for `figures/cnr_roi.png`:
1. Open `Sparsity_SDOCT_DATASET_2012/1/1_Averaged Image.tif` in your drawing tool / image editor.
2. Overlay two distinct, clean rectangular bounding boxes:
   - **Foreground / Signal ROI (Box 1):**
     - Color: Solid Bright Green or Cyan (`#00FF00` or `#00FFFF`), border width: 2 pt.
     - Location: Over high-contrast, structured retinal layers (e.g., around RPE and photoreceptor layers in the central foveal / parafoveal region).
     - Label: Text label `ROI_s (Retinal Signal Layer)`.
   - **Background / Noise ROI (Box 2):**
     - Color: Solid Bright Yellow or Orange (`#FFCC00` or `#FF6600`), border width: 2 pt.
     - Location: Homogeneous, non-reflective vitreous region above the inner limiting membrane (ILM).
     - Label: Text label `ROI_b (Vitreous Background)`.
3. Include a small inset legend in the figure:
   - Formula callout: $\text{CNR} = \frac{|\mu_s - \mu_b|}{\sqrt{\sigma_s^2 + \sigma_b^2}}$
   - Formula callout: $\text{ENL} = \frac{\mu_b^2}{\sigma_b^2}$
4. Save the resulting composite image as `figures/cnr_roi.png` at 300 DPI.
