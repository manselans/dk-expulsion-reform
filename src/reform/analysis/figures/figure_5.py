"""Figure 5: share of convictions with an expulsion order by group, before and
after the reform.

Groups: family status, children, immigrant or descendant, employment and
earlier convictions, measured as in :mod:`reform.analysis.sample`. Rows
without a value for an indicator are left out of that indicator.

Output: ``figure_5.csv`` with ``orders`` and ``convictions`` per indicator,
value and period.
"""

from __future__ import annotations

from typing import List

import pandas as pd

from reform.analysis.output import save, suppress

INDICATORS: List[str] = ["status", "has_children", "ie_type", "employed", "priors"]
"""Indicator columns of the sample."""

BINARY: List[str] = ["has_children", "employed", "priors"]
"""Indicators coded as true/false (or 1/0)."""


def _values(sample: pd.DataFrame, indicator: str) -> pd.Series:
    """Indicator values as strings ("True"/"False" for binary indicators)."""
    col = sample[indicator]
    if indicator in BINARY:
        col = col.astype("boolean").map({True: "True", False: "False"})
    return col.astype(object).rename("value")


def risks(sample: pd.DataFrame) -> pd.DataFrame:
    """Orders and convictions by indicator, value and period."""
    sample = sample.dropna(subset=["period"])
    frames = {
        indicator: sample.groupby([_values(sample, indicator), "period"])[
            "expulsion"
        ].agg(orders="sum", convictions="size")
        for indicator in INDICATORS
    }
    out = pd.concat(frames, names=["indicator"])
    return suppress(out, "orders", "convictions")


def main(sample: pd.DataFrame) -> None:
    """Orders and convictions by group for all foreign nationals."""
    save(risks(sample), "figure_5")
