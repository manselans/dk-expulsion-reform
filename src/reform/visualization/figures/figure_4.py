"""Figure 4: sentence-length densities before and after the reform, with (A)
and without (B) an expulsion order."""

from __future__ import annotations

from reform.defaults import PERIODS
from reform.visualization import style

X_MAX: float = 60
"""Upper limit of the x axis in months; the tails beyond are cut."""


def main() -> None:
    """Draw ``figure_4`` from ``figure_4.csv``."""
    data = style.read("figure_4")

    fig, axes = style.panels(ncols=2)
    for ax, expulsion, title in zip(
        axes, (True, False), ("A. Expulsion order", "B. No expulsion order")
    ):
        for period in PERIODS:
            d = data.loc[data["expulsion"].eq(expulsion) & data["period"].eq(period)]
            ax.plot(d["x"], d["density"], label=period)
        ax.set(
            xlabel="Sentence length (months)",
            ylabel="Density",
            title=title,
            xlim=(0, X_MAX),
        )
        ax.set_ylim(bottom=0)
        style.legend_below(ax, ncol=len(PERIODS))
    style.save(fig, "figure_4")
