# IEEE paper correction checklist (paper NOT edited)

Page numbers refer to `cv_pAPER.pdf` (11 pages).

| ID | Page / location | Section | Issue | Evidence | Proposed action |
|---|---|---|---|---|---|
| P01 | p10 (Conclusion, left column near end) | V. Conclusion | Stray AI-assistant note: "Note that I've kept the technical terms and proper nouns ... as per the instructions. I've also tried to maintain a similar sentence structure ... more accessible and human-like." | Visible in cv_pAPER.pdf text | Delete the entire note. Also consider whether the surrounding sentences were produced by that process, and rewrite them yourselves. |
| P02 | p2 (Related Work) | II | "Lu et al. [6] proposed the PSCAT" - reference [6] first author is Yao (Lu is the last author). | Publisher record for [6] | Change to "Yao et al. [6]". |
| P03 | p3 (Related Work) | II | "Zhao et al. [9] proposed MFFA-GAN" - reference [9] is Qian and Meng. | Publisher record for [9] | Change to "Qian and Meng [9]". |
| P04 | p10-11 (References) | References | [5] author list does not match the publisher record. | See reference table | Replace with: C. Ge, X. Yu, M. Yuan, B. Su, J. Chen, P. P. Shum, J. Mo, and L. Liu. |
| P05 | p10-11 (References) | References | [13]-[20] are never cited in the text (confirmed against the 42 in-text citation occurrences, citation_map.csv). | analysis/outputs/citation_map.csv | Either cite them where relevant or remove them. IEEE order requires numbering by first appearance. |
| P06 | p10-11 (References) | References | [13]-[18] only partly verified and [19],[20] not found. | reference_verification table | Check each against publisher pages (and DOIs) yourselves. Add DOIs where available. |
| P07 | p1, p2 | Abstract / I / II | The dataset source (Fang et al. 2012) is not in the reference list; the dataset is attributed to [1][6]. | README.md, dataset Readme.txt | Add the dataset paper after verifying it; correct the citation attribution. |
| P08 | p1 (abstract), p3-4 (Fig. 1) | Abstract, Fig. 1 | "Ground truth" wording for the averaged images. | Dataset Readme: averaged image is a multi-frame average and also used to train MSBTD | Use "high-SNR reference" or "pseudo-ground-truth". |
| P09 | p3-4 (Fig. 1) vs p8 (Fig. 5) | Fig. 1 / Fig. 5 | Fig. 1 says "17 Clinical Volumes"; Fig. 5 says "17 Raw Single-Frame B-Scans". The loader reads 17 single raw/averaged B-scan pairs. | results/dataset_inventory.csv | Use one consistent description (17 B-scan image pairs). |
| P10 | p4 (Fig. 1) vs code | Fig. 1 / homomorphic section | Fig. 1 says "Exp-Transform & Range Clipping [0,1]". In the code the homomorphic branch applies a MIN-MAX RESCALE after exp(), whereas the standard branch uses np.clip. | src/wavelet_denoising.py; analysis A05 | Describe what the code does, and disclose the large PSNR gap (A05). Do not describe it as clipping. |
| P11 | p4 (Fig. 1) | Fig. 1 | "MSBTD Dictionary Benchmark Reconstruction" appears in the workflow but no MSBTD results are shown in the paper. | A04 outputs | Either show the MSBTD results (with the non-blind caveat) or remove the box. |
| P12 | p6 (Eq. 12 text) | Threshold section | N is described as "number of coefficients considered"; the code uses the total number of image pixels for the universal threshold. | src/thresholding.py compute_visu_threshold | Re-word to match the code, or note the choice. |
| P13 | p8 (Fig. 5) | Fig. 5 | "144" and "2,304" configurations per dataset: these count DWT parameter combinations only (and, for Track B, 16 noise conditions x 144). | A07_count_reconciliation.csv | State that these are parameter combinations; completed evaluations per dataset are 292 (Track A) and 2,368 (Track B) including homomorphic and baseline runs (see counts table). |
| P14 | Table I | III | Table I does not list the homomorphic on/off factor, although Track A ran both modes. | configs/experiment_config.yaml | Add the factor, or state that homomorphic is a separate branch. |
| P15 | Metrics section | III | Edge preservation is computed and reported in the CSVs and appears in Fig. 1 but is not defined in the metrics text. | src/metrics.py compute_edge_preservation | Add a definition (Pearson correlation of Sobel gradient magnitudes). |
| P16 | p10 (Conclusion) | V | "soft-thresholding strategies" conflates thresholding MODE (hard/soft) and threshold-selection STRATEGY (Visu/Sure/Bayes). | A02 factor tables | Re-word. |
| P17 | p10 (Conclusion) | V | "higher-performing configurations ... deeper levels and soft thresholding" is based on best observed configurations. Dataset-wise means are in A02/A03. | A02, A03 | Support each claim with dataset-wise means, not single best rows. |
| P18 | Abstract / Conclusion | - | Any statement that the work 'demonstrates' transparent/robust denoising must be limited to the reference-based, synthetic-noise setting; baseline comparison (A03) shows Gaussian sigma=2 is within 0.42 dB of the best fixed DWT and beats it in some synthetic conditions. | A03 | Avoid superiority claims; do not claim state-of-the-art. |
| P19 | Fig. 7 (figures/cnr_roi.png) | CNR section | The ROI illustration does not match the ROIs used in the experiments (it was drawn by create_figure_7_mock in generate_figures.py), and its ENL formula label uses background statistics while the code uses the signal ROI. | A06; generate_figures.py | Replace by a figure showing the actual boxes (rows 156:364 / 10:78, cols 192:776) or state clearly that it is schematic. |
| P20 | Paper-wide | - | CNR/ENL claims: fixed boxes are not homogeneous (A06). | A06 | Disclose the limitation; do not call ENL a homogeneous-region measure. |
| P21 | Paper-wide | - | Single synthetic-noise realisation per dataset x condition (seed 42) and one SSIM/PSNR definition; synthetic results are not clinical performance. | experiment_config.yaml | State in the limitations. |
| P22 | Figures 1, 4, 5, 8, 9 (generated) | Figures | figure_completion_report.md says conceptual diagrams were to be drawn manually, but generate_figures.py / generate_figures_8_9.py draw diagrams by script. | results/tables/figure_completion_report.md | Check with your instructor whether script-drawn diagrams are acceptable; draw them yourselves for the report. |
| P23 | p1 author line | Faculty name | Author line reads "Tripti Singh". | Verified spelling | Change to "Tripty Singh". |

## Reference verification (bibliographic records only)

| # | Paper entry | Status | Finding / action | Cited in text? |
|---|---|---|---|---|
| [1] | Abbasi et al., Comput. Biol. Med. 155:106658 (2023) | VERIFIED (publisher/index record) | Matches paper entry. | yes |
| [2] | Darooei et al., Photonics 10(1):11 (2023) | VERIFIED | Matches. | yes |
| [3] | Ahmed et al., J. Imaging 10(4):86 (2024) | VERIFIED (bibliographic data only) | Bibliographic data match. Survey content claims in the paper (e.g. number of studies reviewed) NOT checked against the full text. | yes |
| [4] | Jovanov & Philips, Opt. Express 32(6):10302-10316 (2024) | VERIFIED | Matches. | yes |
| [5] | Ge, Yu, Yuan, Fan, Chen, et al., Biomed. Signal Process. Control 97:106682 (2024) | AUTHOR LIST ERROR | Record lists: Chenkun Ge, Xiaojun Yu, Miao Yuan, Boning Su, Jinna Chen, Perry Ping Shum, Jianhua Mo, Linbo Liu. Paper has 'Z. Fan, M. Chen' - not supported by the record. Correct before reuse. | yes |
| [6] | Yao et al., PSCAT, Biomed. Opt. Express 15(5):2958-2976 (2024) | VERIFIED | Authors Bin Yao, Lujia Jin, Jia-Kui Hu, Yuzhao Liu, Yuepeng Yan, Qing Li, Yan-Ye Lu. In-text p2 says 'Lu et al. [6]' -> should be 'Yao et al.' (Lu is the LAST author). | yes |
| [7] | Yang et al., Photonics 11(6):569 (2024) | VERIFIED | Matches. | yes |
| [8] | Li et al., Appl. Sci. 15(12):6557 (2025) | VERIFIED | Matches. | yes |
| [9] | Qian & Meng, Appl. Sci. 15(12):6697 (2025) | VERIFIED | In-text p3 says 'Zhao et al. [9]' -> should be 'Qian and Meng [9]'. | yes |
| [10] | Yang et al., Biomed. Opt. Express 16(11):4571-4587 (2025) | VERIFIED | Matches. | yes |
| [11] | Zhang et al., Biosensors 16(3):177 (2026) | VERIFIED | Matches. | yes |
| [12] | Bepery et al., Diagnostics 16(3):420 (2026) | VERIFIED | Matches. | yes |
| [13] | Wei et al., J. Mod. Opt. 70(2):124-141 (2023) | PARTLY CHECKED | A title record was found only through search results; authors/volume/pages/DOI not read from a publisher page. Verify manually. Also NEVER CITED in the text. | NO |
| [14] | Fang et al., Heliyon 9(7):e17735 (2023) | PARTLY CHECKED | As [13]. NEVER CITED. | NO |
| [15] | Schottenhamml et al., SSN2V, Sci. Rep. 13:10382 (2023) | PARTLY CHECKED | As [13]. NEVER CITED. | NO |
| [16] | Ge et al., Self2Self, Biomed. Opt. Express 15(2):1233-1252 (2024) | PARTLY CHECKED | Author list matches the record found; journal/volume/pages not confirmed. NEVER CITED. | NO |
| [17] | Juneja et al., Comput. Electr. Eng. 108:108708 (2023) | PARTLY CHECKED | As [13]. NEVER CITED. | NO |
| [18] | Wu, Gao, Bian, Opt. Lett. 48(19):4945-4948 (2023) | PARTLY CHECKED | As [13]. NEVER CITED. | NO |
| [19] | Li et al., Biomed. Signal Process. Control 113:108916 (2026) | NOT FOUND | No record found by search. Verify the entry exists before citing. NEVER CITED. | NO |
| [20] | Chen et al., PSB-DSN, Biomed. Opt. Express 17(2):734-754 (2026) | NOT FOUND | No record found by search. Verify the entry exists before citing. NEVER CITED. | NO |

Cited references found in text: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]. Never cited: [13, 14, 15, 16, 17, 18, 19, 20].

## References missing from the paper's list

- **Fang L., Li S., et al., 2012, Biomed. Opt. Express 3(5):927-942 (Duke MSBTD / sparsity-based SD-OCT denoising)** - Dataset source, taken from the project README and the dataset Readme.txt. Publisher record NOT checked. Missing from the paper's reference list; paper cites the dataset only as [1][6], which are Abbasi et al. and Yao et al. - neither is the dataset paper.
- **Donoho & Johnstone 1994, Biometrika 81(3):425-455 (VisuShrink / universal threshold)** - Cited in code docstrings (src/thresholding.py). Not in paper's list. Publisher record not checked.
- **Donoho & Johnstone 1995, JASA 90(432):1200-1224 (SureShrink)** - Cited in code docstrings. Not checked.
- **Chang, Yu & Vetterli 2000, IEEE Trans. Image Process. 9(9):1532-1546 (BayesShrink)** - Cited in code docstrings. Not checked.
- **SSIM (Wang et al., 2004), PyWavelets, scikit-image, NumPy/SciPy** - Tools/metrics used by the code; add the references you decide to cite and verify them yourself.

## Citation map
`analysis/outputs/citation_map.csv` lists all 42 in-text citation occurrences (page, section, reference numbers, context). Mapping check for name-based citations: p2 'Lu et al. [6]' and p3 'Zhao et al. [9]' are wrong (see P02, P03). All other in-text names were not individually matched to the bibliography: do this pass yourselves.

## Not verified
- Whether each paper's content is described correctly in your related-work text.
- DOIs of [13]-[20] (not all have one in the paper).
- Publisher record of the Fang 2012 dataset paper.