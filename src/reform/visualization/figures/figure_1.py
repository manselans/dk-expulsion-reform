"""Figure 1: convictions with and without an expulsion order (bars) and the
share with an order (line), by year."""

from __future__ import annotations

from reform.visualization import style


def main() -> None:
    """Draw ``figure_1`` from ``figure_1.csv``."""
    data = style.read("figure_1", index_col="year")
    without = data["convictions"] - data["orders"].fillna(0)
    share = 100 * data["orders"] / data["convictions"]

    fig, (ax,) = style.panels()
    ax.bar(data.index, without, color="0.35", label="No expulsion order")
    ax.bar(
        data.index,
        data["orders"],
        bottom=without,
        color="0.75",
        label="Expulsion order",
    )
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of convictions")
    style.mark_reform(ax)

    right = ax.twinx()
    right.plot(share.index, share, color="0.0", label="Share with an order (%)")
    right.set_ylabel("Share with an expulsion order (%)")
    right.set_ylim(bottom=0)

    handles = [
        *ax.get_legend_handles_labels()[0],
        *right.get_legend_handles_labels()[0],
    ]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    style.save(fig, "figure_1")
