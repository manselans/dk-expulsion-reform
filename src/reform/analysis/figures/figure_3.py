"""Figure 3: expulsion orders by offence type.

Panel A: offence mix of orders. Panel B: share of convictions carrying an
order. Orders that could not be linked to a conviction count as "other".

Output: ``figure_3.csv`` with ``orders`` and ``convictions`` per year and
offence type.
"""

from __future__ import annotations

import pandas as pd

from reform.analysis.output import save, suppress


def main(sample: pd.DataFrame) -> None:
    """Count orders and convictions by year and offence type."""
    counts = sample.groupby(["year", "crime_type"], observed=True)["expulsion"].agg(
        orders="sum", convictions="size"
    )
    save(suppress(counts, "orders", "convictions"), "figure_3")
