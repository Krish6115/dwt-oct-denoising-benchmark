"""
extra_results.py -- tables and figures for the extended (three-database) evaluation.

Reads (nothing is typed in by hand):
  results/tables/full_track_b_results.csv                       Duke 2012, Track B (17 datasets, 144 DWT configs)
  results/paper/tables/noisy_input_track_b_per_condition.csv    Duke 2012 noisy-input metrics (from src/paper_results.py)
  results/extra_datasets/sym8_all_images/<d>_results.csv        sym8 + baselines, ALL images of Srinivasan 2014 / OCTDL
  results/extra_datasets/<d>_results_db8_all.csv                db8 on ALL images
  results/extra_datasets/<d>_results_sub150_6wavelets.csv       six wavelet families on the 150-image subsets

Aggregation rule (same as the rest of the paper): average inside each group first (Duke: dataset; Srinivasan: volume;
OCTDL: patient), then mean and sample SD (ddof=1) across groups.  Images / runs are never treated as independent samples.

Outputs:
  results/paper/tables/extra_*.csv   numerical tables
  results/paper/tables/extra_*.tex   LaTeX table bodies used by the paper
  results/paper/figures/extra_*.pdf  (+ .png)
  results/paper/tables/extra_facts.json   every number quoted in the text of the extended Results subsection

Run from the project root:  python scripts/extra_results.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

RES = ROOT / "results"
EX = RES / "extra_datasets"
OUT_T = RES / "paper" / "tables"
OUT_F = RES / "paper" / "figures"
OUT_T.mkdir(parents=True, exist_ok=True)
OUT_F.mkdir(parents=True, exist_ok=True)

COLS = ["group_id", "image_id", "track", "noise_type", "noise_level", "wavelet", "level",
        "threshold_mode", "threshold_strategy", "method", "PSNR", "SSIM", "CNR", "ENL"]
NEW = {"srinivasan2014": "Srinivasan 2014", "octdl": "OCTDL"}
DS_ORDER = ["duke2012", "srinivasan2014", "octdl"]
DS_NAME = {"duke2012": "Duke 2012", **NEW}
NOISE_ORDER = ["gaussian", "speckle", "poisson", "salt_and_pepper"]
NOISE_NAME = {"gaussian": "Gaussian", "speckle": "Speckle", "poisson": "Poisson", "salt_and_pepper": "Salt-and-pepper"}
FAMILIES = ["haar", "db2", "db4", "db8", "sym4", "sym8"]
FAM_NAME = {"haar": "Haar", "db2": "db2", "db4": "db4", "db8": "db8", "sym4": "sym4", "sym8": "sym8"}
FILT_LABEL = {"gaussian_filter(sigma=1.0)": r"Gaussian $\sigma{=}1$", "gaussian_filter(sigma=2.0)": r"Gaussian $\sigma{=}2$",
              "median_filter(size=3)": r"Median $3{\times}3$", "median_filter(size=5)": r"Median $5{\times}5$"}
FILTERS = list(FILT_LABEL)
CFG = ["wavelet", "level", "threshold_mode", "threshold_strategy"]
COLORS = {"duke2012": "#4C72B0", "srinivasan2014": "#DD8452", "octdl": "#55A868"}
FACTS: dict = {}


def sd(x):
    x = np.asarray(x, float)
    return float(np.std(x, ddof=1)) if len(x) > 1 else float("nan")


def cfgid(df):
    return df.wavelet.astype(str) + "|" + df.level.astype(int).astype(str) + "|" + df.threshold_mode + "|" + df.threshold_strategy


# ------------------------------------------------------------------ loading
def load_duke() -> pd.DataFrame:
    b = pd.read_csv(RES / "tables" / "full_track_b_results.csv")
    b = b[(b.homomorphic == False)]  # noqa: E712  (Track B has no homomorphic rows)
    b = b.rename(columns={"dataset_id": "group_id"})
    b["image_id"] = b.group_id
    b["track"] = "B"
    n = pd.read_csv(OUT_T / "noisy_input_track_b_per_condition.csv").rename(columns={"dataset_id": "group_id"})
    n["image_id"] = n.group_id
    n["track"] = "B"
    n["method"] = "noisy_input"
    out = pd.concat([b[COLS], n.reindex(columns=COLS)], ignore_index=True)
    out["group_id"] = out.group_id.astype(str)
    out["dataset"] = "duke2012"
    return out


def load_new(name: str) -> dict:
    s = pd.read_csv(EX / "sym8_all_images" / f"{name}_results.csv", usecols=COLS)
    d = pd.read_csv(EX / f"{name}_results_db8_all.csv", usecols=COLS)
    allimg = pd.concat([s, d[d.method == "wavelet"]], ignore_index=True)
    sub = pd.read_csv(EX / f"{name}_results_sub150_6wavelets.csv", usecols=COLS)
    for x in (allimg, sub):
        x["group_id"] = x.group_id.astype(str)
        x["dataset"] = name
    return {"all": allimg, "sub": sub}


# ------------------------------------------------------------------ helpers
def grp_mean(df, by, col):
    """mean per group first, then mean / SD across groups, for each key in `by`."""
    pg = df.groupby(by + ["group_id"])[col].mean().reset_index()
    g = pg.groupby(by)[col]
    return pd.DataFrame({"mean": g.mean(), "sd": g.agg(sd), "n_groups": g.size()}).reset_index()


def best_cfg(df, col="PSNR", by=()):
    """best configuration by group-averaged mean of `col` (ties: first)."""
    df = df.copy()
    df["cfg"] = cfgid(df)
    r = grp_mean(df, list(by) + ["cfg"], col)
    idx = r.groupby(list(by))["mean"].idxmax() if by else r["mean"].idxmax()
    return r.loc[idx] if by else r.loc[[idx]]


def pair_stats(df, a_name, b_name, col):
    """paired difference b - a per group (mean over everything else inside each group)."""
    w = df[df.method == "wavelet"]
    pg = w.groupby(["wavelet", "group_id"])[col].mean().unstack(0)
    diff = pg[b_name] - pg[a_name]
    return {"a": float(pg[a_name].mean()), "b": float(pg[b_name].mean()), "diff": float(diff.mean()),
            "diff_sd": sd(diff), "wins": int((diff > 0).sum()), "n": int(len(diff))}


# ------------------------------------------------------------------ main
def main():
    duke = load_duke()
    new = {k: load_new(k) for k in NEW}
    full = {"duke2012": duke, **{k: v["all"] for k, v in new.items()}}  # sym8 (+db8 for new) all images
    bnoise = {k: v[(v.track == "B")] for k, v in full.items()}

    # ---- T0 dataset summary (new datasets)
    summ = []
    for k in NEW:
        a = new[k]["all"]
        s = pd.read_csv(EX / f"{k}_results_db8_all.csv", usecols=["image_id", "group_id", "label", "height", "width"]).drop_duplicates("image_id")
        summ.append({"dataset": NEW[k], "images": s.image_id.nunique(), "groups": s.group_id.nunique(),
                     "height_min": s.height.min(), "height_max": s.height.max(), "width_min": s.width.min(), "width_max": s.width.max(),
                     "labels": ", ".join(f"{c} {n}" for c, n in s.label.value_counts().items())})
        FACTS[f"{k}_n_rows_sym8"] = int(len(a[a.wavelet == "sym8"]) + len(a[a.method.str.contains("filter|noisy", na=False)]))
    pd.DataFrame(summ).to_csv(OUT_T / "extra_dataset_summary.csv", index=False)
    FACTS["summary"] = summ

    # ---- T1 Track B per noise type: noisy / best baseline / best fixed sym8 / best fixed db8 (all images)
    rows = []
    for k in DS_ORDER:
        b = bnoise[k]
        for nt in NOISE_ORDER:
            x = b[b.noise_type == nt]
            r = {"dataset": k, "noise": nt}
            ni = x[x.method == "noisy_input"]
            r["noisy_PSNR"], r["noisy_SSIM"] = grp_mean(ni.assign(m=1), ["m"], "PSNR")["mean"][0], grp_mean(ni.assign(m=1), ["m"], "SSIM")["mean"][0]
            fl = x[x.method.isin(FILTERS)].assign(wavelet="-", level=0, threshold_mode="-", threshold_strategy=x.method)
            bf = best_cfg(fl)
            r["filter"] = bf.cfg.iloc[0].split("|")[-1]
            r["filter_PSNR"] = bf["mean"].iloc[0]
            r["filter_PSNR_sd"] = bf["sd"].iloc[0]
            fsel = fl[fl.method == r["filter"]]
            r["filter_SSIM"] = grp_mean(fsel.assign(m=1), ["m"], "SSIM")["mean"][0]
            for wv in ("sym8", "db8"):
                w = x[(x.method == "wavelet") & (x.wavelet == wv)]
                bw = best_cfg(w)
                c = bw.cfg.iloc[0]
                r[f"{wv}_cfg"] = c
                r[f"{wv}_PSNR"] = bw["mean"].iloc[0]
                r[f"{wv}_PSNR_sd"] = bw["sd"].iloc[0]
                ws = w.assign(cfg=cfgid(w))
                r[f"{wv}_SSIM"] = grp_mean(ws[ws.cfg == c].assign(m=1), ["m"], "SSIM")["mean"][0]
            rows.append(r)
    t1 = pd.DataFrame(rows)
    t1.to_csv(OUT_T / "extra_trackB_by_noise_type.csv", index=False)
    FACTS["t1"] = t1.round(3).to_dict("records")

    # ---- T2 wavelet family comparison: Duke (all 17) vs 150-image subsets (all configs, all conditions)
    fam = []
    famsrc = {"duke2012": duke[duke.method == "wavelet"], **{k: new[k]["sub"][(new[k]["sub"].track == "B") & (new[k]["sub"].method == "wavelet")] for k in NEW}}
    for k in DS_ORDER:
        w = famsrc[k]
        for col in ("PSNR", "SSIM"):
            g = grp_mean(w, ["wavelet"], col).set_index("wavelet")
            for f in FAMILIES:
                fam.append({"dataset": k, "metric": col, "wavelet": f, "mean": g.loc[f, "mean"], "sd": g.loc[f, "sd"], "n_groups": g.loc[f, "n_groups"]})
        bc = best_cfg(w.assign(), by=())  # best over all families
        FACTS[f"best_cfg_all_families_{k}"] = {"cfg": bc.cfg.iloc[0], "PSNR": float(bc["mean"].iloc[0])}
        for f in FAMILIES:
            bf = best_cfg(w[w.wavelet == f])
            fam.append({"dataset": k, "metric": "bestfixed_PSNR", "wavelet": f, "mean": bf["mean"].iloc[0], "sd": bf["sd"].iloc[0], "n_groups": bf["n_groups"].iloc[0], "cfg": bf.cfg.iloc[0]})
    t2 = pd.DataFrame(fam)
    t2.to_csv(OUT_T / "extra_wavelet_families.csv", index=False)
    FACTS["t2"] = t2.round(4).to_dict("records")

    # representativeness of the 150-image subsets: sym8 on subset vs sym8 on all images
    rep = {}
    for k in NEW:
        sa = new[k]["all"]
        sa = sa[(sa.track == "B") & (sa.method == "wavelet") & (sa.wavelet == "sym8")]
        ids = set(new[k]["sub"].image_id)
        ss = sa[sa.image_id.isin(ids)]
        rep[k] = {"sym8_all_PSNR": float(grp_mean(sa.assign(m=1), ["m"], "PSNR")["mean"][0]),
                  "sym8_subset_PSNR": float(grp_mean(ss.assign(m=1), ["m"], "PSNR")["mean"][0]),
                  "subset_groups": int(ss.group_id.nunique())}
    FACTS["subset_representativeness"] = rep

    # ---- T3 paired sym8 vs db8 on ALL images
    pr = []
    for k in DS_ORDER:
        b = bnoise[k]
        w = b[b.method == "wavelet"]
        for col in ("PSNR", "SSIM"):
            ps = pair_stats(b, "sym8", "db8", col)
            pr.append({"dataset": k, "metric": col, "noise": "all", **ps})
        for nt in NOISE_ORDER:
            ps = pair_stats(b[b.noise_type == nt], "sym8", "db8", "PSNR")
            pr.append({"dataset": k, "metric": "PSNR", "noise": nt, **ps})
        # Track B best fixed (all-condition) already in T1; level effect later
    t3 = pd.DataFrame(pr)
    t3.to_csv(OUT_T / "extra_sym8_vs_db8_paired.csv", index=False)
    FACTS["t3"] = t3.round(4).to_dict("records")

    # ---- T4 Track C (real noise, no reference): CNR / ENL
    tc = []
    for k in NEW:
        c = new[k]["all"]
        c = c[c.track == "C"]
        # the fixed configuration chosen in Track B (best sym8 config over all conditions) is also used here
        b = bnoise[k]
        wb = b[(b.method == "wavelet") & (b.wavelet == "sym8")]
        fixed = best_cfg(wb).cfg.iloc[0]
        items = {"Noisy input": c[c.method == "noisy_input"]}
        for f in FILTERS:
            items[f] = c[c.method == f]
        cw = c[c.method == "wavelet"].assign(cfg=cfgid(c[c.method == "wavelet"]))
        items[f"sym8 best fixed ({fixed})"] = cw[cw.cfg == fixed]
        items["db8 (same cfg)"] = cw[cw.cfg == fixed.replace("sym8", "db8")]
        items["sym8, mean of 24 configs"] = cw[cw.wavelet == "sym8"]
        for nm, x in items.items():
            if x.empty:
                continue
            g1 = grp_mean(x.assign(m=1), ["m"], "CNR")
            g2 = grp_mean(x.assign(m=1), ["m"], "ENL")
            tc.append({"dataset": k, "method": nm, "CNR": g1["mean"][0], "CNR_sd": g1["sd"][0], "ENL": g2["mean"][0], "ENL_sd": g2["sd"][0]})
        FACTS[f"{k}_fixed_cfg_trackB"] = fixed
    t4 = pd.DataFrame(tc)
    t4.to_csv(OUT_T / "extra_trackC_cnr_enl.csv", index=False)
    FACTS["t4"] = t4.round(3).to_dict("records")

    # ---- T5 level effect (sym8, Track B, mean over mode / strategy / noise types)
    lv = []
    for k in DS_ORDER:
        w = bnoise[k]
        w = w[(w.method == "wavelet") & (w.wavelet == "sym8")]
        g = grp_mean(w, ["level"], "PSNR")
        for _, r in g.iterrows():
            lv.append({"dataset": k, "level": int(r.level), "PSNR": r["mean"], "sd": r.sd})
        for nt in NOISE_ORDER:
            g2 = grp_mean(w[w.noise_type == nt], ["level"], "PSNR")
            for _, r in g2.iterrows():
                lv.append({"dataset": k, "noise": nt, "level": int(r.level), "PSNR": r["mean"], "sd": r.sd})
    t5 = pd.DataFrame(lv)
    t5.to_csv(OUT_T / "extra_level_effect.csv", index=False)
    FACTS["t5"] = t5.round(3).to_dict("records")

    # ---- evaluation counts
    cnt = {}
    for k in NEW:
        a = new[k]["all"]
        s = new[k]["sub"]
        cnt[k] = {"rows_sym8_all": int(len(pd.read_csv(EX / 'sym8_all_images' / f'{k}_results.csv', usecols=['image_id']))),
                  "rows_db8_all": int(len(pd.read_csv(EX / f'{k}_results_db8_all.csv', usecols=['image_id']))),
                  "rows_sub150": int(len(s))}
    FACTS["evaluation_counts"] = cnt

    make_figures(t1, t2, t3, t5)
    make_latex(t1, t2, t3, t4)
    with open(OUT_T / "extra_facts.json", "w") as f:
        json.dump(FACTS, f, indent=1, default=float)
    print("done")


# ------------------------------------------------------------------ figures
def style():
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7,
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.dpi": 150, "pdf.fonttype": 42})


def save(fig, name):
    fig.savefig(OUT_F / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT_F / f"{name}.png", bbox_inches="tight", dpi=200)
    plt.close(fig)


def make_figures(t1, t2, t3, t5):
    style()
    # Fig: Track B per noise type, 3 panels (one per database)
    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.7), sharey=True)
    series = [("Unprocessed image", "noisy_PSNR", "#9AA0A6"), ("Best baseline filter", "filter_PSNR", "#8172B3"),
              ("sym8 (best fixed)", "sym8_PSNR", "#4C72B0"), ("db8 (best fixed)", "db8_PSNR", "#C44E52")]
    for ax, k in zip(axs, DS_ORDER):
        d = t1[t1.dataset == k].set_index("noise").loc[NOISE_ORDER]
        x = np.arange(len(NOISE_ORDER))
        for i, (lab, col, c) in enumerate(series):
            ax.bar(x + (i - 1.5) * 0.2, d[col], 0.2, label=lab, color=c)
        ax.set_xticks(x)
        ax.set_xticklabels(["Gauss.", "Speck.", "Pois.", "S&P"])
        ax.set_title(DS_NAME[k])
    axs[0].set_ylabel("PSNR (dB), mean over groups")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, "extra_trackB_noise_types")

    # Fig: wavelet families (dot plot, mean +- SD across groups; no truncated bars)
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6))
    for ax, col, yl in zip(axs, ("PSNR", "SSIM"), ("Track B PSNR (dB)", "Track B SSIM")):
        for i, k in enumerate(DS_ORDER):
            d = t2[(t2.dataset == k) & (t2.metric == col)].set_index("wavelet").loc[FAMILIES]
            ax.errorbar(np.arange(6) + (i - 1) * 0.18, d["mean"], yerr=d["sd"], fmt="o", ms=3.5, capsize=2, lw=0.8,
                        color=COLORS[k], label=DS_NAME[k])
        ax.set_xticks(range(6))
        ax.set_xticklabels([FAM_NAME[f] for f in FAMILIES])
        ax.set_ylabel(yl)
        ax.grid(axis="y", lw=0.3, alpha=0.6)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, "extra_wavelet_families")

    # Fig: paired sym8 vs db8 by noise type
    fig, ax = plt.subplots(figsize=(3.5, 2.5))
    for i, k in enumerate(DS_ORDER):
        d = t3[(t3.dataset == k) & (t3.metric == "PSNR") & (t3.noise.isin(NOISE_ORDER))].set_index("noise").loc[NOISE_ORDER]
        ax.bar(np.arange(4) + (i - 1) * 0.27, d["diff"], 0.27, yerr=d["diff_sd"], capsize=1.5, color=COLORS[k], label=DS_NAME[k], error_kw={"lw": 0.6})
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(range(4))
    ax.set_xticklabels(["Gauss.", "Speckle", "Poisson", "S&P"])
    ax.set_ylabel("PSNR(db8) $-$ PSNR(sym8) (dB)")
    ax.legend(frameon=False)
    save(fig, "extra_sym8_vs_db8")

    # Fig: level effect
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.5))
    for k in DS_ORDER:
        d = t5[(t5.dataset == k) & (t5.noise.isna())]
        axs[0].errorbar(d.level, d.PSNR, yerr=d.sd, marker="o", ms=3, capsize=1.5, lw=1, color=COLORS[k], label=DS_NAME[k])
    axs[0].set_xlabel("Decomposition level")
    axs[0].set_ylabel("Track B PSNR (dB), all noise")
    axs[0].set_xticks([1, 2, 3, 4])
    axs[0].legend(frameon=False)
    ls = {"gaussian": "-", "speckle": "--", "poisson": ":", "salt_and_pepper": "-."}
    for k in NEW:
        for nt in NOISE_ORDER:
            d = t5[(t5.dataset == k) & (t5.noise == nt)]
            axs[1].plot(d.level, d.PSNR, ls[nt], marker="o", ms=2.5, lw=1, color=COLORS[k], label=f"{DS_NAME[k]}, {NOISE_NAME[nt]}")
    axs[1].set_xlabel("Decomposition level")
    axs[1].set_xticks([1, 2, 3, 4])
    axs[1].set_ylim(19, 37)
    axs[1].legend(frameon=False, fontsize=5.5, ncol=2, loc="upper center")
    save(fig, "extra_level_effect")


# ------------------------------------------------------------------ LaTeX bodies
def f2(x):
    return f"{x:.2f}"


def make_latex(t1, t2, t3, t4):
    # Track B per noise type
    L = []
    for k in DS_ORDER:
        d = t1[t1.dataset == k].set_index("noise").loc[NOISE_ORDER]
        for i, nt in enumerate(NOISE_ORDER):
            r = d.loc[nt]
            first = rf"\multirow{{4}}{{*}}{{{DS_NAME[k]}}}" if i == 0 else ""
            cfg = lambda c: c.replace("|", ", ").replace("L", "L")  # noqa: E731
            L.append(f"{first} & {NOISE_NAME[nt]} & {f2(r.noisy_PSNR)} & {FILT_LABEL[r['filter']]} & {f2(r.filter_PSNR)} & "
                     f"{f2(r.sym8_PSNR)} & {f2(r.db8_PSNR)} \\\\")
        L.append(r"\midrule" if k != DS_ORDER[-1] else "")
    open(OUT_T / "extra_table_trackB_noise.tex", "w").write("\n".join(l for l in L if l != "") + "\n")

    # wavelet family table: rows = family; columns = dataset PSNR mean ± sd (all configs), and best-fixed
    L = []
    for f in FAMILIES:
        cells = []
        for k in DS_ORDER:
            p = t2[(t2.dataset == k) & (t2.metric == "PSNR") & (t2.wavelet == f)].iloc[0]
            s = t2[(t2.dataset == k) & (t2.metric == "SSIM") & (t2.wavelet == f)].iloc[0]
            b = t2[(t2.dataset == k) & (t2.metric == "bestfixed_PSNR") & (t2.wavelet == f)].iloc[0]
            cells.append(f"{f2(p['mean'])} $\\pm$ {f2(p['sd'])} & {s['mean']:.3f} & {f2(b['mean'])}")
        L.append(f"{FAM_NAME[f]} & " + " & ".join(cells) + r" \\")
    open(OUT_T / "extra_table_families.tex", "w").write("\n".join(L) + "\n")

    # paired sym8 vs db8
    L = []
    for k in DS_ORDER:
        p = t3[(t3.dataset == k) & (t3.metric == "PSNR") & (t3.noise == "all")].iloc[0]
        s = t3[(t3.dataset == k) & (t3.metric == "SSIM") & (t3.noise == "all")].iloc[0]
        L.append(f"{DS_NAME[k]} & {p.n} & {f2(p.a)} & {f2(p.b)} & {p['diff']:+.2f} $\\pm$ {p.diff_sd:.2f} & {p.wins}/{p.n} & "
                 f"{s.a:.3f} & {s.b:.3f} & {s['diff']:+.4f} $\\pm$ {s.diff_sd:.4f} \\\\")
    open(OUT_T / "extra_table_paired.tex", "w").write("\n".join(L) + "\n")

    # Track C
    L = []
    for k in NEW:
        d = t4[t4.dataset == k]
        for i, (_, r) in enumerate(d.iterrows()):
            first = rf"\multirow{{{len(d)}}}{{*}}{{{DS_NAME[k]}}}" if i == 0 else ""
            nm = FILT_LABEL.get(r["method"], r["method"].replace("_", r"\_"))
            nm = nm.replace("(", " (").replace("|", ", ")
            L.append(f"{first} & {nm} & {r.CNR:.3f} $\\pm$ {r.CNR_sd:.3f} & {r.ENL:.2f} $\\pm$ {r.ENL_sd:.2f} \\\\")
        L.append(r"\midrule" if k != list(NEW)[-1] else "")
    open(OUT_T / "extra_table_trackC.tex", "w").write("\n".join(l for l in L if l != "") + "\n")

    # summary: margin of the best DWT (sym8 or db8) over the best baseline filter, per noise type and database
    L, rows = [], []
    for nt in NOISE_ORDER:
        cells = []
        for k in DS_ORDER:
            r = t1[(t1.dataset == k) & (t1.noise == nt)].iloc[0]
            fam = "sym8" if r.sym8_PSNR >= r.db8_PSNR else "db8"
            m = max(r.sym8_PSNR, r.db8_PSNR) - r.filter_PSNR
            cells.append(f"{m:+.2f} ({fam})".replace("-", "$-$"))
            rows.append({"noise": nt, "dataset": k, "margin_dB": m, "family": fam, "baseline": r["filter"]})
        L.append(f"{NOISE_NAME[nt]} & " + " & ".join(cells) + r" \\")
    open(OUT_T / "extra_table_summary.tex", "w").write(chr(10).join(L) + chr(10))
    pd.DataFrame(rows).to_csv(OUT_T / "extra_summary_margins.csv", index=False)


if __name__ == "__main__":
    main()
