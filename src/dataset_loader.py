"""
dataset_loader.py — Duke MSBTD SDOCT dataset discovery and loading.

Automatically discovers all 17 dataset folders in the Duke SDOCT dataset,
handles naming inconsistencies, and provides structured access to image pairs.

Design decisions
----------------
- File naming varies across folders (e.g., folder 2 uses ``2_R_`` prefix).
  We use glob-based pattern matching rather than hard-coded filenames.
- The original dataset is treated as READ-ONLY. All images are loaded into
  memory as copies; no modification is made to the source files.
- MSBTD ``.mat`` result files are loaded via ``scipy.io.loadmat``.
- MSBTD ``.tif`` result files are cropped (height 280 px) and are loaded
  but flagged as partial-height for comparison purposes.
"""

from __future__ import annotations

import os
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

from src.utils import get_project_root, setup_logging

logger = setup_logging("dataset_loader")

# Default dataset root relative to project
_DEFAULT_DATASET_DIR = "Sparsity_SDOCT_DATASET_2012"


# ==============================================================================
# Data structures
# ==============================================================================

@dataclass
class DatasetEntry:
    """
    Represents one OCT dataset (one B-scan pair + optional MSBTD results).

    Attributes
    ----------
    dataset_id : int
        Numeric identifier (1–17).
    raw_path : Path
        Absolute path to the raw/test OCT image.
    reference_path : Path
        Absolute path to the averaged (high-SNR reference) image.
    msbtd_mat_path : Path or None
        Path to the original MSBTD result ``.mat`` file, if present.
    msbtd_tif_path : Path or None
        Path to the original MSBTD result ``.tif`` file, if present.
        NOTE: This is typically a *cropped* image (280 px height).
    raw_shape : tuple of int
        (height, width) of the raw image.
    ref_shape : tuple of int
        (height, width) of the reference image.
    msbtd_tif_shape : tuple of int or None
        (height, width) of the MSBTD TIF result, if available.
    """
    dataset_id: int
    raw_path: Path
    reference_path: Path
    msbtd_mat_path: Optional[Path] = None
    msbtd_tif_path: Optional[Path] = None
    raw_shape: Tuple[int, int] = (0, 0)
    ref_shape: Tuple[int, int] = (0, 0)
    msbtd_tif_shape: Optional[Tuple[int, int]] = None
    metadata: Dict = field(default_factory=dict)


# ==============================================================================
# Discovery
# ==============================================================================

def _find_file(folder: Path, pattern_keywords: List[str]) -> Optional[Path]:
    """
    Find a single file in *folder* whose name contains ALL of the given keywords
    (case-insensitive).  Returns None if no match or multiple ambiguous matches.
    """
    matches = []
    for f in folder.iterdir():
        if f.is_file():
            name_lower = f.name.lower()
            if all(kw.lower() in name_lower for kw in pattern_keywords):
                matches.append(f)
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        # Prefer the one that also contains the dataset id
        folder_name = folder.name
        refined = [m for m in matches if folder_name in m.stem]
        if len(refined) == 1:
            return refined[0]
        # Return first match with a warning
        logger.warning(
            "Ambiguous matches for %s in %s: %s — using first",
            pattern_keywords, folder, [m.name for m in matches],
        )
        return matches[0]
    return None


def discover_datasets(
    dataset_root: Optional[str] = None,
) -> List[DatasetEntry]:
    """
    Discover all valid OCT dataset pairs in the Duke SDOCT dataset.

    Parameters
    ----------
    dataset_root : str, optional
        Path to the dataset directory.  If relative, resolved from the
        project root.  Defaults to ``Sparsity_SDOCT_DATASET_2012``.

    Returns
    -------
    list of DatasetEntry
        Sorted by ``dataset_id``.  Entries with missing raw or reference
        images are logged and excluded.
    """
    if dataset_root is None:
        dataset_root = _DEFAULT_DATASET_DIR

    root = Path(dataset_root)
    if not root.is_absolute():
        root = get_project_root() / root

    if not root.exists():
        raise FileNotFoundError(f"Dataset root does not exist: {root}")

    entries: List[DatasetEntry] = []

    # Iterate over subdirectories that are numeric
    for child in sorted(root.iterdir(), key=lambda p: int(p.name) if p.name.isdigit() else 999):
        if not child.is_dir() or not child.name.isdigit():
            continue

        ds_id = int(child.name)

        # Find raw / test image
        raw_path = _find_file(child, ["raw", "image", ".tif"])
        if raw_path is None:
            logger.warning("Dataset %d: No raw image found — skipping", ds_id)
            continue

        # Find averaged / reference image
        ref_path = _find_file(child, ["averaged", "image", ".tif"])
        if ref_path is None:
            logger.warning("Dataset %d: No averaged image found — skipping", ds_id)
            continue

        # Find MSBTD .mat result (optional)
        msbtd_mat = _find_file(child, ["msbtd", "result", ".mat"])

        # Find MSBTD .tif result (optional)
        msbtd_tif = _find_file(child, ["msbtd", "result", ".tif"])
        # Disambiguate from the .mat hit — ensure it is actually a .tif
        if msbtd_tif is not None and msbtd_tif.suffix.lower() != ".tif":
            msbtd_tif = None

        # Read image shapes (without loading full pixel data)
        raw_img = Image.open(raw_path)
        ref_img = Image.open(ref_path)
        raw_shape = (raw_img.height, raw_img.width)
        ref_shape = (ref_img.height, ref_img.width)

        msbtd_tif_shape = None
        if msbtd_tif is not None:
            try:
                msbtd_img = Image.open(msbtd_tif)
                msbtd_tif_shape = (msbtd_img.height, msbtd_img.width)
            except Exception as e:
                logger.warning("Dataset %d: Cannot read MSBTD TIF: %s", ds_id, e)

        entry = DatasetEntry(
            dataset_id=ds_id,
            raw_path=raw_path,
            reference_path=ref_path,
            msbtd_mat_path=msbtd_mat,
            msbtd_tif_path=msbtd_tif,
            raw_shape=raw_shape,
            ref_shape=ref_shape,
            msbtd_tif_shape=msbtd_tif_shape,
            metadata={
                "raw_filename": raw_path.name,
                "ref_filename": ref_path.name,
                "dimensions_match": raw_shape == ref_shape,
            },
        )
        entries.append(entry)
        logger.info(
            "Dataset %2d: raw=%s ref=%s  shapes=%s/%s  match=%s",
            ds_id, raw_path.name, ref_path.name,
            raw_shape, ref_shape, raw_shape == ref_shape,
        )

    logger.info("Discovered %d valid dataset pairs", len(entries))
    return entries


# ==============================================================================
# Image loading
# ==============================================================================

def load_image_uint8(path: Path) -> np.ndarray:
    """
    Load a grayscale image as a uint8 NumPy array.

    Parameters
    ----------
    path : Path
        Absolute path to the image file.

    Returns
    -------
    np.ndarray
        2-D array with dtype uint8, shape (height, width).

    Raises
    ------
    FileNotFoundError
        If the file does not exist.
    ValueError
        If the image cannot be converted to grayscale.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {path}")

    img = Image.open(path)
    if img.mode != "L":
        logger.info("Converting %s from mode %s to grayscale", path.name, img.mode)
        img = img.convert("L")

    return np.array(img, dtype=np.uint8)


def load_image_float(path: Path) -> np.ndarray:
    """
    Load a grayscale image and normalize to float64 in [0, 1].

    Parameters
    ----------
    path : Path
        Absolute path to the image file.

    Returns
    -------
    np.ndarray
        2-D array with dtype float64, values in [0.0, 1.0].
    """
    img_uint8 = load_image_uint8(path)
    return img_uint8.astype(np.float64) / 255.0


def load_msbtd_mat(path: Path) -> Optional[np.ndarray]:
    """
    Attempt to load the MSBTD result from a ``.mat`` file.

    Inspects all variables in the file and returns the first 2-D numeric
    array found (the denoised image).

    Parameters
    ----------
    path : Path
        Path to the ``.mat`` file.

    Returns
    -------
    np.ndarray or None
        The denoised image array, or None if loading fails.
    """
    try:
        import scipy.io as sio
        mat = sio.loadmat(str(path))
        for key, val in mat.items():
            if key.startswith("_"):
                continue
            if isinstance(val, np.ndarray) and val.ndim == 2 and val.size > 100:
                logger.info(
                    "MAT %s: found variable '%s' with shape %s dtype %s",
                    path.name, key, val.shape, val.dtype,
                )
                return val.astype(np.float64)
        logger.warning("MAT %s: no suitable 2-D array found", path.name)
    except Exception as e:
        logger.warning("Failed to load MAT file %s: %s", path.name, e)
    return None
