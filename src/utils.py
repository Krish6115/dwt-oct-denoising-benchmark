"""
utils.py — Shared utilities for the OCT wavelet denoising project.

Provides:
    - Project path resolution (all paths relative to project root)
    - Logging configuration
    - Reproducible random number generator creation
    - Safe directory creation
    - Timestamp formatting
"""

import os
import logging
import datetime
from pathlib import Path
from typing import Optional

import numpy as np


# ==============================================================================
# Path resolution
# ==============================================================================

def get_project_root() -> Path:
    """Return the project root directory (parent of src/)."""
    return Path(__file__).resolve().parent.parent


def resolve_path(*parts: str) -> Path:
    """
    Resolve a path relative to the project root.

    Parameters
    ----------
    *parts : str
        Path components relative to the project root.

    Returns
    -------
    Path
        Absolute resolved path.
    """
    return get_project_root().joinpath(*parts)


def ensure_dir(path: Path) -> Path:
    """
    Create a directory (and parents) if it does not exist.

    Parameters
    ----------
    path : Path
        Directory path to create.

    Returns
    -------
    Path
        The same path, for chaining convenience.
    """
    path.mkdir(parents=True, exist_ok=True)
    return path


# ==============================================================================
# Logging
# ==============================================================================

def setup_logging(
    name: str = "oct_denoising",
    level: int = logging.INFO,
    log_file: Optional[str] = None,
) -> logging.Logger:
    """
    Configure and return a logger.

    Parameters
    ----------
    name : str
        Logger name.
    level : int
        Logging level (default: INFO).
    log_file : str, optional
        If provided, also log to this file path.

    Returns
    -------
    logging.Logger
        Configured logger instance.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        # Already configured — avoid duplicate handlers
        return logger

    logger.setLevel(level)
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s %(name)s — %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    ch = logging.StreamHandler()
    ch.setLevel(level)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    # Optional file handler
    if log_file is not None:
        log_path = Path(log_file)
        ensure_dir(log_path.parent)
        fh = logging.FileHandler(str(log_path), encoding="utf-8")
        fh.setLevel(level)
        fh.setFormatter(formatter)
        logger.addHandler(fh)

    return logger


# ==============================================================================
# Reproducibility
# ==============================================================================

def get_rng(seed: int = 42) -> np.random.Generator:
    """
    Create a reproducible NumPy random number generator.

    Parameters
    ----------
    seed : int
        Random seed (default: 42).

    Returns
    -------
    np.random.Generator
        Seeded random number generator.
    """
    return np.random.default_rng(seed)


# ==============================================================================
# Timestamps
# ==============================================================================

def timestamp_str() -> str:
    """Return an ISO-8601 timestamp string (filesystem-safe)."""
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
