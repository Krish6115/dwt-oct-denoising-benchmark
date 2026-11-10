"""
roi_tools.py — Region of Interest (ROI) tools for OCT-specific metrics.

Provides a configurable ROI system used by CNR and ENL calculations.
ROIs can be defined:
    1. Programmatically as (row_start, row_end, col_start, col_end) tuples
    2. Via a YAML configuration file
    3. Via default approximate regions

Important
---------
Do NOT use arbitrarily invented "anatomical" regions.
Default ROIs are documented as approximate and should be adjusted
per dataset for rigorous analysis.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import yaml


@dataclass
class ROI:
    """
    A rectangular region of interest.

    Attributes
    ----------
    name : str
        Descriptive name (e.g., 'retinal_layers', 'background').
    row_start : int
        Starting row (inclusive).
    row_end : int
        Ending row (exclusive).
    col_start : int
        Starting column (inclusive).
    col_end : int
        Ending column (exclusive).
    """
    name: str
    row_start: int
    row_end: int
    col_start: int
    col_end: int

    def extract(self, img: np.ndarray) -> np.ndarray:
        """
        Extract the ROI from an image.

        Parameters
        ----------
        img : np.ndarray
            2-D image array.

        Returns
        -------
        np.ndarray
            Sub-array corresponding to this ROI.

        Raises
        ------
        ValueError
            If the ROI is out of bounds for the image.
        """
        h, w = img.shape[:2]
        if (self.row_start < 0 or self.row_end > h or
                self.col_start < 0 or self.col_end > w):
            raise ValueError(
                f"ROI '{self.name}' ({self.row_start}:{self.row_end}, "
                f"{self.col_start}:{self.col_end}) is out of bounds "
                f"for image shape ({h}, {w})"
            )
        return img[self.row_start:self.row_end, self.col_start:self.col_end]


def get_default_rois(image_shape: Tuple[int, int]) -> Dict[str, ROI]:
    """
    Generate default approximate ROIs based on image dimensions.

    These are heuristic regions:
    - **signal**: Central retinal region (middle 40% height, middle 60% width)
    - **background**: Top 15% of the image (typically vitreous/dark region)

    Parameters
    ----------
    image_shape : tuple of int
        (height, width).

    Returns
    -------
    dict of str → ROI
        Default ROIs keyed by name.

    Notes
    -----
    These are approximate regions suitable for initial experiments.
    For rigorous analysis, ROIs should be manually defined per dataset
    or specified in the experiment configuration.
    """
    h, w = image_shape

    # Signal region: central retinal layers (approximate)
    sig_r0 = int(h * 0.30)
    sig_r1 = int(h * 0.70)
    sig_c0 = int(w * 0.20)
    sig_c1 = int(w * 0.80)

    # Background region: top portion (vitreous)
    bg_r0 = int(h * 0.02)
    bg_r1 = int(h * 0.15)
    bg_c0 = int(w * 0.20)
    bg_c1 = int(w * 0.80)

    return {
        "signal": ROI("signal", sig_r0, sig_r1, sig_c0, sig_c1),
        "background": ROI("background", bg_r0, bg_r1, bg_c0, bg_c1),
    }


def load_rois_from_yaml(
    yaml_path: str,
    dataset_id: Optional[int] = None,
) -> Dict[str, ROI]:
    """
    Load ROI definitions from a YAML file.

    Expected YAML format::

        rois:
          default:
            signal: [row_start, row_end, col_start, col_end]
            background: [row_start, row_end, col_start, col_end]
          dataset_1:
            signal: [100, 350, 200, 800]
            background: [10, 70, 200, 800]

    Parameters
    ----------
    yaml_path : str
        Path to the YAML file.
    dataset_id : int, optional
        If provided, looks for dataset-specific ROIs first, then
        falls back to 'default'.

    Returns
    -------
    dict of str → ROI
    """
    with open(yaml_path, "r") as f:
        data = yaml.safe_load(f)

    roi_data = data.get("rois", {})

    # Try dataset-specific first
    section = None
    if dataset_id is not None:
        section = roi_data.get(f"dataset_{dataset_id}")
    if section is None:
        section = roi_data.get("default", {})

    rois = {}
    for name, coords in section.items():
        if isinstance(coords, list) and len(coords) == 4:
            rois[name] = ROI(name, *coords)
    return rois
