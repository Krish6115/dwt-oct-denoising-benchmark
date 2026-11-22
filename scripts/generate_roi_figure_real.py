"""Real-ROI version of the CNR/ENL region figure (paper Fig. 4).
Uses the same ROIs as the experiment runner (src.experiment_runner._get_rois), not fixed fractions.
Run from project root: python scripts/generate_roi_figure_real.py [dataset_id]"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patches as P
from src.dataset_loader import discover_datasets, load_image_float
from src.experiment_runner import _get_rois, load_config
cfg = load_config(str(ROOT / "configs" / "experiment_config.yaml"))
did = int(sys.argv[1]) if len(sys.argv) > 1 else 1
e = [x for x in discover_datasets(str(ROOT / "Sparsity_SDOCT_DATASET_2012")) if x.dataset_id == did][0]
img = load_image_float(e.reference_path); r = _get_rois(cfg, did, img.shape)
fig, ax = plt.subplots(figsize=(4, 3)); ax.imshow(img, cmap="gray"); ax.axis("off")
for k, c in (("signal", "lime"), ("background", "red")):
    R = r[k]; y0, y1, x0, x1 = R.row_start, R.row_end, R.col_start, R.col_end
    print(k, r[k])
    ax.add_patch(P.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=c, lw=1.5, label=k))
ax.legend(fontsize=6); out = ROOT / "results" / "paper" / "figures"; out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / "roi_real.png", dpi=300, bbox_inches="tight")
