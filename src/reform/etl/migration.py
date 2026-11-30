"""Gather yearly presence in Denmark and the date of first appearance.

Presence is recorded for every year in :data:`YEARS` from the population
records (FAIN before :data:`BEF_SWITCH`, BEF from then on) and stored as a
bitmask per person: bit ``year - YEARS[0]`` is set if the person is recorded
that year.

The date of first appearance is the earliest of: the end of the first year a
person is recorded, the arrival and immigration dates in BEF, the immigration
dates in the migration register (VNDS) and its supplement, and the date of
moving to the current address (BEFBOP).

Output: ``presence.parquet`` with ``pnr``, ``earliest_appear`` and ``present``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Set, Tuple

import numpy as np
import pandas as pd

from reform import io
from reform.config import PATHS

# --- Settings ----------------------------------------------------------------

YEARS: Tuple[int, int] = (1979, 2025)
"""First and last year of recorded presence."""

BEF_SWITCH: int = 1985
"""First year of BEF; FAIN is used before."""

BEF_DATES: Dict[str, str] = {
    "van_vtil": "date_1",  # arrival
    "seneste_indvandring": "date_2",  # latest immigration
    "foerste_indvandring": "date_3",  # first immigration
    "bop_vfra": "date_4",  # moved to current address
}

# --- I/O ---
VNDS: Path = PATHS.data.dst / "vnds2024.dta"
VNDS_ADD: Path = PATHS.data.dst / "vndstillaeg2016.dta"
ADDRESSES: Path = PATHS.data.dst / "befbop12_2024.dta"

INPUT: str = "foreigners"
OUTPUT: str = "presence"

# --- Loaders -----------------------------------------------------------------


def _load_fain(year: int, ids: Set[int]) -> pd.DataFrame:
    """IDs recorded in FAIN at the end of *year* (FAIN is dated 1 January)."""
    path = PATHS.data.dst / f"fain{year + 1}.dta"
    mapping = io.resolve(["pnr"], io.list_columns(path), matching="yearsuffix")
    return io.fetch(path, columns=list(mapping), filters={"pnr": ids}).rename(
        columns=mapping
    )


def _load_bef(year: int, ids: Set[int]) -> pd.DataFrame:
    """IDs and arrival dates recorded in BEF at the end of *year*."""
    path = PATHS.data.dst / f"bef12_{year}.dta"
    available = set(io.list_columns(path))
    columns = ["pnr", *(c for c in BEF_DATES if c in available)]
    return io.fetch(path, columns=columns, filters={"pnr": ids}).rename(
        columns=BEF_DATES
    )


def _load_year(year: int, ids: Set[int]) -> pd.DataFrame:
    """IDs recorded in *year* and their earliest date that year.

    The earliest date is the end of the year or, if earlier, an arrival date
    recorded in BEF.
    """
    out = _load_fain(year, ids) if year < BEF_SWITCH else _load_bef(year, ids)
    out["pnr"] = pd.to_numeric(out["pnr"], errors="coerce")

    dates = [c for c in BEF_DATES.values() if c in out.columns]
    out[dates] = out[dates].apply(pd.to_datetime, errors="coerce")
    out["date_0"] = pd.Timestamp(year=year, month=12, day=31)
    out["date"] = out[["date_0", *dates]].min(axis=1)

    return out[["pnr", "date"]].dropna(subset=["pnr"])


def _earliest_dates(ids: Set[int]) -> pd.Series:
    """Earliest immigration or address date per ID in VNDS and BEFBOP."""
    vnds = io.fetch(VNDS, columns=["pnr", "handdto"], filters={"pnr": ids, "indud": 1})
    supplement = io.fetch(VNDS_ADD, columns=["pnr", "findv"], filters={"pnr": ids})
    supplement["findv"] = pd.to_datetime(
        supplement["findv"], unit="D", origin="1960-01-01"
    )
    addresses = io.fetch(ADDRESSES, columns=["pnr", "bop_vfra"], filters={"pnr": ids})

    frames = [
        vnds.set_axis(["pnr", "date"], axis=1),
        supplement.set_axis(["pnr", "date"], axis=1),
        addresses.set_axis(["pnr", "date"], axis=1),
    ]
    return pd.concat(frames, ignore_index=True).groupby("pnr")["date"].min()


# --- Steps -------------------------------------------------------------------


def _set_bit(bitmask: Optional[pd.Series], ids: pd.Index, year: int) -> pd.Series:
    """Set the bit for *year* for *ids*, adding new IDs with an empty mask."""
    if bitmask is None:
        bitmask = pd.Series(np.uint64(0), index=ids, dtype="uint64", name="present")
    else:
        new = ids.difference(bitmask.index)
        if len(new):
            bitmask = pd.concat(
                [bitmask, pd.Series(np.uint64(0), index=new, dtype="uint64")]
            ).rename("present")

    bit = np.uint64(1) << np.uint64(year - YEARS[0])
    bitmask.iloc[bitmask.index.get_indexer(ids)] |= bit
    return bitmask


# --- Entry point -------------------------------------------------------------


def main(overwrite: bool = False) -> None:
    """Build ``presence.parquet`` unless it exists and *overwrite* is False."""
    io.require(INPUT, directory=PATHS.temp)
    if not overwrite and io.is_cached(OUTPUT):
        return

    ids = set(io.read_temp(INPUT, columns=["pnr"])["pnr"].dropna().astype("int64"))

    first: Optional[pd.Series] = None  # earliest date per ID
    present: Optional[pd.Series] = None  # presence bitmask per ID
    for year in range(YEARS[0], YEARS[1] + 1):
        dy = _load_year(year, ids).groupby("pnr")["date"].min()
        present = _set_bit(present, pd.Index(dy.index, name="pnr"), year)
        first = dy if first is None else pd.concat([first, dy]).groupby(level=0).min()

    out = pd.DataFrame({"present": present, "date": first})
    out.index.name = "pnr"
    out["earliest_appear"] = pd.concat(
        [out["date"], out.index.to_series().map(_earliest_dates(ids))], axis=1
    ).min(axis=1)

    io.write_temp(out.reset_index()[["pnr", "earliest_appear", "present"]], OUTPUT)


if __name__ == "__main__":
    main(overwrite=True)
