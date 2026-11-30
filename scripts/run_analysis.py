"""Run the analysis: build the analysis sample once and write the CSV files
behind every figure and table to ``output/``.

Usage::

    python scripts/run_analysis.py
"""

from __future__ import annotations

import time

from reform.analysis import sample as analysis_sample
from reform.analysis.figures import (
    figure_1,
    figure_2,
    figure_3,
    figure_4,
    figure_5,
    figure_6,
    figure_a1,
)
from reform.analysis.tables import table_a1

MODULES = [
    figure_1,
    figure_2,
    figure_3,
    figure_4,
    figure_5,
    figure_6,
    figure_a1,
    table_a1,
]


def main() -> None:
    """Build the sample and run each analysis module."""
    sample = analysis_sample.build()
    for module in MODULES:
        start = time.perf_counter()
        module.main(sample)
        print(f"{module.__name__:<45} {time.perf_counter() - start:7.1f}s", flush=True)


if __name__ == "__main__":
    main()
