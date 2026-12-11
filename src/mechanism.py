"""Illustrate the distinction between binding and blocking in a population."""

import csv
import json
from pathlib import Path
from typing import NamedTuple


class Scenario(NamedTuple):
    bound_pct: int
    blocked_among_bound_pct: int
    free_pct: float
    bound_available_pct: float
    blocked_pct: float
    available_pct: float


def scenario(bound: int, blocking: int) -> Scenario:
    """Both inputs are assumptions. Nothing is inferred from a structure."""
    for value in (bound, blocking):
        if type(value) is not int or not 0 <= value <= 100:
            raise ValueError("Anteile müssen ganze Zahlen von 0 bis 100 sein.")
    blocked = bound * blocking
    return Scenario(bound, blocking, 100 - bound, (100 * bound - blocked) / 100,
                    blocked / 100, (10000 - blocked) / 100)


def write_simulation(folder: Path):
    # The browser and CSV use the same precomputed grid, including both controls.
    rows = [scenario(b, p) for p in range(0, 101, 5) for b in range(101)]
    with (folder / "scenarios.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(Scenario._fields)
        writer.writerows(rows)
    template = Path(__file__).with_name("pcsk9.html").read_text(encoding="utf-8")
    html = template.replace("__SCENARIOS__", json.dumps(rows, separators=(",", ":")))
    (folder / "report.html").write_text(html, encoding="utf-8")
