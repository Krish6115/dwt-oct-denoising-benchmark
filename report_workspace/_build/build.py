import sys, json, csv, os
sys.path.insert(0, ".")
import pandas as pd
from tables import T, AO
from meta import REFS, MISSING_REFS, CORR, QUESTIONS
from content import CH, DIAGRAMS
W = "/mnt/user-data/outputs/report_workspace"
M = json.load(open("/tmp/modules.json"))
cm = json.load(open("/tmp/citemap.json"))

# ---------- citation map csv
rows = []
for r in cm:
    for x in r["cited"].split(","):
        rows.append(dict(page=r["page"], section=r["section"], ref=x.strip(), context=r["context"]))
pd.DataFrame(rows).to_csv(f"{AO}/citation_map.csv", index=False)
cited = sorted({int(r["ref"]) for r in rows})
uncited = [i for i in range(1, 21) if i not in cited]
pd.DataFrame([dict(n=n, paper_entry=e, status=s, finding_or_action=f, cited_in_text=(n in cited)) for n, e, s, f in REFS]).to_csv(f"{AO}/reference_verification.csv", index=False)

# ---------- figures
FIG = [
 ("F01","figures/overall_architecture.png","Conceptual diagram (script-drawn in generate_figures*.py? provenance to confirm)","Paper Fig.1","Ch4 4.14 only as reference; redraw yourselves","Provenance vs instructor rule unresolved"),
 ("F02","figures/dataset_pair.png","Real data figure","scripts/generate_dataset_pair_figure.py","Ch4 4.1 (dataset organisation)","Dataset 1 raw/reference; image content real"),
 ("F03","figures/noise_models.png","Real data + synthetic noise","scripts/generate_noise_models_figure.py","Ch4 4.3","Check that the parameters shown match YAML levels"),
 ("F04","figures/hard_soft_thresholding.png","Plot of formulas","scripts/generate_thresholding_figure.py","Ch4 4.8","Generated from src/thresholding.py"),
 ("F05","figures/track_a_track_b.png","Conceptual diagram (script-drawn)","generate_figures_8_9.py","Ch4 4.2 - redraw yourselves","Provenance to confirm"),
 ("F06","figures/dataset_experimental_tracks.png","Conceptual diagram (script-drawn)","generate_figures_8_9.py","Ch4 4.2 - redraw yourselves","Provenance to confirm"),
 ("F07","figures/cnr_roi.png","Mock ROI illustration","generate_figures.py create_figure_7_mock","Do NOT use as evidence of ROI placement","Boxes shown differ from the experiment ROIs; ENL label formula differs from code"),
 ("F08","results/demo/demo_result.png","Real run output (single demo)","main.py --single","Ch7 qualitative example (state config)","Name of dataset/config must be stated"),
 ("F09","results/demo/method_comparison.png","Real run output","main.py --single","Ch7 qualitative example",""),
 ("F10","results/demo/wavelet_decomposition.png","Real run output","main.py --single","Ch4 4.5",""),
 ("F11","results/demo/denoised.tif, residual.tif","Real run output (images)","main.py --single","Appendix",""),
 ("F12","results/figures/analysis/psnr_by_level_trackB.png","Plot from CSV","src/visualization.py / analyze_results","Ch7 7.5 (check how aggregated)","Aggregation unit unknown - recompute from A02 before using"),
 ("F13","results/figures/analysis/psnr_by_mode_trackB.png","Plot from CSV","same","Ch7","same"),
 ("F14","results/figures/analysis/psnr_by_noisetype_trackB.png","Plot from CSV","same","Ch7 7.10","same"),
 ("F15","results/figures/analysis/psnr_by_strategy_trackB.png","Plot from CSV","same","Ch7 7.9","same"),
 ("F16","results/figures/analysis/psnr_by_wavelet_trackB.png","Plot from CSV","same","Ch7 7.6","same"),
 ("F17","results/figures/analysis/psnr_trackA_vs_trackB.png","Plot from CSV","same","Ch7","same"),
 ("F18","results/figures/analysis/ssim_by_wavelet_trackB.png","Plot from CSV","same","Ch7 7.6","same"),
 ("F19","results/figures/track_a/ds*_haar_L1_hard_visu.png (17) + ds1/5/10 L2 (3)","Real result panels (20 files)","experiment_runner","Appendix / one example in Ch7","All haar hard visu: they show one configuration, not the best"),
 ("F20","results/figures/track_b/ds1_<noise>_<level>.png (16)","Real result panels","experiment_runner","Ch7 7.5 example (dataset 1 only)",""),
 ("F21","P_code_Final_Code for publication/ (MATLAB GUI)","Original dataset software (not our UI)","Duke/Hunan MSBTD authors","Ch3 3.1 as existing approach only; do not call it our UI","Any screenshot must be labelled as the original software"),
 ("F-new","(to be made by you) ROI overlay on a real image","Placeholder","-","Ch4 4.12 / Ch7 7.13","D6"),
 ("F-new","(to be made by you) metric-vs-level plots from A02 tables","Placeholder","-","Ch7","Draw with your own plotting code"),
 ("F-new","(to be provided) screenshots / presentation material","Placeholder","-","Appendix","None supplied"),
]
fig_md = ["| ID | File | Type | Source | Recommended placement | Note |", "|---|---|---|---|---|---|"] + ["| " + " | ".join(r) + " |" for r in FIG]
pd.DataFrame(FIG, columns=["id","file","type","source","placement","note"]).to_csv(f"{W}/07_Figure_Table_Inventory_figures.csv", index=False)
TAB = [(k, v["title"], v["source"]) for k, v in T.items()]
PLACE = {"counts":"Ch4 4.13 / Ch5 5.6","noisy_A":"Ch7 7.2","methods_A":"Ch7 7.3","paired_A":"Ch7 7.3","A_wavelet":"Ch7 7.6","A_level":"Ch7 7.7","A_threshold_mode":"Ch7 7.8","A_threshold_strategy":"Ch7 7.9","A_homo":"Ch7 7.11","hom_diag":"Ch7 7.11 (diagnostic - label as such)","hom_csv":"Ch7 7.11","roi":"Ch4 4.12 / Ch7 7.13","roi_corr":"Ch7 7.13","msbtd":"Ch7 7.12","B_cond":"Ch7 7.5","B_factors":"Ch7 7.10 / Appendix","best_vs_mean":"Ch7 7.4","integrity":"Ch6 6.6","repro":"Ch6 / Ch5 5.7","runtime":"Ch3 3.6 / Ch5 5.5","dims":"Ch4 4.1","roi_peak":"Appendix (ROI audit)"}

# ---------- 00 README
open(f"{W}/00_README.md","w").write("""# Report workspace (scaffold only)

Nothing in this folder is report prose. It contains structure, evidence, calculations and instructions. You write the narrative and draw the diagrams.

Original project files were not modified: all analysis ran on a copy, and `analysis/outputs/A09_source_manifest.csv` lists the SHA-256 of every source file used.

| Path | What it is |
|---|---|
| `01_Report_Scaffold.docx` | Word scaffold: front matter, Ch.1-8, references, appendices; yellow = you write, grey = evidence, blue = instructions |
| `02_Evidence_Checklist.md` | Per section: code / config / CSV / figure / reference evidence |
| `03_Additional_Analyses_Log.md` | Every extra analysis, its script and output files |
| `04_Verified_Results_Summary.md` | Numbers generated from the CSVs (no typed-in values) |
| `05_Paper_Correction_Checklist.md` | Exact corrections to the IEEE paper + reference verification |
| `06_Unresolved_Questions.md` | Missing institutional details and decisions for you |
| `07_Figure_Table_Inventory.md` (+ `_figures.csv`) | Existing figures/tables and where they belong |
| `analysis/scripts/` | A01-A09 scripts + `common.py`, `run_all.py` |
| `analysis/outputs/` | All CSV outputs, `citation_map.csv`, `reference_verification.csv` |
| `_build/` | Scripts that generated these documents from the CSVs |

Re-run the analysis: set `CV_ROOT` to the project folder, then `python run_all.py` (needs numpy, pandas, scipy, PyWavelets, scikit-image, pyyaml).
""")

# ---------- 02 evidence checklist
L = ["# Chapter-wise evidence checklist", "", "Evidence = where to look. `[ ]` = you confirm you have checked it.", ""]
for ch, secs in CH:
    L += [f"## {ch}", ""]
    for s, instr, ev in secs:
        L += [f"### {s}"]
        L += [f"- [ ] {e}" for e in ev] or ["- (no specific evidence file; written from your own understanding)"]
        L += [""]
open(f"{W}/02_Evidence_Checklist.md","w").write("\n".join(L))

# ---------- 03 analyses log
LOG = [
 ("A01","Noisy-input baseline (raw vs averaged; Track B noisy vs clean) for all 17 datasets","A01_trackA_noisy_input_per_dataset/summary.csv; A01_trackB_noisy_input_per_condition/summary.csv"),
 ("A02","Dataset-wise aggregation (mean +/- SD across datasets); factor tables; best-value reproduction","A02_trackA_factor_tables, A02_trackB_factor_tables, A02_trackA_config_means, A02_trackB_config_means, A02_trackA_oracle_best_per_dataset, A02_best_value_reproduction"),
 ("A03","Baselines vs DWT under four selection protocols (oracle, fixed best, leave-one-dataset-out, paper default); paired differences","A03_trackA_protocol_per_dataset/summary, A03_trackA_paired_differences, A03_trackA_selected_configs, A03_trackB_protocol_summary, A03_trackB_paired_vs_best_fixed_baseline"),
 ("A04","MSBTD coverage and comparison (original MATLAB outputs; not re-run)","A04_msbtd_mat_inventory, A04_msbtd_main_coverage, A04_msbtd_metrics_per_dataset, A04_msbtd_vs_others_summary, A04_msbtd_subfolder_files"),
 ("A05","Homomorphic branch diagnostics (implementation behaviour + diagnostic variants, NOT experiments)","A05_homomorphic_diagnostics, A05_homomorphic_summary, A05_homomorphic_vs_standard_from_csv"),
 ("A06","CNR / ENL ROI audit","A06_roi_boxes_and_stats, A06_row_band_profile, A06_metric_correlations"),
 ("A07","Count reconciliation, CSV integrity, validation-subset recompute, runtime","A07_count_reconciliation, A07_csv_integrity, A07_validation_subset_recompute, A07_runtime_summary"),
 ("A08","Reproducibility spot-check (project code re-run on sampled stored rows)","A08_reproducibility_spotcheck, A08_reproducibility_summary"),
 ("A09","Source manifest with SHA-256 of every source file used","A09_source_manifest"),
 ("-","Citation map and reference verification table","citation_map.csv, reference_verification.csv"),
]
L = ["# Additional analyses completed", "", "All scripts: `analysis/scripts/`. All outputs: `analysis/outputs/` (CSV). The original CSVs/results were only read.", "",
     "| ID | Analysis | Output files |", "|---|---|---|"] + [f"| {a} | {b} | {c} |" for a,b,c in LOG]
L += ["", "## Things these analyses did NOT do", "- MSBTD was not re-run; only the supplied outputs were read.", "- Homomorphic code was not changed; A05 diagnostic variants are not results.", "- No full texts of the cited papers were read; only bibliographic records were checked.",
      "- The `.tif` MSBTD outputs are cropped (280 px height) and were not used. Distant/Unregistered sub-folders contain extra files not evaluated (A04_msbtd_subfolder_files.csv lists only the staged `.mat` files)."]
open(f"{W}/03_Additional_Analyses_Log.md","w").write("\n".join(L))

# ---------- 04 verified results
def md_table(t):
    out = [f"### {t['title']}", "", "| " + " | ".join(t["header"]) + " |", "|" + "---|" * len(t["header"])]
    out += ["| " + " | ".join(r) + " |" for r in t["rows"]]
    out += ["", f"_Source: `{t['source']}`._" + (f" {t['note']}" if t["note"] else ""), ""]
    return out
L = ["# Verified results summary", "", "Generated programmatically from `analysis/outputs/*.csv` by `_build/tables.py`. Means are across the 17 datasets unless stated; SD is across datasets (ddof=1).", "",
     "**Reading rules:** (1) 'best observed' = one row; 'fixed best' / 'mean' = across datasets. (2) Parameter combinations are not completed evaluations. (3) Synthetic-noise results are not clinical performance. (4) Reference = high-SNR averaged image (pseudo-ground-truth).", ""]
for k in ["counts","integrity","repro","dims","noisy_A","methods_A","paired_A","best_vs_mean","A_wavelet","A_level","A_threshold_mode","A_threshold_strategy","A_homo","hom_csv","hom_diag","B_cond","B_factors","msbtd","roi","roi_corr","roi_peak","runtime"]:
    L += md_table(T[k])
w = T["B_cond"].get("flag_worse_than_noisy", [])
L += ["## Flags", f"- Track B conditions where the best fixed DWT config has LOWER mean PSNR than the noisy input: {w}.",
      "- Best single fixed DWT config sits at the grid edge (level 4); Gaussian sigma=2 is the largest sigma tested.",
      "- The paper default db4/L3/soft/bayes is below Gaussian sigma=2 on all 17 datasets (Track A PSNR; see paired table).", ""]
open(f"{W}/04_Verified_Results_Summary.md","w").write("\n".join(L))

# ---------- 05 corrections
L = ["# IEEE paper correction checklist (paper NOT edited)", "", "Page numbers refer to `cv_pAPER.pdf` (11 pages).", "",
     "| ID | Page / location | Section | Issue | Evidence | Proposed action |", "|---|---|---|---|---|---|"] + ["| " + " | ".join(c.replace("|","/") for c in r) + " |" for r in CORR]
L += ["", "## Reference verification (bibliographic records only)", "", "| # | Paper entry | Status | Finding / action | Cited in text? |", "|---|---|---|---|---|"]
L += [f"| [{n}] | {e} | {s} | {f} | {'yes' if n in cited else 'NO'} |" for n,e,s,f in REFS]
L += ["", f"Cited references found in text: {cited}. Never cited: {uncited}.", "", "## References missing from the paper's list", ""] + [f"- **{a}** - {b}" for a,b in MISSING_REFS]
L += ["", "## Citation map", "`analysis/outputs/citation_map.csv` lists all 42 in-text citation occurrences (page, section, reference numbers, context). Mapping check for name-based citations: p2 'Lu et al. [6]' and p3 'Zhao et al. [9]' are wrong (see P02, P03). All other in-text names were not individually matched to the bibliography: do this pass yourselves.",
      "", "## Not verified", "- Whether each paper's content is described correctly in your related-work text.", "- DOIs of [13]-[20] (not all have one in the paper).", "- Publisher record of the Fang 2012 dataset paper."]
open(f"{W}/05_Paper_Correction_Checklist.md","w").write("\n".join(L))

# ---------- 06 questions
L = ["# Unresolved questions and missing details", "", "| # | Question / missing item | What is known |", "|---|---|---|"] + [f"| {i+1} | {q} | {a} |" for i,(q,a) in enumerate(QUESTIONS)]
open(f"{W}/06_Unresolved_Questions.md","w").write("\n".join(L))

# ---------- 07 inventory
L = ["# Figure and table inventory", "", "## Existing figures and screenshots", ""] + fig_md + ["", "## Tables generated for the report (from CSV)", "", "| Key | Title | Source | Suggested placement |", "|---|---|---|---|"]
L += [f"| {k} | {t} | {s} | {PLACE.get(k,'')} |" for k,t,s in TAB]
L += ["", "No screenshots or presentation slides were found in the folder. No custom UI exists; the MATLAB GUI is the dataset authors' software."]
open(f"{W}/07_Figure_Table_Inventory.md","w").write("\n".join(L))
pd.DataFrame([(k,t,s,PLACE.get(k,"")) for k,t,s in TAB], columns=["key","title","source","placement"]).to_csv(f"{W}/07_Figure_Table_Inventory_tables.csv", index=False)
json.dump(dict(cited=cited, uncited=uncited), open("/tmp/cited.json","w"))
print("ok", cited, uncited)
