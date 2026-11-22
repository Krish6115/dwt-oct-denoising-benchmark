"""
paper_results.py - tables and plots for the Results section of the paper.

Every table and every figure in the Results section is produced by this one
script from the experiment outputs of this project:

  results/tables/full_track_a_results.csv   (written by src/experiment_runner.py, Track A)
  results/tables/full_track_b_results.csv   (written by src/experiment_runner.py, Track B)
  Sparsity_SDOCT_DATASET_2012/              (raw / averaged images and the original MSBTD output .mat files)

Nothing is typed in by hand.  The noisy-input baseline and the original MSBTD
output are evaluated with the project's own functions (src.metrics.evaluate_all,
src.noise_models.add_noise, src.utils.get_rng, the same ROIs as the experiment
runner), so they are comparable with the rows of the two CSV files.

Aggregation rule (used everywhere): configurations / runs are NOT treated as
independent samples.  Metrics are first averaged inside each dataset, then the mean
and the sample standard deviation (ddof = 1) are taken across the 17 datasets.

Usage (from the project root):
    python src/paper_results.py

Outputs:
    results/paper/tables/*.csv      numerical tables used in the paper (Tables III-VI) and intermediate values
    results/paper/figures/*.pdf     Figs. 6-14 of the paper (vector)  (+ *.png copies)
Note: the box plots used in the paper (psnr_by_wavelet_trackB.png, psnr_by_mode_trackB.png,
psnr_by_strategy_trackB.png, psnr_by_noisetype_trackB.png, psnr_trackA_vs_trackB.png) are produced
by src/analyze_results.py into results/figures/analysis/.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.dataset_loader import discover_datasets, load_image_float, load_msbtd_mat
from src.experiment_runner import _get_rois, load_config
from src.metrics import evaluate_all
from src.noise_models import add_noise
from src.utils import get_rng

TABLES_DIR = ROOT / "results" / "tables"
OUT_TAB = ROOT / "results" / "paper" / "tables"
OUT_FIG = ROOT / "results" / "paper" / "figures"
DATASET_DIR = ROOT / "Sparsity_SDOCT_DATASET_2012"
CONFIG = ROOT / "configs" / "experiment_config.yaml"

METRICS = ["MSE", "PSNR", "SSIM", "CNR", "ENL"]
CFG_KEYS = ["wavelet", "level", "threshold_mode", "threshold_strategy"]
FILTERS = ["gaussian_filter(sigma=1.0)", "gaussian_filter(sigma=2.0)", "median_filter(size=3)", "median_filter(size=5)"]
FILTER_LABEL = {"gaussian_filter(sigma=1.0)": r"Gaussian ($\sigma$=1)", "gaussian_filter(sigma=2.0)": r"Gaussian ($\sigma$=2)",
                "median_filter(size=3)": r"Median 3$\times$3", "median_filter(size=5)": r"Median 5$\times$5"}
NOISE_ORDER = ["gaussian", "speckle", "poisson", "salt_and_pepper"]
NOISE_NAME = {"gaussian": "Gaussian", "poisson": "Poisson", "salt_and_pepper": "Salt-and-pepper", "speckle": "Speckle"}
DEFAULT_CFG = ("db4", 3, "soft", "bayes")          # configuration highlighted in the README


def sd(x) -> float:
    """Sample standard deviation across datasets."""
    x = np.asarray(x, float)
    return float(np.std(x, ddof=1)) if len(x) > 1 else float("nan")


def across_datasets(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Average inside each dataset first, then mean and SD across datasets."""
    per_ds = df.groupby(by + ["dataset_id"])[METRICS].mean().reset_index()
    g = per_ds.groupby(by)
    out = g[METRICS].mean().add_suffix("_mean").join(g[METRICS].agg(lambda x: sd(x)).add_suffix("_sd"))
    return out.reset_index()


def cfg_id(df: pd.DataFrame) -> pd.Series:
    return df.wavelet + "|" + df.level.astype(int).astype(str) + "|" + df.threshold_mode + "|" + df.threshold_strategy


# ----------------------------------------------------------------------------
# Step 1: load the experiment outputs of the project
# ----------------------------------------------------------------------------
def load_results():
    a = pd.read_csv(TABLES_DIR / "full_track_a_results.csv")
    b = pd.read_csv(TABLES_DIR / "full_track_b_results.csv")
    for d in (a, b):
        d["homomorphic"] = d["homomorphic"].astype(bool)
    return a, b


# ----------------------------------------------------------------------------
# Step 2: items that are not stored in the CSV files (computed with the project's own functions)
# ----------------------------------------------------------------------------
def noisy_input_and_msbtd():
    logging.disable(logging.CRITICAL)
    cfg = load_config(str(CONFIG))
    entries = discover_datasets(str(DATASET_DIR))
    seed = cfg.get("seed", 42)
    nm = cfg["track_b"]["noise_models"]
    rows_a, rows_b, rows_m = [], [], []
    for e in entries:
        raw = load_image_float(e.raw_path)
        ref = load_image_float(e.reference_path)
        r = _get_rois(cfg, e.dataset_id, ref.shape)
        kw = dict(data_range=1.0, signal_roi=r["signal"], background_roi=r["background"])
        # Track A noisy input: raw test image against the averaged reference
        rows_a.append({"dataset_id": e.dataset_id, **evaluate_all(ref, raw, **kw)})
        # Track B noisy input: same noise generation rule as run_track_b (fixed seed)
        for ntype, params in nm.items():
            pname = list(params.keys())[0]
            for pv in params[pname]:
                noisy = add_noise(ref, ntype, rng=get_rng(seed), **{pname: pv})
                rows_b.append({"dataset_id": e.dataset_id, "noise_type": ntype, "noise_level": pv, **evaluate_all(ref, noisy, **kw)})
        # Original MSBTD output (pre-computed by the Duke software; not re-run)
        da = load_msbtd_mat(e.msbtd_mat_path) if e.msbtd_mat_path else None
        if da is not None and da.shape == ref.shape:
            mm = (da - da.min()) / (da.max() - da.min())
            for proto, img in (("minmax", mm), ("native_255", np.clip(da / 255.0, 0, 1))):
                rows_m.append({"dataset_id": e.dataset_id, "protocol": proto, **evaluate_all(ref, img, **kw)})
    return pd.DataFrame(rows_a), pd.DataFrame(rows_b), pd.DataFrame(rows_m)


# ----------------------------------------------------------------------------
# Step 3: tables
# ----------------------------------------------------------------------------
def table_iii_track_a_methods(a, noisy_a, msb):
    """Track A: noisy input, baselines, DWT (mean of 144, default, best fixed), MSBTD  (dataset-level mean and SD)."""
    wa = a[(a.method == "wavelet") & (~a.homomorphic)].copy()
    wa["cfg"] = cfg_id(wa)
    piv = {m: wa.pivot(index="dataset_id", columns="cfg", values=m) for m in METRICS}
    best_fixed = piv["PSNR"].mean().idxmax()                     # one configuration chosen by 17-dataset mean PSNR
    default = "|".join(str(v) for v in DEFAULT_CFG)
    per_ds = {"Noisy input (no denoising)": noisy_a.set_index("dataset_id")[METRICS]}
    for f in FILTERS:
        per_ds[f] = a[a.method == f].set_index("dataset_id")[METRICS]
    per_ds["DWT, mean of 144 configs"] = pd.DataFrame({m: piv[m].mean(axis=1) for m in METRICS})
    per_ds["DWT db4/L3/soft/Bayes"] = pd.DataFrame({m: piv[m][default] for m in METRICS})
    per_ds["DWT best fixed (" + best_fixed.replace("|", "/") + ")"] = pd.DataFrame({m: piv[m][best_fixed] for m in METRICS})
    for proto, lab in (("minmax", "MSBTD (min-max scaled)"), ("native_255", "MSBTD (native, /255)")):
        per_ds[lab] = msb[msb.protocol == proto].set_index("dataset_id")[METRICS]
    rows = []
    for k, v in per_ds.items():
        r = {"method": k, "n_datasets": len(v)}
        for m in METRICS:
            r[m + "_mean"] = v[m].mean()
            r[m + "_sd"] = sd(v[m])
        rows.append(r)
    long = pd.concat(per_ds, names=["method", "dataset_id"]).reset_index()
    return pd.DataFrame(rows), long, best_fixed


def table_iv_factors(a):
    wa = a[(a.method == "wavelet") & (~a.homomorphic)]
    rows = []
    for f in CFG_KEYS:
        t = across_datasets(wa, [f]).rename(columns={f: "value"})
        t.insert(0, "factor", f)
        rows.append(t)
    return pd.concat(rows, ignore_index=True)


def table_v_homomorphic(a):
    wa = a[a.method == "wavelet"]
    return across_datasets(wa, ["homomorphic"])


def table_vi_track_b(b, noisy_b):
    wb = b[(b.method == "wavelet") & (~b.homomorphic)].copy()
    wb["cfg"] = cfg_id(wb)
    rows = []
    for (nt, nl), g in wb.groupby(["noise_type", "noise_level"]):
        ni = noisy_b[(noisy_b.noise_type == nt) & (noisy_b.noise_level == nl)].set_index("dataset_id")
        fl = {f: b[(b.method == f) & (b.noise_type == nt) & (b.noise_level == nl)].set_index("dataset_id") for f in FILTERS}
        bf = max(FILTERS, key=lambda f: fl[f]["PSNR"].mean())         # best of the four fixed filters (by mean PSNR)
        piv_p = g.pivot(index="dataset_id", columns="cfg", values="PSNR")
        piv_s = g.pivot(index="dataset_id", columns="cfg", values="SSIM")
        bc = piv_p.mean().idxmax()                                      # best of the 144 DWT configs (by mean PSNR)
        rows.append({"noise_type": nt, "noise_level": nl,
                     "noisy_PSNR": ni.PSNR.mean(), "noisy_SSIM": ni.SSIM.mean(),
                     "best_filter": bf, "filter_PSNR": fl[bf].PSNR.mean(), "filter_SSIM": fl[bf].SSIM.mean(),
                     "best_dwt_config": bc, "dwt_PSNR": piv_p[bc].mean(), "dwt_SSIM": piv_s[bc].mean()})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------
# Step 4: figures
# ----------------------------------------------------------------------------
def style():
    plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 7, "axes.linewidth": 0.6,
                         "axes.grid": True, "grid.alpha": 0.3, "grid.linewidth": 0.4, "pdf.fonttype": 42})


def save(fig, name):
    OUT_FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG / f"{name}.pdf")
    fig.savefig(OUT_FIG / f"{name}.png", dpi=300)
    plt.close(fig)


SORT_STYLE = {"bayes": ("o", "0.1"), "sure": ("s", "0.4"), "visu": ("^", "0.65")}


def fig_methods(t3):                                   # Fig. 6
    S = t3.set_index("method")
    keys = ["Noisy input (no denoising)"] + FILTERS + ["DWT, mean of 144 configs", "DWT db4/L3/soft/Bayes"]
    keys += [k for k in S.index if k.startswith("DWT best fixed")] + ["MSBTD (min-max scaled)", "MSBTD (native, /255)"]
    lab = ["Noisy input"] + [FILTER_LABEL[f] for f in FILTERS] + ["DWT mean of 144", "DWT db4/L3/soft/Bayes", "DWT sym8/L4/soft/Sure",
                                                                    "MSBTD (min-max)", "MSBTD (native)"]
    col = ["0.75"] + ["0.55"] * 4 + ["0.35"] * 3 + ["0.9"] * 2
    fig, ax = plt.subplots(1, 2, figsize=(3.45, 2.5), sharey=True)
    y = np.arange(len(keys))[::-1]
    for a_, m, t in [(ax[0], "PSNR", "PSNR (dB)"), (ax[1], "SSIM", "SSIM")]:
        v = S.loc[keys, m + "_mean"].values; s = S.loc[keys, m + "_sd"].values
        a_.barh(y, v, xerr=s, color=col, edgecolor="k", linewidth=0.4, error_kw=dict(lw=0.5, capsize=1.5))
        a_.set_xlabel(t)
        for yi, vi, si in zip(y, v, s):
            a_.text(vi + si + (0.4 if m == "PSNR" else 0.01), yi, f"{vi:.2f}" if m == "PSNR" else f"{vi:.3f}", va="center", fontsize=5.5)
    ax[0].set_yticks(y); ax[0].set_yticklabels(lab); ax[0].set_xlim(0, 36); ax[1].set_xlim(0, 0.95)
    fig.tight_layout(pad=0.3); save(fig, "results_trackA_methods")


def config_means_level(a):
    wa = a[a.method == "wavelet"]
    per = wa.groupby(CFG_KEYS + ["homomorphic", "dataset_id"])[METRICS].mean().reset_index()
    return per.groupby(CFG_KEYS + ["homomorphic"])[METRICS].mean().reset_index()   # mean over datasets per configuration


def fig_level_psnr(cm):                                # Fig. 7
    s = cm[~cm.homomorphic]
    g = s.groupby(["level", "threshold_mode", "threshold_strategy"]).PSNR.mean().reset_index()
    fig, ax = plt.subplots(figsize=(3.45, 2.2))
    for mode, ls in [("soft", "-"), ("hard", "--")]:
        for st, (mk, cl) in SORT_STYLE.items():
            q = g[(g.threshold_mode == mode) & (g.threshold_strategy == st)]
            ax.plot(q.level, q.PSNR, ls, marker=mk, color=cl, ms=3.5, lw=1, label=f"{mode}, {st}")
    ax.set_xlabel("Decomposition level"); ax.set_ylabel("PSNR (dB)"); ax.set_xticks([1, 2, 3, 4])
    ax.legend(fontsize=5.5, ncol=2, frameon=True, loc="lower right")
    fig.tight_layout(pad=0.3); save(fig, "results_trackA_level")


def fig_level_ssim_cnr_enl(cm):                        # Fig. 8
    s = cm[~cm.homomorphic]
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 1.95))
    for a_, (m, yl) in zip(axs, [("SSIM", "SSIM"), ("CNR", "CNR"), ("ENL", "ENL")]):
        g = s.groupby(["level", "threshold_mode", "threshold_strategy"])[m].mean().reset_index()
        for mode, ls in [("soft", "-"), ("hard", "--")]:
            for st, (mk, cl) in SORT_STYLE.items():
                q = g[(g.threshold_mode == mode) & (g.threshold_strategy == st)]
                a_.plot(q.level, q[m], ls, marker=mk, color=cl, ms=3.2, lw=1, label=f"{mode}, {st}")
        a_.set_xlabel("Decomposition level"); a_.set_ylabel(yl); a_.set_xticks([1, 2, 3, 4])
    axs[0].legend(fontsize=5.3, ncol=2, loc="upper left", frameon=True)
    fig.tight_layout(pad=0.3); save(fig, "results_trackA_ssim_cnr_enl_level")


def fig_factors(t4):                                   # Fig. 9
    F = t4.set_index(["factor", "value"])
    wv = ["haar", "db2", "db4", "db8", "sym4", "sym8"]
    W = F.loc[[("wavelet", w) for w in wv]]
    ms = [("threshold_mode", "hard"), ("threshold_mode", "soft"), ("threshold_strategy", "visu"),
          ("threshold_strategy", "sure"), ("threshold_strategy", "bayes")]
    MS = F.loc[ms]
    wl = ["Haar", "db2", "db4", "db8", "sym4", "sym8"]; ml = ["Hard", "Soft", "Visu", "Sure", "Bayes"]
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 1.9))
    for a_, df, lab, m, yl, ttl in [(axs[0], W, wl, "PSNR", "PSNR (dB)", "Wavelet family"), (axs[1], W, wl, "SSIM", "SSIM", "Wavelet family"),
                                    (axs[2], MS, ml, "PSNR", "PSNR (dB)", "Mode / strategy"), (axs[3], MS, ml, "SSIM", "SSIM", "Mode / strategy")]:
        x = np.arange(len(lab))
        a_.errorbar(x, df[m + "_mean"].values, yerr=df[m + "_sd"].values, fmt="o", color="k", ms=3.5, capsize=2, lw=0.8)
        a_.set_xticks(x); a_.set_xticklabels(lab, rotation=40, ha="right", fontsize=6)
        a_.set_ylabel(yl); a_.set_title(ttl, fontsize=7); a_.set_xlim(-0.6, len(lab) - 0.4)
    fig.tight_layout(pad=0.3); save(fig, "results_trackA_factors")


def fig_per_dataset(long):                             # Fig. 10
    w = long.pivot(index="dataset_id", columns="method", values="PSNR")
    best = [c for c in w.columns if c.startswith("DWT best fixed")][0]
    fig, ax = plt.subplots(figsize=(3.45, 2.3))
    for col, lab, mk, cl, ls in [("Noisy input (no denoising)", "Noisy input", "x", "0.6", ":"),
                                 ("median_filter(size=5)", r"Median 5$\times$5", "v", "0.55", "--"),
                                 ("gaussian_filter(sigma=2.0)", r"Gaussian $\sigma$=2", "s", "0.35", "--"),
                                 ("MSBTD (native, /255)", "MSBTD (native)", "^", "0.5", "-."),
                                 (best, "DWT sym8/L4/soft/Sure", "o", "k", "-")]:
        ax.plot(w.index, w[col], ls, marker=mk, color=cl, ms=3, lw=0.9, label=lab)
    ax.set_xlabel("Dataset"); ax.set_ylabel("PSNR (dB)"); ax.set_xticks(range(1, 18, 2))
    ax.legend(fontsize=5.3, ncol=2, loc="upper center", frameon=True); ax.set_ylim(14, 36)
    fig.tight_layout(pad=0.3); save(fig, "results_trackA_per_dataset")


def fig_homomorphic(cm):                               # Fig. 11
    g = cm.groupby(["homomorphic", "level"]).PSNR.mean().reset_index()
    fig, ax = plt.subplots(figsize=(3.45, 2.0))
    for h, lab, mk, ls in [(False, "Standard DWT", "o", "-"), (True, "Homomorphic DWT", "s", "--")]:
        q = g[g.homomorphic == h]
        ax.plot(q.level, q.PSNR, ls, marker=mk, color="0.45" if h else "k", ms=3.5, lw=1, label=lab)
    ax.set_xlabel("Decomposition level"); ax.set_ylabel("PSNR (dB)"); ax.set_xticks([1, 2, 3, 4]); ax.legend(fontsize=6, loc="center right")
    fig.tight_layout(pad=0.3); save(fig, "results_trackA_homomorphic_level")


def fig_trackb_condition(t6, metric, fname, ylabel):   # Figs. 13 (PSNR) and 14 (SSIM)
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 1.9))
    for a_, k in zip(axs, NOISE_ORDER):
        r = t6[t6.noise_type == k].sort_values("noise_level")
        xs = np.arange(len(r))
        a_.plot(xs, r[f"noisy_{metric}"], ":", marker="x", color="0.5", ms=3.5, lw=1, label="Noisy input")
        a_.plot(xs, r[f"filter_{metric}"], "--", marker="s", color="0.4", ms=3.5, lw=1, label="Best baseline filter")
        a_.plot(xs, r[f"dwt_{metric}"], "-", marker="o", color="k", ms=3.5, lw=1, label="Best DWT")
        a_.set_xticks(xs); a_.set_xticklabels([f"{v:g}" for v in r.noise_level]); a_.set_title(NOISE_NAME[k], fontsize=7); a_.set_xlabel("Noise level")
    axs[0].set_ylabel(ylabel); axs[0].legend(fontsize=5.5, loc="lower left")
    fig.tight_layout(pad=0.3); save(fig, fname)


def fig_trackb_level(b):                               # Fig. 12
    wb = b[(b.method == "wavelet") & (~b.homomorphic)].copy(); wb["level"] = wb.level.astype(int)
    t = across_datasets(wb, ["noise_type", "level"])
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 1.75))
    for a_, m, yl in [(axs[0], "PSNR", "PSNR (dB)"), (axs[1], "SSIM", "SSIM")]:
        for k, mk, ls, cl in [("gaussian", "o", "-", "0.05"), ("speckle", "s", "--", "0.35"), ("poisson", "^", "-.", "0.2"), ("salt_and_pepper", "d", ":", "0.5")]:
            q = t[t.noise_type == k].sort_values("level")
            a_.plot(q.level, q[m + "_mean"], ls, marker=mk, color=cl, ms=3.5, lw=1, label=NOISE_NAME[k])
        a_.set_xlabel("Decomposition level"); a_.set_ylabel(yl); a_.set_xticks([1, 2, 3, 4])
    axs[0].legend(fontsize=5.8, loc="center right")
    fig.tight_layout(pad=0.3); save(fig, "results_trackB_level")


# ----------------------------------------------------------------------------
def main():
    OUT_TAB.mkdir(parents=True, exist_ok=True)
    style()
    a, b = load_results()
    print(f"Loaded Track A: {len(a)} rows, Track B: {len(b)} rows, errors: {a['error'].notna().sum() + b['error'].notna().sum()}")
    noisy_a, noisy_b, msb = noisy_input_and_msbtd()
    noisy_a.to_csv(OUT_TAB / "noisy_input_track_a_per_dataset.csv", index=False)
    noisy_b.to_csv(OUT_TAB / "noisy_input_track_b_per_condition.csv", index=False)
    msb.to_csv(OUT_TAB / "msbtd_metrics_per_dataset.csv", index=False)

    t3, long, best_fixed = table_iii_track_a_methods(a, noisy_a, msb)
    t4 = table_iv_factors(a); t5 = table_v_homomorphic(a); t6 = table_vi_track_b(b, noisy_b)
    t3.to_csv(OUT_TAB / "table3_trackA_methods.csv", index=False)
    long.to_csv(OUT_TAB / "trackA_methods_per_dataset.csv", index=False)
    t4.to_csv(OUT_TAB / "table4_trackA_factors.csv", index=False)
    t5.to_csv(OUT_TAB / "table5_trackA_homomorphic.csv", index=False)
    t6.to_csv(OUT_TAB / "table6_trackB_conditions.csv", index=False)
    print("Best single fixed DWT configuration (mean PSNR over 17 datasets):", best_fixed.replace("|", "/"))

    cm = config_means_level(a)
    fig_methods(t3)
    fig_level_psnr(cm)
    fig_level_ssim_cnr_enl(cm)
    fig_factors(t4)
    fig_per_dataset(long)
    fig_homomorphic(cm)
    fig_trackb_level(b)
    fig_trackb_condition(t6, "PSNR", "results_trackB_noise", "PSNR (dB)")
    fig_trackb_condition(t6, "SSIM", "results_trackB_ssim", "SSIM")
    print("Tables ->", OUT_TAB)
    print("Figures ->", OUT_FIG)


if __name__ == "__main__":
    main()
