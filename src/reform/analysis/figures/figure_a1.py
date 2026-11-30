"""Figure A1: as Figure 5, for MENAPT citizens only.

Output: ``figure_a1.csv`` (same layout as ``figure_5.csv``).
"""

from __future__ import annotations

import pandas as pd

from reform.analysis.figures.figure_5 import risks
from reform.analysis.output import save


def main(sample: pd.DataFrame) -> None:
    """Orders and convictions by group for MENAPT citizens."""
    save(risks(sample.loc[sample["country_group"].eq("MENAPT")]), "figure_a1")
