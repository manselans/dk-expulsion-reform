"""Table 1: characteristics of convicted persons by expulsion order and period.

Means before and after the reform for convictions with and without an order,
with Welch's t-test of equal means across periods.

Output: ``table_1.csv`` with, per variable and order status, the mean and
number of observations in each period and the p-value. A period's mean and
count, and the p-value, are blacked out where the count, or for binary
variables the implied number with or without the characteristic, lies within
:data:`reform.defaults.DISCRETION`.
"""

from __future__ import annotations

from typing import List

import pandas as pd
from scipy.stats import ttest_ind

from reform.analysis.output import save
from reform.config import PATHS
from reform.defaults import DISCRETION, PERIODS

VARIABLES: List[str] = [
    "married",
    "cohabiting",
    "has_children",
    "Immigrant",
    "Descendant",
    "age",
    "seniority",
    "months",
    "priors",
    "employed",
    "fulltime",
]
"""Rows of the table, in order."""

BINARY: List[str] = [
    "married",
    "cohabiting",
    "has_children",
    "Immigrant",
    "Descendant",
    "employed",
    "fulltime",
]
"""Rows that are shares, whose means imply counts."""


def _compare(before: pd.Series, after: pd.Series) -> pd.Series:
    """Means, counts and Welch's p-value for two samples."""
    before, after = before.dropna(), after.dropna()
    pre, post = PERIODS
    return pd.Series(
        {
            f"mean_{pre}": before.mean(),
            f"mean_{post}": after.mean(),
            f"count_{pre}": len(before),
            f"count_{post}": len(after),
            "p": ttest_ind(before, after, equal_var=False).pvalue,
        }
    )


def _suppress(table: pd.DataFrame) -> pd.DataFrame:
    """Black out the period's mean and count, and the p-value, where a cell
    is small."""
    table = table.copy()
    binary = table.index.get_level_values("variable").isin(BINARY)
    for period in PERIODS:
        mean, count = f"mean_{period}", f"count_{period}"
        events = (table[mean] * table[count]).round()
        small = (
            table[count].between(*DISCRETION)
            | (binary & events.between(*DISCRETION))
            | (binary & (table[count] - events).between(*DISCRETION))
        )
        table.loc[small, [mean, count, "p"]] = float("nan")
    return table


def main(sample: pd.DataFrame) -> None:
    """Compare means across periods for convictions with and without an order."""
    data = sample.dropna(subset=["period"]).assign(
        Immigrant=lambda d: d["ie_type"].eq("Immigrant"),
        Descendant=lambda d: d["ie_type"].eq("Descendant"),
    )
    data[VARIABLES] = data[VARIABLES].astype(float)
    pre, post = PERIODS

    rows = {
        (variable, expulsion): _compare(
            group.loc[group["period"].eq(pre), variable],
            group.loc[group["period"].eq(post), variable],
        )
        for expulsion, group in data.groupby("expulsion")
        for variable in VARIABLES
    }
    table = pd.DataFrame(rows).T.rename_axis(["variable", "expulsion"])
    table = _suppress(table)
    save(table, "table_1", directory=PATHS.tables)
