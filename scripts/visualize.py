"""Draw the figures and tables: turn the CSV files in ``output/`` into image
and LaTeX files next to them.

Usage::

    python scripts/visualize.py
"""

from __future__ import annotations

from reform.visualization import style
from reform.visualization.figures import (
    figure_1,
    figure_2,
    figure_3,
    figure_4,
    figure_5,
    figure_6,
    figure_a1,
)
from reform.visualization.tables import table_a1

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
    """Apply the plotting settings and run each visualization module."""
    style.setup()
    for module in MODULES:
        module.main()
        print(module.__name__, flush=True)


if __name__ == "__main__":
    main()
