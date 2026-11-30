"""Gather the population of foreign nationals.

Builds a yearly panel of all residents without Danish citizenship from the
population register (BEF, status on 31 December), with citizenship group and
a time-invariant immigrant/descendant status. The panel starts one year before
:data:`reform.defaults.YEARS` so that characteristics can be measured in the
year before the first convictions and orders.

Output: ``foreigners.parquet``.
"""

from __future__ import annotations

from typing import Dict, Iterable, List

import numpy as np
import pandas as pd

from reform import io
from reform.config import PATHS
from reform.defaults import YEARS

# --- Settings ----------------------------------------------------------------

DANISH: int = 5100
"""Citizenship code for Denmark."""

BEF_COLUMNS: Dict[str, str] = {
    "pnr": "pnr",  # person ID
    "koen": "sex",
    "foed_dag": "dob",  # date of birth
    "antboernf": "children",  # number of children
    "e_faelle_id": "cohabitant",  # cohabitant ID
    "aegte_id": "spouse",  # spouse ID
    "ie_type": "ie_type",  # immigrant/descendant status
    "opr_land": "origin",  # country of origin
    "statsb": "citizenship",
}

NUMERIC: List[str] = [
    "pnr",
    "sex",
    "children",
    "cohabitant",
    "spouse",
    "origin",
    "citizenship",
]

IE_TYPES: List[str] = ["Danish", "Descendant", "Immigrant"]
"""Immigrant/descendant status from most to least Danish."""

IE_CODES: Dict[int, str] = {1: "Danish", 2: "Immigrant", 3: "Descendant"}
"""Register codes of ``ie_type``."""

# --- I/O ---
OUTPUT: str = "foreigners"

# --- Steps -------------------------------------------------------------------


def _load_year(year: int) -> pd.DataFrame:
    """Load the foreign nationals in one year's population register."""
    return (
        io.fetch(
            PATHS.data.dst / f"bef12_{year}.dta",
            columns=list(BEF_COLUMNS),
            filters={"statsb": lambda s: s.ne(DANISH)},
        )
        .rename(columns=BEF_COLUMNS)
        .assign(year=year)
    )


def _find_foreigners(years: Iterable[int]) -> pd.DataFrame:
    """Stack the yearly registers into a panel and coerce types."""
    out = pd.concat([_load_year(year) for year in years], ignore_index=True)
    out[NUMERIC] = out[NUMERIC].apply(pd.to_numeric, errors="coerce")
    out["dob"] = pd.to_datetime(out["dob"], errors="coerce")
    return out


def _group_countries(citizenship: pd.Series) -> pd.Series:
    """Group citizenships into MENAPT, Western and Other.

    Citizenships missing from the lookup are classified as Other.
    """
    lookup = io.load_lookup("country_groups.csv").set_index("code")
    groups = pd.Series(
        np.select(
            [lookup["menapt"].eq(1), lookup["western"].eq(1)],
            ["MENAPT", "Western"],
            default="Other",
        ),
        index=lookup.index,
    )
    return pd.Categorical(
        citizenship.map(groups).fillna("Other"),
        categories=["MENAPT", "Western", "Other"],
    )


def _ie_types(pnr: pd.Series, ie_type: pd.Series) -> pd.Categorical:
    """Make immigrant/descendant status constant over time: the least Danish
    status ever recorded for the person."""
    rank = ie_type.map(IE_CODES).map({t: i for i, t in enumerate(IE_TYPES)})
    least_danish = rank.groupby(pnr).transform("max")
    return pd.Categorical(
        least_danish.map(dict(enumerate(IE_TYPES))), categories=IE_TYPES
    )


# --- Entry point -------------------------------------------------------------


def main(overwrite: bool = False) -> None:
    """Build ``foreigners.parquet`` unless it exists and *overwrite* is False."""
    if not overwrite and io.is_cached(OUTPUT):
        return

    foreigners = _find_foreigners(range(YEARS[0] - 1, YEARS[1] + 1))
    foreigners["country_group"] = _group_countries(foreigners["citizenship"])
    foreigners["ie_type"] = _ie_types(foreigners["pnr"], foreigners["ie_type"])

    io.write_temp(foreigners, OUTPUT)


if __name__ == "__main__":
    main(overwrite=True)
