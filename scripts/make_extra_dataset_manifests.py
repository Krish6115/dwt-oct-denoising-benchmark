"""
make_extra_dataset_manifests.py -- reproducible sampling of the two additional OCT datasets.

Outputs (filenames only, no image data) to configs/extra_dataset_manifests/:
  srinivasan2014_manifest.csv : 13 evenly spaced B-scans per volume from the middle 60 % of each of the 45 volumes
                                (15 NORMAL, 15 AMD, 15 DME) -> 585 B-scans
  octdl_manifest.csv          : 1 randomly chosen image per patient (seed 42) -> one image per patient, all 7 classes

Run from the project root:  python scripts/make_extra_dataset_manifests.py
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EXTRA = ROOT / "extra_datasets"
OUT = ROOT / "configs" / "extra_dataset_manifests"
SEED = 42
PER_VOLUME = 13
MIDDLE_FRACTION = 0.6


def _num(p: Path) -> int:
    return int(re.sub(r"\D", "", p.stem) or 0)


def srinivasan() -> list[dict]:
    base = EXTRA / "srinivasan2014" / "extracted" / "Publication_Dataset"
    rows = []
    for vol in sorted(base.iterdir(), key=lambda p: (re.sub(r"\d", "", p.name), int(re.sub(r"\D", "", p.name)))):
        files = sorted((vol / "TIFFs" / "8bitTIFFs").glob("*.tif"), key=_num)
        n = len(files)
        lo = int(round(n * (1 - MIDDLE_FRACTION) / 2))
        hi = n - lo
        idx = np.unique(np.linspace(lo, hi - 1, PER_VOLUME).round().astype(int))
        cls = re.sub(r"\d", "", vol.name)
        for i in idx:
            rows.append({
                "dataset": "srinivasan2014", "group_id": vol.name, "label": cls,
                "relative_path": files[i].relative_to(EXTRA).as_posix(),
                "volume_bscans": n,
            })
    return rows


def octdl() -> list[dict]:
    rng = np.random.default_rng(SEED)
    labels = EXTRA / "octdl" / "OCTDL_labels.csv"
    by_patient: dict[str, list[dict]] = {}
    with open(labels, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            by_patient.setdefault(r["patient_id"], []).append(r)
    rows = []
    for pid in sorted(by_patient, key=int):
        r = by_patient[pid][rng.integers(len(by_patient[pid]))]
        path = EXTRA / "octdl" / "extracted" / "OCTDL" / r["disease"] / f"{r['file_name']}.jpg"
        if not path.exists():
            raise FileNotFoundError(path)
        rows.append({
            "dataset": "octdl", "group_id": pid, "label": r["disease"],
            "relative_path": path.relative_to(EXTRA).as_posix(),
            "volume_bscans": len(by_patient[pid]),
        })
    return rows


SUB_N = 150


def subsample(rows: list[dict], n: int = SUB_N) -> list[dict]:
    """Seeded 150-image subsample, stratified by class (proportional, largest remainder),
    drawn as evenly as possible across volumes/patients (round-robin over groups)."""
    rng = np.random.default_rng(SEED)
    classes = sorted({r["label"] for r in rows})
    counts = {c: sum(r["label"] == c for r in rows) for c in classes}
    raw = {c: n * counts[c] / len(rows) for c in classes}
    alloc = {c: int(np.floor(raw[c])) for c in classes}
    for c in sorted(classes, key=lambda c: raw[c] - alloc[c], reverse=True)[: n - sum(alloc.values())]:
        alloc[c] += 1
    picked = []
    for c in classes:
        groups: dict[str, list[dict]] = {}
        for r in rows:
            if r["label"] == c:
                groups.setdefault(r["group_id"], []).append(r)
        order = list(groups)
        rng.shuffle(order)
        for g in order:
            rng.shuffle(groups[g])
        k = 0
        while alloc[c] > len([p for p in picked if p["label"] == c]):
            g = order[k % len(order)]
            if groups[g]:
                picked.append(groups[g].pop())
            k += 1
    return picked


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in (("srinivasan2014", srinivasan()), ("octdl", octdl())):
        out = OUT / f"{name}_manifest.csv"
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        labels = {}
        for r in rows:
            labels[r["label"]] = labels.get(r["label"], 0) + 1
        print(f"{name}: {len(rows)} images, {len({r['group_id'] for r in rows})} groups, per class {labels} -> {out}")
        sub = subsample(rows)
        out = OUT / f"{name}_sub150_manifest.csv"
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(sub[0]))
            w.writeheader()
            w.writerows(sub)
        labels = {}
        for r in sub:
            labels[r["label"]] = labels.get(r["label"], 0) + 1
        print(f"  subsample: {len(sub)} images, {len({r['group_id'] for r in sub})} groups, per class {labels} -> {out}")


if __name__ == "__main__":
    main()
