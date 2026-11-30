"""Figure 2: expulsion orders by citizenship group.

Panel A: orders per resident foreign national of the group. Panel B: share of
convictions carrying an order.

Output: ``figure_2.csv`` with ``orders``, ``convictions`` and ``residents`` per
year and citizenship group.
"""

from __future__ import annotations

import pandas as pd

from reform import io
from reform.analysis.output import save, suppress


def main(sample: pd.DataFrame) -> None:
    """Count orders, convictions and residents by year and citizenship group."""
    keys = ["year", "country_group"]
    counts = sample.groupby(keys, observed=True)["expulsion"].agg(
        orders="sum", convictions="size"
    )
    residents = (
        io.read_temp("foreigners", columns=keys)
        .astype({"year": "int64"})
        .groupby(keys, observed=True)
        .size()
        .rename("residents")
    )
    out = counts.join(residents, how="left")
    save(suppress(out, "orders", "convictions"), "figure_2")
