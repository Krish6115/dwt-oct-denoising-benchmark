"""
common.py - shared helpers for the additional-analysis scripts.

READ-ONLY with respect to the project: nothing here writes into the project's
original folders. All outputs go to <project>/report_workspace/analysis/outputs.

Project root resolution order:
  1. environment variable CV_ROOT
  2. three levels above this file  (<root>/report_workspace/analysis/scripts/common.py)
"""
import os, sys, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("CV_ROOT", HERE.parents[2])).resolve()
OUT = HERE.parent / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))

TABLES = ROOT / "results" / "tables"
TRACK_A_CSV = TABLES / "full_track_a_results.csv"
TRACK_B_CSV = TABLES / "full_track_b_results.csv"
CONFIG_YAML = ROOT / "configs" / "experiment_config.yaml"
VALIDATION_YAML = ROOT / "configs" / "validation_config.yaml"
DATASET_DIR = ROOT / "Sparsity_SDOCT_DATASET_2012"

METRICS = ["MSE", "PSNR", "SSIM", "edge_preservation", "CNR", "ENL"]
CONFIG_KEYS = ["wavelet", "level", "threshold_mode", "threshold_strategy", "homomorphic"]

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def load_entries():
    """Dataset discovery exactly as the project does it (src.dataset_loader)."""
    import logging
    logging.disable(logging.CRITICAL)
    from src.dataset_loader import discover_datasets
    return discover_datasets(str(DATASET_DIR))

def get_roi_dict(config, ds_id, shape):
    from src.experiment_runner import _get_rois      # project's own ROI selection
    return _get_rois(config, ds_id, shape)

def load_config(path=None):
    from src.experiment_runner import load_config as lc
    return lc(str(path or CONFIG_YAML))

def sd(x):
    """Sample standard deviation (ddof=1) across datasets."""
    import numpy as np
    x = np.asarray(x, float)
    return float(np.std(x, ddof=1)) if len(x) > 1 else float("nan")
