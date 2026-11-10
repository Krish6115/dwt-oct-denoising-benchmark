import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import os
import shutil

# Paths
results_dir = Path("results/tables")
figures_dir = Path("results/figures/analysis")
figures_dir.mkdir(parents=True, exist_ok=True)

# 1. Rename files if needed
a_src = results_dir / "track_a_results.csv"
b_src = results_dir / "track_b_results.csv"
a_dst = results_dir / "full_track_a_results.csv"
b_dst = results_dir / "full_track_b_results.csv"

if a_src.exists(): shutil.move(a_src, a_dst)
if b_src.exists(): shutil.move(b_src, b_dst)

if not a_dst.exists() or not b_dst.exists():
    print("Error: Full sweep CSVs not found.")
    exit(1)

# Load data
df_a = pd.read_csv(a_dst)
df_b = pd.read_csv(b_dst)

# Convert metrics to numeric
metrics = ['PSNR', 'SSIM', 'MSE', 'CNR', 'ENL', 'edge_preservation']
for m in metrics:
    if m in df_a.columns: df_a[m] = pd.to_numeric(df_a[m], errors='coerce')
    if m in df_b.columns: df_b[m] = pd.to_numeric(df_b[m], errors='coerce')

df_a_wav = df_a[df_a['method'] == 'wavelet'].copy()
df_b_wav = df_b[df_b['method'] == 'wavelet'].copy()

# ==============================================================================
# Aggregate Statistics
# ==============================================================================
a_stats = df_a_wav[metrics].agg(['mean', 'median', 'std', 'min', 'max']).round(4)
b_stats = df_b_wav[metrics].agg(['mean', 'median', 'std', 'min', 'max']).round(4)

# ==============================================================================
# Best Configurations & Disagreements
# ==============================================================================
def get_best_config(df, metric, minimize=False):
    valid = df.dropna(subset=[metric])
    if valid.empty: return None
    idx = valid[metric].idxmin() if minimize else valid[metric].idxmax()
    return valid.loc[idx]

md_lines = []
md_lines.append("# Final Experiment Summary\n")
md_lines.append(f"**Dataset Coverage:** {df_a['dataset_id'].nunique()} datasets\n")
md_lines.append(f"**Total Experiments:** Track A = {len(df_a)}, Track B = {len(df_b)}\n")
md_lines.append(f"**Total Errors:** Track A = {df_a['error'].notna().sum()}, Track B = {df_b['error'].notna().sum()}\n\n")

md_lines.append("## Aggregate Statistics\n")
md_lines.append("### Track A (Real OCT)\n")
md_lines.append(a_stats.to_markdown() + "\n\n")
md_lines.append("### Track B (Synthetic Noise)\n")
md_lines.append(b_stats.to_markdown() + "\n\n")

md_lines.append("## Best Overall Configurations\n")

# Track A Best
best_a = {}
for m in ['PSNR', 'SSIM', 'MSE', 'CNR', 'ENL']:
    best = get_best_config(df_a_wav, m, minimize=(m=='MSE'))
    if best is not None:
        best_a[m] = f"{best['wavelet']} L{best['level']} {best['threshold_mode']} {best['threshold_strategy']} (val: {best[m]:.4f})"
        
md_lines.append("### Track A (Real OCT)\n")
for m, v in best_a.items(): md_lines.append(f"- **Best {m}:** {v}\n")

# Track B Best (by noise type)
md_lines.append("\n### Track B (By Noise Type)\n")
for nt in df_b_wav['noise_type'].unique():
    sub = df_b_wav[df_b_wav['noise_type'] == nt]
    md_lines.append(f"#### {nt}\n")
    for m in ['PSNR', 'SSIM', 'MSE']:
        best = get_best_config(sub, m, minimize=(m=='MSE'))
        if best is not None:
            md_lines.append(f"- **Best {m}:** {best['wavelet']} L{best['level']} {best['threshold_mode']} {best['threshold_strategy']} (val: {best[m]:.4f})\n")
    md_lines.append("\n")

# Multi-metric criterion and generalization check
# Does db4 L3 soft generalize?
is_db4_l3_soft_best_psnr = "db4 L3.0 soft" in best_a.get("PSNR", "")
md_lines.append("## Generalization of db4/Level-3/Soft\n")
md_lines.append(f"- Did db4/L3/Soft win overall Track A PSNR? {'Yes' if is_db4_l3_soft_best_psnr else 'No'}\n")
md_lines.append("Review the best configurations above to see if it generalizes consistently across noise types and metrics.\n\n")

# ==============================================================================
# Plotting
# ==============================================================================
plt.style.use("ggplot")

# 1. PSNR by wavelet
plt.figure(figsize=(10, 6))
df_b_wav.boxplot(column='PSNR', by='wavelet', grid=True)
plt.title('PSNR by Wavelet Family (Track B)')
plt.suptitle('')
plt.ylabel('PSNR (dB)')
plt.savefig(figures_dir / 'psnr_by_wavelet_trackB.png', bbox_inches='tight')
plt.close()

# SSIM by wavelet
plt.figure(figsize=(10, 6))
df_b_wav.boxplot(column='SSIM', by='wavelet', grid=True)
plt.title('SSIM by Wavelet Family (Track B)')
plt.suptitle('')
plt.ylabel('SSIM')
plt.savefig(figures_dir / 'ssim_by_wavelet_trackB.png', bbox_inches='tight')
plt.close()

# 2. PSNR by decomposition level
plt.figure(figsize=(10, 6))
df_b_wav.boxplot(column='PSNR', by='level', grid=True)
plt.title('PSNR by Decomposition Level (Track B)')
plt.suptitle('')
plt.ylabel('PSNR (dB)')
plt.savefig(figures_dir / 'psnr_by_level_trackB.png', bbox_inches='tight')
plt.close()

# 3. PSNR by thresholding method (hard vs soft)
plt.figure(figsize=(8, 6))
df_b_wav.boxplot(column='PSNR', by='threshold_mode', grid=True)
plt.title('PSNR by Threshold Mode (Track B)')
plt.suptitle('')
plt.ylabel('PSNR (dB)')
plt.savefig(figures_dir / 'psnr_by_mode_trackB.png', bbox_inches='tight')
plt.close()

# 4. PSNR by threshold strategy
plt.figure(figsize=(10, 6))
df_b_wav.boxplot(column='PSNR', by='threshold_strategy', grid=True)
plt.title('PSNR by Threshold Strategy (Track B)')
plt.suptitle('')
plt.ylabel('PSNR (dB)')
plt.savefig(figures_dir / 'psnr_by_strategy_trackB.png', bbox_inches='tight')
plt.close()

# 5. Performance by noise type
plt.figure(figsize=(10, 6))
df_b_wav.boxplot(column='PSNR', by='noise_type', grid=True)
plt.title('PSNR by Noise Type (Track B)')
plt.suptitle('')
plt.ylabel('PSNR (dB)')
plt.savefig(figures_dir / 'psnr_by_noisetype_trackB.png', bbox_inches='tight')
plt.close()

# Track A vs Track B best PSNR distribution
best_a_psnr = df_a_wav.groupby('dataset_id')['PSNR'].max().reset_index()
best_a_psnr['Track'] = 'Real OCT (Track A)'

best_b_psnr = df_b_wav.groupby('dataset_id')['PSNR'].max().reset_index()
best_b_psnr['Track'] = 'Synthetic (Track B)'

comp_df = pd.concat([best_a_psnr, best_b_psnr])
plt.figure(figsize=(8, 6))
comp_df.boxplot(column='PSNR', by='Track', grid=True)
plt.title('Max Achievable PSNR per Dataset')
plt.suptitle('')
plt.ylabel('PSNR (dB)')
plt.savefig(figures_dir / 'psnr_trackA_vs_trackB.png', bbox_inches='tight')
plt.close()

# Save markdown
with open(results_dir / "final_experiment_summary.md", "w") as f:
    f.writelines(md_lines)

print("Analysis complete! Summary saved to final_experiment_summary.md")
