"""Table A1: characteristics of convicted persons by expulsion order and period,
as a LaTeX ``tabular`` (caption and notes are set in the paper)."""

from __future__ import annotations

from typing import Dict, List, Tuple

import pandas as pd

from reform.config import PATHS
from reform.defaults import PERIODS

BLOCKS: Dict[str, List[Tuple[str, str]]] = {
    "Family": [
        ("married", "Married"),
        ("cohabiting", "Cohabiting"),
        ("has_children", "Has children"),
    ],
    "Background": [
        ("Immigrant", "Immigrant"),
        ("Descendant", "Descendant"),
        ("age", "Age (years)"),
        ("seniority", "Residence seniority (years)"),
    ],
    "Crime": [
        ("months", "Sentence (months)"),
        ("priors", "Earlier conviction"),
    ],
    "Labour market": [
        ("employed", "Employed"),
        ("fulltime", "Full-time employment"),
    ],
}
"""Blocks of rows: (variable, label)."""

OBSERVATIONS: List[Tuple[str, str]] = [
    ("age", "All rows"),
    ("married", "Family"),
    ("employed", "Labour market"),
    ("seniority", "Residence seniority"),
]
"""Observation rows: (variable whose count is shown, label)."""

STARS: List[Tuple[float, str]] = [(0.01, "***"), (0.05, "**"), (0.1, "*")]


def _p(p: float) -> str:
    """p-value with stars."""
    stars = next((s for cut, s in STARS if p < cut), "")
    return f"{p:.2f}{stars}"


def _period(label: str) -> str:
    """Column heading for a period, e.g. ``2013--16``."""
    first, last = label.split("-")
    return f"{first}--{last[2:]}"


def _row(cells: List[str]) -> str:
    return " & ".join(cells) + r" \\"


def main() -> None:
    """Write ``table_a1.tex`` from ``table_a1.csv``."""
    data = pd.read_csv(PATHS.tables / "table_a1.csv").set_index(
        ["variable", "expulsion"]
    )
    pre, post = PERIODS
    groups = (True, False)  # with and without an order

    lines = [
        r"\begin{tabular}{lcccccc}",
        r"\toprule",
        r" & \multicolumn{3}{c}{Expulsion order} & \multicolumn{3}{c}{No expulsion order} \\",
        r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
        _row(["", *[_period(pre), _period(post), "$p$"] * 2]),
        r"\midrule",
    ]
    for block, rows in BLOCKS.items():
        lines.append(_row([rf"\textit{{{block}}}", *[""] * 6]))
        for variable, label in rows:
            cells = [rf"\quad {label}"]
            for expulsion in groups:
                r = data.loc[(variable, expulsion)]
                cells += [
                    f"{r[f'mean_{pre}']:.2f}",
                    f"{r[f'mean_{post}']:.2f}",
                    _p(r["p"]),
                ]
            lines.append(_row(cells))
    lines += [r"\midrule", _row([r"\textit{Observations}", *[""] * 6])]
    for variable, label in OBSERVATIONS:
        cells = [rf"\quad {label}"]
        for expulsion in groups:
            r = data.loc[(variable, expulsion)]
            cells += [f"{int(r[f'count_{pre}']):,}", f"{int(r[f'count_{post}']):,}", ""]
        lines.append(_row(cells))
    lines += [r"\bottomrule", r"\end{tabular}", ""]

    (PATHS.tables / "table_a1.tex").write_text("\n".join(lines))
