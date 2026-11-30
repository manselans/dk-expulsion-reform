"""Helpers shared by the analysis modules: suppression and export."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from reform.config import PATHS
from reform.defaults import DISCRETION


def suppress(df: pd.DataFrame, events: str, total: str) -> pd.DataFrame:
    """Suppress small cells of a count and its complement.

    Sets *events* to missing where *events* or ``total - events`` lies within
    :data:`DISCRETION`, so the suppressed number cannot be recovered from the
    total.
    """
    rest = df[total] - df[events]
    hide = df[events].between(*DISCRETION) | rest.between(*DISCRETION)
    return df.assign(**{events: df[events].mask(hide).astype("Int64")})


def save(df: pd.DataFrame, name: str, directory: Path = PATHS.figures) -> None:
    """Write *df* to ``{directory}/{name}.csv``."""
    df.to_csv(directory / f"{name}.csv")
