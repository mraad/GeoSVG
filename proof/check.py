"""Write a Lean proposition for a claimed peak in a local DuckDB point table."""

import argparse
from pathlib import Path

from geosvg.pitch import counts_by_cell

CELLS = [f"{col}{row}" for row in range(1, 5) for col in "ABCD"]


def certificate(database, table, cell, count, total, tied):
    counts = counts_by_cell(database, table)
    values = [counts[key] for key in CELLS]
    if any(type(n) is not int or n < 0 for n in [*values, count, total]):
        raise ValueError("Use nonnegative integer counts.")
    # Only integers and a Boolean cross into the fixed Lean program.
    spec = Path(__file__).with_name("Peak.lean").read_text()
    return f"""{spec}
def grid : List Nat := {values}

theorem headline : Peak grid {CELLS.index(cell)} {count} {total} {str(bool(tied)).lower()} := by
  unfold Peak
  decide +kernel

#print axioms headline
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("table")
    parser.add_argument("cell", choices=CELLS)
    parser.add_argument("count", type=int)
    parser.add_argument("total", type=int)
    parser.add_argument("--tied", action="store_true")
    args = parser.parse_args()
    print(certificate(**vars(args)))
