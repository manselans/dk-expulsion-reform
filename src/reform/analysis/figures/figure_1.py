"""Figure 1: convictions with a prison sentence, with and without an expulsion
order, by year.

Output: ``figure_1.csv`` with ``orders`` and ``convictions`` (all rows) per year.
"""

from __future__ import annotations

import pandas as pd

from reform.analysis.output import save, suppress


def main(sample: pd.DataFrame) -> None:
    """Count orders and convictions by year."""
    counts = sample.groupby("year")["expulsion"].agg(orders="sum", convictions="size")
    save(suppress(counts, "orders", "convictions"), "figure_1")
