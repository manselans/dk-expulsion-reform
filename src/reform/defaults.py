"""Project-wide parameters.

Plotting settings live in :mod:`reform.visualization.style`.
"""

from __future__ import annotations

from typing import Dict, Tuple

YEARS: Tuple[int, int] = (2000, 2021)
"""First and last year of convictions and expulsion orders."""

REFORM_YEAR: int = 2017
"""Year the reform took effect."""

PERIODS: Dict[str, Tuple[int, int]] = {
    "2013-2016": (2013, 2016),
    "2018-2021": (2018, 2021),
}
"""Before and after windows (first and last year) for pre/post comparisons."""

DISCRETION: Tuple[int, int] = (1, 2)
"""Cell counts in this range are suppressed in exported results."""
