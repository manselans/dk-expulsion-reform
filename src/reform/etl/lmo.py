"""Gather yearly employment from the monthly employment register (BFL).

For each person and month, full-time equivalents and wages are summed across
jobs and truncated at zero and at the 99th percentile of that year. The yearly
measures are the averages over the months with a record. Years cover the
calendar year before every year in :data:`reform.defaults.PERIODS`.

Output: ``lmo.parquet``, one row per person and year.
"""

from __future__ import annotations

from typing import Dict, List, Set

import pandas as pd

from reform import io
from reform.config import PATHS
from reform.defaults import PERIODS

# --- Settings ----------------------------------------------------------------

YEARS: range = range(
    min(first for first, _ in PERIODS.values()) - 1,
    max(last for _, last in PERIODS.values()) + 1,
)
"""Register years to load."""

BFL_COLUMNS: Dict[str, str] = {
    "pnr": "pnr",
    "ajo_job_slut_dato": "date",  # end of the job spell (month of the record)
    "ajo_smalt_loenbeloeb": "wages",
    "ajo_fuldtid_beskaeftiget": "fulltime",  # full-time equivalent
}

MEASURES: List[str] = ["wages", "fulltime"]
TOP_CODE: float = 0.99
"""Quantile at which monthly measures are truncated."""

# --- I/O ---
INPUT: str = "foreigners"
OUTPUT: str = "lmo"

# --- Steps -------------------------------------------------------------------


def _load_year(year: int, ids: Set[int]) -> pd.DataFrame:
    """Yearly averages of monthly wages and full-time equivalents."""
    out = io.fetch(
        PATHS.data.dst / f"bfl{year}.dta",
        columns=list(BFL_COLUMNS),
        filters={"pnr": ids},
    ).rename(columns=BFL_COLUMNS)
    out[["pnr", *MEASURES]] = out[["pnr", *MEASURES]].apply(
        pd.to_numeric, errors="coerce"
    )
    out["month"] = pd.to_datetime(out["date"], errors="coerce").dt.to_period("M")

    monthly = out.groupby(["pnr", "month"])[MEASURES].sum()
    monthly = monthly.clip(lower=0, upper=monthly.quantile(TOP_CODE), axis=1)

    return monthly.groupby(level="pnr").mean().reset_index().assign(year=year)


# --- Entry point -------------------------------------------------------------


def main(overwrite: bool = False) -> None:
    """Build ``lmo.parquet`` unless it exists and *overwrite* is False."""
    io.require(INPUT, directory=PATHS.temp)
    if not overwrite and io.is_cached(OUTPUT):
        return

    ids = set(io.read_temp(INPUT, columns=["pnr"])["pnr"].dropna().astype("int64"))
    lmo = pd.concat([_load_year(year, ids) for year in YEARS], ignore_index=True)
    io.write_temp(lmo, OUTPUT)


if __name__ == "__main__":
    main(overwrite=True)
