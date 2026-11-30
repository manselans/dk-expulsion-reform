"""Path configuration.

Machine-specific data locations are read from ``local_paths.py`` at the repository
root (not tracked; copy ``local_paths.example.py`` and edit it). Project paths for
temporary files and outputs are derived from the repository root and created on
import.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Union

ROOT: Path = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

try:
    from local_paths import DATA_PATHS  # noqa: E402
except ImportError as e:
    raise ImportError(
        "\n\nlocal_paths.py not found at the repository root.\n"
        "This file holds machine-specific paths and is not tracked in git.\n\n"
        "To fix this, run:\n"
        f"  cp {ROOT / 'local_paths.example.py'} {ROOT / 'local_paths.py'}\n"
        "and edit the paths inside it for your machine.\n"
    ) from e

OUTPUT: Path = ROOT / "output"

# ---------------------------------------------------------------------
# Verify the structure of DATA_PATHS
# ---------------------------------------------------------------------

REQUIRED_KEYS = {"dst", "crime"}

_missing = REQUIRED_KEYS - DATA_PATHS.keys()
_extra = DATA_PATHS.keys() - REQUIRED_KEYS

if _missing:
    raise RuntimeError(f"Missing required DATA_PATHS keys: {_missing}")
if _extra:
    raise RuntimeError(f"Unexpected DATA_PATHS keys: {_extra}")


# ---------------------------------------------------------------------
# Data paths
# ---------------------------------------------------------------------


@dataclass(frozen=True)
class DataPaths:
    """Locations of the raw data.

    Attributes
    ----------
    dst
        Statistics Denmark register files (BEF, BFL, VNDS and others).
    crime
        Crime register files.
    """

    dst: Path
    crime: Path


def _resolve_path(p: Union[str, Path]) -> Path:
    """Expand, validate and (for local paths) resolve a configured path.

    UNC paths are not resolved, and their existence is only checked when
    permissions allow it.

    Raises
    ------
    FileNotFoundError
        If the path does not exist.
    """
    path = Path(p).expanduser()

    if path.drive.startswith("\\\\"):  # UNC path
        try:
            if not path.exists():
                raise FileNotFoundError(f"Configured path does not exist: {path}")
        except PermissionError:
            pass  # existence cannot be verified
        return path

    if not path.exists():
        raise FileNotFoundError(f"Configured path does not exist: {path}")
    return path.resolve()


DATA = DataPaths(
    dst=_resolve_path(DATA_PATHS["dst"]),
    crime=_resolve_path(DATA_PATHS["crime"]),
)


# ---------------------------------------------------------------------
# Project paths
# ---------------------------------------------------------------------


@dataclass(frozen=True)
class Paths:
    """Project paths.

    Attributes
    ----------
    root
        Repository root.
    data
        Raw data locations (see :class:`DataPaths`).
    temp
        Intermediate files (parquet).
    output, figures, tables
        Exported results.
    """

    root: Path
    data: DataPaths
    temp: Path
    output: Path
    figures: Path
    tables: Path

    def ensure_dirs(self) -> None:
        """Create ``temp``, ``output``, ``figures`` and ``tables`` if missing."""
        for dir_path in (self.temp, self.output, self.figures, self.tables):
            dir_path.mkdir(parents=True, exist_ok=True)


PATHS = Paths(
    root=ROOT,
    data=DATA,
    temp=ROOT / "temp",
    output=OUTPUT,
    figures=OUTPUT / "figures",
    tables=OUTPUT / "tables",
)

PATHS.ensure_dirs()
