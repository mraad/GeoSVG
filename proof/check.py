"""Write a Lean proposition for a claimed peak in a local DuckDB point table."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from geosvg.pitch import counts_by_cell

CELLS = [f"{col}{row}" for row in range(1, 5) for col in "ABCD"]


def certificate(database, table, cell, count, total, tied):
    counts = counts_by_cell(database, table)
    values = [counts[key] for key in CELLS]
    return statement(values, cell, count, total, tied)


def statement(values, cell, count, total, tied):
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


def prove(data, sql):
    cells = {(x, y): n for x, y, n in data["cells"]}
    values = [cells.get((x, y), 0) for y in range(4) for x in range(4)]
    count = data["counts"][3]
    total = len(data["points"])
    cell = CELLS[values.index(count)]
    tied = values.count(count) > 1
    tenths = (2000 * count + total) // (2 * total)
    majority = 2 * count > total
    title = f"{cell} ties for first" if tied else f"{cell} leads"
    caption = f"{count:,} of {total:,} IDs ({tenths // 10}.{tenths % 10}%)."
    verdict = "More than half." if majority else "Half or less."
    claim = f"{title}. {caption} {verdict}"
    snapshot = json.dumps(
        data["points"], separators=(",", ":"), allow_nan=False
    ).encode()
    source = statement(values, cell, count, total, tied)
    source += f"""
-- Rows south to north. Each row runs west to east from A to D.
-- {claim}
-- Point export SHA-256: {hashlib.sha256(snapshot).hexdigest()}
-- Query SHA-256: {hashlib.sha256(sql.encode()).hexdigest()}
theorem share : Share {count} {total} {tenths} {str(majority).lower()} := by
  unfold Share
  decide +kernel

#print axioms share
"""
    try:
        result = subprocess.run(
            ["lean", "--stdin"],
            input=source,
            text=True,
            capture_output=True,
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("Lean did not run. Check the Lean installation.") from error
    log = result.stdout + result.stderr
    if (
        result.returncode
        or "sorryAx" in log
        or not all(f"'{name}'" in log for name in ("headline", "share"))
    ):
        raise ValueError(
            "Lean could not verify the peak and share. No map was written."
        )
    return {
        "title": title,
        "caption": caption,
        "verdict": verdict,
        "claim": claim,
        "lean": source,
    }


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
