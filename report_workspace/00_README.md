# Report workspace (scaffold only)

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
