"""Build the analysis sample.

One row per conviction of a foreign national with an unconditional or
suspended prison sentence, and per expulsion order (linked or not), dated
within :data:`reform.defaults.YEARS`. Each row is dated by the order if it
carries one and by the conviction otherwise.

Added to each row:

- citizenship group, immigrant/descendant status and date of birth, from the
  population register in the year of the row (or the nearest year recorded);
- residence seniority (immigrants only), age and sentence length in months;
- the pre/post period (:data:`reform.defaults.PERIODS`);
- family status and employment at the end of the year before, with
  ``in_bef`` marking rows with a population record that year.
"""

from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd

from reform import io
from reform.defaults import PERIODS

# --- Settings ----------------------------------------------------------------

DAYS_PER_YEAR: int = 365
DAYS_PER_MONTH: int = 30
MIN_AGE: int = 15
MAX_MONTHS: int = 16 * 12
"""Sentences are truncated at this many months."""

LMO: List[str] = ["wages", "fulltime", "employed"]

# --- Steps -------------------------------------------------------------------


def _eligible(convictions: pd.DataFrame) -> pd.DataFrame:
    """Rows with a prison sentence or an expulsion order."""
    keep = (
        convictions["prison_sentence"].fillna(False).astype(bool)
        | convictions["expulsion"]
    )
    out = convictions.loc[keep].copy()
    out["year"] = out["date"].dt.year.astype("int64")
    out["days"] = out["prison_days"] + out["suspended_days"]
    return out


def _add_register(sample: pd.DataFrame, foreigners: pd.DataFrame) -> pd.DataFrame:
    """Add citizenship group, status and date of birth from the nearest year."""
    register = foreigners[["pnr", "year", "country_group", "ie_type", "dob"]]
    out = pd.merge_asof(
        sample.sort_values("year"),
        register.astype({"pnr": "int64", "year": "int64"}).sort_values("year"),
        on="year",
        by="pnr",
        direction="nearest",
    )
    return out


def _years(start: pd.Series, end: pd.Series) -> pd.Series:
    """Years from *start* to *end*."""
    return (end - start).dt.days / DAYS_PER_YEAR


def _add_measures(sample: pd.DataFrame, presence: pd.DataFrame) -> pd.DataFrame:
    """Add residence seniority, age, sentence length and period."""
    first = sample["pnr"].map(presence.set_index("pnr")["earliest_appear"])

    period = pd.Series(pd.NA, index=sample.index, dtype="object")
    for label, (start, end) in PERIODS.items():
        period[sample["year"].between(start, end)] = label

    return sample.assign(
        seniority=_years(first, sample["date"])
        .where(sample["ie_type"].eq("Immigrant"))
        .clip(lower=0),
        age=_years(sample["dob"], sample["date"]).clip(lower=MIN_AGE),
        months=(sample["days"] / DAYS_PER_MONTH).clip(lower=0, upper=MAX_MONTHS),
        period=period,
    )


def _add_prior_year(
    sample: pd.DataFrame, foreigners: pd.DataFrame, lmo: pd.DataFrame
) -> pd.DataFrame:
    """Add family status and employment at the end of the year before."""
    family = foreigners[["pnr", "year", "spouse", "cohabitant", "children"]]
    family = pd.DataFrame(
        {
            "pnr": family["pnr"].astype("int64"),
            "year": family["year"].astype("int64") + 1,
            "married": family["spouse"].notna(),
            "cohabiting": family["spouse"].isna() & family["cohabitant"].notna(),
            "has_children": family["children"].gt(0),
        }
    )
    lmo = lmo.assign(
        pnr=lmo["pnr"].astype("int64"),
        year=lmo["year"].astype("int64") + 1,
        employed=lmo["fulltime"].gt(0),
    )

    out = sample.merge(lmo, on=["pnr", "year"], how="left", validate="m:1")
    out = out.merge(
        family, on=["pnr", "year"], how="left", validate="m:1", indicator="in_bef"
    )
    out["in_bef"] = out["in_bef"].eq("both")

    # In the population but without employment records: not employed
    for c in LMO:
        out[c] = out[c].astype(float).mask(out["in_bef"] & out[c].isna(), 0)

    out["status"] = pd.Series(
        np.select(
            [out["married"].eq(True), out["cohabiting"].eq(True)],
            ["Married", "Cohabiting"],
            default="Single",
        ),
        index=out.index,
    ).where(out["in_bef"])
    return out


# --- Entry point -------------------------------------------------------------


def build() -> pd.DataFrame:
    """Build the analysis sample from the intermediate files."""
    foreigners = io.read_temp("foreigners")
    sample = _eligible(io.read_temp("convictions"))
    sample = _add_register(sample, foreigners)
    sample = _add_measures(sample, io.read_temp("presence"))
    sample = _add_prior_year(sample, foreigners, io.read_temp("lmo"))
    return sample.sort_values(["pnr", "date"], ignore_index=True)
