"""Figure 6: presence in Denmark in the years around the first expulsion order.

Each person with an expulsion order in the periods
(:data:`reform.defaults.PERIODS`) is followed over :data:`WINDOW` years around
the year of their first order in the periods. A person is present in a year if recorded in the
population register at the end of that year (``present`` bitmask from
:mod:`reform.etl.migration`).

Shares are computed for all persons and for persons present at the end of the
year before the order.

Output: ``figure_6.csv`` with the share present per sample
(``all``/``present_before``), period and year relative to the order; shares
resting on one or two persons present or absent are suppressed.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from reform import io
from reform.analysis.output import save, suppress
from reform.etl.migration import YEARS as PRESENCE_YEARS

WINDOW: range = range(-4, 5)
"""Years relative to the year of the order."""


def _first_orders(sample: pd.DataFrame) -> pd.DataFrame:
    """ID, period and year of each person's first order in the periods."""
    orders = sample.loc[sample["expulsion"] & sample["period"].notna()]
    first = orders.sort_values("date").drop_duplicates("pnr")
    return first[["pnr", "period", "year"]].astype({"pnr": "int64", "year": "int64"})


def _panel(people: pd.DataFrame) -> pd.DataFrame:
    """Yearly panel over :data:`WINDOW` with presence (NaN outside the register years)."""
    presence = io.read_temp("presence", columns=["pnr", "present"])
    people = people.merge(
        presence.astype({"pnr": "int64"}), on="pnr", how="inner", validate="1:1"
    )

    panel = people.loc[people.index.repeat(len(WINDOW))].reset_index(drop=True)
    panel["t"] = np.tile(np.array(WINDOW), len(people))
    bit = (panel["year"] + panel["t"] - PRESENCE_YEARS[0]).to_numpy()
    observed = (bit >= 0) & (bit <= PRESENCE_YEARS[1] - PRESENCE_YEARS[0])

    mask = panel["present"].to_numpy(dtype=np.uint64)
    shifted = mask >> np.clip(bit, 0, 63).astype(np.uint64)
    panel["present"] = np.where(observed, (shifted & np.uint64(1)).astype(float), np.nan)
    return panel


def _counts(panel: pd.DataFrame) -> pd.DataFrame:
    """Persons present and observed by period and year relative to the order."""
    return (
        panel.dropna(subset=["present"])
        .groupby(["period", "t"])["present"]
        .agg(present="sum", persons="size")
    )


def main(sample: pd.DataFrame) -> None:
    """Count persons present by sample, period and year relative to the order."""
    panel = _panel(_first_orders(sample))
    before = panel.loc[panel["t"].eq(-1) & panel["present"].eq(1), "pnr"]

    counts = pd.concat(
        {
            "all": _counts(panel),
            "present_before": _counts(panel.loc[panel["pnr"].isin(before)]),
        },
        names=["sample"],
    )
    counts = suppress(counts, "present", "persons")
    share = (counts["present"] / counts["persons"]).astype(float).rename("share")
    save(share.to_frame(), "figure_6")
