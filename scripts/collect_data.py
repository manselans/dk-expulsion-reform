"""Collect the data: build the intermediate files in ``temp/``.

Steps that already have their output are skipped unless ``--overwrite`` is
given.

Usage::

    python scripts/collect_data.py [--overwrite]
"""

from __future__ import annotations

import argparse
import time

from reform.etl import convictions, gather_population, lmo, migration

STEPS = [gather_population, convictions, migration, lmo]
"""ETL modules, in the order they must run."""


def main(overwrite: bool = False) -> None:
    """Run each ETL step in order."""
    for step in STEPS:
        start = time.perf_counter()
        step.main(overwrite=overwrite)
        print(f"{step.__name__:<35} {time.perf_counter() - start:7.1f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--overwrite", action="store_true", help="rebuild all steps")
    main(overwrite=parser.parse_args().overwrite)
