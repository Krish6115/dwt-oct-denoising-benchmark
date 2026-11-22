"""
A09 - Manifest (path, size, SHA-256) of every project file READ by the analysis scripts, so the exact inputs are on record.
Output: A09_source_manifest.csv
"""
import pandas as pd
from common import *
files = [TRACK_A_CSV, TRACK_B_CSV, TABLES / "summary_best.csv", TABLES / "final_experiment_summary.md", TABLES / "validation_review.md",
         TABLES / "figure_status.md", TABLES / "figure_completion_report.md", TABLES / "manual_figure_instructions.md",
         ROOT / "results" / "dataset_inventory.csv", ROOT / "results" / "demo" / "metrics.json", ROOT / "results" / "demo" / "msbtd_metrics.json",
         CONFIG_YAML, VALIDATION_YAML, ROOT / "main.py", ROOT / "README.md", ROOT / "requirements.txt", ROOT / "cv_pAPER.pdf",
         DATASET_DIR / "Readme.txt", ROOT / "P_code_Final_Code for publication" / "README.txt"]
files += sorted((ROOT / "src").glob("*.py")) + sorted((ROOT / "scripts").glob("*.py")) + [ROOT / "generate_figures.py", ROOT / "generate_figures_8_9.py"]
files += sorted(DATASET_DIR.glob("*/*Raw Image.tif")) + sorted(DATASET_DIR.glob("*/*Averaged Image.tif")) + sorted(DATASET_DIR.rglob("*.mat"))
rows = [{"path": str(p.relative_to(ROOT)).replace("\\", "/"), "bytes": p.stat().st_size, "sha256": sha256(p)} for p in files if p.exists()]
pd.DataFrame(rows).to_csv(OUT / "A09_source_manifest.csv", index=False); print(len(rows), "files hashed")
