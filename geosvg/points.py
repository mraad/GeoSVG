"""Count one position per ID in a trusted DuckDB point table."""

from collections import Counter

from .discovery import choose, query

SPATIAL_LIMIT = 64


def offsets(values):
    """Express an axis in exact integer units of the stored binary coordinates."""
    ratios = [v.as_integer_ratio() for v in values]
    scale = max(d for _, d in ratios)
    ticks = [n * (scale // d) for n, d in ratios]
    low = min(ticks)
    return [t - low for t in ticks], max(ticks) - low


def grid_counts(points):
    xs, width = offsets(x for x, _, _ in points)
    ys, height = offsets(y for _, y, _ in points)
    if not width or not height:
        return Counter()
    return Counter(
        (min(3, 4 * x // width), min(3, 4 * y // height)) for x, y in zip(xs, ys)
    )


def analyze(database, table=None, *, prove=False, spatial=False):
    if spatial and database == "geocowork":
        raise ValueError("Use a local DuckDB file for a spatial proof.")
    prove = prove or spatial
    match = choose(database, table)
    table, key = match["table"], match["key"]
    quoted = table.replace('"', '""')
    lon, lat = match["longitude"], match["latitude"]
    source = "checked"
    witness = ""
    if spatial:
        source = """(select *, dense_rank() over (order by case when ok then id end) as tag,
                    count(*) filter(ok) over () as accepted from checked)"""
        witness = (
            f", list((tag,x,y)) filter(ok and accepted <= {SPATIAL_LIMIT}) as samples"
        )
    sql = f"""with points as (
            select "{key}" as id, try_cast("{lon}" as double) as x,
                   try_cast("{lat}" as double) as y from main."{quoted}"
        ), checked as (
            select *, id is not null and trim(cast(id as varchar)) <> ''
                and x between -180 and 180 and y between -90 and 90 as ok from points
        )
        select count(*) as n, count(*) filter(ok) as valid, min(x) filter(ok) as lon, min(y) filter(ok) as lat,
               count(distinct (x,y)) filter(ok) as positions{witness}
        from {source} group by id order by id limit 100001"""
    rows = query(database, sql)
    if len(rows) > 100000 or any(r[4] > 1 for r in rows):
        raise ValueError(
            "The table exceeds 100,000 ID groups or an ID has conflicting positions."
        )
    total = sum(r[0] for r in rows)
    valid = sum(r[1] for r in rows)
    if spatial and valid > SPATIAL_LIMIT:
        raise ValueError(
            f"Spatial proofs support at most {SPATIAL_LIMIT} valid rows. Use --prove for aggregate checks."
        )
    points = [[r[2], r[3], r[1]] for r in rows if r[1]]
    if not points:
        raise ValueError("No ID has a valid position.")
    facts = {
        "source": f"{table} grouped by {key}",
        "layers": ["Input rows", "Position check", "Repeated IDs", "Unique IDs"],
        "claims": {
            "records": f"Input rows = {total:,}.",
            "valid": f"Excluded rows = {total - valid:,}. Valid rows = {valid:,}.",
            "repeat": f"Additional rows for valid IDs = {valid - len(points):,}.",
            "unique": f"IDs with a valid position = {len(points):,}.",
        },
    }
    counts = [total, valid, valid - len(points), len(points)]
    grid = {}
    if prove or (key in ("objectid", "id") and valid == len(points)):
        cells = grid_counts(points)
        if cells:
            peak = max(cells.values())
            grid = {
                "cells": [[*cell, n] for cell, n in cells.items()],
                "table": table,
            }
            counts = [total, valid, len(cells), peak]
            facts["layers"] = [
                "Input records",
                "Mapped records",
                "Occupied cells",
                "Peak count",
            ]
            facts["claims"] = {
                "records": f"The table contains {total:,} records.",
                "valid": f"We can map {valid:,} records.",
                "occupied": f"Points appear in {len(cells)} of 16 grid cells.",
                "peak": f"The largest cell count is {peak:,}.",
            }
    chords = [[36, 43, 51, 60], [39, 46, 54, 63], [42, 49, 57, 66], [45, 52, 60, 69]]
    data = {
        "points": points,
        "counts": counts,
        **grid,
        "shots": [{"headline": h, "chord": c} for h, c in zip(facts["layers"], chords)],
    }
    if prove:
        if not grid:
            raise ValueError("A grid proof requires a span on both axes.")
        from proof.check import prove as prove_peak

        samples = [p for row in rows for p in row[5] or []] if spatial else None
        if samples is not None and len(samples) != valid:
            raise ValueError("Incomplete spatial evidence.")
        evidence = prove_peak(data, sql, samples)
        data["proof"] = evidence
        data["counts"][1] = len(points)
        data["shots"][1]["headline"] = "Mapped IDs"
        data["shots"][3]["headline"] = evidence["title"]
        facts["layers"][1] = "Mapped IDs"
        facts["claims"]["valid"] = f"We can map {len(points):,} distinct IDs."
        facts["claims"]["peak"] = evidence["claim"]
    return facts, data
