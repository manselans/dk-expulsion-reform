"""Figure 6: share present in Denmark by years since the first expulsion order,
before and after the reform, for all persons (A) and for persons present at the
end of the year before the order (B)."""

from __future__ import annotations

from reform.defaults import PERIODS
from reform.visualization import style

PANELS = [
    ("all", "A. All"),
    ("present_before", "B. Present the year before the order"),
]
"""(sample, panel title)."""


def main() -> None:
    """Draw ``figure_6`` from ``figure_6.csv``."""
    data = style.read("figure_6")
    data["share"] = 100 * data["share"]

    fig, axes = style.panels(ncols=2)
    for ax, (sample, title) in zip(axes, PANELS):
        d = data.loc[data["sample"].eq(sample)]
        for period in PERIODS:
            p = d.loc[d["period"].eq(period)]
            ax.plot(p["t"], p["share"], label=period)
        ax.axvline(0, color="0.5", linestyle="--", linewidth=1)
        ax.set(
            xlabel="Years since the year of the order",
            ylabel="Share present in Denmark (%)",
            title=title,
            ylim=(0, 100),
            xticks=sorted(d["t"].unique()),
        )
        style.legend_below(ax, ncol=len(PERIODS))
    style.save(fig, "figure_6")
