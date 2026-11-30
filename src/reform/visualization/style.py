"""Plotting settings and helpers shared by all figures."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from cycler import cycler

from reform.config import PATHS
from reform.defaults import PERIODS, REFORM_YEAR

# --- Settings ----------------------------------------------------------------

FORMATS: Tuple[str, ...] = ("png", "eps",)
"""File formats each figure is saved in, e.g. ("png", "tiff", "eps")."""

FIGSIZE: Tuple[float, float] = (8, 6)
"""Size of a single panel."""

GRAYS: List[str] = ["0.0", "0.4", "0.6", "0.8", "0.5", "0.7"]
LINESTYLES: List[str] = ["-", "--", ":", "-.", "-", "--"]
HATCHES: List[str] = ["//", "..", "xx", "++", "oo", "\\\\"]

PERIOD_SHADES: Dict[str, str] = dict(zip(PERIODS, ["0.7", "0.2"]))
"""Bar colours for the before and after periods."""

RC_PARAMS: Dict[str, object] = {
    "figure.dpi": 100,
    "figure.figsize": FIGSIZE,
    "figure.constrained_layout.use": True,
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "font.size": 12,
    "legend.frameon": False,
    "savefig.dpi": 300,  # resolution of png and tiff; eps is vector
    "savefig.bbox": "tight",
    "axes.titlepad": 10,
    "axes.prop_cycle": cycler(color=GRAYS) + cycler(linestyle=LINESTYLES),
}

# --- Helpers -----------------------------------------------------------------


def setup() -> None:
    """Apply the project's matplotlib settings."""
    mpl.rcParams.update(RC_PARAMS)


def panels(ncols: int = 1) -> Tuple[plt.Figure, List[plt.Axes]]:
    """A figure with *ncols* panels side by side, each of size :data:`FIGSIZE`."""
    width, height = FIGSIZE
    fig, axes = plt.subplots(1, ncols, figsize=(width * ncols, height), squeeze=False)
    return fig, list(axes[0])


def mark_reform(ax: plt.Axes) -> None:
    """Dashed vertical line between the year before and the reform year."""
    ax.axvline(REFORM_YEAR - 0.5, color="0.5", linestyle="--", linewidth=1)


def legend_below(ax: plt.Axes, ncol: int) -> None:
    """Legend centred below the axes."""
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=ncol)


def read(name: str, directory: Path = PATHS.figures, **kwargs: object) -> pd.DataFrame:
    """Read ``{directory}/{name}.csv``."""
    return pd.read_csv(directory / f"{name}.csv", **kwargs)


def save(fig: plt.Figure, name: str, directory: Path = PATHS.figures) -> None:
    """Save *fig* as ``{directory}/{name}.{format}`` for each of :data:`FORMATS`
    and close it. TIFF files are LZW-compressed."""
    for fmt in FORMATS:
        kwargs = {"pil_kwargs": {"compression": "tiff_lzw"}} if fmt == "tiff" else {}
        fig.savefig(directory / f"{name}.{fmt}", format=fmt, **kwargs)
    plt.close(fig)
