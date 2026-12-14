"""Ask for an editorial suggestion from anonymous point counts only."""

import json

from benchmark.prompt import complete

from .points import analyze, grid_counts


def counts_by_cell(database, table=None):
    _, data = analyze(database, table)
    if "cells" in data:
        cells = {(x, y): n for x, y, n in data["cells"]}
    else:
        cells = grid_counts(data["points"])
    if not cells:
        raise ValueError("The grid needs a span on each axis.")
    return {
        f"{col}{row + 1}": cells.get((x, row), 0)
        for row in range(4)
        for x, col in enumerate("ABCD")
    }


def pitch(database, table=None):
    counts = counts_by_cell(database, table)
    fields = {
        "cell": {"type": "string", "enum": list(counts)},
        "count": {"type": "integer"},
        "headline": {"type": "string"},
        "next_check": {"type": "string"},
    }
    schema = {
        "type": "object",
        "properties": fields,
        "additionalProperties": False,
        "required": list(fields),
    }
    prompt = f"""Find a story in this grid of unique IDs. Columns A to D run west to east.
Rows 1 to 4 run south to north. Counts: {json.dumps(counts)}.
Identify a cell with the highest count and give its count. Write a short headline about the spatial pattern in plain English. Suggest one practical check before acting. Use no numbers in the prose. Avoid assumptions about causes, places, area or risk. Return JSON with cell, count, headline and next_check."""
    choice = complete(prompt, "high", schema=schema)["choices"][0]
    if choice["finish_reason"] != "stop":
        raise ValueError("Incomplete story suggestion.")
    result = json.loads(choice["message"]["content"] or "")
    if (
        not isinstance(result, dict)
        or set(result) != set(fields)
        or not isinstance(result["cell"], str)
        or type(result["count"]) is not int
        or counts.get(result["cell"]) != result["count"]
        or result["count"] != max(counts.values())
        or not all(
            isinstance(result[k], str) and result[k].strip()
            for k in ("headline", "next_check")
        )
    ):
        raise ValueError("Invalid suggestion or incorrect peak.")
    peak = result["count"]
    label = (
        "ties for the highest count"
        if list(counts.values()).count(peak) > 1
        else "has the highest count"
    )
    return {
        "verified_headline": f"Cell {result['cell']} {label} with {peak:,} of {sum(counts.values()):,} mapped IDs.",
        "verified_peak": {"cell": result["cell"], "count": result["count"]},
        "unreviewed_draft": {
            "headline": result["headline"],
            "next_check": result["next_check"],
        },
    }
