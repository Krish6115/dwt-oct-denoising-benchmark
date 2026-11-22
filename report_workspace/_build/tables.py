"""Builds all numeric evidence tables from analysis/outputs/*.csv (no typed-in numbers)."""
import pandas as pd, numpy as np, json
from pathlib import Path
AO = Path("/mnt/user-data/outputs/report_workspace/analysis/outputs")
R = lambda n: pd.read_csv(AO / n)
def ms(m, s, nd=2): return f"{m:.{nd}f} ± {s:.{nd}f}"
def pf(p): return "n/a" if pd.isna(p) else f"{p:.1e}"
T = {}   # key -> dict(title, header, rows, source, note)

def add(key, title, header, rows, source, note=""):
    T[key] = dict(title=title, header=header, rows=[[str(c) for c in r] for r in rows], source=source, note=note)

# ---- counts
c = R("A07_count_reconciliation.csv")
rows = []
for r in c.itertuples():
    if str(r.item).startswith("paper"):
        rows.append([r.item, f"{int(r.from_YAML_experiment_config)} (YAML)", f"{int(r.observed_in_CSV)} (paper figure)", r.note])
    else:
        obs = "" if pd.isna(r.observed_in_CSV) or r.observed_in_CSV == "" else str(int(float(r.observed_in_CSV)))
        rows.append([r.item, str(int(r.from_YAML_experiment_config)), obs or "-", "match" if str(r.equal) == "True" else ""])
add("counts", "Experiment counts: YAML vs CSV vs paper", ["Item", "From YAML/code", "Observed / paper", "Note"], rows, "A07_count_reconciliation.csv",
    "One evaluation = one CSV row. Baseline filters are counted as evaluations. Track B has no homomorphic runs.")

# ---- noisy input
n = R("A01_trackA_noisy_input_per_dataset.csv")
M = ["MSE", "PSNR", "SSIM", "edge_preservation", "CNR", "ENL"]
rows = [[m, ms(n[m].mean(), n[m].std(ddof=1), 4 if m == "MSE" else 3), f"{n[m].min():.4f}" if m == "MSE" else f"{n[m].min():.3f}", f"{n[m].max():.4f}" if m == "MSE" else f"{n[m].max():.3f}"] for m in M]
add("noisy_A", "Track A noisy-input baseline (raw image vs averaged reference), 17 datasets", ["Metric", "Mean ± SD across datasets", "Min", "Max"], rows, "A01_trackA_noisy_input_per_dataset.csv / _summary.csv")

# ---- Track A methods
S = R("A03_trackA_protocol_summary.csv").set_index("method")
label = {
 "noisy_input": ("Noisy input (no denoising)", "-"),
 "gaussian_filter(sigma=1.0)": ("Gaussian filter sigma=1", "fixed filter"),
 "gaussian_filter(sigma=2.0)": ("Gaussian filter sigma=2", "fixed filter"),
 "median_filter(size=3)": ("Median filter 3x3", "fixed filter"),
 "median_filter(size=5)": ("Median filter 5x5", "fixed filter"),
 "DWT_mean_all_144": ("DWT, mean over all 144 standard configs", "arbitrary choice (expected value)"),
 "DWT_default_db4_L3_soft_bayes": ("DWT db4 / L3 / soft / Bayes", "fixed; config named in README & validation_review"),
 "DWT_fixed_PSNR": ("DWT best single fixed config by mean PSNR", "fixed; chosen using all 17 datasets"),
 "DWT_LOO_PSNR": ("DWT leave-one-dataset-out (PSNR)", "fixed; chosen on other 16 datasets"),
 "DWT_oracle_PSNR": ("DWT best config per dataset by PSNR", "ORACLE: chosen per image using the reference"),
 "DWT_oracle_SSIM": ("DWT best config per dataset by SSIM", "ORACLE: chosen per image using the reference"),
}
rows = []
for k, (lab, how) in label.items():
    r = S.loc[k]; rows.append([lab, how, ms(r.PSNR_mean, r.PSNR_sd), ms(r.SSIM_mean, r.SSIM_sd, 3), ms(r.MSE_mean, r.MSE_sd, 4), ms(r.edge_preservation_mean, r.edge_preservation_sd, 3), ms(r.CNR_mean, r.CNR_sd, 3), ms(r.ENL_mean, r.ENL_sd)])
sel = R("A03_trackA_selected_configs.csv")
fx = sel[sel.protocol == "fixed_PSNR"].config.iloc[0]
add("methods_A", "Track A: noisy input vs fixed filters vs DWT selection protocols (standard branch, mean ± SD across 17 datasets)",
    ["Method", "Selection", "PSNR (dB)", "SSIM", "MSE", "Edge pres.", "CNR", "ENL"], rows, "A03_trackA_protocol_summary.csv",
    f"Best single fixed DWT configuration = {fx} (sym8, level 4 = maximum level tested). The same configuration was selected in every leave-one-out fold (A03_trackA_selected_configs.csv). Gaussian sigma=2 is also the largest sigma tested.")

# ---- paired differences
P = R("A03_trackA_paired_differences.csv")
rows = []
for x in ["DWT_fixed_PSNR", "DWT_LOO_PSNR", "DWT_oracle_PSNR", "DWT_default_db4_L3_soft_bayes", "DWT_mean_all_144"]:
    for y in ["gaussian_filter(sigma=2.0)", "noisy_input"]:
        for m in ["PSNR", "SSIM"]:
            r = P[(P.x == x) & (P.y == y) & (P.metric == m)].iloc[0]
            rows.append([x, y, m, ms(r.mean_diff, r.sd_diff, 3), f"{int(r.n_datasets_x_better)}/{int(r.n_datasets)}", pf(r.wilcoxon_p_exploratory)])
for x in ["gaussian_filter(sigma=2.0)", "median_filter(size=5)"]:
    for m in ["PSNR", "SSIM"]:
        r = P[(P.x == x) & (P.y == "noisy_input") & (P.metric == m)].iloc[0]
        rows.append([x, "noisy_input", m, ms(r.mean_diff, r.sd_diff, 3), f"{int(r.n_datasets_x_better)}/{int(r.n_datasets)}", pf(r.wilcoxon_p_exploratory)])
add("paired_A", "Track A paired differences across datasets (x minus y)", ["x", "y", "Metric", "Mean diff ± SD", "Datasets x better", "Wilcoxon p (exploratory)"], rows, "A03_trackA_paired_differences.csv",
    "Paired by dataset (n=17). p-values are exploratory descriptives, not corrected for multiple comparisons.")

# ---- factor tables
F = R("A02_trackA_factor_tables.csv")
def fac(scope, factor):
    d = F[(F.scope == scope) & (F.factor == factor)]
    return [[str(r.value), ms(r.PSNR_mean, r.PSNR_sd), ms(r.SSIM_mean, r.SSIM_sd, 3), ms(r.edge_preservation_mean, r.edge_preservation_sd, 3), ms(r.CNR_mean, r.CNR_sd, 3), ms(r.ENL_mean, r.ENL_sd)] for r in d.itertuples()]
for factor, nm in [("wavelet", "wavelet family"), ("level", "decomposition level"), ("threshold_mode", "thresholding mode"), ("threshold_strategy", "threshold-selection method")]:
    add(f"A_{factor}", f"Track A standard DWT by {nm} (per-dataset mean over the other factors, then mean ± SD across 17 datasets)", [factor, "PSNR (dB)", "SSIM", "Edge pres.", "CNR", "ENL"], fac("standard_dwt", factor), "A02_trackA_factor_tables.csv")
h = F[(F.scope == "both") & (F.factor == "homomorphic")]
add("A_homo", "Track A standard vs homomorphic DWT (mean over all 144 configs per dataset, then mean ± SD across datasets)", ["homomorphic", "PSNR (dB)", "SSIM", "Edge pres.", "CNR", "ENL"],
    [[str(r.value), ms(r.PSNR_mean, r.PSNR_sd), ms(r.SSIM_mean, r.SSIM_sd, 3), ms(r.edge_preservation_mean, r.edge_preservation_sd, 3), ms(r.CNR_mean, r.CNR_sd, 3), ms(r.ENL_mean, r.ENL_sd)] for r in h.itertuples()], "A02_trackA_factor_tables.csv")

# ---- homomorphic diagnostics
H = R("A05_homomorphic_summary.csv")
rows = [[f"{r.wavelet}/L{int(r.level)}/{r.threshold_mode}/{r.threshold_strategy}", f"{r.PSNR_standard_mean:.2f}", f"{r.PSNR_homo_pipeline_mean:.2f}", f"{r.pre_rescale_max_mean:.2f}", f"{r.pre_rescale_mean_mean:.3f}",
         f"{r.DIAG_PSNR_exp_clipped_no_minmax_mean:.2f}", f"{r.DIAG_PSNR_oracle_affine_mean:.2f}"] for r in H.itertuples()]
add("hom_diag", "Homomorphic branch: pipeline PSNR and DIAGNOSTIC variants (4 configs x 17 datasets; means)", ["Config", "PSNR standard", "PSNR homomorphic (as implemented)", "Max of exp output before min-max rescale", "Mean of exp output", "DIAG: exp output clipped, no rescale", "DIAG: best affine intensity fit (oracle)"], rows, "A05_homomorphic_diagnostics.csv / _summary.csv",
    "DIAG columns are diagnostics to locate error sources; they are NOT project results and must not be reported as experiments. Raw images contain exact-zero pixels (mean 5.5% of pixels) -> log(0+1e-7) = -16.1.")
Hc = R("A05_homomorphic_vs_standard_from_csv.csv")
add("hom_csv", "Homomorphic minus standard, all 144 configs x 17 datasets (stored CSV)", ["Metric", "Mean diff ± SD across datasets", "% of 2,448 paired runs where homomorphic is better"],
    [[r.metric, ms(r.mean_diff_homo_minus_standard, r.sd_across_datasets, 3), f"{r.pct_of_144x17_pairs_homo_better:.2f}"] for r in Hc.itertuples()], "A05_homomorphic_vs_standard_from_csv.csv")

# ---- ROI
roi = R("A06_roi_boxes_and_stats.csv")
cols = [("ref_sig_mean", "Signal-box mean intensity (reference)"), ("ref_sig_CV", "Signal-box coefficient of variation (reference)"), ("ref_bg_mean", "Background-box mean intensity (reference)"), ("ref_bg_p95", "Background-box 95th percentile (reference)"),
        ("ref_frac_signal_box_below_bg_p95", "Share of signal-box pixels <= background-box p95 (reference)"), ("ref_CNR", "CNR of the reference itself"), ("ref_ENL_signal_box", "ENL of the reference in signal box"), ("raw_ENL_signal_box", "ENL of the raw image in signal box")]
add("roi", "CNR/ENL region audit across 17 datasets (fixed boxes: signal rows 156:364 cols 192:776; background rows 10:78 cols 192:776)", ["Quantity", "Mean", "Min", "Max"], [[lab, f"{roi[c_].mean():.3f}", f"{roi[c_].min():.3f}", f"{roi[c_].max():.3f}"] for c_, lab in cols], "A06_roi_boxes_and_stats.csv")
cc = R("A06_metric_correlations.csv")
rows = [[r.metric_x, r.metric_y, f"{r.mean_spearman_over_datasets:.3f}", "" if pd.isna(r.sd) else f"{r.sd:.3f}"] for r in cc.itertuples()]
add("roi_corr", "How CNR / ENL move with other metrics across the 144 standard Track A configs (Spearman, per dataset, then mean)", ["x", "y", "Mean Spearman (or share)", "SD across datasets"], rows, "A06_metric_correlations.csv")

# ---- MSBTD
Ms = R("A04_msbtd_vs_others_summary.csv"); Ms = Ms[Ms.method != "---"].dropna(subset=["PSNR_mean"]).drop_duplicates(subset=["method"])
add("msbtd", "Pre-computed original MSBTD outputs vs others (same 17 datasets; mean ± SD)", ["Method", "n", "PSNR (dB)", "SSIM", "Edge pres.", "CNR", "ENL"],
    [[r.method, int(r.n_datasets), ms(r.PSNR_mean, r.PSNR_sd), ms(r.SSIM_mean, r.SSIM_sd, 3), ms(r.edge_preservation_mean, r.edge_preservation_sd, 3), ms(r.CNR_mean, r.CNR_sd, 3), ms(r.ENL_mean, r.ENL_sd)] for r in Ms.itertuples()], "A04_msbtd_vs_others_summary.csv",
    "minmax = DA rescaled to [0,1] as in main.py cmd_single (reproduces results/demo/msbtd_metrics.json). native_255 = DA/255 like the DWT outputs. MSBTD was trained with the averaged image of the same dataset (dataset Readme.txt), so this is not a blind comparison. MSBTD was NOT re-run.")

# ---- Track B per condition
B = R("A03_trackB_protocol_summary.csv"); CB = R("A02_trackB_config_means.csv")
rows = []
for (nt, nl), g in B.groupby(["noise_type", "noise_level"], sort=False):
    g = g.set_index("method")
    bases = [m for m in g.index if m.startswith("gaussian") or m.startswith("median")]
    bb = max(bases, key=lambda m: g.loc[m, "PSNR_mean"])
    cfgs = CB[(CB.noise_type == nt) & (CB.noise_level == nl)].sort_values("PSNR_mean", ascending=False).iloc[0]
    rows.append([nt, nl, f"{g.loc['noisy_input','PSNR_mean']:.2f}", f"{g.loc['noisy_input','SSIM_mean']:.3f}", f"{bb.replace('_filter','')}: {g.loc[bb,'PSNR_mean']:.2f}", f"{g.loc[bb,'SSIM_mean']:.3f}",
                 f"{cfgs.wavelet}/L{int(cfgs.level)}/{cfgs.threshold_mode}/{cfgs.threshold_strategy}", f"{cfgs.PSNR_mean:.2f}", f"{cfgs.SSIM_mean:.3f}", f"{g.loc['DWT_oracle_PSNR','PSNR_mean']:.2f}"])
rows.sort(key=lambda r: (r[0], float(r[1])))
add("B_cond", "Track B per noise condition: noisy input vs best fixed filter vs best fixed DWT config (means over 17 datasets)",
    ["Noise", "Level", "Noisy PSNR", "Noisy SSIM", "Best fixed filter: PSNR", "its SSIM", "Best fixed DWT config (by PSNR)", "PSNR", "SSIM", "DWT oracle PSNR"], rows, "A03_trackB_protocol_summary.csv, A02_trackB_config_means.csv",
    "'Best' filter/config is chosen by mean PSNR over the 17 datasets within each condition (pool: 4 filters vs 144 DWT configs). One noise realisation per dataset and condition.")
worse = [(r[0], r[1]) for r in rows if float(r[7]) < float(r[2])]
T["B_cond"]["flag_worse_than_noisy"] = worse

# ---- Track B factors
FB = R("A02_trackB_factor_tables.csv")
rows = []
for r in FB[FB.factor.isin(["wavelet", "level", "threshold_mode", "threshold_strategy"])].itertuples():
    rows.append([r.noise_type, r.factor, str(r.value), ms(r.PSNR_mean, r.PSNR_sd), ms(r.SSIM_mean, r.SSIM_sd, 3)])
add("B_factors", "Track B factor effects by noise type (mean over noise levels and other factors per dataset, then mean ± SD across datasets)", ["Noise", "Factor", "Value", "PSNR (dB)", "SSIM"], rows, "A02_trackB_factor_tables.csv")

# ---- best single vs mean
a = pd.read_csv("/mnt/user-data/uploads/Computer Vision/results/tables/full_track_a_results.csv")
rep = R("A02_best_value_reproduction.csv")
rows = []
for r in rep.itertuples():
    if r.metric in ("PSNR", "SSIM") and r.track == "track_a":
        rows.append([f"Track A best {r.metric}", f"{r.recomputed_value:.4f}", f"single row: dataset {int(r.recomputed_dataset)}, {str(r.recomputed_cfg).replace('/real_oct/nan','')}", ])
rows.append(["Track A fixed best DWT, mean over 17 datasets: PSNR", f"{S.loc['DWT_fixed_PSNR','PSNR_mean']:.4f}", "mean across datasets, one fixed config"])
rows.append(["Track A fixed best DWT, mean over 17 datasets: SSIM", f"{S.loc['DWT_fixed_PSNR','SSIM_mean']:.4f}", "mean across datasets, one fixed config"])
add("best_vs_mean", "Single best value vs dataset-mean performance (Track A)", ["Quantity", "Value", "What it is"], rows, "A02_best_value_reproduction.csv, A03_trackA_protocol_summary.csv")

# ---- integrity
I = R("A07_csv_integrity.csv")
add("integrity", "Result-file integrity checks", ["Track", "Check", "Value"], [[r.track, r.check, r.value] for r in I.itertuples()], "A07_csv_integrity.csv")
sp = R("A08_reproducibility_summary.csv")
add("repro", "Recompute spot-check (project code re-run on randomly sampled stored rows)", ["Track", "Rows recomputed", "Max |recomputed - stored| over all metrics", "Rows with diff > 1e-6"], [[r.track, int(r.rows), f"{r.max_abs_diff:.2e}", int(r.rows_over_1e6)] for r in sp.itertuples()], "A08_reproducibility_summary.csv")

# ---- runtime
rt = R("A07_runtime_summary.csv")
add("runtime", "Recorded per-evaluation runtime (runtime_sec in the CSVs; machine specs not recorded)", ["Track", "Group", "n", "Mean s", "Median s", "Max s", "Sum s"],
    [[r.track, r.group, int(r.n), f"{r.mean_s:.3f}", f"{r.median_s:.3f}", f"{r.max_s:.3f}", f"{r.sum_s:.0f}"] for r in rt.itertuples()], "A07_runtime_summary.csv")

# ---- dataset dims
add("dims", "Image sizes (from loader)", ["Quantity", "Min", "Max"], [["Height (px)", int(n.height.min()), int(n.height.max())], ["Width (px)", int(n.width.min()), int(n.width.max())]], "A01_trackA_noisy_input_per_dataset.csv")

# ---- retina position vs boxes
pr = R("A06_row_band_profile.csv")
rows = []
for ds, g in pr.groupby("dataset_id"):
    top = g.sort_values("ref_mean_intensity", ascending=False).iloc[0]
    rows.append([ds, f"{int(top.row_start)}-{int(top.row_end)}", f"{top.ref_mean_intensity:.3f}", f"{top.in_signal_box_fraction:.2f}", f"{top.in_bg_box_fraction:.2f}"])
add("roi_peak", "Brightest 5%-height band of the reference (column span of the signal box) and its overlap with the two boxes", ["Dataset", "Rows", "Mean intensity", "Fraction inside signal box", "Fraction inside background box"], rows, "A06_row_band_profile.csv",
    "Numeric position check only; whether a band is 'retina' is for the team to judge by viewing the images.")
if __name__ == "__main__":
    for k, v in T.items(): print(k, len(v["rows"]))
    print(T["B_cond"].get("flag_worse_than_noisy"))
    print(T["roi_peak"]["rows"])
