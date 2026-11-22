import sys
sys.path.insert(0, "/mnt/user-data/outputs/report_workspace/_build")
import pandas as pd, numpy as np, tables as TB
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
A = "/mnt/user-data/outputs/report_workspace/analysis/outputs/"
OUT = "/tmp/tex/build/figures/"
plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 7, "axes.linewidth": 0.6,
                     "axes.grid": True, "grid.alpha": 0.3, "grid.linewidth": 0.4, "pdf.fonttype": 42})
# ---- Fig: SSIM / CNR / ENL vs level (six combos, standard branch)
c = pd.read_csv(A + "A02_trackA_config_means.csv"); cs = c[c.homomorphic == False]
sty = {"bayes": ("o", "0.1"), "sure": ("s", "0.4"), "visu": ("^", "0.65")}
fig, axs = plt.subplots(1, 3, figsize=(7.2, 1.95))
for a, (m, yl) in zip(axs, [("SSIM_mean", "SSIM"), ("CNR_mean", "CNR"), ("ENL_mean", "ENL")]):
    g = cs.groupby(["level", "threshold_mode", "threshold_strategy"])[m].mean().reset_index()
    for mode, ls in [("soft", "-"), ("hard", "--")]:
        for st, (mk, cl) in sty.items():
            q = g[(g.threshold_mode == mode) & (g.threshold_strategy == st)]
            a.plot(q.level, q[m], ls, marker=mk, color=cl, ms=3.2, lw=1, label=f"{mode}, {st}")
    a.set_xlabel("Decomposition level"); a.set_ylabel(yl); a.set_xticks([1, 2, 3, 4])
axs[0].legend(fontsize=5.3, ncol=2, loc="upper left", frameon=True)
fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackA_ssim_cnr_enl_level.pdf"); plt.close()
# ---- Fig: wavelet / mode / strategy (PSNR, SSIM; mean +- SD across datasets)
F = pd.read_csv(A + "A02_trackA_factor_tables.csv"); F = F[F.scope == "standard_dwt"]
def get(f, vals): 
    x = F[F.factor == f].set_index("value").loc[vals]; return x
wv = ["haar", "db2", "db4", "db8", "sym4", "sym8"]; W = get("wavelet", wv)
ms = [("threshold_mode", "hard"), ("threshold_mode", "soft"), ("threshold_strategy", "visu"), ("threshold_strategy", "sure"), ("threshold_strategy", "bayes")]
MS = pd.concat([F[(F.factor == f) & (F.value == v)] for f, v in ms])
mlab = ["Hard", "Soft", "Visu", "Sure", "Bayes"]
fig, axs = plt.subplots(1, 4, figsize=(7.2, 1.9))
for a, df, lab, m, s, yl in [(axs[0], W, ["Haar", "db2", "db4", "db8", "sym4", "sym8"], "PSNR_mean", "PSNR_sd", "PSNR (dB)"),
                              (axs[1], W, ["Haar", "db2", "db4", "db8", "sym4", "sym8"], "SSIM_mean", "SSIM_sd", "SSIM"),
                              (axs[2], MS, mlab, "PSNR_mean", "PSNR_sd", "PSNR (dB)"), (axs[3], MS, mlab, "SSIM_mean", "SSIM_sd", "SSIM")]:
    x = np.arange(len(lab)); a.errorbar(x, df[m].values, yerr=df[s].values, fmt="o", color="k", ms=3.5, capsize=2, lw=0.8)
    a.set_xticks(x); a.set_xticklabels(lab, rotation=40, ha="right", fontsize=6); a.set_ylabel(yl); a.set_xlim(-0.6, len(lab) - 0.4)
axs[0].set_title("Wavelet family", fontsize=7); axs[1].set_title("Wavelet family", fontsize=7); axs[2].set_title("Mode / strategy", fontsize=7); axs[3].set_title("Mode / strategy", fontsize=7)
fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackA_factors.pdf"); plt.close()
# ---- Fig: per-dataset PSNR
p = pd.read_csv(A + "A03_trackA_protocol_per_dataset.csv"); d = pd.read_csv(A + "A04_msbtd_metrics_per_dataset.csv")
w = p.pivot(index="dataset_id", columns="method", values="PSNR"); w["msb"] = d[d.protocol == "native_255"].set_index("dataset_id").PSNR
fig, ax = plt.subplots(figsize=(3.45, 2.3))
for col, lab, mk, cl, ls in [("noisy_input", "Noisy input", "x", "0.6", ":"), ("median_filter(size=5)", r"Median 5$\times$5", "v", "0.55", "--"),
                              ("gaussian_filter(sigma=2.0)", r"Gaussian $\sigma$=2", "s", "0.35", "--"), ("msb", "MSBTD (native)", "^", "0.5", "-."),
                              ("DWT_fixed_PSNR", "DWT sym8/L4/soft/Sure", "o", "k", "-")]:
    ax.plot(w.index, w[col], ls, marker=mk, color=cl, ms=3, lw=0.9, label=lab)
ax.set_xlabel("Dataset"); ax.set_ylabel("PSNR (dB)"); ax.set_xticks(range(1, 18, 2)); ax.legend(fontsize=5.3, ncol=2, loc="upper center", frameon=True)
ax.set_ylim(14, 36); fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackA_per_dataset.pdf"); plt.close()
# ---- Fig: standard vs homomorphic PSNR vs level
g = c.groupby(["homomorphic", "level"]).PSNR_mean.mean().reset_index()
fig, ax = plt.subplots(figsize=(3.45, 2.0))
for h, lab, mk, ls in [(False, "Standard DWT", "o", "-"), (True, "Homomorphic DWT", "s", "--")]:
    q = g[g.homomorphic == h]; ax.plot(q.level, q.PSNR_mean, ls, marker=mk, color="k" if not h else "0.45", ms=3.5, lw=1, label=lab)
ax.set_xlabel("Decomposition level"); ax.set_ylabel("PSNR (dB)"); ax.set_xticks([1, 2, 3, 4]); ax.legend(fontsize=6, loc="center right")
fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackA_homomorphic_level.pdf"); plt.close()
# ---- Fig: Track B SSIM
B = TB.T["B_cond"]["rows"]
nm = {"gaussian": "Gaussian", "poisson": "Poisson", "salt_and_pepper": "Salt-and-pepper", "speckle": "Speckle"}
fig, axs = plt.subplots(1, 4, figsize=(7.2, 1.9))
for a, k in zip(axs, ["gaussian", "speckle", "poisson", "salt_and_pepper"]):
    r = [x for x in B if x[0] == k]; lv = [f"{float(x[1]):g}" for x in r]; xs = np.arange(4)
    a.plot(xs, [float(x[3]) for x in r], ":", marker="x", color="0.5", ms=3.5, lw=1, label="Noisy input")
    a.plot(xs, [float(x[5]) for x in r], "--", marker="s", color="0.4", ms=3.5, lw=1, label="Best baseline filter")
    a.plot(xs, [float(x[8]) for x in r], "-", marker="o", color="k", ms=3.5, lw=1, label="Best DWT")
    a.set_xticks(xs); a.set_xticklabels(lv); a.set_title(nm[k], fontsize=7); a.set_xlabel("Noise level")
axs[0].set_ylabel("SSIM"); axs[0].legend(fontsize=5.5, loc="lower left")
fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackB_ssim.pdf"); plt.close()
# ---- Fig: Track B PSNR vs level by noise type
fb = pd.read_csv(A + "A02_trackB_factor_tables.csv"); l = fb[fb.factor == "level"].copy(); l["value"] = l.value.astype(int)
fig, ax = plt.subplots(figsize=(3.45, 2.1))
for k, mk, ls, cl in [("gaussian", "o", "-", "0.05"), ("speckle", "s", "--", "0.35"), ("poisson", "^", "-.", "0.2"), ("salt_and_pepper", "d", ":", "0.5")]:
    q = l[l.noise_type == k].sort_values("value"); ax.plot(q.value, q.PSNR_mean, ls, marker=mk, color=cl, ms=3.5, lw=1, label=nm[k])
ax.set_xlabel("Decomposition level"); ax.set_ylabel("PSNR (dB)"); ax.set_xticks([1, 2, 3, 4]); ax.legend(fontsize=5.8, loc="center right")
fig.tight_layout(pad=0.3); fig.savefig(OUT + "results_trackB_level.pdf"); plt.close()
print("ok")
