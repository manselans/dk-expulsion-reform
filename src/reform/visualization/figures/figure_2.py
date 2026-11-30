"""Figure 2: expulsion orders per 10,000 residents (A) and share of
convictions with an order (B), by citizenship group."""

from __future__ import annotations

from typing import List

from reform.visualization import style

GROUPS: List[str] = ["MENAPT", "Western", "Other"]
PER: int = 10_000
"""Orders are shown per this many residents."""


def main() -> None:
    """Draw ``figure_2`` from ``figure_2.csv``."""
    data = style.read("figure_2")
    wide = data.pivot(index="year", columns="country_group")
    per_resident = PER * wide["orders"] / wide["residents"]
    share = 100 * wide["orders"] / wide["convictions"]

    fig, (left, right) = style.panels(ncols=2)
    for ax, values, ylabel, title in (
        (
            left,
            per_resident,
            f"Expulsion orders per {PER:,} residents",
            f"A. Expulsion orders per {PER:,} residents",
        ),
        (
            right,
            share,
            "Share of convictions with an expulsion order (%)",
            "B. Share of convictions with an expulsion order",
        ),
    ):
        for group in GROUPS:
            ax.plot(values.index, values[group], label=group)
        ax.set(xlabel="Year", ylabel=ylabel, title=title)
        ax.set_ylim(bottom=0)
        style.mark_reform(ax)
        style.legend_below(ax, ncol=len(GROUPS))
    style.save(fig, "figure_2")
