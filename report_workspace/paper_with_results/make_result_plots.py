import sys
sys.path.insert(0, "/mnt/user-data/outputs/report_workspace/_build")
import pandas as pd, numpy as np, tables as TB
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
A = "/mnt/user-data/outputs/report_workspace/analysis/outputs/"
OUT = "/tmp/tex/build/figures/"
plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 7, "axes.linewidth": 0.6,
                     "axes.grid": True, "grid.alpha": 0.3, "grid.linewidth": 0.4, "pdf.fonttype": 42})
# ---- Fig 1: Track A PSNR / SSIM by method (dataset-level mean +- SD)
S = pd.read_csv(A + "A03_trackA_protocol_summary.csv").set_index("method")
d = pd.read_csv(A + "A04_msbtd_metrics_per_dataset.csv")
rows = [("Noisy input", S.loc["noisy_input"]),
        ("Gaussian ($\\sigma$=1)", S.loc["gaussian_filter(sigma=1.0)"]), ("Gaussian ($\\sigma$=2)", S.loc["gaussian_filter(sigma=2.0)"]),
        ("Median 3$\\times$3", S.loc["median_filter(size=3)"]), ("Median 5$\\times$5", S.loc["median_filter(size=5)"]),
        ("DWT mean of 144", S.loc["DWT_mean_all_144"]), ("DWT db4/L3/soft/Bayes", S.loc["DWT_default_db4_L3_soft_bayes"]),
        ("DWT sym8/L4/soft/Sure", S.loc["DWT_fixed_PSNR"])]
lab = [r[0] for r in rows]; P = [r[1].PSNR_mean for r in rows]; Ps = [r[1].PSNR_sd for r in rows]
Q = [r[1].SSIM_mean for r in rows]; Qs = [r[1].SSIM_sd for r in rows]
for nm, prot in [("MSBTD (min-max)", "minmax"), ("MSBTD (native)", "native_255")]:
    g = d[d.protocol == prot]; lab.append(nm); P.append(g.PSNR.mean()); Ps.append(g.PSNR.std(ddof=1)); Q.append(g.SSIM.mean()); Qs.append(g.SSIM.std(ddof=1))
col = ["0.75"] + ["0.55"] * 4 + ["0.35"] * 3 + ["0.9"] * 2
fig, ax = plt.subplots(1, 2, figsize=(3.45, 2.5), sharey=True)
y = np.arange(len(lab))[::-1]
for a, v, s, t in [(ax[0], P, Ps, "PSNR (dB)"), (ax[1], Q, Qs, "SSIM")]:
    a.barh(y, v, xerr=s, color=col, edgecolor="k", linewidth=0.4, error_kw=dict(lw=0.5, capsize=1.5)); a.set_xlabel(t)
    for yi, vi, si in zip(y, v, s): a.text(vi + si + (0.4 if t.startswith("P") else 0.01), yi, f"{vi:.2f}" if t.startswith("P") else f"{vi:.3f}", va="center", fontsize=5.5)
ax[0].set_yticks(y); ax[0].set_yticklabels(lab); ax[0].set_xlim(0, 36); ax[1].set_xlim(0, 0.95)
fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackA_methods.pdf"); plt.close()
# ---- Fig 2: Track A PSNR vs level by mode and strategy (standard branch)
c = pd.read_csv(A + "A02_trackA_config_means.csv"); c = c[c.homomorphic == False]
g = c.groupby(["level", "threshold_mode", "threshold_strategy"]).PSNR_mean.mean().reset_index()
fig, ax = plt.subplots(figsize=(3.45, 2.2))
sty = {"bayes": ("o", "0.1"), "sure": ("s", "0.4"), "visu": ("^", "0.65")}
for mode, ls in [("soft", "-"), ("hard", "--")]:
    for st, (mk, cl) in sty.items():
        q = g[(g.threshold_mode == mode) & (g.threshold_strategy == st)]
        ax.plot(q.level, q.PSNR_mean, ls, marker=mk, color=cl, ms=3.5, lw=1, label=f"{mode}, {st}")
ax.set_xlabel("Decomposition level"); ax.set_ylabel("PSNR (dB)"); ax.set_xticks([1, 2, 3, 4])
ax.legend(fontsize=5.5, ncol=2, frameon=True, loc="lower right"); fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackA_level.pdf"); plt.close()
# ---- Fig 3: Track B PSNR vs noise level per noise type
B = TB.T["B_cond"]["rows"]
nm = {"gaussian": "Gaussian", "poisson": "Poisson", "salt_and_pepper": "Salt-and-pepper", "speckle": "Speckle"}
fig, axs = plt.subplots(1, 4, figsize=(7.2, 1.9), sharey=False)
for a, k in zip(axs, ["gaussian", "speckle", "poisson", "salt_and_pepper"]):
    r = [x for x in B if x[0] == k]; lv = [f"{float(x[1]):g}" for x in r]; xs = np.arange(4)
    noisy = [float(x[2]) for x in r]; filt = [float(x[4].split(": ")[1]) for x in r]; dwt = [float(x[7]) for x in r]
    a.plot(xs, noisy, ":", marker="x", color="0.5", ms=3.5, lw=1, label="Noisy input")
    a.plot(xs, filt, "--", marker="s", color="0.4", ms=3.5, lw=1, label="Best baseline filter")
    a.plot(xs, dwt, "-", marker="o", color="k", ms=3.5, lw=1, label="Best DWT")
    a.set_xticks(xs); a.set_xticklabels(lv); a.set_title(nm[k], fontsize=7); a.set_xlabel("Noise level")
axs[0].set_ylabel("PSNR (dB)"); axs[0].legend(fontsize=5.5, loc="lower left")
fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackB_noise.pdf"); plt.close()
print("ok")
