"""Figure 5: share of convictions with an expulsion order by group, before and
after the reform, as paired horizontal bars."""

from __future__ import annotations

from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import pandas as pd

from reform.defaults import PERIODS
from reform.visualization import style

ROWS: Dict[str, List[Tuple[str, str, str]]] = {
    "Family": [
        ("status", "Married", "Married"),
        ("status", "Cohabiting", "Cohabiting"),
        ("status", "Single", "Neither"),
    ],
    "Children": [
        ("has_children", "True", "Has children"),
        ("has_children", "False", "No children"),
    ],
    "Background": [
        ("ie_type", "Descendant", "Descendant"),
        ("ie_type", "Immigrant", "Immigrant"),
    ],
    "Labour market": [
        ("employed", "True", "Employed"),
        ("employed", "False", "Not employed"),
    ],
    "Criminal record": [
        ("priors", "True", "Earlier conviction"),
        ("priors", "False", "No earlier conviction"),
    ],
}
"""Groups of rows: (indicator, value, label)."""

BAR: float = 0.38
"""Height of each bar; the two periods share one row."""


def draw(name: str) -> None:
    """Draw ``{name}`` from ``{name}.csv`` (layout of ``figure_5.csv``)."""
    data = style.read(name, dtype={"value": str}).set_index(
        ["indicator", "value", "period"]
    )
    share = 100 * data["orders"] / data["convictions"]

    # Row positions from the top, with a heading and a gap per group
    rows, headings, y = [], [], 0.0
    for heading, items in ROWS.items():
        headings.append((heading, y))
        y += 0.9
        for indicator, value, label in items:
            rows.append((indicator, value, label, y))
            y += 1.0
        y += 0.4

    fig, ax = plt.subplots(figsize=(style.FIGSIZE[0], 0.42 * y + 1))
    offsets = dict(zip(PERIODS, (-BAR / 2, BAR / 2)))
    for indicator, value, _, pos in rows:
        for period in PERIODS:
            s = share.get((indicator, value, period), float("nan"))
            ax.barh(
                pos + offsets[period],
                0 if pd.isna(s) else s,
                height=BAR,
                color=style.PERIOD_SHADES[period],
                label=period if pos == rows[0][3] else None,
            )
            ax.text(
                (0 if pd.isna(s) else s) + 0.3,
                pos + offsets[period],
                "–" if pd.isna(s) else f"{s:.1f}",
                va="center",
                fontsize=10,
            )

    ax.set_yticks([r[3] for r in rows])
    ax.set_yticklabels([r[2] for r in rows])
    for heading, pos in headings:
        ax.text(
            -0.02,
            pos,
            heading,
            transform=ax.get_yaxis_transform(),
            ha="right",
            va="center",
            style="italic",
            fontweight="bold",
        )
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(y - 0.4, -0.6)
    ax.set_xlim(left=0)
    ax.set_xlabel("Share of convictions with an expulsion order (%)")
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=len(PERIODS))
    style.save(fig, name)


def main() -> None:
    """Draw ``figure_5`` from ``figure_5.csv``."""
    draw("figure_5")
