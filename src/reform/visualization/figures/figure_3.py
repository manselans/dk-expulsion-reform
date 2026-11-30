"""Figure 3: offence mix of expulsion orders (A) and share of convictions with
an order (B), by offence type."""

from __future__ import annotations

from typing import Dict

import pandas as pd

from reform.visualization import style

CRIMES: Dict[str, str] = {
    "violence": "Violence",
    "property": "Property",
    "narcotics": "Narcotics",
    "other": "Other",
}


def main() -> None:
    """Draw ``figure_3`` from ``figure_3.csv``."""
    data = style.read("figure_3")
    wide = data.pivot(index="year", columns="crime_type")
    orders = wide["orders"][list(CRIMES)]
    mix = orders.div(orders.sum(axis=1), axis=0)
    share = 100 * orders / wide["convictions"][list(CRIMES)]

    fig, (left, right) = style.panels(ncols=2)

    bottom = pd.Series(0.0, index=mix.index)
    for (crime, label), color, hatch in zip(CRIMES.items(), style.GRAYS, style.HATCHES):
        left.bar(
            mix.index,
            mix[crime],
            bottom=bottom,
            color=color,
            hatch=hatch,
            edgecolor="white",
            label=label,
        )
        bottom += mix[crime].fillna(0)
    left.set(
        xlabel="Year",
        ylabel="Share of expulsion orders",
        title="A. Offences behind expulsion orders",
        ylim=(0, 1),
    )

    for crime, label in CRIMES.items():
        right.plot(share.index, share[crime], label=label)
    right.set(
        xlabel="Year",
        ylabel="Share of convictions with an expulsion order (%)",
        title="B. Share of convictions with an expulsion order",
    )
    right.set_ylim(bottom=0)

    for ax in (left, right):
        style.mark_reform(ax)
        style.legend_below(ax, ncol=len(CRIMES))
    style.save(fig, "figure_3")
