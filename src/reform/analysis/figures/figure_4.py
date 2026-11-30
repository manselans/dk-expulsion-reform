"""Figure 4: sentence length before and after the reform.

Kernel density estimates of sentence length in months, by expulsion order and
period, on a grid from zero to the 99th percentile of each group.

Output: ``figure_4.csv`` with ``x`` and ``density`` per order status and period.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

from reform.analysis.output import save

GRID_POINTS: int = 200
UPPER_QUANTILE: float = 0.99


def _density(values: pd.Series) -> pd.DataFrame:
    """Gaussian kernel density of *values* on an even grid."""
    values = values.dropna().astype(float)
    x = np.linspace(0, values.quantile(UPPER_QUANTILE), GRID_POINTS)
    return pd.DataFrame({"x": x, "density": gaussian_kde(values)(x)})


def main(sample: pd.DataFrame) -> None:
    """Estimate sentence-length densities by order status and period."""
    densities = (
        sample.dropna(subset=["period"])
        .groupby(["expulsion", "period"])["months"]
        .apply(_density)
        .reset_index(level=-1, drop=True)
    )
    save(densities, "figure_4")
