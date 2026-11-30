"""Gather convictions and link expulsion orders to them.

Convictions of foreign nationals come from the conviction data (one record per
final conviction, built from KRAF, KRSI and KRAN). Convictions of the same
person on the same day are combined into one. Expulsion orders come from the
entry-ban data of the Danish National Police (PAC) and are linked to the
person's latest conviction on or before the date of the order. Convictions are
kept only if the person was a foreign national at the end of the year of the
conviction or of the year before.

Output: ``convictions.parquet``, one row per conviction and order. A conviction
followed by several orders has one row per order; an order without an earlier
conviction has a row of its own without conviction information.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Set

import pandas as pd

from reform import io
from reform.config import PATHS
from reform.defaults import YEARS

# --- Settings ----------------------------------------------------------------

CONVICTION_COLUMNS: List[str] = [
    "pnr",
    "conviction_date",
    "crime_type",
    "prison_sentence",
    "prison_days",
    "suspended_days",
]

CRIME_TYPES: List[str] = ["other", "property", "narcotics", "violence"]
"""Offence types from least to most serious."""

CRIME_RECODE: Dict[str, str] = {
    "sexual": "violence",
    "tax": "other",
    "weapons": "other",
    "substances": "other",
}
"""Offence types merged into the types in :data:`CRIME_TYPES`."""

SENTENCES: List[str] = ["prison_sentence", "prison_days", "suspended_days"]

# --- I/O ---
CONVICTIONS: Path = PATHS.data.crime / "noas_incidentdata/incidentdata.parquet"
PAC: Path = PATHS.data.dst / "Eksterne data/rf0961502_udrejseforbud.sas7bdat"

INPUT: str = "foreigners"
OUTPUT: str = "convictions"

# --- Steps -------------------------------------------------------------------


def _orders(ids: Set[int]) -> pd.DataFrame:
    """Expulsion orders issued to *ids* within :data:`YEARS`."""
    orders = pd.read_sas(PAC)
    orders = pd.DataFrame(
        {
            "pnr": pd.to_numeric(orders["INR"], errors="coerce"),
            "expulsion_date": pd.to_datetime(orders["AFGOERDTO"], errors="coerce"),
        }
    )
    keep = orders["pnr"].isin(ids) & orders["expulsion_date"].dt.year.between(*YEARS)
    return orders.loc[keep].astype({"pnr": "int64"})


def _convictions(ids: Set[int]) -> pd.DataFrame:
    """Convictions of *ids*, with same-day convictions combined.

    The offence type of a combined conviction is the most serious of the day;
    sentences are summed. ``priors`` marks persons convicted on an earlier day.
    """
    out = pd.read_parquet(
        CONVICTIONS, columns=CONVICTION_COLUMNS, filters=[("pnr", "in", list(ids))]
    )
    out[["pnr", *SENTENCES]] = out[["pnr", *SENTENCES]].apply(
        pd.to_numeric, errors="coerce"
    )
    out["conviction_date"] = pd.to_datetime(out["conviction_date"], errors="coerce")

    # Offence type as ordered codes, so that the most serious is the maximum
    crime = pd.Categorical(
        out["crime_type"].replace(CRIME_RECODE), categories=CRIME_TYPES, ordered=True
    )
    out["crime_type"] = crime.codes  # -1 for missing

    out = (
        out.groupby(["pnr", "conviction_date"])
        .agg(
            crime_type=("crime_type", "max"),
            prison_sentence=("prison_sentence", "max"),
            prison_days=("prison_days", "sum"),
            suspended_days=("suspended_days", "sum"),
        )
        .reset_index()
    )
    out["crime_type"] = pd.Categorical.from_codes(
        out["crime_type"], categories=CRIME_TYPES, ordered=True
    )
    out[SENTENCES] = out[SENTENCES].fillna(0)
    out["prison_sentence"] = out[SENTENCES].gt(0).any(axis=1)

    # Rows are sorted by person and date after the groupby
    out["priors"] = out.groupby("pnr").cumcount().gt(0)
    return out.astype({"pnr": "int64"})


def _link_orders(convictions: pd.DataFrame, orders: pd.DataFrame) -> pd.DataFrame:
    """Link each order to the person's latest conviction on or before it.

    Adds ``expulsion`` (row carries an order), ``unmatched_order`` (order
    without an earlier conviction), ``multiple_orders`` (conviction followed by
    more than one order) and ``date`` (order date if any, else conviction
    date). Keeps rows dated within :data:`YEARS`.
    """
    linked = pd.merge_asof(
        orders.sort_values("expulsion_date"),
        convictions[["pnr", "conviction_date"]].sort_values("conviction_date"),
        left_on="expulsion_date",
        right_on="conviction_date",
        by="pnr",
        direction="backward",
    )
    out = convictions.merge(
        linked, on=["pnr", "conviction_date"], how="outer", validate="1:m"
    )

    out["expulsion"] = out["expulsion_date"].notna()
    out["unmatched_order"] = out["conviction_date"].isna()
    out["multiple_orders"] = (
        out.groupby(["pnr", "conviction_date"])["expulsion_date"]
        .transform("count")
        .gt(1)
    )

    out["date"] = out["expulsion_date"].fillna(out["conviction_date"])
    out = out.loc[out["date"].dt.year.between(*YEARS)].copy()

    # Unmatched orders: no conviction information
    out["crime_type"] = out["crime_type"].fillna("other")
    out["priors"] = out["priors"].fillna(False).astype(bool)
    return out


def _keep_foreign(df: pd.DataFrame, foreigners: pd.DataFrame) -> pd.DataFrame:
    """Keep orders, and convictions of persons recorded as foreign nationals at
    the end of the year of the row or of the year before (so that convictions
    after naturalisation are dropped)."""
    register = (
        foreigners[["pnr", "year"]]
        .astype("int64")
        .drop_duplicates()
        .assign(foreign=True)
        .sort_values("year")
    )
    out = pd.merge_asof(
        df.assign(year=df["date"].dt.year.astype("int64")).sort_values("year"),
        register,
        on="year",
        by="pnr",
        direction="backward",
        tolerance=1,
    )
    keep = out["foreign"].fillna(False).astype(bool) | out["expulsion"]
    return (
        out.loc[keep]
        .drop(columns=["year", "foreign"])
        .sort_values(["pnr", "date"], ignore_index=True)
    )


# --- Entry point -------------------------------------------------------------


def main(overwrite: bool = False) -> None:
    """Build ``convictions.parquet`` unless it exists and *overwrite* is False."""
    io.require(INPUT, directory=PATHS.temp)
    if not overwrite and io.is_cached(OUTPUT):
        return

    foreigners = io.read_temp(INPUT, columns=["pnr", "year"]).dropna()
    ids = set(foreigners["pnr"].astype("int64"))

    convictions = _link_orders(_convictions(ids), _orders(ids))
    io.write_temp(_keep_foreign(convictions, foreigners), OUTPUT)


if __name__ == "__main__":
    main(overwrite=True)
